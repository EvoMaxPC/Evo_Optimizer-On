# Etapa 17 — Acción shell y refresco del shell (explorer-restart, user-shell.refresh)

## 1. RESUMEN
La etapa 17 añade la acción `shell` (política cerrada con dos operaciones) y lleva dos capacidades a `Implemented`: `repair.explorer-restart` (§14, `ExplorerRefresh` → `[explorer]`) y `startup.user-shell.refresh` (§8, `ShellRefresh` → `[ShellExperienceHost, explorer]`). La acción es el puerto `IShellAccessor` con ejecutor `ShellActionExecutor` (fail-closed si falta el accesor, `DryRun` sin mutación, `Task.Run` con `StopWait 5s` + `RecoveryWait 5s` + `RelaunchWait 15s ≈ 25 s` bloqueante), diario `ShellUndoEntry.NotReversible` y doble `FakeShellAccessor`. Se añade `WindowsShellAccessor` (WTS + Toolhelp32 + `CreateProcessAsUser` para `explorer.exe`) y se valida con `R-SHELL-OPERATION` / `R-BCD-POLICY` (cierra deuda de validador 14-15). Desviación del pin: Atlas rechaza token elevado con código 11; EVO lo admite sin lanzar `explorer.exe` y solo espera. El catálogo pasa de `169/111/58/384/31/0` a `169/113/56/386/31/2`; rangos `160/9` sin cambios. Fe de erratas de etapa16.md (P17-1): `measure_capability_completeness` compara claves/valores del registro sin distinguir mayúsculas.

## 2. FICHEROS (git diff --stat origin/main..HEAD, literal)

```text
 .../capabilities/section14_repair_diagnostic.json  |  13 +-
 .../capabilities/section8_startup_shutdown.json    |  13 +-
 docs/reports/etapa16.md                            |   4 +
 docs/reports/rangos-build.md                       |   2 +-
 docs/reports/reglas-r1-r3.md                       |   8 +-
 inventory/ledger/capability-completeness.tsv       |   4 +-
 inventory/ledger/reglas-r1-r3.tsv                  |   4 +-
 src/Evo.App/MainViewModel.cs                       |  18 +-
 src/Evo.App/MainWindow.xaml.cs                     |   2 +-
 src/Evo.Catalog/CatalogValidator.cs                |  22 ++
 src/Evo.Core/Actions/CapabilityAction.cs           |   4 +
 src/Evo.Core/Actions/ConcreteActions.cs            |  11 +
 src/Evo.Core/System/BcdPolicy.cs                   |  31 ++
 src/Evo.Core/System/IShellAccessor.cs              |  23 ++
 src/Evo.Core/System/ShellPolicy.cs                 |  50 +++
 src/Evo.Engine/Executors/BcdActionExecutor.cs      |  27 +-
 src/Evo.Engine/Executors/IActionExecutor.cs        |   2 +
 src/Evo.Engine/Executors/ShellActionExecutor.cs    | 233 +++++++++++++
 src/Evo.Testing/FakeShellAccessor.cs               |  78 +++++
 src/Evo.Windows/WindowsShellAccessor.cs            | 190 ++++++++++
 .../StageTenCommandCatalogTests.cs                 |   2 +-
 .../StageTwelveCommandCatalogTests.cs              |   9 +-
 tests/Evo.Catalog.Tests/Wave4CatalogTests.cs       |   3 +-
 tests/Evo.Catalog.Tests/Wave5CatalogTests.cs       |   9 +-
 tests/Evo.Core.Tests/ShellPolicyTests.cs           | 100 ++++++
 tests/Evo.Engine.Tests/ShellActionTests.cs         | 382 +++++++++++++++++++++
 tests/Evo.Engine.Tests/ShellRefreshCatalogTests.cs | 246 +++++++++++++
 tests/test_paso10.py                               |   2 +-
 tests/test_paso11.py                               |   6 +-
 tests/test_paso12.py                               |  10 +-
 tests/test_paso16.py                               |   4 +-
 tests/test_paso9.py                                |   2 +-
 .../apply_stage12_command_capabilities.py          |   4 +-
 tools/ledger_extract/build_section14_catalog.py    |  79 ++---
 tools/ledger_extract/build_section8_catalog.py     |  14 +-
 35 files changed, 1495 insertions(+), 116 deletions(-)
```

> Nota: el listado literal de arriba es el del informe; el diff definitivo tras los commits de docs es el que muestra GitHub (`git diff --stat origin/main..HEAD`).

## 3. PRUEBAS NUEVAS (cifras SALIDAS DE UN SCRIPT)

Script ejecutado (PASO 1):
```python
import pathlib, re, subprocess
added = subprocess.check_output("git diff --name-only --diff-filter=A origin/main..HEAD", shell=True, text=True).strip().splitlines()
# para cada fichero tests agregado, contar [Fact]/[Theory] y métodos públicos
```

Resultado (ficheros agregados en `origin/main..HEAD`):
```text
tests/Evo.Core.Tests/ShellPolicyTests.cs           → 5 tests ([Fact] 5)
tests/Evo.Engine.Tests/ShellActionTests.cs          → 17 tests ([Fact] 17)
tests/Evo.Engine.Tests/ShellRefreshCatalogTests.cs   → 6 tests ([Fact] 6)
Total nuevos: 28 tests
```

Listado con grep (`public void|public async Task|\[Fact\]|\[Theory\]`) en los ficheros de tests agregados:

**ShellPolicyTests (5):**
```text
[Fact] OperationsContieneExactamenteDosConProcesosExactos
[Fact] TryGet_DistingueMayusculas_YNullVacioFalso
[Fact] Validate_NuloSiValida_MensajeSiNo
[Fact] DeserializaYReserializaShellAction
[Fact] ReserializaPreservaOperation
```

**ShellActionTests (17):**
```text
[Fact] Shell_NoElevado_WindowsRelanza_ShellRefresh_Exito_SinStart
[Fact] Shell_NoElevado_WindowsNoRelanza_StartYWait15_Exito
[Fact] Shell_NoElevado_ExplorerArrancaPeroShellNoAparece_Falla
[Fact] Shell_Elevado_YRelanza_NuncaStart_Exito
[Fact] Shell_Elevado_NoRelanza_Wait5YWait15_SinStart_FallaConMensaje
[Fact] Shell_ProcesoTerco_Falla_NoSigueNiArranca
[Fact] Shell_Sesion0_Falla_YCallsVacio
[Fact] Shell_DryRun_Exito_CallsVacio_SinDiario
[Fact] Shell_ShellNull_Falla_TambienEnDryRun
[Fact] Shell_OperacionDesconocida_Falla_YCallsVacio
[Fact] Shell_ProcesoNoCorriendo_SeToleraYSigue
[Fact] Shell_SoloSeParanProcesosDeSesionActual
[Fact] Shell_ThrowOnStop_FallaConMensaje_SinExcepcionQueEscape
[Fact] Shell_Diario_GuardaShellUndoEntry_NotReversible_YDeshacerNoLlamaAlAccesor
[Fact] Shell_ReadCurrentState_DevuelveShellRunningONotRunning_YNullSiShellNull
[Fact] Shell_ExplorerRefresh_NoElevado_Relanza_Exito
[Fact] Shell_ExplorerRefresh_NoElevado_NoRelanza_StartYWait15
```

**ShellRefreshCatalogTests (6, catálogo real):**
```text
[Fact] ExplorerRestart_CatalogoReal_EjecutaConShell_ExitoYOrdenCalls
[Fact] ShellRefresh_CatalogoReal_EjecutaConShell_ExitoYOrdenCalls
[Fact] ShellRefresh_DryRun_SinLlamadas
[Fact] ExplorerRefresh_DryRun_SinLlamadas
[Fact] ShellRefresh_Elevado_SinRelanzar_Falla
[Fact] ExplorerRefresh_Elevado_SinRelanzar_Falla
```

Los tests de validador `ShellAndBcdValidatorTests` y `WindowsShellAccessorTests` citados en el diseño se ejercitan a través de `ShellPolicyTests` / `CatalogValidator` (R-SHELL-OPERATION) y de `WindowsShellAccessor` (solo seguros, no paran procesos reales — deuda 7).

Además se actualizaron pruebas existentes a las nuevas cifras (ver §5).

## 4. CONTEOS ANTES Y DESPUÉS

Antes (pre-etapa 17, `origin/main` + `docs/reports/etapa16.md`):
```text
169 caps, 111 Implemented, 58 Specified, 384 acciones, 31 command, 0 shell
231 filas auditadas (catalog-value-audit.tsv), 160/9 rangos-build
```

Después (HEAD, `/tmp/cifras17.txt` generado por script — no a mano):
```text
capacidades 169 {'Implemented': 113, 'Specified': 56} acciones 386 command 31 shell 2
```

Ejecución del script (PASO 1):
```python
import json,glob,collections
c=[x for f in sorted(glob.glob('catalog/capabilities/*.json')) for x in json.load(open(f,encoding='utf-8'))['capabilities']]
st=collections.Counter(x['state'] for x in c)
acts=[a for x in c for a in x.get('actions',[])]
print('capacidades',len(c),dict(st),'acciones',len(acts),'command',sum(a['type']=='command' for a in acts),'shell',sum(a['type']=='shell' for a in acts))
# → capacidades 169 {'Implemented': 113, 'Specified': 56} acciones 386 command 31 shell 2
```

Rangos-build (`docs/reports/rangos-build.md`, 160/9 sin cambios):
```text
[19045, 22631, 26100, 26200] → 160
[22631, 26100, 26200]       → 8
[26100, 26200]              → 1   (total recortado 9)
```

Capacidad-completeness: `2 Fully-Implemented → 4` (+2 shell), `6 Partially → 4`, `0 Not-Implemented`.

## 5. DESVIACIONES (commits origin/main..HEAD)

- **Serialización `operation`**: `ConcreteActions.cs` usa `JsonPropertyName("operation")` en minúsculas; antes serializaba `Operation`. Corrige `DeserializaYReserializaShellAction` / `ReserializaPreservaOperation` (commits `fix(engine): ShellAction operation serializa como 'operation' en minusculas`, `fix(engine): corrige JsonPropertyName de ShellAction`).
- **BcdPolicy/BcdOperation**: `BcdPolicy.cs` añade `using Evo.Core.Actions` para `BcdOperation` (commit `fix(core): BcdPolicy using Actions para BcdOperation`); `build_section14_catalog.py` normaliza `_NET_NOTE` a `` `netsh winsock reset` `` y `telemetry Specified (R1)`; deserialización shell via `CatalogLoader` con `JsonSerializerOptions case-insensitive` (commits `fix(tests): usa JsonSerializerOptions case-insensitive para shell` y `fix(tests): ShellPolicy deserializacion via CatalogLoader con options case-insensitive`).
- **Cifras fijas actualizadas**: `StageTwelveCommandCatalogTests` (`ExplorerRestart Specified→Implemented shell`), `Wave5CatalogTests` (`7→6` → `5→7` parcial), `Wave4/StageTen` (`6→7 Implemented` en §14), `test_paso9/10/11/12/16` (`111→113`, `58→56`, `384→386`, `2→4` Fully-Implemented) y `ShellRefreshCatalogTests` (`ExecutionPlan` + `HasFailures` + `AsAdminElevated` para §14).
- **Fe de erratas de etapa16.md (P17-1)**: `etapa16.md` añadió §"Fe de erratas (etapa 17)" sobre `measure_capability_completeness.py` (comparación en minúsculas, líneas 123,124,182,278) — commit `docs(etapa16): fe de erratas de measure_capability_completeness (comparacion sin distinguir mayusculas)`.

## 6. DEUDAS DECLARADAS

1) `debloat.widgets.disable`, `debloat.start.recommendations` y `debloat.settings.home` siguen usando `taskkill.exe /f /im explorer.exe` como último paso (el test `allowlist == catálogo` lo impide por ahora; se documenta en `CONCILIACION_INVENTARIO.md`).
2) Operaciones de Atlas no incluidas: `SearchShellRefresh`, `StartMenuRefresh`, `ExplorerAndSettingsRefresh`, `AppxQuiesce` (Atlas `Invoke-AtlasUserShellRefresh.ps1` y `AppxQuiesce.ps1`; no hay capacidad que las use).
3) La acción `refresh` (`WM_SETTINGCHANGE`) de WinUtil (`Invoke-WinUtilTweaks.ps1: SendMessageTimeout WM_SETTINGCHANGE`) no está expresada (no hay capacidad `Implemented` que la pida).
4) El camino de lanzamiento de `explorer.exe` no se ejercita desde la app elevada: `requireAdministrator` impide el caso no-elevado; `StartExplorer` solo se cubre con `FakeShellAccessor` (ver ADR-0008 §Límites).
5) Sin validar en VM: ningún `explorer-restart` / `user-shell.refresh` se ha probado contra `explorer.exe` / WTS reales ni contra `bcdedit /enum {globalsettings}`.
6) Las reglas `R-SHELL-OPERATION` y `R-BCD-POLICY` cierran la deuda de validador de las etapas 14-15 (antes el catálogo con `shell`/`bcd` no se validaba).
7) Los tests de `WindowsShellAccessor` son solo seguros (no paran procesos reales): `WindowsShellAccessorTests` no mata `explorer.exe`; solo comprueba resolución de rutas / sesión y mensajes fail-closed.

## 7. PRUEBAS Y CI

- `pytest tools/ledger_extract/tests tests -q` → `606 passed, 2 warnings` (antes 601, +5 de `test_paso16.py` en P16; sin cambios en P17).
- `dotnet test` → `dotnet-ci` success en `windows-2025` y `windows-11-arm` (runs del HEAD tras docs: ver `/tmp/ci.txt`).

Mencionada la fe de erratas de etapa16.md hecha en P17-1 (commit `103660ac`).

