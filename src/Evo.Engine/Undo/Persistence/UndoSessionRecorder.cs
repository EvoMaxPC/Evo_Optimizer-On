namespace Evo.Engine.Undo.Persistence;

/// <summary>
/// Lleva en disco una sesión de cambios. Cada entrada se guarda ANTES de
/// aplicarse (<see cref="Record"/>); si no se puede guardar, lanza y la acción
/// no se aplica. Tras deshacer, <see cref="ReleaseRestored"/> refleja en disco solo lo
/// que quedó sin restaurar.
/// </summary>
public sealed class UndoSessionRecorder
{
    private readonly IUndoJournalStore _store;
    private readonly List<UndoEntryRecord> _records;
    private readonly List<UndoJournalEntry> _runtime;

    // P29-02: true desde BeginRestore hasta que ReleaseRestored confirma la escritura.
    private bool _restoreInProgress;

    /// <summary>Crea una sesión nueva en disco (sin entradas todavía).</summary>
    public UndoSessionRecorder(IUndoJournalStore store, string sessionId, DateTimeOffset createdUtc, string? restorePointId)
    {
        _store = store ?? throw new ArgumentNullException(nameof(store));
        SessionId = sessionId ?? throw new ArgumentNullException(nameof(sessionId));
        CreatedUtc = createdUtc;
        RestorePointId = restorePointId;
        _records = [];
        _runtime = [];
    }

    /// <summary>Crea el registro de una sesión ya existente en disco (deshacer tras reinicio).</summary>
    public UndoSessionRecorder(IUndoJournalStore store, UndoSessionFile file, IReadOnlyList<UndoJournalEntry> runtimeEntries)
    {
        ArgumentNullException.ThrowIfNull(file);
        ArgumentNullException.ThrowIfNull(runtimeEntries);
        _store = store ?? throw new ArgumentNullException(nameof(store));
        if (file.Entries.Count != runtimeEntries.Count)
        {
            throw new ArgumentException("Las entradas en disco y en memoria no coinciden.", nameof(runtimeEntries));
        }

        SessionId = file.SessionId;
        CreatedUtc = file.CreatedUtc;
        RestorePointId = file.RestorePointId;
        _records = file.Entries.ToList();
        _runtime = runtimeEntries.ToList();
    }

    public string SessionId { get; }

    public DateTimeOffset CreatedUtc { get; }

    /// <summary>Punto de restauración vinculado a la sesión (se fija antes de la primera mutación).</summary>
    public string? RestorePointId { get; set; }

    /// <summary>Número de entradas que hoy están en disco para esta sesión.</summary>
    public int Count => _records.Count;

    /// <summary>
    /// Guarda la entrada en disco y solo entonces la acepta. Lanza
    /// <see cref="UndoStoreException"/> o <see cref="UndoRecordException"/> si
    /// no se puede; en ese caso la entrada no queda registrada.
    /// </summary>
    public void Record(UndoJournalEntry entry)
    {
        ArgumentNullException.ThrowIfNull(entry);

        var record = UndoEntryMapper.ToRecord(entry);
        var next = new List<UndoEntryRecord>(_records) { record };
        Write(next, _restoreInProgress);

        _records.Add(record);
        _runtime.Add(entry);
    }

    /// <summary>
    /// Quita una entrada que se registró pero no llegó a aplicarse. Si no se
    /// puede actualizar el disco, lanza: el llamante debe tratarlo como fallo.
    /// </summary>
    public void Forget(UndoJournalEntry entry)
    {
        ArgumentNullException.ThrowIfNull(entry);

        var index = IndexOf(entry);
        if (index < 0)
        {
            return;
        }

        var next = new List<UndoEntryRecord>(_records);
        next.RemoveAt(index);
        Write(next, _restoreInProgress);

        _records.RemoveAt(index);
        _runtime.RemoveAt(index);
    }

    /// <summary>
    /// Tras un rollback: quita del disco las entradas de esta sesión que
    /// estaban en <paramref name="before"/> y ya no están en
    /// <paramref name="after"/> (es decir, se restauraron o se descartaron).
    /// Las entradas que siguen pendientes se conservan. Si no queda ninguna,
    /// borra el archivo de la sesión. No toca entradas de otras sesiones.
    /// </summary>
    public void ReleaseRestored(IEnumerable<UndoJournalEntry> before, IEnumerable<UndoJournalEntry> after)
    {
        ArgumentNullException.ThrowIfNull(before);
        ArgumentNullException.ThrowIfNull(after);

        var stillPending = new HashSet<UndoJournalEntry>(after, ReferenceEqualityComparer.Instance);
        var released = new HashSet<UndoJournalEntry>(ReferenceEqualityComparer.Instance);
        foreach (var entry in before)
        {
            if (!stillPending.Contains(entry))
            {
                released.Add(entry);
            }
        }

        var keepRecords = new List<UndoEntryRecord>();
        var keepRuntime = new List<UndoJournalEntry>();
        for (var i = 0; i < _runtime.Count; i++)
        {
            if (!released.Contains(_runtime[i]))
            {
                keepRecords.Add(_records[i]);
                keepRuntime.Add(_runtime[i]);
            }
        }

        if (keepRuntime.Count == _runtime.Count)
        {
            // Nada se restauró: la marca de inicio se retira y las entradas quedan pendientes.
            if (_restoreInProgress)
            {
                Write(_records, restoreInProgress: false);
                _restoreInProgress = false;
            }

            return;
        }

        if (keepRecords.Count == 0)
        {
            _store.RemoveSession(SessionId);
        }
        else
        {
            // Si esta escritura falla, el archivo conserva la marca de restauración
            // y no se vuelve a ejecutar al cargar.
            Write(keepRecords, restoreInProgress: false);
        }

        _restoreInProgress = false;
        _records.Clear();
        _records.AddRange(keepRecords);
        _runtime.Clear();
        _runtime.AddRange(keepRuntime);
    }

    /// <summary>
    /// P29-02: marca la sesión en disco como "restauración en curso" ANTES de
    /// aplicar un deshacer que toca alguna de sus entradas. Si no se puede
    /// escribir, lanza y el llamante no debe aplicar nada. Si el deshacer no
    /// llega a confirmarse en disco, el archivo queda marcado y no se ejecuta
    /// de nuevo al cargar.
    /// </summary>
    public void BeginRestore(IEnumerable<UndoJournalEntry> entries)
    {
        ArgumentNullException.ThrowIfNull(entries);

        if (_restoreInProgress || !entries.Any(e => IndexOf(e) >= 0))
        {
            return;
        }

        Write(_records, restoreInProgress: true);
        _restoreInProgress = true;
    }

    private int IndexOf(UndoJournalEntry entry)
    {
        for (var i = 0; i < _runtime.Count; i++)
        {
            if (ReferenceEquals(_runtime[i], entry))
            {
                return i;
            }
        }

        return -1;
    }

    private void Write(IReadOnlyList<UndoEntryRecord> entries, bool restoreInProgress)
    {
        _store.SaveSession(new UndoSessionFile
        {
            SessionId = SessionId,
            CreatedUtc = CreatedUtc,
            RestorePointId = RestorePointId,
            RestoreInProgress = restoreInProgress,
            Entries = entries,
        });
    }
}
