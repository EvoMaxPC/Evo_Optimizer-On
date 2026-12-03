# Etapa 10 — ejecución restringida de `CommandAction`

**Rama:** `arena/5e6b0783-evo-optimizer-on`  
**Commit de código verificado:** `ca39d84a2c0d97d1dd15232ad0c2c38d70d6133b`  
**PR:** [#2](https://github.com/EvoMaxPC/Evo_Optimizer-On/pull/2)

## Resultado

La etapa añade ejecución de `CommandAction` bajo una política cerrada: nombre del ejecutable y vector completo de argumentos deben coincidir exactamente con una allowlist compilada e inmutable. La aplicación no usa shell para formar el comando. El runner Windows resuelve ejecutables del sistema desde `System32`/`Sysnative`, drena ambas salidas, limita su tamaño, decodifica BOM y finaliza proceso y descendientes al cancelar o exceder el timeout. Un comando no se presenta como reversible; si falla, el coordinador puede deshacer acciones reversibles anteriores.

El catálogo de sección 14 publica como implementados `repair.disk-check`, `repair.sfc-scan` y `repair.dism-restore-health`. CHKDSK usa `chkdsk.exe /scan /perf` con salidas aceptadas `[0,1,2]`; SFC usa `sfc.exe /scannow` con `[0]`; DISM usa `dism.exe /online /cleanup-image /restorehealth` con `[0,3010]`. Los tres rechazan códigos no declarados y tienen timeout de 3600 segundos.

## Resolución de la variante Atlas

El pin de Atlas invoca DISM agregando `/NoRestart`, mientras que la acción canónica del catálogo corresponde al vector de WinUtil sin esa opción. Se admiten ahora ambos vectores como **dos pares exactos distintos** en la allowlist. No se abre una regla de prefijo ni se relajan orden o capitalización; el catálogo mantiene el vector canónico de WinUtil. La prueba de allowlist verifica ambos pares y ADR-0005 documenta la decisión.

## Verificación CI

El workflow de PR [47098114872](https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/47098114872) completó correctamente en los dos runners Windows, incluyendo `restore`, `build` y `test`. Cada runner reportó **386/386 pruebas aprobadas**:

| Proyecto | Pruebas aprobadas por runner |
|---|---:|
| Evo.App.Tests | 33 |
| Evo.Catalog.Tests | 91 |
| Evo.Core.Tests | 63 |
| Evo.Detection.Tests | 35 |
| Evo.Engine.Tests | 150 |
| Evo.Windows.Tests | 14 |
| **Total por runner** | **386** |

También terminó con éxito el workflow de push [47098106517](https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/47098106517), con los mismos 386 tests aprobados en ambos runners. `ledger-verify` [47098106650](https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/47098106650) finalizó correctamente: suite Python **599 passed**, reproducción de upstream en los SHAs fijados, comprobaciones de determinismo/cobertura de extractores, generación de catálogos y paso 12g. El workflow `release-exe` [47098106437](https://github.com/EvoMaxPC/Evo_Optimizer-On/actions/runs/47098106437) también pasó.

La prueba de cancelación usa un proceso Windows de larga duración (`cmd.exe`/`ping`) y una cancelación explícita; dejó de depender de PowerShell. La prueba y el resto de .NET quedaron comprobados por ambos jobs del PR y del push.

## Límites

- La allowlist valida pares exactos; cualquier otro argumento, ruta de ejecutable o vector no declarado se rechaza.
- La acción de comando se mantiene no reversible; timeout/cancelación detienen el proceso y provocan rollback de las acciones reversibles previas, no una supuesta reversión del comando.
