# WorkDesk — Contexto actual del proyecto

## 1. Propósito

Este archivo resume el estado real y actual de **WorkDesk**.

Su objetivo es permitir que cualquier desarrollador, asistente o herramienta pueda incorporarse al proyecto sin depender del historial de conversaciones anteriores.

Este documento **no reemplaza** la documentación oficial ubicada en `docs/`.

Debe utilizarse como:

- resumen del estado actual;
- punto de entrada al proyecto;
- referencia rápida de arquitectura;
- registro de decisiones relevantes;
- guía para distinguir lo implementado de lo planificado;
- referencia para identificar el siguiente paso del desarrollo.

Cuando una decisión necesite mayor detalle, se debe consultar el documento correspondiente dentro de `docs/`.

---

# 2. Descripción general

**WorkDesk** es una aplicación web orientada inicialmente a la gestión de tickets de soporte TI.

El objetivo del MVP es permitir gestionar de forma estructurada:

- usuarios;
- roles;
- tickets;
- asignaciones;
- comentarios públicos;
- notas internas;
- archivos adjuntos;
- estados;
- prioridades;
- categorías;
- ubicaciones;
- SLA;
- notificaciones;
- dashboards;
- carga de trabajo;
- base de conocimiento;
- reportes;
- auditoría;
- administración;
- backups locales.

A futuro, WorkDesk podrá evolucionar hacia una solución más amplia de gestión del trabajo, tareas y proyectos.

Esa evolución futura no debe introducir complejidad prematura en el MVP actual. La gestión de proyectos y tareas está definida como un módulo secundario, solo para el personal, que deja a los tickets como núcleo (`docs/13_evolucion_post_mvp.md`, ola 5). Es solo planificación: todavía no existe en el código.

---

# 3. Estado actual

## Versión estable

```text
v0.9.0 — Calidad visual, responsive y accesibilidad
```

La versión `v0.9.0` está:

- implementada;
- testeada (5447 tests al cerrarla);
- documentada;
- mergeada en `main` (PR #78 a #86).

Las versiones `v0.1.0 — Fundación técnica`, `v0.2.0 — Usuarios, autenticación completa y RBAC`, `v0.3.0 — Núcleo de tickets`, `v0.4.0 — Asignación, colaboración y ciclo de vida`, `v0.5.0 — SLA y notificaciones internas`, `v0.6.0 — Dashboards y carga de trabajo`, `v0.7.0 — Administración y base de conocimiento`, `v0.8.0 — Reportes, auditoría y backups` y `v0.9.0` están etiquetadas.

## Rama estable

```text
main
```

`main` debe representar siempre el estado estable del proyecto.

## Rama de trabajo actual

```text
docs/v100-readme
```

Entrega 8 de `v1.0.0`: el README (ver «README (entrega 8 de `v1.0.0`)»). Ya están integradas la entrega 1, la revisión previa y la matriz de trazabilidad (PR #87), la entrega 2, los datos de demostración (PR #88), la entrega 3, permisos y seguridad (PR #89), la entrega 4, migraciones, logs y dependencias (PR #90), la entrega 5, código y pruebas (PR #91), la entrega 6, instalación limpia real (PR #92), y la entrega 7, capturas (PR #93). **Sin migraciones ni dependencias nuevas.** `v0.9.0` está completa e integrada (PR #78 a #86) y etiquetada.

Ya integradas en `main`: la sincronización documental (PR #4), la base RBAC (PR #5), los límites de sesión (PR #6), la auditoría administrativa (PR #7), la base de seguridad de contraseñas (PR #8), el cambio de contraseña propio y obligatorio (PR #9), el listado y creación de usuarios (PR #10), la administración de usuarios existentes (PR #11), la base de la interfaz administrativa (PR #12), "Mi cuenta" y los datos demo (PR #13, cierre de `v0.2.0`), los catálogos de tickets (PR #14), el modelo de tickets (PR #15), la administración de catálogos (PR #16), la creación de tickets (PR #17), el listado de tickets (PR #18), la edición de tickets (PR #19), el cierre de `v0.3.0` (PR #20), el seed `seed-demo-tickets` (PR #21), el plan del módulo de proyectos posterior al MVP (PR #22) y las 12 entregas de `v0.4.0` (PR #23 a #35): visibilidad y vocabulario del historial (PR #23), catálogo de motivos de espera (PR #24), estados y transiciones (PR #25), grupos (PR #26), asignación (PR #27) y solicitantes del ticket (PR #28), un arreglo del refresco de fechas del seed con escalamientos hechos a mano (PR #29), comentarios y notas internas (PR #30), adjuntos (PR #31), resolución y cierre (PR #32), relaciones y duplicados (PR #33), el bloqueo temporal de edición (PR #34) y la pantalla de Estados y transiciones con el cierre de la versión (PR #35), y las nueve entregas de `v0.5.0` (y la optimización de la suite de tests, PR #42): el motor de tiempo laboral compartido (PR #36), el calendario laboral administrable (PR #37), las políticas de SLA por prioridad (PR #38), los períodos de SLA (PR #39), el centro de notificaciones (PR #40), los avisos por los eventos de un ticket (PR #41), los indicadores de SLA (PR #43), el planificador (PR #44) y el cierre de la versión (PR #45).

`v0.6.0` se construyó en 10 entregas (PR #46 a #55): la revisión de lo construido (dos entregas), los filtros del listado, el dashboard del Solicitante, la carga de trabajo (consultas y pantalla), el dashboard operacional, la reasignación masiva (servicio y pantallas) y el cierre de la fase. Su tabla de entregas está en `docs/12_roadmap.md` y su relato, en `docs/14_historial_de_implementacion.md`.

`v0.7.0` se construyó en 10 entregas (PR #56 a #65): la revisión previa, la tabla `configuracion`, sus pantallas e interruptores, la configuración de notificaciones, la base de conocimiento (modelo y pantallas), el conocimiento en los tickets con la advertencia de duplicados, los adjuntos al crear y la liberación de bloqueos, la estructura y protecciones, y el cierre de la fase.

De `v0.8.0` ya están integradas la revisión previa (PR #66), la velocidad de la suite (PR #67), los eventos de autenticación (PR #68), la pantalla de auditoría (PR #69), las consultas de los reportes (PR #70), su pantalla (PR #71), la exportación a CSV y XLSX (PR #72), los respaldos (PR #73), la restauración con el estado del sistema (PR #74), la retención (PR #75), los tickets «sin actividad reciente» (PR #76) y el cierre (PR #77).

`v0.9.0` se construyó en 8 entregas y una mejora fuera del plan (PR #78 a #86): la revisión previa (PR #78), los tokens (PR #79), el color de los estados (PR #80), la barra lateral (PR #81), la accesibilidad (PR #82), el responsive y los estados vacíos (PR #83), el rediseño con los archivos y las sugerencias, que absorbió las pestañas de la antigua entrega 7 (PR #84), los modales (PR #85) y el cierre (PR #86).

## Identidad visual (integrada en `main`)

La rama `feature/branding-login` (Pull Request #3) ya fue fusionada en `main`. Incorporó:

- isotipo y logotipo oficial;
- variantes principal e inversa;
- branding específico de Login;
- favicon SVG;
- favicon ICO;
- favicon PNG 32 × 32;
- `apple-touch-icon`;
- iconos de aplicación de 192 × 192 y 512 × 512;
- icono `maskable` de 512 × 512;
- integración global de favicons en los templates actuales;
- imagen `workdesk-social-preview.png`;
- actualización de README;
- actualización de `docs/11_diseno_de_pantallas.md`.

## Historial de versiones

Cada versión se construyó en entregas pequeñas, con su rama, sus tests y su Pull Request. El relato completo de cada una (decisiones, errores hallados, qué cubre cada prueba y cuántos tests había) está en [`docs/14_historial_de_implementacion.md`](docs/14_historial_de_implementacion.md); lo que cada fase planificó y entregó, en `docs/12_roadmap.md`.

| Versión | Qué añadió | Entregas | Pull Requests | Tests al cerrar |
| --- | --- | --- | --- | --- |
| `v0.1.0` | Fundación técnica: Flask, PostgreSQL, autenticación, sesiones, CSRF y logging | — | — | 20 |
| `v0.2.0` | Usuarios, autenticación completa y RBAC, auditoría, «Mi cuenta» y `seed-demo` | 5 | #4 a #13 | 385 |
| `v0.3.0` | Núcleo de tickets: catálogos, creación, listado, detalle y edición | 7 | #14 a #20 | 967 |
| `v0.4.0` | Asignación, colaboración y ciclo de vida: grupos, comentarios, adjuntos, resolución, relaciones y bloqueo de edición | 12 | #23 a #35 | 2201 |
| `v0.5.0` | SLA en tiempo laboral, calendario administrable, notificaciones internas y planificador | 9 | #36 a #45 | 3965 |
| `v0.6.0` | Dashboards por rol, carga de trabajo del equipo y reasignación masiva | 10 | #46 a #55 | 4175 |
| `v0.7.0` | Configuración administrable, base de conocimiento, avisos configurables y advertencia de duplicados | 10 | #56 a #65 | 4681 |
| `v0.8.0` | Reportes con exportación, auditoría consultable con el registro de accesos, respaldos y restauración, retención y una conexión con la base sin esperas indefinidas | 12 | #66 a #77 | 5188 |
| `v0.9.0` | Calidad visual: tokens y tema oscuro preparado, un tono por estado, contraste AA y teclado, responsive, rediseño con pestañas, archivos con vista previa y sugerencias de la base de conocimiento, y confirmaciones en un modal | 8 (+1) | #78 a #86 | 5447 |

Decisiones de las fases que siguen vigentes (cada una con su detalle en las secciones de este archivo):

- **Quién ve qué se decide en la consulta**, nunca en la plantilla, y cada condición SQL tiene su política Python equivalente con un test que comprueba que coinciden.
- **Una acción, una pantalla** (sin modales, y funcionan sin JavaScript): 404 si no se ve el ticket y 403 si se ve y no se puede actuar.
- **`change_state` es el único camino que escribe el estado** y los datos de resolución y cierre: «cerrado ⇒ fecha y motivo» no puede romperse.
- **Lo aditivo no sube la versión del ticket** (comentarios, notas, adjuntos, relaciones y solicitantes); la barrera final de concurrencia es `tickets.version`.
- **El SLA es solo del personal** (RN-169) y **un cambio de prioridad nunca reinicia el reloj ni borra un incumplimiento** (RN-88).
- **Un único motor de tiempo laboral** (`worktime.py`) y **un único lugar que decide el calendario vigente** (`resolve_work_calendar`).
- **Siempre se bloquea el ticket primero** (cambios de estado, planificador, reasignación): evita bloqueos mutuos.
- **Ninguna espera con la base es indefinida** (`database.py`): cada consulta, espera de bloqueo y transacción inactiva tiene un tiempo máximo, y una base saturada o caída responde 503 «inténtalo en unos segundos», nunca una página colgada.
- **Los plazos, límites e interruptores se leen con `value_of`** (`configuration.py`): la variable de entorno es solo el valor inicial y el Administrador lo cambia desde la web. Un test impide leerlos directamente de `app.config`.
- **Nada de lo que llega del navegador llega crudo a una consulta** (`query_params.py`, `cleaning.py`, `security/request_checks.py`): un número que no cabe es un 404 o se ignora, y una petición con el carácter nulo se rechaza.
- **Sin JavaScript ni estilos en línea:** cada script es un módulo y la política de contenido no admite `'unsafe-inline'`.

## Revisión de lo construido (entrega 1 de `v0.6.0`)

Primera entrega de la fase: revisar todo lo hecho hasta `v0.5.0` antes de construir encima. Se midió antes de cambiar y se actuó donde la medida lo justificaba. **Sin migraciones y sin cambios de comportamiento** salvo los dos que se indican (cabeceras y forma de los errores JSON). El mapa de rutas (88 líneas) es idéntico antes y después.

- **El seed de tickets pasó a un paquete** (`seeds/demo_tickets/`: `common`, `validation`, `catalogs`, `dates` y `loader`; la API pública no cambió: `seed_demo_tickets`, `validate_demo_tickets`, `DemoTicketsError`). Las seis únicas funciones de todo `src` por encima de complejidad 12 vivían ahí (`_refresh` 52, `_check_adjustment` 29, `_write_new_dates` 24, `_apply_adjustment` 19, `_check_state_steps` 17 y `validate_demo_tickets` 13) y se descompusieron en piezas con nombre. La carga y el refresco de fechas comparten ahora la misma idea (cada fila «sigue» al evento del historial que la originó) en lugar de dos cadenas de condiciones. Los 259 tests del área del seed pasaron sin tocarlos, incluidos los que comprueban que refrescar equivale a cargar de nuevo.
- **`tickets/queries.py`** recoge desde `tickets/service.py` la visibilidad (`visible_tickets_condition`), las condiciones del listado (`listing_conditions`, antes privada), `list_tickets`, `count_tickets_by_tab` y `TicketFilters`. `service.py` queda con la creación, el historial y los ayudantes (de 670 a 402 líneas). Es la pieza que reutilizarán los dashboards, la carga de trabajo y la reasignación.
- **Una forma de error JSON** (`responses.py`) y **cabeceras de seguridad en todas las respuestas** (`security/headers.py`): ver "Respuestas JSON y cabeceras de seguridad". Dos aserciones que fijaban la forma antigua del error (`test_session_limits.py` y `test_ticket_edit_lock.py`) se actualizaron a propósito.
- **`ruff.toml`** conserva las reglas por defecto y añade un límite de complejidad (12, 12 ramas y 50 sentencias) para `src/workdesk`: hoy no hay ninguna función por encima. Se comprobó que el guardián salta con una función de prueba de complejidad 15.
- **Tests:** `test_seed_demo_tickets.py` (3417 líneas) se partió por tema en seis módulos (`data`, `load`, `dates`, `steps`, `people` y `lifecycle`) con sus ayudantes en `tests/seed_helpers.py`; las copias idénticas de `login`, `text`, `audit_entries` y `_run_in_threads` pasaron a `tests/ticket_helpers.py`; `test_pages_smoke` cubre ahora también las pantallas de categorías, prioridades, ubicaciones y motivos de espera y el detalle de cada grupo, usuario y política de SLA, con su presupuesto de consultas; y `test_security_headers.py` (9 tests) vigila las cabeceras y la forma de los errores JSON.
- **Pequeños arreglos** que señaló la auditoría con reglas de Ruff adicionales: cuatro comprensiones innecesarias, un `return` implícito al final de `add_business_seconds` (ahora falla con un mensaje si algún día se llegara a él) y el bloque duplicado de `/health`.
- **Medido y dejado como está:** 3975 tests en 4 min 51 s con `-n 6` (3965 en 4 min 53 s antes). Los más largos son de infraestructura (las dos pruebas de migraciones, 34 s y 23 s, y las 1064 pantallas de acción, 26 s) y 27 de los 40 más lentos son del seed, porque cada uno ejecuta la carga real (de 4 a 14 s): es el coste de probar la carga y no de un fixture mal montado, y solo seis tests la ejecutan dos veces. Los 800 tests del umbral de SLA ya eran unitarios (sin base de datos). Los fixtures con el mismo nombre no eran copias: `login` tiene cuatro variantes distintas, así que solo se consolidó lo idéntico (comparado por AST).

## Cierre de `v0.6.0`

La entrega 10 revisó toda la fase antes de darla por terminada. Se midió primero y se actuó donde la medida o la comprobación de los requisitos lo justificaba. **Sin migraciones.**

- **Dos huecos que la matriz de trazabilidad destapó** (RF-036, RF-094 y RF-095 contra lo construido): la carga de trabajo calculaba los tickets *resueltos* de cada técnico pero no los mostraba (ahora es una columna con enlace), el dashboard del Técnico no mostraba sus tickets *en progreso* ni *en espera* (ahora «Mi trabajo» los trae, con los vencidos y próximos a vencer), y el dashboard del Supervisor no tenía los *tickets por prioridad* (ahora hay un bloque con enlace a cada listado). Los tres cumplen la regla de la fase: la cifra es el total de su listado.
- **Un error real en la reasignación masiva:** un usuario que dejó de ser Técnico (cambio de rol) conserva sus tickets, aparecía en la pantalla de origen y el servicio lo rechazaba con «el técnico de origen no existe». RN-104 y RN-137 piden que su trabajo pueda redistribuirse: el origen ahora es cualquier usuario que aún tenga tickets asignados (hay un test).
- **Escala (RNF-001):** con unos 20 000 tickets y 66 000 eventos (copiando los de demostración en una base de pruebas), el dashboard del personal tarda unos 350 ms, la carga de trabajo 260 ms, la pantalla de reasignación 270 a 360 ms, el listado entre 35 y 190 ms según el filtro y el dashboard del Solicitante 45 ms, todo bajo los 2 segundos de RNF-001 y con un número de consultas que no crece con los datos. El resumen de la carga de trabajo se calculaba con un recorrido completo del SLA que repetía el de los grupos: ahora se obtiene sumando las filas de los grupos y la pantalla pasó de 610 a 260 ms (un campo calculado y nunca mostrado, `unassigned_at_risk`, se eliminó y los contadores de técnicos con carga alta pasaron a verse).
- **Reasignar 500 tickets de una vez** (el máximo que muestra la pantalla) tarda unos 3,2 s y 16 consultas por ticket: es una operación rara y por ticket a propósito (savepoint, bloqueo, historial y avisos), así que se deja como está.
- **Pequeñas limpiezas:** el servicio de reasignación usa las funciones `add_assignment` y `close_assignment` de la asignación (antes privadas), la validación de la petición salió de `reassign_tickets` y las condiciones de fecha del listado salieron de `listing_conditions`; ninguna de las dos pasa ya de la complejidad 10 (el límite del proyecto es 12).
- **Interacciones comprobadas:** las pantallas nuevas son `no-store` (hay tests), ninguna pasa por la campana ni por la renovación de la sesión, un Solicitante recibe 403 en `/workload` y en `/reassign` también en los POST, y la reasignación bloquea primero el ticket y en orden de id (un test con dos hilos en órdenes contrarios falla si se quita ese orden).

Lo que `v0.6.0` deja pendiente, con su destino, está en `docs/12_roadmap.md` (fase 6, «Cierre de la fase»).

## Revisión previa a `v0.7.0` (entrega 1 de `v0.7.0`)

Primera entrega de la fase: auditar lo construido antes de construir encima. Se midió y se leyó el código de las fases anteriores buscando lo que se hubiera arrastrado; se corrigió lo que la medición o la lectura justificaba. **Sin migraciones.** Cambian dos comportamientos del login y la validación de la configuración (ver abajo); todo lo demás es interno.

- **El login ya no delata qué usuarios existen por el tiempo de respuesta.** Un usuario inexistente, inactivo o bloqueado recibía el error sin calcular ningún hash, y uno que existe con la contraseña equivocada pagaba Argon2id (decenas de milisegundos): el mensaje era idéntico pero el tiempo no. Ahora esos tres caminos gastan una verificación de relleno (`security/passwords.py`, `spend_verification_time`, con un hash válido calculado una sola vez). Un test comprueba la causa y no el cronómetro, que sería frágil.
- **El inicio de sesión vacía la sesión anterior** (`session.clear()` antes de `login_user`): lo que hubiera en la cookie antes de autenticarse ya no sobrevive. El reloj de la sesión se escribe después, así que los límites de sesión siguen funcionando.
- **Una consulta menos en cada pantalla.** Medido: una pantalla completa costaba tres consultas antes de hacer su trabajo (usuario, **rol** y contador de la campana) porque `User.rol` se cargaba aparte, de forma perezosa. `load_user` trae ahora el usuario con su rol en una sola consulta (`joinedload`, solo ahí y no en el modelo: un `joinedload` global habría cambiado las consultas que bloquean filas de usuarios, como la comprobación del último Administrador). Una pantalla mínima cuesta 2 consultas y la consulta de la campana, que cada pestaña repite cada 30 segundos, también 2. `tests/test_request_cost.py` fija las cifras exactas y es el contador con el que se medirá el coste de leer la configuración desde la base de datos.
- **Una sola definición de cada parámetro numérico** (`src/workdesk/settings.py`). Antes, el nombre, el valor por defecto y el rango de cada parámetro estaban repartidos entre `config.py` y seis funciones de validación de `create_app`. Ahora cada uno es un `IntSetting` (variable de entorno, clave futura de la tabla `configuracion`, valor por defecto y rango), `Config` los lee de ahí y `validate_settings` los valida **todos a la vez** (antes se paraba en el primer error). Los 14 parámetros y sus claves están en `docs/09` (sección 26.1), con una prueba que exige que cada clave figure allí. Cambio de comportamiento: ahora también se rechazan valores sin sentido de `LOGIN_MAX_FAILED_ATTEMPTS` y `LOGIN_LOCK_MINUTES` (menores que 1), que antes pasaban sin validar, y una variable de entorno que no es un número dice cuál es en lugar de fallar con un `ValueError` al importar.
- **El planificador limpia los restos de subidas cortadas.** Si el proceso moría a mitad de una subida, su archivo temporal quedaba en `uploads/_tmp` para siempre. Cada pasada borra los de más de una hora (`tickets/storage.py`, `remove_stale_temp_files`); un fallo del disco se registra y no detiene las demás tareas.
- **Documentación desfasada:** los textos que decían «76 tickets de demostración» (son 108) y los nombres de las claves de configuración de `docs/09` (`reapertura.periodo_horas` y `cierre.validacion_horas` no coincidían con el código, que usa días y horas corridas).
- **Medido y dejado como está:** las 53 claves foráneas sin índice son casi todas columnas «quién lo hizo» sobre `usuarios`, que nunca se borra, e indexarlas solo encarecería las escrituras. La única que se consulta es `historial_ticket.actor_usuario_id` («resueltos por mí» del Técnico): con 250 000 eventos en una tabla temporal tarda 12 ms con el índice de fecha que ya existe y 1,3 ms con uno por actor, así que no se justifica pagar ese índice en cada escritura del historial. Ninguna función supera la complejidad 12 y no hay código muerto ni `TODO`, por lo que no se modularizó nada por tamaño. Los seis `except Exception` limpian y vuelven a lanzar la excepción o la registran.
- **Tests:** 59 nuevos (4175 → 4234): `test_login_hardening` (6), `test_request_cost` (9), `test_settings` (40) y cuatro del barrido de temporales en `test_scheduler`. Cada guardián se probó con mutaciones (quitar la verificación de relleno en cada camino, el `session.clear()`, el `joinedload`, un parámetro del registro, la comprobación del latido y el barrido): las ocho hacen fallar al menos un test.

## Configuración administrable (entrega 2 de `v0.7.0`)

La tabla `configuracion` (docs/09, 26.1) y el servicio que lee y cambia los 14 parámetros numéricos de `settings.py`. **Incluye una migración** (`create_configuration_table`). Las pantallas llegaron en la entrega 3.

- **Qué valor rige.** Una fila de `configuracion` es un valor elegido por el Administrador y **sin fila rige el valor inicial** (la variable de entorno o el valor por defecto de `settings.py`, que se llena en `app.config` al iniciar). Así la aplicación arranca sin cargar nada, no hay que ejecutar ningún seed y «volver al valor inicial» es borrar la fila. No hay campo `activo` (docs/09): lo vigente es el valor actual y el historial está en la auditoría. Las definiciones (claves, rangos y valores por defecto) siguen en `settings.py`: una fila con una clave que el código no conoce se ignora, y un valor guardado que ya no es válido (alguien tocó la tabla a mano) se descarta con un aviso en el log, para que un dato corrupto no tumbe cada pantalla.
- **Lectura** (`src/workdesk/configuration.py`, `value_of(settings.X)`). La primera lectura de una petición trae toda la tabla en **una consulta** y la guarda en `g`; las demás no cuestan nada. **No hay caché entre peticiones**, a propósito: el planificador es otro proceso y una caché dentro del servidor web no vería un cambio del Administrador (ni al revés). El planificador descarta lo leído al empezar cada pasada. Un test (`test_no_module_reads_a_setting_from_app_config_directly`) impide que algún módulo vuelva a leer estos parámetros de `app.config`: así un valor guardado nunca se ignora en un rincón.
- **Cambios** (`save_setting`, `reset_setting`; sin commit). Exigen ser Administrador (`can_manage_settings`, `PermissionError`), validan con las mismas reglas que al iniciar (`settings_problems`, también la que relaciona el latido con la duración del bloqueo de edición, calculada con los valores **vigentes** y no con los iniciales), auditan (`CONFIGURACION_MODIFICADA` y `CONFIGURACION_RESTABLECIDA`; la clave va en `detalle` y los valores bajo `valor`, porque la auditoría rechaza claves como `password`) y no hacen nada, ni auditan, si el valor ya era el vigente. Restablecer también se valida: volver la duración a su valor inicial puede dejar el latido por encima. **Se serializan con un bloqueo consultivo de PostgreSQL** (`pg_advisory_xact_lock`): dos Administradores que cambian a la vez la duración y el latido podrían, cada uno por su lado, dejar una combinación inválida que ninguna validación vería por separado (hay un test con dos hilos). El mismo valor nuevo desde dos sitios a la vez deja una fila y una auditoría.
- **El tope de subida sigue a la configuración.** Flask fija `MAX_CONTENT_LENGTH` al iniciar, así que bajar el tamaño máximo de un archivo no habría surtido efecto sobre el cuerpo de la petición (de 10 MB a 2 MB seguían entrando cuerpos de 51 MB). Un `before_request` registrado **antes de la protección CSRF** (que lee el formulario y con él todo el cuerpo) pone a las peticiones `multipart` el tope del valor vigente (`upload_request_limit`). Una petición normal conserva el tope general y no consulta nada. Esto obligó a cambiar un test que fijaba el tope con `MAX_CONTENT_LENGTH`: ahora lo fija con `UPLOAD_MAX_BYTES`, que es de donde sale.
- **Coste medido.** Cada petición autenticada comprueba los límites de sesión, así que lee la tabla: **tres consultas** por pantalla mínima (usuario con su rol, configuración y contador de la campana; eran dos) y tres en la consulta de la campana (`test_request_cost`). Es una consulta sobre una tabla de unas pocas filas.
- **Interacción hallada al integrar:** `security/authorization.py` no depende de los modelos y ahora necesita leer la configuración, y `settings.py` importaba `security` para los límites de la contraseña: un ciclo de importación. Se resolvió dejando esos dos límites (8 y 128) definidos en `settings.py`, que no depende de nada, y reexportados por `security.password_policy`.
- **Tests:** 54 nuevos (4234 → 4288), la mayoría de `tests/test_configuration.py`.

## Pantallas de configuración e interruptores (entrega 3 de `v0.7.0`)

El Administrador cambia desde la web los parámetros de la entrega 2 y apaga o enciende el SLA y el cierre automático. **Sin migraciones.**

- **Cinco pantallas** en `/admin/settings/<grupo>`, enlazadas desde el hub: *Seguridad y sesión* (intentos fallidos, bloqueo, longitud mínima de contraseña, inactividad y duración de la sesión), *Cierre y reapertura* (activación y plazo del cierre automático, plazo de reapertura), *Archivos* (tamaño en KB y cantidad por ticket; los tipos permitidos se muestran y no se pueden cambiar), *Comentarios y edición* (ventana de edición y bloqueo) y *Carga y planificador*. Los textos viven en `admin/settings_screens.py` (solo presentación) y las reglas en `configuration.py`.
- **Una pantalla guarda todos sus campos a la vez** (`save_settings`): se validan juntos, así que la duración y el latido del bloqueo se pueden cambiar en cualquier combinación válida, y solo se escribe y audita lo que cambió. Cada valor propio se marca «Valor propio», muestra el inicial y tiene «Restablecer».
- **Conflicto.** La pantalla envía la huella de lo que vio (`state_token`); si otra persona cambió alguno de sus valores, no se guarda nada y se avisa.
- **Errores junto al campo**, con el rango en las unidades de la pantalla; los mensajes que relacionan dos parámetros usan sus nombres visibles. Un tope de bytes que no es múltiplo de 1 KB (definido por entorno) se muestra redondeado y **no se reescribe** si no se toca.
- **Máximos para todos los números** (`settings.py`): con valores editables, un plazo desmesurado (10^15 días) habría hecho fallar el cálculo de fechas de cada pantalla. Cambio de comportamiento: una variable de entorno por encima del máximo ahora impide arrancar.
- **Interruptor del SLA** (`SLA_ENABLED`, `/admin/sla/activate` y `/deactivate`, con confirmación y motivo). Apagado **no muestra ni avisa nada**: insignias, columna y filtro del listado, orden «SLA más urgente», tarjeta del detalle, advertencia al bajar la prioridad, tarjetas y columnas de los dashboards y de la carga de trabajo, y avisos y registro de incumplimiento del planificador. **Sigue calculando** los períodos, así que al encenderlo no hay nada que reconstruir; lo que siga pendiente (también lo vencido mientras tanto) se avisa en la pasada siguiente.
- **Cierre automático** (`AUTO_CLOSE_ENABLED`, RF-053): apagado, el planificador no cierra nada.
- **El planificador en marcha toma la frecuencia nueva sin reiniciarse** (se lee antes de cada espera; si la base no responde usa la inicial). `--interval` sigue mandando.
- **Fallo hallado y corregido antes de cerrar:** al pulsar Enter en un campo, el navegador usaba el primer botón de envío, que era un «Restablecer». Hay un botón «Guardar» oculto en primer lugar y un test.
- **Tests:** 94 nuevos o ampliados (4288 → 4382): `test_settings_screens`, `test_sla_switch` y ampliaciones de `test_configuration` y `test_settings`; las pantallas nuevas entraron en `test_pages_smoke`.

## Configuración de notificaciones (entrega 4 de `v0.7.0`)

El Administrador elige qué avisos internos se envían y a quién (RF-087, RF-121, RN-97 y RN-172; UI-024). **Sin migraciones.**

- **Un catálogo, no un motor de reglas** (`notifications/preferences.py`, `RULES`). Cada aviso que WorkDesk sabe enviar es una pareja *evento → destinatarios* (solicitantes, técnicos asignados o supervisores): 21 parejas. El Administrador **solo puede apagarlas o volver a encenderlas**: no puede crear ninguna, así que nunca puede hacer llegar algo interno a un Solicitante (un test comprueba que ninguna pareja de un Solicitante corresponde a una nota interna, una reasignación o el SLA).
- **Dos son obligatorias y no se apagan:** la revisión de una solución resuelta para los solicitantes (RN-95) y la reapertura para los técnicos (RN-96). Se ignoran aunque alguien las escriba a mano en la tabla.
- **Un único camino de envío.** `notifications/events.py` envía todo con `_send(audiencia, evento, ...)`, que consulta el catálogo; pedir una pareja no declarada es un error de programación (`ValueError`). Un test impide llamar a `notify_many` fuera de ahí, y otro que un cambio de estado avise algo que no esté en el catálogo.
- **Se guarda solo lo apagado**, como una lista JSON en `configuracion` (`notificaciones.desactivadas`), con la nueva `save_document` (los mismos permisos, bloqueo, auditoría y conflictos que los parámetros). Con todo encendido no hay fila; un valor corrupto se descarta con un aviso y se envía todo.
- **Aviso de SLA próximo a vencer:** los Supervisores lo reciben solo de un ticket sin técnico; apagar el de los técnicos no lo desvía a ellos. Apagar un aviso de SLA no cambia lo que el planificador registra: el incumplimiento queda en el historial, y el aviso no se reenvía si se vuelve a encender.
- **Pantalla** `/admin/notifications` (tarjeta *Notificaciones* del hub): una tabla evento × destinatario con la explicación de cada casilla, las obligatorias marcadas y deshabilitadas, motivo opcional y aviso de conflicto.
- **Tests:** 34 nuevos (4382 → 4416), en `tests/test_notification_settings.py`; la pantalla entró en `test_pages_smoke`.

## Base de conocimiento: modelo y búsqueda (entrega 5 de `v0.7.0`)

Reglas completas en `docs/06` (RN-173) y `docs/09` (23). **Incluye una migración** (`create_knowledge_base_tables`). Las pantallas son de la entrega 6.

- **Modelo** (`models/article.py`): `Article` (`articulos_conocimiento`) y `TicketArticle` (`tickets_articulos_conocimiento`, un mismo par ticket-artículo una sola vez; las pantallas del vínculo son de la entrega 7). Respecto de docs/09 se añaden `categoria_id` (se **reutiliza el catálogo de categorías de los tickets**, no hay un catálogo aparte), `destacado`, `version` y la columna generada `vector_busqueda`. La base de datos impide un publicado sin fecha, un destacado sin publicar o inactivo, una desactivación incoherente y textos vacíos.
- **Quién ve qué** (`security/authorization.py` y `knowledge/queries.py`): el Solicitante, los publicados y públicos; el Técnico, los publicados y sus propios borradores; el Supervisor, todos los activos; el Administrador, todos. `visible_articles_condition` es el equivalente SQL de `can_view_article` y un test comprueba que coinciden para los cuatro roles, el autor ajeno, el usuario inactivo y el anónimo con 16 tipos de artículo. La búsqueda y los listados de lectura ofrecen solo lo publicado y activo.
- **Quién escribe** (`knowledge/service.py`, sin commit, y cada operación comprueba el permiso): el personal crea borradores; el Técnico edita solo los suyos mientras sean borradores; el Supervisor y el Administrador editan cualquiera, publican, retiran de publicación y destacan; solo el Administrador desactiva y reactiva (no hay borrado). Todo cambio es un `UPDATE` condicionado a la versión: si otra persona lo cambió, `ArticleConflictError` y nada se pisa (hay un test con dos hilos). Cada operación se audita (siete acciones `ARTICULO_*`); **el contenido no se copia en la auditoría**, solo que cambió.
- **Búsqueda en español** (`search.py`, compartida con la futura advertencia de tickets parecidos). PostgreSQL entiende el español («impresoras» encuentra «impresora») pero no perdona las tildes: «configuración» se indexa como `configur` y quien escribe «configuracion» no la encontraría. Por eso se indexa y se consulta con el diccionario español y además con las palabras sin tildes (`translate`), sin instalar ninguna extensión (`unaccent` habría exigido permisos y no sirve en una columna generada). El título pesa más que el contenido, `websearch_to_tsquery` admite cualquier texto y todas las palabras deben aparecer.
- **Medido** con 20 000 artículos en una tabla temporal: una palabra poco frecuente usa el índice GIN y tarda 0,1 ms; dos palabras presentes en casi todos recorren la tabla (la decisión correcta del planificador) y tardan 33 ms.
- **El contenido es texto plano** (los saltos de línea se conservan y el HTML se escapa al mostrarlo): sin Markdown ni dependencias nuevas.
- **Tests:** 68 nuevos (4416 → 4484), en `tests/test_knowledge_model.py` (área `knowledge`).

## Base de conocimiento: pantallas (entrega 6 de `v0.7.0`)

Blueprint `knowledge` (`/knowledge`): `knowledge/routes.py` (lectura) y `editor_routes.py` (gestión). Diseño en `docs/11` (UI-009 a UI-011). **Sin migraciones.**

- **Portada** (`GET /knowledge`, los cuatro roles, entrada «Base de conocimiento» del menú): búsqueda, categorías con artículos y su número, destacados y recientes, y un acceso a «Crear ticket». Con búsqueda o categoría muestra los resultados paginados (20); una categoría sin artículos legibles se ignora.
- **Detalle** (`/knowledge/<id>`): columna de lectura de ancho controlado, el texto escapado que conserva los saltos de línea, artículos relacionados de la misma categoría y los botones que la persona puede usar. **El Solicitante no ve nada editorial** (autor, estado, destacado ni botones). Un artículo que no se puede leer responde 404 como uno inexistente.
- **Gestión** (`/knowledge/manage`, personal): los artículos que cada quien puede ver, por estado (Todos, Borradores, Publicados y, para el Administrador, Desactivados), con acceso a editar.
- **Editor** (`/knowledge/new` y `/<id>/edit`): título, categoría, visibilidad y contenido con contador. Quien puede publicar tiene además «Publicar» / «Guardar y publicar»; añadir ese botón a mano sin permiso responde 403. Los errores salen junto a cada campo y no se pierde lo escrito; una categoría desactivada sigue elegible en el artículo que la tiene.
- **Conflicto sin perder trabajo:** si otra persona cambió el artículo, no se guarda nada, **el texto escrito se conserva** (puede ser largo) con la versión antigua, así que reenviar tampoco pisa el cambio, y se ofrece abrir la versión actual.
- **Acciones editoriales** (`/knowledge/<id>/actions/<accion>`: publicar, retirar de publicación, destacar, quitar destacado, desactivar y reactivar): cada una con su confirmación y motivo opcional (destacar no lo pide), la versión en el formulario y un aviso si ya no corresponde al estado. Solo el POST cambia algo.
- **Número fijo de consultas** en la portada, la búsqueda y la gestión, con 1 o 14 artículos (hay un test).
- **Tests:** 59 nuevos (4484 → 4543), la mayoría de `tests/test_knowledge_screens.py`; las pantallas entraron en `test_pages_smoke` y en el menú de `test_layout`.

## Conocimiento en los tickets y posibles duplicados (entrega 7 de `v0.7.0`)

RF-104, RF-105 y RF-061. Reglas completas en `docs/06` (RN-174 y RN-175). **Sin migraciones.**

- **Vínculos** (`tickets/knowledge_links.py`, sin commit). El personal vincula a un ticket cualquier artículo **activo que pueda leer**, una sola vez (índice único con savepoint), y lo desvincula con confirmación. **También en un ticket cerrado**: no cambia el ticket (ni versión ni «Actualizado») y es cuando una resolución suele convertirse en conocimiento. Cada cambio deja un evento **interno** (`ARTICULO_VINCULADO` y `ARTICULO_DESVINCULADO`). Pantalla `/tickets/<n>/knowledge` (buscar publicados y vincular); el detalle tiene la tarjeta «Base de conocimiento».
- **Cada persona recibe solo lo que puede leer:** la lista sale de una consulta con la visibilidad de artículos, así que un Solicitante ve en su ticket los publicados y públicos y nada más (sin tarjeta si no hay ninguno).
- **Artículo desde la resolución** (`/knowledge/new?ticket=<n>`, desde la resolución del detalle o la pantalla del ticket): propone el título, la categoría y la resolución, **no la descripción** (puede tener datos personales), avisa de revisarlo y al guardar crea el borrador y lo vincula como `ORIGEN_RESOLUCION` en la misma transacción. Sin resolución escrita o sin acceso al ticket responde 404.
- **Posibles duplicados** (`tickets/similar.py`). Al enviar el formulario de creación, si hay tickets **abiertos y recientes** de la misma categoría (o sin clasificar) cuyo título comparte palabras, se muestran antes de crear, con «Crear de todos modos». **Nunca impide crear**, funciona sin JavaScript y **solo enseña tickets que la persona ya puede ver**. La confirmación vale para ese título y categoría: si cambian, se vuelve a comprobar. Configurable en «Creación de tickets» (`DUPLICATE_WINDOW_DAYS`, 30, 0 la desactiva; `DUPLICATE_MIN_WORDS`, 2).
- **Medido antes de decidir:** comparando contra 20 000 tickets abiertos recientes, calcular el vector de cada título una vez por palabra tardaba 1,3 s; calculándolo una sola vez (`MATERIALIZED`) baja a 0,5 s. Un índice no mejoró en esa prueba y habría pedido una migración, así que no se creó (con volúmenes realistas, cientos o pocos miles, son decenas de milisegundos).
- **Un ciclo de importación** entre el editor de artículos y los vínculos se resolvió importando el servicio dentro de la función que lo usa.
- **Tests:** 61 nuevos (4543 → 4604): `test_ticket_knowledge` y `test_duplicate_warning`, entre otros.

## Adjuntos al crear y liberación de bloqueos (entrega 8 de `v0.7.0`)

Los dos pendientes que arrastraba la planificación. **Con una migración** (`add_lock_revoker_to_ticket_edit_locks`). Reglas en `docs/06` (RN-160 y RN-176).

- **Adjuntos en «Crear ticket»** (`tickets/routes/creation.py`): el formulario es `multipart` y admite hasta 5 archivos con los mismos tipos, tamaño y máximo por ticket de siempre (se muestran bajo el campo, con los valores vigentes). Se guardan **en la misma transacción que el ticket**: si un archivo no es válido o algo falla al confirmar, no se crea nada ni queda ningún archivo en disco. Un navegador no conserva los archivos al volver a mostrar la página (error o advertencia de duplicados): se avisa que hay que elegirlos otra vez.
- **Liberar un bloqueo de edición** (`GET, POST /tickets/<n>/lock/revoke`, solo Supervisor y Administrador, `can_revoke_edit_lock`): enlace «Liberar bloqueo» en el aviso del detalle y en la pantalla de «otra persona está editando», con confirmación, motivo opcional y auditoría (`BLOQUEO_EDICION_LIBERADO`).
- **Por qué hizo falta una migración:** el latido de la pantalla de edición *adquiría* el bloqueo (renovar y adquirir eran la misma operación), así que la persona desalojada lo habría recuperado a los 45 segundos. La columna `liberado_por_usuario_id` (con un `CHECK` de que solo un bloqueo liberado la tiene) permite que el latido responda `409 lock_revoked` y la pantalla avise y desactive el guardado. Volver a abrir la pantalla adquiere uno nuevo, y una liberación normal (salir y volver) sigue renovando.
- **No destruye trabajo:** si la persona desalojada envía su formulario sin JavaScript y nadie cambió el ticket, se guarda; la barrera de integridad sigue siendo la versión.
- **Tests:** 38 nuevos (4604 → 4642): `test_ticket_create_uploads` y `test_ticket_lock_revoke`.

## Cierre de `v0.7.0`

La entrega 10 revisó toda la fase. La 9 ya había ordenado el código sin cambiar el comportamiento (parciales del detalle y del listado, `sla/` partido en escritura, lectura y reconstrucción, el historial de los cambios de estado en `lifecycle_history.py`, lo copiado reunido en `cleaning.py`, `query_params.py` y `status_filter.py`, y cuatro protecciones nuevas). **Sin migraciones.**

- **Ubicación obligatoria (RF-019, RN-177),** el único requisito de la fase que la matriz encontró sin hacer. `LOCATION_REQUIRED` (falso por defecto) es un interruptor de la pantalla **Creación de tickets** (`/admin/settings/creacion`, que reúne también los posibles duplicados). Solo rige mientras haya alguna ubicación activa (`tickets/service.py`, `location_required`) y no es retroactiva: un ticket sin ubicación se sigue editando sin ella, pero a uno que la tiene no se le puede quitar. Lo comprueban el servicio de creación, el de edición y el formulario. `seed-demo-tickets` se detiene antes de cargar nada si está activa, porque la demostración tiene tickets sin ubicación.
- **Tamaño de los archivos:** había tres formas de escribirlo y una mostraba «0 MB» por debajo de 1 MB. Ahora es una sola, `format_size` (`formatting.py`, filtro `filesize`): megabytes con un decimal hacia abajo y kilobytes hacia arriba.
- **`sla-status`** dice «SLA: apagado» con el interruptor apagado (antes, «sin política»).
- **Salida de los comandos en Windows:** `sla-status` y el aviso de transiciones de `seed-demo-tickets` fallaban al redirigir su salida, por un `→` que la consola de Windows no sabe escribir. Un test exige que todo texto de `cli/`, `seeds/` y `scheduler.py` se pueda escribir en cp1252.
- **El editor de artículos muestra el estado editorial** (UI-011) y **los dos selectores del detalle de un grupo tienen su propio `id`** (la etiqueta del segundo nombraba al primero).
- **Escala:** con unos 20 000 tickets, 5000 artículos y 24 000 avisos, todas las pantallas responden en menos de medio segundo (la más lenta, el aviso de duplicados del personal, unos 410 ms) y con un número de consultas que no crece con los datos. Se recorrieron 162 pantallas con los cuatro roles sin un solo error del servidor.
- **Tests:** 24 nuevos (4657 → 4681), con sus mutaciones. Se escribieron en un módulo del cierre que la entrega 1 de `v0.8.0` repartió por tema (`test_ticket_location_required` y los módulos de formato, adjuntos, SLA, conocimiento, grupos y comandos).

Lo que la fase deja pendiente, con su destino, está en `docs/12_roadmap.md` (fase 7, «Cierre de la fase»).

## Revisión previa a `v0.8.0` (entrega 1 de `v0.8.0`)

Primera entrega de la fase: auditar lo construido, midiendo antes de cambiar, y reforzar la seguridad. **Sin migraciones.** Cambian el bloqueo por intentos fallidos, `create-admin`, el logout, las páginas de error, las cabeceras, el nombre de la cookie de sesión, el arranque en producción y el archivo de log del planificador; todo lo demás es interno.

- **El bloqueo por intentos fallidos se podía saltar.** El contador se leía, se comparaba y se escribía sin bloquear la fila: medido, 20 intentos simultáneos con la contraseña equivocada lo dejaban en 2 y la cuenta sin bloquear (el límite es 5), así que con ráfagas en paralelo se probaban muchas más contraseñas de las permitidas. Ahora el login y el cambio de contraseña leen al usuario con `SELECT ... FOR UPDATE` (`auth/security.py`: `find_user_for_login` y `lock_user_row`, con `populate_existing`). Los intentos sobre una cuenta se atienden de uno en uno y, alcanzado el límite, los demás encuentran la cuenta bloqueada sin llegar a verificar la contraseña. Solo esperan entre sí los intentos sobre la misma cuenta.
- **Una sola definición de la identidad** (`users/rules.py`: forma del username y del correo y largo de los nombres, RN-148). Antes vivía solo en el formulario y `create-admin` aceptaba, por ejemplo, un username con espacios. Ahora la aplican el formulario, el servicio (`InvalidUserDataError`, también ante un envío fabricado a mano) y `create-admin`, que pasó a usar el servicio (`create_initial_administrator`): la misma forma, unicidad y política de contraseñas, bloqueo de las filas de Administradores para no crear dos, y **auditoría** `USUARIO_CREADO` como acción del sistema. Al editar solo se juzga lo que cambia: un dato antiguo que no cumpla la regla no impide cambiar el teléfono.
- **`sla-rebuild` deja rastro** (RN-92): `SLA_RECALCULADO` en la auditoría, como acción del sistema, solo cuando cambió algo.
- **El logout vacía la sesión entera**, como ya hacía el login (`clear_session_clock` desapareció).
- **Un archivo de log por proceso** (`logging_config.py`): el servidor web escribe `workdesk.log` y `run-scheduler`, `scheduler.log`. Con los dos en el mismo archivo, en Windows la rotación fallaba (reproducido: 16 rotaciones fallidas y un archivo de la rotación perdido; RNF-036). El archivo se abre al escribir y no al arrancar (`delay=True`), para que los comandos de un momento no lo retengan.
- **Arranque seguro** (`security/startup.py`). En producción no arranca con una `SECRET_KEY` de menos de 32 caracteres ni con el modo depuración (el depurador de Werkzeug ejecuta código desde el navegador). En cualquier entorno rechaza el texto de ejemplo del README como clave. Avisa en el log de una clave corta en desarrollo y de cookies sin `Secure` en producción.
- **La cookie de sesión ya no se llama `session`**, un nombre que delata a Flask: es `workdesk_session` y, por HTTPS, `__Host-workdesk_session` (el navegador exige `Secure`, `Path=/` y ningún dominio, así que ningún subdominio puede plantarla). Al actualizar, cada persona inicia sesión una vez más.
- **Páginas de error para cualquier código** (`errors.py`, una tabla en lugar de cinco funciones): un 405, un 409 o un 503 reciben la página de WorkDesk y no la genérica de Werkzeug; se conservan `Allow` y `Retry-After`; nunca se muestra nada técnico.
- **Cuatro cabeceras más** (`security/headers.py`): `Cross-Origin-Opener-Policy`, `Cross-Origin-Resource-Policy`, `Permissions-Policy` (sin cámara, micrófono, ubicación, pagos ni USB) y `X-Permitted-Cross-Domain-Policies`.
- **Comprobado y sin cambios:** no hay redirecciones abiertas (todos los destinos salen de `url_for`), SQL construido con texto del usuario ni `|safe` en las plantillas; ninguna función supera la complejidad 12 y no hay funciones duplicadas (comparadas por estructura); las 93 claves foráneas son `RESTRICT`.
- **Guardianes nuevos:** que ninguna clave foránea borre en cascada y que toda tabla de eventos (las que tienen `fecha_hora`) rechace cambios desde el ORM, detectada sola (`test_data_integrity`); los parámetros de Argon2id de producción por encima del mínimo de OWASP (`test_passwords`); los intentos simultáneos en el login y en el cambio de contraseña (`test_login_hardening`); el log por proceso (`test_logging`); las páginas de error (`test_error_pages`); el arranque seguro y la cookie (`test_startup_safety`). Las 17 mutaciones de la entrega se detectan.
- **Tests reordenados:** el módulo del cierre de `v0.7.0` (agrupado por fecha) se repartió por tema; la ubicación obligatoria tiene el suyo (`test_ticket_location_required`).
- **Tests:** 47 nuevos (4681 → 4728). La suite completa tardaba unos 7 min 20 s con `-n 6`; la entrega 2 la acelera.

## Velocidad de la suite (entrega 2 de `v0.8.0`)

Infraestructura de los tests, **sin cambios de comportamiento** ni migraciones. Se midió con un plugin de tiempos por test y por proceso antes de cambiar nada: 4728 tests en 6 min 54 s con los 6 procesos equilibrados, y el 54,5 % del trabajo eran la preparación y la limpieza de los tests. Después: **4746 tests en 4 min 12 s (−39 %)**, con el trabajo total de 2400 s a 1433 s.

- **Conexiones reutilizadas entre tests** (`tests/database.py`, `reusable_engine_options`). Cada test sigue creando su aplicación y su motor, pero las conexiones de psycopg salen de una reserva del proceso. Abrir una costaba 54 ms (PostgreSQL en Windows crea un proceso por conexión) y se abría en miles de tests. Al cerrarse, cada conexión vuelve limpia: `ROLLBACK`, `RESET ALL` y `pg_advisory_unlock_all()`. La reserva solo acepta `workdesk_test` y se vacía al terminar la sesión.
- **Argon2id barato solo en la suite** (`tests/conftest.py`). Con los parámetros de producción, 4 hilos por verificación en 6 procesos a la vez competían por los núcleos. Para poder abaratarlo sin riesgo, la producción fija ahora sus parámetros de forma explícita (`security/passwords.py`: `TIME_COST`, `MEMORY_COST_KIB`, `PARALLELISM` y `build_password_hasher`; los mismos valores de antes, así que ningún hash cambia), y `tests/test_passwords.py` los compara con el mínimo de OWASP.
- **El seed busca sus tickets en una consulta** (`find_demo_tickets`) en vez de dos o tres por ticket, y `create_demo_ticket` devuelve el ticket creado: un refresco hace 216 consultas menos.
- **Las pruebas monolíticas, repartidas.** Las pantallas de acción se recorren con un caso por pantalla (eran 34 s en un solo test). La equivalencia SQL ↔ Python del SLA evalúa las cinco condiciones como columnas de una consulta por momento (de unos 16 s a 8 s), con la misma fuerza. Tres tests del seed que solo miran un ticket cargan solo ese ticket (`seed_helpers.demo_tickets`).
- **Medido y descartado:** compartir solo la caché de SQL compilado no mejoró nada. Una instantánea de los roles y catálogos ahorraría unos 7 s reales (30 ms frente a 8 ms en 1951 tests), pero exigiría una restauración «aditiva» que depende del orden de los fixtures. Optimizar el motor del SLA para el seed ahorraría 0,1 s por carga a cambio de tocar su pieza más delicada. El área `seeds` sigue siendo la más cara por test (cada uno carga o refresca los 108 tickets reales): es lo que prueba.
- **Guardianes nuevos:** la reserva solo abre conexiones a `workdesk_test`, y el test siguiente encuentra la conexión limpia (sin transacción, sin parámetros de sesión y sin bloqueos consultivos). Además, el hasher de la suite sigue siendo Argon2id y un hash con otros parámetros se recalcula en producción. Las 6 mutaciones de la entrega se detectan, entre ellas un borde de un segundo en la condición SQL del aviso de SLA.
- **Tests:** 18 más (4728 → 4746): 14 son la prueba de pantallas de acción, que pasa a ser un caso por pantalla.

## Eventos de autenticación (entrega 3 de `v0.8.0`)

RNF-015, RNF-022 y RN-178; modelo en `docs/09` (9.3). **Con una migración** (`create_auth_events_table`).

- **El registro** (`models/auth_event.py`, `AuthEvent`; servicio `auth/events.py`, `record_auth_event`, sin commit). Cada intento de entrar y cada salida, de solo añadir: `LOGIN_EXITOSO`, `LOGIN_FALLIDO`, `BLOQUEO_TEMPORAL`, `CIERRE_SESION`, `SESION_EXPIRADA` y `VERIFICACION_FALLIDA` (contraseña actual equivocada en «Cambiar contraseña»). Guarda la cuenta, la IP y el navegador (con `request_ip` y `request_user_agent`, ahora públicos en `audit/service.py` y compartidos con la auditoría). Un rechazo guarda su causa como código (`AuthFailure`): un dato interno que nunca se muestra. Tres `CHECK`: el resultado, un éxito con cuenta y la causa solo en los rechazos. Los accesos no se duplican en la auditoría administrativa: el cambio de contraseña sigue allí.
- **Nunca guarda contraseñas.** Lo escrito como usuario se guarda solo si el evento no está ligado a una cuenta y tiene forma de username (RN-148). Un test busca la contraseña en cada columna de cada evento.
- **El login** (`auth/routes.py`) rechaza siempre a través de `_reject_login`, que registra el evento, confirma y muestra el mensaje genérico. Ningún camino puede olvidar su evento, y la verificación de relleno (la igualdad de tiempos) se mantiene.
- **Límite por equipo (`LOGIN_MAX_FAILED_PER_IP`,** 20 por defecto, 0 lo apaga, en «Seguridad y sesión»). Con tantos fallos desde una IP dentro del tiempo de bloqueo, en cualquier cuenta, los intentos siguientes se rechazan antes de buscar la cuenta, sin tocar su contador y con un mensaje que no dice nada de ninguna cuenta. El recuento usa el índice `(ip_origen, fecha_hora)` y se serializa con `pg_advisory_xact_lock` sobre un hash de la IP. Si todas las personas usan el mismo equipo y comparten la IP, puede apagarse con 0 (`X-Forwarded-For` no se usa porque cualquiera puede inventarla).
- **«Mi cuenta» muestra la actividad reciente de la propia cuenta** (`recent_access`, los últimos diez eventos), con los fallidos marcados. Por eso el guardián del coste mínimo por petición (`test_request_cost`) se mide ahora en «Cambiar contraseña», que sigue costando tres consultas.
- **Tests:** 29 nuevos (4746 → 4775), la mayoría en `tests/test_auth_events.py`; la tabla nueva entró sola en `test_data_integrity`. Doce mutaciones, todas detectadas.

## Pantalla de auditoría (entrega 4 de `v0.8.0`)

UI-027, RF-108, RF-109 y RNF-025. **Sin migraciones:** se midió a escala y ningún filtro pidió un índice nuevo.

- **Una pantalla, tres registros** (`GET /admin/audit`, tarjeta «Auditoría» del hub, solo el Administrador): la pestaña **Administrativa** (`auditoria_administrativa`), **Accesos** (`eventos_autenticacion`) y **Tickets** (`historial_ticket` de todos los tickets, incluidos los eventos internos, marcados «Interno»). Lo más reciente primero, 50 por página, y el detalle de cada fila (valores anterior y nuevo, motivo, IP, navegador o lo que cambió en el ticket) en un `<details>` que no necesita JavaScript.
- **La autorización, dos veces:** `admin_only` en la ruta y `can_view_audit` dentro. Cada capa sola ya devuelve 403 al Supervisor, al Técnico y al Solicitante; la segunda nombra el requisito (RNF-025) y deja la regla en un solo lugar.
- **Filtros validados** (`admin/audit_routes.py`):
  - fechas como días locales completos;
  - persona (nombre, apellido, nombre completo o usuario, con los comodines escapados; en Accesos también lo escrito al intentar entrar);
  - qué pasó (del vocabulario de cada pestaña);
  - entidad y número;
  - resultado;
  - IP, validada con `ipaddress`;
  - número de ticket.

  Un valor que no corresponde se ignora, como en el resto de filtros, y nunca llega crudo a la consulta.
- **Consultas** (`audit/queries.py`): una por pestaña con sus condiciones, paginadas en PostgreSQL. Las personas y los tickets de la página se cargan en lote (`page_context`): la página cuesta lo mismo con una fila que con cincuenta, y un test lo comprueba con 60 personas distintas.
- **Nombres legibles** (`audit/labels.py`): cada una de las 39 acciones y cada tipo de entidad tiene el suyo. Dos tests lo exigen; el de las entidades saca los tipos del propio código, así que uno nuevo sin nombre hace fallar la suite. La pestaña Tickets reutiliza `describe_history_changes`, el texto del detalle del ticket, y añade el motivo, que allí solo ve el personal.
- **Todo se escapa**, también lo guardado en la auditoría (un detalle con `<script>` se muestra como texto; hay un test). La hoja `static/css/audit.css` usa solo tokens.
- **Medido a escala** (unas 250 000 filas en cada registro, en una base de pruebas): todas las combinaciones probadas responden por debajo de 220 ms. Lo más caro es contar el total para la paginación (145 ms sin filtros) y un tipo de evento poco frecuente en el historial (215 ms); un filtro por IP, entidad, día o ticket baja a menos de 10 ms. No se creó ningún índice.
- **Tests:** 32 nuevos (4775 → 4807), en `tests/test_audit_screen.py`; las tres pestañas entraron en `test_pages_smoke` y la tarjeta en `test_layout`. Diez mutaciones: nueve detectadas y una equivalente (quitar una de las dos capas de autorización; sin las dos, falla).

## Reportes: consultas (entrega 5 de `v0.8.0`)

RF-098 y UI-012; las definiciones están en `docs/06` (RN-179). **Sin migraciones.** Todavía no hay pantalla ni ruta (llegan en la entrega 6): `build_report(user, ReportFilters, now=None)` (`src/workdesk/reports/queries.py`) devuelve un `Report`.

- **Qué calcula para un período** (días locales, por defecto los últimos 30, como mucho un año; `resolve_period` corrige lo que no tiene sentido en lugar de dar un error):
  - tickets creados y resueltos, el tiempo de resolución (media y mediana) y los fuera de SLA, cada uno comparado con el período anterior de la misma duración;
  - los creados por estado, categoría y prioridad;
  - el tiempo de resolución por semana, de lunes a domingo en la hora local, con las semanas vacías incluidas;
  - una fila por técnico (gestionados, en trabajo, resueltos con su tiempo y fuera de SLA) y otra de «sin asignar».

  Se filtra por grupo, técnico, categoría y prioridad.
- **Definiciones.**
  - *Resuelto:* la fecha de resolución **vigente** cae en el período. Un ticket rechazado o reabierto la pierde, y un cierre directo, una cancelación o un duplicado no son resueltos.
  - *Tiempo de resolución:* tiempo corrido.
  - *Fuera de SLA:* de los creados, los que incumplieron. El incumplimiento no se borra al bajar la prioridad.
  - *Por técnico:* sus asignaciones vigentes, como en el listado y la carga de trabajo.
- **Cada cifra es el total de su listado, por construcción.** Se cuenta con `listing_conditions`, las mismas condiciones del listado, y lleva sus `TicketFilters`. `report_listing_params` los pasa a la URL con `listing_params`, el mismo código del listado. Un test recorre todas las cifras con ocho combinaciones de filtros sobre los tickets de demostración. Comprueba el total de cada una y que su enlace, leído por la ruta del listado (`read_listing_filters`), dé exactamente los mismos filtros.
- **El listado filtra por fecha de resolución** (`resuelto_desde` y `resuelto_hasta`, en «Más filtros»). Hacía falta para enlazar los resueltos y las semanas. Leer los filtros de la URL (`read_listing_filters`) y escribirlos (`listing_params`) es ahora una función cada uno: antes la ruta repetía el diccionario a mano.
- **Quién.** `can_view_reports`: el personal; el Solicitante recibe `PermissionError`. `can_view_every_technician_report`: el Supervisor y el Administrador. Un Técnico ve las cifras del equipo, pero en la tabla solo su fila y sin «sin asignar», y no puede filtrar por otro técnico (se ignora). Los técnicos se ordenan por apellido, nunca por cifras (UI-012). Con el SLA apagado no hay cifras de SLA.
- **SQL.** Siete consultas en total, con 4 técnicos o con 19 (hay un test):
  - los totales de los dos períodos y la fila «sin asignar»: una consulta con `COUNT ... FILTER`, `avg` y `percentile_cont(0.5) WITHIN GROUP`;
  - los tres desgloses: una, con `GROUPING SETS`;
  - las semanas: una, con `date_trunc('week', timezone(zona, ...))`;
  - la tabla por técnico: una.
- **Medido a escala** (unos 20 000 tickets y 23 000 períodos de SLA repartidos en un año, en `workdesk_test`): 30 días, 110 ms; 90 días, 150 ms; un año, 310 ms; con un filtro, de 77 a 148 ms. Dos mejoras salieron de medir:
  - las condiciones comunes van una sola vez en el `WHERE` y no en cada `FILTER` (con el filtro de técnico, de 520 a 84 ms);
  - `listing_conditions` pone ahora las condiciones caras (subconsultas y SLA) al final, porque dentro de un `FILTER` PostgreSQL las evalúa en el orden escrito (el año pasó de 400 a 310 ms).

  Un índice en `fecha_resolucion` no mejoró nada, porque un año abarca casi toda la tabla: no hubo migración.
- **Tests:** 36 nuevos (4807 → 4843), en `tests/test_report_queries.py` (área nueva `reports`). Las 18 mutaciones se detectan. Una sobrevivió al principio y destapó un hueco: en la demostración, 7 de los 13 tiempos de resolución son exactamente 4 h, así que la mediana y el percentil 25 coincidían. Ahora hay un test con tiempos construidos a propósito.

## Reportes: pantalla (entrega 6 de `v0.8.0`)

UI-012 y RF-098; las cifras son las de la entrega 5 (`build_report`). **Sin migraciones.**

- **`GET /reports`** (blueprint `reports`, `reports/routes.py`), opción **Reportes** del menú (icono `bar-chart`) para Técnico, Supervisor y Administrador. La autorización está dos veces: `roles_required` en la ruta y `can_view_reports` dentro; el Solicitante recibe 403. Solo lee.
- **Filtros por la URL**, con los valores inválidos ignorados:
  - `periodo` (`7`, `30` por defecto, `90`, `365` o `personalizado`); `desde` y `hasta` solo cuentan con «Personalizado» y `resolve_period` corrige lo que no tiene sentido;
  - `grupo`, `tecnico`, `categoria` y `prioridad`.

  Un Técnico solo puede elegirse a sí mismo como técnico.
- **Lo que muestra:**
  - cuatro tarjetas (creados, resueltos, tiempo medio con su mediana y fuera de SLA, esta solo con el SLA encendido), cada una con su comparación con el período anterior en palabras («+9 (+8 %) respecto del período anterior»);
  - los creados por estado (columnas) y por categoría y prioridad (barras);
  - el tiempo de resolución por semana (media y mediana);
  - la tabla por técnico con la fila «Sin asignar».

  Cada cifra con tickets enlaza con su listado, con un `aria-label` que dice qué cuenta.
- **Gráficos dibujados en el servidor** (`reports/charts.py`), sin librerías ni JavaScript. Las barras son HTML: su nombre y su cifra son texto, así que ya son accesibles; la más larga ocupa todo el ancho y una con tickets nunca queda invisible. La línea semanal es un SVG (`role="img"`) con su tabla equivalente en «Ver como tabla». Una semana sin resueltos deja un hueco y no se inventa un valor. El eje vertical usa escalones redondos de 15 minutos a 4 semanas.
- **El formato del tiempo corrido** es `format_elapsed` (filtro `elapsed`): «45 min», «3 h 42 min» y, desde un día, «2 d 19 h». Los objetivos de SLA, que son tiempo laboral, siguen con `format_duration`.
- **Sin rankings** (UI-012): los técnicos van por apellido y no hay colores de «mejor» o «peor»; el rojo es solo el de «Fuera de SLA».
- **Estilos:** `static/css/reports.css`, solo con tokens; los colores de estados y prioridades son los de sus insignias.
- **Medido a escala** (unos 20 000 tickets en un año): la pantalla de 30 días tarda 98 ms; la de 90, 162 ms, y la del año, 349 ms, con 16 consultas en cualquier caso. El listado filtrado por fecha de resolución, 29 ms.
- **Tests:** 64 nuevos (4843 → 4907), sobre todo en `tests/test_report_screen.py` (área `reports`). **Cada cifra de la página se comprueba abriendo de verdad su enlace** y leyendo el total que muestra el listado. Se hace con seis combinaciones de período y filtros, también como Técnico. La pantalla entró en `test_pages_smoke`, en el menú de `test_layout` y en `test_route_authorization`. Las 15 mutaciones se detectan; quitar solo una de las dos capas de autorización es equivalente (la otra sigue bloqueando), así que la mutación quita las dos.

## Exportación CSV y XLSX (entrega 7 de `v0.8.0`)

RF-099 a RF-101 y RN-180. **Sin migraciones.** **Una dependencia nueva, aprobada al planificar la fase:** `openpyxl` 3.1.5, para escribir XLSX en modo de solo escritura.

- **Tres exportaciones,** cada una con un par de botones (CSV y Excel) en su pantalla, que son enlaces normales (macro `export_buttons`):
  - `GET /tickets/export`, para cualquier usuario;
  - `GET /reports/export`, para el personal;
  - `GET /admin/audit/export`, solo para el Administrador, con la doble autorización de su pantalla.

  Un formato que no es `csv` ni `xlsx` responde 404.
- **El archivo trae lo que se ve.** Cada exportación lee los filtros con la misma función que su pantalla y consulta con la misma sentencia:
  - el listado: `read_listing_filters` y `listing_statement`, extraída de `list_tickets`, con la misma visibilidad, pestaña y orden;
  - los reportes: el mismo `Report`;
  - la auditoría: `audit_statement`, extraída de `audit_page`.

  Las columnas son las que esa persona ve: el Solicitante no recibe solicitantes, técnicos, grupo ni SLA; un Técnico, solo su fila de la tabla por técnico. La descripción de los tickets no se exporta.
- **Nada se ejecuta al abrir el archivo** (`exports.py`, «CSV injection» de OWASP):
  - en CSV, un texto que empieza por `=`, `+`, `-`, `@`, tabulador o retorno de carro lleva un apóstrofo delante;
  - en XLSX, todo texto se escribe con el tipo «texto». Se comprobó que `openpyxl` convierte por su cuenta en fórmula un texto que empieza por `=` (un título `=HYPERLINK(...)` habría sido un enlace activo) y en celda de error uno como `#N/A`.
  - Los caracteres de control se quitan, porque el XML de un XLSX no los admite.
- **Formato.**
  - CSV: UTF-8 con BOM, separado por comas y con fin de línea `\r\n`.
  - XLSX: encabezado en negrita y fijo, y fechas como fechas en la hora local.
  - Los reportes van en una hoja por sección o, en CSV, en una tabla «larga» (sección, elemento, medida, valor y período anterior). Sus tiempos van en horas con decimales.
- **Cada exportación queda en la auditoría** (`DATOS_EXPORTADOS`, «Exportación»): quién, qué, formato, filas y filtros. También la de la propia auditoría. Una exportación rechazada no se registra.
- **Como mucho 50 000 filas** (`MAX_EXPORT_ROWS`). Si son más, se vuelve a la pantalla con un aviso para acotar los filtros.
- **Medido a escala** (unos 20 000 tickets en un año y 49 000 filas de auditoría):

  | Exportación | CSV | Excel |
  | --- | --- | --- |
  | Listado completo (20 000 tickets) | 4 s | 8 s |
  | Reporte del año | — | 0,4 s |
  | Auditoría (49 000 filas) | 2,4 s | 12 s |

  Excel cuesta lo que cuesta escribir cada celda con `openpyxl`; envolver menos celdas solo ahorraba un 14 % y no compensaba perder la regla «todo texto es texto».
- **Dos mejoras salieron de medir.** El listado calculaba el SLA en Python ticket a ticket (15 de 21 s). Ahora lo decide SQL con `sla_condition`, que tiene su equivalencia con Python probada, de una vez y no en tramos de 500 ids (de 3,1 s a 0,13 s). En total, de 62 a 4 s.
- **Un detalle de paso:** el filtro de ticket de la auditoría ya no acepta dígitos que no son ASCII (como «²»).
- **Tests:** 63 nuevos (4907 → 4970), en `tests/test_exports.py` (área `reports`). Comprueban:
  - las fórmulas, mirando el XML del XLSX, y los seis inicios de OWASP escritos a mano;
  - las mismas filas y en el mismo orden que el listado, también leyendo en tramos de 7;
  - las columnas de cada rol;
  - el SLA exportado comparado con Python ticket a ticket;
  - la auditoría de cada exportación y el tope de filas.

  Se detectan las 17 mutaciones; quitar una sola de las dos capas de autorización de la auditoría es equivalente.

## Respaldos (entrega 8 de `v0.8.0`)

RF-127, RNF-038 a RNF-040 y RNF-043; reglas en `docs/06` (RN-181). **Sin migraciones ni dependencias nuevas:** usa `pg_dump` y `pg_restore`, que vienen con PostgreSQL. Paquete `src/workdesk/backups/` y comandos `backup-create`, `backup-verify` y `backup-list` (`cli/backups.py`). La restauración está en «Restauración y estado del sistema».

- **El paquete** (`backups/package.py`). Es `workdesk-respaldo-AAAAMMDD-HHMMSSZ.zip` (hora UTC), en `BACKUPS_DIR` (por defecto `instance/backups`). Contiene:
  - `database.dump` (`pg_dump --format=custom`, guardado sin volver a comprimir);
  - `uploads/...` con los adjuntos;
  - `manifest.json`: fecha, base, esquema, versiones del servidor y de `pg_dump`, revisión de migraciones, contenido, avisos, y el tamaño y el SHA-256 de cada archivo;
  - `manifest.sig`.

  Al lado queda `<nombre>.zip.sha256` (formato de `sha256sum`). El paquete se escribe en una carpeta temporal (`.tmp-respaldo-*`) y solo toma su nombre definitivo cuando está completo.
- **Una sola foto** (`backups/creation.py`). Una transacción de solo lectura `REPEATABLE READ` exporta su foto (`pg_export_snapshot`) y `pg_dump --snapshot` vuelca esa misma foto. En la misma transacción se leen las rutas de los adjuntos, sus huellas y su tipo. Por eso el paquete trae justo los archivos que el volcado referencia (ni restos de `_tmp` ni uno subido después) y no hace falta un modo de mantenimiento. Un test cambia la base y los archivos mientras `pg_dump` trabaja y comprueba que nada de eso entra, leyendo las filas del propio volcado con `pg_restore`.
- **Lo que la copia descubre:** cada adjunto se compara con la huella que se guardó al subirlo (`archivos.hash`). Uno alterado, o uno activo sin archivo, es un aviso en el manifiesto y en la salida, y el respaldo se crea igual. Un adjunto eliminado sin archivo no se avisa, porque la retención los borrará.
- **Solo se comprime el texto.** Medido con 100 MB: comprimir lo que ya viene comprimido (imágenes, PDF, Office) tardaba 2,5 s en lugar de 0,08 s y no ahorraba nada; un registro de texto baja al 0,3 %. Lo decide el `mime_type` guardado, porque el archivo en disco tiene un nombre UUID sin extensión.
- **Firma** (HMAC-SHA256 del manifiesto). La clave se deriva de `SECRET_KEY` con un contexto propio, así que nunca coincide con la de las cookies. Las huellas detectan un daño, pero cualquiera puede recalcularlas; la firma solo la produce esta instalación. Como el manifiesto lleva la huella de cada archivo, firmarlo firma todo.
- **Verificar** (`backups/verification.py`, sin base de datos). Comprueba:
  - la huella del paquete (si falta el `.sha256`, solo avisa);
  - la firma;
  - los nombres dentro del `.zip`: ni absolutos, ni con `..`, ni con barras invertidas, ni repetidos, ni enlaces, ni cifrados;
  - las rutas del manifiesto;
  - que no sobre ni falte nada;
  - el tamaño y el SHA-256 de cada archivo, leídos con un tope;
  - que `pg_restore --list` lea el volcado y que este traiga la tabla de tickets.

  Nunca extrae nada con el nombre que trae el `.zip`.
- **La contraseña de PostgreSQL** (`backups/postgres.py`) va en un archivo temporal privado (`PGPASSFILE`) que se borra al terminar, nunca en los argumentos ni en `PGPASSWORD`. El test de esto **encontró un fallo real**: el proceso hijo heredaba `DATABASE_URL` (con la contraseña dentro) y `SECRET_KEY`, porque `python-dotenv` las carga en el entorno. Ahora no las hereda, ni ninguna variable cuyo valor contenga la contraseña. Además: `--no-password` (falla en lugar de preguntar), `PGCONNECT_TIMEOUT` y `--lock-wait-timeout=60s`.
- **Un respaldo a la vez por instalación:** un bloqueo consultivo sobre un hash del esquema. Se había hecho primero por base, y los procesos paralelos de la suite, cada uno en su esquema, se bloqueaban entre sí. Nunca pisa un respaldo existente.
- **Dónde no pueden estar** (`security/startup.py`, `storage_problems`): WorkDesk no arranca si `UPLOADS_DIR` o `BACKUPS_DIR` quedan dentro de `static` (la web los serviría sin sesión), o si una está dentro de la otra. En Linux, cada paquete es `0600`.
- **Auditoría:** `RESPALDO_CREADO` como acción del sistema, con el nombre, los bytes, la huella, el contenido, los avisos y la cuenta del sistema operativo (`usuario_sistema`). El fallido también, con su error y resultado `FALLIDO`. Comprobar y listar no cambian nada y no se auditan.
- **Configuración:** `BACKUPS_DIR` y `PG_BIN_DIR` (la carpeta de `pg_dump` y `pg_restore` si no están en el `PATH`), ambas opcionales.
- **Medido:**
  - `workdesk_dev` (108 tickets): se respalda en 0,36 s y se verifica en 0,04 s;
  - 1 GB de adjuntos en 1000 archivos: se copia con sus huellas en 8,5 s y se verifica en 2,3 s (cada archivo y el paquete entero).
- **Tests:** 67 nuevos (4970 → 5037), en `tests/test_backups.py` (área nueva `backups`). Usan el `pg_dump` y el `pg_restore` reales y se saltan si no están. Cubren:
  - el contenido contra la base;
  - la foto compartida;
  - la contraseña y el entorno;
  - los avisos;
  - la compresión;
  - el bloqueo, los fallos y la auditoría;
  - diez formas de alterar un respaldo;
  - el listado y los comandos.

  Las 18 mutaciones se detectan. Una sobrevivió al principio: el archivo «alterado» del test cambiaba también de tamaño. Ahora conserva el tamaño y solo difiere en un byte.

## Restauración y estado del sistema (entrega 9 de `v0.8.0`)

RF-128, RF-130, RNF-037, RNF-041, RNF-042, CU-046, CU-048, UI-028 y UI-029; reglas en `docs/06` (RN-182). **Sin migraciones ni dependencias nuevas:** usa `psql`, que viene con PostgreSQL como `pg_dump`. Comando `backup-restore` (`backups/restore.py`, `cli/restore.py`) y dos pantallas de solo lectura, `/admin/backups` y `/admin/system` (`admin/system_routes.py`).

- **Antes de tocar nada** (`plan_restore`):
  - vuelve a verificar el respaldo entero. La firma de otra clave solo pasa con `--accept-other-key`, y sin firma no pasa nunca;
  - comprueba que la revisión de migraciones sea la del código o una anterior (`system/migrations.py`: `compare_revision` con los scripts de Alembic). Una anterior se restaura y pide `db upgrade`; una que el código no conoce, o ninguna, se rechaza;
  - comprueba que el esquema del volcado sea el que usa WorkDesk.

  Después (`restore_backup`):
  - rechaza la operación si hay otras conexiones a la base (`pg_stat_activity`; `--ignore-connections` la permite);
  - el comando pide **escribir el nombre de la base**;
  - crea un **respaldo previo** de lo actual (`--skip-safety-backup` lo omite, por si la base está dañada).
- **Una sola transacción.** `pg_restore --list` lee el índice del volcado, se quitan las entradas que crean el esquema mismo (el esquema se conserva con sus permisos) y `pg_restore --use-list --no-owner --no-privileges` lo convierte en SQL. Ese SQL va en un único script, junto con:
  - los `DROP` de todo lo que hay en el esquema (tablas, vistas, secuencias, tipos y funciones, generados con `format('%I')`);
  - `SET lock_timeout`;
  - al final, `token_version + 1` para todos los usuarios.

  `psql --single-transaction --set=ON_ERROR_STOP=1` lo ejecuta: si cualquier sentencia falla, PostgreSQL deshace todo. Un test hace fallar la última sentencia y comprueba que la base y los archivos siguen exactamente como antes.
- **Los adjuntos** se preparan en una carpeta junto a la de adjuntos, comprobando otra vez cada huella contra el manifiesto ya verificado: si el `.zip` cambió entre la comprobación y la restauración, se detiene sin haber tocado nada (hay un test). La carpeta preparada reemplaza a la actual con dos `rename`. La anterior se borra si hay respaldo previo; si no, se conserva al lado, salvo que esté vacía.
- **Todas las sesiones se cierran** (`token_version`): las cuentas y los permisos son ahora los del respaldo. Un test comprueba que una sesión abierta antes vuelve al login.
- **Auditoría:** `RESPALDO_RESTAURADO` como acción del sistema, con el archivo, su huella, la firma, la revisión, el respaldo previo y la cuenta del sistema operativo. El fallido queda en la base de antes; el correcto, en la restaurada.
- **Estado del sistema** (`system/status.py`, `/admin/system`). Siete piezas, cada una comprobada por separado (que la base no responda no impide ver el resto) y sin escribir nada:
  - la aplicación;
  - la base: si responde, en cuánto, su versión y su tamaño;
  - las migraciones, comparadas con el código;
  - el planificador;
  - el almacenamiento: el espacio libre de cada disco;
  - el último respaldo: su antigüedad (más de 7 días es «atención») y su firma;
  - los errores de `workdesk.log` y `scheduler.log` en las últimas 24 horas: cuántos y cuándo, nunca su texto.

  `/health` sigue siendo la comprobación pública, sin detalles.
- **El latido del planificador** (`system/heartbeat.py`). Cada pasada de `run-scheduler` escribe la hora y sus fallos en `SCHEDULER_HEARTBEAT_FILE` (por defecto `instance/scheduler-heartbeat.json`), con escritura atómica (un temporal y `os.replace`). Así la pantalla sabe si el planificador está detenido: sin una pasada en tres intervalos (o en 15 minutos, por si se programa con `--once`). Es un archivo y no una fila, para no escribir en la base cada minuto.
- **Respaldos** (`/admin/backups`): los respaldos con su firma y si encajan con el código, los restos de operaciones interrumpidas, las últimas diez creaciones y restauraciones de la auditoría (también las fallidas) y los comandos, con la advertencia de alto impacto de la restauración. No crea ni restaura nada.
- **Autorización:** `admin_only` en las rutas y `can_view_system` dentro.
- **Encontrado al ensayar y al mirar las capturas:**
  - `test_migrations` ejecuta `run-scheduler --once` en un subproceso, que escribía el latido (y podía escribir logs y limpiar temporales) en el `instance/` real. Ahora `SCHEDULER_HEARTBEAT_FILE` y `LOG_DIR` también se leen del entorno, y ese subproceso recibe una carpeta temporal para los adjuntos, los respaldos, los logs y el latido;
  - el espacio en disco se leía «654595,1 MB»: `format_size` ganó los gigabytes;
  - una restauración sobre una base vacía avisaba de unos adjuntos anteriores que no existían.
- **Medido:** un respaldo real de `workdesk_dev` (108 tickets) restaurado en `workdesk_test` en 0,85 s, idéntico dato por dato (usuarios, tickets, adjuntos y archivos), con cada `token_version` uno más.
- **Tests:** 62 nuevos (5037 → 5099):
  - `tests/test_restore.py` (20) y `tests/test_system_status.py` (37), en el área `backups`;
  - los ayudantes compartidos, en `tests/backup_helpers.py`;
  - las pantallas, en `test_pages_smoke` y en el hub de `test_layout`;
  - los gigabytes, en `test_formatting`.

  Las 22 mutaciones se detectan.

## Retención (entrega 10 de `v0.8.0`)

RF-110 a RF-112, RF-123, RNF-044, RNF-045 y RN-105 a RN-110; regla completa en `docs/06` (RN-183). **Una migración** (`add_file_purge_date_to_attachments`). Módulo `src/workdesk/retention.py`.

- **Cuatro políticas en `configuracion`,** sin la tabla `politicas_retencion`. Cada una es un `BoolSetting` y un `IntSetting` de `settings.py`, y todas empiezan apagadas (RN-106). Al ser parámetros, heredan la validación, la auditoría de cada cambio (`CONFIGURACION_MODIFICADA`, RN-109), los conflictos y el valor inicial por entorno:
  - notificaciones **leídas** de más de N días (90);
  - registro de accesos de más de N días (365, mínimo 30);
  - el **archivo** de los adjuntos eliminados hace más de N días (90);
  - los respaldos más antiguos, conservando N (14, mínimo 1).

  Los tickets, el historial y la auditoría se conservan siempre; los logs, con su rotación.
- **El adjunto pierde el archivo, no la fila** (RN-110): la columna nueva `archivos.fecha_purga_archivo` anota cuándo se borró, con un `CHECK` (solo en un adjunto eliminado y no antes de su eliminación). Primero se borra el archivo y después se marca la fila (`FOR UPDATE SKIP LOCKED`).
- **La aplica el planificador** en cada pasada (`run_once` → `run_retention`). Borra por tandas de 5000, con cada política en su propia transacción: una que falla se registra y suma a los errores, sin frenar a las demás. Las notificaciones y los accesos se borran con sentencias de Core: es la única excepción, explícita, a que las tablas de eventos rechacen borrados desde el ORM. Cada pasada que borra algo deja `RETENCION_APLICADA` (acción del sistema, con las cantidades), y `run-scheduler` imprime «Retención: N elementos eliminados.».
- **Pantalla** `/admin/settings/retencion` (tarjeta **Retención** del hub; ya no queda ninguna «Próximamente»). Encima del formulario, «Qué pasaría hoy» (`retention_overview`) da, para cada política, su estado, su plazo y cuántos elementos se eliminarían hoy. Se cuenta con las mismas condiciones que el borrado, y un test comprueba que lo anunciado es lo borrado.
- **Medido:**
  - sin nada que borrar, la consulta de las notificaciones (sin índice por fecha) tarda unos 30 ms con 300 000 avisos: no se creó un índice;
  - en `workdesk_dev`, la vista previa tarda 107 ms y la pasada, 19 ms.
- **Tests:** 46 nuevos (5099 → 5145): 21 en `tests/test_retention.py` (área `backups`) y el resto en las pruebas de la configuración, que recorren solas cada parámetro y ahora incluyen los 8 de la retención. Los de `test_retention` cubren:
  - nada se borra con las políticas apagadas;
  - cada política y su plazo;
  - las notificaciones sin leer y los adjuntos activos quedan;
  - la purga del archivo con su marca y la restricción de la base;
  - los respaldos con su huella;
  - las tandas, la auditoría y el aislamiento de fallos;
  - lo anunciado igual a lo borrado;
  - el planificador, el comando y la pantalla.

  Las 15 mutaciones se detectan.

## Tickets «sin actividad reciente» (entrega 11 de `v0.8.0`)

RF-036 y RN-27; la definición es RN-184 (`docs/06`). **Sin migraciones.** Cierra lo que `v0.6.0` dejó pendiente de la carga de trabajo.

- **Definición** (`tickets/queries.py`, `inactive_condition(now)`): en trabajo (ni Resuelto ni Cerrado; En espera sí cuenta), creado hace más de `INACTIVE_TICKET_DAYS` días corridos y sin ningún evento del historial hecho por alguien del personal (por su rol de hoy) en ese tiempo. Los eventos del solicitante y del sistema no cuentan. 7 días por defecto, entre 0 y 365; 0 la apaga y la condición es `false()`. Se configura en «Carga y planificador».
- **El test encontró un fallo de la primera versión:** un ticket recién creado contaba como inactivo desde el primer minuto. Ahora también hace falta que el ticket tenga más días que el plazo.
- **Listado:** `TicketFilters.inactive`, parámetro `sin_actividad=1`. Es solo del personal, como el SLA: se ignora en la ruta y en la consulta. La casilla de «Más filtros» dice los días vigentes y no aparece con la marca apagada. `listing_params` lo conserva en pestañas, paginación y exportación.
- **Carga de trabajo:** `_counts` añade `inactive` a los `COUNT ... FILTER` que ya había, así que no suma consultas. `TechnicianLoad`, `GroupLoad` y `WorkloadSummary` llevan la cifra, y `WorkloadOverview.inactive_days` dice si la marca está encendida. La pantalla añade:
  - la tarjeta «Sin actividad reciente»;
  - una columna «Sin actividad» por técnico y por grupo.

  Todo enlaza con su listado y desaparece con 0 días.
- **Medido** en `workdesk_dev`: la carga de trabajo pasó de 33 a 37 ms, y 70 de los 108 tickets de demostración salen sin actividad (su historia tiene semanas). Se volverá a medir a escala en el cierre de la fase.
- **Tests:** 19 nuevos (5145 → 5164), en `tests/test_inactive_tickets.py` (área `dashboards`), más la prueba de la carga de trabajo, que abre cada enlace (ahora cinco tarjetas) y compara su total. Las 10 mutaciones se detectan. Una sobrevivió al principio: los enlaces del listado perdían el filtro sin que nada lo notara.

## Cierre de `v0.8.0`

La entrega 12 revisó toda la fase y, además, lo construido en las anteriores: se auditó el código completo buscando errores, problemas de rendimiento y esperas que pudieran dejar colgada la aplicación con mucha gente a la vez. Se midió antes de cambiar. **Sin migraciones ni dependencias nuevas.**

- **Ninguna espera con la base es indefinida** (`database.py`; detalle en `docs/10`, 135.1). La reserva de conexiones es configurable y comprueba cada conexión antes de entregarla (`pool_pre_ping`), y cada conexión recibe tres tiempos máximos: 30 s por consulta, 10 s esperando un bloqueo y 60 s en una transacción sin hacer nada. Una base saturada o caída responde **503 con `Retry-After`** y «WorkDesk no pudo atender tu solicitud a tiempo» (RNF-007); en JSON para la campana, que lo toma como pasajero. El log anota solo el tipo de error, su SQLSTATE y la ruta. La foto de un respaldo y las migraciones levantan los límites para su transacción con `SET LOCAL`. Son siete variables nuevas `DATABASE_*`, con valor por defecto, que solo se leen al arrancar (`settings.ENGINE_SETTINGS`).
- **Un error de SQL ya no lleva sus valores** (`hide_parameters`). Antes, la excepción que llegaba al log incluía los parámetros de la sentencia, y podía ser un hash de contraseña.
- **La página de error ya no consulta la base.** Se dibujaba con los procesadores de contexto, que cargan a la persona y cuentan la campana. Era una consulta en balde y, si el error venía de la base, la página de error volvía a fallar y aparecía la genérica del servidor.
- **Un error real en las exportaciones.** Se leen por tramos, y con el aislamiento por defecto un ticket o un evento creado a mitad de una exportación desplazaba las filas: una salía dos veces y otra ninguna (una prueba lo reproduce). Ahora contar, auditar y leer ocurren en una sola foto de la base (`REPEATABLE READ`), y la auditoría se confirma con el archivo ya escrito. Además, hay como mucho dos exportaciones a la vez por proceso: una grande ocupa un hilo unos 10 s.
- **`create-admin` ya no deja una transacción abierta** mientras la persona escribe sus datos.
- **El SLA en riesgo se decide en una sola pasada** (`sla_risk`). La carga de trabajo, el dashboard del personal y la reasignación contaban «vencido» y «próximo» con dos subconsultas por ticket que PostgreSQL no comparte. Ahora es un `CASE` sobre una CTE materializada, con su prueba de equivalencia con la evaluación en Python. Con unos 20 000 tickets (16 926 en trabajo):

  | Medida | Antes | Después |
  | --- | --- | --- |
  | Consulta de la carga por grupos | 169 ms | 100 ms |
  | Dashboard del personal | 337 ms | 261 ms |
  | Carga de trabajo | 268 ms | 189 ms |
  | Reasignación | 272 ms | 182 ms |
  | Listado «SLA en riesgo» | 210 ms | 129 ms |

- **Escala y concurrencia (RNF-001 a RNF-003).** Se recorrieron 1007 pantallas con los cuatro roles sobre esos datos, sin un solo error del servidor (mediana 12 ms, p95 42 ms). En la prueba de carga, con un servidor de hilos:
  - 25 personas a la vez y sin pausas entre clics: 45 peticiones por segundo, mediana de 0,5 s y ningún error;
  - 100 personas: el mismo rendimiento, esperas más largas y una sola respuesta «ocupado», sin caídas.

  El límite es el proceso de Python (un núcleo), no PostgreSQL.
- **Comprobado y sin cambios.** La auditoría estática con reglas adicionales de Ruff (seguridad, errores frecuentes y rendimiento) no encontró nada real. Sus avisos eran nombres de constantes con «password», los argumentos de `pg_dump` que arma WorkDesk y el SQL de la restauración, con el esquema entrecomillado. Ninguna función supera la complejidad 12.
- **Tests:** 24 nuevos (5164 → 5188). Cubren:
  - `test_database_limits` (16), que provoca de verdad cada límite;
  - la foto única y el tope de las exportaciones;
  - la equivalencia de `sla_risk`;
  - la foto del respaldo sin límite de inactividad;
  - `create-admin` sin transacción abierta;
  - la pantalla de retención, que se añadió a `test_pages_smoke`.

  Las 18 mutaciones se detectan.

Lo que la fase deja pendiente, con su destino, está en `docs/12_roadmap.md` (fase 8, «Cierre de la fase»).

## Revisión previa a `v0.9.0` (entrega 1 de `v0.9.0`)

Primera entrega de la fase: auditar todo lo construido antes de tocar lo visual, midiendo antes de cambiar. **Sin migraciones.** Una dependencia de desarrollo nueva, aprobada al planificar la fase: **Playwright** (`requirements-dev.txt`), para probar en un navegador de verdad. Cambian algunos comportamientos ante valores imposibles (un 404 o un 400 donde había un 500), el inicio de sesión del botón «Mostrar contraseña» y la caché de los estáticos; el resto es interno.

- **Lo que llega del navegador ya no llega crudo a una consulta.** Un sondeo con valores extremos encontró errores 500 en unas veinte pantallas, de tres familias:
  - **Números que no caben en la columna:** un id de más de 19 cifras en una ruta (`/users/99999999999999999999`), en `?page=`, en `?entidad_id=` o en un campo oculto (la versión es un `integer`). El conversor `int` de **todas** las rutas está acotado a `bigint` (`query_params.IdConverter`, registrado en `create_app`): fuera de rango, 404, como un id que no existe. Los ids, las páginas y las fechas de la URL se leen con `int_arg`, `page_arg` (como mucho `MAX_PAGE`, 100 000) y `date_arg` (de 1900 a 9998): había tres copias de la lectura de fechas y cinco de la de páginas. `OptionalIntegerField` exige un número que quepa en un `integer` (con `maximum=None` lo desactiva la configuración, que valida su propio rango y lo explica). `parse_int` (`cleaning.py`) solo acepta dígitos ASCII.
  - **El carácter nulo**, que PostgreSQL no admite en un texto, en búsquedas, formularios y el propio login. Una petición que lo trae en la ruta, la URL o el formulario se rechaza con 400 antes de que nada la lea (`security/request_checks.py`, registrado después del tope de las subidas). El navegador (`User-Agent`) se guarda sin caracteres de control.
  - **Fechas en el límite** (`hasta=9999-12-31`, cuyo día siguiente no existe).
- **Un error real en el JavaScript:** `layout.js` y `reassignment/select-all.js` declaraban los dos `const toggle` en scripts clásicos de la misma página, y el segundo fallaba al cargarse. La casilla «marcar todos» de la reasignación nunca había funcionado. **Todo script propio es ahora un módulo** (`type="module"`, con su propio ámbito); solo el de Bootstrap y `common/sidebar-state.js` son clásicos, a propósito. El login dejó su copia del botón «Mostrar contraseña» (`auth/login.js`, eliminado) y usa `common/password-toggle.js`. La pantalla de edición avisa si la sesión termina con ella abierta (antes, el latido seguía en silencio y lo escrito se perdía al guardar).
- **La barra lateral contraída** se aplica antes del primer pintado (`common/sidebar-state.js`, en el `<head>`, pone la clase en `<html>`): antes la preferencia se aplicaba al final de la página y la barra podía pintarse ancha y encogerse en cada navegación.
- **La política de contenido, sin estilos en línea.** Los siete `style=` de las plantillas eran el largo de una barra (reportes, SLA, carga de trabajo) y el color de una prioridad: ahora el largo es una clase de `static/css/sizes.css` (`wd-w-42`, filtro `pct`; la barra de distribución reparte sus anchos con el mayor resto, `percent_shares`) y el color de la prioridad se ve en su insignia. `style-src` ya no admite `'unsafe-inline'`. La descarga de un adjunto lleva además su propia política, `default-src 'none'; sandbox`.
- **Los estáticos se guardan un año** (`static_assets.py`). Flask los servía con `no-cache` y cada navegación revalidaba unos 16 archivos. `url_for('static', ...)` añade sola la huella del contenido (`?v=`) y solo la URL que coincide con el archivo actual se guarda con `immutable`. Medido en un navegador con unos 20 000 tickets: de 16,5 a 1,5 peticiones por pantalla y la carga hasta `load` de 115 a 72 ms de mediana. El tipo de cada estático se fija al crear la aplicación (en Windows, Python lo lee del registro, donde `.js` puede figurar como `text/plain` y ningún script se ejecutaría).
- **Una sola cabecera:** el layout principal, el login, el cambio de contraseña obligatorio y las páginas de error heredan de `templates/layouts/base.html`. `create_app` reparte el registro de filtros y procesadores de contexto en `_register_template_helpers` (pasaba de 50 sentencias).
- **La carga de los catálogos** buscaba cada código por separado y, con el vaciado automático de la sesión, insertaba cada registro por separado: de 62 a 21 consultas y de 27 a 15 ms (`seeds/codes.py`, `insert_missing_by_code`), en `seed-catalogs` y en cientos de tests.
- **La suite:** el cliente de pruebas (`ClosingClient`) cierra cada respuesta y el cuerpo de cada petición (las descargas y las subidas grandes dejaban archivos abiertos, que en Windows impiden limpiar la carpeta temporal), los avisos de recursos sin cerrar se muestran siempre (`pytest.ini`) y un test de restauración que dejaba una conexión huérfana simula ahora a «otra persona» con su propia aplicación.
- **Tests en un navegador de verdad** (`tests/test_browser.py`, área `browser`): un servidor real en otro hilo y el Edge del equipo (sin descargar navegadores; sin él, se saltan). Cada pantalla con cada rol, sin errores de JavaScript ni violaciones de la política de contenido; una prueba por cada script propio; la caché de los estáticos medida en el servidor.
- **Dependencias al día:** psycopg 3.3.9, tzdata 2026.6, pytest 9.2.0 y Ruff 0.17.6 (que quitó dos `noqa` que no hacían nada).
- **Medido y dejado como está.** A escala (unos 20 000 tickets, 366 pantallas con los cuatro roles): mediana de 10 ms y p95 de 128 ms (12,6 y 175 antes), sin errores y con las mismas consultas en cada pantalla. El riesgo de SLA se calcula dos veces en la carga de trabajo (unirlo ahorraría unos 30 ms de 230), el dashboard ordena los tickets prioritarios arrastrando filas anchas (unos 25 ms), `pg_database_size` tarda más de 100 ms en Windows y `create_app` cuesta unos 35 ms por test (Werkzeug compila las 114 reglas; se conserva una aplicación por test, a propósito). Sin código muerto, sin redirecciones abiertas y sin SQL armado con texto del usuario.
- **Tests:** 5277 en total; las protecciones nuevas, con 27 mutaciones que se detectan todas.

## Tokens y tema oscuro preparado (entrega 2 de `v0.9.0`)

Los colores pasan a tokens sin cambiar el aspecto del tema claro. **Sin migraciones ni dependencias nuevas.** Detalle en `docs/11` (41.1).

- **Ningún color fuera de `app.css`.** Los 95 colores que `theme.css`, `layout.css`, `auth.css` y `errors.css` escribían a mano son tokens `--wd-*` con su mismo valor: de 20 a 75, agrupados por función (color principal, superficies y texto, controles y foco, colores de estado, tonos de insignia y aviso, barra lateral, los colores en números que pide Bootstrap y la forma). `theme.css` solo traduce cada variable de Bootstrap a su token. Los **tonos** (`--wd-tone-red-bg`, `--wd-tone-red-text`...) son la base del color de los estados de la entrega 3.
- **El tema claro no cambió**, comprobado de tres maneras con las hojas de `main` y las nuevas: 50 capturas (48 idénticas byte a byte; las dos de «Estado del sistema» cambian solas por sus mediciones en vivo), los colores calculados de 13 416 elementos (ninguno distinto) y las 605 declaraciones con los tokens sustituidos, incluidas las de `:hover`, `:focus-visible` y `:active` (todas iguales).
- **El ensayo del tema oscuro** (`tests/test_browser.py`). En cada pantalla, con cada rol, el test da otro valor a cada token y comprueba que nada queda pintado como antes. Encontró que el texto blanco de los botones principal y destructivo, y el velo del menú móvil, los ponía Bootstrap: ahora son `--wd-on-primary` y `--wd-backdrop`, con el mismo valor.
- **Lo que quedó para la entrega 4** (los componentes de Bootstrap con su propia paleta) se resolvió en ella: ver «Accesibilidad».
- **Guardianes nuevos** (`tests/test_frontend_conventions.py`): ningún color fuera de `app.css` (tampoco los tres números de Bootstrap ni los nombres de color), todo token usado existe y todo token existente se usa, cada `-rgb` es su color, cada color de Bootstrap sale de un token, los colores del tema claro están fijados (`LIGHT_THEME`: cambiar uno es una decisión explícita) y cada pendiente de Bootstrap se quita de la lista cuando se resuelve. Las 11 mutaciones se detectan.
- **Tests:** 5284 (7 más). La suite completa tarda unos 5 min 26 s con `-n 6`: el ensayo del tema oscuro en cada pantalla suma unos 35 s.

## Color de los estados (entrega 3 de `v0.9.0`)

RF-118; reglas en `docs/06` (RN-164) y diseño en `docs/11` (27.2, 28 y UI-021). **Una migración** (`replace_state_and_priority_colors_with_tones`).

- **Un tono, no un color.** `estados.color` y `prioridades.color` guardaban un hexadecimal que nadie usaba: la insignia, las barras de los reportes y las de la carga de trabajo elegían su color cada una por su cuenta, por el código, y no coincidían («Alta» era naranja en su insignia y ámbar en los gráficos). Ahora las dos tablas guardan `tono`, uno de una paleta cerrada de ocho (`models/tone.py`: gris, azul grisáceo, azul, morado, ámbar, naranja, verde y rojo), con un `CHECK` en la base. Cada tono es un trío de tokens (`--wd-tone-<tono>-bg`, `-text` y `-strong`) y dos clases (`badge-tone-<tono>` para la insignia y `wd-fill-<tono>` para el relleno de una barra), así que el tema oscuro solo tendrá que dar otros valores a esos tokens.
- **Todo lo lee del tono guardado:** `state_badge` y `priority_badge` (`_ui_macros.html`), las barras de los reportes (`reports/charts.py`; las de una categoría, que no tiene tono, son azules) y la barra de distribución de la carga de trabajo. No queda ningún mapa de código a color, y un test lo vigila.
- **«Nuevo» se distingue de «Cerrado»:** azul grisáceo y gris (`docs/11`, 27.2). Es el único cambio visible de las insignias; además, la barra de «Alta» en los gráficos pasa de ámbar al naranja de su insignia.
- **El Administrador elige el tono de cada estado** en «Editar estado» (`/admin/states/<id>/edit`): las opciones muestran la insignia del estado en cada tono, y las que ya usa otro estado se ven deshabilitadas con su nombre. Cada estado tiene un tono propio (`uq_estados_tono`, y el servicio lo comprueba con las seis filas bloqueadas, como el nombre) y el rojo no se ofrece: en WorkDesk dice «peligro». Si el formulario no trae tono, el estado conserva el suyo. El cambio se audita (`ESTADO_MODIFICADO`, con el tono anterior y el nuevo).
- **Las prioridades no cambian de tono:** es su semántica visual (UI-019) y la pantalla lo muestra como fijo.
- **El orden de los estados no se configura** (decisión de la fase): es el del ciclo de vida y el código lo usa así. La pantalla lo explica.
- **La migración** da a cada fila el tono de su código, el que ya se veía, y al bajar recupera un hexadecimal por tono. Lleva su propia copia del mapa: una migración debe dar siempre el mismo resultado aunque el código cambie después. Una prueba la ejecuta sobre una base con los hexadecimales de siempre, sube y baja.
- **Encontrado al comparar las capturas:** las barras de los reportes salían todas azules, porque `reports.css` se carga después de `theme.css` y su fondo por defecto pisaba el del tono. Los tests miraban la clase y no el color. Ahora una prueba en el navegador compara el color pintado de cada insignia y cada barra con el de su token.
- **Medido:** con las hojas de `main` y las nuevas, de los 13 416 elementos de 50 capturas solo cambian las 90 insignias de «Nuevo» y las barras de «Nuevo» y «Alta».
- **Tests:** 5315 en total. `tests/test_state_tones.py` (área `catalogs`): los tokens y las clases de cada tono, el contraste AA de su texto, los tonos de `docs/11` escritos a mano, el servicio (con dos Administradores a la vez), la base, la pantalla y que todo lo que pinta siga al tono guardado. Además, la prueba de datos de la migración (`test_migrations`) y la del color pintado (`test_browser`). Las 16 mutaciones se detectan.

## Barra lateral: logotipo y transición (fuera del plan de `v0.9.0`)

Una mejora pedida antes de seguir con la entrega 4. **Sin migraciones ni dependencias nuevas.** Detalle en `docs/11` (sección 8).

- **El logotipo abierto se veía chico:** el SVG oficial mide 1800 × 520 y su texto ocupa un tercio del alto, así que a 28 px las letras medían unos 9 px y el isotipo era más chico que el de la barra contraída. Ahora el isotipo mide 32 px en los dos estados (el mismo archivo y el mismo lugar), y al lado va el texto del logotipo oficial, recortado por CSS sin modificar el archivo, con unos 12 px de alto de mayúscula. En el menú del móvil, el logotipo completo pasa de 28 a 38 px de alto.
- **La transición se veía rara:** el ancho se animaba 300 ms, pero las etiquetas desaparecían de golpe (`display: none`), los iconos saltaban al centro y el logotipo se cambiaba por el isotipo sin transición. Al expandir, el texto aparecía entero en una barra todavía angosta. Ahora:
  - los iconos y el isotipo no se mueven;
  - las etiquetas se desvanecen enseguida al contraer y aparecen al expandir cuando ya hay sitio;
  - el ancho cambia en 240 ms con una curva más natural (`--wd-duration-sidebar` y `--wd-ease-standard`, en `app.css`);
  - el chevrón gira;
  - con «reducir movimiento», todo es inmediato.
- **Accesibilidad:** con `display: none`, la barra contraída dejaba cada enlace sin nombre para un lector de pantalla (el icono es decorativo). Ahora la etiqueta sigue ahí, solo transparente.
- **Un guardián afinado:** el de los colores escritos a mano (`test_frontend_conventions`) leía `cubic-bezier(0.2, 0, 0, 1)` como los tres números de un color; ya no.
- **Tests:** en `test_browser`, que al contraer ningún icono ni el isotipo se muevan, que los textos se desvanezcan y los enlaces conserven su nombre, y que con «reducir movimiento» no haya animaciones. Las 5 mutaciones se detectan.

## Accesibilidad (entrega 4 de `v0.9.0`)

RNF-057 a RNF-062 y `docs/11` (secciones 32 y 33). **Sin migraciones ni dependencias nuevas.** Cambia lo que se ve, con las decisiones tomadas al planificar la fase.

- **Una auditoría en cada pantalla.** `tests/accessibility_audit.js` corre en el navegador de las pruebas (sin axe-core ni otra dependencia) y busca cuatro cosas:
  - el contraste de cada texto visible contra su fondo real, mezclando las capas de sus ancestros (AA: 4,5:1, o 3:1 en texto grande; lo deshabilitado no cuenta);
  - un control que no cambia nada visible al recibir el foco, o cuyo anillo no llega a 3:1;
  - un control de menos de 24 × 24 px demasiado cerca de otro (WCAG 2.5.8, con sus excepciones: dentro de un texto, una casilla con su etiqueta y el espaciado);
  - un campo sin nombre.

  Recorre cada pantalla con cada rol, el inicio de sesión, la página de error, el móvil y la solución que confirma un solicitante. La primera pasada encontró **670 textos por debajo de AA** en 206 pantallas; ahora, ninguno.
- **Contraste.**
  - **Gris secundario:** `text-secondary` usaba el gris de Bootstrap, y el de WorkDesk (#64748b) no llegaba a AA sobre el fondo de la aplicación (4,34:1). Ahora es contextual (`--wd-text-muted`): #64748b sobre las superficies y #5b6b80 en el área de contenido y en las listas, que pintan el color del fondo. En las tarjetas teñidas, el color del tono.
  - **Rojos:** `text-danger` y los errores usan #b91c1c; el botón destructivo, #dc2626 (4,83:1 con su texto blanco).
  - **Verde:** el botón de confirmar, #15803d.
  - **Botones con borde:** el azul de WorkDesk y el rojo del texto de error.
  - **Otros:** el ámbar de las barras pasa a #d97706, para llegar a 3:1, y el rosa de `<code>` a #be185d.
- **Los campos se ven** (WCAG 1.4.11): su borde pasa de #dde3ea (1,3:1) a #7c8aa0 (3,4:1). Es el cambio más visible de la entrega.
- **El foco, sólido:** un anillo azul de 2 px separado del control, en lugar del halo azul al 25 % (1,5:1). Los campos lo dibujan con su borde y 1 px de sombra.
- **Bootstrap, sin paleta propia:** avisos, pestañas, paginación, casillas, barra de progreso, `table-light`, `text-bg-light` y la cruz de cerrar (ahora una máscara, con el color de un token) toman sus colores de los tokens. El ensayo del tema oscuro ya no tiene excepciones y la lista de pendientes desapareció. De paso, los botones de la paginación dejaron de tener el gris del fondo: ahora se ven como los demás botones.
- **Formularios:** la ayuda de un campo queda asociada a él (`aria-describedby`), junto con su error, gracias a una sola macro (`described_by`). El botón «Mostrar contraseña» ya no mezcla un nombre que cambia con `aria-pressed`, que un lector de pantalla anunciaba como «Ocultar contraseña, presionado».
- **Teclado:** «Saltar al contenido» aparece como una píldora encima de la página, sin desplazarla, y lleva el foco al contenido.
- **Movimiento:** los tokens de duración de `docs/11` (150 y 200 ms) y una regla global de «reducir movimiento» que lo deja todo inmediato. Los `<details>` («Más filtros», el detalle de la auditoría) se abren suaves, sin JavaScript.
- **Medido:** con las hojas de `main` y las nuevas, sobre 13 836 elementos, los cambios son los de esta lista y nada más.
- **Tests:** 5359. Las protecciones nuevas son tres:
  - la auditoría en `test_browser`;
  - `tests/test_contrast.py`, con 39 pares de tokens que el diseño combina;
  - `tests/test_form_accessibility.py`, la ayuda y el error de cada campo.

  Las 14 mutaciones se detectan.

## Responsive y estados vacíos (entrega 5 de `v0.9.0`)

`docs/11` (secciones 31 y 34). **Sin migraciones ni dependencias nuevas.**

- **Se midió primero** cada pantalla a 375, 768, 992 y 1280 px con los cuatro roles. A 375 px, ocho pantallas desplazaban **toda la página** (hasta 378 px de más) y veinte tenían tablas que había que mover de lado; en 768 y 992 px, otra docena. Ahora, ninguna.
- **El desborde de la página** tenía una sola causa: los textos solo para lectores de pantalla son `position: absolute` y se escapaban del contenedor desplazable de la tabla. `.table-responsive` es ahora `position: relative`.
- **Tablas como tarjetas en el móvil** (`table-stack`, `static/js/common/table-stack.js` y, desde el cierre de la fase, `components.css`): cada fila es una tarjeta y cada celda lleva el nombre de su columna, que el script copia de la cabecera (así una columna condicional no se olvida), con los roles de tabla explícitos para los lectores de pantalla. Sin JavaScript la tabla se desplaza dentro de su recuadro, sin mover la página. El listado de tickets ya tenía sus propias tarjetas.
- **Entre el móvil y el escritorio** (768 a 1199 px) las celdas van algo más apretadas y las columnas secundarias se ocultan y vuelven desde 1200 px: categoría y grupo en el listado, pausa en las políticas de SLA, técnicos y fecha en los dashboards y la barra de distribución de la carga de trabajo (que en el móvil sí se ve).
- **Estado vacío común** (`empty_state` en `_ui_macros.html`): icono, título, explicación y acción. Lo usan el listado de tickets, usuarios, grupos, catálogos, notificaciones, base de conocimiento, auditoría, reasignación y el dashboard del solicitante. Los avisos breves dentro de un formulario siguen como texto.
- **Búsqueda en el móvil:** un botón de lupa en la barra superior abre el buscador (es un `<details>`: funciona sin JavaScript; con él, el cursor va al campo).
- **Tests:** 5372. En `test_browser`, cada pantalla con cada rol se mide a 375, 768 y 992 px (ni la página ni una tabla se desplazan de lado), las tablas como tarjetas, la página sin JavaScript y la búsqueda en el móvil; en `test_frontend_conventions`, toda tabla lleva `table-stack` y no quedan vacíos sueltos. Las 10 mutaciones se detectan; las 8 del cierre de sesión, también (`test_session_limits`, `test_request_cost` y el menú en un celular emulado de `test_browser`, con las peticiones de las herramientas del navegador).
- **Probando en modo celular, cada clic llevaba al login (un error real).** Las herramientas del navegador piden sus propios archivos (`/.well-known/appspecific/com.chrome.devtools.json` y los `.map` de Bootstrap) con el User-Agent real de escritorio, aunque emulen un celular, y con la cookie de la página. WorkDesk cargaba al usuario en toda petición, también en esas (una URL sin ruta y los estáticos), así que la protección de la sesión (`session_protection = "strong"`) veía otro navegador y la vaciaba. Ahora un estático, `/health` y una URL sin ruta no cargan al usuario (`is_sessionless_request`, en `auth/session.py`; de paso, cada CSS e imagen deja de consultar la base). La protección sigue igual en toda pantalla: una cookie usada desde otro navegador no sirve. Si una sesión se descarta por eso, el login lo explica («Tu sesión se cerró porque cambió el navegador o la conexión...») y el log anota la petición y el navegador, nunca la cookie; una sesión anónima (el token CSRF del login) no cuenta como perdida.

## Rediseño, archivos y sugerencias (entrega 6 de `v0.9.0`)

`docs/11` (41.2), `docs/06` (RN-160 y RN-185) y `docs/04` (RF-135). Absorbe la antigua entrega 7 (pestañas). **Sin migraciones ni dependencias nuevas:** nada externo (ni fuentes, ni librerías, ni descargas).

- **Base visual.** Superficies blancas (`--wd-surface` pasa de `#FCFCFD` a `#FFFFFF`, decisión explícita; `LIGHT_THEME` se actualizó a propósito), escalas de sombras y radios, cabeceras de tabla, insignias de estado con un punto, la opción activa de la barra lateral con una barra de acento y la barra superior translúcida y fija. Todo con tokens.
- **Respuesta inmediata** (antes entrega 6): los avisos de éxito son toasts que se van solos a los 6 s (`common/toasts.js`; los errores siguen en la página), «Guardando…» en el botón de todo formulario POST sin doble envío y sin deshabilitarlo (`common/submit-feedback.js`) y una transición breve entre páginas (`@view-transition`), que se apaga con «reducir movimiento».
- **Login en dos columnas** desde 992 px, con un panel de marca que usa la variante inversa del logotipo, y «Entrando…».
- **Archivos:**
  - **tipos nuevos** con su firma de bytes: `webp`, `zip`, `7z`, `rar`, `tar`, `gz`, `tgz`, `bz2`, `xz` y `zst`. WorkDesk nunca abre un comprimido;
  - **vista previa** de las imágenes (`/tickets/<n>/attachments/<id>/preview`): las mismas comprobaciones que la descarga, `inline` con el tipo guardado, `nosniff`, `sandbox` y `private, no-cache` con la huella guardada como `ETag` (revalidar es un 304 y la autorización se comprueba cada vez);
  - **descargar todo** (`/tickets/<n>/attachments/archive`): un ZIP con lo que esa persona puede ver, sin nombres repetidos y con un tope de 500 MB (`build_archive`);
  - **subida** con un componente común (`file_drop` y `common/file-drop.js`): arrastrar y soltar, lista con «Quitar», comprobación antes de enviar, progreso real y «Tomar foto» solo en pantallas táctiles;
  - **visor de imágenes propio** (`common/image-viewer.js`, sobre `<dialog>`): zoom, desplazamiento, rotación, galería, teclado y gestos.
- **Detalle del ticket:**
  - **pestañas** Conversación, Archivos e Historial (antes entrega 7; `tickets/detail-tabs.js`), con la pestaña en la dirección;
  - **cabecera** con las acciones principales y «Más acciones»; «Cierre excepcional» se llama «Cerrar sin validación» y «Poner en espera» dice que pausa el SLA;
  - **compositor** que se tiñe de morado en la nota interna (CSS con `:has`, sin JavaScript);
  - **historial como línea de tiempo** (`EVENT_STYLES` en `tickets/history.py`, los eventos del mismo instante agrupados, filtro por tipo);
  - **tarjeta del solicitante** (solo personal) con «Copiar» el correo y «Ver sus tickets (N · M abiertos)», que usa el filtro nuevo `solicitante=<id>` del listado (`TicketFilters.requester_id`, solo del personal en la ruta y en la consulta);
  - **SLA** con «Quedan…» o «Vencido hace…».
- **Listado:** una barra del color de la prioridad en cada fila.
- **Base de conocimiento** rediseñada (buscador protagonista, chips de categoría, tarjetas, «Lectura de N min» con el filtro `reading_time`) y **sugerencias al crear un ticket** (EVO-01 adelantado, RN-185): `GET /knowledge/suggest?q=` devuelve hasta 5 artículos publicados y legibles (`suggest_articles`, una palabra significativa basta), sin guardar nada; `tickets/kb-suggest.js` lo consulta mientras se escribe el título.
- **Dashboards y reportes:** el saludo «Hola, Nombre», tarjetas KPI con acento y barras de los reportes que crecen al cargar.
- **No se implementó**, con su motivo en `docs/12` (fase 9): editor enriquecido, menciones, respuestas predefinidas y registro de horas (EVO-35 a EVO-37), insignias que cambian el estado con un clic, reutilizar adjuntos de otros tickets, miniaturas en el servidor y vista previa de PDF.
- **Tests:** 5427. `tests/test_ticket_files.py` (los tipos y sus firmas, la vista previa, el ZIP, la tarjeta y el filtro del solicitante y la línea de tiempo), `tests/test_knowledge_suggestions.py` (visibilidad por rol, palabras, límite, caché y consultas) y, en `test_browser`, el visor, la subida, la cámara, las pestañas, el compositor con el doble envío y el toast, el menú de acciones y las sugerencias. Las 25 mutaciones de la entrega se detectan, salvo una equivalente: quitar la devolución del foco del visor, porque el `<dialog>` nativo ya la hace en Edge (se conserva para Safari).

## Confirmaciones en un modal (entrega 8 de `v0.9.0`)

`docs/11` (22.1) y `docs/10` (33). **Sin migraciones ni dependencias nuevas.**

- **Mejora progresiva sobre las pantallas de siempre** (`static/js/common/confirm-modal.js`): un enlace con `data-confirm-modal` abre en un `<dialog>` el formulario (`data-confirm`) de su pantalla de confirmación, pedida al servidor; no hay una segunda versión. Confirmar envía el mismo formulario: si se guarda, se navega a la página de destino con su aviso; un error (el motivo obligatorio, un conflicto de versión) se muestra en el mismo modal. Sin JavaScript, el enlace abre la pantalla.
- **Dónde:** 16 pantallas (las acciones de estado, eliminar o quitar en el ticket, marcar duplicado, liberar un bloqueo y las de activar, desactivar, rol, grupos, artículos y el interruptor del SLA) y 31 enlaces. **Siguen siendo pantallas** editar, la prioridad, escalar, la asignación, restablecer una contraseña y la reasignación.
- **Detalles que importan:** los `id` del modal llevan el prefijo `confirm-` (con sus referencias) para no chocar con los del detalle; los scripts de la pantalla (el motivo de espera) se cargan al abrirla y `char-counter.js` y `wait-reason.js` se preparan sobre el contenido nuevo (evento `wd:content`); Escape, la X, «Cancelar» o el fondo cierran, salvo mientras se envía; el foco vuelve a quien lo abrió.
- **Las redirecciones como dato** (`responses.py`, `register_fetch_redirects`): con la cabecera `X-WorkDesk-Fetch: 1`, una redirección llega como `{"redirect": "..."}` (sin caché y conservando la cookie, que guarda el aviso) y el script navega a esa página. Si la respuesta llega de otra dirección, nunca se reenvía el formulario.
- **Un error real de la entrega 6:** la subida con progreso reemplazaba el documento a mano (`document.write`) y los módulos no se vuelven a ejecutar en ese caso: tras subir un archivo, las pestañas no se activaban y el aviso no se iba. Ahora usa las redirecciones como dato y, si el destino es la misma dirección con otra ancla, recarga.
- **Tests:** 5442. `tests/test_confirm_modals.py` (área `platform`: la redirección como dato, el error que vuelve, y que todo enlace marcado de cada rol lleve a una pantalla que el modal sabe mostrar) y, en `test_browser`, el modal con su script, sus `id`, Escape y «Cancelar»; el error y el guardado con un doble clic; el modal en el celular con la auditoría de accesibilidad; sin JavaScript; y la subida con progreso, que deja la página funcionando y no duplica nada. Las 18 mutaciones se detectan, salvo una equivalente: quitar el `no-store` de la redirección como dato, que las cabeceras de seguridad ya ponen a toda respuesta.

## Cierre de `v0.9.0`

La entrega 9 revisó toda la fase: se midió antes de cambiar, se buscaron las interacciones entre las piezas nuevas, se recorrieron las pantallas con capturas y se comparó la documentación con el código. **Sin migraciones ni dependencias nuevas.**

- **La hoja de estilos principal, partida.** `layout.css` había crecido a más de 2000 líneas con la estructura de la aplicación y todos los componentes nuevos. Ahora `layout.css` es la estructura, `components.css` los componentes de cualquier pantalla (avisos, chips, menús, el modal...) y `files.css` la subida de archivos y el visor, que solo cargan el detalle y «Crear ticket»; las sugerencias pasaron a `ticket.css`. Se movieron tal cual: las 379 reglas son idénticas antes y después, comparadas una a una.
- **CSS sin uso:** un recorrido de todas las clases de las hojas propias contra plantillas, scripts y Python encontró tres restos del rediseño (`card-link-lift`, la regla de `modal-content` de Bootstrap, que WorkDesk no usa, y un margen de botón sin usar). El modal de confirmación entró en la lista de superficies con su propio gris secundario.
- **La navegación, coherente.** Usuarios (sus nueve pantallas) y Auditoría no tenían la ruta «Administración / …» que tienen las demás pantallas del área; ahora sí, y un test exige que toda pantalla del hub la muestre. Una ruta con un solo elemento (el Supervisor en «Grupos») ya no se dibuja, y la pantalla de artículos de un ticket muestra «#N · título» como las demás.
- **Documentación contra código:** `docs/11` decía que los avisos van arriba a la derecha por 5 segundos (van abajo, 6 segundos, y solo los de éxito), pedía *skeletons* y un panel lateral (la fase decidió no usarlos) y siete notas de fases anteriores daban las pestañas, los modales o el color de los estados como pendientes. Todo quedó con su nota de implementación.
- **Escala:** con unos 20 000 tickets y 5000 artículos, 437 pantallas con los cuatro roles sin un error del servidor (mediana 11 ms, p95 137 ms). Lo nuevo de la fase: el detalle del ticket con pestañas, línea de tiempo y la tarjeta del solicitante (también la de una persona con cientos de tickets) tarda unos 28 ms con 22 consultas, las sugerencias de 6 a 11 ms y el listado filtrado por solicitante 34 ms. Nada pidió un índice.
- **Auditoría estática** con reglas adicionales de Ruff sobre los 43 archivos de Python que cambió la fase: solo falsos positivos ya conocidos. Los scripts pasan el análisis de sintaxis de Node, sin restos de depuración.
- **Navegadores (RNF-050):** las pruebas corren en Edge; para Chrome, Firefox y Safari se revisó cada función que usa la fase (`<dialog>`, `:has()`, `color-mix()`, `dvh`, las transiciones entre páginas, que se ignoran donde no existen): todas están en sus versiones actuales.
- **Tests:** 5447, cinco más: dos en `test_layout` (la ruta de cada pantalla del hub y la de un solo elemento), uno en `test_ticket_files` (las pantallas con archivos cargan sus hojas) y dos del guardián de tokens, que se aplicó solo a las dos hojas nuevas. Las 6 mutaciones del cierre se detectan: quitar la ruta de Usuarios o de Auditoría, dibujar una ruta de un solo elemento, o que el layout, el detalle o «Crear ticket» pierdan su hoja.

## Revisión previa a `v1.0.0` (entrega 1 de `v1.0.0`)

Primera entrega de la fase 10: antes de estabilizar nada, saber con evidencia qué se prometió, qué existe y qué prueba lo defiende. **Sin migraciones, sin dependencias nuevas y sin cambios de comportamiento.** Lo único nuevo en código es un test.

- **La matriz de trazabilidad de todo el MVP** (`docs/15_trazabilidad_del_mvp.md`). Hasta ahora solo las fases 5 a 9 tenían una matriz por identificador en `docs/12`; las fases 1 a 4 no citaban ningún RF y ningún caso de uso estaba citado en ningún documento. Ahora cada RF (135), RNF (102), CU (49) y pantalla (30) tiene una fila con su estado (`Hecho`, `Acotado`, `Fuera del MVP` o `Pendiente de v1.0.0`), el lugar del código y las pruebas que lo defienden. Se armó leyendo el código y las pruebas, no los documentos de planificación: «sin cita» no era «sin hacer» (de 66 RF sin cita, 64 estaban hechos, según un muestreo del código). Resultado: 129 RF hechos y 6 acotados; 93 RNF hechos, 3 acotados, 2 fuera del MVP y 4 pendientes (RNF-032 y RNF-035 se cierran en la entrega 4, RNF-077 y RNF-087 en las entregas 6, 8 y 10); 43 CU hechos, 5 acotados y 1 fuera del MVP; las 30 pantallas existen.
- **Siete decisiones de alcance** que los documentos dejaban abiertas o contradecían, cerradas por escrito el 2026-12-03 (sección 4 de `docs/15`): la visibilidad configurable del personal (RN-99, RF-011, RNF-020), el aviso de la primera respuesta vencida (RF-082) y las excepciones manuales de SLA (CU-031, que pasa a EVO-33) quedan **fuera del MVP**; el impacto y la urgencia (columnas que figuraban aquí como pendientes sin fase) también; la búsqueda por texto en categoría, técnico y grupo (RF-089) y el multidioma (RNF-079) quedan **acotados**; y el contexto de los logs (RNF-035) se completa en la entrega 4. Cada decisión dejó una «Nota de alcance» en el documento que la origina (`docs/04`, `05`, `06`, `07`, `09` y `11`).
- **La matriz se comprueba sola** (`tests/test_docs_coherence.py`, cinco tests): todo identificador definido en los documentos de requisitos tiene exactamente una fila, ninguna fila cita un identificador que no existe, cada estado es uno de los cuatro, cada prueba o archivo que cita existe en el repositorio, el resumen de cifras es el recuento real de las filas y las matrices por fase de `docs/12` también citan solo pruebas reales (50 comprobadas). Un requisito nuevo sin fila hace fallar la suite.
- **Un hueco real de pruebas:** RF-027 («un ticket de menor prioridad puede trabajarse mientras otro de mayor espera») no tenía ninguna prueba que lo defendiera. Se escribió (`test_a_lower_priority_ticket_can_be_worked_while_a_higher_one_waits`) y se comprobó con una mutación que falla si el motor de estados empezara a imponer un orden por prioridad.
- **Textos desfasados** que la lectura contra el código encontró y se corrigieron: la cabecera y las notas «llegará» de `docs/12` (decía que la siguiente fase era `v0.5.0`), el orden de los bloques de `docs/14` (el relato de `v0.9.0` aparecía antes que el de `v0.8.0`), una nota de `docs/11` que daba por futuras tarjetas del hub que existen desde `v0.8.0`, una cita a un módulo de tests que `v0.8.0` repartió por tema, y esta rama de trabajo.
- **Línea base medida** (la que compararán el resto de entregas): 5453 tests en 6 min 48 s con `-n 6` (5452 pasan y uno se salta, el de los permisos de POSIX en Windows; los más lentos son el recorrido de cada pantalla en el navegador, de 57 a 76 s por rol salvo el Solicitante, y las dos pruebas de migraciones, 55 s y 29 s; `v0.9.0` anotó unos 6 min, y el equipo no estaba en reposo mientras se medía); Ruff sin avisos; 41 066 líneas de Python en `src`, 62 627 en los tests, 95 plantillas, 1747 líneas de JavaScript y 5892 de CSS propios, 30 migraciones; cuatro funciones en 11–12 de complejidad (`cli/demo.py:register`, `seeds/demo_tickets/validation.py:_check_relation_steps`, `tickets/queries.py:listing_conditions` y `tickets/routes/states.py:change_ticket_state`, con el límite del proyecto en 12); los tests más largos son `test_ticket_resolution` (1988 líneas), `test_groups` (1569) y `test_ticket_relations` (1498). La escala no se volvió a medir porque no cambió código de la aplicación: valen las cifras del cierre de `v0.9.0` (mediana de 11 ms y p95 de 137 ms con unos 20 000 tickets); se medirá de nuevo en el cierre de la fase.
- **Tests:** 5453 (seis más: los cinco de la matriz y el de RF-027). Las 11 mutaciones de la entrega se detectan: diez sobre la documentación (entre ellas quitar una fila de la matriz, citar un identificador inventado, un estado desconocido, una prueba o un archivo que no existe, un resumen falso y una matriz de fase con una prueba inexistente) y una sobre el código (un orden por prioridad en el motor de estados, que hace fallar el test de RF-027).

## Datos de demostración (entrega 2 de `v1.0.0`)

Segunda entrega de la fase 10. **Sin migraciones ni dependencias nuevas.** Cambia lo que ve quien carga la demostración.

- **Dos personas del equipo de demostración cambiaron de nombre:** la analista contable de Finanzas (Solicitante) es ahora Lorena Torres (`lorena.torres`) y la jefa de soporte (Supervisora), Marcela Rojas (`marcela.rojas`). Los apellidos se conservaron: el orden alfabético que usan algunos tests no cambia. El Administrador de demostración para la instalación limpia y las capturas será Elliot Alderson (`elliot.alderson`; se eligió en la entrega 6, el primer nombre propuesto se descartó); `seed-demo` no crea Administradores (RN-151).
- **`seed-demo-tickets` crea las categorías y ubicaciones que necesita** (`create_missing_demo_catalogs`, `seeds/demo_tickets/catalogs.py`): `Redes`, `Hardware`, `Correo`, `Impresoras`, `Suc Lo Marcoleta` y `Suc Manuel Antonio Matta`, solo las que faltan por nombre (activas o no: una desactivada se respeta y se avisa), sin creador y con la auditoría `CATALOGO_CREADO` como acción del sistema. Se confirma, o se revierte, junto con los tickets. Informa `Categorías y ubicaciones creadas: N.`. Ya no hay un paso manual previo.
- **Revisión y equilibrio de la historia de los 108 tickets.** Una carga nueva los mostraba casi todos vencidos (81 de 98 activos, 70 «sin actividad reciente»): los viejos nunca se resolvían. Se dio historia completa (asignación, respuesta, solución y confirmación o cierre directo) a veinte de ellos, se terminó la de otros ocho y se acercó la fecha de creación a veintinueve. Resultado, a las 15:00 de un día laborable: 63 activos (34 Nuevo, 6 Asignado, 16 En progreso, 7 En espera), 13 Resueltos y 32 Cerrados; entre los activos, 27 vencidos, 24 dentro de plazo, 9 próximos y 3 pausados; «sin actividad reciente» baja a 15. Como el SLA corre en horas laborales, esas cifras varían con la hora de la carga. La carga alta de Valentina Pizarro (10 tickets activos) se conservó. El detalle del proceso y de los errores está en `docs/14`.
- **Tests:** 5458 (cinco más). Las seis mutaciones de la entrega se detectan. La suite completa: 5457 pasan y uno se salta, en 6 min 24 s.

## Permisos y seguridad (entrega 3 de `v1.0.0`)

Tercera entrega de la fase 10. **Sin migraciones ni dependencias nuevas.** Cambian la huella de la sesión (cada persona inicia sesión una vez más), los valores admitidos de `APP_ENV` y la duración del token CSRF.

- **La matriz de `docs/03` y las políticas del código se comparan en un test** (`tests/test_permission_matrix.py`): cada fila de la sección 5 es una política de rol (se compara cada ✅ y cada ❌ para los cuatro roles), unas rutas (se comparan con los roles de sus decoradores) o una regla que depende del objeto (se exige su módulo de pruebas). Una fila sin clasificar hace fallar la suite. Destapó que «Asignarse un ticket» figuraba también para el Supervisor y el Administrador: el código (solo un Técnico figura como técnico) era lo correcto y se corrigió el documento.
- **Cada ruta declara quién puede usarla** (`tests/test_route_roles.py`): `roles_required` deja los roles en `required_roles`, y toda ruta es pública, de cualquier persona con sesión, de un ticket (con su rol mínimo en una tabla; se comprueba con sesiones reales que un Técnico recibe 403 en las rutas de Supervisión y un Supervisor en las de «solo Técnico») o restringida por rol con los de su área. Una ruta nueva sin clasificar hace fallar el test.
- **La huella de la sesión no usa `X-Forwarded-For`** (`auth/session.py`, `session_identifier`): es un resumen de la IP de la conexión y el navegador. Flask-Login la tomaba de esa cabecera, que escribe cualquiera. El gancho (`_session_identifier_generator`) no es API pública, así que la versión de Flask-Login está fijada y un test falla si desaparece.
- **`APP_ENV` solo admite `development`, `testing` y `production`** (`security/startup.py`, `KNOWN_ENVIRONMENTS`): con un valor mal escrito («prod», «Production») se apagaban en silencio todas las guardas de producción. Sin la variable sigue valiendo `development`.
- **El token CSRF dura lo que la sesión** (`WTF_CSRF_TIME_LIMIT = None`, en `config.py`): con la hora por defecto, una pantalla de edición abierta más tiempo fallaba con un 400 al guardar. El secreto del token vive en la cookie firmada, así que el de otra sesión nunca sirve.
- **Documentado, no cambiado** (`docs/10`, sección 60): cerrar sesión no invalida una copia previa de la cookie hasta que caduque o cambie `token_version`; el servidor de Flask no está pensado para recibir tráfico de Internet. `.claude/` está en `.gitignore`.
- **Tests:** 5535 (77 más). Las 12 mutaciones de la entrega se detectan.

## Migraciones, logs y dependencias (entrega 4 de `v1.0.0`)

Cuarta entrega de la fase 10. **Sin migraciones nuevas.** Una dependencia de desarrollo actualizada (`playwright` 1.65.3). Cambia el formato de cada línea del log.

- **Cada migración se sube, se baja y se vuelve a subir por separado** (`test_each_migration_can_be_undone_and_redone_on_its_own`, 3,4 s las 30): el test anterior (todas arriba, todas abajo) no detecta una `downgrade` que olvide deshacer algo que otra migración anterior borra después. Se comprobó con una mutación que el nuevo la detecta y el antiguo no. Se niega a empezar si no está conectado al esquema desechable de `workdesk_test`.
- **Las dos migraciones de SLA que reescriben filas** (el umbral de aviso y las marcas de «ya avisado») tienen su prueba con datos (`test_the_sla_migrations_fill_in_the_periods_that_already_existed`); la de los tonos ya la tenía. Son las tres únicas que tocan datos existentes.
- **Bajar migraciones sirve en desarrollo, con una base vacía.** En una base con historial, bajar «add visibility to ticket history and drop event type check» falla a propósito (recrear el `CHECK` antiguo choca con los eventos posteriores): para deshacer una versión con datos están los respaldos.
- **El log lleva `req=` y `user=` en cada línea** (`logging_config.py`, RNF-035): un identificador de 12 caracteres generado al empezar la petición (nunca tomado de una cabecera) y el número de la cuenta, leído de la cookie sin consultar la base. Fuera de una petición valen `-`. Sin nombres, correos ni IP en cada línea. Una prueba comprueba que un fallo del servidor deja su traza en el archivo y nada técnico en la pantalla (RNF-032) y que ninguna contraseña, token CSRF, cookie, `SECRET_KEY` ni hash llega al log (`tests/test_log_context.py`).
- **Solo local, vigilado** (`tests/test_local_only.py`): el código de `src/workdesk` no importa ningún módulo de red y `requirements.txt` no trae un cliente de servicios externos. Ya no había ninguna URL remota en el código, las plantillas ni los estilos.
- **Dependencias:** `pip check` sin conflictos; `playwright` es el único pin directo desactualizado y se subió (los 38 tests de navegador pasan). Las dependencias transitivas no se fijan.
- **Un error mío al medir:** el primer script de prueba se conectó por error a `workdesk_dev` (importó la configuración antes de fijar `DATABASE_URL`). PostgreSQL deshizo la bajada entera al fallar y se verificó en solo lectura que la base quedó intacta; el script se rehízo con una comprobación previa del destino.
- **Tests:** 5548 (13 más). Las 10 mutaciones de la entrega se detectan.

## Código y pruebas (entrega 5 de `v1.0.0`)

Quinta entrega de la fase 10. **Sin migraciones ni dependencias nuevas.** Cambia la organización de los tests y dos funciones del seed; la aplicación se comporta igual.

- **Los tres módulos de tests más largos, partidos por tema** (`test_ticket_resolution`, `test_groups` y `test_ticket_relations`, casi 5000 líneas): doce módulos de 240 a 690 líneas (`test_ticket_resolve_and_close`, `test_ticket_confirmation_and_rejection`, `test_ticket_reopen`, `test_ticket_resolution_rules` y `_screens`, `test_groups_model_and_policies`, `_service` y `_screens`, `test_ticket_relations_rules`, `_service` y `_screens`, `test_ticket_duplicates`) y un módulo de ayudantes por original (`tests/resolution_helpers.py`, `group_helpers.py` y `relation_helpers.py`). Ninguna aserción cambió: se comprobó por AST (las 280 definiciones, iguales) y por los 312 identificadores de test, idénticos antes y después. Los fixtures compartidos se enlazan por nombre con una asignación (`tech = resolution_helpers.tech`), no con un `import`, para no apagar el `F811` de Ruff, que detecta dos tests con el mismo nombre.
- **`Catalogs.load`** (seed de demostración) pasó de 143 a 27 líneas, en siete piezas con nombre que conservan el orden de las comprobaciones y sus mensajes, y **`register` de `cli/demo.py`** se separó en una función por comando. Las otras tres funciones de complejidad 11 se leyeron y se dejaron: son lineales.
- **Código muerto:** de las 2079 definiciones de `src`, solo sobraba una constante (`INTEGER_MIN`). No hay `TODO` ni `FIXME`. El estado «Próximamente» del hub de administración no lo usa ninguna tarjeta, pero tiene su prueba y su lugar en el diseño: se dejó.
- **`scripts/measure_scale.py`:** repite con un comando las mediciones de rendimiento (`python scripts/measure_scale.py`, con `--tickets` y `--repeats`). Crea un esquema desechable en `workdesk_test` (con la protección de las pruebas; nunca toca `workdesk_dev`), carga la demostración, multiplica los tickets con SQL hasta 20 000 y recorre 24 pantallas con un usuario de cada rol. Con 20 088 tickets y 94 116 eventos: mediana de 80 ms, p95 de 484 ms, la más lenta 647 ms (reportes de un año) y como mucho 23 consultas por pantalla. Es la aplicación en el mismo proceso, sin red ni navegador. `tests/test_measure_scale.py` lo ejecuta con 300 tickets.
- **Tests:** 5550 (2 más). Para citar un módulo de los nuevos en `docs/15` basta su nombre sin extensión.

## Instalación limpia real (entrega 6 de `v1.0.0`)

Sexta entrega de la fase 10. **Sin migraciones ni dependencias nuevas.** Se siguió el README en un clon nuevo de GitHub, con un entorno virtual y una base nuevos, y se corrigió lo que fallaba o faltaba.

- **Funcionó de punta a punta:** clon 18 s, entorno 8 s, dependencias 33 s, migraciones y datos iniciales, la demostración (108 tickets, 11 artículos, avisos), el servidor con `/health` en `ok`, el planificador, un respaldo creado y verificado, el flujo principal en un navegador (crear, asignar, iniciar, resolver y confirmar, 4,3 s) y la suite completa dentro del clon: 5549 pasan y 1 se salta, en 7 min 11 s.
- **Tres correcciones:** en Git Bash la contraseña de `create-admin` y `seed-demo` no se oculta (el README manda usar PowerShell o CMD); la confirmación de la contraseña salía en inglés (ahora «Repite la contraseña», con un test); y el README prometía Python 3.11 o superior sin haberlo probado (dice 3.14). También avisa de que el primer `run-scheduler` sobre la demostración cierra los tickets Resueltos de más de 24 horas.
- **`scripts/check_main_flow.py`** repite el flujo principal contra cualquier instalación de demostración (`--base` y `--password`), con Playwright y el Edge del equipo. Crea un ticket de prueba.
- **El Administrador de demostración es Elliot Alderson** (`elliot.alderson`), el que se usará en las capturas.
- **Tests:** 5551 (uno más).

## Capturas (entrega 7 de `v1.0.0`)

Séptima entrega de la fase 10. **Sin migraciones ni dependencias nuevas.**

- **`scripts/capture_screenshots.py`** fotografía la aplicación con Playwright y el Edge del equipo, con la persona de cada rol, contra una instalación de demostración en marcha (`--base`, `--demo-password`, `--admin` y `--admin-password`), y después **presenta** cada pantalla en un marco de navegador o de teléfono sobre un fondo con los colores de la marca, más una portada con el escritorio y el celular. Sin animaciones: dos ejecuciones dan las mismas imágenes, byte a byte. Antes de guardar cada una se detiene si la pantalla muestra una ruta de carpetas, el nombre de usuario del sistema o un error del servidor.
- **Las 17 capturas** están en `docs/assets/screenshots/` (`01-portada.jpg` a `17-movil.jpg`): 2,7 MB en total, revisadas una por una, con momentos de uso (el modal «Resolver», el visor con la captura del error del ticket #64, las sugerencias al crear un ticket).
- **Una segunda versión de la imagen de portada,** `static/img/brand/workdesk-social-preview-v2.png`: la misma composición con el logotipo oficial y el dashboard real de la aplicación (con el nombre del autor) en la pantalla del portátil. La aprobó el autor; la original, `workdesk-social-preview.png`, se conserva sin cambios. El README la usa desde la entrega 8.
- **`tests/test_screenshots.py`** vigila que las cuentas del script existan en la demostración, que las defensas funcionen y que las imágenes sean reales, pesen poco (1 MB cada una, 3 MB en total) y estén numeradas sin huecos.
- **Tests:** 5561 (10 más).

## README (entrega 8 de `v1.0.0`)

Octava entrega de la fase 10. **Sin migraciones ni dependencias nuevas.**

- **El README, reescrito para quien llega por primera vez** (de 1949 a unas 380 líneas), por capas: qué es y para quién con la portada `workdesk-social-preview-v2.png`, un ticket de principio a fin, la galería de capturas, cómo está hecho (piezas y por qué, arquitectura y modelo de datos en Mermaid, decisiones, seguridad, rendimiento medido, calidad y errores reales encontrados), una instalación corta, los límites, el mapa de documentos, el autor y la licencia. El logotipo usa `<picture>`: la variante principal en el tema claro de GitHub y la inversa en el oscuro.
- **Tres documentos nuevos** con el resto del README antiguo, sin perder nada: `docs/16_instalacion_y_operacion.md` (instalación, configuración, operación y referencia técnica), `docs/17_calidad_y_pruebas.md` y `docs/18_guia_de_uso.md` (cada pantalla y el recorrido de prueba, actualizado a `v1.0.0`).
- **`test_docs_coherence`** exige ahora las variables de entorno, los comandos y las rutas en `docs/16` (y en `PROJECT_CONTEXT.md` y `.env.example`), y una prueba nueva impide enlaces rotos (archivos, imágenes y anclas) en el README y en `docs/16` a `docs/18`.
- **`LICENSE`** (MIT, Jonathan Castro).
- **`CLAUDE.md`, `AGENTS.md` y `.github/copilot-instructions.md` dejan de publicarse:** están en `.gitignore` y se retiran del índice de Git (siguen en el equipo del autor). Ningún documento ni prueba los cita.
- **Tests:** 5565 (cuatro más: la prueba de enlaces, una por documento).

## Próximo hito

```text
v1.0.0 — Estabilización y release del MVP
```

La fase 10 de `docs/12_roadmap.md` (sección 23): no agrega funcionalidades grandes. Corrige, amplía pruebas, revisa permisos, seguridad, migraciones y logs, comprueba una instalación limpia siguiendo el README, agrega capturas y publica la versión. Su criterio de salida es que alguien que clone el repositorio pueda instalarlo, configurarlo, cargar los datos de demostración y usar el flujo principal sin ayuda. Va en diez entregas (las ocho primeras, hechas: la revisión previa y la matriz de trazabilidad, los datos de demostración, los permisos y la seguridad, las migraciones, los logs y las dependencias, el código y las pruebas, la instalación limpia real, las capturas y el README; la lista completa está en `docs/12`, fase 10).

Lo que `v0.9.0` deja para después, con su destino, está en `docs/12_roadmap.md` (fase 9, «Cierre de la fase»): el tema oscuro (preparado, después del MVP), la vista previa de PDF, y las menciones, respuestas predefinidas y registro de horas (EVO-35 a EVO-37).

Las columnas de impacto y urgencia de `tickets`, que figuraban aquí como pendientes sin fase, quedaron **fuera del MVP** por decisión escrita (ver `docs/15_trazabilidad_del_mvp.md`, decisión 3).

---

# 4. Stack tecnológico actual

## Backend

- Python
- Flask
- Flask-SQLAlchemy
- SQLAlchemy
- Flask-Migrate
- Alembic
- PostgreSQL
- psycopg
- Flask-Login
- Flask-WTF / CSRFProtect
- argon2-cffi
- python-dotenv
- tzdata (base de zonas horarias para `zoneinfo`; Windows no trae la suya)
- openpyxl (exportación a XLSX, en modo de solo escritura; desde `v0.8.0`)

## Frontend

- HTML5
- CSS3
- JavaScript
- Jinja2

Bootstrap 5.3.8 y Bootstrap Icons 1.13.1 están integrados y se sirven **localmente** (sin CDN) desde `static/vendor/`, sin modificar y con su licencia MIT. `static/vendor/README.md` documenta versiones, origen y huellas SHA-256, y `.gitattributes` evita que Git altere sus saltos de línea. Las pantallas con el layout principal (administración, usuarios y dashboard) usan Bootstrap con la paleta del Design System (`static/css/theme.css`). El Login, el cambio de contraseña y las páginas de error mantienen su CSS propio (`auth.css`, `errors.css`) y no cargan Bootstrap. Las cuatro clases de página heredan la cabecera común de `templates/layouts/base.html`, todo el JavaScript propio se carga como módulo y los estáticos llevan en su URL la huella de su contenido (`static_assets.py`).

Convención de rutas: las rutas internas se escriben en inglés (`/login`, `/dashboard`, `/users`, etc.) y la interfaz de usuario permanece en español.

## Desarrollo y calidad

- Git
- GitHub
- VS Code
- pytest (con `pytest-xdist`)
- Playwright (pruebas en un navegador de verdad, con el Edge del equipo)
- Ruff

---

# 5. Arquitectura

WorkDesk utiliza:

```text
Monolito modular
```

La aplicación se mantiene dentro de un único proyecto Flask y utiliza PostgreSQL como base de datos.

No utiliza microservicios.

## Application Factory

La aplicación utiliza:

```python
create_app()
```

La Application Factory es responsable de:

- crear la aplicación Flask;
- cargar configuración;
- validar configuración obligatoria;
- inicializar extensiones;
- configurar autenticación;
- configurar logging;
- registrar comandos CLI;
- registrar manejadores de errores;
- registrar Blueprints;
- devolver la aplicación lista para ejecución.

## Principio arquitectónico

La arquitectura debe crecer de forma proporcional al producto.

No deben crearse anticipadamente:

- capas vacías;
- services innecesarios;
- repositories genéricos;
- módulos sin uso;
- abstracciones sin una necesidad real;
- nuevas dependencias únicamente por preferencia técnica.

## Ejecución local de forma permanente

WorkDesk es una aplicación **100 % local o de intranet**, por decisión del proyecto (2026-11-15): no depende de Internet ni de servicios externos (correo, SMS, mensajería, nube, autenticación externa o APIs de terceros) y sus notificaciones son siempre internas. Se ejecuta en un equipo local o en un servidor propio de la organización. Detalle y consecuencias en `docs/13_evolucion_post_mvp.md` (principio P1).

La documentación arquitectónica puede describir una estructura objetivo más amplia que la estructura actual.

Eso no obliga a implementarla completa desde el comienzo.

---

# 6. Estructura actual relevante

```text
WorkDesk/
├── docs/
├── instance/
│   ├── backups/
│   ├── logs/
│   └── uploads/
├── migrations/
│   └── versions/
├── src/
│   └── workdesk/
│       ├── account/
│       ├── admin/
│       ├── audit/
│       ├── auth/
│       ├── backups/
│       ├── catalogs/
│       ├── cli/
│       ├── dashboard/
│       ├── groups/
│       ├── knowledge/
│       ├── main/
│       ├── models/
│       ├── notifications/
│       ├── reassignment/
│       ├── reports/
│       ├── security/
│       ├── seeds/
│       ├── sla/
│       ├── tickets/
│       │   └── routes/
│       ├── users/
│       ├── workload/
│       ├── static/
│       │   ├── css/
│       │   ├── img/
│       │   │   └── brand/
│       │   │       ├── apple-touch-icon.png
│       │   │       ├── favicon-32x32.png
│       │   │       ├── favicon.ico
│       │   │       ├── favicon.svg
│       │   │       ├── icon-192x192.png
│       │   │       ├── icon-512x512.png
│       │   │       ├── icon-maskable-512x512.png
│       │   │       ├── workdesk-login-brand-inverse.svg
│       │   │       ├── workdesk-login-brand.svg
│       │   │       ├── workdesk-logo-inverse.svg
│       │   │       ├── workdesk-logo.svg
│       │   │       ├── workdesk-mark-inverse.svg
│       │   │       ├── workdesk-mark.svg
│       │   │       ├── workdesk-social-preview.png
│       │   │       └── workdesk-social-preview-v2.png
│       │   ├── js/
│       │   └── vendor/
│       ├── system/
│       ├── templates/
│       │   ├── account/
│       │   ├── admin/
│       │   ├── auth/
│       │   ├── catalogs/
│       │   ├── errors/
│       │   ├── groups/
│       │   ├── layouts/
│       │   ├── main/
│       │   ├── notifications/
│       │   ├── reports/
│       │   ├── sla/
│       │   ├── tickets/
│       │   └── users/
│       ├── __init__.py
│       ├── cleaning.py
│       ├── config.py
│       ├── database.py
│       ├── errors.py
│       ├── extensions.py
│       ├── formatting.py
│       ├── logging_config.py
│       ├── navigation.py
│       ├── query_params.py
│       ├── responses.py
│       ├── scheduler.py
│       ├── search.py
│       ├── settings.py
│       ├── static_assets.py
│       ├── status_filter.py
│       └── worktime.py
├── tests/
│   ├── conftest.py            # fixtures: app, client, make_user, instantáneas de datos de demostración
│   ├── database.py            # protección de workdesk_test, esquemas por proceso, limpieza e instantáneas
│   ├── areas.py               # qué módulo de tests pertenece a qué área (marcadores de pytest)
│   ├── demo_data.py           # los 108 tickets de demostración compartidos por los tests
│   ├── seed_helpers.py, sla_helpers.py, ticket_helpers.py   # ayudantes compartidos
│   ├── resolution_helpers.py, group_helpers.py, relation_helpers.py   # ayudantes de los módulos partidos por tema
│   ├── test_browser.py        # WorkDesk en un navegador de verdad (Playwright y el Edge del equipo)
│   └── test_*.py              # un módulo por tema (autenticación, tickets, SLA, notificaciones, seeds...)
│
├── .env.example
├── .gitattributes
├── .gitignore
├── LICENSE
├── PROJECT_CONTEXT.md
├── README.md
├── scripts/
│   ├── measure_scale.py      # mide el rendimiento con muchos datos (esquema desechable de workdesk_test)
│   ├── check_main_flow.py    # recorre el flujo principal en un navegador contra una instalación de demostración
│   └── capture_screenshots.py   # genera las capturas de docs/assets/screenshots/
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
└── ruff.toml
```

No deben versionarse:

- `.env`;
- `.venv/`;
- `instance/`;
- logs;
- caches;
- archivos temporales;
- credenciales.

---

# 7. Configuración

La configuración utiliza variables de entorno cargadas mediante `python-dotenv`.

Los 17 parámetros numéricos (sesión, autenticación, comentarios, reapertura, cierre automático, bloqueo de edición, planificador, carga de trabajo, adjuntos y duplicados) y los 3 interruptores (SLA, cierre automático y ubicación obligatoria) se definen una sola vez en `src/workdesk/settings.py` (nombre, clave de la tabla `configuracion`, valor por defecto y rango) y `create_app` los valida todos al iniciar. Las variables de entorno son su valor inicial: rigen mientras el Administrador no elija otro valor en la tabla `configuracion` (`v0.7.0`, entrega 2), y el código siempre lee con `value_of` (ver «Configuración administrable»).

Variables principales:

```text
APP_ENV
APP_TIMEZONE
SECRET_KEY
DATABASE_URL
TEST_DATABASE_URL
DATABASE_POOL_SIZE
DATABASE_MAX_OVERFLOW
DATABASE_POOL_TIMEOUT_SECONDS
DATABASE_POOL_RECYCLE_SECONDS
DATABASE_STATEMENT_TIMEOUT_SECONDS
DATABASE_LOCK_TIMEOUT_SECONDS
DATABASE_IDLE_TRANSACTION_TIMEOUT_SECONDS
LOGIN_MAX_FAILED_ATTEMPTS
LOGIN_LOCK_MINUTES
LOGIN_MAX_FAILED_PER_IP
PASSWORD_MIN_LENGTH
SESSION_COOKIE_SECURE
SESSION_IDLE_MINUTES
SESSION_MAX_HOURS
COMMENT_EDIT_WINDOW_MINUTES
REOPEN_WINDOW_DAYS
AUTO_CLOSE_HOURS
AUTO_CLOSE_ENABLED
SLA_ENABLED
LOCATION_REQUIRED
RETENTION_NOTIFICATIONS_ENABLED
RETENTION_NOTIFICATIONS_DAYS
RETENTION_AUTH_EVENTS_ENABLED
RETENTION_AUTH_EVENTS_DAYS
RETENTION_DELETED_FILES_ENABLED
RETENTION_DELETED_FILES_DAYS
RETENTION_BACKUPS_ENABLED
RETENTION_BACKUPS_KEEP
DUPLICATE_WINDOW_DAYS
DUPLICATE_MIN_WORDS
SCHEDULER_INTERVAL_SECONDS
WORKLOAD_HIGH_ACTIVE_TICKETS
INACTIVE_TICKET_DAYS
EDIT_LOCK_TTL_SECONDS
EDIT_LOCK_HEARTBEAT_SECONDS
UPLOAD_MAX_BYTES
UPLOAD_MAX_FILES_PER_TICKET
UPLOADS_DIR
BACKUPS_DIR
PG_BIN_DIR
SCHEDULER_HEARTBEAT_FILE
LOG_DIR
LOG_LEVEL
LOG_MAX_BYTES
LOG_BACKUP_COUNT
```

Valores normales de desarrollo:

```text
APP_ENV=development
APP_TIMEZONE=America/Santiago
LOGIN_MAX_FAILED_ATTEMPTS=5
LOGIN_LOCK_MINUTES=15
LOGIN_MAX_FAILED_PER_IP=20
PASSWORD_MIN_LENGTH=12
SESSION_COOKIE_SECURE=false
SESSION_IDLE_MINUTES=30
SESSION_MAX_HOURS=8
COMMENT_EDIT_WINDOW_MINUTES=30
REOPEN_WINDOW_DAYS=30
AUTO_CLOSE_HOURS=24
AUTO_CLOSE_ENABLED=true
SLA_ENABLED=true
LOCATION_REQUIRED=false
DUPLICATE_WINDOW_DAYS=30
DUPLICATE_MIN_WORDS=2
SCHEDULER_INTERVAL_SECONDS=60
WORKLOAD_HIGH_ACTIVE_TICKETS=10
INACTIVE_TICKET_DAYS=7
EDIT_LOCK_TTL_SECONDS=120
EDIT_LOCK_HEARTBEAT_SECONDS=45
UPLOAD_MAX_BYTES=10485760
UPLOAD_MAX_FILES_PER_TICKET=20
LOG_LEVEL=DEBUG
LOG_MAX_BYTES=5242880
LOG_BACKUP_COUNT=5
```

Los secretos reales permanecen fuera del repositorio.

---

# 8. Base de datos

## Motor

```text
PostgreSQL
```

## Bases locales

```text
workdesk_dev
workdesk_test
```

`workdesk_dev` se utiliza para desarrollo normal.

`workdesk_test` se utiliza exclusivamente para testing automatizado.

## Rol local de aplicación

```text
workdesk_app
```

Las credenciales reales no deben quedar documentadas ni versionadas.

---

# 9. Migraciones

Existen actualmente treinta migraciones:

```text
create_roles_table
create_users_table
create_admin_audit_log_table
add_must_change_password_flag_to_users
create_ticket_catalogs_tables
create_tickets_tables
add_unique_name_indexes_to_priorities_and_locations
add_visibility_to_ticket_history_and_drop_event_type_check
create_wait_reasons_table_and_history_wait_reason
create_state_transitions_table
create_groups_tables
create_ticket_technicians_table_and_ticket_group
create_comments_table
create_attachments_table
create_validations_table
create_ticket_relations_tables
create_ticket_edit_locks_table
create_work_calendar_tables
create_sla_policies_table
create_sla_periods_table
create_notifications_table
add_warning_threshold_to_sla_periods
add_sla_notice_marks_to_sla_periods
add_history_date_index
create_configuration_table
create_knowledge_base_tables
add_lock_revoker_to_ticket_edit_locks
create_auth_events_table
add_file_purge_date_to_attachments
replace_state_and_priority_colors_with_tones
```

Alembic no detecta las secuencias de PostgreSQL: `create_tickets_tables` crea a mano `tickets_public_id_seq` (identificador público de los tickets) antes de la tabla que la usa, y la elimina en el `downgrade`. Cualquier migración autogenerada que dependa de una secuencia nueva debe completarse igual.

La revisión técnica final de `v0.1.0` confirmó:

```text
db current → head
db heads   → mismo head
db check   → sin operaciones pendientes
```

## Regla de evolución de esquema

Los cambios de esquema deben seguir:

```text
modelo
→ migración
→ revisión
→ aplicación
→ tests
```

No utilizar `db.create_all()` como mecanismo normal para evolucionar la base de datos.

No modificar migraciones históricas ya aplicadas salvo que exista un problema confirmado que realmente lo justifique.

---

# 10. Roles

Existe el modelo `Role`.

Roles estructurales:

```text
SOLICITANTE
TECNICO
SUPERVISOR
ADMINISTRADOR
```

Los roles se cargan mediante un seed idempotente:

```bash
python -m flask --app src.workdesk seed-roles
```

---

# 11. Usuarios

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

## Auditoría administrativa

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

## Gestión de usuarios (Administrador)

Módulo `src/workdesk/users/` (blueprint `users`, prefijo `/users`), accesible solo para el rol Administrador mediante `roles_required`.

- **Listado** (`GET /users`): búsqueda por nombre, apellido, nombre completo, usuario o correo (sin distinguir mayúsculas; `%`, `_` y `\` se buscan literalmente); filtros por rol y estado; orden por apellido y nombre; paginación de 20 en PostgreSQL. El rol se carga con el mismo JOIN del filtro (`contains_eager`), sin una consulta por fila. Los filtros y páginas inválidos se ignoran.
- **Creación** (`GET, POST /users/new`): formulario Flask-WTF con CSRF. `users/service.py` concentra las reglas (`create_user`): normaliza username y correo a minúsculas, comprueba rol existente y unicidad, aplica la política de contraseñas, crea el usuario activo y con el cambio de contraseña pendiente, y audita `USUARIO_CREADO`. No hace commit.
- **Carreras de unicidad:** si dos altas pasan la comprobación a la vez, gana la restricción UNIQUE; un savepoint (`begin_nested`) deshace solo ese intento y se informa como duplicado.
- **Contraseña temporal:** se genera automáticamente (por defecto) o la escribe el Administrador. La generada se muestra una sola vez en la propia respuesta del POST (no se redirige): no se guarda en la sesión (cookie firmada pero legible), en la base de datos ni en la auditoría, y la respuesta lleva `Cache-Control: no-store`.
- **Reglas de datos:** formato del username y del correo en `docs/06` (RN-148). El username no se puede cambiar después de crearlo.
- **Formularios:** el rol y el modo de contraseña se validan en el formulario sin usar `SelectField` ni `RadioField` de WTForms (sus opciones como tuplas están obsoletas en WTForms 3.3); las opciones se pasan como atributo (`role_choices`).
- **Presentación:** las pantallas usan `templates/layouts/app.html` (ver "Layout y navegación") y los macros `templates/_form_macros.html` y `templates/_ui_macros.html`.
- Las plantillas consultan la política `can_manage_users` (disponible vía `context_processor`) solo para decidir qué enlaces mostrar; la autorización real se aplica en las rutas.

### Administración de usuarios existentes (paso 4.4)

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

# 11 bis. Catálogos de tickets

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

## Administración de catálogos (entrega 3 de `v0.3.0`)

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

# 11 ter. Modelo de tickets

Modelos en `models/ticket.py`, `models/ticket_requester.py`, `models/ticket_technician.py` y `models/ticket_history.py`, con el servicio en `src/workdesk/tickets/service.py`. La creación, un detalle de solo lectura y el listado están descritos más abajo ("Creación y detalle de tickets" y "Listado de tickets"); la edición está en "Edición de tickets" y los cambios de estado en "Estados y transiciones".

## Ticket (`tickets`)

Entidad central. Campos principales: `public_id`, `titulo` (máximo 200 caracteres), `descripcion`, `creado_por_usuario_id` (creador original, no cambia), `categoria_id`, `prioridad_id`, `estado_id`, `ubicacion_id` (opcional), `resolucion`, las fechas y usuarios de modificación, resolución y cierre, `motivo_cierre_id`, `cerrado_automaticamente`, `version` (control optimista, inicia en 1) y `activo` (desactivación lógica excepcional, no equivale a un ticket cerrado).

- **`public_id`:** lo genera la secuencia de PostgreSQL `tickets_public_id_seq` (segura ante concurrencia), se guarda como texto y la interfaz lo mostrará como `#N`. Para ordenar por antigüedad se usa `id` o las fechas, no `public_id`.
- **Restricciones:** `version >= 1`; `fecha_cierre` y `motivo_cierre_id` van siempre juntos o ambos vacíos; un cierre automático no tiene usuario que cierra. Que un ticket en estado `CERRADO` tenga fecha y motivo de cierre no puede expresarse en la base (depende del código del estado en otra tabla): lo aplica el servicio de cierre de `tickets/lifecycle.py` (ver "Resolución, validación, cierre y reapertura").
- **Grupo (`grupo_id`, opcional, FK a `grupos`):** lo fijan el Supervisor y el Administrador (ver "Asignación"). **Aún sin** impacto ni urgencia: sus catálogos llegan en fases posteriores, y las columnas se añadirán entonces.
- Índices por estado, prioridad, categoría, ubicación, fecha de creación, fecha de cierre y creador; todas las claves foráneas son `ON DELETE RESTRICT`.

## Solicitantes (`tickets_solicitantes`)

Relación N:M temporal: un ticket tiene 0..N solicitantes y el creador no se convierte en solicitante por sí mismo. La participación vigente es la que no tiene `fecha_retiro`; al retirar a alguien el registro se conserva. Un índice único parcial impide que una persona figure dos veces como solicitante vigente del mismo ticket (puede volver a asociarse después de ser retirada). `Ticket.solicitantes_vigentes` devuelve las vigentes. Cómo se agregan y retiran después de crear el ticket está en "Solicitantes del ticket".

## Historial (`historial_ticket`)

Registro cronológico **append-only**: el ORM rechaza actualizar o eliminar eventos (`TicketHistoryImmutableError`), igual que la auditoría administrativa. El actor es un usuario o el sistema (`actor_usuario_id` NULL, sin usuario ficticio) y hay una restricción de coherencia entre ambos. El vocabulario de eventos (`TicketEvent`) contiene hoy `TICKET_CREADO`, `TICKET_MODIFICADO`, `CATEGORIA_CAMBIADA`, `PRIORIDAD_CAMBIADA`, `ESTADO_CAMBIADO`, `TECNICO_ASIGNADO`, `TECNICO_DESASIGNADO`, `GRUPO_CAMBIADO`, `TICKET_ESCALADO`, `SOLICITANTE_AGREGADO`, `SOLICITANTE_RETIRADO`, `COMENTARIO_AGREGADO`, `COMENTARIO_EDITADO`, `COMENTARIO_ELIMINADO`, `ARCHIVO_ADJUNTADO`, `ARCHIVO_ELIMINADO`, `TICKET_RESUELTO`, `VALIDACION_ACEPTADA`, `VALIDACION_RECHAZADA`, `TICKET_CERRADO`, `TICKET_REABIERTO`, `RELACION_AGREGADA`, `RELACION_ELIMINADA` y `SLA_VENCIDO` (interno, lo registra el planificador). Los datos variables van en `valor_anterior`, `valor_nuevo` y `contexto` (JSONB); el motivo de un cambio de prioridad va en `contexto`. La columna opcional `motivo_espera_id` (FK a `motivos_espera`, `ON DELETE RESTRICT`) guarda el motivo del catálogo cuando el evento es la entrada a `En espera`; `record_ticket_event(..., wait_reason=)` la rellena. Lo rellena `change_state` al poner un ticket en espera.

**Vocabulario solo en la aplicación (`v0.4.0`, entrega 1).** La base de datos ya no restringe `tipo_evento` (se eliminó el CHECK `ck_historial_ticket_tipo_evento`; los de actor se conservan): `record_ticket_event` convierte el evento con `TicketEvent(...)` y rechaza con `ValueError` cualquiera que no pertenezca al vocabulario, igual que `AuditAction` en la auditoría administrativa. Añadir un evento es añadirlo al enum, a `TICKET_EVENT_LABELS` y a `DEFAULT_EVENT_VISIBILITY`, y escribir su descriptor en `tickets/history.py` (un test comprueba que no falte ninguno), sin migración.

**Visibilidad por evento.** Cada fila lleva `visibilidad` (`PUBLICO` o `INTERNO`, NOT NULL, por defecto `PUBLICO`, con CHECK `ck_historial_ticket_visibilidad`). El servicio la fija al registrar el evento: `record_ticket_event(..., visibility=)` y, si se omite, el valor de `DEFAULT_EVENT_VISIBILITY`, que obliga a decidir la visibilidad de cada evento nuevo (un test comprueba que el mapa cubre todo el vocabulario). `INTERNO` significa que solo lo ve el personal.
- **El filtro lo aplica la consulta, nunca la plantilla:** `visible_history_condition(user)` (`tickets/service.py`) devuelve la condición SQL (personal: todo; Solicitante: solo `PUBLICO`; anónimo, inactivo o sin rol: nada) y `list_ticket_history(ticket, viewer)` la usa. `viewer` es obligatorio a propósito. Cualquier conteo futuro debe salir de una consulta que use la misma condición. Como `visible_tickets_condition`, no comprueba el acceso al ticket: antes hay que aplicar `can_view_ticket`.
- La política `can_view_internal_activity(user)` (`security/authorization.py`) dice quién ve lo interno (hoy el personal) y la condición SQL se apoya en ella; un test comprueba que ambas coinciden para los cuatro roles.
- Los cuatro eventos actuales quedan `PUBLICO`, como ya los veía el Solicitante (el motivo de un cambio de prioridad sigue ocultándose en la ruta del detalle). La ola 5 de `docs/13` reutilizará el mismo mecanismo.

## Servicio (`tickets/service.py`)

- `create_ticket(...)`: crea el ticket en estado `NUEVO` y registra `TICKET_CREADO`. Exige título y descripción, que el actor esté activo, que categoría, prioridad y ubicación existan y estén activas, y que los solicitantes sean usuarios activos con rol Solicitante (sin duplicados). Lanza `TicketRuleError` sin dejar nada pendiente. **No hace commit.**
- `record_ticket_event(...)`: añade un evento al historial en la sesión actual, sin commit; lo usan la edición y todo el ciclo de vida.
- Quién puede crear tickets a nombre de otras personas lo decide la capa de rutas, no el servicio.
- La descripción admite hasta 2000 caracteres (`MAX_DESCRIPTION_LENGTH`, en `models/ticket.py`) y el título hasta 200; los comprueba el servicio y también el formulario.
- Consultas para las pantallas: `get_ticket_by_public_id` (carga de una vez estado, prioridad, categoría, ubicación, creador y solicitantes, sin una consulta por cada uno; no comprueba permisos), `list_ticket_history`, `list_requester_candidates` (usuarios activos con rol Solicitante, por apellido y nombre) y `categories_for_selection` (categorías activas con `Sin clasificar` siempre al final).

## Creación y detalle de tickets (entrega 4 de `v0.3.0`)

Módulo `src/workdesk/tickets/` (blueprint `tickets`, prefijo `/tickets`): `routes/` (un módulo por área: `listing`, `creation`, `detail`, `editing`, `states`, `assignment`, `requesters`, `comments`, `attachments` y `relations`, más `common.py`), `forms.py` y `service.py`. Reglas completas en `docs/06` (RN-153).

**Políticas** (`security/authorization.py`, usadas por las rutas; las plantillas no autorizan nada):

- `can_create_ticket(user)`: los cuatro roles activos.
- `can_choose_requesters(user)`: Técnico, Supervisor y Administrador (`STAFF_ROLES`). El Solicitante no elige solicitantes.
- `can_view_ticket(user, ticket)`: el personal ve todos; el Solicitante ve los que creó y aquellos donde es solicitante vigente (sin `fecha_retiro`). Un solicitante retirado deja de verlos, pero el creador original no deja de serlo. En la entrega 5 el listado necesitará este mismo criterio como condición SQL; deben mantenerse en sincronía.

**Creación** (`GET, POST /tickets/new`, opción "Crear ticket" del menú, para todos los roles):

- Formulario con tres secciones numeradas (docs/11, UI-004): título y descripción (con contador de caracteres); categoría, prioridad y ubicación; y, solo para el personal, los solicitantes. Desde `v0.7.0` (entrega 8) el formulario también admite adjuntos (ver «Adjuntos al crear y liberación de bloqueos»).
- Las opciones salen de la base de datos y solo se ofrecen valores **activos**. La categoría es obligatoria, empieza sin elegir y `Sin clasificar` va siempre al final. La prioridad viene preseleccionada en `Media` si está activa, pero solo al abrir el formulario: un envío sin prioridad se rechaza.
- **Solicitantes:** si crea un Solicitante, es siempre su propio solicitante y cualquier valor enviado se ignora (un envío manipulado no puede registrar a otras personas). El personal marca 0..N en una lista de casillas con buscador (mejora progresiva); los ids se validan contra los usuarios activos con rol Solicitante. Un ticket sin solicitantes es válido.
- `TicketForm` valida con las opciones recibidas como atributos, sin `SelectField` (igual que el rol en `users/forms.py`). Los saltos de línea de la descripción se normalizan a uno solo para que el límite coincida con el contador. `IntegerListField` recoge las casillas.
- Tras crear, la ruta confirma (commit) y redirige al detalle con el aviso "Ticket #N creado correctamente.". Si el servicio rechaza algo (por ejemplo, un valor desactivado mientras se rellenaba el formulario), se muestra el mensaje y no se guarda nada.

**Detalle** (`GET /tickets/<public_id>`): solo lectura. Cabecera con número, título, estado y prioridad; tarjeta de descripción (conserva los saltos de línea y escapa el HTML); resumen (estado, prioridad, categoría, ubicación y fecha); y un historial simple (evento, fecha y persona). El personal ve además "Creado por" y los solicitantes vigentes ("Sin solicitante" si no hay); el Solicitante no (docs/11, UI-005).

- **Un ticket inexistente, con un identificador que no es un número o al que el usuario no tiene acceso responde 404 en todos los casos.** Los números son correlativos y con un 403 cualquiera podría descubrir cuáles existen.
- El detalle muestra la ruta de navegación "Tickets / #N" (o "Mis tickets / #N") y cuenta como parte de la opción "Tickets" del menú, no de "Crear ticket".

**Fechas en hora local:** el filtro de plantilla `local_datetime` (`src/workdesk/formatting.py`) convierte las fechas (guardadas con zona horaria) a `APP_TIMEZONE` con el formato `dd-mm-aaaa hh:mm` (docs/10, sección 79). Si la zona configurada no existe, muestra UTC. `start_of_local_day` da el primer instante de un día local, para filtrar por fechas, y `app_zone()` devuelve la zona horaria de la aplicación (también la usa `seed-demo-tickets`). Requiere el paquete `tzdata` en Windows.

**Presentación:** macros nuevos en `_form_macros.html` (`checkbox_list_field`, y `textarea_field` ahora admite `required` y `counter`) y en `_ui_macros.html` (`state_badge`, `priority_badge`, con el tono guardado de cada uno; ver «Color de los estados»); scripts `static/js/common/char-counter.js` y `checklist-filter.js`, ambos mejoras progresivas.

## Listado de tickets (entrega 5 de `v0.3.0`)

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

## Filtros de asignación del listado (entrega 3 de `v0.6.0`)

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

## Dashboard del Solicitante (entrega 4 de `v0.6.0`)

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

## Carga de trabajo (consultas) (entrega 5 de `v0.6.0`)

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

## Carga de trabajo (pantalla) (entrega 6 de `v0.6.0`)

Blueprint `workload` (`/workload`, `src/workdesk/workload/routes.py`), registrado en `create_app()`. **Solo `STAFF_ROLES`** (`roles_required`: 403 al Solicitante, login al anónimo) y la entrada «Carga de trabajo» del menú (`navigation.py`) solo la ven Técnico, Supervisor y Administrador. Plantilla `workload/index.html` y hoja `static/css/workload.css` (solo tokens `--wd-*`). Los datos vienen de `workload_overview` (ver «Carga de trabajo (consultas)»). Sin migraciones.

- **Cuatro tarjetas** (`kpi_card`): *Tickets activos* (con «N asignados · M sin asignar»), *Sin asignar*, *Críticos* y *SLA en riesgo* (con vencidos y próximos). Cada una enlaza con el listado que la explica.
- **Carga por técnico:** activos, en progreso, en espera, críticos y SLA en riesgo (con los vencidos entre paréntesis), todo con enlace al listado cuando no es cero, y una barra de distribución por prioridad. La barra es **comparativa** (su largo es relativo al técnico con más tickets activos, no una capacidad) y tiene texto equivalente (`aria-label`); los colores son tokens. Insignias «Inactivo» y «Carga alta» (con texto y una nota que dice que no impide asignar).
- **Carga por grupo:** activos, sin asignar, críticos y SLA en riesgo; «Sin grupo» no enlaza (el listado no filtra por «sin grupo»).
- **Un ticket con varios técnicos** cuenta en cada uno: una nota sobre la tabla explica que la suma puede superar al total.
- **Filtros** (por URL, valores inválidos ignorados): `grupo`, `prioridad` y `estado` (solo los activos) restringen qué se cuenta y **se conservan en los enlaces** al listado, así que cada cifra sigue siendo el total de su listado; `tecnico`, `q` (nombre, apellido o usuario) y `orden` (`activos`, `criticos`, `riesgo`, `nombre`) solo afectan a la tabla por técnico, no a los indicadores del equipo.
- **Tests:** `tests/test_workload_screen.py` (área `dashboards`) lee los enlaces de la propia página, los vuelve a resolver con los filtros del listado y exige que su total sea la cifra mostrada, también con filtros. Las pantallas se añadieron a `test_pages_smoke`, `test_layout` y `test_route_authorization`.
- **Reasignación:** el Supervisor y el Administrador ven el botón «Ir a reasignación» y un enlace «Reasignar» junto a cada técnico con tickets activos (ver «Reasignación masiva (pantallas)»).

## Dashboard operacional del personal (entrega 7 de `v0.6.0`)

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

## Reasignación masiva (servicio) (entrega 8 de `v0.6.0`)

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

## Reasignación masiva (pantallas) (entrega 9 de `v0.6.0`)

Blueprint `reassignment` (`/reassign`, `src/workdesk/reassignment/routes.py`), registrado en `create_app()`. **Solo Supervisor y Administrador** (`roles_required`: 403 al Técnico y al Solicitante, también en los POST) y la entrada «Reasignación» del menú solo la ven ellos. Plantillas `reassignment/select.html`, `review.html` y `result.html`; un script de mejora progresiva (`static/js/reassignment/select-all.js`: la casilla de la cabecera marca o desmarca todos). Todo funciona sin JavaScript. Sin migraciones. Diseño en `docs/11` (UI-007).

Tres pasos, sin modales; el servicio es el de «Reasignación masiva (servicio)»:

- **`GET /reassign`:** elegir el técnico de origen (los técnicos activos y los desactivados con trabajo, con su carga: `workload_overview`; parámetro `origen`), ver sus tickets en trabajo (ni `Resuelto` ni `Cerrado`; hasta 500, con aviso si hay más) con filtros por prioridad, estado y grupo (GET), todos marcados, elegir los destinos (los técnicos activos menos el origen, con su carga actual como dato informativo, nunca como límite) y escribir el motivo (obligatorio, hasta 500).
- **`POST /reassign/review`:** valida todo a la vez (al menos un ticket y un destino, destinos activos de la lista, motivo) y, si algo falla, vuelve a mostrar el primer paso con los mensajes y la selección. Descarta los tickets que el origen ya no atiende o que ya no están en trabajo (con aviso) y, con el resto, calcula el reparto con `distribute` (por turnos, en orden de id). Muestra el resumen —origen, motivo, cuántos recibe cada técnico, con cuántos quedaría y el destino de cada ticket—. **No cambia nada.**
- **`POST /reassign/confirm`:** el resumen lleva el reparto en campos ocultos (`movimientos`, «ticket:destino») y **el servidor no confía en ellos**: `reassign_tickets` vuelve a comprobar el permiso, los destinos y cada ticket (un ticket de otro técnico, cerrado o ya movido se omite con su motivo). Un campo mal formado, sin motivo o con un destino que no es un Técnico activo no ejecuta nada y vuelve al principio con el error. Hace commit y muestra el resultado: los reasignados y los omitidos con su motivo. Un doble envío no duplica nada (el segundo omite todo: «ya no está asignado»).
- **Carga de trabajo:** el botón «Ir a reasignación» (y «Reasignar» junto a cada técnico con tickets activos) solo aparece a quien puede usar la pantalla (`can_manage_assignments`).
- **Tests:** `tests/test_reassignment_screen.py` (38, área `tickets`), con la red de seguridad de rutas (`test_route_authorization`), la del menú (`test_layout`) y la de pantallas (`test_pages_smoke`). Se comprobó con mutaciones que fallan al quitar el control de rol de la confirmación o al no revalidar los tickets.

## Edición de tickets (entrega 6 de `v0.3.0`)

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




## Bloqueo temporal de edición (entrega 11 de `v0.4.0`)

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

## Relaciones y duplicados (entrega 10 de `v0.4.0`)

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

**Seed demo:** `DemoAdjustment` admite `relacionar` y `duplicado_de` (la clave de otro ticket de la lista, anterior y más antiguo), con cuatro tickets nuevos (76 en total; ver "22. CLI").

## Resolución, validación, cierre y reapertura (entrega 9 de `v0.4.0`)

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

**Seed demo:** `DemoAdjustment` admite `motivo_cierre` y las acciones `RESOLVER`, `CIERRE_DIRECTO`, `CIERRE_EXCEPCIONAL`, `CONFIRMAR`, `RECHAZAR` y `REABRIR` en `estado` (ver "22. CLI"), con siete tickets nuevos (72 en total).

## Archivos adjuntos (entrega 8 de `v0.4.0`)

Reglas completas en `docs/06` (RN-160), `docs/09` (18.1) y `docs/10` (secciones 61 a 69). Los archivos se tratan en `tickets/storage.py` (sin base de datos) y los metadatos y reglas en `tickets/attachments.py`; las rutas solo orquestan. **Incluye una migración** (`create_attachments_table`).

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

**Detalle:** tarjeta «Archivos (n)» bajo «Actividad» (lista, formulario y límites) y los adjuntos de cada comentario bajo él (macro `file_list`). Desde `v0.9.0` es la pestaña **Archivos**, con todos los que la persona puede ver (ver «Rediseño, archivos y sugerencias»).

**Seed demo:** `DemoAdjustment.adjunto = (nombre, texto)` con dos tickets nuevos (65 en total).

## Comentarios y notas internas (entrega 7 de `v0.4.0`)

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

**Seed demo:** `DemoAdjustment` admite `comentario` y `nota_interna` (ver "22. CLI"), con cinco tickets nuevos (63 en total).

## Solicitantes del ticket (entrega 6 de `v0.4.0`)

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

## Asignación (entrega 5 de `v0.4.0`)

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

## Grupos (entrega 4 de `v0.4.0`)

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

## Estados y transiciones (entrega 3 de `v0.4.0`)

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

## Administración de estados y transiciones (entrega 12 de `v0.4.0`)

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

# 11 quater. Tiempo laboral

Módulo `src/workdesk/worktime.py` (entrega 1 de `v0.5.0`). Es el motor de tiempo laboral. Hoy lo usa el seed `seed-demo-tickets` (donde vivía como `_BusinessClock`) y lo usará el SLA, por eso tiene su propio módulo. No usa la base de datos ni Flask: recibe un calendario y una zona horaria. Sus decisiones están en `docs/10` (sección «Tiempo laboral»).

- **`WorkCalendar`** (`dias`, `inicio`, `fin` y `feriados`) describe una jornada única, igual para todos los días laborales, y **`DEMO_CALENDAR`** (lunes a viernes de 09:00 a 18:00, sin feriados) es el calendario por defecto. Los dos salieron de `seeds/demo_tickets_data.py`.
- **`BusinessClock(calendario, zona)`** (o `BusinessClock.from_schedule(franjas, feriados, zona)`, ver abajo) ofrece los días (`is_workday`, `previous_workday`, `next_workday` y `workdays_before`), los momentos (`is_working_time`, `into_business` y `latest_before`), `business_seconds_between(inicio, fin)` (los segundos laborales completos entre dos momentos) y dos formas de avanzar: `add_business_seconds` calcula un vencimiento (si el plazo se cumple justo al cerrar, el resultado es la hora de cierre) y `add_hours` un momento de trabajo (en ese caso pasa a la apertura del día siguiente, que es lo que necesita el seed). Son nuevas `business_seconds_between` y `add_business_seconds`; `add_hours` conserva su comportamiento y ahora se apoya en la segunda, y el resto se movió con el mismo comportamiento para las fechas que ya estaban en la zona del calendario (lo único que ganaron es la conversión a esa zona).
- **Medir y sumar son operaciones inversas**, y `tests/test_worktime.py` lo comprueba, además de comparar la medición con un recuento minuto a minuto que no comparte ninguna idea con el motor.
- **La jornada incluye el inicio y excluye el fin.** Las fechas llevan siempre zona horaria: el motor las convierte a la zona del calendario (se le pueden pasar las de la base de datos, en UTC) y rechaza las que no la tienen. Se calcula con la hora de pared y se da por hecho que ninguna jornada cruza un cambio de horario de verano.
- **`calendar_problems(calendario)`** valida un calendario con mensajes pensados para quien lo edita (la usan el seed y, desde la entrega 2, la pantalla del Administrador), y `BusinessClock` lanza `ValueError` ante un calendario inválido: sin días laborales, buscar el siguiente día laboral no terminaría nunca.
- **El seed no cambió su comportamiento con el calendario por defecto.** `seed_demo_tickets` usa `BusinessClock` y `calendar_problems` en lugar de sus copias privadas, y sus tests siguen igual (solo cambió el módulo desde el que importan `WorkCalendar`).
- **Franjas distintas por día (entrega 2).** Además de una jornada única, el motor admite una lista de `Franja` (`BusinessClock.from_schedule`): horarios distintos según el día o varias franjas en un mismo día, como una pausa de almuerzo. Internamente el reloj guarda las franjas de cada día de la semana y una única jornada es el caso particular de una franja por día laboral; un test comprueba que ambas formas se comportan igual. `schedule_problems` es el equivalente de `calendar_problems` para las franjas (al menos una, días de 0 a 6, cada una empieza antes de terminar y las de un día no se solapan). `is_working_time(momento)` dice si en un momento se trabaja y `WEEKDAY_NAMES` da los nombres de los días en el orden de `date.weekday()`. Los atributos `start`, `end` y `days` del reloj desaparecieron: con franjas por día ya no hay una jornada única que exponer.

---

# 11 quinquies. Calendario laboral administrable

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

# 11 sexies. Políticas de SLA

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

**Llegaron en `v0.7.0`:** el interruptor general del SLA (ver «Pantallas de configuración e interruptores») y la configuración de los avisos (ver «Configuración de notificaciones»).

**Mejora de lo existente.** La red de seguridad de autorización (`tests/test_route_authorization.py`) no cubría las rutas `sla.*`, que ya eran del Administrador: ahora las recorre como a `users`, `catalogs` y `admin`.

---

# 11 septies. Períodos de SLA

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

# 11 octies. Notificaciones internas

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

**La campana** (`layouts/app.html`, a la izquierda del menú del usuario) es un enlace al centro con el contador de no leídas (sin número si no hay; «99+» desde 100). `layout_context` (`navigation.py`) calcula el número en cada página autenticada y `static/js/common/notifications.js` (mejora progresiva) lo actualiza cada 30 segundos mientras la pestaña está visible y al volver a ella; se detiene si el servidor deja de responder JSON (sesión caducada: responde `401`). Esa consulta **no cuenta como actividad** de la persona y no renueva la sesión (ver "15. Sesiones"). Es un polling simple, sin WebSockets (`docs/12`, sección 32, los deja para después del MVP).

**Seed de demostración** (`seeds/demo_notifications.py`): `seed-demo-notifications [--username ...]` (ver "22. CLI"). Mientras nada genera avisos, deja cinco notificaciones de ejemplo por persona, escritas para su rol: el personal recibe asignaciones, respuestas, SLA próximo a vencer, SLA vencido y reaperturas; el Solicitante, cambios de estado, respuestas, la revisión de la solución, el cierre y la creación (el SLA es solo para el personal). Cada aviso apunta a un ticket **que esa persona puede ver** (el mismo criterio que el listado de tickets), unos están leídos y otros no, y su antigüedad va de minutos a días. Es idempotente por (persona, ticket, evento, mensaje).

## Avisos por los eventos de un ticket (entrega 6 de `v0.5.0`)

Reglas completas en `docs/06` (RN-168) y `docs/10` (28.1, «Notificaciones internas»). **Sin migración ni pantallas nuevas.** Quién recibe cada aviso se decide en `notifications/events.py`, que las operaciones de los tickets llaman al terminar, dentro de su propia transacción (sin commit: el aviso se confirma o se revierte con la operación):

- `change_state` → `notify_state_change`; `assign_technician` → `notify_assignment`; `unassign_technician` → `notify_unassignment`; `escalate_ticket` → `notify_escalation`; `add_comment` → `notify_comment`. Al estar en los servicios, los cubren también el seed y cualquier otra vía.
- **Reglas comunes:** nunca se avisa a quien hizo el cambio; solo a solicitantes no retirados y técnicos que siguen asignados; un Solicitante solo recibe lo que vería en el historial (nada de notas internas, escalamientos, grupo, motivos ni texto de comentarios o de la solución: los avisos dicen qué pasó y en qué ticket, nunca copian el contenido).
- **Quién recibe qué** (tabla completa en RN-168): asignar avisa al técnico y a los solicitantes; los cambios de estado, a solicitantes y técnicos asignados (resolver pide al solicitante revisar la solución, RN-95; reabrir avisa a los técnicos, RN-96); un comentario público del personal avisa a los solicitantes y el de un solicitante a los técnicos asignados (RF-068); una nota interna, a los demás técnicos asignados; escalar, a los técnicos que entran y salen. **Crear un ticket no avisa a nadie.** Las asignaciones derivadas de estado (`Nuevo` ↔ `Asignado`) no se avisan aparte.
- **`STATE_NOTICES`** (por acción de estado, el aviso a los solicitantes y el de los técnicos) y un test exige que toda acción de `STATE_ACTIONS` figure en ella, así que una acción nueva obliga a decidir a quién avisa.
- **Seed de tickets de demostración:** `seed-demo-tickets` ejecuta los servicios reales, que ahora avisan; al terminar elimina los avisos de los tickets que creó (solo esos) para que su historia, que es del pasado, no llene a nadie de avisos sin leer. Los avisos de ejemplo se cargan con `seed-demo-notifications`.

---

# 11 nonies. Indicadores de SLA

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

# 11 decies. Planificador

Entrega 8 de `v0.5.0`, en `src/workdesk/scheduler.py`. Reglas completas en `docs/06` (RN-170, que aplica RN-58, RN-59 y RN-91) y `docs/10` (secciones 84 a 87). **Incluye una migración** (`add_sla_notice_marks_to_sla_periods`). Sin pantallas nuevas.

**El comando.** `run-scheduler` (ver "22. CLI") es un comando propio, sin APScheduler ni otra dependencia: sin opciones se queda en marcha y repite las dos tareas cada `SCHEDULER_INTERVAL_SECONDS` segundos (60 por defecto, `--interval` lo cambia; Ctrl+C lo detiene); con `--once` hace una pasada y termina, para el Programador de tareas de Windows o `cron`. Es un proceso separado del web, con el mismo código y la misma base de datos. Si algún elemento falla, `--once` termina con error.

**Idempotencia.** Las tareas se pueden repetir, o correr dos planificadores a la vez, sin duplicar nada. Cada elemento (un período, un ticket) se procesa en **su propia transacción**: se bloquea el **ticket** (siempre el ticket primero y su período después, que es el orden de los cambios de estado y de prioridad), se **vuelve a comprobar** que sigue correspondiendo (otra transacción pudo cambiarlo desde que se lo encontró) y solo entonces se actúa y se confirma. Un fallo deshace solo ese elemento, se registra en el log y se sigue con los demás. Este módulo es de los pocos que hace commit: es quien inicia las transacciones.

**Avisos de SLA** (`run_sla_notices`). Busca los períodos en marcha cuyo `fecha_umbral_aviso` o `fecha_vencimiento_resolucion` ya pasó sin que el aviso se hubiera enviado. Las marcas están en el propio período: `fecha_aviso_umbral_enviado` y `fecha_aviso_vencimiento_enviado` (dos columnas nuevas; un período nuevo de la misma prioridad las hereda y un cambio de prioridad empieza sin ellas; la migración da por avisado lo que los períodos abiertos ya habían alcanzado, para que la primera ejecución no avise de todo lo atrasado). *Próximo a vencer* (`SLA_PROXIMO_A_VENCER`): a los técnicos asignados o, si no hay, a los Supervisores del grupo (o a todos). *Vencido* (`SLA_VENCIDO`): a los técnicos asignados y a esos Supervisores. Nunca a los solicitantes. Si se encuentra ya vencido, solo se envía el de vencido. Los destinatarios se deciden en `notifications/events.py` (`notify_sla_warning` y `notify_sla_breach`). **Al vencer, además, el incumplimiento queda registrado** (RN-91): el evento interno `SLA_VENCIDO` del historial, con el Sistema como actor y, en el contexto, el período, el objetivo en minutos y el instante en que venció; se guarda en la misma transacción que el aviso, así que una sola vez. Solo lo ve el personal.

**Cierre automático** (`run_auto_close`). Busca los tickets `Resuelto` cuya resolución es anterior a `AUTO_CLOSE_HOURS` horas (horas corridas, 24 por defecto) y llama a `close_automatically` (`tickets/lifecycle.py`). Esta función bloquea el ticket y **vuelve a comprobar** el estado, el plazo (la fecha de resolución sigue siendo anterior al límite, así que un ticket rechazado y resuelto de nuevo reinicia la espera) y que la transición `AUTO_CIERRE` siga activa; cierra con el motivo `INACTIVIDAD`, `cerrado_automaticamente` verdadero y sin usuario que cierra; registra `TICKET_CERRADO` con actor **Sistema** (`actor_tipo` `SISTEMA`) y `contexto["accion"]` `AUTO_CIERRE`; sube la versión, detiene el SLA y avisa a los solicitantes vigentes y a los técnicos asignados («Ticket cerrado automáticamente»). Reutiliza `_closing_changes`, así que «cerrado ⇒ fecha y motivo» sigue sin poder romperse. Para que el sistema pudiera actuar sin usuario, `apply_ticket_changes` y las funciones de avisos admiten `actor=None`. Un ticket cerrado así se puede reabrir como cualquier otro (la reapertura limpia `cerrado_automaticamente`).

**Configuración.** `AUTO_CLOSE_HOURS` y `SCHEDULER_INTERVAL_SECONDS`, variables de entorno validadas al iniciar (enteros mayores que cero); desde `v0.7.0` son el valor inicial y se cambian desde la administración.

**Seed de demostración.** No cambia: un cierre automático depende del paso del tiempo, no se siembra. Una base **nueva** cargada con `seed-demo-tickets` deja sus períodos sin marcas, así que el primer `run-scheduler` avisa de todo lo que ya está vencido o próximo y cierra lo resuelto sin validar desde hace más de 24 horas. Una base de desarrollo **anterior** a la migración tiene esos avisos marcados como ya enviados (a propósito): para ver avisos hay que reiniciar las marcas de unos pocos períodos a mano y, para ver un cierre automático, resolver un ticket y envejecer su `fecha_resolucion` (SQL en `docs/18_guia_de_uso.md`, recorrido de prueba). Lo mismo vale tras `sla-rebuild`: los períodos que crea empiezan sin marcas y el planificador avisa una vez de los que ya estén vencidos.

---

# 12. Autenticación actual

La autenticación utiliza:

```text
username + contraseña
```

No utiliza actualmente:

- email como identificador de login;
- registro público;
- recuperación pública de contraseña;
- selector de rol;
- remember-me.

## Implementado

- login;
- logout;
- Flask-Login;
- protección de rutas;
- usuario activo/inactivo;
- Argon2id;
- rehash de contraseña cuando corresponde;
- bloqueo temporal por intentos fallidos;
- CSRF;
- `token_version`;
- configuración segura de cookies;
- mensajes genéricos de error de autenticación.

---

# 13. Política de intentos fallidos

Configuración actual:

```text
5 intentos fallidos
→ bloqueo durante 15 minutos
```

Ambos valores son configurables mediante variables de entorno.

---

# 14. Contraseñas

Se utiliza:

```text
Argon2id
```

mediante:

```text
argon2-cffi
```

Las funciones actuales permiten:

- generar hash;
- verificar contraseña;
- detectar necesidad de rehash.

Nunca almacenar ni registrar contraseñas en texto plano.

## Política de contraseñas

Implementada en `src/workdesk/security/password_policy.py`. Es la única fuente de la regla: la usan el cambio propio, las contraseñas temporales y `create-admin`.

- Longitud mínima: `PASSWORD_MIN_LENGTH` (12 por defecto). La aplicación no arranca si el valor está fuera del rango 8 a 128.
- Longitud máxima: 128 caracteres.
- Sin reglas de composición (mayúsculas, números, símbolos).
- No se recortan espacios; una contraseña solo de espacios no es válida.
- En un cambio propio, la nueva debe ser distinta de la actual.
- `generate_temporary_password`: 16 caracteres aleatorios (`secrets`), sin caracteres ambiguos.

## Operaciones de contraseña

Implementadas en `src/workdesk/auth/credentials.py`. Ninguna hace commit: se confirman junto con la operación que las invoca.

- `change_own_password`: verifica la contraseña actual, valida la nueva, limpia `debe_cambiar_password`, sube `token_version` (invalida todas las sesiones, incluida la actual: quien llama debe reiniciar la sesión actual) y audita `PASSWORD_CAMBIADA`.
- `set_temporary_password`: asigna una contraseña temporal y marca `debe_cambiar_password` (para crear usuarios).
- `reset_password`: restablecimiento por un Administrador. Asigna la temporal, exige el cambio, invalida las sesiones, limpia intentos fallidos y bloqueo, y audita `PASSWORD_RESTABLECIDA`.
- La auditoría nunca incluye contraseñas ni hashes.

`change_own_password` se invoca desde `/account/password`, `set_temporary_password` desde la creación de usuarios y `reset_password` desde el restablecimiento por el Administrador (`users.service.reset_user_password`, que además impide restablecer la propia contraseña).

## Cambio de contraseña propio y cambio obligatorio

Blueprint `account` (`src/workdesk/account/`), ruta `GET, POST /account/password` con formulario Flask-WTF (CSRF) de contraseña actual, nueva y confirmación. El formulario solo valida su forma; las reglas de la contraseña las aplica la política (`security/password_policy.py`).

- **Contraseña actual incorrecta:** cuenta como intento fallido y respeta el bloqueo temporal. Al alcanzar el máximo de intentos se cierra la sesión; con la cuenta bloqueada no se acepta ningún cambio, ni siquiera con la contraseña correcta.
- **Cambio correcto:** sube `token_version` (invalida las demás sesiones), reinicia los intentos fallidos y vuelve a iniciar la sesión actual para no desconectar al usuario. El inicio de la sesión no se reinicia: cambiar la contraseña no amplía la duración máxima (8 horas por defecto).
- **Cambio obligatorio:** mientras `debe_cambiar_password` sea verdadero, un `before_app_request` (`require_password_change`, en `auth/routes.py`) redirige cualquier ruta a `/account/password`. Solo se permiten esa pantalla, `POST /logout` y las rutas técnicas (`/health`, `static`); una URL que no corresponde a ninguna ruta responde 404, como para cualquiera, porque no carga a la persona (ver «Sesiones»). Se aplica en backend, no solo ocultando enlaces, y se ejecuta después de los límites de sesión.
- La pantalla tiene dos modos. En modo obligatorio (`account/password_required.html`) es una pantalla aislada, con el estilo del login, sin navegación y con la opción de cerrar sesión. En modo normal (`account/password.html`) usa el layout principal con Bootstrap y el botón "Volver a Mi cuenta".

## Mi cuenta

`GET, POST /account` (`src/workdesk/account/`), disponible para todos los roles (RN-150). Usa el layout principal y se enlaza desde la sidebar y desde el menú del avatar.

- **Mis datos:** nombre, usuario, correo y rol, de solo lectura (los gestiona el Administrador).
- **Información de contacto:** el usuario edita su teléfono, cargo y departamento o área. `account/service.py` (`update_own_contact`) delega en `users.service.update_profile`, así que reutiliza su validación y su auditoría (`USUARIO_MODIFICADO` con el propio usuario como actor y solo los campos cambiados). Aunque el formulario reciba nombre, apellido, correo, username o rol, se ignoran.
- La pantalla no recibe el identificador de ningún usuario: solo edita la cuenta de la sesión actual.
- **Seguridad:** enlace al cambio de contraseña.
- Con el cambio de contraseña obligatorio pendiente, `/account` se redirige a `/account/password` (guardia de `auth/routes.py`).
- `ContactForm` (`users/forms.py`) comparte los campos de contacto con el formulario de edición del Administrador.
- Los errores se muestran junto a cada campo y nunca se devuelven las contraseñas enviadas.
- El botón "Mostrar/Ocultar" es una mejora progresiva (`static/js/common/password-toggle.js`, compartido con la creación de usuarios): el formulario funciona sin JavaScript.

---

# 15. Sesiones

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

**Bloqueo por intentos fallidos sin carreras:** el login y el cambio de contraseña bloquean la fila del usuario (`SELECT ... FOR UPDATE`) antes de mirar el bloqueo y verificar la contraseña (ver «Revisión previa a `v0.8.0`»).

En desarrollo local HTTP:

```text
SESSION_COOKIE_SECURE=false
```

En una futura ejecución HTTPS deberá utilizarse:

```text
SESSION_COOKIE_SECURE=true
```

## Límites de sesión

```text
Inactividad máxima:  SESSION_IDLE_MINUTES (30 por defecto)
Duración máxima:     SESSION_MAX_HOURS    (8 por defecto)
```

Al iniciar sesión se guardan en la cookie firmada el instante de inicio y el de última actividad. En cada petición autenticada se comprueban ambos límites (`before_app_request` en `auth/routes.py`; lógica en `auth/session.py`). Si alguno se supera, se cierra la sesión y se redirige al login con el aviso "Tu sesión expiró".

- Una sesión autenticada sin marcas de tiempo válidas se considera expirada.
- `/health` y `static` no renuevan la actividad ni provocan la expiración.
- Las consultas que el navegador hace solo (hoy, la de la campana de notificaciones, cada 30 segundos: `PASSIVE_ENDPOINTS` en `auth/session.py`) **se comprueban como cualquier petición pero no cuentan como actividad**: si contaran, una pestaña abandonada renovaría la sesión sin parar y la inactividad nunca se aplicaría. Con la sesión expirada responden `401` en JSON, sin cerrarla: la siguiente acción de la persona la cierra con su aviso. El latido del bloqueo de edición de un ticket (`v0.4.0`) sí renueva la sesión mientras la pantalla de edición está abierta: quien tiene un formulario abierto está trabajando.
- Valores menores o iguales a cero impiden iniciar la aplicación.

## token_version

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

# 16. CSRF

Se utiliza:

```text
Flask-WTF / CSRFProtect
```

Las operaciones que modifican estado deben respetar CSRF.

El logout actual utiliza:

```text
POST /logout
```

y requiere autenticación.

---

# 17. Rutas actuales

```text
GET        /
GET, POST  /login
POST       /logout
GET        /dashboard
GET, POST  /account
GET, POST  /account/password
GET        /admin
GET        /users
GET, POST  /users/new
GET        /users/<id>
GET, POST  /users/<id>/edit
GET, POST  /users/<id>/role
GET, POST  /users/<id>/deactivate
GET, POST  /users/<id>/activate
GET, POST  /users/<id>/reset-password
GET        /admin/categories
GET, POST  /admin/categories/new
GET, POST  /admin/categories/<id>/edit
GET, POST  /admin/categories/<id>/deactivate
GET, POST  /admin/categories/<id>/activate
GET        /admin/priorities
GET, POST  /admin/priorities/<id>/edit
GET, POST  /admin/priorities/<id>/deactivate
GET, POST  /admin/priorities/<id>/activate
GET        /admin/locations
GET, POST  /admin/locations/new
GET, POST  /admin/locations/<id>/edit
GET, POST  /admin/locations/<id>/deactivate
GET, POST  /admin/locations/<id>/activate
GET        /admin/wait-reasons
GET, POST  /admin/wait-reasons/new
GET, POST  /admin/wait-reasons/<id>/edit
GET, POST  /admin/wait-reasons/<id>/deactivate
GET, POST  /admin/wait-reasons/<id>/activate
GET        /admin/states
GET, POST  /admin/states/<id>/edit
GET, POST  /admin/transitions/<id>/deactivate
GET, POST  /admin/transitions/<id>/activate
GET        /admin/sla
GET, POST  /admin/sla/calendar
GET, POST  /admin/sla/priorities/<id>/edit
GET, POST  /admin/sla/priorities/<id>/deactivate
GET, POST  /admin/sla/priorities/<id>/activate
GET, POST  /admin/sla/activate
GET, POST  /admin/sla/deactivate
GET, POST  /admin/settings/<grupo>
POST       /admin/settings/<grupo>/reset/<variable>
GET, POST  /admin/notifications
GET        /admin/audit
GET        /reports
GET        /reports/export
GET        /tickets/export
GET        /admin/audit/export
GET        /admin/backups
GET        /admin/system
GET        /knowledge
GET        /knowledge/<id>
GET        /knowledge/manage
GET        /knowledge/suggest
GET, POST  /knowledge/new
GET, POST  /knowledge/<id>/edit
GET, POST  /knowledge/<id>/actions/<accion>
GET        /tickets/<public_id>/knowledge
POST       /tickets/<public_id>/knowledge/add
GET, POST  /tickets/<public_id>/knowledge/<link_id>/remove
GET, POST  /tickets/<public_id>/lock/revoke
GET        /groups
GET, POST  /groups/new
GET        /groups/<id>
GET, POST  /groups/<id>/edit
GET, POST  /groups/<id>/deactivate
GET, POST  /groups/<id>/activate
POST       /groups/<id>/members/add
GET, POST  /groups/<id>/members/<membership_id>/remove
POST       /groups/<id>/supervisors/add
GET, POST  /groups/<id>/supervisors/<designation_id>/remove
GET        /tickets
GET, POST  /tickets/new
GET        /tickets/<public_id>
GET, POST  /tickets/<public_id>/edit
GET, POST  /tickets/<public_id>/priority
GET, POST  /tickets/<public_id>/status/<action_slug>
POST       /tickets/<public_id>/assign-me
POST       /tickets/<public_id>/unassign-me
GET        /tickets/<public_id>/assignment
POST       /tickets/<public_id>/assignment/technicians/add
POST       /tickets/<public_id>/assignment/technicians/<assignment_id>/remove
POST       /tickets/<public_id>/assignment/group
GET, POST  /tickets/<public_id>/escalate
GET        /tickets/<public_id>/requesters
POST       /tickets/<public_id>/requesters/add
GET, POST  /tickets/<public_id>/requesters/<participation_id>/remove
POST       /tickets/<public_id>/comments
GET, POST  /tickets/<public_id>/comments/<comment_id>/edit
GET, POST  /tickets/<public_id>/comments/<comment_id>/delete
POST       /tickets/<public_id>/attachments
GET        /tickets/<public_id>/attachments/<attachment_id>/download
GET        /tickets/<public_id>/attachments/<attachment_id>/preview
GET        /tickets/<public_id>/attachments/archive
GET, POST  /tickets/<public_id>/attachments/<attachment_id>/delete
GET        /tickets/<public_id>/relations
POST       /tickets/<public_id>/relations/add
GET, POST  /tickets/<public_id>/relations/<relation_id>/remove
GET, POST  /tickets/<public_id>/duplicate
POST       /tickets/<public_id>/lock/renew
POST       /tickets/<public_id>/lock/release
GET        /workload
GET        /reassign
POST       /reassign/review
POST       /reassign/confirm
GET        /notifications
POST       /notifications/<id>/read
POST       /notifications/<id>/open
POST       /notifications/read-all
GET        /notifications/unread-count
GET        /health
GET        /static/<path:filename>
```

`/dashboard`, `/account`, `/account/password` y todas las rutas `/tickets...` requieren autenticación. En los tickets la autorización va más allá del login (ver "Creación y detalle de tickets" y "Edición de tickets"): el detalle y las pantallas de edición responden 404 a quien no puede ver el ticket, y las de edición, prioridad y solicitantes responden 403 a quien lo ve pero no puede usarlas (el Solicitante). En los comentarios, una nota interna que el usuario no puede ver responde 404 y editar o eliminar uno ajeno (o propio fuera de plazo), 403.

`/account` es "Mi cuenta" (ver "Mi cuenta"). `/account/password` permite al usuario cambiar su propia contraseña (ver "Cambio de contraseña propio y cambio obligatorio").

Las rutas `/notifications...` las ven los cuatro roles, cada uno las suyas: una notificación ajena responde 404 como una inexistente (ver "Notificaciones internas").

`/admin`, todas las rutas `/admin/...` (categorías, prioridades, ubicaciones y motivos de espera, ver "Administración de catálogos", estados y transiciones, ver "Administración de estados y transiciones", y SLA, ver "Calendario laboral administrable" y "Políticas de SLA") y todas las rutas `/users` requieren el rol Administrador. Las rutas `/groups...` requieren Administrador o Supervisor (403 al resto) y, dentro, cada acción se vuelve a comprobar (ver "Grupos") (403 para otros roles autenticados y redirección al login para anónimos). `/admin` es el hub de administración (ver "Layout y navegación"). No existe ruta de alta de prioridades (`/admin/priorities/new`): son exactamente cuatro.

Una prueba automática (`tests/test_route_protection.py`) recorre todas las rutas registradas y exige que, sin sesión, todas redirijan al login (salvo `/login`, `/health` y `static`) y que toda ruta POST rechace una petición sin token CSRF. Una ruta nueva queda cubierta sin tocar el test.

El dashboard del Solicitante es el definitivo (ver «Dashboard del Solicitante»); el del personal está descrito en «Dashboard operacional del personal».

---

# 17 bis. Layout y navegación

## App shell

`templates/layouts/app.html` es el layout de las pantallas autenticadas (dashboard, administración y usuarios). Las pantallas de acceso y las páginas de error son independientes y no lo usan.

- **Sidebar** de 248 px sobre `#111827` con icono y texto. Se contrae a 72 px (solo iconos, con tooltip) con el botón "Contraer", sin que ningún icono ni el isotipo se muevan: solo se desvanecen los textos (ver «Barra lateral: logotipo y transición»); la preferencia se guarda en `localStorage` (`static/js/common/layout.js`, mejora progresiva) y `common/sidebar-state.js`, en el `<head>`, la aplica antes de pintar. Por debajo de 992 px se convierte en `offcanvas`.
- **Topbar** de 64 px con avatar de iniciales, nombre, rol y menú de usuario (cambiar contraseña, cerrar sesión mediante POST con CSRF). En móvil: botón de menú, marca y avatar.
- **Accesibilidad:** enlace "Saltar al contenido", `aria-current="page"` en la opción activa, foco visible y etiquetas ARIA.
- **Avisos:** las categorías de `flash` (`success`, `error`, `warning`, `info`) se traducen a alertas de Bootstrap cerrables.
- **La campana de notificaciones** de la topbar (a la izquierda del menú del usuario) lleva al centro de notificaciones y cuenta las no leídas (ver "Notificaciones internas"). No se muestran controles que todavía no funcionan. El buscador de tickets de la topbar también funciona (ver "Listado de tickets").

## Navegación por rol

Se define en `src/workdesk/navigation.py` (`MAIN_NAVIGATION` y `ACCOUNT_NAVIGATION`) y se filtra **en backend** por rol antes de llegar a la plantilla: las opciones no autorizadas no se envían al navegador (`docs/11`, sección 5.5). Un `context_processor` (`layout_context`) entrega a la plantilla los enlaces del usuario con la opción activa marcada. Es solo presentación: cada ruta protegida sigue comprobando la autorización por sí misma.

- Hoy incluye solo las pantallas que existen: Dashboard (todos), Tickets (personal) o Mis tickets (Solicitante), Crear ticket (todos), Carga de trabajo (personal), Reasignación (Supervisor y Administrador), Base de conocimiento (todos), Reportes (personal), Notificaciones (todos), Grupos (Supervisor), Administración (Administrador) y Mi cuenta (todos). "Tickets" y "Mis tickets" llevan al mismo listado y se marcan activas también en el detalle y en las pantallas de editar, cambiar prioridad, cambiar estado, asignación, escalamiento, solicitantes, y editar o eliminar un comentario o un archivo (`TICKET_SCREENS`); "Crear ticket" solo se marca activa en el formulario (`tickets.new_ticket`).
- Administración se marca activa en el hub, en todas las pantallas de usuarios, de catálogos, de grupos y de SLA; Grupos (del Supervisor), en las de grupos; Notificaciones, en el centro de notificaciones; Mi cuenta, en `/account` y en el cambio de contraseña.
- `layout_context` entrega además `unread_notifications` (el número de no leídas del usuario): una consulta por página autenticada, resuelta por el índice `(usuario_id, leida, fecha_creacion)`.
- Para añadir una opción cuando exista su pantalla, basta con añadir un `NavItem` indicando los roles que la ven.
- Las iniciales del avatar salen de `user_initials` (nombre y apellido; usa el username si no hay ninguno).

## Hub de administración

`GET /admin` muestra las cuatro secciones del diseño (UI-014), definidas en `src/workdesk/admin/hub.py`: Personas y organización, Configuración de tickets, Operación y políticas, y Sistema y seguridad. Están implementadas y enlazadas "Usuarios", "Grupos", "Categorías", "Prioridades", "Ubicaciones", "Motivos de espera", "Estados y transiciones", "Comentarios y edición", "Creación de tickets", "SLA", "Cierre y reapertura", "Notificaciones", "Archivos", "Carga y planificador", "Retención", "Seguridad y sesión", "Auditoría", "Respaldos" y "Estado del sistema": todas las del diseño. Una sección futura se mostraría atenuada, con la etiqueta "Próximamente" y sin enlace, hasta indicar su ruta en `hub.py`.

## Estilos

- `static/css/app.css`: tokens del Design System (`--wd-*`) y base. Es el único archivo que escribe colores.
- `static/css/theme.css`: mapea los tokens a las variables de Bootstrap (colores, radio, tipografía, botones, tarjetas, tablas, badges suaves), sin ningún color propio. No se modifican los archivos de `static/vendor/`.
- `static/css/layout.css`: la estructura de la aplicación: sidebar, topbar, encabezados de página, hub y formularios.
- `static/css/components.css`: los componentes de cualquier pantalla: estados vacíos, búsqueda en el móvil, tablas apiladas, avisos emergentes, el botón que trabaja, chips, el menú de acciones, copiar y el modal de confirmación (`v0.9.0`, cierre: antes vivían en `layout.css`, que pasaba de 2000 líneas).
- `static/css/sizes.css`: los largos de las barras dibujadas en el servidor (sin estilos en línea).
- Hojas de una pantalla o un módulo, que solo cargan quienes las usan: `ticket.css` (detalle, listado y «Crear ticket»), `files.css` (la subida de archivos y el visor de imágenes: detalle y «Crear ticket»), `knowledge.css`, `dashboard.css`, `reports.css`, `workload.css`, `audit.css` y `system.css`.
- `static/css/auth.css` y `errors.css`: login, cambio de contraseña y páginas de error (con sus estilos de formulario propios).

---

# 18. Login visual

Existe una interfaz visual de login implementada y validada.

Características:

- branding oficial mediante `workdesk-login-brand.svg`;
- username;
- contraseña;
- botón principal full-width;
- mostrar/ocultar contraseña;
- mensajes de error;
- conservación de username después de fallo;
- protección CSRF;
- diseño responsive;
- fondo `#F1F5F9`;
- card central clara;
- integración del favicon oficial.

La variante actual utiliza branding para tema claro.

Existe `workdesk-login-brand-inverse.svg` como recurso preparado para una futura implementación de modo oscuro, pero todavía no se conmuta dinámicamente en código.

No añadir sin una decisión funcional previa:

- remember-me;
- registro público;
- recuperación pública;
- selector de rol.

---

# 19. Health check

Existe:

```text
GET /health
```

Comprueba:

- aplicación;
- PostgreSQL.

Respuesta saludable:

```json
{
  "application": "ok",
  "database": "ok",
  "status": "ok"
}
```

HTTP:

```text
200
```

Si PostgreSQL falla:

```json
{
  "application": "ok",
  "database": "unavailable",
  "status": "degraded"
}
```

HTTP:

```text
503
```

No exponer detalles técnicos sensibles en la respuesta pública.

---

# 20. Manejo de errores

Un único manejador (`errors.py`) atiende **cualquier** error HTTP con la plantilla común `errors/error.html`: 400, 403, 404, 405, 413 y 500 tienen su texto; cualquier otro error de la petición (409, 429...) recibe uno genérico y todo error del servidor dice lo mismo que un 500, conservando su código. Se conservan las cabeceras `Allow` y `Retry-After`.

No mostrar al usuario:

- stack traces;
- SQL interno;
- credenciales;
- secretos;
- rutas internas sensibles.

---

## Respuestas JSON y cabeceras de seguridad

WorkDesk no tiene API pública. Las cuatro rutas JSON (`GET /health`, `GET /notifications/unread-count`, `POST /tickets/<n>/lock/renew` y `POST /tickets/<n>/lock/release`) y el `401` de la sesión expirada son consultas que hace su propio JavaScript. `docs/10` (secciones 33 y 34) preveía un prefijo `/api/v1/` para cuando formen una interfaz reutilizable; hoy no lo usan y no se renombraron.

- **Las redirecciones como dato** (`responses.py`, `register_fetch_redirects`, desde `v0.9.0`): lo que el JavaScript propio envía con `X-WorkDesk-Fetch: 1` (la subida con progreso, el modal de confirmación) recibe una redirección como `{"redirect": "..."}` y navega a ella (ver «Confirmaciones en un modal»).
- **Una forma de error** (`responses.py`, `json_error`): `{"ok": false, "error": "<código>", "message": "<texto>"}`, con códigos estables (`session_expired`, `lock_held`, `ticket_closed`) y sin caché. Las respuestas correctas conservan su forma (`{"ok": true}`, `{"ok": true, "released": bool}`, `{"unread": N}` y la de `/health`).
- **Cabeceras en todas las respuestas** (`security/headers.py`, un único `after_request`; `setdefault`, así que una ruta que fija la suya, como la descarga de un adjunto, manda): `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin`, `Content-Security-Policy`, `Cross-Origin-Opener-Policy` y `Cross-Origin-Resource-Policy` (`same-origin`), `Permissions-Policy` (sin cámara, micrófono, ubicación, pagos ni USB), `X-Permitted-Cross-Domain-Policies: none` y `Cache-Control: no-store` en todo lo que no sea un archivo estático. `Strict-Transport-Security` solo con `SESSION_COOKIE_SECURE=true`.
- **La política de contenido** (`default-src 'self'`, `script-src 'self'`, `style-src 'self'`, `img-src 'self' data:`, `frame-ancestors 'none'`...) no admite nada en línea: cada script es un archivo propio cargado como módulo y, desde la revisión previa a `v0.9.0`, ninguna plantilla tiene un `style=` (el largo de una barra es una clase de `sizes.css`). La descarga de un adjunto lleva su propia política, `default-src 'none'; sandbox`. `tests/test_frontend_conventions.py` y los tests de navegador lo vigilan.

# 21. Logging

Se utiliza:

```text
logging
```

con:

```text
RotatingFileHandler
```

Un archivo por proceso (`logging_config.py`), en `instance/logs` o en `LOG_DIR`:

```text
instance/logs/workdesk.log     (servidor web y comandos)
instance/logs/scheduler.log    (run-scheduler)
```

Cada línea lleva el identificador de la petición y el número de la cuenta (`req=... user=...`; `-` fuera de una petición o sin sesión, `v1.0.0`, entrega 4).

Si el servidor web y el planificador escribieran el mismo archivo, en Windows la rotación fallaría (`PermissionError`: otro proceso lo tiene abierto) y el log crecería sin límite. El archivo se abre al escribir y no al arrancar (`delay=True`), para que un comando de un momento no lo retenga mientras el servidor web rota.

Configuración predeterminada:

```text
5 MB por archivo
5 backups
```

Variables:

```text
LOG_LEVEL
LOG_MAX_BYTES
LOG_BACKUP_COUNT
```

No registrar:

- contraseñas;
- `SECRET_KEY`;
- credenciales de PostgreSQL;
- cookies;
- tokens;
- CSRF;
- hashes completos sin necesidad.

---

# 22. CLI

Comandos propios actuales:

```bash
python -m flask --app src.workdesk seed-roles
python -m flask --app src.workdesk seed-catalogs
python -m flask --app src.workdesk create-admin
python -m flask --app src.workdesk seed-demo
python -m flask --app src.workdesk seed-demo-tickets
python -m flask --app src.workdesk sla-rebuild
python -m flask --app src.workdesk sla-status <número>
python -m flask --app src.workdesk run-scheduler [--once] [--interval <segundos>]
python -m flask --app src.workdesk seed-demo-notifications [--username <usuario>]
python -m flask --app src.workdesk seed-demo-articles
python -m flask --app src.workdesk backup-create
python -m flask --app src.workdesk backup-verify [<respaldo>]
python -m flask --app src.workdesk backup-list
python -m flask --app src.workdesk backup-restore <respaldo> [--accept-other-key] [--skip-safety-backup] [--ignore-connections]
```

Los comandos viven en el paquete `src/workdesk/cli/`, un módulo por área (`setup`: `seed-roles`, `seed-catalogs` y `create-admin`; `demo`: los tres `seed-demo*` de usuarios, tickets y notificaciones; `knowledge`: `seed-demo-articles`; `sla`: `sla-rebuild` y `sla-status`; `scheduling`: `run-scheduler`; `backups`: `backup-create`, `backup-verify` y `backup-list`; `restore`: `backup-restore`), y `register_commands` los registra todos desde la Application Factory. Solo orquestan: la lógica está en los servicios.

`seed-demo-articles` (`seeds/demo_articles.py` y `demo_articles_data.py`, entrega 5 de `v0.7.0`) carga 11 artículos de ejemplo con los servicios reales y, si están los tickets de `seed-demo-tickets`, vincula cinco de ellos con su ticket (también en artículos ya cargados): publicados y borradores, públicos y privados, destacados y de distintas categorías, con fechas de publicación repartidas en el tiempo. Necesita `seed-demo` y `seed-catalogs`, usa las categorías Redes, Hardware, Correo e Impresoras si existen (si no, la de respaldo y lo avisa), no repite un artículo del mismo título y no se ejecuta en producción.

`sla-rebuild` y `sla-status` calculan y muestran los períodos de SLA de los tickets (ver "Períodos de SLA").

`backup-create`, `backup-verify` y `backup-list` crean, comprueban (sin la base de datos; por defecto el más reciente) y listan los respaldos de `BACKUPS_DIR` (ver «Respaldos (entrega 8 de `v0.8.0`)»). `backup-verify` termina con error si el respaldo no se debe restaurar. `backup-restore` los restaura, con todas las comprobaciones de «Restauración y estado del sistema».

`run-scheduler` (`src/workdesk/scheduler.py`, entrega 8 de `v0.5.0`, ver "Planificador"): avisa de los SLA próximos a vencer y vencidos y cierra los tickets `Resuelto` que nadie validó. Sin opciones queda en marcha (bucle cada `SCHEDULER_INTERVAL_SECONDS`, `--interval` lo cambia, Ctrl+C lo detiene); con `--once` hace una pasada. En el bucle solo imprime cuando hubo algo que hacer; con `--once` informa `SLA próximo a vencer: N. SLA vencido: N. Tickets cerrados automáticamente: N. Errores: N.` y falla si algún elemento falló. Se puede repetir sin riesgo.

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
- necesita `seed-catalogs` y `seed-demo`; si faltan, se detiene con un mensaje que dice qué ejecutar, y lo mismo si hay transiciones deshabilitadas que la demostración recorre («Habilítalas en Administración → Estados y transiciones»), sin cargar nada. Busca por nombre (sin distinguir mayúsculas) las categorías `Redes`, `Hardware`, `Correo` e `Impresoras` y las ubicaciones `Suc Lo Marcoleta` y `Suc Manuel Antonio Matta`, y **crea las que falten** (desde `v1.0.0`, entrega 2; ver «Datos de demostración»); si una existe pero está desactivada, la respeta: usa `Sin clasificar` o deja el ticket sin ubicación y lo informa con un `Aviso:`. Las prioridades se resuelven por código, para sobrevivir a un renombrado;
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

---

# 23. Testing

Se utiliza:

```text
pytest
```

## Cómo se ejecutan y se aíslan los tests

Detalle y comandos en `docs/17_calidad_y_pruebas.md`. Resumen de las decisiones, tomadas al medir que el 83 % del tiempo de la suite se iba en preparar y limpiar fixtures y solo el 17 % en los tests:

- **Un esquema por sesión, no por test** (`tests/database.py`, `tests/conftest.py`): el esquema se crea una vez y entre tests solo se vacían las tablas con filas (`empty_tables`, con `DELETE` y reinicio de las secuencias: `TRUNCATE` cuesta más que recrear el esquema en esta base). Se descartó envolver cada test en una transacción que se deshace porque la aplicación y los tests dependen de confirmaciones reales (`now()` cambia entre transacciones; los tests con hilos usan otras conexiones).
- **Instantáneas** (`take_snapshot` y `restore_snapshot`): los estados caros de construir (los 108 tickets de demostración, 2,6 s) se construyen una vez por proceso y cada test restaura una copia exacta de la base (y de los adjuntos que dejó la carga) en milisegundos.
- **Paralelo con `pytest-xdist`** (`-n 6`, un proceso por núcleo físico): cada proceso usa su propio esquema de PostgreSQL (`wd_test_gw0`...) dentro de `workdesk_test`, así que no hay bases nuevas y la protección sigue valiendo.
- **Áreas** (`tests/areas.py`): cada módulo de tests pertenece a un área y su marcador se asigna solo (`pytest -m sla`, `-m "tickets or notifications"`); `unit` marca a los que no usan la base. Un módulo sin área hace fallar la recolección, así que ninguno queda fuera. Los marcadores están declarados en `pytest.ini` (`--strict-markers`).
- **Hash de la contraseña de prueba:** se calcula una vez por proceso (hash real de Argon2id con los parámetros de producción).
- **Datos de demostración compartidos** (`tests/demo_data.py` y los fixtures `prepared` y `seeded` de `conftest.py`): los 108 tickets de `seed-demo-tickets` sirven de datos realistas para probar cualquier pantalla. `clock` (la hora de las pruebas de SLA) también vive en `conftest.py`.
- **Migraciones** (`tests/test_migrations.py`): como el esquema de la suite sale de los modelos (`db.create_all()`), ninguna otra prueba comprobaba las migraciones. Esta las sube, las compara con los modelos (`db check`), las baja y las vuelve a subir en un esquema desechable de `workdesk_test`, en un subproceso (el `env.py` de Alembic reconfigura el logging de todo el proceso).
- Mientras se desarrolla basta con el área que se toca; **antes de un commit o un Pull Request se ejecuta siempre la suite completa**.

## Estado actual de la suite

```text
5565 tests (unos 7 min con `-n 6`; en Windows se salta uno, el de los permisos de POSIX; sin Playwright o sin el navegador se saltan también los de `test_browser.py`; varía con la carga del equipo)
```

Los tests cubren, por área: autenticación y sesiones; usuarios y autorización; catálogos; el núcleo de tickets y todo su ciclo de vida; SLA, calendario y planificador; notificaciones; seeds de demostración; y la plataforma (rutas, cabeceras, migraciones y coherencia con los documentos).

Hay siete redes de seguridad que no dependen de recordar nada al añadir código (la séptima, `tests/test_browser.py`: cada pantalla con cada rol en un navegador de verdad, sin errores de JavaScript ni violaciones de la política de contenido): `tests/test_route_protection.py` (toda ruta exige sesión y toda ruta POST exige CSRF), `tests/test_route_authorization.py` (propiedad del ticket y rol en cada ruta), `tests/test_pages_smoke.py` (todas las pantallas con los 108 tickets de demostración y un presupuesto de consultas por petición), `tests/test_migrations.py` (las migraciones suben, coinciden con los modelos, bajan y una instalación limpia funciona), `tests/test_docs_coherence.py` (variables de entorno, comandos, migraciones y rutas documentadas, la matriz de trazabilidad y ningún enlace roto en el README y las guías) y `tests/test_data_integrity.py` (ninguna clave foránea borra en cascada y toda tabla de eventos es de solo añadir; una tabla nueva queda cubierta sola).

El relato por entrega —cuántos tests aportó cada una, qué cubre cada módulo y las pruebas de mutación que las defendieron— está en `docs/14_historial_de_implementacion.md`.

## Protección crítica de testing

`checked_database_url` (en `tests/database.py`) valida explícitamente que la base utilizada sea:

```text
workdesk_test
```

`tests/conftest.py` la llama antes de construir cualquier aplicación que pueda crear o vaciar tablas, y `tests/test_suite_infrastructure.py` comprueba que rechaza cualquier otra base (`workdesk_dev`, `postgres`, nombres parecidos, una URL con `workdesk_test` solo en el usuario o el servidor...).

Esto protege `workdesk_dev` frente a operaciones destructivas ejecutadas por pytest.

No debilitar esta protección.

---

# 24. Calidad

Comandos esperados después de cambios relevantes en backend:

```bash
ruff check src/workdesk tests
python -m pytest -q
```

Estado al cierre de `v0.1.0`:

```text
All checks passed!
20 passed
```

---

# 25. Comandos frecuentes

## Ejecutar aplicación

```bash
python -m flask --app src.workdesk run --debug
```

## Aplicar migraciones

```bash
python -m flask --app src.workdesk db upgrade
```

## Estado Alembic

```bash
python -m flask --app src.workdesk db current
python -m flask --app src.workdesk db heads
python -m flask --app src.workdesk db check
```

## Ver rutas

```bash
python -m flask --app src.workdesk routes
```

## Cargar roles

```bash
python -m flask --app src.workdesk seed-roles
```

## Cargar catálogos iniciales

```bash
python -m flask --app src.workdesk seed-catalogs
```

## Crear Administrador inicial

```bash
python -m flask --app src.workdesk create-admin
```

## Tests

```bash
# La suite completa, en paralelo (antes de un commit o un Pull Request)
python -m pytest -n 6

# Solo un área, o solo los tests que no usan la base de datos
python -m pytest -m sla
python -m pytest -m unit
```

## Ruff

```bash
ruff check src/workdesk tests
```

---

# 26. Git y flujo de trabajo

`main` representa el estado estable.

No desarrollar funcionalidades importantes directamente sobre `main`.

Flujo recomendado:

```text
main actualizada
→ crear feature branch
→ implementación incremental
→ tests
→ Ruff
→ revisar git diff
→ commits pequeños
→ push
→ Pull Request
→ revisión
→ merge
→ eliminar branch
→ actualizar main
```

## Convención de commits

Los commits se escriben en inglés.

Ejemplos:

```text
feat: add ...
fix: prevent ...
test: add ...
refactor: extract ...
docs: update ...
chore: configure ...
```

Evitar mensajes vagos:

```text
changes
update
fix
final
final2
```

---

# 27. Design System resumido

WorkDesk debe transmitir:

- profesionalismo;
- orden;
- control;
- simplicidad;
- tecnología;
- sobriedad.

## Paleta

```text
Azul principal:       #1D4ED8
Sidebar:              #111827
Fondo app:            #F1F5F9
Cards:                #FCFCFD
Texto principal:      #111827
Texto secundario:     #64748B
Bordes:               #DDE3EA
Verde:                #16A34A
Ámbar:                #F59E0B
Rojo:                 #EF4444
Morado:               #7C3AED
```

## Tipografía

```text
Inter / Roboto / fallback del sistema
```

## Principios visuales

- tema claro;
- sidebar oscuro;
- densidad intermedia;
- espaciado consistente;
- bordes de 1 px;
- radio aproximado de 8 px;
- sombras sutiles;
- foco visible;
- badges suaves;
- preparado para un tema oscuro posterior al MVP: los colores nuevos usan tokens `--wd-*`, nunca valores fijos (`docs/11`, sección 41.1);
- rojo reservado principalmente para acciones destructivas;
- tablas compactas;
- diseño responsive;
- accesibilidad.

Para detalle completo consultar:

```text
docs/11_diseno_de_pantallas.md
```

## Identidad visual oficial

WorkDesk dispone de una identidad visual propia y aprobada.

Principios:

- isotipo basado en una `W` modular de formas redondeadas;
- referencia sutil a ticket mediante un ojal circular;
- combinación principal azul/cian;
- wordmark con `Work` oscuro y `Desk` azul para tema claro;
- variantes inversas preparadas para superficies oscuras;
- el branding oficial no debe rediseñarse ni sustituirse arbitrariamente.

Directorio oficial:

```text
src/workdesk/static/img/brand/
```

Recursos principales:

```text
workdesk-mark.svg
workdesk-mark-inverse.svg
workdesk-logo.svg
workdesk-logo-inverse.svg
workdesk-login-brand.svg
workdesk-login-brand-inverse.svg
favicon.svg
favicon.ico
favicon-32x32.png
apple-touch-icon.png
icon-192x192.png
icon-512x512.png
icon-maskable-512x512.png
workdesk-social-preview.png
workdesk-social-preview-v2.png
```

Uso actual:

- Login → `workdesk-login-brand.svg`;
- favicon global → integrado en Login, Dashboard y páginas de error;
- variantes inversas → reservadas para modo oscuro futuro;
- `workdesk-social-preview.png` → presentación visual del proyecto (la original), y `workdesk-social-preview-v2.png`, la misma con el logotipo oficial y el dashboard real (desde `v1.0.0`);
- iconos 192/512/maskable → preparados para uso futuro; no existe todavía manifest ni PWA.

---


# 28. Fuentes de verdad

## Visión

```text
docs/01_vision_del_proyecto.md
```

## Objetivos

```text
docs/02_objetivos.md
```

## Roles y permisos

```text
docs/03_roles_y_permisos.md
```

## Requisitos funcionales

```text
docs/04_requisitos_funcionales.md
```

## Requisitos no funcionales

```text
docs/05_requisitos_no_funcionales.md
```

## Reglas de negocio

```text
docs/06_reglas_de_negocio.md
```

## Casos de uso

```text
docs/07_casos_de_uso.md
```

## Flujo de tickets

```text
docs/08_flujo_de_tickets.md
```

## Modelo de datos

```text
docs/09_modelo_de_datos.md
```

## Arquitectura

```text
docs/10_arquitectura.md
```

## UI / UX / Design System

```text
docs/11_diseno_de_pantallas.md
```

## Roadmap

```text
docs/12_roadmap.md
```

## Evolución posterior al MVP

```text
docs/13_evolucion_post_mvp.md
```

## Historial de implementación

```text
docs/14_historial_de_implementacion.md
```

## Trazabilidad del MVP

```text
docs/15_trazabilidad_del_mvp.md
```

Estado de cada RF, RNF, CU y pantalla: qué existe, dónde y qué prueba lo defiende. `tests/test_docs_coherence.py` la mantiene al día.

## Instalación y operación

```text
docs/16_instalacion_y_operacion.md
```

## Calidad y pruebas

```text
docs/17_calidad_y_pruebas.md
```

## Guía de uso

```text
docs/18_guia_de_uso.md
```

---

# 29. Estado actual vs objetivo futuro

La documentación describe en muchos casos el **MVP completo**.

Eso NO significa que toda funcionalidad descrita esté implementada.

Para determinar el estado real del proyecto utilizar, en conjunto:

1. código actual;
2. tests;
3. migraciones;
4. `PROJECT_CONTEXT.md`;
5. `README.md`;
6. `docs/12_roadmap.md`.

Nunca presentar como implementada una funcionalidad futura únicamente porque aparezca en `docs/`.

---

# 30. Fases completadas y siguiente fase

`v0.1.0`, `v0.2.0 — Usuarios, autenticación completa y RBAC`, `v0.3.0 — Núcleo de tickets`, `v0.4.0 — Asignación, colaboración y ciclo de vida`, `v0.5.0 — SLA y notificaciones internas`, `v0.6.0 — Dashboards y carga de trabajo`, `v0.7.0 — Administración y base de conocimiento`, `v0.8.0 — Reportes, auditoría y backups` y `v0.9.0 — Calidad visual, responsive y accesibilidad` están completas. Lo que dejó cada una está en «Historial de versiones» y con detalle en `docs/14_historial_de_implementacion.md`; la siguiente fase es `v1.0.0 — Estabilización y release del MVP` (ver "Próximo hito").

## Pendiente para la siguiente fase

Nada de `v0.2.0` a `v0.9.0`. Lo que falta pertenece a las fases posteriores (lo que `v0.9.0` deja preparado o pendiente está en "Próximo hito"):

- las opciones de navegación y del hub de administración se añaden cuando existan sus pantallas (`navigation.py` y `admin/hub.py`);
- las políticas de autorización adicionales se incorporan con cada módulo;
- `v1.0.0`: estabilización sin funcionalidades grandes nuevas: corregir, revisar permisos y seguridad, una instalación limpia siguiendo el README, capturas y la publicación (`docs/12`, fase 10);
- el tema oscuro queda preparado desde `v0.9.0`: todo color sale de un token, también los de Bootstrap, y un test lo comprueba en cada pantalla;
- después del MVP: modo oscuro, evaluación de actualizaciones en tiempo real (`docs/12`, sección 32) y las mejoras evaluadas en `docs/13_evolucion_post_mvp.md` (autoservicio y calidad, automatización operativa, flujos ITSM, activos y un módulo secundario de gestión de proyectos y tareas, solo para el personal); ninguna interfiere con el MVP.

El orden propuesto de entregas está en `docs/12_roadmap.md`.

Documentos especialmente relevantes:

```text
docs/03_roles_y_permisos.md
docs/04_requisitos_funcionales.md
docs/06_reglas_de_negocio.md
docs/07_casos_de_uso.md
docs/09_modelo_de_datos.md
docs/10_arquitectura.md
docs/11_diseno_de_pantallas.md
docs/12_roadmap.md
```

---

# 31. Principios de implementación

WorkDesk debe permanecer:

- comprensible;
- mantenible;
- seguro;
- testeable;
- documentado;
- proporcional al MVP.

No introducir tecnologías únicamente porque sean populares.

Evitar sin necesidad demostrable:

- microservicios;
- Redis;
- Kafka;
- RabbitMQ;
- Celery;
- Elasticsearch;
- React;
- Angular;
- Vue;
- SPA completa;
- infraestructura cloud prematura;
- abstracciones genéricas innecesarias.

---

# 32. Continuidad del proyecto

Al finalizar una versión importante:

1. actualizar este archivo;
2. actualizar `README.md`;
3. actualizar `docs/10_arquitectura.md` si cambió una decisión arquitectónica;
4. actualizar `docs/11_diseno_de_pantallas.md` si cambió UI, UX, Design System o branding;
5. actualizar `docs/12_roadmap.md` cuando corresponda;
6. ejecutar Ruff;
7. ejecutar pytest;
8. revisar Git;
9. crear Pull Request;
10. mergear;
11. volver a `main` limpia.

Las conversaciones con asistentes NO deben ser la única fuente de decisiones importantes.

Toda decisión relevante debe terminar reflejada en:

- código;
- tests;
- migraciones;
- documentación;
- o este archivo.

---

# 33. Principio rector

> WorkDesk debe evolucionar mediante cambios pequeños, comprensibles, testeables y coherentes con su documentación, evitando tanto la improvisación como la sobrearquitectura.