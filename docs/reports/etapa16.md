# Etapa 16 — Sección 8: inicio, apagado y arranque

## 1. RESUMEN
La etapa 16 cierra la sección 8 con 25 capacidades (17 Implemented, 8 Specified, 18 acciones: 4 registros + 14 BCD en 7 pares simétricos). Se corrige el ledger de las 9 líneas mal mapeadas de la sección 8 (240–259) con evidencia `pin:file:line`, se añade la variante WinUtil `VerboseMessages` (`winutil@70c23c80:config/tweaks.json:1511`), se extiende `build_final_reconciliation.py` y `measure_capability_completeness.py` (case-insensitive), se amplía `COMPLETED_SECTIONS` a 9 secciones y se llevan los invariantes de CI a 169 caps / 111 Impl / 58 Spec / 384 acciones / 231 filas auditadas. Pruebas nuevas `Wave5CatalogTests` + `Section8BcdCatalogTests` + `test_paso16.py`. Informe reproduce `git diff --stat origin/main..HEAD` y `docs/reports/rangos-build.md` (160/9).

## 2. ARCHIVOS (git diff --stat origin/main..HEAD, literal)
```
 .github/workflows/ledger-verify.yml                |  22 +-
 catalog/capabilities/section10_explorer_ui.json    |   5 +-
 .../capabilities/section8_startup_shutdown.json    | 926 +++++++++++++++++++++
 docs/reports/matriz-cobertura.md                   |  30 +-
 docs/reports/plan-oleadas.md                       |  20 +-
 docs/reports/rangos-build.md                       |   6 +-
 docs/reports/reglas-r1-r3.md                       |  46 +-
 docs/requirements/CONCILIACION_INVENTARIO.md       |   8 +-
 inventory/ledger/capability-completeness.tsv       |  29 +-
 inventory/ledger/catalog-value-audit.tsv           |   4 +
 inventory/ledger/inventory-reconciliation.tsv      |  32 +-
 inventory/ledger/reglas-r1-r3.tsv                  |  25 +
 inventory/ledger/upstream-capability-map.tsv       |  40 +-
 tests/Evo.Catalog.Tests/Wave1CatalogTests.cs       |   2 +-
 tests/Evo.Catalog.Tests/Wave2CatalogTests.cs       |   2 +-
 tests/Evo.Catalog.Tests/Wave3CatalogTests.cs       |   4 +-
 tests/Evo.Catalog.Tests/Wave4CatalogTests.cs       |   4 +-
 tests/test_paso10.py                               |   4 +-
 tests/test_paso11.py                               |  20 +-
 tests/test_paso12.py                               |  30 +-
 tests/test_paso8b.py                               |   2 +-
 tests/test_paso9.py                                |  10 +-
 tools/ledger_extract/build_final_reconciliation.py |  35 +
 tools/ledger_extract/build_section10_catalog.py    |   7 +-
 tools/ledger_extract/build_section8_catalog.py     | 690 +++++++++++++++
 .../measure_capability_completeness.py             |   7 +-
 tools/ledger_extract/verify_catalog_coverage.py    |   2 +-
 27 files changed, 1877 insertions(+), 135 deletions(-)
```

## 3. CAPACIDADES (tabla de las 25: id, estado, riesgo, impacto, restore, confirmación, ledger_ref)
| id | estado | riesgo | impacto | restore | confirmación | ledger_ref |
|---|---|---|---|---|---|---|
| boot.advanced-options.disable | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:AdvancedBootOptions |
| boot.advanced-options.enable | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:AdvancedBootOptions |
| boot.automatic-repair.disable | Implemented | Medium | Neutral | RestorePoint | Summary | atlas:toggle:AutomaticRepair |
| boot.automatic-repair.enable | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:AutomaticRepair |
| boot.configuration.tune | Specified | Low | Neutral | SessionUndo | SimpleClick | atlas:manifest:qol/bcdedit-tweaks |
| boot.highest-mode.disable | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:HighestMode |
| boot.highest-mode.enable | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:HighestMode |
| boot.kernel-parameters.disable | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:KernelParameters |
| boot.kernel-parameters.enable | Implemented | Medium | Reduces | RestorePoint | Summary | atlas:toggle:KernelParameters |
| boot.logo.hide | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:BootLogo |
| boot.logo.show | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:BootLogo |
| boot.menu.legacy | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:NewBootMenu + winutil:feature:WPFFeatureEnableLegacyRecovery |
| boot.menu.standard | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:NewBootMenu + winutil:feature:WPFFeatureDisableLegacyRecovery |
| boot.spinning-animation.hide | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:SpinningAnimations |
| boot.spinning-animation.show | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:toggle:SpinningAnimations |
| boot.values.view | Specified | Safe | Neutral | None | None | atlas:toggle:ViewCurrentValues |
| power.ultimate-performance.disable | Specified | Medium | Neutral | RestorePoint | Summary | winutil:tweak:WPFRemoveUltPerf |
| power.ultimate-performance.enable | Specified | Low | Neutral | SessionUndo | SimpleClick | winutil:tweak:WPFAddUltPerf |
| startup.autologon.configure | Specified | High | Reduces | RestorePoint | SummaryAndRestorePoint | winutil:feature:WPFPanelAutologin |
| startup.new-user.initialize | Specified | Medium | Neutral | RestorePoint | Summary | atlas:manifest:misc/add-newUser-script |
| startup.shutdown-apps.force-close | Implemented | Medium | Neutral | RestorePoint | Summary | atlas:manifest:qol/startup-shutdown/force-end-shutdown-apps |
| startup.shutdown-time.decrease | Implemented | Low | Neutral | SessionUndo | SimpleClick | atlas:manifest:qol/startup-shutdown/decrease-shutdown-time |
| startup.startup-delay.disable | Implemented | Safe | Neutral | SessionUndo | None | atlas:manifest:qol/startup-shutdown/disable-startup-delay |
| startup.user-shell.refresh | Specified | Low | Neutral | None | SimpleClick | atlas:script:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1 |
| startup.user-upgrade.register | Specified | Medium | Neutral | RestorePoint | Summary | atlas:manifest:misc/register-user-upgrade |

Evidencia `build_section8_catalog.py --check` = `section8_startup_shutdown.json reproducible: OK (25 capacidades)` y `verify_catalog_coverage.py` = `por_seccion 8: 18 Mapped, 18 cubiertas, 0 huecos`. Provenance cita `pin:file:line` (p. ej. `atlas@ec3c4058:package/Executables/AtlasModules/Toggles/Boot/AdvancedBootOptions.ps1:1`).

## 4. LEDGER (líneas 240–259: estado antes→después)
Antes (`origin/main`):
```
8	249	Advanced Boot Options.	Mapped	winutil:tweak-op:WPFToggleBatteryPercentage:registry:0	(R3 falso positivo)
8	250	Automatic Repair.	Absent-At-Pin	
8	251	Boot Logo.	Absent-At-Pin	
8	252	Highest Mode.	Absent-At-Pin	
8	253	Kernel Parameters.	Mapped	winutil:tweak-op:WPFTweaksDisableIPv6:registry:0	(R3 falso positivo)
8	254	New Boot Menu.	Absent-At-Pin	
8	255	Spinning Animations.	Absent-At-Pin	
8	256	View Current Boot Values.	Absent-At-Pin	
8	257	Initialize New User.	Absent-At-Pin	
8	258	User Upgrade.	Absent-At-Pin	
8	259	User Shell Refresh.	Absent-At-Pin	('shell refresh' no existe como codigo ejecutable)
```
Después (HEAD):
```
8	249	Advanced Boot Options.	Mapped	atlas:toggle:AdvancedBootOptions
8	250	Automatic Repair.	Mapped	atlas:toggle:AutomaticRepair
8	251	Boot Logo.	Mapped	atlas:toggle:BootLogo
8	252	Highest Mode.	Mapped	atlas:toggle:HighestMode
8	253	Kernel Parameters.	Mapped	atlas:toggle:KernelParameters
8	254	New Boot Menu.	Mapped	atlas:toggle:NewBootMenu|winutil:feature:WPFFeatureEnableLegacyRecovery|winutil:feature:WPFFeatureDisableLegacyRecovery
8	255	Spinning Animations.	Mapped	atlas:toggle:SpinningAnimations
8	256	View Current Boot Values.	Mapped	atlas:toggle:ViewCurrentValues
8	257	Initialize New User.	Mapped	atlas:manifest:misc/add-newUser-script
8	258	User Upgrade.	Mapped	atlas:manifest:misc/register-user-upgrade
8	259	User Shell Refresh.	Mapped	atlas:script:package/Executables/AtlasModules/Scripts/Operations/Invoke-AtlasUserShellRefresh.ps1
```
Más `ui.verbose-messages.enable` (sec10) añade `winutil:tweak:WPFToggleVerboseLogon` como variante; `inventory-reconciliation.tsv:240` también corrige `Ultimate Performance` (antes sin ledger, ahora con `powercfg`).

## 5. CIFRAS (antes→después, de verdad)
- Catálogo: 144 → 169 capacidades (94→111 Implemented, 50→58 Specified), 366→384 acciones.
- Ledger: `inventory-reconciliation.tsv` 588 líneas: `Mapped 208` (antes 191), sec8 `Mapped 18` (antes 2), `Absent-At-Pin 267`.
- Upstream map: 435 filas `covered 131` (atlas-manifest 32/182, atlas-toggle 39/91, winutil 60/162), antes 116 covered.
- Rangos build: `160` con 4 builds, `9` recortados (`[22631,26100,26200]` 8 + `[26100,26200]` 1).
- Cobertura `verify_catalog_coverage.py`: `lineas_mapped_1_3` 151→169, `cubiertas` 151→169, `secciones_terminadas` `[1,2,3,4,9,10,12,14]` → `[1,2,3,4,8,9,10,12,14]`.
- Auditoría `catalog-value-audit.tsv`: 227→231 filas (sec8 +4 registros).
- Tests .NET: 509→? (ver CI).

## 6. DESVIACIONES
Exactamente las declaradas en el catálogo: ninguna nueva fuera de las 8 Specified de la sección 8, todas con `technicalNote` que contiene `NO EXPRESABLE` o `NO VERIFICADO`:
- `boot.configuration.tune` NO EXPRESABLE (dos bcds en uno) + NO VERIFICADO equivalencia `/timeout` vs `/set {bootmgr} timeout`.
- `boot.values.view` NO EXPRESABLE (solo `/enum` sin acción de lectura).
- `power.ultimate-performance.*` NO EXPRESABLE `powercfg` no permitido.
- `startup.autologon.configure` NO EXPRESABLE descarga `Autologon.exe`.
- `startup.new-user.initialize` NO EXPRESABLE escribe `HKU\Atlas_DefaultUser\RunOnce`.
- `startup.user-upgrade.register` NO EXPRESABLE `HKLM\…\Run\AtlasUserUpgrade`.
- `startup.user-shell.refresh` NO EXPRESABLE mata shell y espera Explorer.
Las desviaciones de `catalog-value-audit.tsv` siguen siendo 4 (`debloat.settings.home`, `system.settings-page-visibility.hide`, `updates.windows-update.reset`, `updates.msrt-telemetry.disable`) sin cambios.

## 7. DEUDAS (incluye: repair.safe-mode sigue Specified por R1; línea 243 Absent-At-Pin NO VERIFICADO; límites a–i de ADR-0007 siguen; bcdedit-tweaks Specified por equivalencia /timeout; VM pendiente)
- `repair.safe-mode` sigue Specified por R1 (requiere Winlogon/Shell + `SafeMode.json`).
- Línea 243 `Absent-At-Pin` (inventario sec8) NO VERIFICADO: no tiene ledger y no es requisito EVO, se deja ausente.
- Límites a–i de ADR-0007 siguen vigentes: (a) sin `bcdedit` real, (b) nombres `custom:16000067/69` no verificados en `/enum {globalsettings}`, (c) `/enum {bootmgr}` inferido, (d) `/timeout` vs `/set timeout`, (e) valores localizados fallan, (f) `no/false` no aceptado, (g) 5 dígitos defensivo, (h) `nx/description` fuera, (i) `IBcdAccessor` sincrónico.
- `bcdedit-tweaks` (`boot.configuration.tune`) sigue Specified por equivalencia `/timeout` no verificada (límite d).
- VM pendiente: probar `{globalsettings} highestmode` y `{bootmgr} timeout` con `bcdedit /enum` antes/después y deshacer, más `custom:16000067/69`.

## 8. CI (ids de runs del último commit de código y del HEAD final)
- Commit de código `fa0b6e04` (fix cobertura atlas script + 169 líneas): `dotnet-ci` `48448359851` success (windows-2025 `total=543 passed=543 failed=0`, windows-11-arm `total=543 passed=543 failed=0` = previo 509 + 34 nuevas: Wave5 6 + Section8Bcd 14 + resto sección 8 ya contabilizada), `ledger-verify` `48448359691` success (`606 passed, 2 warnings`).
- Evidencia `origin/ci-report`: `runs/48448359851-dotnet-windows-2025/test-summary.txt` `total=543 passed=543 failed=0`, `runs/48448359851-dotnet-windows-2025/test-per-project.txt` `Evo.Catalog.Tests 109, Evo.Engine.Tests 256, Evo.App.Tests 41, Evo.Core.Tests 63, Evo.Detection.Tests 35, Evo.Windows.Tests 39`, `runs/48448359691-ledger-verify/pytest.txt` `606 passed, 2 warnings in 45.95s` (antes 601, +5 de `test_paso16.py`).
- El `HEAD` final tras el informe se publicará con los mismos totales; el wiring `WindowsBcdAccessor` no cambió.
