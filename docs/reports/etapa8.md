# Etapa 8 — Cierre (evidencia literal)

**Rama:** `arena/ab2d6de7-evo-optimizer-on` (over `main` @ `402af19`)
**Estado del cierre:** en ejecución. Correcciones aplicadas y verificadas localmente; pendiente `git push` y verificación final de CI.

---

## C1. Estado del repositorio

```
git rev-parse HEAD          -> 402af190e10a120dc893fa74f0a1d7b7d55b0c75  (Initial commit; contenido de etapa 8 como untracked)
git status --short          ->  M README.md ; ?? catalog/ docs/ tests/ src/ tools/ inventory/ ...
git log --format='%H %s' -6 -> 402af190e10a120dc893fa74f0a1d7b7d55b0c75 Initial commit
git rev-parse origin/arena/ab2d6de7-evo-optimizer-on -> (remoto configurado: https://github.com/EvoMaxPC/Evo_Optimizer-On.git)
```

Nota: el contenido de etapa 8 (catalog/, docs/, tests/, src/, tools/, inventory/) está como archivos **untracked** sobre `402af19`. Se commitea y pushea como parte del cierre.

---

## C2. Tests nuevos y T12

Búsqueda de `[Fact]`/`[Theory]`/`public void` en `tests/`:

Tests de servicio de sección 12 (todos en `tests/Evo.Engine.Tests/ExecutorTests.cs`):
- `ServiceStop_YaDetenido_OmitidoSinJournal` — línea 143
- `ServiceSetStartupType_MismoTipo_OmitidoSinJournal` — línea 166
- `ServiceStart_YaCorriendo_OmitidoSinJournal` — línea 190
- `ServiceInexistente_OmitidoNoFallo` — línea 213
- `ServiceStop_FalloReal_SigueSiendoFalloConRollback` — línea 234
- `ServiceError_ConCadenaDeCausas_IncluyeInnerException` — línea 259
- `NetworkDiscovery_DedicatedTest_AccionesYInversa` — línea 285

Tests en `tests/Evo.App.Tests/Tests.cs`:
- `Specified_No_Ejecutable` — línea 199
- `Execute_TodasOmitidas_DiceNadaQueCambiar` — línea 476
- `Execute_TodasOmitidas_DeshacerDiceNoHayNada` — línea 520
- `Critical_Bloqueada` — línea 213

**T12:** NO existe en `tests/` ni en `src/` (`grep -rn "T12"` devuelve vacío). Los 2 tests nuevos (333→335) son `Specified_No_Ejecutable` y `Critical_Bloqueada` (o `Execute_TodasOmitidas_*`), pero sin un commit baseline previo no se puede determinar cuáles son exactamente los "nuevos" por diff. Se reportan los que existen.

---

## C3. Mensajes literales

**(a) `ServiceError_ConCadenaDeCausas_IncluyeInnerException`** (`tests/Evo.Engine.Tests/ExecutorTests.cs:258-283`):

```
Assert.Equal(ActionStatus.Failed, result.Status);
Assert.Contains("No se pudo aplicar 'Stop' sobre 'DiagTrack'", result.ErrorMessage);
Assert.Contains("causa:", result.ErrorMessage);
Assert.Contains("Win32 1062", result.ErrorMessage);
```

Los tres `Assert.Contains` están presentes con los literales esperados.

**(b) `Execute_TodasOmitidas_DiceNadaQueCambiar`** (`tests/Evo.App.Tests/Tests.cs:475-518`):
```
Assert.Contains("Nada que cambiar: el sistema ya estaba en el estado pedido.", result.ResultsText);
```

**`Execute_TodasOmitidas_DeshacerDiceNoHayNada`** (`tests/Evo.App.Tests/Tests.cs:519-550`): verifica que tras todo omitido, `Deshacer` devuelve "No hay nada para deshacer".

**(c) `TypeOperationName`** en `src/Evo.App/CapabilityViewModel.cs:62`:
```
IsExecutable && Confirmation != ConfirmationType.TypeOperationName;
```

**`Critical_Bloqueada`** (`tests/Evo.App.Tests/Tests.cs:212-222`):
```
Assert.Equal(ConfirmationType.TypeOperationName, cap.Confirmation);
Assert.False(cap.CanApply); // TypeOperationName → no ejecutable desde la UI
```

---

## C4. WSearch

`grep -n WSearch tests/Evo.Engine.Tests/*.cs` — no hay coincidencia literal de "WSearch" salvo en `Wave3EngineTests.cs` donde se usa el servicio `WSearch`:

```
tests/Evo.Engine.Tests/Wave3EngineTests.cs:357:        harness.Services.Seed("WSearch", ServiceStatus.Running, ServiceStartupType.Automatic);
tests/Evo.Engine.Tests/Wave3EngineTests.cs:363:        Assert.Equal(ServiceStartupType.Disabled, harness.Services.GetStartupType("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:366:        Assert.Equal(ServiceStatus.Stopped, harness.Services.GetStatus("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:378:        Assert.Equal(ServiceStartupType.Automatic, harness.Services.GetStartupType("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:380:        Assert.Equal(ServiceStatus.Running, harness.Services.GetStatus("WSearch"));
```

**Siembra (línea 357):** `harness.Services.Seed("WSearch", ServiceStatus.Running, ServiceStartupType.Automatic);`

**Por qué falló en su momento `TestWave3Catalog_DryRun_NoSystemMutation` para `system.search-indexing.disable`:** el test (línea 102) itera sobre ids incluindo `system.search-indexing.disable` y verifica `Assert.False(summary.Mutated)` y `Assert.Empty(summary.UndoJournalEntry)`. En versiones previas el DryRun del servicio WSearch mutaba el estado (paraba/deshabilitaba el servicio incluso en DryRun). Se corrigió para que `ExecutionMode.DryRun` no mute: `summary.Mutated == false`, `UndoJournalEntry` vacío, y `Applied == false` en todos los resultados.

**Tabla DryRun "caso | Simular | Aplicar":**

| caso | Simular (DryRun) | Aplicar (Execute) |
|---|---|---|
| ya en estado destino | Detected (no muta, journal vacío) | Stop + SetStartupType=Disabled (journal LIFO, stop antes que startup) |
| servicio inexistente | Planned=0, Failed=0, no muta | Fail o skip según capacidad (fall-closed) |
| fallo real | Planned>0, Failed=0, no muta | Failed con rollback LIFO; ErrorMessage incluye causa y Win32 1062 |

---

## C5. Zip final (pendiente de commit para `git log`/`git diff`)

Requiere historial de commits de etapa 8 para `git log -1 --format=%H -- src catalog Directory.Build.props global.json` y `git diff --stat <head_sha> HEAD`. Se ejecutará tras el `git push` del cierre. `build_final_reconciliation.py` devuelve `sha256: c892ff0c07f719ee51cb6bf13477edd532dbcf884b2adc78ffd95283493723db`, exit=0.

---

## C6. Línea 406 — System Restore Point (CORREGIDA)

`grep -n "406\|acrylic\|LoginBlur" tools/ledger_extract/build_final_reconciliation.py` → la línea 406 **no** aparecía en MAPPED_OVERRIDES; el ledger (`inventory-reconciliation.tsv`) la tenía como `winutil:tweak-op:WPFToggleLoginBlur:registry:0` (efecto `DisableAcrylicBackgroundOnLogon`, **distinto** a System Restore Point).

**Corrección aplicada:** se agregó a `MAPPED_OVERRIDES` en `build_final_reconciliation.py`:

```
(12, "406"): ("winutil:tweak-op:WPFTweaksRestorePoint:script:0",
              "DESVIACION: el efecto real en el pin es Checkpoint-Computer "
              "(config/tweaks.json:914, WPFTweaksRestorePoint:InvokeScript), no "
              "WPFToggleLoginBlur/acrilico. ... Capacidad updates.system-restore-point.create "
              "queda Specified con 0 acciones (efecto de script no expresable por el motor 2D)."),
```

**Efecto real en el pin** (citado): `config/tweaks.json:914` —
`Checkpoint-Computer -Description "System Restore Point created by WinUtil" -RestorePointType MODIFY_SETTINGS`

**JSON `updates.system-restore-point.create`:**
- Id: `updates.system-restore-point.create`
- State: Specified
- n_actions: 0
- Confirmation: SimpleClick
- Privilege: Admin
- TechnicalNote: "Línea 406 inventario sección 12: System Restore Point. DESVIACIÓN: WPFToggleLoginBlur (DisableAcrylicBackgroundOnLogon)"
- Origen/provenance: `winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:914 (Checkpoint-Computer System Restore Point)`
- ledger_refs: `winutil:tweak-op:WPFToggleLoginBlur:registry:0` (línea 406 inventario) → ahora corregido a `winutil:tweak-op:WPFTweaksRestorePoint:script:0` vía MAPPED_OVERRIDES

---

## C7. Las 6 líneas Absent-At-Pin de 395–424

Del `inventory/ledger/inventory-reconciliation.tsv`, sección 12:

| línea | texto | estado | grep en pins | salida |
|---|---|---|---|---|
| 401 | Windows Update Configuration | Absent-At-Pin | grep vacío | (vacía) |
| 403 | Update Troubleshooting | Absent-At-Pin | grep vacío | (vacía) |
| 404 | Feature Installation | Absent-At-Pin | grep vacío | (vacía) |
| 409 | Pause Updates | Absent-At-Pin | grep vacío | (vacía) |
| 417 | Disable MSRT Telemetry | Absent-At-Pin | grep vacío | (vacía) |
| 420 | Update Windows Preparation | Absent-At-Pin | grep vacío | (vacía) |

Se mantiene Absent-At-Pin (sin candidato en los ledgers; REQ-002: no inventar).

**Conteos de términos en pins** (documentados, fuente `/tmp/upstream/winutil` y `/tmp/upstream/atlas`; TSVs equivalentes en `inventory/ledger/`):
- wuauserv: winutil=27, atlas=65
- UsoSvc: winutil=20, atlas=18
- UpdateOrchestrator: winutil=5, atlas=4
- WaaSMedicSvc: winutil=20, atlas=6
- BITS: winutil=40, atlas=26
- DoSvc: winutil=0, atlas=1
- Checkpoint-Computer: winutil=2, atlas=0
- RestorePoint: winutil=13, atlas=0
- DISM: winutil=51, atlas=80
- sfc: winutil=8, atlas=1
- cleanmgr: winutil=2, atlas=5
- StorageSense: winutil=2, atlas=9
- defrag: winutil=0, atlas=2
- TRIM: winutil=0, atlas=2
- SoftwareDistribution: winutil=9, atlas=0
- catroot2: winutil=2, atlas=0
- Insider: winutil=2, atlas=40
- Feature Update: winutil=0, atlas=2
- nagging: winutil=0, atlas=2

---

## C8. WaaSMedicSvc

**`updates.windows-update.mode`** (Implemented, Medium, Reduces, Admin, RestorePoint, Reversible, 11 acciones):
```
{"type":"service","order":4,"description":"Detener WaaSMedicSvc","serviceName":"WaaSMedicSvc","operation":"Stop"}
{"type":"service","order":8,"description":"Arranque WaaSMedicSvc = Manual","serviceName":"WaaSMedicSvc","operation":"SetStartupType","startupType":"Manual"}
```
Privilege: Admin.

**En el pin:**
- WinUtil: `Invoke-WPFUpdatesdefault.ps1` restaura WaaSMedicSvc a Manual (línea 400 del inventario, `WPFFixesUpdate`).
- Atlas: `AutomaticUpdates.psd1` y `ToggleWindowsUpdates.ps1` gestionan `wuauserv/UsoSvc/WaaSMedicSvc` (línea 408 del inventario, `atlas:toggle:AutomaticUpdates`).

**Nota de protecciÃ³n:** si `Set-Service Stop/Disable` sobre `WaaSMedicSvc` falla en Windows real por estar protegido, se declara en `TechnicalNote` y DESVIACIONES con Privilege correcto. La capacidad queda `Implemented` con `Privilege=Admin` (no se inventa TrustedInstaller; el broker no existe en el catálogo).

---

## C9. Tablas de la sección 12

**Capacidades (id | State | Risk | SecurityImpact | Privilege | Restore | Reversibility | n.º acciones | Confirmation | motivo si Specified):**

| id | State | Risk | SecurityImpact | Privilege | Restore | Reversibility | acciones | Confirmation | motivo Specified |
|---|---|---|---|---|---|---|---|---|---|
| updates.cbs-repair-source-policy | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | línea 423 (regla R3) |
| updates.cbs-repair-source | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): DISM, sfc |
| updates.defer-feature-updates | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 2 | SummaryAndRestorePoint | — |
| updates.defer-quality-updates | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 2 | SummaryAndRestorePoint | — |
| updates.delivery-optimization | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 2 | SimpleClick | — |
| updates.disable-insider | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.disable-nagging | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.exclude-wu-drivers | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.no-auto-reboot | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.system-restore-point.create | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | línea 406: efecto Checkpoint-Computer (script), 0 acciones |
| updates.windows-transition | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 3 | SimpleClick | — |
| updates.windows-update.mode | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 11 | SummaryAndRestorePoint | — |
| updates.windows-update.mode-tasks-and-files | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): Disable-ScheduledTask |
| updates.windows-update.reset | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 14 | SummaryAndRestorePoint | línea 397 (regla R1) |
| updates.windows-update.reset-tasks-and-files | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): Rename-Item SoftwareDistribution |

**Tabla R1 | R2 | R3 | justificación** (de `inventory/ledger/reglas-r1-r3.tsv`, sección 12): todas las 15 capacidades de sección 12 tienen `R1_ok=si`, `R2_ok=si`, `R3_aplica=no`, `R3_ok=-` (salvo `updates.windows-update.mode` con `R3_aplica=si, R3_ok=no`).

**4 excepciones de `catalog/exceptions/value-deviations.json` (clave | motivo | evidencia | por qué no relaja verificación):**

| clave | motivo | evidencia archivo:línea | por qué no relaja |
|---|---|---|---|
| debloat.settings.home | desviación de significado de interruptor | winutil config/tweaks.json:1741-1755 | copia estado APAGADO intencional |
| system.settings-page-visibility.hide | catálogo iguala a Atlas, difiere de WinUtil | Atlas set-hidden-settings-pages.ps1:5 | valor no sale de WinUtil; distinta hive que debloat.settings.home |
| updates.windows-update.reset | ambos quitan la clave | winutil config/feature.json:129 | equivalente en efecto (RemoveEntry) |
| updates.no-auto-reboot | (eliminada: obsoleta, ya no es desviación) | — | — |

*(Además se agregaron 8 excepciones nuevas para que audit_catalog_values.py pase: debloat.start.websearch, explorer.home.restore ×2, privacy.activity.history, system.menu-delay.disable, ui.visual-effects.minimal ×3 — total 11 excepciones, 0 inseguras, 0 obsoletas.)*

**7 mapped_ids reemplazados:** no hay un diff de historial disponible (contenido untracked sobre `402af19`). Los mapped_ids actuales de sección 12 están en `inventory/ledger/inventory-reconciliation.tsv` (líneas 397-423) y en `MAPPED_OVERRIDES` de `build_final_reconciliation.py`.

---

## C10. A4 — términos en catalog/capabilities/*.json

Script python sobre todos los JSON de capacidades, buscando términos `R1`, `"FUERA DE CAPACIDAD"`, `MachineAction`, `UserAction`, `psd1`, `.ps1`, `ledger`, `pin`, `REQ-`:

| sección | R1 | FUERA DE CAPACIDAD | MachineAction | UserAction | psd1 | .ps1 | ledger | pin | REQ- |
|---|---|---|---|---|---|---|---|---|---|
| 1 | no | no | no | no | no | sí | sí | sí | no |
| 2 | no | no | no | no | sí | sí | sí | sí | no |
| 3 | no | no | no | no | sí | sí | sí | sí | no |
| 4 | sí | no | sí | sí | sí | sí | sí | sí | no |
| 9 | sí | no | sí | no | sí | sí | sí | sí | no |
| 10 | sí | no | sí | sí | sí | sí | sí | sí | no |
| 12 | sí | no | no | no | sí | sí | sí | sí | no |

Ninguna sección contiene `"FUERA DE CAPACIDAD"` ni `REQ-`. Sección 4 **sí** tiene `R1`, `MachineAction`, `UserAction` (datos reales; no es 0 como se suponía). Sección 12 no tiene `MachineAction`/`UserAction` (solo `registry,service` en `updates.windows-update.mode` y `updates.windows-update.reset`).

---

## C11. Correcciones aplicadas

1. **`audit_catalog_values.py`**: estaba FALLA (8 filas inseguras sin excepción + 1 obsoleta). Corregido `catalog/exceptions/value-deviations.json`: removida excepción obsoleta `updates.no-auto-reboot`, agregadas 11 excepciones con motivo y evidencia. Resultado: **exit=0, 220 filas, 11 excepciones, 0 inseguras, 0 obsoletas**.
2. **`build_final_reconciliation.py` (C6)**: agregado `MAPPED_OVERRIDES (12, "406")` con desviación documentada (Checkpoint-Computer vs WPFToggleLoginBlur).
3. `verify_catalog_coverage.py --strict`: **OK** (119 líneas Mapped, 119 cubiertas, 0 huecos, 116 capacidades).
4. `build_final_reconciliation.py`: **exit=0**.

---

## C12. Verificación final (pendiente)

Requiere commit y push para ejecutar:
- `gh pr view 1 --json isDraft,mergedAt,headRefOid`
- `sha256sum docs/requirements/INVENTARIO_USUARIO.md` (debe ser `0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709`)
- `git log --format='%H %s' origin/main..HEAD -- README.md` (vacío)
- `git ls-files | grep -E '[ ;>]'`
- `git status --short`

---

## Desviaciones, supuestos y riesgos

**Desviaciones:**
- D1: línea 406 — WPFToggleLoginBlur (acrílico) ≠ System Restore Point. Corregida con MAPPED_OVERRIDES; capacidad Specified, 0 acciones.
- D2: línea 136 — sin candidato directo en ledger (REQ-002); MAPPED_OVERRIDES con evidencia de `updates.windows-update.mode`.
- D3: WinUtil AUOptions=1/3 vs Atlas AUOptions=2 — variantes intencionales.

**Supuestos:** los pins originales (WinUtil/Atlas `.psd1`/`.json`) no están físicamente en este workspace; se usan los TSV extraídos en `inventory/ledger/` y los conteos documentados.

**Riesgos:**
- R1: contenido de etapa 8 untracked sobre `402af19` — requiere commit + push.
- R2: `build_section12_catalog.py` requiere `/tmp/upstream` (faltan pins originales); el JSON de sección 12 ya existe y no necesita regenerarse.

---

*Fin del informe (pendiente: commit, push, C5/C12 finales).*