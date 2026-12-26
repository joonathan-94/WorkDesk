# 17. Calidad y pruebas

Cómo se ejecutan y se organizan los tests de WorkDesk, cómo se aísla cada uno de la base de desarrollo y qué comprueba el análisis estático. El relato de cada prueba importante (qué defiende, qué error destapó y con qué mutaciones se validó) está en `14_historial_de_implementacion.md`; el estado de cada requisito y la prueba que lo defiende, en `15_trazabilidad_del_mvp.md`.

---

## Tests

WorkDesk utiliza `pytest`.

La suite dispone actualmente de:

```text
5570 tests
```

Los tests cubren, por área (la tabla de más abajo las lista): autenticación y sesiones; usuarios y autorización; catálogos; el núcleo de tickets y todo su ciclo de vida (con las carreras entre dos personas probadas con dos hilos); SLA, calendario laboral y planificador; notificaciones internas; los comandos que cargan datos de demostración; y la plataforma.

Hay siete redes de seguridad que no dependen de recordar nada al añadir código:

- **`tests/test_route_protection.py` y `tests/test_route_authorization.py`** recorren el mapa de rutas real: toda ruta exige sesión, toda ruta POST exige token CSRF, el ticket ajeno responde 404 y el rol sin permiso, 403. Una ruta nueva queda cubierta sin tocar el test.
- **`tests/test_pages_smoke.py`** abre todas las pantallas con los 108 tickets de demostración para cada rol y vigila un **presupuesto de consultas** por petición: si una pantalla empieza a hacer una consulta por fila, falla aunque funcione bien con pocos datos.
- **`tests/test_migrations.py`** comprueba que las migraciones suben, coinciden con los modelos (`db check`), bajan y vuelven a subir, y que una instalación construida **solo con ellas** sigue los pasos de la [guía de instalación](16_instalacion_y_operacion.md) y deja lo esperado en la base de datos (secuencias, valores por defecto y restricciones, que `db check` no ve).
- **`tests/test_docs_coherence.py`** exige que cada variable de entorno, comando propio, migración y ruta figuren en la [guía de instalación](16_instalacion_y_operacion.md), `.env.example` y `PROJECT_CONTEXT.md`, y que la matriz de trazabilidad (`15_trazabilidad_del_mvp.md`) cubra cada requisito.
- **`tests/test_security_headers.py`** vigila las cabeceras de seguridad de todas las respuestas y la forma común de los errores JSON.
- **`tests/test_data_integrity.py`** recorre el esquema: ninguna clave foránea borra en cascada y toda tabla de eventos (auditoría, historial y las que vengan) rechaza que se modifiquen o borren sus filas. Una tabla nueva queda cubierta sin tocar el test.
- **`tests/test_browser_views.py`** hace lo mismo con la Lista, el Tablero y la Tabla: arrastrar, cambiar un dato en su lugar, deshacer y el panel lateral, también con el teclado y sin JavaScript. **`tests/test_browser_work.py`**, con «Mis tareas», las tareas de un ticket y los vínculos. **`tests/test_browser_productivity.py`**, con las vistas guardadas, la selección de varias tareas, los atajos y el aviso de novedades. **`tests/test_browser_gantt.py`**, con el Gantt: además de su uso, traza 39 cronogramas (`tests/gantt_routes_audit.js`) y falla si una flecha pasa por detrás de una barra ajena o entra por el lado equivocado.
- **`tests/test_browser.py`** abre WorkDesk en un navegador de verdad (Playwright, con el Edge del equipo): cada pantalla con cada rol, sin errores de JavaScript ni violaciones de la política de contenido, y una prueba por cada script propio. También comprueba el tema: cómo se aplica antes de pintar, que el modo oscuro de Bootstrap no aporta ningún color propio (los del tema oscuro son los tokens) y, desde `v1.1.0`, que cada pantalla y lo que se abre en ella (menús, modal, aviso, visor de imágenes) pasan la auditoría de accesibilidad en los dos temas. Así se descubrió que la casilla «marcar todos» de la reasignación nunca había funcionado.

El detalle de qué cubre cada módulo y cuántos tests aportó cada entrega está en [`docs/14_historial_de_implementacion.md`](14_historial_de_implementacion.md).

Para ejecutarlos hacen falta el entorno virtual activo, PostgreSQL en ejecución, la base `workdesk_test` creada y `TEST_DATABASE_URL` definida en `.env` (ver [Configuración de PostgreSQL](16_instalacion_y_operacion.md#configuración-de-postgresql) y [Variables de entorno](16_instalacion_y_operacion.md#variables-de-entorno)). No hace falta aplicar migraciones ni cargar datos: la suite crea sus propias tablas. `requirements-dev.txt` trae lo necesario, incluido `pytest-xdist` para ejecutarla en paralelo y Playwright para las pruebas en el navegador. Esas pruebas usan el **Microsoft Edge** que trae Windows, sin descargar navegadores; si no está, se saltan (como las de los respaldos sin `pg_dump`). Para usar otro: `WORKDESK_TEST_BROWSER=chrome`, o `chromium` después de `playwright install chromium`.

### Ejecutar los tests

| Qué quieres | Comando |
| --- | --- |
| **La suite completa** (si la entrega toca algo compartido y al cerrar una versión), en paralelo | `python -m pytest -n 6` |
| La suite completa, en serie | `python -m pytest` |
| Solo un área | `python -m pytest -m sla` |
| Varias áreas | `python -m pytest -m "tickets or notifications"` |
| Solo los tests que no usan la base de datos (segundos) | `python -m pytest -m unit` |
| Un archivo o un solo test | `python -m pytest tests/test_worktime.py` · `python -m pytest tests/test_worktime.py::nombre_del_test` |
| Solo lo que falló la última vez | `python -m pytest --lf` |
| Los 10 tests más lentos | `python -m pytest --durations=10` |

Cada test lleva el marcador de su **área** (la lista de módulos de cada una está en `tests/areas.py`):

| Área | Qué cubre |
| --- | --- |
| `platform` | La aplicación, las rutas, el layout, el formato, los comandos, la auditoría y la propia suite |
| `auth` | Autenticación, sesiones, contraseñas, roles y «Mi cuenta» |
| `users` | Administración de usuarios |
| `groups` | Grupos, miembros y supervisores responsables |
| `catalogs` | Catálogos de tickets, motivos de espera, estados y transiciones |
| `tickets` | El núcleo de tickets y todo su ciclo de vida |
| `knowledge` | La base de conocimiento: artículos, permisos y búsqueda |
| `dashboards` | Los dashboards por rol y la carga de trabajo |
| `reports` | Los reportes operativos, sus definiciones y la exportación a CSV y Excel |
| `backups` | Los respaldos, la restauración, el estado del sistema y la retención |
| `sla` | Tiempo laboral, calendario, políticas y períodos de SLA |
| `notifications` | Notificaciones internas y los avisos por eventos |
| `seeds` | Los comandos que cargan datos de demostración |
| `browser` | WorkDesk en un navegador de verdad: JavaScript, política de contenido y caché |
| `unit` | Se asigna sola a los tests que no usan la base de datos |

**Qué correr mientras desarrollas.** Las áreas se apoyan unas en otras (los servicios de tickets alimentan al SLA, a los avisos y a los datos de demostración), así que según lo que toques basta con:

| Si tocas | Corre |
| --- | --- |
| `tickets/` | `-m "tickets or sla or notifications or seeds"` |
| `sla/` o `worktime.py` | `-m "sla or tickets or seeds"` |
| `notifications/` | `-m "notifications or tickets"` |
| `auth/`, `security/` o `account/` | `-m "auth or platform"` |
| `users/`, `groups/` o `catalogs/` | `-m "users or groups or catalogs"` |
| `seeds/` | `-m seeds` |
| Una plantilla, CSS o JavaScript | El área de esa pantalla, `-m platform` y `-m browser` |
| Modelos o migraciones | La suite completa |
| Solo documentación | `tests/test_docs_coherence.py` |

**Cuándo correr qué** (regla escalonada, 2026-12-06). Correr la suite completa en cada entrega cuesta unos 7 minutos y no aporta nada cuando el cambio no sale de su área, así que:

| La entrega... | En cada commit corre |
| --- | --- |
| Solo cambia documentación | `python -m pytest tests/test_docs_coherence.py` (y `-m platform` si cambia el README o los enlaces) |
| Toca una funcionalidad o un área | Ruff y los tests del área, según la tabla de arriba |
| Toca algo **compartido**: modelos o migraciones, seguridad y autenticación, rutas o permisos, plantillas base, `app.css` o los tokens, la infraestructura de `tests/` | Ruff y **la suite completa** (`python -m pytest -n 6`) |
| Cierra una versión (la última entrega de `v1.2.0`, `v2.0.0`...) | Ruff y **la suite completa**, antes del Pull Request del cierre |

Ante la duda de si un cambio es compartido, se trata como compartido. Las redes de seguridad que recorren todo el sistema (`test_route_protection`, `test_pages_smoke`, `test_migrations`, `test_browser`) existen para que una entrega no rompa otra área sin avisar: por eso la suite completa sigue siendo obligatoria en los dos últimos casos.

**Cuánto tarda la suite completa** (medido en el equipo de desarrollo del proyecto, con 6 núcleos físicos): unos **14 min en paralelo** (`-n 6`) con los 6597 tests de `v2.0.0`, incluidas las pruebas en el navegador (el ensayo del tema oscuro en cada pantalla suma unos 35 s y, desde `v1.1.0`, la auditoría de cada pantalla también en oscuro, unos dos minutos de navegador repartidos entre los procesos); varía con lo que esté haciendo el equipo a la vez. Con los 5877 de `v1.2.0` eran entre 7 min 56 s y 11 min 19 s, con los 5721 de `v1.1.0` eran entre 7 min 40 s y 9 min 30 s, con los 5570 de `v1.0.0` eran unos 7 min y con los 4746 de `v0.8.0` eran 4 min 12 s. Ha tenido dos optimizaciones medidas. La primera, con unos 3000 tests, la bajó de unos 34 minutos a unos 4 en paralelo. Después creció con las pruebas de pantallas con datos reales, de migraciones y de instalación limpia, hasta 6 min 54 s con 4728 tests. La segunda (`v0.8.0`, entrega 2) la devolvió a 4 min 12 s reutilizando las conexiones entre tests y abaratando Argon2id solo en la suite (ver [Cómo se aísla cada test](#cómo-se-aísla-cada-test)). La prueba más larga es la de instalación limpia (unos 30 s), porque lanza los comandos reales. El número de procesos de `-n` conviene que sea el de núcleos físicos de tu equipo: con más no se gana tiempo (medido al optimizar: 4 procesos: 5 min; 6: 4,3 min; 8: 4,2 min; 12: 4,5 min). Con `pytest-xdist` el reparto por defecto es el mejor (`--dist worksteal` no mejoró nada).

Un módulo de tests nuevo debe añadirse a `tests/areas.py`: si no pertenece a ningún área, la recolección de pytest falla diciéndolo (así ninguno queda fuera de las ejecuciones por área).

### Cómo se aísla cada test

Los tests utilizan exclusivamente:

```text
workdesk_test
```

La protección es `checked_database_url` (en `tests/database.py`): si la base de `TEST_DATABASE_URL` no se llama `workdesk_test`, la suite se niega a ejecutarse, y todo lo que crea o vacía tablas la llama antes de tocar nada. `tests/test_suite_infrastructure.py` comprueba que rechaza cualquier otra base (por ejemplo, `workdesk_dev`).

Preparar una base limpia para cada uno de los miles de tests era lo que más tiempo consumía (el 83 % del total en una muestra medida), así que la suite trabaja así:

- **El esquema se crea una vez** por sesión (una vez por proceso al ejecutar en paralelo) y se elimina al terminar.
- **Entre un test y el siguiente solo se vacían las tablas que quedaron con filas** y se reinician las secuencias: cada test sigue empezando con la base vacía y los identificadores en 1. No se envuelve cada test en una transacción que se deshace, porque la aplicación y los tests dependen de confirmaciones reales (`now()` cambia entre transacciones y los tests con hilos usan conexiones distintas).
- **Los estados caros de construir se guardan en una instantánea.** Los 108 tickets de demostración se cargan una vez por proceso (unos 6 s) y cada test restaura una copia exacta en milisegundos.
- **En paralelo, cada proceso trabaja en su propio esquema de PostgreSQL** (`wd_test_gw0`, `wd_test_gw1`...) dentro de la misma base `workdesk_test`: no hay que crear bases nuevas y la protección sigue valiendo.
- **Las conexiones a PostgreSQL se reutilizan entre tests.** Cada test tiene su aplicación y su motor de SQLAlchemy, pero toma las conexiones de una reserva del proceso: en Windows, abrir una cuesta unos 54 ms (PostgreSQL crea un proceso por conexión). Al terminar el test, cada conexión vuelve a la reserva limpia: sin transacción abierta, con la configuración de sesión restablecida y sin bloqueos. Una prueba comprueba que el test siguiente la encuentra así.
- **Argon2id barato, solo en la suite.** Los tests inician sesión miles de veces, y con los parámetros de producción (64 MiB, 3 pasadas y 4 hilos) en seis procesos a la vez los hilos competían por los núcleos. La suite usa Argon2id con parámetros mínimos: sigue siendo el mismo algoritmo y el mismo código de login, pero cuesta milisegundos. La producción no cambia: una prueba comprueba los parámetros reales (`build_password_hasher`) contra el mínimo de OWASP, y los comandos que las pruebas de migraciones lanzan en otro proceso usan los reales.
- **El hash de la contraseña de prueba se calcula una sola vez** por proceso.

Ejecuta **una sola suite a la vez**: todas comparten `workdesk_test` (y, en paralelo, los mismos nombres de esquema), de modo que dos ejecuciones simultáneas se estorban y fallan de forma aleatoria.

---

## Calidad de código

WorkDesk utiliza Ruff para análisis estático.

Ejecutar:

```bash
ruff check src/workdesk tests
```

El objetivo es mantener el código libre de errores básicos de estilo, imports innecesarios y determinados problemas detectables de forma automática.

`ruff.toml` conserva las reglas por defecto de Ruff y añade un límite de complejidad para `src/workdesk`: ninguna función supera 12 de complejidad ciclomática, 12 ramas ni 50 sentencias. Si Ruff señala una función, la solución es partirla en piezas con nombre, no subir el límite.

Ruff complementa, pero no sustituye, la revisión lógica del código.
