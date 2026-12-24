# Etapa 23 — Sección 15: administración de aplicaciones

- **Fecha**: 2026-12-24T05:35:15+00:00
- **Commit base**: 59e83ce9ede841a3ecb0f68f845c36252a2f3395
- **Rama**: arena/5e6b0783-evo-optimizer-on
- **Cifras medidas**: 286 capacidades, 146 Implemented, 140 Specified, 447 acciones, secciones 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15

## Contexto de código

- `catalog/capabilities/section15_applications.json` — 21 capacidades sectionId 15 Specified 0 acciones (LF UTF-8 sin BOM 3 espacios orden por id)
- `tools/ledger_extract/build_section15_catalog.py` — generador determinista etapa 23 (pins winutil@70c23c80641d7370532af2f619b2842658600842 atlas@ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f, assert_pin con rel_line sobre Invoke-WPFInstall.ps1, Install-WinUtilProgramWinget.ps1, InstallSoftware.psd1, Install-OpenShell.ps1, Install-OpenShellTheme.ps1, Install-Toolbox.ps1, Initialize-AtlasLibreWolfUser.ps1, ledger_refs winutil:nav-entry:*/atlas:toggle:*/atlas:script:*)
- `tools/ledger_extract/build_final_reconciliation.py` — MAPPED_OVERRIDES 26 líneas sec15 482-497,500-511 excl 507/512 + ABSENT_OVERRIDES 489 + CONFIDENCE_OVERRIDES
- `tools/ledger_extract/verify_catalog_coverage.py` — COMPLETED_SECTIONS incluye 15, DECLARED_SOURCES +14 (487,488,490-497,504,505,508,510)
- `inventory/ledger/inventory-reconciliation.tsv` — 588 filas: Mapped 300 Mapped-To-App 1 EVO-Exclusive 37 Absent-At-Pin 179 Informative-Header 71
- `docs/adr/ADR-0014-administracion-de-aplicaciones.md` — decisiones y reservas

## Medidas antes/después

| métrica | antes (origin/main 59e83ce) | después | comando |
|---|---|---|---|
| capacidades totales | 253 | 286 | `python3 -c "len(caps)"` |
| Implemented | 146 | 146 | mismo |
| Specified | 107 | 140 | mismo |
| acciones totales | 447 | 447 | `sum(len(actions))` |
| secciones terminadas | 13 | 15 | `sorted(set(sectionId))` |
| lineas Mapped cubiertas (verificador) | 250 | 296 | `python3 tools/ledger_extract/verify_catalog_coverage.py` |
| Mapped cubiertas sec15 | 0 | 28 | mismo verificador |
| filas ledger Mapped | 262 | 300 | `awk -F'\\t'` |
| Absent-At-Pin global | 213 | 179 | mismo |
| sec15 Mapped | 0 | 27 | `awk '$1==15'` |
| sec15 Mapped-To-App | 5 | 1 | mismo |
| sec15 Absent-At-Pin | 12 | 1 | mismo |
| sec15 Informative-Header | 3 | 3 | mismo |
| sha256 inventory-reconciliation.tsv | 59e83ce-base | 09f4b0f91fdade6451a6dee80efa209c164e8ff656554570bb11fc38813da31b | `sha256sum` |

## Filas de la sección 15 por estado

| estado | líneas | números |
|---|---|---|
| Mapped | 27 | 482,483,484,485,486,487,488,490,491,492,493,494,495,496,497,500,501,502,503,504,505,506,508,509,510,511,512 |
| Absent-At-Pin | 1 | 489 |
| Mapped-To-App | 1 | 507 |
| Informative-Header | 3 | 481,498,499 |
| **Total** | **32** | **480–512** |

Detalle reconciliación (extracto 480-512):

```
15  481  Informative-Header
15  482  Mapped  winutil:nav-entry:WingetRadioButton
15  483  Mapped  winutil:nav-entry:ChocoRadioButton
15  484  Mapped  winutil:nav-entry:WPFInstall
15  485  Mapped  winutil:nav-entry:WPFInstallUpgrade
15  486  Mapped  winutil:nav-entry:WPFUninstall
15  487  Mapped  apps.catalog.categories
15  488  Mapped  apps.catalog.search
15  489  Absent-At-Pin  (portables: solo "reportable" en Step-WinUtilJob.ps1)
15  490  Mapped  apps.appx.install
15  491  Mapped  apps.appx.remove
15  492  Mapped  apps.appx.provisioned-remove
15  493  Mapped  apps.selection.import-export
15  494  Mapped  apps.catalog
15  495  Mapped  apps.catalog
15  496  Mapped  apps.catalog
15  497  Mapped  apps.catalog
15  498  Informative-Header  (nota metodológica regla d)
15  499  Informative-Header  (encabezado AtlasOS)
15  500  Mapped  atlas:toggle:InstallSoftware
15  501  Mapped  atlas:toggle:RemoveEdge
15  502  Mapped  atlas:script:Install-OpenShell.ps1
15  503  Mapped  atlas:script:Install-OpenShellTheme.ps1
15  504  Mapped  repair.process-explorer-install-removal
15  505  Mapped  repair.process-explorer-install-removal
15  506  Mapped  atlas:script:Install-Toolbox.ps1
15  507  Mapped-To-App  winutil:catalog-entry:nvclean
15  508  Mapped  apps.copilot.install
15  509  Mapped  atlas:toggle:MicrosoftStore
15  510  Mapped  repair.winget-trust-verification
15  511  Mapped  atlas:script:Initialize-AtlasLibreWolfUser.ps1
15  512  Mapped  atlas:effect:Removal.ps1::Invoke-AtlasAppxPerUserRemoval
```

## Tabla de las 21 capacidades (medida con `jq`)

| id | línea | estado | riesgo | privilegio | restauración | reversibilidad | confirmación | variants | builds |
|---|---|---|---|---|---|---|---|---|---|
| apps.winget.install | 482 | Specified | Low | Admin | SessionUndo | Reversible | SimpleClick | Evo WinUtil | 19045,22631,26100,26200 |
| apps.choco.install | 483 | Specified | Low | Admin | SessionUndo | Reversible | SimpleClick | Evo WinUtil | 19045,22631,26100,26200 |
| apps.update | 484 | Specified | Low | Admin | SessionUndo | Reversible | SimpleClick | Evo WinUtil | 19045,22631,26100,26200 |
| apps.update-all | 485 | Specified | Medium | Admin | RestorePoint | Reversible | Summary | Evo WinUtil | 19045,22631,26100,26200 |
| apps.uninstall | 486 | Specified | High | Admin | None | Irreversible | SummaryAndRestorePoint | Evo WinUtil | 19045,22631,26100,26200 |
| apps.catalog.categories | 487 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| apps.catalog.search | 488 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| apps.appx.install | 490 | Specified | Low | Admin | SessionUndo | Reversible | SimpleClick | Evo WinUtil | 19045,22631,26100,26200 |
| apps.appx.remove | 491 | Specified | High | Admin | None | Irreversible | SummaryAndRestorePoint | Evo WinUtil | 19045,22631,26100,26200 |
| apps.appx.provisioned-remove | 492 | Specified | High | Admin | None | Irreversible | SummaryAndRestorePoint | Evo WinUtil | 19045,22631,26100,26200 |
| apps.selection.import-export | 493 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| apps.catalog | 494-497 | Specified | Safe | User | None | NothingToRestore | None | Evo WinUtil | 19045,22631,26100,26200 |
| apps.picker | 500 | Specified | Low | User | SessionUndo | Reversible | SimpleClick | Evo Atlas | 19045,22631,26100,26200 |
| apps.edge.manage | 501 | Specified | High | Admin | None | Irreversible | SummaryAndRestorePoint | Evo Atlas | 19045,22631,26100,26200 |
| apps.openshell.install | 502 | Specified | Low | Admin | SessionUndo | Reversible | SimpleClick | Evo Atlas | 19045,22631,26100,26200 |
| apps.openshell.theme | 503 | Specified | Low | Admin | SessionUndo | Reversible | SimpleClick | Evo Atlas | 19045,22631,26100,26200 |
| apps.toolbox.install | 506 | Specified | Low | Admin | SessionUndo | Reversible | SimpleClick | Evo Atlas | 19045,22631,26100,26200 |
| apps.copilot.install | 508 | Specified | Low | User | SessionUndo | Reversible | SimpleClick | Evo Atlas | 22631,26100,26200 |
| apps.microsoft-store.restore | 509 | Specified | Low | Admin | SessionUndo | Reversible | SimpleClick | Evo Atlas | 19045,22631,26100,26200 |
| apps.librewolf.init-user | 511 | Specified | Low | User | SessionUndo | Reversible | SimpleClick | Evo Atlas | 19045,22631,26100,26200 |
| apps.appx.package-management | 512 | Specified | Medium | Admin | RestorePoint | Reversible | Summary | Evo Atlas | 19045,22631,26100,26200 |

Verificado con:

```
python3 - <<'PY'
import json,glob
caps=sum([json.load(open(f,encoding='utf-8'))['capabilities'] for f in glob.glob('catalog/capabilities/*.json')],[])
print(len(caps), sum(1 for c in caps if c['state']=='Implemented'), sum(1 for c in caps if c['state']=='Specified'))
PY
# 286 146 140
python3 tools/ledger_extract/verify_catalog_coverage.py
# 296 Mapped cubiertas 0 huecos, sec15 28/28
```

## Decisiones

1) WinGet/Chocolatey/AppX/AppX provisionados quedan Specified sin acciones: motor sin módulos de instalación.
2) applications.json no se cuenta como mejora y se modela como apps.catalog única (línea 498 Informative).
3) Ledger sec15 mapeado a ids reales del ledger (winutil:nav-entry, atlas:toggle, atlas:script) o vía DECLARED_SOURCES a ids de capacidad.
4) Conflicto simétrico apps.copilot.install ↔ debloat.copilot.remove.
5) Fila 489 Absent-At-Pin (grep sin soporte portables, solo reportable en Step-WinUtilJob.ps1).
6) Corrección provenance repair.winget-trust-verification a atlas:script:Test-TrustedWinget.ps1 y background.store-archiving + atlas:manifest:qol/disable-auto-app-archival.
7) Otros provenance: background.search-indexing.* + turn-off-windows-search-box.psd1; repair.sfc-scan/dism + MachineState; repair.disk-check captura salida.

## Reservas

- Descripciones de apps.openshell.install, apps.openshell.theme, apps.toolbox.install, apps.librewolf.init-user, apps.picker, apps.edge.manage, apps.copilot.install, apps.microsoft-store.restore y apps.appx.package-management NO VERIFICADO contra cuerpo completo del pin (solo nombres de archivo e inventario).
- Ejecución real de WinGet/Chocolatey/AppX no probada en VM.
- Catálogo sección 2 editado a mano (no existe build_section2_catalog.py).
- 21 capacidades sin acciones requieren futuros módulos de instalación (ADR-0005 pendiente).

## Archivos tocados

- `catalog/capabilities/section15_applications.json` (nuevo, 21 caps)
- `tools/ledger_extract/build_section15_catalog.py` (nuevo, generador)
- `tools/ledger_extract/build_final_reconciliation.py` (26 MAPPED 1 ABSENT sec15)
- `tools/ledger_extract/verify_catalog_coverage.py` (COMPLETED 15 +14 DECLARED_SOURCES)
- `catalog/capabilities/section2_debloat.json` (conflicto simétrico manual)
- `catalog/capabilities/section7_memory_background.json` (5 provenances extendidas)
- `catalog/capabilities/section14_repair_diagnostic.json` (3 provenances extendidas + nota disk-check)
- `tools/ledger_extract/validate_reconciliation.py` (excepción turn-off-windows-search-box.psd1)
- `.github/workflows/ledger-verify.yml` (cifras 286 140 296 secciones 15)
- `tests/*.py` `tests/Evo.Catalog.Tests/*.cs` (cifras 265→286 119→140 268→296)
- `tests/test_etapa23.py` (nuevo)
- `docs/adr/ADR-0014-administracion-de-aplicaciones.md` (nuevo)
- `docs/reports/etapa23.md` (este informe), `docs/reports/plan-oleadas.md`, `docs/reports/rangos-build.md`, `docs/reports/matriz-cobertura.md`, `inventory/ledger/*.tsv`, `docs/requirements/CONCILIACION_INVENTARIO.md`

Sin estimaciones.

CI: pendiente (verificado local: validate_reconciliation 0, verify_catalog_coverage 0, 286 capacidades 296 cubiertas).
