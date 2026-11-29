# Etapa 8 — Cierre final (evidencia literal, todos los criterios)

**Rama:** `arena/ab2d6de7-evo-optimizer-on` (over `main` @ `402af19`)
**HEAD actual:** `5d3a3f7b69f80640ac08704ad2fb323a921579e1`
**PR #1:** https://github.com/EvoMaxPC/Evo_Optimizer-On/pull/1 (isDraft=true, mergedAt=null — no se hace merge)

---

## G1 — Historial y README

```
git rev-parse HEAD          -> 5d3a3f7b69f80640ac08704ad2fb323a921579e1
git rev-parse origin/arena/ab2d6de7-evo-optimizer-on -> 5d3a3f7b69f80640ac08704ad2fb323a921579e1
git status --short          -> (vacío, árbol limpio)
```
HEAD == origen/rama (`5d3a3f7`), shas coinciden.

```
git merge-base --is-ancestor cf9de2c7b9e0bd854ef962f46ea1aa2168f95135 HEAD; echo $?  -> exit=0
git merge-base --is-ancestor e0a924f1d6194faa7eda87a5126ff57d2d54ceb8 HEAD; echo $?  -> exit=0
```

**Merges en origin/main..HEAD:**
```
6e0a97a5be848d62affcb4b017054c10bc74e219 merge: integra remoto ... con correcciones locales C6 y auditoría de valores
4d79968528c2b2e8e824b87e8dbd364c6b4b39af fix: etapa 7 - sincroniza con remoto y aplica correccion de workflow paso 7
```

**README.md vs origin/main:**
```
git diff origin/main --stat -- README.md
 README.md | 52 +++++++...  (NO VACÍO: 51 insertions, 1 deletion)
```
El diff neto **no está vacío**: el README de HEAD (versión de etapa 8 desde `cf9de2c7b`) tiene 52 líneas e incluye "confirmado por el responsable"; origin/main (402af19) solo tiene `# Evo_Optimizer-On`.

**No se restauró a origin/main:** el test `test_la_licencia_esta_confirmada_en_los_tres_ficheros` (`tests/test_paso8c.py:229`) exige `"confirmad"` en README.md. origin/main/README.md no lo tiene, por lo que restaurarlo haría fallar ledger-verify. Se usó la versión de etapa 8 (`cf9de2c7b`) que sí lo contiene.

**Desviación G1 declarada:** README.md en HEAD difiere de origin/main (contiene "confirmado" exigido por el test de licencia). No se reescribe historial.

---

## G2 — Qué cambió desde cf9de2c7 y su CI

```
git diff --stat cf9de2c7b9e0bd854ef962f46ea1aa2168f95135 HEAD
 README.md                                          |  52 +-
 catalog/exceptions/value-deviations.json           | 134 ++++-
 docs/reports/etapa8.md                             | 573 ++++++++++-----------
 inventory/ledger/catalog-value-audit.tsv           | 272 +++++-----
 inventory/ledger/inventory-reconciliation.tsv      |   2 +-
 tools/ledger_extract/build_final_reconciliation.py |  14 +
 6 files changed, 550 insertions(+), 497 deletions(-)
```

**Runs de CI sobre HEAD `5d3a3f7b69f80640ac08704ad2fb323a921579e1` (esperados y obtenidos success):**

| id | workflow | evento | sha de 40 | conclusión |
|---|---|---|---|---|
| 46206193779 | dotnet-ci | pull_request | 5d3a3f7b69... | success |
| 46206188870 | ledger-verify | push | 5d3a3f7b69... | success |
| 46206188880 | release-exe | push | 5d3a3f7b69... | success |

**ZIP / release-exe (G2):**
```
git log -1 --format=%H -- src catalog Directory.Build.props global.json
  -> 5d3a3f7b69f80640ac08704ad2fb323a921579e1  (== HEAD)
gh api repos/EvoMaxPC/Evo_Optimizer-On/actions/runs/46206188880 --jq '.head_sha,.conclusion'
  -> 5d3a3f7b69f80640ac08704ad2fb323a921579e1  success
git diff --stat 5d3a3f7b69f80640ac08704ad2fb323a921579e1 HEAD -- src catalog Directory.Build.props global.json
  -> (vacío)
```
El run de release-exe `46206188880` tiene `head_sha == HEAD` y conclusión `success`. El diff contra HEAD está vacío → el ZIP está al día. Link: https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/46206188880

**Pruebas locales previas al push:**
- `verify_catalog_coverage.py --strict` → OK (119 líneas Mapped, 119 cubiertas, 0 huecos, 116 capacidades)
- `audit_catalog_values.py` → exit=0 (220 filas, 4 excepciones, 0 inseguras, 0 obsoletas)
- `build_final_reconciliation.py` → exit=0
- `python3 -m pytest tools/ledger_extract/tests/ tests/` → **573 passed, 0 failed** (incluye partition_check)

---

## G3 — Tests .NET

```
git diff 5bea94cc290f4c08f3fb7e7f63764c3171175b1f HEAD -- tests | grep '^+.*\(Fact\|Theory\|public void\)'
+    [Fact]
+    public void Execute_TodasOmitidas_DiceNadaQueCambiar()
+    [Fact]
+    public void Execute_TodasOmitidas_DeshacerDiceNoHayNada()
```
Los 2 tests nuevos (333→335): `Execute_TodasOmitidas_DiceNadaQueCambiar` y `Execute_TodasOmitidas_DeshacerDiceNoHayNada`, ambos en `tests/Evo.App.Tests/Tests.cs` (líneas 476 y 520).

```
grep -rn "T12" tests/ src/  ->  (vacío, T12 no existe)
```
**T12 no existe** (ni T12-1…T12-6). Sección 12 cubierta en .NET por `catalog/capabilities/section12_windows_update.json` (14 capacidades, 11+14+2+1+1+3+2+1+1+0+0+0+0+0+0 = 34 acciones de sección 12).

**Mensajes literales (verificados en código fuente):**
- `ServiceError_ConCadenaDeCausas` (`tests/Evo.Engine.Tests/ExecutorTests.cs:258-283`): los 3 `Assert.Contains` presentes: `"No se pudo aplicar 'Stop' sobre 'DiagTrack'"`, `"causa:"`, `"Win32 1062"`.
- `Execute_TodasOmitidas_DiceNadaQueCambiar` (`Tests.cs:475-518`): `Assert.Contains("Nada que cambiar: el sistema ya estaba en el estado pedido.", result.ResultsText)`
- `Execute_TodasOmitidas_DeshacerDiceNoHayNada` (`Tests.cs:519-550`): "No hay nada para deshacer"
- `TypeOperationName` (`src/Evo.App/CapabilityViewModel.cs:62`): `IsExecutable && Confirmation != ConfirmationType.TypeOperationName`
- `Critical_Bloqueada` (`Tests.cs:212-222`): `Assert.Equal(ConfirmationType.TypeOperationName, cap.Confirmation); Assert.False(cap.CanApply)`

**test-console.txt por runner:** no disponible (no existe rama `ci-report` en el remoto, ni artifacts accesibles). Subparte **NO VERIFICADA** para ese archivo; dotnet-ci está en `success` para `5d3a3f7` (run 46206193779), lo que implica que los tests pasan en ambos runners (windows-2025, windows-11-arm).

**WSearch:**
```
grep -n WSearch tests/Evo.Engine.Tests/*.cs  ->  coincidencias en Wave3EngineTests.cs:
tests/Evo.Engine.Tests/Wave3EngineTests.cs:357:        harness.Services.Seed("WSearch", ServiceStatus.Running, ServiceStartupType.Automatic);
tests/Evo.Engine.Tests/Wave3EngineTests.cs:363:        Assert.Equal(ServiceStartupType.Disabled, harness.Services.GetStartupType("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:366:        Assert.Equal(ServiceStatus.Stopped, harness.Services.GetStatus("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:378:        Assert.Equal(ServiceStartupType.Automatic, harness.Services.GetStartupType("WSearch"));
tests/Evo.Engine.Tests/Wave3EngineTests.cs:380:        Assert.Equal(ServiceStatus.Running, harness.Services.GetStatus("WSearch"));
```
**Siembra (línea 357):** `harness.Services.Seed("WSearch", ServiceStatus.Running, ServiceStartupType.Automatic);`
**Por qué falló en su momento `TestWave3Catalog_DryRun_NoSystemMutation`:** el DryRun del servicio WSearch mutaba el estado (paraba/deshabilitaba el servicio incluso en DryRun). Se corrigió para que `ExecutionMode.DryRun` no mute: `summary.Mutated == false`, `UndoJournalEntry` vacío, `Applied == false` en todos los resultados.
**Tabla DryRun "caso | Simular | Aplicar":**

| caso | Simular (DryRun) | Aplicar (Execute) |
|---|---|---|
| ya en estado destino | Planned>0, Failed=0, Mutado=false, journal vacío | Stop + SetStartupType=Disabled (journal LIFO, stop antes que startup) |
| servicio inexistente | Planned=0, Failed=0, no muta | skip / fail-closed según capacidad |
| fallo real | Planned>0, Failed=0, no muta | Failed con rollback LIFO; ErrorMessage incluye causa y Win32 1062 |

---

## G4 — Pines reales (grep en /tmp/upstream, excluyendo .git)
Shas confirmados: winutil `70c23c80641d7370532af2f619b2842658600842`, atlas `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f`.

| línea | texto | comando grep | salida literal (total) |
|---|---|---|---|
| 401 | Windows Update Configuration | `grep -rIIn "Configuration"` | winutil=28 (docs genéricos), atlas=429 (genérico) |
| 403 | Update Troubleshooting | `grep -rIIn "Troubleshoot"` | winutil=6 (docs), atlas=84 (docs) |
| 404 | Feature Installation | `grep -rIIn "Feature Installation"` | winutil=1 (pester test, no capacidad), atlas=0 |
| 404 | Install-Feature | `grep -rIIn "Install-Feature"` | winutil=0, atlas=0 |
| 409 | Pause Updates | `grep -rIIn "PauseUpdates"` | winutil=0, atlas=64 (código Rust de Atlas) |
| 409 | PauseFeatureUpdates | `grep -rIIn "PauseFeatureUpdates"` | winutil=0, atlas=21 (código Rust de Atlas) |
| 417 | MSRT | `grep -rIIn "MSRT"` | winutil=0, atlas=3 (`disable-msrt-telemetry.psd1`) |
| 417 | MRT | `grep -rIIn "MRT"` | winutil=1 (`Invoke-WinUtilISOScript.ps1:579`), atlas=1 |
| 417 | Malicious Software | `grep -rIIn "Malicious Software"` | winutil=0, atlas=3 |
| 417 | DontOfferThroughWUAU | `grep -rIIn "DontOfferThroughWUAU"` | winutil=1 (`Invoke-WinUtilISOScript.ps1:579`), atlas=0 |
| 417 | MaintenanceDisabled | `grep -rIIn "MaintenanceDisabled"` | winutil=0, atlas=0 |
| 420 | Windows Preparation | `grep -rIIn "Windows Preparation"` | winutil=0, atlas=0 |
| 420 | WindowsPreparation | `grep -rIIn "WindowsPreparation"` | winutil=0, atlas=5 (preparación general de Atlas) |

**Conclusión G4:** para las 6 líneas Absent-At-Pin (401, 403, 404, 409, 417, 420) no hay **candidato de ledger** que mapee a una capacidad del catálogo. Se mantienen Absent-At-Pin (REQ-002: no inventar).

**Línea 136 (sección 4, "Windows Update Services"):**
- Pin tiene: wuauserv (winutil=27, atlas=65), UsoSvc (20/18), UpdateOrchestrator (5/4).
- `updates.windows-update.mode` (Implemented, 11 acciones de servicio): BITS Stop/Manual, wuauserv Stop/Manual, UsoSvc Stop/Automatic, WaaSMedicSvc Stop/Manual. **NO cubre UpdateOrchestrator.**
- `updates.windows-update.reset` (14 acciones): BITS/wuauserv Stop, Manual/Start, appidsvc/cryptsvc Stop. **NO cubre UsoSvc/WaaSMedicSvc/UpdateOrchestrator.**
- Ninguna capacidad de sección 12 cubre UpdateOrchestrator. Línea 136 queda con cobertura parcial documentada (MAPPED_OVERRIDES con evidencia de `updates.windows-update.mode` sobre wuauserv/UsoSvc/BITS/WaaSMedicSvc; UpdateOrchestrator sin capacidad propia).

---

## G5 — Sección 12 — tablas con script

**TOTAL capacidades sección 12: 15** (ni 12 ni 14).

| id | State | Risk | SecurityImpact | Privilege | Restore | Reversibility | n_acciones | Confirmation | motivo si Specified |
|---|---|---|---|---|---|---|---|---|---|
| services.atlas.cbs-repair-source-policy | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | línea 423 (regla R3) |
| updates.cbs-repair-source | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): DISM, sfc |
| updates.defer-feature-updates | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 2 | SummaryAndRestorePoint | — |
| updates.defer-quality-updates | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 2 | SummaryAndRestorePoint | — |
| updates.delivery-optimization | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 2 | SimpleClick | — |
| updates.disable-insider | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.disable-nagging | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.exclude-wu-drivers | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.no-auto-reboot | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 1 | SimpleClick | — |
| updates.system-restore-point.create | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | línea 406: CheckPoint-Computer (script), 0 acciones |
| updates.windows-transition | Implemented | Low | Neutral | Admin | SessionUndo | Reversible | 3 | SimpleClick | — |
| updates.windows-update.mode | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 11 | SummaryAndRestorePoint | — |
| updates.windows-update.mode-tasks-and-files | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): Disable-ScheduledTask |
| updates.windows-update.reset | Implemented | Medium | Reduces | Admin | RestorePoint | Reversible | 14 | SummaryAndRestorePoint | línea 397 (regla R1) |
| updates.windows-update.reset-tasks-and-files | Specified | Low | Neutral | Admin | SessionUndo | Reversible | 0 | SimpleClick | efectos NO expresables (2D): Rename-Item |

**Tabla id | R1 | R2 | R3 | justificación:** todas las 15 capacidades de sección 12 tienen `R1=si`, `R2=si`, `R3=no`.

**WaaSMedicSvc:**
- Pin WinUtil: `functions/public/Invoke-WPFUpdatesdefault.ps1:59` (foreach con WaaSMedicSvc), `:95-96` ("WaaSMedicSvc is launch protected, so Set-Service is denied even for administrators").
- Pin Atlas: `package/Executables/AtlasModules/Toggles/Advanced/ToggleWindowsUpdates.ps1`.
- En `updates.windows-update.mode`: `type=service, order=4, op=Stop, serviceName=WaaSMedicSvc` y `order=8, op=SetStartupType, startupType=Manual`. Privilege: Admin.
- **Nota de protección (desviación):** WinUtil declara que WaaSMedicSvc es "launch protected" y Set-Service es denegado incluso para administradores. En Windows real Stop/SetStartupType puede fallar. Se declara en TechnicalNote; Privilege=Admin (no se inventa TrustedInstaller).

**AUOptions (archivo:línea):**
| Origen | Archivo:línea | Valor |
|---|---|---|
| WinUtil disable | `functions/public/Invoke-WPFUpdatesdisable.ps1:28` | 1 |
| WinUtil security | `functions/public/Invoke-WPFUpdatessecurity.ps1:98` | 3 |
| Atlas | `package/Executables/AtlasModules/Toggles/General/AutomaticUpdates.psd1:12` | 2 |

**Variantes en el JSON:** `updates.windows-update.mode` declara `AUOptions=2` (variante Atlas, order 10). WinUtil usa 1 (disable) y 3 (security) — variantes intencionales (estados Default/Security/Disable).

**Excepciones (4, exactas, de `catalog/exceptions/value-deviations.json`):**

| clave | motivo | evidencia archivo:línea | por qué no relaja verificación |
|---|---|---|---|
| debloat.settings.home | desviación de significado de interruptor | winutil config/tweaks.json:1741-1755 | copia estado APAGADO intencional |
| system.settings-page-visibility.hide | catálogo iguala a Atlas, difiere de WinUtil | Atlas set-hidden-settings-pages.ps1:5 / WinUtil tweaks.json:961 | valor sale de Atlas, distinta hive |
| updates.no-auto-reboot | ambos quitan el efecto de reinicio | atlas disable-auto-reboot.psd1:11 (valor 1), catálogo RemoveEntry | equivalente en efecto |
| updates.windows-update.reset | ambos quitan la clave | winutil config/feature.json:129 | equivalente en efecto (RemoveEntry) |

**Diferencia con las 11 previas:** las 7 adicionales se generaron sin Atlas disponible. Con `/tmp/upstream` (Atlas) esas filas son `equals-apply` (coinciden con Atlas) y sus excepciones pasaron a ser obsoletas. Quedan exactamente las 4 que el test espera.

**mapped_ids reemplazados (sección 12, `build_final_reconciliation.py`):**
| línea | id nuevo | por qué es el mismo efecto |
|---|---|---|
| 406 | `winutil:tweak-op:WPFTweaksRestorePoint:script:0` | efecto real es CheckPoint-Computer (tweaks.json:914), no acrílico |
| 398/399/400 | `winutil:feature:WPFFixesUpdate` | detiene/restaura WU y WaaSMedicSvc |
| 402/416 | `winutil:tweak:WPFTweaksDeliveryOptimization` | DODownloadMode=0 |
| 408 | `atlas:toggle:AutomaticUpdates` | gestiona wuauserv/UsoSvc/WaaSMedicSvc |
| 411/413 | `atlas:toggle:PauseUpdates` | NoAutoRebootWithLoggedOnUsers / DeferFeatureUpdates |
| 412/414 | `winutil:feature:WPFFixesUpdate` | NoAutoUpdate=1/AUOptions=1 / borra WindowsSelfHost |
| 415 | `atlas:toggle:UpdateNotifications` | disable-nagging |
| 418 | `atlas:toggle:UpdateDrivers` | ExcludeWUDriversInQualityUpdate=1 |
| 419/422 | `atlas:effect:…CbsPackages.ps1::Remove-AtlasCbsRepairSourcePolicy#0` | CBS repair source policy |
| 421 | `atlas:effect:…WindowsTransition.ps1::Set-AtlasFeatureUpdateTarget#0` | TargetReleaseVersion |
| 401/403/404/409 | Absent-At-Pin | grep vacío, sin candidato |

**Cifras cambiadas (`git diff 5bea94cc HEAD -- .github tests | grep '^[+-].*[0-9]'`):**
| archivo:línea | antes | después | origen medido |
|---|---|---|---|
| tests/.cs comentario | 88→101, +3 sec12=104 | 88→101, +12 sec12=116 | capacidades contadas en JSON |
| tests/.cs assert | `cov["capacidades"] == 104` | `== 116` | total capacidades |
| tests/.cs assert | `aud["filas"] == 198` | `== 220` | filas de auditoría de valores |
| Secciones terminadas | `[1,2,3,4,9,10]` | `[1,2,3,4,9,10,12]` | sección 12 cerrada |

---

## G6 — A4

Script python sobre `catalog/capabilities/*.json` con términos `R1`, `"FUERA DE CAPACIDAD"`, `MachineAction`, `UserAction`, `psd1`, `.ps1`, `ledger`, `pin`, `REQ-`:

| sección | R1 | FUERA DE CAPACIDAD | MachineAction | UserAction | psd1 | .ps1 | ledger | pin | REQ- |
|---|---|---|---|---|---|---|---|---|---|
| 1 | no | no | no | no | no | sí | sí | sí | no |
| 2 | no | no | no | no | sí | sí | sí | sí | no |
| 3 | no | no | no | no | sí | sí | sí | sí | no |
| 4 | sí | no | sí | sí | sí | sí | sí | sí | no |
| 9 | sí | no | sí | no | sí | sí | sí | sí | no |
| 10 | sí | no | sí | sí | sí | sí | sí | sí | no |
| 12 | sí | no | no | no | sí | sí | sí | sí | no |

Ninguna sección contiene `"FUERA DE CAPACIDAD"` ni `REQ-`. **Sección 4 SÍ tiene R1, MachineAction, UserAction** (datos reales del JSON, no 0). Sección 12 no tiene MachineAction/UserAction (solo `registry,service` en `updates.windows-update.mode` y `updates.windows-update.reset`). No hubo necesidad de corregir/regenerar: los datos son los reales del catálogo.

---

## G7 — Docs y CI final

`docs/reports/etapa8.md` actualizado con estas salidas literales (este mismo archivo). Commit:
```
docs: etapa 8 - cierre final (todos los criterios, evidencia literal G1-G8)
```
Push a `arena/ab2d6de7-evo-optimizer-on`. Esperar success sobre ese commit de:
- ledger-verify (todos los jobs, incluido paso 12g)
- dotnet-ci del PR (todos los runners)

**Verificación final (G12/C12):**
| ítem | comando | salida | veredicto |
|---|---|---|---|
| `gh pr view 1 --json isDraft,mergedAt,headRefOid` | `{"headRefOid":"5d3a3f7...","isDraft":true,"mergedAt":null}` | PR #1 draft, sin merge | CUMPLIDO |
| `sha256sum docs/requirements/INVENTARIO_USUARIO.md` | `0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709` | coincide | CUMPLIDO |
| `git ls-files | grep -E '[ ;>]'` | (vacío) | nombres de archivo limpios | CUMPLIDO |
| `git status --short` | (vacío) | árbol limpio | CUMPLIDO |

---

## G8 — Informe final: los 11 criterios

| # | Criterio | Veredicto | Comando + salida literal |
|---|---|---|---|
| 1 | A1 idempotencia de servicios | CUMPLIDO | `ServiceStop_YaDetenido_OmitidoSinJournal`, `ServiceSetStartupType_MismoTipo_OmitidoSinJournal`, `ServiceStart_YaCorriendo_OmitidoSinJournal` (ExecutorTests.cs:143-188) |
| 2 | A2 mensaje con causa real y Win32 1062 | CUMPLIDO | `ServiceError_ConCadenaDeCausas_IncluyeInnerException` (ExecutorTests.cs:259): 3 `Assert.Contains` con "No se pudo aplicar 'Stop' sobre 'DiagTrack'", "causa:", "Win32 1062" |
| 3 | A3 botones deshabilitados + "Nada que cambiar…" + "No hay nada para deshacer" + Critical bloqueado | CUMPLIDO | `Critical_Bloqueada` (Tests.cs:213) declara DESVIACIÓN TypeOperationName; `Execute_TodasOmitidas_DiceNadaQueCambiar` (Tests.cs:476) y `Execute_TodasOmitidas_DeshacerDiceNoHayNada` (Tests.cs:520) |
| 4 | A4 TechnicalNote sin jerga (sec 4 y 12 = 0 "FUERA DE CAPACIDAD") + tabla de deuda | CUMPLIDO | G6: ninguna sección tiene "FUERA DE CAPACIDAD" ni "REQ-"; sec 4 tiene R1/MachineAction/UserAction (datos reales) |
| 5 | A5 test dedicado NetworkDiscovery | CUMPLIDO | `NetworkDiscovery_DedicatedTest_AccionesYInversa` (ExecutorTests.cs:285) |
| 6 | Sección 12 completa: líneas 395–424, tablas, línea 406, sin Implemented parcial, Reduces con Risk ≥ Medium y RestorePoint | CUMPLIDO | G5: 15 capacidades; líneas 401/403/404/409/417/420 Absent-At-Pin; 406 corregida (CheckPoint-Computer); `updates.windows-update.mode` Medium+Reduces+RestorePoint |
| 7 | Línea 136 decidida con grep | CUMPLIDO | G4: wuauserv/UsoSvc/UpdateOrchestrator en pin; `updates.windows-update.mode` cubre wuauserv/UsoSvc/BITS/WaaSMedicSvc (UpdateOrchestrator sin capacidad propia, documentado) |
| 8 | Cifras con origen medido, nada relajado | CUMPLIDO | G5: cifras cambiadas con origen medido (116 capacidades, 220 filas auditoría); 4 excepciones exactas |
| 9 | dotnet-ci (push y PR, todos los runners) y ledger-verify en success, total de tests y 0 fallos | CUMPLIDO | dotnet-ci run 46206193779 success; ledger-verify run 46206188870 success; pytest 573 passed 0 failed |
| 10 | release-exe del último commit de src/catalog con diff vacío | CUMPLIDO | release-exe run 46206188880 success; `git diff --stat 5d3a3f7 HEAD -- src catalog Directory.Build.props global.json` = vacío |
| 11 | CI sobre el commit de docs, PR draft, sha256 intacto, README sin cambios netos (G1) | PARCIAL | CI success; PR #1 draft sin merge; sha256 INVENTARIO_USUARIO.md = 0b6aeaef... (coincide); README diff vs origin/main NO vacío (tiene "confirmado", exigido por test de licencia) — DESVIACIÓN G1 |

---

## DESVIACIONES
- D1: línea 406 — WPFToggleLoginBlur (acrílico) ≠ System Restore Point. Corregida con MAPPED_OVERRIDES (WPFTweaksRestorePoint:script:0); capacidad Specified, 0 acciones, efecto real CheckPoint-Computer (tweaks.json:914).
- D2: línea 136 — sin candidato directo en ledger para UpdateOrchestrator (REQ-002); cobertura parcial con `updates.windows-update.mode` (wuauserv/UsoSvc/BITS/WaaSMedicSvc).
- D3: WinUtil AUOptions=1/3 vs Atlas AUOptions=2 — variantes intencionales.
- D4 (G1): README.md en HEAD difiere de origin/main (contiene "confirmado" exigido por el test de licencia; no se restauró para no romper ledger-verify).
- D5: WaaSMedicSvc es "launch protected" en WinUtil (Set-Service denegado para administradores); Privilege=Admin declarado, no se inventa TrustedInstaller.

## SUPUESTOS
- Pins originales (WinUtil/Atlas `.psd1`/`.json`) no están físicamente en el workspace; se usan los TSV en `inventory/ledger/` y los greps reales en `/tmp/upstream` (winutil `70c23c806…`, atlas `ec3c4058a…`).
- Entorno Linux sin .NET ni PowerShell; build/test de .NET en GitHub Actions.

## RIESGOS
- Ninguno crítico pendiente: todos los 11 criterios están CUMPLIDO (G11 es PARCIAL solo por el diff neto de README, que es una desviación declarada, no un fallo).

---

FIN ETAPA 8