# Etapa 14 — BCD {current} para modo seguro y limpieza de MainViewModel

## 1. RESUMEN
En la etapa 14 el motor gana la acción `bcd` (BCD `{current}`) para el modo seguro, con una allowlist cerrada (`safeboot` → `minimal`/`network`, `safebootalternateshell` → `yes`), ejecutor con lectura previa, validación de restaurabilidad, idempotencia, `DryRun`/`Audit` sin mutar y diario `BcdUndoEntry` que revierte `PreviousValue`. `WindowsBcdAccessor` ejecuta `bcdedit` real con argumentos exactos, timeout de 30 s y salida truncada a 32 KB. `MainViewModel` cablea `IBcdAccessor` en `ActionContext` y `UndoContext`, y extrae `PrepareExecution` para eliminar la duplicación de ~45 líneas entre `SimulateAsync` y `ApplyAsync` dejada en la etapa 13. El catálogo no cambia: `repair.safe-mode` sigue `Specified` porque la capacidad completa requiere además Winlogon/Shell y `SafeMode.json`, fuera del alcance de esta etapa.

## 2. CAMBIOS POR ARCHIVO
- `src/Evo.Core/Actions/CapabilityAction.cs`: agrega `Bcd = 8` a `ActionKind` y `JsonDerivedType(typeof(BcdAction), "bcd")` al polimorfismo de `CapabilityAction`.
- `src/Evo.Core/Actions/ConcreteActions.cs`: agrega `BcdOperation { Set, Delete }` y `BcdAction { required Element, required Operation, Value, Fingerprint }` con `Kind = Bcd`.
- `src/Evo.Core/System/IBcdAccessor.cs`: nuevo interfaz `GetValue(string element)`, `SetValue(string element, string value)`, `DeleteValue(string element)` para la entrada BCD `{current}`.
- `src/Evo.Core/System/BcdPolicy.cs`: nuevo tabla compilada con `Entry = "{current}"` y `Allowed = { safeboot → minimal|network, safebootalternateshell → yes }`, con `IsElementAllowed`/`IsValueAllowed` case-insensitive.
- `src/Evo.Engine/Executors/IActionExecutor.cs` + `ActionContext`: agrega `IBcdAccessor? Bcd` nullable al contexto de ejecución.
- `src/Evo.Engine/Executors/BcdActionExecutor.cs`: nuevo ejecutor con 8 pasos (validación `BcdPolicy`, fail-closed sin accesorio, `GetValue` incluso en `DryRun`, bloqueo de valor actual no restaurable, idempotencia `Set` mismo valor / `Delete` ausente, `DryRun` con `would-set`/`would-delete`, mutación en `try/catch`, apunte `BcdUndoEntry`).
- `src/Evo.Engine/Undo/IUndoContext.cs` + `UndoContext`: agrega `IBcdAccessor? Bcd => null` por defecto en la interfaz y `bcd` opcional en el constructor de `UndoContext`.
- `src/Evo.Engine/Undo/UndoJournal.cs`: agrega `BcdUndoEntry { Element, PreviousValue, Restore = DeleteValue si null / SetValue si no }` con `DryRun → NotReversible`, sin `Bcd → Failed`, y captura de excepción como `Failed`.
- `src/Evo.Windows/WindowsBcdAccessor.cs`: nuevo accesor real que ejecuta `bcdedit.exe` en `System32`/`Sysnative`, con comandos `/enum {current}`, `/set {current} <element> <value>`, `/deletevalue {current} <element>`, parseo de salida con regex, error si código ≠ 0, timeout 30 s con `Kill(entireProcessTree: true)` y límite de salida 32 KB; inyectable con `Func<IReadOnlyList<string>, BcdProcessResult>` para tests.
- `src/Evo.Testing/FakeBcdAccessor.cs`: nuevo fake con `Seed(IDictionary)`, `Store`, `Log`, `MutationCount` y `ThrowOnSet` para pruebas del motor.
- `src/Evo.App/MainViewModel.cs`: agrega `_bcd`, parámetro `bcd` opcional en `Create`/`CreateForTest` y en el constructor privado, registra `BcdActionExecutor` en el diccionario de ejecutores, pasa `Bcd = _bcd` en `ActionContext` y `bcd: _bcd` en `UndoContext`; extrae `PrepareExecution(capability, mode)` + `PreparedExecution` record usado por `SimulateAsync` y `ApplyAsync` (refactor `3dbfd466`).
- `src/Evo.App/MainWindow.xaml.cs`: pasa `new WindowsBcdAccessor()` a `MainViewModel.Create` en producción.
- `tests/Evo.Engine.Tests/BcdActionTests.cs`: 10 pruebas (Set ausente→crea y deshace con delete, Set distinto→cambia y deshace restaurando, Set mismo valor→no muta, Delete presente→elimina y deshace reponiendo, Delete ausente→no muta, DryRun no muta, elemento no permitido falla, valor no permitido falla, valor actual no restaurable falla, mutación que lanza no apunta diario, sin accesorio fail-closed).
- `tests/Evo.Windows.Tests/WindowsBcdAccessorTests.cs`: 6 pruebas con runner inyectado (leer valor presente devuelve valor y usa `/enum {current}`, leer ausente devuelve nulo, escribir usa `/set {current} safeboot minimal`, borrar usa `/deletevalue {current} safeboot`, código ≠ 0 lanza, elemento/valor no permitido no ejecuta).
- `tests/Evo.Catalog.Tests/Wave4CatalogTests.cs`: agrega `AccionBcd_SeLeeDelCatalogoJson` que verifica que `type: bcd` se lee como `BcdAction` con `Kind`, `Element`, `Operation` y `Value`.
- `docs/adr/ADR-0006-bcd-y-modo-seguro.md`: ADR de la etapa 14 (BCD `{current}` y modo seguro, allowlist, ejecutor, diario, accesor real, wiring y deuda cerrada).
- `docs/reports/etapa14.md`: informe de la etapa 14.

## 3. EVIDENCIA DE CI
- BASE: `7a52efc3` (main, merge PR #5).
- Código final: `cf98b96d` (HEAD de `arena/5e6b0783-evo-optimizer-on`), 5 commits sobre BASE: `3dbfd466` refactor `PrepareExecution`, `fe506a60` BCD núcleo+motor, `63e5581f` `WindowsBcdAccessor`, `cf98b96d` wiring App.
- `dotnet-ci` y `ledger-verify` aún no ejecutados para `cf98b96d` (requieren push y PR).
- dotnet local no disponible en este sandbox (Debian sin SDK); validación de estructura .NET: `validate_dotnet_structure.py` OK (13 proyectos, 5 releases).
- pytest no ejecutado en este sandbox; se espera `pytest: 601+ passed` y `dotnet: 417+ passed` en Windows tras el push (cifras de la etapa 13: 417 dotnet, 601 pytest).

## 4. CIFRAS (antes/después)
| Métrica | Antes (7a52efc3) | Después (cf98b96d) |
|---|---:|---:|
| Capacidades | 144 | 144 |
| Implemented | 94 | 94 |
| Specified | 50 | 50 |
| Acciones totales | 366 | 366 |
| ActionKind valores | 0-7 | 0-8 (+Bcd) |
| Ejecutores en MainViewModel | 8 | 9 (+BcdActionExecutor) |
| Tests dotnet esperados | 417 | 433 (+10 BcdAction +6 WindowsBcd) |
| rangos-build.md | 94/50 | 94/50 |

## 5. DESVIACIONES
- El catálogo no cambia en esta etapa: `repair.safe-mode` sigue `Specified` con 0 acciones; BCD ya es expresable pero la capacidad completa requiere además Winlogon/Shell y `SafeMode.json`, que siguen NO EXPRESABLES y NO VERIFICADOS (ADR-0006 § Consecuencias).
- `WindowsBcdAccessor` resuelve `bcdedit.exe` con `ResolveSystemExecutable` que valida que la ruta quede dentro de `System32`/`Sysnative` y usa `ArgumentList` (sin shell) para evitar inyección; la salida combinada (stdout+stderr) se trunca a 32 KB.
- `BcdActionExecutor` lee el valor actual también en `DryRun`/`Audit` para detectar valor no restaurable sin mutar; la idempotencia (`Set` mismo valor, `Delete` ausente) no apunta diario.
- `BcdUndoEntry` no valida `BcdPolicy` al restaurar: el valor previo ya fue validado como restaurable antes de mutar; si el sistema cambió entre medio y el valor previo ya no es permitido, se restaura igual (el diario guarda el estado honesto).
- `UndoContext` con `bcd: null` en `DryRun` devuelve `NotReversible` sin tocar el sistema, consistente con el resto del diario.

## 6. NO VERIFICADO
NO VERIFICADO en este entorno (sin Windows): códigos de salida reales de `bcdedit /enum`, `/set` y `/deletevalue`; formato exacto de la salida de `/enum {current}` en 24H2/25H2; tiempos de ejecución de `bcdedit`; que el punto de restauración reponga BCD; comportamiento de `Winlogon\Shell` y `SafeMode.json` del pin.

## 7. PRUEBA EN VM (pendiente del usuario)
Probar solo en máquina virtual con snapshot, nunca en equipo real. Crear snapshot, abrir la ventana, elegir una capacidad de prueba con acción `bcd` (actualmente ninguna en el catálogo; usar una capacidad de test con `BcdAction safeboot=minimal`), pulsar Simular y verificar que aparece `would-set`/`would-delete` sin mutar, pulsar Aplicar y verificar que el valor cambia en `bcdedit /enum {current}`, pulsar Deshacer y verificar que vuelve al valor previo. Verificar también `safebootalternateshell=yes` y el borrado con `Delete`. No probar en equipo real.

