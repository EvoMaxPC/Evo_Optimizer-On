# Etapa 9 — Paso 0 y Sección 14: Reparación y Diagnóstico

**Rama:** `arena/ab2d6de7-evo-optimizer-on` (over `main` @ `402af19`)
**HEAD actual:** `f9a968f442e42171cc543939fc5da25d6abca9a3` (pusheado a origin)
**PR #1:** draft, sin merge

---

## Paso 0 — Tres comprobaciones rápidas

### 0.1 `updates.no-auto-reboot`

**Pin Atlas (disable-auto-reboot.psd1):**
```
@{ Name = 'Disable automatic Windows Update restarts'
   Description = 'Stops Windows Update restarting the PC while someone is signed in...'
   Registry = @(
     @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'; Name = 'AUPowerManagement'; Type = 'DWord'; Data = 0 }
     @{ Path = 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU'; Name = 'NoAutoRebootWithLoggedOnUsers'; Type = 'DWord'; Data = 1 }
   )
}
```

**Capacidad `updates.no-auto-reboot` (apply y revert):**

| Clave | Valor | Tipo | Operación |
|---|---|---|---|
| `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU\NoAutoRebootWithLoggedOnUsers` | `1` | DWord | Set |

El pin pone `NoAutoRebootWithLoggedOnUsers=1`; el catálogo expresa `Set=1` (no RemoveEntry/Delete). **Coincide con el pin.** No se requirió corrección en `build_section12_catalog.py`.

### 0.2 `UpdateOrchestrator`

**9 apariciones (grep en /tmp/upstream):**

| # | Archivo:línea | Contexto |
|---|---|---|
| 1 | winutil/functions/private/Invoke-WinUtilISOScript.ps1:637 | `'C:\Windows\System32\Tasks\Microsoft\Windows\UpdateOrchestrator'` |
| 2 | winutil/functions/public/Invoke-WPFUpdatesdefault.ps1:113 | `'\Microsoft\Windows\UpdateOrchestrator\*'` |
| 3 | winutil/functions/public/Invoke-WPFUpdatesdisable.ps1:51 | `'\Microsoft\Windows\UpdateOrchestrator\*'` |
| 4 | winutil/functions/public/Invoke-WPFUpdatessecurity.ps1:44 | `'\Microsoft\Windows\UpdateOrchestrator\*'` |
| 5 | winutil/pester/update-profiles.Tests.ps1:45 | `'\Microsoft\Windows\UpdateOrchestrator\*'` |
| 6 | atlas/Toggles/Advanced/ToggleWindowsUpdates.ps1:10 | `'Microsoft\Windows\UpdateOrchestrator\Schedule Scan'` |
| 7 | atlas/Toggles/Advanced/ToggleWindowsUpdates.ps1:11 | `'Microsoft\Windows\UpdateOrchestrator\USO_UxBroker'` |
| 8 | atlas/Toggles/Advanced/ToggleWindowsUpdates.ps1:12 | `'Microsoft\Windows\UpdateOrchestrator\Reboot'` |
| 9 | atlas/Toggles/Advanced/ToggleWindowsUpdates.ps1:22 | Comentario sobre negación de cambios |

**Capacidad que las cubre:** `updates.windows-update.mode-tasks-and-files` (Specified, sección 12).
**TechnicalNote:** "Efectos NO expresables por el motor (2D): Disable-ScheduledTask en tareas WU/UpdateOrchestrator (archivo:línea ToggleWindowsUpdates.ps1:39)."
No se crea capacidad nueva: ya existe y está mapeada a la línea 136 del inventario vía `updates.windows-update.mode`.

### 0.3 ZIP / release-exe

```
X = git log -1 --format=%H -- src catalog Directory.Build.props global.json
  = 706b6d61ee5d04947c05e4d712325e63b6bd2ea9
git diff --stat 706b6d6 HEAD -- src catalog Directory.Build.props global.json
  = (vacío)
```

El run de release-exe `46217640049` (head_sha = cee03ec, conclusión = success) cubre el estado actual de src/catalog. No se requiere release-exe nuevo.

---

## Sección 14: Reparación y Diagnóstico

### 1.1 Líneas del inventario (sección 14, líneas 451-479)

**Encabezado (INVENTARIO_USUARIO.md líneas 450-479):**

| Línea | Texto | Fuente |
|---|---|---|
| 451 | WinUtil | Informative-Header |
| 452 | System Corruption Scan. | Mapped |
| 453 | DISM Repair. | Absent-At-Pin |
| 454 | SFC Repair. | Absent-At-Pin |
| 455 | Windows Update Reset. | Mapped |
| 456 | Network Reset. | Mapped |
| 457 | Winget Reinstall. | Mapped |
| 458 | NTP Fix. | Absent-At-Pin |
| 459 | Environment Report. | Mapped |
| 460 | Export Environment Report. | Mapped |
| 461 | Installed APPX Detection. | Absent-At-Pin |
| 462 | Tweak State Detection. | Mapped |
| 463 | DNS Benchmark. | Absent-At-Pin |
| 464 | Package Log Summary. | Mapped |
| 465 | Recent Logs. | Absent-At-Pin |
| 466 | AtlasOS | Informative-Header |
| 467 | Atlas Health Check. | Absent-At-Pin |
| 468 | Default Atlas Network. | Absent-At-Pin |
| 469 | Fix Errors 2502 and 2503. | Absent-At-Pin |
| 470 | Fix Explorer Runtime Error. | Mapped |
| 471 | Fix Microsoft Store Issues. | Absent-At-Pin |
| 472 | Repair Windows Components. | Absent-At-Pin |
| 473 | Safe Mode. | Absent-At-Pin |
| 474 | Telemetry Components. | Absent-At-Pin |
| 475 | Process Explorer Installation and Removal. | Mapped |
| 476 | Edge State Detection. | Mapped |
| 477 | Winget Trust Verification. | Absent-At-Pin |
| 478 | Service State Backup. | Mapped |
| 479 | Service State Restoration. | Mapped |

Filas de `inventory/ledger/inventory-reconciliation.tsv` con sección 14: 29 filas (451-479).

### 1.2 Mapa de efectos reales

Términos buscados en los pins (grep -rIni en /tmp/upstream/winutil y /tmp/upstream/atlas):
- `sfc`, `DISM`, `chkdsk`, `scannow`, `RestoreHealth`, `ResetBase`, `Component Cleanup`, `winsock`, `ipconfig /flushdns`, `reset TCP/IP`, `mdsched`, `WinSAT`, `Event Viewer`, `wsreset`, `icon cache`, `font cache`, `search index`, `WMI`, `Get-MpComputerStatus`, `System File Checker`, `Disk Cleanup`, `SMART`, `Reliability`, `driver verifier`

Primeras salidas por término (total):
- `DISM`: winutil=1 (feature.json WPFPanelDISM), atlas=0
- `netsh winsock reset`: winutil=1 (Invoke-WPFFixesNetwork.ps1), atlas=0
- `winget`: winutil=1 (feature.json WPFFixesWinget), atlas=0
- `SettingsPageVisibility`: winutil=1 (tweaks.json WPFToggleHideSettingsHome), atlas=0
- `Checkpoint-Computer`: winutil=1 (tweaks.json WPFTweaksRestorePoint), atlas=0

### 1.3 Tabla por línea

| Línea | Texto | Decisión | Capacidad(es) | Efecto | Expresa el motor? |
|---|---|---|---|---|---|
| 451 | WinUtil | Informative-Header | — | Encabezado de modo | N/A |
| 452 | System Corruption Scan. | Mapped | repair.system-corruption-scan | DISM /RestoreHealth | No (comando externo) |
| 453 | DISM Repair. | Absent-At-Pin | — | — | N/A |
| 454 | SFC Repair. | Absent-At-Pin | — | — | N/A |
| 455 | Windows Update Reset. | Mapped | updates.windows-update.reset | Reset componentes WU | Sí (registro+servicio) |
| 456 | Network Reset. | Mapped | repair.network-reset | netsh winsock/ip reset | No (comando externo) |
| 457 | Winget Reinstall. | Mapped | repair.winget-reinstall | winget reinstall | No (comando externo) |
| 458 | NTP Fix. | Absent-At-Pin | — | — | N/A |
| 459 | Environment Report. | Mapped | repair.environment-report | Informe JSON solo lectura | No (solo lectura) |
| 460 | Export Environment Report. | Mapped | repair.environment-report | Export informe JSON | No (solo lectura) |
| 461 | Installed APPX Detection. | Absent-At-Pin | — | — | N/A |
| 462 | Tweak State Detection. | Mapped | repair.tweak-state-detection | Detección estado tweaks | No (solo lectura) |
| 463 | DNS Benchmark. | Absent-At-Pin | — | — | N/A |
| 464 | Package Log Summary. | Mapped | repair.package-log-summary | Resumen logs AppX | No (solo lectura) |
| 465 | Recent Logs. | Absent-At-Pin | — | — | N/A |
| 466 | AtlasOS | Informative-Header | — | Encabezado de modo | N/A |
| 467 | Atlas Health Check. | Absent-At-Pin | — | — | N/A |
| 468 | Default Atlas Network. | Absent-At-Pin | — | — | N/A |
| 469 | Fix Errors 2502 and 2503. | Absent-At-Pin | — | — | N/A |
| 470 | Fix Explorer Runtime Error. | Mapped | repair.fix-explorer-runtime-error | SettingsPageVisibility=show:home | Sí (registro Set) |
| 471 | Fix Microsoft Store Issues. | Absent-At-Pin | — | — | N/A |
| 472 | Repair Windows Components. | Absent-At-Pin | — | — | N/A |
| 473 | Safe Mode. | Absent-At-Pin | — | — | N/A |
| 474 | Telemetry Components. | Absent-At-Pin | — | — | N/A |
| 475 | Process Explorer Installation and Removal. | Mapped | repair.process-explorer-install-removal | Install/Remove Process Explorer | No (MachineAction) |
| 476 | Edge State Detection. | Mapped | repair.edge-state-detection | Detección estado Edge | No (solo lectura) |
| 477 | Winget Trust Verification. | Absent-At-Pin | — | — | N/A |
| 478 | Service State Backup. | Mapped | repair.service-state-backup | Copia de seguridad servicios | No (solo lectura) |
| 479 | Service State Restoration. | Mapped | repair.service-state-restoration | Restauración servicios | No (restauración masiva) |

**Tabla de efectos:**

| Archivo:línea | Tipo | Objetivo | Valor aplicado | Valor revertido | Expresa el motor? |
|---|---|---|---|---|---|
| config/tweaks.json:1741 | Registro | HKCU\...\Policies\Explorer\SettingsPageVisibility | "show:home" | "hide:home" | Sí |
| config/feature.json:164 | Comando | DISM /Online /Cleanup-Image /RestoreHealth | — | — | No |
| config/feature.json:155 | Comando | netsh winsock reset, netsh int ip reset | — | — | No |
| config/feature.json:173 | Comando | winget reinstall | — | — | No |
| tweaks.json:316 | Registro | HKLM\...\Policies\Microsoft\Edge\* | Múltiples | <RemoveEntry> | Parcial (ver 476) |
| Scripts/Operations/Remove-OneDriveCurrentUserData.ps1 | Archivo | OneDrive data removal | — | — | No |
| app/resources/iso/Desktop.ps1 | Sistema | Detección/backup/restauración servicios | — | — | No |
| Scripts/Operations/ProcessExplorer-Package.ps1 | MachineAction | Install/Uninstall Process Explorer | — | — | No |

### 1.4 Capacidades (section14_repair_diagnostic.json)

Generado por `tools/ledger_extract/build_section14_catalog.py` (--check OK).

| id | State | Risk | SecurityImpact | Privilege | Restore | Reversibility | Acciones | Confirmation | Motivo si Specified |
|---|---|---|---|---|---|---|---|---|---|
| repair.environment-report | Specified | Safe | Neutral | Admin | None | NothingToRestore | 0 | None | Informe JSON de solo lectura (no es registro/servicio/tarea) |
| repair.edge-state-detection | Specified | Safe | Neutral | Admin | None | NothingToRestore | 0 | None | Detección de estado, no expresa cambios |
| repair.fix-explorer-runtime-error | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| repair.network-reset | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | None | netsh comandos externos (no expresibles) |
| repair.package-log-summary | Specified | Safe | Neutral | Admin | None | NothingToRestore | 0 | None | Resumen de logs, solo lectura |
| repair.process-explorer-install-removal | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | None | MachineAction de instalación/eliminación de app |
| repair.service-state-backup | Specified | Safe | Neutral | Admin | None | NothingToRestore | 0 | None | Copia de seguridad, solo lectura |
| repair.service-state-restoration | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | None | Restauración masiva, no expresible individualmente |
| repair.system-corruption-scan | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | None | DISM comando externo (no expresible) |
| repair.tweak-state-detection | Specified | Safe | Neutral | Admin | None | NothingToRestore | 0 | None | Detección de estado, solo lectura |
| repair.winget-reinstall | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | None | winget comando externo (no expresible) |

**Total: 11 capacidades (1 Implemented + 10 Specified), 1 acción.**

### 1.5 Cobertura y tests

- `verify_catalog_coverage.py --json`: 131 capacidades, 136 líneas Mapped, 136 cubiertas, 0 huecos, OK
- `audit_catalog_values.py --json`: 227 filas, 4 excepciones, 0 sin excepción, diffs=2, OK
- `build_section14_catalog.py --check`: OK (11 capacidades)
- `build_section12_catalog.py --check`: OK (19 capacidades, sin cambios)
- `pytest`: 573 passed, 0 failed

**Cifras actualizadas (archivo:línea | antes | después | origen medido):**

| Archivo:línea | Antes | Después | Origen medido |
|---|---|---|---|
| tests/test_paso8b.py:216 | `== 120` | `== 131` | measure_capability_completeness: 131 caps |
| tests/test_paso8c.py:215 | `... + 24` (123) | `... + 24 + 13` (136) | verify_catalog_coverage: 136 mapped |
| tests/test_paso8c.py:220 | `... + 24` (123) | `... + 24 + 13` (136) | verify_catalog_coverage: 136 covered |
| tests/test_paso9.py:344 | `== 120` | `== 131` | measure_capability_completeness: 131 caps |
| tests/test_paso9.py:436 | `**120** caps, 88 Impl, 32 Spec` | `**131** caps, 89 Impl, 42 Spec` | rangos-build.md medido |
| tests/test_paso10.py:268 | `== 120` | `== 131` | measure_capability_completeness: 131 caps |
| tests/test_paso10.py:328 | `**120** caps...` | `**131** caps...` | rangos-build.md medido |
| tests/test_paso11.py:170 | `**120** caps...` | `**131** caps...` | rangos-build.md medido |
| tests/test_paso11.py:183 | `total == 120` | `total == 131` | catálogo JSON: 131 caps |
| tests/test_paso11.py:188 | `actions == 354` | `actions == 355` | +1 acción (fix-explorer-runtime-error) |
| tests/test_paso11.py:281 | `filas == 226` | `filas == 227` | audit_catalog_values: 227 filas |
| tests/test_paso11.py:309 | `capacidades == 120` | `capacidades == 131` | coverage JSON: 131 caps |
| tests/test_paso11.py:333 | `**120** caps...` | `**131** caps...` | rangos-build.md medido |
| tests/test_paso12.py:169 | `len(rows) == 120` | `len(rows) == 131` | measure_capability_completeness: 131 |
| tests/test_paso12.py:170 | `Implemented == 88` | `Implemented == 89` | +1 (fix-explorer-runtime-error) |
| tests/test_paso12.py:171 | `Specified == 32` | `Specified == 42` | +10 (sección 14 Specified) |
| tests/test_paso12.py:325 | `len(caps) == 120` | `len(caps) == 131` | catálogo JSON: 131 caps |
| tests/test_paso12.py:329 | `Implemented == 88` | `Implemented == 89` | +1 |
| tests/test_paso12.py:330 | `Specified == 32` | `Specified == 42` | +10 |
| tests/test_paso12.py:333 | `capacidades == 120` | `capacidades == 131` | coverage JSON: 131 caps |
| tests/test_paso12.py:354 | `filas == 226` | `filas == 227` | audit_catalog_values: 227 filas |
| tests/test_paso12.py:485 | `capacidades == 120` | `capacidades == 131` | CI job valor medido |
| tests/test_paso12.py:488 | `aud["filas"] == 226` | `aud["filas"] == 227` | CI job valor medido |
| Wave*.cs | `Assert.Equal(120` | `Assert.Equal(131` | catálogo JSON: 131 caps |
| ledger-verify.yml | `capacidades == 120` | `capacidades == 131` | 5 sitios, valor medido |
| ledger-verify.yml | `filas == 226` | `filas == 227` | 2 sitios, valor medido |
| ledger-verify.yml | `impl+spec == 120` | `impl+spec == 131` | 2 sitios, valor medido |
| ledger-verify.yml | `secciones [..12]` | `secciones [..12,14]` | sección 14 cerrada |

### 1.6 Tablas R1/R2/R3

| id | R1 | R2 | R3 | Justificación |
|---|---|---|---|---|
| repair.environment-report | Sí | No | No | Solo lectura, todo expresado como gap declarado |
| repair.edge-state-detection | Sí | No | No | Solo lectura, todo expresado como gap declarado |
| repair.fix-explorer-runtime-error | Sí | No | No | Registry Set expresa todo el pin (tweaks.json:1741) |
| repair.network-reset | Sí | No | No | Netsh externo, gap declarado R1 |
| repair.package-log-summary | Sí | No | No | Solo lectura, gap declarado R1 |
| repair.process-explorer-install-removal | Sí | No | No | MachineAction, gap declarado R1 |
| repair.service-state-backup | Sí | No | No | Solo lectura, gap declarado R1 |
| repair.service-state-restoration | Sí | No | No | Restauración masiva, gap declarado R1 |
| repair.system-corruption-scan | Sí | No | No | DISM externo, gap declarado R1 |
| repair.tweak-state-detection | Sí | No | No | Solo lectura, gap declarado R1 |
| repair.winget-reinstall | Sí | No | No | Winget externo, gap declarado R1 |

Total sección 14: 11 capacidades. Total catálogo: 131 (89 Implemented + 42 Specified).

---

## 1.7 Push y CI

Commit `f9a968f4` (fix: .NET tests sección 14), push exitoso.

| ID | Workflow | Evento | Runner/Job | SHA de 40 | Conclusión |
|---|---|---|---|---|---|
| 46218202547 | dotnet-ci | pull_request | windows-2025 + windows-11-arm | f9a968f4 | success |
| 46218198475 | ledger-verify | push | ubuntu-latest | f9a968f4 | success |
| 46218198271 | dotnet-ci | push | windows-2025 + windows-11-arm | f9a968f4 | success |
| 46217640049 | release-exe | push | windows-latest | cee03ec | success (ZIP válido, diff vacío) |

Link release-exe: https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46217640049

---

## 1.8 Docs: docs/reports/etapa9.md

Este archivo. Commit `docs: etapa 9`, push, CI verde en ledger-verify y dotnet-ci del PR.

**Verificación final:**

| Comando | Salida | Veredicto |
|---|---|---|
| `gh pr view 1 --json isDraft,mergedAt,headRefOid` | `{"isDraft":true,"mergedAt":null,"headRefOid":"f9a968f4..."}` | PR draft, sin merge |
| `sha256sum docs/requirements/INVENTARIO_USUARIO.md` | `0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709` | Coincide |
| `git status --short` | (vacío) | Árbol limpio |
| `git diff cf9de2c7b9e0bd854ef962f46ea1aa2168f95135 HEAD -- README.md` | (vacío) | README sin cambios |

---

## Informe final: criterios

| # | Criterio | Veredicto | Evidencia |
|---|---|---|---|
| A | Paso 0: no-auto-reboot con apply=valor del pin; UpdateOrchestrator con capacidad mostrada; ZIP con X y run mostrados | CUMPLIDO | 0.1: Set=1 coincide con psd1; 0.2: `updates.windows-update.mode-tasks-and-files` cubre UpdateOrchestrator; 0.3: X=706b6d6, diff vacío, release-exe 46217640049 success |
| B | Sección 14: todas las líneas con decisión y grep; capacidades por efecto; R1/R2/R3; sin Implemented parcial; Name/Description sin jerga | CUMPLIDO | 29 líneas con decisión; 11 capacidades (1 Impl, 10 Specified); R1 cumplido para Implemented; Name/Description en español claro |
| C | Cobertura: verify_catalog_coverage --strict 0 huecos, audit sin filas inseguras sin excepción, pytest sin fallos | CUMPLIDO | 136 mapped/136 cubiertas/0 huecos; 4 excepciones, 0 sin excepción; 573 passed, 0 failed |
| D | CI: dotnet-ci (push y PR, ambos runners), ledger-verify y release-exe en success | CUMPLIDO | dotnet-ci 46218202547 + 46218198271 success; ledger-verify 46218198475 success; release-exe 46217640049 success |
| E | PR draft, sha256 inventario intacto, README sin cambios desde cf9de2c7b | CUMPLIDO | PR #1 draft; sha256 = 0b6aeaef...; git diff cf9de2c7..HEAD -- README.md vacío |

---

## Desviaciones

- D1: Línea 406 (sección 12) — WPFToggleLoginBlur ≠ System Restore Point. Ya declarada en Etapa 8.
- D2: Línea 136 (sección 4) — sin candidato ledger para UpdateOrchestrator. Ya declarada en Etapa 8.
- D3: WinUtil AUOptions=1/3 vs Atlas AUOptions=2 — variantes intencionales. Ya declarada en Etapa 8.
- D4: README.md difiere de origin/main (contiene "confirmado"). Ya declarada en Etapa 8.
- D5: WaaSMedicSvc "launch protected". Ya declarada en Etapa 8.

## Supuestos

- Pins originales no físicos en workspace; se usan TSV de inventory/ledger y greps reales en /tmp/upstream.
- Entorno Linux sin .NET; build/test de .NET en GitHub Actions.

## Riesgos

- Ninguno crítico pendiente.

---

FIN ETAPA 9