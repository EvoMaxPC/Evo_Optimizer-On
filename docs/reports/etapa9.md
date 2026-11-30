# ETAPA 9C v4 — informe de cierre

## Estado de la rama

- Rama: `arena/ab2d6de7-evo-optimizer-on`.
- HEAD de código validado: `a23bc7efabe1f4daa7e53649f1c8840670d0a5d0`.
- Commits v4:
  - `26fefc8df82c586d117052c392a95df767952950` — correcciones de catálogo de la sección 14, conciliación y pruebas.
  - `a23bc7efabe1f4daa7e53649f1c8840670d0a5d0` — precisión y redacción de no-auto-reboot y tareas de UpdateOrchestrator.
- PR #1 abierto como Draft; `mergeStateStatus=CLEAN`. No se mezcló ni se cambió a Ready.
- README.md y `src/` sin modificaciones.

## Paso 1 — Estado

Baseline: `573 passed, 0 failed`; HEAD de entrada: `091aad6646353cc5d80dfce133c0bb38863a9e38`.

## Paso 2 — Evidencia de catálogo

La sección 14 conserva 21 capacidades `Specified`. En la conciliación, la sección 14 contiene 27 líneas `Mapped` y 2 `Informative-Header`. La búsqueda específica de filas sin correspondencia dio cero resultados:

```text
COMANDO: grep -nP '^14\t[0-9]+\t[^\n]*\tAbsent-At-Pin\t' inventory/ledger/inventory-reconciliation.tsv
TOTAL: 0
PRIMERAS 5 LINEAS:
```

## Paso 3 — Correcciones de catálogo

- `build_section14_catalog.py` genera 21 capacidades con nombres y descripciones en español claro; las notas técnicas conservan detalles de implementación y referencias.
- Correcciones de reversibilidad y riesgo basadas en efectos observados: `repair.explorer-restart` y `repair.microsoft-store-reset` → `NothingToRestore / Low / SimpleClick`; `repair.process-explorer-install-removal` → `Reversible / SessionUndo`; `repair.edge-state-detection` → `NothingToRestore / Safe / None`.
- `repair.ntp-fix` se incorpora como capacidad propia; `repair.windows-update-reset` se elimina. La línea 455 se asigna a `updates.windows-update.reset`; la línea 458, a `repair.ntp-fix`.
- `validate_reconciliation.py` y `generate_coverage_matrix.py` reconocen IDs declarados en los catálogos además de los ledgers y de la lista EVO-exclusiva.
- El anexo de irreversibles de ADR-0003 y su prueba cuentan 17.
- `build_section12_catalog.py` aclara el efecto de las políticas de no-auto-reboot, actualiza referencias a las líneas 8 y 11 de Atlas y deja las tareas de UpdateOrchestrator separadas como `Specified`.
- La auditoría automatizada de nombres y descripciones no encontró jerga prohibida en las secciones 12 y 14: `0` coincidencias.

## Paso 4 — Lista EVO-exclusiva y prueba negativa

La lista contiene 23 IDs. El test nuevo verifica que ningún ID EVO-exclusivo aparece como `item_id` en WinUtil o Atlas, que todos están declarados en los catálogos y que los IDs de actualización quedan correctamente separados.

```text
updates.windows-update.mode
repair.dism-restore-health
repair.sfc-scan
system.time.ntp-servers
repair.environment-report
repair.tweak-state-detection
repair.package-log-summary
repair.windows-installer-errors
repair.explorer-restart
repair.microsoft-store-reset
repair.safe-mode
privacy.telemetry.diagtrack
repair.service-state-backup
repair.service-state-restoration
repair.network-configuration-reset
repair.ntp-fix
repair.winget-reinstall
repair.installed-appx-detection
repair.dns-benchmark
repair.recent-logs
repair.system-health-check
repair.edge-state-detection
repair.winget-trust-verification
```

Las pruebas negativas comprueban además que `repair.ntp-fix` está en la lista, `repair.windows-update-reset` fue eliminado y `updates.windows-update.reset` no se clasifica como EVO-exclusiva.

## DESVIACIONES

- `tests/test_paso8c.py::test_el_adr_0003_tiene_el_anexo_de_las_13_irreversibles`, líneas 118–122: el nombre conserva «13», pero la aserción de la línea 122 exige 17. La clasificación se mantiene en 17 porque es lo que cuentan las capacidades cuyo efecto medido es irreversible; no se ajustó la clasificación para coincidir con el nombre inexacto del test.
- `report_rules_state.py` mide tres capacidades con R3 aplicable y no conforme: `services.atlas.lanmanworkstation`, `updates.windows-update.mode` y `updates.windows-update.reset`. Sus clasificaciones se mantienen conforme al efecto y a los criterios registrados; quedan identificadas explícitamente más abajo.

## Paso 5 — Cifras y derivados

La cobertura estricta mide 141 capacidades, 151 cubiertas y cero huecos declarados o no declarados. La auditoría de valores termina en `veredicto: OK`. Conciliación: 588 filas; 194 `Mapped`, 5 `Mapped-To-App`, 37 `EVO-Exclusive` y 71 `Informative-Header`. La matriz y los derivados regenerados pasan reproducibilidad.

Cambios medidos y sus fuentes:

```text
archivo:línea | antes | después | origen medido
tests/test_paso8c.py:122 | irreversibles=20 | irreversibles=17 | catálogo regenerado y medición de reversibilidad
ADR-0003-reversibilidad-y-restauracion.md:84 | 20 capacidades Irreversible | 17 capacidades Irreversible | lista medida del catálogo; 17 IDs documentados en el anexo
terminal (pytest baseline/final) | 573 passed | 581 passed | python3 -m pytest -q
build_final_reconciliation.py:332 / inventario sección 14 línea 455 | repair.windows-update-reset | updates.windows-update.reset | efecto medido de reinicio de componentes WU, mismo ID que sección 12
build_final_reconciliation.py:344 / inventario sección 14 línea 458 | system.time.ntp-servers | repair.ntp-fix | w32tm /config /update; efecto de reparación distinto de configurar servidores NTP
```

Verificación antes del push de cifras y menciones de secciones:

```text
COMANDO: grep -nE '141|151|588|455|458|section ?(1|2|3|4|5|6|7|8|9|10|11|12|13|14|15|16|17)|secci[oó]n ?(1|2|3|4|5|6|7|8|9|10|11|12|13|14|15|16|17)' .github/workflows/ledger-verify.yml tests/test_paso*.py tests/**/*Tests.cs
TOTAL: 159
PRIMERAS 5 LINEAS:
.github/workflows/ledger-verify.yml:292:          assert len(rows) == 588, "la conciliacion debe tener 588 filas"
.github/workflows/ledger-verify.yml:447:      - name: Paso 9 (catalogo de la seccion 10, cobertura y doble ejecucion)
.github/workflows/ledger-verify.yml:452:            python3 tools/ledger_extract/build_section10_catalog.py \
.github/workflows/ledger-verify.yml:464:            sha256sum catalog/capabilities/section10_explorer_ui.json \
.github/workflows/ledger-verify.yml:478:          python3 tools/ledger_extract/build_section10_catalog.py --check
```

Salida literal de `verify_catalog_coverage.py`:

```text
capacidades del catalogo : 141
lineas Mapped 1+2+3+4+9+10+12+14   : 151
  cubiertas             : 151
  huecos declarados     : 0 (de 0 declarados)
  seccion 1: 3 Mapped, 3 cubiertas, 0 huecos
  seccion 2: 17 Mapped, 17 cubiertas, 0 huecos
  seccion 3: 6 Mapped, 6 cubiertas, 0 huecos
  seccion 4: 14 Mapped, 14 cubiertas, 0 huecos
  seccion 9: 31 Mapped, 31 cubiertas, 0 huecos
  seccion 10: 29 Mapped, 29 cubiertas, 0 huecos
  seccion 12: 24 Mapped, 24 cubiertas, 0 huecos
  seccion 14: 27 Mapped, 27 cubiertas, 0 huecos

veredicto: OK
```

Checks reproducibles: `build_section12_catalog.py --check`, `build_section14_catalog.py --check`, `measure_capability_completeness.py --check`, `report_rules_state.py --check` y `build_wave_plan.py --check`.

## Paso 6 — No-auto-reboot y UpdateOrchestrator

La evidencia de Atlas en `disable-auto-reboot.psd1` muestra `AUPowerManagement=0` en la línea 8 y `NoAutoRebootWithLoggedOnUsers=1` en la línea 11. El comentario del origen precisa que la segunda política se consulta para instalaciones automáticas programadas (`AUOptions=4`). La capacidad conserva dos acciones de registro `Set` con valores `0` y `1`; la procedencia ya no atribuye esta implementación a un ID de WinUtil que no aparece en los ledgers.

En `ToggleWindowsUpdates.ps1`, las tareas `Schedule Scan`, `USO_UxBroker` y `Reboot` están declaradas en las líneas 10–12; se deshabilitan en la línea 39 y se reactivan en la 36. La página de Windows Update se oculta en la línea 63 y se vuelve a mostrar en la 78. Esos efectos permanecen en `updates.windows-update.mode-tasks-and-files` con estado `Specified` y cero acciones; no se mezclan con no-auto-reboot ni se agregan acciones al motor.

Las pruebas nuevas validan esos dos efectos por separado, las dos acciones de registro, la condición `AUOptions=4` y los nombres de las tareas. `tests/test_paso9c_v4.py` forma parte de la suite verde.

## Paso 7 — Tests, reglas, CI y cierre

Pytest final:

```text
581 passed in 39.71s
```

Aumento respecto al baseline: 8 pruebas; 0 fallos.

La medición de reglas registra 17 casos donde aplica R3 y 14 conformes. Los tres casos que el informe identifica como no conformes permanecen clasificados por sus efectos reales; no se redujo riesgo ni confirmación para ocultar la diferencia:

```text
  R3 aplica: 17, R3_ok: 14
  R3 sin cumplir: ['services.atlas.lanmanworkstation', 'updates.windows-update.mode', 'updates.windows-update.reset']
```

Resultados .NET publicados en `ci-report`, workflow 46342393228, cuya `headSha` es `a23bc7efabe1f4daa7e53649f1c8840670d0a5d0`:

```text
Evo.App.Tests: total=30 passed=30 failed=0
Evo.Catalog.Tests: total=80 passed=80 failed=0
Evo.Core.Tests: total=34 passed=34 failed=0
Evo.Detection.Tests: total=35 passed=35 failed=0
Evo.Engine.Tests: total=142 passed=142 failed=0
Evo.Windows.Tests: total=14 passed=14 failed=0
```

```text
runner          | total | passed | failed
windows-11-arm  | 335   | 335    | 0
windows-2025    | 335   | 335    | 0
```

Checks del HEAD de código:

```text
Publish exe win-x64                                  pass  run 46342386990
dotnet (windows-11-arm)                               pass  run 46342387008
 dotnet (windows-2025)                               pass  run 46342387008
ledger-verify (ubuntu-latest)                        pass  run 46342387001
paso 12g (reconciliacion verificable de 12c)         pass  run 46342387001
```

Los bloques `run:` de ambos jobs de `ledger-verify.yml` se ejecutaron localmente; sólo se omitieron `Checkout` y la publicación, que dependen del entorno de GitHub. La ejecución local de la suite obtuvo 581 pases.

SHA256 del inventario de usuario, intacto:

```text
0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709  docs/requirements/INVENTARIO_USUARIO.md
```

SHA completo de conciliación:

```text
fe52c8116abc5c49aefaa7daec3a7d81665d076dea004af00dbcc8b63d6135a5  inventory/ledger/inventory-reconciliation.tsv
```

La rama sigue en Draft y abierta. Los cambios de código están en los dos commits v4 enumerados arriba; este informe se publica en un commit documental separado. README.md, `src/` y `docs/requirements/INVENTARIO_USUARIO.md` no se modifican.
