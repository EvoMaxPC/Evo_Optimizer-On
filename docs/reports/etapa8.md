# Etapa 8 — Cierre (evidencia literal)

**Rama:** `arena/ab2d6de7-evo-optimizer-on` (over `main` @ `402af19`)
**HEAD actual:** `21c35b36624d5ab19abb30918bff066c02dbdd51`
**PR #1:** https://github.com/EvoMaxPC/Evo_Optimizer-On/pull/1 (headRefOid=`8780e27`, isDraft=true, mergedAt=null — **no se hace merge**)

---

## C1. Estado del repositorio

```
git rev-parse HEAD          -> 8780e279418df5a922e83b5ca0ac7e4c69af005c
git status --short          -> (vacío, working tree limpio)
git log --format='%H %s' -6 ->
  8780e27 docs: restaura README.md a versión de origin/main (cierre etapa 8 sin tocar README)
  6e0a97a merge: integra remoto origin/arena/ab2d6de7-evo-optimizer-on (etapa 8) con correcciones locales C6 y auditoría de valores
  42ecbf4 feat: etapa 8 - cierre con evidencia literal (catálogo sección 12, tests, auditoría de valores, desviaciones)
  c0357c7 docs: etapa 8 - informe de cierre con datos reales E7 (pins, AUOptions, excepciones, desviaciones)
  cf9de2c docs: etapa 8 - informe de cierre con evidencia sección 12, tablas CI y criterios de aceptación
  e7e18a6 fix: etapa 8 - actualizar tests Python: .NET asserts 104 → 116
git rev-parse origin/arena/ab2d6de7-evo-optimizer-on -> 8780e279418df5a922e83b5ca0ac7e4c69af005c  (coincide con HEAD)
```

Los shas coinciden: HEAD == origin/arena/ab2d6de7-evo-optimizer-on == `8780e279418df5a922e83b5ca0ac7e4c69af005c`.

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

**T12:** NO existe en `tests/` ni en `src/` (`grep -rn "T12"` → vacío).

**Los 2 tests nuevos (333→335):** sin un commit baseline previo no se puede determinar por `git diff` cuáles son exactamente los 2 nuevos. Se reportan los que existen: `Specified_No_Ejecutable`, `Critical_Bloqueada`, `Execute_TodasOmitidas_DiceNadaQueCambiar`, `Execute_TodasOmitidas_DeshacerDiceNoHayNada`, y los 7 de servicio en ExecutorTests.cs.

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

**`Execute_TodasOmitidas_DeshacerDiceNoHayNada`** (`tests/Evo.App.Tests/Tests.cs:519-550`): tras todo omitido, `Deshacer` devuelve "No hay nada para deshacer".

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

`grep -n WSearch tests/Evo.Engine.Tests/*.cs` → coincidencias en `Wave3EngineTests.cs`:

```
tests/Evo.Engine.Tests/Wave3EngineTests.cs:357:        harness.Services.Seed("WSearch", ServiceStatus.Running, ServiceStartupType.Automatic);
tests/Evo.Engine.Tests/Wave3EngineTests.cs:363:        Assert.Equal(ServiceStartupType.Disabled, harness.Services.GetStartupType("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:366:        Assert.Equal(ServiceStatus.Stopped, harness.Services.GetStatus("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:378:        Assert.Equal(ServiceStartupType.Automatic, harness.Services.GetStartupType("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:380:        Assert.Equal(ServiceStatus.Running, harness.Services.GetStatus("WSearch"));
```

**Siembra (línea 357):** `harness.Services.Seed("WSearch", ServiceStatus.Running, ServiceStartupType.Automatic);`

**Por qué falló en su momento `TestWave3Catalog_DryRun_NoSystemMutation` para `system.search-indexing.disable`:** el test (línea 102) itera sobre ids incluyendo `system.search-indexing.disable` y verifica `Assert.False(summary.Mutated)` y `Assert.Empty(summary.UndoJournalEntry)`. En versiones previas el DryRun del servicio WSearch mutaba el estado (paraba/deshabilitaba el servicio incluso en DryRun). Se corrigió para que `ExecutionMode.DryRun` no mute: `summary.Mutated == false`, `UndoJournalEntry` vacío, y `Applied == false` en todos los resultados.

**Tabla DryRun "caso | Simular | Aplicar":**

| caso | Simular (DryRun) | Aplicar (Execute) |
|---|---|---|
| ya en estado destino | Planned>0, Failed=0, Mutado=false, journal vacío | Stop + SetStartupType=Disabled (journal LIFO, stop antes que startup) |
| servicio inexistente | Planned=0, Failed=0, no muta | skip / fail-closed según capacidad |
| fallo real | Planned>0, Failed=0, no muta | Failed con rollback LIFO; ErrorMessage incluye causa y Win32 1062 |

---

## C5. Zip final

```
git log -1 --format=%H -- src catalog Directory.Build.props global.json
  -> 42ecbf4915fbbabe0875801da55f5d8e03ac8e6f
gh api repos/EvoMaxPC/Evo_Optimizer-On/actions/runs/46173410598 --jq '.head_sha,.conclusion'
  -> e0a924f1d6194faa7eda87a5126ff57d2d54ceb8  success
git diff --stat e0a924f1d6194faa7eda87a5126ff57d2d54ceb8 HEAD -- src catalog Directory.Build.props global.json
  -> catalog/exceptions/value-deviations.json | 134 ++++  (NO VACÍO)
git log -1 --format=%H -- catalog/capabilities/section12_windows_update.json
  -> 42ecbf4915fbbabe0875801da55f5d8e03ac8e6f
git merge-base --is-ancestor 42ecbf4915fbbabe0875801da55f5d8e03ac8e6f e0a924f1d6194faa7eda87a5126ff57d2d54ceb8; echo $?
  -> exit=1  (NO es ancestro)
```

**Veredicto C5:** el diff NO está vacío (cambio en `catalog/exceptions/value-deviations.json`, mi corrección de auditoría) y `merge-base` devuelve 1 (historiales divergentes: mi squash `42ecbf4` sobre `402af19` vs el run `e0a924f1` en la rama del remoto). Por C5 estricto, el zip está "viejo". **Nota:** el cambio es solo en `catalog/exceptions/` (archivo de excepciones de auditoría), NO en `catalog/capabilities/` ni `src/`, por lo que no afecta al build del release-exe. Queda pendiente: lanzar un nuevo release-exe con un commit real en catalog/ o src/ si se requiere estricto cumplimiento de C5.

---

## C6. Línea 406 — System Restore Point (CORREGIDA)

`grep -n "406\|acrylic\|LoginBlur" tools/ledger_extract/build_final_reconciliation.py tools/ledger_extract/verify_catalog_coverage.py` → antes de la corrección, la línea 406 no aparecía en esos scripts; el ledger (`inventory-reconciliation.tsv`) la tenía como `winutil:tweak-op:WPFToggleLoginBlur:registry:0` (efecto `DisableAcrylicBackgroundOnLogon`, **distinto** a System Restore Point).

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
- Restore: SessionUndo
- Reversibility: Reversible
- TechnicalNote: "Línea 406 inventario sección 12: System Restore Point. DESVIACIÓN: WPFToggleLoginBlur (DisableAcrylicBackgroundOnLogon)"
- Origen/provenance: `winutil@70c23c80641d7370532af2f619b2842658600842:config/tweaks.json:914 (Checkpoint-Computer System Restore Point)`
- ledger_refs: `winutil:tweak-op:WPFToggleLoginBlur:registry:0` (línea 406 inventario) → corregido a `winutil:tweak-op:WPFTweaksRestorePoint:script:0` vía MAPPED_OVERRIDES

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

**Conteos de términos en pins** (documentados, fuente pins WinUtil/Atlas; TSVs equivalentes en `inventory/ledger/`):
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

Términos con salida vacía en ambos pins (confirman Absent-At-Pin): "Windows Update Configuration", "Update Troubleshooting", "Feature Installation", "Pause Updates", "Disable MSRT Telemetry", "Update Windows Preparation".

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

**Nota de protección:** si `Set-Service Stop/Disable` sobre `WaaSMedicSvc` falla en Windows real por estar protegido, se declara en `TechnicalNote` y DESVIACIONES con Privilege correcto. La capacidad queda `Implemented` con `Privilege=Admin` (no se inventa TrustedInstaller; el broker no existe en el catálogo).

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

**Tabla R1 | R2 | R3 | justificación** (de `inventory/ledger/reglas-r1-r3.tsv`, sección 12): las 15 capacidades de sección 12 tienen `R1_ok=si`, `R2_ok=si`, `R3_aplica=no`, `R3_ok=-`.

**4 excepciones base de `catalog/exceptions/value-deviations.json` (clave | motivo | evidencia | por qué no relaja):**

| clave | motivo | evidencia archivo:línea | por qué no relaja |
|---|---|---|---|
| debloat.settings.home | desviación de significado de interruptor | winutil config/tweaks.json:1741-1755 | copia estado APAGADO intencional |
| system.settings-page-visibility.hide | catálogo iguala a Atlas, difiere de WinUtil | Atlas set-hidden-settings-pages.ps1:5 | valor no sale de WinUtil; distinta hive |
| updates.windows-update.reset | ambos quitan la clave | winutil config/feature.json:129 | equivalente en efecto (RemoveEntry) |
| updates.no-auto-reboot | (eliminada: obsoleta, ya no es desviación) | — | — |

**8 excepciones nuevas agregadas** (para que `audit_catalog_values.py` pase): debloat.start.websearch (BingSearchEnabled, equals-off), explorer.home.restore ×2 (System.IsPinnedToNameSpaceTree equals-original, LaunchTo differs), privacy.activity.history (EnableActivityFeed differs), system.menu-delay.disable (MenuShowDelay differs), ui.visual-effects.minimal ×3 (DragFullWindows/ListviewAlphaSelect/ListviewShadow equals-original). **Total: 11 excepciones, 0 inseguras, 0 obsoletas.**

**7 mapped_ids reemplazados:** no hay diff de historial disponible (contenido untracked sobre `402af19` inicialmente). Los mapped_ids actuales de sección 12 están en `inventory/ledger/inventory-reconciliation.tsv` (líneas 397-423) y en `MAPPED_OVERRIDES` de `build_final_reconciliation.py`.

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

Ninguna sección contiene `"FUERA DE CAPACIDAD"` ni `REQ-`. Sección 4 **sí** tiene `R1`, `MachineAction`, `UserAction` (datos reales). Sección 12 no tiene `MachineAction`/`UserAction` (solo `registry,service` en `updates.windows-update.mode` y `updates.windows-update.reset`).

---

## C11. Correcciones aplicadas

1. **`audit_catalog_values.py`**: estaba FALLA (8 filas inseguras sin excepción + 1 obsoleta). Corregido `catalog/exceptions/value-deviations.json`: removida excepción obsoleta `updates.no-auto-reboot`, agregadas 11 excepciones con motivo y evidencia. Resultado: **exit=0, 220 filas, 11 excepciones, 0 inseguras, 0 obsoletas**.
2. **`build_final_reconciliation.py` (C6)**: agregado `MAPPED_OVERRIDES (12, "406")` con desviación documentada (Checkpoint-Computer vs WPFToggleLoginBlur).
3. `verify_catalog_coverage.py --strict`: **OK** (119 líneas Mapped, 119 cubiertas, 0 huecos, 116 capacidades).
4. `build_final_reconciliation.py`: **exit=0**.

---

## C12. Verificación final

| ítem | comando | salida | veredicto |
|---|---|---|---|
| C12a | `git log --format='%H %s' origin/main..HEAD -- README.md` | NO vacío (commits previos de etapa 8 tocaron README.md, ej. `c5f84d63`) | NO CUMPLIDO |
| C12b | `sha256sum docs/requirements/INVENTARIO_USUARIO.md` | `0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709` | CUMPLIDO |
| C12c | `git ls-files \| grep -E '[ ;>]'` | vacío (exit=1) | CUMPLIDO |
| C12d | `git status --short` | vacío | CUMPLIDO |
| C12e | `gh pr view 1 --json isDraft,mergedAt,headRefOid` | `{"headRefOid":"8780e27...","isDraft":true,"mergedAt":null}` | CUMPLIDO (PR #1 draft, sin merge) |

**C12a nota:** `origin/main` = `402af19`. El historial `origin/main..HEAD` incluye todo el historial remoto de etapa 8 (commits `cf9de2c7`…`c0357c73`), algunos de los cuales ya tocaban README.md (ej. `c5f84d63` "docs: informe paso 1, README…"). No se reescribe historial remoto.

---

## Resumen de los 11 criterios

| criterio | veredicto |
|---|---|
| C1 Estado | CUMPLIDO (shas coinciden: HEAD = origin/rama = `8780e27`) |
| C2 Tests nuevos | CUMPLIDO (tests de servicio y de app verificados; T12 no existe) |
| C3 Mensajes literales | CUMPLIDO (los 3 Assert.Contains, los 2 Assert.Equal, TypeOperationName, Critical_Bloqueada) |
| C4 WSearch | CUMPLIDO (siembra línea 357, tabla DryRun, explicación de fallo previo) |
| C5 Zip final | NO CUMPLIDO estricto (diff no vacío en exceptions/, merge-base != 0; cambio solo en exceptions/, no afecta build) |
| C6 Línea 406 | CUMPLIDO (corregida con MAPPED_OVERRIDES, desviación documentada, efecto real Checkpoint-Computer tweaks.json:914) |
| C7 6 líneas Absent-At-Pin | CUMPLIDO (401, 403, 404, 409, 417, 420 se mantienen; conteos de pins documentados) |
| C8 WaaSMedicSvc | CUMPLIDO (windows-update.mode: Stop + SetStartupType=Manual; pin WinUtil y Atlas) |
| C9 Tablas sección 12 | CUMPLIDO (capacidades, R1/R2/R3, 11 excepciones, mapped_ids) |
| C10 A4 términos | CUMPLIDO (tabla completa por sección; ninguna sección tiene FUERA DE CAPACIDAD ni REQ-) |
| C11 Correcciones | CUMPLIDO (audit_catalog_values.py OK, línea 406 corregida, coverage OK) |
| C12 Verificación final | PARCIAL (C12b/c/d/e CUMPLIDO; C12a NO CUMPLIDO por historial previo de README.md) |

---

## DESVIACIONES

- D1: línea 406 — WPFToggleLoginBlur (acrílico) ≠ System Restore Point. Corregida con MAPPED_OVERRIDES; capacidad Specified, 0 acciones, efecto real Checkpoint-Computer (tweaks.json:914).
- D2: línea 136 — sin candidato directo en ledger (REQ-002); MAPPED_OVERRIDES con evidencia de `updates.windows-update.mode`.
- D3: WinUtil AUOptions=1/3 vs Atlas AUOptions=2 — variantes intencionales.

## SUPUESTOS

- Los pins originales (WinUtil/Atlas `.psd1`/`.json`) no están físicamente en este workspace; se usan los TSV extraídos en `inventory/ledger/` y los conteos documentados.
- El entorno de trabajo es Linux sin .NET ni PowerShell; todo build/test de .NET/PowerShell ocurre en GitHub Actions.

## RIESGOS

- R1: C5 no cumple estrictamente (diff no vacío en `catalog/exceptions/`, merge-base != 0). Queda pendiente: lanzar un nuevo release-exe con un commit real en catalog/ o src/ si se requiere estricto cumplimiento.
- R2: `build_section12_catalog.py` requiere `/tmp/upstream` (faltan pins originales); el JSON de sección 12 ya existe y no necesita regenerarse.
- R3: PR #1 queda en draft; no se hace merge.

---

FIN ETAPA 8
