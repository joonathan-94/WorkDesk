# WorkDesk — Contexto actual del proyecto

## 1. Propósito

Este archivo resume el estado real y actual de **WorkDesk**: qué existe, cómo está organizado, qué decisiones siguen vigentes y qué viene después. Es el punto de entrada para cualquier persona o herramienta que se incorpore al proyecto, sin depender de conversaciones anteriores.

No reemplaza a la documentación de `docs/`, que tiene el detalle:

- **qué se prometió:** `docs/01` a `docs/11` (visión, requisitos, reglas, casos de uso, datos, arquitectura y diseño);
- **qué existe y qué prueba lo defiende:** `docs/15_trazabilidad_del_mvp.md`;
- **cómo funciona cada pieza hoy:** `docs/19_referencia_tecnica.md`;
- **cómo se llegó aquí** (decisiones, errores y cifras de cada entrega): `docs/14_historial_de_implementacion.md`;
- **instalar, operar, probar y usar:** `docs/16`, `docs/17` y `docs/18`.

Cuando una decisión necesite mayor detalle, se debe consultar el documento correspondiente.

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

Esa evolución futura no debe introducir complejidad prematura en el MVP actual. La gestión de proyectos y tareas está planificada como un módulo de primer nivel, solo para el personal, que se enlaza con los tickets sin cambiar su flujo (`docs/13_evolucion_post_mvp.md`, ola 5; `v2.0.0` a `v2.3.0`). `v2.0.0` ya trajo los proyectos con sus personas y sus tareas, las etiquetas y los campos personalizados, las vistas Lista, Tablero y Tabla con sus vistas guardadas, búsqueda y acciones masivas, «Mis tareas» y el enlace con los tickets y los activos; faltan la planificación, los sprints y los portafolios (`v2.1.0` a `v2.3.0`).

---

# 3. Estado actual

## Versión estable

```text
v2.0.0 — Proyectos I: núcleo, vistas y colaboración
```

La versión `v2.0.0` está implementada, testeada (6597 tests al cerrarla) y documentada (PR #112 a #119): los proyectos del personal con sus tareas, tres vistas, campos propios y su unión con los tickets y los activos.

La versión `v1.2.0` está implementada, testeada (5877 tests al cerrarla) y documentada (PR #107 a #111): el inventario de equipos, quién tiene cada uno, su importación desde un CSV, los equipos de cada ticket y su ciclo de vida.

La versión `v1.1.0`, la primera posterior al MVP, está implementada, testeada (5721 tests al cerrarla), documentada y mergeada en `main` (PR #98 a #104): un tema oscuro con contraste AA en todas las pantallas y la elección de cada persona, guardada en su cuenta. El resumen de sus entregas está más abajo («`v1.1.0`, entrega por entrega»).

La versión `v1.0.0`, el MVP completo, está:

- implementada;
- testeada (5570 tests al cerrarla);
- documentada;
- comprobada en dos instalaciones limpias reales siguiendo el README;
- mergeada en `main` (PR #87 a #96).

Las versiones `v0.1.0 — Fundación técnica`, `v0.2.0 — Usuarios, autenticación completa y RBAC`, `v0.3.0 — Núcleo de tickets`, `v0.4.0 — Asignación, colaboración y ciclo de vida`, `v0.5.0 — SLA y notificaciones internas`, `v0.6.0 — Dashboards y carga de trabajo`, `v0.7.0 — Administración y base de conocimiento`, `v0.8.0 — Reportes, auditoría y backups`, `v0.9.0 — Calidad visual, responsive y accesibilidad`, `v1.0.0`, `v1.1.0 — Tema oscuro`, `v1.2.0 — Activos` y `v2.0.0 — Proyectos I` están etiquetadas.

## Rama estable

```text
main
```

`main` debe representar siempre el estado estable del proyecto.

## Rama de trabajo actual

```text
feature/v210-scheduling
```

La cuarta entrega de `v2.1.0`: la programación con vista previa, la holgura y la ruta crítica. La lista de las ramas y Pull Requests integrados en cada versión está en `docs/14` (sección 5, al final) y en `docs/12_roadmap.md`.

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
| `v1.0.0` | Estabilización y release del MVP: la matriz de trazabilidad de todo el MVP, permisos y seguridad revisados, cada migración probada de ida y vuelta, el log con petición y cuenta, dos instalaciones limpias reales, las capturas, el README con sus guías y la versión visible | 10 | #87 a #96 | 5570 |
| `v1.1.0` | Tema oscuro: la paleta oscura de los 100 tokens, la marca que cambia con el tema, la auditoría de accesibilidad en los dos temas y la elección de cada persona en su cuenta | 7 | #98 a #104 | 5721 |
| `v1.2.0` | Activos: la ficha de cada equipo y su asignación con historial, el importador CSV de activos y usuarios, los equipos de un ticket, y su ciclo de vida con «revisar reemplazo» y los avisos de vida útil y de garantía | 5 | #107 a #111 | 5877 |
| `v2.0.0` | Proyectos: la ficha y sus personas, las tareas con su avance, la Lista, el Tablero y la Tabla, «Mis tareas», los vínculos con tickets y activos, las etiquetas y campos propios, y las vistas guardadas con acciones masivas | 8 | #112 a #119 | 6597 |

Decisiones de las fases que siguen vigentes (cada una con su detalle en `docs/19_referencia_tecnica.md`):

- **Quién ve qué se decide en la consulta**, nunca en la plantilla, y cada condición SQL tiene su política Python equivalente con un test que comprueba que coinciden.
- **Una acción, una pantalla** que funciona sin JavaScript (desde `v0.9.0`, el modal de confirmación la muestra encima como mejora progresiva): 404 si no se ve el ticket y 403 si se ve y no se puede actuar.
- **`change_state` es el único camino que escribe el estado** y los datos de resolución y cierre: «cerrado ⇒ fecha y motivo» no puede romperse.
- **Lo aditivo no sube la versión del ticket** (comentarios, notas, adjuntos, relaciones y solicitantes); la barrera final de concurrencia es `tickets.version`.
- **El SLA es solo del personal** (RN-169) y **un cambio de prioridad nunca reinicia el reloj ni borra un incumplimiento** (RN-88).
- **Un único motor de tiempo laboral** (`worktime.py`) y **un único lugar que decide el calendario vigente** (`resolve_work_calendar`).
- **Siempre se bloquea el ticket primero** (cambios de estado, planificador, reasignación): evita bloqueos mutuos.
- **Ninguna espera con la base es indefinida** (`database.py`): cada consulta, espera de bloqueo y transacción inactiva tiene un tiempo máximo, y una base saturada o caída responde 503 «inténtalo en unos segundos», nunca una página colgada.
- **Los plazos, límites e interruptores se leen con `value_of`** (`configuration.py`): la variable de entorno es solo el valor inicial y el Administrador lo cambia desde la web. Un test impide leerlos directamente de `app.config`.
- **Nada de lo que llega del navegador llega crudo a una consulta** (`query_params.py`, `cleaning.py`, `security/request_checks.py`): un número que no cabe es un 404 o se ignora, y una petición con el carácter nulo se rechaza.
- **Un período nunca se cierra con `now()`**, sino con `closing_time` (`database.py`): `now()` es la hora en que empezó la transacción y puede ser anterior al inicio de lo que se cierra.
- **Sin JavaScript ni estilos en línea:** cada script es un módulo y la política de contenido no admite `'unsafe-inline'`.

## `v1.0.0`, entrega por entrega

La fase 10 no agregó funcionalidades grandes: estabilizó y publicó el MVP. Fueron diez entregas; el resumen técnico de cada una está en `docs/14` (sección 5) y su relato, en la misma `docs/14` (sección 2).

| Entrega | Qué dejó | Pull Request |
| --- | --- | --- |
| 1. Revisión previa y trazabilidad | La matriz de todo el MVP (`docs/15`), vigilada por un test, y siete decisiones de alcance cerradas por escrito | #87 |
| 2. Datos de demostración | Dos personas de la demostración con otro nombre y `seed-demo-tickets` crea las categorías y ubicaciones que necesita | #88 |
| 3. Permisos y seguridad | La matriz de `docs/03` comparada con las políticas, cada ruta con sus roles declarados, la huella de la sesión sin `X-Forwarded-For`, `APP_ENV` cerrado y el token CSRF que dura lo que la sesión | #89 |
| 4. Migraciones, logs y dependencias | Cada migración subida, bajada y vuelta a subir; `req=` y `user=` en cada línea del log; ningún secreto en el log; sin módulos de red | #90 |
| 5. Código y pruebas | Los tres módulos de tests más largos partidos por tema y `scripts/measure_scale.py` | #91 |
| 6. Instalación limpia real | Un clon y una base nuevos siguiendo el README, y `scripts/check_main_flow.py` | #92 |
| 7. Capturas | `scripts/capture_screenshots.py`, las 17 capturas y `workdesk-social-preview-v2.png` | #93 |
| 8. README | El README nuevo, `docs/16` a `docs/18`, la licencia MIT y la prueba de enlaces rotos | #94 |
| 9. Archivos del release | Este resumen (el detalle pasó a `docs/19` y a `docs/14`), `SECURITY.md` y la versión `1.0.0` (`src/workdesk/version.py`) en «Estado del sistema» | #95 |
| 10. Cierre | La revisión de todo, la escala medida otra vez con 20 000 tickets, la última instalación limpia con el README definitivo (con la suite completa dentro del clon), RNF-077 y RNF-087 cerrados, una prueba que impide filas pendientes en la matriz y la etiqueta `v1.0.0` | #96 |

**`CLAUDE.md`, `AGENTS.md` y `.github/copilot-instructions.md`** son archivos de trabajo local: desde la entrega 8 están en `.gitignore` y no se publican.

## `v1.1.0`, entrega por entrega

La primera versión posterior al MVP. `v0.9.0` había dejado cada color en un token; esta versión les dio su valor oscuro, comprobó el contraste en el navegador y dejó que cada persona elija. El relato está en `docs/14` (hito `v1.1.0`) y el diseño, en `docs/11`, sección 41.1.

| Entrega | Qué dejó | Pull Request |
| --- | --- | --- |
| 1. La marca aligerada | Los archivos de marca de 9,35 MB a 2,8 MB, sin un píxel distinto | #98 |
| 2. El cimiento | `theme-state.js` pone el tema en `<html>` antes de pintar, también en el Login y los errores, y una prueba impide que el modo oscuro de Bootstrap pinte por su cuenta | #99 |
| 3. La paleta oscura | Un valor oscuro para cada uno de los 100 tokens de color (primario `#60a5fa` con texto oscuro) y el contraste AA comprobado en los dos temas | #100 |
| 4. La marca y las pantallas propias | El Login, el cambio de contraseña y el isotipo del celular cambian a la variante inversa con el tema, sin descargar la otra | #101 |
| 5. La auditoría en los dos temas | Cada pantalla con cada rol, y lo que se abre en ellas, auditada también en oscuro; dos ajustes de la paleta y cuatro fallos de accesibilidad corregidos | #102 |
| 6. El selector | `usuarios.preferencia_tema` y `POST /account/theme`: «Según el sistema», «Claro» u «Oscuro», desde el menú del usuario o «Mi cuenta», también sin JavaScript | #103 |
| 7. El cierre | Tres capturas en oscuro, la versión `1.1.0` y la documentación de la versión al día | #104 |

## `v1.2.0`, entrega por entrega

El inventario, unido a los tickets. El relato está en `docs/14` (hito `v1.2.0`) y las reglas, en `docs/06`, RN-186 a RN-189.

| Entrega | Qué dejó | Pull Request |
| --- | --- | --- |
| 1. La ficha y la asignación | `/assets`: alta, edición, asignación, devolución y baja, con historial inmutable, y «Mis equipos» en «Mi cuenta» | #107 |
| 2. El importador CSV | `imports/`, común a activos y usuarios: vista previa, todo o nada y contraseñas temporales que se ven una sola vez | #108 |
| 3. Los equipos de un ticket | La tarjeta «Equipos» con los de quien pidió ayuda, y `/tickets/<n>/assets` para los demás | #109 |
| 4. El ciclo de vida | Los tickets de cada equipo, «revisar reemplazo» y los avisos de vida útil y de garantía, configurables | #110 |
| 5. El cierre | `seed-demo-assets`, 22 capturas al día, la escala medida con activos y la versión `1.2.0` | #111 |

## `v2.0.0`, entrega por entrega

El módulo de proyectos, solo para el personal. El relato está en `docs/14` (hito `v2.0.0`), las reglas en `docs/06`, RN-190 a RN-201, y las pantallas en `docs/11`, sección 41.1 ter.

| Entrega | Qué dejó | Pull Request |
| --- | --- | --- |
| 1. Análisis y maquetas | Las reglas, los permisos, el modelo y doce maquetas, sin código | #112 |
| 2. Proyectos y personas | `/projects`: la ficha, los miembros, los estados y el ciclo de vida | #113 |
| 3. Tareas | `/tasks/<n>`: subtareas, avance, conversación, archivos, menciones y avisos | #114 |
| 4. Lista y Tablero | Dos vistas, el panel lateral y el cambio de un dato con «Deshacer» | #115 |
| 5. Tickets y activos | «Mis tareas», las tareas de un ticket y los vínculos | #116 |
| 6. Etiquetas, campos y Tabla | Lo que define cada proyecto y la vista en columnas | #117 |
| 7. Productividad | Vistas guardadas, búsqueda, atajos, novedades y acciones masivas | #118 |
| 8. El cierre | `seed-demo-projects`, 30 capturas al día, la escala medida con proyectos y la versión `2.0.0` | #119 |

## Próximo hito

```text
v2.1.0 — Proyectos II: planificación
```

`v2.0.0`, el núcleo del módulo de proyectos, está completa. `v2.1.0` agrega la planificación en nueve entregas: el diseño y un prototipo del Gantt (hecho, PR #120), las dependencias (hecho, PR #121), el Gantt para ver (hecho, PR #122), la programación con ruta crítica (en curso, PR #123), el Gantt para editar, las líneas base, el calendario, las plantillas y el cierre (`docs/12_roadmap.md`, sección 32; reglas en `docs/06`, RN-202 a RN-209; pantallas en `docs/11`, sección 41.1 quater). De todo esto, en la aplicación existen las dependencias, las fechas calculadas, el Gantt para ver y la programación. De los activos quedan para evaluar con un caso real las licencias de software y la etiqueta con código QR (`docs/13`, sección 7).

`v1.0.0` cierra el MVP: cumple el criterio de salida de la fase 10 (`docs/12_roadmap.md`, sección 23), comprobado en dos instalaciones limpias reales siguiendo el README. Lo siguiente es la evolución posterior al MVP, con su hoja de ruta aprobada el 2026-12-05 (`docs/12_roadmap.md`, sección 32, y `docs/13_evolucion_post_mvp.md`, sección 3): primero las tres prioridades, `v1.1.0` el tema oscuro (hecho, en siete entregas), `v1.2.0` los activos (hecho, en cinco) y `v2.0.0` a `v2.3.0` el módulo de proyectos (`v2.0.0` hecho, en ocho); después, de `v2.4.0` a `v2.8.0`, las mejoras de los tickets. El tiempo real sigue pospuesto: lo sustituye un aviso de novedades por polling. Cada versión empieza como las fases del MVP: medir, cerrar por escrito lo que los documentos no decidan y trabajar en entregas pequeñas.

La fase 10 de `docs/12_roadmap.md` (sección 23) no agregó funcionalidades grandes. Corrigió, amplió las pruebas, revisó permisos, seguridad, migraciones y logs, comprobó una instalación limpia siguiendo el README, agregó capturas y publicó la versión. Su criterio de salida era que alguien que clonara el repositorio pudiera instalarlo, configurarlo, cargar los datos de demostración y usar el flujo principal sin ayuda. Fueron diez entregas (la revisión previa y la matriz de trazabilidad, los datos de demostración, los permisos y la seguridad, las migraciones, los logs y las dependencias, el código y las pruebas, la instalación limpia real, las capturas, el README, los archivos del release y el cierre; la lista completa está en `docs/12`, fase 10).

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

## Mapa de módulos

Cada área es un paquete de `src/workdesk/` con sus rutas, formularios y servicio. El detalle de cada uno está en `docs/19_referencia_tecnica.md`.

| Paquete | Qué hace |
| --- | --- |
| `auth`, `account`, `security` | Inicio de sesión, sesiones, contraseñas, «Mi cuenta», autorización, cabeceras y comprobaciones al arrancar |
| `users`, `groups` | Administración de usuarios y grupos |
| `catalogs` | Categorías, prioridades, ubicaciones, motivos de espera, estados y transiciones |
| `tickets` | El núcleo: creación, listado, detalle, edición, estados, asignación, solicitantes, comentarios, adjuntos, relaciones, bloqueo de edición, reasignación y exportación |
| `sla` | Calendario laboral, políticas por prioridad, períodos y su evaluación en Python y en SQL |
| `notifications` | Avisos internos, su catálogo configurable y la campana |
| `dashboard`, `workload`, `reassignment`, `reports` | Dashboards por rol, carga de trabajo, reasignación masiva y reportes |
| `assets` | Activos tecnológicos: ficha, asignación con historial, baja y ciclo de vida (`v1.2.0`) |
| `imports` | El importador CSV común; cada área declara sus columnas (`v1.2.0`) |
| `projects` | Proyectos: ficha, personas, estados de sus tareas, etiquetas y campos personalizados, vistas Lista, Tablero, Tabla y Gantt (`v2.1.0`), vistas guardadas, historial y ciclo de vida (`v2.0.0`) |
| `tasks` | Las tareas: avance, conversación, menciones, archivos, vencimientos, vínculos con tickets y activos, y «Mis tareas» (`v2.0.0`) |
| `attached_files.py` | Lo común a los archivos de tickets, tareas y proyectos |
| `knowledge` | Base de conocimiento, vínculos con tickets y sugerencias |
| `audit`, `backups`, `system`, `admin` | Auditoría, respaldos y restauración, estado del sistema, hub y configuración |
| `cli`, `seeds`, `scheduler.py` | Comandos, datos iniciales y de demostración, y el planificador |
| `worktime.py`, `configuration.py`, `settings.py`, `database.py` | El motor de tiempo laboral, los parámetros administrables y la conexión con la base |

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
│       ├── assets/
│       ├── audit/
│       ├── auth/
│       ├── backups/
│       ├── catalogs/
│       ├── cli/
│       ├── dashboard/
│       ├── groups/
│       ├── imports/
│       ├── knowledge/
│       ├── main/
│       ├── models/
│       ├── notifications/
│       ├── projects/
│       ├── reassignment/
│       ├── reports/
│       ├── security/
│       ├── seeds/
│       ├── sla/
│       ├── tasks/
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
│       │   ├── assets/
│       │   ├── auth/
│       │   ├── catalogs/
│       │   ├── errors/
│       │   ├── groups/
│       │   ├── imports/
│       │   ├── layouts/
│       │   ├── main/
│       │   ├── notifications/
│       │   ├── projects/
│       │   ├── reports/
│       │   ├── sla/
│       │   ├── tasks/
│       │   ├── tickets/
│       │   └── users/
│       ├── __init__.py
│       ├── attached_files.py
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
│       ├── version.py         # la versión de WorkDesk (2.0.0), que muestra «Estado del sistema»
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
├── SECURITY.md              # cómo informar de un fallo de seguridad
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

Los 19 parámetros numéricos (sesión, autenticación, comentarios, reapertura, cierre automático, bloqueo de edición, planificador, carga de trabajo, adjuntos, duplicados y activos) y los 4 interruptores (SLA, cierre automático, ubicación obligatoria y proyectos) se definen una sola vez en `src/workdesk/settings.py` (nombre, clave de la tabla `configuracion`, valor por defecto y rango) y `create_app` los valida todos al iniciar. Las variables de entorno son su valor inicial: rigen mientras el Administrador no elija otro valor en la tabla `configuracion` (`v0.7.0`, entrega 2), y el código siempre lee con `value_of` (ver «Configuración administrable» en `docs/14_historial_de_implementacion.md`, sección 5).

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
PROJECTS_ENABLED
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
ASSET_REVIEW_TICKETS
ASSET_WARRANTY_NOTICE_DAYS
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
WORKDESK_DEMO_PASSWORD
```

`WORKDESK_DEMO_PASSWORD` es opcional y solo de desarrollo: la contraseña común de `seed-demo`, para ejecutarlo sin que la pida.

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
PROJECTS_ENABLED=true
DUPLICATE_WINDOW_DAYS=30
DUPLICATE_MIN_WORDS=2
ASSET_REVIEW_TICKETS=3
ASSET_WARRANTY_NOTICE_DAYS=30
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

Existen actualmente cuarenta y dos migraciones:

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
add_theme_preference_to_users
create_assets_tables
create_ticket_assets_table
add_asset_lifecycle_notices
create_projects_tables
create_tasks_tables
create_ticket_tasks_and_task_links
create_project_labels_and_custom_fields
create_saved_views_and_task_search
create_task_dependencies
allow_saving_gantt_views
add_fixed_dates_to_tasks
```

Alembic no detecta las secuencias de PostgreSQL: `create_tickets_tables` crea a mano `tickets_public_id_seq` (identificador público de los tickets) `create_projects_tables`, `proyectos_public_id_seq`, y `create_tasks_tables`, `tareas_public_id_seq`, antes de la tabla que la usa, y las eliminan en el `downgrade`. Cualquier migración autogenerada que dependa de una secuencia nueva debe completarse igual.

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

# 11. Módulos funcionales

Lo esencial de cada área; su funcionamiento completo (modelos, reglas, rutas y pantallas) está en `docs/19_referencia_tecnica.md`, con el mismo nombre de sección.

- **Usuarios** (`usuarios`): `username` y `email` únicos, `token_version` para invalidar sesiones, bloqueo por intentos fallidos y desactivación lógica (nunca se borran). Solo el Administrador los gestiona; siempre queda al menos un Administrador activo. Ver «Usuarios» y «Gestión de usuarios (Administrador)».
- **Auditoría administrativa** (`auditoria_administrativa`, `audit/service.py`, `record_admin_event`): de solo añadir, sin commit propio, con vocabulario cerrado (`AuditAction`) y sin datos sensibles. Los accesos van aparte, en `eventos_autenticacion`. Ver «Auditoría administrativa».
- **Catálogos:** estados (seis, estructurales), prioridades (cuatro, con su tono fijo), categorías (`SIN_CLASIFICAR` siempre existe), ubicaciones, motivos de cierre y de espera, tipos de relación y transiciones; `seed-catalogs` los carga sin pisar lo que cambió el Administrador. Ver «Catálogos de tickets».
- **Tickets:** número público por secuencia de PostgreSQL, control optimista con `version`, solicitantes y técnicos como relaciones temporales, historial de solo añadir con visibilidad por evento, comentarios y notas internas, adjuntos con firma de bytes, relaciones y duplicados, bloqueo temporal de edición, resolución, validación, cierre y reapertura por un único camino (`change_state`). Ver «Modelo de tickets» y siguientes.
- **Tiempo laboral y SLA:** un solo motor (`worktime.py`), un calendario versionado y administrable, una política por prioridad y períodos que continúan el consumo (nunca se reinicia el reloj). El estado del SLA tiene su equivalente SQL probado. Ver «Tiempo laboral» a «Indicadores de SLA».
- **Notificaciones internas:** solo para usuarios activos, sin copiar contenido, con quién recibe qué decidido en `notifications/events.py`. Ver «Notificaciones internas».
- **Proyectos** (`proyectos`, solo el personal, `v2.0.0`): privados o de equipo, con Responsables y Miembros, estados de tarea, etiquetas y campos personalizados propios, y un único camino que cambia su estado. Uno terminado o archivado es de solo lectura, y solo se elimina si nunca tuvo contenido. Las vistas se guardan, para uno o para el proyecto. Ver «Proyectos», «Etiquetas, campos y Tabla» y «Vistas guardadas, búsqueda, selección y novedades».
- **Tareas** (`tareas`, `v2.0.0`): hasta tres niveles, avance que se calcula y no se guarda, y un historial de solo añadir común con el proyecto. Los comentarios y archivos son las mismas tablas de los tickets, con un solo dueño por fila. Cada dato se cambia en su lugar desde la Lista, el Tablero y la Tabla, y el último cambio propio se puede deshacer; también se cambian hasta 100 a la vez, cada una con su permiso y su versión. También las hay de un ticket: solo pendientes o hechas, invisibles para el Solicitante, y con alguna pendiente el ticket no se resuelve. Una tarea de proyecto se vincula con tickets y activos. Desde `v2.1.0`, una puede esperar a otra (avisa, no impide), las fechas de una con subtareas se calculan y el Gantt las dibuja con sus flechas. Al mover una, una vista previa muestra cuáles se desplazan antes de aplicarlo; cada una tiene su holgura, y las que no tienen forman la ruta crítica. Ver «Tareas», «Dependencias y fechas calculadas», «Programación, holgura y ruta crítica», «El Gantt», «Lista y Tablero» y «Mis tareas, tickets y activos».
- **Planificador** (`run-scheduler`): avisos de SLA, de activos y de tareas, cierre automático y retención, cada elemento en su transacción y sin duplicar nada. Ver «Planificador».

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

## Operaciones de contraseña, cambio obligatorio y «Mi cuenta»

`auth/credentials.py` cambia, asigna y restablece contraseñas sin hacer commit y sin guardar nunca la contraseña ni su hash en la auditoría. Mientras `debe_cambiar_password` sea verdadero, toda ruta lleva a `/account/password`. «Mi cuenta» (`/account`) deja editar solo el contacto propio y elegir el tema (`POST /account/theme`, desde `v1.1.0`) y los atajos de teclado. Detalle en `docs/19_referencia_tecnica.md`.

---

# 15. Sesiones

Flask-Login con la cookie `workdesk_session` (`__Host-workdesk_session` por HTTPS), `HttpOnly`, `SameSite=Lax` y `Secure` configurable. La sesión queda atada a la IP y al navegador (`session_protection = "strong"`, con una huella propia que no usa `X-Forwarded-For`), caduca por inactividad (`SESSION_IDLE_MINUTES`, 30) y por duración (`SESSION_MAX_HOURS`, 8), y se invalida al cambiar `token_version` (contraseña, rol o desactivación). El login y el logout vacían la sesión entera; la consulta de la campana no cuenta como actividad. Detalle en `docs/19_referencia_tecnica.md` («Sesiones») y sus límites conocidos en `docs/10`, sección 60.

En desarrollo local por HTTP: `SESSION_COOKIE_SECURE=false`; con HTTPS: `true`.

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
POST       /account/theme
POST       /account/shortcuts
GET        /admin
GET        /users
GET, POST  /users/new
GET, POST  /users/import
GET        /users/import/template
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
GET        /admin/project-types
GET, POST  /admin/project-types/new
GET, POST  /admin/project-types/<id>/edit
GET, POST  /admin/project-types/<id>/deactivate
GET, POST  /admin/project-types/<id>/activate
GET        /admin/task-types
GET, POST  /admin/task-types/new
GET, POST  /admin/task-types/<id>/edit
GET, POST  /admin/task-types/<id>/deactivate
GET, POST  /admin/task-types/<id>/activate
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
GET        /assets
GET, POST  /assets/new
GET, POST  /assets/import
GET        /assets/import/template
GET        /assets/<id>
GET, POST  /assets/<id>/edit
POST       /assets/<id>/assign
GET, POST  /assets/<id>/return
GET, POST  /assets/<id>/retire
GET, POST  /assets/<id>/restore
GET        /projects
GET, POST  /projects/new
GET        /projects/<id>
GET, POST  /projects/<id>/edit
GET, POST  /projects/<id>/status/<accion>
GET, POST  /projects/<id>/archive
GET, POST  /projects/<id>/unarchive
GET, POST  /projects/<id>/delete
POST       /projects/<id>/favorite
GET        /projects/<id>/settings
POST       /projects/<id>/members/add
POST       /projects/<id>/members/<member_id>/role
GET, POST  /projects/<id>/members/<member_id>/remove
GET, POST  /projects/<id>/states/new
GET, POST  /projects/<id>/states/<state_id>/edit
POST       /projects/<id>/states/<state_id>/move
GET, POST  /projects/<id>/states/<state_id>/deactivate
POST       /projects/<id>/states/<state_id>/activate
GET, POST  /projects/<id>/labels/new
GET, POST  /projects/<id>/labels/<label_id>/edit
GET, POST  /projects/<id>/labels/<label_id>/archive
POST       /projects/<id>/labels/<label_id>/restore
GET, POST  /projects/<id>/fields/new
GET, POST  /projects/<id>/fields/<field_id>/edit
POST       /projects/<id>/fields/<field_id>/move
GET, POST  /projects/<id>/fields/<field_id>/archive
POST       /projects/<id>/fields/<field_id>/restore
GET, POST  /projects/<id>/views/new
GET, POST  /projects/<id>/views/<view_id>/edit
POST       /projects/<id>/views/<view_id>/update
GET, POST  /projects/<id>/views/<view_id>/delete
GET        /projects/<id>/files
POST       /projects/<id>/files/add
GET        /projects/<id>/files/archive
GET        /projects/<id>/files/<file_id>/download
GET        /projects/<id>/files/<file_id>/preview
GET, POST  /projects/<id>/files/<file_id>/delete
GET        /projects/<id>/history
GET        /projects/<id>/list
GET        /projects/<id>/board
GET        /projects/<id>/table
GET        /projects/<id>/gantt
GET, POST  /projects/<id>/tasks/new
GET, POST  /projects/<id>/tasks/from-assets
GET, POST  /projects/<id>/tasks/bulk/<field>
GET        /projects/<id>/news
GET        /tasks/<id>
GET, POST  /tasks/<id>/edit
GET, POST  /tasks/<id>/fields/<field>
POST       /tasks/<id>/undo
GET        /tasks/<id>/panel
GET        /tasks/<id>/news
GET, POST  /tasks/<id>/block
POST       /tasks/<id>/unblock
POST       /tasks/<id>/follow
POST       /tasks/<id>/steps/add
POST       /tasks/<id>/steps/<step_id>/toggle
POST       /tasks/<id>/steps/<step_id>/remove
POST       /tasks/<id>/comments
GET, POST  /tasks/<id>/comments/<comment_id>/edit
GET, POST  /tasks/<id>/comments/<comment_id>/delete
POST       /tasks/<id>/files
GET        /tasks/<id>/links
POST       /tasks/<id>/links/<kind>/add
GET, POST  /tasks/<id>/links/<kind>/<link_id>/remove
POST       /tasks/<id>/dependencies/add
GET, POST  /tasks/<id>/dependencies/<dependency_id>/edit
GET, POST  /tasks/<id>/dependencies/<dependency_id>/remove
GET        /my-tasks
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
GET        /tickets/<public_id>/assets
POST       /tickets/<public_id>/assets/add
GET, POST  /tickets/<public_id>/assets/<link_id>/remove
GET, POST  /tickets/<public_id>/tasks/new
GET, POST  /tickets/<public_id>/tasks/<task_number>/edit
POST       /tickets/<public_id>/tasks/<task_number>/done
GET, POST  /tickets/<public_id>/tasks/<task_number>/remove
GET        /tickets/<public_id>/project-tasks
POST       /tickets/<public_id>/project-tasks/add
GET        /tickets/<public_id>/project-tasks/new
GET, POST  /tickets/<public_id>/project-tasks/<link_id>/remove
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

`/dashboard`, `/account`, `/account/password` y todas las rutas `/tickets...` requieren autenticación. En los tickets la autorización va más allá del login (ver "Creación y detalle de tickets" en `docs/19_referencia_tecnica.md` y "Edición de tickets"): el detalle y las pantallas de edición responden 404 a quien no puede ver el ticket, y las de edición, prioridad y solicitantes responden 403 a quien lo ve pero no puede usarlas (el Solicitante). En los comentarios, una nota interna que el usuario no puede ver responde 404 y editar o eliminar uno ajeno (o propio fuera de plazo), 403.

`/account` es "Mi cuenta" (ver "Mi cuenta" en `docs/19_referencia_tecnica.md`). `/account/password` permite al usuario cambiar su propia contraseña (ver "Cambio de contraseña propio y cambio obligatorio" en `docs/19_referencia_tecnica.md`).

Las rutas `/notifications...` las ven los cuatro roles, cada uno las suyas: una notificación ajena responde 404 como una inexistente (ver "Notificaciones internas" en `docs/19_referencia_tecnica.md`).

`/admin`, todas las rutas `/admin/...` (categorías, prioridades, ubicaciones y motivos de espera, ver "Administración de catálogos" en `docs/19_referencia_tecnica.md`, estados y transiciones, ver "Administración de estados y transiciones" en `docs/19_referencia_tecnica.md`, y SLA, ver "Calendario laboral administrable" en `docs/19_referencia_tecnica.md` y "Políticas de SLA") y todas las rutas `/users` requieren el rol Administrador. Las rutas `/groups...` requieren Administrador o Supervisor (403 al resto) y, dentro, cada acción se vuelve a comprobar (ver "Grupos" en `docs/19_referencia_tecnica.md`) (403 para otros roles autenticados y redirección al login para anónimos). `/admin` es el hub de administración (ver "Layout y navegación"). No existe ruta de alta de prioridades (`/admin/priorities/new`): son exactamente cuatro.

Una prueba automática (`tests/test_route_protection.py`) recorre todas las rutas registradas y exige que, sin sesión, todas redirijan al login (salvo `/login`, `/health` y `static`) y que toda ruta POST rechace una petición sin token CSRF. Una ruta nueva queda cubierta sin tocar el test.

El dashboard del Solicitante es el definitivo (ver «Dashboard del Solicitante» en `docs/19_referencia_tecnica.md`); el del personal está descrito en «Dashboard operacional del personal».

---

# 17 bis. Layout y navegación

`templates/layouts/app.html` es el layout de las pantallas autenticadas (barra lateral contraíble, barra superior con la campana y el buscador). La navegación se define en `navigation.py` y se filtra por rol en el servidor: las opciones no autorizadas no llegan al navegador, aunque cada ruta comprueba su autorización por sí misma. El hub de administración está en `admin/hub.py`. Los colores solo salen de los tokens `--wd-*` de `static/css/app.css`. Detalle en `docs/19_referencia_tecnica.md` («Layout y navegación»).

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

La variante principal es la del tema claro.

En el tema oscuro (`v1.1.0`, entrega 4) la marca pasa a `workdesk-login-brand-inverse.svg`: la plantilla lleva las dos variantes y `app.css` oculta la que no corresponde al tema.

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

Las rutas JSON son consultas del propio JavaScript, con una forma de error común (`responses.py`). Todas las respuestas llevan las cabeceras de seguridad de `security/headers.py`, con una política de contenido sin nada en línea. Detalle en `docs/19_referencia_tecnica.md` («Respuestas JSON y cabeceras de seguridad»).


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
python -m flask --app src.workdesk seed-demo-assets
python -m flask --app src.workdesk seed-demo-projects
python -m flask --app src.workdesk backup-create
python -m flask --app src.workdesk backup-verify [<respaldo>]
python -m flask --app src.workdesk backup-list
python -m flask --app src.workdesk backup-restore <respaldo> [--accept-other-key] [--skip-safety-backup] [--ignore-connections]
```

Los comandos viven en el paquete `src/workdesk/cli/`, un módulo por área (`setup`: `seed-roles`, `seed-catalogs` y `create-admin`; `demo`: los tres `seed-demo*` de usuarios, tickets y notificaciones; `knowledge`: `seed-demo-articles`; `assets`: `seed-demo-assets`; `projects`: `seed-demo-projects`; `sla`: `sla-rebuild` y `sla-status`; `scheduling`: `run-scheduler`; `backups`: `backup-create`, `backup-verify` y `backup-list`; `restore`: `backup-restore`), y `register_commands` los registra todos desde la Application Factory. Solo orquestan: la lógica está en los servicios.

El detalle de cada comando (qué carga, qué valida y cómo se comporta) está en `docs/19_referencia_tecnica.md`, «Detalle de los comandos».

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
- **Regla escalonada** (2026-12-06, detalle en `docs/17`): en cada commit, Ruff y los tests del área tocada (solo documentación: `test_docs_coherence`); **la suite completa** cuando la entrega toca algo compartido (modelos o migraciones, seguridad, rutas o permisos, plantillas base, tokens, infraestructura de tests) y al cerrar cada versión.

## Estado actual de la suite

```text
6859 tests (unos 15 min con `-n 6`; en Windows se salta uno, el de los permisos de POSIX; sin Playwright o sin el navegador se saltan también los de los cinco módulos `test_browser*`; varía con la carga del equipo)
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
# La suite completa, en paralelo (si la entrega toca algo compartido y al cerrar una versión)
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

- tema claro como referencia, y su tema oscuro;
- sidebar oscuro;
- densidad intermedia;
- espaciado consistente;
- bordes de 1 px;
- radio aproximado de 8 px;
- sombras sutiles;
- foco visible;
- badges suaves;
- tema claro y oscuro (`v1.1.0`), elegido por cada persona: los colores nuevos usan tokens `--wd-*` con su valor en los dos temas, nunca valores fijos (`docs/11`, sección 41.1);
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
- variantes inversas → la barra lateral y el panel del Login (oscuros siempre) y, en el tema oscuro (`v1.1.0`), la marca del Login en el celular, el cambio de contraseña obligatorio y el isotipo de la barra superior del celular;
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

## Referencia técnica

```text
docs/19_referencia_tecnica.md
```

Cómo funciona hoy cada módulo: modelos, reglas, rutas, pantallas y comandos. Antes de modificar un área, leer su sección.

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

`v0.1.0`, `v0.2.0 — Usuarios, autenticación completa y RBAC`, `v0.3.0 — Núcleo de tickets`, `v0.4.0 — Asignación, colaboración y ciclo de vida`, `v0.5.0 — SLA y notificaciones internas`, `v0.6.0 — Dashboards y carga de trabajo`, `v0.7.0 — Administración y base de conocimiento`, `v0.8.0 — Reportes, auditoría y backups` y `v0.9.0 — Calidad visual, responsive y accesibilidad` y `v1.0.0 — Estabilización y release del MVP` están completas: el MVP está terminado. Después del MVP, `v1.1.0 — Tema oscuro`, `v1.2.0 — Activos` y `v2.0.0 — Proyectos I` también están completas. Lo que dejó cada una está en «Historial de versiones» y con detalle en `docs/14_historial_de_implementacion.md`; lo siguiente es la evolución posterior al MVP (ver "Próximo hito").

## Pendiente para la siguiente fase

Nada del MVP (`v0.2.0` a `v1.0.0`). Lo que falta pertenece a la evolución posterior (lo que el MVP deja preparado o pendiente está en "Próximo hito"):

- las opciones de navegación y del hub de administración se añaden cuando existan sus pantallas (`navigation.py` y `admin/hub.py`);
- las políticas de autorización adicionales se incorporan con cada módulo;
- el tema oscuro está hecho (`v1.1.0`): todo color sale de un token con su valor en los dos temas, y la auditoría de accesibilidad recorre cada pantalla en los dos;
- después del MVP, según la hoja de ruta aprobada (`docs/12`, sección 32, y `docs/13_evolucion_post_mvp.md`, sección 3): tema oscuro (`v1.1.0`, hecho), activos (`v1.2.0`, hecho), un módulo de primer nivel de proyectos y tareas, solo para el personal (`v2.0.0`, hecho, a `v2.3.0`), y después productividad de tickets, base de conocimiento, operación, automatización e ITSM (`v2.4.0` a `v2.8.0`); ninguna interfiere con el MVP.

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