using Evo.Core.Actions;

namespace Evo.Engine.Undo.Persistence;

/// <summary>Vista de una sesión guardada: validada y lista para deshacer, o con el motivo del rechazo.</summary>
public sealed record SavedUndoSessionView
{
    public required string SourceName { get; init; }

    public string? SessionId { get; init; }

    public DateTimeOffset? CreatedUtc { get; init; }

    public int EntryCount { get; init; }

    /// <summary>Sesión validada; null si el archivo fue rechazado.</summary>
    public PreparedUndoSession? Prepared { get; init; }

    /// <summary>Motivo del rechazo (dañado, alterado, política incumplida). Null si está lista.</summary>
    public string? Error { get; init; }
}

/// <summary>Sesión cuyas entradas ya pasaron la validación de <see cref="UndoEntryMapper.FromRecord"/>.</summary>
public sealed record PreparedUndoSession
{
    public required UndoSessionFile File { get; init; }

    public required IReadOnlyList<UndoJournalEntry> Entries { get; init; }
}

/// <summary>
/// Lista y deshace las sesiones guardadas en disco, también las de ejecuciones
/// anteriores a un reinicio. Una sesión solo se ejecuta si TODAS sus entradas
/// pasan la validación; si una falla, no se ejecuta nada de ella.
/// </summary>
public sealed class UndoSessionService
{
    private readonly IUndoJournalStore _store;

    // P29-02: objetivos que alguna capacidad del catálogo modifica. Null = sin comprobación.
    private readonly HashSet<string>? _catalogTargets;

    /// <param name="store">Almacén de sesiones en disco.</param>
    /// <param name="catalogActions">
    /// Acciones de todas las capacidades cargadas. Con ellas, una entrada de registro,
    /// servicio o tarea cuyo objetivo no aparece en el catálogo no se ejecuta.
    /// </param>
    public UndoSessionService(IUndoJournalStore store, IEnumerable<CapabilityAction>? catalogActions = null)
    {
        _store = store ?? throw new ArgumentNullException(nameof(store));

        if (catalogActions is not null)
        {
            _catalogTargets = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var action in catalogActions)
            {
                switch (action)
                {
                    case RegistryAction r:
                        _catalogTargets.Add($"R|{r.Hive}|{r.KeyPath}|{r.ValueName}");
                        break;
                    case RegistryCreateKeyAction c:
                        _catalogTargets.Add($"K|{c.Hive}|{c.KeyPath}");
                        break;
                    case RegistryDeleteKeyAction d:
                        _catalogTargets.Add($"K|{d.Hive}|{d.KeyPath}");
                        break;
                    case ServiceAction s:
                        _catalogTargets.Add($"S|{s.ServiceName}");
                        break;
                    case TaskAction t:
                        _catalogTargets.Add($"T|{t.TaskPath}|{t.TaskName}");
                        break;
                    case TaskCreateAction tc:
                        _catalogTargets.Add($"T|{tc.TaskPath}|{tc.TaskName}");
                        break;
                }
            }
        }
    }

    /// <summary>Lee y valida todas las sesiones guardadas. No modifica nada.</summary>
    public IReadOnlyList<SavedUndoSessionView> Inspect()
    {
        var views = new List<SavedUndoSessionView>();
        foreach (var loaded in _store.LoadSessions())
        {
            if (loaded.Session is null)
            {
                views.Add(new SavedUndoSessionView { SourceName = loaded.SourceName, Error = loaded.Error ?? "archivo no legible" });
                continue;
            }

            var file = loaded.Session;
            try
            {
                var prepared = Prepare(file);
                views.Add(new SavedUndoSessionView
                {
                    SourceName = loaded.SourceName,
                    SessionId = file.SessionId,
                    CreatedUtc = file.CreatedUtc,
                    EntryCount = file.Entries.Count,
                    Prepared = prepared,
                });
            }
            catch (UndoStoreException ex)
            {
                views.Add(new SavedUndoSessionView
                {
                    SourceName = loaded.SourceName,
                    SessionId = file.SessionId,
                    CreatedUtc = file.CreatedUtc,
                    EntryCount = file.Entries.Count,
                    Error = ex.Message,
                });
            }
        }

        return views;
    }

    /// <summary>Valida cada entrada. Lanza <see cref="UndoStoreException"/> si alguna no es válida.</summary>
    public PreparedUndoSession Prepare(UndoSessionFile file)
    {
        // P29-02: una restauración interrumpida o sin confirmar nunca se vuelve a ejecutar.
        // Se comprueba aquí (no solo en el almacén) para que el fake y el real se comporten igual.
        if (file.RestoreInProgress)
        {
            throw new UndoStoreException(
                "restauración interrumpida o sin confirmar: no se ejecuta; revisar el archivo a mano.");
        }

        ArgumentNullException.ThrowIfNull(file);

        if (_catalogTargets is not null)
        {
            for (var i = 0; i < file.Entries.Count; i++)
            {
                var record = file.Entries[i];
                var target = record.Kind switch
                {
                    UndoEntryMapper.KindRegistry => $"R|{record.Hive}|{record.KeyPath}|{record.ValueName}",
                    UndoEntryMapper.KindRegistryCreateKey or UndoEntryMapper.KindRegistryDeleteKey => $"K|{record.Hive}|{record.KeyPath}",
                    UndoEntryMapper.KindService => $"S|{record.ServiceName}",
                    UndoEntryMapper.KindTask or UndoEntryMapper.KindTaskCreate => $"T|{record.TaskPath}|{record.TaskName}",
                    _ => null,
                };

                if (target is not null && !_catalogTargets.Contains(target))
                {
                    throw new UndoStoreException(
                        $"entrada {i + 1} con objetivo que ninguna capacidad del catálogo modifica ({target}): la sesión no se ejecuta.");
                }
            }
        }

        var entries = new List<UndoJournalEntry>(file.Entries.Count);
        for (var i = 0; i < file.Entries.Count; i++)
        {
            try
            {
                entries.Add(UndoEntryMapper.FromRecord(file.Entries[i]));
            }
            catch (UndoRecordException ex)
            {
                throw new UndoStoreException($"entrada {i + 1} rechazada, la sesión no se ejecuta: {ex.Message}", ex);
            }
        }

        return new PreparedUndoSession { File = file, Entries = entries };
    }

    /// <summary>
    /// Deshace una sesión validada en orden LIFO. En DryRun no escribe nada
    /// (ni restaura ni modifica el archivo). Al terminar, el archivo se borra
    /// si todo se restauró, o se reescribe con lo que quedó pendiente.
    /// </summary>
    public async Task<RollbackReport> RollbackAsync(PreparedUndoSession session, IUndoContext context)
    {
        ArgumentNullException.ThrowIfNull(session);
        ArgumentNullException.ThrowIfNull(context);

        var journal = new UndoJournal();
        foreach (var entry in session.Entries)
        {
            journal.Add(entry);
        }

        var before = journal.Entries.ToList();
        var recorder = new UndoSessionRecorder(_store, session.File, session.Entries);

        // P29-02: primero se marca la sesión en disco. Si no se puede escribir, no se aplica nada.
        if (!context.DryRun)
        {
            recorder.BeginRestore(before);
        }

        var report = await journal.RollbackAsync(context).ConfigureAwait(false);

        if (!context.DryRun)
        {
            recorder.ReleaseRestored(before, journal.Entries);
        }

        return report;
    }
}
