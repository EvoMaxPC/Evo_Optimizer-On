using Evo.Core.System;
using Evo.Engine.Executors;
using Microsoft.Win32;

namespace Evo.Engine.Undo.Persistence;

/// <summary>
/// Forma en disco de una entrada del diario. Una sola forma plana con
/// <see cref="Kind"/> para discriminar; los campos que no aplican a un tipo
/// quedan nulos. El formato se versiona en <see cref="UndoFileEnvelope"/>.
/// </summary>
public sealed record UndoEntryRecord
{
    /// <summary>Registry, RegistryCreateKey, RegistryDeleteKey, Service, Bcd, Task, TaskCreate, Command, Process o Shell.</summary>
    public required string Kind { get; init; }

    public required string CapabilityId { get; init; }

    public required string ActionKey { get; init; }

    public required string Description { get; init; }

    public string? PreviousState { get; init; }

    public string? Hive { get; init; }

    public string? KeyPath { get; init; }

    public string? ValueName { get; init; }

    /// <summary>Tipo de valor previo (nombre de <c>RegistryValueKind</c>) cuando aplica.</summary>
    public string? ValueKind { get; init; }

    public bool ExistedBefore { get; init; }

    public UndoRegistryValueRecord? PreviousValue { get; init; }

    public bool Recursive { get; init; }

    public UndoRegistryKeyRecord? Snapshot { get; init; }

    public string? ServiceName { get; init; }

    public bool StartupTypeChanged { get; init; }

    public string? PreviousStartupType { get; init; }

    public bool StatusChanged { get; init; }

    public string? PreviousStatus { get; init; }

    public string? BcdEntry { get; init; }

    public string? BcdElement { get; init; }

    public string? BcdPreviousValue { get; init; }

    public string? TaskPath { get; init; }

    public string? TaskName { get; init; }

    public bool WasEnabled { get; init; }

    public TaskDefinition? PreviousDefinition { get; init; }
}

/// <summary>Un valor del registro. Solo uno de los campos de dato está informado según el tipo.</summary>
public sealed record UndoRegistryValueRecord
{
    public required string Name { get; init; }

    /// <summary>Nombre de <c>RegistryValueKind</c>: DWord, QWord, String, ExpandString, Binary o MultiString.</summary>
    public required string Kind { get; init; }

    public string? Text { get; init; }

    public long? Number { get; init; }

    public string? Base64 { get; init; }

    public IReadOnlyList<string>? Items { get; init; }
}

/// <summary>Un nodo de una instantánea de subárbol del registro.</summary>
public sealed record UndoRegistryKeyRecord
{
    public required string Path { get; init; }

    public required IReadOnlyList<UndoRegistryValueRecord> Values { get; init; }

    public required IReadOnlyList<UndoRegistryKeyRecord> Children { get; init; }
}

/// <summary>Cabecera versionada del archivo de una sesión.</summary>
public sealed record UndoFileEnvelope
{
    public required string Format { get; init; }

    public required int Version { get; init; }

    public required string SessionId { get; init; }

    public required DateTimeOffset CreatedUtc { get; init; }

    public string? RestorePointId { get; init; }

    /// <summary>P29-02: restauración en curso o sin confirmar. Va dentro del checksum.</summary>
    public bool RestoreInProgress { get; init; }

    /// <summary>SHA-256 (hex) del JSON de <see cref="Entries"/> y de la marca de restauración: detecta corrupción y alteración.</summary>
    public required string PayloadSha256 { get; init; }

    public required IReadOnlyList<UndoEntryRecord> Entries { get; init; }
}

/// <summary>Un dato del diario que no es válido o no se puede representar.</summary>
public sealed class UndoRecordException : Exception
{
    public UndoRecordException()
    {
    }

    public UndoRecordException(string message)
        : base(message)
    {
    }

    public UndoRecordException(string message, Exception inner)
        : base(message, inner)
    {
    }
}

/// <summary>Conversión entre entradas del diario y su forma en disco, con validación al leer.</summary>
public static class UndoEntryMapper
{
    public const string KindRegistry = "Registry";
    public const string KindRegistryCreateKey = "RegistryCreateKey";
    public const string KindRegistryDeleteKey = "RegistryDeleteKey";
    public const string KindService = "Service";
    public const string KindBcd = "Bcd";
    public const string KindTask = "Task";
    public const string KindTaskCreate = "TaskCreate";
    public const string KindCommand = "Command";
    public const string KindProcess = "Process";
    public const string KindShell = "Shell";

    private const int MaxTextLength = 4096;
    private const int MaxSnapshotNodes = 10000;

    /// <summary>Convierte una entrada en registro. Lanza si el tipo o un valor no se puede guardar.</summary>
    public static UndoEntryRecord ToRecord(UndoJournalEntry entry)
    {
        ArgumentNullException.ThrowIfNull(entry);

        var common = new UndoEntryRecord
        {
            Kind = KindOf(entry),
            CapabilityId = entry.CapabilityId,
            ActionKey = entry.ActionKey,
            Description = entry.Description,
            PreviousState = entry.PreviousState,
        };

        switch (entry)
        {
            case RegistryUndoEntry r:
                var effectiveKind = EffectiveKind(r.PreviousValue, r.PreviousKind);
                return common with
                {
                    Hive = r.Hive.ToString(),
                    KeyPath = r.KeyPath,
                    ValueName = r.ValueName,
                    ExistedBefore = r.ExistedBefore,
                    ValueKind = effectiveKind.ToString(),
                    PreviousValue = r.ExistedBefore ? ValueToRecord(r.ValueName, r.PreviousValue, effectiveKind) : null,
                };

            case RegistryCreateKeyUndoEntry c:
                return common with { Hive = c.Hive.ToString(), KeyPath = c.KeyPath };

            case RegistryDeleteKeyUndoEntry d:
                return common with
                {
                    Hive = d.Hive.ToString(),
                    KeyPath = d.KeyPath,
                    Recursive = d.Recursive,
                    ExistedBefore = d.ExistedBefore,
                    Snapshot = NodeToRecord(d.Snapshot.Root),
                };

            case ServiceUndoEntry s:
                return common with
                {
                    ServiceName = s.ServiceName,
                    StartupTypeChanged = s.StartupTypeChanged,
                    PreviousStartupType = s.PreviousStartupType.ToString(),
                    StatusChanged = s.StatusChanged,
                    PreviousStatus = s.PreviousStatus.ToString(),
                };

            case BcdUndoEntry b:
                return common with
                {
                    BcdEntry = b.Entry,
                    BcdElement = b.Element,
                    BcdPreviousValue = b.PreviousValue,
                };

            case TaskUndoEntry t:
                return common with { TaskPath = t.TaskPath, TaskName = t.TaskName, WasEnabled = t.WasEnabled };

            case TaskCreateUndoEntry tc:
                return common with
                {
                    TaskPath = tc.TaskPath,
                    TaskName = tc.TaskName,
                    ExistedBefore = tc.ExistedBefore,
                    WasEnabled = tc.WasEnabled,
                    PreviousDefinition = tc.PreviousDefinition,
                };

            // Comando, proceso y refresco de shell: no tienen inversa. Se guardan
            // para auditoría y el deshacer no ejecuta nada de ellos.
            case CommandUndoEntry:
            case ProcessUndoEntry:
            case ShellUndoEntry:
                return common;

            default:
                throw new UndoRecordException($"Tipo de entrada no soportado por el diario: {entry.GetType().Name}.");
        }
    }

    /// <summary>
    /// Convierte un registro leído de disco en entrada del diario. Valida
    /// todo: tipos, hives, nombres, valores, políticas de BCD y la lista blanca
    /// de comandos para tareas. Lanza <see cref="UndoRecordException"/> si algo no cuadra.
    /// </summary>
    public static UndoJournalEntry FromRecord(UndoEntryRecord record)
    {
        ArgumentNullException.ThrowIfNull(record);
        RequireText(record.CapabilityId, "CapabilityId");
        RequireText(record.ActionKey, "ActionKey");
        RequireText(record.Description, "Description");
        RequireText(record.Kind, "Kind");

        var common = new CommonFields(record.CapabilityId, record.ActionKey, record.Description, record.PreviousState);

        switch (record.Kind)
        {
            case KindRegistry:
            {
                var hive = ParseHive(record.Hive);
                var keyPath = RequireKeyPath(record.KeyPath);
                var valueName = RequireValueName(record.ValueName);
                var kind = ParseEnum<RegistryValueKind>(record.ValueKind, "ValueKind");
                object? value = null;
                if (record.ExistedBefore)
                {
                    if (record.PreviousValue is null)
                    {
                        throw new UndoRecordException($"Registro '{keyPath}\\{valueName}' sin valor previo.");
                    }

                    value = ValueFromRecord(record.PreviousValue, out var recordKind);
                    if (recordKind != kind)
                    {
                        throw new UndoRecordException("El tipo del valor no coincide con ValueKind.");
                    }
                }

                return new RegistryUndoEntry
                {
                    CapabilityId = common.CapabilityId,
                    ActionKey = common.ActionKey,
                    Description = common.Description,
                    PreviousState = common.PreviousState,
                    Hive = hive,
                    KeyPath = keyPath,
                    ValueName = valueName,
                    ExistedBefore = record.ExistedBefore,
                    PreviousValue = value,
                    PreviousKind = kind,
                };
            }

            case KindRegistryCreateKey:
                return new RegistryCreateKeyUndoEntry
                {
                    CapabilityId = common.CapabilityId,
                    ActionKey = common.ActionKey,
                    Description = common.Description,
                    PreviousState = common.PreviousState,
                    Hive = ParseHive(record.Hive),
                    KeyPath = RequireKeyPath(record.KeyPath),
                };

            case KindRegistryDeleteKey:
            {
                if (record.Snapshot is null)
                {
                    throw new UndoRecordException("Borrado de clave sin instantánea.");
                }

                var counter = new int[1];
                var root = NodeFromRecord(record.Snapshot, counter);
                return new RegistryDeleteKeyUndoEntry
                {
                    CapabilityId = common.CapabilityId,
                    ActionKey = common.ActionKey,
                    Description = common.Description,
                    PreviousState = common.PreviousState,
                    Hive = ParseHive(record.Hive),
                    KeyPath = RequireKeyPath(record.KeyPath),
                    Recursive = record.Recursive,
                    ExistedBefore = record.ExistedBefore,
                    Snapshot = new Executors.RegistryKeySnapshot(root),
                };
            }

            case KindService:
                return new ServiceUndoEntry
                {
                    CapabilityId = common.CapabilityId,
                    ActionKey = common.ActionKey,
                    Description = common.Description,
                    PreviousState = common.PreviousState,
                    ServiceName = RequireText(record.ServiceName, "ServiceName"),
                    StartupTypeChanged = record.StartupTypeChanged,
                    PreviousStartupType = ParseEnum<ServiceStartupType>(record.PreviousStartupType, "PreviousStartupType"),
                    StatusChanged = record.StatusChanged,
                    PreviousStatus = ParseEnum<ServiceStatus>(record.PreviousStatus, "PreviousStatus"),
                };

            case KindBcd:
            {
                var entry = RequireText(record.BcdEntry, "BcdEntry");
                var element = RequireText(record.BcdElement, "BcdElement");
                if (!BcdPolicy.IsEntryAllowed(entry) || !BcdPolicy.IsElementAllowed(entry, element))
                {
                    throw new UndoRecordException($"BCD fuera de política: {entry}|{element}.");
                }

                if (record.BcdPreviousValue is not null)
                {
                    RequireShortText(record.BcdPreviousValue, "BcdPreviousValue");
                }

                return new BcdUndoEntry
                {
                    CapabilityId = common.CapabilityId,
                    ActionKey = common.ActionKey,
                    Description = common.Description,
                    PreviousState = common.PreviousState,
                    Entry = entry,
                    Element = element,
                    PreviousValue = record.BcdPreviousValue,
                };
            }

            case KindTask:
                return new TaskUndoEntry
                {
                    CapabilityId = common.CapabilityId,
                    ActionKey = common.ActionKey,
                    Description = common.Description,
                    PreviousState = common.PreviousState,
                    TaskPath = RequireText(record.TaskPath, "TaskPath"),
                    TaskName = RequireText(record.TaskName, "TaskName"),
                    WasEnabled = record.WasEnabled,
                };

            case KindTaskCreate:
            {
                var definition = record.PreviousDefinition;
                if (definition is not null)
                {
                    RequireText(definition.TaskPath, "PreviousDefinition.TaskPath");
                    RequireText(definition.TaskName, "PreviousDefinition.TaskName");
                    RequireShortText(definition.Execute, "PreviousDefinition.Execute");
                    RequireShortText(definition.Arguments, "PreviousDefinition.Arguments");
                    var args = definition.Arguments.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                    if (!Evo.Core.Actions.CommandAllowlist.Default.IsAllowed(definition.Execute, args))
                    {
                        throw new UndoRecordException(
                            $"Tarea '{definition.TaskName}' con comando fuera de la lista blanca.");
                    }
                }

                return new TaskCreateUndoEntry
                {
                    CapabilityId = common.CapabilityId,
                    ActionKey = common.ActionKey,
                    Description = common.Description,
                    PreviousState = common.PreviousState,
                    TaskPath = RequireText(record.TaskPath, "TaskPath"),
                    TaskName = RequireText(record.TaskName, "TaskName"),
                    ExistedBefore = record.ExistedBefore,
                    WasEnabled = record.WasEnabled,
                    PreviousDefinition = definition,
                };
            }

            case KindCommand:
            case KindProcess:
            case KindShell:
                return new PersistedNotReversibleEntry
                {
                    CapabilityId = common.CapabilityId,
                    ActionKey = common.ActionKey,
                    Description = common.Description,
                    PreviousState = common.PreviousState,
                };

            default:
                throw new UndoRecordException($"Tipo de entrada desconocido: '{record.Kind}'.");
        }
    }

    private sealed record CommonFields(string CapabilityId, string ActionKey, string Description, string? PreviousState);

    private static string KindOf(UndoJournalEntry entry) => entry switch
    {
        RegistryUndoEntry => KindRegistry,
        RegistryCreateKeyUndoEntry => KindRegistryCreateKey,
        RegistryDeleteKeyUndoEntry => KindRegistryDeleteKey,
        ServiceUndoEntry => KindService,
        BcdUndoEntry => KindBcd,
        TaskUndoEntry => KindTask,
        TaskCreateUndoEntry => KindTaskCreate,
        CommandUndoEntry => KindCommand,
        ProcessUndoEntry => KindProcess,
        ShellUndoEntry => KindShell,
        _ => throw new UndoRecordException($"Tipo de entrada no soportado por el diario: {entry.GetType().Name}."),
    };

    private static UndoRegistryKeyRecord NodeToRecord(Executors.RegistryKeyNode node) => new()
    {
        Path = node.Path,
        Values = node.Values.Select(v => ValueToRecord(v.Name, v.Value, v.Kind)
            ?? throw new UndoRecordException($"Valor sin dato en '{node.Path}'.")).ToList(),
        Children = node.Children.Select(NodeToRecord).ToList(),
    };

    private static Executors.RegistryKeyNode NodeFromRecord(UndoRegistryKeyRecord node, int[] counter)
    {
        counter[0]++;
        if (counter[0] > MaxSnapshotNodes)
        {
            throw new UndoRecordException("Instantánea demasiado grande.");
        }

        var path = RequireKeyPath(node.Path);
        var values = node.Values.Select(v =>
        {
            var value = ValueFromRecord(v, out var kind);
            return new Executors.RegistryValueSnapshot(RequireValueName(v.Name), value, kind);
        }).ToList();
        var children = node.Children.Select(child => NodeFromRecord(child, counter)).ToList();
        return new Executors.RegistryKeyNode(path, values, children);
    }

    /// <summary>Si el acceso no informó el tipo, se deduce del tipo CLR del valor.</summary>
    private static RegistryValueKind EffectiveKind(object? value, RegistryValueKind kind)
    {
        if (kind != RegistryValueKind.Unknown || value is null)
        {
            return kind;
        }

        return value switch
        {
            int => RegistryValueKind.DWord,
            long => RegistryValueKind.QWord,
            string => RegistryValueKind.String,
            byte[] => RegistryValueKind.Binary,
            string[] => RegistryValueKind.MultiString,
            _ => kind,
        };
    }

    private static UndoRegistryValueRecord? ValueToRecord(string name, object? value, RegistryValueKind kind)
    {
        if (value is null)
        {
            return null;
        }

        switch (kind)
        {
            case RegistryValueKind.DWord when value is int i:
                return new UndoRegistryValueRecord { Name = name, Kind = nameof(RegistryValueKind.DWord), Number = i };
            case RegistryValueKind.QWord when value is long l:
                return new UndoRegistryValueRecord { Name = name, Kind = nameof(RegistryValueKind.QWord), Number = l };
            case RegistryValueKind.String when value is string s:
                return new UndoRegistryValueRecord { Name = name, Kind = nameof(RegistryValueKind.String), Text = s };
            case RegistryValueKind.ExpandString when value is string e:
                return new UndoRegistryValueRecord { Name = name, Kind = nameof(RegistryValueKind.ExpandString), Text = e };
            case RegistryValueKind.Binary when value is byte[] b:
                return new UndoRegistryValueRecord { Name = name, Kind = nameof(RegistryValueKind.Binary), Base64 = Convert.ToBase64String(b) };
            case RegistryValueKind.MultiString when value is string[] m:
                return new UndoRegistryValueRecord { Name = name, Kind = nameof(RegistryValueKind.MultiString), Items = m };
            default:
                throw new UndoRecordException($"Tipo de valor no soportado en el diario: {kind}.");
        }
    }

    private static object ValueFromRecord(UndoRegistryValueRecord record, out RegistryValueKind kind)
    {
        kind = ParseEnum<RegistryValueKind>(record.Kind, "Kind");
        switch (kind)
        {
            case RegistryValueKind.DWord:
                if (record.Number is null || record.Number < int.MinValue || record.Number > int.MaxValue)
                {
                    throw new UndoRecordException("DWORD fuera de rango.");
                }

                return (int)record.Number.Value;
            case RegistryValueKind.QWord:
                return record.Number ?? throw new UndoRecordException("QWORD sin valor.");
            case RegistryValueKind.String:
            case RegistryValueKind.ExpandString:
                return RequireLongText(record.Text, "Text");
            case RegistryValueKind.Binary:
                try
                {
                    return Convert.FromBase64String(record.Base64 ?? throw new UndoRecordException("Binario sin datos."));
                }
                catch (FormatException ex)
                {
                    throw new UndoRecordException($"Binario mal codificado: {ex.Message}");
                }
            case RegistryValueKind.MultiString:
                if (record.Items is null || record.Items.Any(item => item is null))
                {
                    throw new UndoRecordException("MultiString inválido.");
                }

                return record.Items.ToArray();
            default:
                throw new UndoRecordException($"Tipo de valor no permitido: {kind}.");
        }
    }

    private static RegistryHive ParseHive(string? text)
    {
        var hive = ParseEnum<RegistryHive>(text, "Hive");
        if (hive is not (RegistryHive.LocalMachine or RegistryHive.CurrentUser or RegistryHive.Users or RegistryHive.ClassesRoot or RegistryHive.CurrentConfig))
        {
            throw new UndoRecordException($"Hive no permitido: {hive}.");
        }

        return hive;
    }

    private static T ParseEnum<T>(string? text, string field) where T : struct, Enum
    {
        if (string.IsNullOrWhiteSpace(text) || !Enum.TryParse<T>(text, ignoreCase: false, out var value) || !Enum.IsDefined(value))
        {
            throw new UndoRecordException($"Valor no válido en {field}: '{text}'.");
        }

        return value;
    }

    private static string RequireText(string? value, string field)
    {
        if (string.IsNullOrWhiteSpace(value) || value.Length > MaxTextLength || value.Contains('\0'))
        {
            throw new UndoRecordException($"Campo obligatorio no válido: {field}.");
        }

        return value;
    }

    private static void RequireShortText(string value, string field)
    {
        if (value.Length > 512 || value.Contains('\0') || value.Contains('\n') || value.Contains('\r'))
        {
            throw new UndoRecordException($"Texto no válido en {field}.");
        }
    }

    private static string RequireLongText(string? value, string field)
    {
        if (value is null || value.Length > MaxTextLength || value.Contains('\0'))
        {
            throw new UndoRecordException($"Texto no válido en {field}.");
        }

        return value;
    }

    private static string RequireKeyPath(string? value)
    {
        var path = RequireText(value, "KeyPath");
        if (path.StartsWith('\\') || path.Contains("..", StringComparison.Ordinal))
        {
            throw new UndoRecordException($"Ruta de registro no válida: {path}.");
        }

        return path;
    }

    private static string RequireValueName(string? value) =>
        value is null || value.Length > 16383 || value.Contains('\0')
            ? throw new UndoRecordException("Nombre de valor no válido.")
            : value;
}

/// <summary>
/// Entrada leída de disco para acciones sin inversa (comando, proceso, shell).
/// Su deshacer solo informa: nunca ejecuta nada.
/// </summary>
public sealed record PersistedNotReversibleEntry : UndoJournalEntry
{
    public override UndoEntryOutcome Restore(IUndoContext context)
    {
        ArgumentNullException.ThrowIfNull(context);

        return new UndoEntryOutcome
        {
            ActionKey = ActionKey,
            Description = Description,
            Result = UndoRestoreResult.NotReversible,
        };
    }
}
