# Etapa 27 (P29-01): diario de deshacer en disco

## Objetivo

Que los datos para deshacer se guarden en disco y sobrevivan al cierre de la
app. Hasta ahora `UndoJournal` vivía solo en memoria.

## Qué cambió

### Persistencia (`src/Evo.Engine/Undo/Persistence/`)

- `IUndoJournalStore`: única puerta de E/S del diario. Implementaciones:
  `FileUndoJournalStore` (real) y `InMemoryUndoJournalStore` (fake, en los tests).
- `FileUndoJournalStore`:
  - un archivo JSON por sesión en la carpeta del almacén;
  - cabecera con `format`, `version` (`FormatVersion = 1`), `sessionId`, `createdUtc`,
    `restorePointId` y `payloadSha256` (SHA-256 del JSON de las entradas);
  - escritura atómica: archivo temporal, `Flush(flushToDisk: true)`, luego
    `File.Move(..., overwrite: true)`;
  - lectura con `UnmappedMemberHandling.Disallow`: campos desconocidos rechazan el archivo;
  - cada escritura y cada lectura pasan por `IUndoFolderGuard`.
- `UndoEntryRecord` / `UndoEntryMapper`: forma plana en disco y conversión de ida y
  vuelta para los 10 tipos de entrada. Al leer valida nombres, hives (solo los
  cinco hives estándar), rutas (sin `..` ni `\` inicial), enums, tipos de valor y
  rangos. BCD se valida con `BcdPolicy` (entrada y elemento). Las tareas que se
  recrean con su definición pasan por `CommandAllowlist.Default`.
- `UndoSessionRecorder`: guarda cada entrada ANTES de aplicarla (`Record`),
  retira una entrada cuya mutación falló (`Forget`) y libera solo lo que se
  restauró (`ReleaseRestored`).
- `UndoSessionService`: lista las sesiones, valida todo antes de ejecutar y
  deshace en LIFO. Una sesión con una sola entrada inválida no se ejecuta.
- `WindowsUndoFolderGuard`: carpeta `%ProgramData%\Evo\undo` (ver abajo).

### Orden "guardar antes de aplicar"

- `UndoJournal.Add` invoca el gancho `Recorder` antes de añadir la entrada. Si
  `Record` lanza, la entrada no se añade y el ejecutor lanza sin tocar el sistema.
- Ejecutores reordenados: Registry, RegistryCreateKey, RegistryDeleteKey, Service,
  Bcd, Task, TaskCreate, Process, Command y Shell. Donde la mutación puede fallar,
  el ejecutor llama a `Journal.Discard(entry)` en el `catch` antes de relanzar.
- Command, Process y Shell no tienen inversa. Se guardan para auditoría, y su
  deshacer solo informa `NotReversible`; nunca ejecutan nada desde disco.
  Command y Shell conservan la entrada aunque el efecto falle, porque el comando
  pudo haberse ejecutado. Process la retira si `TerminateProcess` devuelve `false`.

### Coordinador y UI

- `EngineCoordinator` acepta un `IUndoJournalStore` opcional (último parámetro).
  Sin almacén el comportamiento es el de antes. Con almacén, cada ejecución
  Execute crea un registro de sesión. En DryRun y Audit no se crea ninguno.
- Tras un rollback, las entradas restauradas salen del disco. Si el disco no se
  puede actualizar, el aviso va a `UndoStoreWarnings`.
- `MainViewModel.Create` recibe el almacén (opcional). Después de cada ejecución
  registra sus sesiones; tras un deshacer por capacidad libera lo restaurado;
  `UndoSavedSessionsAsync` deshace las sesiones de ejecuciones anteriores.
- `MainWindow`: botón nuevo "Deshacer sesiones anteriores". Crea el almacén real
  en `%ProgramData%\Evo\undo`.

## Cómo se protege la carpeta

- `Secure` corta la herencia de permisos, pone como propietario a
  Administradores y concede `FullControl` solo a SYSTEM y Administradores.
- `Verify` (antes de cada escritura y de cada lectura, y por archivo al leer)
  rechaza la carpeta o el archivo si: el propietario no es Administradores ni
  SYSTEM; la herencia no está cortada; o algún principal distinto de los dos
  tiene un derecho de escritura (`WriteData`, `AppendData`, `CreateFiles`,
  `Delete`, `ChangePermissions`, `TakeOwnership`, etc.).
- Si la verificación falla, la escritura lanza `UndoStoreException`: la acción no se
  aplica (fail-closed). Al leer, no se carga nada y el motivo se informa.

Límite: el checksum detecta corrupción y alteración accidental. Un proceso con
permisos de Administrador puede reescribir archivo y checksum; lo que impide eso
es la ACL, no el checksum.

## Pruebas (`tests/Evo.Engine.Tests/UndoPersistenceTests.cs`)

- Reinicio simulado: guardar con una instancia del almacén, leer con otra, deshacer
  (`Reinicio_simulado_deshace_el_cambio_guardado_por_la_instancia_anterior`).
- Fallo de escritura: el ejecutor lanza y el registro no cambia
  (`Fallo_de_escritura_no_aplica_el_cambio`).
- Archivo dañado: no se ejecuta y se informa (`Archivo_danado_no_se_ejecuta_y_se_informa`).
- Archivo alterado: falla el checksum (`Archivo_alterado_falla_la_comprobacion_de_checksum`).
- Comando no permitido en disco: se rechaza (`Comando_fuera_de_la_lista_blanca_en_disco_se_rechaza`).
- DryRun: el servicio no escribe ni restaura; el ejecutor no registra
  (`DryRun_no_escribe_ni_restaura_nada`, `DryRun_del_ejecutor_no_registra_en_disco`).
- ACL (solo Windows): `Carpeta_protegida_solo_es_verificable_en_windows`.

No se borró ni relajó ningún test existente. Los tests existentes de ejecutores,
coordinador y rollback no cambiaron sus aserciones.

## Qué quedó sin probar

- No hay `dotnet` en el sandbox: el código no se compiló ni se ejecutó localmente.
  La compilación y las pruebas se verificaron solo en CI (`dotnet-ci`, commit
  `bde3e81a`): 591/591 tests en `windows-2025` y `windows-11-arm`, y `Publish exe`
  en verde. Antes se corrigieron errores de compilación y un refresco de shell que
  dejaba una entrada tras fallar (ver el historial de commits).
- Ida y vuelta de cada tipo de entrada (solo se prueban registro y el rechazo de
  tareas). Falta cubrir `RegistryDeleteKey` con instantánea anidada, `Bcd`, `Service`
  y `TaskCreate` válidas.
- La prueba de ACL necesita que el runner pueda poner como propietario a Administradores.
- No hay prueba del botón de la UI ni de `MainViewModel.UndoSavedSessionsAsync`.
- Un reinicio real con el registro de Windows: solo se simuló con fakes.
- Si `ReleaseRestored` no puede escribir tras un deshacer, la sesión queda en disco
  y podría deshacerse otra vez al arrancar. Se informa en `UndoStoreWarnings`, pero
  no se corrige automáticamente.
- BCD: el valor previo se valida solo como texto corto; no se valida contra la
  política de valores, porque el valor previo puede ser cualquiera.
- ShellPolicy no se aplica al cargar: `ShellUndoEntry` no guarda la operación, así
  que no hay nada que validar contra la política.
- No se implementó caducidad de sesiones: un archivo se conserva hasta deshacerlo.

## Auditoría de seguridad (P29-02)

Cada punto se revisó en el código. Lo que fallaba se corrigió y tiene prueba.

| Punto | Estado | Dónde (archivo y línea aproximada) | Prueba |
|---|---|---|---|
| 1. Carpeta raíz `%ProgramData%\Evo` creada antes por usuario sin privilegios | Corregido | `WindowsUndoFolderGuard.cs`: `Secure` (verifica la raíz existente y no la reemplaza) y `Verify` (verifica la raíz para toda ruta bajo ella) | `P29_02_Carpeta_raiz_creada_por_usuario_sin_privilegios_no_se_usa` |
| 2. Junction o enlace simbólico en la carpeta o en un archivo | Corregido | `WindowsUndoFolderGuard.cs`: `Verify` rechaza `FileAttributes.ReparsePoint` | `P29_02_Junction_en_la_carpeta_del_diario_no_se_usa` |
| 3. Archivos ya existentes con dueño o permisos ajenos | Carga: ya cubierto. Escritura: corregido | Carga: `FileUndoJournalStore.cs`, `LoadSessions` (ya verificaba cada archivo). Escritura: `FileUndoJournalStore.cs`, `SaveSession` (no sobrescribe un archivo final ni usa un temporal con permisos ajenos) | `P29_02_Archivo_con_permisos_ajenos_no_se_carga`, `P29_02_Archivo_existente_con_permisos_ajenos_no_se_sobrescribe` |
| 4. Archivo alterado con objetivo que ningún catálogo modifica | Corregido | `UndoSessionService.cs`: constructor (`_catalogTargets`) y `Prepare` (comprueba cada registro, servicio o tarea antes de mapear). Cableado en `MainViewModel.cs`, `Create` | `P29_02_Objetivo_fuera_del_catalogo_no_se_ejecuta` |
| 5. Deshacer bien pero no poder actualizar el diario | Corregido | `UndoSessionRecorder.cs`: `BeginRestore` (marca antes de aplicar) y `ReleaseRestored` (retira la marca solo al confirmar). `UndoSessionService.cs`: `RollbackAsync`. `FileUndoJournalStore.cs`: un archivo marcado no se ejecuta. `MainViewModel.cs`: `UndoAsync` | `P29_02_Fallo_al_marcar_la_sesion_no_aplica_el_deshacer`, `P29_02_Fallo_al_actualizar_el_diario_no_permite_deshacer_dos_veces` |

Hallazgo adicional, corregido: `Verify` exigía que también los archivos cortaran la herencia. Un archivo creado dentro de la carpeta protegida hereda sus reglas, así que la app habría rechazado sus propias sesiones al cargar. Ahora la herencia cortada se exige solo a las carpetas. Prueba: `P29_02_Archivo_propio_se_carga_con_la_guarda_real`.

Decisiones:
- Formato: `UndoFileEnvelope` y `UndoSessionFile` ganan `RestoreInProgress` (por defecto `false`). Va dentro del checksum. Versión de formato sin cambio, porque el campo es opcional.
- Catálogo: `UndoSessionService` recibe las acciones del catálogo como parámetro opcional. Con `null` no se comprueba (así siguen funcionando las pruebas de integración con claves de prueba). En la app siempre se pasa el catálogo.
- Un archivo con `RestoreInProgress` no se ejecuta ni se borra solo: hay que revisarlo a mano. Es el comportamiento pedido ante la duda.

Qué no cubre esta auditoría:
- La prueba de dueño ajeno (no Administradores ni SYSTEM) no es automatizable en CI sin privilegios para cambiar el propietario. La rama del código existe; la prueba cubre el caso de permisos de escritura ajenos.
- El caso "un usuario sin privilegios ya es dueño de `%ProgramData%\Evo`" depende de la verificación de dueño, que no se ejercita en CI.
- Un archivo con `RestoreInProgress` queda bloqueado hasta que alguien con privilegios lo revise y lo borre a mano. No hay pantalla para hacerlo.

## Fuera de alcance

No se agregaron capacidades. No se tocó `catalog/`. No se fusionó ningún PR.
