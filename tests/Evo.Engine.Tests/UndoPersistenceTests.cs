using System.Text;
using Evo.Core.Actions;
using Evo.Core.System;
using Evo.Engine.Execution;
using Evo.Engine.Executors;
using Evo.Engine.Undo;
using Evo.Engine.Undo.Persistence;
using Evo.Testing;
using Microsoft.Win32;
using Xunit;

namespace Evo.Engine.Tests;

/// <summary>Fake en memoria de <see cref="IUndoJournalStore"/> (P29-01). Puede simular fallos de escritura.</summary>
internal sealed class InMemoryUndoJournalStore : IUndoJournalStore
{
    public Dictionary<string, UndoSessionFile> Sessions { get; } = new(StringComparer.Ordinal);

    public bool FailSaves { get; set; }

    public int SaveCount { get; private set; }

    public void SaveSession(UndoSessionFile session)
    {
        if (FailSaves)
        {
            throw new UndoStoreException("fallo simulado de escritura");
        }

        SaveCount++;
        Sessions[session.SessionId] = session;
    }

    public IReadOnlyList<UndoSessionLoadResult> LoadSessions() =>
        Sessions.Values
            .Select(s => new UndoSessionLoadResult { SourceName = s.SessionId + ".json", Session = s })
            .ToList();

    public void RemoveSession(string sessionId) => Sessions.Remove(sessionId);
}

/// <summary>Guarda de carpeta que acepta todo: para probar el almacén real sin ACL de Windows.</summary>
internal sealed class PassThroughFolderGuard : IUndoFolderGuard
{
    public void Secure(string directory) => Directory.CreateDirectory(directory);

    public IReadOnlyList<string> Verify(string path) => [];
}

/// <summary>Pruebas de persistencia del diario de deshacer (P29-01).</summary>
public sealed class UndoPersistenceTests : IDisposable
{
    private const string KeyPath = @"SOFTWARE\Evo\Test";
    private const string ValueName = "Setting";

    private readonly string _root = Path.Combine(Path.GetTempPath(), "evo-undo-tests", Guid.NewGuid().ToString("N"));

    public void Dispose()
    {
        try
        {
            if (Directory.Exists(_root))
            {
                Directory.Delete(_root, recursive: true);
            }
        }
        catch (IOException)
        {
            // Limpieza best-effort de la carpeta temporal.
        }
    }

    private static RegistryAction SetDword(string value) => new()
    {
        Order = 1,
        Description = "set Setting",
        Hive = RegistryHiveKind.LocalMachine,
        KeyPath = KeyPath,
        ValueName = ValueName,
        Operation = RegistryOperation.Set,
        ValueType = RegistryValueType.DWord,
        Value = value,
    };

    private static RegistryUndoEntry PreviousDword(int previous) => new()
    {
        CapabilityId = "TEST-PERSIST",
        ActionKey = "Registry:1:test",
        Description = "set Setting",
        PreviousState = previous.ToString(),
        Hive = RegistryHive.LocalMachine,
        KeyPath = KeyPath,
        ValueName = ValueName,
        ExistedBefore = true,
        PreviousValue = previous,
        PreviousKind = RegistryValueKind.DWord,
    };

    private static ActionContext Context(FakeRegistryAccessor registry, UndoJournal journal, ExecutionMode mode) => new()
    {
        Registry = registry,
        Services = new FakeServiceAccessor(),
        Tasks = new FakeTaskAccessor(),
        Processes = new FakeProcessAccessor(),
        Commands = new FakeCommandRunner(),
        Mode = mode,
        Journal = journal,
        CapabilityId = "TEST-PERSIST",
    };

    private static UndoContext UndoContextFor(FakeRegistryAccessor registry, bool dryRun = false) =>
        new(registry, new FakeServiceAccessor(), new FakeTaskAccessor(), new FakeProcessAccessor(), new FakeCommandRunner(), dryRun);

    private string SessionFile(string sessionId) => Path.Combine(_root, sessionId + ".json");

    [Fact]
    public async Task Reinicio_simulado_deshace_el_cambio_guardado_por_la_instancia_anterior()
    {
        var registry = new FakeRegistryAccessor().Seed(RegistryHive.LocalMachine, KeyPath, ValueName, 5);

        // Primera instancia de la app: guarda la entrada ANTES de cambiar el valor.
        var firstStore = new FileUndoJournalStore(_root, new PassThroughFolderGuard());
        var recorder = new UndoSessionRecorder(firstStore, "session-a", DateTimeOffset.UtcNow, null);
        var journal = new UndoJournal { Recorder = recorder };
        journal.Add(PreviousDword(5));
        registry.SetValue(RegistryHive.LocalMachine, KeyPath, ValueName, 99, RegistryValueKind.DWord);
        Assert.True(File.Exists(SessionFile("session-a")));

        // "Reinicio": nueva instancia del almacén y del servicio, sin memoria compartida.
        var secondStore = new FileUndoJournalStore(_root, new PassThroughFolderGuard());
        var service = new UndoSessionService(secondStore);
        var views = service.Inspect();

        Assert.Single(views);
        Assert.Null(views[0].Error);
        Assert.NotNull(views[0].Prepared);

        var report = await service.RollbackAsync(views[0].Prepared!, UndoContextFor(registry));

        Assert.True(report.Success);
        Assert.Equal(1, report.Count);
        Assert.Equal(5, registry.GetValue(RegistryHive.LocalMachine, KeyPath, ValueName));
        Assert.False(File.Exists(SessionFile("session-a")));
    }

    [Fact]
    public async Task Fallo_de_escritura_no_aplica_el_cambio()
    {
        var registry = new FakeRegistryAccessor().Seed(RegistryHive.LocalMachine, KeyPath, ValueName, 5);
        var store = new InMemoryUndoJournalStore { FailSaves = true };
        var journal = new UndoJournal { Recorder = new UndoSessionRecorder(store, "session-f", DateTimeOffset.UtcNow, null) };
        var executor = new RegistryActionExecutor();

        await Assert.ThrowsAsync<UndoStoreException>(() =>
            executor.ExecuteAsync(SetDword("42"), Context(registry, journal, ExecutionMode.Execute)));

        Assert.Equal(5, registry.GetValue(RegistryHive.LocalMachine, KeyPath, ValueName));
        Assert.Equal(0, journal.Count);
        Assert.Empty(store.Sessions);
    }

    [Fact]
    public void Archivo_danado_no_se_ejecuta_y_se_informa()
    {
        var registry = new FakeRegistryAccessor().Seed(RegistryHive.LocalMachine, KeyPath, ValueName, 99);
        var store = new FileUndoJournalStore(_root, new PassThroughFolderGuard());
        var recorder = new UndoSessionRecorder(store, "session-d", DateTimeOffset.UtcNow, null);
        recorder.Record(PreviousDword(5));

        File.WriteAllText(SessionFile("session-d"), "{ esto no es json");

        var views = new UndoSessionService(store).Inspect();

        Assert.Single(views);
        Assert.Null(views[0].Prepared);
        Assert.NotNull(views[0].Error);
        Assert.Equal(99, registry.GetValue(RegistryHive.LocalMachine, KeyPath, ValueName));
    }

    [Fact]
    public void Archivo_alterado_falla_la_comprobacion_de_checksum()
    {
        var store = new FileUndoJournalStore(_root, new PassThroughFolderGuard());
        var recorder = new UndoSessionRecorder(store, "session-t", DateTimeOffset.UtcNow, null);
        recorder.Record(PreviousDword(5));

        var text = File.ReadAllText(SessionFile("session-t"), Encoding.UTF8);
        var tampered = text.Replace("\"Number\": 5", "\"Number\": 7", StringComparison.Ordinal);
        Assert.NotEqual(text, tampered);
        File.WriteAllText(SessionFile("session-t"), tampered, Encoding.UTF8);

        var views = new UndoSessionService(store).Inspect();

        Assert.Single(views);
        Assert.Null(views[0].Prepared);
        Assert.Contains("checksum", views[0].Error, StringComparison.Ordinal);
    }

    [Fact]
    public void Comando_fuera_de_la_lista_blanca_en_disco_se_rechaza()
    {
        var store = new InMemoryUndoJournalStore();
        var record = new UndoEntryRecord
        {
            Kind = UndoEntryMapper.KindTaskCreate,
            CapabilityId = "TEST-PERSIST",
            ActionKey = "TaskCreate:1:test",
            Description = "crear tarea",
            TaskPath = @"\Evo",
            TaskName = "Maliciosa",
            ExistedBefore = false,
            WasEnabled = true,
            PreviousDefinition = new TaskDefinition
            {
                TaskPath = @"\Evo",
                TaskName = "Maliciosa",
                Execute = "cmd.exe",
                Arguments = "/c calc",
                Trigger = "Logon",
                UserId = "SYSTEM",
                RunLevel = "Highest",
            },
        };
        store.SaveSession(new UndoSessionFile
        {
            SessionId = "session-c",
            CreatedUtc = DateTimeOffset.UtcNow,
            Entries = [record],
        });

        var views = new UndoSessionService(store).Inspect();

        Assert.Single(views);
        Assert.Null(views[0].Prepared);
        Assert.Contains("lista blanca", views[0].Error, StringComparison.Ordinal);
    }

    [Fact]
    public async Task DryRun_no_escribe_ni_restaura_nada()
    {
        var registry = new FakeRegistryAccessor().Seed(RegistryHive.LocalMachine, KeyPath, ValueName, 99);
        var store = new InMemoryUndoJournalStore();
        var recorder = new UndoSessionRecorder(store, "session-r", DateTimeOffset.UtcNow, null);
        recorder.Record(PreviousDword(5));
        var savesBefore = store.SaveCount;

        var service = new UndoSessionService(store);
        var views = service.Inspect();
        var report = await service.RollbackAsync(views[0].Prepared!, UndoContextFor(registry, dryRun: true));

        Assert.Equal(0, report.Count);
        Assert.Equal(savesBefore, store.SaveCount);
        Assert.Single(store.Sessions);
        Assert.Equal(99, registry.GetValue(RegistryHive.LocalMachine, KeyPath, ValueName));
    }

    [Fact]
    public async Task DryRun_del_ejecutor_no_registra_en_disco()
    {
        var registry = new FakeRegistryAccessor().Seed(RegistryHive.LocalMachine, KeyPath, ValueName, 5);
        var store = new InMemoryUndoJournalStore();
        // En DryRun el coordinador no crea registro: el diario no tiene gancho.
        var journal = new UndoJournal();

        await new RegistryActionExecutor().ExecuteAsync(SetDword("42"), Context(registry, journal, ExecutionMode.DryRun));

        Assert.Equal(0, store.SaveCount);
        Assert.Equal(0, journal.Count);
        Assert.Equal(5, registry.GetValue(RegistryHive.LocalMachine, KeyPath, ValueName));
    }

    [Fact]
    public void Carpeta_protegida_solo_es_verificable_en_windows()
    {
        if (!OperatingSystem.IsWindows())
        {
            return;
        }

        var guard = new WindowsUndoFolderGuard();
        guard.Secure(_root);

        Assert.Empty(guard.Verify(_root));
    }
}
