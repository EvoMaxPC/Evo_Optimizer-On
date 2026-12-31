# Motor pendiente: piezas que faltan para las capacidades Specified

Tarea P28-01. Clasificación de las 188 capacidades con `state=Specified` según la pieza del motor que les falta. Fuentes: `src/Evo.Core`, `src/Evo.Engine`, `src/Evo.Windows`, `src/Evo.App`, `src/Evo.Detection` y `CommandAllowlist.Default`, más los campos `description`, `technicalNote` y `provenance` de cada capacidad.

## Resumen

- Capacidades Specified clasificadas: 188 de 188.
- Con pieza principal asignada: 184. NO VERIFICADO: 4.
- Cada capacidad tiene una pieza principal y ninguna, una o varias secundarias (`-` = ninguna).
- Las 167 capacidades sin acciones declaradas se clasifican por su texto. Las 21 con acciones se clasifican por el efecto que su texto dice que falta (muchas son R1: el pin hace algo más que lo declarado).

## Piezas

| Código | Pieza | Capacidades (principal) |
|---|---|---|
| S | Scripts o funciones de módulo del pin (sin tipo de acción genérico) | 32 |
| K | Gestor de paquetes y aplicaciones (winget, Chocolatey, AppX, Store, paquetes CBS) | 31 |
| I | Instalación del sistema, ISO y orquestación de fases | 22 |
| Z | Sesión y estado persistente (diario de deshacer en disco, pausar/reanudar, copias) | 17 |
| D | Diagnóstico e informes de solo lectura | 16 |
| P | Procesos, memoria y detección de juego | 14 |
| X | Comandos fuera de CommandAllowlist (o ya permitidos sin acción declarada) | 9 |
| E | Energía (powercfg y planes de energía) | 9 |
| A | Catálogo: acción ya soportada por el motor, falta declararla | 7 |
| T | Tareas programadas reales (ITaskAccessor) | 6 |
| N | Red (adaptadores, DNS, IPv6, Teredo, uso compartido) | 5 |
| H | Abrir paneles o páginas del sistema | 5 |
| M | Mitigaciones y VBS (ProcessMitigation, bcdedit nx) | 5 |
| Q | Elevación y broker de TrustedInstaller | 3 |
| V | Valores calculados en ejecución (p. ej. según la RAM) | 2 |
| R | Punto de restauración como acción | 1 |
| V | Valores calculados en ejecución (p. ej. según la RAM) | 2 |
| R | Punto de restauración como acción | 1 |
| NV | NO VERIFICADO (sin datos suficientes) | 4 |

## Orden propuesto de implementación

Orden por número de capacidades que cada pieza desbloquea como pieza principal. Es un criterio de conteo: no tiene en cuenta dependencias entre piezas ni el coste de cada una.

1. **S** — Scripts o funciones de módulo del pin (sin tipo de acción genérico): 32 capacidades.
2. **K** — Gestor de paquetes y aplicaciones (winget, Chocolatey, AppX, Store, paquetes CBS): 31 capacidades.
3. **I** — Instalación del sistema, ISO y orquestación de fases: 22 capacidades.
4. **Z** — Sesión y estado persistente (diario de deshacer en disco, pausar/reanudar, copias): 17 capacidades.
5. **D** — Diagnóstico e informes de solo lectura: 16 capacidades.
6. **P** — Procesos, memoria y detección de juego: 14 capacidades.
7. **X** — Comandos fuera de CommandAllowlist (o ya permitidos sin acción declarada): 9 capacidades.
8. **E** — Energía (powercfg y planes de energía): 9 capacidades.
9. **A** — Catálogo: acción ya soportada por el motor, falta declararla: 7 capacidades.
10. **T** — Tareas programadas reales (ITaskAccessor): 6 capacidades.
11. **N** — Red (adaptadores, DNS, IPv6, Teredo, uso compartido): 5 capacidades.
12. **H** — Abrir paneles o páginas del sistema: 5 capacidades.
13. **M** — Mitigaciones y VBS (ProcessMitigation, bcdedit nx): 5 capacidades.
14. **Q** — Elevación y broker de TrustedInstaller: 3 capacidades.
15. **V** — Valores calculados en ejecución (p. ej. según la RAM): 2 capacidades.
16. **R** — Punto de restauración como acción: 1 capacidades.

Observaciones:
- **A** (7) no necesita código: basta con declarar la acción en el catálogo. Conviene hacerla primero aunque su conteo sea bajo.
- **I** (22) depende de K, S, X y E. Por eso, en la práctica, va al final aunque su conteo sea alto.
- **X** tiene 4 capacidades cuyos comandos ya están en `CommandAllowlist.Default`; faltan la acción declarada y su inversa.

## Interfaces y archivos de src/ por pieza

### S — Scripts o funciones de módulo del pin (sin tipo de acción genérico)

Nuevo tipo de acción en `src/Evo.Core/Actions/CapabilityAction.cs` (JsonDerivedType + ActionKind) y `ConcreteActions.cs`; ejecutor nuevo en `src/Evo.Engine/Executors/` que implemente `IActionExecutor.cs`; registro en `src/Evo.App/MainViewModel.cs` (lista de ejecutores en `Create`); comandos permitidos en `src/Evo.Core/Actions/CommandAllowlist.cs`; deshacer en `src/Evo.Engine/Undo/UndoJournal.cs` e `IUndoContext.cs`; validación en `src/Evo.Catalog/CatalogValidator.cs`.

### K — Gestor de paquetes y aplicaciones (winget, Chocolatey, AppX, Store, paquetes CBS)

Interfaz nueva `IPackageAccessor` en `src/Evo.Core/System/`; implementación en `src/Evo.Windows/` (junto a `WindowsAccessors.cs`); tipo de acción `Package` en `CapabilityAction.cs`; ejecutor en `src/Evo.Engine/Executors/`; registro en `MainViewModel.cs`; entradas winget/choco en `CommandAllowlist.cs` (hoy solo hay AppX fijos).

### I — Instalación del sistema, ISO y orquestación de fases

`src/Evo.Engine/EngineCoordinator.cs` (fases) y un módulo de instalación nuevo fuera del motor de capacidades; `MainViewModel.cs`. Depende de K, S, X y E. Fuera del alcance actual del motor.

### Z — Sesión y estado persistente (diario de deshacer en disco, pausar/reanudar, copias)

`src/Evo.Engine/Undo/UndoJournal.cs` (serialización a disco) e `IUndoContext.cs`; almacén nuevo `ISessionStateStore` en `src/Evo.Core/`; `MainViewModel.cs` (`_journals` vive en memoria).

### D — Diagnóstico e informes de solo lectura

`src/Evo.Detection/WindowsDetector.cs` o un servicio de lectura nuevo; tipo de acción de solo lectura en `CapabilityAction.cs`; lectores existentes `IRegistryAccessor` e `IServiceAccessor` en `src/Evo.Core/System/`; vista en `src/Evo.App/`.

### P — Procesos, memoria y detección de juego

`src/Evo.Core/System/IProcessAccessor.cs` (hoy solo `IsRunning`, `TerminateProcess`, `StartProcess`: faltan enumeración y memoria por proceso); `src/Evo.Windows/WindowsProcessAccessor.cs`; servicio nuevo de detección de juego y registro de FPS.

### X — Comandos fuera de CommandAllowlist (o ya permitidos sin acción declarada)

`src/Evo.Core/Actions/CommandAllowlist.cs` (entradas nuevas, revisadas una a una); `src/Evo.Engine/Executors/CommandActionExecutor.cs`; `src/Evo.Core/System/ICommandRunner.cs`. Ojo: sfc, DISM /RestoreHealth y w32tm ya están en la lista; ahí falta la acción declarada y su inversa.

### E — Energía (powercfg y planes de energía)

Tipo de acción nuevo en `CapabilityAction.cs` y `ConcreteActions.cs`; interfaz `IPowerAccessor` en `src/Evo.Core/System/` (modelo: `BcdPolicy.cs` e `IBcdAccessor.cs`); implementación en `src/Evo.Windows/` (modelo: `WindowsBcdAccessor.cs`); ejecutor, registro en `MainViewModel.cs` y deshacer en `UndoJournal.cs`.

### A — Catálogo: acción ya soportada por el motor, falta declararla

Ningún archivo de `src/`. Solo JSON de `catalog/capabilities/` regenerado desde sus builders, y `src/Evo.Catalog/CatalogValidator.cs` para validar. Es la pieza más barata.

### T — Tareas programadas reales (ITaskAccessor)

`src/Evo.Windows/UnavailableTaskAccessor.cs` (lanza NotSupportedException) → implementación nueva; `src/Evo.Windows/WindowsAccessors.cs` (`CreateReal`); `src/Evo.App/MainViewModel.cs` (`PrepareExecution` rechaza TaskAction y dos `new UnavailableTaskAccessor()`); `src/Evo.Engine/Executors/TaskActionExecutor.cs` y `TaskCreateExecutor.cs`; `src/Evo.Core/System/ITaskAccessor.cs`.

### N — Red (adaptadores, DNS, IPv6, Teredo, uso compartido)

Interfaz `INetworkAccessor` nueva en `src/Evo.Core/System/`; implementación en `src/Evo.Windows/`; tipo de acción nuevo en `CapabilityAction.cs`; ejecutor y registro en `MainViewModel.cs`. Alternativa: entradas netsh en `CommandAllowlist.cs`.

### H — Abrir paneles o páginas del sistema

`src/Evo.Core/System/ShellPolicy.cs` (hoy solo ShellRefresh y ExplorerRefresh); `src/Evo.Core/System/IShellAccessor.cs`; `src/Evo.Windows/WindowsShellAccessor.cs`; `src/Evo.Engine/Executors/ShellActionExecutor.cs`.

### M — Mitigaciones y VBS (ProcessMitigation, bcdedit nx)

Tipo de acción nuevo en `CapabilityAction.cs`; interfaz `IMitigationAccessor` en `src/Evo.Core/System/`; implementación en `src/Evo.Windows/`; `src/Evo.Core/System/BcdPolicy.cs` (la entrada nx no está permitida); ejecutor; `UndoJournal.cs`.

### Q — Elevación y broker de TrustedInstaller

`src/Evo.App/ProcessCommandRunner.cs` y `src/Evo.Core/System/ICommandRunner.cs`; broker nuevo en `src/Evo.Windows/`; confirmación en `EngineCoordinator.cs`. No hay ningún broker hoy.

### V — Valores calculados en ejecución (p. ej. según la RAM)

`src/Evo.Core/Actions/ConcreteActions.cs` (RegistryAction tiene `Value` fijo) y `src/Evo.Engine/Executors/RegistryActionExecutor.cs` (lo escribe tal cual); accesor de RAM nuevo (`ISystemEnvironment` no expone memoria).

### R — Punto de restauración como acción

`src/Evo.Core/Restore/IRestorePointService.cs` y `src/Evo.Windows/WindowsRestorePointService.cs` ya existen; falta tipo de acción `RestorePoint` en `CapabilityAction.cs` y su ejecutor; `MainViewModel.cs` ya recibe `_restorePoints`.

### V — Valores calculados en ejecución (p. ej. según la RAM)

`src/Evo.Core/Actions/ConcreteActions.cs` (RegistryAction tiene `Value` fijo) y `src/Evo.Engine/Executors/RegistryActionExecutor.cs` (lo escribe tal cual); accesor de RAM nuevo (`ISystemEnvironment` no expone memoria).

### R — Punto de restauración como acción

`src/Evo.Core/Restore/IRestorePointService.cs` y `src/Evo.Windows/WindowsRestorePointService.cs` ya existen; falta tipo de acción `RestorePoint` en `CapabilityAction.cs` y su ejecutor; `MainViewModel.cs` ya recibe `_restorePoints`.

## Tabla por capacidad

| id | sección | pieza principal | secundarias | evidencia |
|---|---|---|---|---|
| `explorer.recent-items.disable` | 10 | A | S | Las 9 acciones de registro ya existen; la página oculta es directiva SettingsPageVisibility (registro) |
| `ui.context-menu.classic` | 10 | A | S | Clave CLSID en registro; la variante WinUtil necesita registryCreateKey (existe) |
| `network.dns.servers` | 11 | N | S | Cambia DNS con Set-DnsClientServerAddress y DoH; no hay acción de red |
| `network.file-sharing` | 11 | N | S | Modifica bindings de adaptadores y reglas de firewall (FileSharing.ps1) |
| `network.ipv6.disable` | 11 | N | A | Ejecuta Disable-NetAdapterBinding; DisabledComponents sí es registro |
| `network.panel.connections` | 11 | H | — | Solo abre ncpa.cpl; no modifica nada |
| `network.ssh-server.enable` | 11 | K | N | Instala la capacidad OpenSSH.Server y abre el puerto 22 |
| `network.teredo.disable` | 11 | N | A | netsh interface teredo set state; el estado Teredo no tiene inversa por registro |
| `services.atlas.cbs-repair-source-policy` | 12 | S | A | Función Remove-AtlasCbsRepairSourcePolicy del módulo CbsPackages.ps1 |
| `updates.cbs-repair-source` | 12 | X | D | DISM /RestoreHealth y sfc /scannow ya están en la lista; falta acción declarada y reversibilidad |
| `updates.feature-install` | 12 | X | K | Instalación de características por DISM/comando (WPFFeatureInstall); DISM no está en la lista |
| `updates.system-restore-point.create` | 12 | R | — | Checkpoint-Computer; el motor tiene IRestorePointService pero no hay acción de punto de restauración |
| `updates.windows-preparation` | 12 | S | I | Update-Windows.ps1 actualiza Windows y Store y puede cambiar de versión |
| `updates.windows-update.mode-tasks-and-files` | 12 | T | S | Deshabilita tareas UpdateOrchestrator con Disable-ScheduledTask (ToggleWindowsUpdates.ps1) |
| `updates.windows-update.reset-tasks-and-files` | 12 | S | X | Renombra SoftwareDistribution y Catroot2 y restablece permisos (Invoke-WPFFixesUpdate.ps1) |
| `security.adobe-url-blocklist.enable` | 13 | S | N | Descarga la lista de un repositorio externo con Invoke-RestMethod |
| `security.bitlocker.disable` | 13 | S | — | InvokeScript con Get-BitLockerVolume y Disable-BitLocker; deshace con Enable-BitLocker |
| `security.defender.disable` | 13 | K | T | Instala el paquete CBS NoDefender y crea una tarea de arranque para MDCoreSvc |
| `security.defender.enable` | 13 | K | T | Quita el paquete NoDefender y restaura MDCoreSvc (Defender.ps1:263) |
| `security.mitigations.enable` | 13 | M | A | Set-ProcessMitigation, bcdedit nx y binario MitigationOptions; el registro sí es expresable |
| `security.mitigations.windows-default` | 13 | M | A | Restablece mitigaciones con ProcessMitigation y borra MitigationOptions |
| `security.panel.firewall.open` | 13 | H | — | Abre firewall.cpl (panel heredado); no cambia valores |
| `security.panel.security-maintenance.open` | 13 | H | — | Abre wscui.cpl (panel heredado); no cambia valores |
| `security.recovery.safe-mode` | 13 | S | A | Modo seguro con script y valor Shell de inicio de sesión; BCD safeboot ya permitido |
| `security.vbs.disable` | 13 | M | S | MachineAction Set-AtlasVbsState: valores de virtualización y cambios BCD |
| `security.vbs.enable` | 13 | M | S | Operación inversa de security.vbs.disable (VbsState.psd1:16) |
| `security.windows-security.configuration` | 13 | NV | — | El texto dice que no hay ajuste concreto; la búsqueda en el pin no encontró definición |
| `privacy.telemetry.no-telemetry-package` | 14 | K | S | Añade o retira el paquete CBS de telemetría (TelemetryComponents.ps1) |
| `repair.dns-benchmark` | 14 | D | N | Mide latencia TCP del puerto 53; no cambia la red |
| `repair.edge-state-detection` | 14 | K | D | Instala WebView2 y Edge con Remove-Edge.ps1 (-InstallWebView, -InstallEdge) |
| `repair.environment-report` | 14 | D | — | Get-WinUtilEnvironmentReport: solo recoge datos del entorno |
| `repair.installed-appx-detection` | 14 | D | K | Lista paquetes AppX instalados para todos los usuarios |
| `repair.network-adapter-defaults` | 14 | N | S | Restablece adaptadores a modo Atlas o Windows (Set-AtlasNetworkDefaults) |
| `repair.package-log-summary` | 14 | D | K | Resume paquetes instalados y su origen (Get-WinUtilPackageLogSummary) |
| `repair.process-explorer-install-removal` | 14 | K | P | Instala o retira el paquete de Process Explorer |
| `repair.recent-logs` | 14 | D | Z | Concatena registros de sesión; solo lectura |
| `repair.safe-mode` | 14 | S | A | Toggle SafeMode.ps1 despacha Scripts/Operations/SafeMode.ps1; BCD safeboot ya permitido |
| `repair.service-state-backup` | 14 | Z | D | Guarda el estado de servicios en un archivo (Export-AtlasServicesBackup) |
| `repair.service-state-restoration` | 14 | Z | A | Restaura servicios y aplica copias; ServiceAction existe, falta el estado guardado |
| `repair.system-health-check` | 14 | D | I | Genera informe de salud y detecta diferencias con el estado documentado |
| `repair.tweak-state-detection` | 14 | D | — | Get-WinUtilTweaksStateReport: solo detecta el estado |
| `repair.windows-installer-errors` | 14 | S | D | Cambia ACL de la carpeta temporal (Permissions.ps1:65); no hay acción de ACL |
| `repair.winget-reinstall` | 14 | K | S | Install-WinUtilWinget -Force instala el proveedor y el módulo |
| `repair.winget-trust-verification` | 14 | D | K | Verifica la fuente confiable de winget (Test-TrustedWinget.ps1) |
| `apps.appx.install` | 15 | K | — | Instala paquetes AppX desde manifiesto o Store |
| `apps.appx.package-management` | 15 | K | — | Quita paquetes AppX del usuario actual |
| `apps.appx.provisioned-remove` | 15 | K | — | Quita el paquete AppX provisionado |
| `apps.appx.remove` | 15 | K | — | Elimina paquetes AppX para todos los usuarios |
| `apps.catalog` | 15 | K | — | Catálogo de aplicaciones (applications.json) para instalar |
| `apps.catalog.categories` | 15 | K | — | Filtra el catálogo por categoría |
| `apps.catalog.search` | 15 | K | — | Busca en el catálogo de aplicaciones |
| `apps.choco.install` | 15 | K | — | Instala o actualiza con Chocolatey |
| `apps.copilot.install` | 15 | K | — | Instala Microsoft Copilot |
| `apps.edge.manage` | 15 | K | — | Instala o quita Edge con asistente interactivo |
| `apps.librewolf.init-user` | 15 | S | — | Inicializa la configuración de usuario de LibreWolf (script) |
| `apps.microsoft-store.restore` | 15 | K | — | Registra Microsoft Store y lo instala si no está sano |
| `apps.openshell.install` | 15 | K | S | Instala Open-Shell y reinicia el Explorador |
| `apps.openshell.theme` | 15 | K | S | Aplica el preajuste de Open-Shell |
| `apps.picker` | 15 | K | — | Abre el selector de software para instalar con WinGet |
| `apps.selection.import-export` | 15 | Z | K | Importa o exporta selección en JSON |
| `apps.toolbox.install` | 15 | K | — | Instala la caja de herramientas |
| `apps.uninstall` | 15 | K | — | Desinstala las aplicaciones seleccionadas |
| `apps.update` | 15 | K | — | Actualiza aplicaciones seleccionadas |
| `apps.update-all` | 15 | K | — | Actualiza todas las aplicaciones con el gestor configurado |
| `apps.winget.install` | 15 | K | — | Instala o actualiza con WinGet |
| `component.servicing` | 16 | X | S | Repara el almacén de componentes con DISM (comandos ya en la lista) |
| `config.import-export` | 16 | Z | — | Guarda o restaura la selección de ajustes en archivo |
| `detection.drift-detection` | 16 | D | Z | Detecta ajustes revertidos fuera de la herramienta; necesita el estado aplicado |
| `health.check` | 16 | D | — | Verifica el estado general del sistema instalado |
| `install.ame-wizard` | 16 | I | K | Asistente de instalación inicial del sistema |
| `install.build.pipeline` | 16 | I | S | Combina módulos y funciones en un único script |
| `install.phase.appx-support` | 16 | I | K | Fase de instalación: soporte para paquetes |
| `install.phase.choices` | 16 | I | — | Fase de instalación: opciones del usuario |
| `install.phase.components` | 16 | I | K | Fase de instalación: componentes del sistema |
| `install.phase.environment` | 16 | I | — | Fase de instalación: entorno base |
| `install.phase.features` | 16 | I | X | Fase de instalación: características (DISM) |
| `install.phase.services` | 16 | I | A | Fase de instalación: servicios; ServiceAction ya existe |
| `install.phase.shell-refresh` | 16 | I | A | Fase de instalación: refresco del shell; ShellRefresh ya permitido |
| `install.phase.software` | 16 | I | K | Fase de instalación: programas adicionales |
| `install.phase.tweaks` | 16 | I | S | Fase de instalación: ajustes de comportamiento y apariencia |
| `install.pre-install` | 16 | I | — | Prepara el entorno antes de la instalación |
| `iso.create` | 16 | I | — | Genera una imagen ISO personalizada |
| `iso.inject` | 16 | I | — | Inyecta ajustes y controladores en una ISO |
| `manager.playbook` | 16 | I | — | Orquesta la instalación con libro de pasos (docs/package-format) |
| `operations.log` | 16 | Z | D | Registra progreso y resultados de cada operación (diario) |
| `package.verification` | 16 | K | — | Comprueba la integridad de los paquetes a instalar |
| `powershell.module-initialization` | 16 | S | — | Prepara módulos de PowerShell necesarios |
| `presets.apply` | 16 | I | Z | Aplica un conjunto de ajustes predefinido |
| `session.plan` | 16 | Z | S | Define y ejecuta el plan de la sesión; EngineCoordinator ya planifica |
| `state.persistence` | 16 | Z | — | Guarda y restaura el estado de la instalación |
| `system.error-handling` | 16 | D | Z | Captura y notifica errores de ejecución |
| `system.undo` | 16 | Z | A | Deshacer: UndoJournal ya existe; falta persistencia entre sesiones |
| `system.upgrade` | 16 | I | K | Actualiza el sistema a una versión más reciente |
| `tasks.background` | 16 | NV | — | Solo consta concurrencia de hilos; el motor ya usa Task.Run y no hay criterio de control en el catálogo |
| `trustedinstaller.broker` | 16 | Q | S | Delega operaciones con privilegios elevados (broker de TrustedInstaller) |
| `ui.initialization` | 16 | NV | — | La interfaz ya existe en Evo.App; la capacidad no tiene acciones ni criterio propio |
| `users.initialize` | 16 | I | S | Crea y configura cuentas de usuario iniciales |
| `windows.transition` | 16 | I | — | Migra la configuración durante la instalación |
| `evo.automation` | 17 | Z | S | Secuencias de optimización con confirmación única; falta planificador de sesión |
| `evo.changes.detect` | 17 | D | Z | Detecta cambios hechos fuera del programa; necesita el estado aplicado |
| `evo.compatibility.versions` | 17 | D | — | Filtra por build; IsBuildCompatible ya existe en la app |
| `evo.controls.individual` | 17 | NV | — | Apply/Undo por capacidad ya existe en Evo.App; no hay datos para asignar otra pieza |
| `evo.diagnostics.install` | 17 | D | X | Valida la instalación y repara inconsistencias |
| `evo.environment.report` | 17 | D | — | Informe del entorno actual para diagnóstico |
| `evo.install.options` | 17 | I | — | Elegir componentes y ajustes durante la instalación |
| `evo.iso.install` | 17 | I | — | Prepara o valida una ISO de Windows |
| `evo.privilege.control` | 17 | Q | — | Valida y solicita elevación o TrustedInstaller |
| `evo.program.update` | 17 | K | N | Actualiza este programa (requiere descarga) |
| `evo.repair.windows` | 17 | X | S | Rutinas de reparación de Windows (DISM/sfc ya en la lista) |
| `evo.settings.restore` | 17 | Z | — | Restaura una configuración guardada |
| `evo.state.registry` | 17 | Z | — | Guarda el estado aplicado por capacidad para auditoría y deshacer |
| `evo.trustedinstaller.operations` | 17 | Q | S | Envuelve operaciones con TrustedInstaller vía broker |
| `evo.usb.create` | 17 | I | — | Crea un USB booteable desde ISO |
| `cleanup.winsxs.resetbase` | 1 | X | — | DISM /StartComponentCleanup /ResetBase: la variante con /ResetBase no está en la lista |
| `debloat.windows.ai.recall` | 2 | A | — | Políticas de registro y página de IA oculta (SettingsPageVisibility) |
| `debloat.copilot.remove` | 2 | K | A | Quita el paquete Copilot de todos los usuarios; la política es registro |
| `debloat.edge.remove` | 2 | K | X | Desinstalador de Edge (setup.exe) o paquete AppX |
| `debloat.store.search` | 2 | X | — | ACL sobre store.db; el texto la declara como CommandAction |
| `debloat.explorer.auto-folder-discovery` | 2 | S | A | El pin la expresa como script; borra claves Bags/BagMRU (RegistryDeleteKey existe) |
| `debloat.drivers.razer` | 2 | X | A | Vacía carpeta de Razer (comando); SearchOrderConfig es registro |
| `debloat.drivers.logitech` | 2 | S | P | Mata proceso y recrea carpeta con ACL (script) |
| `debloat.network.adobe-blocklist` | 2 | S | N | Descarga lista de terceros, la anexa a hosts y vacía DNS |
| `debloat.start.layout` | 2 | S | — | Función Set-AtlasStartLayout del módulo Atlas.Shell |
| `privacy.telemetry.dmwappush` | 3 | A | — | Start=4 en el servicio dmwappush; reversible con registro |
| `services.atlas.bluetooth` | 4 | S | A | MachineAction Disable-AtlasBluetoothDevices además de servicios |
| `services.atlas.lanmanworkstation` | 4 | S | A | MachineAction Set-AtlasLanmanWorkstationState además de servicios |
| `services.atlas.nvidiadisplaycontainer` | 4 | S | — | Set-AtlasNVidiaDisplayContainerState (script); sin registro ni servicio |
| `services.atlas.printing` | 4 | S | A | Set-AtlasPrintingMachineState (script) |
| `services.atlas.superfetch` | 4 | S | A | Set-AtlasSuperFetchMachineState (script) |
| `services.winutil.svchostsplit` | 4 | V | A | SvcHostSplitThresholdInKB depende de la RAM del equipo |
| `performance.cpu-idle.context-menu-add` | 5 | S | A | Launcher y MachineAction para la entrada de CPU Idle |
| `performance.cpu-idle.context-menu-remove` | 5 | S | A | Launcher para quitar la entrada de CPU Idle |
| `performance.cpu-idle.disable` | 5 | E | — | Desactiva estados de reposo del procesador con plan de energía |
| `performance.cpu-idle.enable` | 5 | E | — | Vuelve a activar estados de reposo del procesador |
| `performance.fso-game-bar.disable` | 5 | S | A | Launcher para FSO y barra de juegos |
| `performance.fso-game-bar.enable` | 5 | S | A | Launcher para FSO y barra de juegos |
| `performance.ntfs.optimize` | 5 | X | — | fsutil behavior set (no está en la lista) |
| `performance.run-with-priority.add` | 5 | S | A | Launcher Add RunWithPriority (script) |
| `performance.run-with-priority.remove` | 5 | S | A | Launcher Remove RunWithPriority (script) |
| `performance.svchost-split.disable` | 5 | S | A | disable-service-host-split.ps1 además de valores |
| `performance.timer-resolution.disable` | 5 | T | A | Quita la tarea que fuerza el temporizador |
| `performance.timer-resolution.enable` | 5 | T | A | Crea la tarea del temporizador preciso |
| `power.hibernation.disable` | 5 | E | A | powercfg /h off |
| `power.hibernation.enable` | 5 | E | A | powercfg /h on |
| `power.panel.power-options` | 5 | H | — | Abre powercfg.cpl; no cambia nada |
| `power.plan-file-association.add` | 5 | A | — | Escribe claves HKCR\.pow (registro) |
| `power.saving.disable` | 5 | E | — | Aplica plan de rendimiento con powercfg |
| `power.saving.enable` | 5 | E | — | Vuelve al plan de energía anterior |
| `power.sleep-study.disable` | 5 | T | A | Apaga registros de sleep study y su tarea programada |
| `power.sleep-study.enable` | 5 | T | A | Vuelve a activar registros y tarea |
| `gaming.background-processes.control` | 6 | P | Z | Lista y pausa o cierra procesos en segundo plano |
| `gaming.driver-tools.links` | 6 | H | — | Muestra enlaces a cuatro utilidades de terceros |
| `gaming.fps.compare` | 6 | P | Z | Compara dos registros de FPS; solo lee |
| `gaming.fps.log` | 6 | P | — | Mide FPS, frametime y 1% lows mientras se juega |
| `gaming.game.detect` | 6 | P | — | Reconoce el juego en ejecución; solo lectura |
| `gaming.prepare.auto` | 6 | P | Z | Prepara el equipo al detectar un juego |
| `gaming.profile.disable` | 6 | Z | A | Devuelve ajustes al estado anterior al perfil |
| `gaming.profile.enable` | 6 | Z | A | Aplica perfil y guarda el estado previo |
| `gaming.profile.per-game` | 6 | Z | P | Perfil distinto por juego |
| `gaming.secondary-apps.reduce` | 6 | P | Z | Pausa o cierra aplicaciones secundarias y las reanuda |
| `gaming.services.suspend` | 6 | Z | A | Detiene servicios seleccionados y los reinicia; ServiceAction Stop existe |
| `gaming.session.restore` | 6 | Z | — | Reanuda lo pausado al salir del juego |
| `background.search-indexing.disable` | 7 | A | — | Detiene el servicio de búsqueda y oculta su página |
| `background.search-indexing.full` | 7 | S | E | Indexing.psd1 con exclusiones según el modo de energía |
| `background.search-indexing.minimal` | 7 | S | A | Reinicia directivas de indexación y activa RespectPowerModes |
| `debloat.widgets.remove` | 7 | K | S | Desinstala el panel de widgets y reinicia el Explorador |
| `memory.background-apps.manage` | 7 | P | Z | Pausa o cierra aplicaciones en segundo plano |
| `memory.processes.detect-resident` | 7 | P | — | Detecta programas residentes; solo informa |
| `memory.processes.detect-unneeded` | 7 | P | — | Señala procesos innecesarios; no cierra ninguno |
| `memory.ram.gaming-prepare` | 7 | P | Z | Libera memoria y pausa aplicaciones antes de jugar |
| `memory.ram.ranking` | 7 | P | — | Ordena aplicaciones por memoria; solo muestra |
| `memory.ram.release` | 7 | P | — | Libera memoria con mecanismos de Windows |
| `memory.ram.scan` | 7 | P | — | Mide memoria por proceso; solo lee |
| `memory.session.restore` | 7 | Z | — | Devuelve el equipo al estado anterior |
| `memory.startup-apps.manage` | 7 | P | A | Activa o desactiva programas de inicio; requiere módulo propio |
| `boot.configuration.tune` | 8 | A | M | bcdedit /timeout y bootmenupolicy: BcdPolicy ya los permite |
| `boot.values.view` | 8 | D | — | bcdedit /enum {current}; solo lectura |
| `power.ultimate-performance.disable` | 8 | E | — | Restaura planes de energía con powercfg |
| `power.ultimate-performance.enable` | 8 | E | — | Añade y activa el plan de alto rendimiento |
| `startup.autologon.configure` | 8 | S | N | Descarga Autologon.exe de Sysinternals y lo ejecuta |
| `startup.new-user.initialize` | 8 | S | A | Escribe RunOnce en el perfil por defecto (script) |
| `startup.user-upgrade.register` | 8 | S | A | Registra la clave Run AtlasUserUpgrade que ejecuta un script |
| `system.hibernation.hide` | 9 | E | A | Oculta la opción de hibernar; el cambio de powercfg /h off queda fuera |
| `system.location.consent-deny` | 9 | S | A | Disable-AtlasLocation: escribe políticas de Buscar mi dispositivo y oculta páginas |
| `system.mitigations.disable` | 9 | M | A | Set-ProcessMitigation, bcdedit nx y relleno de MitigationOptions |
| `system.oem-information.identify` | 9 | V | S | Valores dinámicos de versión y modelo (config-oem-information.ps1) |
| `system.registry-backup.enable` | 9 | T | A | Tarea SYSTEM con /i y sin RunLevel; el registro sí es expresable |
| `system.time.ntp-servers` | 9 | X | S | w32tm /config /update y /resync ya están en la lista; falta acción declarada y su inversa |
