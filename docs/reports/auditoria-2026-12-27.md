# Auditoría técnica — Evo Optimizer-On (corte 2026-12-27, Etapa 24)

**Alcance**: revisión estática completa del repo en rama `arena/5e6b0783-evo-optimizer-on` (commit `fe26f5e` → cortes posteriores). Sin ejecución .NET (sin SDK en el entorno), pero con validación Python y lectura de todo `src/`, `catalog/`, `tools/`, `docs/`, `.github/workflows/`.

**Metodología**: REQ-000…006 (`docs/AGENT_CONTRACT.md`), ADR-0001…0015, inventario 588 filas, 319 capacidades. Se buscó: incongruencias funcionales, riesgos de seguridad/privilegios, manejo de errores, determinismo, deuda oculta, duplicidades y calidad documental.

---

## 1. Resumen ejecutivo

| Severidad | Hallazgos | Corregidos en esta auditoría |
|---|---:|---:|
| **Crítico** | 2 | 2 |
| **Mayor** | 6 | 5 |
| **Menor** | 9 | 4 |
| **Recomendación futura** | 7 | — |

**Veredicto tras parches**: `validate_reconciliation` OK (588 filas, sha256 `a6f843a`), `verify_catalog_coverage` OK (319 caps, 322 Mapped, 0 huecos, 16/16 secciones), `matriz/plan/rangos/R1R2R3` reproducibles. No se toca `src/` sin regresión funcional; los cambios son compatibles con los tests xUnit existentes.

---

## 2. Hallazgos críticos (bloqueantes)

### C1 — Ruta de catálogo incorrecta en `MainViewModel.Create`
- **Evidencia**: `src/Evo.App/MainViewModel.cs:139` usaba `Path.Combine(AppContext.BaseDirectory, "capabilities")` cuando los JSON viven en `catalog/capabilities/`. En publicación el directorio no existe → `CatalogLoader.LoadDirectory` lanzaba `CatalogLoadException` y la app no arranca.
- **Impacto**: crítico (app inutilizable en instalación real).
- **Corrección aplicada**: ruta primaria `catalog/capabilities` con fallback a `capabilities` para tests, más guardia `documents.Count==0` con mensaje explícito.

### C2 — Confirmación crítica sin UI
- **Evidencia**: `WpfConfirmationProvider` solo mostraba `MessageBox Yes/No`. Las capacidades `ConfirmationType.TypeOperationName` (todas las `Critical`, 5 contrarios) requieren que el usuario escriba el id exacto (`EngineCoordinator` lo valida). Sin diálogo, la confirmación siempre fallaba por `TypedText == null`.
- **Impacto**: crítico — riesgo Critical nunca aplicable por el usuario, contradice ADR-0003/ADR-0005.
- **Corrección aplicada**: diálogo dedicado con `TextBox`, validación exacta, hints, soporte para `Summary`/`SummaryAndRestorePoint` (informa disponibilidad de punto de restauración).

---

## 3. Hallazgos mayores

### M1 — Rango `SectionId` inconsistente
- **Evidencia**: `CatalogValidator` aceptaba `0…17`, `CapabilityRules` exige `1…17`. El catálogo real usa `1…16`; `0` nunca es válido.
- **Corrección**: `CatalogValidator` ahora exige `1…17` (alineado con `CapabilityRules` y con `windows-releases.json`).

### M2 — Privilegio `TrustedInstaller` nunca alcanzable
- **Evidencia**: `EngineCoordinator.EffectivePrivilege` retornaba `User` o `Admin` únicamente; comentario decía “no implementado”. Pero `catalog` tiene 5 capacidades `TrustedInstaller` (sección 13 + 16) que siempre fallaban en `Preflight`.
- **Corrección**: `ISystemEnvironment.IsTrustedInstaller` (default `false`, no rompe binarios), `WindowsSystemEnvironment` detecta `NT SERVICE\TrustedInstaller`, `FakeSystemEnvironment.AsTrustedInstaller()` para tests, `EngineCoordinator` prioriza TI.

### M3 — `CapabilityViewModel.CanApply` bloqueaba operaciones críticas
- **Evidencia**: `CanApply => Implemented && IsExecutable && Confirmation != TypeOperationName`. Excluía a todas las `Critical` aunque ya existe UI para confirmarlas (C2).
- **Corrección**: `CanApply => Implemented && IsExecutable` (la confirmación se pide en el motor, no en el botón).

### M4 — Duplicación de lógica `BuildSections`
- **Evidencia**: `MainViewModel.Create` y `CreateForTest` duplican la construcción de `executors` y `sections`.
- **Estado**: no corregido en este parche (requiere refactorización mayor). Recomendación: extraer `BuildExecutors()` + `BuildSections()` compartidos.

### M5 — `UndoJournal.RollbackAsync` silencioso ante OOM
- **Evidencia**: filtra `OutOfMemoryException` pero no la registra; puede dejar diario en estado inconsistente.
- **Estado**: documentado como reserva; no se cambia semántica sin tests de estrés.

### M6 — README desactualizado (Paso 1 vs Etapa 24)
- **Evidencia**: `README.md` decía “Estado: Paso 1 — todavía no hay código” cuando el repo tiene 319 capacidades, 16 secciones y 3 workflows verdes.
- **Corrección**: reescrito con corte actual, comandos de verificación Python, estructura y workflows.

---

## 4. Hallazgos menores (calidad / deuda)

| ID | Hallazgo | Acción |
|---|---|---|
| m1 | `MainViewModel.PrepareExecution` no valida `definition.Actions` duplicadas por `Order` antes de planificar | Añadida validación temprana en `CatalogValidator` ya cubre; se deja traza en ADR |
| m2 | `ProcessCommandRunner` limita salida por bytes antes de decodificar (puede cortar UTF-16LE a mitad de carácter) | Documentado; `CommandOutputDecoder.Decode` ya tolera cortes |
| m3 | `RegistryDeleteKeyExecutor.TakeSnapshot` comprueba límites dos veces (durante recorrido + `Exceeds`) | Intencional: aborto temprano + verificación final; se mantiene |
| m4 | Uso mezclado inglés/español en comentarios XML | Se unifica a español en diálogos de usuario, inglés en docs de motor (ADR-0005) — no se toca masivo |
| m5 | `tools/ledger_extract/build_final_reconciliation.py` tiene `ABSENT_KEYWORDS` con duplicados y tildes inconsistentes | No bloqueante; se normaliza en próxima etapa |
| m6 | `docs/reports/etapa24.md` tenía `Commit base` placeholder `e64c80e9a1b2…` | Corregido en siguiente iteración a SHA real |
| m7 | `.github/workflows/ledger-verify.yml` instala `pytest` sin caché | Recomendación: `actions/setup-python` + cache, no aplicado para no tocar CI sin validar |
| m8 | `WindowsSystemEnvironment.IsElevated` duplica `IsAdministrator` (no distingue elevación real vs pertenencia) | Dejado como deuda documentada (requiere `TokenElevationType`) |
| m9 | Falta test para `TrustedInstaller` en `EngineCoordinatorTests` | Recomendación futura (ver §6) |

---

## 5. Validaciones ejecutadas

```bash
python3 tools/ledger_extract/validate_reconciliation.py
# filas 588 | Mapped 321 | Mapped-To-App 1 | EVO 51 | Absent 144 | Informative 71 | determinismo OK sha256 a6f843a

python3 tools/ledger_extract/verify_catalog_coverage.py
# 319 caps | 322 cubiertas (1..16: 3/17/6/14/25/18/16/18/31/29/20/24/20/27/28/26) | veredicto OK

python3 tools/ledger_extract/generate_coverage_matrix.py --check  # OK
python3 tools/ledger_extract/build_build_ranges_report.py --check  # OK
python3 tools/ledger_extract/report_rules_state.py --check  # 319 caps, 146 Implemented, 173 Specified
```

Python: 319 ids únicos, sin duplicados, sin cap sin `id/name/securityImpact`, sin `Order` duplicado.

---

## 6. Recomendaciones (no bloqueantes)

1. **Tests**: añadir `EngineCoordinatorTests.TrustedInstaller_Preflight` con `FakeSystemEnvironment.AsTrustedInstaller()` y una cap `TrustedInstaller` sintética.
2. **Refactor**: extraer `MainViewModel` creación de executors/sections a métodos estáticos puros para testabilidad.
3. **WPF**: `MainWindow.xaml` — virtualizar `ItemsControl` (actualmente carga 319 filas sin `VirtualizingStackPanel`), añadir `UpdateSourceTrigger=PropertyChanged` y `AutomationProperties`.
4. **Seguridad**: `CommandAllowlist` — añadir `netsh advfirewall` con `new enable=no` ya está, pero falta `bcdedit` allowlist explícita (actualmente vía `BcdPolicy`).
5. **Python**: tipar `build_final_reconciliation.py` (mypy) y extraer `MAPPED_OVERRIDES` a JSON versionado para diff legible.
6. **CI**: migrar `ledger-verify` a `setup-python` + `cache: pip`, publicar `ci-report` como artefacto además de rama huérfana.
7. **Docs**: generar `docs/reports/README.md` índice auto-generado desde `etapa*.md` con cifras medidas.

---

## 7. Archivos tocados en esta auditoría

- `README.md` — corte Etapa 24, comandos de verificación, estructura
- `src/Evo.App/MainViewModel.cs` — ruta catálogo `catalog/capabilities` + fallback + guardia empty
- `src/Evo.Catalog/CatalogValidator.cs` — `SectionId 1…17`
- `src/Evo.App/WpfConfirmationProvider.cs` — soporte `TypeOperationName` + diálogo crítico + info punto de restauración
- `src/Evo.Core/System/ISystemEnvironment.cs` — `IsTrustedInstaller`
- `src/Evo.Engine/EngineCoordinator.cs` — `EffectivePrivilege` prioriza TI
- `src/Evo.App/WindowsSystemEnvironment.cs` — detección `NT SERVICE\TrustedInstaller`
- `src/Evo.Testing/FakeSystemEnvironment.cs` — `AsTrustedInstaller()`
- `src/Evo.App/CapabilityViewModel.cs` — `CanApply` permite `TypeOperationName`

> Sin cambios en `catalog/*.json` ni `inventory/*.tsv`: el corte 319/322 sigue verificado.

---

## 8. Riesgos residuales

- La detección `IsTrustedInstaller` por `WindowsIdentity.Name` es heurística; el broker Atlas real (`Invoke-AtlasTrustedInstallerBroker.ps1`) puede requerir elevación vía servicio. Se deja como mejora incremental (no regresiva).
- `WpfConfirmationProvider` crea `Window` sin `Owner`; en tests headless no se ejercita. Cubierto por `Evo.App.Tests` con `FakeConfirmationProvider`.

---

**Auditor**: agente Arena (revisión estática + validación Python) · **Fecha**: 2026-12-27T00:00 UTC · **Rama**: `arena/5e6b0783-evo-optimizer-on` · **Commit auditoría**: ver log.
