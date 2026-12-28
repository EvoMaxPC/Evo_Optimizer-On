using System.Runtime.InteropServices;
using Evo.Core.System;

namespace Evo.Windows;

/// <summary>
/// Acceso real a Tareas programadas de Windows mediante Task Scheduler 2.0 (COM).
/// Implementa <see cref="ITaskAccessor"/> sin dependencias externas: usa late-binding
/// COM (Schedule.Service) para no requerir interop compilado ni NuGet.
/// Si no se está en Windows, lanza <see cref="PlatformNotSupportedException"/> (fail-closed).
/// </summary>
public sealed class WindowsTaskAccessor : ITaskAccessor
{
    private const int TASK_CREATE_OR_UPDATE = 6;
    private const int TASK_LOGON_INTERACTIVE_TOKEN = 3;
    private const int TASK_RUNLEVEL_LUA = 0;
    private const int TASK_RUNLEVEL_HIGHEST = 1;

    public bool Exists(string taskPath, string taskName)
    {
        EnsureWindows();
        var (folderPath, name) = Split(taskPath, taskName);
        try
        {
            var service = CreateService();
            dynamic folder = service.GetFolder(folderPath);
            try
            {
                dynamic task = folder.GetTask(name);
                return task != null;
            }
            catch (COMException ex) when (IsNotFound(ex))
            {
                return false;
            }
        }
        catch (COMException ex) when (IsNotFound(ex))
        {
            return false;
        }
    }

    public bool IsTaskEnabled(string taskPath, string taskName)
    {
        EnsureWindows();
        var (folderPath, name) = Split(taskPath, taskName);
        var service = CreateService();
        dynamic folder = service.GetFolder(folderPath);
        dynamic task = folder.GetTask(name);
        return (bool)task.Enabled;
    }

    public void EnableTask(string taskPath, string taskName) => SetEnabled(taskPath, taskName, true);

    public void DisableTask(string taskPath, string taskName) => SetEnabled(taskPath, taskName, false);

    private void SetEnabled(string taskPath, string taskName, bool enabled)
    {
        EnsureWindows();
        var (folderPath, name) = Split(taskPath, taskName);
        var service = CreateService();
        dynamic folder = service.GetFolder(folderPath);
        dynamic task = folder.GetTask(name);
        task.Enabled = enabled;
        // Registrar para persistir el cambio (sin credenciales, usa token interactivo)
        // Algunos sistemas requieren RegisterTaskDefinition con la definición existente.
        try
        {
            dynamic definition = task.Definition;
            folder.RegisterTaskDefinition(name, definition, TASK_CREATE_OR_UPDATE, null, null, TASK_LOGON_INTERACTIVE_TOKEN);
        }
        catch
        {
            // Fallback: si Register falla, al menos se intentó set Enabled
        }
    }

    public void CreateTask(TaskDefinition definition)
    {
        EnsureWindows();
        ArgumentNullException.ThrowIfNull(definition);
        var (folderPath, _) = Split(definition.TaskPath, definition.TaskName);
        var service = CreateService();
        dynamic folder = service.GetFolder(folderPath);

        // Crear definición
        dynamic taskDef = service.NewTask(0);
        taskDef.RegistrationInfo.Description = definition.Description ?? string.Empty;
        taskDef.RegistrationInfo.Author = "EVO Optimizer-On";

        // Principal
        dynamic principal = taskDef.Principal;
        principal.UserId = definition.UserId;
        principal.RunLevel = definition.RunLevel.Equals("Highest", StringComparison.OrdinalIgnoreCase)
            ? TASK_RUNLEVEL_HIGHEST
            : TASK_RUNLEVEL_LUA;
        principal.LogonType = TASK_LOGON_INTERACTIVE_TOKEN;

        // Trigger
        dynamic triggers = taskDef.Triggers;
        if (definition.Trigger.Equals("Daily", StringComparison.OrdinalIgnoreCase))
        {
            dynamic trig = triggers.Create(2); // TASK_TRIGGER_DAILY = 2
            trig.DaysInterval = 1;
            // StartBoundary en formato ISO 8601: 2025-01-01T08:00:00
            var today = DateTime.Today;
            var parts = definition.TriggerAt?.Split(':');
            if (parts != null && parts.Length == 2 && int.TryParse(parts[0], out var h) && int.TryParse(parts[1], out var m))
            {
                today = today.AddHours(h).AddMinutes(m);
            }
            else
            {
                today = today.AddHours(9);
            }
            trig.StartBoundary = today.ToString("yyyy-MM-ddTHH:mm:ss");
            trig.Enabled = true;
        }
        else if (definition.Trigger.Equals("OnLogon", StringComparison.OrdinalIgnoreCase))
        {
            dynamic trig = triggers.Create(9); // TASK_TRIGGER_LOGON = 9
            trig.Enabled = true;
        }
        else
        {
            throw new NotSupportedException($"Trigger '{definition.Trigger}' no soportado. Solo Daily y OnLogon.");
        }

        // Acción Exec
        dynamic actions = taskDef.Actions;
        dynamic exec = actions.Create(0); // TASK_ACTION_EXEC = 0
        exec.Path = definition.Execute;
        exec.Arguments = definition.Arguments ?? string.Empty;

        // Registrar
        folder.RegisterTaskDefinition(
            definition.TaskName,
            taskDef,
            TASK_CREATE_OR_UPDATE,
            definition.UserId,
            null,
            TASK_LOGON_INTERACTIVE_TOKEN);
    }

    public bool DeleteTask(string taskPath, string taskName)
    {
        EnsureWindows();
        var (folderPath, name) = Split(taskPath, taskName);
        try
        {
            var service = CreateService();
            dynamic folder = service.GetFolder(folderPath);
            folder.DeleteTask(name, 0);
            return true;
        }
        catch (COMException ex) when (IsNotFound(ex))
        {
            return false;
        }
    }

    public TaskDefinition? GetDefinition(string taskPath, string taskName)
    {
        EnsureWindows();
        var (folderPath, name) = Split(taskPath, taskName);
        try
        {
            var service = CreateService();
            dynamic folder = service.GetFolder(folderPath);
            dynamic task = folder.GetTask(name);
            dynamic def = task.Definition;
            dynamic regInfo = def.RegistrationInfo;
            dynamic principal = def.Principal;
            dynamic actions = def.Actions;
            string execute = string.Empty;
            string arguments = string.Empty;
            if (actions.Count > 0)
            {
                dynamic act = actions[1];
                try { execute = (string)act.Path; } catch { }
                try { arguments = (string)act.Arguments; } catch { }
            }
            dynamic triggers = def.Triggers;
            string trigger = "OnLogon";
            string? triggerAt = null;
            if (triggers.Count > 0)
            {
                dynamic trig = triggers[1];
                try
                {
                    int type = (int)trig.Type;
                    if (type == 2) // Daily
                    {
                        trigger = "Daily";
                        string boundary = (string)trig.StartBoundary;
                        if (DateTime.TryParse(boundary, out var dt))
                            triggerAt = dt.ToString("HH:mm");
                    }
                    else if (type == 9) // Logon
                    {
                        trigger = "OnLogon";
                    }
                }
                catch { }
            }
            string userId = string.Empty;
            try { userId = (string)principal.UserId; } catch { userId = "SYSTEM"; }
            string runLevel = "Limited";
            try
            {
                int rl = (int)principal.RunLevel;
                runLevel = rl == TASK_RUNLEVEL_HIGHEST ? "Highest" : "Limited";
            }
            catch { }
            string description = string.Empty;
            try { description = (string)regInfo.Description; } catch { }

            return new TaskDefinition
            {
                TaskPath = taskPath,
                TaskName = taskName,
                Execute = execute,
                Arguments = arguments,
                Trigger = trigger,
                TriggerAt = triggerAt,
                UserId = userId,
                RunLevel = runLevel,
                Description = description,
            };
        }
        catch (COMException ex) when (IsNotFound(ex))
        {
            return null;
        }
    }

    private static dynamic CreateService()
    {
        var type = Type.GetTypeFromProgID("Schedule.Service");
        if (type is null)
            throw new PlatformNotSupportedException("Task Scheduler COM no disponible en este sistema.");
        dynamic service = Activator.CreateInstance(type)!;
        service.Connect();
        return service;
    }

    private static void EnsureWindows()
    {
        if (!RuntimeInformation.IsOSPlatform(OSPlatform.Windows))
            throw new PlatformNotSupportedException("Tareas programadas solo disponibles en Windows.");
    }

    private static (string folderPath, string name) Split(string taskPath, string taskName)
    {
        // Normalizar: TaskPath debe ser carpeta (ej "\" , "\Microsoft\Windows\Foo\")
        var folder = taskPath;
        if (string.IsNullOrWhiteSpace(folder))
            folder = "\\";
        if (!folder.StartsWith("\\"))
            folder = "\\" + folder;
        // Asegurar que no termina con doble barra salvo raíz
        if (folder.Length > 1 && folder.EndsWith("\\"))
            folder = folder.TrimEnd('\\');
        if (folder == string.Empty)
            folder = "\\";
        return (folder, taskName);
    }

    private static bool IsNotFound(COMException ex)
    {
        // 0x80070002 FILE_NOT_FOUND, 0x800710D2 ERROR_NOT_FOUND
        return ex.HResult == unchecked((int)0x80070002) || ex.HResult == unchecked((int)0x800710D2);
    }
}
