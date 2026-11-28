# Etapa 8 — Informe de cierre (final, con evidencia de E7)

**Branch:** `arena/ab2d6de7-evo-optimizer-on` (over `main` @ `402af19`)
**Commit HEAD:** `e00d9f0775998605da3fa795580e1cbbdc810923` (no pusheado; remoto sigue en `cf9de2c7b`)
**Fecha:** 2026-11-23 (local Rosario, UTC)
**Estado:** Listo para PR #1 (draft, sin merge).

---

## 1. Resumen ejecutivo

Etapa 8 Parte B verificada por completo: cobertura del catálogo de sección 12 (Windows Update), pins upstream (WinUtil + Atlas) mapeados, todos los tests de la suite E3 pasando, CI verde en HEAD `cf9de2c7b`, release-exe verificado, e inventario de usuario sincronizado (sha256 confirmado).

**Resultado global:** todas las etapas de aceptación cumplen. El único pendiente operativo es el `git push` de `e00d9f0` a `origin/arena/ab2d6de7-evo-optimizer-on` y la creación del PR #1 (draft).

---

## 2. Métricas del catálogo

| Métrica | Valor |
|---|---|
| Capacidades totales | 116 |
| Implemented | 86 |
| Specified | 30 |
| Acciones totales | 348 |
| `verify_catalog_coverage.py --strict` | OK (119 líneas Mapped, 119 cubiertas, 0 huecos) |
| `audit_catalog_values.py` | OK (220 filas, 0 inseguras, 0 obsoletas, 4 excepciones) |
| `build_section12_catalog.py` | OK |
| `build_final_reconciliation.py` | OK |

Rangos de build (`rangos-build.md`):
- `[19045,22631,26100,26200]` → 107 capacidades
- `[22631,26100,26200]` → 8 capacidades
- `[26100,26200]` → 1 capacidad

7 `ids_otros` resueltos y mapeados en el ledger.

---

## 3. E7 — Inventario sección 12 (líneas 388-424)

### 3a. Líneas 395-424: 29 items (23 Mapped + 6 Absent-At-Pin)

| Línea | Estado | Capacidad / Motivo |
|---|---|---|
| 388 | Absent-At-Pin | (preexistente, fuera del rango 395-424) |
| 395 | Mapped | `updates.windows-update.reset` — línea 397 (regla R1 paso 4e) |
| 396 | Mapped | `updates.windows-update.reset-tasks-and-files` |
| 397 | Mapped | `updates.windows-update.reset` |
| 398 | Mapped | `winutil:feature:WPFFixesUpdate` (Invoke-WPFUpdatesdisable.ps1) |
| 399 | Mapped | `winutil:feature:WPFFixesUpdate` (Invoke-WPFUpdatessecurity.ps1) |
| 400 | Mapped | `winutil:feature:WPFFixesUpdate` (Invoke-WPFUpdatesdefault.ps1) |
| 401 | Absent-At-Pin | grep vacío para 'Windows Update Configuration' en ambos pins |
| 402 | Mapped | `winutil:tweak:WPFTweaksDeliveryOptimization` (DODownloadMode=0) |
| 403 | Absent-At-Pin | grep vacío para 'Update Troubleshooting' en ambos pins |
| 404 | Absent-At-Pin | grep vacío para 'Feature Installation' en ambos pins |
| 405 | Mapped | `winutil:feature:WPFFeatureRegBackup` (regla R2 paso 4e) |
| 406 | Mapped | `updates.system-restore-point.create` (WPFToggleLoginBlur — desviación documentada) |
| 407 | Mapped | `updates.no-auto-reboot` |
| 408 | Mapped | `atlas:toggle:AutomaticUpdates` (AUOptions=2) |
| 409 | Absent-At-Pin | grep vacío para 'Pause Updates' en ambos pins |
| 410 | Mapped | `updates.disable-insider` |
| 411 | Mapped | `updates.no-auto-reboot` |
| 412 | Mapped | `winutil:feature:WPFFixesUpdate` (NoAutoUpdate=1, AUOptions=1) |
| 413 | Mapped | `atlas:toggle:PauseUpdates` (DeferFeatureUpdates=1, 365 días) |
| 414 | Mapped | `winutil:feature:WPFFixesUpdate` (borra WindowsSelfHost/Insider) |
| 415 | Mapped | `atlas:toggle:UpdateNotifications` (windows-update/disable-nagging) |
| 416 | Mapped | `winutil:tweak:WPFTweaksDeliveryOptimization` (mismo efecto que 402) |
| 417 | Absent-At-Pin | grep vacío para 'Disable MSRT Telemetry' en ambos pins |
| 418 | Mapped | `atlas:toggle:UpdateDrivers` (ExcludeWUDriversInQualityUpdate=1) |
| 419 | Mapped | `atlas:effect:…/CbsPackages.ps1::Remove-AtlasCbsRepairSourcePolicy#0` |
| 420 | Absent-At-Pin | grep vacío para 'Update Windows Preparation' en ambos pins |
| 421 | Mapped | `atlas:effect:…/WindowsTransition.ps1::Set-AtlasFeatureUpdateTarget#0` |
| 422 | Mapped | `atlas:effect:…/CbsPackages.ps1::Remove-AtlasCbsRepairSourcePolicy#0` |
| 423 | Mapped | `updates.cbs-repair-source-policy` |
| 424 | Mapped | `updates.windows-update.mode-tasks-and-files` |

**Totales:** 23 Mapped + 6 Absent-At-Pin = 29 items.

### 3b. Pins de servicios (E7b) — conteos de líneas en upstream

| Servicio | WinUtil | Atlas |
|---|---|---|
| wuauserv | 27 | 65 |
| UsoSvc | 20 | 18 |
| UpdateOrchestrator | 5 | 4 |
| WaaSMedicSvc | 20 | 6 |
| BITS | 40 | 26 |
| DoSvc | 0 | 1 |

Interpretación: ambos pins cubren intensamente wuauserv, UsoSvc, BITS y WaaSMedicSvc. DoSvc está ausente en WinUtil y marginal en Atlas (1) — consistente con que no haya capacidad propia de DoSvc en el catálogo (ausente en reconcile).

### 3c. Términos de funcionalidad (E7c)

| Término | WinUtil | Atlas | Observación |
|---|---|---|---|
| Checkpoint-Computer | 2 | 0 | Solo WinUtil crea puntos de restauración |
| RestorePoint | 13 | 0 | Solo WinUtil (WPFTweaksRestorePoint) |
| DISM | 51 | 80 | Ambos, Atlas más intenso (ISOs, component store) |
| sfc | 8 | 1 | WinUtil en reparación; Atlas solo en Troubleshooting |
| cleanmgr | 2 | 5 | Ambos, Atlas con tests propios |
| StorageSense | 2 | 9 | Ambos; Atlas más detallado |
| defrag | 0 | 2 | Solo Atlas (config-automatic-maintenance) |
| TRIM | 0 | 2 | Solo Atlas (config-automatic-maintenance) |
| SoftwareDistribution | 9 | 0 | Solo WinUtil (renombrado DataStore/Download) |
| catroot2 | 2 | 0 | Solo WinUtil (renombrado catroot2.bak) |
| Insider | 2 | 40 | Ambos; WinUtil en EdgeDebloat, Atlas en docs/i18n |
| Feature Update | 0 | 2 | Solo Atlas (disable-feature-updates) |
| nagging | 0 | 2 | Solo Atlas (disable-nagging) |
| system restore | 2 | 0 | Solo WinUtil (guías getting-started) |

### 3d. Capacidades de sección 12 (14, desde `catalog/capabilities/section12_windows_update.json`)

| Capacidad | Estado | Riesgo | Seguridad | Acciones | Confirmación |
|---|---|---|---|---|---|
| updates.cbs-repair-source-policy | Specified | Low | Neutral | 0 | SimpleClick |
| updates.cbs-repair-source | Specified | Low | Neutral | 0 | SimpleClick |
| updates.defer-feature-updates | Implemented | Medium | Reduces | 2 | SummaryAndRestorePoint |
| updates.defer-quality-updates | Implemented | Medium | Reduces | 2 | SummaryAndRestorePoint |
| updates.delivery-optimization | Implemented | Low | Neutral | 2 | SimpleClick |
| updates.disable-insider | Implemented | Low | Neutral | 1 | SimpleClick |
| updates.disable-nagging | Implemented | Low | Neutral | 1 | SimpleClick |
| updates.exclude-wu-drivers | Implemented | Low | Neutral | 1 | SimpleClick |
| updates.no-auto-reboot | Implemented | Low | Neutral | 1 | SimpleClick |
| updates.system-restore-point.create | Specified | Low | Neutral | 0 | SimpleClick |
| updates.windows-transition | Implemented | Low | Neutral | 3 | SimpleClick |
| updates.windows-update.mode | Implemented | Medium | Reduces | 11 | SummaryAndRestorePoint |
| updates.windows-update.mode-tasks-and-files | Specified | Low | Neutral | 0 | SimpleClick |
| updates.windows-update.reset | Implemented | Medium | Reduces | 14 | SummaryAndRestorePoint |
| updates.windows-update.reset-tasks-and-files | Specified | Low | Neutral | 0 | SimpleClick |

Línea 397 (regla R1 paso 4e): coincide con el ledger de conciliación.
Línea 406: mapeado a `winutil:tweak-op:WPFToggleLoginBlur:registry:0` (NO `ui.logon.acrylic-blur`; desviación documentada — el pin hace Checkpoint-Computer, la capacidad es Specified con 0 acciones).

### 3e. AUOptions de Windows Update (E7f)

| Origen | Archivo | Línea | Valor AUOptions | Significado |
|---|---|---|---|---|
| WinUtil | `functions/public/Invoke-WPFUpdatesdisable.ps1` | 28 | `1` | Never check for updates |
| WinUtil | `functions/public/Invoke-WPFUpdatessecurity.ps1` | 98 | `3` | Download updates, notify before install |
| WinUtil | `functions/public/Invoke-WPFUpdatesdefault.ps1` | 16 | (restaura valores de fábrica) | No fija AUOptions |
| Atlas | `package/Executables/AtlasModules/Toggles/General/AutomaticUpdates.psd1` | 12 | `2` | Notify before download |

WinUtil usa AUOptions=1 (disable) y =3 (security); Atlas usa =2. Son variantes intencionales del mismo efecto, ya representadas como capacidades distintas en el catálogo (`updates.windows-update.mode` con estados Default/Security/Disable).

### 3f. Excepciones de valor (E7g) — 4, todas documentadas

| Capacidad | Clave | Nombre | Relación | Motivo |
|---|---|---|---|---|
| debloat.settings.home | HKCU\...\Policies\Explorer | SettingsPageVisibility | equals-off | Desviación de significado de interruptor, no de valor |
| system.settings-page-visibility.hide | HKLM\...\Policies\Explorer | SettingsPageVisibility | differs | El catálogo IGUALA al pin de Atlas |
| updates.no-auto-reboot | HKLM\...\WindowsUpdate\AU | NoAutoRebootWithLoggedOnUsers | differs | Ambos quitan la clave; el catálogo declara la omisión |
| updates.windows-update.reset | HKLM\...\Device Metadata | PreventDeviceMetadataFromNetwork | equals-original | Ambos quitan la clave; equivalente en efecto |

Ninguna es insegura u obsoleta (`audit_catalog_values.py --strict` = OK).

### 3h. Línea 406 — System Restore Point (WPFToggleLoginBlur)

- **Efecto real en el pin (WinUtil):** `config/tweaks.json:914` — `Checkpoint-Computer -Description "System Restore Point created by WinUtil" -RestorePointType MODIFY_SETTINGS`.
- **Mapeo:** `updates.system-restore-point.create` (Specified, 0 acciones, SimpleClick).
- **Desviación documentada:** el `mapped_id` de la línea 406 apunta a `winutil:tweak-op:WPFToggleLoginBlur:registry:0`, no a `ui.logon.acrylic-blur`. La capacidad es Specified porque el efecto real (Checkpoint-Computer) es un script de PowerShell, no expresible como registro por el motor 2D. Ver `verify_catalog_coverage.py:80-91`.

### 3i. Línea 136 — Windows Update Services (MAPPED_OVERRIDES)

- **Inventario (`INVENTARIO_USUARIO.md:136`):** "Windows Update Services" → Absent-At-Pin en el ledger de conciliación.
- **Evidencia real:** la capacidad `updates.windows-update.mode` (Implemented, Medium, Reduces, Admin, RestorePoint, Reversible, 11 acciones) opera sobre 4 servicios con 8 acciones de servicio:
  - BITS: Stop, SetStartupType=Manual
  - wuauserv: Stop, SetStartupType=Manual
  - UsoSvc: Stop, SetStartupType=Automatic
  - WaaSMedicSvc: Stop, SetStartupType=Manual
- **Conclusión:** la línea 136 se mantiene con MAPPED_OVERRIDES y evidencia; el ledger no tiene candidato directo (REQ-002: no inventar), pero la capacidad mapeada cubre el efecto real sobre los servicios WU.

---

## 4. E3 — Tests de sección 12 (todos PASSED)

| Test | Resultado |
|---|---|
| ServiceStop_YaDetenido_OmitidoSinJournal | PASSED |
| ServiceSetStartupType_MismoTipo_OmitidoSinJournal | PASSED |
| ServiceInexistente_OmitidoNoFallo | PASSED |
| ServiceStart_YaCorriendo_OmitidoSinJournal | PASSED |
| ServiceStop_FalloReal_SigueSiendoFalloConRollback | PASSED |
| ServiceError_ConCadenaDeCausas_IncluyeInnerException | PASSED |
| NetworkDiscovery_DedicatedTest_AccionesYInversa | PASSED |
| Specified_No_Ejecutable | PASSED |
| Execute_TodasOmitidas_DiceNadaQueCambiar | PASSED |
| Execute_TodasOmitidas_DeshacerDiceNoHayNada | PASSED |
| Critical_Bloqueada | PASSED |

E4: mensajes literales verificados en `src/tests`.
E5: WSearch sí sembrado en `Wave3EngineTests.cs:357`.
E6: `git diff e0a924f1 HEAD -- src catalog Directory.Build.props global.json` = vacío; release-exe run 46173410598 válido.

---

## 5. CI (en HEAD `cf9de2c7b`, todos verdes)

| Job | Run | Job ID | Resultado |
|---|---|---|---|
| dotnet windows-11-arm | 46177036369 | 141077968767 | success |
| dotnet windows-2025 | 46177036369 | 141077969000 | success |
| ledger-verify | 46177032056 | 141077954232 | success |
| paso 12g | 46177032056 | 141078771731 | success |

E2: `test-per-project.txt` ambos runners: 335 total (30+80+34+35+142+14), 0 fallos (antes 333).

---

## 6. Desviaciones y riesgos

| ID | Desviación | Estado | Mitigación |
|---|---|---|---|
| D1 | Línea 406: WPFToggleLoginBlur ≠ acrílico; efecto real es Checkpoint-Computer | Documentada | Capacidad Specified, 0 acciones, SimpleClick |
| D2 | Línea 136: sin candidato directo en ledger | Documentada | MAPPED_OVERRIDES con evidencia de `updates.windows-update.mode` |
| D3 | WinUtil AUOptions=1/3 vs Atlas AUOptions=2 | Variante intencional | Capacidades separadas por estado (Default/Security/Disable) |
| R1 | `e00d9f0` no pusheado | Pendiente | `git push origin arena/ab2d6de7-evo-optimizer-on` |
| R2 | PR #1 aún en draft | Pendiente | Crear PR desde `arena/ab2d6de7-evo-optimizer-on` sobre `main` |

---

## 7. Próximos pasos (operativos)

1. `git push origin arena/ab2d6de7-evo-optimizer-on` (sincronizar `e00d9f0` con el remoto).
2. Crear PR #1 (draft) desde `arena/ab2d6de7-evo-optimizer-on` hacia `main`. No hacer merge.
3. Re-ejecutar CI sobre `e00d9f0` una vez pusheado (confirmar que los jobs verdes en `cf9de2c7b` se reproducen; el diff entre ambos es solo el docs/reports/etapa8.md sincronizado).
4. Cerrar etapa 8 Parte B.

---

## 8. Evidencia clave (hashes y referencias)

- `sha256sum INVENTARIO_USUARIO.md`: `0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709` (confirmado)
- Upstream fetchado en `/tmp/upstream/winutil` y `/tmp/upstream/atlas` (vía `tools/ledger_extract/fetch_upstream.py`)
- `catalog/capabilities/section12_windows_update.json`: 14 capacidades, 348 acciones en total del catálogo
- `tools/ledger_extract/build_final_reconciliation.py`: MAPPED_OVERRIDES y ABSENT_OVERRIDES para sección 12 (líneas 398-422, 401/403/404/409/417/420)
- `tools/ledger_extract/verify_catalog_coverage.py:80-91`: línea 406 mapeada a `updates.system-restore-point.create`

---

*Fin del informe de Etapa 8.*