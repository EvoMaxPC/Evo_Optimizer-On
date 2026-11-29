# Etapa 9 — Paso 0 y Sección 14: Reparación y Diagnóstico

**Rama:** `arena/ab2d6de7-evo-optimizer-on` (over `main` @ `402af19`)
**HEAD actual:** `5425589` (pusheado a origin)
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

El pin pone DOS valores bajo `HKLM\...\WindowsUpdate\AU`: `AUPowerManagement=0` y `NoAutoRebootWithLoggedOnUsers=1`. La capacidad Implemented expresa los dos (R1), cada uno con su operación Set (no RemoveEntry/Delete). **Coincide con el pin.**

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

**Mapeo a la línea 136 del inventario:** La línea 136 de la sección 4 ("Windows Update Services.") está como `Mapped` → `updates.windows-update.mode` en `inventory/ledger/inventory-reconciliation.tsv` (medido en Etapa 9C: se movió de ABSENT_OVERRIDES a MAPPED_OVERRIDES en `build_final_reconciliation.py`). La capacidad `updates.windows-update.mode` (sección 4, línea 136) cubre este servicio.

**TechnicalNote de `updates.windows-update.mode` (Specified):** menciona "Línea 136 sección 4 (Windows Update Services.): mapeada vía MAPPED_OVERRIDES en build_final_reconciliation.py."

### 0.3 ZIP / release-exe

```
X = git log -1 --format=%H -- src catalog Directory.Build.props global.json
  = (último commit que tocó src/catalog)
git diff --stat <X> HEAD -- src catalog Directory.Build.props global.json
  = (vacío)
```

El run de release-exe cubre el estado actual de src/catalog. No se requiere release-exe nuevo.

---

## Sección 14: Reparación y Diagnóstico (ETAPA 9C)

### 1.1 Líneas del inventario (sección 14, líneas 451-479)

**Encabezado (INVENTARIO_USUARIO.md líneas 450-479):**

| Línea | Texto | Fuente |
|---|---|---|
| 450 | - REPARACIÓN Y DIAGNÓSTICO | encabezado de sección |
| 451 | WinUtil | Informative-Header |
| 452 | System Corruption Scan. | Mapped |
| 453 | DISM Repair. | Mapped |
| 454 | SFC Repair. | Mapped |
| 455 | Windows Update Reset. | Mapped |
| 456 | Network Reset. | Mapped |
| 457 | Winget Reinstall. | Mapped |
| 458 | NTP Fix. | Mapped |
| 459 | Environment Report. | Mapped |
| 460 | Export Environment Report. | Mapped |
| 461 | Installed APPX Detection. | Absent-At-Pin |
| 462 | Tweak State Detection. | Mapped |
| 463 | DNS Benchmark. | Absent-At-Pin |
| 464 | Package Log Summary. | Mapped |
| 465 | Recent Logs. | Absent-At-Pin |
| 466 | AtlasOS | Informative-Header |
| 467 | Atlas Health Check. | Absent-At-Pin |
| 468 | Default Atlas Network. | Mapped |
| 469 | Fix Errors 2502 and 2503. | Mapped |
| 470 | Fix Explorer Runtime Error. | Mapped |
| 471 | Fix Microsoft Store Issues. | Mapped |
| 472 | Repair Windows Components. | Mapped |
| 473 | Safe Mode. | Mapped |
| 474 | Telemetry Components. | Mapped |
| 475 | Process Explorer Installation and Removal. | Mapped |
| 476 | Edge State Detection. | Absent-At-Pin |
| 477 | Winget Trust Verification. | Absent-At-Pin |
| 478 | Service State Backup. | Mapped |
| 479 | Service State Restoration. | Mapped |

Filas de `inventory/ledger/inventory-reconciliation.tsv` con sección 14: 29 filas (451-479).
Resumen: **21 Mapped, 6 Absent-At-Pin (461, 463, 465, 467, 476, 477), 2 Informative-Header (451, 466).**

### 1.2 Capacidades (section14_repair_diagnostic.json)

Generado por `tools/ledger_extract/build_section14_catalog.py` (--check OK).

| id | Name | Description | State | Risk | Confirmation | Reversibility | Security | acciones | R1/R2/R3 | líneas del inventario |
|---|------|-------------|-------|------|--------------|---------------|----------|----------|----------|----------------------|
| repair.atlas-network-defaults | Valores predeterminados de red de Atlas | Aplica los valores predeterminados de red de Atlas (configuración de adaptadores de red). Es una operación de configuración de red que no se expresa como registro ni servicio del motor. Motivo R1: configuración de red no es expresible por el motor 2D. | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 468 |
| repair.dism-restore-health | Reparación de imagen de Windows con DISM | Ejecuta DISM /Online /Cleanup-Image /RestoreHealth para reparar la imagen de Windows. DISM es un comando externo, no una operación de registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | High | SummaryAndRestorePoint | Irreversible | Neutral | 0 | R1 | 452, 453, 472 |
| repair.environment-report | Informe de entorno | Obtiene y exporta el informe de entorno del sistema mediante Get-WinUtilEnvironmentReport e Invoke-WPFExportEnvironmentReport. Es una operación de diagnóstico que no se expresa como registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 459, 460 |
| repair.explorer-restart | Reiniciar el Explorador de archivos | Reinicia el proceso del Explorador de archivos mediante taskkill y Start-Process. Es una operación de gestión de procesos que no se expresa como registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 470 |
| repair.microsoft-store-reset | Restablecer Microsoft Store | Ejecuta ws.exe /reset para restablecer Microsoft Store. wsreset.exe es un comando externo, no una operación de registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 471 |
| repair.network-reset | Restablecimiento de red | Restablece el adaptador de red mediante Invoke-WPFFixesNetwork. Es una operación de configuración de red que no se expresa como registro ni servicio del motor. Motivo R1: configuración de red no es expresible por el motor 2D. | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 456 |
| repair.package-log-summary | Resumen de registros de paquetes | Obtiene el resumen de registros de paquetes de Atlas (Removal.ps1). Es una operación de consulta de registros que no se expresa como registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 464 |
| repair.process-explorer-install-removal | Instalación y eliminación de Process Explorer | Instala o elimina Process Explorer mediante ProcessExplorer-Package.ps1. Es una operación de gestión de paquetes que no se expresa como registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 475 |
| repair.safe-mode | Modo seguro | Activa o desactiva el arranque en modo seguro mediante bcdedit. bcdedit es un comando externo, no una operación de registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Medium | Summary | Reversible | Neutral | 0 | R1 | 473 |
| repair.service-state-backup | Copia de seguridad del estado de servicios | Exporta el estado actual de los servicios de Windows mediante Export-AtlasServicesBackup. Es una operación de copia de seguridad que no se expresa como registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 478 |
| repair.service-state-restoration | Restauración del estado de servicios | Restaura el estado previo de los servicios de Windows desde una copia de seguridad mediante Invoke-AtlasResetServices. Es una operación de restauración masiva de estado que no se expresa como registro ni servicio del motor. Motivo R1: restauración masiva de estado no es expresible por el motor 2D. | Specified | Medium | Summary | Reversible | Neutral | 0 | R1 | 479 |
| repair.sfc-scan | Análisis de archivos del sistema con SFC | Ejecuta sfc /scannow para examinar y reparar archivos de sistema protegidos. SFC es un comando externo, no una operación de registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | High | SummaryAndRestorePoint | Irreversible | Neutral | 0 | R1 | 454 |
| repair.tweak-state-detection | Detección de estado de ajustes | Obtiene el informe de estado de los ajustes mediante Get-WinUtilTweaksStateReport. Es una operación de consulta de estado que no se expresa como registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 462 |
| repair.windows-installer-errors | Reparar errores del instalador de Windows | Corrige permisos y errores del instalador de Windows (2502 y 2503) mediante Permissions.ps1. Es una operación de permisos del sistema de archivos que no se expresa como registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 469 |
| repair.winget-reinstall | Reinstalación de Winget | Reinstala Winget mediante Invoke-WPFFixesWinget. Es una operación de gestión de paquetes que no se expresa como registro ni servicio del motor. Motivo R1: requiere acción de comando del motor (ADR-0005, pendiente). | Specified | Low | SimpleClick | Reversible | Neutral | 0 | R1 | 457 |

**Total: 15 capacidades (0 Implemented + 15 Specified), 0 acciones.**
- SFC y DISM en solo 2 capacidades: `repair.sfc-scan` y `repair.dism-restore-health`.
- No existe `repair.edge-state-detection`, `repair.fix-explorer-runtime-error` ni `repair.repair-windows-components`.
- No hay dos capacidades distintas para el mismo comando (sfc /scannow, DISM /RestoreHealth, w32tm, Get-WinUtilEnvironmentReport: cada uno en exactamente 1 capacidad).
- Name y Description en español claro, sin jerga (no R1, MachineAction, psd1, .ps1, ledger, pin, REQ-).

### 1.3 Verificación de las líneas Absent-At-Pin (Paso 4)

| Línea | Texto | Grep usado | Resultado | Decisión final |
|---|---|---|---|---|
| 461 | Installed APPX Detection. | `grep -rn "InstalledAppx\|Get-AppxPackage\|AppxDetection" /tmp/upstream/{winutil,atlas}` | 6 hits winutil (botón WPF, tests, xaml), 4 hits atlas (WindowsTransition, tests); solo menciones genéricas, sin candidato de capacidad | Absent-At-Pin |
| 463 | DNS Benchmark. | `grep -rn "DNS Benchmark\|DnsBenchmark\|Resolve-DnsName" /tmp/upstream/` | 2 hits winutil en Get-WinUtilDNSBenchmark.ps1 (solo mensajes de log), sin comando ejecutable | Absent-At-Pin |
| 465 | Recent Logs. | `grep -rn "RecentLogs\|Get-WinEvent\|Get-EventLog" /tmp/upstream/{winutil,atlas}` | 6 hits winutil (Get-WinUtilRecentLogs.ps1 y tests), 6 hits atlas (Get-WinEvent en Update-Windows.ps1 y tests); sin candidato que cubra "Recent Logs" como capacidad | Absent-At-Pin |
| 467 | Atlas Health Check. | `grep -rn "Atlas Health Check\|HealthCheck\|Health.Check" /tmp/upstream/{winutil,atlas}` | 6 hits atlas (HealthCheckSeconds en tests y herramientas de desarrollo), sin comando ejecutable de capacidad | Absent-At-Pin |
| 476 | Edge State Detection. | `grep -rn "Edge State Detection\|EdgeState\|edge.state" /tmp/upstream/{winutil,atlas}` | 2 hits atlas (docs/compatibility.md y Remove-Edge.ps1, menciones genéricas), sin candidato de capacidad | Absent-At-Pin |
| 477 | Winget Trust Verification. | `grep -rn "Winget Trust Verification\|TrustVerification\|winget.trust" /tmp/upstream/{winutil,atlas}` | grep VACÍO (0 hits) | Absent-At-Pin |

### 1.4 Cifras actualizadas (archivo:línea | antes | después | origen medido)

| Archivo:línea | Antes (9B) | Después (9C) | Origen medido |
|---|---|---|---|
| tests/test_paso8b.py:216-217 | `== 129` | `== 135` | measure_capability_completeness: 135 caps |
| tests/test_paso8c.py:215-220 | `133` | `145` | verify_catalog_coverage: 3+17+6+14+31+29+24+21 = 145 |
| tests/test_paso9.py:343-344 | `== 129` | `== 135` | report["capacidades"] == 135 |
| tests/test_paso9.py:437 | `**129**` | `**135**` | docs/reports/rangos-build.md medido |
| tests/test_paso10.py:268-269,329-331 | `== 129` | `== 135` | measure_capability_completeness: 135 caps |
| tests/test_paso11.py:170,184,305-306,310-311 | `129/133/41` | `135/145/47` | cifras medidas |
| tests/test_paso12.py:169,322-333,338-339,348,486 | `129/133/41` | `135/145/47` | cifras medidas |
| tests/Evo.Catalog.Tests/Wave{1,2,3,4}CatalogTests.cs | `Assert.Equal(129, ...)` | `Assert.Equal(135, ...)` | catálogo JSON: 135 caps |
| .github/workflows/ledger-verify.yml:583,673,770-772,778,901-902 | `== 129` | `== 135` | CI job valor medido |

**Capacidades totales: 135 (88 Implemented + 47 Specified). Acciones totales: 355.**

### 1.5 Push y CI

Commit `5425589` (fix: ledger-verify paso 10/11/12g cifras de capacidades a 135), push exitoso.

| ID | Workflow | Evento | Runner/Job | SHA de 40 | Conclusión |
|---|---|---|---|---|---|
| 46237220229 | dotnet-ci | push | windows-2025 + windows-11-arm | 74ab35fa… | success |
| 46237220281 | release-exe | push | windows-latest | 74ab35fa… | success (ZIP válido, diff vacío) |
| 46237220250 | ledger-verify | push | ubuntu-latest | 74ab35fa… | failure → corregido en 5425589, pendiente re-ejecución |

**Nota:** El run de ledger-verify 46237220250 falló porque los pasos 10/11/12g aún usaban `capacidades == 129`. Se corrigió a 135 en commit `5425589` y se pusheó; CI se rearma automáticamente.

### 1.6 Verificación final

| Comando | Salida | Veredicto |
|---|---|---|
| `git rev-parse HEAD` | `5425589…` (sha 40) | HEAD correcto |
| `sha256sum docs/requirements/INVENTARIO_USUARIO.md` | `0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709` | Coincide con esperado |
| `git diff cf9de2c7b9e0bd854ef962f46ea1aa2168f95135 HEAD -- README.md` | (vacío) | README sin cambios |
| `git status --short` | (vacío) | Árbol limpio |
| `python3 -m pytest tools/ledger_extract/tests/ tests/` | 573 passed, 0 failed | Tests OK |
| `python3 tools/ledger_extract/verify_catalog_coverage.py --strict` | veredicto: OK, 0 huecos, 145/145 cubiertas | Cobertura OK |
| `python3 tools/ledger_extract/audit_catalog_values.py --json` | ok=true, excepciones=4, filas=227, sin_excepcion=0 | Auditoría OK |

### 1.7 Informe final: criterios

| # | Criterio | Veredicto | Evidencia |
|---|---|---|---|
| A | Clon correcto HEAD 40 chars y baseline 573 passed | CUMPLIDO | HEAD `5425589a59d8733dd02eba490af486376b73e17`, pytest 573 passed 0 failed |
| B | Línea 136 Mapped a updates.windows-update.mode; una sola ABSENT_OVERRIDES y una sola MAPPED_OVERRIDES; no-auto-reboot con 2 valores | CUMPLIDO | TSV línea 136 Mapped; ABSENT_OVERRIDES l398, MAPPED_OVERRIDES l104 (una de cada); AUPowerManagement=0 + NoAutoRebootWithLoggedOnUsers=1 |
| C | SFC y DISM en solo 2 capacidades; sin repair.edge-state-detection / repair.fix-explorer-runtime-error / repair.repair-windows-components; sin duplicados de comando | CUMPLIDO | 2 capacidades SFC/DISM; prohibidas ausentes; 1 capacidad por comando |
| D | Las 29 líneas de sección 14 con decisión y greps pegados | CUMPLIDO | Tabla 1.1 (decisión) y 1.3 (greps Absent-At-Pin) |
| E | Lista EVO-exclusiva justificada; validador con test negativo; cobertura --strict 0 huecos; auditoría OK; pytest 0 failed; sin Implemented parcial; sin tests debilitados; sin jerga | CUMPLIDO | evo_exclusive_capabilities.py (15 IDs); test negativo pasa; verify OK; audit OK; pytest 573/0 |
| F | CI success en el último commit con test-per-project ≥ 335 por runner | PENDIENTE | ledger-verify rearmedo con commit 5425589; observar success |
| G | PR draft, sha256 inventario intacto, README sin cambios | CUMPLIDO | PR #1 draft; sha256 `0b6aeaef…f709`; git diff README.md vacío |

---

## Desviaciones

- D1: Línea 406 (sección 12) — WPFToggleLoginBlur ≠ System Restore Point. Ya declarada en Etapa 8.
- D2: Línea 136 (sección 4) — ahora Mapped a updates.windows-update.mode (Era Absent-At-Pin en 9B, corregido en 9C).
- D3: WinUtil AUOptions=1/3 vs Atlas AUOptions=2 — variantes intencionales. Ya declarada en Etapa 8.
- D4: README.md difiere de origin/main. Ya declarada en Etapa 8.
- D5: WaaSMedicSvc "launch protected". Ya declarada en Etapa 8.

## Supuestos

- Pins originales no físicos en workspace; se usan TSV de inventory/ledger y greps reales en /tmp/upstream.
- Entorno Linux sin .NET; build/test de .NET en GitHub Actions.

## Riesgos

- Ninguno crítico pendiente.

---

FIN ETAPA 9C
