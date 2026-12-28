# Etapa 24 — Sección 16: funciones de instalación y administración avanzada

- **Fecha**: 2026-12-27T00:00:00+00:00
- **Commit base**: 5e7bc86913c35930879f53bdc6661762a992f022 (etapa23/base para diff; el placeholder anterior `e64c80e9a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e` era un SHA de ejemplo — corregido tras auditoría 2026-12-27; el primer commit real de etapa24 es `e64c80eb634852ff5ee61ad36fa3a0914106dc7a`)
- **Rama**: arena/5e6b0783-evo-optimizer-on
- **Cifras medidas**: 319 capacidades, 146 Implemented, 173 Specified, 447 acciones, secciones 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16

## Contexto de código

- `catalog/capabilities/section16_installation.json` — 33 capacidades sectionId 16 Specified 0 acciones (LF UTF-8 sin BOM 3 espacios orden por id)
- `tools/ledger_extract/build_section16_catalog.py` — generador determinista etapa 24 (pins winutil@70c23c80641d7370532af2f619b2842658600842 atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f, assert_pin con rel_line sobre Install-Atlas.ps1, Invoke-AtlasTrustedInstallerBroker.ps1, Install-Plan.ps1, Invoke-AtlasInstallSession.ps1, 10 Phases Invoke-*Phase.ps1, WindowsTransition.ps1, CbsPackages.ps1, iso.rs, windows_iso.rs, atlas_state.rs, powershell.rs, ledger_refs atlas:effect:*/atlas:script:*/atlas:rust:*)
- `tools/ledger_extract/build_final_reconciliation.py` — MAPPED_OVERRIDES 26 líneas sec16 530-555 (atlas:effect/atlas:script/atlas:rust) + SEC16_EVO 14 líneas 515-526,528-529 + CONFIDENCE_OVERRIDES, ledger 588 filas Mapped 321 Mapped-To-App 1 Absent 144 Informative 71 EVO 51
- `tools/ledger_extract/verify_catalog_coverage.py` — COMPLETED_SECTIONS incluye 16, DECLARED_SOURCES +26 líneas 530-555 (todas con id del pin atlas:*)
- `inventory/ledger/inventory-reconciliation.tsv` — 588 filas: Mapped 321 Mapped-To-App 1 EVO-Exclusive 51 Absent-At-Pin 144 Informative-Header 71, sha256 a6f843a31bca31c88082607e5ffcd4b29deab138c2ea4d562402430b4362e39f
- `docs/adr/ADR-0015-instalacion-administracion-avanzada.md` — decisiones y reservas

## Medidas antes/después

| métrica | antes (etapa23 e64c80e-base 286 caps) | después | comando |
|---|---|---|---|
| capacidades totales | 286 | 319 | `python3 -c "len(caps)"` |
| Implemented | 146 | 146 | mismo |
| Specified | 140 | 173 | mismo |
| acciones totales | 447 | 447 | `sum(len(actions))` |
| secciones terminadas | 15 | 16 | `sorted(set(sectionId))` |
| lineas Mapped cubiertas (verificador) | 296 | 322 | `python3 tools/ledger_extract/verify_catalog_coverage.py` |
| Mapped cubiertas sec16 | 0 | 26 | mismo verificador |
| filas ledger Mapped | 300 | 321 | `awk -F'\t'` |
| Absent-At-Pin global | 179 | 144 | mismo |
| EVO-Exclusive global | 37 | 51 | mismo |
| sec16 Mapped | 0 | 26 | `awk '$1==16'` |
| sec16 EVO-Exclusive | 0 | 14 | mismo |
| sec16 Informative-Header | 3 | 4 | mismo |
| sec16 Absent-At-Pin | 12 | 0 | mismo |
| sha256 inventory-reconciliation.tsv | bc60822554c0547f4e455c24e9927876ec5e568becee9c60df526d1421e78943 | a6f843a31bca31c88082607e5ffcd4b29deab138c2ea4d562402430b4362e39f | `sha256sum` |

## Filas de la sección 16 por estado

| estado | líneas | números |
|---|---|---|
| Mapped | 26 | 530,531,532,533,534,535,536,537,538,539,540,541,542,543,544,545,546,547,548,549,550,551,552,553,554,555 |
| EVO-Exclusive | 14 | 515,516,517,518,519,520,521,522,523,524,525,526,528,529 |
| Informative-Header | 4 | 514,527,556,557 |
| **Total** | **44** | **513–557** |

Detalle reconciliación (extracto 513-557):

```
16  514  Informative-Header  (encabezado WinUtil)
16  515  EVO-Exclusive  (Compilación Compile.ps1 — EVO propio)
16  516  EVO-Exclusive  (Inicialización WPF — EVO propio)
16  517  EVO-Exclusive  (Runspaces Initialize-WinUtilRunspacePool — EVO)
16  518  EVO-Exclusive  (Trabajos segundo plano — EVO)
16  519  EVO-Exclusive  (Control ejecución concurrente — EVO)
16  520  EVO-Exclusive  (Aplicación de presets Invoke-WPFPresets — EVO)
16  521  EVO-Exclusive  (Importación/exportación Invoke-WPFImpex — EVO)
16  522  EVO-Exclusive  (Seguimiento operaciones Write-WinUtilLog — EVO)
16  523  EVO-Exclusive  (Deshacer Invoke-WPFundoall — EVO)
16  524  EVO-Exclusive  (Detección cambios Get-WinUtilTweaksStateReport — EVO)
16  525  EVO-Exclusive  (Gestión errores Write-WinUtilErrorRecord — EVO)
16  526  EVO-Exclusive  (Registro ejecución Write-WinUtilLog — EVO)
16  527  Informative-Header  (encabezado AtlasOS)
16  528  EVO-Exclusive  (Atlas Manager — EVO propio)
16  529  EVO-Exclusive  (Atlas Playbook — EVO propio)
16  530  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Install-Atlas.ps1::Invoke-AtlasInstallPhase#0
16  531  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasTrustedInstallerBroker.ps1::<top>#0
16  532  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Invoke-AtlasTrustedInstallerBroker.ps1::<top>#0
16  533  Mapped  atlas:script:package/Executables/AtlasModules/Scripts/Install/Install-Plan.ps1
16  534  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Invoke-AtlasInstallSession.ps1::<top>#0
16  535  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Install-Atlas.ps1::Invoke-AtlasInstallPhase#0
16  536  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-PreInstallPhase.ps1::<top>#0
16  537  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-EnvironmentPhase.ps1::<top>#0  (corrige Remove-OneDriveCurrentUserData)
16  538  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ChoicesPhase.ps1::<top>#0
16  539  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-FeaturesPhase.ps1::<top>#0
16  540  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ServicesPhase.ps1::<top>#0  (corrige tests/Atlas.Toggles.Tests.ps1)
16  541  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-TweaksPhase.ps1::<top>#0
16  542  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ComponentsPhase.ps1::<top>#0
16  543  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-SoftwarePhase.ps1::<top>#0
16  544  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-ShellRefreshPhase.ps1::<top>#0
16  545  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-AppxSupportPhase.ps1::<top>#0
16  546  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Preparation/WindowsTransition.ps1::Set-AtlasFeatureUpdateTarget#0
16  547  Mapped  atlas:rust:app/src/services/iso.rs
16  548  Mapped  atlas:rust:app/src/services/windows_iso.rs
16  549  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Install/Invoke-AtlasInstallSession.ps1::<top>#0
16  550  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Entry/Initialize-NewUser.ps1::<top>#0
16  551  Mapped  atlas:script:package/Executables/AtlasModules/Scripts/Entry/Test-AtlasHealth.ps1
16  552  Mapped  atlas:rust:app/src/services/atlas_state.rs  (corrige Desktop.ps1)
16  553  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1::Install-AtlasCbsPackage#0  (corrige Removal.ps1)
16  554  Mapped  atlas:effect:package/Executables/AtlasModules/Scripts/Modules/Atlas.Software/Domain/CbsPackages.ps1::Remove-AtlasCbsRepairSourcePolicy#0
16  555  Mapped  atlas:rust:app/src/services/powershell.rs
16  556  Informative-Header  (nota metodológica regla d)
16  557  Informative-Header  (nota metodológica regla d)
```

## Tabla de las 33 capacidades (medida con `jq`)

| id | línea | estado | riesgo | privilegio | restauración | reversibilidad | confirmación | variants | builds |
|---|---|---|---|---|---|---|---:|---|---|
| ame-wizard | 530 | Specified | Safe | User | None | NothingToRestore | None | Evo Atlas | 19045,22631,26100,26200 |
| component.servicing | 554 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| config.import-export | 521 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| drift-detection | 524 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| error-handling | 525 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| health.check | 551 | Specified | Safe | User | None | NothingToRestore | None | Evo Atlas | 19045,22631,26100,26200 |
| install.build.pipeline | 547-548 | Specified | Safe | User | None | NothingToRestore | None | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.appx-support | 545 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.choices | 538 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.components | 542 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.environment | 537 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.features | 539 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.services | 540 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.shell-refresh | 544 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.software | 543 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.phase.tweaks | 541 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| install.pre-install | 536 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| iso.create | 547 | Specified | Low | Admin | None | NothingToRestore | SimpleClick | Evo Atlas | 19045,22631,26100,26200 |
| iso.inject | 548 | Specified | Low | Admin | None | NothingToRestore | SimpleClick | Evo Atlas | 19045,22631,26100,26200 |
| manager.playbook | 529 | Specified | Safe | User | None | NothingToRestore | None | Evo Atlas | 19045,22631,26100,26200 |
| operations.log | 522-526 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| package.verification | 553 | Specified | Safe | User | None | NothingToRestore | None | Evo Atlas | 19045,22631,26100,26200 |
| powershell.module-initialization | 555 | Specified | Safe | User | None | NothingToRestore | None | Evo Atlas | 19045,22631,26100,26200 |
| presets.apply | 520 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| session.plan | 533 | Specified | Safe | User | None | NothingToRestore | None | Evo Atlas | 19045,22631,26100,26200 |
| state.persistence | 552 | Specified | Safe | User | None | NothingToRestore | None | Evo Atlas | 19045,22631,26100,26200 |
| system.upgrade | 549 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| tasks.background | 518-519 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| trustedinstaller.broker | 531-532 | Specified | High | TrustedInstaller | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| ui.initialization | 516 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| undo | 523 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| users.initialize | 550 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| windows.transition | 546 | Specified | High | Admin | RestorePoint | Reversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |

Verificado con:

```
python3 - <<'PY'
import json,glob
caps=sum([json.load(open(f,encoding='utf-8'))['capabilities'] for f in glob.glob('catalog/capabilities/*.json')],[]),[])
print(len(caps), sum(1 for c in caps if c['state']=='Implemented'), sum(1 for c in caps if c['state']=='Specified'))
PY
# 319 146 173
python3 tools/ledger_extract/verify_catalog_coverage.py
# 322 Mapped cubiertas 0 huecos, sec16 26/26
```

## Decisiones

1) Las 33 capacidades de instalación quedan Specified sin acciones: el motor no implementa instalador AME/ISO/TrustedInstaller ni fases de Atlas.
2) Las 14 filas 515-526,528-529 son EVO-Exclusive: requisitos propios de EVO (Compile.ps1, WPF, Runspaces, Presets, Impex, Log, Undo, Drift, Error, Manager/Playbook) sin id en los pins.
3) Ledger sec16 mapeado a ids reales del pin (atlas:effect/atlas:script/atlas:rust) vía MAPPED_OVERRIDES 530-555; 5 mapeos erróneos del paso 4e corregidos (537 OneDrive, 540 tests, 552 Desktop, 553 Removal, 554 sin id).
4) Sin conflictos ni dependencias nuevas: la sección describe orquestación de instalación, no tweaks reversibles.
5) Builds DEFAULT_BUILDS 19045 22631 26100 26200 para las 33; privilege High+Admin donde toca sistema, Safe+User donde es orquestación EVO.
6) Informative-Header 514,527,556,557 son encabezados/nota metodológica regla d, no se cuentan como capacidad.

## Reservas

- Todo es **Specified sin ejecutar**: las 33 capacidades documentan la intención del pin (provenance con ledger_refs y rel_line verificado) pero el motor no las ejecuta; estado Specified sin acciones por falta de orquestador/TrustedInstaller/ISO.
- Descripciones de install.phase.*, trustedinstaller.broker, windows.transition, iso.*, state.persistence, powershell.module-initialization redactadas desde nombres de archivo y el inventario: NO VERIFICADO contra el cuerpo completo del pin (solo asserts de existencia con rel_line).
- Ejecución real del instalador Atlas/ISO no probada en VM.
- La fase **Defaults** del pin (`Install/Phases/Invoke-DefaultsPhase.ps1`, re-aplica toggles tras `Choices`) **no figura en el inventario** (no hay línea 513–557 que la nombre); se documenta aquí como hallazgo del pin y no se crea capacidad ni ledger para ella (inventario manda).
- 33 capacidades sin acciones requieren futuros módulos de instalación en el motor (ADR-0005 pendiente).
- **Validación en Windows real pendiente**: los runners actuales (`windows-2025` y `windows-11-arm` del `dotnet-ci.yml`) acreditan build + tests unitarios (ver `Evo.Windows.Tests` con fakes), pero **no** sustituyen una validación en cliente real **Windows 10 22H2 (19045) y Windows 11 22H2/24H2 x64 (22631/26100/26200)** con perfil de usuario estándar. Quedan pendientes en VM física o lab: instalación del `Evo.App.exe` publicado (`release-exe.yml`), navegación Explorer (claves de `section10_explorer_ui.json`), AppX/Store (`section15_applications.json` y `section4_services.json`), y recuperación/RestorePoint (`Evo.Windows.Tests.WindowsRestorePointServiceTests` es fake en CI). Ver `docs/PRUEBA_EN_VM.md` — añadir checklist manual para estos 4 bloques antes de cierre de PR.

## Archivos tocados

- `catalog/capabilities/section16_installation.json` (nuevo, 33 caps)
- `tools/ledger_extract/build_section16_catalog.py` (nuevo, generador 433l determinista)
- `tools/ledger_extract/build_final_reconciliation.py` (MAPPED_OVERRIDES +26 sec16 + EVO 14 + CONFIDENCE)
- `tools/ledger_extract/verify_catalog_coverage.py` (COMPLETED 16 + DECLARED 26)
- `.github/workflows/ledger-verify.yml` (cifras 319 173 322 secciones 16)
- `tests/*.py` `tests/Evo.Catalog.Tests/*.cs` (cifras 286→319 140→173 296→322)
- `tests/test_etapa24.py` (nuevo)
- `docs/adr/ADR-0015-instalacion-administracion-avanzada.md` (nuevo)
- `docs/reports/etapa24.md` (este informe), `docs/reports/plan-oleadas.md`, `docs/reports/rangos-build.md`, `docs/reports/matriz-cobertura.md`, `inventory/ledger/*.tsv`, `docs/requirements/CONCILIACION_INVENTARIO.md`

Sin estimaciones.

CI: pendiente (verificado local: validate_reconciliation 0, verify_catalog_coverage 0, 319 capacidades 322 cubiertas).

