# 10. Arquitectura

## WorkDesk

---

## 1. Información del documento

| Campo | Valor |
| --- | --- |
| Proyecto | WorkDesk |
| Documento | Arquitectura |
| Archivo | `10_arquitectura.md` |
| Versión | 1.1 |
| Estado | Definitivo — actualizado tras `v0.1.0` |
| Alcance | MVP |
| Tipo de arquitectura | Monolito modular en capas |
| Backend | Python + Flask |
| Frontend | HTML + CSS + Bootstrap + JavaScript + Jinja2 |
| Persistencia | PostgreSQL |
| ORM | SQLAlchemy |
| Migraciones | Alembic mediante Flask-Migrate |
| Ejecución inicial | Local |
| Dependencias principales | `01_vision_del_proyecto.md` a `09_modelo_de_datos.md` |

---

# 2. Propósito

El presente documento define la arquitectura técnica del MVP de **WorkDesk**.

Su objetivo es transformar las decisiones funcionales y de datos previamente establecidas en una estructura técnica concreta, mantenible, segura y suficientemente flexible para implementar el sistema.

La arquitectura define principalmente:

- El estilo arquitectónico.
- La organización del código.
- Las responsabilidades de cada capa.
- Los módulos principales de la aplicación.
- Las tecnologías seleccionadas.
- La comunicación entre frontend y backend.
- El acceso a PostgreSQL.
- La gestión de transacciones.
- La estrategia de autenticación y sesiones.
- La autorización basada en roles.
- La protección de formularios y peticiones.
- La estrategia de archivos adjuntos.
- La ejecución de tareas automáticas.
- El cálculo de SLA.
- Las notificaciones internas.
- La concurrencia.
- La generación de identificadores.
- El historial y auditoría.
- Los respaldos y restauraciones.
- El logging.
- El manejo de errores.
- La configuración.
- Los entornos.
- Las pruebas.
- La ejecución local.
- La preparación para evolución futura.

Este documento define **cómo será construido técnicamente WorkDesk**, pero no reemplaza los requisitos funcionales, reglas de negocio, casos de uso, flujo de tickets ni modelo de datos.

## 2.1. Estado de implementación

La arquitectura descrita en este documento representa la **arquitectura objetivo del MVP**.

A partir de `v0.1.0 — Fundación técnica`, algunas decisiones ya se encuentran implementadas y validadas, entre ellas:

- patrón Application Factory;
- configuración mediante variables de entorno;
- PostgreSQL + SQLAlchemy + Flask-SQLAlchemy;
- migraciones mediante Alembic / Flask-Migrate;
- módulos iniciales `auth`, `main`, `models`, `security`, `seeds` y `system`;
- Flask-Login;
- Argon2id;
- CSRF mediante Flask-WTF;
- protección básica de sesión e invalidación mediante `token_version`;
- manejo global de errores;
- health check de aplicación + PostgreSQL;
- logging persistente con rotación;
- suite de pruebas aislada sobre `workdesk_test`;
- Ruff como herramienta de calidad estática.

Las capas, módulos y servicios que todavía no poseen una necesidad concreta se incorporarán progresivamente. La arquitectura objetivo no obliga a crear anticipadamente carpetas o abstracciones vacías.

---

# 3. Fuentes arquitectónicas

La arquitectura se deriva principalmente de:

```text
01_vision_del_proyecto.md
02_objetivos.md
03_roles_y_permisos.md
04_requisitos_funcionales.md
05_requisitos_no_funcionales.md
06_reglas_de_negocio.md
07_casos_de_uso.md
08_flujo_de_tickets.md
09_modelo_de_datos.md
```

La arquitectura no deberá modificar arbitrariamente las decisiones funcionales definidas anteriormente.

Cuando exista una diferencia entre una definición preliminar antigua y una decisión consolidada posteriormente, tendrán precedencia las decisiones más recientes y específicas contenidas principalmente en los documentos `04` a `09`.

En particular, `09_modelo_de_datos.md` constituye la referencia técnica principal para la persistencia.

---

# 4. Objetivos arquitectónicos

La arquitectura de WorkDesk perseguirá los siguientes objetivos.

## 4.1. Mantenibilidad

El código deberá poder comprenderse, modificarse y extenderse sin necesidad de conocer toda la aplicación.

Las responsabilidades deberán mantenerse delimitadas.

## 4.2. Simplicidad proporcional al MVP

La arquitectura deberá ser profesional sin incorporar componentes cuya complejidad no esté justificada.

No se utilizarán tecnologías distribuidas únicamente para aumentar artificialmente la sofisticación técnica del proyecto.

## 4.3. Integridad

Las operaciones deberán preservar la consistencia de los datos incluso ante errores o concurrencia.

PostgreSQL deberá actuar como una última barrera de integridad mediante restricciones, claves foráneas, índices y transacciones.

## 4.4. Trazabilidad

Las operaciones relevantes deberán generar la información histórica definida para WorkDesk.

La arquitectura deberá facilitar y no obstaculizar la creación de historial y auditoría.

## 4.5. Seguridad transversal

La seguridad deberá aplicarse en backend independientemente de la interfaz utilizada.

La ocultación de botones nunca constituirá por sí sola una autorización.

## 4.6. Capacidad de prueba

La lógica importante deberá poder probarse sin depender necesariamente de la interfaz gráfica.

## 4.7. Evolución controlada

La solución deberá poder incorporar posteriormente:

- tareas;
- proyectos;
- activos;
- nuevas comunicaciones;
- API externa;
- almacenamiento externo;
- infraestructura remota;
- multiempresa;
- nuevos procesos automáticos;

sin requerir reescribir completamente el núcleo existente.

---

# 5. Restricciones arquitectónicas del MVP

La arquitectura deberá respetar las siguientes restricciones:

1. WorkDesk será una aplicación web.
2. Python será el lenguaje principal del backend.
3. PostgreSQL será la base de datos.
4. El frontend utilizará principalmente HTML, CSS, Bootstrap y JavaScript.
5. El MVP deberá ejecutarse localmente.
6. No deberá requerir permanentemente conexión a Internet.
7. Los archivos se almacenarán localmente.
8. Las notificaciones serán internas.
9. No será obligatorio utilizar WebSockets.
10. No se utilizará infraestructura distribuida obligatoria.
11. El sistema deberá soportar aproximadamente entre 10 y 20 usuarios concurrentes en su escenario inicial.
12. Los datos deberán conservar trazabilidad.
13. Los archivos deberán permanecer protegidos.
14. La arquitectura deberá favorecer pruebas automatizadas.
15. La complejidad deberá mantenerse proporcional al alcance.
16. WorkDesk es una aplicación 100 % local o de intranet de forma permanente: no depende de Internet ni de servicios externos (correo, SMS, mensajería, nube, autenticación externa o APIs de terceros), también después del MVP (`docs/13_evolucion_post_mvp.md`, principio P1).

---

# 6. Estilo arquitectónico seleccionado

WorkDesk utilizará un:

> **Monolito modular organizado mediante capas internas.**

Esta será la arquitectura oficial del MVP.

```text
                    WORKDESK
                        │
                        ▼
                Monolito modular
                        │
        ┌───────────────┼───────────────┐
        │               │               │
     Tickets         Usuarios          SLA
        │               │               │
   Notificaciones   Configuración   Conocimiento
        │               │               │
      Reportes       Auditoría        Grupos
```

Todos los módulos formarán parte de una misma aplicación Python y utilizarán inicialmente una misma base de datos PostgreSQL.

---

# 7. Justificación del monolito modular

Un sistema distribuido basado en microservicios no aporta beneficios suficientes para el MVP actual.

Introducir microservicios implicaría incorporar innecesariamente:

- múltiples aplicaciones;
- múltiples despliegues;
- comunicación entre servicios;
- autenticación distribuida;
- observabilidad distribuida;
- tolerancia a fallos de red;
- gestión de múltiples procesos;
- contratos entre servicios;
- mayor complejidad operacional.

El alcance inicial no requiere estas capacidades.

Un monolito modular permite:

- mantener una única aplicación;
- utilizar una única base de datos;
- simplificar el desarrollo;
- mantener transacciones fuertes;
- depurar más fácilmente;
- probar los flujos completos;
- mantener un despliegue simple;
- aprender principios arquitectónicos sin añadir infraestructura artificial.

El término **monolito** no significa que todo el código se encontrará mezclado.

La modularidad interna será obligatoria.

---

# 8. Evolución arquitectónica

La decisión de utilizar un monolito modular no impide que en el futuro ciertos componentes puedan separarse.

```text
MVP
 │
 ▼
Monolito modular
 │
 ├── Tickets
 ├── Usuarios
 ├── SLA
 ├── Notificaciones
 ├── Conocimiento
 └── Reportes
        │
        │ crecimiento real
        ▼
Posible evolución futura
 │
 ├── Aplicación principal
 ├── Servicio de archivos
 ├── Servicio de notificaciones
 ├── API pública
 └── Procesamiento independiente
```

Una separación futura deberá realizarse únicamente cuando exista una necesidad técnica o funcional demostrable.

---

# 9. Framework backend

El framework seleccionado para el MVP será:

> **Flask**

---

# 10. Justificación de Flask

Se consideraron principalmente:

- Flask.
- Django.
- FastAPI.

## 10.1. Flask

Flask proporciona una base web relativamente pequeña y flexible.

Permite comprender claramente:

- rutas;
- peticiones HTTP;
- respuestas;
- sesiones;
- templates;
- extensiones;
- acceso a base de datos;
- middleware;
- servicios;
- organización modular.

Su flexibilidad resulta adecuada para construir explícitamente la arquitectura definida para WorkDesk.

## 10.2. Django

Django constituye una alternativa técnicamente válida y muy completa.

Proporciona de manera integrada:

- ORM;
- autenticación;
- administración;
- formularios;
- sesiones;
- migraciones;
- múltiples herramientas adicionales.

Sin embargo, para WorkDesk introduciría una cantidad mayor de convenciones y funcionalidades integradas de las necesarias para el MVP.

Además, parte del objetivo educativo del proyecto consiste en comprender cómo se organizan los diferentes componentes.

Por ello Django no será utilizado inicialmente.

## 10.3. FastAPI

FastAPI es especialmente adecuado para aplicaciones orientadas principalmente a APIs.

WorkDesk será inicialmente una aplicación web renderizada en servidor y no un backend API destinado a una SPA independiente.

Utilizar FastAPI obligaría a incorporar otras decisiones y componentes adicionales para resolver necesidades que Flask cubre de manera más directa dentro del alcance actual.

## 10.4. Decisión

Para el MVP:

```text
Framework backend = Flask
```

Esta decisión podrá revisarse únicamente si aparece una limitación técnica demostrable.

---

# 11. Patrón Application Factory

WorkDesk utilizará el patrón **Application Factory** de Flask.

La aplicación no deberá crearse globalmente mezclando todas las configuraciones durante la importación.

Se utilizará conceptualmente:

```python
create_app()
```

La fábrica será responsable de:

1. Crear la aplicación Flask.
2. Cargar configuración.
3. Inicializar extensiones.
4. Registrar módulos o Blueprints.
5. Registrar manejadores de errores.
6. Registrar comandos administrativos.
7. Configurar logging.
8. Configurar seguridad transversal.
9. Devolver la instancia lista para ejecución.

Este patrón facilitará especialmente:

- pruebas;
- diferentes configuraciones;
- inicialización controlada;
- futuras variantes de despliegue.

---

# 12. Arquitectura por capas

Cada módulo deberá respetar conceptualmente las siguientes responsabilidades:

```text
┌────────────────────────────┐
│ PRESENTACIÓN               │
│ Routes / Forms / Templates │
└──────────────┬─────────────┘
               │
               ▼
┌────────────────────────────┐
│ APLICACIÓN                 │
│ Services / Use Cases       │
└──────────────┬─────────────┘
               │
               ▼
┌────────────────────────────┐
│ DOMINIO                    │
│ Policies / Rules           │
└──────────────┬─────────────┘
               │
               ▼
┌────────────────────────────┐
│ PERSISTENCIA               │
│ Repositories / ORM         │
└──────────────┬─────────────┘
               │
               ▼
         PostgreSQL
```

---

# 13. Capa de presentación

La presentación será responsable de:

- recibir peticiones HTTP;
- obtener parámetros;
- validar estructura básica de entrada;
- comprobar autenticación inicial;
- invocar servicios;
- transformar resultados en respuestas;
- renderizar templates;
- devolver JSON cuando corresponda;
- gestionar códigos HTTP.

La presentación no deberá implementar reglas complejas del ciclo de tickets.

Ejemplo incorrecto:

```python
@route(...)
def cerrar_ticket():
    # 80 líneas decidiendo estados,
    # permisos, SLA, historial, etc.
```

Ejemplo esperado:

```python
@route(...)
def cerrar_ticket():
    resultado = ticket_service.cerrar(...)
    return ...
```

---

# 14. Capa de aplicación

La capa de aplicación coordinará los casos de uso.

Ejemplos:

```text
crear_ticket()
asignar_tecnico()
cambiar_estado()
resolver_ticket()
cerrar_ticket()
reabrir_ticket()
registrar_comentario()
crear_backup()
```

Esta capa será responsable de:

- coordinar reglas;
- comprobar autorizaciones específicas;
- gestionar transacciones;
- invocar repositorios;
- registrar historial;
- crear notificaciones;
- coordinar archivos;
- devolver resultados.

La transacción deberá pertenecer principalmente al servicio o caso de uso y no al controlador HTTP.

---

# 15. Dominio y políticas

Las reglas que no sean simples operaciones CRUD deberán concentrarse en funciones o componentes de dominio.

Ejemplos:

```text
puede_ver_ticket()
puede_editar_ticket()
puede_cambiar_estado()
transicion_permitida()
puede_cerrar_directamente()
puede_reabrir()
calcular_estado_sla()
```

Las políticas no deberán depender directamente de HTML ni del navegador.

Siempre que resulte razonable tampoco deberán depender de Flask.

Esto facilitará las pruebas unitarias.

---

# 16. Persistencia y repositorios

Los repositorios serán responsables de las operaciones de consulta y persistencia necesarias para los módulos.

Ejemplos:

```text
TicketRepository
UsuarioRepository
GrupoRepository
NotificacionRepository
SLARepository
```

Un repositorio podrá:

- recuperar entidades;
- ejecutar consultas especializadas;
- aplicar filtros;
- cargar relaciones;
- persistir cambios.

Los repositorios **no deberán ejecutar commits arbitrariamente**.

La transacción pertenece al servicio que coordina el caso de uso.

No se construirá un framework genérico de repositorios CRUD si no aporta valor.

Los repositorios serán explícitos y orientados a necesidades reales.

---

# 17. Organización modular

Los principales módulos previstos serán:

```text
auth
users
groups
tickets
sla
notifications
knowledge
reports
audit
admin
```

Cada módulo será responsable de una parte concreta de WorkDesk.

---

# 18. Módulo `auth`

Responsabilidades:

- login;
- logout;
- sesiones;
- cambio de contraseña cuando corresponda;
- intentos fallidos;
- bloqueo temporal;
- eventos de autenticación;
- comprobación de usuario activo.

---

# 19. Módulo `users`

Responsabilidades:

- usuarios;
- roles;
- activación;
- desactivación;
- información del perfil;
- cambios administrativos;
- contraseñas temporales y restablecimiento por el Administrador;
- cambio obligatorio de contraseña (`debe_cambiar_password`), aplicado en backend mediante una comprobación previa a cada petición que solo permite la pantalla de cambio de contraseña, el cierre de sesión y los recursos técnicos (`static`, `/health`).

---

# 20. Módulo `groups`

Responsabilidades:

- grupos;
- membresías;
- técnicos asociados;
- supervisores responsables de cada grupo;
- historial temporal de pertenencia.

---

# 21. Módulo `tickets`

Será el núcleo funcional.

Contendrá:

- creación;
- consulta;
- clasificación;
- solicitantes;
- técnicos;
- asignación;
- reasignación;
- estados;
- resolución;
- cierre;
- reapertura;
- comentarios;
- notas internas;
- adjuntos;
- relaciones entre tickets;
- historial operativo;
- control de edición.

---

# 22. Módulo `sla`

Responsabilidades:

- políticas SLA;
- calendario laboral;
- períodos SLA;
- pausas;
- excepciones;
- cálculo;
- vencimientos;
- indicadores.

---

# 23. Módulo `notifications`

Responsabilidades:

- generar notificaciones internas;
- consultar notificaciones;
- estado leído/no leído;
- destinatarios;
- reglas configurables.

Desde `v0.5.0` (entrega 5) existen la infraestructura y el centro de notificaciones (crear, consultar, marcar como leída y el contador); los productores de avisos llegan con las entregas 6 y 8. Ver «Notificaciones internas (`notifications/`)» en la sección 28.1.

---

# 24. Módulo `knowledge`

Responsabilidades:

- artículos;
- clasificación;
- visibilidad;
- publicación;
- relación con tickets.

---

# 25. Módulo `reports`

Responsabilidades:

- dashboards;
- consultas agregadas;
- métricas;
- exportación CSV;
- exportación XLSX.

Implementación (`v0.8.0`): los dashboards y la carga de trabajo quedaron en sus propios paquetes (`dashboard` y `workload`, `v0.6.0`). `reports/queries.py` calcula los reportes operativos (`build_report`) con un número fijo de consultas. Cada cifra se cuenta con las condiciones del listado de tickets (`listing_conditions`) y lleva los filtros del listado que la explica: los reportes no tienen una segunda definición de nada que pueda separarse de la del listado. La pantalla (`reports/routes.py`) solo lee los filtros y pinta; la geometría de los gráficos (largos de barra, puntos y ejes del SVG) se calcula en Python en `reports/charts.py` y no en la plantilla, sin librerías de gráficos ni JavaScript. La exportación llega en una entrega posterior de la fase.

---

# 26. Módulo `audit`

Responsabilidades:

- consulta administrativa del historial;
- auditoría administrativa;
- apoyo transversal al registro de operaciones críticas.

La creación de eventos podrá ser invocada desde otros módulos.

Implementación inicial (`v0.2.0`): el paquete `audit` expone `record_admin_event` y el vocabulario controlado `AuditAction`. La función añade el evento a la sesión de base de datos sin hacer commit, de modo que la operación auditada y su registro se confirmen o se reviertan juntos (sección 40). La pantalla de consulta llegó en `v0.8.0` (`/admin/audit`): las consultas están en `audit/queries.py` y los nombres legibles en `audit/labels.py`; reúne la auditoría administrativa, los eventos de autenticación y el historial de los tickets.

---

# 27. Módulo `admin`

Responsabilidades:

- configuración;
- prioridades;
- categorías;
- ubicaciones;
- estados configurables;
- restricciones de archivos;
- políticas de retención;
- configuración de notificaciones;
- inicialización;
- respaldo;
- diagnóstico.

---

# 28. Estructura actual y evolución objetivo

## 28.1. Estructura implementada en `v0.1.0`

La fundación técnica utiliza actualmente una estructura proporcional al alcance real del proyecto:

```text
WorkDesk/
│
├── docs/
├── instance/
│   ├── backups/
│   ├── logs/
│   └── uploads/
├── migrations/
├── scripts/
├── src/
│   └── workdesk/
│       ├── auth/
│       ├── cli/
│       ├── main/
│       ├── models/
│       ├── security/
│       ├── seeds/
│       ├── static/
│       ├── system/
│       ├── templates/
│       ├── __init__.py
│       ├── config.py
│       ├── errors.py
│       ├── extensions.py
│       └── logging_config.py
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

Esta estructura no contradice la arquitectura por capas. Las capas de aplicación, dominio y persistencia se materializarán explícitamente cuando la complejidad funcional lo justifique.

### Estructura tras `v0.4.0`

Cada fase añadió paquetes siguiendo el mismo patrón: rutas finas que orquestan, formularios y un servicio con las reglas, sin capas vacías. El resultado es una estructura plana de paquetes por área funcional:

```text
src/workdesk/
├── account/        Mi cuenta y cambio de contraseña propio
├── admin/          hub de administración
├── audit/          auditoría administrativa (record_admin_event)
├── auth/           login, sesiones y credenciales
├── catalogs/       categorías, prioridades, ubicaciones, motivos de espera,
│                   y los estados y sus transiciones (flow.py)
├── dashboard/      dashboards por rol (v0.6.0): el del Solicitante y el operacional del personal
├── groups/         grupos, membresías y supervisores responsables
├── main/           inicio y despacho del dashboard según el rol
├── models/         modelos SQLAlchemy (uno por entidad)
├── notifications/  notificaciones internas (v0.5.0): servicio y centro de notificaciones
├── projects/       proyectos (v2.0.0): ficha, personas, estados, etiquetas, campos e historial
├── reassignment/   pantallas de la reasignación masiva (v0.6.0); el servicio está en tickets/
├── security/       políticas de autorización y de contraseñas
├── seeds/          datos iniciales y de demostración
├── sla/            configuración del SLA (v0.5.0): el calendario laboral y los objetivos por prioridad
├── system/         health check
├── tasks/          tareas (v2.0.0): avance, conversación, archivos, avisos, vínculos y «Mis tareas»
├── tickets/        núcleo de tickets (ver abajo)
├── users/          administración de usuarios
├── workload/       carga de trabajo del equipo (v0.6.0): consultas y pantalla
├── attached_files.py lo común a los archivos de tickets, tareas y proyectos (v2.0.0)
├── cleaning.py     limpieza de textos y motivos, compartida por servicios y formularios
├── formatting.py   fechas en hora local
├── navigation.py   navegación por rol
├── query_params.py lectura de parámetros de la URL que comparten las pantallas con filtros
├── search.py       búsqueda (comodines escapados y texto completo en español)
├── status_filter.py el filtro Activos / Inactivos de la administración
└── worktime.py     tiempo laboral compartido (v0.5.0): calendario, medir y sumar plazos
```

`tickets/` es el módulo más grande, así que lo que ocurre dentro de él es lo que más se ha pensado:

```text
tickets/
├── routes/            una por área: listing, creation, detail, editing,
│                      states, assignment, requesters, comments, attachments,
│                      relations (+ common con lo que comparten)
├── service.py         creación, historial y ayudantes comunes
├── queries.py         quién ve qué y el listado: visibilidad, filtros y orden (lo reutilizan los dashboards)
├── editing.py         edición de datos y prioridad
├── versioning.py      control de versión, bloqueo de la fila y errores comunes
├── state_actions.py   catálogo de acciones de estado (textos, roles, esenciales)
├── lifecycle.py       motor de estados: change_state y las acciones disponibles
├── lifecycle_history.py lo que un cambio de estado deja escrito (historial y validaciones)
├── assignment.py      técnicos, grupo y escalamiento
├── reassignment.py    reasignación masiva de los tickets de un técnico (v0.6.0)
├── requesters.py      solicitantes tras crear el ticket
├── comments.py        comentarios públicos y notas internas
├── attachments.py     metadatos y reglas de los adjuntos
├── storage.py         archivos en disco (sin base de datos)
├── relations.py       relaciones y duplicados
├── locking.py         bloqueo temporal de edición
├── history.py         qué cuenta cada evento del historial
└── forms.py           formularios Flask-WTF
```

Dos decisiones se tomaron al cerrar la fase, cuando el tamaño lo justificó, y no antes:

- **`tickets/routes.py` pasó a ser un paquete** al acercarse a las 1850 líneas. Cada módulo registra sus rutas en el mismo blueprint y los nombres de los endpoints son los de siempre (`tickets.detail`, `tickets.edit_ticket`...), así que ninguna URL ni ningún `url_for` cambió. Se comprobó comparando el mapa de rutas antes y después.
- **El catálogo de acciones de estado salió del motor.** `state_actions.py` declara qué hace cada acción (textos, quién la ejecuta, si es esencial) y `lifecycle.py` solo aplica los cambios. La pantalla de administración de estados lee el mismo catálogo, así que lo que muestra no puede separarse de lo que el código hace; un test lo comprueba.

### Tiempo laboral (`worktime.py`)

Desde `v0.5.0` el cálculo de tiempo laboral vive en un único módulo, pensado para compartirse: hoy lo usan los datos de demostración (`seed-demo-tickets`) y lo usarán el SLA y el planificador. No usa la base de datos: recibe un calendario y una zona horaria, y entrega un `BusinessClock`. El calendario se describe de dos formas:

- `WorkCalendar`: una única jornada, igual para todos los días laborales (días, inicio, fin y feriados). Es lo más sencillo y es el calendario por defecto (`DEMO_CALENDAR`).
- `BusinessClock.from_schedule(franjas, feriados, zona)`: una lista de `Franja` (día, inicio y fin), para horarios distintos según el día o con varias franjas en un mismo día, como una pausa de almuerzo. Es lo que guarda el calendario laboral del Administrador.

```text
BusinessClock(calendario, zona)    BusinessClock.from_schedule(franjas, feriados, zona)
├── días        is_workday · previous_workday · next_workday · workdays_before
├── momentos    is_working_time · into_business · latest_before
├── medir       business_seconds_between(inicio, fin)  → segundos laborales
└── avanzar     add_business_seconds(momento, n)       → un vencimiento
                add_hours(momento, horas)              → un momento de trabajo
```

Las decisiones del módulo:

- **Cada franja incluye la hora de inicio y excluye la de fin.** A las 09:00 ya se trabaja y a las 18:00 ya no. Una franja no cruza la medianoche.
- **Un día es laboral si tiene al menos una franja y no es feriado.** Internamente el reloj guarda las franjas de cada día de la semana, y una única jornada es el caso particular de una franja por día laboral: un test comprueba que `from_schedule` con una franja por día se comporta exactamente igual que `WorkCalendar`, y otros comparan los cálculos con franjas partidas, con un martes de un solo minuto o con una franja que empieza a medianoche contra el recuento minuto a minuto.
- **Hay dos formas de avanzar porque responden a preguntas distintas.** `add_business_seconds` calcula un *vencimiento*: el primer momento en que han corrido los segundos pedidos, así que si se cumplen justo al cerrar el resultado es la hora de cierre (a las 18:00 el plazo se cumplió, aunque a esa hora ya no se trabaje). `add_hours` *planifica*: devuelve siempre un momento en que se trabaja, así que en ese mismo caso pasa a la apertura del día siguiente. El SLA necesita la primera, para que un plazo no parezca vencer «al día siguiente» por un borde; el seed necesita la segunda, para que ningún evento caiga fuera del horario.
- **Medir y sumar son operaciones inversas.** Medir desde un momento hasta `add_business_seconds(momento, n)` da exactamente `n` segundos, y un segundo antes todavía falta uno. Un test lo comprueba para cientos de momentos y otro compara la medición con un recuento minuto a minuto que no comparte ninguna idea con el motor.
- **Las fechas llevan zona horaria.** El motor convierte cualquier fecha a la zona del calendario antes de calcular, así que se le pueden pasar tal como salen de la base de datos (en UTC), y rechaza las fechas sin zona (`ValueError`). Se calcula con la hora de pared: se da por hecho que ninguna jornada cruza un cambio de horario de verano (en Chile ocurre a medianoche), y un test comprueba un fin de semana que lo contiene.
- **Un calendario inválido no llega a construirse.** `calendar_problems` y `schedule_problems` devuelven lo que está mal, con mensajes pensados para mostrarse a quien edita el calendario, y `BusinessClock` lanza `ValueError` si recibe uno (sin franjas, con una que termina antes de empezar, con dos solapadas o con un feriado que no es una fecha): con un calendario sin días laborales, buscar el siguiente día laboral no terminaría nunca.
- **`DEMO_CALENDAR`** (lunes a viernes de 09:00 a 18:00, sin feriados) es el calendario por defecto del proyecto.

### Calendario laboral administrable (`sla/`)

La pantalla del Administrador, las versiones y la función que resuelve el calendario vigente viven en el paquete `sla/`, que es el módulo `sla` previsto en la sección 22 y donde se suman las políticas (entrega 3) y se sumarán los períodos (entrega 4). `worktime.py` no sabe nada de la base de datos; `sla/work_calendar.py` es el puente:

```text
sla/
├── work_calendar.py   las reglas del calendario: resolver el vigente, guardar una
│                      versión nueva y describir el horario
├── forms.py           el formulario del calendario y los dos textos que escribe el
│                      Administrador (el horario de cada día y los feriados)
├── routes.py          «SLA» (/admin/sla) y «Configurar calendario» (/admin/sla/calendar)
├── policies.py        las reglas de las políticas por prioridad: definir, editar,
│                      desactivar y reactivar los objetivos
├── policy_forms.py    el formulario de los objetivos y las duraciones que escribe el
│                      Administrador («30 min», «4 h», «1 h 30 min»)
├── policy_routes.py   definir o editar, desactivar y reactivar los objetivos de una
│                      prioridad (/admin/sla/priorities/<id>/...)
├── periods.py         escritura: abrir y cerrar los períodos de SLA de cada ticket
├── evaluation.py      lectura: cómo está el SLA de uno o varios tickets ahora
├── queries.py         la misma lectura como condiciones SQL (filtro y orden del listado)
└── rebuild.py         recalcular períodos desde el historial (`sla-rebuild`)
```

- **`resolve_work_calendar()` es la única función que decide cuál es el calendario vigente:** el guardado o, si todavía no hay ninguno, el de por defecto en la zona de `APP_TIMEZONE` (`09_modelo_de_datos.md`, sección 40.8). Devuelve un `ResolvedCalendar` con el reloj listo para usar y la versión de la que sale (0 si es el de por defecto). `clock_for(versión)` construye el reloj de una versión concreta, que es lo que necesitará el SLA para seguir calculando con la versión con la que abrió cada período.
- **Guardar nunca modifica una versión:** crea la siguiente y deja la anterior como histórica. La pantalla lleva la versión con la que se abrió y, si otra persona guardó mientras tanto, no se guarda nada y se avisa (la misma idea que `tickets.version`). Dos guardados simultáneos se resuelven con la fila vigente bloqueada (`SELECT ... FOR UPDATE`) y, cuando todavía no hay ninguna, con los índices únicos; hay un test con dos hilos para cada caso.
- **El servicio no hace commit:** la versión nueva y su evento de auditoría (`CALENDARIO_LABORAL_GUARDADO`, con solo las secciones que cambiaron) se confirman juntos desde la ruta.
- **Una sola fuente para quien lee el calendario:** el SLA, los datos de demostración y las pantallas llaman a `resolve_work_calendar`. El seed ya lo hace: con un calendario guardado planifica todas sus fechas dentro de sus franjas y de su zona horaria.

### Políticas de SLA por prioridad (`sla/policies.py`)

Una política (`PoliticaSla`) dice cuántos minutos laborales tiene un ticket de cierta prioridad para recibir su primera respuesta (opcional) y para resolverse, desde qué consumo pasa a «próximo a vencer» y si el reloj se detiene en espera. Son las reglas de `09_modelo_de_datos.md` (20.2) y de `06_reglas_de_negocio.md` (RN-165):

- **Una política por prioridad y se edita en el sitio.** No se versiona como el calendario: lo que ya se calculó no cambia porque cada período de SLA (entrega 4) guarda su propia copia de los objetivos. Por eso la política no apunta a un calendario: usa el vigente, y es el período el que anota la versión con la que se calculó.
- **Quien edita dice qué vio.** El formulario lleva una marca de la política tal como estaba al abrirlo (`policy_token`: la fecha de su última modificación). Si otra persona la cambió mientras tanto, no se guarda nada y se avisa, como con el calendario y con `tickets.version`; la política no necesita una columna de versión porque cada cambio, activación o desactivación anota su fecha.
- **Las operaciones sobre una prioridad se serializan** bloqueando la fila de la prioridad con `FOR NO KEY UPDATE`, el bloqueo más débil que sirve: no frena la creación de tickets de esa prioridad, que solo necesita leer su clave. Bajo el bloqueo, la política se vuelve a leer con `populate_existing`: sin él, la sesión devolvería la copia que cargó la propia petición antes de que la otra transacción confirmara, y el conflicto pasaría inadvertido (hay un test que lo demuestra). El índice único parcial es la última defensa, por si otra vía escribiera sin ese bloqueo.
- **Los valores se validan en un solo lugar.** `policy_problems` devuelve lo que está mal por campo; lo usa el formulario (para señalar todos los errores a la vez, cada uno junto a su campo) y `save_policy` (que no confía en quien lo llama). Las duraciones se escriben como las diría una persona (`parse_duration`: «30 min», «4 h», «1 h 30 min»; no hay días porque su duración depende del calendario) y se muestran con el filtro `duration` (`format_duration`).
- **El servicio no hace commit:** el cambio y su evento de auditoría (`POLITICA_SLA_CREADA`, `POLITICA_SLA_MODIFICADA`, `POLITICA_SLA_ACTIVADA` y `POLITICA_SLA_DESACTIVADA`) se confirman juntos desde la ruta.

### Períodos de SLA (`sla/periods.py`)

Es el `SLAService` de las secciones 78 a 82, sin una clase: funciones sobre `PeriodoSla` que no dependen de la interfaz. Las reglas funcionales están en `06_reglas_de_negocio.md` (RN-166) y el modelo en `09_modelo_de_datos.md` (20.3).

- **`reconcile_sla(ticket, actor, reason=)` es el único punto de entrada de los cambios en vivo.** La creación del ticket (`create_ticket`), el cambio de prioridad (`change_priority`) y el cambio de estado (`change_state`) la llaman al terminar. No recibe qué pasó: mira cómo está el ticket (su prioridad y su estado) y deja los períodos como deben estar, así que es **idempotente** y no puede quedar incoherente con el ticket. Las asignaciones (`Nuevo` ↔ `Asignado`) no la llaman porque no cambian el reloj.
- **Se apoya en las operaciones que ya bloquean y versionan el ticket:** corre dentro de su transacción, sin commit, y se confirma o se revierte con ellas. Un índice único parcial (un período vigente por ticket) es la última defensa.
- **El reloj de cada período es el de su calendario.** Al abrirlo se resuelve el calendario vigente (`resolve_work_calendar`) y se anota; al cerrarlo o evaluarlo se usa el de ese período (`clock_for`), de modo que guardar un calendario nuevo no cambia lo que un período ya calculó.
- **La hora es la de la base de datos** (`current_time`, el `now()` de la transacción), la misma que ponen los eventos del historial: un período abre en el mismo instante que el evento que lo provocó. Los tests la fijan para que el tiempo laboral sea determinista.
- **`evaluate_ticket_sla` (`evaluation.py`) calcula el estado** (`DENTRO`, `PROXIMO_A_VENCER`, `VENCIDO` y `PAUSADO`) sin guardar nada: el consumo de un período vigente depende de la hora de la consulta, así que no se almacena. La entrega 7 lo usará para las insignias y la 8, para los avisos.
- **`rebuild_ticket_periods` (`rebuild.py`) reconstruye los períodos repasando el historial** con la misma lógica que el cálculo en vivo (comparten `reconcile`), y un test comprueba que ambos dan el mismo resultado para un recorrido completo. Lo usan `seed-demo-tickets` y el comando `sla-rebuild`.
- **Dos comandos de apoyo:** `sla-rebuild` (calcula los períodos de los tickets que no tienen ninguno; `--all` recalcula también los reales y no se ejecuta en producción) y `sla-status <número>` (muestra el estado del SLA de un ticket y sus períodos).

### Indicadores de SLA (`sla/queries.py`)

Las reglas funcionales están en `06_reglas_de_negocio.md` (RN-169). El estado del SLA se necesita de dos formas y las dos dan siempre el mismo resultado:

- **Evaluarlo por lotes** (`evaluate_tickets_sla` en `evaluation.py`): el estado de las filas de una página con un **número fijo de consultas** (períodos, estados, primeras respuestas y un reloj por calendario distinto), no una por ticket. `evaluate_ticket_sla` es el caso de un solo ticket sobre la misma función. Un test comprueba que evaluar 14 tickets no cuesta más consultas que uno.
- **Filtrar y ordenar antes de paginar** (`sla_condition` y `sla_urgency_order`): no se puede calcular tiempo laboral en SQL, pero cada período guarda sus fechas ya calculadas (vencimiento y fecha de aviso), así que el estado son comparaciones con `now`: *vencido* es que algún período llegó a su vencimiento (hasta su fin, o hasta ahora si sigue vigente) o que el período pausado o cerrado nació con más consumo que su objetivo; *pausado*, un período vigente sin vencimiento; *próximo*, un período vigente cuya fecha de aviso ya llegó; *sin SLA*, sin períodos o con el último cerrado en un ticket en trabajo.
- **La equivalencia se comprueba, no se supone**: un test crea tickets en catorce situaciones (con pausas, reaperturas, subidas y bajadas de prioridad, sin política, sin períodos...) y compara, en más de 150 momentos —cada media hora durante tres días y un segundo antes y después de cada fecha guardada—, lo que selecciona cada opción del filtro con lo que dice la evaluación. Si se cambia una de las dos hay que cambiar la otra.
- **El instante es uno solo por pantalla**: el listado lo toma una vez y lo pasa al filtro, a los contadores y a las insignias; así no pueden contradecirse en un borde. El orden por urgencia usa una subconsulta correlacionada sobre el período vigente (índice único parcial por ticket).
- **El SLA es solo del personal también en el servicio**: `list_tickets` ignora el filtro y el orden por SLA si quien consulta no es del personal, así que ninguna ruta nueva puede filtrar por SLA a un Solicitante por descuido.
- **Aviso al bajar la prioridad**: `change_priority` evalúa el SLA antes del cambio y, si estaba próximo a vencer o vencido y la prioridad baja, llama a `notify_priority_lowered` (`notifications/events.py`), que decide los destinatarios (Supervisores del grupo; si no hay, todos).

### Notificaciones internas (`notifications/`)

Es el módulo de la sección 23, con la forma de los demás: rutas finas que orquestan y un servicio con las reglas, sin capas vacías. Las reglas funcionales están en `06_reglas_de_negocio.md` (RN-167) y el modelo en `09_modelo_de_datos.md` (22.1).

```text
notifications/
├── service.py   las reglas: crear (notify y notify_many), consultar, contar y marcar
│                como leída
├── events.py    quién recibe el aviso de cada cosa que ocurre en un ticket (entrega 6)
└── routes.py    el centro (/notifications), marcar, abrir, marcar todas y el contador
                 (/notifications/unread-count)
```

- **`events.py` es el único lugar donde se decide a quién avisar** (RN-168). Las operaciones de los tickets lo llaman al terminar: `change_state` (`notify_state_change`), `assign_technician` (`notify_assignment`), `unassign_technician`, `escalate_ticket` y `add_comment`. Así ninguna pantalla, comando ni seed puede olvidarlo, y el servicio de notificaciones sigue sin saber de tickets. El módulo no importa el paquete `tickets` (que lo usa a él) para evitar una dependencia circular: trabaja sobre el ticket y los usuarios que recibe.
- **Una tabla decide los avisos de estado** (`STATE_NOTICES`: por acción, el aviso para los solicitantes y el de los técnicos) y un test exige que toda acción de estado figure en ella, de modo que añadir una acción obliga a decidir a quién avisa.
- **Los avisos no copian texto** (comentarios, soluciones, motivos): dicen qué pasó y en qué ticket, y el contenido se lee en el ticket, donde ya se decide quién lo ve. Es la forma de que un aviso no pueda filtrar nada interno a un Solicitante.

- **Dos formas de entrar al servicio, una de salida.** Los productores de avisos (entregas 6 y 8) llamarán a `notify` o `notify_many` dentro de la transacción del cambio que los provoca, como pide la sección 88: el aviso se confirma o se revierte con la operación, y el servicio **no hace commit**. Las pantallas leen con `list_notifications`, `count_unread` y `count_notifications` y escriben con `mark_as_read` y `mark_all_as_read`; el commit lo hace la ruta.
- **Quién recibe un aviso lo decide el productor, no el servicio.** `notify` no sabe de visibilidad de tickets: el productor debe aplicar las mismas reglas que el historial (nada interno a un Solicitante) y el servicio solo impone un destinatario activo. Así el servicio no se acopla a las reglas de cada evento y esas reglas se prueban donde nacen.
- **Cada consulta filtra por el usuario.** Listar, contar, obtener y marcar reciben al usuario de la sesión y lo ponen en el `WHERE`: la notificación de otra persona no existe para quien la pide (404). No hay una variante «sin usuario» que pudiera usarse por error.
- **Marcar como leída es un solo `UPDATE`** con `leida = FALSE` en la condición. Es idempotente, conserva la primera lectura y, si dos pestañas lo hacen a la vez, una sola escribe; `get_notification` relee con `populate_existing` para no devolver la copia vieja de la sesión.
- **Abrir es un POST.** Abrir una notificación cambia su estado de lectura, así que no puede ser un GET (un GET no debe cambiar nada y un enlace precargado la marcaría). La acción marca y redirige al ticket; la autorización del ticket sigue siendo la suya.
- **La campana está en el layout.** `layout_context` (`navigation.py`) entrega el número de no leídas a `layouts/app.html` en cada página autenticada, y `static/js/common/notifications.js` lo actualiza cada 30 segundos con `GET /notifications/unread-count` (JSON, sin caché). Es una mejora progresiva: sin JavaScript, el número se actualiza al navegar. Se detiene si la pestaña no está visible y si el servidor deja de responder JSON (sesión caducada).
- **El contador cuesta una consulta por página**, resuelta por el índice `(usuario_id, leida, fecha_creacion)`. Se prefirió al contador en la sesión o en caché porque siempre es exacto y no hay un segundo lugar donde guardar el estado.

## 28.2. Evolución objetivo

La estructura se conservará y evolucionará aproximadamente hacia:

```text
WorkDesk/
│
├── docs/
│   ├── assets/
│   │   ├── diagrams/
│   │   └── images/
│   │
│   ├── 01_vision_del_proyecto.md
│   ├── 02_objetivos.md
│   ├── 03_roles_y_permisos.md
│   ├── 04_requisitos_funcionales.md
│   ├── 05_requisitos_no_funcionales.md
│   ├── 06_reglas_de_negocio.md
│   ├── 07_casos_de_uso.md
│   ├── 08_flujo_de_tickets.md
│   ├── 09_modelo_de_datos.md
│   ├── 10_arquitectura.md
│   ├── 11_diseno_de_pantallas.md
│   └── 12_roadmap.md
│
├── src/
│   └── workdesk/
│       ├── __init__.py
│       ├── config.py
│       ├── extensions.py
│       │
│       ├── common/
│       │   ├── errors.py
│       │   ├── permissions.py
│       │   ├── security.py
│       │   ├── pagination.py
│       │   └── time.py
│       │
│       ├── modules/
│       │   ├── auth/
│       │   │   ├── routes.py
│       │   │   ├── forms.py
│       │   │   ├── services.py
│       │   │   ├── repositories.py
│       │   │   └── models.py
│       │   │
│       │   ├── users/
│       │   ├── groups/
│       │   ├── tickets/
│       │   ├── sla/
│       │   ├── notifications/
│       │   ├── knowledge/
│       │   ├── reports/
│       │   ├── audit/
│       │   └── admin/
│       │
│       ├── infrastructure/
│       │   ├── storage/
│       │   ├── backups/
│       │   ├── scheduler/
│       │   └── logging/
│       │
│       ├── templates/
│       │   ├── layouts/
│       │   ├── components/
│       │   ├── auth/
│       │   ├── tickets/
│       │   ├── users/
│       │   └── admin/
│       │
│       └── static/
│           ├── css/
│           ├── js/
│           ├── img/
│           └── vendor/
│
├── migrations/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── functional/
│
├── scripts/
│
├── instance/
│   ├── uploads/
│   ├── backups/
│   └── logs/
│
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

La existencia de esta estructura no obliga a crear desde el primer día carpetas vacías para funcionalidades todavía no implementadas.

Los módulos deberán incorporarse progresivamente.

---

# 29. Directorio `instance`

Los datos generados durante la ejecución se mantendrán separados del código utilizando el directorio local de instancia de Flask.

```text
instance/
├── uploads/
├── backups/
└── logs/
```

El contenido operativo de `instance/` no deberá almacenarse normalmente en Git.

Esta decisión concreta reemplaza la propuesta inicial de utilizar un directorio `var/` y mantiene el mismo principio arquitectónico: separar datos locales de ejecución del código fuente versionado.

---

# 30. Frontend

El frontend del MVP utilizará:

```text
HTML
CSS
Bootstrap
JavaScript
Jinja2
```

La estrategia principal será:

> **Server-Side Rendering + Progressive Enhancement**

El servidor Flask generará las páginas utilizando Jinja2.

JavaScript se utilizará únicamente cuando mejore la interacción.

Ejemplos:

- notificaciones;
- filtros dinámicos;
- confirmaciones;
- bloqueo de edición;
- actualización parcial;
- peticiones asíncronas.

No se construirá una SPA para el MVP.

## Implementación (revisión previa a `v0.9.0`)

- **Cada script es un módulo** (`<script type="module">`). Dos scripts clásicos de una misma página comparten el ámbito global: `layout.js` y `reassignment/select-all.js` declaraban los dos `const toggle`, y el segundo fallaba al cargarse (la casilla «marcar todos» de la reasignación nunca había funcionado). Un módulo tiene su propio ámbito, es estricto y se ejecuta cuando la página ya está construida. Solo tres scripts son clásicos, a propósito: el de Bootstrap (de terceros, define un global) y `common/sidebar-state.js` y `common/theme-state.js`, que van en el `<head>` sin `defer` para aplicar la barra lateral contraída y el tema antes del primer pintado. `tests/test_frontend_conventions.py` lo vigila.
- **Sin estilos en línea.** El largo de una barra dibujada en el servidor (reportes, SLA, carga de trabajo) es una clase de `static/css/sizes.css` (`wd-w-42`, `wd-h-42`), que pone el filtro `pct` (`formatting.py`). La barra de distribución por prioridad reparte sus anchos con el método del mayor resto (`percent_shares`), para que sumen exactamente 100.
- **Una sola cabecera.** El layout principal, el inicio de sesión, el cambio de contraseña obligatorio y las páginas de error heredan de `templates/layouts/base.html` (codificación, `viewport` y favicons).
- **Tests en un navegador de verdad** (`tests/test_browser.py`, Playwright con el Edge del equipo): cada pantalla con cada rol sin errores de JavaScript ni violaciones de la política de contenido, y una prueba por script propio.

---

# 31. Bootstrap sin dependencia permanente de Internet

Los recursos necesarios de Bootstrap deberán quedar disponibles localmente dentro de la aplicación.

No deberá existir dependencia obligatoria de CDN para utilizar WorkDesk.

Ejemplo:

```text
static/
└── vendor/
    └── bootstrap/
        ├── css/
        └── js/
```

La misma regla se aplicará a cualquier recurso imprescindible para el funcionamiento básico.

## Implementación (`v0.2.0`)

Bootstrap 5.3.8 y Bootstrap Icons 1.13.1 se sirven desde `static/vendor/`, sin modificar, con su licencia (MIT). `static/vendor/README.md` documenta versiones, origen y huellas SHA-256, y `.gitattributes` evita que Git altere sus saltos de línea. Los tests verifican que los archivos existan, que sus huellas coincidan con las documentadas y que ninguna plantilla ni hoja de estilo propia cargue recursos externos.

Estructura de la presentación:

- `static/css/app.css`: tokens del Design System (`--wd-*`) y base común.
- `static/css/theme.css`: mapea esos tokens a las variables de Bootstrap (colores, radio, tipografía, botones, tarjetas, tablas, badges suaves). Es el único sitio donde se personaliza Bootstrap.
- `static/css/layout.css`: app shell (sidebar, topbar, hub de administración).
- `static/css/auth.css`: pantallas de acceso (login y cambio de contraseña), que no usan Bootstrap.
- `templates/layouts/app.html`: layout principal con sidebar y topbar. Las pantallas de acceso y las páginas de error son independientes y no lo usan.

La navegación se define en `navigation.py` y se filtra por rol en backend antes de llegar a la plantilla (ver `11_diseno_de_pantallas.md`, sección 5.5).

---

# 32. Comunicación HTTP

La comunicación principal seguirá:

```text
Navegador
    │
    │ HTTP Request
    ▼
Flask Route
    │
    ▼
Application Service
    │
    ▼
Repository / PostgreSQL
    │
    ▼
Service
    │
    ▼
Template / JSON
    │
    ▼
Navegador
```

---

# 33. Endpoints HTML y JSON

La interfaz principal utilizará rutas HTML.

**Convención de rutas.** Las rutas internas se escriben en inglés; el texto visible de la interfaz permanece en español. Las rutas ya implementadas (`/login`, `/logout`, `/dashboard`, `/health`) no se modifican.

Ejemplos conceptuales:

```text
/login
/logout
/dashboard

/tickets
/tickets/new
/tickets/<public_id>

/users
/users/new
/users/<id>
/users/<id>/edit
/users/<id>/role
/users/<id>/deactivate
/users/<id>/activate
/users/<id>/reset-password
/groups

/account
/account/password
/admin/settings
/admin/audit
/admin/backups
```

También podrán existir endpoints JSON específicos.

Ejemplos:

```text
/api/v1/notifications/unread
/api/v1/tickets/<id>/lock
/api/v1/tickets/<id>/lock/heartbeat
/api/v1/tickets/<id>/lock/release
```

La existencia de estos endpoints internos no implica que WorkDesk disponga todavía de una API pública externa.

**Formularios que el JavaScript envía por su cuenta (`v0.9.0`, entrega 8).** La subida con progreso y las confirmaciones en un modal envían el mismo formulario de siempre, pero desde el script. Para que la respuesta sea la de un envío normal, piden con la cabecera `X-WorkDesk-Fetch: 1` y el servidor (`responses.py`, `register_fetch_redirects`) contesta una redirección como `{"redirect": "/tickets/12"}` en lugar de seguirla; el script navega a esa página. Así el aviso de la página de destino no se consume en segundo plano y sus scripts arrancan como en cualquier navegación. No es una ruta nueva ni una API: es la misma respuesta con otra forma, y lo que hizo el servidor no cambia. Si la respuesta no es una redirección (un error del formulario), el script la muestra o envía el formulario de la forma normal, lo que es seguro porque un envío rechazado no guardó nada.

---

# 34. Versionado de API

Los endpoints JSON deberán utilizar un prefijo versionado cuando formen una interfaz reusable:

```text
/api/v1/
```

Esto permitirá modificar posteriormente contratos sin afectar necesariamente versiones anteriores.

**Estado (`v0.6.0`, entrega 1).** Los endpoints JSON que existen hoy (`GET /health`, `GET /notifications/unread-count`, `POST /tickets/<n>/lock/renew` y `POST /tickets/<n>/lock/release`, más el `401` de la sesión expirada) son consultas de los dos scripts propios de WorkDesk y no forman todavía una interfaz reutilizable, así que **no llevan** el prefijo `/api/v1/` ni se renombraron. Lo que sí tienen es una forma común de error, definida en `responses.py`:

```json
{"ok": false, "error": "lock_held", "message": "Alicia Mora está editando este ticket."}
```

El código es estable (`session_expired`, `lock_held`, `ticket_closed`) y el mensaje está pensado para mostrarse. Las respuestas correctas conservan su forma. Todas las respuestas, JSON o no, llevan además las cabeceras de seguridad de `security/headers.py` (`nosniff`, `X-Frame-Options`, `Referrer-Policy`, una política de contenido que solo permite lo que sirve WorkDesk y `Cache-Control: no-store` salvo en los archivos estáticos).

---

# 35. Persistencia

La persistencia utilizará:

```text
PostgreSQL
    +
SQLAlchemy
```

SQLAlchemy será el ORM principal.

Se utilizará preferentemente la sintaxis y modelo de trabajo moderno de SQLAlchemy.

---

# 36. Integración Flask-SQLAlchemy

Para simplificar la integración con Flask podrá utilizarse:

> `Flask-SQLAlchemy`

La extensión no sustituye SQLAlchemy.

Su finalidad será administrar de manera cómoda:

- engine;
- sesión;
- integración con contexto Flask.

Las consultas y modelos deberán seguir manteniendo una organización explícita.

---

# 37. Driver PostgreSQL

La comunicación con PostgreSQL utilizará:

> `psycopg`

correspondiente a la generación moderna del driver PostgreSQL para Python.

---

# 38. Migraciones

El esquema de la base de datos será gestionado mediante:

> **Alembic**

Para su integración con Flask podrá utilizarse:

> **Flask-Migrate**

Flask-Migrate actuará como integración y Alembic continuará siendo el motor de migraciones.

No deberá utilizarse `create_all()` como estrategia normal para evolucionar el esquema del sistema.

El flujo esperado será:

```text
Modificar modelos
      │
      ▼
Generar migración
      │
      ▼
Revisar migración
      │
      ▼
Aplicar migración
      │
      ▼
Ejecutar pruebas
```

Las migraciones generadas deberán revisarse antes de aplicarse.

---

# 39. Convenciones de persistencia

Se conservarán las decisiones de `09_modelo_de_datos.md`:

- PostgreSQL.
- Tablas y columnas en `snake_case`.
- Claves primarias `BIGINT`.
- Fechas mediante `TIMESTAMPTZ`.
- Integridad referencial.
- Eliminación lógica como mecanismo normal.
- Historial append-only.
- `JSONB` únicamente cuando esté justificado.
- Índices definidos según necesidades reales.
- Relaciones históricas preservadas.

---

# 40. Gestión de transacciones

Un caso de uso que modifica información deberá ejecutarse dentro de una transacción coherente.

Ejemplo:

```text
Cambiar estado
     │
     ├── actualizar ticket
     ├── actualizar SLA
     ├── registrar historial
     └── generar notificación
             │
             ▼
           COMMIT
```

Si ocurre un error antes de completar la operación:

```text
ROLLBACK
```

No deberá quedar un ticket actualizado sin el historial necesario debido a commits intermedios.

Los repositorios no realizarán commits independientes salvo procedimientos expresamente excepcionales.

---

# 41. Nivel de aislamiento

El MVP utilizará inicialmente el nivel normal de PostgreSQL:

> `READ COMMITTED`

Los casos que requieran coordinación adicional utilizarán mecanismos específicos:

- bloqueo de fila;
- restricciones únicas;
- control optimista;
- transacciones explícitas.

No se utilizará un nivel global más restrictivo sin necesidad.

---

# 42. Generación de `public_id`

Los identificadores visibles de tickets no se generarán mediante:

```text
MAX(public_id) + 1
```

Esa estrategia no es segura frente a concurrencia.

Se utilizará una secuencia PostgreSQL dedicada.

Conceptualmente:

```text
ticket_public_id_seq
```

Flujo:

```text
Crear ticket
     │
     ▼
nextval(sequence)
     │
     ▼
convertir a representación textual
     │
     ▼
guardar en public_id
```

La secuencia garantiza que dos creaciones concurrentes no reciban el mismo valor.

Podrán existir saltos en la numeración cuando una transacción se revierta.

Esto es aceptable.

El requisito es correlación y unicidad, no ausencia matemática de saltos.

---

# 43. Estado actual e historial

Se mantendrá el principio:

```text
tickets
    =
estado actual

historial_ticket
    =
secuencia histórica
```

La aplicación no deberá intentar utilizar el historial como sustituto permanente de las columnas actuales del ticket.

Tampoco deberá sobrescribir el historial cuando cambie el estado actual.

---

# 44. Historial append-only

Los siguientes registros serán tratados como históricos:

```text
historial_ticket
auditoria_administrativa
eventos_autenticacion
```

La aplicación ordinaria no proporcionará operaciones CRUD de modificación sobre estas entidades.

Una corrección extraordinaria deberá generar un nuevo evento compensatorio o seguir un procedimiento administrativo específico.

---

# 45. Historial desde la capa de aplicación

El historial será generado principalmente por los servicios que ejecutan los casos de uso.

Ejemplo:

```text
TicketService.cambiar_estado()
        │
        ├── valida transición
        ├── actualiza ticket
        ├── actualiza SLA
        ├── historial.registrar(...)
        └── notificaciones.crear(...)
```

No se trasladará toda la lógica de historial a triggers PostgreSQL.

La lógica en Python será más explícita, mantenible y testeable.

La base de datos continuará protegiendo la integridad estructural.

---

# 46. Autenticación

La autenticación del MVP estará basada en:

```text
username / contraseña
            │
            ▼
         Flask
            │
            ▼
      Usuario PostgreSQL
            │
            ▼
        Sesión web
```

No será necesario OAuth, Active Directory, LDAP ni proveedores externos para el MVP.

---

# 47. Hash de contraseñas

El algoritmo seleccionado será:

> **Argon2id**

Se utilizará mediante una biblioteca especializada, por ejemplo `argon2-cffi`.

Nunca se almacenará la contraseña original.

```text
Contraseña
    │
    ▼
Argon2id
    │
    ▼
password_hash
```

La configuración deberá permitir actualizar progresivamente los parámetros de costo cuando sea necesario.

## Política de contraseñas

La política se implementa en `security/password_policy.py` y es la única fuente de la regla: la utilizan el cambio de contraseña propio, las contraseñas temporales y el comando `create-admin`. Sus parámetros (longitud mínima configurable, tope, ausencia de reglas de composición) están definidos en `05_requisitos_no_funcionales.md` (RNF-009).

Las operaciones de contraseña de un usuario existente (`auth/credentials.py`) siguen el principio de transacción de la sección 40: no hacen commit y registran la auditoría en la misma transacción. Cambiar o restablecer una contraseña incrementa `token_version` e invalida las sesiones del usuario.

---

# 48. Flask-Login

Se utilizará:

> `Flask-Login`

para facilitar:

- identificación del usuario autenticado;
- `current_user`;
- protección de rutas;
- login;
- logout;
- carga del usuario.

Flask-Login no determinará por sí solo las autorizaciones del dominio.

---

# 49. Estrategia de sesiones

El MVP utilizará sesiones web firmadas por Flask.

La cookie contendrá únicamente información necesaria de sesión.

No deberán almacenarse:

- contraseñas;
- información sensible del ticket;
- permisos completos;
- datos confidenciales.

Como mínimo la sesión podrá mantener:

```text
usuario
momento_login
ultima_actividad
token_version
```

---

# 50. `token_version`

Cada usuario mantiene:

```text
usuarios.token_version
```

Al crear la sesión se copia la versión vigente.

En cada operación autenticada se compara:

```text
session.token_version
        ==
usuario.token_version
```

Si no coinciden:

```text
sesión inválida
→ logout
→ autenticación requerida
```

El valor podrá incrementarse ante eventos de seguridad como:

- cambio de contraseña;
- invalidación administrativa;
- cambio de rol;
- determinadas modificaciones de seguridad;
- desactivación (la reactivación no lo incrementa: las sesiones anteriores ya quedaron invalidadas al desactivar).

Esto permite invalidar sesiones anteriores sin mantener obligatoriamente una tabla persistente de sesiones.

---

# 51. Duración de sesión

Como valores iniciales:

```text
Inactividad máxima: 30 minutos
Duración total máxima: 8 horas
```

En cada solicitud autenticada se comprobarán ambos límites.

Cuando cualquiera se supere:

```text
sesión inválida
→ usuario debe autenticarse nuevamente
```

Los valores podrán parametrizarse posteriormente.

Estos límites no estaban implementados en `v0.1.0`. Se incorporan en `v0.2.0` como una entrega propia, con 30 minutos de inactividad y 8 horas de duración máxima como valores predeterminados, configurables mediante las variables de entorno `SESSION_IDLE_MINUTES` y `SESSION_MAX_HOURS`. Pasarán a la tabla `configuracion` cuando exista la administración (`v0.7.0`).

Implementación: la sesión conserva el instante de inicio y el de última actividad (en la cookie firmada); un `before_app_request` comprueba ambos límites en cada petición autenticada y, si alguno se supera, cierra la sesión y redirige al login con un aviso. Una sesión autenticada sin marcas de tiempo válidas se considera expirada. Las rutas técnicas (`/health` y `static`) no renuevan la actividad ni provocan la expiración. Las consultas que el navegador hace solo, sin que la persona haga nada (hoy, la del contador de la campana de notificaciones, cada 30 segundos), se comprueban como cualquier petición pero **no cuentan como actividad**: si contaran, una pestaña abandonada renovaría la sesión sin parar y el límite de inactividad (RNF-013) nunca se aplicaría. Con la sesión ya expirada responden `401` en JSON, sin cerrarla: la siguiente acción de la persona la cierra con su aviso. Valores menores o iguales a cero se rechazan al iniciar la aplicación.

---

# 52. Cookies

Las cookies de sesión deberán utilizar como mínimo:

```text
HttpOnly = True
SameSite = Lax
```

Cuando el sistema se ejecute mediante HTTPS:

```text
Secure = True
```

Durante desarrollo local mediante HTTP, `Secure` podrá mantenerse desactivado debido a la naturaleza del entorno.

Una futura instalación productiva deberá utilizar HTTPS.

---

# 53. Protección CSRF

Los formularios y operaciones autenticadas que modifiquen estado estarán protegidos frente a CSRF.

Se utilizará:

> `Flask-WTF / CSRFProtect`

Los formularios HTML incorporarán token CSRF.

Las peticiones JavaScript que modifiquen información deberán enviar igualmente un token válido.

Las operaciones `GET` no deberán modificar información.

**Implementación (`v1.0.0`, entrega 3).** El token no caduca por su cuenta (`WTF_CSRF_TIME_LIMIT = None` en `config.py`): vale lo que vive la sesión. Con el límite por defecto de Flask-WTF (una hora), quien dejaba abierta una pantalla de edición —su latido mantiene viva la sesión— recibía un 400 al guardar y perdía lo escrito. No se pierde protección: el secreto del token vive en la cookie de sesión firmada, así que el token de otra sesión nunca sirve, y la sesión caduca por inactividad (30 minutos) o a las 8 horas. `tests/test_csrf_lifetime.py` lo comprueba con un token «de hace ocho horas», con el de otra sesión y con uno alterado.

---

# 54. Autorización RBAC

El modelo será RBAC:

```text
Usuario
   │
   ▼
  Rol
   │
   ▼
Políticas
```

Roles estructurales:

```text
SOLICITANTE
TECNICO
SUPERVISOR
ADMINISTRADOR
```

No se creará una tabla de permisos dinámica para el MVP.

Las reglas estarán definidas explícitamente por la aplicación.

---

# 55. Políticas de autorización

Se implementarán políticas centralizadas.

Ejemplos:

```text
can_view_ticket()
can_comment_ticket()
can_add_internal_note()
can_assign_ticket()
can_change_priority()
can_manage_users()
can_view_audit()
```

Las rutas deberán utilizar estas políticas antes de ejecutar operaciones.

---

# 56. Seguridad en backend

Una operación no deberá considerarse autorizada únicamente porque un botón no aparezca en pantalla.

```text
Usuario
  │
  ├── botón oculto
  │
  └── intenta URL manualmente
             │
             ▼
         BACKEND
             │
             ▼
     autorización nuevamente
```

El backend siempre tendrá la decisión final.

## 56.1. Lo que llega del navegador (revisión previa a `v0.9.0`)

Todo lo que llega del navegador puede venir manipulado, y ningún valor llega crudo a una consulta. Un sondeo con valores extremos encontró errores 500 en unas veinte pantallas, de tres tipos, que ahora se tratan en un solo lugar cada uno:

- **Números que no caben en la columna.** Un id de más de 19 cifras en una ruta (`/users/99999999999999999999`), en `?page=` o en un campo oculto hacía que PostgreSQL respondiera «bigint fuera de rango». El conversor `int` de todas las rutas está acotado a `bigint` (`query_params.IdConverter`, registrado en `create_app`): fuera de rango la ruta no coincide y la respuesta es 404, como con un id que no existe. Los ids, las páginas y las fechas de la URL se leen con `int_arg`, `page_arg` y `date_arg` (`query_params.py`), y lo que no corresponde se ignora como cualquier filtro inválido. Los números de los formularios caben en un `integer` (`OptionalIntegerField`), porque con ellos se comparan versiones y órdenes. `parse_int` (`cleaning.py`) solo acepta dígitos ASCII: `int()` admite también «1_000» y dígitos de otros alfabetos.
- **El carácter nulo.** PostgreSQL no admite `\x00` en un texto: una búsqueda, un formulario o un nombre de usuario que lo traían hacían fallar la consulta, también la del inicio de sesión. Nadie lo escribe con el teclado, así que la petición entera se rechaza con 400 antes de que nada la lea (`security/request_checks.py`; se registra después del tope de las subidas, porque leer el formulario lee el cuerpo). El navegador (`User-Agent`), que no escribe la persona, se guarda sin caracteres de control.
- **Fechas en el límite del calendario.** `hasta=9999-12-31` necesitaba el día siguiente, que Python no puede representar. Una fecha de filtro debe estar entre 1900 y 9998.

`tests/test_input_limits.py` recorre todas las rutas con un número: el id más grande posible encaja (y, sin sesión, pide iniciarla) y uno más es un 404. Una ruta nueva queda cubierta sola.

---

# 57. Separación de comentarios internos

Las consultas deberán filtrar explícitamente los comentarios según visibilidad.

El sistema nunca deberá serializar indiscriminadamente todos los comentarios y confiar posteriormente en JavaScript para ocultar los internos.

La separación se aplicará antes de generar la respuesta.

**Implementación (`v0.4.0`, entrega 7).** `visible_comments_condition(user)` (`tickets/comments.py`) es la única fuente de la regla en SQL (personal: todos los activos; Solicitante: solo los públicos; cualquier otro caso: ninguno) y `list_comments(ticket, viewer)` y `get_comment(...)` la usan; `viewer` es obligatorio para que ninguna pantalla pueda listar sin decidir para quién. La política `can_view_comment` es su equivalente en Python y un test comprueba que coinciden. El plazo en que el autor puede editar o eliminar su comentario es la variable de entorno `COMMENT_EDIT_WINDOW_MINUTES` (30 por defecto, mayor que cero, validada al iniciar); pasará a la tabla `configuracion` en `v0.7.0`, como los límites de sesión.

---

# 58. Prevención de XSS

Jinja2 mantendrá su autoescape habilitado.

Los comentarios y descripciones de usuarios serán tratados como texto.

No se permitirá insertar HTML arbitrario sin un proceso de sanitización específico.

Se evitará utilizar:

```text
|safe
```

sobre contenido introducido por usuarios salvo justificación expresa.

---

# 59. Cabeceras básicas de seguridad

La aplicación deberá incorporar progresivamente cabeceras adecuadas, entre ellas:

```text
X-Content-Type-Options: nosniff
Referrer-Policy
Content-Security-Policy
```

Se evitarán recursos externos innecesarios, facilitando una política de contenido basada principalmente en:

```text
'self'
```

**Implementación (revisión previa a `v0.9.0`).** La política (`security/headers.py`) solo admite lo que sirve WorkDesk, y desde esta entrega ni los scripts ni los estilos admiten `'unsafe-inline'`: ya no queda ningún `style=` en las plantillas. Si alguien lograra inyectar HTML, tampoco podría añadir estilos propios, con los que se puede, por ejemplo, leer datos de la página con selectores. Bootstrap sigue funcionando, porque cambia estilos desde su script (`element.style`) y eso la política no lo prohíbe. La descarga de un adjunto lleva además su propia política, `default-src 'none'; sandbox`: el archivo lo subió una persona y, si un navegador llegara a mostrarlo en lugar de descargarlo, no podría ejecutar nada en el origen de WorkDesk. Los tests de navegador fallan ante cualquier violación (`securitypolicyviolation`), y `tests/test_frontend_conventions.py` ante cualquier estilo en línea.

---

# 60. Intentos fallidos de autenticación

El sistema utilizará inicialmente:

```text
Máximo aproximado: 5 intentos
Bloqueo temporal: 15 minutos
```

El proceso utilizará:

```text
intentos_fallidos
bloqueado_hasta
eventos_autenticacion
```

Un login exitoso podrá reiniciar los intentos fallidos de acuerdo con la política definida.

**Concurrencia (`v0.8.0`).** El contador se lee, se compara y se escribe. Si dos intentos llegan a la vez y ninguno bloquea la fila, los dos leen el mismo valor y el contador pierde actualizaciones: medido, 20 intentos simultáneos lo dejaban en 2, sin bloquear la cuenta. Por eso el login y el cambio de contraseña leen al usuario con `SELECT ... FOR UPDATE` antes de mirar el bloqueo y verificar la contraseña (`auth/security.py`). Los intentos sobre una misma cuenta se atienden de uno en uno, y los de cuentas distintas no se esperan entre sí. Es el mismo principio que el resto del sistema: bloquear la fila antes de decidir.

**Límite por equipo (`v0.8.0`, RN-178).** El bloqueo por cuenta no ve a quien prueba pocas contraseñas en muchas cuentas. Con `eventos_autenticacion` se puede contar: si desde una IP hubo `LOGIN_MAX_FAILED_PER_IP` fallos dentro del tiempo de bloqueo, los siguientes intentos desde ella se rechazan **antes** de buscar la cuenta. El recuento usa el índice `(ip_origen, fecha_hora)` y se serializa con un bloqueo consultivo por IP (`pg_advisory_xact_lock` sobre un hash de la IP), igual que la cuenta se serializa con su fila. Así, doce intentos simultáneos con un límite de tres dejan exactamente tres que llegan a mirar una cuenta. La IP es `request.remote_addr`; WorkDesk no confía en `X-Forwarded-For` porque esa cabecera la puede inventar cualquiera. Si todas las personas usan el mismo equipo y comparten la IP, el límite puede desactivarse con 0.

**Límites conocidos de la sesión y del servidor (`v1.0.0`, entrega 3).** Lo que WorkDesk no promete, dicho de frente:

- **La huella de la sesión** (`session_protection = "strong"`) es la IP de la conexión y el navegador con los que se inició sesión, y nada más (`auth/session.py`, `session_identifier`). La versión anterior dejaba que Flask-Login la tomara de `X-Forwarded-For`, una cabecera que escribe cualquiera: quien robara una cookie y supiera la IP de la víctima podía copiarla en la cabecera y pasar. Una persona cuya IP cambia a mitad de la jornada (DHCP, una VPN) debe iniciar sesión otra vez. El gancho que se sustituye (`login_manager._session_identifier_generator`) no es API pública: la versión de Flask-Login está fijada y un test falla si desaparece.
- **La cookie es una sesión firmada, sin estado en el servidor.** Cerrar sesión la borra del navegador, pero una copia hecha antes de cerrar seguiría valiendo hasta que caduque (30 minutos de inactividad, 8 horas en total) o hasta que cambie `token_version`, cosa que ocurre al cambiar la contraseña, el rol o desactivar la cuenta. Guardar las sesiones en la base permitiría revocarlas una a una; para una aplicación local, la combinación de `HttpOnly`, `SameSite=Lax`, la huella y los límites de tiempo se consideró suficiente.
- **`APP_ENV` solo admite `development`, `testing` y `production`** (`security/startup.py`). Las guardas de producción —clave larga, sin depuración, aviso de cookie sin `Secure`— cuelgan de que valga exactamente `production`; un valor mal escrito («prod», «Production») las apagaría todas sin avisar, así que impide arrancar.
- **El servidor que se usa es el de Flask**, por decisión del proyecto (aplicación local o de intranet, sin tecnología de despliegue). Sirve para una persona o un equipo pequeño en una red de confianza; no está endurecido para recibir tráfico de Internet. Si se abre a otros equipos de la red local, hay que hacerlo con `SESSION_COOKIE_SECURE=false` sabiendo que la contraseña y la cookie viajan sin cifrar por esa red, o poner delante un servidor HTTPS propio.

---

# 61. Archivos adjuntos

Los archivos se almacenarán siguiendo:

```text
PostgreSQL
   │
   └── metadatos

Sistema de archivos
   │
   └── contenido binario
```

El contenido del archivo no será almacenado como `BYTEA` dentro de PostgreSQL para el MVP.

**Comentarios y archivos compartidos (`v2.0.0`).** Las tareas y los proyectos usan las tablas `comentarios` y `archivos` de los tickets, con un solo dueño por fila garantizado por la base (`09`, sección 13 ter.3).

- **Por qué no tablas aparte:** los respaldos, la restauración, la retención y la validación de archivos leen una sola tabla. Con dos habría que duplicar cada una, y olvidar una dejaría archivos fuera de un respaldo sin que nadie lo note.
- **El riesgo que se acepta:** `ticket_id` deja de ser obligatorio, así que una consulta que dé por hecho que siempre hay un ticket fallaría. La entrega 3 revisó cada consulta de esas tablas, y una prueba comprueba la retención con archivos de tareas.
- **Lo común vive en `attached_files.py`:** guardar, descargar, previsualizar y armar el ZIP. Quién puede hacerlo lo decide cada área.

---

# 62. Directorio de archivos

Los adjuntos se mantendrán fuera de `static/`.

Ejemplo:

```text
instance/
└── uploads/
    ├── 2026/
    │   ├── 01/
    │   ├── 02/
    │   └── ...
```

La organización final podrá dividirse temporalmente para evitar un único directorio con miles de archivos.

---

# 63. Nombre físico de archivo

Nunca se utilizará directamente el nombre original como nombre físico.

Se generará un nombre interno impredecible y único.

Ejemplo conceptual:

```text
UUID
```

El nombre original continuará almacenado en PostgreSQL únicamente como metadata.

Ejemplo:

```text
nombre_original:
captura_error.png

nombre_interno:
f13ae69d23b94e8792a4be64c73d27ab
```

---

# 64. Ruta del archivo

`archivos.ruta_archivo` almacenará una ruta relativa controlada por WorkDesk.

No se almacenará como URL pública.

El backend resolverá la ruta desde el directorio raíz configurado.

Los parámetros entregados por el usuario nunca deberán convertirse directamente en rutas del sistema.

---

# 65. Validación de archivos

Antes de aceptar un archivo se validará:

- tamaño;
- cantidad;
- extensión permitida;
- tipo MIME;
- configuración vigente.

No se confiará exclusivamente en el nombre indicado por el usuario.

Los archivos rechazados no deberán quedar disponibles.

**Implementación (`v0.4.0`, entrega 8).** `tickets/storage.py` valida (lista blanca de extensiones y firma de bytes), escribe en un archivo temporal por bloques calculando el SHA-256, comprueba el tamaño mientras lee y solo entonces mueve el archivo a `AAAA/MM/<uuid>`; `tickets/attachments.py` registra los metadatos y el historial, y borra el archivo físico si la base de datos falla. Variables de entorno: `UPLOAD_MAX_BYTES` (10 MB), `UPLOAD_MAX_FILES_PER_TICKET` (20) y `UPLOADS_DIR` (por defecto `instance/uploads`); las dos primeras deben ser mayores que cero (se validan al iniciar) y pasarán a `configuracion` en `v0.7.0`. `MAX_CONTENT_LENGTH` se calcula a partir de ellas y una petición mayor responde 413. Los tests usan un directorio temporal: nunca tocan `instance/uploads`. La descarga se envía siempre como `attachment` con `nosniff`.

---

# 66. SHA-256

Durante el almacenamiento del archivo se calculará:

> **SHA-256**

El cálculo se realizará por bloques para evitar cargar archivos grandes completos en memoria.

El resultado se almacenará como representación hexadecimal en minúsculas.

El hash permitirá verificar integridad.

No constituirá automáticamente un mecanismo de deduplicación.

---

# 67. Flujo seguro de subida

La operación seguirá aproximadamente:

```text
Usuario
   │
   ▼
Archivo temporal
   │
   ├── validar tamaño
   ├── validar tipo
   └── calcular SHA-256
          │
          ▼
   generar nombre interno
          │
          ▼
      mover archivo
          │
          ▼
   registrar metadata BD
```

Si la persistencia en base de datos falla después de mover el archivo, la aplicación intentará eliminar compensatoriamente el archivo físico.

Los archivos huérfanos detectados deberán registrarse para diagnóstico.

---

# 68. Descarga de archivos

Los archivos nunca se expondrán directamente mediante:

```text
/static/uploads/...
```

El flujo será:

```text
GET archivo
    │
    ▼
buscar metadata
    │
    ▼
obtener ticket
    │
    ▼
comprobar autorización
    │
    ▼
resolver ruta interna
    │
    ▼
enviar archivo
```

El nombre original podrá utilizarse únicamente como nombre sugerido durante la descarga.

---

# 69. Eliminación de archivos

La eliminación normal será lógica.

```text
activo = FALSE
fecha_eliminacion
usuario_eliminacion_id
```

Esto no implicará inmediatamente la eliminación del archivo físico.

El archivo físico podrá eliminarse posteriormente mediante una política de retención habilitada explícitamente.

---

# 70. Concurrencia

WorkDesk utilizará dos barreras complementarias:

```text
1. Bloqueo lógico temporal
2. Control optimista mediante version
```

---

# 71. Bloqueo lógico de edición

Cuando un usuario entre en modo edición sobre un ticket, el frontend solicitará un bloqueo.

```text
Usuario A
    │
    ▼
Acquire lock
    │
    ▼
Ticket bloqueado temporalmente
```

Otro usuario podrá consultar el ticket pero no iniciar normalmente una edición incompatible mientras exista el bloqueo.

---

# 72. Tiempo inicial del bloqueo

Como configuración inicial se utilizará aproximadamente:

```text
TTL bloqueo: 120 segundos
Heartbeat: 45 segundos
```

Mientras el usuario permanezca editando, JavaScript renovará periódicamente el bloqueo.

Estos valores deberán mantenerse configurables.

---

# 73. Liberación

El bloqueo deberá liberarse:

- al guardar;
- al cancelar edición;
- cuando la aplicación determine que finalizó la edición.

Si el navegador se cierra inesperadamente, el bloqueo expirará automáticamente.

---

# 74. Adquisición transaccional de bloqueo

La adquisición seguirá una operación transaccional.

Conceptualmente:

```text
BEGIN

1. bloquear/consultar ticket
2. localizar bloqueo no liberado
3. normalizar bloqueo expirado
4. comprobar disponibilidad
5. crear nuevo bloqueo

COMMIT
```

La restricción única impedirá mantener dos bloqueos no liberados para el mismo ticket.

**Implementación (`v0.4.0`, entrega 11).** `tickets/locking.py` (`acquire_edit_lock`, `release_edit_lock` y `current_edit_lock`). Adquirir y renovar son la misma operación idempotente. Las pantallas que lo usan son `/tickets/<n>/edit` y `/tickets/<n>/priority` (comparten un bloqueo por ticket). La renovación y la liberación son dos rutas JSON (`POST /tickets/<n>/lock/renew` y `/lock/release`, con CSRF) que llama `static/js/tickets/edit-lock.js`; **no existen** las rutas `/api/v1/...` que sugerían los primeros borradores: WorkDesk no tiene una API aparte, son rutas del propio monolito. El tiempo de vida (120 s) y el latido (45 s) son `EDIT_LOCK_TTL_SECONDS` y `EDIT_LOCK_HEARTBEAT_SECONDS`.

---

# 75. Control optimista

El bloqueo visual no será suficiente para proteger la integridad.

Cada ticket utilizará:

```text
version
```

Cuando un usuario lee:

```text
version = 8
```

al intentar guardar el backend exige que siga siendo `8`.

Si otro proceso ya actualizó el ticket:

```text
version = 9
```

la operación se rechazará como conflicto.

---

# 76. SQLAlchemy y versión optimista

Cuando resulte conveniente se utilizará el soporte de versionado de SQLAlchemy asociado a:

```text
tickets.version
```

Una actualización exitosa incrementará:

```text
8 → 9
```

Una actualización basada en una versión antigua producirá un conflicto controlado.

---

# 77. Respuesta ante conflicto

La interfaz deberá informar al usuario que el ticket fue modificado por otra persona.

No deberá sobrescribir silenciosamente los cambios.

Conceptualmente:

```text
409 Conflict
```

La interfaz podrá solicitar recargar la información antes de continuar.

---

# 78. SLA

El cálculo de SLA estará implementado mediante un servicio específico.

```text
SLAService
```

El cálculo no deberá distribuirse arbitrariamente entre rutas, templates y consultas.

---

# 79. Tiempo y zona horaria

Los instantes se almacenarán utilizando UTC.

La zona inicial de negocio será:

```text
America/Santiago
```

Python utilizará `zoneinfo` para conversiones.

Las fechas mostradas al usuario serán convertidas a la zona correspondiente.

---

# 80. Cálculo de SLA

El cálculo deberá considerar:

- política aplicada;
- prioridad;
- fecha de inicio;
- horario laboral;
- días hábiles;
- feriados;
- períodos en espera;
- pausas;
- excepciones.

Los períodos históricos permanecerán persistidos según `09_modelo_de_datos.md`.

---

# 81. Snapshot de SLA

Cuando las condiciones aplicables cambien, no deberá reescribirse arbitrariamente el SLA histórico.

El período anterior se cerrará y se creará uno nuevo cuando corresponda.

El cierre de un período no reinicia el consumo: `SLAService` suma los `segundos_consumidos` de los períodos anteriores y calcula el vencimiento del período nuevo a partir de ese acumulado (ver RN-88 y `09_modelo_de_datos.md`, sección 20.3). Esta política se implementa junto con el SLA (`v0.5.0`).

Esto permite reconstruir las condiciones aplicadas al ticket durante su vida.

---

# 82. Evaluación del SLA

El estado podrá calcularse como:

```text
DENTRO
PROXIMO_A_VENCER
VENCIDO
```

Las denominaciones visibles podrán ajustarse en interfaz.

El SLA será informativo y no bloqueará el trabajo.

---

# 83. Procesos automáticos

Algunas operaciones no dependen directamente de una petición HTTP.

Ejemplos:

- cierre automático;
- comprobación de vencimientos SLA;
- notificaciones temporales;
- limpieza de bloqueos expirados;
- políticas de retención;
- respaldos programados cuando se habiliten.

Estas operaciones no deberán implementarse mediante JavaScript del navegador.

---

# 84. Scheduler

Para el MVP se utiliza un **comando propio**, sin dependencias nuevas:

> **`run-scheduler`** (`src/workdesk/scheduler.py`)

Se evaluó APScheduler y se descartó: las tareas del MVP son consultas a la base de datos que ya son idempotentes (sección 86), así que un bucle simple, o una ejecución única lanzada por el Programador de tareas de Windows o por `cron`, hace lo mismo sin otra dependencia que mantener.

```bash
python -m flask --app src.workdesk run-scheduler           # bucle: cada SCHEDULER_INTERVAL_SECONDS
python -m flask --app src.workdesk run-scheduler --once    # una pasada (cron / Programador de tareas)
```

No se utilizará Celery para el MVP.

Tampoco se requerirán:

- Redis;
- RabbitMQ;
- Kafka.

---

# 85. Scheduler separado del proceso web

Las tareas programadas deberán ejecutarse preferentemente mediante un proceso separado utilizando el mismo código del monolito.

```text
                   WorkDesk
                      │
        ┌─────────────┴─────────────┐
        │                           │
        ▼                           ▼
   Web Process                Scheduler Process
     Flask                       run-scheduler
        │                           │
        └─────────────┬─────────────┘
                      ▼
                 PostgreSQL
```

Esto evita depender de un hilo iniciado accidentalmente varias veces por el servidor web.

Ambos procesos forman parte del mismo sistema y del mismo repositorio.

No convierten la solución en microservicios.

---

# 86. Idempotencia de tareas

Las tareas programadas deberán poder ejecutarse repetidamente sin producir resultados duplicados incorrectos.

Ejemplo:

```text
buscar ticket Resuelto vencido
        │
        ▼
abrir transacción
        │
        ▼
volver a comprobar estado
        │
        ├── ya cerrado → no hacer nada
        │
        └── sigue válido → cerrar
```

Una tarea no deberá confiar exclusivamente en información obtenida antes de iniciar su transacción.

**Orden de bloqueo (`v0.5.0`).** Las tareas bloquean **siempre el ticket primero** y sus períodos o notificaciones después, que es el orden de los cambios de estado y de prioridad. En el orden contrario, un aviso y un cambio de estado simultáneos sobre el mismo ticket podían esperarse mutuamente (guardar una notificación pide el ticket por su clave foránea) y PostgreSQL abortaba a uno de los dos; un test con hilos lo comprueba.

---

# 87. Cierre automático

(Implementado en `v0.5.0`, entrega 8: `scheduler.run_auto_close` y `tickets/lifecycle.py`, `close_automatically`; reglas en `docs/06`, RN-170.)

El proceso programado buscará tickets:

```text
estado = RESUELTO
```

cuya fecha límite de validación haya finalizado.

Antes de cerrar deberá comprobar nuevamente:

- estado actual;
- configuración;
- validaciones;
- período;
- solicitantes cuando corresponda.

El cierre se realizará mediante el mismo servicio de aplicación utilizado por otras operaciones, identificando al actor como Sistema.

---

# 88. Notificaciones internas

Las notificaciones asociadas directamente a una operación del usuario deberán crearse preferentemente dentro de la misma transacción funcional.

Ejemplo:

```text
Reabrir ticket
    │
    ├── cambia estado
    ├── registra historial
    └── crea notificación
```

Las alertas dependientes del tiempo serán generadas por el scheduler.

---

# 89. Actualización de notificaciones

El MVP no utilizará WebSockets.

El navegador podrá consultar periódicamente:

```text
/api/v1/notifications/unread
```

Como referencia inicial podrá realizarse polling cada:

```text
30 segundos
```

También se actualizarán las notificaciones al navegar normalmente entre páginas.

**Implementación (`v0.5.0`, entrega 5).** El endpoint es `GET /notifications/unread-count` y responde `{"unread": N}` sin caché; no lleva el prefijo `/api/v1/` porque todavía no forma una interfaz reusable (sección 34), igual que los endpoints de renovar y liberar el bloqueo de edición. El navegador lo consulta cada 30 segundos, solo con la pestaña visible, y el número también se recalcula en el servidor en cada página.

---

# 90. Búsqueda

La búsqueda inicial utilizará capacidades de PostgreSQL.

Se distinguirán:

## 90.1. Identificador

Búsqueda exacta por:

```text
public_id
```

## 90.2. Filtros estructurados

- estado;
- prioridad;
- grupo;
- categoría;
- técnico;
- solicitante;
- fechas;
- SLA.

## 90.3. Texto

Inicialmente podrán utilizarse búsquedas razonables mediante `ILIKE` sobre campos seleccionados.

No se incorporará un motor externo de búsqueda.

---

# 91. Full Text Search futura

Cuando el volumen de datos y las mediciones lo justifiquen podrá utilizarse:

```text
PostgreSQL Full Text Search
+
índice GIN
```

No se utilizarán inicialmente motores como Elasticsearch únicamente para implementar búsqueda de tickets.

**Adelantada para la base de conocimiento (`v0.7.0`).** La búsqueda de artículos usa el texto completo de PostgreSQL desde el principio (se reutilizará en las mejoras posteriores): una columna `tsvector` generada, un índice GIN y una consulta que combina el diccionario `spanish` con las palabras sin tildes (`translate`), sin instalar extensiones. La lógica compartida está en `search.py`. La búsqueda de tickets sigue con `ILIKE`.

---

# 92. Detección básica de duplicados

La advertencia de posibles duplicados podrá reutilizar mecanismos de búsqueda textual y coincidencias simples.

No se requiere Machine Learning para el MVP.

La advertencia nunca reemplazará la decisión del usuario autorizado.

---

# 93. Paginación

Las consultas que puedan devolver una cantidad creciente de registros deberán utilizar paginación.

Ejemplos:

- tickets;
- usuarios;
- auditoría;
- historial;
- artículos;
- notificaciones;
- reportes detallados.

No se cargarán miles de registros únicamente para paginarlos posteriormente en JavaScript.

La paginación deberá realizarse en backend/PostgreSQL.

---

# 94. Evitar consultas N+1

Las relaciones utilizadas en listados deberán cargarse de forma deliberada.

SQLAlchemy podrá utilizar estrategias como:

```text
joinedload
selectinload
```

cuando las mediciones o consultas lo requieran.

La selección deberá hacerse según el tipo de relación y consulta.

---

# 95. Reportes

Los reportes utilizarán consultas específicas y no necesariamente los mismos objetos utilizados por las pantallas CRUD.

Para CSV se utilizarán capacidades estándar de Python.

Para XLSX podrá utilizarse:

> `openpyxl`

La exportación deberá respetar los mismos permisos y filtros que la consulta visible.

**Implementación (`v0.8.0`, entrega 7).** `exports.py` escribe las tablas: CSV con el módulo estándar `csv` y XLSX con `openpyxl` 3.1.5 en modo de solo escritura. También concentra las dos reglas de seguridad: la neutralización de fórmulas y la limpieza de caracteres de control. Cada pantalla arma sus filas con la misma consulta que muestra: `listing_statement` y `audit_statement` se extrajeron de la paginación para eso, y los reportes exportan el mismo `Report`. Las filas se leen por tramos y, en el listado, el estado del SLA lo decide SQL de una vez (`sla_condition`) en lugar del cálculo en Python ticket a ticket.

---

# 96. Logging

Se utilizará el módulo estándar:

```text
logging
```

de Python.

Los logs técnicos se mantendrán fuera de las tablas funcionales.

---

# 97. Niveles de logging

Se utilizarán:

```text
DEBUG
INFO
WARNING
ERROR
CRITICAL
```

`DEBUG` deberá limitarse principalmente al entorno de desarrollo.

---

# 98. Archivo de logs

Cada proceso escribe su propio archivo (desde `v0.8.0`):

```text
instance/logs/workdesk.log     servidor web y comandos
instance/logs/scheduler.log    planificador (run-scheduler)
```

La rotación se realiza mediante `RotatingFileHandler` del módulo estándar `logging`. Ese manejador no está pensado para que dos procesos escriban el mismo archivo. En Windows, rotar un archivo que otro proceso tiene abierto falla con `PermissionError`: el log crecería sin límite y se perderían archivos de la rotación (se reprodujo con dos procesos). Como el servidor web y el planificador viven a la vez, cada uno tiene su archivo. El archivo se abre al escribir la primera línea y no al arrancar (`delay=True`), para que los comandos de un momento, que casi nunca escriben, no lo retengan.

Como configuración predeterminada de `v0.1.0`:

```text
tamaño máximo por archivo: 5 MB
backups conservados: 5
```

Los valores son configurables mediante:

```text
LOG_LEVEL
LOG_MAX_BYTES
LOG_BACKUP_COUNT
```

Una estrategia temporal diferente podrá adoptarse posteriormente si aparece una necesidad operacional que la justifique.

---

# 99. Contexto de logging

Cuando corresponda podrá registrarse:

- fecha;
- nivel;
- módulo;
- usuario;
- request ID;
- endpoint;
- operación;
- tiempo;
- excepción.

No deberán registrarse:

- contraseñas;
- hashes completos cuando no sean necesarios;
- tokens;
- cookies;
- secretos;
- contenidos sensibles completos.

---

# 100. Request ID

Cada petición podrá recibir un identificador técnico.

Ejemplo:

```text
request_id
```

Ante un error, este identificador permitirá relacionar:

```text
mensaje al usuario
        ↕
log técnico
```

sin mostrar stack traces.

**Implementación (`v1.0.0`, entrega 4).** Cada línea del log lleva `req=` y `user=` (`logging_config.py`):

```text
2026-12-04 10:15:32,114 | WARNING | src.workdesk | req=9f3a1c07d2be user=14 | Acceso denegado: usuario_id=14 endpoint=admin.index
```

- **`req=`** es un identificador de 12 caracteres que genera `assign_request_id`, el primer gancho de `before_request`. Todo lo que una misma petición escribe lo comparte: el aviso previo y la traza del error se agrupan. Se genera siempre en el servidor: uno que llegara en una cabecera lo escribe cualquiera y permitiría hacerse pasar por otra petición.
- **`user=`** es el número de la cuenta, leído de la cookie de sesión **sin consultar la base de datos** (un log no puede consultar nada: si lo que anota es justo un fallo de la base, la consulta volvería a fallar dentro del propio registro). Sin sesión vale `-`. No se guardan nombres, correos ni IP en cada línea: son datos personales que el log no necesita (los accesos y su IP ya tienen su propia tabla, `eventos_autenticacion`).
- **Fuera de una petición** (el planificador, un comando) ambos valen `-`.
- **Registrar nunca falla por el contexto:** si el filtro no puede leer la sesión, deja `-`.
- **No se muestra al usuario.** La pantalla de error sigue sin decir nada técnico; el identificador es para quien lee el log. Mostrar uno en la página de error para que quien la vea lo cite al pedir ayuda queda para después.

`tests/test_log_context.py` comprueba el formato, que un fallo del servidor deja su traza en el archivo y nada técnico en la pantalla (RNF-032 y RNF-033), que un identificador de la cabecera nunca se usa y que ninguna contraseña, token CSRF, cookie, clave ni hash llega al archivo tras un inicio de sesión fallido y uno correcto, un cambio de contraseña equivocado, un acceso denegado y un error con la contraseña en el cuerpo de la petición.

---

# 101. Manejo de errores

Se utilizarán errores controlados.

Ejemplos:

```text
ValidationError
AuthorizationError
NotFoundError
BusinessRuleError
ConcurrencyError
StorageError
```

Las capas inferiores no deberán construir páginas HTML de error.

---

# 102. Respuestas de error

Ejemplos de códigos HTTP:

```text
400 Bad Request
401 Unauthorized
403 Forbidden
404 Not Found
409 Conflict
413 Payload Too Large
500 Internal Server Error
```

El usuario recibirá mensajes comprensibles.

Los detalles técnicos quedarán en logs.

---

# 103. Manejo transaccional ante error

Ante una excepción dentro de una operación de escritura:

```text
ROLLBACK
```

deberá ejecutarse antes de reutilizar la sesión.

No se continuará trabajando con una transacción fallida.

---

# 104. Health Check

Desde `v0.1.0` se proporciona:

```text
GET /health
```

El endpoint comprueba:

```text
aplicación Flask
+
PostgreSQL
```

Cuando ambos componentes responden devuelve estado `200`. Si PostgreSQL no está disponible, devuelve `503 Service Unavailable` con una respuesta pública mínima y registra el detalle técnico en logs.

En una evolución posterior podrán diferenciarse endpoints como:

```text
/health/live
/health/ready
```

si la topología de ejecución requiere separar liveness y readiness.

---

# 105. Configuración

La configuración técnica no se mezclará con el código.

Se utilizarán:

- clases/configuraciones por entorno;
- variables de entorno;
- configuración funcional en PostgreSQL cuando corresponda.

---

# 106. Variables de entorno

La configuración técnica utilizada desde `v0.1.0` contempla:

```text
APP_ENV
APP_TIMEZONE
SECRET_KEY
SESSION_COOKIE_SECURE
DATABASE_URL
TEST_DATABASE_URL
LOGIN_MAX_FAILED_ATTEMPTS
LOGIN_LOCK_MINUTES
LOG_LEVEL
LOG_MAX_BYTES
LOG_BACKUP_COUNT
```

Se incorporan en `v0.2.0` las variables de límites de sesión:

```text
SESSION_IDLE_MINUTES   (30 por defecto)
SESSION_MAX_HOURS      (8 por defecto)
```

Y la longitud mínima de contraseña:

```text
PASSWORD_MIN_LENGTH    (12 por defecto; entre 8 y 128)
```

Variables adicionales como raíces de uploads o backups podrán incorporarse cuando dichos módulos sean implementados.

Los secretos reales no deberán almacenarse en Git.

---

# 107. Archivo `.env`

Durante desarrollo podrá utilizarse:

```text
.env
```

El archivo real deberá quedar excluido mediante `.gitignore`.

El repositorio podrá contener:

```text
.env.example
```

sin credenciales reales.

---

# 108. Entornos

Se definirán conceptualmente:

```text
development
testing
production
```

## 108.1. Development

- depuración habilitada cuando corresponda;
- logs detallados;
- datos ficticios.

## 108.2. Testing

- base de datos de pruebas;
- configuración aislada;
- ejecución automatizada.

## 108.3. Production

Reservado para futuras instalaciones reales.

- depuración desactivada;
- secretos externos;
- HTTPS;
- logging adecuado;
- configuración endurecida.

---

# 109. Bootstrap e inicialización

La inicialización se implementará mediante comandos administrativos explícitos e idempotentes cuando corresponda.

Desde `v0.1.0` existen:

```text
python -m flask --app src.workdesk seed-roles
python -m flask --app src.workdesk create-admin
```

`seed-roles` crea los roles estructurales iniciales de forma idempotente.

`create-admin` permite crear el Administrador inicial mediante un flujo controlado y validado.

A medida que se incorporen estados, prioridades, categorías y configuración esencial podrán añadirse comandos adicionales o consolidarse la inicialización en un comando superior si aporta valor real.

No se creará anticipadamente un comando genérico de inicialización que oculte pasos todavía no implementados.

---

# 110. Datos de demostración

Existirá un mecanismo separado.

Conceptualmente:

```text
flask workdesk seed-demo
```

Este comando generará únicamente información ficticia.

No deberá ejecutarse accidentalmente en un entorno productivo.

---

# 111. Backups

Los respaldos incluirán:

```text
PostgreSQL
+
archivos adjuntos
```

La base de datos se respaldará utilizando herramientas oficiales de PostgreSQL.

Preferentemente:

```text
pg_dump
```

---

# 112. Formato de backup

El backup podrá empaquetarse como un archivo que contenga conceptualmente:

```text
backup/
├── database.dump
├── uploads/
└── manifest.json
```

El manifiesto podrá registrar:

- versión WorkDesk;
- fecha;
- revisión de migración;
- tamaño;
- archivos;
- hashes relevantes.

Finalmente podrá comprimirse como un único archivo.

**Implementación (`v0.8.0`, entrega 8, RN-181).** El paquete es `workdesk-respaldo-AAAAMMDD-HHMMSSZ.zip` (la hora en UTC), en `BACKUPS_DIR`, y su contenido está en `backups/package.py`:

```text
workdesk-respaldo-20261127-183522Z.zip
├── database.dump        pg_dump --format=custom (guardado sin volver a comprimir)
├── uploads/AAAA/MM/...  los adjuntos que el volcado referencia (solo el texto se comprime)
├── manifest.json        fecha, base, esquema, versiones, revisión de migraciones, contenido,
│                        avisos y el tamaño y el SHA-256 de cada archivo
└── manifest.sig         HMAC-SHA256 del manifiesto
workdesk-respaldo-20261127-183522Z.zip.sha256   la huella del paquete (formato de sha256sum)
```

El manifiesto no guarda una «versión de WorkDesk», porque el código no la declara. Guarda la revisión de migraciones, que es lo que decide si un volcado encaja con el código. Los adjuntos de texto se comprimen. Los demás (imágenes, PDF y documentos de Office) ya vienen comprimidos: medido con 100 MB, comprimirlos tardaba 30 veces más y no ahorraba nada.

---

# 113. Integridad del backup

Se calculará SHA-256 sobre el paquete final.

El valor será almacenado en:

```text
historial_backups.hash
```

Antes de restaurar se comprobará el hash.

**Implementación (`v0.8.0`, entrega 8).** No hay `historial_backups`. La huella del paquete va junto a él (`.sha256`), así que se comprueba también sin WorkDesk. La huella sola, sin embargo, no basta: quien altera un respaldo puede recalcularla. Por eso el manifiesto lleva la huella de cada archivo y va firmado con HMAC-SHA256. La clave se deriva de `SECRET_KEY` con un contexto propio, así que nunca coincide con la de las cookies. `backup-verify` (`backups/verification.py`) exige, sin necesitar la base de datos:

- la firma de esta instalación;
- que no sobre ni falte ningún archivo;
- el tamaño y la huella de cada uno, leídos con un tope;
- nombres seguros dentro del `.zip` (ni absolutos, ni con `..`, ni repetidos, ni enlaces);
- que `pg_restore --list` pueda leer el volcado y que este traiga la tabla de tickets.

Si falta el `.sha256`, se avisa y el contenido se comprueba igual.

---

# 114. Consistencia durante backup

Para evitar que la base de datos y los archivos correspondan a momentos incompatibles, una generación consistente deberá impedir temporalmente operaciones de escritura relevantes.

Podrá utilizarse un **modo de mantenimiento** breve mientras se produce la copia consistente.

Durante este período podrán mantenerse consultas cuando técnicamente sea seguro.

**Implementación (`v0.8.0`, entrega 8): sin modo de mantenimiento.** `backup-create` abre una transacción de solo lectura `REPEATABLE READ`, exporta su foto (`pg_export_snapshot`) y `pg_dump --snapshot` vuelca exactamente esa foto. En la misma transacción se leen las rutas de los adjuntos, así que el paquete trae justo los archivos que el volcado referencia: ni uno subido después ni restos de `_tmp`. Los adjuntos confirmados nunca se reescriben, y su copia se compara con la huella guardada al subirlos. Un bloqueo consultivo por esquema impide dos respaldos a la vez de la misma instalación, y `--lock-wait-timeout` hace que `pg_dump` falle en lugar de quedarse esperando durante una migración.

La contraseña llega a `pg_dump` en un archivo temporal privado (`PGPASSFILE`), nunca en los argumentos ni en `PGPASSWORD`. El proceso hijo no hereda `DATABASE_URL` ni `SECRET_KEY`, que `python-dotenv` deja en el entorno.

---

# 115. Restauración

La restauración se considerará una operación administrativa de alto impacto.

No se realizará como un CRUD normal mientras múltiples usuarios modifican el sistema.

El procedimiento recomendado será:

```text
1. entrar en mantenimiento
2. detener escrituras
3. comprobar backup
4. detener proceso web/scheduler cuando corresponda
5. restaurar PostgreSQL
6. restaurar archivos
7. verificar consistencia
8. iniciar aplicación
9. ejecutar health check
10. registrar resultado
```

La restauración podrá implementarse mediante un comando administrativo/CLI para mantener el procedimiento controlado.

**Implementación (`v0.8.0`, entrega 9, RN-182).** Es el comando `backup-restore` (`backups/restore.py`), que sigue este procedimiento:

- **Antes de tocar nada.**
  - Comprueba el respaldo entero (huellas, nombres, volcado y firma) y que su revisión de migraciones sea la del código o una anterior (`system/migrations.py`, con los scripts de Alembic).
  - Rechaza la operación si hay otras conexiones a la base, en lugar de un modo de mantenimiento.
  - Pide escribir el nombre de la base y crea un respaldo previo de lo actual.
- **La base, en una sola transacción.**
  - `pg_restore --list` lee el índice del volcado y se quitan las entradas que crean el esquema, que se conserva con sus permisos.
  - `pg_restore --use-list --no-owner --no-privileges` convierte el resto en SQL.
  - Un único script lleva `SET lock_timeout`, los `DROP` de todo lo que hay en el esquema, ese SQL y `token_version + 1` para cada usuario (todas las sesiones se cierran).
  - `psql --single-transaction --set=ON_ERROR_STOP=1` ejecuta el script: si cualquier sentencia falla, PostgreSQL lo deshace todo.
- **Los adjuntos.** Se preparan antes en una carpeta junto a la de adjuntos, comprobando otra vez cada huella contra el manifiesto ya verificado, y reemplazan a la carpeta actual con dos `rename` después de confirmar la base.
- **Después, a cargo de quien restaura:** iniciar la aplicación y comprobar el estado. Un respaldo de una versión anterior termina pidiendo `db upgrade`.

**Estado del sistema (`v0.8.0`, entrega 9, UI-029).** `system/status.py` comprueba por separado la aplicación, la base (si responde, en cuánto, su versión y su tamaño), las migraciones frente al código, el planificador, el espacio en disco, el último respaldo y los errores de los logs en las últimas 24 horas. Que una pieza falle no impide ver las demás, y ninguna comprobación escribe nada. El planificador deja un latido en cada pasada (`system/heartbeat.py`, `SCHEDULER_HEARTBEAT_FILE`): un archivo escrito de forma atómica, no una fila, para no escribir en la base cada minuto. `/health` sigue siendo la comprobación pública, sin detalles.

---

# 116. Registro de backups

Cada ejecución deberá utilizar:

```text
historial_backups
```

Estados:

```text
EN_PROGRESO
EXITOSO
FALLIDO
```

Una vez finalizado el backup, su registro se tratará como histórico.

**Implementación (`v0.8.0`, entrega 8): no se creó la tabla** (`docs/09`, 29.1). La carpeta con sus manifiestos es la fuente de verdad, y la auditoría administrativa registra cada creación, también la fallida (`RESPALDO_CREADO`, acción del sistema con la cuenta del sistema operativo que ejecutó el comando). Mientras se escribe, el paquete está en una carpeta `.tmp-respaldo-*` dentro de `BACKUPS_DIR` y solo toma su nombre final completo; `backup-list` señala los restos de uno interrumpido.

---

# 117. Retención

Las tareas de retención deberán ejecutarse únicamente cuando exista una política habilitada.

El comportamiento predeterminado será:

```text
MANTENER
```

No deberán ejecutarse eliminaciones automáticas destructivas basadas en una configuración inexistente.

---

# 118. Eliminación física mediante retención

Antes de eliminar físicamente un elemento deberá verificarse:

- política activa;
- antigüedad;
- referencias;
- integridad;
- trazabilidad;
- autorización del proceso.

No se deshabilitarán claves foráneas para forzar eliminaciones.

**Implementación (`v0.8.0`, entrega 10, RN-183).** `retention.py`, ejecutada por el planificador en cada pasada:

- **Las cuatro políticas empiezan apagadas.** Con una apagada no se ejecuta nada, ni siquiera la consulta.
- **Borra por tandas de 5000** (un atraso grande se pone al día en pocas pasadas), con cada política en su propia transacción.
- **Las notificaciones y los accesos** se borran con sentencias de Core. Las tablas de eventos rechazan los borrados desde el ORM, y esta es su única excepción, explícita y auditada.
- **Los archivos de los adjuntos eliminados.** Las filas se toman con `FOR UPDATE SKIP LOCKED` (dos planificadores se reparten el trabajo); primero se borra el archivo y después se anota `fecha_purga_archivo`. Si la transacción falla, la pasada siguiente encuentra la fila y la marca. La fila nunca se borra: el historial del ticket la nombra.
- **Los respaldos** que sobran se borran junto con su `.sha256`.
- **Lo que cada política borraría hoy** se cuenta con las mismas condiciones que el borrado, y un test comprueba que coinciden.
- **Medido:** sin nada que borrar, la consulta más cara (las notificaciones, que no tienen un índice por fecha) tarda unos 30 ms con 300 000 avisos, así que no se creó un índice.

---

# 119. Servidor web local

WorkDesk se ejecuta en el equipo local con el servidor que trae Flask (`flask run`).

**Decisión (cierre de `v0.8.0`):** no se incorpora un servidor web aparte ni ninguna otra tecnología para publicar la aplicación fuera del equipo. Es un proyecto personal que se ejecuta en local, y una dependencia así no tendría uso.

---

# 120. Topología inicial

La ejecución local podrá representarse así:

```text
┌──────────────────┐
│    Navegador     │
└────────┬─────────┘
         │ HTTP
         ▼
┌──────────────────┐
│      Flask       │
│    WorkDesk      │
└────────┬─────────┘
         │
         ├─────────────────────┐
         │                     │
         ▼                     ▼
┌──────────────────┐   ┌──────────────────┐
│   PostgreSQL     │   │ Almacenamiento   │
│                  │   │ local            │
└──────────────────┘   │ uploads / logs   │
                       └──────────────────┘

         ┌──────────────────┐
         │ Scheduler        │
         │ run-scheduler    │
         └────────┬─────────┘
                  │
                  ▼
             PostgreSQL
```

---

# 121. Docker

Docker no será obligatorio para comenzar el MVP.

La primera implementación podrá utilizar:

```text
Python virtual environment
+
PostgreSQL local
```

La incorporación posterior de Docker y Docker Compose podrá evaluarse para mejorar reproducibilidad o despliegue.

Evitar Docker inicialmente reduce complejidad adicional durante las primeras etapas de aprendizaje e implementación.

---

# 122. Dependencias principales

## 122.1. Dependencias incorporadas en `v0.1.0`

```text
Flask
Flask-SQLAlchemy
Flask-Migrate
Flask-Login
Flask-WTF
SQLAlchemy
Alembic
psycopg
argon2-cffi
python-dotenv
```

Para desarrollo y pruebas:

```text
pytest
pytest-xdist   (ejecución en paralelo de la suite)
ruff
```

## 122.2. Dependencias previstas para fases posteriores

Podrán incorporarse cuando la funcionalidad correspondiente sea implementada:

```text
openpyxl
```

No deberán instalarse anticipadamente únicamente porque aparezcan en la arquitectura objetivo.

---

# 123. Gestión de dependencias

Durante la implementación inicial se utilizarán:

```text
requirements.txt
requirements-dev.txt
```

`requirements.txt` contendrá dependencias necesarias para ejecutar WorkDesk.

`requirements-dev.txt` incluirá las dependencias de ejecución y las herramientas adicionales de desarrollo y testing.

Las versiones deberán mantenerse reflejadas en estos archivos cuando se agregue o actualice una dependencia.

La adopción futura de `pyproject.toml` podrá evaluarse si aporta una mejora concreta al empaquetado, tooling o mantenimiento del proyecto.

---

# 124. Calidad del código

Se utilizará:

> **Ruff**

para apoyar:

- linting;
- formato;
- detección de determinados problemas comunes.

La herramienta complementará, pero no sustituirá, la revisión lógica del código.

---

# 125. Convenciones Python

Se mantendrán:

- nombres descriptivos;
- funciones pequeñas cuando sea razonable;
- type hints en interfaces relevantes;
- ausencia de duplicación innecesaria;
- separación de responsabilidades;
- imports organizados;
- excepciones explícitas.

---

# 126. Nomenclatura

La base de datos mantendrá la nomenclatura española definida en `09_modelo_de_datos.md`.

Las entidades de dominio podrán mantener términos coherentes con dicha documentación:

```text
Ticket
Usuario
Prioridad
Categoria
Grupo
```

Los elementos de infraestructura utilizarán convenciones habituales del ecosistema Python cuando corresponda:

```text
create_app
config
extensions
services
repositories
```

La prioridad será mantener consistencia y comprensión, no traducir artificialmente cada término.

---

# 127. Pruebas

Las pruebas utilizarán principalmente:

> `pytest`

En `v0.1.0` la suite se mantiene deliberadamente simple dentro de `tests/`:

```text
tests/
├── conftest.py
├── test_app.py
├── test_auth.py
├── test_passwords.py
└── test_system.py
```

La suite inicial contiene 20 tests automatizados sobre la fundación técnica, autenticación, seguridad, health check y errores.

A medida que aumente el volumen de pruebas podrá evolucionar hacia una organización explícita por tipos:

```text
unit
integration
functional
```

sin crear carpetas vacías antes de que sean necesarias.

---

# 128. Pruebas unitarias

Evaluarán especialmente:

- reglas de estados;
- permisos;
- SLA;
- cierres;
- reaperturas;
- validaciones;
- cálculos;
- políticas.

Intentarán evitar dependencias externas cuando sea posible.

---

# 129. Pruebas de integración

Evaluarán:

- PostgreSQL;
- repositorios;
- transacciones;
- migraciones;
- restricciones;
- archivos;
- servicios coordinados.

Se utilizará una base de datos específica para pruebas.

---

# 130. Pruebas funcionales

Utilizarán el cliente de pruebas de Flask para comprobar flujos HTTP.

Como mínimo deberán cubrir:

- login;
- logout;
- permisos;
- creación de ticket;
- asignación;
- cambio de estado;
- resolución;
- cierre;
- reapertura;
- comentarios;
- adjuntos;
- búsqueda;
- notificaciones.

---

# 131. End-to-end

Las pruebas de navegador completas no serán obligatorias desde el primer incremento.

Podrán incorporarse posteriormente mediante una herramienta como Playwright para los recorridos críticos.

---

# 132. Base de datos de pruebas

Las pruebas no deberán ejecutarse contra la base de datos de desarrollo.

Desde `v0.1.0` se utilizan bases separadas:

```text
workdesk_dev   → desarrollo
workdesk_test  → pytest
```

La configuración de tests valida explícitamente que `TEST_DATABASE_URL` apunte a `workdesk_test` antes de ejecutar operaciones destructivas como `drop_all()`.

Esta protección reduce el riesgo de borrar accidentalmente el esquema de desarrollo durante una ejecución de pruebas.

## 132.1. Cómo se aísla cada test

La protección vive en `checked_database_url` (`tests/database.py`), que `tests/conftest.py` llama antes de crear o vaciar tablas; `tests/test_suite_infrastructure.py` comprueba que rechaza cualquier otra base.

Con unos 3000 tests, preparar y limpiar una base por test llegó a ser el 83 % del tiempo de la suite (medido sobre una muestra). Las decisiones, en orden de impacto:

- **El esquema se crea una vez por sesión** y entre tests solo se vacían las tablas que quedaron con filas, reiniciando las secuencias. Se descartó envolver cada test en una transacción que se deshace: WorkDesk depende de confirmaciones reales (`now()` es el instante de la transacción, de modo que el orden por fecha y los períodos de SLA cambiarían, y los tests con hilos usan conexiones que solo ven lo confirmado). `TRUNCATE` también se descartó: en esta base cuesta más que recrear el esquema.
- **Instantáneas** de los estados caros de construir (los 108 tickets de demostración): se construyen una vez por proceso y cada test restaura una copia exacta en milisegundos.
- **Paralelo** (`pytest-xdist`): cada proceso trabaja en su propio esquema de PostgreSQL dentro de `workdesk_test`, sin crear bases nuevas ni permisos adicionales.
- **Áreas por marcador** (`tests/areas.py`) para ejecutar solo lo que corresponde mientras se desarrolla; la suite completa se ejecuta cuando la entrega toca algo compartido y al cerrar cada versión (`17_calidad_y_pruebas.md`).
- **Respuestas cerradas** (revisión previa a `v0.9.0`). El cliente de pruebas (`ClosingClient`, en `conftest.py`) lee cada respuesta entera al recibirla y cierra el cuerpo de la petición. Antes, una descarga dejaba su archivo abierto hasta que lo recogía el recolector de basura, y una subida grande dejaba el suyo; en Windows un archivo abierto no se puede borrar y la limpieza de la carpeta temporal podía fallar al azar. Los avisos de recursos sin cerrar se muestran siempre (`pytest.ini`), para que una fuga nueva no pase inadvertida.
- **Un navegador de verdad** (revisión previa a `v0.9.0`). `tests/test_browser.py` sirve la aplicación del test con un servidor real, en otro hilo y en un puerto libre, sobre la misma base, y la abre con Playwright y el Edge del equipo (`WORKDESK_TEST_BROWSER` elige otro). Recorre cada pantalla con cada rol y comprueba cada script propio y la caché de los estáticos. Sin Playwright o sin el navegador, esas pruebas se saltan.

---

# 133. Datos ficticios

Todas las pruebas y demostraciones utilizarán información ficticia.

No se introducirán datos reales de organizaciones o usuarios como requisito de desarrollo.

---

# 134. Rendimiento

Para el MVP se priorizará:

- consultas paginadas;
- índices adecuados;
- evitar N+1;
- evitar consultas repetidas;
- cargar únicamente información necesaria;
- medir antes de optimizar prematuramente.

---

# 135. Connection Pool

SQLAlchemy administrará un pool de conexiones a PostgreSQL.

No se creará una nueva conexión manual en cada función.

Podrá utilizarse:

```text
pool_pre_ping
```

para detectar conexiones inválidas cuando resulte conveniente.

La configuración exacta del pool deberá ajustarse mediante pruebas antes de incrementar arbitrariamente sus valores.

## 135.1. Implementación (cierre de `v0.8.0`)

Con muchas personas a la vez, lo que deja colgada a una aplicación web casi nunca es una consulta lenta: es una espera que no termina. Una transacción que quedó abierta y retiene un bloqueo, una consulta desbocada o una petición esperando para siempre una conexión libre ocupan un hilo del servidor, y cuando se acaban los hilos nadie más es atendido. El módulo `src/workdesk/database.py` hace que **ninguna espera sea indefinida**:

| Variable | Por defecto | Qué limita |
| --- | --- | --- |
| `DATABASE_POOL_SIZE` y `DATABASE_MAX_OVERFLOW` | 10 y 10 | conexiones abiertas por proceso y las que se suman en un pico |
| `DATABASE_POOL_TIMEOUT_SECONDS` | 10 | lo que una petición espera una conexión libre |
| `DATABASE_POOL_RECYCLE_SECONDS` | 1800 | la edad de una conexión antes de renovarla (0: nunca) |
| `DATABASE_STATEMENT_TIMEOUT_SECONDS` | 30 | la duración de una consulta (`statement_timeout`) |
| `DATABASE_LOCK_TIMEOUT_SECONDS` | 10 | la espera de un bloqueo (`lock_timeout`); debe ser menor que la anterior |
| `DATABASE_IDLE_TRANSACTION_TIMEOUT_SECONDS` | 60 | una transacción abierta sin hacer nada (`idle_in_transaction_session_timeout`) |

- **Se leen solo al iniciar** (`settings.py`, `ENGINE_SETTINGS`): el motor se crea una vez, así que no están en la tabla `configuracion` ni tienen pantalla. Se validan al arrancar, todas a la vez. 0 desactiva los tres tiempos de PostgreSQL.
- **Los tiempos se fijan en cada conexión nueva** (evento `connect` con `set_config`), no en la URL: valen igual para la reserva de conexiones de la suite de tests, que no usa la URL.
- **El fin de una relación nunca queda antes que su inicio** (`closing_time`, desde `v2.0.0`): `now()` es la hora en que empezó la transacción, y una que esperó un bloqueo puede cerrar lo que otra creó mientras tanto. Toda participación, asignación o vínculo se cierra con esa función, y `test_data_integrity` lo exige.
- **Quien necesita más lo pide solo para su transacción** con `SET LOCAL`: la foto de un respaldo, que espera sin hacer nada mientras `pg_dump` vuelca, y las migraciones (`migrations/env.py`), que pueden crear un índice sobre una tabla grande. La espera de un bloqueo sigue rigiendo en las migraciones: es mejor que una falle a que deje en cola a todas las peticiones detrás de ella.
- **`pool_pre_ping`:** antes de entregar una conexión de la reserva se comprueba que siga viva, así que después de reiniciar PostgreSQL ninguna petición falla por una conexión muerta.
- **`hide_parameters`:** el texto de un error de SQL lleva la sentencia pero no sus valores, así que el log nunca recibe un hash ni un dato personal.
- **Lo que ve la persona** (`errors.py`): una consulta o un bloqueo que pasa de su tiempo, ninguna conexión libre o la base caída responden **503 con `Retry-After: 5`** y «WorkDesk no pudo atender tu solicitud a tiempo. Espera unos segundos e inténtalo de nuevo.» (RNF-007), en JSON para las consultas del propio JavaScript; la campana lo toma como pasajero y vuelve a consultar en el ciclo siguiente. El log anota el tipo de error, su SQLSTATE, el método y la ruta, sin la sentencia ni la consulta de la URL. **La página de error se dibuja sin los procesadores de contexto:** ellos calculan la persona, el menú y la campana, que consultarían la base en balde y, si el error vino de ella, volverían a fallar dentro del propio manejador. Antes, una página de error de una persona con sesión costaba una consulta (la campana) y, con la base caída, terminaba en la página genérica del servidor.
- **Ningún comando espera a una persona con una transacción abierta:** `create-admin` termina la suya antes de pedir los datos (el servicio vuelve a comprobarlo todo, con bloqueo, al crear).
- **Exportaciones** (`exports.py`): como mucho dos a la vez por proceso (`MAX_CONCURRENT_EXPORTS`). Una de 50 000 filas en Excel ocupa un hilo y un núcleo unos 10 s: sin tope, unas pocas personas exportando dejarían sin hilos al resto. Con el tope ocupado se pide reintentar, sin hacer esperar a nadie. Además, contar, auditar y leer las filas por tramos ocurre ahora **en una sola foto de la base** (`REPEATABLE READ`): antes, un ticket o un evento nuevo que llegara a mitad de la exportación desplazaba las filas entre un tramo y el siguiente, y una salía dos veces y otra ninguna (lo demostró una prueba).

**Medido** (cierre de `v0.8.0`, unos 20 000 tickets de los que 16 926 están en trabajo, un caso extremo; servidor de hilos y clientes en el mismo equipo de 6 núcleos):

| Personas a la vez, sin pausas entre clics | Peticiones por segundo | Mediana | p95 | Errores del servidor |
| --- | --- | --- | --- | --- |
| 25 | 45 | 0,5 s | 1,0 s | 0 |
| 100 | 44 | 2,2 s | 4,9 s | 0 (una respuesta 503 «ocupado») |

El rendimiento se mantiene al cuadruplicar la carga: las esperas crecen, pero nada se cae ni se cuelga. El límite es el del proceso de Python (un núcleo: el intérprete ejecuta un hilo a la vez) y no PostgreSQL, que apenas trabaja. Cada petición gasta unos 27 ms de CPU de Python de media (en el listado, unos 10 ms son dibujar la plantilla). Estas cifras se obtuvieron en el equipo local, con el servidor de hilos que ya trae Werkzeug. El proceso web no guarda en memoria nada que otro proceso necesite (la sesión va en la cookie y todo lo demás, en la base).

---

# 136. Caché

No se incorporará Redis ni una caché distribuida en el MVP.

Podrán aplicarse:

- cache de navegador para recursos estáticos;
- optimización de consultas;
- precarga selectiva.

Una capa de cache adicional deberá justificarse mediante medición.

## 136.1. La caché de los estáticos (revisión previa a `v0.9.0`)

Flask servía los estáticos con `Cache-Control: no-cache`: el navegador los guardaba, pero en cada navegación volvía a preguntar por cada uno (unos 16 por pantalla, con su respuesta 304 y su paso por la aplicación). `static_assets.py` aplica la **caché con huella**:

- `url_for('static', ...)` añade sola la huella del contenido (`?v=` y 16 cifras del SHA-256), así que ninguna plantilla cambia;
- la respuesta cuya huella coincide con el archivo actual se guarda un año (`public, max-age=31536000, immutable`); una huella vieja o inventada recibe el archivo de hoy con la caché de siempre, así que nada equivocado queda fijado;
- las fuentes de Bootstrap Icons ya traen la suya en la URL, y los archivos de `vendor/` nunca se modifican en su lugar;
- la huella se recalcula si el archivo cambia (no hace falta reiniciar en desarrollo);
- **un módulo que carga a otro** recibe su dirección desde la plantilla (`data-routes-url` en el Gantt) y usa `await import(...)`. Con un `import` normal pediría el archivo sin huella y el navegador podría mezclar dos versiones.

Además, el tipo de cada estático se fija al crear la aplicación: en Windows, Python lo lee del registro del sistema, donde algunos programas dejan `.js` como `text/plain`, y un script con ese tipo no se ejecuta. Un test de navegador comprueba que, de vuelta a una pantalla ya vista, el servidor no recibe ninguna petición de un estático.

---

# 137. Métricas operativas

Los dashboards obtendrán sus datos desde PostgreSQL mediante consultas específicas.

No se implementará inicialmente una plataforma externa de métricas.

Cuando una consulta agregada resulte costosa podrá optimizarse posteriormente mediante:

- mejores índices;
- consultas específicas;
- vistas;
- vistas materializadas;

si las mediciones lo justifican.

---

# 138. Observabilidad inicial

El MVP contará con:

```text
Logging
+
Health checks
+
Auditoría
+
Historial
```

Cada mecanismo posee una finalidad diferente.

```text
Logging
→ diagnóstico técnico

Historial
→ evolución funcional de ticket

Auditoría
→ acciones administrativas

Eventos autenticación
→ seguridad de acceso
```

No deberán mezclarse indiscriminadamente.

---

# 139. Dependencias entre módulos

Los módulos no deberán modificar directamente las tablas de otro módulo saltándose sus servicios cuando la operación implique reglas de negocio.

Ejemplo incorrecto:

```text
Notifications
    │
    └── actualiza estado ticket directamente
```

Ejemplo esperado:

```text
Notifications
    │
    └── invoca TicketService cuando realmente
        se requiere una operación de tickets
```

Para consultas simples podrán compartirse repositorios o query services cuando esté justificado.

---

# 140. Eventos internos

No se implementará un broker de eventos externo.

Cuando una operación requiera desencadenar efectos internos podrá utilizarse una coordinación explícita desde la capa de aplicación.

Ejemplo:

```text
resolver_ticket()
    │
    ├── ticket
    ├── historial
    ├── SLA
    └── notificaciones
```

Esto favorece claridad y transacciones consistentes.

Un sistema formal de eventos podrá incorporarse posteriormente si aparece suficiente complejidad.

---

# 141. Separación entre comandos y consultas

No se aplicará CQRS completo al MVP.

Sin embargo, conceptualmente se diferenciarán:

```text
Comandos
→ modifican estado

Consultas
→ recuperan información
```

Los reportes y dashboards podrán utilizar query services especializados sin obligar a pasar por objetos diseñados para edición.

---

# 142. Seguridad de la configuración

Valores como:

```text
SECRET_KEY
DATABASE_URL
```

no deberán estar dentro del repositorio con credenciales reales.

Las contraseñas de PostgreSQL tampoco deberán encontrarse hardcodeadas en Python.

---

# 143. Seguridad del almacenamiento

Las carpetas:

```text
instance/uploads
instance/backups
instance/logs
```

no deberán formar parte de las rutas estáticas servidas directamente por Flask.

Los backups deberán encontrarse separados de los adjuntos.

Desde `v0.8.0` (entrega 8) WorkDesk no arranca si `UPLOADS_DIR` o `BACKUPS_DIR` quedan dentro de `static`, o si una está dentro de la otra (`security/startup.py`, `storage_problems`). En Linux, cada respaldo se crea legible solo por su dueño (`0600`).

---

# 144. Principio de mínimo privilegio en archivos

Una autorización para ver un ticket no deberá asumirse automáticamente en componentes genéricos sin consultar la política vigente.

La descarga siempre se realizará dentro del contexto del recurso asociado.

---

# 145. Eliminación administrativa

Las operaciones destructivas deberán ejecutarse mediante servicios específicos.

No se implementarán endpoints genéricos capaces de eliminar arbitrariamente entidades del sistema.

Las restricciones funcionales y de integridad deberán evaluarse según el tipo de recurso.

---

# 146. Preparación para multiempresa

El MVP no incorporará:

```text
organizacion_id
tenant_id
```

en todas las tablas anticipadamente.

Esto aumentaría la complejidad sin una necesidad operativa actual.

La modularidad y separación del acceso a datos deberán permitir que una futura evolución multiempresa introduzca dicho concepto mediante una migración controlada.

No se diseñará una falsa arquitectura multi-tenant antes de que exista el requisito.

---

# 147. Preparación para API externa

Los casos de uso importantes permanecerán en servicios independientes de las rutas HTML.

Esto permitirá que en el futuro:

```text
HTML Route
     │
     ▼
TicketService

API Route
     │
     ▼
TicketService
```

ambas interfaces reutilicen la misma lógica.

Esta separación evita tener que reescribir el dominio para incorporar una API futura.

---

# 148. Preparación para almacenamiento externo

El acceso a archivos deberá realizarse mediante un servicio de almacenamiento.

Conceptualmente:

```text
StorageService
```

El MVP tendrá una implementación:

```text
LocalStorage
```

En el futuro podría existir:

```text
S3Storage
AzureBlobStorage
otro almacenamiento
```

sin modificar el comportamiento funcional del ticket.

No es necesario implementar esas alternativas durante el MVP.

---

# 149. Preparación para nuevas comunicaciones

Las notificaciones utilizarán un servicio propio.

Actualmente:

```text
InternalNotificationService
```

Posteriormente podrían añadirse:

```text
EmailNotificationService
PushNotificationService
WebhookNotificationService
```

sin modificar el núcleo del ticket.

---

# 150. Decisiones expresamente descartadas para el MVP

No se utilizarán como componentes obligatorios:

- microservicios;
- Kubernetes;
- Redis;
- Kafka;
- RabbitMQ;
- Celery;
- Elasticsearch;
- React;
- Angular;
- Vue;
- SPA completa;
- WebSockets;
- OAuth externo;
- LDAP;
- Active Directory;
- almacenamiento cloud;
- arquitectura serverless;
- multi-tenant operativo;
- Docker obligatorio;
- API Gateway;
- balanceador de carga;
- infraestructura de alta disponibilidad.

La exclusión no implica que sean tecnologías incorrectas.

Simplemente no existe actualmente una necesidad suficiente que justifique su complejidad.

---

# 151. Diagrama general de arquitectura

```mermaid
flowchart TB

    USER[Usuario / Navegador]

    subgraph FRONTEND[Presentación]
        JINJA[Jinja2]
        BOOT[Bootstrap]
        JS[JavaScript]
    end

    subgraph APP[WorkDesk - Flask]
        ROUTES[Routes / Blueprints]
        SERVICES[Application Services]
        POLICIES[Policies / Reglas]
        REPOS[Repositories]
    end

    subgraph INFRA[Infraestructura]
        STORAGE[Local Storage]
        JOBS[Scheduler]
        LOGS[Logging]
        BACKUP[Backup Service]
    end

    DB[(PostgreSQL)]

    USER --> FRONTEND
    FRONTEND --> ROUTES
    ROUTES --> SERVICES
    SERVICES --> POLICIES
    SERVICES --> REPOS
    REPOS --> DB

    SERVICES --> STORAGE
    SERVICES --> LOGS
    JOBS --> SERVICES
    BACKUP --> DB
    BACKUP --> STORAGE
```

---

# 152. Flujo arquitectónico de creación de ticket

```mermaid
sequenceDiagram
    actor U as Usuario
    participant R as Route
    participant S as TicketService
    participant P as Policies
    participant DB as PostgreSQL
    participant H as Historial
    participant N as Notificaciones

    U->>R: Crear ticket
    R->>S: crear_ticket(datos, usuario)
    S->>P: validar operación
    P-->>S: permitido
    S->>DB: BEGIN
    S->>DB: generar public_id
    S->>DB: INSERT ticket
    S->>H: registrar creación
    S->>N: generar notificaciones
    S->>DB: COMMIT
    S-->>R: ticket creado
    R-->>U: vista del ticket
```

---

# 153. Flujo arquitectónico de cambio de estado

```mermaid
sequenceDiagram
    actor U as Usuario
    participant R as Route
    participant S as TicketService
    participant P as EstadoPolicy
    participant SLA as SLAService
    participant DB as PostgreSQL

    U->>R: Cambiar estado
    R->>S: cambiar_estado(ticket, destino)
    S->>DB: obtener ticket
    S->>P: validar transición y permisos
    P-->>S: permitido
    S->>DB: actualizar ticket + version
    S->>SLA: actualizar período SLA
    S->>DB: registrar historial
    S->>DB: generar notificaciones
    S->>DB: COMMIT
    S-->>R: operación correcta
    R-->>U: ticket actualizado
```

---

# 154. Flujo arquitectónico de archivo adjunto

```mermaid
sequenceDiagram
    actor U as Usuario
    participant W as Web
    participant S as AttachmentService
    participant F as LocalStorage
    participant DB as PostgreSQL

    U->>W: Subir archivo
    W->>S: archivo + ticket
    S->>S: validar permisos
    S->>S: validar tamaño/tipo
    S->>S: calcular SHA-256
    S->>F: guardar con nombre interno
    S->>DB: registrar metadata
    DB-->>S: OK
    S-->>W: archivo registrado
    W-->>U: confirmación
```

---

# 155. Flujo del scheduler

```mermaid
flowchart TD

    TIMER[run-scheduler]
       |
       v
    QUERY[Buscar trabajo pendiente]
       |
       +--> SLA[Revisar SLA]
       |
       +--> CLOSE[Cierres automáticos]
       |
       +--> LOCKS[Normalizar bloqueos]
       |
       +--> RETENTION[Retención habilitada]
       |
       v
    SERVICES[Application Services]
       |
       v
    DB[(PostgreSQL)]
```

---

# 156. Principios de implementación

Durante el desarrollo deberán mantenerse las siguientes reglas:

1. Las rutas deben ser pequeñas.
2. La lógica de negocio no deberá estar en templates.
3. Los repositorios no deberán determinar permisos.
4. Los templates no constituyen seguridad.
5. Los servicios coordinan casos de uso.
6. Las operaciones relacionadas deberán compartir transacción.
7. El historial no se sobrescribe.
8. Los archivos no se sirven públicamente.
9. Las configuraciones sensibles permanecen fuera del código.
10. Las optimizaciones deberán justificarse mediante necesidad o medición.
11. La estructura modular deberá respetarse incluso dentro del monolito.
12. No se introducirán tecnologías distribuidas anticipadamente.

---

# 157. Matriz de decisiones arquitectónicas

| ID | Decisión | Selección |
| --- | --- | --- |
| ARQ-001 | Estilo arquitectónico | Monolito modular |
| ARQ-002 | Organización | Módulos + capas |
| ARQ-003 | Backend | Flask |
| ARQ-004 | Renderizado | Jinja2 server-side |
| ARQ-005 | Frontend | HTML + CSS + Bootstrap + JavaScript |
| ARQ-006 | Base de datos | PostgreSQL |
| ARQ-007 | ORM | SQLAlchemy |
| ARQ-008 | Integración ORM | Flask-SQLAlchemy |
| ARQ-009 | Migraciones | Alembic / Flask-Migrate |
| ARQ-010 | Driver PostgreSQL | psycopg |
| ARQ-011 | Autenticación web | Flask-Login |
| ARQ-012 | Password hashing | Argon2id |
| ARQ-013 | Sesión | Cookie firmada + token_version |
| ARQ-014 | CSRF | Flask-WTF / CSRFProtect |
| ARQ-015 | Autorización | RBAC + Policies backend |
| ARQ-016 | Archivos | Almacenamiento local protegido |
| ARQ-017 | Integridad de archivos | SHA-256 |
| ARQ-018 | Identificador ticket | Secuencia PostgreSQL |
| ARQ-019 | Concurrencia | Lock temporal + versión optimista |
| ARQ-020 | Procesos automáticos | Comando propio `run-scheduler` |
| ARQ-021 | Mensajería distribuida | No requerida |
| ARQ-022 | Notificaciones UI | Polling |
| ARQ-023 | Búsqueda | PostgreSQL |
| ARQ-024 | Logging | Python logging + rotación |
| ARQ-025 | Backups BD | pg_dump |
| ARQ-026 | Testing | pytest |
| ARQ-027 | Calidad código | Ruff |
| ARQ-028 | Servidor web | El de Flask, en local |
| ARQ-029 | Contenedores | No obligatorios |
| ARQ-030 | Microservicios | No para MVP |

---

# 158. Correspondencia con requisitos no funcionales

| Área RNF | Respuesta arquitectónica |
| --- | --- |
| Rendimiento | PostgreSQL, índices, paginación, consultas controladas |
| Concurrencia | lock temporal + `version` |
| Seguridad | Argon2id, sesiones, CSRF, RBAC |
| Privacidad | políticas backend y filtrado |
| Archivos | almacenamiento protegido |
| Historial | append-only |
| Auditoría | servicio específico |
| Errores | excepciones controladas + logging |
| Logs | rotación configurable |
| Health check | endpoints técnicos |
| Backup | pg_dump + archivos + SHA-256 |
| Retención | scheduler + políticas explícitas |
| Usabilidad | SSR + Bootstrap + JS selectivo |
| Mantenibilidad | módulos + capas |
| Testing | pytest |
| Ejecución local | Flask + PostgreSQL |
| Funcionamiento offline | recursos frontend locales |
| Evolución | servicios y módulos desacoplados |

---

# 159. Riesgos arquitectónicos

## 159.1. Crecimiento excesivo del módulo Tickets

**Riesgo**

El módulo de tickets concentra una cantidad significativa de comportamiento.

**Mitigación**

Dividir internamente por responsabilidades cuando aumente su tamaño:

```text
tickets/
├── assignment/
├── lifecycle/
├── comments/
├── attachments/
└── relations/
```

sin convertir prematuramente cada responsabilidad en un servicio independiente.

## 159.2. Libertad excesiva de Flask

**Riesgo**

Flask permite organizar el código de muchas formas y podría provocar inconsistencia.

**Mitigación**

Mantener la estructura de módulos y capas definida por este documento.

## 159.3. Inconsistencia entre archivos y base de datos

**Riesgo**

El sistema de archivos y PostgreSQL no comparten una única transacción.

**Mitigación**

- almacenamiento temporal;
- operaciones compensatorias;
- SHA-256;
- logs;
- backups conjuntos;
- validaciones de consistencia.

## 159.4. Ejecución duplicada de tareas

**Riesgo**

Iniciar el scheduler dentro de múltiples procesos web podría ejecutar una tarea varias veces.

**Mitigación**

Ejecutar un proceso scheduler separado y diseñar tareas idempotentes.

## 159.5. Sesiones comprometidas

**Riesgo**

Una cookie de sesión comprometida podría utilizarse hasta su expiración.

**Mitigación**

- `HttpOnly`;
- `SameSite`;
- HTTPS futuro;
- expiración;
- inactividad;
- `token_version`;
- invalidación después de cambios de seguridad.

Una futura operación productiva de mayor riesgo podrá justificar sesiones persistentes server-side.

## 159.6. Complejidad del SLA

**Riesgo**

El cálculo de horarios laborales, feriados, pausas y excepciones puede crecer rápidamente.

**Mitigación**

Mantener todo el cálculo centralizado en `SLAService` y cubrirlo ampliamente mediante pruebas unitarias.

---

# 160. Decisiones futuras no pertenecientes al MVP

Quedan deliberadamente fuera de esta arquitectura operativa inicial:

- infraestructura cloud definitiva;
- proveedor productivo;
- dominio público;
- HTTPS productivo concreto;
- Kubernetes;
- balanceo;
- alta disponibilidad;
- almacenamiento cloud;
- CDN;
- multiempresa;
- API pública completa;
- OAuth externo;
- aplicaciones móviles;
- microservicios.

Estas decisiones deberán tomarse únicamente cuando exista el requisito correspondiente.

---

# 161. Regla para incorporar nuevas tecnologías

Antes de incorporar una nueva tecnología deberá poder responderse:

1. ¿Qué problema concreto resuelve?
2. ¿Existe ya ese problema?
3. ¿La solución actual es insuficiente?
4. ¿Qué complejidad agrega?
5. ¿Qué dependencia introduce?
6. ¿Cómo será probada?
7. ¿Cómo será mantenida?
8. ¿Afecta el funcionamiento local?
9. ¿Afecta la trazabilidad?
10. ¿Existe una alternativa más simple?

Si no existe una justificación suficiente, la tecnología no deberá incorporarse.

---

# 162. Regla de dependencia

Conceptualmente se buscará que:

```text
Presentación
     │
     ▼
Aplicación
     │
     ▼
Dominio
     │
     ▼
Persistencia / Infraestructura
```

Las dependencias no deberán invertirse arbitrariamente.

Especialmente el dominio no deberá depender de:

```text
HTML
Bootstrap
JavaScript
```

Las reglas fundamentales del ticket deberán continuar siendo válidas independientemente de la interfaz utilizada.

---

# 163. Definición de arquitectura suficiente para comenzar implementación

La arquitectura se considerará suficientemente definida para iniciar el desarrollo cuando se encuentren cerradas las decisiones sobre:

- framework;
- estructura de código;
- módulos;
- base de datos;
- ORM;
- migraciones;
- autenticación;
- sesiones;
- autorización;
- archivos;
- concurrencia;
- procesos automáticos;
- SLA;
- notificaciones;
- búsqueda;
- logging;
- backups;
- pruebas;
- ejecución.

El presente documento cierra dichas decisiones para el MVP.

Las variaciones menores de implementación no requerirán modificar este documento mientras respeten sus principios.

Una modificación deberá registrarse cuando cambie una decisión arquitectónica significativa.

---

# 164. Arquitectura resultante

La arquitectura final del MVP puede resumirse como:

```text
                           USUARIO
                              │
                              ▼
                        Navegador Web
                              │
          HTML + Bootstrap + JavaScript
                              │
                              ▼
                         Flask / Jinja
                              │
                              ▼
                    ┌─────────────────┐
                    │  Routes         │
                    ├─────────────────┤
                    │  Services       │
                    ├─────────────────┤
                    │  Policies       │
                    ├─────────────────┤
                    │  Repositories   │
                    └────────┬────────┘
                             │
             ┌───────────────┼───────────────┐
             │               │               │
             ▼               ▼               ▼
        PostgreSQL      Local Storage      Logging
                             │
                             ▼
                          Uploads

                   Scheduler independiente
                             │
                             ▼
                    Application Services
```

---

# 165. Principio rector

> **WorkDesk utilizará una arquitectura suficientemente profesional para preservar seguridad, integridad, trazabilidad, mantenibilidad y evolución, pero suficientemente simple para que su complejidad continúe estando al servicio del producto y no se convierta en un objetivo por sí misma.**

---

## Fin del documento
