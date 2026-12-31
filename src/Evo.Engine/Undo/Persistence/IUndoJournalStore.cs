namespace Evo.Engine.Undo.Persistence;

/// <summary>
/// Única puerta de acceso a disco del diario de deshacer (P29-01). El motor
/// solo habla con esta interfaz: la implementación real es
/// <see cref="FileUndoJournalStore"/> y los tests usan un fake en memoria.
/// </summary>
public interface IUndoJournalStore
{
    /// <summary>
    /// Crea o reemplaza de forma atómica el archivo de una sesión. Lanza
    /// <see cref="UndoStoreException"/> si no puede escribir (carpeta insegura,
    /// disco lleno, permisos). Quien llama no debe aplicar cambios si lanza.
    /// </summary>
    void SaveSession(UndoSessionFile session);

    /// <summary>
    /// Lee las sesiones guardadas. Los archivos que no se pueden leer o que
    /// no superan la verificación aparecen con <see cref="UndoSessionLoadResult.Error"/>.
    /// </summary>
    IReadOnlyList<UndoSessionLoadResult> LoadSessions();

    /// <summary>Borra el archivo de una sesión ya deshecha por completo.</summary>
    void RemoveSession(string sessionId);
}

/// <summary>Contenido lógico de una sesión guardada.</summary>
public sealed record UndoSessionFile
{
    public required string SessionId { get; init; }

    public required DateTimeOffset CreatedUtc { get; init; }

    public string? RestorePointId { get; init; }

    /// <summary>
    /// P29-02: true mientras una restauración está en curso o no pudo confirmarse.
    /// Un archivo con esta marca nunca se ejecuta: hay que revisarlo a mano.
    /// </summary>
    public bool RestoreInProgress { get; init; }

    public required IReadOnlyList<UndoEntryRecord> Entries { get; init; }
}

/// <summary>Resultado de leer un archivo de sesión: o la sesión, o el motivo del rechazo.</summary>
public sealed record UndoSessionLoadResult
{
    /// <summary>Nombre del archivo (sin ruta) o identificador de la fuente.</summary>
    public required string SourceName { get; init; }

    public UndoSessionFile? Session { get; init; }

    public string? Error { get; init; }
}

/// <summary>Error al guardar, leer o verificar el diario en disco.</summary>
public sealed class UndoStoreException : Exception
{
    public UndoStoreException()
    {
    }

    public UndoStoreException(string message)
        : base(message)
    {
    }

    public UndoStoreException(string message, Exception inner)
        : base(message, inner)
    {
    }
}

/// <summary>Verifica y prepara la carpeta del diario (ACL de ProgramData).</summary>
public interface IUndoFolderGuard
{
    /// <summary>Crea la carpeta con permisos restrictivos si no existe.</summary>
    void Secure(string directory);

    /// <summary>Lista de problemas de la carpeta o archivo; vacía = correcto.</summary>
    IReadOnlyList<string> Verify(string path);
}
