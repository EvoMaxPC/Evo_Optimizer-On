# ADR-0014 — Sección 15: administración de aplicaciones

- **Estado**: Aceptado
- **Decide**: incorporar 21 capacidades con sectionId 15 (Specified, sin acciones), reconciliar la sección 15 del ledger (27 Mapped, 1 Absent-At-Pin 489, 1 Mapped-To-App 507, 3 Informative-Header), corregir provenance de secciones 7 y 14, y registrar conflicto simétrico copilot
- **Contexto de código**: `catalog/capabilities/section15_applications.json` (sección 15, 21 capacidades Specified, 0 acciones, DEFAULT_BUILDS 19045 22631 26100 26200 salvo copilots 22631 26100 26200, LF UTF-8 sin BOM 3 espacios orden por id), `tools/ledger_extract/build_section15_catalog.py` (generador determinista etapa 23, assert_pin con rel_line sobre Invoke-WPFInstall/Install-WinUtilProgramWinget/InstallSoftware.psd1/Install-OpenShell etc., ledger_refs winutil:nav-entry:*/atlas:toggle:*/atlas:script:*), `tools/ledger_extract/build_final_reconciliation.py` (MAPPED_OVERRIDES 26 líneas sec15 482-511 excl 507/512 + ABSENT_OVERRIDES 489 + CONFIDENCE_OVERRIDES, ledger 588 filas Mapped 300 Mapped-To-App 1 Absent 179 Informative 71 EVO 37), `tools/ledger_extract/verify_catalog_coverage.py` (COMPLETED_SECTIONS con 15, LEDGER_ID con espacios, DECLARED_SOURCES +14 líneas 487,488,490-497,504,505,508,510), `inventory/ledger/inventory-reconciliation.tsv` (líneas 480-512, 32 filas), `docs/reports/etapa23.md`
- **Relacionado**: ADR-0003 (reversibilidad), ADR-0005 (expresividad del motor), ADR-0012 (sección 7), ADR-0013 (gaming). La etapa no toca `src/` y no define instalación real de apps.

## Contexto

La sección 15 del inventario (líneas 480–512, 32 filas) describe administración de aplicaciones: WinUtil (config/applications.json 239 apps, config/appx.json 34 paquetes, preset AppxDefault, Impex, filtros por categoría, WinGet/Chocolatey/AppX/provisionados) y Atlas (InstallSoftware, RemoveEdge, RemovePythonStorePrompt, MicrosoftStore, PhoneLink, Open-Shell, Toolbox, Atlas.Download/WinGet confiable, Atlas.Appx). Quince filas figuraban Absent-At-Pin siendo existentes en el pin (nav-entries, scripts, toggles) y cuatro Mapped-To-App estaban mapeadas a entrada de catálogo en vez de a capacidad. La fila 489 (aplicaciones portables) no tiene soporte en el pin y 498 es nota metodológica.

## Decisión

### 1) WinGet/Chocolatey/AppX/AppX provisionados quedan Specified y sin acciones porque el motor no tiene módulos de instalación de aplicaciones

| capacidad | línea | riesgo | privilegio | restauración | reversibilidad | confirmación |
|---|---|---|---|---|---|---|
| apps.winget.install | 482 | Low | Admin | SessionUndo | Reversible | SimpleClick |
| apps.choco.install | 483 | Low | Admin | SessionUndo | Reversible | SimpleClick |
| apps.update | 484 | Low | Admin | SessionUndo | Reversible | SimpleClick |
| apps.update-all | 485 | Medium | Admin | RestorePoint | Reversible | Summary |
| apps.uninstall | 486 | High | Admin | None | Irreversible | SummaryAndRestorePoint |
| apps.catalog.categories | 487 | Safe | User | None | NothingToRestore | None |
| apps.catalog.search | 488 | Safe | User | None | NothingToRestore | None |
| apps.appx.install | 490 | Low | Admin | SessionUndo | Reversible | SimpleClick |
| apps.appx.remove | 491 | High | Admin | None | Irreversible | SummaryAndRestorePoint |
| apps.appx.provisioned-remove | 492 | High | Admin | None | Irreversible | SummaryAndRestorePoint |
| apps.selection.import-export | 493 | Safe | User | None | NothingToRestore | None |
| apps.catalog | 494-497 | Safe | User | None | NothingToRestore | None |
| apps.picker | 500 | Low | User | SessionUndo | Reversible | SimpleClick |
| apps.edge.manage | 501 | High | Admin | None | Irreversible | SummaryAndRestorePoint |
| apps.openshell.install | 502 | Low | Admin | SessionUndo | Reversible | SimpleClick |
| apps.openshell.theme | 503 | Low | Admin | SessionUndo | Reversible | SimpleClick |
| apps.toolbox.install | 506 | Low | Admin | SessionUndo | Reversible | SimpleClick |
| apps.copilot.install | 508 | Low | User | SessionUndo | Reversible | SimpleClick |
| apps.microsoft-store.restore | 509 | Low | Admin | SessionUndo | Reversible | SimpleClick |
| apps.librewolf.init-user | 511 | Low | User | SessionUndo | Reversible | SimpleClick |
| apps.appx.package-management | 512 | Medium | Admin | RestorePoint | Reversible | Summary |

Todas variants Evo + WinUtil o Atlas según origen, supportedBuilds DEFAULT_BUILDS salvo copilot 22631 26100 26200, provenance con pin + ledger_refs, technicalNote cita línea del inventario y describe efecto del pin. Estado Specified porque no hay acción del motor.

### 2) applications.json no se cuenta como mejora de Windows (línea 498) y se modela como una sola capacidad apps.catalog

Línea 498 es Informative-Header (nota metodológica regla d del conteo). Las 4 filas 494-497 (desarrollo, utilidades, navegadores, gaming) mapean a `apps.catalog` única con ledger_refs `winutil:nav-entry:WPFInstall | winutil:catalog-entry:nvclean` y pin `config/applications.json` (239 entradas). No se expande por app.

### 3) Las filas del ledger de la sección 15 se mapean a ids reales del ledger (winutil:nav-entry:*, atlas:toggle:*, atlas:script:*) o a ids de capacidad vía DECLARED_SOURCES

| línea | texto | id del pin | capacidades (DECLARED_SOURCES) |
|---|---|---|---|
| 482 | Instalación mediante WinGet | winutil:nav-entry:WingetRadioButton | apps.winget.install |
| 483 | Instalación mediante Chocolatey | winutil:nav-entry:ChocoRadioButton | apps.choco.install |
| 484 | Actualización de aplicaciones | winutil:nav-entry:WPFInstall | apps.update |
| 485 | Actualización masiva | winutil:nav-entry:WPFInstallUpgrade | apps.update-all |
| 486 | Desinstalación | winutil:nav-entry:WPFUninstall | apps.uninstall |
| 487 | Selección por categorías | apps.catalog.categories | apps.catalog.categories |
| 488 | Filtros de aplicaciones | apps.catalog.search | apps.catalog.search |
| 490 | Instalación de aplicaciones APPX | apps.appx.install | apps.appx.install |
| 491 | Eliminación de aplicaciones APPX | apps.appx.remove | apps.appx.remove |
| 492 | Gestión de paquetes provisionados | apps.appx.provisioned-remove | apps.appx.provisioned-remove |
| 493 | Importación y exportación de selecciones | apps.selection.import-export | apps.selection.import-export |
| 494 | Instalación de herramientas de desarrollo | apps.catalog | apps.catalog |
| 495 | Instalación de utilidades | apps.catalog | apps.catalog |
| 496 | Instalación de navegadores | apps.catalog | apps.catalog |
| 497 | Instalación de herramientas de gaming | apps.catalog | apps.catalog |
| 500 | Install Software | atlas:toggle:InstallSoftware | apps.picker |
| 501 | Remove Edge | atlas:toggle:RemoveEdge | apps.edge.manage |
| 502 | Install OpenShell | atlas:script:Install-OpenShell.ps1 | apps.openshell.install |
| 503 | Install OpenShell Theme | atlas:script:Install-OpenShellTheme.ps1 | apps.openshell.theme |
| 504 | Install Process Explorer | repair.process-explorer-install-removal | repair.process-explorer-install-removal |
| 505 | Uninstall Process Explorer | repair.process-explorer-install-removal | repair.process-explorer-install-removal |
| 506 | Install Atlas Toolbox | atlas:script:Install-Toolbox.ps1 | apps.toolbox.install |
| 508 | Install Microsoft Copilot | apps.copilot.install | apps.copilot.install |
| 509 | Install Microsoft Store | atlas:toggle:MicrosoftStore | apps.microsoft-store.restore |
| 510 | Winget Trust Verification | repair.winget-trust-verification | repair.winget-trust-verification |
| 511 | Initialize LibreWolf User | atlas:script:Initialize-AtlasLibreWolfUser.ps1 | apps.librewolf.init-user |
| 512 | Package Management | atlas:effect:Removal.ps1::Invoke-AtlasAppxPerUserRemoval | apps.appx.package-management |
| 507 | Install NVCleanstall | winutil:catalog-entry:nvclean | Mapped-To-App (no DECLARED_SOURCE) |

### 4) Conflicto simétrico apps.copilot.install ↔ debloat.copilot.remove

`apps.copilot.install` (Atlas Copilot.ps1, builds 22631 26100 26200, Low User SessionUndo Reversible) y `debloat.copilot.remove` (sección 2, High Irreversible) son inversos: instalar vs quitar Copilot. Se declaran `conflictsWith` simétricos. Catálogo sección 2 editado a mano (no existe `build_section2_catalog.py`).

### 5) La fila 489 (aplicaciones portables) queda Absent-At-Pin: grep en functions/config/scripts/xaml no encuentra soporte; solo aparece "reportable" en functions/private/Step-WinUtilJob.ps1

MAPPED_OVERRIDES no incluye 489; ABSENT_OVERRIDES con rationale medido. Ledger clasifica Absent-At-Pin alta confianza.

### 6) Se corrigió la cita de provenance de repair.winget-trust-verification a atlas:script:package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1 y se agregó ledger_refs atlas:manifest:qol/disable-auto-app-archival a background.store-archiving

`repair.winget-trust-verification` provenance pasa de `atlas:effect:...Test-TrustedWinget.ps1` genérico a `atlas:script:package/.../Test-TrustedWinget.ps1` preciso. `background.store-archiving.disable/enable` añaden `| atlas:manifest:qol/disable-auto-app-archival` a ledger_refs.

### 7) Otros cambios de provenance de esta etapa

- `background.search-indexing.disable/minimal/full` añaden `| atlas:tweak-file:package/Executables/AtlasModules/Scripts/Tweaks/qol/search/turn-off-windows-search-box.psd1` (validate_reconciliation permite excepción `atlas:tweak-file:...turn-off-windows-search-box.psd1`).
- `repair.sfc-scan` y `repair.dism-restore-health` añaden `| atlas:effect:package/Executables/AtlasModules/Scripts/Modules/Atlas.Search/Domain/MachineState.ps1` a ledger_refs.
- `repair.disk-check` technicalNote precisa que EVO ejecuta `chkdsk /scan /perf` y captura su salida para informar al usuario.

## Consecuencias y Reservas

- Descripciones de apps.openshell.install, apps.openshell.theme, apps.toolbox.install, apps.librewolf.init-user, apps.picker, apps.edge.manage, apps.copilot.install, apps.microsoft-store.restore y apps.appx.package-management redactadas desde el inventario y nombres de archivo: NO VERIFICADO contra el cuerpo completo del pin.
- Ejecución real de WinGet/Chocolatey/AppX no probada en máquina virtual.
- El catálogo de sección 2 (section2_debloat.json) se editó a mano porque no existe tools/ledger_extract/build_section2_catalog.py en el repo.
- 21 capacidades sin acciones: requieren módulos de instalación de aplicaciones en el motor (ADR-0005 pendiente).
- Cifras medidas: 286 capacidades 146 Implemented 140 Specified 447 acciones secciones 1-15 ledger 588 filas 300 Mapped 179 Absent 71 Informative 37 EVO 1 Mapped-To-App.

