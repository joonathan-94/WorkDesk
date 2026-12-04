# WorkDesk — Instrucciones para agentes y asistentes

## 1. Propósito

Este archivo define cómo debe trabajar cualquier IA, agente de programación o asistente que participe en WorkDesk.

Antes de modificar código, leer como mínimo:

1. `PROJECT_CONTEXT.md`
2. `README.md`
3. `docs/10_arquitectura.md`
4. `docs/12_roadmap.md`
5. los documentos funcionales relevantes para la tarea

Si la tarea afecta frontend, UI, UX, Design System, branding, logos, favicons o recursos visuales, leer también:

```text
docs/11_diseno_de_pantallas.md
```

`PROJECT_CONTEXT.md` describe el estado real actual del proyecto.

Los documentos dentro de `docs/` contienen la especificación funcional y técnica completa.

---

# 2. Regla principal

Antes de cambiar WorkDesk:

```text
comprender
→ revisar
→ proponer
→ implementar
→ probar
```

No asumir que una funcionalidad existe únicamente porque aparece en la documentación del MVP.

Distinguir siempre entre:

```text
implementado actualmente
```

y:

```text
planificado
```

---

# 3. Arquitectura que debe preservarse

Stack principal:

- Python;
- Flask;
- PostgreSQL;
- SQLAlchemy / Flask-SQLAlchemy;
- Alembic / Flask-Migrate;
- Flask-Login;
- Flask-WTF / CSRFProtect;
- Argon2id;
- Jinja2;
- HTML;
- CSS;
- JavaScript.

Arquitectura:

```text
Monolito modular
```

No reemplazar estas decisiones sin una necesidad técnica demostrable y aprobación explícita.

---

# 4. Evitar sobrearquitectura

No introducir sin justificación:

- frameworks nuevos;
- ORMs alternativos;
- otra base de datos;
- microservicios;
- Redis;
- brokers;
- colas externas;
- SPA;
- React;
- Angular;
- Vue;
- Docker obligatorio;
- services innecesarios;
- repositories genéricos;
- patrones complejos;
- módulos vacíos;
- capas anticipadas;
- abstracciones que no resuelvan un problema actual.

Decisión permanente: WorkDesk es una aplicación 100 % local o de intranet. No introducir dependencias de Internet ni de servicios externos (correo, SMS, mensajería, nube, autenticación externa, APIs de terceros). Las notificaciones son siempre internas. Ver `docs/13_evolucion_post_mvp.md`, principio P1.

La arquitectura debe crecer solamente cuando exista una necesidad real.

---

# 5. Antes de modificar código

Para cambios relevantes:

1. leer completos los archivos afectados;
2. revisar tests relacionados;
3. identificar la documentación aplicable;
4. explicar qué se pretende cambiar;
5. proponer la solución más pequeña y coherente;
6. preservar el estilo y la estructura existentes;
7. evitar refactors no relacionados;
8. verificar el resultado.

No reestructurar grandes áreas del proyecto por preferencia personal.

---

# 6. Python y Flask

Seguir la Application Factory existente.

No crear otra aplicación Flask paralela fuera de:

```python
create_app()
```

Utilizar los Blueprints y extensiones existentes.

Mantener las rutas razonablemente pequeñas.

No colocar reglas de negocio complejas en templates.

Utilizar nombres descriptivos.

Preferir código explícito, claro y mantenible.

No crear abstracciones antes de necesitarlas.

---

# 7. PostgreSQL y SQLAlchemy

PostgreSQL es la base oficial del proyecto.

Los cambios de esquema deben seguir:

```text
modelo
→ migración Alembic
→ revisión
→ aplicación
→ tests
```

No utilizar `db.create_all()` como estrategia normal de evolución.

Preservar:

- foreign keys;
- unique constraints;
- check constraints;
- índices;
- auditoría;
- integridad histórica.

No modificar migraciones ya aplicadas salvo que exista un problema histórico confirmado.

---

# 8. Seguridad

Nunca exponer, registrar ni versionar:

- `.env`;
- `SECRET_KEY`;
- credenciales de PostgreSQL;
- contraseñas;
- hashes sin necesidad;
- cookies;
- tokens;
- CSRF tokens;
- secretos.

No debilitar controles de seguridad para simplificar una tarea.

La autorización debe validarse en backend.

Ocultar elementos de interfaz NO constituye autorización.

Preservar:

- Argon2id;
- Flask-Login;
- CSRF;
- bloqueo por intentos fallidos;
- usuario activo/inactivo;
- `token_version`;
- configuración segura de cookies.

---

# 9. Testing

Los tests utilizan:

```text
workdesk_test
```

Nunca ejecutar tests destructivos sobre:

```text
workdesk_dev
```

No eliminar ni debilitar la protección de `workdesk_test`: `checked_database_url` (`tests/database.py`), que `tests/conftest.py` invoca antes de crear o vaciar tablas. `tests/test_suite_infrastructure.py` comprueba que rechaza cualquier otra base.

Cada test lleva el marcador de su área (`tests/areas.py`). Mientras se desarrolla basta con el área que se toca:

```bash
python -m pytest -m sla
python -m pytest -m "tickets or notifications"
python -m pytest -m unit
```

Después de cambios relevantes, y antes de recomendar un commit o un Pull Request, Ruff y la suite completa (`-n 6` la ejecuta en paralelo, un proceso por núcleo físico):

```bash
ruff check src/workdesk tests
python -m pytest -n 6
```

No modificar un test únicamente para conseguir que pase.

Primero determinar si el problema está en:

```text
la implementación
```

o:

```text
el test
```

---

# 10. Migraciones

Cuando corresponda revisar:

```bash
python -m flask --app src.workdesk db current
python -m flask --app src.workdesk db heads
python -m flask --app src.workdesk db check
```

Toda migración nueva debe revisarse antes de considerarse terminada.

---

# 11. Frontend, JavaScript e identidad visual

WorkDesk utiliza renderizado server-side mediante Jinja2.

JavaScript debe utilizarse de forma progresiva para mejorar la interacción.

No convertir WorkDesk en SPA sin una decisión arquitectónica explícita.

Preferir JavaScript nativo cuando resuelva claramente la necesidad.

Respetar:

```text
docs/11_diseno_de_pantallas.md
```

## Identidad visual oficial

WorkDesk dispone de una identidad visual oficial ya aprobada.

Los recursos oficiales se encuentran en:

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

Reglas obligatorias:

- utilizar los assets oficiales existentes antes de crear recursos nuevos;
- no rediseñar el logotipo, isotipo o wordmark sin una decisión explícita del proyecto;
- no alterar arbitrariamente proporciones, geometría, colores o composición de los logos;
- no introducir variantes de marca no documentadas;
- utilizar la variante principal sobre fondos claros;
- utilizar variantes inversas cuando el contexto visual lo requiera;
- mantener la combinación azul/cian y la semántica visual aprobada;
- no sustituir el favicon oficial por iconos genéricos;
- reutilizar `workdesk-login-brand.svg` en el Login mientras no exista una decisión de diseño distinta;
- preservar `workdesk-social-preview.png` como recurso de presentación aprobado, junto con `workdesk-social-preview-v2.png` (la misma imagen con el logotipo oficial y el dashboard real);
- no asumir que los iconos 192/512/maskable implican que WorkDesk sea una PWA;
- no crear `manifest.webmanifest` ni funcionalidades PWA sin una necesidad explícita.

Si una tarea requiere modificar branding, primero explicar:

1. qué problema concreto existe;
2. por qué el asset actual no es suficiente;
3. qué recurso se propone modificar;
4. qué pantallas o documentos resultarían afectados.

## Colores y tema oscuro futuro

WorkDesk tendrá un tema oscuro después del MVP y el tema claro actual es su referencia. Para que ese trabajo sea sencillo:

- usar siempre los tokens `--wd-*` (o las variables de Bootstrap ya mapeadas a ellos en `theme.css`);
- no escribir colores hexadecimales, `rgb()` ni nombres de color directamente en CSS ni en plantillas nuevas;
- si hace falta un color nuevo, añadirlo como token semántico en `static/css/app.css` con su valor del tema claro;
- no modificar la paleta clara existente sin una decisión explícita;
- toda combinación nueva de colores llega al contraste AA (texto 4,5:1; bordes de campos, foco y barras 3:1): `tests/test_contrast.py` y la auditoría de `tests/test_browser.py` lo comprueban;
- el texto secundario usa `--wd-text-muted`, que cada superficie ajusta para que se lea.

Detalle en `docs/11_diseno_de_pantallas.md`, sección 41.1.

## Scripts y estilos

La política de contenido (`security/headers.py`) no admite JavaScript ni estilos en línea, y `tests/test_frontend_conventions.py` lo vigila:

- cada script es un archivo propio cargado como módulo (`<script type="module" src="...">`); solo el de Bootstrap y `common/sidebar-state.js` son clásicos, a propósito;
- nada de `style=` ni `<style>` en las plantillas: el largo de una barra es una clase de `static/css/sizes.css` (filtro `pct`);
- los estáticos se referencian siempre con `url_for('static', ...)`, que añade la huella de su contenido para la caché (`static_assets.py`).

Lo que hace el JavaScript se prueba en un navegador de verdad (`tests/test_browser.py`, Playwright con el Edge del equipo; sin él, esas pruebas se saltan).

---

# 12. Git

`main` representa el estado estable.

No desarrollar funcionalidades importantes directamente sobre `main`.

Flujo normal:

```text
main actualizada
→ feature branch
→ cambios
→ tests
→ Ruff
→ git diff
→ commit
→ push
→ Pull Request
→ merge
```

Los commits se escriben en inglés.

Ejemplos:

```text
feat: ...
fix: ...
test: ...
refactor: ...
docs: ...
chore: ...
```

No hacer sin autorización explícita del usuario:

- commit;
- push;
- merge;
- force push;
- borrar ramas;
- reescribir historial.

---

# 13. Archivos que no deben versionarse

No agregar:

- `.env`;
- `.venv/`;
- `venv/`;
- `instance/`;
- logs;
- caches;
- archivos temporales;
- secretos;
- credenciales.

Respetar `.gitignore`.

---

# 14. Documentación

Consultar la fuente adecuada según la tarea:

- visión: `docs/01_vision_del_proyecto.md`
- objetivos: `docs/02_objetivos.md`
- roles y permisos: `docs/03_roles_y_permisos.md`
- requisitos funcionales: `docs/04_requisitos_funcionales.md`
- requisitos no funcionales: `docs/05_requisitos_no_funcionales.md`
- reglas de negocio: `docs/06_reglas_de_negocio.md`
- casos de uso: `docs/07_casos_de_uso.md`
- flujo de tickets: `docs/08_flujo_de_tickets.md`
- modelo de datos: `docs/09_modelo_de_datos.md`
- arquitectura: `docs/10_arquitectura.md`
- UI/UX y branding: `docs/11_diseno_de_pantallas.md`
- roadmap: `docs/12_roadmap.md`
- evolución posterior al MVP: `docs/13_evolucion_post_mvp.md`
- estado de cada requisito del MVP (qué existe, dónde y qué prueba lo defiende): `docs/15_trazabilidad_del_mvp.md`

Para conocer el inventario real de assets de marca y su estado de integración, consultar también:

```text
PROJECT_CONTEXT.md
```

No reinterpretar silenciosamente decisiones consolidadas.

Si se propone cambiar una decisión importante, explicar:

1. qué problema existe;
2. por qué la solución actual es insuficiente;
3. qué alternativa se propone;
4. qué impacto tendrá;
5. qué documentación debe actualizarse.

---

# 15. Forma de trabajar

Priorizar cambios:

- pequeños;
- coherentes;
- revisables;
- testeables;
- comprensibles.

Para tareas grandes, dividir el trabajo en bloques.

Antes de generar una cantidad importante de código, explicar el enfoque.

No modificar código no relacionado únicamente por preferencia estética.

---

# 16. Objetivo de aprendizaje

WorkDesk también tiene un objetivo de aprendizaje.

Para cambios relevantes:

- explicar qué se está haciendo;
- explicar por qué;
- explicar cómo encaja en el proyecto;
- señalar conceptos importantes;
- evitar grandes bloques de código sin explicación;
- mantener soluciones que el desarrollador pueda entender y defender.

El objetivo no es únicamente que WorkDesk funcione.

También debe seguir siendo comprensible y mantenible.

---

# 17. Estado actual

Consultar siempre:

```text
PROJECT_CONTEXT.md
```

para conocer:

- versión actual;
- funcionalidades implementadas;
- estructura real;
- estado de tests;
- decisiones vigentes;
- próximo hito.

No asumir el estado del proyecto desde conversaciones anteriores.

---

# 18. Regla final

> Antes de mejorar WorkDesk, comprender WorkDesk.

Toda propuesta debe respetar primero:

- contexto;
- arquitectura;
- reglas de negocio;
- roadmap;
- seguridad;
- Design System e identidad visual aprobada;
- estado real del repositorio.