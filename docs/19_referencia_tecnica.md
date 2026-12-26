# 19. Referencia técnica

Cómo funciona hoy cada pieza de WorkDesk, módulo por módulo: modelos, servicios, reglas, rutas, pantallas y comandos, con sus decisiones de diseño. Es la referencia detallada para quien va a modificar el código.

Hasta `v1.0.0` este texto vivía en `PROJECT_CONTEXT.md`. Se movió aquí sin reescribirlo para que aquel archivo quede como un resumen del estado actual. Cada sección conserva la entrega en la que se construyó la pieza; lo que cambió después se cuenta dentro de la misma sección. Qué se prometió está en `04` a `11`, qué existe y qué prueba lo defiende en `15_trazabilidad_del_mvp.md`, y el relato de cómo se llegó aquí en `14_historial_de_implementacion.md`.

## Contenido

- Usuarios
- Catálogos de tickets
- Modelo de tickets
- Tiempo laboral
- Calendario laboral administrable
- Políticas de SLA
- Períodos de SLA
- Notificaciones internas
- Indicadores de SLA
- Planificador
- Contraseñas y «Mi cuenta»
- Sesiones
- Layout y navegación
- Respuestas JSON y cabeceras de seguridad
- Detalle de los comandos

---

## Usuarios

Existe el modelo `User` sobre la tabla:

```text
usuarios
```

Campos principales:

- `id`
- `nombre`
- `apellido`
- `username`
- `email`
- `telefono`
- `cargo`
- `departamento_area`
- `password_hash`
- `rol_id`
- `token_version`
- `intentos_fallidos`
- `bloqueado_hasta`
- `debe_cambiar_password`
- `activo`
- `fecha_creacion`
- campos de auditoría de creación, modificación y desactivación

Restricciones relevantes:

- `username` único;
- `email` único;
- `rol_id` FK a `roles`;
- `token_version >= 1`;
- `intentos_fallidos >= 0`;
- índice sobre `rol_id`.

`User.get_id()` incorpora:

```text
id + token_version
```

para permitir invalidación de sesiones.

---

### Auditoría administrativa

Existe el modelo `AdminAuditLog` sobre la tabla:

```text
auditoria_administrativa
```

Registra acciones administrativas y de seguridad (quién, cuándo, sobre qué, qué cambió y por qué). Los eventos de autenticación quedan fuera de esta tabla, en `eventos_autenticacion` (desde `v0.8.0`). Las dos se consultan en la pantalla de auditoría (`/admin/audit`).

Campos: `id`, `fecha_hora`, `actor_usuario_id` (NULL si actúa el sistema), `actor_tipo` (`USUARIO` o `SISTEMA`), `accion`, `entidad_tipo` + `entidad_id` (referencia lógica, sin FK), `detalle`, `valor_anterior` y `valor_nuevo` (JSONB), `ip_origen`, `user_agent`, `resultado` (`EXITOSO` o `FALLIDO`) y `motivo`.

Integridad en base de datos:

- CHECK de coherencia entre `actor_tipo` y `actor_usuario_id`, de valores válidos de `actor_tipo` y `resultado`, y de `entidad_id` con `entidad_tipo`;
- FK del actor con `ON DELETE RESTRICT`;
- índices `(fecha_hora)`, `(actor_usuario_id, fecha_hora)` y `(entidad_tipo, entidad_id)`.

Uso desde el código (`src/workdesk/audit/service.py`):

```python
record_admin_event(
    AuditAction.CAMBIO_ROL,
    actor=current_user,
    entity_type="usuario",
    entity_id=user.id,
    old_value={"rol": "TECNICO"},
    new_value={"rol": "SUPERVISOR"},
    reason="...",
)
```

Reglas:

- **No hace commit:** el evento se confirma o se revierte junto con la operación auditada; el commit lo realiza quien llama.
- **Vocabulario controlado:** `AuditAction` define las acciones válidas; cualquier otra se rechaza.
- **Sin datos sensibles:** se rechazan claves que sugieran contraseñas, hashes, secretos, cookies o tokens en `valor_anterior` y `valor_nuevo` (se permite `token_version`).
- **Origen de la petición:** la IP y el user agent se toman de la petición actual y se truncan al tamaño de la columna.
- **Append-only:** el ORM rechaza actualizar o eliminar registros existentes (`AuditLogImmutableError`). Una corrección se registra como un evento nuevo.

Se invoca desde todas las acciones sobre usuarios: creación (`USUARIO_CREADO`), edición de datos (`USUARIO_MODIFICADO`, con los valores anteriores y nuevos de los campos cambiados), cambio de rol (`CAMBIO_ROL`), desactivación y reactivación (`USUARIO_DESACTIVADO`, `USUARIO_ACTIVADO`) y contraseñas (`PASSWORD_CAMBIADA`, `PASSWORD_RESTABLECIDA`). Desde `v0.3.0` también la administración de catálogos (`CATALOGO_CREADO`, `CATALOGO_MODIFICADO`, `CATALOGO_ACTIVADO` y `CATALOGO_DESACTIVADO`, con el tipo en `entidad_tipo`) y, desde `v0.5.0`, el guardado del calendario laboral (`CALENDARIO_LABORAL_GUARDADO`) y las políticas de SLA (`POLITICA_SLA_CREADA`, `POLITICA_SLA_MODIFICADA`, `POLITICA_SLA_ACTIVADA` y `POLITICA_SLA_DESACTIVADA`, con `politica_sla` en `entidad_tipo`). Las acciones críticas admiten un motivo opcional.

---

### Gestión de usuarios (Administrador)

Módulo `src/workdesk/users/` (blueprint `users`, prefijo `/users`), accesible solo para el rol Administrador mediante `roles_required`.

- **Listado** (`GET /users`): búsqueda por nombre, apellido, nombre completo, usuario o correo (sin distinguir mayúsculas; `%`, `_` y `\` se buscan literalmente); filtros por rol y estado; orden por apellido y nombre; paginación de 20 en PostgreSQL. El rol se carga con el mismo JOIN del filtro (`contains_eager`), sin una consulta por fila. Los filtros y páginas inválidos se ignoran.
- **Creación** (`GET, POST /users/new`): formulario Flask-WTF con CSRF. `users/service.py` concentra las reglas (`create_user`): normaliza username y correo a minúsculas, comprueba rol existente y unicidad, aplica la política de contraseñas, crea el usuario activo y con el cambio de contraseña pendiente, y audita `USUARIO_CREADO`. No hace commit.
- **Carreras de unicidad:** si dos altas pasan la comprobación a la vez, gana la restricción UNIQUE; un savepoint (`begin_nested`) deshace solo ese intento y se informa como duplicado.
- **Contraseña temporal:** se genera automáticamente (por defecto) o la escribe el Administrador. La generada se muestra una sola vez en la propia respuesta del POST (no se redirige): no se guarda en la sesión (cookie firmada pero legible), en la base de datos ni en la auditoría, y la respuesta lleva `Cache-Control: no-store`.
- **Reglas de datos:** formato del username y del correo en `docs/06` (RN-148). El username no se puede cambiar después de crearlo.
- **Formularios:** el rol y el modo de contraseña se validan en el formulario sin usar `SelectField` ni `RadioField` de WTForms (sus opciones como tuplas están obsoletas en WTForms 3.3); las opciones se pasan como atributo (`role_choices`).
- **Presentación:** las pantallas usan `templates/layouts/app.html` (ver "Layout y navegación") y los macros `templates/_form_macros.html` y `templates/_ui_macros.html`.
- Las plantillas consultan la política `can_manage_users` (disponible vía `context_processor`) solo para decidir qué enlaces mostrar; la autorización real se aplica en las rutas.

#### Administración de usuarios existentes (paso 4.4)

Rutas bajo `/users/<id>`, todas exclusivas del Administrador (`admin_only = roles_required(RoleCode.ADMINISTRADOR)`). Las reglas están en `users/service.py` y las rutas solo orquestan. Reglas completas en `docs/06` (RN-149).

- **Detalle** (`GET /users/<id>`): datos, rol, estado y acciones. En la propia cuenta se omiten las acciones no permitidas.
- **Edición de datos** (`/edit`): nombre, apellido, correo, teléfono, cargo y departamento. El username no se edita. Devuelve si hubo cambios; sin cambios no audita. La auditoría guarda solo los campos modificados con su valor anterior y nuevo. El correo se comprueba contra otros usuarios y una carrera se resuelve con la restricción UNIQUE y un savepoint.
- **Cambio de rol** (`/role`): confirmación explícita y motivo opcional. Sube `token_version`, así que el usuario debe iniciar sesión de nuevo con el nuevo rol.
- **Desactivar y reactivar** (`/deactivate`, `/activate`): confirmación y motivo opcional. Desactivar rellena `fecha_desactivacion` y `usuario_desactivacion_id` y sube `token_version`; reactivar los limpia y reinicia intentos fallidos y bloqueo (las sesiones anteriores no reviven). No existe borrado físico de usuarios.
- **Restablecer contraseña** (`/reset-password`): mismo selector de contraseña temporal (generada o escrita) que el alta. La generada se muestra una vez, sin caché, y no se guarda en la auditoría.
- **Salvaguardas:** un Administrador no puede cambiar su propio rol, desactivar su cuenta ni restablecer su propia contraseña desde la administración (se bloquea en el servicio y también en la ruta, desde el GET). Siempre debe quedar al menos un Administrador activo: la comprobación bloquea las filas de los Administradores activos (`SELECT ... FOR UPDATE`) para que dos Administradores no se desactiven mutuamente a la vez; los Administradores inactivos no cuentan.
- Los errores de regla (`UserRuleError`: `SelfProtectionError`, `LastAdministratorError`, `NothingToChangeError`) se muestran como mensaje y se vuelve al detalle.
- **Formularios** (`users/forms.py`): `ProfileForm` y `TemporaryPasswordForm` comparten campos entre alta, edición y restablecimiento; `ChangeRoleForm` y `ReasonForm` para las confirmaciones.
- **Plantillas:** macros compartidos en `_form_macros.html` (campos, selector de contraseña temporal y aviso de contraseña); el script `static/js/common/temporary-password.js` muestra el campo manual solo al elegir esa opción.
- **Modelo:** `User.mark_modified(actor)` registra quién y cuándo modificó el usuario por última vez.

---

## Catálogos de tickets

Seis catálogos que los tickets necesitan, cada uno con su modelo en `src/workdesk/models/`:

| Catálogo | Tabla | Notas |
| --- | --- | --- |
| `Estado` | `estados` | Los seis estructurales (`NUEVO`, `ASIGNADO`, `EN_PROGRESO`, `EN_ESPERA`, `RESUELTO`, `CERRADO`). El código es inmutable; el nombre visible y la descripción se editan desde la administración (`v0.4.0`, entrega 12) y el tono también (`v0.9.0`, uno distinto por estado). El orden es el del ciclo de vida y no se edita. Sin columnas de vigencia. |
| `Prioridad` | `prioridades` | Baja, Media, Alta y Crítica. `nivel > 0` y único entre las activas (índice parcial). Nombre único sin distinguir mayúsculas. |
| `Categoria` | `categorias` | `codigo` opcional y único. Nombre único sin distinguir mayúsculas. La categoría de respaldo `SIN_CLASIFICAR` (orden 0) siempre existe y no puede desactivarse. |
| `Ubicacion` | `ubicaciones` | Nombre único sin distinguir mayúsculas. `tipo` guarda el código de `LocationType` (`SUCURSAL`, `OFICINA`, `EDIFICIO`, `PISO`, `AREA`, `INSTALACION`, `OTRA`) o NULL; la lista vive en la aplicación, no en la base de datos. |
| `MotivoCierre` | `motivos_cierre` | Seis códigos base (`RESOLUCION_VALIDADA`, `CIERRE_DIRECTO`, `INACTIVIDAD`, `DUPLICADO`, `CANCELACION`, `CIERRE_EXCEPCIONAL`). Cancelación y duplicidad no son estados: son un cierre con ese motivo. |
| `MotivoEspera` | `motivos_espera` | Motivo **opcional** con el que un ticket pasa a `En espera` (RN-49). Cinco códigos base (`INFORMACION_PENDIENTE`, `ESPERA_TERCERO`, `APROBACION_PENDIENTE`, `RECURSO_PENDIENTE`, `OTRO`); solo `OTRO` tiene `permite_texto_otro` (admite un texto libre). `codigo` opcional y único (los creados desde la interfaz no lo llevan), nombre único sin distinguir mayúsculas y `orden` opcional (no figura en docs/09 12.3; hace falta para que la opción genérica vaya al final). Ninguno está protegido: se pueden desactivar todos. |

Prioridad, categoría, ubicación, motivo de cierre y motivo de espera comparten el mixin `CatalogAuditMixin` (`models/_catalog.py`): `activo`, `fecha_creacion`, `usuario_creacion_id`, `fecha_modificacion`, `usuario_modificacion_id` y el método `mark_modified(actor)`. Desactivar un valor no afecta a los tickets que ya lo referencian: solo impide elegirlo en operaciones nuevas.

**Datos iniciales.** `seed-catalogs` (`seeds/catalogs.py`) carga los seis estados, las cuatro prioridades con sus políticas de SLA (ver "Políticas de SLA"), la categoría `Sin clasificar`, los seis motivos de cierre y los cinco motivos de espera, y los dos tipos de relación entre tickets (`DUPLICADO` y `RELACIONADO`, ver "Relaciones y duplicados"). Es idempotente: cada registro se identifica por su `codigo` (las políticas, por su prioridad) y, si existe, no se toca, de modo que respeta lo que un Administrador haya renombrado o desactivado. Confirma una sola vez al final. **No carga ubicaciones ni otras categorías**: dependen de cada organización y se crean desde la interfaz.

---

### Administración de catálogos (entrega 3 de `v0.3.0`)

Módulo `src/workdesk/catalogs/` (blueprint `catalogs`, prefijo `/admin`), exclusivo del Administrador mediante `roles_required`. Reglas completas en `docs/06` (RN-152). Sigue el patrón de la administración de usuarios: las reglas están en `catalogs/service.py` y las rutas solo orquestan.

- **Pantallas** (`/admin/categories`, `/admin/priorities`, `/admin/locations`): listado con filtro Todos / Activos / Inactivos (sin paginación: son catálogos cortos), formulario de alta y edición, y confirmación de desactivar o reactivar con motivo opcional. Las tres comparten las plantillas de `templates/catalogs/` (`list.html`, `form.html`, `status_confirm.html` y un parcial de campos por catálogo); `catalogs/screens.py` guarda lo que cambia de una a otra (textos, rutas, columnas).
- **Categorías:** nombre, descripción y orden. Las creadas desde la interfaz no llevan `codigo`. Se ordenan por `orden` (las sin orden al final) y nombre.
- **Prioridades:** no se crean y su nivel y tono son fijos (docs/11, UI-019); solo se edita el nombre y la descripción, y se activa o desactiva. Siempre debe quedar al menos una activa: la comprobación bloquea las filas activas (`SELECT ... FOR UPDATE`) para que dos Administradores no desactiven a la vez las dos últimas. Reactivar una prioridad cuyo nivel ocupa otra activa se rechaza con un mensaje (índice único parcial).
- **Ubicaciones:** nombre, descripción y tipo (lista controlada `LocationType`).
- **Motivos de espera** (entrega 2 de `v0.4.0`, `/admin/wait-reasons`): nombre, descripción, orden y la casilla "Permite añadir un texto libre" (`permite_texto_otro`, una `BooleanField`: sin marcar llega como falso). Comparten con las categorías el formulario base de nombre, descripción y orden (`_OrderedItemForm`) y las plantillas de `templates/catalogs/` (parcial `_fields_wait_reason.html` y el macro `checkbox_field` de `_form_macros.html`); el listado añade la columna "Texto libre". Ninguno está protegido: el motivo es opcional, así que no hace falta uno de respaldo. Aún no se usan al poner un ticket en espera: eso llega con los cambios de estado (entrega 3).
- **Nombres únicos** sin distinguir mayúsculas, con comprobación en el servicio y respaldo en un índice único de base de datos. Una carrera entre dos altas la resuelve el índice y un savepoint (`begin_nested`), como en la creación de usuarios.
- **Protecciones:** `SIN_CLASIFICAR` no se desactiva (se comprueba también al abrir la pantalla de confirmación). `SIN_CLASIFICAR` sí puede renombrarse; su código no cambia.
- **Auditoría:** cuatro acciones genéricas (`CATALOGO_CREADO`, `CATALOGO_MODIFICADO`, `CATALOGO_ACTIVADO`, `CATALOGO_DESACTIVADO`) con `entidad_tipo` `categoria`, `prioridad`, `ubicacion` o `motivo_espera`, el nombre del registro en `detalle`, y los valores anterior y nuevo solo de los campos que cambiaron. Sin cambios, no se audita. Las acciones de activar y desactivar admiten un motivo opcional.
- **Formularios** (`catalogs/forms.py`): `CategoryForm`, `PriorityForm` y `LocationForm`; `OptionalIntegerField` (número opcional con mensajes en español) para el orden; el tipo de ubicación se valida sin `SelectField`, como el rol en los formularios de usuarios. La confirmación reutiliza `ReasonForm` de `users/forms.py`.
- **Hub y navegación:** las tarjetas Categorías, Prioridades y Ubicaciones del hub enlazan con sus listados, y "Administración" queda activa en las pantallas del módulo (prefijo `catalogs.` en `navigation.py`).
- Los estados y sus transiciones tienen su propia pantalla (ver "Administración de estados y transiciones").

---

## Modelo de tickets

Modelos en `models/ticket.py`, `models/ticket_requester.py`, `models/ticket_technician.py` y `models/ticket_history.py`, con el servicio en `src/workdesk/tickets/service.py`. La creación, un detalle de solo lectura y el listado están descritos más abajo ("Creación y detalle de tickets" y "Listado de tickets"); la edición está en "Edición de tickets" y los cambios de estado en "Estados y transiciones".

---

### Ticket (`tickets`)

Entidad central. Campos principales: `public_id`, `titulo` (máximo 200 caracteres), `descripcion`, `creado_por_usuario_id` (creador original, no cambia), `categoria_id`, `prioridad_id`, `estado_id`, `ubicacion_id` (opcional), `resolucion`, las fechas y usuarios de modificación, resolución y cierre, `motivo_cierre_id`, `cerrado_automaticamente`, `version` (control optimista, inicia en 1) y `activo` (desactivación lógica excepcional, no equivale a un ticket cerrado).

- **`public_id`:** lo genera la secuencia de PostgreSQL `tickets_public_id_seq` (segura ante concurrencia), se guarda como texto y la interfaz lo mostrará como `#N`. Para ordenar por antigüedad se usa `id` o las fechas, no `public_id`.
- **Restricciones:** `version >= 1`; `fecha_cierre` y `motivo_cierre_id` van siempre juntos o ambos vacíos; un cierre automático no tiene usuario que cierra. Que un ticket en estado `CERRADO` tenga fecha y motivo de cierre no puede expresarse en la base (depende del código del estado en otra tabla): lo aplica el servicio de cierre de `tickets/lifecycle.py` (ver "Resolución, validación, cierre y reapertura").
- **Grupo (`grupo_id`, opcional, FK a `grupos`):** lo fijan el Supervisor y el Administrador (ver "Asignación"). **Aún sin** impacto ni urgencia: sus catálogos llegan en fases posteriores, y las columnas se añadirán entonces.
- Índices por estado, prioridad, categoría, ubicación, fecha de creación, fecha de cierre y creador; todas las claves foráneas son `ON DELETE RESTRICT`.

---

### Solicitantes (`tickets_solicitantes`)

Relación N:M temporal: un ticket tiene 0..N solicitantes y el creador no se convierte en solicitante por sí mismo. La participación vigente es la que no tiene `fecha_retiro`; al retirar a alguien el registro se conserva. Un índice único parcial impide que una persona figure dos veces como solicitante vigente del mismo ticket (puede volver a asociarse después de ser retirada). `Ticket.solicitantes_vigentes` devuelve las vigentes. Cómo se agregan y retiran después de crear el ticket está en "Solicitantes del ticket".

---

### Historial (`historial_ticket`)

Registro cronológico **append-only**: el ORM rechaza actualizar o eliminar eventos (`TicketHistoryImmutableError`), igual que la auditoría administrativa. El actor es un usuario o el sistema (`actor_usuario_id` NULL, sin usuario ficticio) y hay una restricción de coherencia entre ambos. El vocabulario de eventos (`TicketEvent`) contiene hoy `TICKET_CREADO`, `TICKET_MODIFICADO`, `CATEGORIA_CAMBIADA`, `PRIORIDAD_CAMBIADA`, `ESTADO_CAMBIADO`, `TECNICO_ASIGNADO`, `TECNICO_DESASIGNADO`, `GRUPO_CAMBIADO`, `TICKET_ESCALADO`, `SOLICITANTE_AGREGADO`, `SOLICITANTE_RETIRADO`, `COMENTARIO_AGREGADO`, `COMENTARIO_EDITADO`, `COMENTARIO_ELIMINADO`, `ARCHIVO_ADJUNTADO`, `ARCHIVO_ELIMINADO`, `TICKET_RESUELTO`, `VALIDACION_ACEPTADA`, `VALIDACION_RECHAZADA`, `TICKET_CERRADO`, `TICKET_REABIERTO`, `RELACION_AGREGADA`, `RELACION_ELIMINADA` y `SLA_VENCIDO` (interno, lo registra el planificador). Los datos variables van en `valor_anterior`, `valor_nuevo` y `contexto` (JSONB); el motivo de un cambio de prioridad va en `contexto`. La columna opcional `motivo_espera_id` (FK a `motivos_espera`, `ON DELETE RESTRICT`) guarda el motivo del catálogo cuando el evento es la entrada a `En espera`; `record_ticket_event(..., wait_reason=)` la rellena. Lo rellena `change_state` al poner un ticket en espera.

**Vocabulario solo en la aplicación (`v0.4.0`, entrega 1).** La base de datos ya no restringe `tipo_evento` (se eliminó el CHECK `ck_historial_ticket_tipo_evento`; los de actor se conservan): `record_ticket_event` convierte el evento con `TicketEvent(...)` y rechaza con `ValueError` cualquiera que no pertenezca al vocabulario, igual que `AuditAction` en la auditoría administrativa. Añadir un evento es añadirlo al enum, a `TICKET_EVENT_LABELS` y a `DEFAULT_EVENT_VISIBILITY`, y escribir su descriptor en `tickets/history.py` (un test comprueba que no falte ninguno), sin migración.

**Visibilidad por evento.** Cada fila lleva `visibilidad` (`PUBLICO` o `INTERNO`, NOT NULL, por defecto `PUBLICO`, con CHECK `ck_historial_ticket_visibilidad`). El servicio la fija al registrar el evento: `record_ticket_event(..., visibility=)` y, si se omite, el valor de `DEFAULT_EVENT_VISIBILITY`, que obliga a decidir la visibilidad de cada evento nuevo (un test comprueba que el mapa cubre todo el vocabulario). `INTERNO` significa que solo lo ve el personal.
- **El filtro lo aplica la consulta, nunca la plantilla:** `visible_history_condition(user)` (`tickets/service.py`) devuelve la condición SQL (personal: todo; Solicitante: solo `PUBLICO`; anónimo, inactivo o sin rol: nada) y `list_ticket_history(ticket, viewer)` la usa. `viewer` es obligatorio a propósito. Cualquier conteo futuro debe salir de una consulta que use la misma condición. Como `visible_tickets_condition`, no comprueba el acceso al ticket: antes hay que aplicar `can_view_ticket`.
- La política `can_view_internal_activity(user)` (`security/authorization.py`) dice quién ve lo interno (hoy el personal) y la condición SQL se apoya en ella; un test comprueba que ambas coinciden para los cuatro roles.
- Los cuatro eventos actuales quedan `PUBLICO`, como ya los veía el Solicitante (el motivo de un cambio de prioridad sigue ocultándose en la ruta del detalle). La ola 5 de `docs/13` reutilizará el mismo mecanismo.

---

### Servicio (`tickets/service.py`)

- `create_ticket(...)`: crea el ticket en estado `NUEVO` y registra `TICKET_CREADO`. Exige título y descripción, que el actor esté activo, que categoría, prioridad y ubicación existan y estén activas, y que los solicitantes sean usuarios activos con rol Solicitante (sin duplicados). Lanza `TicketRuleError` sin dejar nada pendiente. **No hace commit.**
- `record_ticket_event(...)`: añade un evento al historial en la sesión actual, sin commit; lo usan la edición y todo el ciclo de vida.
- Quién puede crear tickets a nombre de otras personas lo decide la capa de rutas, no el servicio.
- La descripción admite hasta 2000 caracteres (`MAX_DESCRIPTION_LENGTH`, en `models/ticket.py`) y el título hasta 200; los comprueba el servicio y también el formulario.
- Consultas para las pantallas: `get_ticket_by_public_id` (carga de una vez estado, prioridad, categoría, ubicación, creador y solicitantes, sin una consulta por cada uno; no comprueba permisos), `list_ticket_history`, `list_requester_candidates` (usuarios activos con rol Solicitante, por apellido y nombre) y `categories_for_selection` (categorías activas con `Sin clasificar` siempre al final).

---

### Creación y detalle de tickets (entrega 4 de `v0.3.0`)

Módulo `src/workdesk/tickets/` (blueprint `tickets`, prefijo `/tickets`): `routes/` (un módulo por área: `listing`, `creation`, `detail`, `editing`, `states`, `assignment`, `requesters`, `comments`, `attachments` y `relations`, más `common.py`), `forms.py` y `service.py`. Reglas completas en `docs/06` (RN-153).

**Políticas** (`security/authorization.py`, usadas por las rutas; las plantillas no autorizan nada):

- `can_create_ticket(user)`: los cuatro roles activos.
- `can_choose_requesters(user)`: Técnico, Supervisor y Administrador (`STAFF_ROLES`). El Solicitante no elige solicitantes.
- `can_view_ticket(user, ticket)`: el personal ve todos; el Solicitante ve los que creó y aquellos donde es solicitante vigente (sin `fecha_retiro`). Un solicitante retirado deja de verlos, pero el creador original no deja de serlo. En la entrega 5 el listado necesitará este mismo criterio como condición SQL; deben mantenerse en sincronía.

**Creación** (`GET, POST /tickets/new`, opción "Crear ticket" del menú, para todos los roles):

- Formulario con tres secciones numeradas (docs/11, UI-004): título y descripción (con contador de caracteres); categoría, prioridad y ubicación; y, solo para el personal, los solicitantes. Desde `v0.7.0` (entrega 8) el formulario también admite adjuntos (ver «Adjuntos al crear y liberación de bloqueos» en `docs/14_historial_de_implementacion.md`, sección 5).
- Las opciones salen de la base de datos y solo se ofrecen valores **activos**. La categoría es obligatoria, empieza sin elegir y `Sin clasificar` va siempre al final. La prioridad viene preseleccionada en `Media` si está activa, pero solo al abrir el formulario: un envío sin prioridad se rechaza.
- **Solicitantes:** si crea un Solicitante, es siempre su propio solicitante y cualquier valor enviado se ignora (un envío manipulado no puede registrar a otras personas). El personal marca 0..N en una lista de casillas con buscador (mejora progresiva); los ids se validan contra los usuarios activos con rol Solicitante. Un ticket sin solicitantes es válido.
- `TicketForm` valida con las opciones recibidas como atributos, sin `SelectField` (igual que el rol en `users/forms.py`). Los saltos de línea de la descripción se normalizan a uno solo para que el límite coincida con el contador. `IntegerListField` recoge las casillas.
- Tras crear, la ruta confirma (commit) y redirige al detalle con el aviso "Ticket #N creado correctamente.". Si el servicio rechaza algo (por ejemplo, un valor desactivado mientras se rellenaba el formulario), se muestra el mensaje y no se guarda nada.

**Detalle** (`GET /tickets/<public_id>`): solo lectura. Cabecera con número, título, estado y prioridad; tarjeta de descripción (conserva los saltos de línea y escapa el HTML); resumen (estado, prioridad, categoría, ubicación y fecha); y un historial simple (evento, fecha y persona). El personal ve además "Creado por" y los solicitantes vigentes ("Sin solicitante" si no hay); el Solicitante no (docs/11, UI-005).

- **Un ticket inexistente, con un identificador que no es un número o al que el usuario no tiene acceso responde 404 en todos los casos.** Los números son correlativos y con un 403 cualquiera podría descubrir cuáles existen.
- El detalle muestra la ruta de navegación "Tickets / #N" (o "Mis tickets / #N") y cuenta como parte de la opción "Tickets" del menú, no de "Crear ticket".

**Fechas en hora local:** el filtro de plantilla `local_datetime` (`src/workdesk/formatting.py`) convierte las fechas (guardadas con zona horaria) a `APP_TIMEZONE` con el formato `dd-mm-aaaa hh:mm` (docs/10, sección 79). Si la zona configurada no existe, muestra UTC. `start_of_local_day` da el primer instante de un día local, para filtrar por fechas, y `app_zone()` devuelve la zona horaria de la aplicación (también la usa `seed-demo-tickets`). Requiere el paquete `tzdata` en Windows.

**Presentación:** macros nuevos en `_form_macros.html` (`checkbox_list_field`, y `textarea_field` ahora admite `required` y `counter`) y en `_ui_macros.html` (`state_badge`, `priority_badge`, con el tono guardado de cada uno; ver «Color de los estados» en `docs/14_historial_de_implementacion.md`, sección 5); scripts `static/js/common/char-counter.js` y `checklist-filter.js`, ambos mejoras progresivas.

---

### Listado de tickets (entrega 5 de `v0.3.0`)

`GET /tickets` (`tickets/routes/listing.py`, `list_tickets_page`), para los cuatro roles. Las reglas están en `tickets/service.py` y en `docs/06` (RN-154); la ruta solo lee y valida los parámetros de la URL.

- **Visibilidad en SQL:** `visible_tickets_condition(user)` devuelve la condición de la consulta (personal: todo; Solicitante: creados por él o con él como solicitante vigente, mediante `EXISTS`; cualquier otro caso: nada). Es el mismo criterio que la política `can_view_ticket`, y un test comprueba que ambos coinciden para todos los roles y casos (creador, solicitante vigente, retirado, ajeno, inactivo). Si se cambia uno hay que cambiar el otro.
- **`list_tickets(user, filters, tab=, sort=, page=)`:** pagina en PostgreSQL (20 por página). Estado y prioridad se cargan con el mismo JOIN del filtro (`contains_eager`), la categoría con `joinedload` y los solicitantes con `selectinload`: la página, el total y los solicitantes son tres consultas fijas, sin una por fila (hay un test que lo comprueba).
- **`count_tickets_by_tab(user, filters)`:** los contadores de las tres pestañas en una sola consulta (`COUNT ... FILTER`), con la visibilidad, la búsqueda y los filtros aplicados.
- **Pestañas:** `todos`, `abiertos` (por defecto) y `cerrados`; *abierto* es todo ticket cuyo estado no es `CERRADO` (un `RESUELTO` sigue abierto).
- **Búsqueda** (`TicketFilters.query_text`, máx. 100 caracteres): número exacto (con o sin `#`) o `ILIKE` en título y descripción con los comodines escapados (`search.escape_like`, compartido con el listado de usuarios); para el personal también el nombre, apellido, nombre completo o usuario de los solicitantes vigentes.
- **Filtros** (`TicketFilters`): estado, prioridad, categoría, ubicación y fechas de creación (días de `APP_TIMEZONE`; "hasta" incluye el día completo). Las opciones de los desplegables incluyen los valores desactivados (marcados "(inactiva)") porque los tickets antiguos los usan. Los valores inválidos de la URL se ignoran.
- **Orden:** `recientes` (por defecto), `antiguos`, `prioridad` (por nivel) y `actualizados` (`Ticket.fecha_actualizacion`: la última modificación o, si no hay, la creación); siempre con desempate por antigüedad.
- **Parámetros de la URL:** `q`, `vista`, `estado`, `prioridad`, `categoria`, `ubicacion`, `desde`, `hasta`, `orden` y `page` (y, desde `v0.6.0`, los de «Filtros de asignación del listado»). Los enlaces de pestañas y de páginas conservan los que están aplicados.
- **Plantilla** `tickets/list.html` (con sus parciales en `tickets/list/`; el detalle tiene los suyos en `tickets/detail/`): tabla desde pantallas medianas y tarjetas en móvil; columna "Solicitante(s)" solo para el personal; "Más filtros" es un `<details>` que se abre solo si hay un filtro de ese grupo aplicado; paginación con números de página.
- **Menú y buscador:** "Tickets" (personal) y "Mis tickets" (Solicitante) apuntan al mismo listado (`navigation.py`) y se marcan activas también en el detalle. El buscador de la barra superior (`layouts/app.html`, visible desde pantallas medianas) envía `q` a este listado con `vista=todos`, para que un ticket cerrado también se encuentre.

---

### Filtros de asignación del listado (entrega 3 de `v0.6.0`)

Los contadores de los dashboards y de la carga de trabajo enlazan con el listado que los explica, así que el listado puede filtrar por lo que ellos cuentan. Todo vive en `tickets/queries.py` (`TicketFilters` y `listing_conditions`) y `tickets/routes/listing.py` solo lee la URL.

| Parámetro | Campo de `TicketFilters` | Quién | Qué filtra |
| --- | --- | --- | --- |
| `tecnico=<id>` | `technician_id` | personal | tickets con ese técnico **asignado ahora** (sin `fecha_desasignacion`); un ticket con dos técnicos cuenta para cada uno |
| `tecnico=ninguno` | `unassigned` | personal | tickets sin ningún técnico vigente |
| `grupo=<id>` | `group_id` | personal | tickets de ese grupo |
| `activos=1` | `active_only` | todos | «en trabajo»: ni `Resuelto` ni `Cerrado` (`active_state_condition`) |
| `revision=1` | `pending_review` | Solicitante | `Resuelto` con él como solicitante vigente (`pending_review_condition`): el creador que no figura como solicitante no puede validar y no entra |
| `cerrado_desde=AAAA-MM-DD` | `closed_from` | todos | cerrados desde ese día local (`APP_TIMEZONE`) |
| `resuelto_desde` y `resuelto_hasta` | `resolved_from` y `resolved_to` | todos | con la resolución vigente entre esos días locales, ambos incluidos (los reportes, `v0.8.0`) |
| `sla=riesgo` | `sla` | personal | próximo a vencer **o** vencido (`SlaFilter.RIESGO`) |

- **Técnico, grupo y «sin asignar» son solo del personal**, igual que el SLA: el grupo es un dato interno y un Solicitante que probara el filtro podría deducirlo. Se ignoran en la ruta y también en la consulta (`_assignment_conditions`). `revision` solo vale para un Solicitante.
- **`SlaFilter.RIESGO` no es una opción más de la partición:** es la unión de «próximo» y «vencido». `SLA_PARTITION` lista las cinco opciones que se excluyen entre sí y es lo que recorren las pruebas que comprueban que todo ticket está en exactamente una.
- **Los valores inválidos se ignoran** (un técnico o grupo que no existe, una fecha mal escrita), como en el resto de filtros, y los enlaces de pestañas y páginas los conservan.
- **Pantalla:** el personal ve las columnas **Técnico(s)** (el primero y cuántos más, o «Sin asignar») y **Grupo**; los filtros de técnico y grupo están en «Más filtros», con los técnicos y grupos desactivados marcados «(inactivo)» porque pueden conservar tickets. El Solicitante no ve ni las columnas ni esos filtros. La página sigue costando un número fijo de consultas: los técnicos se cargan en un lote más (4 en el servicio) y el grupo viaja en la consulta de la página.
- Helpers reutilizables: `has_current_technician(technician_id=None)`, `active_state_condition()`, `pending_review_condition(user)`, `list_technician_options()` y `list_group_options()`.

---

### Dashboard del Solicitante (entrega 4 de `v0.6.0`)

`GET /dashboard` despacha por rol (`main/routes.py`): el Solicitante recibe `main/dashboard_requester.html`; el personal recibe `main/dashboard_staff.html` (ver «Dashboard operacional del personal»). Las consultas viven en `src/workdesk/dashboard/requester.py` (`requester_dashboard(user, now=None)` devuelve un `RequesterDashboard`). Reglas de la fase en `docs/12` (fase 6) y diseño en `docs/11` (UI-002).

- **Un único `COUNT ... FILTER`** calcula los cinco números sobre `visible_tickets_condition(user)`: *abiertos* (no `Cerrado`, igual que el listado), *en progreso* (`EN_PROGRESO`), *requieren tu revisión* (`pending_review_condition`: `Resuelto` con él como solicitante vigente), *cerrados recientemente* (`Cerrado` desde `hoy − 7 días`, día local, `CLOSED_WINDOW_DAYS`) y *actualizados hoy* (abiertos con `coalesce(fecha_modificacion, fecha_creacion)` de hoy; es un dato de apoyo, sin enlace propio).
- **Cada contador enlaza con el listado que lo explica y su cifra es el total de ese listado:** abiertos → `/tickets`; en progreso → `?estado=<id>`; revisión → `?revision=1&vista=todos`; cerrados → `?vista=cerrados&cerrado_desde=<día>`. Un test lo comprueba para los seis solicitantes de demostración.
- **El día de «hoy»** sale de `sla.periods.current_time()` convertido a `APP_TIMEZONE` (los tests lo fijan con `now=`).
- **Aviso de revisión:** con un solo ticket pendiente enlaza con su detalle («Revisar resolución»); con varios, con el listado filtrado. `pending_ticket` es el que se resolvió más recientemente.
- **Mis tickets recientes:** `list_tickets(..., sort=SORT_UPDATED, per_page=5, load_technicians=True)` (`list_tickets` ganó `per_page` y `load_technicians`: el Solicitante ve «Atendido por», nunca el grupo). **Notificaciones recientes:** `list_notifications(user, per_page=5)`.
- **No muestra SLA, grupos, carga ni métricas globales** (RN-169, UI-002): un test busca esos textos en la respuesta de cada solicitante.
- **Componentes para el resto de dashboards:** macro `kpi_card` en `_ui_macros.html` (toda la tarjeta es un enlace; `tone` y `alert`), hoja `static/css/dashboard.css` (cargada por el bloque `styles` del layout) y tres tokens nuevos en `app.css`: `--wd-success-soft`, `--wd-warning-soft` y `--wd-danger-soft`. Ningún color escrito a mano. Estados vacíos: «Todavía no tienes tickets» y «No tienes notificaciones».
- **Seed de demostración:** 11 tickets nuevos al final de la lista (87 en total): una solución por revisar para cada uno de los seis solicitantes, tres cierres confirmados y dos tickets en progreso. La prueba de pantallas ya no fija el total (usa `len(DEMO_TICKETS)`).
- **Tests:** área nueva `dashboards` (`pytest -m dashboards`, `tests/test_dashboard_requester.py`).

---

### Carga de trabajo (consultas) (entrega 5 de `v0.6.0`)

Paquete `src/workdesk/workload/` (`queries.py`): `workload_overview(user, filters=None, now=None)` devuelve un `WorkloadOverview` con el resumen, la carga por técnico, la carga por grupo y las prioridades. **Todavía no hay pantalla ni ruta** (entrega 6). Reglas de la fase en `docs/12` (fase 6) y `docs/06` (RN-24 a RN-30 y RN-87). Sin migraciones.

- **Definiciones (una sola vez, en `workload/queries.py`):** *activo* = ni `Resuelto` ni `Cerrado` (`active_state_condition`); *asignado* = asignación vigente (sin `fecha_desasignacion`); *sin asignar* = activo sin técnico vigente; *crítico* = prioridad de código `CRITICA` (`CRITICAL_PRIORITY_CODE`, en `models/prioridad.py`); *SLA en riesgo* = próximo + vencido (se cuentan aparte y `at_risk` los suma).
- **Cada cifra es el total del listado al que enlaza** (filtros `tecnico`, `grupo`, `activos`, `sla`, `prioridad` y `estado`). Un test lo comprueba para los totales, para cada técnico y para cada grupo con los tickets de demostración.
- **Un ticket con varios técnicos cuenta en cada uno y una sola vez en los totales:** la suma por técnico puede superar al total (`WorkloadSummary.assigned` son los tickets únicos). Un test lo demuestra con la asignación doble de la demostración.
- **Quién aparece:** todos los técnicos activos, también sin tickets (carga cero), y los técnicos desactivados que aún conservan trabajo activo (son los candidatos a la reasignación masiva). Un técnico desactivado sin trabajo no aparece. Los resueltos se cuentan aparte (`resolved`) y no son carga.
- **Por grupo:** los grupos activos (aunque no tengan trabajo), los desactivados con tickets activos y una fila `group=None` («Sin grupo») si hay tickets sin grupo; entre todas reparten exactamente los tickets activos.
- **Filtros** (`WorkloadFilters`: grupo, prioridad y estado) restringen qué tickets se cuentan, igual que en el listado.
- **Número fijo de consultas:** ocho en total, aunque el equipo crezca (hay un test con 34 técnicos).
- **Solo el personal** (`can_view_workload`, en `security/authorization.py`): un Técnico ve la carga de todo el equipo, sin ranking; el Solicitante y los usuarios inactivos reciben `PermissionError`.
- **Carga alta (RN-26):** `WORKLOAD_HIGH_ACTIVE_TICKETS` (variable de entorno, 10 por defecto, validada al iniciar; 0 desactiva la marca) marca con `high=True` a quien tiene ese número de tickets activos o más. **Solo informa:** no bloquea ni avisa. Desde `v0.7.0` se cambia desde la administración.
- **Seed de demostración:** 21 tickets nuevos al final de la lista (108 en total) repartidos entre los cuatro técnicos y los tres grupos: críticos, en espera, uno con dos técnicos, otros sin asignar y sin grupo. Con la configuración por defecto, Valentina Pizarro queda en 10 tickets activos y aparece con carga alta.
- **Tests:** `tests/test_workload_queries.py` en el área `dashboards`.

---

### Carga de trabajo (pantalla) (entrega 6 de `v0.6.0`)

Blueprint `workload` (`/workload`, `src/workdesk/workload/routes.py`), registrado en `create_app()`. **Solo `STAFF_ROLES`** (`roles_required`: 403 al Solicitante, login al anónimo) y la entrada «Carga de trabajo» del menú (`navigation.py`) solo la ven Técnico, Supervisor y Administrador. Plantilla `workload/index.html` y hoja `static/css/workload.css` (solo tokens `--wd-*`). Los datos vienen de `workload_overview` (ver «Carga de trabajo (consultas)»). Sin migraciones.

- **Cuatro tarjetas** (`kpi_card`): *Tickets activos* (con «N asignados · M sin asignar»), *Sin asignar*, *Críticos* y *SLA en riesgo* (con vencidos y próximos). Cada una enlaza con el listado que la explica.
- **Carga por técnico:** activos, en progreso, en espera, críticos y SLA en riesgo (con los vencidos entre paréntesis), todo con enlace al listado cuando no es cero, y una barra de distribución por prioridad. La barra es **comparativa** (su largo es relativo al técnico con más tickets activos, no una capacidad) y tiene texto equivalente (`aria-label`); los colores son tokens. Insignias «Inactivo» y «Carga alta» (con texto y una nota que dice que no impide asignar).
- **Carga por grupo:** activos, sin asignar, críticos y SLA en riesgo; «Sin grupo» no enlaza (el listado no filtra por «sin grupo»).
- **Un ticket con varios técnicos** cuenta en cada uno: una nota sobre la tabla explica que la suma puede superar al total.
- **Filtros** (por URL, valores inválidos ignorados): `grupo`, `prioridad` y `estado` (solo los activos) restringen qué se cuenta y **se conservan en los enlaces** al listado, así que cada cifra sigue siendo el total de su listado; `tecnico`, `q` (nombre, apellido o usuario) y `orden` (`activos`, `criticos`, `riesgo`, `nombre`) solo afectan a la tabla por técnico, no a los indicadores del equipo.
- **Tests:** `tests/test_workload_screen.py` (área `dashboards`) lee los enlaces de la propia página, los vuelve a resolver con los filtros del listado y exige que su total sea la cifra mostrada, también con filtros. Las pantallas se añadieron a `test_pages_smoke`, `test_layout` y `test_route_authorization`.
- **Reasignación:** el Supervisor y el Administrador ven el botón «Ir a reasignación» y un enlace «Reasignar» junto a cada técnico con tickets activos (ver «Reasignación masiva (pantallas)»).

---

### Dashboard operacional del personal (entrega 7 de `v0.6.0`)

`GET /dashboard` para Técnico, Supervisor y Administrador (`main/routes.py`) renderiza `main/dashboard_staff.html` con `staff_dashboard(user, now=None)` (`src/workdesk/dashboard/staff.py`). Solo el personal: un Solicitante recibe `PermissionError` (y su propio dashboard). Reglas de la fase en `docs/12` y diseño en `docs/11` (UI-002).

- **Seis tarjetas** (`kpi_card`), todas con enlace y todas con la regla «la cifra es el total de su listado»: *Tickets abiertos* (no `Cerrado`, `/tickets`), *Sin asignar*, *Críticos*, *Fuera de SLA* (`activos=1&sla=vencido`), *Próximos a vencer* (`activos=1&sla=proximo`) y *En espera*. Las cinco últimas salen de `workload_overview(...).summary` (mismas definiciones y cifras que la carga de trabajo); *abiertos* es un `COUNT` aparte. **Un único `now`** decide todo el SLA de la pantalla.
- **Aviso** (`dashboard-alert`) si hay tickets críticos sin asignar, con enlace al listado.
- **Tickets abiertos prioritarios:** 8 tickets en trabajo con `list_tickets(..., sort=SORT_PRIORITY_SLA)`: prioridad descendente y, dentro de cada una, `sla_urgency_order()`. `SORT_PRIORITY_SLA` (`prioritarios`) no se ofrece en el listado (es solo del personal y la pantalla solo admite los órdenes que lista). El SLA de la página se evalúa por lotes (`evaluate_tickets_sla`).
- **Carga compacta:** los 5 técnicos con más tickets activos, la marca «Carga alta» y los sin asignar, con enlaces al listado y a `/workload`.
- **Actividad reciente** (`recent_activity`): los últimos 10 eventos con `visible_tickets_condition` y `visible_history_condition`; solo el nombre del evento, el ticket, quién y cuándo, **nunca el contenido** de un comentario o una nota (un test lo comprueba). Para el personal incluye los eventos internos.
- **Mi trabajo** (solo el Técnico): sus tickets activos, críticos y con SLA en riesgo (enlazados a `tecnico=<yo>`) y los **resueltos por él en 7 días** (eventos `TICKET_RESUELTO` propios desde el día local de hace 7 días; sin enlace: el listado no filtra por quién resolvió).
- **Administración** (solo el Administrador): usuarios activos por rol, calendario laboral (por defecto o «configurado · versión N») y políticas de SLA activas de cuántas prioridades hay.
- **Migración `add_history_date_index`:** índice `ix_historial_ticket_fecha_hora (fecha_hora, id)` en `historial_ticket`. **Medido antes de crearlo** (tabla temporal con 250 000 eventos, sin tocar datos): la consulta de actividad reciente tardaba 79 ms sin índice y 0,09 ms con él, y crecería con el historial en cada visita de todo el personal. Se aplica con `db upgrade`; no cambia datos.
- **Presupuesto de consultas:** el dashboard del personal es la pantalla más densa (`BUDGET_STAFF_DASHBOARD` = 26 en `test_pages_smoke`; el resto, 20); el número no depende del tamaño del equipo (hay un test con 20 técnicos más).
- **Se retira** la pantalla provisional `main/dashboard.html`.
- **Tests:** `tests/test_dashboard_staff.py` (23, área `dashboards`).

---

### Reasignación masiva (servicio) (entrega 8 de `v0.6.0`)

`src/workdesk/tickets/reassignment.py`: pasar tickets de un técnico a otros en una sola operación (RF-034 y RF-035; RN-30, RN-104 y RN-137 a RN-139; CU-014). Las pantallas están en «Reasignación masiva (pantallas)». Sin migraciones. Nada hace commit: lo confirma quien llama.

- **API:** `reassign_tickets(actor, source_id=, moves=[(id del ticket, id del técnico destino), ...], reason=)` devuelve un `ReassignmentResult` (`batch`, `source`, `moved` y `skipped` con su motivo). `distribute(ticket_ids, destination_ids)` es el reparto por defecto: por turnos, en orden de id y determinista, para que la pantalla lo muestre antes de confirmar y el servicio ejecute lo mismo.
- **Quién:** solo el Supervisor y el Administrador (`can_manage_assignments`); el servicio lo comprueba (`PermissionError`) aunque la ruta también lo haga. Un usuario inactivo no tiene permisos.
- **Errores que detienen todo** (`TicketRuleError`, sin dejar nada hecho): motivo vacío o de más de 500 caracteres (es **obligatorio**: por qué se reasigna es parte del rastro), sin movimientos, técnico de origen inexistente, destino que no es un Técnico activo o que es el propio origen, ticket repetido. El técnico de **origen puede estar desactivado** (RN-104).
- **Un ticket con problemas se omite sin frenar a los demás** (savepoint por ticket): cerrado, ya no asignado al origen (otra persona lo movió) o inexistente. Cada omisión lleva su motivo.
- **Concurrencia:** cada ticket se bloquea primero (`begin_ticket_operation`) y **en orden de id**, aunque se pida en otro: dos reasignaciones que comparten tickets no se bloquean entre sí ni duplican nada (hay un test con dos hilos y órdenes contrarios; sin el orden, falla).
- **Rastro (RF-035, RN-139):** la asignación anterior se cierra y se conserva (con `motivo_desasignacion` «Reasignación masiva: …»); el historial de cada ticket recibe `TECNICO_DESASIGNADO` y `TECNICO_ASIGNADO` (los mismos de la asignación individual, públicos) con `contexto = {lote, motivo, reasignacion_masiva, asignacion_id}`; y **una sola auditoría** `AuditAction.REASIGNACION_MASIVA` (`entidad_tipo` `tecnico`, `entidad_id` el origen) con los tickets movidos, el reparto por destino, los omitidos y el motivo. Si no se movió nada, no se audita. Si el destino ya atendía el ticket, solo se quita al origen.
- **Qué no cambia:** versión, «Actualizado», estado (un ticket `Asignado` sigue `Asignado`; uno `Nuevo` pasa a `Asignado` como en toda asignación), grupo, solicitantes, comentarios, archivos y SLA (RN-85: el reloj no depende de quién atiende). Un test lo comprueba.
- **Avisos:** un resumen a cada técnico que recibe tickets («Se te reasignaron N tickets de X») y otro al de origen, y un aviso por ticket a sus solicitantes («Tu ticket cambió de técnico»). Nunca incluyen el motivo, y no se avisa a quien ejecuta (`notifications/events.py`: `notify_bulk_reassignment` y `notify_reassignment_requesters`). El Solicitante no ve el motivo en el ticket.
- **Tests:** `tests/test_ticket_reassignment.py` (32, área `tickets`), con los tickets de demostración incluidos.

---

### Reasignación masiva (pantallas) (entrega 9 de `v0.6.0`)

Blueprint `reassignment` (`/reassign`, `src/workdesk/reassignment/routes.py`), registrado en `create_app()`. **Solo Supervisor y Administrador** (`roles_required`: 403 al Técnico y al Solicitante, también en los POST) y la entrada «Reasignación» del menú solo la ven ellos. Plantillas `reassignment/select.html`, `review.html` y `result.html`; un script de mejora progresiva (`static/js/reassignment/select-all.js`: la casilla de la cabecera marca o desmarca todos). Todo funciona sin JavaScript. Sin migraciones. Diseño en `docs/11` (UI-007).

Tres pasos, sin modales; el servicio es el de «Reasignación masiva (servicio)»:

- **`GET /reassign`:** elegir el técnico de origen (los técnicos activos y los desactivados con trabajo, con su carga: `workload_overview`; parámetro `origen`), ver sus tickets en trabajo (ni `Resuelto` ni `Cerrado`; hasta 500, con aviso si hay más) con filtros por prioridad, estado y grupo (GET), todos marcados, elegir los destinos (los técnicos activos menos el origen, con su carga actual como dato informativo, nunca como límite) y escribir el motivo (obligatorio, hasta 500).
- **`POST /reassign/review`:** valida todo a la vez (al menos un ticket y un destino, destinos activos de la lista, motivo) y, si algo falla, vuelve a mostrar el primer paso con los mensajes y la selección. Descarta los tickets que el origen ya no atiende o que ya no están en trabajo (con aviso) y, con el resto, calcula el reparto con `distribute` (por turnos, en orden de id). Muestra el resumen —origen, motivo, cuántos recibe cada técnico, con cuántos quedaría y el destino de cada ticket—. **No cambia nada.**
- **`POST /reassign/confirm`:** el resumen lleva el reparto en campos ocultos (`movimientos`, «ticket:destino») y **el servidor no confía en ellos**: `reassign_tickets` vuelve a comprobar el permiso, los destinos y cada ticket (un ticket de otro técnico, cerrado o ya movido se omite con su motivo). Un campo mal formado, sin motivo o con un destino que no es un Técnico activo no ejecuta nada y vuelve al principio con el error. Hace commit y muestra el resultado: los reasignados y los omitidos con su motivo. Un doble envío no duplica nada (el segundo omite todo: «ya no está asignado»).
- **Carga de trabajo:** el botón «Ir a reasignación» (y «Reasignar» junto a cada técnico con tickets activos) solo aparece a quien puede usar la pantalla (`can_manage_assignments`).
- **Tests:** `tests/test_reassignment_screen.py` (38, área `tickets`), con la red de seguridad de rutas (`test_route_authorization`), la del menú (`test_layout`) y la de pantallas (`test_pages_smoke`). Se comprobó con mutaciones que fallan al quitar el control de rol de la confirmación o al no revalidar los tickets.

---

### Edición de tickets (entrega 6 de `v0.3.0`)

Reglas completas en `docs/06` (RN-155). Las reglas están en `tickets/editing.py`; las rutas (`tickets/routes/editing.py`) solo orquestan.

**Políticas** (`security/authorization.py`): `can_edit_ticket(user)` y `can_change_priority(user)`, hoy iguales (Técnico, Supervisor y Administrador) pero separadas porque el diseño las nombra aparte. Que el ticket esté cerrado no es una política de rol sino una regla del ticket y la aplica el servicio.

**Rutas** (`GET, POST`): `/tickets/<n>/edit` (título, descripción, categoría y ubicación) y `/tickets/<n>/priority` (prioridad con motivo). Ambas, igual que el detalle, responden **404** si el usuario no puede ver el ticket y además **403** si lo ve pero no puede editarlo (el Solicitante). Con un ticket cerrado vuelven al detalle con un aviso, también desde el GET. El detalle muestra los botones "Editar" y "Cambiar prioridad" solo al personal y mientras el ticket no esté cerrado (solo presentación: la autorización real está en las rutas).

**Servicio** (`tickets/editing.py`, sin commit):

- `update_ticket(ticket, actor=, expected_version=, title=, description=, category_id=, location_id=)`: mismas reglas de título y descripción que la creación (`clean_title_and_description`, compartida con `create_ticket`). La categoría y la ubicación nuevas deben estar activas, pero las que el ticket ya tiene pueden conservarse aunque se hayan desactivado. Solo aplica y registra lo que cambió; devuelve `False` si no hay cambios. Registra `TICKET_MODIFICADO` (título, descripción y ubicación, con los valores anterior y nuevo solo de lo cambiado) y, si cambia la categoría, `CATEGORIA_CAMBIADA` con los nombres.
- `change_priority(ticket, actor=, expected_version=, priority_id=, reason=)`: motivo obligatorio (recortado, máx. 500 caracteres), prioridad nueva activa y distinta de la actual (la misma prioridad devuelve `False`, sin cambio ni registro). Registra `PRIORIDAD_CAMBIADA` con un resumen de la prioridad anterior y la nueva (id, código y nombre) y el motivo en `contexto`.
- **Ticket cerrado:** `TicketClosedError` (definido en `tickets/versioning.py`). Hoy nadie puede cerrar tickets desde la interfaz; la regla queda aplicada para cuando exista el cierre (`v0.4.0`).
- **Control de versión:** `apply_ticket_changes` (en `tickets/versioning.py`, junto con `TicketClosedError` y `TicketConflictError`, compartido con los cambios de estado) hace un único `UPDATE ... WHERE id = :id AND version = :esperada` que aplica los cambios, sube `version` en uno y registra quién y cuándo (`usuario_modificacion_id`, `fecha_modificacion`). Si no coincide ninguna fila se lanza `TicketConflictError`. Si dos guardados llegan a la vez, el segundo espera al primero y, al reevaluar la condición, ya no encuentra la versión esperada. Un guardado con dos eventos (datos y categoría) sube la versión una sola vez.
- **Conflicto en la interfaz:** los formularios llevan la versión con la que se abrieron en un campo oculto. Ante un conflicto se vuelve al formulario con los datos actuales y un aviso (lo escrito se pierde, a propósito: reenviarlo pisaría el cambio ajeno sin haberlo visto). El bloqueo temporal de edición queda para `v0.4.0`.

**Formularios** (`tickets/forms.py`): `_TicketFieldsForm` concentra los campos comunes a la creación y a la edición; `TicketForm` (creación), `TicketEditForm` y `PriorityChangeForm`, estos dos con la versión como campo obligatorio. La prioridad no se puede cambiar desde la edición de datos.

**Historial en el detalle:** `describe_history_changes(entry)` devuelve las líneas de lo que cambió (`Título: «a» → «b»`, `Descripción modificada.`, `Ubicación: — → «c»`, `Categoría: …`, `Prioridad: …`) y **nunca incluye el motivo**. La ruta del detalle pasa el motivo a la plantilla solo si el usuario es del personal: el Solicitante ve qué cambió, no por qué. La descripción completa no se repite en el historial. El resumen del detalle muestra también "Actualizado" (`Ticket.fecha_actualizacion`).

---

### Bloqueo temporal de edición (entrega 11 de `v0.4.0`)

Reglas completas en `docs/06` (RN-163), `docs/09` (28.2) y `docs/10` (secciones 71 a 77). El servicio está en `tickets/locking.py`; las rutas (`tickets/routes/editing.py`) solo orquestan. **Incluye una migración** (`create_ticket_edit_locks_table`). Es una mejora de la experiencia: la barrera de integridad sigue siendo `tickets.version`.

**Modelo** (`models/edit_lock.py`, `TicketEditLock`, tabla `bloqueos_edicion_tickets`): `ticket_id`, `usuario_id`, `fecha_inicio` (la pone la base de datos), `fecha_expiracion` y `fecha_liberacion`. `CHECK` de expiración posterior al inicio y de liberación no anterior al inicio; **índice único parcial** `(ticket_id) WHERE fecha_liberacion IS NULL` (nunca dos bloqueos no liberados del mismo ticket) e índice por usuario. Las claves foráneas son `ON DELETE RESTRICT`. Un bloqueo está **vigente** si no se liberó y su expiración es futura.

**Servicio** (`tickets/locking.py`, sin commit):

- `acquire_edit_lock(ticket, actor) -> EditLockStatus(lock, mine)`: bloquea la fila del ticket (`lock_ticket`) para serializar a quienes adquieren a la vez; si ya es del actor, renueva su expiración (también si había expirado pero nadie lo tomó); si lo tiene otra persona y está vigente, devuelve el suyo con `mine=False`; si el que había expiró, lo **libera de forma lógica** y crea el nuevo en la misma transacción. Es idempotente: **renovar y adquirir son la misma operación**.
- `release_edit_lock(ticket, actor) -> bool`: libera el del actor; nunca toca el de otra persona; liberar sin tener bloqueo no es un error.
- `current_edit_lock(ticket)`: el bloqueo vigente (de quien sea) con la persona cargada, sin modificar nada; sirve para el aviso del detalle.
- Los tiempos salen de `clock_timestamp()` de la base de datos, no del reloj del servidor web.

**Rutas.** `edit_ticket` y `change_ticket_priority` adquieren el bloqueo al empezar (`_hold_edit_lock`, que confirma en ese momento): si es de otra persona, responden con la pantalla de solo lectura `edit_locked.html` (200; un POST añade «No se guardó nada: otra persona está editando este ticket.» y no guarda); al guardar con éxito liberan el bloqueo en la misma transacción. Un error de validación o un conflicto de versión no lo liberan. Dos rutas JSON, solo POST y con CSRF (cabecera `X-CSRFToken` o campo `csrf_token`): `POST /tickets/<n>/lock/renew` (200 `{"ok": true}`; 409 con la forma común de error: `lock_held` y el mensaje «X está editando este ticket.», o `ticket_closed` si el ticket está cerrado; ver "Respuestas JSON y cabeceras de seguridad") y `POST /tickets/<n>/lock/release` (`{"ok": true, "released": bool}`). Ambas: 404 si no se ve el ticket, 403 si no puede editarlo (el Solicitante).

**Pantalla.** `edit.html` y `priority.html` llevan en el formulario `data-edit-lock` y las URL, el token y el latido; el parcial `_edit_lock_notice.html` explica que el ticket queda reservado y trae el aviso rojo (oculto) del bloqueo perdido. `static/js/tickets/edit-lock.js` (mejora progresiva, sin dependencias externas) renueva cada `data-lock-heartbeat` segundos, libera al salir con `sendBeacon` salvo que se esté enviando el formulario y, si el servidor responde 409, avisa y desactiva el botón de guardar. El detalle muestra «X está editando este ticket» solo al personal que podría editar y nunca a quien tiene el bloqueo.

**Configuración:** `EDIT_LOCK_TTL_SECONDS` (120) y `EDIT_LOCK_HEARTBEAT_SECONDS` (45), variables de entorno validadas al iniciar (enteros mayores que cero y el latido menor que la duración); desde `v0.7.0` se cambian desde la administración.

**Seed demo:** no cambia: un bloqueo es un estado transitorio y no tiene sentido sembrarlo.

---

### Relaciones y duplicados (entrega 10 de `v0.4.0`)

Reglas completas en `docs/06` (RN-162) y `docs/09` (19). El servicio está en `tickets/relations.py` y las rutas (`tickets/routes/relations.py`) solo orquestan. **Incluye una migración** (`create_ticket_relations_tables`).

**Modelos.** `TipoRelacionTicket` (`models/tipo_relacion.py`, tabla `tipos_relacion_ticket`, con `CatalogAuditMixin`; `codigo` único, `nombre`, `descripcion` y `es_simetrica`) y `RelationType` (`DUPLICADO` y `RELACIONADO`). `TicketRelation` (`models/ticket_relation.py`, tabla `tickets_relaciones`): `ticket_origen_id`, `ticket_destino_id`, `tipo_relacion_id`, `comentario`, `usuario_creacion_id`, `fecha_creacion` (la pone la base de datos), `activo`, `fecha_desactivacion` y `usuario_desactivacion_id`. En `DUPLICADO` el origen es el ticket duplicado y el destino el principal; en `RELACIONADO` el par se guarda con el id menor primero. Restricciones: origen distinto de destino, coherencia de la desactivación y un **índice único parcial sobre el par vigente** (`least(origen, destino)`, `greatest(origen, destino)` y el tipo, `WHERE activo`) que impide repetir una relación aunque se invierta. Las claves foráneas son `ON DELETE RESTRICT`. Esa migración se escribió con el índice funcional (Alembic lo genera bien) y `db check` queda limpio.

**Datos iniciales.** `seed-catalogs` carga los dos tipos (`INITIAL_RELATION_TYPES`; el comando informa `tipos de relación: N`). Quien tenga una base anterior debe volver a ejecutarlo. No hay pantalla de administración: los tipos son estructurales.

**Política** (`security/authorization.py`): `can_manage_relations(user)` (Técnico, Supervisor y Administrador; sirve para ver y para gestionar). Que el ticket esté abierto lo aplica el servicio.

**Servicio** (`tickets/relations.py`, sin commit):

- `list_relations(ticket)`: las relaciones vigentes con el otro ticket (y su estado), el tipo y quién la creó en **una sola consulta** (hay un test); devuelve `RelationView(kind, relation, other, removable)` con `kind` `duplicado_de` (este ticket es duplicado de `other`), `principal_de` (`other` es duplicado de este) o `relacionado`. `removable` es falso para la relación de un duplicado que sigue cerrado.
- `add_relation(ticket, other_number, *, actor, comment=)`: empieza con `begin_ticket_operation` (el ticket debe estar abierto); el otro, por su número, en cualquier estado; no consigo mismo ni repetida (comprobación más índice único con savepoint). Registra `RELACION_AGREGADA` (interno, solo en este ticket).
- `remove_relation(ticket, relation_id, *, actor)`: eliminación lógica bajo `SELECT ... FOR UPDATE` de la relación (dos personas que la quitan a la vez la quitan una sola vez; hay un test con dos hilos). Un duplicado cerrado no se quita. Registra `RELACION_ELIMINADA`.
- `mark_duplicate(ticket, principal_number, *, actor, expected_version, comment=)`: bloquea las dos filas **en orden de id**, valida que no haya cadenas ni ciclos (el principal no es duplicado, el ticket no es principal de otros y no figura ya como duplicado), crea la relación, registra `RELACION_AGREGADA` y cierra el ticket con `change_state(..., action=CIERRE_DIRECTO, close_reason_code="DUPLICADO", extra_context={"duplicado_de", "relacion_id"})`. Reutiliza así el único camino de cierre (la regla «cerrado ⇒ fecha y motivo» de la entrega 9). `change_state` ganó los parámetros `close_reason_code` y `extra_context`, que no usa ninguna pantalla: solo este flujo; el motivo es estructural, como los demás que fija el flujo, y solo el cierre directo lo admite.
- `parse_ticket_number` acepta `12` o `#12`.

**Pantallas** (404 si el usuario no ve el ticket, 403 si es Solicitante; un ticket cerrado vuelve al detalle con un aviso salvo la pantalla de relaciones, que sigue visible): `GET /tickets/<n>/relations`, `POST /tickets/<n>/relations/add`, `GET, POST /tickets/<n>/relations/<id>/remove` (confirmación) y `GET, POST /tickets/<n>/duplicate` (confirmación; lleva la versión y conserva lo escrito ante un error). El detalle muestra la tarjeta **Relaciones (n)** solo al personal. Formularios: `RelationForm` y `DuplicateForm`. `TICKET_SCREENS` incluye las tres pantallas.

**Historial.** `RELACION_AGREGADA` y `RELACION_ELIMINADA` son **internos** (el Solicitante no los recibe) y se registran solo en el ticket desde el que se actúa (`valor_nuevo` o `valor_anterior` con `{relacion_id, tipo, ticket, titulo}`; `contexto["relacion_id"]`). El cierre de un duplicado es `TICKET_CERRADO` (público, motivo «Duplicado») con `contexto["duplicado_de"]`: el Solicitante ve que se cerró como duplicado, pero no de cuál.

**Seed demo:** `DemoAdjustment` admite `relacionar` y `duplicado_de` (la clave de otro ticket de la lista, anterior y más antiguo), con cuatro tickets nuevos (76 en total; ver "Detalle de los comandos").

---

### Resolución, validación, cierre y reapertura (entrega 9 de `v0.4.0`)

Reglas completas en `docs/06` (RN-161) y `docs/09` (16.1). Todas las acciones son cambios de estado y pasan por `change_state` (`tickets/lifecycle.py`; la sección "Estados y transiciones" describe el mecanismo común). **Incluye una migración** (`create_validations_table`).

**Modelo** (`models/validation.py`, `Validation`, tabla `validaciones`): `ticket_id`, `solicitante_id`, `ciclo_resolucion`, `tipo_validacion` (`ValidationType`: `ACEPTADA` o `RECHAZADA`), `motivo_rechazo`, `comentario_adicional` y `fecha_validacion` (la pone la base de datos). `CHECK` de ciclo mayor o igual a 1, de tipo válido y de que un rechazo siempre lleve motivo no vacío; `UNIQUE (ticket_id, solicitante_id, ciclo_resolucion)`. No hay tabla de resoluciones: el ciclo en curso es el número de eventos `TICKET_RESUELTO` del ticket (cada entrada a `Resuelto` abre uno nuevo). `Ticket.motivo_cierre` es una relación nueva.

**Acciones** (`STATE_ACTIONS`, además de las operativas):

| Acción (`slug`) | Quién | Desde → hacia | Texto |
| --- | --- | --- | --- |
| `RESOLVER` (`resolve`) | personal | Nuevo, Asignado, En progreso o En espera → Resuelto | explicación de la solución, opcional, máx. 2000, en `tickets.resolucion` |
| `CIERRE_DIRECTO` (`close`) | personal | los mismos cuatro → Cerrado | opcional, solo personal; motivo `CIERRE_DIRECTO` (por defecto) o `CANCELACION` |
| `CONFIRMAR` (`confirm`) | un solicitante vigente | Resuelto → Cerrado | comentario opcional (en `validaciones`); motivo `RESOLUCION_VALIDADA` |
| `RECHAZAR` (`reject`) | un solicitante vigente | Resuelto → En progreso | **obligatorio**, público; limpia la resolución |
| `CIERRE_EXCEPCIONAL` (`close-exceptional`) | Supervisor y Administrador | Resuelto → Cerrado | **obligatorio**, solo personal; motivo `CIERRE_EXCEPCIONAL` |
| `REABRIR` (`reopen`) | personal siempre; un solicitante vigente solo un ticket **Cerrado** dentro de `REOPEN_WINDOW_DAYS` desde el cierre | Resuelto o Cerrado → En progreso | sin texto |

**Políticas** (`security/authorization.py`): `can_resolve_ticket`, `can_close_directly`, `can_close_exceptionally`, `is_current_requester` (Solicitante activo con participación vigente, sin `fecha_retiro`), `can_validate_resolution(user, ticket)` y `can_reopen_ticket(user, ticket, now=, window_days=)`. `CLOSED_STATE` y `RESOLVED_STATE` repiten los códigos de estado para que ese módulo no dependa de los modelos (un test comprueba que coinciden). Las políticas de las acciones de estado tienen ahora la firma `(usuario, ticket)` (`_by_role` adapta las que solo miran el rol).

**La regla del cierre.** Un ticket `CERRADO` siempre tiene fecha y motivo de cierre (lo que antes quedó pendiente de esta entrega). Todo cierre pasa por `_closing_changes` y toda salida de `Resuelto` o `Cerrado` hacia el trabajo (`RECHAZAR` y `REABRIR`) por `_CLEARED_FIELDS`, en el mismo `UPDATE` versionado que cambia el estado: no hay otro camino que escriba esos campos, así que nunca queda un ticket cerrado sin fecha ni motivo, ni uno abierto con datos de cierre. Los motivos de la confirmación y del cierre excepcional son estructurales (se buscan por código aunque estén desactivados, para que desactivarlos en el catálogo no impida cerrar); los del cierre directo deben estar activos y solo se ofrecen `CIERRE_DIRECTO` y `CANCELACION`. `DUPLICADO` (entrega 10) e `INACTIVIDAD` (`v0.5.0`) no se pueden elegir.

**Servicio.** `change_state(..., close_reason_id=)` añade el motivo de cierre. Tras bloquear el ticket y refrescar sus solicitantes: un ticket cerrado solo admite `REABRIR` (el resto lanza `TicketClosedError`), la versión debe coincidir, **la política de la acción se vuelve a comprobar** (`StateTransitionError`: «No puedes realizar esta acción sobre este ticket.», pues una confirmación registra al actor como solicitante) y debe existir la transición activa. Dos solicitantes que confirman a la vez cierran el ticket una vez (el segundo recibe `TicketClosedError`; hay un test con dos hilos). `list_close_reasons(info)` entrega los motivos que ofrece la pantalla.

**Historial.** Cada acción deja su evento propio, con los estados anterior y nuevo, en vez de `ESTADO_CAMBIADO` (que queda para las acciones operativas): `TICKET_RESUELTO` (`valor_nuevo` con `resolucion` y `ciclo`), `VALIDACION_ACEPTADA` y `VALIDACION_RECHAZADA` (con `contexto["validacion_id"]` y, en el rechazo, `motivo_rechazo`), `TICKET_CERRADO` (`valor_nuevo["motivo_cierre"]` y `contexto["motivo_cierre"]`) y `TICKET_REABIERTO` (`contexto["desde"]`). Confirmar deja `VALIDACION_ACEPTADA` y luego `TICKET_CERRADO`; rechazar, `VALIDACION_RECHAZADA` y luego `TICKET_REABIERTO`. Los cinco son **públicos**. El texto de un cierre directo o excepcional va en `contexto["motivo"]` (solo lo ve el personal); el motivo de un rechazo, en `contexto["motivo_rechazo"]` (lo ve quien ve el ticket). `describe_history_changes` muestra el cambio de estado, la resolución y el motivo de cierre.

**Pantallas** (`GET, POST /tickets/<n>/status/<slug>`; 404 si no se ve el ticket, 403 si la política de la acción no lo permite, aviso si la acción ya no corresponde al estado; un ticket cerrado solo abre `reopen`). La pantalla (`state_change.html`) muestra, según la acción, el selector de motivo de cierre y el campo de texto (etiqueta, obligatoriedad y límite de `StateActionInfo`); `StateChangeForm` recibe esos datos y valida el límite y la obligatoriedad. La cabecera del detalle ofrece los botones de estado (principales o secundarios según `StateActionInfo.primary`); confirmar y rechazar no son botones de cabecera: el solicitante los ve en el aviso de `Resuelto` (UI-005A). El detalle añade la tarjeta **Resolución** y, en el resumen, **Fecha de resolución** y **Fecha de cierre** (esta con su motivo). `_render_detail` separa `validation_actions` de `state_actions`.

**Configuración:** `REOPEN_WINDOW_DAYS` (30, variable de entorno validada al iniciar como los límites de sesión; desde `v0.7.0` se cambia desde la administración).

**Seed demo:** `DemoAdjustment` admite `motivo_cierre` y las acciones `RESOLVER`, `CIERRE_DIRECTO`, `CIERRE_EXCEPCIONAL`, `CONFIRMAR`, `RECHAZAR` y `REABRIR` en `estado` (ver "Detalle de los comandos"), con siete tickets nuevos (72 en total).

---

### Archivos adjuntos (entrega 8 de `v0.4.0`)

Reglas completas en `docs/06` (RN-160), `docs/09` (18.1) y `docs/10` (secciones 61 a 69). Los archivos se tratan en `tickets/storage.py` (sin base de datos); lo común a tickets, tareas y proyectos (guardar, descargar, previsualizar y el ZIP), en `attached_files.py` desde `v2.0.0`; y las reglas de los tickets, en `tickets/attachments.py`; las rutas solo orquestan. **Incluye una migración** (`create_attachments_table`).

**Modelo** (`models/attachment.py`, `Attachment`, tabla `archivos`): `ticket_id`, `comentario_id` (opcional: el adjunto de un comentario o nota hereda su visibilidad), `nombre_original` (depurado, solo metadato), `nombre_interno` (UUID, único), `ruta_archivo` (relativa), `mime_type` (deducido de la extensión), `tamano_bytes`, `hash` (SHA-256), `usuario_subida_id`, `fecha_subida`, y la eliminación lógica (`activo`, `fecha_eliminacion`, `usuario_eliminacion_id`). `CHECK` de tamaño y de coherencia de la eliminación.

**Almacenamiento** (`tickets/storage.py`): lista blanca `ALLOWED_TYPES` (`png`, `jpg`, `jpeg`, `gif`, `pdf`, `txt`, `log`, `csv`, `docx`, `xlsx`, `pptx` y, desde `v0.9.0`, `webp` y los comprimidos `zip`, `7z`, `rar`, `tar`, `gz`, `tgz`, `bz2`, `xz` y `zst`, que nunca se abren en el servidor) con comprobación de la firma de bytes (los de texto, sin bytes nulos); el MIME declarado por el cliente se ignora. `store_upload` escribe por bloques en `UPLOADS_DIR/_tmp`, calcula el SHA-256 y comprueba el tamaño mientras lee, y solo entonces mueve el archivo a `AAAA/MM/<uuid>`; un rechazo no deja nada. `absolute_path` resuelve contra la raíz y rechaza rutas que salgan de ella. `clean_filename` quita directorios y caracteres de control. `MAX_FILES_PER_REQUEST` = 5.

**Configuración:** `UPLOAD_MAX_BYTES` (10 MB), `UPLOAD_MAX_FILES_PER_TICKET` (20) y `UPLOADS_DIR` (por defecto `instance/uploads`); las dos primeras se validan al iniciar. `MAX_CONTENT_LENGTH` se calcula con ellas y una petición mayor responde 413 (`errors.py`). En los tests, `UPLOADS_DIR` es un directorio temporal (fixture `app`).

**Políticas** (`security/authorization.py`): `can_attach_files` (quien comenta públicamente), `can_view_attachment` (hereda la visibilidad del comentario y se oculta si este se elimina) y `can_delete_attachment` (el Supervisor y el Administrador siempre; el resto, los que subieron ellos dentro de `COMMENT_EDIT_WINDOW_MINUTES`). `visible_attachments_condition` es el equivalente SQL de `can_view_attachment`; un test comprueba que coinciden.

**Servicio** (`tickets/attachments.py`, sin commit; empieza con `begin_ticket_operation`): `add_attachments(ticket, actor=, uploads=, comment=)` valida cantidad por envío y por ticket, guarda, registra `ARCHIVO_ADJUNTADO` por archivo con la visibilidad del comentario y, si algo falla, no deja archivos físicos; `delete_attachment` (lógica, conserva el archivo) registra `ARCHIVO_ELIMINADO`; `discard_files(rutas)` borra los físicos si la transacción no se confirma (las rutas lo llaman ante un fallo de la base de datos). No sube la versión del ticket.

**Rutas** (404 si no se ve el ticket o el archivo —nota interna para un Solicitante, otro ticket o eliminado—, 403 si se ve y no se puede actuar; un ticket cerrado vuelve al detalle con un aviso):

- `POST /tickets/<n>/attachments`: sube a la tarjeta «Archivos».
- `POST /tickets/<n>/comments` admite también `archivos`: cuelgan del comentario; si uno no es válido no se guarda ni el comentario y se vuelve al detalle con el texto.
- `GET /tickets/<n>/attachments/<id>/download`: descarga autenticada, siempre `attachment`, `X-Content-Type-Options: nosniff` y sin caché; funciona también en un ticket cerrado. Un archivo físico que falta responde 404.
- `GET, POST /tickets/<n>/attachments/<id>/delete`: confirmación.

**Detalle:** tarjeta «Archivos (n)» bajo «Actividad» (lista, formulario y límites) y los adjuntos de cada comentario bajo él (macro `file_list`). Desde `v0.9.0` es la pestaña **Archivos**, con todos los que la persona puede ver (ver «Rediseño, archivos y sugerencias» en `docs/14_historial_de_implementacion.md`, sección 5).

**Seed demo:** `DemoAdjustment.adjunto = (nombre, texto)` con dos tickets nuevos (65 en total).

---

### Comentarios y notas internas (entrega 7 de `v0.4.0`)

Reglas completas en `docs/06` (RN-159) y `docs/09` (17.1). Las reglas están en `tickets/comments.py`; las rutas (`tickets/routes/comments.py`) solo orquestan. **Incluye una migración** (`create_comments_table`).

**Modelo** (`models/comment.py`, `Comment`, tabla `comentarios`): una única entidad para los dos tipos (`CommentType`: `PUBLICO` e `INTERNO`, la nota interna). Campos: `ticket_id`, `autor_usuario_id`, `tipo`, `contenido` (TEXT; el límite de 5000 caracteres, `MAX_COMMENT_LENGTH`, lo comprueban el servicio y el formulario), `fecha_creacion`, `fecha_modificacion`, `usuario_modificacion_id`, `editado`, `activo`, `fecha_eliminacion` y `usuario_eliminacion_id` (la eliminación es lógica). Restricciones: tipo válido, contenido no vacío, coherencia de la eliminación (activo sin datos de eliminación; eliminado con fecha) y `editado` solo con fecha de modificación; claves foráneas `ON DELETE RESTRICT` e índice `(ticket_id, fecha_creacion)`. Las horas las pone la base de datos. `Comment.es_nota_interna` evita comparar cadenas en las plantillas.

**Políticas** (`security/authorization.py`):

- `can_comment_publicly(user, ticket)`: quien puede ver el ticket (el personal en todos; el Solicitante en los suyos).
- `can_write_internal_note(user)`: solo el personal.
- `can_view_comment(user, comment)`: el personal ve todos; el Solicitante, solo los públicos. Es el equivalente en Python de `visible_comments_condition`, y un test comprueba que coinciden para todos los roles, usuarios inactivos y anónimos.
- `can_edit_comment(user, comment, now=, window_minutes=)` y `can_delete_comment` (hoy la misma regla): el Supervisor y el Administrador, cualquier comentario visible y sin plazo; el resto, solo los suyos dentro de `COMMENT_EDIT_WINDOW_MINUTES` (30 por defecto, variable de entorno validada al iniciar como los límites de sesión; desde `v0.7.0` se cambia desde la administración). `INTERNAL_COMMENT_TYPE` repite el código del tipo interno para que este módulo no dependa de los modelos; un test comprueba que coincide.

**Servicio** (`tickets/comments.py`, sin commit; cada operación empieza con `begin_ticket_operation`: usuario activo, fila del ticket bloqueada y ticket no cerrado):

- `visible_comments_condition(user)` y `list_comments(ticket, viewer)` / `get_comment(ticket, comment_id, viewer)`: **el filtro por tipo está en la consulta**, nunca en la plantilla (docs/10, sección 57). `viewer` es obligatorio a propósito. `list_comments` carga el autor y su rol en una sola consulta (hay un test) y solo devuelve comentarios activos.
- `add_comment(ticket, actor=, content=, kind=)`: contenido obligatorio (se recortan los espacios y se unifican los saltos de línea). No comprueba que el actor pueda escribir ese tipo: lo hace la ruta (403).
- `edit_comment(ticket, comment_id, actor=, content=)`: devuelve `False` sin cambios. El tipo no cambia nunca. Lee el comentario de nuevo con `populate_existing` bajo el bloqueo del ticket, así que dos ediciones simultáneas se aplican una tras otra (el contenido anterior del segundo evento es el nuevo del primero).
- `delete_comment(ticket, comment_id, actor=)`: eliminación lógica; ya no se muestra a nadie.
- **Eventos del historial:** `COMENTARIO_AGREGADO`, `COMENTARIO_EDITADO` (`valor_anterior` y `valor_nuevo` con el contenido) y `COMENTARIO_ELIMINADO` (contenido y tipo anteriores), con `contexto["comentario_id"]`. Su visibilidad sigue al tipo del comentario (los de una nota interna son internos); el valor por defecto de los tres es `INTERNO`, el seguro, y el servicio indica siempre la visibilidad. `describe_history_changes` muestra solo el tipo (`Comentario público` o `Nota interna`), nunca el texto.
- **No sube la versión** del ticket ni cambia «Actualizado».

**Rutas** (404 si el usuario no ve el ticket; 404 si no ve el comentario —nota interna para un Solicitante, comentario de otro ticket o eliminado—; 403 si lo ve pero no puede actuar; un ticket cerrado vuelve al detalle con un aviso):

- `POST /tickets/<n>/comments`: publica. Si el formulario no es válido se vuelve a mostrar el detalle (`_render_detail`, compartido con el GET) con los errores y lo escrito. Una nota interna enviada por un Solicitante responde 403.
- `GET, POST /tickets/<n>/comments/<id>/edit`: pantalla con el texto actual (no hay selector de tipo).
- `GET, POST /tickets/<n>/comments/<id>/delete`: confirmación.
- Formularios (`tickets/forms.py`): `CommentEditForm` (contenido) y `CommentForm` (añade `tipo`, validado contra el vocabulario).

**Detalle:** tarjeta «Actividad (n)» entre la descripción y el historial (desde `v0.9.0`, la pestaña **Conversación**), con el formulario en línea; el personal elige «Comentario público» o «Nota interna» y el Solicitante no ve el selector. La nota interna tiene fondo y acento morados (`--wd-purple` y `--wd-purple-soft`, tokens nuevos en `app.css`), `NOTA INTERNA` y «Solo visible para soporte». Los enlaces Editar y Eliminar son solo presentación (cada ruta comprueba la autorización). El filtro de plantilla `initials` (iniciales del avatar) reutiliza `user_initials`.

**Seed demo:** `DemoAdjustment` admite `comentario` y `nota_interna` (ver "Detalle de los comandos"), con cinco tickets nuevos (63 en total).

---

### Solicitantes del ticket (entrega 6 de `v0.4.0`)

Reglas completas en `docs/06` (RN-158) y `docs/09` (14.1). Las reglas están en `tickets/requesters.py`; las rutas (`tickets/routes/requesters.py`) solo orquestan. **No hay migración:** las columnas de retiro de `tickets_solicitantes` ya existían.

**Política** (`security/authorization.py`): `can_manage_requesters(user)` (Técnico, Supervisor y Administrador; es la misma regla que `can_choose_requesters` y un test comprueba que no se separen). El Solicitante no gestiona solicitantes ni en su propio ticket.

**Servicio** (`tickets/requesters.py`, sin commit; cada operación empieza con `begin_ticket_operation`: usuario activo, fila del ticket bloqueada y ticket no cerrado):

- `add_requester(ticket, requester_id, actor=)`: la persona debe ser un usuario **activo con rol Solicitante** y no ser ya solicitante vigente (comprobación más índice único parcial con savepoint). Si estuvo retirada se crea una fila nueva. Registra `SOLICITANTE_AGREGADO` (**interno**; `valor_nuevo` con `{"usuario_id", "username", "nombre"}` y `contexto["participacion_id"]`).
- `remove_requester(ticket, participation_id, actor=, reason=)`: `participation_id` es el id de la fila de `tickets_solicitantes`. Cierra la participación (`fecha_retiro` con el `now()` de la base de datos y `retirado_por_usuario_id`) y la conserva. El motivo es opcional (máx. 500) y va en `contexto["motivo"]` del evento `SOLICITANTE_RETIRADO` (**interno**; `valor_anterior` con la persona): la tabla no tiene columna para él.
- `list_addable_requesters(ticket)`: los solicitantes activos que aún no lo son (incluye al creador si es Solicitante).
- Un ticket cerrado lanza `TicketClosedError`. Un ticket puede quedarse sin solicitantes (RN-12).
- **No sube la versión** ni toca `fecha_modificacion` («Actualizado»): quien abrió la edición antes del cambio guarda sin conflicto (hay un test). Dos altas o dos retiros simultáneos se resuelven con el bloqueo de la fila (tests con dos hilos).
- **Piezas compartidas:** `begin_ticket_operation(ticket, actor, expire=)` vive en `tickets/versioning.py` (antes era el `_begin` de `assignment.py`, que ahora la usa); `full_name` y `person_snapshot` viven en `tickets/service.py`; la limpieza de motivos (`clean_optional_reason`, `clean_required_reason` y `MAX_REASON_LENGTH`) es de `cleaning.py`, para todo el proyecto.

**Acceso al ticket.** Retirar a un solicitante le quita el acceso (`can_view_ticket` ignora las participaciones con `fecha_retiro`; la condición SQL del listado ya hacía lo mismo y un test comprueba que ambas coinciden tras agregar, retirar y volver a agregar), **salvo que además sea el creador**: el creador original conserva siempre el acceso. Quien se agrega ve el ticket y todo su historial público, también lo anterior a su incorporación. La búsqueda del personal por solicitante sigue a los cambios (un retirado deja de encontrarse).

**Rutas** (404 si el usuario no ve el ticket, 403 si lo ve y no es personal; un ticket cerrado vuelve al detalle con un aviso):

- `GET /tickets/<n>/requesters`: pantalla con los solicitantes actuales (con **Retirar**) y el selector para agregar, con el formato «Apellido, Nombre (usuario)».
- `POST /tickets/<n>/requesters/add`.
- `GET, POST /tickets/<n>/requesters/<participation_id>/remove`: confirmación con motivo opcional (`ReasonForm` de `users/forms.py`); avisa si la persona dejará de ver el ticket o si lo seguirá viendo por haberlo creado.
- Formulario: `RequesterPickForm` (`tickets/forms.py`, opciones como atributo, sin `SelectField`). `TICKET_SCREENS` (`navigation.py`) incluye las dos pantallas.

**Detalle:** el resumen del personal muestra el enlace **Gestionar** junto a **Solicitante(s)** mientras el ticket no esté cerrado (solo presentación: las rutas comprueban la autorización). `Ticket.solicitantes_vigentes` sustituye al filtro que antes hacían las plantillas. Historial: `Solicitante agregado: «…»` y `Solicitante retirado: «…»` (más `Motivo: …`), solo para el personal.

**Seed demo:** `DemoAdjustment` admite `agregar_solicitante`, `retirar_solicitante` (username de un Solicitante demo) y `motivo_retiro`. En un paso se retira primero y después se agrega; la validación simula quién es solicitante en cada paso (retirar exige que lo sea, agregar que no lo sea). Las fechas de esas filas se escriben al crear (la asociación y el retiro son las de sus eventos, con una sola actualización por fila) y se refrescan siguiendo a sus eventos (también los hechos a mano). Cuatro tickets nuevos al final de la lista (58 en total): cambio de persona en un mismo paso, alta en un ticket sin solicitantes, alta y retiro posterior, y retiro del creador. **Cambio de criterio:** `fecha_modificacion` la fija ahora solo un paso que sube la versión del ticket, como en la aplicación (antes, cualquier paso con eventos); afecta a un ticket existente, `mouse-inalambrico`, cuyo segundo paso (asignar a un técnico más) ya no la mueve.

---

### Asignación (entrega 5 de `v0.4.0`)

Reglas completas en `docs/06` (RN-157) y `docs/09` (15.1). Las reglas están en `tickets/assignment.py`; las rutas (`tickets/routes/assignment.py`) solo orquestan.

**Modelo** (`models/ticket_technician.py`, `TicketTechnician`, tabla `tickets_tecnicos`): relación N:M temporal entre tickets y técnicos con `fecha_asignacion`, `asignado_por_usuario_id`, `fecha_desasignacion`, `desasignado_por_usuario_id` y `motivo_desasignacion`. La asignación vigente es la que no tiene `fecha_desasignacion`, con índice único parcial (un técnico no figura dos veces como asignado vigente del mismo ticket; puede volver con una fila nueva), `CHECK` de fechas y los índices `(ticket_id, fecha_desasignacion)` y `(tecnico_id, fecha_desasignacion)`. Las horas las pone la base de datos (`now()`). `Ticket.tecnicos` y `Ticket.tecnicos_vigentes` las exponen y `tickets.grupo_id` (FK a `grupos`, con índice) guarda el grupo.

**Políticas** (`security/authorization.py`): `can_assign_self(user)` (solo un **Técnico**: es el único rol que puede figurar como técnico de un ticket) y `can_manage_assignments(user)` (Supervisor y Administrador: asignar, quitar y reasignar a cualquier técnico, fijar el grupo y escalar).

**Servicio** (`tickets/assignment.py`, sin commit; cada operación bloquea la fila del ticket con `lock_ticket` antes de validar):

- `assign_technician(ticket, technician_id, actor=)`: el técnico debe ser un **Técnico activo** y no estar ya asignado (comprobación más índice único con savepoint). Registra `TECNICO_ASIGNADO` (público; `contexto["asignacion_id"]`). Si el ticket está `Nuevo` lo pasa a `Asignado`.
- `unassign_technician(ticket, assignment_id, actor=, reason=)`: cierra la asignación (la conserva) y registra `TECNICO_DESASIGNADO` (público). Si era el último técnico de un ticket `Asignado`, lo devuelve a `Nuevo`.
- `set_group(ticket, group_id, actor=, expected_version=)`: fija o quita (`None`) el grupo. El grupo nuevo debe estar activo; el actual puede conservarse aunque esté desactivado. Devuelve `False` si es el mismo. Sube la versión y registra `GRUPO_CAMBIADO` (**interno**). No cambia el estado.
- `escalate_ticket(ticket, actor=, expected_version=, group_id=, technician_id=, reason=)`: hay que cambiar el grupo y/o el técnico y el motivo es obligatorio (máx. 500). Un técnico nuevo **reemplaza** a los asignados (sus asignaciones se cierran con el motivo «Escalamiento.»). Sube la versión siempre y registra **un único** evento interno `TICKET_ESCALADO` con el grupo y los técnicos anteriores y nuevos y el motivo en `contexto`. Si el ticket está `Nuevo` y se asigna un técnico, pasa a `Asignado`.
- Un ticket cerrado lanza `TicketClosedError`. **Estado derivado:** `apply_derived_transition` (en `tickets/lifecycle.py`) aplica `ASIGNAR` (Nuevo → Asignado) y `DESASIGNACION` (Asignado → Nuevo) si la transición está activa, sube la versión y registra `ESTADO_CAMBIADO` con `contexto={"accion": ..., "derivado": True}`.
- **Versión:** suben `version` el grupo, el escalamiento y el estado derivado; asignar y quitar técnicos por sí solos no (son aditivos). Un test con dos hilos comprueba que dos autoasignaciones del mismo técnico producen una sola asignación y que dos técnicos que se asignan a la vez a un ticket `Nuevo` lo pasan a `Asignado` una sola vez.
- Consultas: `list_assignable_technicians`, `list_escalation_technicians` y `list_groups_for_ticket` (grupos activos más el actual aunque esté desactivado). `lock_ticket` y `begin_ticket_operation` (en `tickets/versioning.py`) son el bloqueo y el prólogo compartidos con `change_state` y con los solicitantes (ver "Solicitantes del ticket").

**Rutas** (siempre 404 si el usuario no ve el ticket y 403 si lo ve pero no puede actuar; un ticket cerrado vuelve al detalle con un aviso):

- `POST /tickets/<n>/assign-me` y `/unassign-me`: solo un Técnico (403 al resto).
- `GET /tickets/<n>/assignment` (pantalla de asignación), `POST .../assignment/technicians/add`, `POST .../assignment/technicians/<assignment_id>/remove` y `POST .../assignment/group`: Supervisor y Administrador (un Técnico solo puede usar `remove` con su propia asignación).
- `GET, POST /tickets/<n>/escalate`: Supervisor y Administrador. Fijar el grupo y escalar llevan la versión en un campo oculto; un conflicto avisa sin guardar.
- Formularios (`tickets/forms.py`): `TechnicianPickForm`, `GroupChangeForm` y `EscalationForm`, con las opciones como atributo (sin `SelectField`).

**Detalle:** el Técnico ve **Asignarme** o **Dejar ticket** (un clic, con CSRF); Supervisor y Administrador ven **Asignar**. El resumen muestra al personal **Técnico(s)** (con «(inactivo)» si corresponde) y **Grupo**, y al Solicitante solo **Atendido por** (o «Aún sin asignar»), nunca el grupo. Historial: `Técnico asignado: «…»`, `Técnico desasignado: «…»`, `Grupo: «a» → «b»` y `Ticket escalado` (con líneas de grupo y técnicos); `GRUPO_CAMBIADO` y `TICKET_ESCALADO` son internos y el Solicitante no los recibe (el filtro está en la consulta, como siempre).

**Seed demo:** `DemoAdjustment` admite `grupo` (nombre de un grupo de `seed-demo`, lo fija un Supervisor) y `asignar` (username de un técnico; lo asigna él mismo o un Supervisor). En un paso el orden es datos, prioridad, grupo, asignación y estado. La validación simula que asignar a un técnico pasa un ticket `Nuevo` a `Asignado`. Las fechas de las asignaciones se escriben al crear (la de su evento) y se refrescan con el resto, en una sola actualización por fila para que una desasignación hecha a mano nunca preceda a su asignación. Si un grupo falta o está desactivado el ticket queda sin grupo y se avisa.

---

### Grupos (entrega 4 de `v0.4.0`)

Módulo `src/workdesk/groups/` (blueprint `groups`, prefijo `/groups`): `routes.py`, `forms.py` y `service.py`. Reglas completas en `docs/06` (RN-146) y `docs/09` (10.1 a 10.3).

**Modelos** (`models/grupo.py`): `Grupo` (`grupos`), `UsuarioGrupo` (`usuarios_grupos`) y `GrupoSupervisor` (`grupos_supervisores`). `Grupo` comparte con los catálogos las columnas de vigencia y trazabilidad (`CatalogAuditMixin`) más `fecha_desactivacion` y `usuario_desactivacion_id`, con nombre único sin distinguir mayúsculas. Las otras dos son relaciones N:M temporales: la vigente es la que no tiene `fecha_fin`, con índice único parcial (nadie figura dos veces como miembro o responsable vigente del mismo grupo; puede volver con una fila nueva) y `CHECK` de que el fin no precede al inicio. El cierre usa `now()` de la base de datos, igual que el inicio. Los grupos no se eliminan, solo se desactivan. `Grupo.miembros_vigentes` y `Grupo.supervisores_vigentes` filtran las vigentes.

**Políticas** (`security/authorization.py`): `can_access_groups` (Administrador y Supervisor), `can_manage_groups` (solo el Administrador: crear, editar, activar, desactivar y designar responsables), `is_responsible_supervisor(user, group)` (Supervisor activo con designación vigente), `can_view_group` (Administrador, o responsable) y `can_manage_group_members` (la misma regla). `visible_groups_condition(user)` (`groups/service.py`) es su equivalente en SQL (Administrador todo; Supervisor, los grupos donde es responsable vigente mediante `EXISTS`; el resto, ninguno) y un test comprueba que ambos coinciden. Si se cambia uno hay que cambiar el otro.

**Rutas.** Todas exigen Administrador o Supervisor (`roles_required`; el Técnico y el Solicitante reciben 403) y, dentro del área, se vuelven a comprobar:

- `GET /groups` (listado con filtro por estado), `GET /groups/<id>` (detalle con técnicos y responsables): el Administrador ve todos los grupos; el Supervisor, los suyos. **Un grupo ajeno responde 404**, igual que uno inexistente.
- `GET, POST /groups/new`, `/groups/<id>/edit`, `/deactivate` y `/activate`: solo el Administrador (403 para el Supervisor, que ve el grupo pero no puede gestionarlo).
- `POST /groups/<id>/members/add` y `GET, POST /groups/<id>/members/<membership_id>/remove`: el Administrador y el Supervisor responsable. El id de una membresía de otro grupo no sirve para retirar de este.
- `POST /groups/<id>/supervisors/add` y `GET, POST /groups/<id>/supervisors/<designation_id>/remove`: solo el Administrador.
- Pantallas separadas, sin modales: alta y edición con nombre y descripción; confirmación con motivo opcional para desactivar, reactivar y retirar. Agregar y designar son un selector de una línea en el propio detalle (las opciones salen de la base y se validan como en el resto de formularios, sin `SelectField`).

**Servicio** (`groups/service.py`, sin commit): `create_group`, `update_group` (devuelve `False` sin auditar si nada cambió), `deactivate_group` y `activate_group`; `add_member` y `remove_member`; `designate_supervisor` y `remove_supervisor`; `list_groups(user, status)` (carga miembros y supervisores sin una consulta por grupo), `get_group`, `list_member_candidates` y `list_supervisor_candidates`. Reglas: solo un **Técnico activo** puede ser miembro y solo un **Supervisor activo** responsable; el grupo debe estar activo para cambiar sus miembros o responsables (un grupo desactivado los conserva); nadie figura dos veces como vigente (comprobación y respaldo en el índice único con savepoint, como los catálogos); un grupo puede tener varios responsables o ninguno (sin responsable solo el Administrador gestiona sus técnicos).

**Ganchos en la administración de usuarios** (`users/service.py`): `close_user_group_links` cierra membresías y designaciones. `change_role` lo llama para quien deja de ser Técnico (sus membresías) o Supervisor (sus designaciones) y `deactivate_user` para ambas, con el motivo «Cambio de rol.» o «Usuario desactivado.». Reactivar a un usuario no las restaura. El historial se conserva y cada cierre se audita.

**Auditoría** (`AuditAction`): `GRUPO_CREADO`, `GRUPO_MODIFICADO`, `GRUPO_ACTIVADO`, `GRUPO_DESACTIVADO`, `GRUPO_MIEMBRO_AGREGADO`, `GRUPO_MIEMBRO_RETIRADO`, `GRUPO_SUPERVISOR_DESIGNADO` y `GRUPO_SUPERVISOR_RETIRADO`, con `entidad_tipo` `grupo`, el nombre en `detalle` y la persona (`usuario_id` y `username`) en los valores. Retirar y desactivar admiten un motivo opcional.

**Navegación y hub:** el Supervisor tiene la opción **Grupos** en el menú lateral; el Administrador llega desde la tarjeta **Grupos** del hub (la opción "Administración" se marca activa en `groups.`). Se corrige la matriz de `docs/11`: "Grupos" es del Administrador y, condicionado a sus grupos, del Supervisor.

**Seed:** `seed-demo` carga además tres grupos de ejemplo (`seeds/demo.py`, `DEMO_GROUPS`: Soporte Redes, Soporte Usuarios y Aplicaciones, con sus técnicos y supervisores; un técnico está en dos grupos y un grupo tiene dos responsables). Es idempotente por nombre (un grupo existente no se toca) y, como no hay Administrador en los datos demo, se registra como acción del sistema. Aún **no se asignan a tickets**: `tickets.grupo_id` llega con la asignación (entrega 5).

---

### Estados y transiciones (entrega 3 de `v0.4.0`)

Reglas completas en `docs/06` (RN-156) y `docs/09` (12.2). Las reglas están en `tickets/lifecycle.py` (y el catálogo de acciones en `tickets/state_actions.py`); la ruta (`tickets/routes/states.py`) solo orquesta.

**Tabla `transiciones_estados`** (`models/transicion_estado.py`, `TransicionEstado`): `estado_origen_id`, `estado_destino_id`, `accion`, `activa`, `descripcion`, `fecha_modificacion` y `usuario_modificacion_id`. Es único por (origen, destino, acción) y el origen no puede ser igual al destino. Una fila es una transición estructuralmente válida del flujo; `activa` permite al Administrador deshabilitarla (pantalla UI-021, entrega 12). No guarda permisos: quién ejecuta cada acción lo decide el código.

**Vocabulario de acciones** (`StateAction`, solo en la aplicación como `TicketEvent`): `ASIGNAR`, `DESASIGNACION`, `INICIAR`, `PONER_EN_ESPERA`, `REACTIVAR`, `RESOLVER`, `CIERRE_DIRECTO`, `CONFIRMAR`, `RECHAZAR`, `AUTO_CIERRE`, `CIERRE_EXCEPCIONAL` y `REABRIR`. Un mismo par origen-destino puede existir con varias acciones (Resuelto → Cerrado tiene tres).

**Seed:** `seed-catalogs` carga las 20 transiciones de la matriz de `docs/08` (sección 34) más `DESASIGNACION` (Asignado → Nuevo al quitar al último técnico, que `docs/08` no lista) y `AUTO_CIERRE` (la ejecuta el planificador de `v0.5.0`, no una persona). Es idempotente por (origen, destino, acción) y **no pisa una transición que el Administrador haya deshabilitado**. El comando informa `transiciones: N`. Quien tenga una base anterior debe volver a ejecutar `seed-catalogs`.

**Acciones implementadas hoy** (`STATE_ACTIONS`): iniciar el trabajo (`INICIAR`, Nuevo o Asignado → En progreso), poner en espera (`PONER_EN_ESPERA`, En progreso → En espera) y reactivar (`REACTIVAR`, En espera → En progreso). Resolver, cerrar, confirmar, rechazar y reabrir se añadieron en la entrega 9 (ver "Resolución, validación, cierre y reapertura"). Las demás acciones de la tabla (`ASIGNAR` y `DESASIGNACION`, derivadas de la asignación, y `AUTO_CIERRE`, del planificador de `v0.5.0`, que cierra con `close_automatically`) no están en `STATE_ACTIONS`: `change_state` las rechaza con `StateTransitionError`. Cada acción es un `StateActionInfo` (ruta, texto, icono, mensaje y política de rol).

**Política:** `can_change_state(user)` (Técnico, Supervisor y Administrador; el Solicitante no cambia estados operativos). Que la transición exista desde el estado actual lo decide `available_actions` / `change_state`.

**Servicio** (`tickets/lifecycle.py`, sin commit; el historial y las validaciones que deja cada cambio los escribe `tickets/lifecycle_history.py`):

- `available_actions(ticket, user)`: las acciones que ese usuario puede ejecutar ahora (implementada, transición activa desde el estado actual y política de rol), con su estado de destino. Un ticket cerrado solo ofrece reabrirlo.
- `change_state(ticket, actor=, action=, expected_version=, wait_reason_id=, text=, close_reason_id=)`: bloquea la fila del ticket (`SELECT ... FOR UPDATE`) y la vuelve a leer, así que la transición se valida contra el estado real; comprueba el ticket cerrado (`TicketClosedError`), la versión (`TicketConflictError`) y que exista una transición activa desde el estado actual (`StateTransitionError`); aplica el cambio con `apply_ticket_changes` (sube la versión) y registra `ESTADO_CAMBIADO` con el estado anterior y el nuevo (columnas `estado_anterior_id` y `estado_nuevo_id`, snapshots en `valor_anterior` y `valor_nuevo`) y `contexto["accion"]`. Dos personas que actúan a la vez producen una sola transición (hay un test con dos hilos).
- **Motivo de espera:** solo con `PONER_EN_ESPERA` y siempre opcional. El motivo debe estar activo (`motivo_espera_id` del evento) y un texto libre (máx. 500 caracteres, `contexto["motivo"]`) exige un motivo con `permite_texto_otro`. El resto de acciones rechaza motivo y texto.
- Los cambios de estado **suben `version`**, como la edición y la prioridad.

**Ruta** (`GET, POST /tickets/<public_id>/status/<action_slug>`, con `start`, `hold` y `resume`): una pantalla de confirmación por acción, como Editar y Cambiar prioridad (funciona sin JavaScript). 404 si el usuario no puede ver el ticket o la acción no existe; 403 si lo ve pero no puede cambiar estados (el Solicitante); un ticket cerrado o una acción que ya no corresponde al estado actual (también en GET, por si la pantalla estaba abierta) vuelven al detalle con un aviso; un conflicto de versión reabre la pantalla con el aviso. La pantalla de espera ofrece los motivos activos (más "Sin motivo") y una explicación libre que `static/js/tickets/wait-reason.js` muestra solo con un motivo que la admita (mejora progresiva: el servidor valida igual).

**Detalle:** la cabecera muestra un botón por cada acción disponible (como mucho una o dos) y el historial el evento "Estado cambiado" con `Estado: «a» → «b»` para todos los roles. **El motivo de espera y su texto los ve solo el personal** (`Motivo de espera: …` y `Motivo: …`), igual que el motivo de una prioridad; el evento es público.

**Navegación:** las pantallas Editar, Cambiar prioridad y Cambiar estado marcan activa la opción "Tickets" (`TICKET_SCREENS` en `navigation.py`); "Crear ticket" sigue marcándose solo en su formulario.

---

### Administración de estados y transiciones (entrega 12 de `v0.4.0`)

Reglas completas en `docs/06` (RN-164), `docs/09` (12.1 y 12.2) y `docs/11` (UI-021). El servicio está en `catalogs/flow.py` y las rutas en `catalogs/flow_routes.py` (mismo blueprint `catalogs`, prefijo `/admin`); las rutas solo orquestan. **No hay migración.** Todas son del Administrador (`admin_only`), y la tarjeta «Estados y transiciones» del hub enlaza con la pantalla.

**Pantallas:** `GET /admin/states` (los estados y las transiciones en una sola pantalla), `GET, POST /admin/states/<id>/edit` y `GET, POST /admin/transitions/<id>/deactivate` y `/activate` (confirmación con motivo opcional, `ReasonForm`). Las plantillas están en `templates/catalogs/` (`states.html`, `state_form.html` y `transition_confirm.html`).

**Estados:** se editan `nombre_visible` (hasta 50 caracteres), `descripcion` (opcional, hasta 300) y, desde `v0.9.0`, `tono`; el código y el orden no se editan. `update_state` bloquea las seis filas (`SELECT ... FOR UPDATE`) y rechaza un nombre repetido entre los seis, sin distinguir mayúsculas, o el tono de otro estado; devuelve `False` sin auditar si nada cambió. Renombrar no toca el historial (los eventos guardan el nombre de su momento). El macro `state_badge` muestra la descripción como ayuda (`title`) en toda la aplicación.

**Transiciones:** se deshabilitan y habilitan una a una (`deactivate_transition` y `activate_transition`; habilitar siempre se puede). Hay dos protecciones:

- las **esenciales** (`ESSENTIAL_REASONS` en `tickets/state_actions.py`: `ASIGNAR`, `DESASIGNACION`, `CONFIRMAR`, `RECHAZAR`, `CIERRE_EXCEPCIONAL`, `AUTO_CIERRE` y `REABRIR`; 8 de las 20 filas, cada una con su razón) no se pueden deshabilitar;
- el **flujo completo** (`_Graph` y `_flow_problem`): ninguna deshabilitación puede dejar un estado inalcanzable desde `Nuevo` avanzando (las acciones de `RETURN_ACTIONS`, que devuelven un ticket atrás, no cuentan) ni sin camino hasta `Cerrado`. Casi no conoce acciones concretas y solo bloquea lo que empeora el grafo actual. Al deshabilitar se bloquean las filas de transiciones, para que dos Administradores no rompan el flujo entre los dos; habilitar bloquea la fila de la transición. En ambos casos, si otra persona ya hizo el mismo cambio, el segundo recibe «ya está habilitada» o «ya está deshabilitada» (`ALREADY_ENABLED` y `ALREADY_DISABLED`) y el cambio no se repite ni se audita dos veces.

Los errores son `EssentialTransitionError` y `BrokenFlowError` (de `CatalogRuleError`), y la regla se comprueba también al abrir la confirmación.

**Quién ejecuta cada acción** sale del catálogo: `StateActionInfo.roles` (y `roles_note` para el matiz «solo un solicitante del ticket») y, para las automáticas, `AUTOMATIC_ACTIONS`. La etiqueta de cada acción es `STATE_ACTION_LABELS` (`models/transicion_estado.py`). `tests/test_state_actions.py` comprueba que los roles declarados coinciden con las políticas, que todas las acciones del vocabulario están descritas y que los textos no escriben a mano ningún nombre de estado: usan el vigente (`StateActionInfo.describe`).

**Auditoría:** `ESTADO_MODIFICADO` (`entidad_tipo` `estado`, el código en `detalle` y solo los campos cambiados), `TRANSICION_DESACTIVADA` y `TRANSICION_ACTIVADA` (`entidad_tipo` `transicion`, «Origen → Destino (Acción)» en `detalle`, `{"activa": ...}` en los valores y el motivo si se escribió).

**Seed demo:** `seed-demo-tickets` ejecuta las acciones de estado de verdad: si una transición que necesita está deshabilitada, se detiene antes de cargar nada con un mensaje que dice dónde habilitarla.

---

## Tiempo laboral

Módulo `src/workdesk/worktime.py` (entrega 1 de `v0.5.0`). Es el motor de tiempo laboral. Hoy lo usa el seed `seed-demo-tickets` (donde vivía como `_BusinessClock`) y lo usará el SLA, por eso tiene su propio módulo. No usa la base de datos ni Flask: recibe un calendario y una zona horaria. Sus decisiones están en `docs/10` (sección «Tiempo laboral»).

- **`WorkCalendar`** (`dias`, `inicio`, `fin` y `feriados`) describe una jornada única, igual para todos los días laborales, y **`DEMO_CALENDAR`** (lunes a viernes de 09:00 a 18:00, sin feriados) es el calendario por defecto. Los dos salieron de `seeds/demo_tickets_data.py`.
- **`BusinessClock(calendario, zona)`** (o `BusinessClock.from_schedule(franjas, feriados, zona)`, ver abajo) ofrece los días (`is_workday`, `previous_workday`, `next_workday` y `workdays_before`), los momentos (`is_working_time`, `into_business` y `latest_before`), `business_seconds_between(inicio, fin)` (los segundos laborales completos entre dos momentos) y dos formas de avanzar: `add_business_seconds` calcula un vencimiento (si el plazo se cumple justo al cerrar, el resultado es la hora de cierre) y `add_hours` un momento de trabajo (en ese caso pasa a la apertura del día siguiente, que es lo que necesita el seed). Son nuevas `business_seconds_between` y `add_business_seconds`; `add_hours` conserva su comportamiento y ahora se apoya en la segunda, y el resto se movió con el mismo comportamiento para las fechas que ya estaban en la zona del calendario (lo único que ganaron es la conversión a esa zona).
- **Medir y sumar son operaciones inversas**, y `tests/test_worktime.py` lo comprueba, además de comparar la medición con un recuento minuto a minuto que no comparte ninguna idea con el motor.
- **La jornada incluye el inicio y excluye el fin.** Las fechas llevan siempre zona horaria: el motor las convierte a la zona del calendario (se le pueden pasar las de la base de datos, en UTC) y rechaza las que no la tienen. Se calcula con la hora de pared y se da por hecho que ninguna jornada cruza un cambio de horario de verano.
- **`calendar_problems(calendario)`** valida un calendario con mensajes pensados para quien lo edita (la usan el seed y, desde la entrega 2, la pantalla del Administrador), y `BusinessClock` lanza `ValueError` ante un calendario inválido: sin días laborales, buscar el siguiente día laboral no terminaría nunca.
- **El seed no cambió su comportamiento con el calendario por defecto.** `seed_demo_tickets` usa `BusinessClock` y `calendar_problems` en lugar de sus copias privadas, y sus tests siguen igual (solo cambió el módulo desde el que importan `WorkCalendar`).
- **Franjas distintas por día (entrega 2).** Además de una jornada única, el motor admite una lista de `Franja` (`BusinessClock.from_schedule`): horarios distintos según el día o varias franjas en un mismo día, como una pausa de almuerzo. Internamente el reloj guarda las franjas de cada día de la semana y una única jornada es el caso particular de una franja por día laboral; un test comprueba que ambas formas se comportan igual. `schedule_problems` es el equivalente de `calendar_problems` para las franjas (al menos una, días de 0 a 6, cada una empieza antes de terminar y las de un día no se solapan). `is_working_time(momento)` dice si en un momento se trabaja y `WEEKDAY_NAMES` da los nombres de los días en el orden de `date.weekday()`. Los atributos `start`, `end` y `days` del reloj desaparecieron: con franjas por día ya no hay una jornada única que exponer.

---

## Calendario laboral administrable

Paquete `src/workdesk/sla/` (blueprint `sla`, prefijo `/admin/sla`), entrega 2 de `v0.5.0`. Es el módulo `sla` previsto en `docs/10` (sección 22), donde se sumaron las políticas (entrega 3, ver "Políticas de SLA") y se sumarán los períodos. Reglas completas en `docs/09` (21 y 40.8), `docs/11` (UI-022) y `docs/12` (fase 5). **Incluye una migración** (`create_work_calendar_tables`).

**Modelos** (`models/calendario_laboral.py`): `CalendarioLaboral` (`calendarios_laborales`: `version`, `zona_horaria`, `activo`, `fecha_creacion` y `usuario_creacion_id`), `HorarioLaboral` (`horarios_laborales`: una fila por franja, con `dia_semana` ISO de 1 a 7) y `Feriado` (`feriados`: fecha y nombre). Restricciones: versión positiva y única, **como máximo una versión vigente** (índice único parcial sobre `activo`), franjas con inicio anterior al fin y sin repetir el inicio dentro de una versión, un feriado por fecha y versión, nombre de feriado no vacío y claves foráneas con `ON DELETE RESTRICT`. Que las franjas de un día no se solapen lo comprueba el servicio (no hay restricción de exclusión: necesitaría la extensión `btree_gist`).

**Una versión nunca se modifica.** Guardar crea la siguiente y deja la anterior como histórica, así que lo que ya se calculó con una versión (los períodos de SLA, desde la entrega 4) no cambia retroactivamente. Por eso `docs/09` perdió las columnas de modificación y de vigencia por fila que el diseño inicial preveía (`nombre`, `fecha_modificacion`, `activo` de franjas y feriados...): ninguna hace falta.

**Servicio** (`sla/work_calendar.py`, sin commit):

- `resolve_work_calendar()` es la **única función que decide cuál es el calendario vigente**: el guardado o, si todavía no hay ninguno, el de por defecto (`DEMO_CALENDAR` en la zona de `APP_TIMEZONE`). Devuelve un `ResolvedCalendar` con el reloj listo, el nombre de la zona y la versión de la que sale (`record`, `None` si es el de por defecto). `clock_for(versión)` construye el reloj de una versión concreta (es lo que usará el SLA).
- `save_work_calendar(actor=, base_version=, zone_name=, franjas=, holidays=, reason=)` guarda una versión nueva y la deja vigente. `base_version` es la versión con la que se abrió la pantalla (0 si no había ninguna): si otra persona guardó mientras tanto lanza `CalendarConflictError` y no se guarda nada. Bloquea la fila vigente (`SELECT ... FOR UPDATE`), libera el lugar de «vigente» antes de insertar y, si todavía no había ninguna versión y dos personas guardan la primera a la vez, gana el índice único y la otra recibe el mismo conflicto (savepoint, como los catálogos). Guardar un contenido idéntico al vigente lanza `NothingToChangeError` y no crea una versión; la zona (se comprueba contra `available_zone_names`, no basta con que `ZoneInfo` la acepte), los feriados repetidos o sin nombre, el motivo y las franjas se validan y lanzan `CalendarRuleError`. Registra `CALENDARIO_LABORAL_GUARDADO` (`entidad_tipo` `calendario_laboral`, `detalle` «Versión N») con la versión anterior y la nueva y **solo las secciones que cambiaron** (`zona_horaria`, `horario` y `feriados`); la primera versión se compara con el calendario por defecto.
- Para las pantallas: `describe_calendar` (un `CalendarView` con el horario resumido por días seguidos que comparten horas: «Lunes a jueves · 09:00–18:00», «Viernes · 09:00–17:00»), `list_calendar_versions` (tres consultas, sin una por versión) y `describe_schedule` y `summarize`.

**Formulario** (`sla/forms.py`, `WorkCalendarForm`, que hereda el motivo opcional de `ReasonForm`): **el horario de cada día es un texto** (`09:00-18:00`, o `09:00-13:00, 14:00-18:00` si hay una pausa; vacío = no se trabaja) y **los feriados son otro, uno por línea** (`25-12-2026 Navidad`; también se acepta año-mes-día, con barras y con el día sin cero). Así se admiten varias franjas por día sin filas dinámicas ni JavaScript. `parse_day` y `parse_holidays` convierten los textos (una franja que termina antes de empezar, dos solapadas, una hora que no existe, una fecha imposible, un año fuera de 2000-2100, un nombre ausente o una fecha repetida se señalan con el campo o la línea), y `format_day` y `format_holidays` hacen el camino inverso para rellenar el formulario. Todos los errores se informan a la vez y el formulario conserva lo escrito. Un calendario sin ningún día laboral se rechaza.

**Pantallas** (todas del Administrador, 403 al resto):

- `GET /admin/sla` («SLA», UI-022): los objetivos por prioridad (entrega 3) y el calendario laboral. Del calendario muestra el estado («Configurado · versión N» o «Por defecto (sin configurar)»), el horario resumido, la zona, el número de feriados con los **próximos cinco**, quién y cuándo lo guardó, y la tabla de versiones (la vigente y las anteriores).
- `GET, POST /admin/sla/calendar` («Configurar calendario»): el formulario. Lleva la versión base en un campo oculto y **se rellena con lo vigente solo al abrirlo** (en un envío manda lo que llegó, para que una petición sin versión no se complete sola y se salte la comprobación). Ante un conflicto de versión se vuelve al formulario con lo vigente y un aviso (lo escrito se pierde a propósito); sin cambios, se avisa y no se crea nada. La lista de zonas horarias válidas ayuda a escribirla (`<datalist>`).
- La tarjeta «SLA» del hub enlaza con `/admin/sla` y «Administración» se marca activa en estas pantallas.

**Seed de demostración.** `seed_demo_tickets` lee el calendario resuelto: con uno guardado planifica todas sus fechas dentro de sus franjas, en su zona horaria y sin que ninguna caiga en un feriado; con un `calendar=` explícito (los tests) manda ese. La hora de creación de cada ticket pasa por `into_business`, así que si cae en una pausa pasa al siguiente momento de trabajo (con el calendario por defecto no se mueve). Con un calendario guardado `validate_demo_tickets` no compara la hora de cada ticket con una jornada única (`calendar=None`): solo comprueba que está bien escrita. Con el calendario por defecto (y con cualquier otro de una sola jornada en la que caigan las horas de los tickets) las fechas que genera el seed son exactamente las de antes: el cambio de `_planned_times` solo afecta a combinaciones que la validación del seed rechaza.

---

## Políticas de SLA

Entrega 3 de `v0.5.0`, en el mismo paquete `src/workdesk/sla/` que el calendario laboral. Reglas completas en `docs/06` (RN-165), `docs/09` (20.2 y 40.9), `docs/10` (sección 28.1, «Políticas de SLA por prioridad») y `docs/11` (UI-022). **Incluye una migración** (`create_sla_policies_table`). Los objetivos se aplican a los tickets desde la entrega 4 (ver "Períodos de SLA").

**Modelo** (`models/politica_sla.py`, `PoliticaSla`, tabla `politicas_sla`): `prioridad_id` (FK `ON DELETE RESTRICT`), `tiempo_objetivo_respuesta_minutos` (opcional), `tiempo_objetivo_resolucion_minutos`, `pausa_en_espera` (verdadero por defecto), `umbral_aviso_consumo_porcentaje` (opcional) y las columnas del mixin `CatalogAuditMixin` (`activo`, creación y modificación). Restricciones: resolución mayor que cero, respuesta mayor que cero y **no mayor que la resolución**, umbral entre 1 y 100, e **índice único parcial** `(prioridad_id) WHERE activo` (como máximo una política activa por prioridad). Se omiten dos columnas de `docs/09` (20.2): `calendario_laboral_id` (el calendario es global y versionado: la política usa el vigente y cada período de SLA anotará la versión con la que se calculó) y `nombre` (sería el de la prioridad). Los tiempos son **minutos laborales**.

**Reglas** (`sla/policies.py`, sin commit):

- **Una política por prioridad, editada en el sitio.** `save_policy(prioridad, actor=, base_token=, response_minutes=, resolution_minutes=, warning_percent=, pause_on_hold=, reason=)` la crea si la prioridad no tiene (`POLITICA_SLA_CREADA`) o aplica solo los campos que cambiaron (`POLITICA_SLA_MODIFICADA`, con sus valores anterior y nuevo); devuelve `SaveOutcome.CREATED`, `UPDATED` o `UNCHANGED` (sin cambios no audita). Nunca crea una segunda fila para la misma prioridad (activa o no). Una política desactivada puede editarse y sigue desactivada. `deactivate_policy` y `activate_policy` (`POLITICA_SLA_DESACTIVADA` y `POLITICA_SLA_ACTIVADA`, con motivo opcional) no tocan los objetivos; desactivarla significa que esa prioridad no tiene SLA.
- **Los valores se validan en un solo lugar.** `policy_problems` devuelve lo que está mal por campo (resolución obligatoria, mayor que cero y de hasta 1000 horas; primera respuesta, si existe, mayor que cero y no mayor que la resolución; umbral entre 1 y 100). La usan el formulario (todos los errores a la vez, cada uno junto a su campo) y `save_policy`, que lanza `PolicyRuleError` con el campo afectado. La primera respuesta no se compara con una resolución que ya está mal.
- **Quien edita dice qué vio.** El formulario lleva `policy_token` (la fecha de la última modificación de la política, o «0» si todavía no hay): si no coincide con la actual, `save_policy` lanza `PolicyConflictError` y no guarda nada. No necesita una columna de versión porque cada cambio, activación y desactivación anota su fecha.
- **Concurrencia.** Toda escritura empieza bloqueando la fila de la prioridad con `FOR NO KEY UPDATE` (el bloqueo más débil que sirve: no frena la creación de tickets, que solo lee su clave) y relee la política con `populate_existing`: sin él, la sesión devolvería la copia que cargó la propia petición antes de que otra transacción confirmara y el conflicto pasaría inadvertido (hay tests que lo demuestran). Dos Administradores que definen, editan o desactivan a la vez la misma política dejan un solo resultado y una sola auditoría (tests con dos hilos). El índice único parcial es la última defensa.
- Para las pantallas: `list_policy_rows()` (todas las prioridades por nivel, cada una con su política, en una sola consulta), `get_priority`, `get_policy` y `on_hold_state_name()` (el nombre vigente del estado en espera, que el Administrador puede renombrar; el código `EN_ESPERA` es `ON_HOLD_STATE_CODE` en `models/estado.py`).

**Formulario** (`sla/policy_forms.py`, `PolicyForm`, que hereda el motivo opcional de `ReasonForm`): **las duraciones son un texto** («30 min», «4 h», «1 h 30 min»). `parse_duration` entiende `h`, `hr`, `hrs`, `hora(s)`, `m`, `min`, `mins`, `minuto(s)` con o sin espacios, también «1h30»; rechaza los decimales, los días (su duración depende del calendario) y un número suelto (no dice si son minutos u horas); `duration_text` hace el camino inverso. El umbral es un número opcional, la pausa una casilla y la marca de la política un campo oculto. Todos los errores se informan a la vez junto a su campo y el formulario conserva lo escrito. Se rellena con lo vigente **solo al abrirlo** (en un envío manda lo que llegó: una petición sin marca no debe completarse sola y saltarse la comprobación). Una política nueva se propone con el umbral en 80 % y la pausa activada.

**Pantallas** (todas del Administrador, 403 al resto, 404 con una prioridad inexistente; sin modales y sin JavaScript). La política se identifica por su **prioridad** (`/admin/sla/priorities/<id>/...`):

- `GET /admin/sla` («Configuración de SLA»): ahora empieza con la tarjeta **Objetivos por prioridad** (una fila por prioridad, de menor a mayor nivel: primera respuesta, resolución, umbral, pausa en «<nombre del estado en espera>», estado y acciones) y sigue con el calendario laboral. Una prioridad sin política muestra «Sin definir» y el botón **Definir**; una desactivada, la fila atenuada y **Reactivar**; una prioridad inactiva se marca «(inactiva)» pero se lista, porque conserva su política.
- `GET, POST /admin/sla/priorities/<id>/edit`: define o edita los objetivos. Ante un conflicto se vuelve al formulario con lo vigente y un aviso (lo escrito se pierde a propósito); sin cambios, se avisa y no se audita.
- `GET, POST /admin/sla/priorities/<id>/deactivate` y `/activate`: confirmación con motivo opcional. Una acción que ya no corresponde (ya desactivada, ya activa o sin política) vuelve a «SLA» con un aviso, también desde el GET.
- Las plantillas son `sla/_policies.html` (la tarjeta, que incluye `index.html`), `sla/policy_form.html` y `sla/policy_status.html`. El formateo es el filtro `duration` (`format_duration` en `formatting.py`, que también usará la entrega 7). El macro `checkbox_field` ganó un parámetro `label` para poner el nombre vigente del estado en la etiqueta de la pausa.

**Datos iniciales.** `seed-catalogs` carga una política por prioridad con los valores de ejemplo de UI-022 (`INITIAL_SLA_POLICIES`; minutos laborales, pausa en espera): Baja 8 h / 24 h / 80 %, Media 4 h / 12 h / 80 %, Alta 2 h / 6 h / 75 % y Crítica 30 min / 4 h / 75 % (primera respuesta, resolución y umbral). Cada política se identifica por su prioridad: si ya hay una fila (activa o no) no se toca, así que no pisa lo editado ni reactiva lo desactivado. El seed `seed-demo-tickets` no cambia en esta entrega: sin períodos de SLA no hay nada que sembrar en los tickets.

**Llegaron en `v0.7.0`:** el interruptor general del SLA (ver «Pantallas de configuración e interruptores» en `docs/14_historial_de_implementacion.md`, sección 5) y la configuración de los avisos (ver «Configuración de notificaciones» en `docs/14_historial_de_implementacion.md`, sección 5).

**Mejora de lo existente.** La red de seguridad de autorización (`tests/test_route_authorization.py`) no cubría las rutas `sla.*`, que ya eran del Administrador: ahora las recorre como a `users`, `catalogs` y `admin`.

---

## Períodos de SLA

Entrega 4 de `v0.5.0`, en el paquete `src/workdesk/sla/` (módulo `periods.py`). Reglas completas en `docs/06` (RN-166), `docs/09` (20.3), `docs/10` (sección 28.1, «Períodos de SLA»). **Incluye una migración** (`create_sla_periods_table`). No tiene pantallas: el estado del SLA se verá en el listado y el detalle con la entrega 7; mientras tanto se consulta con el comando `sla-status`.

**Modelo** (`models/periodo_sla.py`, `PeriodoSla`, tabla `tickets_sla_periodos`): `ticket_id`, `politica_sla_id`, `prioridad_id`, `calendario_laboral_id`, los objetivos copiados (`tiempo_objetivo_respuesta_minutos`, `tiempo_objetivo_resolucion_minutos`) y `pausa_en_espera`, `fecha_inicio`, `fecha_fin` (NULL mientras está vigente), `segundos_consumidos`, `fecha_vencimiento_respuesta`, `fecha_vencimiento_resolucion`, `usuario_cambio_id` y `motivo_cambio`. Restricciones: fin no anterior al inicio, consumo no negativo, objetivos positivos, claves foráneas `ON DELETE RESTRICT` e **índice único parcial** `(ticket_id) WHERE fecha_fin IS NULL` (un solo período vigente por ticket). Se aparta de `docs/09` en que `calendario_laboral_id` admite NULL (el calendario por defecto no tiene fila). Propiedades `esta_vigente` y `esta_pausado`.

**Cómo funciona** (sin commit; `sla/periods.py` escribe, `sla/evaluation.py` lee y `sla/rebuild.py` reconstruye):

- **`reconcile_sla(ticket, actor, reason=)` es el único punto de entrada.** La llaman `create_ticket` (sin usuario: el período de la creación no anota quién cambió), `change_priority` (con el motivo) y `change_state` al terminar. No recibe qué pasó: mira la prioridad y el estado del ticket y deja los períodos como deben estar, así que es idempotente. Las asignaciones (`Nuevo` ↔ `Asignado`) no la llaman: no cambian el reloj.
- **Modo del reloj según el estado:** corriendo (en trabajo), pausado (`En espera` con una política que pausa) o detenido (`Resuelto`, `Cerrado`, o prioridad sin política). Cambiar de modo o de prioridad cierra el período vigente (anota lo consumido, en tiempo laboral, con el calendario del propio período) y abre otro.
- **Continuidad:** el vencimiento del período nuevo es el momento del cambio más lo que queda del objetivo (`objetivo − consumo acumulado`, en horario laboral); si no queda nada, nace vencido. Mientras la prioridad no cambia, los períodos nuevos **copian las condiciones del anterior** (editar una política no altera el SLA en curso); un cambio de prioridad toma la política vigente de la prioridad nueva. Un ticket cuya prioridad no tiene política activa no tiene SLA.
- **Pausa:** un período pausado es un período vigente sin `fecha_vencimiento_resolucion` (no hay columna de pausa). No consume tiempo; al reanudar se abre otro con lo que queda.
- **Primera respuesta** (`first_response_at`): el primer comentario público del personal que sigue visible. Se evalúa al abrir cada período y deja de tener vencimiento una vez respondida.
- **`evaluate_ticket_sla(ticket_id, now=)`** calcula sin guardar nada un `SlaSnapshot`: estado (`SlaStatus`: `DENTRO`, `PROXIMO_A_VENCER`, `VENCIDO`, `PAUSADO`), consumo acumulado, porcentaje, vencimientos, si la primera respuesta venció y si el ticket ya incumplió alguna vez (un incumplimiento no se borra al bajar la prioridad). Devuelve `None` si el ticket no tiene SLA. El umbral de aviso se lee de la política de origen.
- **`current_time()`** es el `now()` de la base de datos (el mismo instante que los eventos del historial); los tests lo reemplazan para fijar «la hora».
- **`rebuild_ticket_periods(ticket)`** reconstruye los períodos repasando el historial (creación, cambios de prioridad y de estado) con la misma lógica que el cálculo en vivo (comparten `reconcile`; un test comprueba que dan el mismo resultado para un recorrido completo). Usa la política y el calendario vigentes hoy, porque el historial no guarda cuáles eran. **`rebuild_periods(only_missing=, public_id=)`** lo aplica a varios tickets.

**Comandos** (`cli/sla.py`):

- `sla-rebuild [--all] [--ticket N]`: calcula los períodos de los tickets que **no tienen ninguno** (los anteriores al SLA); `--all` recalcula también los que ya tienen y se niega con `APP_ENV=production` (son el cálculo en vivo); `--ticket` limita a uno. Además completa la fecha de aviso de los períodos en marcha que no la tienen (los anteriores a la entrega 7), sin tocar el resto. Informa `Tickets recalculados: N. Períodos de SLA: M. Fechas de aviso completadas: K.`.
- `sla-status <número>`: el estado del SLA de un ticket (dentro de plazo, próximo a vencer, vencido o pausado), el consumo (`3 h de 12 h (25 %)`), el vencimiento, la fecha de aviso, la primera respuesta y la lista de períodos.

**Seed de demostración.** `seed_demo_tickets` recalcula los períodos de todos sus tickets (`rebuild_ticket_periods`) al terminar, cuando el historial ya está en fechas pasadas: los servicios abren los períodos con la hora real de la carga y ese cálculo se descarta. Así los tickets quedan en tiempo, próximos a vencer, vencidos y pausados según su historia. Es idempotente y los períodos siguen a las fechas al refrescar otro día.

El estado del SLA en la interfaz es la entrega 7 (ver "Indicadores de SLA") y los avisos de SLA y el cierre automático, la entrega 8 (ver "Planificador"). Los tickets anteriores al SLA no tienen períodos hasta que se ejecuta `sla-rebuild`.

---

## Notificaciones internas

Entrega 5 de `v0.5.0`, en el paquete `src/workdesk/notifications/` (blueprint `notifications`, prefijo `/notifications`). Reglas completas en `docs/06` (RN-167, que precisa RN-93), `docs/09` (22.1), `docs/10` (secciones 23, 28.1 y 89) y `docs/11` (sección 30 y UI-008). **Incluye una migración** (`create_notifications_table`). Es la infraestructura y la pantalla: los eventos de un ticket los crean desde la entrega 6 (ver "Avisos por los eventos de un ticket") y los avisos de SLA los crea el planificador (entrega 8, ver "Planificador").

**Modelo** (`models/notificacion.py`, `Notificacion`, tabla `notificaciones`): `usuario_id` (el destinatario), `ticket_id` (opcional: sin ticket es un aviso general), `tipo_evento`, `titulo` (opcional), `mensaje`, `leida`, `fecha_creacion` (la pone la base de datos) y `fecha_lectura`. Restricciones: `leida` y `fecha_lectura` siempre juntas, mensaje con al menos un carácter que no sea un espacio ni un salto de línea (`mensaje ~ '\S'`, porque `btrim` solo recorta espacios), claves foráneas `ON DELETE RESTRICT` e índice `(usuario_id, leida, fecha_creacion)` para el contador y el listado. **El contenido no se reescribe:** el ORM rechaza modificar el destinatario, el ticket, el evento, el título, el mensaje y la fecha de creación (`NotificationContentImmutableError`); solo cambian `leida` y `fecha_lectura`. Propiedades `etiqueta` y `icono` (con respaldo si el vocabulario cambió).

**Vocabulario solo en la aplicación** (`NotificationEvent`, sin `CHECK` en la base, como el historial): `TICKET_CREADO`, `TICKET_ASIGNADO`, `TICKET_REASIGNADO`, `ESTADO_CAMBIADO`, `COMENTARIO_PUBLICO`, `NOTA_INTERNA`, `TICKET_EN_ESPERA`, `TICKET_RESUELTO`, `VALIDACION_PENDIENTE`, `TICKET_CERRADO`, `TICKET_REABIERTO`, `SLA_PROXIMO_A_VENCER` y `SLA_VENCIDO` y `SLA_PRIORIDAD_BAJADA` (14). Cada uno tiene su nombre (`NOTIFICATION_EVENT_LABELS`) y su icono (`NOTIFICATION_EVENT_ICONS`) y un test exige que ninguno falte.

**Servicio** (`notifications/service.py`):

- `notify(destinatario, evento, *, message, title=None, ticket=None)` y `notify_many(destinatarios, evento, ...)`: **no hacen commit** (el aviso se confirma o se revierte con la operación que lo provoca). Validan el evento contra el vocabulario, recortan el mensaje (obligatorio, hasta 1000 caracteres) y el título (hasta 150) y lanzan `NotificationRuleError` sin dejar nada pendiente. Un destinatario inactivo no recibe nada (devuelven `None` o lo omiten) y `notify_many` no repite destinatarios.
- **Quién recibe un aviso lo decide quien lo genera**, no el servicio: no comprueba si el destinatario puede ver el ticket ni si el evento es interno. Quien produzca avisos (`notifications/events.py` desde la entrega 6, y el planificador en la 8) debe seguir la visibilidad del historial; el servicio solo exige un destinatario activo.
- `count_unread(usuario)` (la campana), `count_notifications(usuario)` (total y no leídas en una consulta), `list_notifications(usuario, view=, page=)` (20 por página, de la más reciente a la más antigua, con el ticket cargado en la misma consulta) y `get_notification(usuario, id)`. **Todas filtran por el usuario**: la de otra persona devuelve `None`.
- `mark_as_read(usuario, id)` y `mark_all_as_read(usuario)`: un solo `UPDATE ... WHERE leida = FALSE`, así que son idempotentes, conservan la **primera** lectura y, con dos pestañas a la vez, una sola escribe.

**Pantallas** (las ven los cuatro roles, cada uno las suyas; una notificación ajena responde 404 como una inexistente):

- `GET /notifications` (opción **Notificaciones** del menú, para todos los roles): pestañas «Todas» y «No leídas» con sus contadores (`?vista=no-leidas`; un valor inválido se trata como «todas»), 20 por página (`?page=`), «Marcar todas como leídas» solo si hay alguna sin leer y estados vacíos distintos por pestaña. Las no leídas llevan un punto y un fondo azul suave (tokens `--wd-primary-soft` y `--wd-on-primary`, nuevos en `app.css`) y un «(no leída)» para lectores de pantalla.
- `POST /notifications/<id>/read` (marcar como leída), `POST /notifications/<id>/open` (marcar y abrir el ticket; sin ticket, vuelve al listado) y `POST /notifications/read-all`: **todo lo que cambia algo es POST con CSRF**, también «abrir» (un GET no debe cambiar nada). Vuelven al listado con la pestaña y la página en que estaba la persona. Abrir no es un permiso: si ya no ve el ticket, este responde 404.
- `GET /notifications/unread-count`: `{"unread": N}` sin caché, para la campana.

**La campana** (`layouts/app.html`, a la izquierda del menú del usuario) es un enlace al centro con el contador de no leídas (sin número si no hay; «99+» desde 100). `layout_context` (`navigation.py`) calcula el número en cada página autenticada y `static/js/common/notifications.js` (mejora progresiva) lo actualiza cada 30 segundos mientras la pestaña está visible y al volver a ella; se detiene si el servidor deja de responder JSON (sesión caducada: responde `401`). Esa consulta **no cuenta como actividad** de la persona y no renueva la sesión (ver "Sesiones"). Es un polling simple, sin WebSockets (`docs/12`, sección 32, los deja para después del MVP).

**Seed de demostración** (`seeds/demo_notifications.py`): `seed-demo-notifications [--username ...]` (ver "Detalle de los comandos"). Mientras nada genera avisos, deja cinco notificaciones de ejemplo por persona, escritas para su rol: el personal recibe asignaciones, respuestas, SLA próximo a vencer, SLA vencido y reaperturas; el Solicitante, cambios de estado, respuestas, la revisión de la solución, el cierre y la creación (el SLA es solo para el personal). Cada aviso apunta a un ticket **que esa persona puede ver** (el mismo criterio que el listado de tickets), unos están leídos y otros no, y su antigüedad va de minutos a días. Es idempotente por (persona, ticket, evento, mensaje).

---

### Avisos por los eventos de un ticket (entrega 6 de `v0.5.0`)

Reglas completas en `docs/06` (RN-168) y `docs/10` (28.1, «Notificaciones internas»). **Sin migración ni pantallas nuevas.** Quién recibe cada aviso se decide en `notifications/events.py`, que las operaciones de los tickets llaman al terminar, dentro de su propia transacción (sin commit: el aviso se confirma o se revierte con la operación):

- `change_state` → `notify_state_change`; `assign_technician` → `notify_assignment`; `unassign_technician` → `notify_unassignment`; `escalate_ticket` → `notify_escalation`; `add_comment` → `notify_comment`. Al estar en los servicios, los cubren también el seed y cualquier otra vía.
- **Reglas comunes:** nunca se avisa a quien hizo el cambio; solo a solicitantes no retirados y técnicos que siguen asignados; un Solicitante solo recibe lo que vería en el historial (nada de notas internas, escalamientos, grupo, motivos ni texto de comentarios o de la solución: los avisos dicen qué pasó y en qué ticket, nunca copian el contenido).
- **Quién recibe qué** (tabla completa en RN-168): asignar avisa al técnico y a los solicitantes; los cambios de estado, a solicitantes y técnicos asignados (resolver pide al solicitante revisar la solución, RN-95; reabrir avisa a los técnicos, RN-96); un comentario público del personal avisa a los solicitantes y el de un solicitante a los técnicos asignados (RF-068); una nota interna, a los demás técnicos asignados; escalar, a los técnicos que entran y salen. **Crear un ticket no avisa a nadie.** Las asignaciones derivadas de estado (`Nuevo` ↔ `Asignado`) no se avisan aparte.
- **`STATE_NOTICES`** (por acción de estado, el aviso a los solicitantes y el de los técnicos) y un test exige que toda acción de `STATE_ACTIONS` figure en ella, así que una acción nueva obliga a decidir a quién avisa.
- **Seed de tickets de demostración:** `seed-demo-tickets` ejecuta los servicios reales, que ahora avisan; al terminar elimina los avisos de los tickets que creó (solo esos) para que su historia, que es del pasado, no llene a nadie de avisos sin leer. Los avisos de ejemplo se cargan con `seed-demo-notifications`.

---

## Indicadores de SLA

Entrega 7 de `v0.5.0`. Reglas completas en `docs/06` (RN-169, que precisa RN-88 y RN-91), `docs/09` (20.3), `docs/10` (28.1, «Indicadores de SLA») y `docs/11` (UI-003 y UI-005). **Incluye una migración** (`add_warning_threshold_to_sla_periods`). El SLA es **solo del personal**.

**Qué cambió en los períodos** (`models/periodo_sla.py`, `sla/periods.py` y `sla/evaluation.py`):

- Dos columnas nuevas en `tickets_sla_periodos`: `umbral_aviso_porcentaje` (copia del umbral de la política, como los objetivos) y `fecha_umbral_aviso` (cuándo el consumo lo alcanza, en tiempo laboral, calculada al abrir el período como el vencimiento). `warning_seconds` da el consumo exacto (el entero siguiente a `objetivo * porcentaje / 100`) y un test comprueba que es el primer segundo que alcanza el porcentaje. Dos `CHECK`: el umbral entre 1 y 100 y la fecha de aviso entre el inicio y el vencimiento (y solo con el reloj en marcha). La migración copia el umbral de la política a los períodos existentes; `sla-rebuild` completa su fecha (`fill_missing_warning_dates`).
- **Cambia un criterio anterior:** el umbral ya no se lee de la política al evaluar (editarlo alteraba un SLA en curso); se hereda como los objetivos. Y un ticket resuelto o cerrado nunca está «próximo a vencer»: queda dentro de plazo o vencido.
- **Evaluación por lotes** (`evaluate_tickets_sla`): el estado de muchos tickets con un número fijo de consultas (períodos, estados, primeras respuestas y un reloj por calendario distinto); `evaluate_ticket_sla` es el caso de uno. `SlaSnapshot.overdue_seconds` es lo que el consumo pasa del objetivo y `SLA_STATUS_LABELS`, los nombres de cada estado.

**Filtrar y ordenar en la base de datos** (`sla/queries.py`): `SlaFilter` (`dentro`, `proximo`, `vencido`, `pausado`, `sin`), `sla_condition(opción, now)` y `sla_urgency_order()` expresan el estado del SLA como condiciones SQL con las fechas guardadas, y son el equivalente exacto de la evaluación en Python: un test los compara en quince tipos de ticket (el último, un ticket que venció y después pasó a una prioridad sin política, se añadió en el cierre de `v0.8.0`) y más de 150 momentos (con los bordes de un segundo). El orden «SLA más urgente» pone primero el vencimiento más cercano (los ya vencidos van delante) y al final los que no tienen reloj en marcha.

**Listado** (`GET /tickets`): para el personal, parámetro `sla` (valores inválidos se ignoran), orden `orden=sla`, columna «SLA» con la insignia y el tiempo que queda o que se pasó, e insignia en las tarjetas móviles. El instante es uno por petición y lo usan el filtro, los contadores de las pestañas y las insignias. **Para un Solicitante los dos parámetros no existen** (se ignoran en la ruta y también en `list_tickets`), así que no puede deducir el SLA probando filtros. El SLA de la página sale por lotes: las mismas consultas con una fila o con quince (hay un test).

**Detalle:** tarjeta «SLA» (solo personal) con la insignia, la barra de consumo, `5 h 30 min de 6 h (91 %)`, el vencimiento (o «Detenido» / «En pausa»), la primera respuesta y, plegada, la lista de períodos con el motivo de cada cambio de prioridad. Un ticket sin SLA lo dice.

**Bajar la prioridad con el SLA en riesgo** (RN-88): la pantalla `/tickets/<n>/priority` muestra una alerta (ámbar o roja) si el SLA está próximo a vencer o vencido. `change_priority` evalúa el SLA antes del cambio y, si estaba en riesgo y la prioridad baja (nivel menor), `notify_priority_lowered` (`notifications/events.py`) crea un aviso `SLA_PRIORIDAD_BAJADA` para los **Supervisores responsables del grupo del ticket** (activos) o, si no tiene grupo o ninguno está activo, **todos los Supervisores activos**; nunca a quien hizo el cambio. No copia el motivo. No se avisa al subir la prioridad ni con el SLA dentro de plazo, pausado o inexistente.

**Seed de demostración:** `seed-demo-tickets` ya deja las fechas de aviso (los períodos se abren con el mismo código) y un test lo comprueba. No hay datos nuevos que sembrar.

---

## Planificador

Entrega 8 de `v0.5.0`, en `src/workdesk/scheduler.py`. Reglas completas en `docs/06` (RN-170, que aplica RN-58, RN-59 y RN-91) y `docs/10` (secciones 84 a 87). **Incluye una migración** (`add_sla_notice_marks_to_sla_periods`). Sin pantallas nuevas.

**El comando.** `run-scheduler` (ver "Detalle de los comandos") es un comando propio, sin APScheduler ni otra dependencia: sin opciones se queda en marcha y repite sus tareas cada `SCHEDULER_INTERVAL_SECONDS` segundos (60 por defecto, `--interval` lo cambia; Ctrl+C lo detiene); con `--once` hace una pasada y termina, para el Programador de tareas de Windows o `cron`. Es un proceso separado del web, con el mismo código y la misma base de datos. Si algún elemento falla, `--once` termina con error.

**Idempotencia.** Las tareas se pueden repetir, o correr dos planificadores a la vez, sin duplicar nada. Cada elemento (un período, un ticket) se procesa en **su propia transacción**: se bloquea el **ticket** (siempre el ticket primero y su período después, que es el orden de los cambios de estado y de prioridad), se **vuelve a comprobar** que sigue correspondiendo (otra transacción pudo cambiarlo desde que se lo encontró) y solo entonces se actúa y se confirma. Un fallo deshace solo ese elemento, se registra en el log y se sigue con los demás. Este módulo es de los pocos que hace commit: es quien inicia las transacciones.

**Avisos de SLA** (`run_sla_notices`). Busca los períodos en marcha cuyo `fecha_umbral_aviso` o `fecha_vencimiento_resolucion` ya pasó sin que el aviso se hubiera enviado. Las marcas están en el propio período: `fecha_aviso_umbral_enviado` y `fecha_aviso_vencimiento_enviado` (dos columnas nuevas; un período nuevo de la misma prioridad las hereda y un cambio de prioridad empieza sin ellas; la migración da por avisado lo que los períodos abiertos ya habían alcanzado, para que la primera ejecución no avise de todo lo atrasado). *Próximo a vencer* (`SLA_PROXIMO_A_VENCER`): a los técnicos asignados o, si no hay, a los Supervisores del grupo (o a todos). *Vencido* (`SLA_VENCIDO`): a los técnicos asignados y a esos Supervisores. Nunca a los solicitantes. Si se encuentra ya vencido, solo se envía el de vencido. Los destinatarios se deciden en `notifications/events.py` (`notify_sla_warning` y `notify_sla_breach`). **Al vencer, además, el incumplimiento queda registrado** (RN-91): el evento interno `SLA_VENCIDO` del historial, con el Sistema como actor y, en el contexto, el período, el objetivo en minutos y el instante en que venció; se guarda en la misma transacción que el aviso, así que una sola vez. Solo lo ve el personal.

**Cierre automático** (`run_auto_close`). Busca los tickets `Resuelto` cuya resolución es anterior a `AUTO_CLOSE_HOURS` horas (horas corridas, 24 por defecto) y llama a `close_automatically` (`tickets/lifecycle.py`). Esta función bloquea el ticket y **vuelve a comprobar** el estado, el plazo (la fecha de resolución sigue siendo anterior al límite, así que un ticket rechazado y resuelto de nuevo reinicia la espera) y que la transición `AUTO_CIERRE` siga activa; cierra con el motivo `INACTIVIDAD`, `cerrado_automaticamente` verdadero y sin usuario que cierra; registra `TICKET_CERRADO` con actor **Sistema** (`actor_tipo` `SISTEMA`) y `contexto["accion"]` `AUTO_CIERRE`; sube la versión, detiene el SLA y avisa a los solicitantes vigentes y a los técnicos asignados («Ticket cerrado automáticamente»). Reutiliza `_closing_changes`, así que «cerrado ⇒ fecha y motivo» sigue sin poder romperse. Para que el sistema pudiera actuar sin usuario, `apply_ticket_changes` y las funciones de avisos admiten `actor=None`. Un ticket cerrado así se puede reabrir como cualquier otro (la reapertura limpia `cerrado_automaticamente`).

**Configuración.** `AUTO_CLOSE_HOURS` y `SCHEDULER_INTERVAL_SECONDS`, variables de entorno validadas al iniciar (enteros mayores que cero); desde `v0.7.0` son el valor inicial y se cambian desde la administración.

**Seed de demostración.** No cambia: un cierre automático depende del paso del tiempo, no se siembra. Una base **nueva** cargada con `seed-demo-tickets` deja sus períodos sin marcas, así que el primer `run-scheduler` avisa de todo lo que ya está vencido o próximo y cierra lo resuelto sin validar desde hace más de 24 horas. Una base de desarrollo **anterior** a la migración tiene esos avisos marcados como ya enviados (a propósito): para ver avisos hay que reiniciar las marcas de unos pocos períodos a mano y, para ver un cierre automático, resolver un ticket y envejecer su `fecha_resolucion` (SQL en `docs/18_guia_de_uso.md`, recorrido de prueba). Lo mismo vale tras `sla-rebuild`: los períodos que crea empiezan sin marcas y el planificador avisa una vez de los que ya estén vencidos.

---

## Contraseñas y «Mi cuenta»

La política de contraseñas (`security/password_policy.py`) está resumida en `PROJECT_CONTEXT.md`, sección 14; aquí, las operaciones que la usan.

### Operaciones de contraseña

Implementadas en `src/workdesk/auth/credentials.py`. Ninguna hace commit: se confirman junto con la operación que las invoca.

- `change_own_password`: verifica la contraseña actual, valida la nueva, limpia `debe_cambiar_password`, sube `token_version` (invalida todas las sesiones, incluida la actual: quien llama debe reiniciar la sesión actual) y audita `PASSWORD_CAMBIADA`.
- `set_temporary_password`: asigna una contraseña temporal y marca `debe_cambiar_password` (para crear usuarios).
- `reset_password`: restablecimiento por un Administrador. Asigna la temporal, exige el cambio, invalida las sesiones, limpia intentos fallidos y bloqueo, y audita `PASSWORD_RESTABLECIDA`.
- La auditoría nunca incluye contraseñas ni hashes.

`change_own_password` se invoca desde `/account/password`, `set_temporary_password` desde la creación de usuarios y `reset_password` desde el restablecimiento por el Administrador (`users.service.reset_user_password`, que además impide restablecer la propia contraseña).

---

### Cambio de contraseña propio y cambio obligatorio

Blueprint `account` (`src/workdesk/account/`), ruta `GET, POST /account/password` con formulario Flask-WTF (CSRF) de contraseña actual, nueva y confirmación. El formulario solo valida su forma; las reglas de la contraseña las aplica la política (`security/password_policy.py`).

- **Contraseña actual incorrecta:** cuenta como intento fallido y respeta el bloqueo temporal. Al alcanzar el máximo de intentos se cierra la sesión; con la cuenta bloqueada no se acepta ningún cambio, ni siquiera con la contraseña correcta.
- **Cambio correcto:** sube `token_version` (invalida las demás sesiones), reinicia los intentos fallidos y vuelve a iniciar la sesión actual para no desconectar al usuario. El inicio de la sesión no se reinicia: cambiar la contraseña no amplía la duración máxima (8 horas por defecto).
- **Cambio obligatorio:** mientras `debe_cambiar_password` sea verdadero, un `before_app_request` (`require_password_change`, en `auth/routes.py`) redirige cualquier ruta a `/account/password`. Solo se permiten esa pantalla, `POST /logout` y las rutas técnicas (`/health`, `static`); una URL que no corresponde a ninguna ruta responde 404, como para cualquiera, porque no carga a la persona (ver «Sesiones»). Se aplica en backend, no solo ocultando enlaces, y se ejecuta después de los límites de sesión.
- La pantalla tiene dos modos. En modo obligatorio (`account/password_required.html`) es una pantalla aislada, con el estilo del login, sin navegación y con la opción de cerrar sesión. En modo normal (`account/password.html`) usa el layout principal con Bootstrap y el botón "Volver a Mi cuenta".

---

### Activos (`v1.2.0`)

`src/workdesk/assets/`, reglas en `docs/06` (RN-186 y RN-189) y tablas en `docs/09` (13 bis).

- **`validation.py`** (`clean_asset_data`) es la única fuente de las reglas de la ficha: recibe textos y devuelve los valores limpios o un `AssetDataError` con todos los problemas por campo. El formulario no lleva validadores y el importador usa la misma función.
- **`service.py`:** alta, edición, asignación, devolución, baja y reactivación. Cada operación bloquea primero la fila del activo. Editar compara `version`; asignar y devolver, la asignación que mostraba la pantalla. Un código o una serie repetidos los decide el índice único (por su nombre se sabe qué campo es), así que dos altas simultáneas tampoco los repiten.
- **`queries.py`:** el listado trae en una consulta quién tiene cada activo y dónde está; `assets_of` es lo único que se muestra a quien no es del personal.
- **`lifecycle.py`** (RN-189): la frecuencia de tickets, «revisar reemplazo» y lo que vence. La regla está en SQL (`cycle_condition`, el filtro) y en Python (`cycles_of`, lo que muestra cada fila, con una consulta para toda la página); un test comprueba que coinciden.
- **Avisos** (`run_asset_notices`, en el planificador): `claim_*` toma con `FOR NO KEY UPDATE SKIP LOCKED` los activos cuya fecha no se avisó, guarda esa fecha y los devuelve; el aviso va en la misma transacción. Se guarda la fecha y no un «ya avisado», así que corregir la ficha no necesita borrar ninguna marca. No cambia `version`.
- **`importer.py`** describe el CSV de los activos (ver «Importador CSV»).
- **Permisos:** `can_manage_assets` (el personal) y `can_retire_assets` (Supervisor y Administrador).
- **Inmutabilidad:** `models/activo.py` rechaza cambiar una asignación cerrada o eliminar una.

### Equipos de un ticket (`v1.2.0`)

`tickets/asset_links.py` y `tickets/routes/assets.py`, reglas en `docs/06` (RN-188). Siguen el patrón de los artículos vinculados: se bloquea el ticket, la unicidad la decide el índice y el evento es interno. `suggested_assets` propone lo que tienen los solicitantes vigentes y no está vinculado. El detalle solo hace estas dos consultas para el personal.

### Importador CSV (`v1.2.0`)

`src/workdesk/imports/`, común a los activos y a los usuarios; reglas en `docs/06` (RN-187).

- **`reader.py`:** del archivo a filas de texto. Detecta la codificación (UTF-8 o Windows) y el separador, reconoce los encabezados sin tildes ni mayúsculas y quita el apóstrofo que las exportaciones anteponen a lo que parece una fórmula.
- **`runner.py`** (`run_rows`): crea cada fila en su propio savepoint y junta todos los problemas. La vista previa ejecuta lo mismo y lo deshace, así que no hay una segunda versión de las reglas.
- **`views.py`** (`import_page`): las tres pantallas en una ruta. Entre revisar y confirmar no se guarda nada en el servidor: el texto vuelve en el formulario (`multipart`, para que quepa) y se valida entero otra vez.
- **Cada área** declara un `ImportSpec` con sus columnas y cómo se crea una fila: `assets/importer.py` y `users/importer.py`. Para importar otra cosa basta con otro.
- **Contraseñas:** la vista previa no calcula ningún hash (son lentos a propósito) y al confirmar se calculan antes de abrir la transacción (`password_hash` de `create_user`). Con 200 cuentas son unos 10 s.

### Proyectos (`v2.0.0`)

`src/workdesk/projects/`, reglas en `docs/06` (RN-190 a RN-193) y tablas en `docs/09` (13 ter).

- **`queries.py`:** `visible_projects_condition` decide en SQL qué proyectos ve cada persona; `can_view_project` es la misma regla en Python y un test comprueba que coinciden. El listado, los indicadores y los filtros parten de esa condición.
- **`access.py`:** `visible_project` responde 404 si no se ve; `managed_project`, además, 403 si no se gestiona (`can_manage_project`).
- **`service.py`:** alta, edición, estado, archivo, eliminación y favoritos. `change_state` es el único camino que escribe el estado y las fechas reales, y `ACTIONS` describe cada cambio: de dónde a dónde, su texto y si pide motivo.
- **`members.py`:** agregar, cambiar el papel y quitar. Quitar a quien tiene tareas sin terminar exige `reassign_to`. `adjust_memberships` ajusta las participaciones cuando cambia el rol de la cuenta; la llama `users/service.py` en la misma transacción.
- **`states.py`:** los estados de partida de cada metodología (`DEFAULT_STATES`) y su alta, edición, orden, desactivación y reactivación. Desactivar uno con tareas exige `move_to`, de la misma categoría.
- **`labels.py` y `fields.py`:** las etiquetas y los campos personalizados: alta, edición, orden y archivo. Sus rutas están en `data_routes.py` y comparten con los estados `item_page` y `run_setting` (`settings_routes.py`).
- **`validation.py`** (`clean_project_data`): la única fuente de las reglas de los datos. El formulario no lleva validadores.
- **Concurrencia:** toda operación bloquea primero el proyecto (`lock_project`) y después a las personas (`lock_staff`), siempre en ese orden. Editar compara `version`.
- **Eliminar** borra la configuración y después el proyecto. Se ofrece solo si `has_content` es falso, y las claves foráneas `RESTRICT` lo rechazarían igual.
- **Interruptor:** con `PROJECTS_ENABLED` apagado, un `before_request` de los blueprints `projects`, `tasks` y `my_tasks` responde 404 (`require_module_on`) y `navigation.py` quita la opción del menú.
- **Auditoría:** cada cambio queda en `auditoria_administrativa` (acciones `PROYECTO_*`) y, desde que el proyecto tiene contenido, también en su historial.
- **`history.py`:** escribe y muestra `historial_proyecto`, el de solo añadir del proyecto y de sus tareas. Cada `ProjectEvent` tiene su frase, icono y tono en `STYLES`; un test exige que no falte ninguno.
- **`content_routes.py`:** las pestañas Archivos e Historial.

### Tareas (`v2.0.0`)

`src/workdesk/tasks/`, reglas en `docs/06` (RN-193, RN-194, RN-197 y RN-198) y tablas en `docs/09` (13 ter.2 y 13 ter.3).

- **Autorización:** quien ve el proyecto ve sus tareas y puede comentarlas; `can_create_task` y `can_edit_task` deciden lo demás. En un proyecto de solo lectura, `open_project` rechaza cualquier cambio.
- **`service.py`:** crear, editar, estado, avance, bloqueo, pasos y seguir. `change_state` es el único camino que escribe el estado y las fechas reales. Todo bloquea primero el proyecto; editar compara `version` (`TaskConflictError`).
- **`progress.py`:** `project_progress` lee una vez las tareas del proyecto, arma el árbol y calcula. El calendario laboral solo se consulta si hay que comparar tareas con fechas. `progress_of` hace lo mismo para varios proyectos (la portada).
- **`upkeep.py`:** abrir y cerrar asignaciones, pasar las tareas de una persona a otra y mover las de un estado. Lo usan también `projects/members.py`, `projects/states.py` y `users/service.py`.
- **`changes.py`** y sus rutas, **`field_routes.py`:** el cambio de un solo dato (`change_field`) y su reverso (`undo_change`), que usan las mismas funciones de `service.py`. El último cambio se guarda en la sesión firmada (`deshacer`) con la versión que dejó; si la tarea ya no tiene esa versión, no se deshace.
- **`comments.py` y `mentions.py`:** solo cuenta como mención el `@usuario` de alguien que puede ver el proyecto. `menciones` guarda a quién se avisó: editar el comentario avisa solo a los nuevos. `highlight` escapa el texto antes de resaltar.
- **`files.py`:** los archivos de una tarea y los del proyecto; los de un comentario eliminado dejan de verse.
- **`due.py`:** `claim_due_soon` y `claim_overdue` toman las que vencen con `SKIP LOCKED` y guardan la fecha avisada, como los activos. `run_task_notices` (`scheduler.py`) las agrupa en un aviso por persona.
- **Avisos:** los seis de `TASK_NOTIFICATION_EVENTS`, con el destinatario `PROYECTO` en el catálogo. Quién recibe cada uno se decide en `notifications/events.py`.
- **Sin JavaScript** todo funciona con formularios; `tasks/mentions.js` solo agrega los botones de mención.

### Dependencias y fechas calculadas (`v2.1.0`)

Reglas en `docs/06` (RN-202 y RN-203) y tabla en `docs/09` (13 ter.7).

- **`dates.py`:** `update_containers` recalcula las fechas de las tareas que contienen a la que cambió, hasta el primer nivel. Lo llaman crear, editar, cancelar y retomar en `service.py`, en la misma transacción. No sube la `version` de esas tareas: quien las esté editando no pierde lo suyo. `has_calculated_dates` decide si se pueden escribir a mano y `with_calculated_dates` responde lo mismo para una página de la Lista o la Tabla.
- **`workdays.py`:** `Workdays` cuenta, mueve y mide en días laborales con el calendario vigente, que lee una sola vez y solo si hace falta. Trabaja con momentos: el comienzo de cada día.
- **`dependencies.py`** (leer): `list_dependencies` devuelve lo que va antes y lo que va después, con su frase y su problema. `problem_of` compara las fechas previstas, salvo que la tarea ya haya empezado o terminado; entonces manda lo que pasó. `order_warning` es el aviso al cambiar de estado.
- **`dependency_changes.py`** (escribir): agregar, cambiar y quitar, con el proyecto bloqueado. Cambiar cierra la fila y abre otra. Un círculo se busca recorriendo las dependencias vigentes del proyecto, y el mensaje nombra las tareas por las que pasa. `find_tasks` encuentra la otra tarea por su código o por su título.
- **`dependency_routes.py`:** exige gestionar el proyecto (403). Si el texto coincide con varias tareas, `dependency_choose.html` pregunta cuál.
- **Es aditivo:** una dependencia no sube la `version` de ninguna de las dos tareas, salvo que mueva a la que espera (ver «Programación»). Queda en el historial de la que espera.

### Programación, holgura y ruta crítica (`v2.1.0`)

Reglas en `docs/06` (RN-204 y RN-205) y diseño en `docs/11` (41.1 quater).

- **`tasks/schedule.py`** solo calcula: no lee ni escribe. `Schedule` recibe las tareas del proyecto (`TaskNode`, las mismas del avance) y sus dependencias, y las recorre en orden topológico (`graphlib`). `moves_after` dice qué se desplaza y qué no se mueve solo; `slack`, la holgura; `critical_links`, las dependencias de la ruta crítica. `gap` y `right_day` comparan dos tareas, y con ellas también se avisa que una dependencia no se cumple: lo que se propone siempre la cumple.
- **`tasks/scheduling.py`** lo une a la base. `with_shifts(task, cambio, ...)` bloquea el proyecto, hace el cambio y calcula lo demás. Si algo se mueve y la persona no lo confirmó, lanza `ShiftsToConfirm`; la ruta deshace la transacción y muestra la vista previa. Al confirmar **se repite todo** y se compara la huella (`Plan.token`) de lo que la persona vio: si cambió una fecha, una versión, un aviso o un permiso, se muestra de nuevo. No se guarda ninguna propuesta a medias.
- **`tasks/shift_page.py`** y `tasks/shifts.html` son la vista previa. Reenvía el mismo formulario a la misma dirección, con la huella en `mover`. La usan las fechas (`field_routes.py`), «Editar tarea» (`routes.py`) y las dependencias (`dependency_routes.py`); no hay rutas nuevas. En el modal, `data-confirm-wide` lo centra.
- **Aplicar** sube la `version` de cada tarea movida, escribe su evento y recalcula de una vez las tareas que las contienen (`update_all_containers`): el número de consultas no depende de cuántas sean.
- **Deshacer** (`undo_shifts`) busca esos eventos entre el primero y el último que guardó la sesión, y no hace nada si una de las tareas tiene otra versión o ya no se puede editar.
- **`workdays.between`** cuenta por semanas enteras y busca los feriados con `bisect`: programar un proyecto lo pregunta miles de veces.

### El Gantt (`v2.1.0`)

Reglas en `docs/06` (RN-206) y diseño en `docs/11` (41.1 quater).

- **`tasks/gantt.py`:** `load_gantt` toma el árbol de la Lista (`task_list`) y le suma a cada fila su barra, sus días laborales, si está atrasada y lo que espera. `waits_of` (`dependencies.py`) trae las dependencias de todas en una consulta. Los días laborales se leen una sola vez, y el número de consultas no depende de las tareas.
- **La tabla es la fuente:** `projects/gantt.html` escribe una tabla completa, que es lo que se ve sin JavaScript y lo que lee un lector de pantalla. Cada fila lleva sus fechas y dependencias en atributos `data-`.
- **`projects/gantt.js`** convierte esa tabla en la lista fija de la izquierda y dibuja el SVG a su lado, con `aria-hidden`. Se vuelve a dibujar cuando cambian las filas (`wd:rows`, que envía `task-list.js` al plegar o al renovarse la vista) y al cambiar el ancho. Solo se deslizan las barras que están a la vista.
- **`projects/gantt-routes.js`** decide por dónde va cada flecha. No toca la página: recibe las barras y las dependencias y devuelve los puntos, así que se prueba aparte. `gantt.js` lo carga con la dirección que le da la plantilla (ver `docs/10`, 136.1). Si no se puede cargar, queda la tabla.
- **La ruta crítica** viene en cada fila (`data-critical`) y en cada dependencia. El botón solo cambia una clase del dibujo: no se vuelve a dibujar nada.
- **Lo elegido** (escala, flechas y ruta crítica) se guarda en `localStorage`, por proyecto.
- **El puntero quieto no señala:** cuando la página se mueve debajo de él, el navegador avisa igual, y eso quitaría la fila elegida con el teclado. Lo que quedó debajo se señala cuando el puntero vuelve a moverse.

### Lista y Tablero (`v2.0.0`)

Reglas en `docs/06` (RN-198) y pantallas en `docs/11` (41.1 ter).

- **`tasks/views.py`:** `read_filters` lee los filtros de la dirección e ignora lo que no corresponde; `task_list` arma el árbol y `board_lanes`, los carriles con sus columnas. El número de consultas no depende de las tareas. Las rutas están en `projects/view_routes.py`.
- **La Lista de un proyecto grande:** una consulta liviana trae solo lo necesario para el árbol y los filtros, y después se cargan completas las primeras 500 (`LIST_SHOWN`). `TaskList.cut` dice si quedaron otras; `?todas=1` las muestra.
- **Volver al mismo lugar:** los formularios llevan `volver`, la dirección de la vista con sus filtros. `return_url` (`projects/access.py`) solo acepta la Lista, el Tablero, la Tabla o el Gantt de ese proyecto, con un `#tarea-<n>` opcional.
- **`/tasks/<n>/fields/<dato>`** es una pantalla de confirmación más. `common/confirm-modal.js` la abre junto al dato cuando el enlace lleva `data-confirm-modal="near"`.
- **`/tasks/<n>/panel`** devuelve solo el contenido del panel. Abierta sin la cabecera `X-WorkDesk-Fetch`, lleva a la página de la tarea.
- **`projects/live-view.js`** envía los formularios de la vista en segundo plano, vuelve a pedir la página y reemplaza `[data-live]`; así el servidor es el único que dibuja. Conserva el foco (`data-focus-key`), el desplazamiento (`data-keep-scroll`) y lo escrito (`data-keep`). Si la sesión terminó, lleva al inicio de sesión.
- **Eventos entre scripts,** porque ningún módulo importa a otro: `wd:content` (hay contenido nuevo), `wd:live-failed` (el cambio no se guardó) y `wd:navigate` (el modal va a cambiar de página y la vista puede evitarlo).
- **`projects/board.js`** mueve la tarjeta al soltarla y la devuelve a su lugar si el servidor no acepta el cambio.

### Etiquetas, campos y Tabla (`v2.0.0`)

Reglas en `docs/06` (RN-199) y tablas en `docs/09` (13 ter.5).

- **`models/campo.py`:** `FieldType` es la lista cerrada de tipos y `VALUE_COLUMNS` dice en qué columna de `valores_campo` guarda cada uno. `CampoPersonalizado.clave` («custom-12») es su nombre en los formularios y en las direcciones.
- **`tasks/custom.py`:** valida lo que llega con una función por tipo (`_PARSERS`), lo guarda y lo muestra. `create_task` y `update_task` lo usan en la misma transacción y suman los errores de todo el formulario (`_all_valid`).
- **Formularios:** `with_custom_fields` (`tasks/forms.py`) agrega a un formulario un campo por cada campo del proyecto. `tasks/_custom.html` los dibuja y también muestra los valores.
- **Un enlace** solo puede ser `http` o `https`: uno `javascript:` se ejecutaría al pulsarlo.
- **Números:** `parse_decimal` (`cleaning.py`) lee «1.234,5» y `format_number` (`formatting.py`) lo escribe. La estimación de una tarea usa los mismos.
- **`tasks/table.py`:** una consulta liviana trae ordenadas todas las tareas que cumplen los filtros, con el valor por el que se agrupa; de ahí salen los grupos y los totales. Después se cargan completas solo las 100 de la página. El número de consultas no depende de las tareas.
- **`_lens`** es el único lugar que sabe cómo ordenar y agrupar por cada columna. Una columna nueva se agrega ahí y en `BASE_COLUMNS`.
- **Los enlaces de la Tabla** llevan solo los parámetros que ella conoce (`view_params`, `projects/saved_views.py`): `url_for` interpreta algunos, como `_external`, y no deben llegar desde la dirección.

### Vistas guardadas, búsqueda, selección y novedades (`v2.0.0`)

Reglas en `docs/06` (RN-197, RN-200 y RN-201) y tablas en `docs/09` (13 ter.5).

- **`projects/saved_views.py`:** `view_params` es la lista cerrada de parámetros que se guardan de cada vista; lo demás se descarta. Lo que se guarda sale de `volver`, la dirección que la persona tenía abierta. `load_menu` dice cuál está abierta (`?vista=<id>`) y si tiene cambios. Quién la puede cambiar lo decide `can_change_saved_view`.
- **La búsqueda** usa las mismas funciones que la base de conocimiento (`search.py`) sobre `vector_busqueda`. `_text_condition` (`tasks/views.py`) reúne las formas de coincidir y `text_relevance` ordena la Tabla.
- **`tasks/bulk.py`:** `change_tasks` cambia cada tarea con `change_field`, dentro de su propio punto de guardado (`SAVEPOINT`), y devuelve un `BulkResult` con las cambiadas, las que ya estaban así y las que no se pudieron, por motivo. Con `notify=False` cada cambio calla su aviso, y al final sale uno por persona.
- **`tasks/bulk_routes.py`:** la página que elige el valor nuevo (`/projects/<n>/tasks/bulk/<dato>`) y las dos de novedades. Cada casilla envía `<número>-<versión>`.
- **Novedades:** `latest_event_id` es el último evento de `historial_proyecto`, que recibe todo lo que cambia una vista. Las rutas `/news` están en `PASSIVE_ENDPOINTS` (`auth/session.py`): no cuentan como actividad.
- **Scripts:** `projects/selection.js` cuenta y conserva lo marcado cuando la vista se renueva; `projects/news.js` pregunta y muestra el aviso; `projects/shortcuts.js`, los atajos. La barra de selección aparece con CSS (`:has`), así que no depende de ellos.
- **Una vista guardada se abre recargando la página:** cambia la barra y las pestañas, que están fuera de `[data-live]`. Por eso `live-view.js` deja pasar un `wd:navigate` que empezó fuera de esa zona.

### Mis tareas, tickets y activos (`v2.0.0`)

Reglas en `docs/06` (RN-195 a RN-197) y tablas en `docs/09` (13 ter.2 y 13 ter.4).

- **`tickets/tasks.py`:** agregar, editar, terminar y quitar las tareas de un ticket. Todo bloquea primero a la persona que queda a cargo y después el ticket, y no cambia `tickets.version`. `check_pending_tasks` lanza `PendingTasksError` con los nombres de las pendientes; la llama `change_state`, con el ticket ya bloqueado, y la pantalla de «Resolver», antes de mostrar el formulario.
- **Qué cierres no la exigen:** cancelación, duplicado, excepcional y con el módulo apagado (`_require_finished_work`, `tickets/lifecycle.py`).
- **Una tarea de ticket no pasa por las rutas de las de proyecto:** `get_task` no la encuentra, y `/tasks/<n>` lleva a su ticket.
- **`tasks/links.py`:** los vínculos, en los dos sentidos. Bloquea el ticket y después el proyecto. `tasks_of_ticket` y `tasks_of_asset` reciben a la persona y solo devuelven tareas de los proyectos que ve.
- **Condición y política:** `managed_projects_condition` y `editable_tasks_condition` son las versiones SQL de `can_manage_project` y `can_edit_task`; un test comprueba que coinciden.
- **`create_tasks_from_assets`** crea cada tarea con `create_task(notify=False)` y avisa una sola vez al final.
- **`tasks/mine.py`:** `pending_tasks` ordena por fecha, junta proyectos y tickets en una consulta y muestra hasta 200. `finish_states` busca en otra el estado *Hecha* de cada proyecto, que es lo que envía la casilla.
- **`tasks/access.py`:** lo que comparten las rutas de tareas (404, 403, volver y ejecutar). `return_url` acepta además `/my-tasks`.
- **Vencimientos:** `claim_due_soon` y `claim_overdue` toman las tareas de las dos clases.

### Mi cuenta

`GET, POST /account` (`src/workdesk/account/`), disponible para todos los roles (RN-150). Usa el layout principal y se enlaza desde la sidebar y desde el menú del avatar.

- **Mis datos:** nombre, usuario, correo y rol, de solo lectura (los gestiona el Administrador).
- **Información de contacto:** el usuario edita su teléfono, cargo y departamento o área. `account/service.py` (`update_own_contact`) delega en `users.service.update_profile`, así que reutiliza su validación y su auditoría (`USUARIO_MODIFICADO` con el propio usuario como actor y solo los campos cambiados). Aunque el formulario reciba nombre, apellido, correo, username o rol, se ignoran.
- La pantalla no recibe el identificador de ningún usuario: solo edita la cuenta de la sesión actual.
- **Apariencia** (`v1.1.0`): «Según el sistema», «Claro» u «Oscuro», en un formulario que envía a `POST /account/theme` (`ThemeForm`, `account/forms.py`). `set_theme_preference` (`account/service.py`) guarda `usuarios.preferencia_tema` sin auditoría ni fecha de modificación (es una preferencia propia). Sin JavaScript vuelve a «Mi cuenta» con el aviso «Tu tema se guardó.»; con él, `static/js/common/theme-switch.js` cambia el tema al instante y guarda en segundo plano (el servidor responde 204 a su envío, que lleva `X-WorkDesk-Fetch`). El mismo selector está en el menú del usuario, como tres botones con `aria-pressed`.
- **Atajos de teclado** (`v2.0.0`), solo para el personal: un botón los activa o los desactiva (`POST /account/shortcuts`, `usuarios.atajos_teclado`). Apagados, ni la ayuda ni el script llegan a la página.
- **Seguridad:** enlace al cambio de contraseña.
- Con el cambio de contraseña obligatorio pendiente, `/account` se redirige a `/account/password` (guardia de `auth/routes.py`).
- `ContactForm` (`users/forms.py`) comparte los campos de contacto con el formulario de edición del Administrador.
- Los errores se muestran junto a cada campo y nunca se devuelven las contraseñas enviadas.
- El botón "Mostrar/Ocultar" es una mejora progresiva (`static/js/common/password-toggle.js`, compartido con la creación de usuarios): el formulario funciona sin JavaScript.

---

## Sesiones

La sesión utiliza Flask-Login.

Configuración relevante:

```text
SESSION_COOKIE_NAME     = workdesk_session (por HTTPS, __Host-workdesk_session)
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = Lax
SESSION_COOKIE_SECURE   = configurable
session_protection      = strong
```

El nombre de la cookie lo fija `create_app` (`security/startup.py`, `session_cookie_name`) desde `v0.8.0`: el de Flask, `session`, delataba con qué está hecha la aplicación. El prefijo `__Host-` hace que el navegador solo la acepte con `Secure`, `Path=/` y sin dominio. El login y el logout vacían la sesión entera.

**La sesión queda atada al navegador** (`session_protection = strong`): Flask-Login guarda una huella de la IP y del User-Agent y, si cambian, descarta la sesión y pide entrar de nuevo con «Tu sesión se cerró porque cambió el navegador o la conexión desde la que entraste.» (la señal `session_protected` de Flask-Login la anota y `login_message`, en `auth/session.py`, elige el aviso; quien nunca entró sigue viendo «Debes iniciar sesión para acceder.»). Así una cookie robada no sirve desde otro equipo, y por eso cambiar de navegador (o activar la emulación de un celular después de entrar) cierra la sesión. Solo pasan por esa protección las peticiones que necesitan saber quién es la persona: un estático, `/health` y una URL sin ruta no cargan al usuario (`is_sessionless_request`), porque las herramientas del navegador piden sus propios archivos con el User-Agent real y cerraban la sesión de quien probaba la vista móvil (`tests/test_session_limits.py` y `tests/test_request_cost.py` lo comprueban).

**Arranque seguro** (`security/startup.py`): con `APP_ENV=production` la aplicación no arranca si la `SECRET_KEY` tiene menos de 32 caracteres o si el modo depuración está activo; en cualquier entorno rechaza el texto de ejemplo del README como clave, y tampoco arranca si los adjuntos o los respaldos quedan dentro de `static` o uno dentro del otro.

**Bloqueo por intentos fallidos sin carreras:** el login y el cambio de contraseña bloquean la fila del usuario (`SELECT ... FOR UPDATE`) antes de mirar el bloqueo y verificar la contraseña (ver «Revisión previa a `v0.8.0`» en `docs/14_historial_de_implementacion.md`, sección 5).

En desarrollo local HTTP:

```text
SESSION_COOKIE_SECURE=false
```

En una futura ejecución HTTPS deberá utilizarse:

```text
SESSION_COOKIE_SECURE=true
```

---

### Límites de sesión

```text
Inactividad máxima:  SESSION_IDLE_MINUTES (30 por defecto)
Duración máxima:     SESSION_MAX_HOURS    (8 por defecto)
```

Al iniciar sesión se guardan en la cookie firmada el instante de inicio y el de última actividad. En cada petición autenticada se comprueban ambos límites (`before_app_request` en `auth/routes.py`; lógica en `auth/session.py`). Si alguno se supera, se cierra la sesión y se redirige al login con el aviso "Tu sesión expiró".

- Una sesión autenticada sin marcas de tiempo válidas se considera expirada.
- `/health` y `static` no renuevan la actividad ni provocan la expiración.
- Las consultas que el navegador hace solo (hoy, la de la campana de notificaciones, cada 30 segundos: `PASSIVE_ENDPOINTS` en `auth/session.py`) **se comprueban como cualquier petición pero no cuentan como actividad**: si contaran, una pestaña abandonada renovaría la sesión sin parar y la inactividad nunca se aplicaría. Con la sesión expirada responden `401` en JSON, sin cerrarla: la siguiente acción de la persona la cierra con su aviso. El latido del bloqueo de edición de un ticket (`v0.4.0`) sí renueva la sesión mientras la pantalla de edición está abierta: quien tiene un formulario abierto está trabajando.
- Valores menores o iguales a cero impiden iniciar la aplicación.

---

### token_version

Cada usuario posee:

```text
token_version
```

Si la versión almacenada en la sesión no coincide con la versión actual del usuario:

```text
sesión inválida
```

Esto permite invalidar sesiones anteriores sin mantener una tabla persistente de sesiones.

---

## Layout y navegación

---

### App shell

`templates/layouts/app.html` es el layout de las pantallas autenticadas (dashboard, administración y usuarios). Las pantallas de acceso y las páginas de error son independientes y no lo usan.

- **Sidebar** de 248 px sobre `#111827` con icono y texto. Se contrae a 72 px (solo iconos, con tooltip) con el botón "Contraer", sin que ningún icono ni el isotipo se muevan: solo se desvanecen los textos (ver «Barra lateral: logotipo y transición» en `docs/14_historial_de_implementacion.md`, sección 5); la preferencia se guarda en `localStorage` (`static/js/common/layout.js`, mejora progresiva) y `common/sidebar-state.js`, en el `<head>`, la aplica antes de pintar. Por debajo de 992 px se convierte en `offcanvas`.
- **Tema:** el layout base (`templates/layouts/base.html`) carga `static/js/common/theme-state.js` en el `<head>`, sin `defer`, y pone `data-wd-theme` y `data-bs-theme` en `<html>` antes del primer pintado, también en el Login y las páginas de error. Con `data-wd-theme="dark"`, el bloque oscuro de `app.css` da otro valor a cada token de color. La elección es de cada cuenta (`usuarios.preferencia_tema`, ver «Mi cuenta»): con sesión, `theme_context` (`account/service.py`) la pone en `data-wd-theme-choice` y, si es «Claro» u «Oscuro», escribe también los dos atributos desde el servidor (funciona sin JavaScript); el script resuelve «Según el sistema» con `prefers-color-scheme`, sigue sus cambios con la página abierta y copia la elección al navegador (`localStorage`, clave `workdesk.theme`), de donde la toman el Login y las páginas de error, que no tienen sesión. Sin ninguna elección vale «Según el sistema» (ver «El selector» en `docs/11`, sección 41.1).
- **Topbar** de 64 px con avatar de iniciales, nombre, rol y menú de usuario (cambiar contraseña, cerrar sesión mediante POST con CSRF). En móvil: botón de menú, marca y avatar.
- **Accesibilidad:** enlace "Saltar al contenido", `aria-current="page"` en la opción activa, foco visible y etiquetas ARIA.
- **Avisos:** las categorías de `flash` (`success`, `error`, `warning`, `info`) se traducen a alertas de Bootstrap cerrables.
- **La campana de notificaciones** de la topbar (a la izquierda del menú del usuario) lleva al centro de notificaciones y cuenta las no leídas (ver "Notificaciones internas"). No se muestran controles que todavía no funcionan. El buscador de tickets de la topbar también funciona (ver "Listado de tickets").

---

### Navegación por rol

Se define en `src/workdesk/navigation.py` (`MAIN_NAVIGATION` y `ACCOUNT_NAVIGATION`) y se filtra **en backend** por rol antes de llegar a la plantilla: las opciones no autorizadas no se envían al navegador (`docs/11`, sección 5.5). Un `context_processor` (`layout_context`) entrega a la plantilla los enlaces del usuario con la opción activa marcada. Es solo presentación: cada ruta protegida sigue comprobando la autorización por sí misma.

- Hoy incluye solo las pantallas que existen: Dashboard (todos), Tickets (personal) o Mis tickets (Solicitante), Crear ticket (todos), Carga de trabajo (personal), Proyectos (personal, si el módulo está encendido), Reasignación (Supervisor y Administrador), Base de conocimiento (todos), Reportes (personal), Notificaciones (todos), Grupos (Supervisor), Administración (Administrador) y Mi cuenta (todos). "Tickets" y "Mis tickets" llevan al mismo listado y se marcan activas también en el detalle y en las pantallas de editar, cambiar prioridad, cambiar estado, asignación, escalamiento, solicitantes, y editar o eliminar un comentario o un archivo (`TICKET_SCREENS`); "Crear ticket" solo se marca activa en el formulario (`tickets.new_ticket`).
- Administración se marca activa en el hub, en todas las pantallas de usuarios, de catálogos, de grupos y de SLA; Grupos (del Supervisor), en las de grupos; Notificaciones, en el centro de notificaciones; Mi cuenta, en `/account` y en el cambio de contraseña.
- `layout_context` entrega además `unread_notifications` (el número de no leídas del usuario): una consulta por página autenticada, resuelta por el índice `(usuario_id, leida, fecha_creacion)`.
- Para añadir una opción cuando exista su pantalla, basta con añadir un `NavItem` indicando los roles que la ven.
- Las iniciales del avatar salen de `user_initials` (nombre y apellido; usa el username si no hay ninguno).

---

### Hub de administración

`GET /admin` muestra las cuatro secciones del diseño (UI-014), definidas en `src/workdesk/admin/hub.py`: Personas y organización, Configuración de tickets, Operación y políticas, y Sistema y seguridad. Están implementadas y enlazadas "Usuarios", "Grupos", "Categorías", "Prioridades", "Ubicaciones", "Motivos de espera", "Estados y transiciones", "Comentarios y edición", "Creación de tickets", "SLA", "Cierre y reapertura", "Notificaciones", "Archivos", "Carga y planificador", "Retención", "Activos", "Proyectos", "Tipos de proyecto", "Tipos de tarea", "Seguridad y sesión", "Auditoría", "Respaldos" y "Estado del sistema": todas las del diseño. Una sección futura se mostraría atenuada, con la etiqueta "Próximamente" y sin enlace, hasta indicar su ruta en `hub.py`.

---

### Estilos

- `static/css/app.css`: tokens del Design System (`--wd-*`) y base. Es el único archivo que escribe colores.
- `static/css/theme.css`: mapea los tokens a las variables de Bootstrap (colores, radio, tipografía, botones, tarjetas, tablas, badges suaves), sin ningún color propio. No se modifican los archivos de `static/vendor/`.
- `static/css/layout.css`: la estructura de la aplicación: sidebar, topbar, encabezados de página, hub y formularios.
- `static/css/components.css`: los componentes de cualquier pantalla: estados vacíos, búsqueda en el móvil, tablas apiladas, avisos emergentes, el botón que trabaja, chips, el menú de acciones, copiar y el modal de confirmación (`v0.9.0`, cierre: antes vivían en `layout.css`, que pasaba de 2000 líneas).
- `static/css/sizes.css`: los largos de las barras dibujadas en el servidor (sin estilos en línea).
- Hojas de una pantalla o un módulo, que solo cargan quienes las usan: `ticket.css` (detalle, listado y «Crear ticket»), `files.css` (la subida de archivos y el visor de imágenes: detalle y «Crear ticket»), `knowledge.css`, `dashboard.css`, `reports.css`, `workload.css`, `audit.css` y `system.css`.
- `static/css/auth.css` y `errors.css`: login, cambio de contraseña y páginas de error (con sus estilos de formulario propios).

---

## Respuestas JSON y cabeceras de seguridad

WorkDesk no tiene API pública. Las cuatro rutas JSON (`GET /health`, `GET /notifications/unread-count`, `POST /tickets/<n>/lock/renew` y `POST /tickets/<n>/lock/release`) y el `401` de la sesión expirada son consultas que hace su propio JavaScript. `docs/10` (secciones 33 y 34) preveía un prefijo `/api/v1/` para cuando formen una interfaz reutilizable; hoy no lo usan y no se renombraron.

- **Las redirecciones como dato** (`responses.py`, `register_fetch_redirects`, desde `v0.9.0`): lo que el JavaScript propio envía con `X-WorkDesk-Fetch: 1` (la subida con progreso, el modal de confirmación) recibe una redirección como `{"redirect": "..."}` y navega a ella (ver «Confirmaciones en un modal» en `docs/14_historial_de_implementacion.md`, sección 5).
- **Una forma de error** (`responses.py`, `json_error`): `{"ok": false, "error": "<código>", "message": "<texto>"}`, con códigos estables (`session_expired`, `lock_held`, `ticket_closed`) y sin caché. Las respuestas correctas conservan su forma (`{"ok": true}`, `{"ok": true, "released": bool}`, `{"unread": N}` y la de `/health`).
- **Cabeceras en todas las respuestas** (`security/headers.py`, un único `after_request`; `setdefault`, así que una ruta que fija la suya, como la descarga de un adjunto, manda): `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`, `Content-Security-Policy`, `Cross-Origin-Opener-Policy` y `Cross-Origin-Resource-Policy` (`same-origin`), `Permissions-Policy` (sin cámara, micrófono, ubicación, pagos ni USB), `X-Permitted-Cross-Domain-Policies: none` y `Cache-Control: no-store` en todo lo que no sea un archivo estático. `Strict-Transport-Security` solo con `SESSION_COOKIE_SECURE=true`.
- **La política de contenido** (`default-src 'self'`, `script-src 'self'`, `style-src 'self'`, `img-src 'self' data:`, `frame-ancestors 'none'`...) no admite nada en línea: cada script es un archivo propio cargado como módulo y, desde la revisión previa a `v0.9.0`, ninguna plantilla tiene un `style=` (el largo de una barra es una clase de `sizes.css`). La descarga de un adjunto lleva su propia política, `default-src 'none'; sandbox`. `tests/test_frontend_conventions.py` y los tests de navegador lo vigilan.

---

## Detalle de los comandos

`seed-demo-articles` (`seeds/demo_articles.py` y `demo_articles_data.py`, entrega 5 de `v0.7.0`) carga 11 artículos de ejemplo con los servicios reales y, si están los tickets de `seed-demo-tickets`, vincula cinco de ellos con su ticket (también en artículos ya cargados): publicados y borradores, públicos y privados, destacados y de distintas categorías, con fechas de publicación repartidas en el tiempo. Necesita `seed-demo` y `seed-catalogs`, usa las categorías Redes, Hardware, Correo e Impresoras si existen (si no, la de respaldo y lo avisa), no repite un artículo del mismo título y no se ejecuta en producción.

`seed-demo-assets` (`seeds/demo_assets.py` y `demo_assets_data.py`, entrega 5 de `v1.2.0`) carga 32 activos con los servicios reales (alta, entregas, devoluciones, condición y baja) y, si están los tickets de `seed-demo-tickets`, los vincula (también en activos ya cargados). Las fechas de las entregas son relativas al día en que se ejecuta y se escriben aparte, porque los servicios sellan la hora actual. Necesita `seed-demo`; sin las ubicaciones de la demostración, los activos quedan sin ubicación y lo avisa. No repite un activo con el mismo código y no se ejecuta en producción.

`seed-demo-projects` (`seeds/demo_projects.py` y `demo_projects_data.py`, entrega 8 de `v2.0.0`) carga cuatro proyectos con 48 tareas y cinco tareas de tickets. Los hechos de cada proyecto se ejecutan en el orden en que ocurrieron, con los servicios reales; como estos anotan la hora actual, `_stamp` fecha cada uno en cuanto ocurre. Las fechas son días hábiles desde el día de la carga, según el calendario laboral. No deja avisos: serían de hechos pasados. Reconoce un proyecto por su nombre y no lo toca, pero completa los vínculos con los tickets y equipos que se hayan cargado después, salvo si está terminado o archivado. Desde `v2.1.0` carga también las dependencias (`DemoTask.waits`) y las agrega a los proyectos ya cargados; una que alguien quitó no vuelve. Una tarea tiene fecha fija (`DemoTask.fixed`), solo al crear el proyecto. Necesita `seed-demo` y `seed-catalogs`, y no se ejecuta en producción.

`sla-rebuild` y `sla-status` calculan y muestran los períodos de SLA de los tickets (ver "Períodos de SLA").

`backup-create`, `backup-verify` y `backup-list` crean, comprueban (sin la base de datos; por defecto el más reciente) y listan los respaldos de `BACKUPS_DIR` (ver «Respaldos (entrega 8 de `v0.8.0`)» en `docs/14_historial_de_implementacion.md`, sección 5). `backup-verify` termina con error si el respaldo no se debe restaurar. `backup-restore` los restaura, con todas las comprobaciones de «Restauración y estado del sistema».

`run-scheduler` (`src/workdesk/scheduler.py`, entrega 8 de `v0.5.0`, ver "Planificador"): avisa de los SLA próximos a vencer y vencidos y cierra los tickets `Resuelto` que nadie validó y, desde `v1.2.0`, avisa de la vida útil y la garantía de los activos (`Avisos de activos: N.`, solo si hubo). Sin opciones queda en marcha (bucle cada `SCHEDULER_INTERVAL_SECONDS`, `--interval` lo cambia, Ctrl+C lo detiene); con `--once` hace una pasada. En el bucle solo imprime cuando hubo algo que hacer; con `--once` informa `SLA próximo a vencer: N. SLA vencido: N. Tickets cerrados automáticamente: N. Errores: N.` y falla si algún elemento falló. Se puede repetir sin riesgo.

`seed-demo-notifications` (`src/workdesk/seeds/demo_notifications.py`, entrega 5 de `v0.5.0`): deja cinco notificaciones de ejemplo por persona para ver el centro de notificaciones y la campana, para ver el centro con datos sin tener que provocar eventos (ver "Notificaciones internas").

- sin opciones, las crea para el equipo de `seed-demo`; con `--username` (se puede repetir), para esas cuentas, por ejemplo la del Administrador real, que `seed-demo` no crea;
- necesita tickets que la persona pueda ver (por ejemplo, los de `seed-demo-tickets`): cada aviso apunta a uno de ellos, con el mismo criterio de visibilidad que el listado. Quien no ve ningún ticket queda sin avisos y el comando lo informa con un `Aviso:`;
- el personal recibe avisos de asignación, respuesta, SLA próximo a vencer, SLA vencido y reapertura; el Solicitante, de cambio de estado, respuesta, revisión de la solución, cierre y creación. Unos quedan leídos y otros no, con antigüedades de minutos a días;
- es idempotente (no repite un aviso de la misma persona, ticket, evento y mensaje), se niega a ejecutarse con `APP_ENV=production` y falla con un mensaje claro si falta una cuenta o no hay usuarios de demostración (`seed-demo`);
- informa `Notificaciones demo creadas: N.`.

`seed-catalogs` (`src/workdesk/seeds/catalogs.py`): carga los estados, las transiciones entre estados, las prioridades con sus políticas de SLA, la categoría `Sin clasificar`, los motivos de cierre, los motivos de espera y los tipos de relación entre tickets. Es idempotente y no pisa lo que un Administrador haya cambiado. Informa cuántos registros creó de cada tipo (`políticas de SLA: N`); quien tenga una base anterior a la entrega 3 de `v0.5.0` debe volver a ejecutarlo para cargar las políticas. No carga ubicaciones ni categorías de ejemplo (ver "Catálogos de tickets").

`create-admin`:

- crea el Administrador inicial con `users.service.create_initial_administrator`: las mismas reglas que cualquier alta (forma del username y del correo de `users/rules.py`, RN-148; unicidad; política de contraseñas con `PASSWORD_MIN_LENGTH`, 12 por defecto);
- se niega si ya hay un Administrador (bloquea sus filas, así que dos ejecuciones a la vez no crean dos);
- se audita como acción del sistema (`USUARIO_CREADO`, detalle «Administrador inicial (create-admin).»);
- la contraseña la elige quien instala, así que no queda pendiente de cambio.

`sla-rebuild` deja en la auditoría `SLA_RECALCULADO` (acción del sistema) cuando recalcula algo (RN-92).

`seed-demo` (`src/workdesk/seeds/demo.py`, RN-151):

- carga un equipo de soporte ficticio de 12 personas: 2 supervisores, 4 técnicos y 6 solicitantes, con correos `@workdesk.local`, y tres grupos de ejemplo con sus técnicos y supervisores responsables (`seed_demo_groups`, idempotente por nombre);
- **no crea ningún Administrador** (el real se crea con `create-admin`);
- pide la contraseña común al ejecutarse (oculta, con confirmación) o la toma de la variable `WORKDESK_DEMO_PASSWORD`; la valida con la política de contraseñas y nunca la muestra ni la guarda;
- carga antes los roles estructurales (`seed-roles`);
- es idempotente: omite a quien ya tenga ese username o ese correo y al grupo que ya exista, sin modificarlos;
- se niega a ejecutarse con `APP_ENV=production`;
- los usuarios quedan activos y sin cambio de contraseña obligatorio, y cada creación (de un usuario o de un grupo) se audita como acción del sistema.

`seed-demo-tickets` (`src/workdesk/seeds/demo_tickets/` (un paquete) y `demo_tickets_data.py`):

- carga 108 tickets de demostración, escritos como los escribiría gente real y poco técnica (títulos vagos, prisa, el problema equivocado, prioridades exageradas), a nombre del equipo de `seed-demo`: cerca de un 70 % los crean Solicitantes (que quedan como su propio solicitante, como en la pantalla de creación) y el resto el personal, con 0, 1 o 2 solicitantes;
- **datos separados de la lógica:** `demo_tickets_data.py` solo contiene la lista (`DEMO_TICKETS`, de `DemoTicket` y `DemoAdjustment`); `demo_tickets.py` tiene el motor. Cada ticket tiene una `clave` estable (nombre corto, único, que no debe cambiar una vez cargado). Para mejorar la demostración se edita la lista. Cada paso de ajuste admite campos opcionales con valor por defecto (hoy `estado`, `motivo_espera`, `texto`, `grupo`, `asignar`, `agregar_solicitante`, `retirar_solicitante`, `motivo_retiro`, `comentario`, `nota_interna` y `adjunto`) y, cuando existan cierres y comentarios, se añaden más sin invalidar los tickets ya escritos;
- necesita `seed-catalogs` y `seed-demo`; si faltan, se detiene con un mensaje que dice qué ejecutar, y lo mismo si hay transiciones deshabilitadas que la demostración recorre («Habilítalas en Administración → Estados y transiciones»), sin cargar nada. Busca por nombre (sin distinguir mayúsculas) las categorías `Redes`, `Hardware`, `Correo` e `Impresoras` y las ubicaciones `Suc Lo Marcoleta` y `Suc Manuel Antonio Matta`, y **crea las que falten** (desde `v1.0.0`, entrega 2; ver «Datos de demostración» en `docs/14_historial_de_implementacion.md`, sección 5); si una existe pero está desactivada, la respeta: usa `Sin clasificar` o deja el ticket sin ubicación y lo informa con un `Aviso:`. Las prioridades se resuelven por código, para sobrevivir a un renombrado;
- usa los servicios reales (`create_ticket`, `update_ticket`, `change_priority`, `set_group`, `assign_technician`, `add_requester`, `remove_requester`, `add_comment`, `add_attachments` y `change_state`), así que valida, versiona y registra el historial igual que la aplicación. Los `ajustes` son pasos posteriores del personal (reclasificar, cambiar la prioridad con motivo, corregir el título, **cambiar el estado**) con su propio actor y retraso. Un ajuste con `estado` (`INICIAR`, `PONER_EN_ESPERA` o `REACTIVAR`) se ejecuta al final del paso; `motivo_espera` es el código de un motivo del catálogo y `texto` una explicación libre (solo con un motivo que la admita, como `OTRO`);
- **identidad y marca, sin migración:** al crear un ticket, el motor marca en `historial_ticket.contexto` todos los eventos que genera con `{"demo_clave": <clave>, "demo_paso": <n>}` (0 = creación, 1... = cada ajuste), junto al `motivo` si lo hay. Es la única huella del seed: permite reconocer el ticket aunque después cambie de título (en la lista o a mano) y distinguir los eventos del seed de los hechos a mano. La aplicación solo lee `contexto["motivo"]`, así que la marca no se ve en la interfaz;
- **no duplica y refresca al volver a ejecutarlo:** un ticket cuya clave ya existe no se vuelve a crear, se *refresca*: se reescriben sus fechas relativas al nuevo día de ejecución (`fecha_creacion`, `fecha_modificacion`, `fecha_hora` de los eventos del seed según su paso y `fecha_asociacion` de los solicitantes). Ejecutarlo el mismo día deja exactamente las mismas fechas, y un refresco da lo mismo que una carga nueva ese día (hay un test que lo comprueba). Las ediciones hechas a mano sobre un ticket demo (eventos sin marca) se desplazan lo mismo que el último evento del seed para seguir después de él y se recortan a «hace un minuto» si quedaran en el futuro; la fecha de modificación acompaña al evento que la originó. **No toca el contenido** (título, descripción, categoría, prioridad, versión) ni crea eventos, y nunca toca tickets creados a mano. Para cambiar el contenido de tickets ya cargados hay que recrear la base de desarrollo;
- **fechas relativas en tiempo laboral:** todo corre según un calendario laboral configurable (`WorkCalendar` / `DEMO_CALENDAR` en `worktime.py`: `dias`, `inicio`, `fin` y `feriados`; por defecto lunes a viernes de 09:00 a 18:00, sin feriados). `hace_dias` son *días laborales* antes del último día laboral (si se ejecuta un fin de semana, se cuenta desde el viernes); `hora` (en `APP_TIMEZONE`) debe caer dentro de la jornada, con el fin excluido; y `despues_horas` de cada ajuste son *horas laborales* desde el paso anterior, de modo que el reloj salta noches, fines de semana y feriados. Nada cae fuera del calendario ni en el futuro (se recorta al último momento laboral ya pasado). Desde la entrega 2 de `v0.5.0` el seed lee el calendario vigente (`resolve_work_calendar`): el que guarde el Administrador desde «SLA» o, si no hay ninguno, `DEMO_CALENDAR`, que es el calendario por defecto de todo el sistema. Con uno guardado, todas las fechas caen dentro de sus franjas y en su zona horaria, y la hora de creación de cada ticket pasa al siguiente momento de trabajo si cae en una pausa; `hora` debe caer dentro de la jornada solo cuando se usa el calendario por defecto (ver "Calendario laboral administrable"). El motor de tiempo laboral (antes `_BusinessClock`) es un módulo propio, `worktime.py`, que usará también el SLA (ver "Tiempo laboral"). Como los servicios sellan la hora actual, las fechas se escriben con un `UPDATE` de Core solo en las filas que el propio seed creó (`tickets`, `tickets_solicitantes` e `historial_ticket`). Es el único lugar del proyecto que lo hace: el guard del ORM sigue rechazando cualquier modificación normal del historial y los servicios no recibieron parámetros de fecha;
- valida sus datos antes de tocar la base (`validate_demo_tickets`: calendario coherente, horas dentro de la jornada, claves y títulos únicos, usuarios y roles, categorías y prioridades conocidas, motivo obligatorio al cambiar la prioridad, y que la secuencia de acciones de estado de cada ticket sea ejecutable desde Nuevo con la matriz de transiciones y con motivos y textos coherentes...);
- **períodos de SLA:** al terminar recalcula los períodos de todos sus tickets desde su historial (`rebuild_ticket_periods`): los servicios los abren con la hora real de la carga y el historial se mueve después a fechas pasadas, así que ese cálculo se descarta y se rehace sobre la línea de tiempo del seed. Los tickets quedan en tiempo, próximos a vencer, vencidos y pausados. Ver "Períodos de SLA";
- una sola transacción: si algo falla se revierte todo (`DemoTicketsError`);
- se niega a ejecutarse con `APP_ENV=production`;
- **grupo y asignación:** los seis últimos de la lista (bloque "Tickets con grupo y asignación") se asignan a técnicos y se agrupan: uno solo con grupo (queda `Nuevo`), uno con dos técnicos (uno se asigna a sí mismo y otro lo asigna un Supervisor), dos que además se inician y uno que queda en espera. Necesitan los grupos de `seed-demo`: si faltan, se avisa y el ticket queda sin grupo;
- los tickets sin cambios de estado ni asignación quedan en `Nuevo`; los ocho del bloque "Tickets con cambios de estado" quedan En progreso o En espera, con los cinco motivos de espera y un ciclo completo (iniciar, esperar y reactivar). **Necesita que `seed-catalogs` haya cargado las transiciones** (si faltan se detiene con ese mensaje) y, si un motivo de espera falta o está desactivado, registra la espera sin motivo y lo avisa. Al volver a ejecutarlo solo se crean los tickets nuevos de la lista: un ticket ya cargado no cambia de estado, grupo ni técnicos (hay que recrear la base de desarrollo para verlo en tickets antiguos). Los cambios de estado y de grupo no necesitan extender el refresco de fechas (sus eventos llevan la marca del seed); las asignaciones sí, porque `tickets_tecnicos` tiene fechas propias: se reescriben siguiendo a su evento (`contexto["asignacion_id"]`). Una asignación sin evento propio —por ejemplo, la que cierra un escalamiento hecho a mano, cuyo evento `TICKET_ESCALADO` no lleva `asignacion_id`— sigue al evento cuya hora coincide con la suya (se crean en la misma transacción) y su cierre nunca queda antes de su asignación (el `CHECK` de la base de datos lo exige);
- **solicitantes agregados y retirados:** los cuatro últimos de la lista (bloque "Tickets con solicitantes agregados y retirados") cambian de solicitantes después de crearse. Sus filas de `tickets_solicitantes` también tienen fechas propias: se escriben al crear y se refrescan siguiendo a sus eventos (`contexto["participacion_id"]`), en una sola actualización por fila para que un retiro nunca preceda a su asociación; los solicitantes de la creación siguen a la fecha de creación. Ver "Solicitantes del ticket";
- **comentarios y notas internas:** los cinco últimos de la lista (bloque "Tickets con comentarios y notas internas") tienen una conversación: respuestas del personal, comentarios de un Solicitante y notas internas (uno con más notas que comentarios públicos). Un paso con `comentario` escrito por un Solicitante debe ser solo ese comentario y su actor, el creador o un solicitante del ticket en ese momento (la validación lo simula); el comentario público se escribe antes que la nota y ambos antes del cambio de estado. Los comentarios tienen fechas propias (`fecha_creacion`, `fecha_modificacion` y `fecha_eliminacion`): se escriben al crear y se refrescan siguiendo a sus eventos (`contexto["comentario_id"]`), también las ediciones y eliminaciones hechas a mano. Los comentarios no suben la versión del ticket, así que no mueven su fecha de modificación. Ver "Comentarios y notas internas";
- **archivos adjuntos:** los dos últimos de la lista (bloque "Tickets con archivos adjuntos") llevan archivos reales de texto (`adjunto=("nombre.log", "contenido")`, solo `.txt`, `.log` o `.csv`), guardados con el servicio real en `UPLOADS_DIR` (`instance/uploads`; en los tests, un directorio temporal). El archivo cuelga del comentario público del paso, si no de la nota y si no, del ticket. Las fechas (`fecha_subida`, `fecha_eliminacion`) se escriben al crear y se refrescan siguiendo a sus eventos (`contexto["archivo_id"]`); volver a ejecutar el seed no duplica archivos. Ver "Archivos adjuntos".
- **resolución, cierre y reapertura:** los siete últimos de la lista (bloque "Tickets con resolución, cierre y reapertura") recorren cada camino: uno Resuelto pendiente de validación, uno confirmado por su solicitante (cerrado con `RESOLUCION_VALIDADA`), uno rechazado y resuelto por segunda vez (dos ciclos), un cierre directo sin solicitante, una cancelación (cierre directo con `motivo_cierre="CANCELACION"`), uno Resuelto sin solicitante cerrado por un Supervisor (cierre excepcional) y uno cerrado y reabierto. Los pasos usan `estado` con `RESOLVER`, `CIERRE_DIRECTO`, `CIERRE_EXCEPCIONAL`, `CONFIRMAR`, `RECHAZAR` o `REABRIR` y `texto` (la solución, el motivo de un rechazo o de un cierre) y los ejecutan los servicios reales. `CONFIRMAR` y `RECHAZAR` los ejecuta un Solicitante que sea solicitante del ticket en ese momento (el paso no puede cambiar nada más salvo su comentario público); `CIERRE_EXCEPCIONAL`, un Supervisor; y un ticket cerrado solo admite un paso `REABRIR`, solo. Las fechas de la resolución y el cierre (`tickets.fecha_resolucion` y `fecha_cierre`) y de cada validación (`validaciones.fecha_validacion`) se escriben al crear y se refrescan siguiendo a sus eventos (`TICKET_RESUELTO`, `TICKET_CERRADO` y `contexto["validacion_id"]`), también los hechos a mano; una reapertura hecha a mano deja el ticket sin fechas de cierre. Ver "Resolución, validación, cierre y reapertura".
- **relaciones y duplicados:** los cuatro últimos de la lista (bloque "Tickets con duplicados y relaciones"): dos tickets que repiten el del wifi de la bodega (`duplicado_de="wifi-bodega"`, que queda como principal de los dos, sin cambios y sin eventos de relación propios) y dos relacionados con otros (`relacionar="..."`). `duplicado_de` cierra el ticket por `mark_duplicate`, así que no puede ir con `estado`; `relacionar` y `duplicado_de` son la clave de un ticket que aparezca **antes** en la lista y sea más antiguo (la relación no puede preceder a su creación), no se repiten, el principal no es a su vez un duplicado y un ticket cerrado solo admite reabrirlo. Las fechas de cada relación (`fecha_creacion` y, si se quita, `fecha_desactivacion`) se escriben al crear y se refrescan siguiendo a sus eventos `RELACION_AGREGADA` y `RELACION_ELIMINADA` (no al de cierre del duplicado, que comparte `relacion_id`), también los hechos a mano. El comando se detiene si faltan los tipos de relación y pide ejecutar `seed-catalogs`. Ver "Relaciones y duplicados".
