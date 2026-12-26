<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/workdesk/static/img/brand/workdesk-logo-inverse.svg">
    <img src="src/workdesk/static/img/brand/workdesk-logo.svg" alt="WorkDesk" width="340">
  </picture>
</p>

<p align="center">
  <strong>Mesa de ayuda de TI que corre en tu propia red: cada pedido de soporte con responsable, plazo e historial, sin nube ni pago por usuario.</strong><br>
  Versión 2.0.0 · Python, Flask y PostgreSQL · 6597 pruebas automáticas · Licencia MIT
</p>

<p align="center">
  <a href="#qué-es-workdesk">Qué es</a> ·
  <a href="#cómo-se-usa">Cómo se usa</a> ·
  <a href="#galería">Galería</a> ·
  <a href="#para-equipos-técnicos-cómo-está-hecho">Cómo está hecho</a> ·
  <a href="#pruébalo-en-tu-equipo">Pruébalo</a>
</p>

<p align="center">
  <img src="src/workdesk/static/img/brand/workdesk-social-preview-v2.png" alt="WorkDesk en un portátil, con el dashboard del equipo de soporte" width="100%">
</p>

<table align="center">
  <tr>
    <td align="center" width="33%"><h3>100 % local</h3><strong>Tus datos no salen de tu red</strong><br>Sin nube, sin servicios externos y sin pago por usuario</td>
    <td align="center" width="33%"><h3>&lt; 0,5 s</h3><strong>Ágil aun con mucho historial</strong><br>El servidor responde el 95 % de las veces en menos, con 20 000 tickets</td>
    <td align="center" width="33%"><h3>6597</h3><strong>Pruebas automáticas</strong><br>Avisan si un cambio rompe algo que ya funcionaba</td>
  </tr>
  <tr>
    <td align="center"><h3>237</h3><strong>Requisitos documentados</strong><br>Seguidos uno a uno hasta su código y sus pruebas</td>
    <td align="center"><h3>4</h3><strong>Roles de usuario</strong><br>Solicitante, técnico, supervisor y administrador: cada uno ve lo suyo</td>
    <td align="center"><h3>56</h3><strong>Tablas en PostgreSQL</strong><br>Guardan tickets, equipos y proyectos con su historial, que no se puede borrar</td>
  </tr>
</table>

---

## Qué es WorkDesk

Cuando algo falla en una organización (la impresora no imprime, la VPN no conecta, el correo no llega), el pedido de ayuda llega por donde puede: un mensaje, una llamada, alguien que pasa por el escritorio. Sin un sistema, nadie sabe quién lo atiende, cuánto lleva esperando ni cómo se resolvió la última vez, y el equipo de soporte gasta su tiempo preguntándolo.

**WorkDesk** convierte cada pedido en un **ticket** con número, prioridad, responsable, conversación, plazo e historial que no se puede borrar. Está pensado para equipos de soporte de pequeñas y medianas organizaciones que quieren ordenar ese trabajo sin pagar por usuario ni enviar sus datos a la nube: se ejecuta en un equipo o servidor propio y funciona completo en la red local.

El mismo equipo también tiene trabajo que no nace de un pedido: renovar computadores, mejorar la red, preparar un sistema. Para eso están los **proyectos**, con sus tareas, sus fechas y sus responsables, unidos a los tickets y a los equipos que les dan origen.

Está construido de punta a punta (requisitos, diseño, código, pruebas y documentación) en trece versiones y más de cien Pull Requests, cada entrega con su rama y sus pruebas.

### Lo que lo hace distinto

- **El plazo (SLA) se mide en horario laboral.** Noches, fines de semana y feriados no cuentan, y el reloj se pausa mientras se espera a la persona. Lo calcula un motor propio, comparado con su versión SQL en más de 150 momentos distintos.
- **Cada persona ve solo lo que le corresponde, y lo decide la base de datos.** Un solicitante nunca recibe una nota interna del equipo: ni en pantalla, ni en un aviso, ni en una exportación.
- **Dos personas sobre el mismo ticket no se pisan.** La segunda recibe un aviso en lugar de sobrescribir el trabajo de la primera.
- **Todo deja rastro.** Cada cambio de un ticket, cada acción administrativa y cada intento de entrar quedan registrados y se pueden consultar.
- **Sabe qué equipo falla.** Cada notebook o impresora tiene su ficha, quién lo tiene y sus tickets. Si cumplió su vida útil o falla seguido, WorkDesk sugiere revisar su reemplazo.
- **Los proyectos y el soporte se conocen.** Una tarea se une al ticket que la motivó y al equipo que toca, y un ticket con tareas pendientes no se puede resolver. Cada proyecto elige cómo trabajar (clásico, Kanban, Scrum o personal), con sus propios estados, etiquetas y campos.
- **Se puede recuperar.** Respaldos firmados de la base y de los adjuntos, que se comprueban antes de restaurar; la restauración se hace entera o no se hace.
- **Claro u oscuro, a elección de cada persona.** El tema oscuro cubre todas las pantallas con contraste AA comprobado en el navegador, y la elección se guarda en la cuenta («Según el sistema» sigue al equipo).

**[Pruébalo en tu equipo →](#pruébalo-en-tu-equipo)**

---

## Cómo se usa

Cada persona entra con su rol y ve una aplicación distinta:

| Rol | Qué hace en WorkDesk |
| --- | --- |
| **Solicitante** (quien pide ayuda) | Crea sus tickets, adjunta capturas, conversa con soporte, confirma si la solución funcionó y busca en la base de conocimiento antes de pedir ayuda. |
| **Técnico** (quien resuelve) | Toma tickets o los recibe asignados, los trabaja, deja notas internas para el equipo, ve cuánto plazo le queda a cada uno y documenta la solución. Sus tareas de proyectos y tickets están juntas en «Mis tareas». |
| **Supervisor** (quien coordina) | Ve la carga de todo el equipo, reparte y reasigna el trabajo, escala lo urgente, vigila los plazos, dirige los proyectos y consulta los reportes. |
| **Administrador** (quien configura) | Gestiona personas, grupos, categorías, plazos, horarios, avisos, respaldos y auditoría, siempre con registro de quién cambió qué. |

### Un ticket, de principio a fin

1. **Lorena no puede imprimir.** Al escribir «impresora» en el título del ticket, WorkDesk le sugiere los artículos de la base de conocimiento que podrían resolverlo. Ninguno le sirve, así que crea el ticket.
2. **El ticket entra con prioridad Media** y su plazo empieza a correr, solo en horario laboral.
3. **Diego, técnico, se lo asigna.** Le pregunta a Lorena el modelo de la impresora y deja una nota interna para su equipo, que ella no ve. Mientras espera la respuesta pone el ticket «En espera», y el reloj se pausa.
4. **Diego lo resuelve.** A Lorena le llega un aviso para que confirme si funcionó.
5. **Lorena confirma** y el ticket se cierra. Si no hubiera respondido, se habría cerrado solo pasado un día; si el problema vuelve, puede reabrirlo.
6. **La solución se convierte en conocimiento.** Diego crea desde el ticket un borrador de artículo y Marcela, su supervisora, lo publica: la próxima persona lo verá sugerido antes de crear un ticket.

Si el plazo hubiera estado por vencer, Diego habría recibido un aviso y el dashboard de Marcela lo habría mostrado entre los urgentes.

<table>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/05-ticket-conversacion.jpg" alt="Detalle de un ticket con la conversación y una nota interna"></td>
    <td width="50%"><img src="docs/assets/screenshots/06-ticket-resolver-en-un-modal.jpg" alt="Resolver un ticket desde una ventana de confirmación"></td>
  </tr>
  <tr>
    <td align="center">La conversación, con una nota interna que el solicitante no ve</td>
    <td align="center">Resolver el ticket sin salir de la página</td>
  </tr>
</table>

---

## Galería

### El trabajo del equipo de soporte

<table>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/03-dashboard-personal.jpg" alt="Dashboard del personal de soporte"></td>
    <td width="50%"><img src="docs/assets/screenshots/04-listado-de-tickets.jpg" alt="Listado de tickets con el estado del SLA"></td>
  </tr>
  <tr>
    <td align="center">Dashboard del supervisor: lo urgente primero</td>
    <td align="center">Listado con búsqueda, filtros y el plazo de cada ticket</td>
  </tr>
  <tr>
    <td><img src="docs/assets/screenshots/07-ticket-visor-de-imagenes.jpg" alt="Visor de imágenes adjuntas"></td>
    <td><img src="docs/assets/screenshots/08-ticket-historial.jpg" alt="Historial del ticket como línea de tiempo"></td>
  </tr>
  <tr>
    <td align="center">Visor propio para las capturas adjuntas</td>
    <td align="center">Historial en línea de tiempo, imposible de borrar</td>
  </tr>
  <tr>
    <td><img src="docs/assets/screenshots/09-carga-de-trabajo.jpg" alt="Carga de trabajo del equipo"></td>
    <td><img src="docs/assets/screenshots/10-reportes.jpg" alt="Reportes con comparación con el período anterior"></td>
  </tr>
  <tr>
    <td align="center">Carga de trabajo por técnico y por grupo</td>
    <td align="center">Reportes con exportación a CSV y Excel</td>
  </tr>
  <tr>
    <td><img src="docs/assets/screenshots/21-activos.jpg" alt="Inventario de equipos con quién tiene cada uno"></td>
    <td><img src="docs/assets/screenshots/22-ficha-de-un-activo.jpg" alt="Ficha de una impresora marcada para revisar su reemplazo"></td>
  </tr>
  <tr>
    <td align="center">Los equipos de la organización y quién tiene cada uno</td>
    <td align="center">La ficha de una impresora que falla seguido</td>
  </tr>
</table>

### Los proyectos

<table>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/24-tablero.jpg" alt="Tablero de un proyecto Kanban con una tarea bloqueada"></td>
    <td width="50%"><img src="docs/assets/screenshots/25-lista-de-tareas.jpg" alt="Lista de tareas en árbol con el avance de cada una"></td>
  </tr>
  <tr>
    <td align="center">Tablero: cada tarjeta se arrastra de una columna a otra</td>
    <td align="center">Lista: las tareas con sus subtareas y el avance calculado</td>
  </tr>
  <tr>
    <td><img src="docs/assets/screenshots/27-tabla-con-campos.jpg" alt="Tabla de compras agrupada por sede, con campos propios y totales"></td>
    <td><img src="docs/assets/screenshots/26-tarea-en-el-panel.jpg" alt="Una tarea abierta en el panel lateral"></td>
  </tr>
  <tr>
    <td align="center">Tabla: los campos propios de cada proyecto, con sus totales</td>
    <td align="center">Una tarea abierta a un lado, sin salir de la vista</td>
  </tr>
  <tr>
    <td><img src="docs/assets/screenshots/23-proyectos.jpg" alt="Portada de los proyectos con su avance"></td>
    <td><img src="docs/assets/screenshots/28-mis-tareas.jpg" alt="Mis tareas, por fecha"></td>
  </tr>
  <tr>
    <td align="center">Todos los proyectos, con su avance y los próximos hitos</td>
    <td align="center">«Mis tareas»: lo de los proyectos y lo de los tickets, por fecha</td>
  </tr>
</table>

### Quien pide ayuda y quien administra

<table>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/12-crear-ticket-con-sugerencias.jpg" alt="Crear un ticket con sugerencias de la base de conocimiento"></td>
    <td width="50%"><img src="docs/assets/screenshots/13-dashboard-solicitante.jpg" alt="Dashboard del solicitante"></td>
  </tr>
  <tr>
    <td align="center">Sugerencias de la base de conocimiento al crear un ticket</td>
    <td align="center">Lo que ve quien pide ayuda: sus tickets y lo que debe revisar</td>
  </tr>
  <tr>
    <td><img src="docs/assets/screenshots/15-configuracion-de-sla.jpg" alt="Configuración de SLA por prioridad y calendario laboral"></td>
    <td><img src="docs/assets/screenshots/16-auditoria.jpg" alt="Auditoría administrativa, de accesos y de tickets"></td>
  </tr>
  <tr>
    <td align="center">Plazos por prioridad y calendario laboral con feriados</td>
    <td align="center">Auditoría: quién hizo qué, cuándo y desde dónde</td>
  </tr>
</table>

### En el celular y en el tema oscuro

<p align="center">
  <img src="docs/assets/screenshots/17-movil.jpg" alt="WorkDesk en un teléfono" width="100%">
  <br><em>En el celular, el menú se vuelve un panel y las tablas se convierten en tarjetas.</em>
</p>

<table>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/18-dashboard-oscuro.jpg" alt="Dashboard del personal en el tema oscuro"></td>
    <td width="50%"><img src="docs/assets/screenshots/19-ticket-oscuro.jpg" alt="Detalle de un ticket con una nota interna en el tema oscuro"></td>
  </tr>
  <tr>
    <td align="center">El tema oscuro, que cada persona elige en su cuenta</td>
    <td align="center">Un ticket en oscuro, con la nota interna del equipo</td>
  </tr>
</table>

Más pantallas en [`docs/assets/screenshots/`](docs/assets/screenshots/): el [inicio de sesión](docs/assets/screenshots/02-inicio-de-sesion.jpg), la [base de conocimiento](docs/assets/screenshots/11-base-de-conocimiento.jpg), la [administración](docs/assets/screenshots/14-administracion.jpg), el [celular en oscuro](docs/assets/screenshots/20-movil-oscuro.jpg), un [tablero Scrum en oscuro](docs/assets/screenshots/29-tablero-oscuro.jpg) y los [proyectos en el celular](docs/assets/screenshots/30-proyectos-en-el-celular.jpg). Se generan con [`scripts/capture_screenshots.py`](scripts/capture_screenshots.py) contra una instalación de demostración, así que se pueden repetir cuando la interfaz cambie.

---

## Para equipos técnicos: cómo está hecho

### Lo que demuestra este proyecto

| Área | Cómo se ve en WorkDesk | Dónde verlo |
| --- | --- | --- |
| **Modelado de datos y SQL** | 56 tablas con restricciones `CHECK`, índices únicos parciales, relaciones temporales, historial de solo añadir, `FILTER`, `GROUPING SETS` y búsqueda de texto en español. | [`docs/09`](docs/09_modelo_de_datos.md) |
| **Concurrencia y consistencia** | Control optimista por versión, bloqueo de filas en orden para evitar bloqueos mutuos, un único camino que escribe el estado y pruebas con dos hilos. | [`docs/10`](docs/10_arquitectura.md) |
| **Seguridad** | Argon2id, inicio de sesión sin filtrar qué cuentas existen, CSRF, política de contenido sin nada en línea, adjuntos validados por su firma y autorización comprobada en cada ruta. | [`SECURITY.md`](SECURITY.md) |
| **Diseño de software** | Monolito modular con `create_app()`, un paquete por área, reglas de visibilidad que son a la vez condición SQL y política Python, comparadas por una prueba. | [`docs/19`](docs/19_referencia_tecnica.md) |
| **Pruebas** | 6597 pruebas contra PostgreSQL real, mutaciones, siete redes de seguridad y un navegador de verdad que recorre cada pantalla con cada rol. | [`docs/17`](docs/17_calidad_y_pruebas.md) |
| **Interfaz y accesibilidad** | Design System con tokens, tema claro y oscuro con contraste AA, auditoría propia de contraste, foco y tamaño de controles, responsive. | [`docs/11`](docs/11_diseno_de_pantallas.md) |
| **Operación** | Respaldos firmados con restauración atómica, planificador de avisos y cierre automático, configuración desde la web y logs con petición y cuenta. | [`docs/16`](docs/16_instalacion_y_operacion.md) |
| **Método y documentación** | Requisitos antes que código, cada requisito con su estado y su prueba, y el relato de cada entrega con sus errores. | [`docs/15`](docs/15_trazabilidad_del_mvp.md) y [`docs/14`](docs/14_historial_de_implementacion.md) |

### Las piezas y por qué

| Pieza | Por qué esa |
| --- | --- |
| **Python 3.14 y Flask 3.1** | Un framework pequeño y explícito: cada decisión (sesiones, permisos, transacciones) queda escrita en el código del proyecto y no escondida en convenciones. |
| **PostgreSQL** | Restricciones `CHECK`, índices únicos parciales, bloqueos de fila, consultas `FILTER` y `GROUPING SETS`, búsqueda de texto en español: buena parte de la integridad y de los reportes vive en la base. |
| **SQLAlchemy y Alembic** | 39 migraciones versionadas; cada una se sube, se baja y se vuelve a subir en las pruebas. |
| **Jinja2 renderizado en el servidor** | Sin SPA: cada pantalla funciona sin JavaScript, que solo se suma donde mejora la experiencia (el modal, el visor, la subida con progreso, el selector de tema). |
| **Argon2id, Flask-Login y CSRF** | Contraseñas con el algoritmo que recomienda OWASP, sesiones invalidables y protección en cada formulario. |
| **Bootstrap 5, servido localmente** | Una base de componentes con la paleta propia de WorkDesk mapeada a sus variables; sin CDN, sin nada cargado de Internet. |
| **pytest, Playwright y Ruff** | Pruebas en paralelo contra un PostgreSQL real, un navegador de verdad para lo visual y análisis estático con límite de complejidad. |

### Arquitectura

Un **monolito modular**: una sola aplicación Flask (creada con `create_app()`), una sola base de datos y un paquete por área funcional. El planificador es el mismo código ejecutado como otro proceso.

```mermaid
flowchart LR
    navegador["Navegador<br/>HTML de Jinja2 + JavaScript progresivo"]
    subgraph app["Aplicación Flask (create_app)"]
        direction TB
        seguridad["Seguridad<br/>sesión · CSRF · cabeceras · permisos"]
        modulos["Módulos<br/>tickets · proyectos · tareas · sla · activos<br/>notificaciones · conocimiento<br/>reportes · auditoría · administración · respaldos"]
        seguridad --> modulos
    end
    planificador["run-scheduler<br/>avisos de SLA, activos y tareas · cierre automático · retención"]
    db[("PostgreSQL")]
    disco[["Disco local<br/>adjuntos · respaldos · logs"]]
    navegador --> app
    modulos --> db
    modulos --> disco
    planificador --> db
    planificador --> disco
```

El detalle está en [`docs/10_arquitectura.md`](docs/10_arquitectura.md).

### El modelo de datos, en su centro

56 tablas en total; estas son las que sostienen un ticket:

```mermaid
erDiagram
    usuarios }o--|| roles : "tiene"
    tickets ||--o{ tickets_solicitantes : "pedido por"
    tickets ||--o{ tickets_tecnicos : "atendido por"
    tickets ||--o{ historial_ticket : "registra"
    tickets ||--o{ comentarios : "conversa en"
    tickets ||--o{ archivos : "adjunta"
    tickets ||--o{ tickets_sla_periodos : "mide su plazo en"
    tickets ||--o{ tickets_activos : "involucra equipos en"
    tickets ||--o{ tareas_tickets : "se une a proyectos en"
    tickets }o--|| estados : "está en"
    tickets }o--|| prioridades : "tiene"
    tickets }o--|| categorias : "pertenece a"
    tickets }o--o| grupos : "asignado a"
    prioridades ||--o{ politicas_sla : "define objetivos en"
    usuarios ||--o{ tickets_solicitantes : ""
    usuarios ||--o{ tickets_tecnicos : ""
```

Solicitantes y técnicos son relaciones **temporales**: retirar a alguien cierra su fila y la conserva. El historial y la auditoría son de **solo añadir**: el código rechaza modificarlos. Detalle en [`docs/09_modelo_de_datos.md`](docs/09_modelo_de_datos.md).

### Decisiones que importan

- **Quién ve qué se decide en la consulta, nunca en la plantilla.** Cada regla de visibilidad es una condición SQL con su política equivalente en Python, y una prueba comprueba que coinciden para los cuatro roles, usuarios inactivos y anónimos.
- **Concurrencia con dos barreras.** Cada ticket lleva un número de versión: un guardado con una versión vieja se rechaza en lugar de pisar el trabajo ajeno. Y toda operación bloquea primero el ticket y en orden de id, para que dos operaciones cruzadas no se bloqueen entre sí (hay pruebas con dos hilos en órdenes contrarios).
- **Un solo camino escribe el estado de un ticket.** Así «cerrado implica fecha y motivo de cierre» no puede romperse desde ningún rincón del código.
- **El avance de un proyecto se calcula, no se guarda.** Una sola lectura arma el árbol de tareas y suma lo que pesa cada una, así que nunca queda desfasado.
- **El SLA nunca se reinicia.** Un cambio de prioridad continúa con lo que ya se consumió y un incumplimiento no se borra al bajar la prioridad. Cada período guarda el calendario con el que se calculó.
- **Ninguna espera con la base es indefinida.** Cada consulta, espera de bloqueo y transacción inactiva tiene un tiempo máximo: una base saturada responde «inténtalo en unos segundos», nunca una página colgada.
- **Respaldos con una sola foto de la base.** El volcado de PostgreSQL y la lista de adjuntos salen del mismo instante, así que el paquete trae justo los archivos que la base referencia. Se firma con una clave derivada de la de la instalación y la restauración corre en una sola transacción: si una sentencia falla, todo vuelve atrás.
- **Sin JavaScript ni estilos en línea.** La política de contenido del navegador los prohíbe, así que un texto inyectado no podría ejecutarse aunque llegara a la página.
- **Se configura desde la web.** Plazos, límites e interruptores tienen su valor inicial en el entorno, pero el Administrador los cambia en pantalla, con validación, auditoría y aviso si otra persona los cambió a la vez.
- **Todo color sale de un token.** La paleta clara y la oscura son dos juegos de valores para los mismos nombres; una prueba exige que cada token tenga su valor en los dos temas y que ninguna pantalla pinte por su cuenta.

### Lo que se dejó fuera a propósito

Una parte del criterio de un sistema está en lo que decide no llevar:

| No se usó | Por qué |
| --- | --- |
| **SPA (React, Vue, Angular)** | El servidor dibuja cada pantalla y el JavaScript solo mejora lo que ya funciona: menos código, menos superficie de ataque y todo usable sin él. |
| **Redis, Celery o colas externas** | El planificador es el mismo código en otro proceso y PostgreSQL basta para su estado: una pieza menos que instalar, vigilar y respaldar. |
| **Correo, SMS o nube** | WorkDesk es 100 % local: los avisos son internos y los datos nunca salen de la red de la organización. |
| **Docker obligatorio o microservicios** | Un monolito modular se instala con Python y PostgreSQL y se entiende entero: la complejidad crece cuando hace falta, no antes. |
| **Librerías de gráficos** | Los gráficos se dibujan en el servidor, sin librerías ni JavaScript: nada que actualizar ni que cargar de fuera. |
| **WebSockets** | La campana consulta cada 30 segundos: suficiente para el uso real y sin conexiones abiertas que gestionar. |

El criterio completo y lo que sigue está en [`docs/10_arquitectura.md`](docs/10_arquitectura.md) y [`docs/13_evolucion_post_mvp.md`](docs/13_evolucion_post_mvp.md).

### Seguridad

Contraseñas con **Argon2id**, sesiones atadas al navegador y a la conexión, **CSRF** en cada formulario, autorización comprobada en el servidor en cada ruta y adjuntos validados por la firma de sus bytes.

<details>
<summary><strong>Ver todas las medidas</strong></summary>

- Contraseñas con **Argon2id**; bloqueo por intentos fallidos por cuenta y por equipo, sin carreras (la fila del usuario se bloquea antes de verificar).
- El inicio de sesión gasta el mismo tiempo exista o no el usuario: el tiempo de respuesta no delata qué cuentas existen.
- Sesiones atadas al navegador y a la conexión, que se invalidan al cambiar la contraseña, el rol o desactivar la cuenta.
- **CSRF** en cada formulario y cabeceras de seguridad en cada respuesta: política de contenido estricta, sin marcos, sin rastreo de origen.
- Autorización comprobada en el servidor en cada ruta; una prueba exige que toda ruta nueva declare quién puede usarla.
- Adjuntos con lista blanca de tipos **comprobada por la firma de los bytes**, guardados fuera de la carpeta pública y descargados siempre como archivo.
- Exportaciones a Excel y CSV protegidas contra fórmulas inyectadas, y ningún secreto, contraseña, cookie ni token en los logs.
- En producción no arranca con una clave corta ni con el modo de depuración.

</details>

Detalle y limitaciones conocidas en [`docs/10_arquitectura.md`](docs/10_arquitectura.md) y [`docs/16_instalacion_y_operacion.md`](docs/16_instalacion_y_operacion.md#autenticación-y-seguridad-actual).

### Rendimiento, medido

Con [`scripts/measure_scale.py`](scripts/measure_scale.py), que carga la demostración en una base desechable, la multiplica y recorre 39 pantallas con un usuario de cada rol (la aplicación en el mismo proceso, sin red ni navegador):

| Datos | Mediana | Percentil 95 | Pantalla más lenta | Consultas por pantalla |
| --- | --- | --- | --- | --- |
| 20 088 tickets, 103 230 eventos, 2016 activos y 20 053 tareas (2000 por proyecto) | 48 ms | 332 ms | 360 ms (reportes de un año) | como mucho 26, sin crecer con los datos |

En una prueba de carga con 25 personas a la vez y sin pausas entre clics, el servidor atendió 45 peticiones por segundo con una mediana de 0,5 s y ningún error. Cualquiera puede repetir la medición con `python scripts/measure_scale.py`.

### Calidad

- **6597 pruebas automáticas** contra un PostgreSQL real, en unos 14 minutos en paralelo, incluidas pruebas en un navegador de verdad que recorren cada pantalla con cada rol: sin errores de JavaScript, con contraste AA en el tema claro y en el oscuro, sin desplazamiento lateral en el celular.
- **Pruebas con mutaciones:** cada protección importante se rompió a propósito para comprobar que su prueba falla.
- **Siete redes de seguridad** que cubren solas lo nuevo: toda ruta exige sesión y CSRF; toda ruta comprueba el rol y la propiedad del ticket; toda pantalla carga con los datos de demostración y dentro de un presupuesto de consultas; las migraciones coinciden con los modelos; ninguna clave foránea borra en cascada y ninguna tabla de eventos acepta cambios; los documentos coinciden con el código; y un navegador recorre cada pantalla con cada rol.
- **Accesibilidad propia:** una auditoría escrita para el proyecto mide en el navegador el contraste real de cada texto, el foco y el tamaño de los controles. La primera pasada encontró 670 textos por debajo de AA; hoy no queda ninguno.
- **Trazabilidad:** cada uno de los 135 requisitos funcionales, 102 no funcionales, 49 casos de uso y 30 pantallas tiene su estado, su código y su prueba en [`docs/15_trazabilidad_del_mvp.md`](docs/15_trazabilidad_del_mvp.md), y una prueba impide que se desactualice.

Cómo se ejecutan y se aíslan las pruebas: [`docs/17_calidad_y_pruebas.md`](docs/17_calidad_y_pruebas.md).

### Cómo se construyó

- **Primero se decide, después se programa.** Visión, requisitos, reglas de negocio, casos de uso, modelo de datos, arquitectura y diseño de pantallas se escribieron antes del código y siguen siendo la fuente de verdad: pruebas automáticas comparan la documentación con el código (variables, comandos, rutas, migraciones y enlaces).
- **Entregas pequeñas y revisables.** Cada versión se partió en entregas con su rama, sus pruebas y su Pull Request, y la última de cada versión es una revisión total del código y de la documentación.
- **Se mide antes de optimizar.** La suite pasó de unos 34 minutos a unos 4 (con unos 3000 tests) al medir que el 83 % del tiempo se iba en preparar y limpiar datos; el rendimiento de la aplicación se mide con 20 000 tickets, no se supone.
- **Pruebas escalonadas.** En cada cambio, Ruff y las pruebas del área tocada; la suite completa, cuando se toca algo compartido (modelos, seguridad, rutas, plantillas base) y al cerrar cada versión.
- **Cada error se convierte en una prueba.** Los hallazgos de abajo no quedaron en un arreglo: cada uno tiene su prueba, comprobada con una mutación.

El relato de cada entrega, con sus decisiones y errores, está en [`docs/14_historial_de_implementacion.md`](docs/14_historial_de_implementacion.md).

### Errores reales y cómo se corrigieron

Aparecieron al medir o al escribir las pruebas (el relato completo está en [`docs/14_historial_de_implementacion.md`](docs/14_historial_de_implementacion.md)):

- **El inicio de sesión delataba qué usuarios existían.** El mensaje de error era el mismo, pero una contraseña equivocada tardaba decenas de milisegundos más que un usuario inexistente, porque solo ella calculaba el hash. Ahora todos los caminos gastan el mismo tiempo.
- **El bloqueo por intentos fallidos se podía saltar.** Con 20 intentos simultáneos el contador quedaba en 2 y la cuenta sin bloquear. Ahora la fila del usuario se bloquea antes de leer el contador.
- **Las exportaciones podían repetir o perder filas.** Se leían por tramos, y un ticket creado a mitad de una exportación desplazaba el resto. Ahora contar, leer y auditar ocurren en una sola foto de la base.
- **La casilla «marcar todos» de la reasignación nunca había funcionado.** Dos scripts de la misma página declaraban la misma variable y el segundo fallaba al cargar. Desde entonces cada script es un módulo con su propio ámbito, y una prueba lo vigila.
- **El proceso de respaldo heredaba la contraseña de la base.** Al lanzar `pg_dump`, el proceso hijo recibía en su entorno la dirección de conexión (con la contraseña dentro) y la clave de la aplicación. Ahora recibe un entorno limpio y la contraseña va en un archivo temporal privado.
- **La rotación de logs fallaba en Windows** cuando la aplicación y el planificador escribían el mismo archivo: 16 rotaciones fallidas y un archivo perdido en la prueba. Ahora cada proceso escribe el suyo.
- **Quitar a alguien recién agregado podía fallar.** Con dos personas trabajando a la vez, el término de una participación quedaba unos milisegundos antes que su inicio y la base lo rechazaba: el término se tomaba de cuando empezó la operación, no de cuando terminó de esperar. Aparecía una vez cada muchas; ahora una prueba lo provoca siempre.
- **La huella de la sesión confiaba en una cabecera que cualquiera puede inventar** (`X-Forwarded-For`). Ahora usa la dirección real de la conexión.
- **Una auditoría de accesibilidad se saltaba lo que ya tenía el foco.** Por eso nunca midió la cruz que cierra el menú del celular, que tenía el anillo de foco casi invisible; la propia herramienta de medición se corrigió y apareció el fallo.

---

## Pruébalo en tu equipo

Estos pasos se siguieron tal cual en una instalación limpia real: un clon nuevo, un entorno nuevo y una base nueva. La guía completa, con cada variable y cada caso, está en [`docs/16_instalacion_y_operacion.md`](docs/16_instalacion_y_operacion.md).

**Necesitas:** Python 3.14 (la versión con la que se desarrolla y se prueba), PostgreSQL instalado y en ejecución (se desarrolla con la 18) y Git. Nada más: ni Docker, ni servicios externos. En Windows, usa **PowerShell** o **CMD**: en Git Bash las contraseñas que piden los comandos no se ocultan y la consola se queda esperando.

**1. Clona el proyecto e instala las dependencias**

```bash
git clone https://github.com/joonathan-94/WorkDesk.git
cd WorkDesk
python -m venv .venv
.venv\Scripts\Activate.ps1          # en macOS y Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

**2. Crea el rol y la base de datos** como el superusuario `postgres` (en *SQL Shell (psql)* o en el *Query Tool* de pgAdmin, una sentencia a la vez):

```sql
CREATE ROLE workdesk_app WITH LOGIN PASSWORD 'elige-una-contrasena';
CREATE DATABASE workdesk_dev OWNER workdesk_app;
```

**3. Configura el archivo `.env`**

```bash
Copy-Item .env.example .env                                   # en macOS y Linux: cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"      # genera la clave
```

Edita `.env` y completa dos líneas:

```env
SECRET_KEY=pega-aqui-la-clave-generada
DATABASE_URL=postgresql+psycopg://workdesk_app:elige-una-contrasena@localhost:5432/workdesk_dev
```

Cambia `elige-una-contrasena` por una tuya en los dos lugares; para uso local, mejor sin símbolos.

**4. Prepara la base y carga la demostración**

```bash
python -m flask --app src.workdesk db upgrade
python -m flask --app src.workdesk seed-roles
python -m flask --app src.workdesk seed-catalogs
python -m flask --app src.workdesk create-admin
python -m flask --app src.workdesk seed-demo
python -m flask --app src.workdesk seed-demo-tickets
python -m flask --app src.workdesk seed-demo-articles
python -m flask --app src.workdesk seed-demo-assets
python -m flask --app src.workdesk seed-demo-projects
```

`create-admin` te pide los datos de tu cuenta de Administrador. `seed-demo` crea un equipo ficticio de 12 personas y te pide una contraseña común para todas; los demás cargan 108 tickets con historia, 11 artículos, 32 equipos y 4 proyectos con sus tareas.

**5. Arranca WorkDesk** y abre `http://127.0.0.1:5000`:

```bash
python -m flask --app src.workdesk run
```

Entra con tu Administrador o con una persona de la demostración (con la contraseña que elegiste en `seed-demo`):

| Usuario | Rol | Para ver |
| --- | --- | --- |
| `marcela.rojas` | Supervisor | El dashboard del equipo, la carga de trabajo, tres proyectos y los reportes |
| `diego.soto` | Técnico | Su trabajo, los plazos y las notas internas |
| `valentina.pizarro` | Técnico | Una técnica con carga alta y su proyecto personal |
| `lorena.torres` | Solicitante | La aplicación desde el lado de quien pide ayuda |

Los avisos de plazo, de equipos y de tareas, y el cierre automático, los hace un proceso aparte: `python -m flask --app src.workdesk run-scheduler`, en otra terminal (ver [Ejecutar el planificador](docs/16_instalacion_y_operacion.md#ejecutar-el-planificador)). Para recorrer todo lo que hace WorkDesk, rol por rol, sigue el [recorrido de prueba](docs/18_guia_de_uso.md#recorrido-de-prueba). El tema claro u oscuro se elige en el menú de tu nombre.

### Si algo falla

<details>
<summary><strong>Errores frecuentes y su solución</strong></summary>

| Síntoma | Solución |
| --- | --- |
| `password authentication failed for user "workdesk_app"` | La contraseña de `DATABASE_URL` no es la del rol, o tiene símbolos sin codificar (`@` → `%40`). Para uso local, usa una sin símbolos. |
| `permission denied for schema public` al migrar | La base no pertenece a `workdesk_app`: `ALTER DATABASE workdesk_dev OWNER TO workdesk_app;` |
| `Connection refused` | PostgreSQL no está en ejecución o escucha en otro puerto. |
| `No module named 'flask'` | El entorno virtual no está activo. |
| PowerShell no deja activar el entorno virtual | Ejecuta una vez `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`, o usa CMD (`.venv\Scripts\activate.bat`). |
| `SECRET_KEY tiene el valor de ejemplo` | Pegaste el texto de ejemplo: genera una clave con el comando del paso 3. |
| `create-admin` no avanza después del correo | Estás en Git Bash: repite el comando en PowerShell o CMD. |

</details>

La lista completa está en [Solución de problemas](docs/16_instalacion_y_operacion.md#solución-de-problemas).

### Ejecutar las pruebas

<details>
<summary><strong>Cómo correr la suite en tu equipo</strong></summary>

Crea también la base `workdesk_test` (las pruebas se niegan a usar cualquier otra), añade `TEST_DATABASE_URL` al `.env` e instala las dependencias de desarrollo:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -n 6
ruff check src/workdesk tests scripts
```

</details>

Detalle en [`docs/17_calidad_y_pruebas.md`](docs/17_calidad_y_pruebas.md).

---

## Límites a propósito y lo que viene

WorkDesk es **100 % local o de intranet**, por decisión del proyecto: no envía correos ni SMS, no usa la nube, no tiene inicio de sesión externo y no carga nada de Internet. Sus avisos son internos y se ven en la campana de la aplicación. Se ejecuta con el servidor de Flask, pensado para una red de confianza y no para recibir tráfico de Internet.

Tampoco hace, por ahora: vista previa de PDF, actualizaciones en tiempo real (la campana consulta cada 30 segundos), excepciones manuales de SLA ni impacto y urgencia como campos separados de la prioridad.

La versión 2.0 trajo el núcleo de los proyectos. La hoja de ruta los completa con la planificación (dependencias, un Gantt propio y calendario, 2.1), los sprints (2.2) y los portafolios (2.3); después siguen más productividad, autoservicio y automatización en los tickets: [`docs/13_evolucion_post_mvp.md`](docs/13_evolucion_post_mvp.md).

---

## Documentación

| Documento | Qué tiene |
| --- | --- |
| [Visión](docs/01_vision_del_proyecto.md) y [objetivos](docs/02_objetivos.md) | Para qué existe WorkDesk y qué debe lograr |
| [Roles y permisos](docs/03_roles_y_permisos.md) | Qué puede hacer cada rol (una prueba la compara con el código) |
| [Requisitos funcionales](docs/04_requisitos_funcionales.md) y [no funcionales](docs/05_requisitos_no_funcionales.md) | Qué debe hacer y con qué calidad |
| [Reglas de negocio](docs/06_reglas_de_negocio.md), [casos de uso](docs/07_casos_de_uso.md) y [flujo de tickets](docs/08_flujo_de_tickets.md) | Cómo se comporta, paso a paso |
| [Modelo de datos](docs/09_modelo_de_datos.md) y [arquitectura](docs/10_arquitectura.md) | Cómo está construido y por qué |
| [Diseño de pantallas](docs/11_diseno_de_pantallas.md) | Design System, pantallas, accesibilidad e identidad visual |
| [Roadmap](docs/12_roadmap.md) y [evolución posterior](docs/13_evolucion_post_mvp.md) | Qué se construyó en cada fase y qué viene |
| [Historial de implementación](docs/14_historial_de_implementacion.md) | El relato de cada entrega: decisiones, errores y pruebas |
| [Trazabilidad del MVP](docs/15_trazabilidad_del_mvp.md) | Cada requisito con su código y su prueba |
| [Instalación y operación](docs/16_instalacion_y_operacion.md) | Instalar, configurar, respaldar, actualizar y resolver problemas |
| [Calidad y pruebas](docs/17_calidad_y_pruebas.md) | Cómo se ejecutan y organizan las pruebas |
| [Guía de uso](docs/18_guia_de_uso.md) | Cada pantalla y un recorrido de prueba rol por rol |
| [Referencia técnica](docs/19_referencia_tecnica.md) | Cómo funciona cada módulo por dentro: modelos, reglas, rutas y comandos |
| [Política de seguridad](SECURITY.md) | Cómo informar de un fallo de seguridad |

---

## Sobre el autor

**Jonathan Castro** — diseño, desarrollo, pruebas y documentación de WorkDesk, de los requisitos a la versión publicada.

- GitHub: [github.com/joonathan-94](https://github.com/joonathan-94)
- LinkedIn: [linkedin.com/in/jonathan-castro-iriarte](https://www.linkedin.com/in/jonathan-castro-iriarte/)

## Licencia

WorkDesk se distribuye con la [licencia MIT](LICENSE). Bootstrap y Bootstrap Icons, incluidos en `src/workdesk/static/vendor/`, conservan su propia licencia MIT.
