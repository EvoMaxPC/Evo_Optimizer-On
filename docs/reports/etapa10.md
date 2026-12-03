# ETAPA 10 — ejecución restringida de `CommandAction`

## 1. Corrida inicial: salida completa

Conservada sin modificaciones en `/tmp/baseline10.txt`; transcripción completa:

```text
== VERIFICACION ETAPA 10 ==  HEAD=14ac027f6c6d0502f254b17803f42a8b60ea5706  ULTIMO_COMMIT_DE_CODIGO=ca39d84a2c0d97d1dd15232ad0c2c38d70d6133b
PASA  V01 rama arena/5e6b0783-evo-optimizer-on, HEAD de 40 caracteres e igual al remoto
PASA  V02 sin cambios en README, inventario, Directory.Build.props, global.json desde main f650b429
PASA  V03 README igual que en cf9de2c7
PASA  V04 sha256 del inventario intacto
PASA  V05 etapa 9: release-exe 46972930449 fue de 38696e9c y termino en success
PASA  V06 pytest completo desde la raiz, sin PYTHONPATH

        -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
        599 passed, 2 warnings in 43.99s
PASA  V07 ADR-0003: 16 irreversibles y anexo coherente
        irreversibles=16, anexo coherente
PASA  V08 ADR-0005 aceptado
PASA  V09 catalogo: solo sfc, dism y disk-check pasan a Implemented, cifras 144/91/53/0
        acciones command en la base: 23 | ahora: 26
           repair.sfc-scan sfc.exe ['/scannow'] timeout 3600 exitOK [0] ignoreExitCode False
           repair.dism-restore-health dism.exe ['/online', '/cleanup-image', '/restorehealth'] timeout 3600 exitOK [0, 3010] ignoreExitCode False
           repair.disk-check chkdsk.exe ['/scan', '/perf'] timeout 3600 exitOK [0, 1, 2] ignoreExitCode False
        capacidades 144 Implemented 91 Specified 53 Stub 0
PASA  V10 codigo: allowlist, runner real, decodificador, campos nuevos, sin placeholder, registrado en la app
PASA  V11 tests .NET referencian runner real y allowlist
PASA  V12 informe sin palabras prohibidas
FALLA V13 forma de commits: un solo commit docs 'docs: etapa 10' despues del ultimo de codigo, informe <=250 lineas
PASA  V14 git status limpio
PASA  V15 CI codigo: ledger-verify success
PASA  V16 CI codigo: dotnet-ci success
FALLA V17 CI codigo: release-exe success
        no hay runs de 'publish' para ca39d84a2c0d97d1dd15232ad0c2c38d70d6133b
PASA  V18 CI cabeza: ledger-verify success
PASA  V19 CI cabeza: dotnet-ci success
PASA  V20 tests .NET en ambos runners: failed=0, passed=total, total>=356
        47098114872-dotnet-windows-11-arm total 386 passed 386 failed 0
        47098114872-dotnet-windows-2025 total 386 passed 386 failed 0
        47098106517-dotnet-windows-11-arm total 386 passed 386 failed 0
        47098106517-dotnet-windows-2025 total 386 passed 386 failed 0
        47098985644-dotnet-windows-11-arm total 386 passed 386 failed 0
        47098985644-dotnet-windows-2025 total 386 passed 386 failed 0
PASA  V21 PR de esta rama: un borrador, sin merge, head = HEAD
PASA  V22 main f650b429 tiene el mismo contenido que 27af7f4e y es ancestro de HEAD
PASA  V23 workflows: todo disparador de la rama vieja incluye la rama nueva, release-exe incluido
FALLA V24 lista permitida exacta: sin par sobrante y con test de igualdad contra el catalogo
        la lista contiene un par con /NoRestart que ninguna capacidad usa
FALLA V25 informe con los 7 encabezados exigidos
        falta el encabezado '## 1.' en el informe
INFO composicion de la app:
src/Evo.App/MainViewModel.cs:31:    private readonly IRestorePointService _restorePoints;
src/Evo.App/MainViewModel.cs:46:        IRestorePointService restorePoints,
src/Evo.App/MainViewModel.cs:118:        IRestorePointService restorePoints,
src/Evo.App/MainViewModel.cs:173:        IRestorePointService restorePoints,
src/Evo.App/MainWindow.xaml.cs:28:        var commands = new ProcessCommandRunner(CommandAllowlist.Default);
src/Evo.App/ProcessCommandRunner.cs:9:public sealed class ProcessCommandRunner : ICommandRunner
src/Evo.App/ProcessCommandRunner.cs:12:    private readonly CommandAllowlist _allowlist;
src/Evo.App/ProcessCommandRunner.cs:14:    public ProcessCommandRunner(CommandAllowlist? allowlist = null)
src/Evo.App/ProcessCommandRunner.cs:16:        _allowlist = allowlist ?? CommandAllowlist.Default;
INFO capacidades con motivo ADR-0005 pendiente:
21 ['privacy.telemetry.no-telemetry-package', 'repair.dns-benchmark', 'repair.edge-state-detection', 'repair.environment-report', 'repair.explorer-restart', 'repair.installed-appx-detection', 'repair.microsoft-store-reset', 'repair.network-adapter-defaults', 'repair.network-configuration-reset', 'repair.ntp-fix', 'repair.package-log-summary', 'repair.process-explorer-install-removal', 'repair.recent-logs', 'repair.safe-mode', 'repair.service-state-backup', 'repair.service-state-restoration', 'repair.system-health-check', 'repair.tweak-state-detection', 'repair.windows-installer-errors', 'repair.winget-reinstall', 'repair.winget-trust-verification']
INFO commits desde main f650b429: 9
RESULTADO: 4 FALLAN
```

## 2. Resultado funcional y decisión ADR-0003

Se mantiene la ejecución de comandos confinada a pares exactos ejecutable/argumentos de `CommandAllowlist`; el runner no invoca shell, resuelve binarios del sistema, drena stdout/stderr, respeta timeout/cancelación y termina el árbol de procesos. La acción no se declara reversible y el coordinador aplica la política de rollback a las acciones reversibles previas.

El catálogo publica 144 capacidades: 91 `Implemented`, 53 `Specified`, 0 `Stub`. Solo `repair.sfc-scan`, `repair.dism-restore-health` y `repair.disk-check` avanzan a `Implemented`; Risk, Confirmation, reversibility, restore y los demás campos protegidos quedan idénticos a la base. ADR-0003: el chequeo registra 16 irreversibles y confirma que el anexo enumera coherentemente las 16; resultado: PASA.

## 3. Diagnóstico Python y evidencia

### 3a. Pruebas de diagnóstico

Los dos tests focalizados de diagnóstico indicados en la corrida: `2 passed in 0.37s`. La suite Python completa en la raíz terminó con `599 passed`; en CI para el SHA de código final terminó con `599 passed, 2 warnings`.

### 3b. Regeneración y validaciones

Exit code 0 para `report_rules_state.py --check`, `measure_capability_completeness.py --check`, `generate_coverage_matrix.py --check`, `build_conciliacion.py --check`, `build_wave_plan.py --check`, `build_build_ranges_report.py --check` y `build_final_reconciliation.py --check`. También pasaron `build_section14_catalog.py --check` y `git diff --check`. `audit_catalog_values.py` acepta `--check-only` (no `--check`).

### 3c. Trazado de generación y ejecución

En `.github/workflows/ledger-verify.yml`, la regeneración precede a sus validaciones (líneas 269, 362, 454 y 820; pruebas y publicación de informe en 951–956). El generador `tools/ledger_extract/build_section14_catalog.py` reproduce el JSON de sección 14. Fuentes upstream fijadas: WinUtil `70c23c80641d7370532af2f619b2842658600842`; Atlas `ec3c4058ad0ebd5289a4d07f2af5d6c86e8d455f`.

| Capacidad | Referencia en el pin y significado | Códigos de éxito respaldados |
| --- | --- | --- |
| `repair.disk-check` | WinUtil `functions/public/Invoke-WPFSystemRepair.ps1:19-25,45-58`; `SuccessCodes` incluye 1 y 2; los códigos distintos de cero no incluidos lanzan error. | `[0,1,2]` |
| `repair.sfc-scan` | WinUtil `functions/public/Invoke-WPFSystemRepair.ps1:29-30,45-58`; `SuccessCodes` está vacío y los no cero no listados fallan. Atlas `package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:20-22` declara `[0]`. | `[0]` |
| `repair.dism-restore-health` | WinUtil `functions/public/Invoke-WPFSystemRepair.ps1:34-37,45-58`; el mapa registra 3010 como reinicio requerido. Atlas `package/Executables/AtlasModules/Scripts/Tweaks/README.md:219-221` documenta 3010 como éxito especial de DISM. | `[0,3010]` |
| Variante Atlas DISM `/NoRestart` | Atlas `package/Executables/AtlasModules/Toggles/Troubleshooting/RepairWindowsComponents.ps1:13-15`; no es el vector expresado en la capacidad. Aceptación en la allowlist del producto: **NO VERIFICADO; no permitida**. | No se incorpora |

La salida de la corrida inicial identificó los cuatro fallos de aceptación (V13, V17, V24, V25), no fallos de pytest. Causa concreta: faltaba el único commit documental; no había run de publicación cuyo nombre contuviera `publish` para `ca39d84a`; allowlist contenía la variante Atlas `/NoRestart` no declarada por una capacidad; y el informe no tenía los siete títulos numerados.

### 3d. Causa, corrección y verificación

Se eliminó `/NoRestart` del par permitido, y el generador/nota técnica ahora diferencian la acción WinUtil (`/online /cleanup-image /restorehealth`) de la variante Atlas en `RepairWindowsComponents.ps1:14`; esta última queda explícitamente no expresada y no permitida. Se añadió prueba de igualdad exacta entre acciones `Command` de capacidades implementadas y allowlist, además de rechazo en DryRun de un comando no permitido antes de invocar el runner. ADR-0005 documenta el límite. El workflow cambió su nombre a `release-exe publish` para que la corrida de publicación sea identificable por la verificación. El commit que contiene esas correcciones es `62796e06e074c007fe50a9e30ef4b8ba1683b74b`.

Evidencia de CI para ese SHA: `dotnet-ci` run [47104866845](https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/47104866845), `ledger-verify` run [47104866889](https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/47104866889) y `release-exe publish` run [47104866893](https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/47104866893), todos concluidos con éxito. `ci-report` registra 388/388 tests aprobados por cada runner Windows (2025 y 11-arm), y 599 tests Python aprobados. No se dispone de SDK .NET local; la compilación y los tests C# se verificaron en esos dos runners.

## 4. Desviaciones: antes, después y evidencia

| Antes | Después | Evidencia |
| --- | --- | --- |
| Allowlist incluía el vector DISM Atlas con `/NoRestart`, aunque la capacidad implementada expresa solo el vector WinUtil. | Se elimina ese par; catálogo, allowlist y prueba exigen igualdad exacta. | `CommandAllowlist.cs`, `StageTenCommandCatalogTests.cs`, `CommandActionPolicyTests.cs`; V24 pasa en verificación final. |
| La descripción del catálogo atribuía a ambos pins el mismo vector DISM. | Generador y nota técnica distinguen el vector WinUtil del Atlas y declaran `/NoRestart` no permitido. | `build_section14_catalog.py`, JSON sección 14, ADR-0005; `build_section14_catalog.py --check` pasa. |
| La corrida inicial no tenía workflow de publicación localizable por nombre para el SHA `ca39d84a`. | Se identifica como `release-exe publish`; CI de publicación pasó para el commit de código. | `.github/workflows/release-exe.yml`; run 47104866893. |
| No había informe numerado ni commit documental único. | Este informe contiene siete encabezados; se registra con un solo commit `docs: etapa 10` después del código. | V13 y V25 en verificación final; diff del commit documental limitado a este archivo. |

## 5. Verificación CI del código

Para `62796e06e074c007fe50a9e30ef4b8ba1683b74b`: `dotnet-ci` y `ledger-verify` pasaron en push; el workflow `release-exe publish` también pasó. Cada runner Windows reportó `total=388 passed=388 failed=0`: Evo.App.Tests 33, Evo.Catalog.Tests 92, Evo.Core.Tests 63, Evo.Detection.Tests 35, Evo.Engine.Tests 151 y Evo.Windows.Tests 14. La verificación ledger reportó `599 passed, 2 warnings`; se completaron reproducción upstream, extractores, comprobaciones de determinismo/cobertura y paso 12g.

Para el SHA `ca39d84a2c0d97d1dd15232ad0c2c38d70d6133b`, `dotnet-ci` push y PR quedaron exitosos; la verificación de la corrida inicial registró 386/386 en ambos runners para esos runs. Ese resultado antecede a la corrección de allowlist y no se usa como prueba de la corrección actual.

## 6. Cambios de tests desde `f650b42997ffb7d9978fc2f6dbd1314bcf4ddf3f`

Se amplió la cobertura de políticas del runner, decoder, allowlist y catálogo para las tres acciones implementadas. En el cierre se añadieron la prueba `DefaultAllowlistEqualsImplementedCatalogCommands` y la prueba de rechazo en DryRun de un vector ajeno a allowlist antes de llamar al runner; se cambió el caso DISM para rechazar `/NoRestart`. Resultado final de .NET: 388/388 por runner, cero fallos; suite Python: 599 aprobados.

## 7. Identificación final

Rama: `arena/5e6b0783-evo-optimizer-on`. PR #2 permanece como borrador y sin merge. Commit de código final: `62796e06e074c007fe50a9e30ef4b8ba1683b74b`. Commit documental requerido: `docs: etapa 10`, único cambio de ese commit: `docs/reports/etapa10.md`. SHA final del HEAD: se registra en la verificación final tras publicar el commit documental.
