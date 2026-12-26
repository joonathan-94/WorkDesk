# 12_roadmap.md

# WorkDesk — Roadmap de implementación

**Versión:** 1.3  
**Estado:** ACTUALIZADO — `v0.1.0` a `v1.0.0` implementados, integrados en `main` y etiquetados: el MVP está terminado y lo siguiente es la evolución posterior (sección 32)  
**Proyecto:** WorkDesk  
**Horizonte objetivo del MVP:** máximo 3 meses  
**Modalidad inicial:** desarrollo local, sin despliegue externo  
**Objetivo principal:** equilibrar aprendizaje técnico con la entrega de un MVP profesional y presentable para portafolio  

---

## 1. Propósito del roadmap

Este documento define el orden recomendado para implementar WorkDesk una vez finalizada la documentación inicial del proyecto.

Su objetivo es transformar las decisiones funcionales, de arquitectura, datos y diseño ya aprobadas en un plan de ejecución claro, incremental y verificable.

El roadmap debe servir para:

- evitar comenzar módulos sin sus dependencias;
- dividir el proyecto en entregas alcanzables;
- mantener control de alcance;
- facilitar aprendizaje progresivo;
- versionar el proyecto desde el inicio;
- establecer criterios objetivos para decidir cuándo una fase está terminada;
- llegar a un MVP funcional y profesional sin intentar implementar simultáneamente todo el sistema.

Este roadmap no reemplaza los documentos anteriores. La implementación de cada fase debe respetar las definiciones aprobadas en requisitos, reglas de negocio, casos de uso, flujo de tickets, modelo de datos, arquitectura y diseño de pantallas.

## 1.1. Estado actual de ejecución

La primera versión técnica del proyecto está implementada, validada e integrada en `main` mediante el Pull Request #1 (rama `feature/flask-foundation`). Posteriormente se integraron la documentación de contexto (PR #2) y la identidad visual oficial con su integración inicial en el Login (PR #3, rama `feature/branding-login`).

El alcance ejecutado para `v0.1.0` incluye la fundación Flask, PostgreSQL, migraciones, configuración por entorno, manejo de errores, health check, logging, pruebas automatizadas y una base técnica de autenticación adelantada respecto de la planificación inicial.

La validación actual incluye:

```text
✓ Ruff sin errores
✓ 20 tests automatizados aprobados
✓ modelos y migraciones sincronizados
✓ PostgreSQL de desarrollo operativo
✓ PostgreSQL de testing aislado
✓ rutas y comandos CLI verificados
✓ revisión técnica final completada
```

`v0.1.0` está etiquetado. Antes de comenzar `v0.2.0` se sincronizó la documentación con las decisiones consolidadas (prioridad y SLA, grupos, contraseñas, sesiones, auditoría mínima, rutas y Bootstrap, PR #4). `v0.2.0` se completó después, mediante entregas incrementales (PR #5 a #13); ver la fase 2. `v0.3.0` (núcleo de tickets, PR #14 a #20) y `v0.4.0` (asignación, colaboración y ciclo de vida, PR #23 a #35) siguieron el mismo camino; ver las fases 3 y 4, y lo mismo vale para `v0.5.0` a `v0.9.0` (fases 5 a 9, PR #36 a #86). Las nueve versiones están etiquetadas; la fase 10 (`v1.0.0`) está en curso.

---

# 2. Contexto de ejecución

El proyecto será desarrollado inicialmente por una sola persona, con un objetivo doble:

1. aprender y consolidar conocimientos de desarrollo web;
2. construir un producto funcional y profesional para portafolio.

El nivel técnico inicial es principalmente básico en desarrollo web y Python, con una base intermedia en SQL.

La disponibilidad estimada es de aproximadamente:

```text
3–4 horas de trabajo por día
```

Como no se definió un número exacto de días semanales, este roadmap utiliza como referencia:

```text
5 días por semana
≈ 15–20 horas semanales
```

Esta cifra es una **base de planificación**, no una obligación. Si temporalmente existe mayor disponibilidad, puede adelantarse trabajo sin alterar el orden de dependencias.

El horizonte máximo deseado para el MVP es:

```text
12 semanas
```

La prioridad será cumplir hitos funcionales, no perseguir fechas a costa de calidad o comprensión.

---

# 3. Estrategia general

La estrategia elegida combina:

```text
desarrollo funcional por módulos
+
implementación vertical
+
versionado incremental
+
aprendizaje progresivo
```

Cada funcionalidad debe construirse de forma vertical siempre que sea posible:

```text
Modelo de datos
↓
Migración
↓
Backend
↓
Autorización
↓
Frontend
↓
Validación
↓
Prueba
↓
Refactor
↓
Commit
```

Esto permite que el proyecto permanezca utilizable durante su crecimiento y evita construir primero una gran cantidad de frontend desconectado o backend sin interfaz.

---

# 4. Principios de implementación

## 4.1. Una funcionalidad antes de la siguiente

No se debe comenzar simultáneamente con múltiples módulos complejos.

Ejemplo:

```text
Autenticación
→ completar
→ validar
→ versionar
→ avanzar a tickets
```

Se permiten pequeños ajustes transversales cuando una funcionalidad lo requiera, pero cada fase debe tener un objetivo principal.

## 4.2. Comprender antes de consolidar

Durante las primeras fases se priorizará avanzar de forma práctica, revisando y comprendiendo progresivamente el código incorporado al proyecto.

Flujo recomendado:

```text
1. Explicación conceptual
2. Diseño técnico
3. Implementación
4. Ejecución
5. Pruebas
6. Debugging
7. Refactor
8. Commit
```

La profundidad de estudio podrá aumentar a medida que avance el proyecto, procurando que cada módulo quede suficientemente comprendido antes de consolidarlo como parte estable de WorkDesk.


## 4.3. Evitar sobrearquitectura

WorkDesk debe respetar su arquitectura aprobada, pero no incorporar complejidad que el MVP no necesita.

Evitar inicialmente:

- microservicios;
- Redis;
- WebSockets;
- Elasticsearch;
- infraestructura cloud;
- múltiples entornos de despliegue;
- colas externas;
- integración con correo;
- sistemas distribuidos.

La prioridad será un **monolito modular local, mantenible y bien estructurado**.

## 4.4. Desarrollo local

El MVP será exclusivamente local.

No forma parte del alcance:

- hosting;
- cloud;
- dominio;
- CI/CD de despliegue;
- publicación pública;
- configuración de servidores externos.

Podrán utilizarse herramientas locales para desarrollo, pruebas y demostración.

---

# 5. Alcance recomendado del MVP

El MVP debe incluir las capacidades necesarias para demostrar el ciclo completo de WorkDesk sin intentar implementar todas las posibles evoluciones futuras.

## 5.1. Incluido en MVP

### Fundación

- estructura de proyecto;
- configuración;
- base de datos PostgreSQL;
- migraciones;
- logging;
- manejo básico de errores;
- datos iniciales.

### Usuarios y seguridad

- login por username;
- logout;
- sesiones;
- usuarios;
- roles;
- RBAC;
- protección de rutas;
- contraseñas seguras;
- control de visibilidad por rol.

### Tickets

- creación;
- listado;
- búsqueda;
- filtros;
- detalle;
- estados;
- prioridades;
- categorías;
- ubicaciones;
- solicitantes;
- técnicos;
- grupos;
- asignación múltiple;
- comentarios públicos;
- notas internas;
- adjuntos;
- historial;
- resolución;
- cierre;
- validación por solicitante;
- reapertura;
- relaciones esenciales cuando correspondan.

### SLA

- políticas por prioridad;
- primera respuesta opcional;
- resolución;
- umbral de aviso;
- calendario laboral;
- pausa en `En espera`;
- reanudación con tiempo restante;
- próximo a vencer;
- vencido;
- avisos internos;
- configuración administrativa básica.

### Notificaciones

- únicamente notificaciones internas;
- leído/no leído;
- navegación al recurso asociado.

### Dashboards

- Dashboard Solicitante;
- Dashboard Técnico/Supervisor;
- indicadores básicos;
- tickets prioritarios;
- actividad reciente.

### Carga de trabajo

- carga por técnico;
- carga por grupo;
- tickets sin asignar;
- acceso al listado filtrado;
- indicadores de criticidad y SLA.

### Base de conocimiento

- listado;
- categorías;
- búsqueda;
- artículo;
- creación/edición según permisos;
- publicación según permisos;
- visualización para Solicitante.

### Reportes

El MVP incluirá los reportes definidos para la primera versión, evitando construir un diseñador dinámico de reportes.

Como mínimo:

- tickets creados;
- tickets resueltos;
- tiempo medio de resolución;
- fuera de SLA;
- tickets por estado;
- tickets por categoría;
- tickets por prioridad;
- resumen por técnico;
- filtros principales;
- exportación básica si queda estable dentro del plazo.

### Administración

- usuarios;
- grupos;
- categorías;
- prioridades;
- ubicaciones;
- estados/transiciones según alcance definido;
- SLA;
- cierre/reapertura;
- configuración de notificaciones internas;
- configuración de archivos;
- retención básica;
- auditoría;
- estado del sistema.

### Calidad

- responsive;
- accesibilidad base;
- validaciones;
- manejo de estados vacíos;
- loading;
- errores;
- datos demo;
- README profesional;
- capturas del sistema;
- versionado Git.

---

# 6. Elementos recomendados para post-MVP

Para mantener el objetivo de tres meses, las siguientes capacidades deberán considerarse evoluciones posteriores salvo que el proyecto avance con suficiente margen.

## 6.1. Fuera del MVP prioritario

- despliegue en la nube (el despliegue en un servidor propio de la intranet sí es posible);
- modo oscuro;
- fotografías de perfil;
- diseñador avanzado de reportes;
- dashboards altamente configurables;
- sistema de favoritos de artículos;
- valoración de artículos;
- comentarios en artículos;
- WebSockets;
- actualizaciones en tiempo real;
- multi-tenant;
- facturación;
- API pública completa;
- automatizaciones avanzadas;
- reglas complejas de reasignación automática.

**Descartadas por decisión (`docs/13_evolucion_post_mvp.md`, principio P1):** notificaciones por correo, SMS, integraciones externas, recuperación automática de contraseña por correo y autenticación social. WorkDesk es una aplicación 100 % local o de intranet; la recuperación de contraseña seguirá siendo un restablecimiento hecho por el Administrador.

---

# 7. Backups y restauración

Para el MVP se recomienda:

```text
scripts/herramientas primero
```

antes que una interfaz administrativa completa.

La primera versión debe permitir respaldar:

- PostgreSQL;
- archivos adjuntos;
- manifiesto o información necesaria para restauración.

El mecanismo puede apoyarse en:

```text
pg_dump
+
copiado de uploads
+
manifest
```

La UI de backup/restore puede implementarse posteriormente si existe tiempo suficiente.

La prioridad del MVP es que el respaldo **funcione realmente**, no disponer primero de una pantalla visual que todavía no restaure correctamente.

---

# 8. Estrategia de pruebas

Aunque inicialmente se prefiera desarrollar primero y agregar pruebas posteriormente, no se recomienda postergar **todas** las pruebas hasta el final.

Se utilizará un enfoque híbrido.

## 8.1. Durante cada fase

Antes de considerar una funcionalidad terminada debe realizarse:

- prueba manual del flujo principal;
- prueba manual de errores previsibles;
- prueba de permisos;
- una cantidad pequeña de tests automatizados para reglas críticas.

## 8.2. Fase de estabilización

Posteriormente se ampliará la cobertura mediante:

- tests unitarios;
- tests de servicios;
- tests de autorización;
- tests de reglas de negocio;
- tests de integración;
- regresión de flujos críticos.

No es necesario adoptar TDD como metodología obligatoria.

El objetivo es evitar llegar a la semana final con una aplicación grande sin ningún mecanismo de regresión.

---

# 9. Estrategia Git y GitHub

El repositorio debe crearse inmediatamente después de finalizar:

1. documentación inicial;
2. estructura base de carpetas;
3. `.gitignore`;
4. README inicial.

## 9.1. Repositorio

Se recomienda un repositorio:

```text
WorkDesk
```

en el perfil personal de GitHub.

Debe mantenerse libre de:

- contraseñas;
- secretos;
- `.env`;
- bases de datos exportadas;
- archivos personales;
- uploads reales;
- claves privadas.

## 9.2. Estrategia de ramas

Para un proyecto individual no es necesario mantener permanentemente una rama `develop`.

Se recomienda:

```text
main
```

como rama estable, más ramas cortas:

```text
feature/auth
feature/tickets
feature/sla
feature/knowledge-base
feature/reports

fix/...
refactor/...
docs/...
```

Flujo:

```text
main
 ↓
feature/x
 ↓
desarrollo
 ↓
pruebas
 ↓
merge
 ↓
main estable
```

GitHub Pull Requests pueden utilizarse incluso trabajando solo, principalmente para:

- revisar cambios;
- documentar decisiones;
- practicar un flujo profesional.

No son obligatorias para cada cambio trivial.

---

# 10. Convención de commits

Los commits deben ser:

- pequeños;
- coherentes;
- descriptivos;
- relacionados con una única intención.

Ejemplos:

```text
feat: add user authentication
feat: implement ticket creation
feat: add ticket assignment service
fix: prevent requester from viewing internal notes
fix: resume SLA after waiting state
refactor: extract ticket state service
test: add authorization tests for ticket detail
docs: update roadmap
```

No utilizar como práctica habitual:

```text
cambios
fix
actualizacion
cosas nuevas
final
final2
```

---

# 11. Versionado

Se utilizará versionado incremental.

Propuesta:

```text
v0.1.0   Fundación técnica
v0.2.0   Usuarios, autenticación completa y RBAC
v0.3.0   Núcleo de tickets
v0.4.0   Asignación, colaboración y ciclo de vida
v0.5.0   SLA y notificaciones
v0.6.0   Dashboards y carga de trabajo
v0.7.0   Administración y conocimiento
v0.8.0   Reportes, auditoría y backups
v0.9.0   Calidad visual, responsive y accesibilidad
v1.0.0   Estabilización y release del MVP
```

Los tags deben representar hitos funcionales relevantes.

---

# 12. Definition of Done general

Una funcionalidad no se considera terminada únicamente porque “se ve en pantalla”.

Como mínimo debe cumplir:

```text
✓ modelo de datos correcto
✓ migración aplicada
✓ backend funcional
✓ permisos verificados
✓ frontend integrado
✓ validaciones
✓ errores controlados
✓ flujo principal probado
✓ reglas críticas testeadas
✓ responsive razonable
✓ código revisado
✓ documentación actualizada cuando corresponda
✓ commit descriptivo
```

---

# 13. Plan de implementación — 12 semanas

El calendario se plantea como referencia para cumplir el objetivo máximo de tres meses.

Debe conservarse el orden aunque una semana se extienda.

---

## FASE 0 — Preparación del proyecto

**Duración orientativa:** 2–3 días  
**Versión objetivo:** inicio de `v0.1.0`

### Objetivos

- estructurar carpetas;
- revisar documentación completa;
- crear README inicial;
- crear repositorio Git;
- configurar `.gitignore`;
- preparar entorno virtual;
- instalar dependencias iniciales;
- configurar VS Code;
- definir `.env.example`.

### Resultado esperado

```text
WorkDesk/
├── docs/
├── src/
├── tests/
├── migrations/
├── scripts/
├── README.md
├── requirements.txt / equivalente
├── .gitignore
└── .env.example
```

La estructura concreta debe respetar `10_arquitectura.md`.

### Criterio de salida

El proyecto puede clonarse, configurarse localmente e iniciar su entorno de desarrollo sin contener funcionalidad de negocio todavía.

---

# 14. FASE 1 — Fundación técnica

**Semana:** 1  
**Versión:** `v0.1.0`
**Estado de ejecución:** implementada, validada e integrada en `main` (PR #1)

### Aprendizaje principal

- Flask;
- application factory;
- configuración;
- blueprints;
- SQLAlchemy;
- PostgreSQL;
- migraciones;
- variables de entorno;
- testing con pytest;
- seguridad de sesión y autenticación básica.

### Implementación completada

- inicialización Flask mediante Application Factory;
- configuración Development/Test;
- conexión PostgreSQL;
- base independiente `workdesk_test`;
- SQLAlchemy y Flask-SQLAlchemy;
- Flask-Migrate/Alembic;
- migraciones iniciales de `roles` y `usuarios`;
- estructura modular proporcional al alcance actual;
- seed idempotente de roles estructurales;
- comando CLI para crear el Administrador inicial;
- modelo inicial de usuarios y roles;
- login por username;
- logout;
- Argon2id;
- Flask-Login;
- protección de rutas;
- CSRF;
- usuario activo/inactivo;
- bloqueo temporal por intentos fallidos;
- invalidación de sesiones mediante `token_version`;
- endurecimiento básico de cookies y sesión;
- interfaz visual de login;
- manejo controlado de errores `400`, `404` y `500`;
- health check de aplicación y PostgreSQL;
- logging persistente con rotación configurable;
- configuración sensible fuera del repositorio;
- suite inicial de 20 tests automatizados;
- análisis estático mediante Ruff.

### Ajuste respecto de la planificación inicial

Durante `v0.1.0` se adelantó parte de la base técnica prevista originalmente para la fase de autenticación. Esta decisión permitió validar tempranamente sesiones, hashing, CSRF, bloqueo de acceso, estructura modular y pruebas automatizadas antes de comenzar los módulos funcionales.

Este adelanto **no reemplaza `v0.2.0`**: la siguiente fase continúa siendo responsable de completar la gestión de usuarios y la autorización RBAC.

### Criterio de salida

```text
✓ aplicación inicia
✓ PostgreSQL conecta
✓ migraciones funcionan
✓ configuración no contiene secretos
✓ estructura modular creada
✓ autenticación base funciona
✓ errores se manejan de forma controlada
✓ health check responde
✓ logging funciona
✓ base de testing está aislada
✓ 20 tests automatizados pasan
✓ Ruff pasa sin errores
✓ revisión técnica final completada
```

---

# 15. FASE 2 — Usuarios, autenticación completa y RBAC

**Semana:** 2  
**Versión:** `v0.2.0`

### Aprendizaje

- decorators;
- autorización;
- políticas RBAC;
- gestión de usuarios;
- formularios administrativos;
- navegación condicionada por rol;
- cierre del ciclo de autenticación y sesión.

### Base ya disponible desde `v0.1.0`

- modelo Usuario;
- roles estructurales;
- login por username;
- logout;
- sesión mediante Flask-Login;
- contraseña Argon2id;
- protección inicial de rutas;
- CSRF;
- usuarios activos/inactivos;
- bloqueo temporal por intentos fallidos;
- `token_version` para invalidación de sesiones;
- tests básicos de autenticación y seguridad.

**Estado de ejecución:** implementada, validada e integrada en `main` (PR #4 a #13). 385 tests automatizados.

### Implementación de `v0.2.0` (completada)

- gestión administrativa de usuarios;
- autorización RBAC completa;
- políticas centralizadas de acceso;
- protección de rutas según rol;
- navegación y sidebar según rol;
- restricciones de acceso administrativo;
- cuenta propia básica ("Mi cuenta") con cambio de contraseña;
- creación de cuentas y restablecimiento de contraseña por el Administrador mediante contraseña temporal (escrita o generada), con cambio obligatorio en el primer inicio de sesión (`usuarios.debe_cambiar_password`);
- límites de sesión: 30 minutos de inactividad y 8 horas de duración máxima, configurables por variables de entorno (`SESSION_IDLE_MINUTES`, `SESSION_MAX_HOURS`);
- tabla `auditoria_administrativa` con el esquema completo de `09_modelo_de_datos.md` (sección 25.1), usada desde esta fase para las acciones sobre usuarios; la pantalla de consulta queda para `v0.8.0`;
- incorporación local de Bootstrap con las primeras pantallas administrativas, respetando el Design System;
- datos demo de usuarios;
- ampliar tests de autorización y permisos.

### Entregas de `v0.2.0`

Dado el tamaño de esta fase, se implementó en entregas incrementales, cada una en su propia rama, con tests y Pull Request:

1. **Base RBAC** ✓ (PR #5): políticas centralizadas, decorador de roles, manejador 403 y una ruta administrativa mínima protegida, con tests de autorización.
2. **Límites de sesión** ✓ (PR #6): inactividad y duración máxima por variables de entorno.
3. **Auditoría mínima** ✓ (PR #7): migración y modelo de `auditoria_administrativa` con su servicio de registro.
4. **Usuarios y contraseñas**, en cuatro pasos:
    1. ✓ (PR #8) política de contraseñas, generador de contraseñas temporales, columna `debe_cambiar_password` y operaciones de contraseña;
    2. ✓ (PR #9) cambio de contraseña propio y cambio obligatorio;
    3. ✓ (PR #10) listado y creación de usuarios;
    4. ✓ (PR #11) edición, cambio de rol, desactivación y reactivación, y restablecimiento de contraseña, con sus salvaguardas.
5. **Interfaz administrativa**, en dos pasos:
    1. ✓ (PR #12) Bootstrap local, app shell con sidebar y topbar, navegación por rol y hub de administración;
    2. ✓ (PR #13) "Mi cuenta", comando de datos demo y cierre de la fase.

La documentación de la fase se sincronizó previamente en el PR #4.

Las rutas internas se escriben en inglés (`/users`, `/account`, etc.) y la interfaz permanece en español.

### Roles

```text
Solicitante
Técnico
Supervisor
Administrador
```

### Criterio de salida

```text
✓ usuario válido inicia sesión
✓ inválido no entra
✓ logout funciona
✓ rutas privadas están protegidas
✓ rol controla acceso
✓ sidebar cambia según rol
✓ Solicitante no puede abrir rutas administrativas
✓ tests mínimos de autenticación y autorización
```

Todos los criterios se cumplen. Además de lo previsto, la fase cierra con salvaguardas de administración (nadie actúa sobre sí mismo y siempre queda un Administrador activo), auditoría de las acciones sobre usuarios y verificación automática de que los activos de frontend se sirven localmente.

---

# 16. FASE 3 — Núcleo de tickets

**Semanas:** 3 y 4  
**Versión:** `v0.3.0`

Esta es la fase central del MVP.

**Estado de ejecución:** implementada, validada e integrada en `main` (PR #14 a #20). 967 tests automatizados. Se implementó en entregas incrementales, cada una en su propia rama, con tests y Pull Request, igual que `v0.2.0`.

### Entregas de `v0.3.0`

1. **Catálogos** ✓ (PR #14): modelos de estados, prioridades, categorías, ubicaciones y motivos de cierre, su migración y el comando `seed-catalogs`.
2. **Modelo de tickets** ✓ (PR #15): tickets, solicitantes e historial inmutable, con el identificador público generado por una secuencia de PostgreSQL, y el servicio de creación.
3. **Administración de catálogos** ✓ (PR #16): pantallas para que el Administrador gestione categorías, prioridades y ubicaciones, con auditoría. Se adelantó respecto del plan inicial para poder crear los datos de prueba desde la propia interfaz en lugar de cargarlos con seeds.
4. **Creación de tickets** ✓ (PR #17): formulario, políticas de creación y de visibilidad, un detalle de solo lectura y la opción "Crear ticket" en la navegación.
5. **Listado** ✓ (PR #18): "Tickets" y "Mis tickets", con pestañas, búsqueda (también desde la barra superior), filtros, orden y paginación, y la visibilidad de cada rol aplicada en la propia consulta.
6. **Detalle y edición autorizada** ✓ (PR #19): edición de título, descripción, categoría y ubicación, y cambio de prioridad con motivo obligatorio; historial con el detalle de cada cambio (el motivo, solo para el personal) y control de versión para las ediciones simultáneas.
7. **Cierre de la versión** ✓ (PR #20): revisión final y documentación. Añade una red de seguridad automática que recorre todas las rutas (sesión obligatoria y token CSRF en las rutas POST) y la guía de primera configuración del README, con un recorrido de prueba por rol y una tabla de solución de problemas.

### Decisiones de la fase

- **Sin datos de ejemplo en los seeds.** Los seeds cargan solo lo estructural. Categorías, ubicaciones y tickets de ejemplo se crean a mano desde la interfaz, para que una instalación real no arranque con datos ficticios; el README explica cómo.
- **Visibilidad del Solicitante:** ve los tickets que creó o en los que es solicitante vigente. Técnico, Supervisor y Administrador ven todos (RF-011). Un ticket ajeno responde 404, igual que uno inexistente, para no revelar qué números existen.
- **Categoría al crear:** es obligatoria; `Sin clasificar` se ofrece siempre al final de la lista y nunca preseleccionada.
- **Solicitantes al crear:** si crea un Solicitante, queda como su propio solicitante; Técnico, Supervisor y Administrador eligen 0..N solicitantes. Agregar o quitar solicitantes después llegó en `v0.4.0` (entrega 6).
- **Edición:** Técnico, Supervisor y Administrador editan título, descripción, categoría y ubicación, y cambian la prioridad con motivo obligatorio. El Solicitante solo lee, y un ticket cerrado no se edita.
- **Fuera de esta fase:** grupo, impacto y urgencia (el grupo llegó en `v0.4.0`; impacto y urgencia quedaron fuera del MVP, ver `15_trazabilidad_del_mvp.md`) y la pantalla de Estados y transiciones (UI-021), que se implementó en `v0.4.0` (entrega 12) junto con el flujo de estados.

### Implementación

- modelo Ticket;
- ID público;
- solicitante;
- creador;
- categoría;
- prioridad;
- ubicación;
- descripción;
- estados;
- creación;
- listado;
- detalle;
- edición autorizada;
- búsqueda;
- filtros;
- paginación;
- ordenamiento.

### Estados

```text
Nuevo
Asignado
En progreso
En espera
Resuelto
Cerrado
```

### Reglas críticas

- Solicitante solo accede a tickets autorizados;
- prioridad modificable por Técnico, Supervisor y Administrador, con motivo obligatorio y registro en el historial (la política de continuidad del SLA se aplica en `v0.5.0`);
- no se modifica la prioridad de un ticket cerrado sin reabrirlo;
- eliminación física reservada;
- cancelar no equivale a eliminar: la cancelación se representa como motivo de cierre (`CANCELACION`), no como estado;
- Reabierto no se implementa como estado estructural.

### Criterio de salida

Un usuario puede:

```text
crear ticket
→ verlo
→ encontrarlo
→ filtrarlo
→ abrir detalle
```

y cada rol ve únicamente lo autorizado.

Todos los criterios se cumplen. Además de lo previsto, la fase cierra con la edición con control de versión para las ediciones simultáneas, el cambio de prioridad con motivo y su registro en el historial, la administración de catálogos desde la interfaz y una verificación automática de que ninguna ruta queda sin autenticación ni sin protección CSRF.

### Lo que `v0.3.0` deja para `v0.4.0`

- el bloqueo temporal de edición (RN-115 a RN-117), que se sumará al control de versión;
- la pantalla de Estados y transiciones (UI-021) y su tabla de transiciones;
- los eventos del historial que aún no existen (estado, asignación, comentarios, resolución y cierre): **decidido** al comenzar la fase, el vocabulario queda solo en la aplicación (se elimina el CHECK de `historial_ticket.tipo_evento`) y cada evento declara su visibilidad (público o interno), entrega 1;
- las columnas de grupo, impacto y urgencia de `tickets`, cuando existan sus catálogos;
- la regla "un ticket en estado `CERRADO` tiene fecha y motivo de cierre", que depende del código del estado y se aplicará en el servicio de cierre.

---

# 17. FASE 4 — Asignación, colaboración y ciclo de vida

**Semana:** 5  
**Versión:** `v0.4.0`

**Estado de ejecución:** implementada, validada e integrada en `main` (PR #23 a #35). 2201 tests automatizados (1034 al empezar la fase). Se implementó en 12 entregas, cada una en su propia rama, con tests y Pull Request, y cada una amplió el seed de demostración (de 40 a 76 tickets).

### Entregas de `v0.4.0`

La fase se divide en 12 entregas pequeñas, cada una en su propia rama, con tests y Pull Request, como `v0.2.0` y `v0.3.0`:

1. **Historial** ✓ (PR #23): el vocabulario de eventos pasa a la aplicación y cada evento lleva su visibilidad (público o interno).
2. **Motivos de espera** ✓ (PR #24): catálogo configurable, su administración y la referencia desde el historial.
3. **Estados y transiciones** ✓ (PR #25): tabla de transiciones y cambios de estado operativos (iniciar, poner en espera, reactivar), con el control de versión compartido y el seed ampliado.
4. **Grupos** ✓ (PR #26): grupos, membresías y supervisores responsables (`/groups`), con tres grupos de ejemplo en `seed-demo`.
5. **Asignación** ✓ (PR #27): técnicos, grupo del ticket y escalamiento manual, con el seed ampliado.
6. **Solicitantes del ticket** ✓ (PR #28): agregar y retirar después de la creación (solo el personal, eventos internos, sin migración), con el seed ampliado.
7. **Comentarios y notas internas** ✓ (PR #30): comentarios públicos y notas internas con el filtro por tipo en la consulta, edición y eliminación con plazo para el autor, y el seed ampliado.
8. **Adjuntos** ✓ (PR #31): almacenamiento local fuera de `static/`, validación por extensión y contenido, SHA-256, descarga autenticada y visibilidad heredada de la nota interna, con el seed ampliado.
9. **Resolución, validación del solicitante, cierre y reapertura** ✓ (PR #32): resolver, confirmar o rechazar la solución, cierre directo y excepcional y reapertura, con la regla «cerrado ⇒ fecha y motivo de cierre», la tabla `validaciones`, el plazo de reapertura `REOPEN_WINDOW_DAYS` y el seed ampliado.
10. **Relaciones y duplicados** ✓ (PR #33): relacionar tickets, marcar un ticket como duplicado de otro (lo cierra con el motivo «Duplicado»), solo para el personal, con el seed ampliado.
11. **Bloqueo temporal de edición** ✓ (PR #34, RN-115 a RN-117): el ticket queda reservado mientras alguien edita sus datos o su prioridad, con aviso de quién edita, renovación mientras la pantalla está abierta y expiración automática; la versión sigue siendo la barrera final.
12. **Pantalla de Estados y transiciones (UI-021) y cierre de la versión** ✓ (PR #35, RN-164): el Administrador renombra los estados y habilita o deshabilita las transiciones opcionales sin poder romper el flujo. Incluye una revisión de toda la fase: el catálogo de acciones separado del motor de estados, `tickets/routes/` como paquete, un descriptor por evento del historial, los ayudantes repetidos unificados y una red de seguridad que comprueba la autorización de todas las rutas; además de la documentación de cierre.

### Decisiones de la fase

- **El vocabulario del historial vive en la aplicación.** Se eliminó el `CHECK` de `historial_ticket.tipo_evento`: añadir un evento ya no necesita una migración, pero obliga a decidir tres cosas (cómo se llama, quién lo ve y qué cuenta su línea del historial) y un test lo exige. La fase terminó con 23 eventos.
- **Quién ve qué se decide en la consulta, nunca en la plantilla.** Cada evento declara si es público o interno y la consulta del historial filtra según el rol; los comentarios (`visible_comments_condition`) y los adjuntos (`visible_attachments_condition`) siguen el mismo patrón. Cada condición SQL tiene su política equivalente en Python y un test comprueba que coinciden para todos los roles. Una nota interna no llega al Solicitante por ninguna superficie: ni el detalle, ni el historial, ni los conteos, ni los archivos, ni las descargas.
- **Una acción, una pantalla.** Cada acción (cambiar el estado, asignar, comentar, relacionar...) es una pantalla de confirmación o un formulario de una línea, con CSRF, que funciona sin JavaScript. Los modales y los paneles laterales quedan como mejora progresiva para `v0.9.0`; el JavaScript de la fase es opcional (contadores, filtros de listas y el latido del bloqueo de edición).
- **404 si no lo ve, 403 si lo ve pero no puede.** La regla de `v0.3.0` se mantuvo en todas las rutas nuevas. La entrega 12 añadió una red de seguridad (`tests/test_route_authorization.py`) que recorre el mapa de rutas y comprueba la propiedad del ticket, el rol y las áreas de administración, igual que `test_route_protection.py` hace con la autenticación y el CSRF: una ruta nueva queda cubierta sin tocar el test.
- **Un único camino para cambiar el estado.** `change_state` es el único que escribe el estado y los datos de resolución y cierre, y por eso «cerrado ⇒ fecha y motivo de cierre» no puede romperse; marcar un duplicado lo reutiliza. La asignación también mueve el estado por esa vía: el primer técnico pasa un ticket `Nuevo` a `Asignado` y quitar al último lo devuelve (acción `DESASIGNACION`, que `08_flujo_de_tickets.md` no listaba).
- **Concurrencia con la fila del ticket bloqueada.** Toda operación que cambia un ticket lo bloquea (`SELECT ... FOR UPDATE`) antes de validar, y cada operación que compite por un recurso (asignarse, confirmar la solución, quitar una relación, tomar el bloqueo de edición, renombrar un estado, deshabilitar transiciones) tiene su test con dos hilos.
- **Lo aditivo no sube la versión.** Comentarios, notas, adjuntos, relaciones y cambios de solicitantes no tocan `tickets.version` ni «Actualizado»: una nota interna no se delata en el listado del Solicitante y quien abrió la edición antes no recibe un conflicto por algo que no tocó.
- **Parámetros por variable de entorno hasta `v0.7.0`.** El plazo de edición de comentarios, el de reapertura, los límites de los adjuntos y los tiempos del bloqueo de edición se leen de variables de entorno validadas al iniciar. Pasarán a la configuración administrable cuando exista su pantalla.
- **El seed de demostración creció con cada entrega.** Usa los servicios reales y escribe fechas relativas al día en que se ejecuta. Además de servir para probar y mostrar el sistema, destapó fallos que los tests de servicio no veían, como el refresco de fechas con escalamientos hechos a mano (PR #29).
- **La revisión final es parte de la entrega.** La entrega 12 no solo añade la pantalla: ordena lo que creció durante la fase. El catálogo de acciones de estado salió de `lifecycle.py`, `tickets/routes.py` (casi 1850 líneas) pasó a un paquete por áreas sin cambiar ninguna ruta, el historial dejó una cadena de condiciones por un descriptor por evento y los ayudantes repetidos se unificaron, con tests que impiden que el catálogo y las políticas se separen.

### Lo que cambió respecto del plan inicial

- **Entró alcance que el plan dejaba fuera.** Agregar y retirar solicitantes después de crear el ticket (la fase 3 lo daba por hecho y la lista de esta fase no lo recogía), el escalamiento manual (RN-31) como acción propia y el catálogo de motivos de espera (RN-49) se sumaron al alcance: el primero como la entrega 6 y los otros dos dentro de las entregas 5 y 2.
- **La documentación se fue corrigiendo sobre la marcha**, cada vez que el código obligaba a decidir algo que no estaba escrito o que estaba escrito de otra forma: el nombre de la fase en el README, la matriz de permisos de Grupos (`docs/11`), las rutas de bloqueo que sugerían los primeros borradores de `docs/10`, la acción `DESASIGNACION` que `docs/08` no listaba y, al cerrar, los rangos de reglas de negocio de `docs/07`, que seguían una numeración anterior a la de `docs/06`.
- **Los datos de demostración destaparon fallos que los tests de servicio no veían.** Refrescar las fechas de un ticket con un escalamiento hecho a mano violaba un `CHECK` de `tickets_tecnicos`: un fallo de la entrega 5 que se corrigió aparte (PR #29) y quedó cubierto por un test de regresión en la entrega 6. Desde entonces, cada entrega que añade fechas nuevas extiende el refresco y el test que compara un refresco con una carga nueva.

### Implementación

- grupos (opcionales) y supervisores responsables de cada grupo (`grupos_supervisores`), con gestión de membresías por el Administrador y por el Supervisor en sus grupos;
- múltiples técnicos;
- asignación directa a técnicos, con o sin grupo;
- solicitantes que se agregan y se retiran después de crear el ticket;
- cambio de estado;
- comentarios públicos;
- notas internas;
- adjuntos;
- historial;
- relaciones esenciales;
- resolución;
- cierre manual;
- confirmación por solicitante;
- rechazo;
- reapertura.

### Regla crítica

```text
Nota interna
→ Técnico / Supervisor / Administrador

Solicitante
→ nunca
```

### Validación de resolución

```text
Resuelto
↓
Solicitante confirma
↓
Cerrado
```

o:

```text
Resuelto
↓
Solicitante rechaza
↓
reapertura
↓
retorno al flujo activo
```

### Criterio de salida

El flujo completo de un ticket puede ejecutarse desde creación hasta cierre.

Todos los criterios se cumplen. Además de lo previsto, la fase cierra con el bloqueo temporal de edición, las relaciones y los duplicados, la administración de grupos, de los motivos de espera y de los estados y transiciones, y un recorrido automático de la autorización de todas las rutas.

### Lo que `v0.4.0` deja para las fases siguientes

- **`v0.5.0`:** el cierre automático por inactividad (la transición `AUTO_CIERRE` y el motivo `INACTIVIDAD` existían desde `v0.4.0` y el planificador de la entrega 8 los usa), el SLA con su calendario laboral y las notificaciones internas, entre ellas las que avisan a los técnicos cuando el Solicitante comenta (RF-068). Mientras tanto, un ticket resuelto sin solicitante solo lo cierra el Supervisor o el Administrador (cierre excepcional).
- **`v0.6.0`:** la reasignación masiva y la carga de trabajo (ver la fase 6).
- **`v0.7.0`:** los parámetros que hoy son variables de entorno (plazo de edición de comentarios, plazo de reapertura, límites de los adjuntos y tiempos del bloqueo de edición) pasan a la configuración administrable.
- **`v0.9.0`:** las pestañas del detalle, los modales y paneles laterales como mejora progresiva, y el color y el orden de los estados (RF-118). Hecho en la fase 9: las pestañas son Conversación, Archivos e Historial (Relaciones quedó en la columna lateral), las confirmaciones van en un modal, el panel lateral se descartó, cada estado tiene un tono y el orden quedó fijo.
- **`v0.7.0`:** la advertencia de posibles tickets duplicados al crear uno (RF-061), junto a la base de conocimiento, que comparte la búsqueda.
- **Sin fase asignada todavía:** los adjuntos desde el formulario de creación; las columnas de impacto y urgencia, cuando existan sus catálogos; y la liberación manual de un bloqueo de edición por el Supervisor o el Administrador.
- **Después del MVP:** la actualización en tiempo real de quién edita un ticket (sección 32), la vista previa de imágenes y la eliminación física de archivos con sus políticas de retención.

---

# 18. FASE 5 — SLA y notificaciones internas

**Semana:** 6  
**Versión:** `v0.5.0`

**Estado de ejecución:** implementada, validada e integrada en `main` (PR #36 a #45). 3965 tests automatizados (2201 al empezar la fase). Se implementó en 9 entregas pequeñas, cada una en su propia rama, con tests y Pull Request, como las fases anteriores (más una optimización de la suite de tests, PR #42); la novena fue una revisión de toda la fase.

### Entregas de `v0.5.0`

1. **Motor de tiempo laboral compartido** ✓ (PR #36): el motor del seed de demostración pasa a `worktime.py` y gana las dos operaciones que necesita el SLA (medir los segundos laborales entre dos momentos y sumarlos a un momento). Sin migración ni cambio funcional.
2. **Calendario laboral administrable** ✓ (PR #37): tablas `calendarios_laborales`, `horarios_laborales` y `feriados` (versionadas), el motor con franjas distintas por día, la función que resuelve el calendario vigente (el guardado o `DEMO_CALENDAR`), la pantalla «SLA» con la de «Configurar calendario» y el seed leyendo el calendario resuelto.
3. **Políticas de SLA por prioridad** ✓: `politicas_sla` (una por prioridad, editable en el sitio y sin columna de calendario: usa el vigente) y su pantalla (UI-022) dentro de «SLA», con las duraciones escritas como «4 h» o «1 h 30 min», la pausa en espera por política y el control de ediciones simultáneas; los valores iniciales los carga `seed-catalogs` (RN-165).
4. **Períodos de SLA** ✓ (PR #39): `tickets_sla_periodos`, el cálculo en tiempo laboral, la pausa en `En espera`, la detención al resolver (y la reanudación al reabrir) y la continuidad ante cambios de prioridad (RN-88 y RN-166); el comando `sla-rebuild` para los tickets anteriores y `sla-status` para ver un ticket. El seed de demostración deja los tickets en tiempo, por vencer, vencidos y pausados.
5. **Notificaciones internas, 1: infraestructura y centro de notificaciones** ✓: la tabla `notificaciones` (contenido inmutable, solo evoluciona la lectura), el servicio (`notify`, `notify_many`, consultar, contar y marcar), el centro (`/notifications`, con «Todas» y «No leídas») y la campana con contador que se actualiza cada 30 segundos (RN-167). Todavía **ningún evento genera avisos** (entrega 6): mientras tanto, el comando `seed-demo-notifications` deja avisos de ejemplo para verlo funcionar.
6. **Notificaciones internas, 2: eventos** ✓: asignación, cambios de estado (espera, resolución, cierre, rechazo y reapertura) y comentarios avisan a quien corresponde desde las propias operaciones de los tickets, con las reglas de RN-168 (incluye RF-068, RN-95 y RN-96). Crear un ticket no avisa a nadie, por decisión de la fase. Quién recibe cada aviso se decide en `notifications/events.py`.
7. **Indicadores de SLA en la interfaz** ✓: insignias en el listado y tarjeta en el detalle (solo para el personal), filtro por estado de SLA y orden «SLA más urgente», y la advertencia al bajar la prioridad con el SLA en riesgo, con el aviso a los Supervisores (RN-88 y RN-169). Los períodos guardan ahora cuándo alcanzan el umbral de aviso (una migración), lo que permite filtrar en la base de datos.
8. **Planificador** ✓: el comando `run-scheduler` (bucle o `--once`, sin dependencias nuevas) con los avisos de SLA (*próximo a vencer* y *vencido*, una sola vez por período) y el cierre automático de los tickets `Resuelto` sin validar (RN-58, RN-59 y RN-170). Una migración añade a los períodos las marcas de aviso enviado.
9. **Cierre de la versión** ✓: revisión de todo el código de la fase y documentación de cierre (ver «Cierre de la fase»).

### Decisiones de la fase

Se tomaron al planificarla y se reflejan en el resto de los documentos cuando cada entrega las implementa.

- **El planificador es un comando propio, sin dependencias nuevas.** `10_arquitectura.md` (secciones 84 y 85) preveía APScheduler. Como las tareas son idempotentes (sección 86), basta un comando (`run-scheduler`: un bucle simple que también puede ejecutarse una sola vez desde el Programador de tareas de Windows o desde `cron`) que se ejecuta como proceso separado del web, con el mismo código. Esas secciones se actualizaron en la entrega 8.
- **«Primera respuesta» es el primer comentario público del personal** (Técnico, Supervisor o Administrador). Asignar el ticket o cambiar su estado no cuenta: no garantizan que el solicitante haya recibido una respuesta. Sigue siendo un objetivo opcional de la política (`09_modelo_de_datos.md`, 20.2, que se completa en la entrega 3).
- **Las excepciones de SLA (RF-083, `sla_excepciones`) quedan fuera de la fase.** La lista de esta fase no las incluía; se decidirán con los dashboards de `v0.6.0` o con la configuración de `v0.7.0`. Cambiar la prioridad no es una excepción: tiene su propia política de continuidad (RN-88).
- **La pausa del SLA no necesita columnas nuevas.** Al entrar en `En espera` con una política que pausa, el período se cierra y, al reanudar, se abre otro que arrastra el consumo acumulado: «pausado» significa ticket en `En espera` cuya política pausa. Encaja con que un período cerrado nunca se sobrescribe (`09_modelo_de_datos.md`, 20.3).
- **El plazo del cierre automático es una variable de entorno** (24 horas por defecto, RN-58) hasta que exista la configuración administrable de `v0.7.0`, como los demás parámetros que dejó `v0.4.0`.

### SLA

Implementar:

- políticas por prioridad ✓ (entrega 3);
- primera respuesta opcional ✓ (entrega 3: se configura; la mide el cálculo de la entrega 4);
- objetivo de resolución ✓ (entrega 3);
- porcentaje de aviso ✓ (entrega 3);
- calendario laboral administrable (ver más abajo) ✓ (entrega 2);
- pausa en `En espera` ✓ (entregas 3 y 4);
- reanudación ✓ (entrega 4);
- próximo a vencer ✓ (entrega 4: el cálculo; los avisos, entregas 6 y 8);
- vencido ✓ (entrega 4: el cálculo; los avisos, entregas 6 y 8);
- visualización ✓ (entrega 7);
- configuración básica (el interruptor general «Aplicar SLA a los tickets» y los avisos configurables dependen de la tabla `configuracion`: `v0.7.0`, RN-165);
- política de continuidad ante cambios de prioridad (RN-88): el consumo ya acumulado se conserva, el incumplimiento registrado no se borra, un cambio nunca reinicia el reloj, y la bajada de prioridad con el SLA en riesgo exige motivo y avisa a los Supervisores.

### Calendario laboral administrable

El SLA se calcula en tiempo laboral, así que el calendario se construye en esta fase como parte del SLA y no como un dato de apoyo:

- tablas `calendarios_laborales`, `horarios_laborales` y `feriados` (`docs/09`, sección 21), con un único calendario global vigente y versionado: guardar un cambio crea una versión nueva y no altera las que ya usan períodos de SLA. ✓ Entrega 2: ninguna versión se modifica una vez guardada y quien guarda indica con qué versión abrió la pantalla, así que un guardado sobre una pantalla desactualizada se rechaza en lugar de pisar el cambio ajeno;
- **motor de tiempo laboral compartido** (medir y sumar tiempo laboral, contar días laborales, saltar noches, fines de semana y feriados). ✓ Entrega 1: el motor que tenía el seed `seed-demo-tickets` (`_BusinessClock`) pasó a `worktime.py`, con las dos operaciones que necesita el SLA, y lo usarán el SLA y el seed en lugar de duplicarlo (ver `10_arquitectura.md`, «Tiempo laboral»);
- **pantalla del Administrador** (RF-079; `docs/11`, «Configurar calendario»): días y franjas laborales, feriados, zona horaria y versión vigente, con auditoría de los cambios, enlazada desde la tarjeta «SLA» del hub de administración. ✓ Entrega 2 (`/admin/sla` y `/admin/sla/calendar`). El horario de cada día es un texto (`09:00-18:00` o `09:00-13:00, 14:00-18:00`) y los feriados otro, uno por línea: así el motor y la base admiten varias franjas por día sin filas dinámicas;
- **calendario por defecto:** mientras el Administrador no haya guardado ninguno, todo el sistema (el SLA y los datos de demostración) usa `DEMO_CALENDAR` (lunes a viernes de 09:00 a 18:00, sin feriados) y la pantalla lo indica. En cuanto se guarda uno, todos usan el guardado. Una única función resuelve el calendario vigente (`docs/09`, sección 40.8). ✓ Entrega 2: `resolve_work_calendar`;
- `seed-demo-tickets` pasa a leer el calendario resuelto (el guardado o el predeterminado): `DEMO_CALENDAR` y la configuración de la interfaz conviven. ✓ Entrega 2: con un calendario guardado, ningún evento de los tickets demo cae fuera de sus franjas ni en un feriado, y la hora de creación de cada ticket pasa al siguiente momento de trabajo si cae en una pausa.

### Cierre automático

El planificador que dispara los avisos de SLA (`docs/10`, secciones 84 a 87) ejecuta también el cierre automático de los tickets `Resuelto` que el solicitante no valida (RN-58) y de los resueltos sin solicitante (RN-59). Reutiliza lo que `v0.4.0` dejó preparado: la transición `AUTO_CIERRE` (cargada y marcada como esencial, pero que nada ejecuta todavía), el motivo de cierre `INACTIVIDAD` y la columna `tickets.cerrado_automaticamente`. Debe cerrar por el mismo camino que las demás acciones (`change_state`), de modo que el ticket quede con fecha y motivo de cierre como siempre, y el plazo debe ser configurable.

**Avance (entrega 8).** Hecho: `close_automatically` (`tickets/lifecycle.py`) cierra con la transición `AUTO_CIERRE`, el motivo `INACTIVIDAD` y `cerrado_automaticamente`, con el Sistema como actor; el plazo es `AUTO_CLOSE_HOURS` (24 por defecto) y se vuelve a comprobar con el ticket bloqueado (RN-170).

### Notificaciones internas

Eventos iniciales recomendados:

- ticket creado;
- ticket asignado;
- cambio de estado;
- comentario público;
- resolución;
- solicitud pendiente de validación;
- reapertura;
- SLA próximo;
- SLA vencido.

No implementar correo.

**Avance (entrega 8).** Los avisos de SLA ya los genera el planificador (RN-170). **Avance (entrega 6).** Los eventos de ticket ya generan avisos (RN-168); los de SLA llegaron con el planificador (entrega 8). **Entrega 5:** dejó el vocabulario de eventos (`NotificationEvent`, los nueve de la lista más reasignación, nota interna, espera y cierre), el servicio y el centro con la campana. La generación por eventos (entrega 6) y los avisos de SLA (entrega 8) las producirán con `notify` y `notify_many`; el servicio no decide a quién avisar (esa regla es de quien genera el aviso y sigue la visibilidad del historial; ver `10_arquitectura.md`, «Notificaciones internas»). La configuración de eventos y destinatarios (RN-97) llega con `v0.7.0`.

### Cierre de la fase

La última entrega no añadió una pantalla: revisó **toda** la fase, y empezó por medir en lugar de suponer (tamaño y complejidad de los módulos, código sin uso, comentarios que hablaban de lo hecho como futuro, consultas por pantalla y tiempos de la suite).

**Lo que cambió, y por qué:**

- **`cli.py` pasó a un paquete** (`src/workdesk/cli/`, con `setup`, `demo`, `sla` y `scheduling`): era una sola función con complejidad 33 y 105 sentencias donde se habían apilado los comandos de tres fases. Los comandos no cambiaron.
- **El incumplimiento del SLA queda registrado** (RN-91 pedía informarlo, avisar y registrarlo): el planificador deja el evento interno `SLA_VENCIDO` en el historial al avisar del vencimiento. Es el único cambio de comportamiento.
- **Un bloqueo mutuo** entre el planificador y un cambio de estado simultáneo sobre el mismo ticket (el planificador bloqueaba primero el período y los cambios de estado, el ticket): se reprodujo con un test de hilos y se corrigió bloqueando siempre el ticket primero.
- **La campana mantenía viva una sesión abandonada.** Su consulta automática cada 30 segundos pasaba por los límites de sesión como una petición más y renovaba la última actividad: una pestaña olvidada con la campana visible nunca expiraba por inactividad (solo por las 8 horas de duración máxima). Ninguna prueba lo veía, porque cada una comprobaba una cosa a la vez (la campana por un lado y la expiración por otro). Ahora las consultas pasivas se comprueban igual que cualquier petición (con la sesión expirada responden `401`) pero no cuentan como actividad (`auth/session.py`, `PASSIVE_ENDPOINTS`).
- **Pruebas nuevas:** las pantallas con los 76 tickets de demostración, con un presupuesto de consultas por petición; las migraciones (suben, coinciden con los modelos, bajan y vuelven a subir), que ninguna otra prueba comprobaba porque el esquema de la suite sale de los modelos; una **instalación limpia** que sigue los pasos del README sobre un esquema creado solo por las migraciones y revisa lo que deja en la base de datos (lo que `db check` no ve: secuencias, valores por defecto y restricciones; se comprobó quitando un valor por defecto de una migración: `db check` seguía pasando y esta prueba falló con el error real); la coherencia de los documentos con las variables de entorno, los comandos, las migraciones y la lista de rutas (el README no listaba cinco rutas de «SLA» y nadie lo había notado); las reglas RN-85, RN-86 y RN-87, que se cumplían por construcción pero no tenían una prueba que las defendiera (`test_sla_business_rules.py`); y que la consulta de la campana no renueve la sesión (con un reloj que se mueve a mano, sin esperar minutos). Los datos de demostración compartidos y la hora de las pruebas de SLA pasaron a `conftest.py` y `tests/demo_data.py`.
- **Documentación:** los textos que daban por futuro lo ya hecho se corrigieron.

**Medido y dejado como está:** no hay código muerto real; las consultas están acotadas (listado 14 o 15, detalle hasta 22 para el personal y 12 para el Solicitante, pantallas de acción hasta 23) y no hay una consulta por fila en ninguna pantalla; con **casi 20 000 tickets** (23 000 períodos de SLA, 54 000 eventos de historial y 12 000 notificaciones, medido en un esquema desechable de la base de pruebas) el número de consultas por pantalla no cambia, el listado responde en unos 30 ms (entre 80 y 230 ms con el filtro y el orden por SLA), el centro de notificaciones en 17 ms y la campana en 3 ms, muy por debajo de los 2 segundos de RNF-001, y el planificador encuentra 16 000 avisos pendientes en 17 ms y envía cada uno en unos 6 ms; la función `_refresh` del seed de tickets (complejidad 52) es una herramienta de desarrollo cubierta por 259 tests y se anota como deuda técnica antes que arriesgar su comportamiento; y las funciones con muchos argumentos son la API de palabras clave del proyecto.

**Trazabilidad de los requisitos de la fase.** Al cerrar se comprobó, uno por uno, cada requisito de `04_requisitos_funcionales.md` (RF-077 a RF-087) y de `06_reglas_de_negocio.md` (RN-58, RN-59 y RN-85 a RN-97) contra el código y las pruebas que lo cubren. Es la forma de responder «¿está todo lo que se prometió?» sin fiarse de la memoria de nadie:

_Estado al cerrar esta fase. El estado actual de cada requisito está en [`15_trazabilidad_del_mvp.md`](15_trazabilidad_del_mvp.md)._

| Requisito | Estado | Dónde vive | Quién lo prueba |
| --- | --- | --- | --- |
| RF-077 configurar el SLA · RN-92 (configura el Administrador) · RN-165 | Hecho (el interruptor general queda para `v0.7.0`) | `sla/policies.py` y la pantalla «SLA» (`/admin/sla`) | `test_sla_policies.py`, `test_sla_policy_forms.py`, `test_sla_policies_routes.py` |
| RF-078 cálculo del SLA · RN-166 | Hecho | `sla/periods.py` (`reconcile_sla`), `sla/evaluation.py` (`evaluate_ticket_sla`) | `test_sla_periods.py` |
| RF-079 horarios y feriados · RN-90 | Hecho | `worktime.py`, `sla/work_calendar.py` y `/admin/sla/calendar` | `test_worktime.py`, `test_work_calendar.py`, `test_work_calendar_routes.py` |
| RF-080 pausa del SLA · RN-89 | Hecho (la pausa es por política) | `sla/periods.py` | `test_sla_periods.py`, `test_sla_policies.py` |
| RF-081 indicador de estado · RN-91 (informar) | Hecho (solo para el personal, RN-169) | `sla/queries.py`, listado y detalle de tickets | `test_sla_indicators.py`, `test_sla_indicators_ui.py` |
| RF-082 aviso de vencimiento · RN-91 (avisar y registrar) | Hecho: un aviso por período y el evento `SLA_VENCIDO` en el historial | `scheduler.py`, `notifications/events.py` | `test_scheduler.py` |
| RF-083 excepciones de SLA · parte de RN-92 | **Fuera de la fase** (`v0.6.0` o `v0.7.0`) | — | — |
| RF-084 generación de avisos · RN-94, RN-95 y RN-96 | Hecho, con una decisión: crear un ticket no avisa a nadie (RN-168) | `notifications/events.py`, llamado desde los servicios de tickets | `test_notification_events.py` |
| RF-085 centro de notificaciones · RF-086 estado de lectura · RN-93 | Hecho | `notifications/` (servicio, rutas y campana) | `test_notifications.py`, `test_notifications_routes.py` |
| RF-087 configurar eventos y destinatarios · RN-97 | **Fuera de la fase** (`v0.7.0`) | — | — |
| RN-58 y RN-59 cierre automático | Hecho (el plazo es una variable de entorno hasta `v0.7.0`) | `scheduler.py`, `tickets/lifecycle.py` (`close_automatically`) | `test_scheduler.py` |
| RN-85, RN-86 y RN-87 el SLA es del ticket, no bloquea y no depende de la carga | Hecho, por construcción | los períodos cuelgan del ticket; ninguna operación consulta el SLA para permitirse | `test_sla_business_rules.py` |
| RN-88 prioridad y continuidad | Hecho | `sla/periods.py`, `tickets/editing.py`, `notifications/events.py` | `test_sla_periods.py`, `test_sla_indicators_ui.py` |

Las tres cosas que quedan fuera no se perdieron ni se olvidaron: se decidieron al planificar la fase (ver «Decisiones de la fase») y siguen escritas más abajo con su destino. Dos requisitos tenían una forma de cumplirse más estricta de la que se eligió y conviene decirlo: RN-91 pedía *registrar* el incumplimiento y la primera versión de la fase solo lo dejaba deducible de las fechas (se cerró en esta entrega con `SLA_VENCIDO`), y RF-084 lista la creación entre los eventos que avisan, pero un aviso al crear un ticket no le dice nada a nadie (quien lo crea ya lo ve y quien lo atiende lo conocerá al asignarlo), así que se decidió no generarlo.

**Lo que la fase deja para las siguientes** (cada cosa con su destino): las excepciones de SLA (RF-083, con los dashboards de `v0.6.0` o la configuración de `v0.7.0`), la configuración de eventos y destinatarios de las notificaciones (RF-087 y RN-97, `v0.7.0`), el interruptor general del SLA (RN-165, `v0.7.0`), los avisos de la primera respuesta vencida y la política de retención de las notificaciones leídas (sin fase asignada) y la actualización en tiempo real de las notificaciones (después del MVP; hoy es un contador que se consulta cada 30 segundos).

### Criterio de salida

```text
✓ SLA se calcula en tiempo laboral
✓ el Administrador configura el calendario laboral y el SLA lo respeta
✓ sin calendario guardado se usa el predeterminado
✓ cambia según prioridad
✓ puede pausarse
✓ vuelve a continuar
✓ genera indicadores
✓ un ticket resuelto que nadie valida se cierra solo
✓ notificaciones aparecen
✓ usuario puede marcarlas como leídas
```

---

# 19. FASE 6 — Dashboards y carga de trabajo

**Semana:** 7  
**Versión:** `v0.6.0`

**Estado de ejecución:** implementada, validada e integrada en `main` (PR #46 a #55). 4175 tests automatizados (3965 al empezar la fase). Se implementó en 10 entregas pequeñas, cada una en su propia rama, con tests y Pull Request; la décima fue la revisión de toda la fase. Los tickets de demostración pasaron de 76 a 108.

### Entregas de `v0.6.0`

1. **Revisión de lo construido: backend/API y tests** ✓: el seed de tickets pasa a un paquete y sus funciones complejas se descomponen; las consultas del listado salen de `tickets/service.py` a `tickets/queries.py`; los endpoints JSON comparten forma de error y todas las respuestas llevan cabeceras de seguridad; `ruff.toml` fija un límite de complejidad; y los tests se ordenan. Sin migraciones.
2. **Revisión: README, PROJECT_CONTEXT y docs** ✓: el relato por entrega pasa a `14_historial_de_implementacion.md` y el README y `PROJECT_CONTEXT.md` quedan centrados en el estado actual.
3. **Listado: filtros de asignación** ✓: filtros por técnico, grupo, «sin asignar», «activos», «pendientes de mi revisión» y «cerrados desde», `sla=riesgo`, y las columnas Técnico(s) y Grupo para el personal. Son el destino de los enlaces de los dashboards.
4. **Dashboard del Solicitante** ✓: abiertos, en progreso, requieren tu revisión, cerrados recientes, tickets y notificaciones recientes (UI-002, RF-097).
5. **Carga de trabajo: consultas** ✓: por técnico, por grupo y sin asignar, con el aviso de sobrecarga informativo (RF-036 a RF-038).
6. **Carga de trabajo: pantalla** ✓ (UI-006): `/workload` para Técnico, Supervisor y Administrador.
7. **Dashboard operacional** ✓: contadores, tickets prioritarios, carga compacta y actividad reciente para el personal; «Mi trabajo» para el Técnico y un bloque administrativo para el Administrador (RF-093 a RF-096).
8. **Reasignación masiva: servicio** ✓ (RF-034 y RF-035, RN-30): mover los tickets de un técnico a otros con historial, auditoría y avisos.
9. **Reasignación masiva: pantalla** ✓ (UI-007): selección, resumen y confirmación, con la carga de cada destino a la vista (RF-033).
10. **Cierre de la fase** ✓: revisión de todo lo anterior, comprobación de escala y matriz de trazabilidad.

### Decisiones de la fase

Se tomaron al planificarla:

- **La reasignación masiva entra en esta fase** (dos entregas). Es alcance MVP y la nota de `v0.4.0` ya la asignaba aquí, aunque el alcance de la fase no la listaba.
- **Definiciones de las métricas.** *Abierto* es todo ticket no cerrado (un `Resuelto` sigue abierto, como en el listado). *Activo* (carga de trabajo) es el que no está `Resuelto` ni `Cerrado`. *Sin asignar* es un ticket activo sin técnico vigente. *Crítico* es el de prioridad `CRITICA`. *SLA en riesgo* es próximo a vencer más vencido. *Cerrados recientes* son los de los últimos 7 días. Un ticket con varios técnicos cuenta en cada uno y una sola vez en los totales.
- **Cada cifra coincide con el total del listado al que enlaza**, y un test lo comprueba para cada rol con los tickets de demostración.
- **Dashboard del Técnico:** el operacional global más un bloque «Mi trabajo». El Administrador ve el operacional más un bloque breve de indicadores administrativos. El Técnico ve la carga de todo el equipo, sin ranking.
- **Sin gráficos ni librerías nuevas:** cifras exactas (por ejemplo «nuevos hoy») y barras con CSS. Los gráficos se deciden en los reportes (`v0.8.0`).
- **Sobrecarga (RF-037):** variable de entorno `WORKLOAD_HIGH_ACTIVE_TICKETS` (10 por defecto; 0 la desactiva) hasta `v0.7.0`; es una insignia con texto, nunca notifica ni bloquea una asignación (RN-26).
- **Sin migraciones previstas.** Solo se añadiría un índice por `historial_ticket(fecha_hora)` si se mide que la actividad reciente lo necesita; sin caché.
- **Fuera de la fase,** con su destino: las excepciones de SLA (RF-083) y los pendientes sin fase (adjuntos al crear un ticket, advertencia de duplicados, liberar un bloqueo de edición, primera respuesta vencida, retención de notificaciones, el interruptor general del SLA y los parámetros en variables de entorno) van a `v0.7.0`; impacto y urgencia, después del MVP.

### Cierre de la fase (entrega 10)

Se revisó todo lo de `v0.6.0` y se comparó cada requisito de la fase con el código. Lo que se encontró y se hizo:

- **La matriz de trazabilidad destapó tres huecos reales** que los tests de cada entrega no podían ver, porque cada uno comprobaba lo que se había construido y no lo que se había prometido: los tickets *resueltos* de cada técnico (RF-036) se calculaban y no se mostraban; el dashboard del Técnico no traía sus tickets *en progreso* y *en espera* (RF-094); y el del Supervisor no tenía los tickets *por prioridad* (RF-095). Se completaron los tres, con enlace a su listado y su test de «la cifra es el total del listado».
- **Un error en la reasignación masiva:** quien dejó de ser Técnico (cambio de rol) conservaba sus tickets pero la pantalla de origen lo ofrecía y el servicio lo rechazaba (RN-104 y RN-137 piden poder redistribuir su trabajo). El técnico de origen es ahora cualquier usuario que aún tenga tickets asignados.
- **Escala (RNF-001).** Con ~20 000 tickets y 66 000 eventos, en una base de pruebas: dashboard del personal ~350 ms, carga de trabajo ~260 ms, reasignación 270 a 360 ms, listado de 35 a 190 ms y dashboard del Solicitante 45 ms, con un número de consultas que no crece con los datos. Medir sirvió: la carga de trabajo calculaba el resumen con un segundo recorrido completo del SLA que repetía el de los grupos; ahora lo suma de ellos (610 → 260 ms). Reasignar 500 tickets a la vez tarda ~3,2 s y se deja así (operación rara, por ticket a propósito).
- **Medido en una tabla temporal** para decidir el índice del historial en la entrega 7: la actividad reciente pasó de 79 ms a 0,09 ms con 250 000 eventos.
- **Limpieza:** un campo calculado y nunca mostrado se eliminó (`unassigned_at_risk`) y los que no se mostraban se usan; las funciones privadas que importaba otro módulo pasaron a ser públicas; y ninguna función supera la complejidad 12.

#### Matriz de trazabilidad

_Estado al cerrar esta fase. El estado actual de cada requisito está en [`15_trazabilidad_del_mvp.md`](15_trazabilidad_del_mvp.md)._

| Requisito | Estado | Dónde | Pruebas |
| --- | --- | --- | --- |
| RF-033 reasignar según la carga | Hecho | `/reassign` muestra la carga de cada destino, solo como dato | `test_reassignment_screen` |
| RF-034 reasignación masiva | Hecho | `tickets/reassignment.py`, `/reassign` | `test_ticket_reassignment`, `test_reassignment_screen` |
| RF-035 conservar el historial | Hecho | asignación cerrada y conservada, eventos con lote y motivo, una auditoría | `test_ticket_reassignment` |
| RF-036 / RN-27 información de carga | Hecho («sin actividad reciente» en `v0.8.0`, entrega 11) | `workload/queries.py`, `/workload` (asignados y activos, en progreso, en espera, críticos, SLA, resueltos y distribución por prioridad) | `test_workload_queries`, `test_workload_screen` |
| RF-037 / RN-28 sobrecarga informativa | Hecho como insignia con texto; **los avisos internos quedan para `v0.7.0`** | `WORKLOAD_HIGH_ACTIVE_TICKETS` | `test_workload_queries` |
| RF-038 carga consolidada | Hecho | `/workload` (técnicos, grupos y sin asignar) | `test_workload_screen` |
| RF-093 dashboard según el rol | Hecho | `main/routes.py` | `test_dashboard_requester`, `test_dashboard_staff` |
| RF-094 dashboard del Técnico | Hecho | «Mi trabajo» (activos, en progreso, en espera, críticos, SLA y resueltos en 7 días) | `test_dashboard_staff` |
| RF-095 dashboard del Supervisor | Hecho | contadores globales, sin asignar, carga por técnico, tickets por prioridad, SLA | `test_dashboard_staff` |
| RF-096 dashboard del Administrador | Hecho | bloque «Administración» | `test_dashboard_staff` |
| RF-097 dashboard del Solicitante | Hecho | `dashboard/requester.py` | `test_dashboard_requester` |
| RN-24 y RN-25 varios tickets por técnico y varios técnicos por ticket | Hecho | la suma por técnico puede superar al total, y la pantalla lo explica | `test_workload_queries` |
| RN-26 la carga no bloquea | Hecho | ninguna asignación mira la carga | `test_high_load_never_blocks_an_assignment` |
| RN-29 y RN-30 redistribución y reasignación masiva | Hecho | asignación individual y `/reassign` | `test_ticket_reassignment` |
| RN-104, RN-137 a RN-139 continuidad ante la ausencia de un técnico | Hecho | origen desactivado o que dejó de ser Técnico; no se pierde historial, comentarios ni archivos | `test_ticket_reassignment` |

**Queda fuera de la fase,** con su destino: los tickets «sin actividad reciente» (RF-036, RN-27) y los avisos internos de sobrecarga (RN-28), que necesitan decidir qué es «reciente» y quién recibe el aviso, y se resuelven con la configuración de `v0.7.0`.

### Dashboard Solicitante

- abiertos;
- en progreso;
- requiere revisión;
- cerrados recientes;
- tickets recientes;
- notificaciones.

### Dashboard operacional

- abiertos;
- sin asignar;
- críticos;
- fuera SLA;
- próximos SLA;
- en espera;
- tickets prioritarios;
- carga de trabajo;
- actividad reciente.

### Carga de trabajo

- tickets activos por técnico;
- grupo;
- críticos;
- SLA en riesgo;
- sin asignar.

### Reasignación masiva

Mover varios tickets de un técnico (por vacaciones, licencia o desvinculación) a uno o más técnicos en una sola operación, conservando el técnico anterior, el nuevo, la fecha, quién la ejecutó y qué tickets se movieron (RF-034 y RF-035). Es una pantalla distinta de la carga de trabajo: la carga se analiza, la reasignación modifica la distribución.

### Consideración

Un ticket puede tener varios técnicos.

Por tanto:

```text
suma de carga por técnico
≠ necesariamente total de tickets únicos
```

### Criterio de salida

Los dashboards reflejan datos reales de la base de datos y permiten navegar hacia los listados relacionados.

---

# 20. FASE 7 — Administración y Base de conocimiento

**Semana:** 8 y primera mitad de 9  
**Versión:** `v0.7.0`

**Estado de ejecución:** completada. Diez entregas (PR #56 a #65).

### Entregas de `v0.7.0`

1. **Revisión previa** ✓: auditoría de lo construido en las fases anteriores. El login deja de delatar qué usuarios existen por el tiempo de respuesta y vacía la sesión anterior, una consulta menos en cada pantalla (el rol viaja con el usuario), una única definición de los 14 parámetros numéricos (`settings.py`), limpieza de las subidas cortadas y documentación alineada. Sin migraciones.
2. **Tabla `configuracion`** ✓: modelo, migración, lectura (una consulta por petición, sin caché entre peticiones, para que el servidor web y el planificador vean siempre el valor vigente), auditoría de cada cambio y las variables de entorno como valor inicial. El tope de subida de Flask debe seguir al valor vigente.
3. **Pantalla de configuración** ✓ de los parámetros de sesión, contraseñas, comentarios, reapertura, cierre automático, archivos, carga alta y bloqueo de edición, y el interruptor general del SLA y del cierre automático.
4. **Configuración de notificaciones** ✓: qué eventos se envían y a quién, sin un motor de reglas, respetando que un Solicitante nunca recibe lo interno.
5. **Base de conocimiento: modelo y migración** ✓: artículos, vínculo con tickets y la columna de búsqueda de texto completo (`tsvector` en español con índice GIN).
6. **Base de conocimiento: pantallas** ✓: listado, búsqueda, detalle, borrador y publicado, destacados, con la visibilidad por rol resuelta en la consulta.
7. **Vínculo con tickets, promoción de una resolución (RF-104 y RF-105) y advertencia de posibles duplicados al crear un ticket (RF-061)** ✓, que comparten la búsqueda.
8. **Adjuntos al crear un ticket y liberación manual de un bloqueo de edición** ✓.
9. **Estructura y protecciones** ✓: sin cambios de comportamiento. Las dos pantallas más grandes y los dos módulos más largos divididos por responsabilidad, el código duplicado reunido y cuatro protecciones nuevas (esquema de las migraciones igual al de los modelos, rutas de la base de conocimiento, reglas del frontend e interruptores documentados). Sin migraciones.
10. **Cierre de la fase** ✓: correcciones de la auditoría, ubicación obligatoria (RF-019), comprobación de escala (~20 000 tickets), matriz de trazabilidad, documentación y etiqueta.

### Decisiones de la fase

Se tomaron al planificarla:

- **La configuración se lee de la base de datos una vez por petición** y no se guarda entre peticiones: el planificador es otro proceso y una caché dentro del servidor web no vería los cambios del Administrador (ni a la inversa).
- **La búsqueda de la base de conocimiento usa el texto completo de PostgreSQL** (diccionario en español e índice GIN, sin dependencias nuevas). Es más de lo que pedía el plan (`ILIKE`) pero evita rehacerla cuando se reutilice en la deflexión de tickets (`docs/13`, EVO-01).
- **Entran** los pendientes pequeños (adjuntos al crear un ticket, liberar un bloqueo de edición y el interruptor del SLA). **Se difieren** las excepciones de SLA (RF-083), los tickets «sin actividad reciente» y los avisos de sobrecarga, que necesitan reglas por decidir, y la retención (RF-110 y RF-123), que irá con los backups en `v0.8.0`.

### Cierre de la fase (entrega 10)

Se revisó toda la fase: se midió a escala, se recorrieron las pantallas en busca de errores, se compararon los requisitos con el código y se corrigió lo que apareció. La entrega 9 ya había dejado el código ordenado, sin cambios de comportamiento.

- **La matriz de trazabilidad destapó un requisito sin hacer:** la ubicación obligatoria al crear un ticket (RF-019 y RF-116), que `docs/11` daba por «más adelante» y nadie había retomado. Ahora es un interruptor de la pantalla «Creación de tickets» (que reúne también la advertencia de duplicados), solo se exige mientras haya ubicaciones activas y no es retroactivo (RN-177).
- **Cuatro errores que ningún test veía:** el tamaño máximo de un archivo se mostraba como «0 MB» por debajo de 1 MB (y 1,5 MB como «2 MB»), porque había tres formas distintas de escribirlo; `sla-status` decía «la prioridad no tiene una política activa» con el SLA apagado; `sla-status` y el aviso de transiciones de `seed-demo-tickets` fallaban al redirigir su salida en Windows por un carácter (`→`) que la consola no sabe escribir; y en el detalle de un grupo los dos selectores compartían el mismo `id`, así que la etiqueta del segundo nombraba al primero.
- **Un hueco de diseño:** el editor de artículos no mostraba el estado editorial que pide UI-011.
- **Escala (RNF-001).** Con unos 20 000 tickets, 67 000 eventos, 5000 artículos y 24 000 avisos en una base de pruebas: el aviso de duplicados al crear un ticket tarda unos 410 ms para el personal (90 ms para un Solicitante, que ve menos tickets), el dashboard del personal 350 ms, la reasignación 275 ms, la carga de trabajo 270 ms, el listado entre 30 y 205 ms según el filtro, y la base de conocimiento (portada, búsqueda, detalle y gestión) menos de 20 ms. El número de consultas no crece con los datos. Se probó calcular el estado del SLA con una sola subconsulta por ticket y no mejoró, así que se dejó como estaba.
- **Recorrido automático de 162 pantallas** con los cuatro roles sobre esos datos: ningún error del servidor y un solo problema de accesibilidad (el de Grupos).
- **Protecciones nuevas:** que todo texto que escriben los comandos pueda salir por la consola de Windows y las pruebas de cada corrección. Como en cada entrega, se comprobaron con mutaciones.

#### Matriz de trazabilidad

_Estado al cerrar esta fase. El estado actual de cada requisito está en [`15_trazabilidad_del_mvp.md`](15_trazabilidad_del_mvp.md)._

| Requisito | Estado | Dónde | Pruebas |
| --- | --- | --- | --- |
| RF-019 / RF-116 ubicación obligatoria · RN-177 | Hecho en el cierre | `LOCATION_REQUIRED`, «Creación de tickets», `tickets/service.py` (`location_required`) | `test_ticket_location_required` |
| RF-053 validación y cierre automático | Hecho: activación, plazo y avisos; la unidad es fija (horas corridas) y no hay «condiciones de aplicación» | «Cierre y reapertura», `scheduler.py` | `test_settings_screens`, `test_scheduler` |
| RF-061 posibles duplicados · RN-175 | Hecho | `tickets/similar.py`, «Creación de tickets» | `test_duplicate_warning` |
| RF-087 y RF-121 configuración de notificaciones · RN-97, RN-172 | Hecho como catálogo que se apaga y enciende | `notifications/preferences.py`, `/admin/notifications` | `test_notification_settings` |
| RF-102 gestión de artículos · RN-173 | Hecho; se desactivan, no se borran | `knowledge/service.py`, `/knowledge/...` | `test_knowledge_model`, `test_knowledge_screens` |
| RF-103 artículos públicos y privados | Hecho; la visibilidad se decide en la consulta | `knowledge/queries.py` | `test_knowledge_model` |
| RF-104 vínculo con tickets · RN-174 | Hecho | `tickets/knowledge_links.py` | `test_ticket_knowledge` |
| RF-105 solución convertida en conocimiento | Hecho (borrador desde la resolución) | `/knowledge/new?ticket=<n>` | `test_ticket_knowledge` |
| RF-113 área de configuración | Hecho | hub de administración y `/admin/settings/<grupo>` | `test_layout`, `test_settings_screens` |
| RF-114, RF-115 y RF-117 categorías, prioridades y grupos | Hecho en fases anteriores; nivel y tono de las prioridades, fijos por diseño | `/admin/...`, `/groups` | `test_catalogs*`, `test_groups*` |
| RF-118 estados y transiciones | Hecho; el tono de los estados llegó en `v0.9.0` y el orden quedó fijo por decisión | `/admin/states` | `test_states_admin`, `test_state_tones` |
| RF-119 configuración de SLA · RN-165 | Hecho, con el interruptor general | `/admin/sla` | `test_sla_switch` |
| RF-120 cierre y reapertura | Hecho | «Cierre y reapertura» | `test_settings_screens` |
| RF-122 archivos | Hecho: tamaño y cantidad; los tipos permitidos son fijos por seguridad | «Archivos» | `test_settings_screens`, `test_ticket_create_uploads` |
| RF-126 configuración inicial | Hecho | `seed-catalogs`, valores por defecto de `settings.py` | `test_migrations` |
| RF-110 y RF-123 retención | **Fuera de la fase** (`v0.8.0`, con los backups) | — | — |
| RF-083 excepciones de SLA | **Fuera de la fase** (sin fase asignada) | — | — |

**Queda fuera de la fase,** con su destino: la retención (RF-110 y RF-123), con los backups de `v0.8.0`; las excepciones de SLA (RF-083), los tickets «sin actividad reciente» (RF-036, RN-27) y los avisos internos de sobrecarga (RN-28), que necesitan reglas que todavía no se han decidido y quedan sin fase asignada; y el color y el orden de los estados, con el pulido visual de `v0.9.0`.

## 20.1. Administración

Implementar CRUD/configuración necesaria para:

- usuarios;
- grupos;
- categorías;
- prioridades;
- ubicaciones;
- SLA;
- archivos;
- cierre/reapertura;
- notificaciones internas.

Las configuraciones más avanzadas podrán incorporarse progresivamente.

En esta fase se crea la tabla `configuracion`; los valores de sesión y autenticación que hasta entonces se leen de variables de entorno pasan a ser sus valores iniciales.

## 20.2. Base de conocimiento

Implementar:

- categorías;
- artículos;
- búsqueda;
- destacados;
- recientes;
- detalle;
- borrador/publicado cuando corresponda;
- creación/edición según permiso;
- publicación según permiso;
- advertencia de posibles tickets duplicados al crear uno (RF-061): sin bloquear la creación, muestra tickets abiertos parecidos (título y categoría, reciente) con búsqueda por palabras (`ILIKE`), la misma que usará la base de conocimiento. La sensibilidad se configura con la tabla `configuracion`.

### Criterio de salida

El Solicitante puede:

```text
buscar solución
→ leer artículo
→ si no resuelve
→ crear ticket
```

---

# 21. FASE 8 — Reportes, auditoría y backups

**Segunda mitad de semana 9 y semana 10**  
**Versión:** `v0.8.0`

**Estado de ejecución:** completada. Doce entregas (PR #66 a #77).

### Entregas de `v0.8.0`

1. **Revisión previa** ✓: auditoría de lo construido y refuerzo de seguridad. El bloqueo por intentos fallidos ya no se puede saltar con intentos en paralelo (la fila del usuario se bloquea). La forma de la identidad tiene una sola definición, que también aplica `create-admin`, ahora auditado. `sla-rebuild` deja rastro. El logout vacía la sesión. Hay un log por proceso (la rotación fallaba en Windows), arranque seguro en producción (clave larga y sin modo depuración), una cookie de sesión que no delata el framework, páginas de error para cualquier código y cuatro cabeceras más. Guardianes nuevos: claves foráneas sin cascada y tablas de eventos de solo añadir. Sin migraciones.
2. **Velocidad de la suite** ✓, sin cambios de comportamiento: conexiones reutilizadas entre tests, Argon2id barato solo en los tests (con sus parámetros de producción ahora explícitos y vigilados), el seed buscando sus tickets en una consulta y las pruebas monolíticas repartidas. De 6 min 54 s a 4 min 12 s (−39 %). La instantánea de los catálogos se midió y se descartó: unos 7 s a cambio de una restauración frágil.
3. **Eventos de autenticación** ✓ (`eventos_autenticacion`, docs/09 9.3; RN-178): inicio de sesión correcto y fallido (con su causa interna, nunca mostrada), bloqueo, cierre y expiración de la sesión y contraseña actual equivocada. Con ellos, un **límite de intentos fallidos por equipo** (`LOGIN_MAX_FAILED_PER_IP`) que frena a quien prueba pocas contraseñas en muchas cuentas, y la actividad de acceso de cada cuenta en «Mi cuenta». Migración `create_auth_events_table`.
4. **Pantalla de auditoría** ✓ (UI-027, RF-108, RF-109): tres pestañas (administrativa, accesos y tickets), con filtros validados, solo para el Administrador. Medida con unas 250 000 filas por registro, por debajo de 220 ms, sin índices nuevos.
5. **Reportes: consultas** ✓ (RF-098, UI-012, RN-179): cifras comparadas con el período anterior, desgloses por estado, categoría y prioridad, tiempo de resolución por semana (media y mediana, tiempo corrido) y resumen por técnico. Cada cifra se cuenta con las mismas condiciones del listado, y su enlace se lee de vuelta como los mismos filtros. El listado ganó el filtro por fecha de resolución. Medido con unos 20 000 tickets: un año en 310 ms, sin índices nuevos.
6. **Reportes: pantalla** ✓ (UI-012): `/reports` para el personal, con el período, los filtros, cuatro cifras comparadas con el período anterior, gráficos dibujados en el servidor (barras HTML y una línea SVG con su tabla equivalente, sin librerías ni JavaScript) y la tabla por técnico sin rankings. Cada cifra se comprueba abriendo su enlace al listado. Un año con unos 20 000 tickets se muestra en 349 ms.
7. **Exportación CSV y XLSX** ✓ (RF-099 a RF-101, RN-180) del listado, los reportes y la auditoría, con los mismos filtros, columnas y permisos que cada pantalla. Las fórmulas se neutralizan: se comprobó que `openpyxl` convierte por su cuenta en fórmula un texto que empieza por `=`. Cada exportación queda en la auditoría y el máximo es de 50 000 filas. Con unos 20 000 tickets, el listado se exporta en 4 s (eran 62 s antes de decidir el SLA en SQL).
8. **Respaldos** ✓ (RF-127, RNF-038 a RNF-040, RNF-043, RN-181): comandos `backup-create`, `backup-verify` y `backup-list`. Un `.zip` con el volcado de `pg_dump` y los adjuntos, sacados de una misma foto de la base (`--snapshot`), un manifiesto con el SHA-256 de cada archivo firmado con una clave derivada de `SECRET_KEY` y la huella del paquete al lado. La verificación no necesita la base. La contraseña nunca llega a la línea de comandos ni al entorno de `pg_dump`. Sin migraciones.
9. **Restauración y estado del sistema** ✓ (RF-128, RF-130, RNF-037, RNF-041, RNF-042, UI-028, UI-029, RN-182): `backup-restore` comprueba el respaldo, la revisión de migraciones, el esquema y que no haya nadie conectado, pide escribir el nombre de la base y respalda lo actual. Restaura la base en una sola transacción de `psql` (si algo falla, queda como estaba), cambia los adjuntos y cierra todas las sesiones. Hay dos pantallas de solo lectura, Respaldos y Estado del sistema, y el planificador deja un latido en cada pasada. Sin migraciones.
10. **Retención** ✓ (RF-110 a RF-112, RF-123, RN-183): cuatro políticas en `configuracion`, apagadas por defecto y ejecutadas por el planificador en cada pasada: las notificaciones leídas, el registro de accesos, el archivo de los adjuntos eliminados (la fila se conserva) y los respaldos más antiguos. Los tickets, el historial y la auditoría se conservan siempre. La pantalla muestra lo que cada política borraría hoy. Una migración (`add_file_purge_date_to_attachments`).
11. **Tickets «sin actividad reciente»** ✓ (RN-27, RF-036, RN-184): en trabajo, creados hace más de N días (7, configurable; 0 la apaga) y sin ninguna acción del personal en ese tiempo. Los comentarios del solicitante y los eventos del sistema no cuentan. Se muestran en la carga de trabajo (tarjeta y columnas por técnico y grupo, cada cifra el total de su listado) y como filtro del listado para el personal. Solo informa. Sin migraciones.
12. **Cierre de la fase** ✓: revisión completa de esta fase y de las anteriores (ver abajo). Ninguna espera con la base es indefinida: reserva de conexiones configurable y comprobada, tiempos máximos por consulta, bloqueo y transacción inactiva, y 503 «inténtalo en unos segundos» cuando la base no atiende. Las exportaciones leen una sola foto de la base (antes podían repetir o perder filas) y hay como mucho dos a la vez. El SLA en riesgo se decide en una sola pasada. Escala con unos 20 000 tickets y prueba de carga con 100 personas a la vez. Sin migraciones.

### Cierre de la fase (entrega 12)

Se revisó la fase y, además, lo construido en las anteriores: se auditó el código completo buscando errores, problemas de rendimiento y esperas que pudieran dejar colgada la aplicación con mucha gente a la vez. Se midió antes de cambiar.

- **Ninguna espera con la base es indefinida** (`database.py`, `docs/10` 135.1): `pool_pre_ping`, una reserva de conexiones configurable y tres tiempos máximos en cada conexión (consulta, espera de un bloqueo y transacción inactiva). Una base saturada o caída responde 503 con `Retry-After` y un texto que invita a reintentar (RNF-007), y la página de error ya no consulta la base: antes, si el error venía de ella, la página de error volvía a fallar. Los errores de SQL tampoco llevan ya sus valores al log (`hide_parameters`).
- **Un error real en las exportaciones:** al leer por tramos, un ticket o un evento creado a mitad de la exportación desplazaba las filas y una salía dos veces y otra ninguna. Ahora todo ocurre en una sola foto (`REPEATABLE READ`) y hay como mucho dos exportaciones a la vez por proceso.
- **`create-admin`** ya no deja una transacción abierta mientras la persona escribe.
- **El SLA en riesgo en una sola pasada** (`sla_risk`, con su prueba de equivalencia): con unos 20 000 tickets, de los que 16 926 están en trabajo, el dashboard del personal pasó de 337 a 261 ms, la carga de trabajo de 268 a 189 ms, la reasignación de 272 a 182 ms y el listado «SLA en riesgo» de 210 a 129 ms.
- **Escala y concurrencia (RNF-001 a RNF-003).** Se recorrieron 1007 pantallas con los cuatro roles sobre esos datos, sin un error del servidor (mediana 12 ms, p95 42 ms). Con un servidor de hilos, 25 personas a la vez y sin pausas entre clics recibieron 45 respuestas por segundo, con mediana de 0,5 s y ningún error. Con 100 personas, el mismo rendimiento, esperas más largas y una sola respuesta «ocupado», sin caídas.
- **Auditoría estática** con reglas adicionales de Ruff (seguridad, errores frecuentes, rendimiento): ningún hallazgo real. Ninguna función supera la complejidad 12.

#### Matriz de trazabilidad

_Estado al cerrar esta fase. El estado actual de cada requisito está en [`15_trazabilidad_del_mvp.md`](15_trazabilidad_del_mvp.md)._

| Requisito | Estado | Dónde | Pruebas |
| --- | --- | --- | --- |
| RF-098 reportes operativos · RN-179 | Hecho; solo el personal, el Técnico solo con su fila | `reports/`, `/reports` | `test_report_queries`, `test_report_screen` |
| RF-099 a RF-101 exportación CSV y XLSX con los filtros · RN-180 | Hecho, con una sola foto de la base y como mucho dos a la vez | `exports.py`, `/tickets/export`, `/reports/export`, `/admin/audit/export` | `test_exports` |
| RF-106 y RF-107 historial del ticket | Hecho en fases anteriores; consultable entero en la pestaña Tickets de la auditoría | `tickets/history.py`, `/admin/audit` | `test_ticket_history`, `test_audit_screen` |
| RF-108 y RF-109 auditoría administrativa y su consulta · RNF-024, RNF-025 | Hecho, solo el Administrador | `audit/`, `/admin/audit` | `test_audit`, `test_audit_screen` |
| RF-110, RF-111, RF-112 y RF-123 retención · RN-105 a RN-110, RN-183 · RNF-044 a RNF-047 | Hecho para notificaciones leídas, accesos, archivos de adjuntos eliminados y respaldos; tickets, historial y auditoría en «Mantener» fijo; «Archivar», después del MVP; los logs, con su rotación | `retention.py`, `/admin/settings/retencion` | `test_retention` |
| RF-127 respaldo manual · RNF-038 a RNF-040, RNF-043 · RN-181 | Hecho, por comandos | `backups/`, `backup-create`, `backup-verify` | `test_backups` |
| RF-128 restauración controlada · RNF-041, RNF-042 · RN-182 | Hecho, por comando y probada | `backup-restore` | `test_restore` |
| RF-129 registro de errores · RNF-032 a RNF-036 | Hecho: un log por proceso, con rotación; una base que no atiende queda registrada sin datos | `logging_config.py`, `errors.py` | `test_logging`, `test_database_limits` |
| RF-130 indicadores de estado · RNF-037 | Hecho: `/health` público y **Estado del sistema** para el Administrador | `system/status.py`, `/admin/system` | `test_system`, `test_system_status` |
| RNF-015 y RNF-022 eventos de autenticación · RN-178 | Hecho, con el límite por equipo | `auth/events.py` | `test_auth_events` |
| RNF-001 a RNF-003 tiempo de respuesta, consultas y concurrencia | Medido con unos 20 000 tickets y 100 personas a la vez | `docs/10` (135.1) | `test_pages_smoke`, `test_request_cost` |
| RNF-006 y RNF-007 errores no críticos y fallos de la base | Hecho en el cierre: tiempos máximos y 503 sin detalles técnicos | `database.py`, `errors.py` | `test_database_limits` |
| RF-036 / RN-27 tickets «sin actividad reciente» · RN-184 | Hecho | `tickets/queries.py` (`inactive_condition`), `/workload` | `test_inactive_tickets` |
| RN-28 avisos de sobrecarga | Cubierto con la marca «Carga alta»; las notificaciones, después del MVP | `/workload`, dashboards | `test_workload_screen` |
| RF-083 excepciones de SLA | **Fuera de la fase** (después del MVP) | — | — |

**Queda fuera de la fase,** con su destino: las excepciones de SLA (RF-083), «Archivar» como acción de retención (RF-111) y los avisos de sobrecarga como notificación (RN-28), después del MVP.

### Decisiones de la fase

Se tomaron al planificarla:

- **XLSX con `openpyxl`,** como preveía `docs/10` (sección 95), en modo de solo escritura. El CSV va en UTF-8 con BOM, separado por comas. En los dos se neutralizan las celdas que empiezan como una fórmula (`=`, `+`, `-`, `@`), para que abrir una exportación no ejecute nada.
- **Los reportes son del personal.** El Supervisor y el Administrador los ven completos. El Técnico ve la misma pantalla, pero en el resumen por técnico solo su propia fila: UI-012 pide no comparar personas. El Solicitante no tiene acceso.
- **Tiempo de resolución:** tiempo corrido desde la creación hasta la resolución, con media y mediana calculadas en SQL. La mirada en tiempo laboral ya la da el cumplimiento del SLA.
- **Eventos de autenticación:** se registran el inicio de sesión correcto y el fallido, el bloqueo, el cierre y la expiración de la sesión. El cambio de contraseña sigue en la auditoría, sin duplicarlo. El texto escrito como usuario solo se guarda si tiene forma de username (alguien pudo escribir ahí su contraseña). La retención sugerida es de 365 días, desactivada hasta que el Administrador la active (RN-106).
- **Los respaldos se crean y se restauran solo por comandos.** La web los consulta pero no los ejecuta. No hay tabla `historial_backups`: la carpeta de respaldos con sus manifiestos es la fuente de verdad, y la auditoría registra cada creación y restauración. Con la tabla, el propio volcado contendría su fila «en progreso» y al restaurarlo quedaría así para siempre. Se aparta de `docs/09` (29.1).
- **No hace falta un modo de mantenimiento para respaldar.** `pg_dump` saca una foto consistente de la base, y los adjuntos confirmados nunca se borran del disco: si se copian después del volcado, están todos los que la base referencia.
- **La retención se guarda en `configuracion`,** como los demás parámetros, sin la tabla `politicas_retencion`. Se aplica a las notificaciones leídas, los eventos de autenticación, los archivos de adjuntos ya eliminados y el número de respaldos que se conservan. Los tickets, el historial y la auditoría quedan en «Mantener» fijo durante el MVP (RN-110 y RN-141), y «Archivar» pasa a después del MVP. Se aparta de `docs/09` (27.1).
- **Las excepciones de SLA (RF-083) pasan a después del MVP.** Las acciones manuales sobre el SLA ya quedan registradas: el cambio de prioridad con su motivo, el interruptor, las políticas y `sla-rebuild`. Y el Supervisor puede pausar el reloj poniendo el ticket «En espera». Una pausa manual aparte tocaría el motor de períodos, la reconstrucción desde el historial y la equivalencia entre SQL y Python.
- **Los avisos de sobrecarga (RN-28)** se dan por cubiertos con la marca «Carga alta» de los dashboards y de la carga de trabajo (la regla dice «podrá informar»). Las notificaciones de sobrecarga pasan a después del MVP.

## 21.1. Reportes

Implementar:

- KPIs;
- estado;
- categoría;
- prioridad;
- tiempo de resolución;
- resumen por técnico;
- filtros.

Evitar un diseñador dinámico de reportes.

## 21.2. Auditoría

La tabla `auditoria_administrativa` ya existe desde `v0.2.0` y registra las acciones sobre usuarios. En esta fase se incorpora la pantalla de consulta, `eventos_autenticacion` y el registro del resto de acciones. Registrar y consultar como mínimo:

- cambios de estado;
- asignaciones;
- prioridad;
- notas/comentarios cuando corresponda;
- cambios administrativos relevantes.

## 21.3. Backups

Implementar scripts operativos para:

```text
PostgreSQL
+
uploads
+
manifest
```

La UI completa de restauración no es requisito prioritario de esta fase.

### Criterio de salida

```text
✓ métricas reales
✓ reportes responden a filtros
✓ auditoría consultable
✓ backup generado correctamente
✓ procedimiento de restauración documentado/probado
```

---

# 22. FASE 9 — Calidad visual, responsive y accesibilidad

**Semana:** 11  
**Versión:** `v0.9.0`

**Estado de ejecución:** completada. Nueve entregas, ocho del plan y una mejora fuera de él (PR #78 a #86). 5447 tests automatizados.

Aunque el Design System debe aplicarse durante todo el proyecto, esta fase realizará la revisión global.

### Entregas de `v0.9.0`

1. **Revisión previa** ✓: auditoría de todo lo construido antes de tocar lo visual, midiendo antes de cambiar. Un sondeo con valores extremos encontró errores 500 en unas veinte pantallas (números que no caben en un `bigint`, el carácter nulo, fechas en el límite del calendario): ahora lo que llega del navegador nunca llega crudo a una consulta. La casilla «marcar todos» de la reasignación nunca había funcionado (dos scripts declaraban el mismo nombre): todo el JavaScript pasa a módulos. La política de contenido ya no admite estilos en línea, los estáticos se guardan un año con la huella de su contenido (antes cada navegación revalidaba unos 16 archivos), la barra lateral contraída ya no se anima al cargar cada página y la carga de los catálogos pasó de 62 a 21 consultas. Llegan los **tests en un navegador de verdad** (Playwright, con el Edge del equipo). Sin migraciones.
2. **Tokens y tema oscuro preparado** ✓: los 95 colores escritos a mano pasan a tokens `--wd-*` (de 20 a 75, agrupados por función) y Bootstrap toma sus colores de ellos. El tema claro no cambia: capturas idénticas, ningún color calculado distinto en 13 416 elementos y las 605 declaraciones resuelven al mismo valor. Un ensayo del tema oscuro en el navegador da otro valor a cada token en cada pantalla y comprueba que todo lo sigue, salvo los componentes de Bootstrap con paleta propia, que pasan a la entrega 4. Sin migraciones.
3. **Color de los estados (RF-118)** ✓: estados y prioridades guardan un tono de una paleta cerrada de ocho, no un hexadecimal, y la insignia, los reportes y la carga de trabajo lo leen de ahí (antes cada uno decidía por el código, y no coincidían). El Administrador elige el tono de cada estado, nunca el de otro ni el rojo; «Nuevo» pasa a azul grisáceo. Con una migración.
4. **Accesibilidad** ✓: contraste AA en cada pantalla (la primera auditoría encontró 670 textos por debajo, ahora ninguno), campos con borde visible, foco sólido, la ayuda y el error de cada campo asociados a él, «Saltar al contenido», controles de al menos 24 px o bien separados y «reducir movimiento». Los componentes de Bootstrap con paleta propia pasaron a los tokens. Sin migraciones.
5. **Responsive y estados vacíos** ✓: cada pantalla a 375, 768 y 992 px sin desplazamiento horizontal (antes, ocho desplazaban toda la página en el móvil), las tablas como tarjetas, un componente común de estado vacío y la búsqueda en móvil. Sin migraciones.
6. **Rediseño, archivos y sugerencias** ✓: una pasada visual sobre todo el sistema (superficies blancas, sombras y radios por escala, cabeceras, tablas, insignias con punto, barra lateral, login en dos columnas), los avisos de éxito como toast, «Guardando…» sin doble envío y la transición entre páginas. El detalle del ticket pasa a pestañas (Conversación, Archivos e Historial), con un compositor que se tiñe en la nota interna, la tarjeta del solicitante y la línea de tiempo. Los archivos admiten comprimidos y WebP, se suben arrastrando (y con la cámara en el celular) con progreso real, las imágenes se ven en un visor propio y se descargan todos en un ZIP. La base de conocimiento se rediseña y sus artículos se sugieren al escribir el título de un ticket (EVO-01). Absorbe la antigua entrega 7. Sin migraciones ni dependencias.
7. ~~Pestañas del detalle del ticket~~: absorbida por la entrega 6.
8. **Confirmaciones en un modal** ✓, como mejora progresiva: el modal muestra la pantalla de confirmación de siempre y envía su mismo formulario; los errores se ven en el mismo modal. De paso se corrigió la subida con progreso de la entrega 6, que dejaba la página sin JavaScript. Sin migraciones ni dependencias.
9. **Cierre de la fase** ✓: revisión de toda la fase (ver «Cierre de la fase»). La hoja de estilos principal partida en estructura, componentes y archivos; el CSS sin uso fuera; la ruta de navegación coherente en toda la administración; la documentación alineada con lo construido; escala con unos 20 000 tickets y 5000 artículos. Sin migraciones.

### Decisiones de la fase

Se tomaron al planificarla:

- **Contraste AA aunque cambie un poco el tema claro:** el rojo y el verde de los botones se oscurecen (`#dc2626` y `#15803d`), el foco pasa a azul sólido y el gris secundario se oscurece solo sobre el fondo de la aplicación (`#5b6b80`). Con capturas antes y después.
- **Tests en el navegador con Playwright,** solo para desarrollo: usa el Edge instalado (no descarga navegadores) y, sin él, esas pruebas se saltan.
- **El orden de los estados no se configura:** es el del ciclo de vida (Nuevo → Cerrado) y el código lo usa como tal (la pantalla de transiciones, la comprobación del flujo). Se aparta de RF-118, que lo preveía configurable.
- **«Nuevo» en azul grisáceo,** distinto del gris de «Cerrado», como pide `docs/11` (27.2).
- **Las confirmaciones, en un modal que carga la misma pantalla de confirmación:** sin JavaScript (o si algo falla) se abre la pantalla de siempre, y el envío es el mismo. Editar el ticket y cambiar la prioridad siguen siendo pantallas, por el bloqueo de edición. No se usa el panel lateral (offcanvas): la asignación tiene tres formularios y «Más filtros» ya funciona plegado.
- **Sin esqueletos de carga** (`docs/11`, sección 25): las páginas llegan completas del servidor y no hay nada que se cargue después.
- **Dónde animar:** solo lo que ayuda a entender qué pasó (el botón que guarda, el aviso que llega, la pestaña elegida, lo recién publicado), siempre respetando el movimiento reducido. Nunca las cifras, las insignias de SLA ni los errores. Las barras de los reportes crecen una vez al cargar (entrega 6), sin animación con «reducir movimiento».

Y al planificar la entrega 6:

- **Nada externo:** sin fuentes nuevas (se mantiene la del sistema), sin librerías (el visor de imágenes, la subida y las pestañas son propios) y sin descargas.
- **La paleta clara cambia a propósito en un punto:** las tarjetas pasan de `#FCFCFD` a blanco puro sobre el fondo de siempre, con una escala de sombras y radios. El guardián `LIGHT_THEME` se actualizó a sabiendas.
- **EVO-01 entra al MVP:** sugerir artículos mientras se escribe el título de un ticket.
- **Las categorías llevan un icono genérico** (`bi-folder2`), sin migración.
- **No se implementan:** editor enriquecido o Markdown (el contenido es texto plano, RN-173), menciones, plantillas de respuesta y registro de horas (quedan como EVO-35 a EVO-37), un botón «pausar» (ya existe «Poner en espera», que pausa el SLA), insignias que cambian el estado con un clic (romperían la confirmación), reutilizar adjuntos de otros tickets (cruza la visibilidad), miniaturas generadas en el servidor (pedirían Pillow) y la vista previa de PDF.

### Revisión previa (entrega 1)

Se revisó todo lo construido hasta `v0.8.0`, midiendo antes de cambiar:

- **Valores extremos que llegaban a la base.** Un sondeo encontró errores 500 en unas veinte pantallas: un número que no cabe en un `bigint` en una ruta (`/users/99999999999999999999`), en la página (`?page=`) o en un campo oculto (la versión, que es un `integer`); el carácter nulo, que PostgreSQL no admite en un texto, en búsquedas, formularios y el propio inicio de sesión; y una fecha en el límite (`hasta=9999-12-31`, cuyo día siguiente no existe). Ahora las rutas tienen su número acotado (`IdConverter`: fuera de rango, un 404 como un id que no existe), los ids, las páginas y las fechas de la URL se leen con un solo ayudante cada uno (había tres copias de la lectura de fechas y cinco de la de páginas), los números de los formularios caben en un `integer` y una petición con el carácter nulo se rechaza con 400 antes de que nada la lea.
- **El JavaScript, en módulos.** Dos scripts clásicos que declaraban el mismo nombre en la misma página hacían que el segundo no se ejecutara: «marcar todos» de la reasignación nunca había funcionado. Un módulo tiene su propio ámbito. El inicio de sesión dejó su copia del botón «Mostrar contraseña» y usa el componente común, y la pantalla de edición avisa si la sesión termina con ella abierta.
- **La política de contenido, sin estilos en línea.** El largo de una barra es una clase (`sizes.css`) y el color de una prioridad se ve en su insignia, así que los estilos ya no admiten `'unsafe-inline'`. La descarga de un adjunto lleva además su propia política, `sandbox`.
- **La caché con huella.** Los estáticos se servían con `no-cache` y cada navegación revalidaba unos 16 archivos. Ahora la URL lleva la huella del contenido y se guardan un año. El tipo de cada archivo ya no depende del registro de Windows: con `.js` registrado como `text/plain`, ningún script se ejecutaría.
- **La barra lateral contraída** se aplica antes de pintar (un script mínimo en el `<head>`): antes podía pintarse ancha y encogerse en cada navegación.
- **La carga de los catálogos** buscaba cada código por separado: de 62 a 21 consultas (y de 27 a 15 ms), en `seed-catalogs` y en cientos de tests.
- **Las cuatro páginas independientes** (layout principal, inicio de sesión, cambio de contraseña obligatorio y error) comparten una base, `layouts/base.html`.
- **La suite:** las descargas y las subidas grandes dejaban archivos abiertos, que en Windows impiden limpiar la carpeta temporal, y esos avisos ahora siempre se muestran. Llegan los tests en un navegador de verdad: cada pantalla con cada rol sin errores de JavaScript ni violaciones de la política, y una prueba por script.
- **Dependencias al día:** psycopg 3.3.9 y tzdata 2026.6 (la base de zonas horarias), además de pytest y Ruff.
- **Escala:** con unos 20 000 tickets, 366 pantallas medidas con los cuatro roles responden con mediana de 12,6 ms y p95 de 175 ms, sin errores. Medido y dejado como está: el riesgo de SLA se calcula dos veces en la carga de trabajo (unirlo ahorraría unos 30 ms), el dashboard ordena los tickets prioritarios arrastrando filas anchas (unos 25 ms) y el tamaño de la base en «Estado del sistema» tarda unos 110 ms en Windows.

### Tokens (entrega 2)

- **Del número al nombre.** Los 95 colores que quedaban en `theme.css`, `layout.css`, `auth.css` y `errors.css` (unos 60 valores distintos) son tokens de `app.css`, con su valor de siempre y un nombre por su función: el fondo de la barra lateral es `--wd-sidebar-bg`, no «gris 900». Los tonos de las insignias y los avisos (`--wd-tone-red-bg`, `--wd-tone-red-text`...) se preparan ya para el color de los estados de la entrega 3. Bootstrap pide algunos colores como tres números para sus transparencias: también son tokens (`--wd-primary-rgb`), con un test que comprueba que coinciden con su color.
- **La prueba de que nada cambió.** 50 capturas con las hojas de `main` y con las nuevas (48 idénticas byte a byte; las dos de «Estado del sistema» cambian solas de una pasada a otra), los colores calculados de 13 416 elementos (ninguno distinto) y las 605 declaraciones con los tokens sustituidos, que cubren también el ratón encima, el foco y el botón pulsado (todas iguales).
- **El ensayo del tema oscuro.** Un test de navegador da otro valor a cada token en cada pantalla, con cada rol, y mira qué queda pintado como antes. Encontró dos cosas: el texto blanco de los botones principal y destructivo lo ponía Bootstrap (ahora es `--wd-on-primary`, el mismo blanco) y el velo del menú móvil también (ahora `--wd-backdrop`). Y destapó lo que esta entrega no puede tocar sin cambiar lo que se ve: algunos componentes de Bootstrap llevan su paleta escrita en su propia hoja, y su azul (`#0d6efd`) no es el de WorkDesk (`#1d4ed8`). Los usan las casillas marcadas, los botones con borde azul o rojo, las pestañas, la paginación, los avisos y el gris secundario. Pasan a la entrega 4, la del contraste, que ya cambia colores con capturas de antes y después (`docs/11`, 41.1).
- **Guardianes nuevos:** ningún color fuera de `app.css` (tampoco los tres números ni los nombres), ningún token usado sin definir ni definido sin usar, cada `-rgb` igual a su color, Bootstrap solo con tokens, los colores del tema claro fijados en el test y la lista de pendientes de Bootstrap, que pide quitar cada uno cuando se resuelva. Las 11 mutaciones se detectan.

### Color de los estados (entrega 3)

- **Lo que había.** `estados.color` y `prioridades.color` guardaban un hexadecimal que nada usaba: la insignia, las barras de los reportes y las de la carga de trabajo tenían cada una su mapa de código a color, y no coincidían («Alta» era naranja en la insignia y ámbar en los gráficos). «Nuevo» y «Cerrado» compartían la insignia gris.
- **Un tono en lugar de un color.** Ahora guardan uno de ocho tonos (`models/tone.py`), con un `CHECK` en la base. Cada tono es un trío de tokens y dos clases, así que se ve igual en todas partes, su texto se lee (AA, con un test) y el tema oscuro solo tendrá que redefinir los tokens. Todo lo que pinta lee el tono guardado; ya no queda ningún mapa de código a color.
- **Lo elige el Administrador** para cada estado, en «Editar estado», viendo la insignia en cada tono. Nunca el de otro estado (cada uno se distingue por el suyo: índice único y comprobación con las filas bloqueadas) ni el rojo, que en WorkDesk dice «peligro». Las prioridades conservan su tono fijo.
- **La migración** da a cada fila el tono que ya se veía y se puede deshacer. Se ensayó sobre `workdesk_dev` dentro de una transacción que después se deshizo, y una prueba la sube y la baja sobre una base con los hexadecimales de siempre.
- **Lo que cambia a la vista**, medido con las capturas: las 90 insignias de «Nuevo» (azul grisáceo) y las barras de «Nuevo» y «Alta» (naranja, como su insignia). Nada más en los 13 416 elementos comparados.
- **Un error que las capturas encontraron:** las barras de los reportes salían todas azules porque una hoja cargada después pisaba el color del tono, y los tests solo miraban la clase. Una prueba en el navegador compara ahora el color pintado de cada insignia y barra con el de su token.

### Barra lateral (fuera del plan)

Pedida antes de la entrega 4. El logotipo abierto se veía chico (el isotipo, más chico que contraído, y el texto de unos 9 px), y al contraer o expandir las etiquetas desaparecían de golpe, los iconos saltaban al centro y el logotipo se cambiaba sin transición. Ahora el isotipo es el mismo en los dos estados, el texto del logotipo oficial va a su lado más grande, los iconos no se mueven y los textos se desvanecen a tiempo; con «reducir movimiento», todo es inmediato. De paso, la barra contraída devolvió a cada enlace su nombre para los lectores de pantalla. Sin migraciones.

### Accesibilidad (entrega 4)

- **Primero se midió**, sin dependencias nuevas: una auditoría propia en el navegador de las pruebas. Mide el contraste de cada texto contra su fondo real, el foco de cada control, el tamaño de los controles (WCAG 2.5.8, con sus excepciones) y si cada campo tiene nombre. Pasó por 206 pantallas con los cuatro roles: 670 textos por debajo de AA, por unas pocas causas (el gris de Bootstrap en `text-secondary`, el gris secundario sobre el fondo, el rojo de botón usado como texto, los botones con borde de Bootstrap y las notas de las tarjetas teñidas). Ahora, ninguno; la auditoría quedó como test.
- **Las decisiones de la fase, aplicadas:** rojo #dc2626 y verde #15803d en los botones, foco azul sólido y #5b6b80 solo sobre el fondo (con un gris contextual, `--wd-text-muted`, que cada superficie fija). Además, los campos con un borde de 3:1, que es lo que más se nota, y el ámbar de las barras a 3:1.
- **Bootstrap, del todo en los tokens:** los componentes con paleta propia (avisos, pestañas, paginación, casillas, `table-light`, la cruz de cerrar...) toman sus colores de los tokens, y el ensayo del tema oscuro ya no tiene excepciones.
- **Formularios y teclado:** la ayuda de cada campo asociada a él, un solo patrón en «Mostrar contraseña» y «Saltar al contenido» visible y sin desplazar la página.
- **Movimiento:** tokens de duración y «reducir movimiento» global; los `<details>` se abren suaves.

### Responsive y estados vacíos (entrega 5)

- **Medido** con los cuatro roles a 375, 768, 992 y 1280 px: ocho pantallas desplazaban toda la página en el móvil y veinte tenían tablas que moverse de lado. Ahora, ninguna.
- **El desborde** era un texto para lectores de pantalla que se escapaba del contenedor de su tabla.
- **Tablas:** tarjetas en el móvil, columnas secundarias ocultas entre 768 y 1199 px.
- **Estado vacío** común y **búsqueda** en el móvil.

### Rediseño, archivos y sugerencias (entrega 6)

- **Pedida después de recorrer el sistema con los cuatro roles:** funcionaba bien, pero se veía básico. El encargo fue que se sintiera como un producto terminado sin dejar de ser serio, y sin nada externo (ni fuentes, ni librerías, ni descargas).
- **Absorbió la entrega 7** (las pestañas del detalle) e incorporó **EVO-01** al MVP (RN-185, RF-135). El detalle está en `docs/11` (41.2).
- **Lo que se decidió no hacer,** con su motivo, está en «Decisiones de la fase».

### Confirmaciones en un modal (entrega 8)

- **Una sola versión de cada confirmación:** el modal pide al servidor la pantalla de siempre y muestra su formulario. Dieciséis pantallas llevan la marca `data-confirm` y treinta y un enlaces, `data-confirm-modal`; un test recorre cada enlace marcado con datos de demostración y exige que su pantalla sea una que el modal sepa mostrar.
- **Las redirecciones como dato** (`X-WorkDesk-Fetch`): el script navega a la página de destino en lugar de recibirla en segundo plano, así su aviso y sus scripts funcionan.
- **Un error de la entrega 6, encontrado al diseñar esto:** la subida con progreso reemplazaba el documento a mano y los scripts (módulos) no vuelven a ejecutarse en ese caso: tras subir un archivo, las pestañas no se activaban y el aviso no se iba. Ahora usa el mismo mecanismo que el modal.
- **Siguen siendo pantallas** editar, la prioridad, escalar, la asignación, restablecer una contraseña y la reasignación (`docs/11`, 22.1).

### Cierre de la fase (entrega 9)

Se revisó toda la fase midiendo antes de cambiar, buscando las interacciones entre las piezas nuevas, recorriendo las pantallas con capturas y comparando la documentación con el código.

- **La hoja de estilos principal, partida:** `layout.css` (más de 2000 líneas) quedó en la estructura de la aplicación; los componentes de cualquier pantalla pasaron a `components.css` y la subida de archivos y el visor a `files.css`, que solo cargan el detalle y «Crear ticket». Las 379 reglas son idénticas antes y después, comparadas una a una.
- **CSS sin uso:** tres restos del rediseño, quitados.
- **La navegación, coherente:** Usuarios y Auditoría ganaron la ruta «Administración / …» de las demás pantallas del área (un test lo exige a toda pantalla del hub), y una ruta de un solo elemento ya no se dibuja.
- **Documentación contra código:** los avisos (abajo a la derecha, 6 segundos, solo el éxito), los *skeletons* y el panel lateral descartados, y siete notas de fases anteriores que daban por pendiente lo que esta fase hizo.
- **Escala:** con unos 20 000 tickets y 5000 artículos, 437 pantallas sin un error (mediana 11 ms, p95 137 ms). El detalle del ticket con pestañas y la tarjeta del solicitante tarda unos 28 ms; las sugerencias, de 6 a 11 ms. Nada pidió un índice.
- **Interacciones comprobadas:**
  - el modal con la sesión vencida lleva al inicio de sesión;
  - una acción que ya no corresponde lleva al ticket con su aviso;
  - un envío rechazado (también por CSRF) se repite de la forma normal, y es seguro porque no guardó nada;
  - lo que ya se guardó nunca se reenvía;
  - las imágenes del visor y las sugerencias pasan por los mismos permisos y límites de sesión que cualquier pantalla.

#### Matriz de trazabilidad

_Estado al cerrar esta fase. El estado actual de cada requisito está en [`15_trazabilidad_del_mvp.md`](15_trazabilidad_del_mvp.md)._

| Requisito | Estado | Dónde | Pruebas |
| --- | --- | --- | --- |
| RNF-049 diseño responsive | Hecho: cada pantalla a 375, 768 y 992 px sin desplazamiento lateral, tablas como tarjetas | `components.css`, `table-stack.js` | `test_browser` (cada pantalla, cada rol) |
| RNF-050 navegadores modernos | Probado en Edge; cada función nueva revisada para Chrome, Firefox y Safari | `docs/12` (este cierre) | `test_browser` |
| RNF-053 consistencia de interfaz | Hecho: tokens, componentes comunes, ruta de navegación en la administración | `app.css`, `theme.css`, `_ui_macros.html` | `test_frontend_conventions`, `test_layout` |
| RNF-054 retroalimentación · RNF-056 indicadores de carga | Hecho: avisos emergentes, «Guardando…» sin doble envío, progreso de las subidas | `toasts.js`, `submit-feedback.js`, `file-drop.js` | `test_browser` |
| RNF-055 confirmaciones | Hecho: pantallas de confirmación, en un modal con JavaScript | `confirm-modal.js`, `responses.py` | `test_confirm_modals`, `test_browser` |
| RNF-057 a RNF-062 accesibilidad (AA, contraste, teclado, formularios, foco, mensajes) | Hecho y auditado en cada pantalla | `accessibility_audit.js` | `test_browser`, `test_contrast`, `test_form_accessibility` |
| RF-118 configuración de estados · RN-164 | Hecho: nombre, descripción, tono y transiciones; el orden queda fijo (decisión de la fase) | `catalogs/flow.py`, `/admin/states` | `test_state_tones`, `test_states_admin` |
| RF-072 a RF-076 archivos · RN-160 | Ampliado: tipos comprimidos y WebP, vista previa de imágenes, descargar todo | `tickets/storage.py`, `tickets/attachments.py` | `test_ticket_files`, `test_ticket_attachments` |
| RF-135 sugerencias al crear un ticket · RN-185 (EVO-01) | Hecho | `knowledge/queries.py`, `/knowledge/suggest` | `test_knowledge_suggestions`, `test_browser` |
| Tema oscuro preparado (`docs/11`, 41.1) | Hecho: todo color es un token, también los de Bootstrap; el tema en sí, después del MVP | `app.css`, `theme.css` | `test_frontend_conventions`, ensayo en `test_browser` |

**Queda fuera de la fase,** con su destino: el tema oscuro (preparado; después del MVP), la vista previa de PDF (no funciona dentro de un marco aislado), las menciones, las respuestas predefinidas y el registro de horas (EVO-35 a EVO-37) y las pruebas automáticas en Firefox y Safari (exigirían descargar esos navegadores; se revisaron las funciones usadas).

### Revisar

Todo revisado en las entregas de la fase y en su cierre (con capturas de cada pantalla en escritorio y celular):

- consistencia con mockups;
- sidebar;
- topbar;
- cards;
- tablas;
- formularios;
- badges;
- estados;
- mensajes;
- responsive;
- mobile;
- focus;
- teclado;
- contraste;
- estados vacíos;
- loading;
- errores;
- feedback;
- toasts.

### Preparación para el tema oscuro

El tema oscuro se desarrolla después del MVP (sección 32), pero esta fase deja el terreno listo sin cambiar el aspecto del tema claro:

- ✓ inventario de los colores escritos directamente en CSS y plantillas (95 en `theme.css`, `layout.css`, `auth.css` y `errors.css`, unos 60 valores distintos);
- ✓ conversión de esos valores a tokens `--wd-*` y mapeo de las variables de Bootstrap a tokens, no a hexadecimales;
- ✓ ampliación del catálogo de tokens: superficies, bordes, estados, tonos de insignia, sidebar, foco y sombras;
- ✓ los componentes de Bootstrap que pintan con su propia paleta (entrega 4);
- ✓ decisión sobre los colores que se guardan en la base de datos (estados y prioridades): un tono de una paleta cerrada;
- ✓ comprobación de que el tema claro se ve exactamente igual (capturas antes y después).

Desde ahora, toda pantalla nueva usa tokens (`docs/11`, sección 41.1).

### Criterio de salida

Las pantallas principales se ven y comportan de forma consistente con `11_diseno_de_pantallas.md`.

**Cumplido.** Donde la implementación se aparta del diseño (los avisos abajo y no arriba, sin *skeletons* ni panel lateral, el orden fijo de los estados) quedó la decisión y su motivo en `docs/11`.

---

# 23. FASE 10 — Estabilización y release del MVP

**Semana:** 12  
**Versión:** `v1.0.0`

**Estado de ejecución:** completada. Las diez entregas, hechas (PR #87 a #96).

Esta fase no debe utilizarse para agregar grandes funcionalidades nuevas.

### Actividades

- corregir bugs;
- ampliar pruebas;
- revisar permisos;
- revisar seguridad;
- revisar migraciones;
- limpiar código;
- ejecutar Ruff;
- ejecutar pytest;
- revisar logs;
- generar datos demo;
- revisar README;
- agregar capturas;
- documentar instalación;
- documentar ejecución;
- realizar prueba desde instalación limpia;
- preparar release `v1.0.0`.

### Criterio de salida

Una persona que clone el repositorio debe poder:

```text
seguir README
→ instalar
→ configurar PostgreSQL
→ aplicar migraciones
→ cargar datos demo
→ iniciar WorkDesk
→ utilizar el flujo principal
```

sin depender de conocimiento privado del autor.

**Cumplido.** Se comprobó dos veces en una instalación limpia real (entregas 6 y 10): un clon nuevo de GitHub, un entorno virtual y una base nuevos, los pasos del README en su orden y el flujo principal recorrido en un navegador. La segunda vez, con el README definitivo, no hizo falta cambiar nada.

### Entregas de `v1.0.0`

Cada una en su rama, con sus tests y su Pull Request, como en las fases anteriores. El orden no es casual: primero se entiende y se mide lo que hay, después se cambian los datos y el código, y solo con eso estable se prueba una instalación real, se sacan las capturas y se escribe el README.

1. **Revisión previa y trazabilidad** ✓: la matriz de todo el MVP (`15_trazabilidad_del_mvp.md`: 316 identificadores, cada uno con su estado, su lugar en el código y sus pruebas, vigilada por un test), las siete decisiones de alcance que los documentos no cerraban y los textos desfasados. Sin migraciones ni cambios de comportamiento.
2. **Datos de demostración** ✓: el nombre de dos personas del equipo de demostración cambió (ahora Lorena Torres, Solicitante, y Marcela Rojas, Supervisora) en seeds, tests y documentación, y `seed-demo-tickets` crea las cuatro categorías y las dos ubicaciones de ejemplo que le falten (solo demostración, idempotente y auditado como acción del sistema). Con ello desaparece el paso manual de crearlas. La revisión de la historia de los 108 tickets encontró que una carga nueva los mostraba casi todos vencidos (81 de 98 activos) y se equilibró: ahora hay 63 activos (27 vencidos, 24 dentro de plazo, 9 próximos y 3 pausados), 13 resueltos y 32 cerrados.
3. **Permisos y seguridad** ✓: la matriz de `03_roles_y_permisos.md` comparada con las políticas del código por un test (que destapó una fila que decía lo contrario del código), los roles que declara cada ruta, la huella de la sesión sin la cabecera `X-Forwarded-For`, un `APP_ENV` que solo acepta valores conocidos y un token CSRF que dura lo que la sesión.
4. **Migraciones, logs y dependencias** ✓: las 30 migraciones subidas, bajadas y vueltas a subir una a una (y las dos que reescriben períodos de SLA, probadas con datos), el log con identificador de petición y de cuenta (RNF-035) con la comprobación de que ningún secreto llega a él y de que una excepción deja su traza (RNF-032), la prueba de que el código no usa Internet y `playwright` al día.
5. **Código y pruebas** ✓: los tres módulos de tests más largos (casi 5000 líneas) partidos por tema sin cambiar ninguna aserción (comprobado por AST y por los 312 identificadores de test), la carga de catálogos del seed de demostración y los comandos `seed-demo*` reducidos a piezas con nombre, una constante sin uso eliminada y `scripts/measure_scale.py`, que repite las mediciones de rendimiento con un comando.
6. **Instalación limpia real** ✓: un clon nuevo, una base nueva y cada paso cronometrado; lo que falte o sobre en las instrucciones se corrige.
7. **Capturas** ✓: `scripts/capture_screenshots.py` y 17 capturas en `docs/assets/screenshots/` (portada, 15 pantallas en un marco de navegador y tres de celular, 2,7 MB), con momentos de uso reales y revisadas una por una.
8. **README** ✓: reescrito para quien llega por primera vez (de 1949 a unas 380 líneas): qué es y para quién, un ticket de principio a fin, la galería de capturas, cómo está hecho (piezas, arquitectura y modelo en diagramas, decisiones, seguridad, rendimiento medido, calidad y los errores reales encontrados), una instalación corta, los límites, el mapa de documentos, el autor y la licencia MIT. El resto pasó sin perder nada a tres documentos nuevos: `16_instalacion_y_operacion.md`, `17_calidad_y_pruebas.md` y `18_guia_de_uso.md`. Las pruebas de coherencia exigen ahora las variables, los comandos y las rutas en la guía de instalación, y una nueva impide enlaces rotos en el README y en las tres guías.
9. **`PROJECT_CONTEXT.md` y archivos del release** ✓: `PROJECT_CONTEXT.md` pasa de 361 KB a 58 KB con el estado actual. El detalle de cada módulo se movió sin reescribirlo a `19_referencia_tecnica.md` y el resumen técnico de cada entrega, al anexo de `14_historial_de_implementacion.md`; un script comprobó que ninguna línea se perdiera. Además: `SECURITY.md`, y la versión `1.0.0` en un solo lugar (`src/workdesk/version.py`), visible en «Estado del sistema», comprobada contra el README y ausente de `/health`. La licencia MIT llegó en la entrega 8.
10. **Cierre de la fase** ✓: revisión de todo (ver «Cierre de la fase»), la escala medida otra vez, la última instalación limpia siguiendo el README definitivo, RNF-077 y RNF-087 cerrados y la etiqueta `v1.0.0`.

### Decisiones de la fase

- **El estado de cada requisito vive en un solo documento** (`15_trazabilidad_del_mvp.md`) y un test impide que se desfase: cada requisito nuevo obliga a decidir su estado. Al etiquetar `v1.0.0` no puede quedar ninguna fila «Pendiente de v1.0.0».
- **Siete puntos de alcance se cerraron como decisión escrita** (visibilidad configurable del personal, aviso de la primera respuesta vencida, impacto y urgencia, búsqueda por texto en categoría, técnico y grupo, excepciones de SLA, multidioma y contexto de los logs). Seis dicen «fuera del MVP» o «acotado»; la séptima, el contexto de los logs, se completa en la entrega 4.
- **Nada de Docker ni de servidores de producción:** WorkDesk sigue siendo una aplicación local de portafolio y no se introduce ninguna tecnología de despliegue.

### Cierre de la fase (entrega 10)

Se revisó toda la fase como en los cierres anteriores: el código, la escala, cada afirmación de la documentación contra el código y, como pide el criterio de salida, una instalación limpia con el README ya definitivo.

- **Código:** Ruff con reglas más estrictas que las del proyecto, solo para leer sus avisos (los que quedan son falsos positivos); dos arreglos pequeños (una comprensión innecesaria en el cargador del seed y `scripts/check_main_flow.py`, que ahora rechaza un `--base` sin `http://` en lugar de fallar con un error confuso del navegador). Las tres funciones de complejidad 11 siguen siendo lineales; no hay `TODO` ni `FIXME`.
- **Documentación contra código:** las cifras del README salen de `pytest --collect-only`, de `scripts/measure_scale.py` y de los propios tests (por ejemplo, los «más de 150 momentos» de la equivalencia del SLA entre Python y SQL son una cuadrícula de 144 más los bordes de cada límite).
- **Escala:** con 20 088 tickets y 94 116 eventos, 120 medidas con una mediana de 61 ms y un p95 de 296 ms; la pantalla más lenta, los reportes de un año del Supervisor, en 434 ms, y como mucho 23 consultas por pantalla. Nada pidió un índice.
- **Instalación limpia final:** un clon nuevo de GitHub con el README definitivo, sin ningún cambio en las instrucciones: migraciones, datos de demostración, servidor, flujo principal en el navegador, planificador, un respaldo verificado y la suite completa dentro del clon (5568 pasan y 1 se salta).

#### Matriz de trazabilidad

_Estado al cerrar esta fase. El estado actual de cada requisito está en [`15_trazabilidad_del_mvp.md`](15_trazabilidad_del_mvp.md)._

| Requisito | Estado | Dónde | Pruebas |
| --- | --- | --- | --- |
| RNF-077 validación final del MVP | Hecho: el ciclo completo en dos instalaciones limpias reales | `scripts/check_main_flow.py` | `test_browser`, `test_seed_demo_tickets_lifecycle` |
| RNF-087 instalación documentada | Hecho: el README, seguido al pie de la letra, y la guía completa | `README.md`, `16_instalacion_y_operacion.md` | `test_docs_coherence`, `test_migrations` |
| RNF-035 contexto de los logs | Hecho: identificador de petición y de cuenta en cada línea (entrega 4) | `logging_config.py` | `test_log_context` |
| RNF-032 registro de excepciones | Hecho: una excepción deja su traza en el log y nada técnico en la pantalla (entrega 4) | `logging_config.py`, `errors.py` | `test_log_context`, `test_error_pages` |

Al cerrar la fase, la matriz de todo el MVP no tiene ninguna fila «Pendiente de v1.0.0», y una prueba lo impide desde que la versión del código es la 1.0.0.

**Queda fuera de la fase,** con su destino: el tema oscuro (preparado; después del MVP), la vista previa de PDF, EVO-33 a EVO-37 y el resto de `13_evolucion_post_mvp.md`, la integración continua en la nube (sería infraestructura nueva) y cualquier tecnología de despliegue.

---

# 24. Orden de prioridad si el calendario se retrasa

Si el proyecto se acerca al límite de tres meses, no se debe reducir calidad del núcleo del ticket para conservar funcionalidades secundarias.

Orden de prioridad:

```text
1. Autenticación y RBAC
2. Tickets
3. Ciclo de vida
4. Asignación
5. Comentarios / notas
6. Adjuntos
7. SLA
8. Notificaciones internas
9. Dashboards
10. Administración esencial
11. Carga de trabajo
12. Base de conocimiento
13. Reportes
14. Auditoría
15. UI avanzada de backup
```

Base de conocimiento, SLA y Reportes forman parte del MVP deseado, por lo que antes de eliminarlos se debe intentar reducir su profundidad y conservar una versión funcional básica.

---

# 25. Alcance mínimo aceptable de módulos grandes

## 25.1. Base de conocimiento mínima

```text
categorías
+
listado
+
búsqueda
+
artículo
+
publicación
```

## 25.2. Reportes mínimos

```text
KPIs
+
estado
+
categoría
+
prioridad
+
tiempo de resolución
+
resumen por técnico
```

## 25.3. SLA mínimo

```text
prioridad
+
resolución
+
primera respuesta opcional
+
aviso
+
pausa
+
calendario
```

---

# 26. Gestión de deuda técnica

Durante el desarrollo aparecerán mejoras que no deben interrumpir continuamente el roadmap.

Crear issues con etiquetas como:

```text
technical-debt
enhancement
post-mvp
```

Una mejora no urgente se registra; no se implementa inmediatamente si desvía la fase actual.

---

# 27. Uso de GitHub Issues

Se recomienda utilizar GitHub Issues desde el comienzo.

Ejemplos:

```text
[AUTH] Implementar login
[TICKET] Crear formulario de alta
[TICKET] Implementar filtros
[SLA] Calcular vencimiento
[KB] Crear búsqueda
[REPORT] Tickets por estado
```

Etiquetas recomendadas:

```text
feature
bug
documentation
test
refactor
technical-debt
post-mvp
```

---

# 28. Organización semanal recomendada

Con 3–4 horas diarias puede utilizarse una rutina aproximada:

```text
Primer bloque
30–45 min
→ comprender tarea / revisar documentación

Segundo bloque
1.5–2 h
→ implementación

Tercer bloque
45–60 min
→ pruebas / debugging / refactor

Cierre
15 min
→ commit / notas / siguiente tarea
```

---


# 29. Riesgos principales

## 29.1. Alcance excesivo

**Riesgo:** intentar implementar todos los detalles diseñados con la misma profundidad.

**Mitigación:** utilizar alcance mínimo por módulo y mover mejoras a post-MVP.

## 29.2. Curva de aprendizaje

**Riesgo:** detener el proyecto por intentar dominar completamente una tecnología antes de utilizarla.

**Mitigación:** aprender lo necesario para cada fase y profundizar progresivamente.

## 29.3. Acumulación de código poco comprendido

**Riesgo:** avanzar demasiado rápido y acumular código que funciona, pero que luego resulta difícil de mantener o explicar.

**Mitigación:** revisar cada módulo, documentar decisiones importantes, refactorizar progresivamente y mantener una estructura clara y consistente.


## 29.4. Postergar pruebas

**Riesgo:** descubrir regresiones graves cerca de `v1.0`.

**Mitigación:** tests mínimos de reglas críticas desde cada fase y ampliación en estabilización.

## 29.5. Perfeccionismo visual temprano

**Riesgo:** dedicar demasiado tiempo a ajustar CSS antes de cerrar funcionalidad.

**Mitigación:** respetar el Design System desde el comienzo, pero reservar pulido final para `v0.9.0`.

## 29.6. Falta de tiempo al conseguir empleo

**Riesgo:** reducirse significativamente la disponibilidad durante el proyecto.

**Mitigación:** roadmap basado en hitos, commits pequeños y versiones utilizables.

---

# 30. Definición de MVP terminado

WorkDesk se considerará MVP `v1.0.0` cuando pueda demostrarse de principio a fin:

```text
Usuario inicia sesión
↓
Solicitante crea ticket
↓
ticket se clasifica
↓
soporte lo visualiza
↓
se asignan técnicos
↓
se trabaja mediante comentarios/notas
↓
SLA se calcula
↓
ticket cambia de estado
↓
técnico resuelve
↓
solicitante valida
↓
ticket se cierra
↓
historial queda registrado
↓
dashboard y reportes reflejan los datos
```

Además:

```text
✓ permisos funcionan
✓ notas internas permanecen privadas
✓ adjuntos funcionan
✓ notificaciones internas funcionan
✓ Base de conocimiento funciona
✓ administración esencial funciona
✓ backup operativo existe
✓ responsive está revisado
✓ pruebas críticas pasan
✓ README permite ejecutar el proyecto
✓ repositorio Git está limpio
✓ release v1.0.0 creada
```

---

# 31. Presentación para portafolio

La versión `v1.0.0` debe ser presentable visual y técnicamente.

El repositorio deberá incluir como mínimo:

- descripción clara;
- objetivos;
- stack;
- arquitectura resumida;
- instrucciones de instalación;
- capturas;
- funcionalidades;
- roles;
- estructura del proyecto;
- estado del proyecto;
- tecnologías utilizadas;
- roadmap posterior;
- documentación técnica relevante.

Los mockups son referencia de diseño; las capturas finales del README deben mostrar la aplicación real implementada.

---

# 32. Qué ocurre después del MVP

La hoja de ruta posterior al MVP se aprobó el 2026-12-05. Primero van las tres prioridades del proyecto: el tema oscuro, los activos y los proyectos. Después, las mejoras de los tickets. Cada idea (`EVO-nn`), con su evaluación y sus dependencias, está en [`13_evolucion_post_mvp.md`](13_evolucion_post_mvp.md): la hoja de ruta en su sección 3 y el módulo de proyectos en la sección 8.

| Versión | Tema | Entregas | Qué deja |
| --- | --- | --- | --- |
| `v1.1.0` | Tema oscuro | 7 | Un tema oscuro con contraste AA en todas las pantallas y la elección de cada persona (más abajo) |
| `v1.2.0` | Activos | 5 | La ficha del activo y su asignación, un importador CSV de activos y usuarios, los equipos del solicitante en el ticket y el historial por activo |
| `v2.0.0` | Proyectos I: núcleo, vistas y colaboración | 8 | Proyectos con metodología (clásico, Kanban, Scrum o personal), tareas con estados propios y campos personalizados, vistas Lista, Tablero y Tabla, «Mis tareas» y vínculos con tickets y activos |
| `v2.1.0` | Proyectos II: planificación | 9 | Dependencias, programación automática con ruta crítica, un Gantt propio, líneas base, el calendario y las plantillas |
| `v2.2.0` | Proyectos III: ágil y software | 5 | Sprints, versiones con notas de versión, errores escalados desde tickets y métricas ágiles |
| `v2.3.0` | Proyectos IV: portafolio, recursos y automatización | 7 | Ausencias, carga combinada de tickets y tareas, salud e informes, portafolios, documentos y registro RAID, y automatizaciones |
| `v2.4.0` | Productividad y reportes de tickets | 7 | Respuestas predefinidas, plantilla por categoría, cumplimiento del SLA en porcentaje, búsqueda de texto completo y buscador global, aviso de novedades, vistas guardadas, atajos e impresión |
| `v2.5.0` | Base de conocimiento | 4 | Versiones de artículos, guías y runbooks, y ayuda contextual por rol |
| `v2.6.0` | Operación y colaboración | 8 | Respaldo automático, aviso de la primera respuesta vencida, aviso de sobrecarga, menciones y observadores, tickets recurrentes, acciones masivas y registro de tiempo |
| `v2.7.0` | Automatización de tickets | 4 o 5 | Reglas por evento y por tiempo, balanceo por carga y, si hay guardias reales, turnos |
| `v2.8.0` | ITSM | 4 o 5 | Tipo de ticket, prioridad sugerida, formularios de requerimientos y, si se decide, el incidente masivo |

Cada versión se trabaja como las fases del MVP (sección 33): entregas pequeñas, cada una con su rama, sus pruebas y su Pull Request, y una última entrega de cierre con la revisión total y la etiqueta. Ninguna tiene fecha.

**Lo que no está en la hoja de ruta.** Se evaluarán con un caso real el tiempo real (abajo), las excepciones manuales de SLA, la visibilidad del personal que el Administrador podría restringir, la vista previa de PDF, LDAP y las pruebas en Firefox y Safari, entre otras (`13`, sección 3). Quedan descartados de forma permanente el multidioma, la multiempresa, el correo, la nube, el inicio de sesión externo y la inteligencia artificial.

### Activos (`v1.2.0`)

El alcance está en `13`, sección 7, y las reglas en `06`, RN-186. **Entregas:** 1 la ficha del activo y su asignación ✓ (PR #107) · 2 el importador CSV de activos y usuarios ✓ (PR #108) · 3 los equipos del solicitante en el ticket y el vínculo ticket-activo ✓ (PR #109) · 4 el historial por activo, «revisar reemplazo» y los avisos de vida útil y de garantía ✓ (PR #110) · 5 el cierre ✓.

**Cierre de la versión.** `v1.2.0` cumple lo planificado: el inventario se llena a mano o desde un CSV, cada equipo dice quién lo tiene y quién lo tuvo, un ticket anota cuál falló, y con eso WorkDesk sabe cuáles conviene reemplazar. Se sumó la garantía, que era una opción por decidir. Las licencias de software y la etiqueta con código QR quedan para evaluar con un caso real (`13`, sección 7). El relato está en `docs/14` (hito `v1.2.0`).

### Proyectos I (`v2.0.0`)

El alcance está en `13`, sección 8; las reglas en `06`, RN-190 a RN-201; los permisos en `03`, sección 17 bis; las tablas en `09`, sección 13 ter; y las pantallas en `11`, sección 41.1 ter.

| Entrega | Qué deja |
| --- | --- |
| 1. Análisis y maquetas ✓ | Las reglas, los permisos, el modelo y doce maquetas, sin código (PR #112) |
| 2. Proyectos y miembros ✓ | La portada, crear y editar un proyecto, sus miembros y estados, completarlo, cancelarlo y archivarlo, eliminar uno vacío y el interruptor del módulo (PR #113) |
| 3. Tareas ✓ | La página de una tarea, subtareas, verificación, avance, comentarios, archivos, menciones, seguidores, historial y avisos (PR #114) |
| 4. Lista y Tablero ✓ | Las dos vistas, el panel lateral, la edición en línea con «Deshacer» y la creación rápida (PR #115) |
| 5. Tickets y activos ✓ | «Mis tareas», las tareas de un ticket con su regla al resolver, los vínculos y las tareas creadas desde equipos (PR #116) |
| 6. Etiquetas, campos y Tabla ✓ | Las etiquetas y los campos personalizados de cada proyecto, y la vista Tabla con grupos, totales, orden y filtros (PR #117) |
| 7. Productividad ✓ | Las vistas guardadas, la búsqueda en título, descripción y comentarios, los atajos de teclado, el aviso de novedades y las acciones masivas (PR #118) |
| 8. Cierre ✓ | Cuatro proyectos de demostración, la escala medida, ocho capturas nuevas, la revisión total y la versión `2.0.0` (PR #119) |

| | Al empezar (`v1.2.0`) | Al cerrar (`v2.0.0`) |
| --- | --- | --- |
| Pruebas | 5877 en 11 min 19 s | 6597 en 14 min 13 s |
| Tablas y migraciones | 36 y 34 | 56 y 39 |
| Respuesta por pantalla, con 20 088 tickets | mediana 64 ms, p95 429 ms (28 pantallas) | mediana 48 ms, p95 332 ms (39 pantallas, con 20 053 tareas más) |

Los tiempos no se comparan uno a uno: el equipo no está igual de ocupado cada día y las pantallas no son las mismas. Lo que muestran es que el módulo no hizo más lento lo que ya había.

**Cierre de la versión.** `v2.0.0` cumple lo planificado: el personal lleva sus proyectos en WorkDesk con la forma de trabajo que elija, cada tarea se une a los tickets y equipos que le dieron origen, y los tickets siguen funcionando igual. Las metas de escala de `13`, sección 8, se cumplen con 2000 tareas en un proyecto. Quedan para `v2.1.0` las dependencias entre tareas, el Gantt, el calendario y las plantillas. El relato está en `docs/14` (hito `v2.0.0`).

### Proyectos II (`v2.1.0`)

El alcance está en `13`, sección 8 (EVO-25, EVO-26 y EVO-28); las reglas en `06`, RN-202 a RN-209; las tablas en `09`, sección 13 ter.7; y las pantallas en `11`, sección 41.1 quater.

| Entrega | Qué deja |
| --- | --- |
| 1. Diseño y prototipo ✓ | Las reglas, el modelo, once maquetas y un prototipo del Gantt con el trazado de las flechas, sin código en la aplicación (PR #120) |
| 2. Dependencias ✓ | Los cuatro tipos con sus días de espera, la tarjeta en la tarea y las fechas calculadas de una tarea con subtareas (PR #121) |
| 3. El Gantt, para ver ✓ | Barras, hitos, flechas, escalas, plegado, la cadena de una tarea, el celular, la tabla sin JavaScript y las dependencias de los proyectos de demostración (PR #122) |
| 4. Programación ✓ | La vista previa al mover una tarea, las fechas fijas, la holgura y la ruta crítica, con «Deshacer» para todo lo que se movió (PR #123) |
| 5. El Gantt, para editar | Mover, alargar y unir, con el mouse y el teclado |
| 6. Líneas base | Guardarlas, compararlas y reprogramar cuando cambia el calendario laboral |
| 7. Calendario | El mes y la semana con las tareas y los hitos |
| 8. Plantillas | La galería, crear un proyecto desde una y guardar un proyecto como plantilla |
| 9. Cierre | Lo que falte en los datos de demostración, las capturas, la escala medida y la versión `2.1.0` |

Estaban previstas siete entregas. Son nueve porque el prototipo del Gantt pasó a la primera, para resolver el mayor riesgo antes de programar, y porque ver y editar se separaron: así el Gantt se puede usar desde la tercera.

### Tiempo real: evaluación posterior al MVP

El MVP no utiliza WebSockets (RNF-095 y ARQ-022): las notificaciones se actualizan por polling cada 30 segundos y al navegar entre páginas. Después de `v1.0.0` conviene evaluar si hace falta empujar eventos al navegador (comentarios, cambios de estado, avisos) y con qué mecanismo:

- **Server-Sent Events (SSE):** comunicación en un solo sentido (servidor → navegador) sobre HTTP normal. Cubre el caso real, que es avisar de eventos, y es la opción a evaluar primero.
- **WebSockets:** comunicación bidireccional. Solo se justificaría si aparecen necesidades que SSE no cubre, como un chat.

Lo que cualquiera de las dos exigiría, y por eso se pospone:

- **Un servidor con soporte para conexiones largas.** Cada conexión abierta ocupa un hilo del proceso web (y, si consulta la base, una conexión de la reserva) mientras dure.
- **Un canal entre procesos.** El scheduler (`run-scheduler`) corre en un proceso separado del web (`docs/10`, sección 85): para que un evento generado por él llegue a las conexiones abiertas haría falta un intermediario. Redis está excluido del MVP; `LISTEN/NOTIFY` de PostgreSQL es una alternativa a evaluar que no añade tecnologías.
- **Autorización por evento.** Autenticar la conexión no basta: cada evento debe comprobarse contra su destinatario (una nota interna nunca debe llegar a un Solicitante).
- **Cortar la conexión cuando cambia el contexto de seguridad**, por ejemplo al cambiar el rol o desactivar a la persona (`token_version`).

Los eventos de ticket ya pasan por un único punto, `record_ticket_event`, que sería el lugar natural desde el cual publicarlos.

Adoptar cualquiera de las dos cambia una decisión arquitectónica vigente, así que exige la propuesta formal habitual: limitación concreta, por qué la solución actual no basta, alternativa, impacto y documentación a actualizar.

**Decisión (2026-12-05): sigue pospuesto, a evaluar con un caso real.** En su lugar llega el aviso de novedades (`13`, EVO-41): la página abierta pregunta cada 30 segundos si hubo cambios y muestra «Hay novedades — Recargar». Cubre el caso de dos personas con el mismo ticket o el mismo tablero abiertos sin cambiar la arquitectura.

El tiempo real tampoco es la respuesta a la lentitud: una conexión persistente no hace más rápida ninguna consulta y, con muchas personas conectadas, pesa más que preguntar de vez en cuando. Si algo se vuelve lento, se mide y se optimiza: las consultas y sus índices (`EXPLAIN`), las consultas por página (que ya vigila `test_pages_smoke`) y los procesos del servidor. La última medición (`v2.0.0`, entrega 8, con 20 088 tickets, 2016 activos y 20 053 tareas) dio una mediana de 48 ms y un p95 de 332 ms por pantalla.

### Tema oscuro (`v1.1.0`)

El Design System está pensado para él (`docs/11`, secciones 9.1 y 41) y `v0.9.0` lo dejó preparado: todo color es un token. Lo que se decidió al planificarlo (2026-12-05):

- **Paleta:** valores oscuros de los tokens derivados del tema claro actual (azul `#1D4ED8`, fondo `#F1F5F9`, superficies `#FFFFFF`, texto, bordes y colores semánticos), conservando la jerarquía y el significado de cada color (rojo = destructivo, ámbar = advertencia...), sin negro puro en grandes superficies y con contraste AA. El tema claro no cambia.
- **La elección de cada persona, en la cuenta y en el navegador:** «Según el sistema», «Claro» u «Oscuro», guardada en la cuenta. Con sesión, el servidor la escribe en `<html>` (`data-bs-theme` de Bootstrap 5.3), y un script clásico previo al pintado (como `common/sidebar-state.js`) resuelve «Según el sistema» con `prefers-color-scheme` y la copia al navegador (`localStorage`), para que el Login y las páginas de error la respeten sin sesión. Sin parpadeo. Se elige en «Mi cuenta» (un formulario que funciona sin JavaScript) y desde el menú del usuario.
- **Marca:** las variantes inversas del logotipo y del Login, que ya existen. Antes se aligeran los archivos de marca (hoy son imágenes de hasta 3,2 MB) sin cambiar su aspecto.
- **Colores guardados en la base de datos** (estados y prioridades): resuelto en `v0.9.0`; guardan un tono, y el tema oscuro solo redefine los tokens de cada tono.
- **Pantallas con color propio:** Login, cambio de contraseña, errores, gráficos de los dashboards e insignias de SLA.
- **Verificación:** la auditoría de accesibilidad del navegador en todas las pantallas, con los cuatro roles y en los dos temas, y las pruebas de contraste de cada token. Tres capturas en oscuro (el tope de las capturas sube de 3 a 4 MB).

**Entregas:** 1 aligerar la marca ✓ (PR #98) · 2 el cimiento, sin cambio visible ✓ (PR #99) · 3 la paleta oscura ✓ (PR #100) · 4 Login, contraseña, errores y logotipos ✓ (PR #101) · 5 la auditoría en oscuro de todas las pantallas ✓ (PR #102) · 6 el selector ✓ (PR #103) · 7 el cierre ✓.

**Cierre de la versión.** `v1.1.0` cumple lo planificado: los 100 tokens de color tienen su valor oscuro, cada pantalla con cada rol (y lo que se abre en ellas) pasa la auditoría de accesibilidad en los dos temas, cada persona elige su tema en la cuenta y el Login la respeta sin sesión. Lo que no estaba en el plan y apareció en el camino: dos ajustes de la paleta oscura tras revisar 55 pantallas lado a lado, cuatro fallos de accesibilidad que ya tenía el tema claro y tres fallas de la propia auditoría. El relato está en `docs/14` (hito `v1.1.0`) y el diseño, en `docs/11`, sección 41.1.

La regla para el desarrollo de interfaz sigue siendo usar siempre tokens (`docs/11`, sección 41.1): cada color nuevo necesita ahora su valor en los dos temas, y `test_frontend_conventions.py` lo exige.

---

# 33. Próximo paso inmediato

`v0.1.0` a `v2.0.0` están integradas en `main` y etiquetadas:

```text
main
→ v0.1.0 integrado (PR #1) y etiquetado
→ documentación de contexto (PR #2) e identidad visual (PR #3)
→ v0.2.0 integrado (PR #4 a #13) y etiquetado
→ v0.3.0 integrado (PR #14 a #20) y etiquetado
→ v0.4.0 integrado (PR #23 a #35) y etiquetado
→ v0.5.0 integrado (PR #36 a #45) y etiquetado
→ v0.6.0 integrado (PR #46 a #55) y etiquetado
→ v0.7.0 integrado (PR #56 a #65) y etiquetado
→ v0.8.0 integrado (PR #66 a #77) y etiquetado
→ v0.9.0 integrado (PR #78 a #86) y etiquetado
→ v1.0.0 integrado (PR #87 a #96) y etiquetado: el MVP
→ plan posterior al MVP (PR #97)
→ v1.1.0 integrado (PR #98 a #104) y etiquetado: el tema oscuro
→ v1.2.0 integrado (PR #107 a #111) y etiquetado: los activos
→ v2.0.0 integrado (PR #112 a #119) y etiquetado: el núcleo de los proyectos
```

El MVP está terminado y `v1.1.0`, el tema oscuro, también: se hizo en siete entregas, de aligerar los archivos de marca (`chore/v110-brand-assets`, PR #98) al cierre (`chore/v110-closing`, PR #104), pasando por el cimiento, la paleta, la marca y las pantallas propias, la auditoría en los dos temas y el selector (PR #99 a #103). `v1.2.0`, los activos, se hizo en cinco: la ficha y su asignación (`feature/v120-assets`, PR #107), el importador CSV (`feature/v120-csv-import`, PR #108), los equipos de un ticket (`feature/v120-ticket-assets`, PR #109), el ciclo de vida (`feature/v120-asset-lifecycle`, PR #110) y el cierre (`chore/v120-closing`, PR #111). `v2.0.0`, el núcleo de los proyectos, se hizo en ocho: el análisis y las maquetas (`docs/v200-projects-design`, PR #112), los proyectos con sus personas (`feature/v200-projects`, PR #113), las tareas (`feature/v200-tasks`, PR #114), las vistas Lista y Tablero (`feature/v200-views`, PR #115), «Mis tareas» con los vínculos (`feature/v200-my-tasks`, PR #116), las etiquetas, los campos y la vista Tabla (`feature/v200-fields`, PR #117) y las vistas guardadas, la búsqueda y las acciones masivas (`feature/v200-productivity`, PR #118) y el cierre (`chore/v200-closing`, PR #119). `v2.1.0`, la planificación de los proyectos, empezó con su diseño y un prototipo del Gantt (`docs/v210-gantt-design`, PR #120; sección 32). En cada versión se repite lo que funcionó en las diez fases del MVP:

```text
1. medir la base de partida (tests, tiempos, escala);
2. cerrar como decisión escrita lo que los documentos dejen sin decir;
3. dividir el trabajo en entregas pequeñas, cada una con su rama, tests y
   Pull Request;
4. si cambia un requisito del MVP, decidir su estado en
   `15_trazabilidad_del_mvp.md`.
```

Lo que cualquier evolución reutiliza es todo lo ya validado: las siete redes de seguridad de la suite, el recorrido automático de todas las pantallas con los cuatro roles, la matriz de trazabilidad y la costumbre de medir antes de cambiar.

---

# 34. Cierre

Este roadmap busca equilibrar:

```text
aprender
+
construir
+
terminar
```

WorkDesk debe crecer mediante incrementos funcionales, comprensibles y versionables.

El objetivo no es programar todas las posibilidades imaginables desde el comienzo, sino llegar a un MVP sólido que demuestre:

- arquitectura;
- backend;
- frontend;
- base de datos;
- seguridad;
- reglas de negocio;
- UX;
- testing;
- Git;
- documentación;
- capacidad para llevar un proyecto de software desde la idea hasta una primera versión funcional.
