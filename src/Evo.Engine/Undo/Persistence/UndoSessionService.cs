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

    public UndoSessionService(IUndoJournalStore store)
    {
        _store = store ?? throw new ArgumentNullException(nameof(store));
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
        ArgumentNullException.ThrowIfNull(file);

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
        var report = await journal.RollbackAsync(context).ConfigureAwait(false);

        if (!context.DryRun)
        {
            var recorder = new UndoSessionRecorder(_store, session.File, session.Entries);
            recorder.ReleaseRestored(before, journal.Entries);
        }

        return report;
    }
}
