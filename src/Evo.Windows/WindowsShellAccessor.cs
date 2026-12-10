using System.Diagnostics;
using System.Runtime.InteropServices;
using Evo.Core.System;

namespace Evo.Windows;

/// <summary>Acceso real al shell de Windows.</summary>
public sealed class WindowsShellAccessor : IShellAccessor
{
    public bool IsElevated
    {
        get
        {
            try
            {
                using var identity = System.Security.Principal.WindowsIdentity.GetCurrent();
                var principal = new System.Security.Principal.WindowsPrincipal(identity);
                return principal.IsInRole(System.Security.Principal.WindowsBuiltInRole.Administrator);
            }
            catch
            {
                return false;
            }
        }
    }

    public int CurrentSessionId
    {
        get
        {
            using var process = Process.GetCurrentProcess();
            return process.SessionId;
        }
    }

    public ShellStopOutcome StopProcess(string processName, int sessionId, TimeSpan waitForExit)
    {
        var processes = Process.GetProcessesByName(processName);
        var filtered = new List<Process>();
        foreach (var p in processes)
        {
            try
            {
                if (p.SessionId == sessionId)
                {
                    filtered.Add(p);
                }
                else
                {
                    p.Dispose();
                }
            }
            catch
            {
                p.Dispose();
            }
        }

        if (filtered.Count == 0)
        {
            return ShellStopOutcome.NotRunning;
        }

        var waitMs = (int)waitForExit.TotalMilliseconds;
        try
        {
            foreach (var proc in filtered)
            {
                try
                {
                    proc.Kill();
                }
                catch (InvalidOperationException)
                {
                    // Ya terminó entre el listado y el Kill
                }
            }

            foreach (var proc in filtered)
            {
                try
                {
                    if (!proc.WaitForExit(waitMs))
                    {
                        return ShellStopOutcome.DidNotStop;
                    }

                    if (!proc.HasExited)
                    {
                        return ShellStopOutcome.DidNotStop;
                    }
                }
                catch (InvalidOperationException)
                {
                    // Ya terminó
                }
            }

            return ShellStopOutcome.Stopped;
        }
        finally
        {
            foreach (var proc in filtered)
            {
                proc.Dispose();
            }
        }
    }

    public bool WaitForShell(int sessionId, TimeSpan timeout)
    {
        var deadline = timeout == TimeSpan.Zero ? DateTime.UtcNow : DateTime.UtcNow + timeout;
        do
        {
            var hwnd = NativeMethods.GetShellWindow();
            if (hwnd != IntPtr.Zero)
            {
                uint pid = 0;
                NativeMethods.GetWindowThreadProcessId(hwnd, out pid);
                if (pid != 0 && pid <= int.MaxValue)
                {
                    Process? process = null;
                    try
                    {
                        process = Process.GetProcessById((int)pid);
                        if (string.Equals(process.ProcessName, "explorer", StringComparison.OrdinalIgnoreCase) &&
                            process.SessionId == sessionId)
                        {
                            return true;
                        }
                    }
                    catch (ArgumentException)
                    {
                        // Aún no
                    }
                    catch (InvalidOperationException)
                    {
                        // Aún no
                    }
                    finally
                    {
                        process?.Dispose();
                    }
                }
            }

            if (timeout == TimeSpan.Zero)
            {
                return false;
            }

            Thread.Sleep(100);
        } while (DateTime.UtcNow < deadline);

        return false;
    }

    public void StartExplorer(int sessionId)
    {
        var windowsDir = Environment.GetFolderPath(Environment.SpecialFolder.Windows);
        var ruta = Path.Combine(windowsDir, "explorer.exe");
        if (!File.Exists(ruta))
        {
            throw new FileNotFoundException($"No se encontró explorer.exe en '{ruta}'.", ruta);
        }

        var psi = new ProcessStartInfo(ruta)
        {
            UseShellExecute = false,
            WorkingDirectory = windowsDir,
        };

        using var process = Process.Start(psi);
        if (process is not null)
        {
            process.Dispose();
        }
    }

    private static class NativeMethods
    {
        [DllImport("user32.dll")]
        [DefaultDllImportSearchPaths(DllImportSearchPath.System32)]
        public static extern IntPtr GetShellWindow();

        [DllImport("user32.dll")]
        [DefaultDllImportSearchPaths(DllImportSearchPath.System32)]
        public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
    }
}
