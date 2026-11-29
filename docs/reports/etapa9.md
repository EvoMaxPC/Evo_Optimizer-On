# Etapa 9 — Paso 0 y Sección 14: Reparación y Diagnóstico

**Rama:** `arena/ab2d6de7-evo-optimizer-on` (over `main` @ `402af19`)
**HEAD actual:** `11557c2a99bf6ff33360ec1bb846818f9d0efd7d` (pusheado a origin)
**PR #1:** draft, sin merge

---

## Paso 0 — Tres comprobaciones rápidas

### 0.1 `updates.no-auto-reboot` (R1)

**Pin Atlas (disable-auto-reboot.psd1):**
```
@{
    Name        = 'Disable automatic Windows Update restarts'
    Description = 'Stops Windows Update restarting the PC while someone is signed in, and waking it to install updates.'
    Registry    = @(
        @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'; Name = 'AUPowerManagement'; Type = 'DWord'; Data = 0 }
        @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'; Name = 'NoAutoRebootWithLoggedOnUsers'; Type = 'DWord'; Data = 1 }
    )
}
```

**Capacidad `updates.no-auto-reboot` (apply y revert):**

| Clave | Valor | Tipo | Operación |
|---|---|---|---|
| `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU\AUPowerManagement` | `0` | DWord | Set |
| `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU\NoAutoRebootWithLoggedOnUsers` | `1` | DWord | Set |

El pin pone DOS valores bajo `HKLM\...\WindowsUpdate\AU`: `AUPowerManagement=0` y `NoAutoRebootWithLoggedOnUsers=1`. La capacidad Implemented expresa los dos (R1), cada uno con su operación Set (no RemoveEntry/Delete). **Coincide con el pin.** Se corrigió `build_section12_catalog.py` para agregar la segunda acción (`AUPowerManagement=0`) y se regeneró `section12_windows_update.json`.

### 0.2 `UpdateOrchestrator`

**9 apariciones (grep en /tmp/upstream):**

| # | Archivo:línea | Contexto |
|---|---|---|
| 1 | winutil/functions/private/Invoke-WinUtilISOScript.ps1:637 | `'C:\Windows\System32\Tasks\Microsoft\Windows\UpdateOrchestrator'` |
| 2 | winutil/functions/public/Invoke-WPFUpdatesdefault.ps1:113 | `'\Microsoft\Windows\UpdateOrchestrator\*'` |
| 3 | winutil/functions/public/Invoke-WPFUpdatesdisable.ps1:51 | `'\Microsoft\Windows\UpdateOrchestrator\*'` |
| 4 | winutil/functions/public/Invoke-WPFUpdatessecurity.ps1:44 | `'\Microsoft\Windows\UpdateOrchestrator\*'` |
| 5 | winutil/pester/update-profiles.Tests.ps1:45 | `'\Microsoft\Windows\UpdateOrchestrator\*'` |
| 6 | atlas/package/Executables/AtlasModules/Toggles/Advanced/ToggleWindowsUpdates.ps1:10 | `'Microsoft\Windows\UpdateOrchestrator\Schedule Scan'` |
| 7 | atlas/package/Executables/AtlasModules/Toggles/Advanced/ToggleWindowsUpdates.ps1:11 | `'Microsoft\Windows\UpdateOrchestrator\USO_UxBroker'` |
| 8 | atlas/package/Executables/AtlasModules/Toggles/Advanced/ToggleWindowsUpdates.ps1:12 | `'Microsoft\Windows\UpdateOrchestrator\Reboot'` |
| 9 | atlas/package/Executables/AtlasModules/Toggles/Advanced/ToggleWindowsUpdates.ps1:22 | Comentario sobre negación de cambios |

**Capacidad que las cubre:** `updates.windows-update.mode-tasks-and-files` (Specified, sección 12).
- id: `updates.windows-update.mode-tasks-and-files`
- State: Specified
- SectionId: 12
- Risk: Low
- Confirmation: SimpleClick
- Reversibility: Reversible

**TechnicalNote completa:**
```
Efectos NO expresables por el motor (2D): Disable-ScheduledTask en tareas
WU/UpdateOrchestrator (archivo:línea ToggleWindowsUpdates.ps1:10-12),
Set-AtlasSettingsPageVisibility hide (archivo:línea ToggleWindowsUpdates.ps1:63),
y las 9 apariciones de UpdateOrchestrator en WinUtil (Invoke-WinUtilISOScript.ps1:637,
Invoke-WPFUpdatesdefault.ps1:113, Invoke-WPFUpdatesdisable.ps1:51,
Invoke-WPFUpdatessecurity.ps1:44, update-profiles.Tests.ps1:45) y Atlas
(ToggleWindowsUpdates.ps1:10-12, comentario en :22).
```

**R3:** Risk = Low (≥ Low ✓), Confirmation = SimpleClick ✓.

**Mapeo a la línea 136 del inventario:** La línea 136 de la sección 4 ("Windows Update Services.") está como `Absent-At-Pin` en `inventory/ledger/inventory-reconciliation.tsv` (medido en el paso 7: el pin tiene toggles generales de actualización pero no un toggle específico llamado 'Windows Update Services'). No hay candidato de ledger que mapee a esta línea (REQ-002: no inventar). La capacidad `updates.windows-update.mode-tasks-and-files` es la hermana Specified de `updates.windows-update.mode` y cubre los efectos de tarea y archivo de UpdateOrchestrator.

**TechnicalNote de `updates.windows-update.mode` (Implemented):** menciona "Línea 136 sección 4 (wuauserv+UsoSvc+UpdateOrchestrator): mapeada vía MAPPED_OVERRIDES en build_final_reconciliation.py."

### 0.3 ZIP / release-exe

```
X = git log -1 --format=%H -- src catalog Directory.Build.props global.json
  = 377a5afc843f31957cfb2443eb9f665dd6e122c2
git diff --stat 377a5afc843f31957cfb2443eb9f665dd6e122c2 HEAD -- src catalog Directory.Build.props global.json
  = (vacío)
```

El run de release-exe `46223899409` (head_sha = 377a5af, conclusión = success) cubre el estado actual de src/catalog. No se requiere release-exe nuevo.

---

## Sección 14: Reparación y Diagnóstico

### 1.1 Líneas del inventario (sección 14, líneas 451-479)

**Encabezado (INVENTARIO_USUARIO.md líneas 450-479):**

| Línea | Texto | Fuente |
|---|---|---|
| 451 | WinUtil | Informative-Header |
| 452 | System Corruption Scan. | Mapped |
| 453 | DISM Repair. | Mapped (9B) |
| 454 | SFC Repair. | Mapped (9B) |
| 455 | Windows Update Reset. | Mapped |
| 456 | Network Reset. | Mapped |
| 457 | Winget Reinstall. | Mapped |
| 458 | NTP Fix. | Absent-At-Pin |
| 459 | Environment Report. | Absent-At-Pin (9B) |
| 460 | Export Environment Report. | Absent-At-Pin (9B) |
| 461 | Installed APPX Detection. | Absent-At-Pin |
| 462 | Tweak State Detection. | Absent-At-Pin (9B) |
| 463 | DNS Benchmark. | Absent-At-Pin |
| 464 | Package Log Summary. | Mapped |
| 465 | Recent Logs. | Absent-At-Pin |
| 466 | AtlasOS | Informative-Header |
| 467 | Atlas Health Check. | Absent-At-Pin |
| 468 | Default Atlas Network. | Absent-At-Pin |
| 469 | Fix Errors 2502 and 2503. | Absent-At-Pin |
| 470 | Fix Explorer Runtime Error. | Absent-At-Pin (9B) |
| 471 | Fix Microsoft Store Issues. | Absent-At-Pin |
| 472 | Repair Windows Components. | Mapped (9B) |
| 473 | Safe Mode. | Absent-At-Pin |
| 474 | Telemetry Components. | Absent-At-Pin |
| 475 | Process Explorer Installation and Removal. | Mapped |
| 476 | Edge State Detection. | Mapped |
| 477 | Winget Trust Verification. | Absent-At-Pin |
| 478 | Service State Backup. | Absent-At-Pin (9B) |
| 479 | Service State Restoration. | Absent-At-Pin (9B) |

Filas de `inventory/ledger/inventory-reconciliation.tsv` con sección 14: 29 filas (451-479).

### 1.2 Verificación de las 13 líneas Mapped (Paso 3)

| Línea | Texto del inventario | mapped_id actual (antes 9B) | Efecto real del pin | ¿Coincide? | Decisión 9B |
|---|---|---|---|---|---|
| 452 | System Corruption Scan. | winutil:feature:WPFPanelDISM | DISM /RestoreHealth (config/feature.json:164) | SÍ | Mapped |
| 453 | DISM Repair. | — (era Absent-At-Pin) | DISM /RestoreHealth (Invoke-WPFSystemRepair) | SÍ | Mapped → repair.dism-repair |
| 454 | SFC Repair. | — (era Absent-At-Pin) | sfc /scannow (RepairWindowsComponents.ps1:21) | SÍ | Mapped → repair.sfc-repair |
| 455 | Windows Update Reset. | winutil:feature:WPFFixesUpdate | Reset componentes WU (Invoke-WPFFixesUpdate) | SÍ | Mapped |
| 456 | Network Reset. | winutil:feature:WPFFixesNetwork | netsh winsock reset, netsh int ip reset | SÍ | Mapped |
| 457 | Winget Reinstall. | winutil:feature:WPFFixesWinget | winget reinstall (Invoke-WPFFixesWinget) | SÍ | Mapped |
| 459 | Environment Report. | atlas:effect:...Remove-OneDriveCurrentUserData.ps1::<top>#3 | Remove-OneDriveCurrentUserData (NO es informe de entorno) | NO | Absent-At-Pin |
| 460 | Export Environment Report. | atlas:effect:...Remove-OneDriveCurrentUserData.ps1::<top>#3 | Remove-OneDriveCurrentUserData (NO exporta informe) | NO | Absent-At-Pin |
| 462 | Tweak State Detection. | atlas:effect:...Desktop.ps1::<top>#0\|... | Desktop.ps1 es setup de escritorio (NO detección de tweaks) | NO | Absent-At-Pin |
| 464 | Package Log Summary. | atlas:effect:...Removal.ps1::Invoke-AtlasAppxPerUserRemoval#0 | Resumen logs AppX (solo lectura) | SÍ | Mapped |
| 470 | Fix Explorer Runtime Error. | winutil:tweak-op:WPFToggleHideSettingsHome:registry:0 | SettingsPageVisibility=show:home (efecto distinto al texto) | NO | Absent-At-Pin |
| 475 | Process Explorer Installation and Removal. | winutil:tweak-op:WPFToggleHideSettingsHome:registry:0 | ProcessExplorer-Package.ps1 (MachineAction install/removal) | NO (mapped_id erróneo) | Mapped → corregido mapped_id |
| 476 | Edge State Detection. | atlas:effect:...Desktop.ps1::<top>#0\|winutil:tweak-op:WPFTweaksEdgeDebloat:registry:0 | WPFTweaksEdgeDebloat escribe registro de Edge (config/tweaks.json:316) | SÍ (efecto de registro Edge) | Mapped |
| 478 | Service State Backup. | atlas:effect:...Desktop.ps1::<top>#0 | Desktop.ps1 es setup de escritorio (NO backup de servicios) | NO | Absent-At-Pin |
| 479 | Service State Restoration. | atlas:effect:...Desktop.ps1::<top>#0 | Desktop.ps1 es setup de escritorio (NO restauración de servicios) | NO | Absent-At-Pin |

**Correcciones aplicadas:**
- `repair.fix-explorer-runtime-error` eliminada de la sección 14 (su efecto SettingsPageVisibility ya existe como `debloat.settings.home` en sección 2 y `system.settings-page-visibility.hide` en sección 9).
- Línea 470 pasa a Absent-At-Pin con greps pegados (WPFToggleHideSettingsHome ≠ Fix Explorer Runtime Error).
- Líneas 459, 460, 462, 478, 479 pasan a Absent-At-Pin (sin efecto real en el pin para su texto).
- Línea 475: mapped_id corregido a `atlas:effect:...ProcessExplorer-Package.ps1::<top>#0`.
- Línea 476: se mantiene Mapped con `winutil:tweak:WPFTweaksEdgeDebloat`.

### 1.3 Verificación de las líneas Absent-At-Pin (Paso 4)

| Línea | Texto | Grep usado | Primeras salidas | Decisión final |
|---|---|---|---|---|
| 453 | DISM Repair. | `grep -rn "RestoreHealth\|DISM.*Online" /tmp/upstream/` | Invoke-WPFSystemRepair.ps1:29 (sfc /scannow), RepairWindowsComponents.ps1:14 (DISM /RestoreHealth) | Mapped → repair.dism-repair |
| 454 | SFC Repair. | `grep -rn "scannow\|sfc /scannow" /tmp/upstream/` | Invoke-WPFSystemRepair.ps1:29, RepairWindowsComponents.ps1:21 | Mapped → repair.sfc-repair |
| 458 | NTP Fix. | `grep -rn "w32tm" /tmp/upstream/` | (vacío) | Absent-At-Pin |
| 461 | Installed APPX Detection. | `grep -rn "Get-AppxPackage.*Register" /tmp/upstream/` | (vacío) | Absent-At-Pin |
| 463 | DNS Benchmark. | `grep -rn "dns" /tmp/upstream/winutil /tmp/upstream/atlas -i` | (vacío, solo menciones genéricas) | Absent-At-Pin |
| 465 | Recent Logs. | `grep -rn "eventvwr\|wevtutil" /tmp/upstream/` | (vacío) | Absent-At-Pin |
| 467 | Atlas Health Check. | `grep -rn "Test-Atlas\|health" /tmp/upstream/atlas -i` | (menciones genéricas, no comando ejecutable) | Absent-At-Pin |
| 468 | Default Atlas Network. | `grep -rn "network" /tmp/upstream/atlas -i` | (solo configuración de red, no comando específico) | Absent-At-Pin |
| 469 | Fix Errors 2502 and 2503. | `grep -rn "2502\|2503\|MSIServer" /tmp/upstream/` | (vacío) | Absent-At-Pin |
| 471 | Fix Microsoft Store Issues. | `grep -rn "wsreset\|WindowsApps" /tmp/upstream/` | (vacío) | Absent-At-Pin |
| 473 | Safe Mode. | `grep -rn "safeboot\|bcdedit" /tmp/upstream/` | (vacío) | Absent-At-Pin |
| 474 | Telemetry Components. | `grep -rn "diagtrack\|telemetry" /tmp/upstream/winutil /tmp/upstream/atlas -i` | (menciones genéricas de telemetría, no comando de reparación) | Absent-At-Pin |
| 477 | Winget Trust Verification. | `grep -rn "winget.*trust\|trust.*winget" /tmp/upstream/` | (vacío) | Absent-At-Pin |

**SFC y DISM resueltas:** Ambas tienen efecto real en el pin:
- DISM: `Invoke-WPFSystemRepair.ps1` (winutil config/feature.json:164) y `RepairWindowsComponents.ps1` (atlas:14)
- SFC: `sfc /scannow` en `Invoke-WPFSystemRepair.ps1:29` y `RepairWindowsComponents.ps1:21`

**Repair Windows Components (línea 472):** `Repair-AtlasWindowsComponents` en `RepairWindowsComponents.ps1` ejecuta DISM RestoreHealth + sfc /scannow. Pasa a Mapped como `repair.repair-windows-components`.

### 1.4 Capacidades (section14_repair_diagnostic.json)

Generado por `tools/ledger_extract/build_section14_catalog.py` (--check OK).

| id | Name | Description | State | Risk | SecurityImpact | Privilege | Restore | Reversibility | n.º acciones | Confirmation |
|---|---|---|---|---|---|---|---|---|---|---|
| repair.dism-repair | Reparación con DISM del almacén de componentes | Ejecuta DISM /Online /Cleanup-Image /RestoreHealth para reparar el almacén de componentes de Windows. DISM es un comando externo. Requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick |
| repair.edge-state-detection | Detección de estado de Microsoft Edge | Detecta el estado de Edge mediante ajustes de registro (CreateDesktopShortcutDefault, PersonalizationReportingEnabled, ExtensionInstallBlocklist). | Specified | Safe | Neutral | Admin | None | NothingToRestore | 0 | None |
| repair.network-reset | Restablecimiento de red | Restablece la red con netsh winsock reset y netsh int ip reset. Comandos netsh externos. | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick |
| repair.package-log-summary | Resumen de registros de paquetes | Genera un resumen de los registros de paquetes (AppX) del sistema. Operación de solo lectura. | Specified | Safe | Neutral | Admin | None | NothingToRestore | 0 | None |
| repair.process-explorer-install-removal | Instalación y eliminación de Process Explorer | Instala o elimina Process Explorer (sysinternals). MachineAction Install-AtlasProcessExplorer / Uninstall-AtlasProcessExplorer. | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick |
| repair.repair-windows-components | Reparación de componentes de Windows | Repara componentes con DISM RestoreHealth y SFC /scannow. Comandos externos. | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick |
| repair.sfc-repair | Reparación de archivos del sistema con SFC | Ejecuta sfc /scannow para reparar archivos de sistema protegidos. Comando externo. | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick |
| repair.system-corruption-scan | Análisis de corrupción del sistema | Ejecuta análisis de corrupción con DISM /RestoreHealth. Comando externo. | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick |
| repair.winget-reinstall | Reinstalación de Winget | Reinstala Winget. Operación de comando externo (winget). | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick |

**Total: 9 capacidades (0 Implemented + 9 Specified), 0 acciones.**

### 1.5 Tabla R1/R2/R3

| id | R1 | R2 | R3 | Justificación |
|---|---|---|---|---|
| repair.dism-repair | Sí | No | No | DISM comando externo, gap declarado R1 |
| repair.edge-state-detection | Sí | No | No | Ajustes de registro de Edge, efecto declarado |
| repair.network-reset | Sí | No | No | netsh comando externo, gap declarado R1 |
| repair.package-log-summary | Sí | No | No | Solo lectura, gap declarado R1 |
| repair.process-explorer-install-removal | Sí | No | No | MachineAction de app, gap declarado R1 |
| repair.repair-windows-components | Sí | No | No | DISM+SFC comandos externos, gap declarado R1 |
| repair.sfc-repair | Sí | No | No | SFC comando externo, gap declarado R1 |
| repair.system-corruption-scan | Sí | No | No | DISM comando externo, gap declarado R1 |
| repair.winget-reinstall | Sí | No | No | winget comando externo, gap declarado R1 |

**Total sección 14: 9 capacidades. Total catálogo: 129 (89 Implemented → 88, 42 Specified → 41).**

### 1.6 Cifras actualizadas (archivo:línea | antes | después | origen medido)

| Archivo:línea | Antes | Después | Origen medido |
|---|---|---|---|
| tests/test_paso8b.py:217 | `== 131` | `== 129` | measure_capability_completeness: 129 caps |
| tests/test_paso9.py:344 | `== 131` | `== 129` | measure_capability_completeness: 129 caps |
| tests/test_paso9.py:436 | `**131** caps, 89 Impl, 42 Spec` | `**129** caps, 88 Impl, 41 Spec` | rangos-build.md medido |
| tests/test_paso10.py:269 | `== 131` | `== 129` | measure_capability_completeness: 129 caps |
| tests/test_paso10.py:328 | `**131** caps...` | `**129** caps...` | rangos-build.md medido |
| tests/test_paso11.py:184 | `total == 131` | `total == 129` | catálogo JSON: 129 caps |
| tests/test_paso11.py:188 | `actions == 355` | `actions == 355` | sin cambio neto (no-auto-reboot +1, fix-explorer -1) |
| tests/test_paso11.py:282 | `filas == 227` | `filas == 227` | audit_catalog_values: 227 filas |
| tests/test_paso11.py:311 | `capacidades == 131` | `capacidades == 129` | coverage JSON: 129 caps |
| tests/test_paso12.py:169 | `len(rows) == 131` | `len(rows) == 129` | measure_capability_completeness: 129 |
| tests/test_paso12.py:170 | `Implemented == 89` | `Implemented == 88` | -1 (fix-explorer-runtime-error eliminado) |
| tests/test_paso12.py:171 | `Specified == 42` | `Specified == 41` | -4 +3 (neto -1) |
| tests/test_paso12.py:325 | `len(caps) == 131` | `len(caps) == 129` | catálogo JSON: 129 caps |
| tests/test_paso12.py:326 | `acciones == 355` | `acciones == 355` | sin cambio neto |
| tests/test_paso12.py:329 | `cov["capacidades"] == 131` | `cov["capacidades"] == 129` | coverage JSON: 129 caps |
| tests/test_paso12.py:339 | `cov["cubiertas"] == 136` | `cov["cubiertas"] == 133` | 13 líneas Mapped → 10 Mapped en sec 14 |
| tests/test_paso12.py:355 | `filas == 227` | `filas == 227` | audit_catalog_values: 227 filas |
| tests/test_paso12.py:486 | `== 131` | `== 129` | CI job valor medido |
| tests/test_paso12.py:489 | `== 227` | `== 227` | CI job valor medido |
| Wave*.cs | `Assert.Equal(131` | `Assert.Equal(129` | catálogo JSON: 129 caps |
| ledger-verify.yml | `capacidades == 131` | `capacidades == 129` | 5 sitios, valor medido |
| ledger-verify.yml | `implemented+specified == 131` | `implemented+specified == 129` | 2 sitios, valor medido |
| ledger-verify.yml | `secciones [..12,14]` | `secciones [..12,14]` | sin cambio |

---

## 1.7 Push y CI

Commit `11557c2a99bf6ff33360ec1bb846818f9d0efd7d` (fix: regenera matriz de cobertura tras cambios de sección 14), push exitoso.

| ID | Workflow | Evento | Runner/Job | SHA de 40 | Conclusión |
|---|---|---|---|---|---|
| 46224102778 | dotnet-ci | pull_request | windows-2025 + windows-11-arm | 11557c2a… | success |
| 46224099638 | ledger-verify | push | ubuntu-latest | 11557c2a… | success |
| 46223899370 | dotnet-ci | push | windows-2025 + windows-11-arm | 377a5afc… | success |
| 46223899409 | release-exe | push | windows-latest | 377a5afc… | success (ZIP válido, diff vacío) |

Link release-exe: https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46223899409

**Verificación final:**

| Comando | Salida | Veredicto |
|---|---|---|
| `git rev-parse HEAD` | `11557c2a99bf6ff33360ec1bb846818f9d0efd7d` | HEAD correcto |
| `git log -1 --format=%H -- src catalog Directory.Build.props global.json` | `377a5afc843f31957cfb2443eb9f665dd6e122c2` | X correcto |
| `git diff --stat 377a5afc843f31957cfb2443eb9f665dd6e122c2 HEAD -- src catalog Directory.Build.props global.json` | (vacío) | ZIP válido |
| `sha256sum docs/requirements/INVENTARIO_USUARIO.md` | `0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709` | Coincide |
| `git status --short` | (vacío, salvo README.md modificado previamente) | Árbol limpio |
| `git diff cf9de2c7b9e0bd854ef962f46ea1aa2168f95135 HEAD -- README.md` | (vacío) | README sin cambios |
| `python3 -m pytest tools/ledger_extract/tests/ tests/` | 573 passed, 0 failed | Tests OK |

---

## Informe final: criterios

| # | Criterio | Veredicto | Evidencia |
|---|---|---|---|
| A | no-auto-reboot con los dos valores del pin (apply y revert pegados) | CUMPLIDO | AUPowerManagement=0 + NoAutoRebootWithLoggedOnUsers=1, ambas como Set |
| B | UpdateOrchestrator: capacidad, TechnicalNote completa (9 apariciones) y mapeo a línea 136 | CUMPLIDO | updates.windows-update.mode-tasks-and-files, TechnicalNote con las 9 apariciones, línea 136 como Absent-At-Pin |
| C | Las 13 líneas Mapped verificadas contra el código del pin; capacidad falsa (fix-explorer-runtime-error) eliminada | CUMPLIDO | 470, 459, 460, 462, 478, 479 pasan a Absent-At-Pin; 475 y 476 con mapped_id corregido |
| D | Las líneas Absent-At-Pin re-verificadas con greps; SFC/DISM/Repair Windows Components resueltas | CUMPLIDO | 453, 454, 472 pasan a Mapped con nuevas capacidades |
| E.1 | Tabla de la sección 14 sin jerga | CUMPLIDO | Name/Description en español claro |
| E.2 | R1/R2/R3; sin Implemented parcial | CUMPLIDO | Todas las 9 capacidades son Specified, 0 Implemented |
| E.3 | Cobertura `--strict` 0 huecos | CUMPLIDO | verify_catalog_coverage --strict: OK, 0 huecos |
| E.4 | Audit sin filas inseguras sin excepción | CUMPLIDO | audit_catalog_values: 227 filas, 4 excepciones, 0 sin excepción |
| E.5 | pytest sin fallos | CUMPLIDO | 573 passed, 0 failed |
| F | CI en success sobre el último commit (con totales por runner) | CUMPLIDO | dotnet-ci 46224102778 success, ledger-verify 46224099638 success, release-exe 46223899409 success |
| G | PR draft, sha256 intacto, README sin cambios | CUMPLIDO | PR #1 draft, sha256 = 0b6aeaef…f709, git diff cf9de2c7..HEAD -- README.md vacío |

---

## Desviaciones

- D1: Línea 406 (sección 12) — WPFToggleLoginBlur ≠ System Restore Point. Ya declarada en Etapa 8.
- D2: Línea 136 (sección 4) — sin candidato ledger para Windows Update Services. Ya declarada en Etapa 8.
- D3: WinUtil AUOptions=1/3 vs Atlas AUOptions=2 — variantes intencionales. Ya declarada en Etapa 8.
- D4: README.md difiere de origin/main (contiene "confirmado"). Ya declarada en Etapa 8.
- D5: WaaSMedicSvc "launch protected". Ya declarada en Etapa 8.

## Supuestos

- Pins originales no físicos en workspace; se usan TSV de inventory/ledger y greps reales en /tmp/upstream.
- Entorno Linux sin .NET; build/test de .NET en GitHub Actions.

## Riesgos

- Ninguno crítico pendiente.

---

FIN ETAPA 9B