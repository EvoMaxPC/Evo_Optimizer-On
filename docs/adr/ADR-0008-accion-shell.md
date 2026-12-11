# ADR-0008 — Acción shell (ShellRefresh y ExplorerRefresh)

- **Estado**: Aceptado (etapa 17)
- **Decide**: añadir la acción `shell` como acción cerrada con política fija (`ShellRefresh` y `ExplorerRefresh`), puerto `IShellAccessor`, fail-closed si falta el accesor, `DryRun` sin mutación y diario `NotReversible`
- **Contexto de código**: `src/Evo.Core/Actions/ConcreteActions.cs` (`ShellAction`, `ActionKind.Shell = 9`, `JsonPropertyName("operation")`), `src/Evo.Core/System/ShellPolicy.cs` (tabla `ShellRefresh → [ShellExperienceHost, explorer]` y `ExplorerRefresh → [explorer]`, `StopWait=5s`, `RecoveryWait=5s`, `RelaunchWait=15s`), `src/Evo.Core/System/IShellAccessor.cs` (`IsElevated`, `CurrentSessionId`, `StopProcess`, `WaitForShell`, `StartExplorer`), `src/Evo.Engine/Executors/ShellActionExecutor.cs` (`Kind=Shell`), `src/Evo.Windows/WindowsShellAccessor.cs` (WTS + Toolhelp32 + `explorer.exe` vía `GetSessionUserToken`/`CreateProcessAsUser`), `src/Evo.Testing/FakeShellAccessor.cs` (doble en memoria), `src/Evo.Catalog/CatalogValidator.cs` (regla `R-SHELL-OPERATION`), `src/Evo.App/MainViewModel.cs` / `MainWindow.xaml.cs` (wiring), `catalog/capabilities/section14_repair_diagnostic.json` (`repair.explorer-restart`) y `catalog/capabilities/section8_startup_shutdown.json` (`startup.user-shell.refresh`)
- **Sustituye**: resuelve la deuda de expresividad de `repair.explorer-restart` y `startup.user-shell.refresh` (Atlas `Invoke-AtlasUserShellRefresh.ps1` y WinUtil `Invoke-WinUtilExplorerUpdate.ps1:37-38`); las reglas `R-SHELL-OPERATION` y `R-BCD-POLICY` cierran la deuda de validador de las etapas 14-15

## Contexto

Hasta la etapa 16 el motor no sabía refrescar el shell. Dos capacidades del inventario quedaban como `Specified` con 0 acciones:

- `repair.explorer-restart` (sec14, `atlas@ec3c4058` y `winutil@70c23c80:Invoke-WinUtilExplorerUpdate.ps1` — `Stop-Process -Name explorer -Force` + `Start-Sleep -Seconds 5`), señalada en la conciliación como `taskkill.exe` / `explorer.exe`
- `startup.user-shell.refresh` (sec8, `atlas@ec3c4058:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1` — para `ShellExperienceHost` y `explorer` en la sesión interactiva, con `WaitForShell` y relanzamiento condicional)

El pin de Atlas (`Invoke-AtlasUserShellRefresh.ps1`) implementa `ShellRefresh` (ShellExperienceHost + explorer) con espera de 5 s por proceso y recuperación de 5 s + 15 s de relanzamiento, y rechaza el token elevado con código 11 (`"EVO no inicia explorer.exe desde proceso elevado"`). WinUtil (`ExplorerUpdate.ps1:37-38`) hace `Stop-Process explorer -Force` sin política adicional. La app EVO corre con `requireAdministrator` (manifiesto), por lo que el camino no-elevado no se ejercita desde la UI.

## Decisión

### 1. Acción `shell` cerrada (política fija)

- **`ShellAction`**: `operation` (string, requerido), `order`, `description`. Discriminador JSON `type = "shell"`, `JsonPropertyName("operation")` en minúsculas (desviación documentada: antes serializaba `Operation`).
- `ShellPolicy` es tabla estática (case-sensitive) con exactamente dos operaciones:

| operation | Processes | RestoreShell |
|---|---|---|
| `ShellRefresh` | `[ShellExperienceHost, explorer]` | `true` |
| `ExplorerRefresh` | `[explorer]` | `true` |

- `StopWait = 5s`, `RecoveryWait = 5s`, `RelaunchWait = 15s` (total bloqueante hasta ~25 s dentro de `Task.Run`).
- `Validate(operation)` y `TryGet(operation, out policy)` son la única allowlist; todo lo demás → fail-closed antes de tocar el sistema.

CatalogValidator aplica `R-SHELL-OPERATION`: si `type == shell` y `operation` no está en `ShellPolicy.Operations` → error `R-SHELL-OPERATION`. Junto a `R-BCD-POLICY` (etapa 15) cierra la deuda de validador dejada en 14-15.

### 2. Puerto `IShellAccessor`

```csharp
bool IsElevated { get; }
int CurrentSessionId { get; }
ShellStopOutcome StopProcess(string processName, int sessionId, TimeSpan waitForExit);
bool WaitForShell(int sessionId, TimeSpan timeout);
void StartExplorer(int sessionId);
```

- Implementación real `WindowsShellAccessor`: `WTSGetActiveConsoleSessionId` + `WTSEnumerateSessionsW` para sesión interactiva, `CreateToolhelp32Snapshot` + `Process32First/Next` para `StopProcess` (sesión filtrada, `waitForExit` con polling), `WaitForShell` polling de `explorer.exe` en la sesión, `StartExplorer` vía `WTSQueryUserToken` → `DuplicateTokenEx` → `CreateEnvironmentBlock` → `CreateProcessAsUserW("explorer.exe")`. Resuelve `explorer.exe` en `Windows\explorer.exe`.
- Doble `FakeShellAccessor`: `Running` por sesión, `Calls` (`Stop:proc:session`, `Wait:session:timeout`, `Start:session`), `AutoRelaunchExplorer` + `ExplorerStartsOnLaunch` + `StubbornProcesses` + `ThrowOnStop` para los 17 tests de `ShellActionTests`.

### 3. Ejecutor `ShellActionExecutor`

1. Valida `operation` contra `ShellPolicy` → fail si no permitida.
2. Sin accesorio (`context.Shell is null`) → fail-closed sin mutar (mensaje `"El accesor del shell no está disponible"`).
3. `sessionId < 1` (no interactiva) → fail.
4. `!context.Mutates` (`DryRun`/`Audit`) → `Ok` con `NextState = "would-refresh {operation} en sesión {id}"`, sin mutar, sin diario.
5. Itera `policy.Processes` en `Task.Run`: `StopProcess(proc, sessionId, StopWait)`; `DidNotStop` → fail; `NotRunning` se tolera; excepción → fail.
6. Si `RestoreShell`: `WaitForShell(sessionId, RecoveryWait)`; si ya volvió → éxito; si no y `!IsElevated` → `StartExplorer(sessionId)` + `WaitForShell(RelaunchWait)`; si no y `IsElevated` → `WaitForShell(RelaunchWait)` sin `StartExplorer` (desviación del pin: Atlas rechaza con código 11, EVO admite sin lanzar y espera a que Windows relance).
7. Éxito → `ShellUndoEntry` con `NotReversible` (el refresco no se deshace) en `executionJournal` y `contextJournal`; `ReadCurrentState` devuelve `ShellRunning`/`ShellNotRunning` vía `WaitForShell(TimeSpan.Zero)`.

### 4. Catálogo (2 capacidades a Implemented)

- `repair.explorer-restart` (sec14, `Implemented`, `Admin`, `Low`, `shell:ExplorerRefresh` order 1) — `provenance: atlas@ec3c4058:Invoke-AtlasUserShellRefresh.ps1 + winutil@70c23c80:Invoke-WinUtilExplorerUpdate.ps1:37-38; Builds: [19045,22631,26100,26200]`
- `startup.user-shell.refresh` (sec8, `Implemented`, `User`, `Low`, `shell:ShellRefresh` order 1) — `provenance: atlas@ec3c4058:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1:1; Builds: [19045,22631,26100,26200]`

`build_section8_catalog.py` y `build_section14_catalog.py` ganan `_base`/`_specified` con `actions` param y override loop que fija `state`+`technicalNote`+`actions` a `Implemented`/`shell` para las dos; `_NET_NOTE` normalizado a `` `netsh winsock reset` `` + `telemetry Specified (R1)`.

### 5. Wiring

- `MainViewModel` recibe `IShellAccessor? shell` opcional en `Create`/`CreateForTest`, lo guarda en `_shell` y lo pasa a `ActionContext.Shell` y a `UndoContext` (no usado por `ShellUndoEntry`).
- `MainWindow` crea `new WindowsShellAccessor()` en producción.
- `CapabilityAction` suma `ActionKind.Shell = 9` y `JsonDerivedType(typeof(ShellAction), "shell")`.

## Límites

- El lanzamiento de `explorer.exe` desde un proceso **no elevado** no se ejercita desde la app porque el manifiesto es `requireAdministrator` (todo el camino `StartExplorer` solo se cubre con `FakeShellAccessor`; `WindowsShellAccessor` no se prueba contra procesos reales).
- La espera **bloquea hasta unos 25 s** (`StopWait 5s × N` + `RecoveryWait 5s` + `RelaunchWait 15s`) dentro de `Task.Run` con `CancellationToken`.
- **No verificado en VM**: ningún `repair.explorer-restart` / `startup.user-shell.refresh` se ha ejecutado contra `explorer.exe` real ni con `WTS` / `CreateProcessAsUser` reales; solo fakes.

## Desviación respecto del pin

- Atlas `Invoke-AtlasUserShellRefresh.ps1` **rechaza el token elevado con código 11** (`if (IsElevated) exit 11`) y nunca intenta relanzar.
- **EVO lo admite sin lanzar `explorer.exe`**: si `IsElevated` y Windows no relanzó solo tras `RecoveryWait`, EVO hace `WaitForShell(RelaunchWait)` sin `StartExplorer`; si sigue sin volver → fail con `"Windows no relanzó el Explorador y EVO no lo inicia desde un proceso elevado"`. El mensaje y el `ShellStopOutcome` se testean en `ShellRefresh_Elevado_SinRelanzar_Falla` / `ExplorerRefresh_Elevado_SinRelanzar_Falla` (6 tests de catálogo real).

## Consecuencias

- Gana: `repair.explorer-restart` y `startup.user-shell.refresh` pasan a `Implemented` con 1 acción `shell` cada una (total catálogo `169 caps, 113 Implemented, 56 Specified, 386 acciones, 31 command, 2 shell`; antes `111/58/384/31/0`).
- Pruebas: `ShellPolicyTests` (5), `ShellActionTests` (17) y `ShellRefreshCatalogTests` (6) — 28 nuevos; `Wave4/StageTen/StageTwelve/Wave5/test_paso*` actualizados a las nuevas cifras; `R-SHELL-OPERATION` + `R-BCD-POLICY` cierran deuda de validador.
- Riesgo: el `25 s` bloqueante debe vigilarse en UI (cancelación honesta); el camino elevado sigue divergente del pin y sin VM no se sabe si Windows relanza `explorer` en todos los builds.
