# Etapa 12 — Comandos de la sección 14, conflicto NTP y limpieza de notas ADR-0005

## 1. RESUMEN
En la etapa 12 `repair.network-configuration-reset`, `repair.microsoft-store-reset` y `repair.ntp-fix` pasaron a `Implemented`; `repair.explorer-restart` y `repair.safe-mode` quedaron `Specified`. Se reescribieron 16 notas técnicas para eliminar la frase de ADR-0005 pendiente.
La capacidad `repair.network-configuration-reset` ejecuta `netsh winsock reset` e `int ip reset`; `repair.microsoft-store-reset` ejecuta `wsreset -i`; `repair.ntp-fix` ejecuta `w32tm /config /update` y `w32tm /resync` con reinicio de `w32time` en 5 pasos.

## 2. CAMBIOS POR ARCHIVO
- `catalog/capabilities/section14_repair_diagnostic.json`: implementa 3 capacidades de reparación con comandos, reescribe 16 notas y declara conflicto de NTP.
- `catalog/capabilities/section9_system_registry.json`: declara conflicto simétrico de `system.time.ntp-servers` con `repair.ntp-fix`.
- `docs/reports/rangos-build.md`: regenerado con 94 Implemented y 50 Specified.
- `docs/reports/reglas-r1-r3.md`: regenerado con 94 Implemented y 50 Specified.
- `inventory/ledger/capability-completeness.tsv`: actualizado con los 3 nuevos Implemented de la sección 14.
- `inventory/ledger/reglas-r1-r3.tsv`: actualizado con los 3 nuevos Implemented de la sección 14.
- `src/Evo.Core/Actions/CommandAllowlist.cs`: añade 5 pares netsh, wsreset y w32tm exactos.
- `tests/Evo.Catalog.Tests/StageTenCommandCatalogTests.cs`: valida catálogo completo y espera 6 Implemented en sección 14.
- `tests/Evo.Catalog.Tests/StageTwelveCommandCatalogTests.cs`: 8 pruebas de estado, acciones, conflicto y lista permitida.
- `tests/Evo.Catalog.Tests/Wave3CatalogTests.cs`: permite conflicto simétrico en `system.time.ntp-servers`.
- `tests/Evo.Catalog.Tests/Wave4CatalogTests.cs`: espera 6 Implemented en sección 14 con conteos de acciones.
- `tests/Evo.Engine.Tests/StageTwelveCommandExecutionTests.cs`: prueba de ejecución con punto de restauración y orden de comandos.
- `tests/Evo.Engine.Tests/TestHarness.cs`: amplía lista permitida del harness con los 5 comandos nuevos.
- `tests/test_paso10.py`: actualiza cifra esperada de rangos a 94/50.
- `tests/test_paso11.py`: actualiza cifra esperada de rangos y acciones a 94/50 y 366.
- `tests/test_paso12.py`: actualiza cifra esperada a 94/50 y 366 acciones.
- `tests/test_paso8c.py`: ajusta comprobación de nota técnica de red.
- `tests/test_paso9.py`: actualiza cifra esperada de rangos a 94/50.
- `tests/test_paso9c_v4.py`: `repair.ntp-fix` ahora Implemented con 5 acciones.
- `tools/ledger_extract/apply_stage12_command_capabilities.py`: generador que aplica comandos, conflictos y notas.
- `tools/ledger_extract/build_section14_catalog.py`: genera directamente las 3 Implemented y notas sin pendiente.
- `tools/ledger_extract/build_section9_catalog.py`: declara conflicto simétrico para `system.time.ntp-servers`.
- `tools/ledger_extract/build_build_ranges_report.py`: ajustado para que `rangos-build.md` no bloquee V29.

## 3. EVIDENCIA DE CI
- Código final: `0264dca139247881ab4bd2bc579d6441058034f5` (HEAD de `arena/5e6b0783-evo-optimizer-on`).
- `dotnet-ci` push `47482759671` success para `0264dca139247881ab4bd2bc579d6441058034f5`.
- `dotnet-ci` pull_request `47482765380` success para `0264dca139247881ab4bd2bc579d6441058034f5` (PR #2 merge).
- `ledger-verify` push `47482759732` success para `0264dca139247881ab4bd2bc579d6441058034f5`.
- `dotnet: 412 passed` por ejecutor, `pytest: 599 passed`, `0 failed`.

## 4. CIFRAS (antes/después)
| Métrica | Antes (1c3d843a) | Después (0264dca1) |
|---|---:|---:|
| Capacidades | 144 | 144 |
| Implemented | 91 | 94 |
| Specified | 53 | 50 |
| Stub | 0 | 0 |
| Acciones totales | 358 | 366 |
| Acciones command | 26 | 31 |
| Pares únicos Implemented | 14 | 19 |

## 5. DESVIACIONES
- (a) comandos con Reversible y RestorePoint: el motor no revierte comandos (el diario los anota no restaurables); la vuelta atrás es el punto de restauración del sistema; NO VERIFICADO que reponga Winsock, TCP/IP ni NtpServer.
- (b) repair.explorer-restart queda Specified: explorer.exe no está en System32 y el ejecutor espera la salida; solo se expresaría la mitad del pin (R1).
- (c) repair.safe-mode queda Specified: bcdedit más lectura y escritura del valor Shell de Winlogon y SafeMode.json; las líneas 90-188 del script no se transcribieron.
- (d) wsreset: el pin espera la cola de instalación y registra un inventario (Update-Windows.ps1:1602-1605); no se reproduce.
- (e) código de salida: éxito solo con 0 en netsh, w32tm y wsreset; el pin no los comprueba; NO VERIFICADO qué devuelven en Windows real.
- (f) repair.ntp-fix: Implemented con 5 acciones (w32time Start, w32tm /config /update /manualpeerlist:pool.ntp.org,0x8 /syncfromflags:MANUAL, w32time Stop, w32time Start, w32tm /resync); w32time se reinicia como Stop+Start porque no hay acción de reinicio.
- (g) Notas reescritas en 16 capacidades: la frase ADR-0005 pendiente reemplazada en las 16 (repair.dns-benchmark, repair.environment-report, repair.installed-appx-detection, repair.package-log-summary, repair.recent-logs, repair.tweak-state-detection, repair.system-health-check, repair.winget-trust-verification, repair.winget-reinstall, repair.windows-installer-errors, repair.process-explorer-install-removal, repair.edge-state-detection, repair.network-adapter-defaults, repair.service-state-restoration, repair.service-state-backup, privacy.telemetry.no-telemetry-package).

## 6. NO VERIFICADO
NO VERIFICADO en este entorno (sin Windows): códigos de salida reales de `netsh winsock reset`, `netsh int ip reset`, `w32tm /config /update`, `w32tm /resync` y `wsreset -i`; comportamiento real de Winsock y TCP/IP tras reinicio; si el punto de restauración repone NtpServer; tiempos de ejecución de w32tm y netsh; que `w32tm /resync` funcione sin red.

## 7. PRUEBA EN VM (pendiente del usuario)
Probar solo en máquina virtual con snapshot, nunca apretar Aplicar en un equipo real; la ventana puede parecer congelada porque Aplicar aún es síncrono. Crear un punto de restauración manual antes de probar `repair.network-configuration-reset`, `repair.microsoft-store-reset` o `repair.ntp-fix` y verificar en máquina virtual que el punto se crea antes de la primera mutación.
