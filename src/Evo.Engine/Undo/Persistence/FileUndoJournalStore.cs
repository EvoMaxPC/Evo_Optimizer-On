using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Evo.Engine.Undo.Persistence;

/// <summary>
/// Implementación real de <see cref="IUndoJournalStore"/>: un archivo JSON por
/// sesión, con número de versión y checksum, escrito de forma atómica
/// (archivo temporal + fsync + reemplazo). La carpeta pasa por
/// <see cref="IUndoFolderGuard"/> antes de cada escritura y de cada lectura.
/// </summary>
public sealed class FileUndoJournalStore : IUndoJournalStore
{
    /// <summary>Versión del formato. Cambiarla exige migración explícita.</summary>
    public const int FormatVersion = 1;

    /// <summary>Identificador fijo del formato en la cabecera.</summary>
    public const string FormatName = "evo-undo-journal";

    private const string FileExtension = ".json";
    private const string TempExtension = ".tmp";

    private static readonly JsonSerializerOptions WriteOptions = new()
    {
        WriteIndented = true,
    };

    private static readonly JsonSerializerOptions ReadOptions = new()
    {
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
    };

    private readonly string _directory;
    private readonly IUndoFolderGuard _guard;

    public FileUndoJournalStore(string directory, IUndoFolderGuard guard)
    {
        _directory = Path.GetFullPath(directory ?? throw new ArgumentNullException(nameof(directory)));
        _guard = guard ?? throw new ArgumentNullException(nameof(guard));
    }

    /// <summary>Carpeta del diario.</summary>
    public string Directory => _directory;

    public void SaveSession(UndoSessionFile session)
    {
        ArgumentNullException.ThrowIfNull(session);
        ValidateSessionId(session.SessionId);

        EnsureSecureFolder();

        var entriesJson = JsonSerializer.Serialize(session.Entries, WriteOptions);
        var envelope = new UndoFileEnvelope
        {
            Format = FormatName,
            Version = FormatVersion,
            SessionId = session.SessionId,
            CreatedUtc = session.CreatedUtc,
            RestorePointId = session.RestorePointId,
            RestoreInProgress = session.RestoreInProgress,
            PayloadSha256 = Sha256Hex(entriesJson + (session.RestoreInProgress ? "\nrestore=1" : "\nrestore=0")),
            Entries = session.Entries,
        };

        var json = JsonSerializer.Serialize(envelope, WriteOptions);
        var finalPath = PathFor(session.SessionId);
        var tempPath = finalPath + TempExtension;

        // P29-02: no se sobrescribe un archivo existente con permisos o dueño ajenos,
        // ni se usa un temporal ajeno que ya exista.
        if (File.Exists(finalPath) && _guard.Verify(finalPath).Count > 0)
        {
            throw new UndoStoreException("archivo de sesión existente con permisos inseguros: no se sobrescribe.");
        }

        if (File.Exists(tempPath) && _guard.Verify(tempPath).Count > 0)
        {
            throw new UndoStoreException("archivo temporal existente con permisos inseguros: no se usa.");
        }

        try
        {
            if (File.Exists(tempPath))
            {
                File.Delete(tempPath);
            }

            using (var stream = new FileStream(tempPath, FileMode.Create, FileAccess.Write, FileShare.None))
            {
                var bytes = Encoding.UTF8.GetBytes(json);
                stream.Write(bytes, 0, bytes.Length);
                stream.Flush(flushToDisk: true);
            }

            File.Move(tempPath, finalPath, overwrite: true);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            TryDelete(tempPath);
            throw new UndoStoreException($"No se pudo guardar el diario de deshacer: {ex.Message}", ex);
        }
    }

    public IReadOnlyList<UndoSessionLoadResult> LoadSessions()
    {
        var results = new List<UndoSessionLoadResult>();
        if (!System.IO.Directory.Exists(_directory))
        {
            return results;
        }

        var folderProblems = _guard.Verify(_directory);
        if (folderProblems.Count > 0)
        {
            results.Add(new UndoSessionLoadResult
            {
                SourceName = _directory,
                Error = "Carpeta del diario insegura, no se carga nada: " + string.Join("; ", folderProblems),
            });
            return results;
        }

        foreach (var file in System.IO.Directory.EnumerateFiles(_directory, "*" + FileExtension).OrderBy(f => f, StringComparer.Ordinal))
        {
            var name = Path.GetFileName(file);
            try
            {
                var problems = _guard.Verify(file);
                if (problems.Count > 0)
                {
                    throw new UndoStoreException("archivo con permisos inseguros: " + string.Join("; ", problems));
                }

                var session = ReadSession(file);
                results.Add(new UndoSessionLoadResult { SourceName = name, Session = session });
            }
            catch (UndoStoreException ex)
            {
                results.Add(new UndoSessionLoadResult { SourceName = name, Error = ex.Message });
            }
        }

        return results;
    }

    public void RemoveSession(string sessionId)
    {
        ValidateSessionId(sessionId);
        EnsureSecureFolder();

        var path = PathFor(sessionId);
        try
        {
            if (File.Exists(path))
            {
                File.Delete(path);
            }
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            throw new UndoStoreException($"No se pudo borrar la sesión de deshacer: {ex.Message}", ex);
        }
    }

    private UndoSessionFile ReadSession(string path)
    {
        string json;
        try
        {
            json = File.ReadAllText(path, Encoding.UTF8);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException)
        {
            throw new UndoStoreException($"no se pudo leer: {ex.Message}", ex);
        }

        UndoFileEnvelope? envelope;
        try
        {
            envelope = JsonSerializer.Deserialize<UndoFileEnvelope>(json, ReadOptions);
        }
        catch (JsonException ex)
        {
            throw new UndoStoreException($"archivo dañado (JSON no válido): {ex.Message}", ex);
        }

        if (envelope is null)
        {
            throw new UndoStoreException("archivo vacío.");
        }

        if (!string.Equals(envelope.Format, FormatName, StringComparison.Ordinal))
        {
            throw new UndoStoreException("formato desconocido.");
        }

        if (envelope.Version != FormatVersion)
        {
            throw new UndoStoreException($"versión de formato no soportada: {envelope.Version}.");
        }

        if (!string.Equals(Path.GetFileNameWithoutExtension(path), envelope.SessionId, StringComparison.Ordinal))
        {
            throw new UndoStoreException("el identificador interno no coincide con el nombre del archivo.");
        }

        var entriesJson = JsonSerializer.Serialize(envelope.Entries, WriteOptions);
        var marker = envelope.RestoreInProgress ? "\nrestore=1" : "\nrestore=0";
        if (!string.Equals(Sha256Hex(entriesJson + marker), envelope.PayloadSha256, StringComparison.OrdinalIgnoreCase))
        {
            throw new UndoStoreException("archivo alterado o dañado (checksum no coincide).");
        }

        // P29-02: una restauración interrumpida o sin confirmar nunca se vuelve a ejecutar.
        if (envelope.RestoreInProgress)
        {
            throw new UndoStoreException(
                "restauración interrumpida o sin confirmar: no se ejecuta; revisar el archivo a mano.");
        }

        return new UndoSessionFile
        {
            SessionId = envelope.SessionId,
            CreatedUtc = envelope.CreatedUtc,
            RestorePointId = envelope.RestorePointId,
            Entries = envelope.Entries,
        };
    }

    private void EnsureSecureFolder()
    {
        if (!System.IO.Directory.Exists(_directory))
        {
            _guard.Secure(_directory);
        }

        var problems = _guard.Verify(_directory);
        if (problems.Count > 0)
        {
            throw new UndoStoreException("Carpeta del diario insegura, no se guarda nada: " + string.Join("; ", problems));
        }
    }

    private string PathFor(string sessionId) => Path.Combine(_directory, sessionId + FileExtension);

    private static void ValidateSessionId(string sessionId)
    {
        if (string.IsNullOrEmpty(sessionId) || sessionId.Length > 64
            || !sessionId.All(c => char.IsAsciiLetterOrDigit(c) || c == '-'))
        {
            throw new UndoStoreException("Identificador de sesión no válido.");
        }
    }

    private static string Sha256Hex(string text)
    {
        var hash = SHA256.HashData(Encoding.UTF8.GetBytes(text));
        return Convert.ToHexString(hash);
    }

    private static void TryDelete(string path)
    {
        try
        {
            if (File.Exists(path))
            {
                File.Delete(path);
            }
        }
        catch (IOException)
        {
            // Un temporal sobrante no se carga nunca: solo se ignora.
        }
        catch (UnauthorizedAccessException)
        {
            // Idem.
        }
    }
}
