# EVO CLEAN

Optimizador **exclusivo para Windows** (10 22H2 · 11 23H2/24H2/25H2/26H2),
C# / .NET 10 LTS (`net10.0-windows`) con UI WPF. Licencia **GPL-3.0-only**
(ver `LICENSE`; motivo: AtlasOS es `GPL-3.0-only` y sus datos entran en el
catálogo — **confirmado por el responsable** el 2026-11-24 (reloj del agente, UTC),
`docs/legal/upstream-licenses.md`).

> Estado: **Etapa 25** — 334 capacidades (146 Implemented, 188 Specified, 447 acciones) en 17 secciones, ledger de conciliación 588 filas (321 Mapped, 51 EVO-Exclusive, 144 Absent-At-Pin, 71 Informative-Header), cobertura verificada 322/322 sin huecos. Ver `docs/reports/etapa25.md` para el corte actual y `docs/reports/` para el histórico por etapa.

## Documentos que mandan

| Fichero | Qué es |
|---|---|
| `docs/AGENT_CONTRACT.md` | Contrato de trabajo y requisitos maestros (REQ-000…006). **Se lee al inicio de cada capa.** |
| `docs/requirements/INVENTARIO_USUARIO.md` | Inventario del responsable (17 secciones). Recibido y conciliado (588 filas, `inventory/ledger/inventory-reconciliation.tsv`). |
| `inventory/upstream.lock.json` | SHAs fijados de WinUtil y AtlasOS. |
| `THIRD_PARTY_NOTICES.md` | Atribuciones (MIT de WinUtil, GPL-3.0 de AtlasOS). |
| `docs/reports/` | Informes por paso/etapa, con evidencias literales (`etapa24.md` es el vigente). |
| `docs/adr/` | Decisiones de arquitectura (15 ADRs, `ADR-0015` vigente para sección 16). |

## Herramientas

```bash
# 1. Reproduce las fuentes fijadas en /tmp/upstream (verifica SHA, idempotente)
python3 tools/ledger_extract/fetch_upstream.py

# 2. Verifica conciliación y cobertura (sin .NET, solo Python stdlib)
python3 tools/ledger_extract/validate_reconciliation.py
python3 tools/ledger_extract/verify_catalog_coverage.py
python3 tools/ledger_extract/generate_coverage_matrix.py --check
python3 tools/ledger_extract/build_final_reconciliation.py --check

# 3. Pruebas del canal ci-report (crea un remoto bare local, no toca GitHub)
bash tests/ci/test_publish_report.sh

# 4. Publicar artefactos de CI en la rama huérfana ci-report
bash tools/ci/publish-report.sh <directorio> <etiqueta> <estado>
```

## Leer resultados de CI

El CDN de logs (`results-receiver.actions.githubusercontent.com`) está bloqueado
para el agente. Método estándar:

```bash
git fetch origin ci-report
git show origin/ci-report:latest/<etiqueta>/runner-matrix.md
```

Workflows activos: `ledger-verify` (verifica ledger+catálogo+cobertura), `dotnet-ci` (build+tests .NET en Windows), `probe` (sonda de entorno), `release-exe` (artefacto).

## Entorno

El agente trabaja en Linux **sin .NET ni PowerShell**. Todo build o test de
.NET/PowerShell ocurre en GitHub Actions (`.github/workflows/`).
Los runners hosted de Windows son **Server** salvo `windows-11-arm` (único Client real, build 26200): sirven para compilar y tests unitarios, no para validar AppX/Store/Explorer (ERRATA-EVO-003).

## Estructura

- `src/` — 7 proyectos .NET (Evo.Core, Evo.Detection, Evo.Engine, Evo.Catalog, Evo.Windows, Evo.Testing, Evo.App)
- `catalog/` — catálogo declarativo (17 JSON, 334 capacidades) + `windows-releases.json`
- `inventory/` — ledger de conciliación y mapeos upstream
- `tools/ledger_extract/` — 40+ scripts Python de extracción y verificación (deterministas, stdlib-only)
- `tests/` — tests Python + xUnit C#

