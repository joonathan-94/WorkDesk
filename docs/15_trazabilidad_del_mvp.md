# 15_trazabilidad_del_mvp.md

# WorkDesk — Trazabilidad del MVP

**Versión:** 1.0  
**Estado:** ACTUALIZADO — cierre de `v1.0.0` (2026-12-04)  
**Proyecto:** WorkDesk  
**Objetivo principal:** responder, requisito por requisito, «¿está hecho lo que se prometió y cómo lo sé?»  

---

## 1. Para qué sirve este documento

`04_requisitos_funcionales.md`, `05_requisitos_no_funcionales.md`, `07_casos_de_uso.md` y `11_diseno_de_pantallas.md` dicen **qué se prometió**. Este documento dice, para cada uno de sus identificadores, **qué existe hoy**, **dónde** y **qué prueba lo defiende**. No describe cómo funciona cada cosa (para eso están `19_referencia_tecnica.md` y `14_historial_de_implementacion.md`): solo responde si está o no está y cómo se sabe.

Las fases 5 a 9 de `12_roadmap.md` ya traían una matriz de sus propios requisitos, hecha al cerrar cada una. Esta reúne **todo el MVP** en un solo lugar, con la misma forma, y se comprueba sola (ver la sección 8).

## 2. Cómo leerlo

Cada fila es un identificador de los documentos de arriba. El **Estado** es uno de estos cuatro:

| Estado | Significa |
| --- | --- |
| **Hecho** | Existe en el código y tiene pruebas. La columna «Dónde» dice dónde. |
| **Acotado** | Está hecho, pero una parte del requisito quedó fuera del MVP o con un límite explícito. La nota de la fila dice cuál, y casi siempre remite a una decisión de la sección 4 o a `13_evolucion_post_mvp.md`. |
| **Fuera del MVP** | No existe y no se hará en el MVP, por una decisión documentada. |
| **Pendiente de v1.0.0** | Lo cierra una entrega de la fase 10 (la nota dice cuál). Al etiquetar `v1.0.0` no debe quedar ninguna fila con este estado, y una prueba lo impide desde que la versión del código es la 1.0.0. |

En «Pruebas» se citan módulos de `tests/` sin la extensión (`test_ticket_reopen` es `tests/test_ticket_reopen.py`). Todas las pantallas, además, pasan por `test_pages_smoke` y por el recorrido con cada rol de `test_browser`, y no se repiten en cada fila. Un «—» quiere decir que el requisito no se defiende con una prueba propia (por ejemplo, una convención de trabajo o una ausencia deliberada).

## 3. Resumen

| Tipo | Total | Hecho | Acotado | Fuera del MVP | Pendiente de v1.0.0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Requisitos funcionales (RF) | 135 | 129 | 6 | 0 | 0 |
| Requisitos no funcionales (RNF) | 102 | 97 | 3 | 2 | 0 |
| Casos de uso (CU) | 49 | 43 | 5 | 1 | 0 |
| Pantallas (UI) | 30 | 30 | 0 | 0 | 0 |

Un caso de uso toma el estado más restrictivo de los requisitos funcionales que reúne `07_casos_de_uso.md` (sección 33). Las 29 pantallas de `11_diseno_de_pantallas.md` (más la UI-005A) existen.

## 4. Decisiones de alcance cerradas al preparar `v1.0.0`

La revisión de esta matriz encontró siete puntos en los que los documentos no decían, o se contradecían, si algo entraba en el MVP. Se decidió cada uno el 2026-12-03 y la nota correspondiente quedó escrita en el documento de origen. Ninguna cambia el comportamiento de WorkDesk en esta entrega; la 7 se completa en la entrega 4.

| # | Tema | Requisitos | Qué hace WorkDesk hoy | Decisión |
| ---: | --- | --- | --- | --- |
| 1 | Visibilidad configurable del personal | RF-011, RNF-020, RN-99 | El Técnico, el Supervisor y el Administrador ven todos los tickets; el Solicitante, solo los suyos. No hay ningún ajuste de visibilidad en la administración. | **Fuera del MVP.** El MVP entrega el comportamiento predeterminado que esos mismos requisitos fijan. La restricción configurable se evaluará después del MVP. |
| 2 | Aviso de la primera respuesta vencida | RF-082, RN-170 | El objetivo de primera respuesta se guarda, se calcula, se muestra en la tarjeta «SLA» y vence por separado; el planificador avisa solo de la resolución. | **Fuera del MVP.** El aviso de la resolución cubre el requisito de notificar el vencimiento. |
| 3 | Impacto y urgencia | `09_modelo_de_datos.md` (11.3 y 11.4) | No existen ni las columnas ni los catálogos. `06_reglas_de_negocio.md` los declara opcionales en el MVP y sin matriz que calcule la prioridad. | **Fuera del MVP.** Las tablas de `09` quedan como diseño futuro, no como parte de lo entregado. |
| 4 | Búsqueda por texto en categoría, técnico y grupo | RF-089 | Texto libre sobre número, título, descripción y solicitantes; categoría, técnico y grupo se filtran con un selector. | **Acotado.** El selector es más exacto que un texto y el requisito pide esos campos «cuando corresponda». |
| 5 | Excepciones manuales de SLA | CU-031, RF-083 | RF-083 ya se acota a lo que existe (políticas, tiempos, horarios, interruptor general y registro de las acciones manuales). La acción de excepción por ticket que describe CU-031 no existe. | **CU-031 queda fuera del MVP** y pasa a EVO-33; RF-083 queda **Acotado**. |
| 6 | Multidioma | RNF-079 | Interfaz en español, con los textos en las plantillas y sin catálogo de traducción. | **Acotado.** El propio requisito dice que la internacionalización completa no es obligatoria. |
| 7 | Contexto de los logs | RNF-035 | El log guardaba fecha, nivel, módulo y mensaje. | **Completado en `v1.0.0`** (entrega 4): identificador de petición e identificador de usuario, sin nombres ni datos personales. El requisito solo dice «podrán incluir». |

## 5. Requisitos funcionales

### Acceso y sesiones

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-001 | Inicio de sesión | Hecho | `auth/routes.py` (`/login`), `auth/security.py` | `test_auth`, `test_login_hardening`, `test_auth_events` |
| RF-002 | Cierre de sesión | Hecho | `POST /logout` (`auth/routes.py`); vacía la sesión entera | `test_auth`, `test_session_limits` |
| RF-003 | Gestión de sesiones | Hecho | `auth/session.py`: inactividad (30 min) y duración máxima (8 h), ambas configurables | `test_session_limits`, `test_settings_screens` |
| RF-004 | Control de acceso según rol | Hecho | `security/authorization.py` y un decorador de rol en cada ruta | `test_authorization`, `test_route_authorization`, `test_route_protection` |
| RF-131 | Creación de cuentas con contraseña temporal | Hecho | contraseña temporal generada o escrita, mostrada una sola vez y sin caché (`users/service.py`) | `test_users_routes`, `test_credentials` |
| RF-132 | Restablecimiento de contraseña por el Administrador | Hecho | `/users/<id>/reset-password`; un Administrador no restablece la propia | `test_users_manage_routes`, `test_credentials` |
| RF-133 | Cambio de contraseña propia | Hecho | `/account/password` (`account/`) | `test_account_password`, `test_credentials` |
| RF-134 | Cambio obligatorio de contraseña temporal | Hecho | `require_password_change` (`auth/routes.py`): todo lo demás redirige al cambio | `test_account_password`, `test_credentials` |

### Usuarios y grupos

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-005 | Gestión de usuarios | Hecho | `users/` (`/users`): alta, listado, detalle y edición | `test_users_service`, `test_users_routes`, `test_users_manage_service` |
| RF-006 | Modificación de roles | Hecho | `users/service.py` (`change_role`), `/users/<id>/role`; sube `token_version` | `test_users_manage_service`, `test_users_manage_routes` |
| RF-007 | Gestión del estado de usuario | Hecho | `/users/<id>/deactivate` y `/activate`; un usuario nunca se borra | `test_users_manage_service`, `test_users_manage_routes` |
| RF-008 | Gestión de grupos | Hecho | `groups/` (`/groups`) | `test_groups_service`, `test_groups_screens` |
| RF-009 | Asociación de técnicos a grupos | Hecho | `groups/service.py` (`add_member`, `remove_member`) | `test_groups_service` |
| RF-010 | Asociación de tickets a grupos | Hecho | `tickets/assignment.py` (`set_group`) | `test_ticket_assignment` |

### Creación y datos del ticket

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-011 | Consulta y acceso operativo a tickets | **Acotado** | el Técnico, el Supervisor y el Administrador ven todos los tickets (`tickets/queries.py`, `visible_tickets_condition`). **La restricción de visibilidad que podría configurar el Administrador no existe: queda fuera del MVP (decisión 1)** | `test_tickets_list_service`, `test_ticket_policies` |
| RF-012 | Creación de tickets | Hecho | `tickets/routes/creation.py`, `tickets/service.py` (`create_ticket`) | `test_tickets_routes`, `test_tickets_service` |
| RF-013 | Creación de tickets en nombre de otros usuarios | Hecho | el personal elige los solicitantes al crear; un Solicitante es siempre el suyo | `test_tickets_routes`, `test_tickets_service` |
| RF-014 | Gestión de múltiples solicitantes | Hecho | `tickets/requesters.py`; participación con fecha de retiro | `test_ticket_requesters` |
| RF-015 | Tickets sin solicitante | Hecho | un ticket puede quedarse sin solicitantes | `test_tickets_service`, `test_ticket_requesters` |
| RF-016 | Registro del creador original | Hecho | `tickets.creado_por_usuario_id`, que no cambia | `test_ticket_model` |
| RF-017 | Información principal del ticket | Hecho | `models/ticket.py` (título, descripción, categoría, prioridad, estado y ubicación) | `test_ticket_model`, `test_tickets_service` |
| RF-018 | Gestión de ubicación | Hecho | catálogo de ubicaciones (`/admin/locations`) | `test_catalogs_routes`, `test_catalogs_service` |
| RF-019 | Configuración de obligatoriedad de ubicación | Hecho | `LOCATION_REQUIRED` en «Creación de tickets»; solo rige con ubicaciones activas (RN-177) | `test_ticket_location_required` |
| RF-020 | Gestión de categorías | Hecho | catálogo de categorías (`/admin/categories`) | `test_catalogs_routes`, `test_catalogs_service` |
| RF-021 | Categoría inicial | Hecho | categoría de respaldo `Sin clasificar`, que no puede desactivarse | `test_catalogs_service`, `test_tickets_service` |
| RF-022 | Corrección de clasificación | Hecho | `tickets/editing.py` (`update_ticket`), evento `CATEGORIA_CAMBIADA` | `test_tickets_edit_service`, `test_tickets_edit_routes` |

### Prioridades

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-023 | Niveles de prioridad | Hecho | cuatro prioridades: Baja, Media, Alta y Crítica (`models/prioridad.py`) | `test_catalogs_service` |
| RF-024 | Asignación manual de prioridad | Hecho | la prioridad se elige al crear el ticket | `test_tickets_service`, `test_tickets_routes` |
| RF-025 | Modificación de prioridad | Hecho | `tickets/editing.py` (`change_priority`), con motivo obligatorio | `test_tickets_edit_service`, `test_tickets_edit_routes` |
| RF-026 | Configuración de prioridades | **Acotado** | `/admin/priorities` (nombre, descripción, activación) y el SLA de cada una en `/admin/sla`. **El nivel (orden) y el tono (color) son fijos por diseño** (UI-019) | `test_catalogs_routes`, `test_catalogs_service`, `test_sla_policies` |
| RF-027 | Atención fuera del orden de prioridad | Hecho | ninguna operación comprueba la prioridad de otros tickets: un técnico puede iniciar, resolver o cerrar uno de menor prioridad | `test_ticket_state_transitions` |

### Asignación y carga de trabajo

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-028 | Asignación manual | Hecho | `tickets/assignment.py` (`assign_technician`), `/tickets/<n>/assignment` | `test_ticket_assignment` |
| RF-029 | Múltiples técnicos por ticket | Hecho | varios técnicos por ticket (`tickets_tecnicos`) | `test_ticket_assignment` |
| RF-030 | Historial de asignaciones | Hecho | las asignaciones se cierran y se conservan, con motivo | `test_ticket_assignment` |
| RF-031 | Autoasignación | Hecho | `POST /tickets/<n>/assign-me`, solo un Técnico (`can_assign_self`) | `test_ticket_assignment`, `test_ticket_policies` |
| RF-032 | Reasignación de tickets | Hecho | `unassign_technician` y reasignación desde la pantalla de asignación | `test_ticket_assignment` |
| RF-033 | Reasignación por equilibrio de carga | Hecho | `/reassign` muestra la carga de cada destino, solo como dato | `test_reassignment_screen` |
| RF-034 | Reasignación masiva por indisponibilidad | Hecho | `tickets/reassignment.py`, `/reassign` | `test_ticket_reassignment`, `test_reassignment_screen` |
| RF-035 | Conservación de historial durante reasignación masiva | Hecho | asignación cerrada y conservada, eventos con lote y motivo, una sola auditoría | `test_ticket_reassignment` |
| RF-036 | Visualización de carga de trabajo | Hecho | `workload/queries.py`, `/workload` (activos, en progreso, en espera, críticos, SLA, resueltos y «sin actividad reciente», RN-184) | `test_workload_queries`, `test_workload_screen`, `test_inactive_tickets` |
| RF-037 | Indicador de sobrecarga | **Acotado** | insignia «Carga alta» con texto (`WORKLOAD_HIGH_ACTIVE_TICKETS`). **No hay avisos internos de sobrecarga** (EVO-34, después del MVP) | `test_workload_queries` |
| RF-038 | Información consolidada para Supervisores | Hecho | `/workload` (técnicos, grupos y sin asignar) | `test_workload_screen` |
| RF-039 | Escalamiento manual de tickets | Hecho | `tickets/assignment.py` (`escalate_ticket`), `/tickets/<n>/escalate` | `test_ticket_assignment` |
| RF-040 | Historial de escalamiento | Hecho | evento interno `TICKET_ESCALADO` con grupo, técnicos y motivo | `test_ticket_assignment`, `test_ticket_history` |

### Estados y ciclo de vida

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-041 | Estados principales | Hecho | seis estados estructurales (`models/estado.py`) | `test_catalogs_service`, `test_states_admin` |
| RF-042 | Cambio de estado | Hecho | `tickets/lifecycle.py` (`change_state`), único camino que escribe el estado | `test_ticket_state_transitions` |
| RF-043 | Estado En espera | Hecho | acción `PONER_EN_ESPERA`; pausa el SLA si la política lo pide | `test_ticket_state_transitions`, `test_sla_periods` |
| RF-044 | Motivo de espera | Hecho | catálogo de motivos de espera (`/admin/wait-reasons`), motivo opcional | `test_wait_reasons`, `test_ticket_state_transitions` |
| RF-045 | Reactivación de ticket en espera | Hecho | acción `REACTIVAR` | `test_ticket_state_transitions` |
| RF-046 | Marcar ticket como resuelto | Hecho | acción `RESOLVER` | `test_ticket_resolve_and_close` |
| RF-047 | Resolución sin comentario obligatorio | Hecho | la explicación de la solución es opcional | `test_ticket_resolve_and_close` |
| RF-048 | Resolución con validación del solicitante | Hecho | `CONFIRMAR` y `RECHAZAR` por un solicitante vigente (`validaciones`) | `test_ticket_confirmation_and_rejection` |
| RF-049 | Resolución con cierre directo | Hecho | acción `CIERRE_DIRECTO` (motivo «Cierre directo» o «Cancelación») | `test_ticket_resolve_and_close` |
| RF-050 | Confirmación de cierre por solicitante | Hecho | acción `CONFIRMAR`; cierra con motivo `RESOLUCION_VALIDADA` | `test_ticket_confirmation_and_rejection` |
| RF-051 | Rechazo de resolución | Hecho | acción `RECHAZAR`, con motivo obligatorio y público | `test_ticket_confirmation_and_rejection` |
| RF-052 | Cierre automático por inactividad | Hecho | `scheduler.py` (`run_auto_close`), `tickets/lifecycle.py` (`close_automatically`) | `test_scheduler` |
| RF-053 | Configuración de validación y cierre automático | Hecho | «Cierre y reapertura»: activación, plazo y avisos. La unidad es fija (horas corridas) y no hay «condiciones de aplicación» | `test_settings_screens`, `test_scheduler` |
| RF-054 | Cierre excepcional | Hecho | acción `CIERRE_EXCEPCIONAL`, solo Supervisor y Administrador, con motivo | `test_ticket_confirmation_and_rejection` |
| RF-055 | Reapertura de tickets | Hecho | acción `REABRIR` | `test_ticket_reopen` |
| RF-056 | Estado posterior a reapertura | Hecho | un ticket reabierto vuelve a En progreso | `test_ticket_reopen` |
| RF-057 | Reapertura por solicitante | Hecho | un solicitante reabre un ticket Cerrado dentro del plazo (`can_reopen_ticket`) | `test_ticket_reopen`, `test_ticket_policies` |
| RF-058 | Conservación de técnicos tras reapertura | Hecho | la reapertura conserva los técnicos asignados | `test_ticket_reopen` |
| RF-059 | Notificación de reapertura | Hecho | `notify_state_change`: aviso obligatorio a los técnicos (RN-96) | `test_notification_events` |
| RF-060 | Configuración del período de reapertura | Hecho | `REOPEN_WINDOW_DAYS`, editable desde «Cierre y reapertura» | `test_settings_screens`, `test_ticket_resolution_rules` |

### Duplicados y relaciones

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-061 | Detección de posibles duplicados | Hecho | `tickets/similar.py`, «Creación de tickets»; nunca impide crear | `test_duplicate_warning` |
| RF-062 | Vinculación entre tickets | Hecho | `tickets/relations.py`, `/tickets/<n>/relations` | `test_ticket_relations_service`, `test_ticket_relations_screens` |
| RF-063 | Navegación entre tickets relacionados | Hecho | la tarjeta «Relaciones» enlaza con el otro ticket | `test_ticket_relations_screens` |
| RF-064 | Cierre por duplicidad | Hecho | `mark_duplicate`: cierra el ticket con motivo `DUPLICADO` | `test_ticket_duplicates` |
| RF-065 | Historial de duplicidad | Hecho | eventos `RELACION_AGREGADA` y `TICKET_CERRADO` con `contexto.duplicado_de` | `test_ticket_duplicates`, `test_ticket_history` |

### Comentarios y archivos

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-066 | Comentarios públicos | Hecho | `tickets/comments.py`, `POST /tickets/<n>/comments` | `test_ticket_comments` |
| RF-067 | Comentarios del solicitante | Hecho | el Solicitante comenta los tickets que ve | `test_ticket_comments` |
| RF-068 | Comentario posterior a reapertura | Hecho | un ticket cerrado no admite comentarios: se reabre y se comenta | `test_ticket_comments`, `test_ticket_reopen` |
| RF-069 | Notas internas | Hecho | nota interna (`CommentType.INTERNO`), solo del personal | `test_ticket_comments` |
| RF-070 | Visibilidad según permisos | Hecho | `visible_comments_condition`: el filtro está en la consulta, no en la plantilla | `test_ticket_comments`, `test_ticket_history_visibility` |
| RF-071 | Historial de comentarios y notas | Hecho | eventos `COMENTARIO_AGREGADO`, `COMENTARIO_EDITADO` y `COMENTARIO_ELIMINADO` | `test_ticket_comments`, `test_ticket_history` |
| RF-072 | Carga de archivos | Hecho | `tickets/attachments.py`, `tickets/storage.py`; también al crear el ticket | `test_ticket_attachments`, `test_ticket_create_uploads` |
| RF-073 | Tipos de archivo | Hecho | lista blanca `ALLOWED_TYPES` (imágenes, documentos, texto, comprimidos) | `test_ticket_attachments`, `test_ticket_files` |
| RF-074 | Límites de archivos | Hecho | `UPLOAD_MAX_BYTES` y `UPLOAD_MAX_FILES_PER_TICKET`, editables | `test_ticket_attachments`, `test_settings_screens` |
| RF-075 | Validación de archivos | Hecho | firma de bytes, nombre depurado y nombre interno UUID | `test_ticket_attachments` |
| RF-076 | Descarga y visualización | Hecho | descarga autenticada, vista previa de imágenes y «descargar todo» | `test_ticket_attachments`, `test_ticket_files` |

### SLA y notificaciones

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-077 | Configuración de SLA | Hecho | `sla/policies.py`, pantalla «SLA» (`/admin/sla`) | `test_sla_policies`, `test_sla_policy_forms`, `test_sla_policies_routes` |
| RF-078 | Cálculo del SLA | Hecho | `sla/periods.py` (`reconcile_sla`), `sla/evaluation.py` | `test_sla_periods` |
| RF-079 | Horarios y días hábiles | Hecho | `worktime.py`, `sla/work_calendar.py`, `/admin/sla/calendar` | `test_worktime`, `test_work_calendar`, `test_work_calendar_routes` |
| RF-080 | Pausa del SLA | Hecho | la pausa es por política de cada prioridad | `test_sla_periods`, `test_sla_policies` |
| RF-081 | Indicador de estado del SLA | Hecho | `sla/queries.py`, listado y detalle de tickets; solo para el personal (RN-169) | `test_sla_indicators`, `test_sla_indicators_ui` |
| RF-082 | Notificación de vencimiento | Hecho | `scheduler.py`, `notifications/events.py`: un aviso por período y el evento `SLA_VENCIDO`. No hay aviso de la primera respuesta vencida (decisión 2) | `test_scheduler` |
| RF-083 | Gestión de excepciones de SLA | **Acotado** | el MVP cubre lo que el propio requisito acota: políticas, tiempos, horarios, feriados, interruptor general y registro de toda acción manual sobre el SLA. **La excepción manual por ticket no existe** (EVO-33, decisión 5) | `test_sla_policies`, `test_sla_switch`, `test_work_calendar` |
| RF-084 | Generación de notificaciones | Hecho | `notifications/events.py`, llamado desde los servicios de tickets; crear un ticket no avisa (RN-168) | `test_notification_events` |
| RF-085 | Centro de notificaciones | Hecho | `notifications/` (servicio, rutas y campana), `/notifications` | `test_notifications`, `test_notifications_routes` |
| RF-086 | Estado de lectura | Hecho | leída o no leída, con fecha de lectura | `test_notifications`, `test_notifications_routes` |
| RF-087 | Configuración de notificaciones | Hecho | `notifications/preferences.py`, `/admin/notifications`: un catálogo de avisos que se apagan y encienden | `test_notification_settings` |

### Búsqueda, filtros y dashboards

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-088 | Búsqueda por identificador | Hecho | `tickets/queries.py`: número exacto, con o sin `#` | `test_tickets_list_service` |
| RF-089 | Búsqueda por otros campos | **Acotado** | texto libre sobre número, título, descripción y (personal) solicitantes. Categoría, técnico y grupo se filtran con selector, no con texto (decisión 4) | `test_tickets_list_service`, `test_tickets_assignment_filters` |
| RF-090 | Filtros | Hecho | estado, prioridad, categoría, ubicación, fechas, técnico, grupo, SLA y más (`TicketFilters`) | `test_tickets_list_service`, `test_tickets_assignment_filters` |
| RF-091 | Combinación de filtros | Hecho | los filtros se combinan y se conservan en pestañas, páginas y exportación | `test_tickets_list_service`, `test_exports` |
| RF-092 | Ordenamiento | Hecho | órdenes: recientes, antiguos, prioridad, actualizados y SLA más urgente | `test_tickets_list_service`, `test_sla_indicators_ui` |
| RF-093 | Dashboard adaptado al rol | Hecho | `main/routes.py`: un dashboard según el rol | `test_dashboard_requester`, `test_dashboard_staff` |
| RF-094 | Dashboard de Técnico | Hecho | «Mi trabajo» en el dashboard del personal | `test_dashboard_staff` |
| RF-095 | Dashboard de Supervisor | Hecho | contadores globales, sin asignar, carga por técnico, tickets por prioridad y SLA | `test_dashboard_staff` |
| RF-096 | Dashboard de Administrador | Hecho | bloque «Administración» del dashboard | `test_dashboard_staff` |
| RF-097 | Dashboard de Solicitante | Hecho | `dashboard/requester.py` | `test_dashboard_requester` |

### Reportes y exportación

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-098 | Reportes operativos | Hecho | `reports/`, `/reports`; solo el personal, el Técnico solo con su fila | `test_report_queries`, `test_report_screen` |
| RF-099 | Exportación CSV | Hecho | `exports.py`: CSV con los filtros de la pantalla, sin fórmulas ejecutables | `test_exports` |
| RF-100 | Exportación XLSX | Hecho | `exports.py`: XLSX en modo de solo escritura (`openpyxl`) | `test_exports` |
| RF-101 | Exportación utilizando filtros | Hecho | `/tickets/export`, `/reports/export`, `/admin/audit/export`: lo que se ve es lo que se exporta | `test_exports` |

### Base de conocimiento

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-102 | Gestión de artículos | Hecho | `knowledge/service.py`, `/knowledge/...`; se desactivan, no se borran | `test_knowledge_model`, `test_knowledge_screens` |
| RF-103 | Artículos públicos y privados | Hecho | públicos y privados; la visibilidad se decide en la consulta | `test_knowledge_model` |
| RF-104 | Vinculación con tickets | Hecho | `tickets/knowledge_links.py` | `test_ticket_knowledge` |
| RF-105 | Promoción de solución a conocimiento | Hecho | borrador desde la resolución (`/knowledge/new?ticket=<n>`) | `test_ticket_knowledge` |
| RF-135 | Sugerencias de conocimiento al crear un ticket | Hecho | `/knowledge/suggest`, sugerencias mientras se escribe el título (EVO-01) | `test_knowledge_suggestions`, `test_browser` |

### Historial, auditoría y retención

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-106 | Historial del ticket | Hecho | `tickets/history.py`; consultable entero en la pestaña Tickets de la auditoría | `test_ticket_history`, `test_audit_screen` |
| RF-107 | Información del evento histórico | Hecho | cada evento guarda quién, cuándo, valor anterior y nuevo, y contexto | `test_ticket_history` |
| RF-108 | Auditoría administrativa | Hecho | `audit/`, `AuditAction`: cada acción tiene su nombre legible | `test_audit` |
| RF-109 | Consulta de auditoría | Hecho | `/admin/audit`: tres registros, filtros validados y exportación; solo el Administrador | `test_audit_screen` |
| RF-110 | Configuración de retención | Hecho | cuatro políticas en `configuracion`, todas apagadas al inicio (`retention.py`) | `test_retention` |
| RF-111 | Acción posterior a la retención | **Acotado** | «Mantener» fijo para tickets, historial y auditoría; **«Archivar» queda para después del MVP** | `test_retention` |
| RF-112 | Protección de relaciones históricas | Hecho | la retención nunca borra la fila de un adjunto ni rompe una relación histórica | `test_retention` |

### Administración y configuración

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-113 | Configuración general | Hecho | hub de administración y `/admin/settings/<grupo>` | `test_layout`, `test_settings_screens` |
| RF-114 | Configuración de categorías | Hecho | `/admin/categories` | `test_catalogs_routes`, `test_catalogs_service` |
| RF-115 | Configuración de prioridades | Hecho | `/admin/priorities`; nivel y tono fijos por diseño | `test_catalogs_routes`, `test_catalogs_service` |
| RF-116 | Configuración de ubicaciones | Hecho | `/admin/locations` y la obligatoriedad (RF-019) | `test_catalogs_routes`, `test_ticket_location_required` |
| RF-117 | Configuración de grupos | Hecho | `/groups` | `test_groups_screens` |
| RF-118 | Configuración controlada de estados y transiciones | Hecho | `catalogs/flow.py`, `/admin/states`: nombre, descripción, tono y transiciones; el orden queda fijo | `test_states_admin`, `test_state_tones` |
| RF-119 | Configuración de SLA | Hecho | `/admin/sla`, con el interruptor general del SLA | `test_sla_switch`, `test_sla_policies_routes` |
| RF-120 | Configuración de cierre y reapertura | Hecho | «Cierre y reapertura» (`/admin/settings/cierre`) | `test_settings_screens` |
| RF-121 | Configuración de notificaciones | Hecho | `/admin/notifications` | `test_notification_settings` |
| RF-122 | Configuración de archivos | Hecho | «Archivos»: tamaño y cantidad; los tipos permitidos son fijos por seguridad | `test_settings_screens`, `test_ticket_create_uploads` |
| RF-123 | Configuración de retención | Hecho | `/admin/settings/retencion`, con la vista previa «Qué pasaría hoy» | `test_retention`, `test_settings_screens` |
| RF-124 | Inicialización administrativa | Hecho | `create-admin` (`cli/setup.py`, `users/service.py`: `create_initial_administrator`) | `test_cli`, `test_users_service` |
| RF-125 | Credenciales iniciales | Hecho | no hay credenciales por defecto: la contraseña la elige quien instala | `test_cli` |
| RF-126 | Configuración inicial | Hecho | `seed-roles`, `seed-catalogs` y los valores por defecto de `settings.py` | `test_migrations`, `test_cli` |

### Operación

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RF-127 | Generación manual de respaldo | Hecho | `backups/`, comandos `backup-create`, `backup-verify` y `backup-list` | `test_backups` |
| RF-128 | Restauración controlada | Hecho | `backup-restore`, en una sola transacción | `test_restore` |
| RF-129 | Registro de errores | Hecho | `logging_config.py`, `errors.py`: un log por proceso con rotación | `test_logging`, `test_database_limits` |
| RF-130 | Indicadores de estado | Hecho | `/health` público y «Estado del sistema» (`system/status.py`) para el Administrador | `test_system`, `test_system_status` |

## 6. Requisitos no funcionales

### Rendimiento y disponibilidad

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-001 | Tiempo de respuesta | Hecho | medido al cerrar `v1.0.0` con 20 088 tickets: mediana de 61 ms, p95 de 296 ms y como mucho 23 consultas por pantalla (`docs/14`); con varias personas a la vez, `docs/10`, 135.1 | `test_pages_smoke`, `test_request_cost` |
| RNF-002 | Eficiencia de consultas | Hecho | un número fijo de consultas por pantalla, con presupuesto por pantalla | `test_pages_smoke`, `test_request_cost` |
| RNF-003 | Concurrencia inicial | Hecho | 25 personas a la vez sin errores; con 100, esperas más largas y sin caídas | `test_database_limits`, `test_ticket_state_transitions` |
| RNF-004 | Preparación para crecimiento | Hecho | paginación y totales en PostgreSQL, índices medidos y exportaciones con tope | `test_pages_smoke`, `test_exports` |
| RNF-005 | Disponibilidad del MVP | Hecho | uso local controlado: `/health` y esperas con la base siempre acotadas | `test_app`, `test_database_limits` |
| RNF-006 | Tolerancia ante errores no críticos | Hecho | tiempos máximos por consulta, bloqueo y transacción inactiva (`database.py`) | `test_database_limits` |
| RNF-007 | Fallos de componentes internos | Hecho | una base saturada o caída responde 503 sin detalles técnicos (`errors.py`) | `test_database_limits`, `test_error_pages` |

### Seguridad

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-008 | Autenticación segura | Hecho | Argon2id, bloqueo por intentos fallidos y verificación de relleno | `test_passwords`, `test_login_hardening`, `test_auth` |
| RNF-009 | Política de contraseñas | Hecho | `security/password_policy.py`: 12 caracteres como mínimo, sin reglas de composición | `test_password_policy` |
| RNF-010 | Control de acceso basado en roles | Hecho | cuatro roles estructurales (`models/role.py`) | `test_authorization`, `test_route_authorization` |
| RNF-011 | Autorización en backend | Hecho | decorador de rol en cada ruta y política dentro del servicio; un test recorre todas las rutas | `test_route_protection`, `test_route_authorization` |
| RNF-012 | Principio de mínimo privilegio | Hecho | cada rol solo con los permisos de `docs/03`; una prueba compara la matriz con las políticas y otra exige que cada ruta declare sus roles | `test_authorization`, `test_route_authorization`, `test_permission_matrix`, `test_route_roles` |
| RNF-013 | Gestión segura de sesiones | Hecho | cookie `HttpOnly` y `SameSite=Lax`, `__Host-` por HTTPS, y sesión atada a la IP de la conexión y al navegador (sin confiar en `X-Forwarded-For`); el token CSRF vale lo que la sesión | `test_session_limits`, `test_session_fingerprint`, `test_csrf_lifetime`, `test_startup_safety` |
| RNF-014 | Invalidación de sesiones después de cambios de credenciales | Hecho | `token_version`: cambiar contraseña, rol o estado cierra las sesiones | `test_credentials`, `test_session_limits`, `test_users_manage_service` |
| RNF-015 | Limitación de intentos de autenticación | Hecho | `auth/events.py`, bloqueo por cuenta y límite por equipo | `test_auth_events`, `test_login_hardening` |
| RNF-016 | Protección frente a exposición de información sensible | Hecho | páginas de error sin detalles, errores de SQL sin sus valores, y ninguna contraseña en los argumentos de `pg_dump` | `test_error_pages`, `test_database_limits`, `test_backups` |
| RNF-017 | Protección de información | Hecho | toda lectura pasa por una consulta con visibilidad; descargas autenticadas y `no-store` | `test_security_headers`, `test_ticket_attachments` |
| RNF-018 | Privacidad por diseño | Hecho | mínima visibilidad: el Solicitante no ve SLA, grupos ni notas, y los avisos no copian el contenido | `test_notification_events`, `test_dashboard_requester` |
| RNF-019 | Separación de información pública e interna | Hecho | `visible_history_condition` y `visible_comments_condition` | `test_ticket_history_visibility`, `test_ticket_comments` |
| RNF-020 | Visibilidad según permisos | **Acotado** | los Solicitantes ven solo sus tickets y el personal tiene acceso global. **La restricción adicional que podría configurar el Administrador no existe (decisión 1)** | `test_tickets_list_service`, `test_ticket_policies` |
| RNF-021 | Protección de archivos adjuntos | Hecho | lista blanca con firma de bytes, nombre interno UUID, ruta confinada, `nosniff` y `sandbox` | `test_ticket_attachments`, `test_security_headers` |
| RNF-022 | Registro de eventos relevantes | Hecho | `auth/events.py`: cada intento de entrar y cada salida | `test_auth_events` |
| RNF-023 | Integridad del historial | Hecho | el historial y la auditoría solo se añaden: el ORM rechaza modificarlos o borrarlos | `test_data_integrity`, `test_ticket_history`, `test_audit` |
| RNF-024 | Auditoría administrativa | Hecho | `audit/`: quién, cuándo, qué cambió y por qué | `test_audit`, `test_audit_screen` |
| RNF-025 | Acceso restringido a auditoría | Hecho | `/admin/audit` solo para el Administrador, con la autorización dos veces | `test_audit_screen` |

### Concurrencia y consistencia

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-026 | Operaciones concurrentes | Hecho | se bloquea la fila del ticket antes de operar y se comprueba `tickets.version` | `test_ticket_state_transitions`, `test_ticket_assignment`, `test_ticket_requesters` |
| RNF-027 | Consistencia de datos | Hecho | claves foráneas `RESTRICT`, `CHECK` y únicos parciales en la base | `test_data_integrity`, `test_ticket_model` |
| RNF-028 | Control de edición concurrente | Hecho | bloqueo temporal de edición, y la versión como barrera final | `test_ticket_edit_lock`, `test_ticket_lock_revoke` |
| RNF-029 | Indicador visual de edición | Hecho | aviso «X está editando este ticket» en el detalle y en la edición | `test_ticket_edit_lock` |

### Errores, logs y monitoreo

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-030 | Manejo controlado de errores | Hecho | `errors.py`: una página de WorkDesk para cualquier código HTTP | `test_error_pages` |
| RNF-031 | Mensajes comprensibles | Hecho | mensajes en español, sin términos técnicos | `test_error_pages` |
| RNF-032 | Registro de excepciones | Hecho | Flask escribe la traza de una excepción no controlada en el log de la aplicación y la pantalla no dice nada técnico; una prueba provoca el error y lee el archivo | `test_log_context`, `test_error_pages` |
| RNF-033 | Errores críticos | Hecho | 503 con `Retry-After`; la página de error no consulta la base | `test_database_limits`, `test_error_pages` |
| RNF-034 | Logging técnico | Hecho | `logging_config.py`: `RotatingFileHandler`, nivel configurable | `test_logging` |
| RNF-035 | Contexto de logs | Hecho | cada línea lleva `req=` (un identificador generado al empezar la petición) y `user=` (el número de la cuenta, leído de la sesión sin consultar la base); sin nombres ni correos. Una prueba comprueba además que ninguna contraseña, cookie ni token llega al archivo | `test_log_context` |
| RNF-036 | Rotación y retención de logs | Hecho | un archivo por proceso, 5 MB y 5 copias (`LOG_MAX_BYTES`, `LOG_BACKUP_COUNT`) | `test_logging` |
| RNF-037 | Health check | Hecho | `/health` y «Estado del sistema» | `test_app`, `test_system`, `test_system_status` |

### Respaldos y retención

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-038 | Respaldo de información | Hecho | paquete `.zip` con volcado, adjuntos, manifiesto y firma (`backups/`) | `test_backups` |
| RNF-039 | Respaldo manual | Hecho | comando `backup-create` | `test_backups`, `test_cli` |
| RNF-040 | Integridad del respaldo | Hecho | huella SHA-256 de cada archivo y firma HMAC del manifiesto; `backup-verify` | `test_backups` |
| RNF-041 | Restauración | Hecho | `backup-restore`, probada con un respaldo real | `test_restore` |
| RNF-042 | Control de restauración | Hecho | pide escribir el nombre de la base, rechaza otras conexiones y hace un respaldo previo | `test_restore` |
| RNF-043 | Protección de respaldos | Hecho | el paquete es `0600` y no puede quedar dentro de `static` | `test_backups`, `test_startup_safety` |
| RNF-044 | Políticas de retención | Hecho | cuatro políticas, todas apagadas al inicio | `test_retention` |
| RNF-045 | Configuración administrativa de retención | Hecho | `/admin/settings/retencion`, con auditoría de cada cambio | `test_retention`, `test_settings_screens` |
| RNF-046 | Acciones de retención | **Acotado** | se eliminan notificaciones leídas, accesos, archivos de adjuntos eliminados y respaldos. **«Archivar» queda para después del MVP** (RF-111) | `test_retention` |
| RNF-047 | Integridad durante la retención | Hecho | borra por tandas, cada política en su transacción; lo anunciado es lo borrado | `test_retention` |

### Usabilidad y accesibilidad

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-048 | Aplicación web | Hecho | renderizado en el servidor con Jinja2 | `test_pages_smoke` |
| RNF-049 | Diseño responsive | Hecho | cada pantalla a 375, 768 y 992 px sin desplazamiento lateral; tablas como tarjetas | `test_browser` |
| RNF-050 | Navegadores modernos | Hecho | probado en Edge; cada función nueva revisada para Chrome, Firefox y Safari | `test_browser` |
| RNF-051 | Facilidad de uso | Hecho | una acción por pantalla, estados vacíos con acción y avisos que dicen qué pasó | `test_browser`, `test_layout` |
| RNF-052 | Eficiencia para soporte | Hecho | autoasignación en un clic, acciones en la cabecera del ticket y reasignación masiva | `test_ticket_assignment`, `test_reassignment_screen` |
| RNF-053 | Consistencia de interfaz | Hecho | tokens `--wd-*`, componentes comunes y ruta de navegación en la administración | `test_frontend_conventions`, `test_layout` |
| RNF-054 | Retroalimentación de acciones | Hecho | avisos emergentes y «Guardando…» sin doble envío | `test_browser` |
| RNF-055 | Confirmaciones para acciones críticas | Hecho | pantallas de confirmación, en un modal con JavaScript | `test_confirm_modals`, `test_browser` |
| RNF-056 | Indicadores de carga | Hecho | progreso real de las subidas y botón «Guardando…» | `test_browser` |
| RNF-057 | Accesibilidad inicial | Hecho | auditoría de accesibilidad propia en cada pantalla con cada rol (desde `v1.1.0`, en los dos temas) | `test_browser`, `test_contrast`, `test_form_accessibility` |
| RNF-058 | Contraste | Hecho | contraste AA de cada texto, borde y foco | `test_contrast`, `test_browser` |
| RNF-059 | Navegación por teclado | Hecho | navegación por teclado y «Saltar al contenido» | `test_browser` |
| RNF-060 | Formularios accesibles | Hecho | etiqueta, ayuda y error asociados a cada campo (`aria-describedby`) | `test_form_accessibility` |
| RNF-061 | Foco visible | Hecho | anillo de foco sólido de 2 px | `test_browser` |
| RNF-062 | Mensajes accesibles | Hecho | errores junto al campo y avisos para lectores de pantalla | `test_form_accessibility`, `test_browser` |
| RNF-063 | Simplicidad para solicitantes | Hecho | el Solicitante tiene un dashboard y formularios simples, sin SLA ni grupos | `test_dashboard_requester`, `test_tickets_routes` |
| RNF-064 | Lenguaje comprensible | Hecho | etiquetas y mensajes en español claro («Atendido por», «Revisar resolución») | `test_dashboard_requester`, `test_notification_events` |
| RNF-065 | Ayuda contextual | Hecho | textos de ayuda en el formulario de creación y sugerencias de la base de conocimiento | `test_knowledge_suggestions`, `test_tickets_routes` |

### Mantenibilidad y calidad

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-066 | Arquitectura modular | Hecho | monolito modular: un paquete y un blueprint por área (`docs/10`) | — |
| RNF-067 | Separación de responsabilidades | Hecho | rutas finas, reglas en servicios (`tickets/lifecycle.py`) y consultas aparte (`tickets/queries.py`) | — |
| RNF-068 | Código mantenible | Hecho | Ruff con límite de complejidad 12 (`ruff.toml`) | — |
| RNF-069 | Configuración externa al código | Hecho | `.env.example` y `settings.py`; los parámetros se editan desde la web | `test_settings`, `test_docs_coherence` |
| RNF-070 | Git | Hecho | `main` estable, una rama y un Pull Request por entrega (96 hasta `v1.0.0`) | — |
| RNF-071 | Versionado del producto | Hecho | etiquetas `v0.1.0` a `v1.0.0`, una por fase | — |
| RNF-072 | Registro de cambios | Hecho | `docs/14` (por entrega), `docs/12` (por fase) y las etiquetas de Git | `test_docs_coherence` |
| RNF-073 | Convenciones de desarrollo | Hecho | `ruff.toml` (con su límite de complejidad), las convenciones de `docs/10` (secciones 39 y 125) y guardianes de convenciones | `test_frontend_conventions` |
| RNF-074 | Pruebas automatizadas | Hecho | pytest, con `pytest-xdist` y marcadores por área | `test_suite_infrastructure` |
| RNF-075 | Pruebas reproducibles | Hecho | `workdesk_test` protegida, un esquema por proceso y `-n 6` | `test_suite_infrastructure` |
| RNF-076 | Cobertura de funcionalidades críticas | Hecho | siete redes de seguridad que no dependen de recordar nada | `test_route_protection`, `test_route_authorization`, `test_pages_smoke`, `test_migrations`, `test_docs_coherence`, `test_data_integrity`, `test_browser` |
| RNF-077 | Validación final del MVP | Hecho | el ciclo completo se prueba en `test_browser` y en el seed de demostración, y se recorrió en dos instalaciones limpias reales con el script scripts/check_main_flow.py (crear, asignar, iniciar, resolver y confirmar): en la entrega 6 y, en el cierre, con el README definitivo, en un clon nuevo de GitHub, donde además pasaron el planificador, un respaldo verificado y la suite completa | `test_browser`, `test_seed_demo_tickets_lifecycle` |

### Idioma y localización

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-078 | Idioma inicial | Hecho | interfaz y mensajes en español | `test_formatting` |
| RNF-079 | Preparación multidioma | **Acotado** | los textos están en las plantillas, sin catálogo de traducción; el propio requisito no exige internacionalización (decisión 6) | — |
| RNF-080 | Localización chilena | Hecho | `APP_TIMEZONE` (Santiago), `dd-mm-aaaa hh:mm`, `tzdata` | `test_formatting` |

### Parametrización

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-081 | Parametrización de elementos del dominio | Hecho | catálogos y parámetros editables desde la administración | `test_catalogs_routes`, `test_settings_screens` |
| RNF-082 | Límites de parametrización | Hecho | nivel de prioridad fijo, transiciones esenciales, `Sin clasificar` y un máximo para cada parámetro | `test_states_admin`, `test_settings`, `test_catalogs_service` |
| RNF-083 | Auditoría de configuraciones | Hecho | `CONFIGURACION_MODIFICADA`, `CATALOGO_*` y `ESTADO_MODIFICADO` en la auditoría | `test_configuration`, `test_catalogs_service` |

### Entorno y tecnología

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-084 | Ejecución local | Hecho | sin servicios externos: todo corre en el equipo o la intranet | `test_security_headers` |
| RNF-085 | Funcionamiento sin Internet | Hecho | Bootstrap e iconos servidos localmente (`static/vendor/`) y política de contenido `default-src 'self'` | `test_security_headers`, `test_browser` |
| RNF-086 | Separación de entornos | Hecho | `APP_ENV`, bases `workdesk_dev` y `workdesk_test` separadas y protegidas | `test_suite_infrastructure`, `test_startup_safety` |
| RNF-087 | Instalación documentada | Hecho | el README se siguió paso a paso en dos instalaciones limpias reales (clon de GitHub, entorno nuevo, base nueva): la de la entrega 6 dejó tres correcciones; la del cierre, con el README definitivo y la guía completa de `docs/16_instalacion_y_operacion.md`, funcionó sin cambios. Una prueba impide enlaces rotos en el README y en las guías | `test_docs_coherence`, `test_migrations` |
| RNF-088 | Stack base | Hecho | Python, Flask, PostgreSQL, SQLAlchemy y Alembic (`requirements.txt`) | `test_migrations` |
| RNF-089 | Tecnologías adicionales | Hecho | una sola dependencia adicional, aprobada: `openpyxl` | `test_exports` |
| RNF-090 | Frontend | Hecho | HTML renderizado en el servidor, CSS propio sobre Bootstrap y JavaScript en módulos | `test_frontend_conventions`, `test_browser` |
| RNF-091 | Base de datos | Hecho | PostgreSQL con 30 migraciones de Alembic | `test_migrations` |
| RNF-092 | Almacenamiento de archivos | Hecho | `UPLOADS_DIR`, fuera de `static` | `test_ticket_attachments`, `test_startup_safety` |
| RNF-093 | Notificaciones internas | Hecho | `notifications/`: centro de notificaciones y campana | `test_notifications`, `test_notification_events` |
| RNF-094 | Independencia de correo | Hecho | no hay correo: ninguna dependencia ni configuración lo usa (P1, `docs/13`) | — |
| RNF-095 | Notificaciones en tiempo real | Hecho | consulta periódica cada 30 s (`notifications.js`); sin WebSockets | `test_notifications_routes`, `test_browser` |
| RNF-096 | Evolución modular | Hecho | un paquete por área, así que un módulo nuevo no toca los existentes | — |
| RNF-097 | Preparación para multiempresa | **Fuera del MVP** | el propio requisito deja la implementación multiempresa fuera del MVP; no se hizo trabajo específico de preparación | — |
| RNF-098 | Comunicaciones internas | Hecho | las notificaciones son internas, también después del MVP (P1) | `test_notification_events`, `test_notification_settings` |

### Datos de demostración y privacidad

| Id | Requisito | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| RNF-099 | Datos ficticios | Hecho | personas ficticias con correos `@workdesk.local` (`seeds/demo.py`) | `test_seed_demo` |
| RNF-100 | Datos de demostración | Hecho | `seed-demo`, `seed-demo-tickets` (108 tickets), `seed-demo-articles`, `seed-demo-notifications` y, desde `v1.2.0`, `seed-demo-assets` y, desde `v2.0.0`, `seed-demo-projects` | `test_seed_demo`, `test_seed_demo_assets`, `test_seed_demo_projects`, `test_seed_demo_tickets_load`, `test_seed_demo_notifications` |
| RNF-101 | Privacidad | Hecho | privacidad desde el diseño: ver RNF-016 a RNF-019 | `test_notification_events`, `test_ticket_history_visibility` |
| RNF-102 | Cumplimiento específico | **Fuera del MVP** | el propio requisito no exige certificaciones ni normativas específicas | — |

## 7. Casos de uso

La columna «Dónde» dice la pantalla o el comando y los requisitos funcionales que reúne el caso de uso (`07_casos_de_uso.md`, sección 33); sus pruebas son las de esos requisitos (como mucho cuatro módulos).

| Id | Caso de uso | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| CU-001 | Iniciar sesión | Hecho | `/login`. Requisitos: RF-001, RF-003, RF-004 | `test_auth`, `test_login_hardening`, `test_auth_events`, `test_session_limits` |
| CU-002 | Cerrar sesión | Hecho | `POST /logout`. Requisitos: RF-002, RF-003 | `test_auth`, `test_session_limits`, `test_settings_screens` |
| CU-003 | Gestionar expiración e invalidación de sesión | Hecho | `auth/session.py` (expiración) y `token_version` (invalidación). Requisitos: RF-003 | `test_session_limits`, `test_settings_screens` |
| CU-004 | Gestionar usuarios | Hecho | `/users`. Requisitos: RF-005 a RF-007 | `test_users_service`, `test_users_routes`, `test_users_manage_service`, `test_users_manage_routes` |
| CU-005 | Gestionar grupos | Hecho | `/groups`. Requisitos: RF-008, RF-009, RF-117 | `test_groups_service`, `test_groups_screens` |
| CU-006 | Gestionar categorías | Hecho | `/admin/categories`. Requisitos: RF-020, RF-021, RF-114 | `test_catalogs_routes`, `test_catalogs_service`, `test_tickets_service` |
| CU-007 | Gestionar ubicaciones | Hecho | `/admin/locations`. Requisitos: RF-018, RF-019, RF-116 | `test_catalogs_routes`, `test_catalogs_service`, `test_ticket_location_required` |
| CU-008 | Crear ticket | Hecho | `/tickets/new`. Requisitos: RF-012 a RF-022 | `test_tickets_routes`, `test_tickets_service`, `test_ticket_requesters`, `test_ticket_model` |
| CU-009 | Consultar y gestionar un ticket | Hecho | `/tickets/<n>`. Requisitos: RF-017, RF-042 | `test_ticket_model`, `test_tickets_service`, `test_ticket_state_transitions` |
| CU-010 | Gestionar solicitantes de un ticket | Hecho | `/tickets/<n>/requesters`. Requisitos: RF-013 a RF-016 | `test_tickets_routes`, `test_tickets_service`, `test_ticket_requesters`, `test_ticket_model` |
| CU-011 | Establecer o modificar prioridad | **Acotado** | `/tickets/<n>/priority`. Requisitos: RF-023 a RF-027. Acotado por RF-026 | `test_catalogs_service`, `test_tickets_service`, `test_tickets_routes`, `test_tickets_edit_service` |
| CU-012 | Asignar técnicos a un ticket | Hecho | `/tickets/<n>/assignment`. Requisitos: RF-028 a RF-032 | `test_ticket_assignment`, `test_ticket_policies` |
| CU-013 | Consultar carga de trabajo | **Acotado** | `/workload`. Requisitos: RF-036 a RF-038. Acotado por RF-037 | `test_workload_queries`, `test_workload_screen`, `test_inactive_tickets` |
| CU-014 | Realizar reasignación masiva | Hecho | `/reassign`. Requisitos: RF-034, RF-035 | `test_ticket_reassignment`, `test_reassignment_screen` |
| CU-015 | Escalar ticket manualmente | Hecho | `/tickets/<n>/escalate`. Requisitos: RF-039, RF-040 | `test_ticket_assignment`, `test_ticket_history` |
| CU-016 | Cambiar estado de un ticket | Hecho | `/tickets/<n>/status/<acción>`. Requisitos: RF-041, RF-042 | `test_catalogs_service`, `test_states_admin`, `test_ticket_state_transitions` |
| CU-017 | Poner ticket en espera | Hecho | `/tickets/<n>/status/hold`. Requisitos: RF-043 a RF-045 | `test_ticket_state_transitions`, `test_sla_periods`, `test_wait_reasons` |
| CU-018 | Marcar ticket como Resuelto | Hecho | `/tickets/<n>/status/resolve`. Requisitos: RF-046 a RF-048, RF-052, RF-053 | `test_ticket_resolve_and_close`, `test_scheduler`, `test_settings_screens` |
| CU-019 | Cerrar ticket directamente | Hecho | `/tickets/<n>/status/close`. Requisitos: RF-049, RF-054 | `test_ticket_resolve_and_close` |
| CU-020 | Confirmar resolución | Hecho | `/tickets/<n>/status/confirm`. Requisitos: RF-050 | `test_ticket_confirmation_and_rejection` |
| CU-021 | Cerrar automáticamente un ticket Resuelto | Hecho | `run-scheduler` (cierre automático). Requisitos: RF-052, RF-053 | `test_scheduler`, `test_settings_screens` |
| CU-022 | Rechazar resolución y reabrir ticket | Hecho | `/tickets/<n>/status/reject`. Requisitos: RF-051, RF-055 a RF-059 | `test_ticket_confirmation_and_rejection`, `test_ticket_reopen`, `test_ticket_policies`, `test_notification_events` |
| CU-023 | Reabrir ticket cerrado | Hecho | `/tickets/<n>/status/reopen`. Requisitos: RF-055 a RF-060 | `test_ticket_reopen`, `test_ticket_policies`, `test_notification_events`, `test_settings_screens` |
| CU-024 | Gestionar tickets duplicados y relacionados | Hecho | `/tickets/<n>/relations` y `/tickets/<n>/duplicate`. Requisitos: RF-061 a RF-065 | `test_duplicate_warning`, `test_ticket_relations_service`, `test_ticket_duplicates`, `test_ticket_relations_screens`, `test_ticket_history` |
| CU-025 | Agregar comentario público | Hecho | `POST /tickets/<n>/comments`. Requisitos: RF-066, RF-067 | `test_ticket_comments` |
| CU-026 | Registrar nota interna | Hecho | `POST /tickets/<n>/comments` (nota interna). Requisitos: RF-069 a RF-071 | `test_ticket_comments`, `test_ticket_history_visibility`, `test_ticket_history` |
| CU-027 | Agregar comentario posterior a reapertura | Hecho | `POST /tickets/<n>/comments` tras reabrir. Requisitos: RF-057, RF-068 | `test_ticket_reopen`, `test_ticket_policies`, `test_ticket_comments` |
| CU-028 | Adjuntar archivo | Hecho | `POST /tickets/<n>/attachments`. Requisitos: RF-072 a RF-075 | `test_ticket_attachments`, `test_ticket_create_uploads`, `test_ticket_files`, `test_settings_screens` |
| CU-029 | Consultar o descargar archivo | Hecho | `/tickets/<n>/attachments/<id>/download` y `/preview`. Requisitos: RF-076 | `test_ticket_attachments`, `test_ticket_files` |
| CU-030 | Calcular y consultar SLA | Hecho | `/admin/sla`, tarjeta «SLA» del detalle y `run-scheduler`. Requisitos: RF-077 a RF-082 | `test_sla_policies`, `test_sla_policy_forms`, `test_sla_policies_routes`, `test_sla_periods` |
| CU-031 | Gestionar excepción de SLA | **Fuera del MVP** | no existe; la excepción de SLA queda para EVO-33 (decisión 5). Requisitos: RF-083 | `test_sla_policies`, `test_sla_switch`, `test_work_calendar` |
| CU-032 | Gestionar notificaciones internas | Hecho | `/notifications` y `/admin/notifications`. Requisitos: RF-084 a RF-087 | `test_notification_events`, `test_notifications`, `test_notifications_routes`, `test_notification_settings` |
| CU-033 | Buscar y filtrar tickets | **Acotado** | `/tickets`. Requisitos: RF-088 a RF-092. Acotado por RF-089 | `test_tickets_list_service`, `test_tickets_assignment_filters`, `test_exports`, `test_sla_indicators_ui` |
| CU-034 | Consultar dashboard | Hecho | `/dashboard`. Requisitos: RF-093 a RF-097 | `test_dashboard_requester`, `test_dashboard_staff` |
| CU-035 | Generar y exportar reportes | Hecho | `/reports` y las exportaciones. Requisitos: RF-098 a RF-101 | `test_report_queries`, `test_report_screen`, `test_exports` |
| CU-036 | Gestionar artículo de conocimiento | Hecho | `/knowledge/manage` y el editor. Requisitos: RF-102, RF-103 | `test_knowledge_model`, `test_knowledge_screens` |
| CU-037 | Vincular solución con conocimiento | Hecho | `/tickets/<n>/knowledge`. Requisitos: RF-104, RF-105 | `test_ticket_knowledge` |
| CU-038 | Consultar historial de ticket | Hecho | pestaña Historial del ticket. Requisitos: RF-106, RF-107 | `test_ticket_history`, `test_audit_screen` |
| CU-039 | Consultar auditoría administrativa | Hecho | `/admin/audit`. Requisitos: RF-108, RF-109 | `test_audit`, `test_audit_screen` |
| CU-040 | Configurar política de retención | **Acotado** | `/admin/settings/retencion`. Requisitos: RF-110 a RF-112, RF-123. Acotado por RF-111 | `test_retention`, `test_settings_screens` |
| CU-041 | Ejecutar política de retención | **Acotado** | `run-scheduler` (retención). Requisitos: RF-110 a RF-112. Acotado por RF-111 | `test_retention` |
| CU-042 | Administrar configuración del sistema | Hecho | `/admin` y `/admin/settings/<grupo>`. Requisitos: RF-113 a RF-123 | `test_layout`, `test_settings_screens`, `test_catalogs_routes`, `test_catalogs_service` |
| CU-043 | Configurar políticas de cierre y reapertura | Hecho | `/admin/settings/cierre`. Requisitos: RF-053, RF-056, RF-060, RF-120 | `test_settings_screens`, `test_scheduler`, `test_ticket_resolution_rules` |
| CU-044 | Inicializar WorkDesk | Hecho | `create-admin`, `seed-roles`, `seed-catalogs`. Requisitos: RF-124 a RF-126 | `test_cli`, `test_users_service`, `test_migrations` |
| CU-045 | Generar respaldo | Hecho | `backup-create`. Requisitos: RF-127 | `test_backups` |
| CU-046 | Restaurar respaldo | Hecho | `backup-restore`. Requisitos: RF-128 | `test_restore` |
| CU-047 | Registrar y gestionar error interno | Hecho | `errors.py` y el log (`logging_config.py`). Requisitos: RF-129 | `test_logging`, `test_database_limits` |
| CU-048 | Consultar estado del sistema | Hecho | `/admin/system` y `/health`. Requisitos: RF-130 | `test_system`, `test_system_status` |
| CU-049 | Editar ticket con control de concurrencia | Hecho | `/tickets/<n>/edit` con el bloqueo de edición. Requisitos: RF-017, RF-022, RF-025 | `test_ticket_model`, `test_tickets_service`, `test_tickets_edit_service`, `test_tickets_edit_routes` |

## 8. Pantallas

| Id | Pantalla | Estado | Dónde está y notas | Pruebas |
| --- | --- | --- | --- | --- |
| UI-001 | Login | Hecho | `/login`, `auth/login.html`: dos columnas desde 992 px | `test_auth`, `test_browser` |
| UI-002 | Dashboard | Hecho | `/dashboard`: `main/dashboard_requester.html` y `main/dashboard_staff.html` | `test_dashboard_requester`, `test_dashboard_staff` |
| UI-003 | Listado de tickets | Hecho | `/tickets`: tabla en escritorio y tarjetas en el móvil | `test_tickets_list_routes`, `test_tickets_list_service` |
| UI-004 | Crear ticket | Hecho | `/tickets/new`, con adjuntos, posibles duplicados y sugerencias | `test_tickets_routes`, `test_ticket_create_uploads`, `test_duplicate_warning` |
| UI-005 | Detalle y gestión de ticket | Hecho | `/tickets/<n>`: pestañas Conversación, Archivos e Historial | `test_ticket_files`, `test_ticket_history`, `test_browser` |
| UI-005A | Resuelto pendiente de validación | Hecho | aviso de revisión en el detalle, solo para quien puede confirmar o rechazar | `test_ticket_resolution_screens`, `test_browser` |
| UI-006 | Carga de trabajo | Hecho | `/workload` | `test_workload_screen` |
| UI-007 | Reasignación masiva | Hecho | `/reassign`, `/reassign/review` y `/reassign/confirm` | `test_reassignment_screen` |
| UI-008 | Centro de notificaciones | Hecho | `/notifications` y la campana | `test_notifications_routes`, `test_browser` |
| UI-009 | Base de conocimiento | Hecho | `/knowledge`: buscador, categorías, destacados y recientes | `test_knowledge_screens` |
| UI-010 | Detalle de artículo | Hecho | `/knowledge/<id>` | `test_knowledge_screens` |
| UI-011 | Editor de artículo | Hecho | `/knowledge/new` y `/knowledge/<id>/edit` | `test_knowledge_screens` |
| UI-012 | Reportes | Hecho | `/reports`, con los gráficos dibujados en el servidor | `test_report_screen` |
| UI-013 | Mi cuenta | Hecho | `/account` | `test_account_profile` |
| UI-014 | Administración | Hecho | `/admin` (hub de administración) | `test_layout` |
| UI-015 | Gestión de usuarios | Hecho | `/users` | `test_users_routes` |
| UI-016 | Crear / editar usuario | Hecho | `/users/new` y `/users/<id>/edit` | `test_users_routes`, `test_users_manage_routes` |
| UI-017 | Grupos | Hecho | `/groups` y `/groups/<id>` | `test_groups_screens` |
| UI-018 | Categorías | Hecho | `/admin/categories` | `test_catalogs_routes` |
| UI-019 | Prioridades | Hecho | `/admin/priorities`; nivel y tono fijos, solo se edita el nombre y la descripción | `test_catalogs_routes` |
| UI-020 | Ubicaciones | Hecho | `/admin/locations` | `test_catalogs_routes` |
| UI-021 | Estados y transiciones | Hecho | `/admin/states`: estados y transiciones en una pantalla | `test_states_admin`, `test_state_tones` |
| UI-022 | Configuración de SLA | Hecho | `/admin/sla` y `/admin/sla/calendar` | `test_sla_policies_routes`, `test_work_calendar_routes` |
| UI-023 | Cierre y reapertura | Hecho | `/admin/settings/cierre` | `test_settings_screens` |
| UI-024 | Configuración de notificaciones | Hecho | `/admin/notifications` | `test_notification_settings` |
| UI-025 | Configuración de archivos | Hecho | `/admin/settings/archivos` | `test_settings_screens` |
| UI-026 | Retención | Hecho | `/admin/settings/retencion` | `test_retention` |
| UI-027 | Auditoría | Hecho | `/admin/audit`: tres pestañas, filtros y exportación | `test_audit_screen` |
| UI-028 | Respaldos y restauración | Hecho | `/admin/backups`: respaldos, restos de operaciones interrumpidas y comandos | `test_system_status` |
| UI-029 | Estado del sistema | Hecho | `/admin/system` | `test_system_status` |

## 9. Cómo se mantiene

`tests/test_docs_coherence.py` comprueba esta matriz, igual que ya comprueba las variables de entorno, los comandos y las rutas:

- cada RF, RNF, CU y UI definido en `04`, `05`, `07` y `11` tiene su fila, y no hay filas de identificadores que no existan;
- el estado de cada fila es uno de los cuatro de la sección 2;
- cada módulo de `tests/` y cada archivo de `src/workdesk/` que se cita existe;
- la tabla del resumen es la cuenta real de las filas;
- desde que la versión del código (`src/workdesk/version.py`) es la 1.0.0, ninguna fila queda «Pendiente de v1.0.0».

Si una prueba falla, no se arregla la prueba: se actualiza la fila (o se corrige el requisito). Un requisito nuevo en `04`, `05`, `07` o `11` obliga a decidir su estado aquí.
