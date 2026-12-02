# ETAPA 9C — cierre E14

## 1. Cifras finales medidas

Medición directa de `catalog/capabilities/*.json`, conciliación versionada, pruebas ejecutadas y reportes publicados en `ci-report`.

| Medición | Resultado |
|---|---:|
| Capacidades | 144 |
| Implemented | 88 |
| Specified | 56 |
| Stub | 0 |
| Acciones de catálogo | 355 |
| Capacidades Irreversible | 17 |
| Filas de conciliación | 588 |
| Pytest | 599 passed |

### IDs Irreversible — conteo medido 17

`cleanup.recycle.bin`, `cleanup.winsxs.component`, `cleanup.winsxs.resetbase`, `debloat.appx.consumer`, `debloat.copilot.remove`, `debloat.cortana.remove`, `debloat.drivers.logitech`, `debloat.drivers.razer`, `debloat.edge.remove`, `debloat.explorer.auto-folder-discovery`, `debloat.network.adobe-blocklist`, `debloat.onedrive.uninstall`, `debloat.telemetry.appx`, `repair.dism-restore-health`, `repair.network-configuration-reset`, `repair.sfc-scan`, `repair.winget-reinstall`

### Conciliación por status

| Status | Filas |
|---|---:|
| Absent-At-Pin | 281 |
| EVO-Exclusive | 37 |
| Informative-Header | 71 |
| Mapped | 194 |
| Mapped-To-App | 5 |

### Conciliación por sección

| Sección | Filas por status |
|---:|---|
| 1 | Absent-At-Pin=23; EVO-Exclusive=1; Informative-Header=2; Mapped=3 |
| 2 | Absent-At-Pin=23; Informative-Header=2; Mapped=17 |
| 3 | Absent-At-Pin=34; Informative-Header=2; Mapped=6 |
| 4 | Absent-At-Pin=9; Informative-Header=3; Mapped=14 |
| 5 | Absent-At-Pin=18; Informative-Header=3; Mapped=7 |
| 6 | Absent-At-Pin=12; EVO-Exclusive=11; Informative-Header=3; Mapped=6 |
| 7 | Absent-At-Pin=10; EVO-Exclusive=10; Informative-Header=2; Mapped=7 |
| 8 | Absent-At-Pin=15; Informative-Header=2; Mapped=4 |
| 9 | Absent-At-Pin=25; Informative-Header=2; Mapped=31 |
| 10 | Absent-At-Pin=17; Informative-Header=2; Mapped=29 |
| 11 | Absent-At-Pin=20; Informative-Header=2; Mapped=4 |
| 12 | Absent-At-Pin=2; Informative-Header=2; Mapped=24 |
| 13 | Absent-At-Pin=13; Informative-Header=3; Mapped=9 |
| 14 | Informative-Header=2; Mapped=27 |
| 15 | Absent-At-Pin=23; Informative-Header=3; Mapped=1; Mapped-To-App=5 |
| 16 | Absent-At-Pin=35; Informative-Header=4; Mapped=5 |
| 17 | Absent-At-Pin=2; EVO-Exclusive=15; Informative-Header=32 |

Sección 14: 29 registros entre 451 y 479; 29 filas totales, con 27 Mapped y 2 Informative-Header.

### Pytest

Comando medido: `pytest tools/ledger_extract/tests/ tests/ -q 2>&1 | tail -5` (con `PYTHONPATH=.:/tmp/pylibs` y `PATH=/tmp/pylibs/bin:$PATH` para resolver imports y pytest en este entorno).

```text
........................................................................ [ 12%]
........................................................................ [ 24%]
........................................................................ [ 36%]
........................................................................ [ 48%]
........................................................................ [ 60%]
........................................................................ [ 72%]
........................................................................ [ 84%]
........................................................................ [ 96%]
.......................                                                  [100%]
599 passed in 41.94s
```

### .NET por runner — run de ENTREGA 3

| Evento | Runner | Por proyecto (`total=passed`, failed=0) | Total |
|---|---|---|---|
| push | windows-2025 | App 30; Catalog 81; Core 34; Detection 35; Engine 142; Windows 14 | 336 passed, 0 failed |
| push | windows-11-arm | App 30; Catalog 81; Core 34; Detection 35; Engine 142; Windows 14 | 336 passed, 0 failed |
| pull_request | windows-2025 | App 30; Catalog 81; Core 34; Detection 35; Engine 142; Windows 14 | 336 passed, 0 failed |
| pull_request | windows-11-arm | App 30; Catalog 81; Core 34; Detection 35; Engine 142; Windows 14 | 336 passed, 0 failed |

Fuente: `ci-report/runs/46805967170-dotnet-windows-{2025,11-arm}/` y `ci-report/runs/46805974022-dotnet-windows-{2025,11-arm}/`, archivos `test-per-project.txt` y `test-summary.txt`.

### Auditoría de valores

| Métrica | Resultado medido |
|---|---:|
| Filas de auditoría | 227 |
| differs | 2 |
| Excepciones declaradas | 4 |
| Sin excepción | 0 |
| equals-apply | 178 |
| equals-on | 20 |
| equals-off | 1 |
| equals-original | 1 |
| no-source | 25 |
| Veredicto | OK |

## 2. Cadena de commits medida en F1-h

El listado es la salida de `git log --format='%H %s' 28315b034cfaab6e35ae95405300415d19c148bb..HEAD`, tomada antes del commit documental de este archivo. Cada fila conserva el mensaje del commit como resumen de su cambio.

| SHA | Resumen registrado |
|---|---|
| `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` | fix: etapa 9c - texto de usuario, winget y edge |
| `bbc842aec7b930e217c52f5e1bc802db53caf911` | fix: etapa 9c - procedencia, marcas y reversibilidad |
| `f0fabcdf1ef2312206cd03b381196e2eb9ea1659` | fix: etapa 9c - marca, citas, r3 y adr |
| `4765c8523b3e3ae2a2cede1abd55791f9fa1fadb` | fix: etapa 9c - marca y cita en seccion 14 |
| `b6b78ec0969c0861b1238c5fc3fc47991663b8c3` | test: fijar cobertura de capacidades de seccion 14 |
| `063fb5860b4ae43f6956b4aed8095465bd17966a` | fix: permitir importar validadores del ledger como paquete |
| `0280762a27da2ffcb9e68fe21173b17465b828fc` | docs: cerrar auditoria y evidencia de etapa 9c v6 |
| `2a2f1627170c918bf86dc59d9fa25591edf135ba` | fix: etapa 9c - actualizar evidencia del reporte de completitud |
| `4cd279172579c7b0bd16ddc1218da14fec9fc521` | fix: etapa 9c - evidencia de acciones sin estado |
| `25cb73d74e1f2f809aba0c71f57b24569aa31cb1` | fix: etapa 9c - sfc dism sin duplicados y marcas |
| `1c737972c38d6238d04bd61ca338ad76f325ddde` | ci: validate etapa 9c report on pull requests |
| `f32bdd9b1e27e26a51ab99f288595aa8ec88b630` | fix: etapa 9c - sfc dism sin duplicados y marcas |
| `e47e43398675008f0cc47cf5b16cd448febe55e3` | fix: etapa 9c - sfc dism sin duplicados y marcas |
| `5bcebe8a6973438bd6d8d1b7a2bf7e3b8df69dec` | docs: correct the measured v6 catalog count |
| `35a96aa8910ba6cc40cb58ebd03ce75d649be808` | fix: preserve catalog security thresholds in R3 review |
| `31d8b951ba4dc91ac3a369e36a778c6b27eaee56` | fix: keep NoTelemetry variants within catalog enum |
| `de563cf0d4c8b4cf22fb3cf1ae2f7966946bcd6d` | fix: etapa 9c - sfc dism sin duplicados y marcas |
| `94d9ef547c59fcd3b2fa2e6eca50b187269b3878` | docs: record green checks for ETAPA 9C report commit |
| `524bceadc57cca2abe29a796978bf5d8100f3b76` | docs: document ETAPA 9C v5 evidence and closure |
| `9d2da5b1ff9225f8b03f0f7f41acb79175138654` | fix: reconcile section 14 effects by pinned behavior |
| `df890aefe98f565f59ad2345c89e795496030918` | docs: cerrar informe de ETAPA 9C v4 |
| `a23bc7efabe1f4daa7e53649f1c8840670d0a5d0` | ETAPA 9C v4: aclara no-auto-reboot y tareas UpdateOrchestrator |
| `26fefc8df82c586d117052c392a95df767952950` | ETAPA 9C v4: correccion de clasificaciones seccion 14 |
| `091aad6646353cc5d80dfce133c0bb38863a9e38` | ETAPA 9C cierre final: sección 14 pasa de 15 a 21 capacidades (6 Absent-At-Pin movidas a Mapped: 461,463,465,467,476,477; +3 nuevas 455,456,457) |
| `0053bbdd5de78502d6b6771f1e0a945979593057` | chore: retrigger ledger-verify on HEAD final dc51ee81 |
| `dc51ee81554f27da6214295f4884b1c70d45ed0c` | docs: actualiza conciliación de inventario con cifras medidas etapa 9C |
| `64455cd8860f250da39603ffde548e486a844e4f` | docs: etapa 9c - informe final de sección 14 con cifras medidas |
| `54255892e547ddc4b9a732638d364690eb33da1e` | fix: ledger-verify paso 10/11/12g cifras de capacidades a 135 |
| `74ab35faa59d8733dd02eba490af486376b73e17` | ETAPA 9C: corrección final de sección 14 (Reparación y Diagnóstico) |

## 3. Inventario de sección 14: líneas 451–479

La decisión y las capacidades salen de `inventory/ledger/inventory-reconciliation.tsv`; las referencias citan el pin correspondiente. Los encabezados quedan informativos y sin ID de capacidad.

| Línea | Texto | Decisión | Capacidad | Archivo:línea del pin |
|---:|---|---|---|---|
| 451 | WinUtil | Informative-Header | `—` | `— (encabezado de modalidad; sin capacidad)` |
| 452 | System Corruption Scan. | Mapped | `repair.disk-check/repair.sfc-scan/repair.dism-restore-health` | `winutil/functions/public/Invoke-WPFSystemRepair.ps1:14-15,19,29,34; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14,21` |
| 453 | DISM Repair. | Mapped | `repair.dism-restore-health` | `winutil/functions/public/Invoke-WPFSystemRepair.ps1:34; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14` |
| 454 | SFC Repair. | Mapped | `repair.sfc-scan` | `winutil/functions/public/Invoke-WPFSystemRepair.ps1:29; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:21` |
| 455 | Windows Update Reset. | Mapped | `updates.windows-update.reset` | `winutil/config/feature.json:146-152; winutil/functions/public/Invoke-WPFFixesUpdate.ps1:1` |
| 456 | Network Reset. | Mapped | `repair.network-configuration-reset` | `winutil/functions/public/Invoke-WPFFixesNetwork.ps1:1-3` |
| 457 | Winget Reinstall. | Mapped | `repair.winget-reinstall` | `winutil/functions/public/Invoke-WPFFixesWinget.ps1:12; winutil/functions/private/Install-WinUtilWinget.ps1:26-28` |
| 458 | NTP Fix. | Mapped | `repair.ntp-fix` | `winutil/functions/public/Invoke-WPFFixesNTPPool.ps1:7-15` |
| 459 | Environment Report. | Mapped | `repair.environment-report` | `winutil/functions/private/Get-WinUtilEnvironmentReport.ps1:1; winutil/functions/public/Invoke-WPFExportEnvironmentReport.ps1:56` |
| 460 | Export Environment Report. | Mapped | `repair.environment-report` | `winutil/functions/private/Get-WinUtilEnvironmentReport.ps1:1; winutil/functions/public/Invoke-WPFExportEnvironmentReport.ps1:56` |
| 461 | Installed APPX Detection. | Mapped | `repair.installed-appx-detection` | `winutil/functions/private/Get-WinUtilInstalledAPPX.ps1:1` |
| 462 | Tweak State Detection. | Mapped | `repair.tweak-state-detection` | `winutil/functions/private/Get-WinUtilTweaksStateReport.ps1:1` |
| 463 | DNS Benchmark. | Mapped | `repair.dns-benchmark` | `winutil/functions/private/Get-WinUtilDNSBenchmark.ps1:1` |
| 464 | Package Log Summary. | Mapped | `repair.package-log-summary` | `winutil/functions/private/Get-WinUtilPackageLogSummary.ps1:1` |
| 465 | Recent Logs. | Mapped | `repair.recent-logs` | `winutil/functions/private/Get-WinUtilRecentLogs.ps1:1` |
| 466 | AtlasOS | Informative-Header | `—` | `— (encabezado de modalidad; sin capacidad)` |
| 467 | Atlas Health Check. | Mapped | `repair.system-health-check` | `atlas/package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1:1; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/AtlasHealth.ps1:4-8` |
| 468 | Default Atlas Network. | Mapped | `repair.network-adapter-defaults` | `atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Network/Domain/Defaults.ps1:106-115,163-186; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/DefaultAtlasNetwork.ps1:1-18` |
| 469 | Fix Errors 2502 and 2503. | Mapped | `repair.windows-installer-errors` | `atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/FixErrors2502and2503.ps1:21; atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Permissions.ps1:63-84` |
| 470 | Fix Explorer Runtime Error. | Mapped | `repair.explorer-restart` | `winutil/functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38` |
| 471 | Fix Microsoft Store Issues. | Mapped | `repair.microsoft-store-reset` | `atlas/package/Executables/AtlasModules/Scripts/Preparation/Update-Windows.ps1:1588-1605` |
| 472 | Repair Windows Components. | Mapped | `repair.dism-restore-health/repair.sfc-scan` | `winutil/functions/public/Invoke-WPFSystemRepair.ps1:29,34; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14,21` |
| 473 | Safe Mode. | Mapped | `repair.safe-mode` | `atlas/package/Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:3-6` |
| 474 | Telemetry Components. | Mapped | `privacy.telemetry.no-telemetry-package` | `atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.ps1:25-36; atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.psd1:19-28` |
| 475 | Process Explorer Installation and Removal. | Mapped | `repair.process-explorer-install-removal/atlas:effect:package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1::<top>#0` | `atlas/package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:659-699,737-743` |
| 476 | Edge State Detection. | Mapped | `repair.edge-state-detection` | `atlas/package/Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd:82-84; atlas/package/Executables/AtlasModules/Scripts/Operations/Remove-Edge.ps1:55,915-925,979-981` |
| 477 | Winget Trust Verification. | Mapped | `repair.winget-trust-verification` | `atlas/package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1:19-23` |
| 478 | Service State Backup. | Mapped | `repair.service-state-backup` | `atlas/package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:23` |
| 479 | Service State Restoration. | Mapped | `repair.service-state-restoration` | `atlas/package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasResetServices.ps1:112` |

## 4. Capacidades de sección 14: 24 filas

| ID | Risk | Confirmation | Reversibility | Restore | Motivo y referencia de pin |
|---|---|---|---|---|---|
| `privacy.telemetry.no-telemetry-package` | Medium | Summary | Reversible | RestorePoint | Línea 474 inventario sección 14: Telemetry Components. El menú interactivo elige Add o Remove; Add-AtlasTelemetryPackageToggle instala y Remove-AtlasTelemetryPackageToggle retira el paquete CBS de telemetría (package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.ps1:25-36; package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.psd1:19-28). No detiene DiagTrack ni escribe AllowTelemetry. La reversión real es elegir el estado opuesto Add/Remove; el pin declara NoStateRecord, por lo que no genera un diario automático de sesión. Requiere acción de gestión de paquetes del motor (ADR-0005, pendiente). |
| `repair.disk-check` | Safe | None | NothingToRestore | None | Línea 452 inventario sección 14: System Corruption Scan incluye el paso chkdsk /scan /perf (archivo:línea winutil/functions/public/Invoke-WPFSystemRepair.ps1:19). La fila también mapea por separado los otros pasos del flujo a repair.sfc-scan y repair.dism-restore-health. |
| `repair.dism-restore-health` | High | SummaryAndRestorePoint | Irreversible | None | Líneas 453 y 472 inventario sección 14: DISM Repair y Repair Windows Components. DISM /Online /Cleanup-Image /RestoreHealth se ejecuta en WinUtil (Invoke-WPFSystemRepair.ps1:34) y Atlas (RepairWindowsComponents.ps1:14). Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es el dañado, por lo que no hay un estado anterior útil que reponer. El pin no declara que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). En 472, el flujo continúa con SFC, que se asigna a repair.sfc-scan. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.dns-benchmark` | Safe | None | NothingToRestore | None | Línea 463 inventario sección 14: DNS Benchmark. Efecto NO expresable por el motor (2D): Get-WinUtilDNSBenchmark mide la latencia TCP del puerto 53 de proveedores DNS (archivo:línea winutil/functions/private/Get-WinUtilDNSBenchmark.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.edge-state-detection` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Línea 476 inventario sección 14: Edge State Detection. Test-EdgeState.cmd:82-84 invoca Remove-Edge.ps1 con -InstallWebView y -InstallEdge (o solo -InstallWebView). Remove-Edge.ps1 también implementa -UninstallEdge, que ejecuta la eliminación de Edge (Remove-Edge.ps1:55,915-925), mientras -InstallEdge instala Edge (Remove-Edge.ps1:979-981). La operación inversa está explícita en el script; se conserva Risk High y Confirmation SummaryAndRestorePoint. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.environment-report` | Safe | None | NothingToRestore | None | Líneas 459 y 460 inventario sección 14: Environment Report y Export Environment Report. Efecto NO expresable por el motor (2D): Get-WinUtilEnvironmentReport recolecta datos del entorno (archivo:línea winutil/functions/private/Get-WinUtilEnvironmentReport.ps1) e Invoke-WPFExportEnvironmentReport los exporta a JSON (archivo:línea winutil/functions/public/Invoke-WPFExportEnvironmentReport.ps1:56 llama a Get-WinUtilEnvironmentReport). Son un solo efecto: el usuario ve un informe exportado. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.explorer-restart` | Low | SimpleClick | NothingToRestore | None | Línea 470 inventario sección 14: Fix Explorer Runtime Error. Efecto NO expresable por el motor (2D): taskkill explorer.exe y Start-Process explorer.exe (archivo:línea winutil/functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38). No cambia estado persistente; el Explorador se reinicia solo. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.installed-appx-detection` | Safe | None | NothingToRestore | None | Línea 461 inventario sección 14: Installed APPX Detection. Efecto NO expresable por el motor (2D): Get-WinUtilInstalledAPPX obtiene los nombres de los paquetes AppX instalados (archivo:línea winutil/functions/private/Get-WinUtilInstalledAPPX.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.microsoft-store-reset` | Low | SimpleClick | NothingToRestore | None | Línea 471 inventario sección 14: Fix Microsoft Store Issues. Efecto NO expresable por el motor (2D): wsreset -i (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Preparation/Update-Windows.ps1:1601). wsreset -i vuelve a registrar frameworks de Store y actualiza la app de compras en segundo plano (Update-Windows.ps1:1588-1605); no restaura versiones ni registra una Store ausente para el usuario. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.network-adapter-defaults` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Línea 468 inventario sección 14: Default Atlas Network. El toggle selecciona el modo Atlas o el modo Windows; Set-AtlasNetworkDefaults acepta ambos modos y el modo Windows restablece pilas y dispositivos a valores predeterminados, por lo que es el inverso explícito del modo Atlas (DefaultAtlasNetwork.ps1:1-18; Defaults.ps1:279-307). El modo Atlas escribe '0' en las propiedades de ahorro de energía gestionadas (Defaults.ps1:106-115,163-186). La operación de reversión declarada es volver al modo Windows; no se modifica la clasificación de Network Reset. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.network-configuration-reset` | High | SummaryAndRestorePoint | Irreversible | None | Línea 456 inventario sección 14: Network Reset. Efecto NO expresable por el motor (2D): netsh winsock reset y netsh int ip reset (archivo:línea winutil/functions/public/Invoke-WPFFixesNetwork.ps1:2-3). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.ntp-fix` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Línea 458 inventario sección 14: NTP Fix. El pin reemplaza time.windows.com por pool.ntp.org mediante manualpeerlist:"pool.ntp.org,0x8" y syncfromflags:MANUAL, y después resincroniza w32time (Invoke-WPFFixesNTPPool.ps1:7-15). El servidor actual se puede consultar antes del cambio y capturar para reponerlo; conforme a ADR-0003 se clasifica Reversible con RestorePoint y Confirmation sin cambios. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.package-log-summary` | Safe | None | NothingToRestore | None | Línea 464 inventario sección 14: Package Log Summary. Efecto NO expresable por el motor (2D): Get-WinUtilPackageLogSummary resume los paquetes instalados con su identificador de origen (archivo:línea winutil/functions/private/Get-WinUtilPackageLogSummary.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.process-explorer-install-removal` | Low | SimpleClick | Reversible | SessionUndo | Línea 475 inventario sección 14: Process Explorer Installation and Removal. Efecto NO expresable por el motor (2D): Install-AtlasProcessExplorerPackage instala el paquete (package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:659-665); Restore-AtlasProcessExplorerIntegration repone la integración (package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:668-699) y Uninstall-AtlasProcessExplorerPackage retira el paquete (package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1:737-743). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.recent-logs` | Safe | None | NothingToRestore | None | Línea 465 inventario sección 14: Recent Logs. Efecto NO expresable por el motor (2D): Get-WinUtilRecentLogs concatena los registros de sesión (archivo:línea winutil/functions/private/Get-WinUtilRecentLogs.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.safe-mode` | Medium | Summary | Reversible | RestorePoint | Línea 473 inventario sección 14: Safe Mode. El toggle en Toggles/Troubleshooting/SafeMode.ps1 selecciona el estado y despacha la operación; Scripts/Operations/SafeMode.ps1 cambia los valores de arranque con bcdedit. El mismo toggle declara Exit como estado inverso explícito (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Operations/SafeMode.ps1:3-6). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.service-state-backup` | Safe | None | NothingToRestore | None | Línea 478 inventario sección 14: Service State Backup. Efecto NO expresable por el motor (2D): Export-AtlasServicesBackup exporta el estado de servicios (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:23). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.service-state-restoration` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Línea 479 inventario sección 14: ResetServices permite WindowsBackup o AtlasBackup (Invoke-AtlasResetServices.ps1:112-114; Restore-AtlasServiceDefaults.ps1:72-84). Atlas.Services exporta valores DWORD `Start` y los restaura desde una copia .reg (Backup.ps1:18-60,115-147,150-203); `backup-services.ps1:4-5` crea `atlasServices.reg` e `Invoke-ServicesPhase.ps1:21-23` crea `winServices.reg`. Risk High mantiene SummaryAndRestorePoint. |
| `repair.sfc-scan` | High | SummaryAndRestorePoint | Irreversible | None | Líneas 454 y 472 inventario sección 14: SFC Repair y Repair Windows Components. sfc /scannow se ejecuta en WinUtil (Invoke-WPFSystemRepair.ps1:29) y Atlas (RepairWindowsComponents.ps1:21). Reemplaza archivos o componentes dañados por versiones válidas; el contenido anterior es el dañado, por lo que no hay un estado anterior útil que reponer. El pin no declara que un punto de restauración cubra el almacén de componentes (NO VERIFICADO). La línea 472 también ejecuta DISM, cubierto por repair.dism-restore-health. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.system-health-check` | Safe | None | NothingToRestore | None | Línea 467 inventario sección 14: Atlas Health Check. Efecto NO expresable por el motor (2D): Test-AtlasHealth.ps1 genera el informe de salud del sistema y AtlasHealth.ps1 lo ejecuta (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1 y atlas/package/Executables/AtlasModules/Toggles/Troubleshooting/AtlasHealth.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.tweak-state-detection` | Safe | None | NothingToRestore | None | Línea 462 inventario sección 14: Tweak State Detection. Efecto NO expresable por el motor (2D): Get-WinUtilTweaksStateReport detecta el estado de los ajustes (archivo:línea winutil/functions/private/Get-WinUtilTweaksStateReport.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.windows-installer-errors` | High | SummaryAndRestorePoint | Reversible | RestorePoint | Línea 469 inventario sección 14: Fix Errors 2502 and 2503. Permissions.ps1:65 obtiene el ACL con Get-Acl antes de cambiarlo; el estado anterior es capturable y permite reponer la DACL protegida después de escribir el conjunto predeterminado (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Permissions.ps1:63-84). Se declara Reversible conforme a ADR-0003, con RestorePoint para Risk High. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.winget-reinstall` | High | SummaryAndRestorePoint | Irreversible | None | Línea 457 inventario sección 14: Winget Reinstall. WPFFixesWinget llama a Install-WinUtilWinget -Force (Invoke-WPFFixesWinget.ps1:12), que instala el proveedor y el módulo y ejecuta Repair-WinGetPackageManager -AllUsers (Install-WinUtilWinget.ps1:26-28). El estado anterior se puede consultar pero el pin solo instala la versión vigente; no existe operación que reponga la anterior. Requiere acción de comando del motor (ADR-0005, pendiente). |
| `repair.winget-trust-verification` | Safe | None | NothingToRestore | None | Línea 477 inventario sección 14: Winget Trust Verification. Efecto NO expresable por el motor (2D): Test-TrustedWinget.ps1 verifica la fuente confiable de Winget con Assert-AtlasTrustedWingetSource (archivo:línea atlas/package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1). Requiere acción de comando del motor (ADR-0005, pendiente). |

## 5. Decisiones de reversibilidad

**D-001 — decisión del tech lead:** `repair.sfc-scan` y `repair.dism-restore-health` quedan `Irreversible / None`. Reemplazan archivos o componentes dañados; el contenido anterior es el dañado. El pin no declara que un punto de restauración cubra el almacén de componentes (**NO VERIFICADO**). Evidencia: WinUtil `Invoke-WPFSystemRepair.ps1:29,34`; Atlas `RepairWindowsComponents.ps1:14,21`; inventario líneas 453, 454 y 472.

**Edge:** `repair.edge-state-detection` queda `Reversible / RestorePoint`, Risk `High`, Confirmation `SummaryAndRestorePoint`. `Test-EdgeState.cmd:82-84` instala según detección; `Remove-Edge.ps1:55,915-925` declara y ejecuta `-UninstallEdge`, y `:979-981` instala Edge.

**Winget:** `repair.winget-reinstall` queda `Irreversible / None`, Risk `High`, Confirmation `SummaryAndRestorePoint`. `Invoke-WPFFixesWinget.ps1:12` llama `Install-WinUtilWinget -Force`; `Install-WinUtilWinget.ps1:26-28` instala proveedor/módulo y ejecuta `Repair-WinGetPackageManager -AllUsers`. El pin instala la versión vigente y no declara operación para reponer otra versión.

**NTP:** `system.time.ntp-servers` (sección 9) y `repair.ntp-fix` (sección 14) son `Reversible`; usan mecanismos Restore diferentes (`SessionUndo` y `RestorePoint`) porque expresan efectos distintos. El primero declara registro/servicio; el segundo, el arreglo WinUtil `Invoke-WPFFixesNTPPool.ps1:7-15`.

**Servicios:** `repair.service-state-restoration` es `Reversible / RestorePoint`, Risk `High`, Confirmation `SummaryAndRestorePoint`. Atlas restaura WindowsBackup o AtlasBackup (`Restore-AtlasServiceDefaults.ps1:72-84`); Atlas.Services exporta y restaura DWORD `Start` desde una copia `.reg` (`Backup.ps1:18-60,115-147,150-203`), generada por `backup-services.ps1:4-5` y `Invoke-ServicesPhase.ps1:21-23`. El conteo actual de `Irreversible` es 17; `repair.network-configuration-reset` permanece `Irreversible / None` porque el pin de WinUtil no declara captura/reposición del estado Winsock/IP previo.

## 6. Regla R3 y sus 17 casos medidos

R3 aplica a privilegio Admin con acción `taskCreate` o `service`. La regla usa mínimos ordenados: `Risk` es `Safe < Low < Medium < High < Critical`; `Confirmation` es `None < SimpleClick < Summary < SummaryAndRestorePoint < TypeOperationName`. Mínimos: `Risk=Low` y `Confirmation=SimpleClick`. No aplica a escrituras de registro con Admin sin acción `taskCreate` o `service`.

| ID | Risk | Confirmation | Privilege | Action types | R3_ok |
|---|---|---|---|---|---|
| `privacy.location.sensors` | Low | SimpleClick | Admin | registry,service | si |
| `privacy.telemetry.diagtrack` | Low | SimpleClick | Admin | service | si |
| `services.atlas.bluetooth` | Low | SimpleClick | Admin | service | si |
| `services.atlas.lanmanworkstation` | Medium | Summary | Admin | service | si |
| `services.atlas.networkdiscovery` | Low | SimpleClick | Admin | service | si |
| `services.winutil.cscservice` | Low | SimpleClick | Admin | service | si |
| `services.winutil.diagtrack` | Low | SimpleClick | Admin | service | si |
| `services.winutil.mapsbroker` | Low | SimpleClick | Admin | service | si |
| `services.winutil.sharedaccess` | Low | SimpleClick | Admin | service | si |
| `services.winutil.storsvc` | Low | SimpleClick | Admin | service | si |
| `system.location.consent-deny` | Low | SimpleClick | Admin | registry,service | si |
| `system.registry-backup.enable` | Low | SimpleClick | Admin | registry,taskCreate | si |
| `system.search-indexing.disable` | Low | SimpleClick | Admin | service | si |
| `system.services.manual-profile` | Low | SimpleClick | Admin | service | si |
| `system.time.ntp-servers` | Low | SimpleClick | Admin | registry,service | si |
| `updates.windows-update.mode` | Medium | SummaryAndRestorePoint | Admin | registry,service | si |
| `updates.windows-update.reset` | Medium | SummaryAndRestorePoint | Admin | registry,registryDeleteKey,service | si |

Total medido: 17 casos aplicables; R3_ok=17.
Fuente: `inventory/ledger/reglas-r1-r3.tsv` y `docs/reports/reglas-r1-r3.md:221`.

## 7. Evidencia por ID: capacidades EVO-exclusivas

Los IDs proceden de `tools/ledger_extract/evo_exclusive_capabilities.py`; cada fila enlaza la línea Mapped del inventario con el provenance fijado en el catálogo.

| ID | Línea(s) de inventario | Provenance del catálogo |
|---|---|---|
| `privacy.telemetry.no-telemetry-package` | §14:474 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.ps1 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/TelemetryComponents.psd1. |
| `repair.disk-check` | §14:452 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFSystemRepair.ps1:19. |
| `repair.dism-restore-health` | §14:452, §14:453, §14:472 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFSystemRepair.ps1:34 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:14. |
| `repair.dns-benchmark` | §14:463 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilDNSBenchmark.ps1. |
| `repair.edge-state-detection` | §14:476 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Test-EdgeState.cmd. |
| `repair.environment-report` | §14:459, §14:460 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilEnvironmentReport.ps1 + winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFExportEnvironmentReport.ps1. |
| `repair.explorer-restart` | §14:470 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Invoke-WinUtilExplorerUpdate.ps1:37-38. |
| `repair.installed-appx-detection` | §14:461 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilInstalledAPPX.ps1. |
| `repair.microsoft-store-reset` | §14:471 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Preparation/Update-Windows.ps1:1601. |
| `repair.network-adapter-defaults` | §14:468 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Modules/Atlas.Network/Domain/Defaults.ps1:106-115,163-186 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/DefaultAtlasNetwork.ps1:1-18. |
| `repair.network-configuration-reset` | §14:456 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFFixesNetwork.ps1. |
| `repair.ntp-fix` | §14:458 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFFixesNTPPool.ps1:12. |
| `repair.package-log-summary` | §14:464 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilPackageLogSummary.ps1. |
| `repair.process-explorer-install-removal` | §14:475 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1. |
| `repair.recent-logs` | §14:465 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilRecentLogs.ps1. |
| `repair.safe-mode` | §14:473 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/SafeMode.ps1 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:docs/catalog/toggles.md:1125. |
| `repair.service-state-backup` | §14:478 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1:23. |
| `repair.service-state-restoration` | §14:479 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasResetServices.ps1:112. |
| `repair.sfc-scan` | §14:452, §14:454, §14:472 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFSystemRepair.ps1:29 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:21. |
| `repair.system-health-check` | §14:467 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1 + atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Toggles/Troubleshooting/AtlasHealth.ps1. |
| `repair.tweak-state-detection` | §14:462 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Get-WinUtilTweaksStateReport.ps1. |
| `repair.windows-installer-errors` | §14:469 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Modules/Atlas.Security/Domain/Permissions.ps1. |
| `repair.winget-reinstall` | §14:457 | winutil@70c23c80641d7370532af2f619b2842658600842:functions/public/Invoke-WPFFixesWinget.ps1:12 + winutil@70c23c80641d7370532af2f619b2842658600842:functions/private/Install-WinUtilWinget.ps1:26-28. |
| `repair.winget-trust-verification` | §14:477 | atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f:package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1. |

Total enumerado por `EVO_EXCLUSIVE_CAPABILITY_IDS`: 24 IDs.

## 8. Cambios en tests y constantes

| Archivo:línea | Antes | Después | Contexto medido |
|---|---:|---:|---|
| `tests/test_paso8c.py:122` | 13 en la base `28315b0`; 19 antes de la medición v6 | 17 | Conteo de capacidades Irreversible tras aplicar la evidencia de snapshots de servicios; se mantiene la iteración por ID y el assert `NO VERIFICADO`. |
| `docs/adr/ADR-0003-reversibilidad-y-restauracion.md:87` | 19 en el anexo de ENTREGA 3; 18 en la medición v6 | 17 | Conteo dinámico: `repair.service-state-restoration` pasa a Reversible / RestorePoint con evidencia en el pin Atlas. |
| `tests/test_paso10.py:269`; `tests/test_paso11.py:310`; `tests/test_paso12.py:333` | 129 | 144 | Cantidad total de capacidades medida en catálogo. |
| `tests/test_paso12.py:169` | 129 | 144 | Filas del TSV de completitud. |
| `tests/test_paso8c.py:215,220`; `tests/test_paso11.py:305-306`; `tests/test_paso12.py:339` | 133 | 151 | Líneas Mapped y cubiertas, tras añadir mapeos de secciones 4/14 y capacidades atómicas. |
| `tests/Evo.Catalog.Tests/Wave4CatalogTests.cs:366` | 129 | 144 | Barrido de catálogo completo. |
| `tests/Evo.Catalog.Tests/Wave4CatalogTests.cs:357-366` | sin lista de sección 14 en ese test | 24 IDs de sección 14 | Comprueba State Specified y cero acciones. |
| `tests/test_paso12.py:169`; `inventory/ledger/capability-completeness.tsv` | 41 Specified en medición anterior | 56 | Estado medido sobre 144 capacidades; Implemented=88 y Stub=0. |

## 9. Tabla de CI de ENTREGA 3

| ID | Workflow | Evento | Runner/job | SHA 40 | Conclusión |
|---|---|---|---|---|---|
| `46805967068` | `ledger-verify` | push | `ledger-verify (ubuntu-latest)` | `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` | success |
| `46805967068` | `ledger-verify` | push | `paso 12g (reconciliacion verificable de 12c)` | `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` | success |
| `46805967170` | `dotnet-ci` | push | `dotnet (windows-2025)` | `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` | success |
| `46805967170` | `dotnet-ci` | push | `dotnet (windows-11-arm)` | `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` | success |
| `46805974022` | `dotnet-ci` | pull_request | `dotnet (windows-2025)` | `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` | success |
| `46805974022` | `dotnet-ci` | pull_request | `dotnet (windows-11-arm)` | `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` | success |
| `46805967066` | `release-exe` | push | `Publish exe win-x64` | `a2e7ff5c4aa8d804fa4571c4f97c65ee4631c609` | success |

Informes completos de tests y artefactos de ledger están publicados en la rama `ci-report`, bajo las rutas citadas en las secciones 1 y 9.

## 10. DESVIACIONES y SUPUESTOS

**DESVIACIONES:** el evento pull_request no ejecuta `ledger-verify`; el workflow está configurado para push y workflow_dispatch. El run de `dotnet-ci` de pull_request terminó success en ambos runners y sus informes muestran 336/336.

**SUPUESTOS:** ninguno.

## 11. Deuda de texto declarada

Criterio del barrido: marcas `Atlas`/`AtlasOS`/`WinUtil` y jerga detectada por el vocabulario de la prueba de sección 14 (`motor`, `pin`, `ADR-*`, `2D`, `no se expresa`, `ledger`) en Name/Description. La limpieza se reserva para una etapa propia.

| Sección | Conteo | Capacidades que conservan marca o jerga |
|---:|---:|---|
| 1 | 5 | `cleanup.delivery.optimization`, `cleanup.wer.reports`, `cleanup.recycle.bin`, `cleanup.winsxs.component`, `cleanup.winsxs.resetbase` |
| 2 | 18 | `debloat.cortana.remove`, `debloat.onedrive.uninstall`, `debloat.edge.policies`, `debloat.start.websearch`, `debloat.windows.ai.recall`, `debloat.copilot.remove`, `debloat.content.delivery`, `debloat.edge.remove`, `debloat.widgets.disable`, `debloat.explorer.home-gallery`, `debloat.start.recommendations`, `debloat.store.search`, `debloat.explorer.auto-folder-discovery`, `debloat.drivers.logitech`, `debloat.network.adobe-blocklist`, `privacy.browser.brave-debloat`, `debloat.start.layout`, `debloat.settings.home` |
| 3 | 8 | `privacy.telemetry.diagtrack`, `privacy.telemetry.dmwappush`, `privacy.advertising.id`, `privacy.activity.history`, `privacy.feedback.frequency`, `privacy.ceip.tasks`, `privacy.diagnostic.data.level`, `privacy.kms.activation.telemetry` |
| 9 | 13 | `system.error-reporting.wpbt-disable`, `system.hibernation.hide`, `system.keyboard-shortcuts.disable`, `system.location.consent-deny`, `system.mitigations.disable`, `system.mouse-acceleration.enable`, `system.network.location-wizard.disable`, `system.oem-information.identify`, `system.registry-backup.enable`, `system.services.manual-profile`, `system.settings-page-visibility.hide`, `system.time.ntp-servers`, `system.tray.battery-percentage` |
| 10 | 11 | `explorer.extract-context-menu.add`, `explorer.home.hide`, `explorer.recent-items.disable`, `explorer.removable-drives.sidebar`, `explorer.shortcut-icon.classic`, `ui.context-menu.classic`, `ui.lockscreen.hide`, `ui.logon.acrylic-blur`, `ui.snapping.windows`, `ui.taskbar.search-icon`, `ui.visual-effects.minimal` |
| 12 | 0 | — |
