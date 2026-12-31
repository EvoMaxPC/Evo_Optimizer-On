using System.Diagnostics;
using System.Security.AccessControl;
using System.Security.Principal;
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

/// <summary>
/// Fake de <see cref="IUndoJournalStore"/> (P29-02) que falla a partir de la escritura
/// número <see cref="FailFromSave"/> y/o al borrar una sesión si <see cref="FailRemove"/>.
/// </summary>
internal sealed class FailFromSaveStore : IUndoJournalStore
{
    private readonly InMemoryUndoJournalStore _inner = new();
    private int _saves;

    public int FailFromSave { get; init; }

    public bool FailRemove { get; init; }

    public InMemoryUndoJournalStore Inner => _inner;

    public void SaveSession(UndoSessionFile session)
    {
        _saves++;
        if (FailFromSave > 0 && _saves >= FailFromSave)
        {
            throw new UndoStoreException("fallo simulado de escritura");
        }

        _inner.SaveSession(session);
    }

    public IReadOnlyList<UndoSessionLoadResult> LoadSessions() => _inner.LoadSessions();

    public void RemoveSession(string sessionId)
    {
        if (FailRemove)
        {
            throw new UndoStoreException("fallo simulado al borrar");
        }

        _inner.RemoveSession(sessionId);
    }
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

    // ---------------------------------------------------------------------
    // P29-02: auditoría de seguridad del diario de deshacer.
    // ---------------------------------------------------------------------

    [Fact]
    public void P29_02_Carpeta_raiz_creada_por_usuario_sin_privilegios_no_se_usa()
    {
        // Punto 1: %ProgramData%\Evo creada antes con escritura para Usuarios.
        if (!OperatingSystem.IsWindows())
        {
            return;
        }

        var evoRoot = Path.Combine(_root, "Evo");
        Directory.CreateDirectory(evoRoot);
        var info = new DirectoryInfo(evoRoot);
        var rootSecurity = info.GetAccessControl();
        rootSecurity.AddAccessRule(new FileSystemAccessRule(
            new SecurityIdentifier(WellKnownSidType.BuiltinUsersSid, null), FileSystemRights.Modify,
            InheritanceFlags.ContainerInherit | InheritanceFlags.ObjectInherit,
            PropagationFlags.None, AccessControlType.Allow));
        info.SetAccessControl(rootSecurity);

        var undoDir = Path.Combine(evoRoot, "undo");
        var store = new FileUndoJournalStore(undoDir, new WindowsUndoFolderGuard(evoRoot));
        var recorder = new UndoSessionRecorder(store, "session-p1", DateTimeOffset.UtcNow, null);

        Assert.Throws<UndoStoreException>(() => recorder.Record(PreviousDword(5)));
        Assert.False(Directory.Exists(undoDir));
    }

    [Fact]
    public void P29_02_Junction_en_la_carpeta_del_diario_no_se_usa()
    {
        // Punto 2: la carpeta del diario es un junction hacia otro sitio.
        if (!OperatingSystem.IsWindows())
        {
            return;
        }

        var target = Path.Combine(_root, "destino");
        Directory.CreateDirectory(target);
        var link = Path.Combine(_root, "enlace");
        var psi = new ProcessStartInfo("cmd.exe", $"/c mklink /J \"{link}\" \"{target}\"")
        {
            UseShellExecute = false,
            CreateNoWindow = true,
        };

        try
        {
            using var proc = Process.Start(psi) ?? throw new InvalidOperationException("no se pudo iniciar mklink");
            proc.WaitForExit();
            Assert.Equal(0, proc.ExitCode);

            var guard = new WindowsUndoFolderGuard(Path.Combine(_root, "Evo"));
            Assert.Contains(guard.Verify(link), p => p.Contains("junction", StringComparison.Ordinal));

            var loaded = new FileUndoJournalStore(link, guard).LoadSessions();
            Assert.Single(loaded);
            Assert.Null(loaded[0].Session);
            Assert.NotNull(loaded[0].Error);
        }
        finally
        {
            // Quita solo el enlace; el destino no se toca.
            if (Directory.Exists(link))
            {
                Directory.Delete(link);
            }
        }
    }

    [Fact]
    public void P29_02_Archivo_propio_se_carga_con_la_guarda_real()
    {
        // Regresión: un archivo creado dentro de la carpeta protegida hereda sus reglas
        // y debe poder cargarse. Antes se rechazaba por "herencia no cortada".
        if (!OperatingSystem.IsWindows())
        {
            return;
        }

        var dir = Path.Combine(_root, "undo-real");
        var guard = new WindowsUndoFolderGuard(Path.Combine(_root, "Evo"));
        var store = new FileUndoJournalStore(dir, guard);
        var recorder = new UndoSessionRecorder(store, "session-real", DateTimeOffset.UtcNow, null);
        recorder.Record(PreviousDword(5));

        var loaded = store.LoadSessions();

        Assert.Single(loaded);
        Assert.Null(loaded[0].Error);
        Assert.NotNull(loaded[0].Session);
    }

    [Fact]
    public void P29_02_Archivo_con_permisos_ajenos_no_se_carga()
    {
        // Punto 3: un archivo ya existente con escritura para Usuarios no se ejecuta.
        if (!OperatingSystem.IsWindows())
        {
            return;
        }

        var dir = Path.Combine(_root, "undo-ajeno");
        var guard = new WindowsUndoFolderGuard(Path.Combine(_root, "Evo"));
        var store = new FileUndoJournalStore(dir, guard);
        var recorder = new UndoSessionRecorder(store, "session-ajeno", DateTimeOffset.UtcNow, null);
        recorder.Record(PreviousDword(5));

        var path = Path.Combine(dir, "session-ajeno.json");
        var fileInfo = new FileInfo(path);
        var fileSecurity = fileInfo.GetAccessControl();
        fileSecurity.AddAccessRule(new FileSystemAccessRule(new SecurityIdentifier(WellKnownSidType.BuiltinUsersSid, null), FileSystemRights.Modify, AccessControlType.Allow));
        fileInfo.SetAccessControl(fileSecurity);

        var loaded = store.LoadSessions();

        Assert.Single(loaded);
        Assert.Null(loaded[0].Session);
        Assert.NotNull(loaded[0].Error);
    }

    [Fact]
    public void P29_02_Archivo_existente_con_permisos_ajenos_no_se_sobrescribe()
    {
        // Punto 3 (escritura): no se reemplaza un archivo de sesión con permisos ajenos.
        if (!OperatingSystem.IsWindows())
        {
            return;
        }

        var dir = Path.Combine(_root, "undo-sobre");
        var guard = new WindowsUndoFolderGuard(Path.Combine(_root, "Evo"));
        var store = new FileUndoJournalStore(dir, guard);
        var recorder = new UndoSessionRecorder(store, "session-sobre", DateTimeOffset.UtcNow, null);
        recorder.Record(PreviousDword(5));

        var path = Path.Combine(dir, "session-sobre.json");
        var fileInfo = new FileInfo(path);
        var fileSecurity = fileInfo.GetAccessControl();
        fileSecurity.AddAccessRule(new FileSystemAccessRule(new SecurityIdentifier(WellKnownSidType.BuiltinUsersSid, null), FileSystemRights.Modify, AccessControlType.Allow));
        fileInfo.SetAccessControl(fileSecurity);

        var session = new UndoSessionFile
        {
            SessionId = "session-sobre",
            CreatedUtc = DateTimeOffset.UtcNow,
            Entries = [UndoEntryMapper.ToRecord(PreviousDword(7))],
        };

        Assert.Throws<UndoStoreException>(() => store.SaveSession(session));
    }

    [Fact]
    public void P29_02_Objetivo_fuera_del_catalogo_no_se_ejecuta()
    {
        // Punto 4: un archivo alterado (con checksum recalculado) pide tocar un registro,
        // un servicio o una tarea que ninguna capacidad del catálogo modifica.
        var catalog = new CapabilityAction[]
        {
            new RegistryAction
            {
                Order = 1,
                Hive = RegistryHiveKind.LocalMachine,
                KeyPath = "SOFTWARE\\Evo\\Permitida",
                ValueName = ValueName,
                Operation = RegistryOperation.Set,
            },
        };

        var store = new FileUndoJournalStore(_root, new PassThroughFolderGuard());
        var now = DateTimeOffset.UtcNow;

        // Permitido: el registro sí aparece en el catálogo.
        store.SaveSession(new UndoSessionFile
        {
            SessionId = "session-ok",
            CreatedUtc = now,
            Entries = [UndoEntryMapper.ToRecord(PreviousDword(5) with { KeyPath = "SOFTWARE\\Evo\\Permitida" })],
        });

        // Fuera del catálogo: registro, servicio y tarea.
        store.SaveSession(new UndoSessionFile
        {
            SessionId = "session-reg",
            CreatedUtc = now,
            Entries = [UndoEntryMapper.ToRecord(PreviousDword(5))],
        });
        store.SaveSession(new UndoSessionFile
        {
            SessionId = "session-svc",
            CreatedUtc = now,
            Entries = [new UndoEntryRecord
            {
                Kind = UndoEntryMapper.KindService,
                CapabilityId = "TEST-PERSIST",
                ActionKey = "Service:1:test",
                Description = "servicio ajeno",
                ServiceName = "Spooler",
            }],
        });
        store.SaveSession(new UndoSessionFile
        {
            SessionId = "session-task",
            CreatedUtc = now,
            Entries = [new UndoEntryRecord
            {
                Kind = UndoEntryMapper.KindTask,
                CapabilityId = "TEST-PERSIST",
                ActionKey = "Task:1:test",
                Description = "tarea ajena",
                TaskPath = @"\Evo",
                TaskName = "Ajena",
                WasEnabled = true,
            }],
        });

        var views = new UndoSessionService(store, catalog).Inspect();

        var ok = Assert.Single(views, v => v.SessionId == "session-ok");
        Assert.NotNull(ok.Prepared);
        Assert.Null(ok.Error);

        foreach (var id in new[] { "session-reg", "session-svc", "session-task" })
        {
            var view = Assert.Single(views, v => v.SessionId == id);
            Assert.Null(view.Prepared);
            Assert.Contains("catálogo", view.Error, StringComparison.Ordinal);
        }
    }

    [Fact]
    public async Task P29_02_Fallo_al_marcar_la_sesion_no_aplica_el_deshacer()
    {
        // Punto 5 (antes de aplicar): si la marca de restauración no se guarda, no se toca el sistema.
        var registry = new FakeRegistryAccessor().Seed(RegistryHive.LocalMachine, KeyPath, ValueName, 99);
        var store = new FailFromSaveStore { FailFromSave = 2 };
        var recorder = new UndoSessionRecorder(store, "session-marca", DateTimeOffset.UtcNow, null);
        recorder.Record(PreviousDword(5));

        var service = new UndoSessionService(store);
        var view = Assert.Single(service.Inspect());

        await Assert.ThrowsAsync<UndoStoreException>(() =>
            service.RollbackAsync(view.Prepared!, UndoContextFor(registry)));

        Assert.Equal(99, registry.GetValue(RegistryHive.LocalMachine, KeyPath, ValueName));
        // La marca nunca llegó a escribirse: la sesión sigue siendo válida y ejecutable.
        var after = Assert.Single(service.Inspect());
        Assert.NotNull(after.Prepared);
        Assert.Null(after.Error);
    }

    [Fact]
    public async Task P29_02_Fallo_al_actualizar_el_diario_no_permite_deshacer_dos_veces()
    {
        // Punto 5: se deshace bien, pero no se puede borrar la sesión del disco.
        // La sesión queda marcada: al cargar no se vuelve a ejecutar y se informa.
        var registry = new FakeRegistryAccessor().Seed(RegistryHive.LocalMachine, KeyPath, ValueName, 99);
        var store = new FailFromSaveStore { FailRemove = true };
        var recorder = new UndoSessionRecorder(store, "session-doble", DateTimeOffset.UtcNow, null);
        recorder.Record(PreviousDword(5));

        var service = new UndoSessionService(store);
        var view = Assert.Single(service.Inspect());

        await Assert.ThrowsAsync<UndoStoreException>(() =>
            service.RollbackAsync(view.Prepared!, UndoContextFor(registry)));

        // El deshacer sí se aplicó...
        Assert.Equal(5, registry.GetValue(RegistryHive.LocalMachine, KeyPath, ValueName));

        // ...pero la sesión no se vuelve a ejecutar al cargar, y el motivo se informa.
        var again = Assert.Single(service.Inspect());
        Assert.Null(again.Prepared);
        Assert.Contains("interrumpida", again.Error, StringComparison.Ordinal);
    }
}
