# Etapa 25 — Sección 17: capacidades adicionales que no debemos perder

- **Fecha**: 2026-12-28T00:00:00+00:00
- **Commit base**: 29c136da723bae7a58a4e908fd1da18eee686769 (HEAD tras corrección ADR-0015 duplicado y SHA etapa24)
- **Rama**: arena/5e6b0783-evo-optimizer-on
- **Cifras medidas**: 334 capacidades, 146 Implemented, 188 Specified, 447 acciones, secciones 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17

## Contexto de código

- `catalog/capabilities/section17_additional.json` — 15 capacidades sectionId 17 Specified 0 acciones (evo.*)
- `tools/ledger_extract/build_section17_catalog.py` — generador determinista etapa25 (evo:exclusive ledger_refs)
- `tools/ledger_extract/verify_catalog_coverage.py` — COMPLETED_SECTIONS incluye 17, 334 caps 322 cubiertas 0 huecos 17/17 secciones
- `inventory/ledger/inventory-reconciliation.tsv` — sec17 49 filas: 15 EVO-Exclusive (565,566,569,572,575,578,581,584,587,590,593,596,599,602,605) +2 Absent (563,591) +32 Informative
- `docs/adr/ADR-0016-capacidades-adicionales.md` — decisiones

## Medidas antes/después

| métrica | antes (etapa24 319 caps) | después | comando |
|---|---|---|---|
| capacidades totales | 319 | 334 | `python -c "len(caps)"` |
| Implemented | 146 | 146 | mismo |
| Specified | 173 | 188 | mismo |
| acciones totales | 447 | 447 | `sum(len(actions))` |
| secciones terminadas | 16 | 17 | `sorted(set(sectionId))` |
| líneas Mapped cubiertas | 322 | 322 | `verify_catalog_coverage.py` |
| filas ledger | 588 | 588 | `wc -l` |
| sha256 inventory-reconciliation.tsv | a6f843a | a6f843a | sin cambio |

## Filas sección 17 por estado

| estado | líneas | números |
|---|---|---|
| EVO-Exclusive | 15 | 565,566,569,572,575,578,581,584,587,590,593,596,599,602,605 |
| Absent-At-Pin | 2 | 563,591 |
| Informative-Header | 32 | resto |
| **Total** | **49** | **559–607** |

## Tabla 15 capacidades (evo.*)

| id | línea | riesgo | privilegio |
|---|---|---|---|
| evo.install.options | 565 | Low | Admin |
| evo.settings.restore | 566 | Low | Admin |
| evo.state.registry | 569 | Safe | User |
| evo.changes.detect | 572 | Safe | User |
| evo.environment.report | 575 | Safe | User |
| evo.iso.install | 578 | Low | Admin |
| evo.usb.create | 581 | Low | Admin |
| evo.repair.windows | 584 | Medium | Admin |
| evo.privilege.control | 587 | Medium | Admin |
| evo.trustedinstaller.operations | 590 | High | TrustedInstaller |
| evo.controls.individual | 593 | Safe | User |
| evo.program.update | 596 | Low | User |
| evo.diagnostics.install | 599 | Low | Admin |
| evo.compatibility.versions | 602 | Safe | User |
| evo.automation | 605 | Medium | Admin |

Verificado con:
```
python3 -c "import json,glob; caps=sum([json.load(open(f))['capabilities'] for f in glob.glob('catalog/capabilities/*.json')],[]),[]); print(len(caps), sum(1 for c in caps if c['state']=='Implemented'), sum(1 for c in caps if c['state']=='Specified'))"
# 334 146 188
python3 tools/ledger_extract/verify_catalog_coverage.py
# 334 caps 322 cubiertas 0 huecos 17/17
```

## Decisiones

1. Sec17 modelada como Specified sin acciones (igual que sec16): sin motor dedicado aún, pero trazable.
2. Dos Absent sin capacidad (563,591) quedan documentados como deuda.
3. Sin nuevos conflictos/dependencias.

## Reservas

- Todo Specified sin ejecutar (igual que sec16).
- Validación Windows real pendiente (ver etapa24 Reservas y PRUEBA_EN_VM §7).
- Dos Absent requieren diseño futuro (perfiles/presets y TI engine).

## Archivos tocados

- `catalog/capabilities/section17_additional.json` (nuevo, 15 caps)
- `tools/ledger_extract/build_section17_catalog.py` (nuevo, generador)
- `tools/ledger_extract/verify_catalog_coverage.py` (COMPLETED 17, 334)
- `.github/workflows/ledger-verify.yml` (cifras 334, 188, 17 secciones)
- `tests/*.py` `tests/Evo.Catalog.Tests/*.cs` (cifras 319→334, 173→188)
- `tests/test_etapa24.py` → `test_etapa25.py` (sec17)
- `docs/adr/ADR-0016*` (nuevo), `docs/reports/etapa25.md` (este), `README.md` (334/17)

CI: pendiente (verificado local: 334 caps, 322 cubiertas).

Los cambios de motor quedan para una etapa posterior (referencia: commit 0b739105).
