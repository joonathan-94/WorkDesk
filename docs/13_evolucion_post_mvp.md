# 13_evolucion_post_mvp.md

# WorkDesk — Evolución posterior al MVP

**Versión:** 2.0  
**Estado:** BACKLOG EVALUADO Y HOJA DE RUTA APROBADA (2026-12-05) — fuera del alcance del MVP; el orden de las versiones está decidido, las fechas no  
**Proyecto:** WorkDesk  
**Objetivo:** dejar definidas, evaluadas y ordenadas las mejoras previstas después de `v1.0.0`, sin interferir con el desarrollo del MVP  

---

## 1. Propósito y alcance de este documento

Este documento reúne las mejoras que se han considerado para después de `v1.0.0` y que superaron una primera evaluación de valor, coherencia con la arquitectura y esfuerzo. Cada una tiene un identificador `EVO-nn`.

- **No altera el MVP.** El alcance y el orden del MVP siguen en `12_roadmap.md` y sus requisitos en `04_requisitos_funcionales.md`.
- **No compromete fechas.** La hoja de ruta de la sección 3 fija el orden de las versiones, no un calendario.
- **No sustituye el análisis posterior.** Antes de implementar cualquier `EVO-nn` se hará su propio análisis (requisitos y reglas de negocio, modelo de datos, diseño de pantallas, pruebas y actualización de documentos), siguiendo los principios de priorización de `02_objetivos.md` (sección 12) y la mitigación del crecimiento descontrolado del alcance de `01_vision_del_proyecto.md` (sección 15).
- Las ideas marcadas **«a evaluar»** no están comprometidas: se decidirá si se hacen cuando las anteriores estén en uso y exista una necesidad real.

El tema oscuro (`v1.1.0`) y la evaluación de las actualizaciones en tiempo real se documentan en `12_roadmap.md` (sección 32). La hoja de ruta que ordena el tema oscuro y estas ideas está en la sección 3.

---

## 2. Principios

**P1. WorkDesk es una aplicación 100 % local o de intranet, de forma permanente.** No depende de Internet ni de servicios externos: no habrá correo electrónico, SMS, mensajería, nube, proveedores externos de autenticación (OAuth, autenticación social) ni APIs de terceros. Todas las notificaciones y comunicaciones son internas a la aplicación. WorkDesk se ejecuta en un equipo local o en un servidor propio de la organización. *(Decisión del 2026-11-15; sustituye a los textos anteriores que dejaban esos canales como posibilidad futura.)* Lo que funciona dentro de la propia intranet, por ejemplo un directorio LDAP o Active Directory, no se descarta y se evaluará cuando exista un caso real.

**P2. Los seis estados estructurales no cambian.** Los nuevos tipos y flujos se apoyan en atributos, relaciones y catálogos controlados, no en estados nuevos ni en workflows creados por usuarios (fuera del MVP según `04_requisitos_funcionales.md`, sección 33).

**P3. Sin inteligencia artificial ni aprendizaje automático, de forma permanente.** Ninguna idea de este documento la requiere. *(Decisión del 2026-12-05, que cierra la asistencia inteligente que `02_objetivos.md`, sección 11.6, dejaba abierta.)*

**P4. La prioridad la decide siempre una persona.** Las matrices y las reglas sugieren, no imponen (`06_reglas_de_negocio.md`, RN-19 a RN-23).

**P5. Sin dependencias nuevas sin necesidad demostrada,** de Python o de JavaScript. Se prefieren PostgreSQL, Jinja2, Bootstrap y JavaScript nativo. *El Gantt del módulo de proyectos (EVO-26) se construye con SVG y JavaScript nativo, sin librería (decisión del 2026-12-05, que deja sin efecto la excepción acordada el 2026-11-15). Solo si su prueba de concepto demostrara que no es viable se volvería a evaluar una librería local, con las condiciones de la sección 8.*

**P6. Los datos personales y de evaluación** (activos, ausencias, carga y tiempos de trabajo) quedan sujetos a permisos por rol, a la política de retención (RF-110 y RF-111) y a auditoría.

**P7. Los registros históricos siguen el patrón append-only del proyecto:** una corrección es un registro nuevo, nunca una edición del anterior.

---

## 3. Olas y hoja de ruta

Las **olas** agrupan las ideas por tema y por dependencias. La **hoja de ruta**, aprobada el 2026-12-05, fija el orden de las versiones: primero las tres prioridades del proyecto (el tema oscuro, los activos y los proyectos) y después el resto.

| Ola | Tema | Ideas | Depende de (MVP) |
| --- | --- | --- | --- |
| 1 | Autoservicio y base de conocimiento | EVO-03, EVO-04 y EVO-06 (EVO-01 ya está en el MVP, `v0.9.0`; EVO-02 y EVO-05 se descartaron el 2026-12-05) | Base de conocimiento (`v0.7.0`) |
| 2 | Automatización operativa y productividad | EVO-07 a EVO-11, EVO-33 a EVO-47 y EVO-49 (EVO-08 se adelanta a la ola 5) | Grupos y asignación (`v0.4.0`), scheduler y calendario laboral (`v0.5.0`), carga de trabajo (`v0.6.0`), configuración (`v0.7.0`), reportes y respaldos (`v0.8.0`) |
| 3 | Flujos ITSM sobre el mismo flujo de tickets | EVO-12 a EVO-14 (el incidente masivo de EVO-13 es opcional; a evaluar: EVO-15 y EVO-16) | Relaciones entre tickets (`v0.4.0`), notificaciones (`v0.5.0`), búsqueda de texto (EVO-40) |
| 4 | Activos tecnológicos (CMDB local mínima) | EVO-17 a EVO-19 y EVO-48 (a evaluar: EVO-20 y EVO-21) | Usuarios, ubicaciones, exportación (`v0.8.0`), notificaciones (`v0.5.0`) |
| 5 | Gestión de proyectos y tareas (módulo de primer nivel, solo para el personal) | EVO-22 a EVO-29 y EVO-50 a EVO-57, con EVO-08 y EVO-10 (a evaluar: EVO-30) | Grupos, comentarios y adjuntos (`v0.4.0`), calendario laboral, notificaciones y scheduler (`v0.5.0`), carga de trabajo (`v0.6.0`), configuración (`v0.7.0`), exportación (`v0.8.0`) y los activos de la ola 4 |

### Hoja de ruta por versiones

| Prioridad | Versión | Tema | Ideas | Entregas |
| --- | --- | --- | --- | --- |
| 1 | `v1.1.0` | Tema oscuro | `12_roadmap.md`, sección 32 | 7 |
| 2 | `v1.2.0` | Activos | EVO-17, EVO-48, EVO-18 y EVO-19 | 5 |
| 3 | `v2.0.0` | Proyectos I: núcleo, vistas y colaboración | EVO-22, EVO-23, EVO-50, EVO-10, EVO-24 y EVO-51 | 8 |
| 3 | `v2.1.0` | Proyectos II: planificación | EVO-25, EVO-26 y EVO-28 | 9 |
| 3 | `v2.2.0` | Proyectos III: ágil y software | EVO-52, EVO-53 y EVO-54 | 5 |
| 3 | `v2.3.0` | Proyectos IV: portafolio, recursos y automatización | EVO-08, EVO-27, EVO-29, EVO-55, EVO-56 y EVO-57 | 7 |
| 4 | `v2.4.0` | Productividad y reportes de tickets | EVO-36, EVO-38, EVO-39, EVO-40 (en tickets y en el buscador global), EVO-41, EVO-42, EVO-43 y EVO-49 | 7 |
| 5 | `v2.5.0` | Base de conocimiento | EVO-04, EVO-03 y EVO-06 | 4 |
| 6 | `v2.6.0` | Operación y colaboración | EVO-44, el aviso de la primera respuesta vencida (RF-082), EVO-34, EVO-35, EVO-47, EVO-45, EVO-46 y EVO-37 | 8 |
| 7 | `v2.7.0` | Automatización de tickets | EVO-07, EVO-09 y, solo si hay guardias reales, EVO-11 | 4 o 5 |
| 8 | `v2.8.0` | ITSM | EVO-12, EVO-13 (el incidente masivo, opcional) y EVO-14 (paso 1) | 4 o 5 |

La última entrega de cada versión es su cierre: revisión total, documentación, capturas y etiqueta. El detalle de las entregas de los proyectos está en la sección 8 y el del tema oscuro, en `12_roadmap.md` (sección 32).

**Por qué este orden.** Las tres primeras versiones son las prioridades del proyecto. Los activos van antes que los proyectos porque la renovación de equipos es el proyecto típico de TI: con los activos hechos, un proyecto puede crear una tarea por cada equipo (EVO-24). Los proyectos van antes que las mejoras de tickets porque varias piezas se construyen una vez allí y los tickets las reutilizan:

| Pieza | Se construye en | La reutilizan |
| --- | --- | --- |
| Menciones y observadores | `v2.0.0` (EVO-23) | EVO-35 y EVO-47 |
| Vistas guardadas | `v2.0.0` (EVO-50) | EVO-42 en los tickets |
| Atajos de teclado | `v2.0.0` (EVO-50) | EVO-43 en los tickets |
| Aviso de novedades | `v2.0.0` (EVO-50) | EVO-41 en los tickets |
| Búsqueda de texto completo | `v2.0.0` (EVO-50) | EVO-40 en los tickets y el buscador global |
| Ausencias | `v2.3.0` (EVO-08) | EVO-09 y EVO-11 |
| Motor de automatizaciones y recurrentes | `v2.3.0` (EVO-57) | EVO-07 y EVO-45 |

**Fuera de la hoja de ruta.**
- **A evaluar con un caso real:** las actualizaciones en tiempo real (SSE, `12_roadmap.md`, sección 32), las excepciones manuales de SLA (EVO-33), la visibilidad del personal que el Administrador podría restringir, la vista previa de PDF, EVO-15, EVO-16, EVO-20, EVO-21 y EVO-30, «Archivar» en la retención, LDAP o Active Directory de la intranet, y las pruebas automáticas en Firefox y Safari.
- **Descartado:** EVO-02 y EVO-05 (2026-12-05); la búsqueda por texto en categoría, técnico o grupo (la cubre EVO-40); la paleta de comandos (los atajos cubren el caso); y, **de forma permanente**, el multidioma, la multiempresa, el correo, la nube, el inicio de sesión externo y la inteligencia artificial (P1 y P3).

---

## 4. Ola 1 — Autoservicio y base de conocimiento

### EVO-01 — Deflexión de tickets en tiempo real

**Implementado en `v0.9.0` (entrega 6), por decisión del proyecto.** Se adelantó al MVP en su forma más simple: mientras se escribe el **título** en «Crear ticket», `GET /knowledge/suggest` devuelve hasta 5 artículos publicados y legibles para esa persona, en un panel `aria-live` («Esto podría ayudarte») cuyos enlaces se abren en otra pestaña para no perder lo escrito. Basta con que aparezca una palabra significativa (de cuatro letras o más y que no sea de uso común), ordenadas por relevancia. No mira la descripción, no sugiere tickets parecidos (eso sigue siendo la advertencia de duplicados al enviar, RF-061) y no mide deflexiones (EVO-02). Regla completa en `06_reglas_de_negocio.md` (RN-185). Lo que sigue describe la idea original.

**Qué es.** Mientras la persona escribe el título o la descripción en «Crear ticket», un panel lateral muestra los artículos más relevantes de la Base de Conocimiento. No bloquea el envío: es una ayuda.

**Actores.** Solicitante y personal que crea tickets.

**Diseño.**
- Búsqueda de texto completo de PostgreSQL con diccionario en español (`to_tsvector('spanish', ...)` y `websearch_to_tsquery`), con una columna generada y un índice GIN sobre el título (mayor peso) y el contenido de los artículos (`10_arquitectura.md`, sección 91).
- Un endpoint devuelve un fragmento HTML; JavaScript nativo lo consulta con un retardo corto y un mínimo de caracteres, y muestra de 3 a 5 resultados. Sin JavaScript el formulario funciona igual.
- Solo se ofrecen artículos publicados y visibles para el rol (el Solicitante ve los públicos). El texto tecleado no se guarda.
- Accesibilidad: región `aria-live` para los resultados.
- Reutiliza el mecanismo de detección de duplicados (RF-061, `10_arquitectura.md`, sección 92): la misma consulta puede sugerir tickets parecidos al personal.

**Dependencias.** Base de conocimiento (`v0.7.0`). **Esfuerzo:** medio.

**Riesgos.** Con pocos artículos los resultados son pobres; con un umbral bajo hay ruido. El valor depende del contenido.

### EVO-02 — Votos y métricas de efectividad

**Descartada el 2026-12-05,** por decisión del proyecto: no aporta lo suficiente en esta etapa. Se conserva la descripción por si se reabre.

**Qué es.** En cada artículo, «¿Te sirvió esta guía? Sí / No», con contadores de vistas y de votos. Además, una estimación de **posibles deflexiones**: la persona abrió un artículo sugerido desde el formulario y no creó ticket en esa sesión.

**Reglas.**
- Un voto por usuario y artículo, modificable.
- La deflexión es una estimación y se rotula así: cerrar la pestaña no se distingue de haber resuelto el problema. No se mide la «cancelación» como señal única.
- Métricas agregadas por artículo y por periodo para Supervisor y Administrador. Nunca un ranking de personas.

**Dependencias.** EVO-01. **Esfuerzo:** bajo a medio. La valoración de artículos ya figuraba como posterior al MVP (`12_roadmap.md`, sección 6.1).

### EVO-03 — Guías y runbooks

**Qué es.** Dos tipos de artículo: **Guía paso a paso** (para usuarios) y **Runbook de diagnóstico** (para técnicos).

**Reglas.**
- Los runbooks son siempre privados (solo personal).
- Plantilla con secciones: síntomas, precondiciones, pasos, verificación y reversión.
- Comandos y rutas internas en bloques de código con botón para copiar (JavaScript nativo).
- Las listas de verificación son texto estático en esta etapa: marcar pasos por ejecución requeriría una entidad nueva.
- Advertencia visible de no escribir contraseñas ni secretos en un artículo.

**Dependencias.** Base de conocimiento. **Esfuerzo:** bajo a medio.

### EVO-04 — Historial de versiones de artículos

**Qué es.** Cada guardado de un artículo crea una versión inmutable (título, contenido, visibilidad, autor, fecha y motivo opcional), con vista de diferencias y restauración.

**Reglas.** Restaurar crea una versión nueva con el contenido anterior; nunca se reescribe una versión (P7). Queda registrado quién cambió qué y cuándo. Las versiones se rigen por la política de retención.

**Dependencias.** Base de conocimiento. **Esfuerzo:** medio. Lo reutiliza EVO-06 para restaurar la ayuda original.

### EVO-05 — Encuesta de satisfacción (CSAT)

**Descartada el 2026-12-05,** por decisión del proyecto: no aporta lo suficiente en esta etapa. Se conserva la descripción por si se reabre.

**Qué es.** Al confirmar el cierre de un ticket resuelto, una valoración de 1 a 5 con comentario opcional, en la misma pantalla.

**Reglas.**
- Una respuesta por ticket, solo de quien valida la solución; se puede omitir. No cambia el flujo de cierre.
- Visible para Supervisor y Administrador.
- Los indicadores por categoría y por técnico solo se muestran con un mínimo de respuestas, para no sacar conclusiones de muestras pequeñas ni usarlos de forma punitiva.
- Los comentarios son datos personales (P6).

**Dependencias.** Validación del solicitante (`v0.4.0`) y dashboards (`v0.6.0`). **Esfuerzo:** bajo a medio. Las encuestas de satisfacción figuraban fuera del MVP (`04_requisitos_funcionales.md`, sección 33).

### EVO-06 — Ayuda contextual y manual interactivo por rol

**Qué es.** Un botón «?» en la barra superior abre un panel lateral (`offcanvas` de Bootstrap) con la ayuda de la pantalla actual y de la persona según su rol, sin salir de la vista. Incluye guías de referencia, glosario (estados, prioridades, semáforos de SLA) y preguntas frecuentes.

**Diseño.**
- **No es un módulo paralelo:** los textos son artículos de la Base de Conocimiento de un tipo `AYUDA` con audiencia por rol (y, si corresponde, la pantalla a la que se asocian). Así se reutilizan el editor, las versiones (EVO-04), la búsqueda y los permisos.
- El backend filtra el contenido por el rol activo, igual que la navegación: nunca se muestra ayuda de funciones que el rol no tiene.
- El contenido de fábrica, en español, vive en archivos del repositorio y lo carga un seed idempotente, de modo que toda instalación tiene ayuda desde el primer arranque.
- El Administrador edita los textos desde el editor de la Base de Conocimiento sin tocar el código, y puede restaurar la versión original gracias a EVO-04.
- Accesible (foco y etiquetas `aria`); sin JavaScript, enlaza a una página de ayuda.

**Contenido por rol.**

| Rol | Contenido |
| --- | --- |
| Solicitante | Crear tickets bien descritos, agregar solicitantes y archivos, qué significa cada estado, validar o reabrir una solución |
| Técnico | Notas internas, estados, asignación, uso de la Base de Conocimiento, consulta de activos |
| Supervisor | Reasignación, balanceo de carga, seguimiento de SLA, grupos |
| Administrador | Usuarios, parámetros globales, retención, respaldos |

Al llegar `v2.5.0` la ayuda cubre también los activos y los proyectos.

**Dependencias.** Base de conocimiento (`v0.7.0`); EVO-04 recomendado. **Esfuerzo:** medio, sobre todo por la redacción del contenido.

---

## 5. Ola 2 — Automatización operativa y productividad

### EVO-07 — Reglas de enrutamiento y recordatorios

**Qué es.** Reglas que configura el Administrador dentro de la aplicación. Ejemplos: «Si Categoría = Redes, asignar al Grupo Infraestructura»; «Si un ticket lleva más de 72 horas hábiles En espera, enviar un recordatorio interno al solicitante».

**Diseño.**
- **Catálogo cerrado** de condiciones (categoría, prioridad, ubicación, grupo, tipo, tiempo en un estado) y de acciones (asignar a un grupo o técnico, notificar, sugerir prioridad). Sin scripting ni expresiones libres.
- Orden explícito y evaluación determinista: una sola acción de asignación por evento y un límite de ejecuciones, para evitar contradicciones y bucles.
- Cada ejecución queda en el historial del ticket con actor SISTEMA y la regla que la originó.
- Modo de prueba que muestra qué haría una regla sin ejecutarla.
- Las reglas por tiempo usan el scheduler (`run-scheduler`, proceso separado, `10_arquitectura.md`, sección 85) y el calendario laboral (`v0.5.0`).

**Dependencias.** Grupos y asignación (`v0.4.0`), notificaciones y calendario (`v0.5.0`), tabla `configuracion` (`v0.7.0`). **Esfuerzo:** alto. La asignación automática avanzada figuraba fuera del MVP (`04_requisitos_funcionales.md`, sección 33).

**Motor compartido (2026-12-05).** El motor de catálogo cerrado se construye primero para los proyectos (EVO-57, `v2.3.0`); EVO-07 lo extiende a los tickets con sus condiciones y acciones.

### EVO-08 — Disponibilidad y ausencias del personal

**Qué es.** Registrar las ausencias del personal técnico (vacaciones, licencias, permisos) con fechas y motivo, y que el sistema las considere al asignar. Hoy la continuidad ante la ausencia de un técnico se resuelve manualmente (`06_reglas_de_negocio.md`, RN-137).

**Reglas.** Una persona ausente no recibe asignaciones automáticas; sus tickets activos siguen disponibles para redistribución; el Supervisor ve las ausencias de su equipo.

**Dependencias.** Usuarios y grupos. **Esfuerzo:** medio. Es la base de EVO-09 y EVO-11.

**Se adelanta a `v2.3.0` (2026-12-05),** con la ola 5: la carga combinada de los proyectos (EVO-27) y la capacidad de los sprints (EVO-52) la necesitan. La regla de no recibir asignaciones automáticas se aplica al llegar EVO-09.

### EVO-09 — Balanceo automático por menor carga

**Qué es.** Una opción por grupo para asignar los tickets entrantes al técnico disponible con menos tickets activos (o por turnos rotativos).

**Reglas.**
- Considera las ausencias (EVO-08).
- La asignación es atómica, con bloqueo de filas, para no asignar dos veces el mismo cupo.
- Quien está autorizado puede reasignar manualmente siempre.
- Queda registrada con actor SISTEMA.
- La «carga» es la misma que ya calcula el dashboard de carga de trabajo (`v0.6.0`). La especialidad por categoría se evaluará después.

**Dependencias.** EVO-07 y EVO-08. **Esfuerzo:** medio. La reasignación basada en carga figuraba fuera del MVP.

### EVO-10 — Tareas internas de un ticket

**Qué es.** Dividir un ticket complejo en tareas asignables a distintas personas o grupos (por ejemplo, preparar un puesto de trabajo: una tarea de hardware y otra de cuentas), sin perder el control del ticket padre.

**Diseño.** Tareas ligeras (título, responsable, estado simple pendiente o hecha, fecha opcional), **no** tickets completos: así no se duplican SLA, estados ni permisos. Con tareas pendientes, el ticket no se puede resolver (decisión del 2026-12-25; `06`, RN-195). Cada cambio queda en el historial interno del ticket.

**Relación.** Prepara la evolución hacia la gestión de tareas y proyectos (`02_objetivos.md`, sección 11.1; `05_requisitos_no_funcionales.md`, RNF-096) y comparte entidad con las tareas de proyecto de la ola 5 (EVO-23): la misma tabla `tareas`, con un contenedor que es un ticket o un proyecto. Los campos propios de proyecto (jerarquía, avance, fechas planificadas, dependencias) son opcionales y estas tareas no los usan. Se implementa junto con EVO-23, en `v2.0.0` (decisión del 2026-12-05), para diseñar la tabla una sola vez (sección 8). **Esfuerzo:** medio a alto.

### EVO-11 — Calendario operativo y turnos de soporte

**Qué es.** Una vista de calendario con las guardias técnicas, las ausencias (EVO-08) y, si existen, las ventanas de mantenimiento (EVO-16).

**Reglas.** No es el calendario laboral del SLA (`v0.5.0`), que define las horas hábiles: este planifica personas y guardias. Las guardias pueden alimentar la asignación (EVO-07 y EVO-09).

**Diseño.** Vista mensual y lista renderizadas en el servidor. No se incorpora una librería de calendario hasta demostrar que hace falta (P5).

**Capas.** El calendario único de la aplicación nace con los proyectos (decisión del 2026-12-05): es la vista Calendario de `v2.1.0` (EVO-26), con capas que cada persona activa o desactiva y que respetan la visibilidad de cada proyecto. EVO-11 le suma las capas de guardias y de ausencias (EVO-08) y, si existen, las ventanas de mantenimiento (EVO-16). No habrá un segundo calendario.

**Dependencias.** EVO-08. **Esfuerzo:** medio.

### EVO-33 — Excepciones manuales de SLA

**Qué es.** Que el Supervisor y el Administrador pausen, reanuden o ajusten el SLA de un ticket concreto con un motivo obligatorio (RF-083, `sla_excepciones` en `09_modelo_de_datos.md`, sección 20.4). Se decidió al planificar `v0.8.0` dejarlo para después del MVP (`12_roadmap.md`, fase 8).

**Por qué no antes.** Las acciones manuales sobre el SLA ya quedan registradas en el MVP: el cambio de prioridad con su motivo, el interruptor general, las políticas y `sla-rebuild`. Y el Supervisor puede pausar el reloj poniendo el ticket «En espera». Una pausa manual aparte toca el corazón del cálculo: los períodos se reconstruyen desde el historial y cada estado del SLA tiene su equivalente en SQL comprobado contra el de Python. Hacerla bien exige que la excepción sea un evento más de esa reconstrucción, no un parche.

**Diseño.** La excepción es un evento del historial (interno) que `reconcile_sla` interpreta como una pausa o un ajuste, de modo que la reconstrucción y la evaluación por lotes la vean sin caminos aparte. El Técnico no puede aplicarla (RN-92).

**Dependencias.** SLA (`v0.5.0`). **Esfuerzo:** medio a alto.

### EVO-34 — Avisos internos de sobrecarga

**Qué es.** Avisar al técnico y a sus Supervisores cuando su carga activa alcanza el umbral de «carga alta» (RN-28). En el MVP la sobrecarga ya se informa en los dashboards y en la carga de trabajo, con la marca «Carga alta», y la regla dice que el sistema «podrá» avisar también por notificaciones.

**Diseño.** Una tarea del planificador que avisa una vez al cruzar el umbral (y no de nuevo hasta bajar de él), usando el catálogo de avisos configurable (`v0.7.0`), de modo que el Administrador pueda apagarla. Nunca bloquea asignaciones (RN-26).

**Dependencias.** Carga de trabajo (`v0.6.0`), notificaciones y planificador (`v0.5.0`). **Esfuerzo:** bajo.

Las tres siguientes se propusieron al planificar el rediseño de `v0.9.0` (entrega 6) y quedaron fuera del MVP porque cada una es una función nueva, con tablas propias.

### EVO-35 — Menciones en notas internas

**Qué es.** Escribir `@usuario` en una nota interna para avisar a alguien del personal que no está asignado al ticket («@marcela.rojas, ¿lo autorizas?»).

**Reglas.** Solo en notas internas y solo a personal activo que pueda ver el ticket. El aviso es interno (notificaciones de `v0.5.0`) y no copia el texto de la nota, como todos los avisos. Una mención no asigna el ticket ni da permisos.

**Diseño.** Una tabla de menciones (nota, usuario) escrita al guardar la nota, para no volver a analizar el texto. El autocompletado es una mejora progresiva sobre el campo de texto, sin librerías. Un evento del catálogo de avisos configurable (`v0.7.0`), para que el Administrador pueda apagarlo.

**Dependencias.** Comentarios y notas internas (`v0.4.0`), notificaciones (`v0.5.0`). **Esfuerzo:** medio.

### EVO-36 — Respuestas predefinidas

**Qué es.** Textos que el personal inserta en el compositor con un clic («Reinicia el equipo y vuelve a intentarlo...»), con marcadores simples como el nombre del solicitante o el número del ticket.

**Reglas.** Las crean el Supervisor y el Administrador; las usa el personal. Son texto plano, como los comentarios. Insertar una respuesta no la envía: la persona la revisa y la publica.

**Diseño.** Una tabla de respuestas (título, texto, activa, quién y cuándo) con su pantalla de administración y su auditoría, y un menú en el compositor. Los marcadores se sustituyen en el servidor, nunca en el navegador.

**Dependencias.** Comentarios (`v0.4.0`), configuración (`v0.7.0`). **Esfuerzo:** bajo a medio.

### EVO-37 — Registro de tiempo dedicado

**Qué es.** Que el personal anote cuánto tiempo dedicó a un ticket (por ejemplo, «45 min, diagnóstico en sitio»), para los reportes de esfuerzo.

**Reglas.** Solo el personal, con una ventana de corrección como la de los comentarios. Es información del equipo: el Solicitante no la ve. No afecta al SLA, que se mide con el reloj del ticket y no con el esfuerzo.

**Diseño.** Una tabla de registros (ticket, persona, minutos, fecha, nota) de solo añadir, con las correcciones como registros nuevos, y una columna en los reportes por técnico y en la exportación. Se coordina con las tareas de un ticket (EVO-10), que podrían acumular su propio tiempo.

**Riesgos.** Que se use para comparar personas: los reportes no lo ordenan como ranking (UI-012).

**Dependencias.** Reportes y exportación (`v0.8.0`). **Esfuerzo:** medio.

### Propuestas del 2026-12-05 (EVO-38 a EVO-47 y EVO-49)

Salieron de revisar el código al planificar la evolución: cada una responde a un problema concreto del sistema actual y ninguna usa servicios externos. EVO-48 está en la ola 4.

### EVO-38 — Plantilla de descripción por categoría

**Problema.** Los tickets llegan sin los datos clave («¿qué impresora?», «¿qué mensaje de error?») y empieza un ida y vuelta de comentarios; hoy la descripción es un campo vacío.

**Qué es.** Un texto guía opcional por categoría, editable por el Administrador, que precarga la descripción al elegir la categoría (mejora progresiva; sin JavaScript, se muestra como ayuda junto al campo). La persona lo completa o lo borra.

**Dependencias.** Catálogos (`v0.3.0`). **Esfuerzo:** bajo. **Versión:** `v2.4.0`.

### EVO-39 — Cumplimiento del SLA en porcentaje

**Problema.** Los reportes dicen «Fuera de SLA: N», pero no responden «¿cumplimos el SLA este mes?» ni por equipo, y no miden la primera respuesta.

**Qué es.** El porcentaje cumplido de la resolución y de la primera respuesta, por grupo, técnico y prioridad, con su tendencia semanal (el gráfico SVG que ya existe) y en la exportación. Reutiliza la evaluación del SLA en SQL. Son métricas del equipo: nunca un ranking de personas.

**Dependencias.** SLA (`v0.5.0`) y reportes (`v0.8.0`). **Esfuerzo:** medio. **Versión:** `v2.4.0`.

### EVO-40 — Búsqueda de texto completo y buscador global

**Problema.** La búsqueda de tickets usa `ILIKE`: no ordena por relevancia ni entiende variantes de una palabra, y el buscador superior no mira la base de conocimiento.

**Qué es.** Una columna `tsvector` generada (título, descripción y resolución, con pesos) y un índice GIN en `tickets`, como el de los artículos, con el diccionario en español. El buscador superior muestra resultados agrupados de tickets, artículos, tareas y activos, cada uno filtrado por lo que la persona puede ver. Se construye primero para las tareas (EVO-50).

**Dependencias.** Base de conocimiento (`v0.7.0`). **Esfuerzo:** medio. **Versión:** `v2.0.0` en las tareas y `v2.4.0` en los tickets.

### EVO-41 — Aviso de novedades

**Problema.** Dos técnicos con el mismo ticket abierto: uno comenta y el otro sigue viendo la página vieja. El bloqueo de edición protege la edición, no la lectura.

**Qué es.** Un endpoint pasivo (como el de la campana, que no cuenta como actividad de la sesión) que devuelve la versión visible para esa persona, y un aviso «Hay novedades — Recargar» que se consulta cada 30 segundos mientras la pestaña está visible. Es la alternativa al tiempo real (`12_roadmap.md`, sección 32). Se construye primero para los proyectos (EVO-50).

**Dependencias.** Notificaciones (`v0.5.0`). **Esfuerzo:** bajo a medio. **Versión:** `v2.0.0` en los proyectos y `v2.4.0` en los tickets.

### EVO-42 — Vistas guardadas

**Problema.** El personal repite cada día la misma combinación de filtros, que hoy solo vive en la URL.

**Qué es.** Guardar una combinación de filtros con un nombre, validada con las mismas reglas que el listado, y abrirla desde el listado o desde la barra lateral. Personales; en los proyectos, también compartidas con el proyecto. Una sola tabla para tickets y tareas.

**Dependencias.** Listado de tickets (`v0.3.0`). **Esfuerzo:** bajo a medio. **Versión:** `v2.0.0` en las tareas y `v2.4.0` en los tickets.

### EVO-43 — Atajos de teclado

**Problema.** El personal trabaja mucho volumen al día solo con el ratón.

**Qué es.** Pocos atajos, documentados en una ayuda que abre `?`: `/` buscar, `n` nuevo ticket, `j` y `k` para moverse por una lista. No se activan dentro de un campo y cada persona puede desactivarlos. Se construyen primero para los proyectos (EVO-50).

**Esfuerzo:** bajo. **Versión:** `v2.0.0` en los proyectos y `v2.4.0` en los tickets.

### EVO-44 — Respaldo automático programado

**Problema.** Sin nube, el respaldo depende de que alguien ejecute `backup-create`; «Estado del sistema» solo avisa cuando el último tiene más de siete días.

**Qué es.** Una tarea del planificador que crea un respaldo a la hora que elija el Administrador (`configuracion`), aplica la retención «guardar N» que ya existe y deja su resultado en «Estado del sistema». Si falla, avisa a los Administradores.

**Dependencias.** Respaldos y retención (`v0.8.0`), planificador (`v0.5.0`). **Esfuerzo:** bajo a medio. **Versión:** `v2.6.0`.

### EVO-45 — Tickets recurrentes

**Problema.** Las mantenciones periódicas (revisar los respaldos, cambiar el tóner) no quedan registradas como trabajo.

**Qué es.** Una plantilla de ticket con una periodicidad: el planificador crea el ticket con el actor SISTEMA una sola vez por ocurrencia (único por plantilla y fecha). Reutiliza el motor de recurrentes de los proyectos (EVO-57).

**Dependencias.** EVO-57. **Esfuerzo:** medio. **Versión:** `v2.6.0`.

### EVO-46 — Acciones masivas en el listado

**Problema.** Tras una caída hay que asignar o cambiar la prioridad de decenas de tickets uno por uno; hoy solo existe la reasignación masiva.

**Qué es.** El Supervisor y el Administrador eligen varios tickets del listado y les asignan un grupo o un técnico, o les cambian la prioridad con un motivo. Cada ticket se procesa con su bloqueo y su punto de guardado, como la reasignación, y al final se muestra lo que no se pudo y por qué.

**Dependencias.** Reasignación (`v0.6.0`). **Esfuerzo:** medio. **Versión:** `v2.6.0`.

### EVO-47 — Observadores de un ticket

**Problema.** Un Supervisor quiere seguir un ticket sin estar asignado y hoy no recibe sus avisos.

**Qué es.** «Seguir» y «Dejar de seguir» en el ticket, solo para el personal que puede verlo: recibe los mismos avisos que los asignados. Reutiliza los observadores de las tareas (EVO-23) y se coordina con las menciones (EVO-35).

**Dependencias.** Notificaciones (`v0.5.0`). **Esfuerzo:** bajo a medio. **Versión:** `v2.6.0`.

### EVO-49 — Vista imprimible del ticket

**Problema.** Las visitas en terreno o la entrega de un equipo a veces piden papel, y no hay estilos de impresión.

**Qué es.** Una hoja de impresión del detalle del ticket, sin barra lateral ni botones, con lo que la persona puede ver.

**Esfuerzo:** bajo. **Versión:** `v2.4.0`.

---

## 6. Ola 3 — Flujos ITSM sobre el mismo flujo de tickets

Todos los tipos comparten los seis estados estructurales (P2).

### EVO-12 — Tipo de ticket

**Qué es.** Un atributo que distingue **Incidente** y **Requerimiento**. Los filtros, las métricas y los formularios pueden variar según el tipo.

**Reglas.** No crea estados nuevos. Los tickets existentes pasan a un tipo por defecto. El catálogo de tipos es controlado, no creado por usuarios.

**Esfuerzo:** bajo a medio. Es el cimiento de EVO-13 y EVO-14.

### EVO-13 — Incidentes e incidente masivo

**Qué es.**
- **Prioridad sugerida:** el impacto y la urgencia (ya opcionales en el MVP) alimentan una matriz configurable que **sugiere** la prioridad. La persona autorizada la confirma o la cambia con motivo (P4). Hoy no existe matriz obligatoria (`06_reglas_de_negocio.md`).
- **Incidente masivo:** el personal marca un incidente como masivo y se muestra un aviso interno visible para los usuarios autenticados, para que no se creen decenas de tickets por la misma caída.

**Reglas.**
- Al crear un ticket con un texto parecido al de un incidente masivo activo, se sugiere asociarlo (misma búsqueda que EVO-01 y RF-061).
- Los tickets asociados se vinculan (RF-062) y pueden resolverse en lote con confirmación explícita.
- El aviso se retira al resolver el incidente. Todo queda en el historial y en notificaciones internas.

**Dependencias.** EVO-12, relaciones entre tickets (`v0.4.0`), notificaciones (`v0.5.0`), búsqueda de EVO-01. **Esfuerzo:** medio a alto.

**Dos partes (2026-12-05).** La prioridad sugerida está comprometida. El **incidente masivo es opcional**: se decide al llegar a `v2.8.0` y nada depende de él.

### EVO-14 — Catálogo de requerimientos de servicio

**Qué es.** Solicitudes estándar con su propio formulario (por ejemplo, creación de una cuenta local, acceso a una carpeta compartida, solicitud de un periférico).

**Diseño en dos pasos.**
1. Plantillas con campos de un conjunto controlado (texto, lista, fecha, sí o no), guardados como datos validados dentro del ticket, y administrables por el Administrador.
2. Aprobación interna por un Supervisor antes de pasar a la cola técnica.

**Decisión previa obligatoria.** La aprobación afecta a los estados y las transiciones, y los workflows creados por usuarios están fuera del alcance (P2). Antes de implementarla se presentará una propuesta arquitectónica formal (limitación, alternativa, impacto y documentos a actualizar) y se decidirá cómo representar «pendiente de aprobación» sin añadir estados estructurales (por ejemplo, un atributo con una regla de entrada a la cola).

**Dependencias.** EVO-12. **Esfuerzo:** alto.

### Ideas a evaluar (no comprometidas)

**EVO-15 — Problemas y análisis de causa raíz.** Un registro padre que agrupa incidentes recurrentes, documenta la causa raíz y las soluciones temporales (visibles solo para el personal) y permite resolver en cascada los incidentes asociados, con confirmación. Se decidirá cuando EVO-13 esté en uso y existan incidentes recurrentes reales.

**EVO-16 — Cambios y ventanas de mantenimiento.** Registro de intervenciones planificadas con ventana de fecha y hora, nivel de riesgo, plan de reversión y aviso interno al personal afectado. Se decidirá junto con EVO-11.

---

## 7. Ola 4 — Activos tecnológicos (CMDB local mínima)

Alcance: **sin descubrimiento automático** de equipos ni agentes. Los datos se cargan a mano o por importación.

### EVO-17 — Activos y asignación

**Qué es.** Una ficha de activo con código de inventario, tipo, marca y modelo, número de serie, sistema operativo, memoria y procesador (como texto), IP local, fecha de entrega, estado y vida útil estimada, asignada a una persona, con historial inmutable de asignaciones.

**Reglas.**
- Alta y edición por el personal.
- **Importación desde CSV** con validación y vista previa: sin ella el inventario no se llena y pierde valor. La hace el importador común de EVO-48.
- Los datos se ven solo por el personal y por la persona asignada (P6).
- Se desactiva en lugar de borrar. Todo queda auditado.

**Dependencias.** Usuarios y ubicaciones. **Esfuerzo:** alto, por la importación y el historial. **Hecho** en `v1.2.0` (`06`, RN-186).

### EVO-18 — Ficha del solicitante en el ticket y vínculo ticket-activo

**Qué es.** Al abrir un ticket, el personal ve en un panel lateral los equipos asignados a quien lo reporta y puede vincular el ticket a uno o más activos.

**Reglas.** El panel es solo para el personal. El vínculo es N:M con unicidad por par. El solicitante ve únicamente sus propios equipos.

**Dependencias.** EVO-17. **Esfuerzo:** medio. **Hecho** en `v1.2.0` (`06`, RN-188).

### EVO-19 — Historial por activo y ciclo de vida

**Qué es.** Una vista por activo con todos los tickets vinculados, la frecuencia de reparaciones y una marca de «revisar reemplazo» según un umbral configurable. Un aviso interno a Supervisores y Administradores cuando el activo supera su vida útil estimada.

**Dependencias.** EVO-17, EVO-18 y notificaciones (`v0.5.0`). **Esfuerzo:** medio. **Hecho** en `v1.2.0`, con el aviso de garantía (`06`, RN-189).

### EVO-48 — Importador CSV de activos y usuarios

**Problema.** Dar de alta cien personas o cien equipos uno por uno; EVO-17 ya exige importar activos.

**Qué es.** Un importador común: se sube un CSV, se ve una vista previa con la validación de cada fila (las mismas reglas que los formularios) y se confirma; se importa **todo o nada**, en una sola transacción. Los usuarios se crean con el cambio de contraseña obligatorio: **la contraseña nunca va en el CSV**. Decidido al implementarlo (2026-12-25): se genera una distinta por persona y se muestran una sola vez al terminar, como en un alta individual; tampoco se crean Administradores por CSV (`06`, RN-187). Cada importación queda en la auditoría.

**Dependencias.** EVO-17 y usuarios (`v0.2.0`). **Esfuerzo:** medio. **Hecho** en `v1.2.0`.

### Opciones a decidir al empezar la ola (2026-12-05)

**Decidido al empezar `v1.2.0` (2026-12-25):** la **garantía entra** (la fecha, en la ficha; el aviso, con el del ciclo de vida). Las **licencias** y la **etiqueta con QR** quedan fuera de `v1.2.0`, a evaluar con un caso real: las licencias son otro dominio (cupos y vencimientos) y el QR necesita una dependencia nueva.

- **Garantía:** la fecha de fin de la garantía de cada activo, con un aviso interno antes de que venza.
- **Licencias de software:** cupos comprados, usados y libres, asignados a personas o a equipos.
- **Etiqueta imprimible con código QR:** necesita una dependencia nueva (un generador de QR), que se pedirá aprobar aparte (P5).

### Ideas a evaluar (no comprometidas)

**EVO-20 — Control de stock de repuestos y periféricos.** Inventario de insumos (mouse, teclado, fuentes, módulos de memoria) que se descuenta al vincularlos a un ticket y registra cada movimiento. Es un dominio de inventario con movimientos inmutables, mínimos y concurrencia: se evaluará como módulo separado cuando los activos estén en uso.

**EVO-21 — Alertas de stock crítico.** Aviso interno cuando un insumo baja del mínimo configurado. Depende de EVO-20.

---

## 8. Ola 5 — Gestión de proyectos y tareas

Un módulo de primer nivel, **«Proyectos»**, para planificar y dar seguimiento a cualquier trabajo que no es un ticket: proyectos de TI (renovación de equipos, migración de un servidor), de desarrollo de software (una aplicación interna, con sprints y versiones), logísticos (apertura de una sucursal, mudanza de una oficina) o personales (la lista de tareas de una persona). Es solo para el personal y se apoya en lo que WorkDesk ya tiene: usuarios y roles, grupos, calendario laboral, comentarios, adjuntos, notificaciones internas, el planificador y, desde `v1.2.0`, los activos.

Concreta las secciones 11.1 a 11.3 de `02_objetivos.md` y **cierra la decisión que ese documento (sección 13) dejaba abierta sobre el modelo de relación entre tickets, tareas y proyectos**. No generaliza el ticket: `01_vision_del_proyecto.md` (sección 10.5) advierte contra una generalización excesiva. Un ticket es trabajo *reactivo* (alguien pide algo y corre un SLA); un proyecto es trabajo *planificado* (objetivo, fechas, tareas y dependencias). Se enlazan, no se mezclan.

**La ambición (2026-12-05).** El módulo debe estar a la altura de las herramientas modernas de gestión de proyectos y servir igual a un proyecto cualquiera que a uno de software. Toma lo mejor de cada una y lo adapta a los principios de WorkDesk: el servidor como fuente de verdad, nada externo y ninguna dependencia nueva.

| Herramienta | Lo que se toma |
| --- | --- |
| Linear | La rapidez y el teclado; los estados agrupados por categoría; los ciclos; las actualizaciones de proyecto con su salud; la bandeja de triage; el panel lateral que abre una tarea sin salir de la vista |
| Jira | Los tipos de tarea (épica, historia, tarea, error); los sprints y el backlog; las versiones con sus notas; los filtros guardados |
| Asana | «Mis tareas» (Hoy, Próximos días, Más adelante); las actualizaciones de estado; la carga de trabajo; las plantillas |
| Monday, ClickUp y Smartsheet | Varias vistas sobre los mismos datos; los campos personalizados; la tabla editable; las automatizaciones de receta («cuando… entonces…»); los paneles |
| Microsoft Project y OpenProject | Los cuatro tipos de dependencia con desfase; la programación automática; la ruta crítica; las líneas base; el calendario laboral |
| Notion y Basecamp | Los documentos del proyecto y el registro de decisiones |
| Plane y OpenProject | La prueba de que todo esto funciona en un servidor propio, sin nube |

**Lo que solo WorkDesk tiene: soporte, activos y proyectos en la misma base.**

- **Del ticket a la versión.** Un ticket que revela un defecto se escala como **error** a un proyecto de software (EVO-53), se planifica en un sprint y sale en una versión. Al publicarla, el personal ve los tickets vinculados con la sugerencia de resolverlos; lo decide una persona y el Solicitante nunca ve el proyecto.
- **Activos en los proyectos.** «Renovación de 40 equipos» genera una tarea por cada activo elegido (EVO-24 y EVO-28).
- **La carga real de cada persona**, que suma sus tickets y sus tareas (EVO-27).
- **Un solo calendario laboral, un solo planificador y las mismas notificaciones** para todo.

**Ejemplos.**
- «Renovación de equipos de la sucursal»: un proyecto clásico cuyo Responsable es un Supervisor, con una tarea por fase (inventario, compra, instalación, migración de datos) y una por equipo, un hito «Entrega a los usuarios», dependencias entre fases y varios Técnicos asignados. Al instalar un equipo aparece un ticket de ajuste («no puedo imprimir desde el equipo nuevo»): se crea desde la tarea y queda vinculado a ella. El Gantt dibuja el cronograma sobre los días laborales y la carga de cada Técnico suma esos tickets y sus tareas.
- «Portal interno de solicitudes»: un proyecto Scrum con épicas e historias, sprints de dos semanas, estados «En revisión» y «En pruebas», y versiones. Un ticket de soporte («el formulario no guarda la fecha») se escala a error, entra en el sprint siguiente y sale en la versión 1.3; al publicarla, el técnico ve el ticket con la sugerencia de resolverlo.

### Principios del módulo

1. **Dos módulos de primer nivel que se enlazan** (decisión del 2026-12-05, que sustituye a la de módulo secundario del 2026-11-15). «Proyectos» tiene su propia entrada en el menú y su portada, al mismo nivel que los tickets. No cambia el flujo de tickets, sus seis estados (P2) ni el SLA, y sus métricas no se mezclan en los dashboards ni en los reportes de tickets. El Administrador puede deshabilitar el módulo (un parámetro de `configuracion`): deshabilitado, desaparece del menú y del ticket, sus rutas responden 404 y los datos se conservan.
2. **Una sola entidad de tarea.** Las tareas internas de un ticket (EVO-10) y las de un proyecto (EVO-23) son la misma tabla, `tareas`, con un contenedor que es un ticket o un proyecto (exactamente uno). Los campos propios de proyecto (jerarquía, avance, fechas planificadas, dependencias, sprint, versión) son opcionales y las tareas de un ticket no los usan. No habrá un segundo modelo de tarea.
3. **Un solo motor de tiempo laboral y un solo calendario.** Las fechas de las tareas se calculan con el calendario laboral y el motor compartido de `v0.5.0` (días, jornadas y feriados), y la disponibilidad se toma de las ausencias (EVO-08). La vista Calendario del módulo (EVO-26) es el calendario único de la aplicación: los turnos de EVO-11 se le sumarán como otra capa.
4. **Solo para el personal.** El Solicitante no accede al módulo ni ve vínculos de un ticket con tareas: el panel «Proyecto» del ticket y los eventos de historial del vínculo son solo para el personal (confirmado el 2026-12-05).
5. **Historial inmutable y archivar en lugar de borrar.** Proyectos y tareas tienen historial append-only (P7). Un proyecto que ya tiene tareas, tickets vinculados, comentarios o adjuntos no se elimina: se **archiva** o se **cancela**, de forma reversible y consultable. Solo el Administrador puede eliminar físicamente un proyecto **vacío** (que nunca tuvo nada de lo anterior), y toda acción queda auditada.
6. **El servidor decide.** Cada arrastre, edición en línea o gesto del Gantt se envía al servidor, que lo valida con las mismas reglas que los formularios (permisos, calendario, dependencias y versión) y devuelve el resultado. Si lo rechaza, la vista vuelve a su estado con un aviso. **El navegador nunca decide una fecha ni un estado.** Todo funciona sin JavaScript con formularios: el JavaScript mejora la experiencia, no la sustituye.
7. **Sin dependencias nuevas** (P5). El tablero, la tabla, los gráficos y el Gantt se hacen con JavaScript nativo y SVG. El Gantt propio (EVO-26) sustituye a la librería prevista el 2026-11-15.
8. **Sin tiempo real.** Las vistas compartidas avisan «Hay novedades» por polling (EVO-41) y la edición simultánea se resuelve con el control de versión, como en los tickets (`12_roadmap.md`, sección 32).

### Roles y permisos

Confirmados en el análisis de `v2.0.0` (2026-12-25); el detalle está en `03_roles_y_permisos.md`, sección 17 bis. La autorización se aplica siempre en backend: 404 si no se puede ver el proyecto o la tarea y 403 si se ve pero no se puede modificar, como en los tickets.

| Capacidad | Solicitante | Técnico | Supervisor | Administrador |
| --- | --- | --- | --- | --- |
| Acceder al módulo «Proyectos» | No | Sí | Sí | Sí |
| Ver proyectos | — | Aquellos de los que es miembro | Aquellos de los que es miembro y los de los grupos de los que es supervisor responsable | Todos, también los privados |
| Crear un proyecto privado (por ejemplo, uno personal) | — | Sí | Sí | Sí |
| Crear un proyecto de equipo | — | No | Sí | Sí |
| Editar el proyecto, sus miembros, su estructura de tareas, fechas y dependencias, sus estados, campos, etiquetas, sprints, versiones y automatizaciones; guardar línea base | — | Solo sus proyectos privados | Como Responsable, o en los proyectos de sus grupos | Todos |
| Completar, pausar, cancelar o archivar un proyecto | — | Solo sus proyectos privados | Como Responsable, o en los proyectos de sus grupos | Todos |
| Crear tareas en un proyecto del que es miembro, y editar las que creó o tiene asignadas | — | Sí | Sí | Sí |
| Crear y editar plantillas de proyecto (EVO-28) y portafolios (EVO-55) | — | No | Sí | Sí |
| Eliminar un proyecto vacío | — | No | No | Sí |
| Habilitar o deshabilitar el módulo y administrar los tipos de proyecto y de tarea | — | No | No | Sí |

**Roles dentro del proyecto.** El *Responsable* (uno o varios) gestiona su estructura; el *Miembro* crea tareas y edita las que creó o tiene asignadas. El rol del proyecto no amplía lo que permite el rol global: un Técnico puede ser Responsable de un proyecto privado suyo, pero no de uno de equipo.

**Visibilidad.** *Privado*: lo ven sus miembros y los Administradores. *De equipo*: además lo ven los Supervisores de los grupos asociados al proyecto. El Administrador ve todos los proyectos, incluidos los privados, y la interfaz lo indica («Visible para sus miembros y Administradores»).

### Cómo se relacionan tickets, tareas, activos y proyectos

| Relación | Qué significa | Cómo se representa |
| --- | --- | --- |
| Tarea de un ticket (EVO-10) | Parte del trabajo de resolver ese ticket | Una tarea cuyo contenedor es el ticket |
| Tarea de un proyecto (EVO-23) | Trabajo planificado dentro de un proyecto | Una tarea cuyo contenedor es el proyecto |
| Vínculo entre una tarea de proyecto y un ticket (EVO-24) | La tarea nace de uno o más tickets, o los afecta | Una relación N:M, independiente de las dos anteriores |
| Error escalado desde un ticket (EVO-53) | Un ticket que revela un defecto de software | Una tarea de tipo Error, creada desde el ticket y vinculada a él |
| Tarea sobre un activo (EVO-24) | El trabajo se hace sobre un equipo concreto | Una relación N:M entre tareas y activos, como la de los tickets (EVO-18) |

Un ticket nunca «está dentro» de un proyecto: conserva su flujo, su SLA y sus permisos, y el proyecto solo lo referencia.

### Modelo del trabajo

- **Jerarquía.** Portafolio (opcional, EVO-55) → proyecto → fases e hitos, sprints y versiones → tareas → subtareas (hasta tres niveles) → lista de verificación.
- **Metodología** al crear el proyecto: **Clásico** (fases y Gantt), **Kanban** (flujo continuo), **Scrum** (sprints) o **Personal** (una lista simple). Solo cambia las vistas, los estados y los campos que se ofrecen por defecto; los datos son los mismos y un proyecto puede usar cualquier vista.
- **Tipos de tarea:** un catálogo administrable con icono y tono (Tarea, Hito, Entregable, Épica, Historia, Error y Mejora). Cada plantilla decide cuáles ofrece. Un hito es una tarea de duración cero.
- **Estados por proyecto, cada uno con una de cinco categorías fijas** (decisión del 2026-12-05): *Sin empezar*, *Por hacer*, *En curso*, *Hecha* y *Cancelada*. Cada proyecto tiene sus estados («En revisión», «En pruebas», «Listo para publicar»), pero el avance, los informes, las métricas y las automatizaciones leen la **categoría**, no el nombre, así que siguen siendo deterministas. «Bloqueada» es una marca con motivo, no un estado. P2 sigue rigiendo para los tickets: sus seis estados no cambian.
- **Prioridad:** el mismo catálogo de los tickets; aquí solo ordena y no activa ningún SLA.
- **Estimación** en puntos o en horas, a elección del proyecto. Es informativa.
- **Etiquetas y campos personalizados** por proyecto (EVO-51).

### EVO-22 — Proyectos y miembros

**Qué es.** La ficha del proyecto y quién participa en él, con listado (búsqueda y filtros por estado, tipo, metodología, responsable, visibilidad y «Mis proyectos»), detalle y alta o edición, y la **portada del módulo**: los proyectos de la persona, sus tareas próximas y los favoritos.

**Datos.**
- Identificador público correlativo propio (secuencia de PostgreSQL, como los tickets) con el prefijo `P-` (`P-12`), para no confundirlo con el `#N` de los tickets.
- Nombre, objetivo o descripción, **tipo** (catálogo administrable: TI, Infraestructura, Desarrollo, Logística, Personal y Otro, con el patrón de los demás catálogos: se desactiva, no se borra), **metodología**, prioridad, grupo o área responsable (opcional, `v0.4.0`) y visibilidad (privado o de equipo).
- Fechas planificadas de inicio y fin y fechas reales (estas se completan al cambiar de estado).
- Estado del proyecto: Planificado, En curso, En pausa, Completado o Cancelado. Es un conjunto fijo: los estados configurables son los de las **tareas**. **Archivado** es un atributo aparte, no un estado: se puede archivar y desarchivar un proyecto en cualquier estado.
- Sus estados de tarea, con su categoría y su orden.

**Reglas.**
- Miembros: personal activo, con rol en el proyecto Responsable o Miembro (siempre al menos un Responsable). Quien se desactiva conserva su historia en el proyecto.
- Un estado de tarea en uso no se borra: se desactiva y sus tareas pasan a otro de la misma categoría, con confirmación.
- Completar un proyecto con tareas pendientes pide una confirmación explícita; cancelarlo exige un motivo. El motivo y quién lo hizo quedan en el historial.
- Archivar y eliminar siguen el principio 5.
- Auditoría: las acciones del Administrador (crear, configurar, archivar, cancelar, eliminar) en la auditoría administrativa; la actividad del proyecto, en su historial inmutable.

**Dependencias.** Usuarios, grupos (`v0.4.0`) y la tabla `configuracion` (`v0.7.0`) para el interruptor del módulo. **Esfuerzo:** medio. **Versión:** `v2.0.0`.

### EVO-23 — Tareas y subtareas

**Qué es.** Las unidades de trabajo de un proyecto y, con el ticket como contenedor, las tareas internas de EVO-10.

**Datos.** Identificador público propio (`T-N`), título, descripción, tipo, contenedor (proyecto o ticket), tarea padre (como máximo tres niveles), posición dentro de su padre, estado (de los del proyecto), marca de bloqueo con motivo, 0..N responsables, fechas planificadas (inicio y fin) y reales, estimación, avance de 0 a 100 %, etiquetas, campos personalizados, sprint y versión (opcionales) y versión de la fila (control de ediciones simultáneas, como en los tickets). Las fechas de las tareas son días, no instantes.

**Reglas.**
- Las tareas de un ticket (EVO-10) usan solo Pendiente y Hecha.
- **Avance.** En una tarea sin subtareas lo informa quien puede editarla (la categoría *Hecha* equivale a 100 %). En una tarea con subtareas se calcula a partir de ellas, ponderado por su duración planificada en días laborales, y no se edita; el avance del proyecto se calcula igual con sus tareas de primer nivel. Una tarea con subtareas solo pasa a *Hecha* cuando todas están hechas o canceladas.
- **Hito.** Una tarea de duración cero (una sola fecha) que marca un punto de control. No lleva estimación ni avance parcial.
- **Lista de verificación.** Pasos simples dentro de una tarea (texto y marcado), que no son subtareas ni tienen responsable.
- **Responsables.** Varios por tarea. Un Miembro asigna a quienes ya participan; si quien gestiona el proyecto asigna a alguien de fuera, esa persona queda agregada como Miembro y se le avisa.
- **Comentarios y adjuntos** (de tareas y de proyectos, solo para el personal): reutilizan los componentes de los tickets (`v0.4.0`), con las mismas validaciones y el mismo almacenamiento en `instance/uploads/`.
- **Menciones y observadores.** `@usuario` en un comentario avisa a esa persona (si puede ver el proyecto), y cualquiera del personal puede **seguir** una tarea para recibir sus avisos. Se construyen aquí y los tickets los reutilizan (EVO-35 y EVO-47).
- **Notificaciones internas:** al ser asignado o mencionado, cuando la tarea está por vencer y cuando vence sin terminar (planificador de `v0.5.0`), y a quien la sigue.
- **Historial inmutable por tarea:** estado, fechas, responsables, avance, dependencias y vínculos.

**Dependencias.** EVO-22, comentarios y adjuntos (`v0.4.0`), notificaciones y planificador (`v0.5.0`). **Esfuerzo:** alto. **Versión:** `v2.0.0`.

### EVO-50 — Vistas y experiencia de trabajo

**Qué es.** Las formas de ver y trabajar las tareas. Todas muestran los **mismos datos con otra lente**, y cada una se puede guardar con sus filtros, su agrupación y su orden.

**Vistas de un proyecto.**
- **Resumen:** objetivo, responsable, salud, avance, próximos hitos, la última actualización de estado (EVO-29), miembros y enlaces clave.
- **Lista en árbol** con subtareas plegables, edición en línea y selección múltiple.
- **Tablero Kanban** por estado: arrastrar una tarjeta cambia su estado (con una alternativa de teclado y, sin JavaScript, con botones); carriles por responsable, épica o prioridad; un **límite de tareas en curso** por columna, que avisa y nunca bloquea.
- **Tabla** tipo hoja de cálculo: columnas a elección (también los campos personalizados), edición en línea y totales por grupo.
- **Cronograma (Gantt)** y **Calendario** (EVO-26), **Carga** (EVO-27), y **Backlog y sprint** (EVO-52).

**Vistas generales.** **«Mis tareas»**, con todas las tareas asignadas a la persona en proyectos y en tickets, en tres secciones (Hoy, Próximos 7 días y Más adelante) y las vencidas arriba; la **hoja de ruta** de varios proyectos (EVO-55) y el **panel** (EVO-29).

**La experiencia.**
- **Panel lateral de la tarea:** se abre sobre cualquier vista sin perder el lugar. Sin JavaScript, el mismo enlace abre la página completa de la tarea.
- **Creación rápida:** escribir el título y pulsar Enter; el resto se completa después.
- **Edición en línea con «Deshacer»:** cada cambio se guarda en el servidor y un aviso ofrece deshacerlo. Deshacer es un cambio nuevo en el historial, nunca un borrado (P7).
- **Selección múltiple y acciones masivas:** cambiar estado, responsable, prioridad, sprint o etiquetas de varias tareas, cada una con su comprobación de permisos y versión, con un resumen de lo que no se pudo.
- **Atajos de teclado** (EVO-43): `c` crear, `/` buscar, `j` y `k` para moverse, `x` seleccionar, `?` la ayuda de los atajos. No se activan dentro de un campo y se pueden desactivar.
- **Vistas guardadas** (EVO-42), personales o compartidas con el proyecto.
- **Búsqueda de texto completo** en tareas (EVO-40): título, descripción y comentarios, ordenada por relevancia.
- **Aviso de novedades** (EVO-41) en el tablero, la lista y la tarea abierta.
- **Vacíos guiados**, movimiento con los tokens de `app.css`, **tema oscuro** desde el primer día y **responsive** (en el móvil, el Gantt es de solo lectura).

**Dependencias.** EVO-22 y EVO-23. **Esfuerzo:** alto. **Versión:** `v2.0.0`.

### EVO-51 — Etiquetas y campos personalizados

**Qué es.** Los datos propios de cada proyecto, para que el módulo sirva a proyectos distintos entre sí: un proyecto de software agrega «Módulo» o «Navegador afectado»; una renovación de equipos, «Proveedor» o «Fecha de compra».

**Reglas** (decisión del 2026-12-05).
- Tipos de un **catálogo cerrado:** texto, número, fecha, lista de opciones, persona, casilla (sí o no) y enlace. **Sin fórmulas.**
- Cada valor se guarda con su tipo (no como texto libre) y el servidor lo valida: un número es un número, una persona es alguien del personal activo, una opción es una de la lista.
- Un campo se define por proyecto o por plantilla; se puede filtrar, agrupar y ordenar por él, y aparece en la tabla y en la exportación.
- Un campo en uso no se borra: se archiva y sus valores se conservan.
- Las etiquetas son de cada proyecto, con un tono de la paleta cerrada (`models/tone.py`).

**Estado.** Hecho en la entrega 6 de `v2.0.0` (reglas en `06`, RN-199). Los campos de una plantilla llegan con las plantillas, y la exportación, cuando exista la de proyectos.

**Dependencias.** EVO-23 y EVO-50. **Esfuerzo:** medio. **Versión:** `v2.0.0`.

### EVO-24 — Vínculos de las tareas con tickets y activos

**Qué es.** Relacionar el trabajo planificado con los tickets que lo originan o lo afectan, y con los activos sobre los que se trabaja: dos relaciones N:M, con unicidad por par y el patrón temporal de los solicitantes (al desvincular se conserva el registro, con su fecha de retiro).

**Cómo se usa.**
- **Crear un ticket desde una tarea.** Abre «Crear ticket» con el título y la descripción precargados y editables; al crearlo queda vinculado. Usa la misma pantalla y las mismas reglas de creación de siempre.
- **Crear una tarea desde un ticket,** o vincularlo a una existente: desde el panel lateral del ticket, en un proyecto donde la persona pueda crear tareas.
- **Panel «Proyecto» en el ticket,** solo para el personal: las tareas vinculadas con su proyecto, estado y avance, limitado a los proyectos que la persona puede ver. Desde la tarea se ven los tickets vinculados con su estado.
- **Tareas desde activos:** elegir varios activos (por ejemplo, los equipos de una sucursal) crea una tarea por activo, vinculada a él.

**Reglas.**
- Cerrar o resolver un ticket **no cambia** la tarea: el avance de un proyecto no lo decide el flujo de soporte. La tarea muestra un indicador «ticket cerrado» y, si todos sus tickets vinculados están cerrados, **sugiere** marcarla como hecha; la decide una persona (en el espíritu de P4).
- El vínculo no altera el SLA, los estados ni los permisos del ticket.
- El Solicitante no ve el panel ni los eventos del vínculo (principio 4).
- Los eventos quedan en el historial de la tarea y, ocultos para el Solicitante, en el del ticket.

**Dependencias.** EVO-22, EVO-23 y, para los activos, EVO-17. **Esfuerzo:** medio. **Versión:** `v2.0.0`.

### EVO-25 — Dependencias y programación con el calendario laboral

> **Implementada** en las entregas 2 (dependencias) y 4 (programación, holgura y ruta crítica) de `v2.1.0`. Las reglas vigentes son RN-202 a RN-205 de `06`. Moverlas arrastrando llega con la 5 (EVO-26) y reprogramar cuando cambia el calendario laboral, con la 6.

**Qué es.** Qué tarea debe terminar (o empezar) antes que otra, con las fechas calculadas en días laborales.

**Reglas.**
- Dependencias de los **cuatro tipos** (fin-inicio, inicio-inicio, fin-fin e inicio-fin) entre tareas del mismo proyecto, con un desfase positivo o negativo en días laborales (cero por defecto). Fin-inicio es el habitual y el que se ofrece primero.
- **Sin ciclos:** el servicio rechaza una dependencia que cree uno, con un mensaje claro.
- **Programación automática con vista previa.** Al mover o alargar una tarea, el sistema calcula qué sucesoras se desplazarían y lo muestra (antes y después) para confirmarlo. Nunca mueve fechas sin confirmación. Una tarea puede tener sus fechas **fijadas** y no se desplaza sola.
- Todas las fechas salen del motor de tiempo laboral compartido: saltan fines de semana, feriados y las jornadas configuradas. Las ausencias (EVO-08) no cambian la duración de una tarea, pero se avisan (EVO-27).
- **Ruta crítica y holgura:** las tareas cuyo retraso retrasa el fin del proyecto, y cuánto puede retrasarse cada una sin hacerlo, calculadas en el servidor.
- Una reprogramación toca varias tareas en una sola transacción y con el proyecto bloqueado (`SELECT ... FOR UPDATE`), para que dos reprogramaciones simultáneas no se pisen.

**Dependencias.** EVO-23 y el calendario laboral (`v0.5.0`). **Esfuerzo:** alto. **Versión:** `v2.1.0`.

**Riesgos.** El cálculo (feriados, jornadas parciales, fechas fijadas y los cuatro tipos) es la parte más delicada del módulo. Se cubre con pruebas sobre calendarios variados y con la vista previa obligatoria.

### EVO-26 — Gantt interactivo, calendario y líneas base

> **En curso.** El Gantt se puede ver desde la entrega 3 de `v2.1.0`; editarlo llega en la 5, las líneas base en la 6 y el calendario en la 7. Reglas vigentes: RN-206 a RN-208 de `06`.

**Qué es.** Ver y ajustar el cronograma de un proyecto.

**Gantt.**
- Una barra por tarea con jerarquía plegable, hitos como rombos, flechas de dependencia, línea de «hoy», avance dentro de la barra, ruta crítica resaltada, **días no laborales y feriados sombreados** (los del calendario laboral) y zoom (días, semanas y meses).
- **Interactivo:** arrastrar una barra la mueve, estirar un borde cambia su duración y unir dos barras crea una dependencia. Cada gesto se envía al servidor (principio 6); si desplazaría tareas sucesoras, muestra la vista previa de EVO-25 y espera la confirmación. Si el servidor lo rechaza, la barra vuelve a su lugar con un aviso. Quien no puede editar solo lo ve.
- **Teclado:** cada barra se puede mover y estirar con las flechas, con el mismo resultado que el ratón.
- **Sin JavaScript** hay una tabla con las tareas, sus fechas, duraciones y dependencias, editable con formularios. En pantallas pequeñas el Gantt es de solo lectura, con desplazamiento horizontal.

**Construido en WorkDesk, sin librería** (decisión del 2026-12-05, que sustituye a la librería local acordada el 2026-11-15). Se dibuja con **SVG y JavaScript nativo**: así no hay dependencia nueva (P5) y encaja sin adaptaciones con la política de contenido (sin nada en línea), los tokens del tema claro y del oscuro, el teclado y el español. Cuesta más código y da control total. **La entrega empieza con una prueba de concepto** (500 tareas, arrastre, dependencias y tema oscuro); solo si demostrara que no es viable se volvería a evaluar una librería local, con estos criterios: licencia permisiva (MIT, BSD o Apache 2.0), servida desde `static/vendor/` con versión fija y huellas SHA-256, sin dependencias de ejecución ni recursos externos, colores solo con tokens, teclado y textos en español.

**Calendario.** Una vista de mes y semana con las tareas e hitos (inicio y vencimiento) de los proyectos que la persona puede ver. **Es el calendario único de la aplicación** (principio 3): nace aquí, con capas que cada persona activa o desactiva, y EVO-11 le sumará las guardias y las ausencias.

**Líneas base.** «Guardar línea base» (quien puede editar el proyecto) crea una instantánea inmutable de las fechas planificadas de cada tarea y del proyecto, con fecha, autor y nota (P7). Se pueden guardar varias, numeradas, y la desviación (en días laborales) se calcula respecto de la elegida. El Gantt dibuja la barra de la línea base bajo la actual.

**Dependencias.** EVO-25 y el calendario laboral (`v0.5.0`). **Esfuerzo:** alto. **Versión:** `v2.1.0`.

**Riesgos.** El arrastre en pantallas táctiles y la accesibilidad de un componente gráfico. Los acotan la prueba de concepto, la tabla sin JavaScript y que el servidor sea la fuente de verdad.

### EVO-28 — Plantillas de proyecto

**Qué es.** Crear proyectos a partir de una estructura probada.

**Reglas.**
- Una plantilla guarda la metodología, los estados, los tipos de tarea, los campos personalizados, las etiquetas y la estructura (tareas, subtareas, hitos, dependencias, duraciones y estimaciones), pero **no** fechas, personas ni vínculos con tickets. Se puede crear desde un proyecto existente («Guardar como plantilla»).
- Al crear un proyecto desde una plantilla se elige la fecha de inicio, las fechas se calculan con el calendario laboral y los responsables se asignan después. La plantilla es una copia de partida: modificarla no cambia los proyectos ya creados.
- Una **galería** por metodología, con ejemplos de TI: renovación de equipos (con la generación de tareas desde activos), migración de un servidor, alta de una sucursal, mudanza y desarrollo de software (Scrum).
- Las crean y editan el Supervisor y el Administrador, y las ve todo el personal. Las plantillas de ejemplo viven en un seed de demostración opcional, no en la carga inicial.

**Dependencias.** EVO-22, EVO-23 y EVO-25. **Esfuerzo:** medio. **Versión:** `v2.1.0`.

### EVO-52 — Backlog, sprints y métricas ágiles

**Qué es.** Trabajar un proyecto Scrum: priorizar el backlog, planificar sprints y ver cómo avanzan.

**Reglas.**
- **Backlog** ordenado por arrastre (o con botones), con las tareas que no están en un sprint.
- **Sprint:** nombre, objetivo, fechas y capacidad del equipo (en puntos u horas, descontando las ausencias de EVO-08 cuando existan). Un solo sprint activo por proyecto.
- **Cerrar el sprint** muestra lo pendiente y lo traspasa al siguiente o al backlog, con confirmación; el traspaso queda en el historial.
- **Métricas:** burndown y burnup del sprint, y velocidad de los últimos sprints. Se calculan desde el historial inmutable (P7); si el rendimiento lo pide, con una instantánea diaria que guarda el planificador.
- Son métricas del equipo, nunca de una persona (P6).

**Dependencias.** EVO-23 y EVO-50. **Esfuerzo:** medio a alto. **Versión:** `v2.2.0`.

### EVO-53 — Versiones y errores desde tickets

**Qué es.** Lo que hace especial al módulo para el software: unir el soporte con el desarrollo.

**Reglas.**
- **Versiones** de un proyecto (por ejemplo, `1.3`), con fecha prevista y estado (Planificada, Publicada o Descartada). Las tareas se asignan a una versión.
- **Notas de versión** generadas a partir de las tareas hechas de la versión, agrupadas por tipo; editables antes de publicar y exportables.
- **«Escalar a desarrollo»** desde un ticket (personal): crea una tarea de tipo Error en la **bandeja de triage** del proyecto elegido, vinculada al ticket (EVO-24), con el título y la descripción precargados y editables.
- **Bandeja de triage:** las tareas nuevas que llegan desde tickets esperan ahí a que alguien del proyecto las acepte (a un sprint o al backlog) o las rechace con motivo.
- **Al publicar una versión,** el personal asignado a los tickets vinculados recibe un aviso interno y ve en el ticket la sugerencia de resolverlo. Nunca se resuelve solo (P4) y el Solicitante solo ve lo que el técnico le escriba.
- Los enlaces a un repositorio son texto (una URL de la intranet), sin integración (ver «Ideas a evaluar»).

**Dependencias.** EVO-24, EVO-52 y notificaciones (`v0.5.0`). **Esfuerzo:** medio a alto. **Versión:** `v2.2.0`.

### EVO-54 — Métricas de flujo Kanban

**Qué es.** Medir un flujo continuo: el diagrama de flujo acumulado (cuántas tareas hay en cada categoría día a día), el tiempo de ciclo (de *En curso* a *Hecha*) y el tiempo de entrega (de creada a *Hecha*), y la antigüedad de cada tarjeta en su columna. Se calculan desde el historial, por categoría de estado. Son del equipo, nunca de una persona.

**Dependencias.** EVO-23 y EVO-50. **Esfuerzo:** medio. **Versión:** `v2.2.0`.

### EVO-27 — Carga y disponibilidad combinadas

**Qué es.** Ver cuánto trabajo tiene cada persona sumando tickets y tareas, y recibir avisos al asignar.

**Reglas.**
- La carga combina los tickets activos (el cálculo del dashboard de `v0.6.0`) y las estimaciones de las tareas abiertas, repartidas entre sus días laborales y sus responsables. Es una **estimación** y se rotula así.
- **Vista Carga:** persona por semana, con un mapa de calor que usa los tonos de la paleta.
- Al asignar una tarea se avisa si la persona está ausente en esas fechas (EVO-08), fuera de turno (EVO-11, cuando exista) o ya tiene mucha carga en el periodo.
- **Informativo, nunca bloquea** (RF-037): no impide asignar, programar ni completar.
- El Supervisor y el Administrador ven la del equipo y el Técnico, la suya (P6). Nunca un ranking de personas.
- No hay nivelación automática de recursos (ver «Descartado»): las personas deciden.

**Dependencias.** EVO-23, EVO-08 (que se adelanta a esta versión) y la carga de trabajo (`v0.6.0`). **Esfuerzo:** medio. **Versión:** `v2.3.0`.

### EVO-29 — Salud, actualizaciones de estado, panel e informes

**Qué es.** Saber cómo va cada proyecto y contarlo.

**Contenido.**
- **Actualizaciones de estado:** el Responsable publica periódicamente cómo va el proyecto (En plazo, En riesgo o Atrasado) con un texto breve; quedan como un historial que se lee de arriba abajo. El planificador recuerda la actualización semanal a quien no la ha hecho.
- **Salud automática:** un semáforo con reglas simples y umbrales configurables (`configuracion`), a partir de las tareas vencidas y de la desviación respecto de la línea base; convive con la que declara el Responsable.
- **Panel** del módulo (no en el dashboard principal) para el Supervisor y el Administrador: proyectos por estado y salud, avance, próximos hitos, tareas vencidas, tareas sin responsable y proyectos sin actividad.
- **Exportación** a CSV y XLSX de proyectos y tareas, reutilizando la de `v0.8.0`, y una **vista imprimible** del proyecto para reuniones.

**Dependencias.** EVO-22 a EVO-26 y la exportación (`v0.8.0`). **Esfuerzo:** medio. **Versión:** `v2.3.0`.

### EVO-55 — Portafolios y hoja de ruta

**Qué es.** Agrupar proyectos en portafolios o programas («Transformación digital 2027») con su avance consolidado, su salud y una **hoja de ruta**: una línea de tiempo con los proyectos y sus hitos. Cada persona ve en un portafolio solo los proyectos que ya puede ver. Toma la parte de portafolios de EVO-32.

**Dependencias.** EVO-22, EVO-26 y EVO-29. **Esfuerzo:** medio. **Versión:** `v2.3.0`.

### EVO-56 — Documentos del proyecto y registro RAID

**Qué es.**
- **Documentos:** páginas del proyecto (actas, especificaciones, manuales de puesta en marcha) con el mismo tratamiento de texto y saneado que los artículos de la base de conocimiento, y con su historial de versiones.
- **Registro RAID:** riesgos (probabilidad, impacto, mitigación y responsable), supuestos, problemas y decisiones, cada uno con su estado y su historial. Toma la parte de riesgos de EVO-31, **sin presupuesto**.

**Dependencias.** EVO-22. **Esfuerzo:** medio. **Versión:** `v2.3.0`.

### EVO-57 — Automatizaciones de proyecto y tareas recurrentes

**Qué es.**
- **Automatizaciones** que configura quien puede editar el proyecto, con un **catálogo cerrado** de disparadores (una tarea cambia de categoría, se asigna, vence o se crea desde un ticket), condiciones (tipo, prioridad, etiqueta, campo) y acciones (cambiar estado, asignar, avisar, mover a un sprint, añadir una etiqueta). Sin scripting.
- **Modo de prueba** que muestra qué haría una regla sin ejecutarla, un **límite de ejecuciones** por evento para evitar bucles y el actor SISTEMA en el historial, con la regla que lo originó.
- **Tareas recurrentes** («revisar los respaldos cada lunes»), que crea el planificador una sola vez por ocurrencia. Toma la parte de recurrentes de EVO-32.
- **Es el motor que reutilizarán los tickets** (EVO-07 y EVO-45).

**Dependencias.** EVO-23 y el planificador (`v0.5.0`). **Esfuerzo:** alto. **Versión:** `v2.3.0`.

### Ideas a evaluar (no comprometidas)

**EVO-30 — Seguimiento de horas reales.** Registrar las horas trabajadas por tarea para compararlas con la estimación. Se evaluará cuando haya estimaciones en uso: el riesgo es la percepción de vigilancia y la carga administrativa para el personal. Si se hace, comparte tabla con el registro de tiempo de los tickets (EVO-37) y son datos personales (P6): solo agregados para el Supervisor, nunca un ranking de personas.

**EVO-31 — Riesgos y presupuesto del proyecto.** *La parte de riesgos pasó a EVO-56 (2026-12-05).* El presupuesto roza la contabilidad, excluida por `02_objetivos.md` (sección 10), y queda descartado (ver «Descartado»).

**EVO-32 — Tareas recurrentes y portafolios.** *Absorbida el 2026-12-05:* los portafolios son EVO-55 y las tareas recurrentes, EVO-57.

**Otras ideas a evaluar con un caso real:** la integración con un servidor Git **alojado en la propia intranet** (como LDAP, no contradice P1; mientras tanto, la tarea admite enlaces), los objetivos u OKR por encima de los portafolios y los invitados de solo lectura.

### Descartado

| Idea | Motivo |
| --- | --- |
| Nivelación automática de recursos y optimización de cronogramas | Es una optimización compleja y la carga es informativa (RF-037): las personas deciden. |
| Valor ganado, costos, presupuesto y finanzas del proyecto | La contabilidad y la facturación están excluidas (`02_objetivos.md`, sección 10). |
| Edición colaborativa del Gantt o del tablero en tiempo real | Exige conexiones persistentes (`12_roadmap.md`, sección 32). El control de versión y el aviso de novedades (EVO-41) resuelven la concurrencia. |
| Sincronización con herramientas externas (Microsoft Project, Jira, calendarios en la nube) | P1. |
| Proyectos o vínculos visibles para el Solicitante | Principio 4, confirmado el 2026-12-05. |
| Fórmulas en los campos personalizados | Complejidad y riesgo sin una necesidad real (EVO-51). |
| Asistencia con inteligencia artificial | P3. |
| Un segundo modelo de tarea o de calendario | Principios 2 y 3. |
| Métricas de proyectos dentro de los dashboards y reportes de tickets | Principio 1. |

### Versiones y entregas

La ola se reparte en cuatro versiones, cada una utilizable por sí sola. Cada entrega tiene su rama, sus pruebas y su Pull Request, y la última de cada versión es su cierre (revisión total, documentación, capturas y etiqueta).

| Versión | Entregas |
| --- | --- |
| `v2.0.0` — Núcleo, vistas y colaboración | 1 análisis y maquetas de cada pantalla, sin código, revisados antes de programar · 2 proyectos y miembros (EVO-22) · 3 tareas (EVO-23) · 4 vistas Lista y Tablero con el panel lateral y la edición en línea (EVO-50) · 5 «Mis tareas», tareas del ticket (EVO-10) y vínculos (EVO-24) · 6 etiquetas, campos personalizados y vista Tabla (EVO-51) · 7 vistas guardadas, búsqueda, atajos, aviso de novedades y acciones masivas · 8 cierre, con cuatro proyectos de demostración (clásico, Kanban, Scrum y personal) y la escala medida |
| `v2.1.0` — Planificación | 1 diseño, maquetas y prototipo del Gantt · 2 dependencias (EVO-25) · 3 el Gantt para ver (EVO-26) · 4 programación con vista previa, ruta crítica y holgura · 5 el Gantt para editar · 6 líneas base y reprogramación ante cambios del calendario · 7 vista Calendario · 8 plantillas (EVO-28) · 9 cierre |
| `v2.2.0` — Ágil y software | 1 backlog y sprints · 2 estimación y métricas del sprint (EVO-52) · 3 versiones, notas de versión, triage y «Escalar a desarrollo» (EVO-53) · 4 métricas de flujo (EVO-54) · 5 cierre |
| `v2.3.0` — Portafolio, recursos y automatización | 1 ausencias (EVO-08) · 2 carga combinada (EVO-27) · 3 salud, actualizaciones, panel e informes (EVO-29) · 4 portafolios y hoja de ruta (EVO-55) · 5 documentos y registro RAID (EVO-56) · 6 automatizaciones y recurrentes (EVO-57) · 7 cierre |

### Entidades previstas (orientativo)

Las de `v2.0.0` ya están diseñadas en `09_modelo_de_datos.md`, sección 13 ter. Las demás no se incorporan hasta abordar cada versión.

| Entidad | Para qué |
| --- | --- |
| `proyectos`, `tipos_proyecto` y `proyectos_miembros` | Ficha, catálogo de tipos y miembros con su rol y su vigencia (EVO-22) |
| `estados_tarea_proyecto` | Los estados de cada proyecto, con su categoría y su orden (EVO-22) |
| `tareas`, `tipos_tarea` y `tareas_responsables` | Tareas y subtareas con contenedor ticket o proyecto (EVO-10 y EVO-23) |
| `tareas_verificacion`, `tareas_observadores` y `menciones` | Listas de verificación, seguidores y menciones (EVO-23) |
| `etiquetas`, `tareas_etiquetas`, `campos_personalizados` y `valores_campo` | Etiquetas y campos, con un valor tipado por campo (EVO-51) |
| `vistas_guardadas` | Vistas con sus filtros, también para los tickets (EVO-42) |
| `tareas_tickets` y `tareas_activos` | Vínculos con vigencia (EVO-24) |
| `tareas_dependencias` | Dependencias de los cuatro tipos con desfase (EVO-25) |
| `lineas_base` y `lineas_base_tareas` | Instantáneas de las fechas planificadas (EVO-26) |
| `plantillas_proyecto` y su estructura | Plantillas (EVO-28) |
| `sprints` y `versiones` | Sprints, versiones y notas de versión (EVO-52 y EVO-53) |
| `ausencias` | Ausencias del personal (EVO-08) |
| `actualizaciones_estado`, `portafolios` y `portafolios_proyectos` | Seguimiento y portafolios (EVO-29 y EVO-55) |
| `documentos_proyecto` y `registro_raid` | Documentos y registro RAID (EVO-56) |
| `automatizaciones`, `ejecuciones_automatizacion` y `tareas_recurrentes` | Automatizaciones y recurrentes (EVO-57) |
| `historial_proyecto` y `historial_tarea` | Historiales inmutables |
| Comentarios y adjuntos | Se reutilizan o adaptan los de los tickets |

### Escala y seguridad

- **Metas de escala:** 2 000 tareas en un proyecto, un tablero con 500 tarjetas y un Gantt con 500 tareas, con un p95 por debajo de 300 ms por pantalla, medido con `scripts/measure_scale.py` ampliado y `EXPLAIN` sobre las consultas nuevas. Al cerrar `v2.0.0`, con 2000 tareas por proyecto, ninguna pantalla del módulo pasa de 240 ms; el Gantt se medirá en `v2.1.0`. La jerarquía se lee con consultas recursivas (CTE) y cada vista tiene su presupuesto de consultas, como las pantallas de tickets.
- **Seguridad:** cada condición de visibilidad tiene su versión SQL y su política Python, con un test que comprueba que coinciden (la misma regla que en los tickets); 404 si no se puede ver y 403 si no se puede actuar; CSRF en cada petición de JavaScript; la política de contenido sin nada en línea; los valores de los campos personalizados se validan por tipo; y lo administrativo va a la auditoría.

### Puntos de diseño que quedan abiertos

1. **Eliminar un proyecto vacío con un historial inmutable.** *Resuelto el 2026-12-25:* mientras está vacío, sus cambios van a la auditoría administrativa y su historial empieza con el primer contenido (`06`, RN-192).
2. **El Gantt propio.** *Resuelto el 2026-12-26:* la prueba de concepto confirmó la decisión, sin librería. Dibuja 500 tareas en los dos temas, con arrastre y dependencias (`11`, sección 41.1 quater).
3. **Cambios en el calendario laboral con tareas ya programadas.** Si el Administrador modifica el calendario (por ejemplo, un feriado nuevo), las fechas de las tareas ya programadas no se mueven solas: se avisa de las tareas afectadas y se ofrece reprogramarlas con la vista previa de EVO-25. *Escrito como regla el 2026-12-26* (`06`, RN-207).
4. **Las métricas, desde el historial o desde instantáneas.** EVO-52 y EVO-54 se calculan primero desde el historial; si la escala lo pide, el planificador guardará una instantánea diaria. Se decide midiendo.

---

## 9. Qué tener presente durante el MVP (sin cambiar su alcance)

1. **Vocabulario de eventos del historial.** *Resuelto en `v0.4.0` (entrega 1):* se eliminó la restricción CHECK `ck_historial_ticket_tipo_evento` y el vocabulario (`TicketEvent`) vive solo en la aplicación, así que las ideas que añadan eventos (reglas, satisfacción, tareas y vínculos con proyectos, incidentes) no necesitan migración por ello.
2. **Búsqueda de la Base de conocimiento (`v0.7.0`).** Al diseñarla, dejar prevista la columna `tsvector` y el índice GIN de `10_arquitectura.md` (sección 91): EVO-01 y EVO-13 la reutilizan.
3. **Tabla `configuracion` (`v0.7.0`).** Allí se guardarán las reglas, los umbrales de vida útil, el interruptor del módulo de proyectos y sus umbrales.
4. **Motor de tiempo laboral compartido (`v0.5.0`).** Lo usarán el SLA, los recordatorios por tiempo (EVO-07), el calendario operativo (EVO-11) y la programación de tareas de proyecto (EVO-25 y EVO-26). Conviene que ofrezca operaciones de calendario (si una fecha es un día laboral, sumar días laborales, contar los días laborales entre dos fechas) y no solo el cálculo de plazos del SLA.
5. **Eventos del sistema.** El actor SISTEMA ya está soportado en el historial y en la auditoría; las automatizaciones lo usarán.
6. **Eventos del historial internos.** *Resuelto en `v0.4.0` (entrega 1):* `historial_ticket.visibilidad` (`PUBLICO` o `INTERNO`) y un filtro único en la consulta (`visible_history_condition`). Los vínculos con tareas de proyecto (EVO-24) lo reutilizarán: bastará declarar la visibilidad por defecto de cada evento nuevo.
7. **No generalizar por anticipado.** Los comentarios y los adjuntos de `v0.4.0` se diseñan para los tickets. No se generalizan ahora para las tareas (`01_vision_del_proyecto.md`, sección 10.5): se adaptarán al abordar EVO-23.

---

## 10. Registro de decisiones

| Fecha | Decisión |
| --- | --- |
| 2026-11-15 | WorkDesk es 100 % local o de intranet, de forma permanente (P1): sin correo, SMS, mensajería, nube, autenticación externa ni APIs de terceros. |
| 2026-11-15 | Flujos ITSM: se comprometen EVO-12, EVO-13 y EVO-14; EVO-15 y EVO-16 quedan a evaluar. |
| 2026-11-15 | Activos: se comprometen EVO-17 a EVO-19; EVO-20 y EVO-21 quedan a evaluar. |
| 2026-11-15 | La ayuda contextual reutiliza la Base de Conocimiento (EVO-06). |
| 2026-11-15 | Las reglas de automatización usan un catálogo cerrado de condiciones y acciones, sin scripting (EVO-07). |
| 2026-11-15 | Se incorpora la ola 5, «Gestión de proyectos y tareas», como módulo secundario solo para el personal: se comprometen EVO-22 a EVO-29 y quedan a evaluar EVO-30 a EVO-32. |
| 2026-11-15 | Los tickets siguen siendo el núcleo: los proyectos no alteran su flujo, sus estados ni el SLA, no se mezclan en sus dashboards y el módulo puede deshabilitarse (ola 5). |
| 2026-11-15 | Una sola entidad de tarea para las tareas de un ticket (EVO-10) y de un proyecto (EVO-23), y un solo motor de tiempo laboral y de disponibilidad. |
| 2026-11-15 | El Administrador ve todos los proyectos, incluidos los privados. |
| 2026-11-15 | Un proyecto con tareas, vínculos, comentarios o adjuntos se archiva o se cancela; solo el Administrador elimina un proyecto vacío. |
| 2026-11-15 | El Gantt es interactivo y usa una librería JavaScript local (excepción acordada a P5): el servidor es la fuente de verdad y existe una alternativa sin JavaScript (EVO-26). |
| 2026-12-03 | EVO-01 se adelanta al MVP (`v0.9.0`, entrega 6) en su forma más simple: sugerencias de artículos según el título. Se añaden EVO-35 (menciones), EVO-36 (respuestas predefinidas) y EVO-37 (registro de tiempo) a la ola 2. |
| 2026-12-03 | Al preparar `v1.0.0` quedan fuera del MVP, con su nota de alcance en el documento de origen: la visibilidad del personal que el Administrador podría restringir (RF-011, RNF-020, RN-99), el aviso de la primera respuesta vencida, impacto y urgencia (docs/09, 11.3 y 11.4) y la excepción manual de SLA por ticket (EVO-33, CU-031). Las tres primeras quedan como ideas a evaluar, sin ola asignada. El detalle está en `15_trazabilidad_del_mvp.md`. |
| 2026-12-05 | Hoja de ruta por versiones (sección 3): `v1.1.0` tema oscuro, `v1.2.0` activos y `v2.0.0` a `v2.3.0` proyectos, las tres prioridades del proyecto; después, de `v2.4.0` a `v2.8.0`, productividad de tickets, base de conocimiento, operación, automatización e ITSM. |
| 2026-12-05 | Se descartan EVO-02 (votos y métricas de artículos) y EVO-05 (encuesta de satisfacción). El incidente masivo de EVO-13 pasa a ser opcional. |
| 2026-12-05 | Se incorporan EVO-38 a EVO-49, propuestas a partir de revisar el código, y EVO-50 a EVO-57, que completan el módulo de proyectos. La parte de riesgos de EVO-31 y toda EVO-32 quedan absorbidas por EVO-55, EVO-56 y EVO-57. |
| 2026-12-05 | Proyectos pasa a ser un módulo de primer nivel, al mismo nivel que los tickets y sin cambiar su flujo, sus estados ni el SLA (sustituye a la decisión de módulo secundario del 2026-11-15). Sigue siendo solo para el personal. |
| 2026-12-05 | Los estados de las tareas son propios de cada proyecto, cada uno con una de cinco categorías fijas; los campos personalizados son de tipos cerrados y sin fórmulas. |
| 2026-12-05 | El Gantt se construye con SVG y JavaScript nativo, sin librería, tras una prueba de concepto (sustituye a la excepción a P5 del 2026-11-15). |
| 2026-12-05 | Se adelantan a la ola 5 las ausencias (EVO-08) y el motor de automatizaciones (EVO-57), y EVO-10 se hace con EVO-23. Las menciones, los observadores, las vistas guardadas, los atajos, el aviso de novedades y la búsqueda de texto completo se construyen primero en los proyectos y los tickets los reutilizan. |
| 2026-12-05 | El tiempo real (SSE o WebSockets) queda a evaluar con un caso real: el aviso de novedades por polling (EVO-41) cubre la necesidad, y si algo se vuelve lento la respuesta es medir y optimizar consultas, índices y procesos, no abrir conexiones persistentes. |
| 2026-12-05 | Quedan descartados de forma permanente el multidioma, la multiempresa, el correo, la nube, el inicio de sesión externo y la inteligencia artificial (P1 y P3). |
| 2026-12-25 | En un proyecto, un Miembro crea tareas y edita las que creó o tiene asignadas; las demás son del Responsable. |
| 2026-12-25 | Un proyecto creado por error se puede eliminar solo si nunca tuvo contenido, y lo hace el Administrador. Mientras está vacío, sus cambios van a la auditoría; su historial empieza con el primer contenido y no se borra. |
| 2026-12-25 | Un ticket con tareas internas pendientes no se puede resolver ni cerrar directamente. Sí se puede cancelar, cerrar como duplicado o de forma excepcional. |
| 2026-12-25 | Las tareas y los proyectos usan las tablas de comentarios y archivos de los tickets, con un solo dueño por fila, en lugar de tablas aparte (`10`, sección 61). |
| 2026-12-25 | Al implementar las tareas: un solo historial para el proyecto y sus tareas; los comentarios son de las tareas y no del proyecto; y una tarea que vence sin responsable avisa a los Responsables del proyecto. |
| 2026-12-25 | Al implementar la Lista y el Tablero: las tarjetas van por fecha y no se ordenan a mano; «Deshacer» alcanza solo el último cambio propio y nunca pasa por encima del de otra persona; y el servidor sigue dibujando las vistas, sin una segunda versión en JavaScript. |
| 2026-12-25 | Al implementar los vínculos: en el historial de un ticket, una tarea de proyecto se nombra solo por su número, porque quien lo lee puede no ver el proyecto; y una tarea de ticket que vence sin responsable avisa a los técnicos del ticket. |
| 2026-12-25 | Al implementar la productividad: una vista personal no la ve ni el Administrador; una acción masiva cambia las tareas que puede, dice cuáles no y no se deshace en bloque; y el aviso de novedades nunca recarga solo. Cambiar el sprint de varias tareas llega con los sprints (EVO-52). |
| 2026-12-25 | `v2.0.0` cerrada en ocho entregas. La Lista muestra primero 500 tareas y el resto a pedido: dibujar 2000 filas de una vez no cumplía la meta de escala. |
| 2026-12-26 | `v2.1.0` empieza por el diseño y un prototipo del Gantt, y pasa de siete a nueve entregas: ver y editar el Gantt van por separado. |
| 2026-12-26 | El Gantt propio se confirma, sin librería. Las flechas salen y entran por el lado que indica su tipo, evitan las barras y comparten línea cuando comparten origen o destino. |
| 2026-12-26 | Una tarea con subtareas toma sus fechas de ellas y no lleva dependencias propias. La programación solo posterga y nunca cambia una fecha sin confirmarlo. |

---

## 11. Documentos a actualizar al abordar cada idea

| Ola | Documentos |
| --- | --- |
| 1 | `04` (requisitos de la Base de conocimiento), `09` (versiones y tipos de artículo), `11` (guías, runbooks y ayuda), `12` |
| 2 | `04` y `06` (reglas de asignación y ausencias), `09` (reglas, ausencias, tareas, turnos), `10` (scheduler), `11`, `12` |
| 3 | `06` (prioridad sugerida y reglas de incidente masivo), `08` (tipos de ticket), `09` (tipo, plantillas de requerimiento), `11`, `12`; y `10` si EVO-14 cambia el flujo |
| 4 | `03` (permisos sobre activos), `04`, `09` (activos, asignaciones, vínculo con tickets), `11`, `12` |
| 5 | `03` (permisos del módulo y roles dentro del proyecto), `04` y `06` (requisitos y reglas de proyectos y tareas), `07` (casos de uso), `08` si el vínculo con tickets lo requiere, `09` (proyectos, tareas, dependencias, líneas base y plantillas), `10` (el Gantt propio en SVG y JavaScript nativo), `11` (pantallas de proyectos, tablero, Gantt y calendario), `12`; además `PROJECT_CONTEXT.md` |
