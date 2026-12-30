# ADR-0015 — Sección 16: funciones de instalación y administración avanzada

- **Estado**: Aceptado
- **Decide**: incorporar 33 capacidades con sectionId 16 (Specified, sin acciones), reconciliar la sección 16 del ledger (26 Mapped 530-555, 14 EVO-Exclusive 515-526/528-529, 4 Informative-Header 514/527/556/557), corregir 5 mapeos erróneos del paso 4e y registrar que la orquestación de instalación no tiene conflicto con tweaks
- **Contexto de código**: `catalog/capabilities/section16_installation.json` (sección 16, 33 capacidades Specified, 0 acciones, DEFAULT_BUILDS 19045 22631 26100 26200, LF UTF-8 sin BOM 3 espacios orden por id), `tools/ledger_extract/build_section16_catalog.py` (generador determinista etapa 24, 433l, assert_pin con rel_line sobre Install-Atlas.ps1/Invoke-AtlasTrustedInstallerBroker.ps1/Install-Plan.ps1/Invoke-AtlasInstallSession.ps1/10 Phases/WindowsTransition.ps1/CbsPackages.ps1/iso.rs/windows_iso.rs/atlas_state.rs/powershell.rs, ledger_refs atlas:effect:*/atlas:script:*/atlas:rust:*), `tools/ledger_extract/build_final_reconciliation.py` (MAPPED_OVERRIDES 26 líneas sec16 530-555 atlas:effect/atlas:script/atlas:rust + SEC16_EVO 14 + CONFIDENCE_OVERRIDES, ledger 588 filas Mapped 321 Mapped-To-App 1 Absent 144 Informative 71 EVO 51), `tools/ledger_extract/verify_catalog_coverage.py` (COMPLETED_SECTIONS con 16, LEDGER_ID con espacios, DECLARED_SOURCES +26 líneas 530-555), `inventory/ledger/inventory-reconciliation.tsv` (líneas 513-557, 44 filas), `docs/reports/etapa24.md`
- **Relacionado**: ADR-0003 (reversibilidad), ADR-0005 (expresividad del motor), ADR-0014 (sección 15). La etapa no toca `src/` y no define instalación real.

## Contexto

La sección 16 del inventario (líneas 513–557, 44 filas) describe funciones de instalación y administración avanzada: WinUtil (Compile.ps1, interfaz WPF, Runspaces, presets, impex, log, undo, drift, errores) y Atlas (AME Wizard, TrustedInstaller, Install Plan/Session, 10 Installation Phases, Windows Transition, ISO Creation/Injection, Upgrade, New User, Health, Toggle State, Package Verification, Component Servicing, PowerShell). Doce filas figuraban Absent-At-Pin siendo existentes en el pin y cinco Mapped tenían ids erróneos del paso 4e (537 mapeada a Remove-OneDriveCurrentUserData, 540 a tests, 552 a Desktop.ps1, 553 a Removal.ps1, 554 sin id). Catorce filas son requisitos propios de EVO sin id en los ledgers de origen.

## Decisión

### 1) Las 33 capacidades de instalación quedan Specified y sin acciones porque el motor no tiene instalador ni orquestador de fases

| capacidad | línea | riesgo | privilegio | restauración | reversibilidad | confirmación |
|---|---|---|---|---|---|---|
| config.import-export | 521 | Safe | User | None | NothingToRestore | None |
| drift-detection | 524 | Safe | User | None | NothingToRestore | None |
| error-handling | 525 | Safe | User | None | NothingToRestore | None |
| operations.log | 522-526 | Safe | User | None | NothingToRestore | None |
| presets.apply | 520 | Safe | User | None | NothingToRestore | None |
| tasks.background | 518-519 | Safe | User | None | NothingToRestore | None |
| ui.initialization | 516 | Safe | User | None | NothingToRestore | None |
| undo | 523 | Safe | User | None | NothingToRestore | None |
| ame-wizard | 530 | Safe | User | None | NothingToRestore | None |
| trustedinstaller.broker | 531-532 | High | TrustedInstaller | RestorePoint | Reversible | SummaryAndRestorePoint |
| session.plan | 533 | Safe | User | None | NothingToRestore | None |
| install.pre-install | 536 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.environment | 537 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.choices | 538 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.features | 539 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.services | 540 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.tweaks | 541 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.components | 542 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.software | 543 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.shell-refresh | 544 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| install.phase.appx-support | 545 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| windows.transition | 546 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| iso.create | 547 | Low | Admin | None | NothingToRestore | SimpleClick |
| iso.inject | 548 | Low | Admin | None | NothingToRestore | SimpleClick |
| install.build.pipeline | 547-548 | Safe | User | None | NothingToRestore | None |
| system.upgrade | 549 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| users.initialize | 550 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| health.check | 551 | Safe | User | None | NothingToRestore | None |
| state.persistence | 552 | Safe | User | None | NothingToRestore | None |
| package.verification | 553 | Safe | User | None | NothingToRestore | None |
| component.servicing | 554 | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint |
| powershell.module-initialization | 555 | Safe | User | None | NothingToRestore | None |
| manager.playbook | 529 | Safe | User | None | NothingToRestore | None |

Todas variants Atlas/WinUtil según origen (sin Evo), supportedBuilds DEFAULT_BUILDS, provenance con pin + ledger_refs, technicalNote cita línea y describe efecto. Estado Specified porque no hay acción del motor.

### 2) Catorce filas son EVO-Exclusive y no se mapean a id del pin

Líneas 515-526,528-529 describen requisitos propios de EVO (Compile.ps1 con Get-ChildItem functions, main.ps1 Remove-WinUtilTempScript, Initialize-WinUtilRunspacePool/Start-WinUtilJob, Invoke-WPFPresets/Impex, Write-WinUtilLog, Invoke-WPFundoall, Get-WinUtilTweaksStateReport, Write-WinUtilErrorRecord, Atlas Manager/Playbook). No existen ids en los ledgers de origen; se clasifican EVO-Exclusive alta confianza.

### 3) Las filas Mapped de la sección 16 se mapean a ids reales del pin (atlas:effect/atlas:script/atlas:rust) y corrigen 5 errores del paso 4e

| línea | texto | id del pin | capacidades |
|---|---|---|---|
| 530 | Instalación mediante AME Wizard | atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Install-Atlas.ps1::Invoke-AtlasInstallPhase#0 | ame-wizard |
| 531 | Instalación mediante TrustedInstaller | atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasTrustedInstallerBroker.ps1::<top>#0 | trustedinstaller.broker |
| 532 | TrustedInstaller Broker | atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasTrustedInstallerBroker.ps1::<top>#0 | trustedinstaller.broker |
| 533 | Install Plan | atlas:script:package/Executables/AtlasModules/Scripts/Install/Install-Plan.ps1 | session.plan |
| 534 | Install Session | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Invoke-AtlasInstallSession.ps1::<top>#0 | — (agrupada en session.plan) |
| 535 | Installation Phases | atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Install-Atlas.ps1::Invoke-AtlasInstallPhase#0 | — |
| 536 | Pre-Install | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-PreInstallPhase.ps1::<top>#0 | install.pre-install |
| 537 | Environment Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-EnvironmentPhase.ps1::<top>#0 | install.phase.environment (corrige Remove-OneDriveCurrentUserData) |
| 538 | Choices Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ChoicesPhase.ps1::<top>#0 | install.phase.choices |
| 539 | Features Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-FeaturesPhase.ps1::<top>#0 | install.phase.features |
| 540 | Services Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1::<top>#0 | install.phase.services (corrige tests/Atlas.Toggles.Tests.ps1) |
| 541 | Tweaks Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-TweaksPhase.ps1::<top>#0 | install.phase.tweaks |
| 542 | Components Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ComponentsPhase.ps1::<top>#0 | install.phase.components |
| 543 | Software Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-SoftwarePhase.ps1::<top>#0 | install.phase.software |
| 544 | Shell Refresh Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ShellRefreshPhase.ps1::<top>#0 | install.phase.shell-refresh |
| 545 | AppX Support Phase | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-AppxSupportPhase.ps1::<top>#0 | install.phase.appx-support |
| 546 | Windows Transition | atlas:effect:package/Executables/AtlasModules/Scripts/Preparation/WindowsTransition.ps1::Set-AtlasFeatureUpdateTarget#0 | windows.transition |
| 547 | ISO Creation | atlas:rust:app/src/services/iso.rs | iso.create / install.build.pipeline |
| 548 | ISO Injection | atlas:rust:app/src/services/windows_iso.rs | iso.inject / install.build.pipeline |
| 549 | Upgrade System | atlas:effect:package/Executables/AtlasModules/Scripts/Install/Invoke-AtlasInstallSession.ps1::<top>#0 | system.upgrade |
| 550 | New User Initialization | atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Initialize-NewUser.ps1::<top>#0 | users.initialize |
| 551 | Atlas Health | atlas:script:package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1 | health.check |
| 552 | Toggle State Persistence | atlas:rust:app/src/services/atlas_state.rs | state.persistence (corrige Desktop.ps1/tests) |
| 553 | Package Verification | atlas:effect:package/Executables/AtlasModules/Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1::Install-AtlasCbsPackage#0 | package.verification (corrige Removal.ps1) |
| 554 | Component Servicing | atlas:effect:package/Executables/AtlasModules/Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1::Remove-AtlasCbsRepairSourcePolicy#0 | component.servicing |
| 555 | PowerShell Module Initialization | atlas:rust:app/src/services/powershell.rs | powershell.module-initialization |

### 4) Informative-Header 514,527,556,557

Encabezados de modo (WinUtil/AtlasOS) y notas metodológicas regla d, sin capacidad.

### 5) Sin conflictos nuevos

La orquestación de instalación no conflicta con tweaks reversibles; no se declaran conflictsWith nuevos.

## Consecuencias y Reservas

- Todo es **Specified sin ejecutar**: las 33 capacidades documentan la intención del pin (provenance con ledger_refs y rel_line verificado) pero el motor no las ejecuta; estado Specified sin acciones por falta de orquestador/TrustedInstaller/ISO.
- Descripciones de install.phase.*, trustedinstaller.broker, windows.transition, iso.*, state.persistence, powershell.module-initialization, health.check redactadas desde el inventario y nombres de archivo: NO VERIFICADO contra el cuerpo completo del pin (solo asserts de existencia).
- Ejecución real del instalador Atlas/ISO no probada en VM.
- La fase **Defaults** del pin (`Install/Phases/Invoke-DefaultsPhase.ps1`, re-aplica toggles tras `Choices`) **no figura en el inventario** (no hay línea 513–557 que la nombre); se documenta aquí como hallazgo del pin y no se crea capacidad ni ledger para ella (inventario manda).
- 33 capacidades sin acciones: requieren módulos de instalación en el motor (ADR-0005 pendiente).
- **Validación en Windows real pendiente** (2026-12-28): `dotnet-ci` en `windows-2025`/`windows-11-arm` cubre build y tests unitarios con fakes, pero no acredita instalación real, Explorer/AppX/Store ni RestorePoint en cliente Windows 10 (19045) / 11 (22631/26100/26200) x64. Pendiente checklist manual `docs/PRUEBA_EN_VM.md` antes de merge.
- Cifras medidas: 319 capacidades 146 Implemented 173 Specified 447 acciones secciones 1-16 ledger 588 filas 321 Mapped 144 Absent 71 Informative 51 EVO 1 Mapped-To-App.

Los cambios de motor quedan para una etapa posterior (referencia: commit 0b739105).
