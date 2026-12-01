# ETAPA 9C v6 — auditoría y evidencia de cierre

## Registro de la entrega

- Repositorio: `EvoMaxPC/Evo_Optimizer-On`.
- Rama: `arena/ab2d6de7-evo-optimizer-on` (PR #1 abierto; no se cambió su estado).
- SHA de 40 caracteres del árbol de código auditado: `2a2f1627170c918bf86dc59d9fa25591edf135ba`.
- Pins: WinUtil `70c23c80641d7370532af2f619b2842658600842`; Atlas `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f`.
- Ámbitos protegidos sin modificaciones: `src/`, `README.md`, `docs/requirements/INVENTARIO_USUARIO.md`.
- No se añadieron acciones al motor. La sección 14 contiene 24 capacidades; catálogo completo: 144 (88 `Implemented`, 56 `Specified`, 0 `Stub`).
- SHA-256 de `inventory/ledger/inventory-reconciliation.tsv`: `13a17d059c68e644a01ec9f91b2d6ba9c6e71b0f967ad4710f890831039524af`.
- Conciliación: 588 filas — `Mapped=194`, `Mapped-To-App=5`, `EVO-Exclusive=37`, `Absent-At-Pin=281`, `Informative-Header=71`.

## Bloques B1–B14 — comando íntegro y salida literal

Las salidas siguientes se capturaron en el árbol auditado. Los bloques son comandos ejecutados, no salidas previstas.

### B1 · Suite completa de pytest

**Comando completo** (`exit=0`):

```sh
python3 -m pytest tools/ledger_extract/tests/ tests/ -q
```

**Salida literal:**

```text
........................................................................ [ 12%]
........................................................................ [ 24%]
........................................................................ [ 36%]
........................................................................ [ 48%]
........................................................................ [ 60%]
........................................................................ [ 72%]
........................................................................ [ 85%]
........................................................................ [ 97%]
................                                                         [100%]
592 passed in 42.20s
```

### B2 · Catálogo sección 14 reproducible

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/build_section14_catalog.py --check
```

**Salida literal:**

```text
section14_repair_diagnostic.json reproducible: OK (24 capacidades)
```

### B3 · Conciliación final reproducible

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/build_final_reconciliation.py --check
```

**Salida literal:**

```text
reconciliación e informe reproducibles: OK
```

### B4 · Matriz de cobertura reproducible

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/generate_coverage_matrix.py --check
```

**Salida literal:**

```text
/tmp/fresh9c/docs/reports/matriz-cobertura.md reproducible: OK
```

### B5 · Plan de oleadas reproducible

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/build_wave_plan.py --check
```

**Salida literal:**

```text
plan-oleadas.md reproducible: OK
```

### B6 · Reglas R1–R3 reproducibles

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/report_rules_state.py --check
```

**Salida literal:**

```text
capacidades evaluadas: 144
  Implemented=88  Specified=56  Stub=0  (suma 144)
  securityImpact=Improves: 8
  R3 aplica: 17, R3_ok: 17
TSV: /tmp/fresh9c/inventory/ledger/reglas-r1-r3.tsv
MD:  /tmp/fresh9c/docs/reports/reglas-r1-r3.md
```

### B7 · Conciliación borrador reproducible

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/build_conciliacion.py --check
```

**Salida literal:**

```text
/tmp/fresh9c/inventory/ledger/conciliacion-borrador.tsv reproducible: OK
```

### B8 · Medición de completitud reproducible

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/measure_capability_completeness.py --check
```

**Salida literal:**

```text
capacidades medidas        : 144
  Implemented              : 88
  Specified                : 56
  con efectos fuera del pin : 19
violaciones de R1          : 0
Specified que expresan todo el pin (su motivo no es R1): 37
  INFORMATIVO services.atlas.cbs-repair-source-policy
  INFORMATIVO updates.cbs-repair-source
  INFORMATIVO updates.feature-install
  INFORMATIVO updates.system-restore-point.create
  INFORMATIVO updates.windows-preparation
  INFORMATIVO updates.windows-update.mode-tasks-and-files
  INFORMATIVO updates.windows-update.reset-tasks-and-files
  INFORMATIVO repair.disk-check
  INFORMATIVO repair.dism-restore-health
  INFORMATIVO repair.dns-benchmark
  INFORMATIVO repair.edge-state-detection
  INFORMATIVO repair.environment-report
  INFORMATIVO repair.explorer-restart
  INFORMATIVO repair.installed-appx-detection
  INFORMATIVO repair.microsoft-store-reset
  INFORMATIVO repair.network-adapter-defaults
  INFORMATIVO repair.network-configuration-reset
  INFORMATIVO repair.ntp-fix
  INFORMATIVO repair.package-log-summary
  INFORMATIVO repair.process-explorer-install-removal
  INFORMATIVO repair.recent-logs
  INFORMATIVO repair.safe-mode
  INFORMATIVO repair.service-state-backup
  INFORMATIVO repair.service-state-restoration
  INFORMATIVO repair.sfc-scan
  INFORMATIVO repair.system-health-check
  INFORMATIVO repair.tweak-state-detection
  INFORMATIVO repair.windows-installer-errors
  INFORMATIVO repair.winget-reinstall
  INFORMATIVO repair.winget-trust-verification
  INFORMATIVO debloat.network.adobe-blocklist
  INFORMATIVO debloat.start.layout
  INFORMATIVO privacy.telemetry.dmwappush
  INFORMATIVO services.winutil.svchostsplit
  INFORMATIVO system.oem-information.identify
  INFORMATIVO system.registry-backup.enable
  INFORMATIVO system.time.ntp-servers
```

### B9 · Cobertura estricta de catálogo

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/verify_catalog_coverage.py --strict | grep -E 'capacidades del catalogo|lineas Mapped|cubiertas|huecos declarados|seccion 14:|veredicto:'
```

**Salida literal:**

```text
capacidades del catalogo : 144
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

### B10 · Auditoría de valores, resumen JSON

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/audit_catalog_values.py --json | python3 -c "import json,sys; d=json.load(sys.stdin); print('ok:', d['ok']); print('filas:', d['filas']); print('seguras:', d['seguras']); print('sin_excepcion:', d['sin_excepcion']); print('excepciones_obsoletas:', d['excepciones_obsoletas']); print('distribucion:', d['distribucion'])"
```

**Salida literal:**

```text
ok: True
filas: 227
seguras: 223
sin_excepcion: 0
excepciones_obsoletas: []
distribucion: {'differs': 2, 'equals-apply': 178, 'equals-off': 1, 'equals-on': 20, 'equals-original': 1, 'no-source': 25}
```

### B11 · Partición íntegra de fuentes

**Comando completo** (`exit=0`):

```sh
python3 tools/ledger_extract/partition_check.py | grep -E '^=== |^ficheros|^sin clasificar|^reglas muertas|^exclude sobre|^VEREDICTO'
```

**Salida literal:**

```text
=== winutil ===
ficheros      : 704  (asignados 704)
sin clasificar: 0
reglas muertas: 0
exclude sobre comportamiento: 0
VEREDICTO    : OK
=== atlas ===
ficheros      : 1550  (asignados 1550)
sin clasificar: 0
reglas muertas: 0
exclude sobre comportamiento: 0
VEREDICTO    : OK
```

### B12 · Medición independiente de irreversibles y R3

**Comando completo** (`exit=0`):

```sh
python3 -c 'import glob,json; c=[x for p in glob.glob("catalog/capabilities/*.json") for x in json.load(open(p,encoding="utf-8"))["capabilities"]]; ir=[x for x in c if x["reversibility"]=="Irreversible"]; ro={"repair.disk-check","repair.dns-benchmark","repair.environment-report","repair.explorer-restart","repair.installed-appx-detection","repair.package-log-summary","repair.recent-logs","repair.system-health-check","repair.tweak-state-detection","repair.winget-trust-verification"}; print("capacidades:",len(c)); print("Irreversible:",len(ir)); print("Irreversible con High/None/SummaryAndRestorePoint:",all(x["risk"]=="High" and x["restore"]=="None" and x["confirmation"]=="SummaryAndRestorePoint" for x in ir)); print("diagnosticos de solo lectura Irreversible:",sorted(x["id"] for x in ir if x["id"] in ro))'
```

**Salida literal:**

```text
capacidades: 144
Irreversible: 22
Irreversible con High/None/SummaryAndRestorePoint: True
diagnosticos de solo lectura Irreversible: []
```

### B13 · Filas reconciliadas que cubren acciones y separaciones

**Comando completo** (`exit=0`):

```sh
grep -nP '^14\t(452|453|454|468|472|474)\t' inventory/ledger/inventory-reconciliation.tsv
```

**Salida literal:**

```text
437:14	452	winutil	System Corruption Scan.	Mapped	repair.disk-check|repair.sfc-scan|repair.dism-restore-health	alta	medido en el paso 9C v6: Invoke-WPFSystemRepair ejecuta chkdsk /scan /perf, sfc /scannow y dism /online /cleanup-image /restorehealth; cada comando se asigna a su capacidad única.
438:14	453	winutil	DISM Repair.	Mapped	repair.dism-restore-health	alta	medido en el paso 9C: DISM /Online /Cleanup-Image /RestoreHealth en RepairWindowsComponents.ps1:14; la línea 453 anuncia 'DISM Repair' y el pin lo implementa.
439:14	454	winutil	SFC Repair.	Mapped	repair.sfc-scan	alta	medido en el paso 9C: sfc /scannow en Invoke-WPFSystemRepair.ps1:29 (winutil) y RepairWindowsComponents.ps1:21 (atlas); la línea 454 anuncia 'SFC Repair' y el pin lo implementa.
453:14	468	atlas	Default Atlas Network.	Mapped	repair.network-adapter-defaults	alta	medido en el paso 9C v6: DefaultAtlasNetwork en estado Enable aplica valores predeterminados de red a clases de adaptadores; no ejecuta los comandos netsh de la línea 456.
457:14	472	atlas	Repair Windows Components.	Mapped	repair.dism-restore-health|repair.sfc-scan	alta	medido en el paso 9C v6: RepairWindowsComponents ejecuta DISM RestoreHealth seguido de sfc /scannow; cada comando se asigna a su capacidad única.
459:14	474	atlas	Telemetry Components.	Mapped	privacy.telemetry.no-telemetry-package	alta	medido en el paso 9C: el toggle Atlas TelemetryComponents elige Add o Remove para el paquete Atlas NoTelemetry (TelemetryComponents.psd1 y TelemetryComponents.ps1); no opera sobre DiagTrack ni equivale al tweak WPFTweaksTelemetry.
```

### B14 · Workflows GitHub del SHA auditado

**Comando completo** (`exit=0`):

```sh
gh api 'repos/EvoMaxPC/Evo_Optimizer-On/actions/runs?branch=arena%2Fab2d6de7-evo-optimizer-on&per_page=20' --jq '.workflow_runs[] | select(.head_sha=="2a2f1627170c918bf86dc59d9fa25591edf135ba") | [.id,.name,.event,.status,.conclusion] | @tsv'
```

**Salida literal:**

```text
46761003772	dotnet-ci	pull_request	completed	success
46760992846	ledger-verify	push	completed	success
```


## Auditoría de criterios K1–K6

- **K1 — múltiples IDs por fila y no duplicación de acciones:** CUMPLIDO. La fila 452 asigna `repair.disk-check|repair.sfc-scan|repair.dism-restore-health`; la 472 asigna `repair.dism-restore-health|repair.sfc-scan`. `chkdsk /scan /perf`, `sfc /scannow` y DISM RestoreHealth están separados por efecto y conservan IDs propios; SFC/DISM no se duplican como capacidades compuestas. La fila 468 (valores predeterminados para adaptadores) queda diferenciada de la fila 456 (`netsh winsock reset` y `netsh int ip reset`). Evidencia: `inventory/ledger/inventory-reconciliation.tsv:437-457`, `tools/ledger_extract/build_final_reconciliation.py` overrides de 452/468/472 y `tests/test_paso9c_v4.py` pruebas de mapeo de líneas.
- **K2 — retirar marca de proveedor de red:** CUMPLIDO. ID `repair.network-adapter-defaults`; nombre `Configuración predeterminada de adaptadores de red`; descripción sin marca de proveedor. El título fuente “Default Atlas Network” solo se conserva como evidencia literal del pin/inventario, no como ID o nombre de la capacidad. Evidencia: `catalog/capabilities/section14_repair_diagnostic.json` entrada 468, `tools/ledger_extract/build_section14_catalog.py`, `docs/adr/ADR-0003-reversibilidad-y-restauracion.md` y `docs/reports/reglas-r1-r3.md`.
- **K3 — umbrales R3 y ámbito:** CUMPLIDO. Comparación ordinal con `Safe < Low < Medium < High < Critical` y `None < SimpleClick < Summary < SummaryAndRestorePoint`; no se reducen Risk ni Confirmation de los casos evaluados. La regla aplica solo con privilegio Admin y acción `taskCreate` o `service`; `registry` no activa R3. Evidencia: `tests/test_paso9c_v4.py::test_r3_valores_persisten_sin_regresion_respecto_a_v8`, `::test_r3_compara_minimos_por_orden_sin_ampliar_el_ambito` y `tools/ledger_extract/report_rules_state.py`; conteo `R3 aplica=17, R3_ok=17` en B6.
- **K4 — IDs EVO exclusivos:** CUMPLIDO. Los IDs de `EVO_EXCLUSIVE_CAPABILITY_IDS` son disjuntos de `winutil-items`, `winutil-apps`, `atlas-toggles`, `atlas-manifest`, `atlas-reg-entries`, `atlas-effects` y `winutil-tweak-ops`; todos existen en catálogo y se utilizan en `inventory-reconciliation.tsv`. La validación falla ante IDs exclusivos no respaldados. Evidencia: `tests/test_paso9c_v4.py::test_capacidades_evo_exclusivas_no_tienen_id_de_origen`, `::test_capacidades_evo_exclusivas_existen_en_catalogo_y_se_usan_en_reconciliacion` y `tools/ledger_extract/verify_catalog_coverage.py`.
- **K5 — irreversibilidad y solo lectura:** CUMPLIDO. Medición independiente: 22 `Irreversible`; todos tienen `Risk=High`, `Restore=None`, `Confirmation=SummaryAndRestorePoint`. El anexo de ADR-0003 documenta cada irreversibilidad y las 24 filas de sección 14 con evidencia del pin. Los diagnósticos de solo lectura/transitorios usan `NothingToRestore`; `repair.disk-check` y `repair.microsoft-store-reset` no son `Irreversible`. NoTelemetry se clasifica `Reversible` según los estados opuestos Add/Remove declarados por el pin, distinguiendo `NoStateRecord` de undo automático. Evidencia: B12, `docs/adr/ADR-0003-reversibilidad-y-restauracion.md:84-143`, `tests/test_paso8c.py::test_el_adr_0003_tiene_el_anexo_de_las_irreversibles` y `tests/test_paso9c_v4.py`.
- **K6 — regeneración, checks y cifras:** CUMPLIDO. Se ejecutaron los generadores oficiales y sus `--check`; B2–B9 y la suite completa pasan. Cifras actualizadas: 144 capacidades, 88/56/0; 588 filas y estados indicados en cabecera; 151/151 líneas Mapped cubiertas, cero huecos; irreversibles 22; R3 aplicables 17 y conformes 17. B14 muestra CI verde para el SHA auditado. Se inspeccionó `ci-report` del run ledger-verify `46760992846`; summary de pytest `592 passed, 0 failures`, y verificación nueva de paso 9C con checksum del catálogo idéntico en dos generaciones.

## Criterios de entrega A–G

- **A — suite final:** CUMPLIDO. Evidencia literal B1: `592 passed in 42.20s`; CI `ci-report` run `46760992846`: `592 passed, 2 warnings in 30.28s` (dos advertencias `SyntaxWarning`, sin fallos).
- **B — evidencia por comandos y salidas:** CUMPLIDO. Bloques B1–B14 incluyen título, comando completo, código de salida y salida literal. La misma evidencia está registrada en este informe.
- **C — trazabilidad de sección 14:** CUMPLIDO. Reconciliación por fila y multi-ID demostrada en B13; propiedades del pin y separación por efecto documentadas en K1.
- **D — reglas, reversibilidad y R3:** CUMPLIDO. Cifras y comprobaciones literales en B6/B8/B12; ADR-0003 y tests citados en K3/K5.
- **E — reconciliación/cobertura/valores/particiones:** CUMPLIDO. Checks y salida literal B3/B4/B9/B10/B11; cobertura 151/151, sin huecos; auditoría y particiones `OK`.
- **F — CI remoto y artifacts:** CUMPLIDO para los workflows aplicables al SHA auditado `2a2f1627170c918bf86dc59d9fa25591edf135ba`: `ledger-verify` run `46760992846` (push) y `dotnet-ci` run `46761003772` (pull request), ambos `success` (B14). `release-exe` run `46760499105` terminó `success` para el commit anterior `4cd279172579c7b0bd16ddc1218da14fec9fc521`, que actualizó catálogo; no se reactivó con `2a2f1627170c918bf86dc59d9fa25591edf135ba` porque solo cambió el ledger y el workflow filtra por `src/**`, `catalog/**` y su propio YAML. El check de catálogo/paso 9C está en `ci-report/runs/46760992846-ledger-verify/paso9c-check.txt`; checksum de doble corrida `4b5edcb4e995ecb760c72a22170932fcd663a3a623d78036ad1285d20b5d2e9c`.
- **G — higiene de entrega:** CUMPLIDO. Diff revisado y `git diff --check` limpio; protegidos sin cambios; archivos de catálogo generados por scripts oficiales. Push autorizado a la rama actual; PR #1 permanece abierto, sin merge y sin cambio de estado.

## DESVIACIONES

Ninguna respecto de K1–K6 ni de los criterios A–G.

## SUPUESTOS

Ninguno para la implementación. El resultado de los checks remotos queda sujeto únicamente a la plataforma externa GitHub Actions; runs consultados y artefactos citados en este informe.

FIN ETAPA 9C
