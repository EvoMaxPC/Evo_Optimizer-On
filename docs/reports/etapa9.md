# ETAPA 9C v5 — SOLO EVIDENCIA FALTANTE + CIERRE

## Estado y alcance

- Rama: `arena/ab2d6de7-evo-optimizer-on`.
- Base indicada: `402af190e10a120dc893fa74f0a1d7b7d55b0c75`.
- Commit de código y catálogos v5: `9d2da5b1ff9225f8b03f0f7f41acb79175138654`.
- Commit de entrada v4: `df890aefe98f565f59ad2345c89e795496030918`.
- PR #1: abierto, Draft, base `main`; no se mergeó ni se marcó Ready.
- Pins auditados: WinUtil `70c23c80641d7370532af2f619b2842658600842`; Atlas `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f`.
- No se modificaron `src/`, `README.md` ni `docs/requirements/INVENTARIO_USUARIO.md`.

Los cuatro IDs añadidos a sección 14 son capacidades descriptivas `Specified`, con `actions: []`; no agregan operaciones al motor. Los cambios de catálogo fueron generados con `tools/ledger_extract/build_section14_catalog.py`.

## A — Pytest baseline y final

Baseline en el commit de entrada v4:

```text
$ python3 -m pytest -q
581 passed in 40.73s
```

Final local sobre el commit v5 de código:

```text
$ python3 -m pytest -q
........................................................................ [ 12%]
........................................................................ [ 24%]
........................................................................ [ 37%]
........................................................................ [ 49%]
........................................................................ [ 61%]
........................................................................ [ 74%]
........................................................................ [ 86%]
........................................................................ [ 98%]
.......                                                                  [100%]
583 passed in 41.12s
```

La suite final supera el baseline por dos pruebas. Añadí pruebas directas para las asignaciones de 452, 468, 472 y 474 y para distinguir `repair.ntp-fix` de `system.time.ntp-servers`.

## B — Overrides y línea 136

La línea 136 conserva el mapeo `updates.windows-update.mode`, verificado contra el registro generado:

```text
COMANDO: grep -nP '^4\t136\t' inventory/ledger/inventory-reconciliation.tsv
TOTAL: 1
PRIMERAS 5 LINEAS REALES:
131:4	136	atlas	Windows Update Services.	Mapped	updates.windows-update.mode	alta	medido en el paso 9C: el pin tiene updates.windows-update.mode que gestiona servicios de Windows Update (wuauserv, UsoSvc, BITS, WaaSMedicSvc); la línea 136 del inventario anuncia 'Windows Update Services.' y el pin lo implementa.
```

El extractor conserva el bloque `ABSENT_OVERRIDES`; las comprobaciones negativas y positivas se realizan por `validate_reconciliation.py` y `verify_catalog_coverage.py`. Evidencia literal de las ubicaciones de la línea 136 y los mapeos nuevos:

```text
COMANDO: grep -nE 'ABSENT_OVERRIDES|\(4, "136"\)|repair.atlas-network-defaults|privacy.telemetry.no-telemetry-package' tools/ledger_extract/build_final_reconciliation.py tools/ledger_extract/verify_catalog_coverage.py tools/ledger_extract/build_section14_catalog.py tools/ledger_extract/evo_exclusive_capabilities.py
TOTAL: 13
PRIMERAS 5 LINEAS REALES:
tools/ledger_extract/build_final_reconciliation.py:312:    (4, "136"): ("updates.windows-update.mode",
tools/ledger_extract/build_final_reconciliation.py:363:    (14, "468"): ("repair.atlas-network-defaults",
tools/ledger_extract/build_final_reconciliation.py:408:    (14, "474"): ("privacy.telemetry.no-telemetry-package",
tools/ledger_extract/build_final_reconciliation.py:432:ABSENT_OVERRIDES: dict[tuple[int, str], str] = {
tools/ledger_extract/build_final_reconciliation.py:706:        rejected = ABSENT_OVERRIDES.get((cur_sec, str(idx)))
```

## C — Efectos medidos de sección 14 y tabla de 29 filas

Tabla completa extraída del ledger regenerado; separador literal ` | `. `∅` representa `mapped_ids` vacío en las dos cabeceras:

```text
COMANDO: awk -F "\t" '$1 == 14 && $2 >= 451 && $2 <= 479 { print $2 " | " $3 " | " $4 " | " $5 " | " $6 }' inventory/ledger/inventory-reconciliation.tsv
451 | winutil | WinUtil | Informative-Header | ∅
452 | winutil | System Corruption Scan. | Mapped | repair.system-corruption-scan
453 | winutil | DISM Repair. | Mapped | repair.dism-restore-health
454 | winutil | SFC Repair. | Mapped | repair.sfc-scan
455 | winutil | Windows Update Reset. | Mapped | updates.windows-update.reset
456 | winutil | Network Reset. | Mapped | repair.network-configuration-reset
457 | winutil | Winget Reinstall. | Mapped | repair.winget-reinstall
458 | winutil | NTP Fix. | Mapped | repair.ntp-fix
459 | winutil | Environment Report. | Mapped | repair.environment-report
460 | winutil | Export Environment Report. | Mapped | repair.environment-report
461 | winutil | Installed APPX Detection. | Mapped | repair.installed-appx-detection
462 | winutil | Tweak State Detection. | Mapped | repair.tweak-state-detection
463 | winutil | DNS Benchmark. | Mapped | repair.dns-benchmark
464 | winutil | Package Log Summary. | Mapped | repair.package-log-summary
465 | winutil | Recent Logs. | Mapped | repair.recent-logs
466 | atlas | AtlasOS | Informative-Header | ∅
467 | atlas | Atlas Health Check. | Mapped | repair.system-health-check
468 | atlas | Default Atlas Network. | Mapped | repair.atlas-network-defaults
469 | atlas | Fix Errors 2502 and 2503. | Mapped | repair.windows-installer-errors
470 | atlas | Fix Explorer Runtime Error. | Mapped | repair.explorer-restart
471 | atlas | Fix Microsoft Store Issues. | Mapped | repair.microsoft-store-reset
472 | atlas | Repair Windows Components. | Mapped | repair.windows-components
473 | atlas | Safe Mode. | Mapped | repair.safe-mode
474 | atlas | Telemetry Components. | Mapped | privacy.telemetry.no-telemetry-package
475 | atlas | Process Explorer Installation and Removal. | Mapped | atlas:effect:package/Executables/AtlasModules/Scripts/Operations/ProcessExplorer-Package.ps1::<top>#0
476 | atlas | Edge State Detection. | Mapped | repair.edge-state-detection
477 | atlas | Winget Trust Verification. | Mapped | repair.winget-trust-verification
478 | atlas | Service State Backup. | Mapped | repair.service-state-backup
479 | atlas | Service State Restoration. | Mapped | repair.service-state-restoration
```

Captura grep de todas las 29 filas, con total y primeras cinco líneas reales:

```text
COMANDO: grep -nP '^14\t' inventory/ledger/inventory-reconciliation.tsv
TOTAL: 29
PRIMERAS 5 LINEAS REALES:
436:14	451	winutil	WinUtil	Informative-Header		alta	encabezado de modo (WinUtil/AtlasOS) de la tabla aplanada
437:14	452	winutil	System Corruption Scan.	Mapped	repair.system-corruption-scan	alta	medido en el paso 9C: Invoke-WPFSystemRepair ejecuta chkdsk /scan /perf, sfc /scannow y dism /online /cleanup-image /restorehealth; la línea 452 'System Corruption Scan' corresponde a esa secuencia completa.
438:14	453	winutil	DISM Repair.	Mapped	repair.dism-restore-health	alta	medido en el paso 9C: DISM /Online /Cleanup-Image /RestoreHealth en RepairWindowsComponents.ps1:14; la línea 453 anuncia 'DISM Repair' y el pin lo implementa.
439:14	454	winutil	SFC Repair.	Mapped	repair.sfc-scan	alta	medido en el paso 9C: sfc /scannow en Invoke-WPFSystemRepair.ps1:29 (winutil) y RepairWindowsComponents.ps1:21 (atlas); la línea 454 anuncia 'SFC Repair' y el pin lo implementa.
440:14	455	winutil	Windows Update Reset.	Mapped	updates.windows-update.reset	alta	medido en el paso 9C: Invoke-WPFFixesUpdate.ps1 restablece componentes de Windows Update (mismo efecto que la capacidad sección 12 updates.windows-update.reset, línea 397); la línea 455 anuncia 'Windows Update Reset' y el pin lo implementa.
```

La búsqueda de filas sección 14 marcadas `Absent-At-Pin` produjo:

```text
COMANDO: grep -nP '^14\t[0-9]+\t[^\n]*\tAbsent-At-Pin\t' inventory/ledger/inventory-reconciliation.tsv
TOTAL: 0
PRIMERAS 5 LINEAS REALES:
```

Cambios de asignación acreditados por el pin:

- Línea 452: `Invoke-WPFSystemRepair` ejecuta `chkdsk /scan /perf`, `sfc /scannow` y `dism /online /cleanup-image /restorehealth`, en ese orden. Se añadió `repair.system-corruption-scan`; el ID DISM se mantiene separado en la línea 453.
- Línea 468: `DefaultAtlasNetwork` en estado `Enable` aplica valores Atlas a las clases de adaptadores (`Set-AtlasNetworkDefaultState` → `Set-AtlasNetworkDefaults -Mode Atlas`, `Atlas.Network/Domain/Defaults.ps1:279`). No es `netsh winsock reset` ni `netsh int ip reset` de la línea 456.
- Línea 472: `RepairWindowsComponents` ejecuta DISM RestoreHealth y después SFC; se añadió la capacidad compuesta `repair.windows-components` en vez de atribuir una sola mitad.
- Línea 474: `TelemetryComponents.psd1` ofrece estados internos Add/Remove y marca `NoStateRecord`; `TelemetryComponents.ps1` llama a las operaciones de instalar o quitar Atlas NoTelemetry. No detiene DiagTrack ni escribe AllowTelemetry. La limpieza de archivos `DiagTrack*` está en `Clear-AtlasTelemetryLogFiles`, invocada por el tweak de instalación `disallow-data-collection`; esa evidencia no acredita la línea 474.
- Línea 458: `Invoke-WPFFixesNTPPool.ps1:11-15` inicia `w32time`, configura `pool.ntp.org,0x8` con `w32tm /config /update /manualpeerlist:"pool.ntp.org,0x8" /syncfromflags:MANUAL`, reinicia el servicio y llama a `w32tm /resync`. `repair.ntp-fix` es `Specified` con `actions: []`. `system.time.ntp-servers` de sección 9 declara `NtpServer`, `Type` y arranque de `w32time`; son efectos distintos.

Captura literal de las cuatro filas modificadas:

```text
COMANDO: grep -nP '^14\t(452|468|472|474)\t' inventory/ledger/inventory-reconciliation.tsv
TOTAL: 4
PRIMERAS 5 LINEAS REALES:
437:14	452	winutil	System Corruption Scan.	Mapped	repair.system-corruption-scan	alta	medido en el paso 9C: Invoke-WPFSystemRepair ejecuta chkdsk /scan /perf, sfc /scannow y dism /online /cleanup-image /restorehealth; la línea 452 'System Corruption Scan' corresponde a esa secuencia completa.
453:14	468	atlas	Default Atlas Network.	Mapped	repair.atlas-network-defaults	alta	medido en el paso 9C: DefaultAtlasNetwork en estado Enable aplica valores predeterminados Atlas a clases de adaptadores; no ejecuta los comandos netsh de la línea 456.
457:14	472	atlas	Repair Windows Components.	Mapped	repair.windows-components	alta	medido en el paso 9C: RepairWindowsComponents ejecuta DISM RestoreHealth seguido de sfc /scannow; la línea 472 se mapea a la secuencia completa.
459:14	474	atlas	Telemetry Components.	Mapped	privacy.telemetry.no-telemetry-package	alta	medido en el paso 9C: el toggle Atlas TelemetryComponents elige Add o Remove para el paquete Atlas NoTelemetry (TelemetryComponents.psd1 y TelemetryComponents.ps1); no opera sobre DiagTrack ni equivale al tweak WPFTweaksTelemetry.
```

## D — Reversibilidad, R3, ADR-0003 y lista EVO

Recuento del catálogo final: 145 capacidades; 88 `Implemented`, 57 `Specified`, cero `Stub`. Sección 14 tiene 25 capacidades, todas `Specified` y sin acciones nuevas. Hay 21 capacidades `Irreversible`; ADR-0003 anota las 4 incorporadas para diagnóstico/reparación y el test del anexo exige 21 IDs presentes. La nueva capacidad de paquete reconoce que el toggle permite elegir el estado opuesto posteriormente, pero no registra estado para undo; el ADR documenta que no es restauración de sesión.

Informe literal de las reglas R1/R2/R3:

```text
capacidades evaluadas: 145
  Implemented=88  Specified=57  Stub=0  (suma 145)
  securityImpact=Improves: 8
  R3 aplica: 17, R3_ok: 14
  R3 sin cumplir: ['services.atlas.lanmanworkstation', 'updates.windows-update.mode', 'updates.windows-update.reset']
```

Los tres casos R3 no conformes se conservan tal como los mide `report_rules_state.py`; no se rebajaron riesgo ni confirmación. La conclusión literal es 14 conformes de 17 aplicables; R3 no queda totalmente conforme.

Lista EVO-exclusiva del código tras la auditoría (26 IDs):

```text
privacy.telemetry.diagtrack
privacy.telemetry.no-telemetry-package
repair.atlas-network-defaults
repair.dism-restore-health
repair.dns-benchmark
repair.edge-state-detection
repair.environment-report
repair.explorer-restart
repair.installed-appx-detection
repair.microsoft-store-reset
repair.network-configuration-reset
repair.ntp-fix
repair.package-log-summary
repair.recent-logs
repair.safe-mode
repair.service-state-backup
repair.service-state-restoration
repair.sfc-scan
repair.system-corruption-scan
repair.system-health-check
repair.tweak-state-detection
repair.windows-components
repair.windows-installer-errors
repair.winget-reinstall
repair.winget-trust-verification
updates.windows-update.mode
```

Prueba negativa ejecutada por `tests/test_paso9c_v4.py`: los IDs EVO-exclusivos no se encuentran como `item_id` en los ledgers fuente; todos existen en el catálogo; `repair.ntp-fix` permanece en la lista, y `updates.windows-update.reset` no está en ella.

## E — Cobertura estricta y auditoría de valores

Resumen literal de cobertura estricta:

```text
ok: True
capabilities: 145
mapped_lines: 151
covered: 151
gaps: 0
declared_gaps: 0
undeclared_gaps: 0
completed_sections: 1,2,3,4,9,10,12,14
section14: {'cubiertas': 27, 'huecos': 0, 'lineas_mapped': 27}
```

La sección 14 tiene 27 líneas `Mapped`, las 27 cubiertas, y cero huecos. Conteo general de conciliación: 588 filas; 194 `Mapped`, 5 `Mapped-To-App`, 37 `EVO-Exclusive`, 281 `Absent-At-Pin`, 71 `Informative-Header`; determinismo OK; SHA-256 de `inventory-reconciliation.tsv`: `7444585c084cb7072ecbb8a1f5f8168ca29ac2b4ce07322eefcf52ba3c327f5a`.

La auditoría de valores termina en `ok: True`, 227 filas, cero filas sin excepción y cero excepciones obsoletas:

```text
ok: True
rows: 227
exceptions: 4
obsolete_exceptions: []
without_exception: 0
distribution: {'differs': 2, 'equals-apply': 178, 'equals-off': 1, 'equals-on': 20, 'equals-original': 1, 'no-source': 25}
sections: {'1': 3, '10': 59, '12': 29, '2': 80, '3': 22, '9': 34}
```

Métrica distinta, universo upstream total: `build_upstream_capability_map.py` genera 435 filas; 112 cubiertas y cobertura real 112/435 (25.7%). Las 312 filas `pending` y 11 `not-a-capability` siguen visibles en ese mapa. No se cuentan como huecos en el conjunto de 151 líneas `Mapped` de las secciones terminadas; ese veredicto de cobertura es independiente y se informa sin sustituir una cifra por otra.

Reproducibilidad comprobada:

```text
section14_repair_diagnostic.json reproducible: OK (25 capacidades)
plan-oleadas.md reproducible: OK
rangos-build.md reproducible: OK
matriz-cobertura.md reproducible: OK
```

## F — CI y pruebas por runner en `ci-report`

Los checks del commit de código `9d2da5b1ff9225f8b03f0f7f41acb79175138654` terminaron verdes:

```text
Publish exe win-x64                                  pass  run 46351044401
 dotnet (windows-11-arm)                            pass  run 46351049699
 dotnet (windows-2025)                              pass  run 46351049699
ledger-verify (ubuntu-latest)                       pass  run 46351044496
paso 12g (reconciliacion verificable de 12c)        pass  run 46351044496
```

Resumen de pytest publicado por `ledger-verify`:

```text
583 passed, 2 warnings in 25.99s
pytest_exit=0
```

Resumen de `ci-report` para cada runner Windows, run `46351049699`, artifacts `runs/46351049699-dotnet-windows-2025/` y `runs/46351049699-dotnet-windows-11-arm/`:

```text
runner          | total | passed | failed
windows-2025    | 335   | 335    | 0
windows-11-arm  | 335   | 335    | 0

proyecto        | total | passed | failed
Evo.App.Tests   | 30    | 30     | 0
Evo.Catalog.Tests | 80  | 80     | 0
Evo.Core.Tests  | 34    | 34     | 0
Evo.Detection.Tests | 35 | 35    | 0
Evo.Engine.Tests | 142  | 142    | 0
Evo.Windows.Tests | 14  | 14     | 0
```

Ambos `meta.json` de runners informan `status=success`, `event=pull_request`, `ref=refs/pull/1/merge`, SHA evaluado `47a0ab924f42fe78d27e5965abcee6d94fbfe9c7`. Ambos archivos `test-failures.txt` contienen `sin tests fallidos`. El validador de estructura .NET informa `ok: true`, 13 proyectos esperados, cero errores.

El commit documental `524bceadc57cca2abe29a796978bf5d8100f3b76` también tuvo checks verdes: `ledger-verify` run `46351706850` evaluó ese SHA, y `dotnet-ci` run `46351713806` tuvo `headSha=524bceadc57cca2abe29a796978bf5d8100f3b76`. Sus runners Windows evaluaron el merge SHA `8bf8997df3cb02ace0b34665752248d2a7720c77`; ambos publicaron `total=335 passed=335 failed=0` en `ci-report`.

`dotnet` no está instalado en el entorno local; los seis proyectos .NET se ejecutaron en los runners Windows publicados en `ci-report`.

## G — PR, inventario y archivos protegidos

- PR #1 sigue `OPEN` y `isDraft=true`, branch `arena/ab2d6de7-evo-optimizer-on` contra `main`.
- `docs/requirements/INVENTARIO_USUARIO.md`, comparado con `cf9de2c7b9e0bd854ef962f46ea1aa2168f95135`:

```text
0b6aeaef0aa2142bce342f0cbed6bcd2c19030555ff3a38c3699c8d1dad2f709  docs/requirements/INVENTARIO_USUARIO.md
```

- `git diff --quiet cf9de2c7b9e0bd854ef962f46ea1aa2168f95135 -- README.md` devuelve 0.
- `git diff --quiet cf9de2c7b9e0bd854ef962f46ea1aa2168f95135 -- src` devuelve 0.
- `git diff --check` no reporta errores.

## DESVIACIONES

1. R3 no alcanza conformidad completa: 17 capacidades aplicables, 14 conformes y tres explícitamente enumeradas en D no conformes. La clasificación de riesgo y confirmación no se cambió para cumplir la regla artificialmente.
2. El universo upstream general registra 112 de 435 filas cubiertas. La verificación estricta de las secciones terminadas sí registra 151 de 151 líneas `Mapped`, cero huecos; son métricas con universos distintos.
3. El catálogo declara `privacy.telemetry.no-telemetry-package` como `Irreversible` con `Restore=None`: la operación alternativa Add/Remove existe en Atlas, pero `NoStateRecord` impide una restauración de sesión del motor. El ADR explica esta diferencia semántica.

## SUPUESTOS

- «Cobertura estricta, cero huecos» se interpreta como el universo explícito de líneas `Mapped` en las secciones cerradas que enumera `verify_catalog_coverage.py`; no como cobertura total de los 435 items upstream.
- El valor `Irreversible` describe la ausencia de restauración automatizada de EVO para la selección realizada, no la imposibilidad de solicitar manualmente el estado opuesto del paquete Atlas.

## Cierre de cambios

Commit v5 de código y catálogo: `9d2da5b1ff9225f8b03f0f7f41acb79175138654`. Primera publicación documental: `524bceadc57cca2abe29a796978bf5d8100f3b76`; los checks de ese commit documental terminaron verdes según las ejecuciones citadas en F. Esta revisión del informe se publica también en la rama activa. El PR permanece abierto como Draft; no se mergea ni se cambia a Ready.
