# 18. Guía de uso

Cómo se usa WorkDesk pantalla por pantalla: configurar los catálogos, crear y seguir tickets, los dashboards, la carga de trabajo, la reasignación, los reportes, las exportaciones, la retención, la configuración, la base de conocimiento y el ciclo de vida de un ticket. Al final, un recorrido de prueba con los usuarios de demostración, rol por rol.

---

## Configurar categorías y ubicaciones

Los tickets necesitan una categoría y, opcionalmente, una ubicación. WorkDesk solo trae la categoría de respaldo `Sin clasificar`; el resto lo define cada organización desde la interfaz, con la sesión del Administrador iniciada:

1. En el menú lateral, abre **Administración**.
2. **Categorías** → **Nueva categoría**. El nombre es obligatorio; la descripción y el orden son opcionales (las categorías con número menor aparecen primero). Para un equipo de soporte TI, por ejemplo: `Accesos y cuentas`, `Correo`, `Hardware`, `Software`, `Redes`, `Impresoras`.
3. **Ubicaciones** → **Nueva ubicación**. Indica el nombre y, si quieres, el tipo (Sucursal, Oficina, Edificio, Piso, Área, Instalación u Otra). Por ejemplo, `Casa matriz` (Sucursal) o `Edificio A - Piso 2` (Piso).
4. **Prioridades** (opcional): puedes cambiar el nombre y la descripción de las cuatro prioridades, o desactivar alguna. Su nivel y su tono son fijos, y siempre debe quedar al menos una activa.
5. **Motivos de espera** (opcional): `seed-catalogs` ya carga cinco. Puedes renombrarlos, crear otros (con la casilla "Permite añadir un texto libre" para los genéricos) o desactivarlos. Se ofrecen al poner un ticket en espera.
6. **Estados y transiciones** (opcional): renombra los estados si tu equipo usa otras palabras y deshabilita las transiciones que no uses (por ejemplo, el cierre directo). Los seis estados y sus transiciones son estructurales: no se crean ni se eliminan, y hay transiciones protegidas que no se pueden deshabilitar.

Reglas que conviene conocer:

- El nombre no puede repetirse dentro de un mismo catálogo, sin distinguir mayúsculas. Si dos edificios tienen un `Piso 2`, nómbralos `Edificio A - Piso 2` y `Edificio B - Piso 2`.
- **Desactivar** un valor no afecta a los tickets que ya lo usan: solo deja de poder elegirse en tickets nuevos. Se puede reactivar cuando quieras.
- `Sin clasificar` se puede renombrar, pero no desactivar.
- Cada cambio queda registrado en la auditoría administrativa.

Si solo quieres probar el sistema, bastan tres o cuatro categorías y una o dos ubicaciones.

Si cargas los [tickets de demostración](#tener-tickets-con-los-que-probar) no necesitas crear nada de esto antes: el comando crea las categorías `Redes`, `Hardware`, `Correo` e `Impresoras` y las ubicaciones `Suc Lo Marcoleta` y `Suc Manuel Antonio Matta` si faltan.

---

## Crear un ticket

Con las categorías (y, si quieres, las ubicaciones) ya creadas, cualquier usuario puede registrar un ticket desde **Crear ticket**, en el menú lateral:

1. **Título** (obligatorio, hasta 200 caracteres) y **Descripción** (obligatoria, hasta 2000; un contador muestra cuántos llevas). No incluyas contraseñas ni información sensible.
2. **Categoría** (obligatoria): si no sabes cuál elegir, `Sin clasificar` aparece siempre al final de la lista. **Prioridad** (obligatoria; viene preseleccionada `Media`) y **Ubicación** (opcional).
3. **Solicitantes**, solo para Técnico, Supervisor y Administrador y de forma opcional: marca a las personas a cuyo nombre se crea el ticket (hay un buscador sobre la lista). Si no eliges a nadie, el ticket se crea sin solicitante, por ejemplo una mantención interna. Un Solicitante no ve esta sección: queda siempre como su propio solicitante.
4. **Archivos** (opcional): arrástralos a la zona o elígelos; antes de enviar ves la lista, con su tamaño y **Quitar**. En un celular aparece además **Tomar foto**.

Mientras escribes el título, si la base de conocimiento tiene guías que podrían resolverlo, aparecen debajo con **Esto podría ayudarte** (se abren en otra pestaña, para no perder lo escrito). Es solo una ayuda: nunca impide crear el ticket.

Al crearlo se abre el detalle del ticket, con su número (`#1`, `#2`...), su estado inicial `Nuevo`, el resumen y el historial. Quien crea el ticket queda registrado como **creador**, aunque no sea el solicitante.

Para probar los distintos roles sin crear usuarios a mano, carga el equipo de demostración con `seed-demo` (paso 5 de la preparación inicial) y, si quieres datos con los que ver los listados, `seed-demo-tickets` (paso 8). Con un Solicitante comprueba que solo ve los tickets que creó o donde es solicitante; el de cualquier otra persona responde "no encontrado".

---

## El dashboard del Solicitante

Al iniciar sesión como **Solicitante** se abre un resumen de tus solicitudes:

- **Cuatro contadores**, cada uno un enlace al listado que lo explica: *Tickets abiertos*, *En progreso*, *Requieren tu revisión* (resueltos que esperan que confirmes o rechaces la solución) y *Cerrados recientemente* (los últimos 7 días).
- **Un aviso** cuando tienes soluciones por revisar: con una sola, el botón abre ese ticket; con varias, abre el listado filtrado.
- **Mis tickets recientes** (los 5 con actividad más reciente, con quién los atiende) y **Notificaciones recientes**.

No muestra SLA, grupos, carga de técnicos ni métricas globales: solo lo tuyo. Con los datos de demostración, cada Solicitante tiene al menos una solución por revisar.

---

## El dashboard del personal

Técnico, Supervisor y Administrador abren, al iniciar sesión, un resumen operativo del equipo:

- **Seis contadores**, cada uno un enlace al listado que lo explica: *Tickets abiertos*, *Sin asignar*, *Críticos*, *Fuera de SLA*, *Próximos a vencer* y *En espera*. Si hay tickets críticos sin asignar aparece además un aviso.
- **Tickets abiertos prioritarios:** los 8 en trabajo con mayor prioridad y, dentro de cada prioridad, el que vence antes, con su SLA.
- **Carga de trabajo** compacta (los técnicos con más tickets activos y los sin asignar), con enlace a la pantalla completa.
- **Actividad reciente:** los últimos 10 eventos de los tickets, con quién y cuándo. Solo dice qué pasó: nunca copia el texto de un comentario o de una nota.
- El **Técnico** ve además *Mi trabajo* (sus tickets activos, críticos, con SLA en riesgo y los que resolvió en 7 días) y el **Administrador** un bloque con los usuarios activos por rol, el calendario laboral y las políticas de SLA.

Las definiciones son las de la carga de trabajo (un ticket *activo* no está Resuelto ni Cerrado), así que las cifras coinciden entre las dos pantallas.

**Si vienes de una versión anterior**, esta entrega incluye una migración (un índice del historial para la actividad reciente): ejecuta `python -m flask --app src.workdesk db upgrade`.

---

## La carga de trabajo

El personal (Técnico, Supervisor y Administrador) tiene la opción **Carga de trabajo** del menú (`/workload`). Es una pantalla para *analizar* cómo está repartido el trabajo, no un ranking:

- **Cinco indicadores** enlazados al listado que los explica: *Tickets activos* (ni Resueltos ni Cerrados), *Sin asignar*, *Críticos*, *SLA en riesgo* (próximos a vencer más vencidos) y *Sin actividad reciente*.
- **Carga por técnico:** activos, en progreso, en espera, críticos y SLA en riesgo, con una barra de distribución por prioridad (comparativa, con su texto equivalente). Cada número abre el listado de esos tickets.
- **Carga por grupo**, con una fila «Sin grupo».
- **Filtros** por grupo, prioridad, estado y técnico, búsqueda por nombre y orden de la tabla.
- Un ticket con varios técnicos cuenta en cada uno: la suma de la tabla puede superar al total, y la pantalla lo explica.
- **Carga alta:** si un técnico llega a `WORKLOAD_HIGH_ACTIVE_TICKETS` tickets activos (10 por defecto, `0` lo desactiva) aparece una insignia con texto. Solo informa: no impide asignarle más tickets.
- **Sin actividad reciente:** tickets en trabajo, creados hace más de 7 días (`INACTIVE_TICKET_DAYS`, configurable en **Administración → Carga y planificador**; `0` lo apaga) en los que nadie del equipo hizo nada en ese tiempo. Los comentarios del solicitante no cuentan: un ticket donde pregunta y nadie responde es justo el que hay que mirar. Aparece en la tarjeta, en una columna por técnico y por grupo, y como casilla en «Más filtros» del listado. Solo informa.

Con los datos de demostración, Valentina Pizarro aparece con carga alta. Un Solicitante que abre `/workload` recibe un error 403.

---

## La reasignación masiva

Cuando un técnico no está disponible (vacaciones, licencia, renuncia...), el **Supervisor** o el **Administrador** pueden pasar sus tickets a otros técnicos en una sola operación, desde **Reasignación** del menú (`/reassign`) o desde el botón «Ir a reasignación» de la carga de trabajo:

1. **Elegir.** Se escoge al técnico de origen (también uno desactivado que aún tenga trabajo), se ven sus tickets en trabajo —con filtros por prioridad, estado y grupo, y todos marcados— y se eligen los técnicos de destino (con su carga actual, solo como información) y el motivo.
2. **Revisar.** Un resumen muestra cuántos tickets recibe cada técnico, con cuántos quedaría y a quién pasa cada ticket. **Todavía no se cambió nada.**
3. **Confirmar.** Se ejecuta y se muestra lo reasignado y lo omitido (por ejemplo, un ticket que mientras tanto se cerró o que otra persona ya movió), cada uno con su motivo.

Con varios destinos, los tickets se reparten por turnos. La asignación anterior queda registrada (no se sobrescribe), cada ticket anota en su historial el cambio de técnico y hay una única entrada de auditoría con el resumen. Los solicitantes reciben un aviso por ticket y cada técnico un resumen; ninguno incluye el motivo. Todo funciona sin JavaScript.

---

## Los reportes

El personal tiene la opción **Reportes** del menú (`/reports`). Responde qué pasó en un período: cuántos tickets entraron, cuántos se resolvieron y en cuánto tiempo.

- **Período:** los últimos 7, 30 (por defecto) o 90 días, el último año o unas fechas a elección (como mucho un año). Cada cifra se compara con el período anterior de la misma duración.
- **Filtros** por grupo, técnico, categoría y prioridad.
- **Cuatro cifras:** tickets creados, tickets resueltos, tiempo medio de resolución (con su mediana, que no se deja arrastrar por un caso excepcional) y tickets fuera de SLA.
- **Gráficos:** los creados por estado, por categoría y por prioridad, y el tiempo de resolución semana a semana. El gráfico semanal tiene su tabla equivalente.
- **Resumen por técnico:** cuántos tickets gestionó cada uno, cuántos siguen en trabajo, cuántos resolvió y cuánto tardó, más una fila con los tickets sin asignar.
- **Cada número abre el listado de esos tickets**, y el listado muestra exactamente esa cifra.
- **No es un ranking:** los técnicos se ordenan por apellido y nada califica a una persona. Un Técnico ve las cifras del equipo, pero en la tabla solo su propia fila. Un Solicitante no tiene acceso (error 403).

Los gráficos se dibujan en el servidor, sin librerías ni JavaScript. Las definiciones exactas (qué cuenta como resuelto, cómo se mide el tiempo) están en `docs/06_reglas_de_negocio.md` (RN-179).

---

## Exportar a CSV y Excel

El listado de tickets, los reportes y la auditoría tienen dos botones, **CSV** y **Excel**, que descargan **exactamente lo que se ve**: los mismos filtros, la misma pestaña, el mismo orden y solo lo que tu rol puede ver. Un Solicitante exporta sus tickets, sin datos internos; un Técnico exporta los reportes con solo su fila en la tabla por técnico; solo el Administrador exporta la auditoría.

- **Excel (XLSX)** se abre directamente, con las fechas como fechas y una hoja por sección en los reportes.
- **CSV** va en UTF-8 y separado por comas, para importarlo en otra herramienta. En una hoja de cálculo configurada en español, abrirlo con doble clic puede dejar todo en una columna: usa Excel o la opción «Importar» de tu hoja de cálculo.
- **Nada se ejecuta al abrir el archivo:** un texto que parece una fórmula (por ejemplo, un título que empieza por `=`) llega como texto. Es una defensa contra la inyección de fórmulas, un ataque conocido con las exportaciones.
- **Cada exportación queda en la auditoría,** con quién la hizo, qué, en qué formato, cuántas filas y con qué filtros.
- **Como mucho 50 000 filas.** Si son más, WorkDesk te pide acotar los filtros.
- **El archivo es una foto de un instante:** lo que otras personas crean mientras se escribe no se cuela a medias ni repite filas.
- **Como mucho dos exportaciones a la vez.** Una exportación grande ocupa al servidor unos segundos; si ya hay dos en curso, WorkDesk te pide reintentar en unos segundos.

---

## La retención

**Administración → Retención** decide cuánto se conserva de lo que no forma parte de la historia de un ticket. Las cuatro políticas **empiezan apagadas**: nada se borra hasta que las enciendes.

| Política | Qué borra | Plazo sugerido |
| --- | --- | --- |
| Notificaciones leídas | Las ya leídas, contadas desde que se crearon. Una sin leer no se borra nunca. | 90 días |
| Registro de accesos | Los inicios de sesión, intentos fallidos y cierres de sesión. | 365 días (al menos 30) |
| Archivos de adjuntos eliminados | Solo el archivo en disco: el ticket conserva que existió y quién lo eliminó. | 90 días |
| Respaldos | Los más antiguos de la carpeta de respaldos, conservando los más recientes. | 14 respaldos |

- **Antes de encender una, la pantalla te dice cuánto borraría hoy** con el plazo que tiene.
- **Se conservan siempre** los tickets, su historial y la auditoría: son la historia y la evidencia de WorkDesk. Los logs tienen su propio límite, la rotación por tamaño.
- **La aplica el planificador** (`run-scheduler`) en cada pasada, por tandas. Cada pasada que borra algo queda en la auditoría como «Retención aplicada», con cuánto borró de cada política, y `run-scheduler --once` lo informa en una línea («Retención: 4 elementos eliminados.»).
- **Encenderla, apagarla o cambiar un plazo** queda en la auditoría como cualquier otro cambio de configuración.

---

## La configuración

Desde **Administración**, el Administrador cambia sin tocar el `.env` los plazos, límites e interruptores de WorkDesk. Cada pantalla agrupa un tema:

| Pantalla | Qué se cambia |
| --- | --- |
| Seguridad y sesión | Intentos fallidos antes de bloquear, tiempo de bloqueo, longitud mínima de contraseña, inactividad y duración de la sesión |
| Cierre y reapertura | Si se cierran solos los tickets resueltos sin validar, su plazo y el plazo para reabrir |
| Archivos | Tamaño máximo por archivo (en KB) y archivos por ticket |
| Comentarios y edición | Tiempo para corregir un comentario propio y la reserva de un ticket mientras se edita |
| Creación de tickets | Si la ubicación es obligatoria y la sensibilidad de la advertencia de duplicados |
| Carga y planificador | La marca de «carga alta» y la frecuencia del planificador |
| Activos | Con cuántos tickets se sugiere revisar el reemplazo de un equipo y con cuántos días se avisa del fin de su garantía |
| Proyectos | Si el módulo de proyectos está encendido |
| SLA | Los objetivos por prioridad, el calendario laboral y el interruptor general del SLA |
| Notificaciones | Qué aviso interno recibe cada destinatario |
| Auditoría | No cambia nada: consulta quién hizo qué, los accesos y la historia de cada ticket (ver más abajo) |

- **El `.env` es solo el valor inicial:** mientras nadie guarde otro, rige el de la variable de entorno (o el de fábrica). Cada valor guardado se marca «Valor propio» y se puede **Restablecer**.
- Los valores se validan juntos (por ejemplo, la renovación del bloqueo debe ser menor que su duración), con el error junto a su campo, y cada cambio queda en la auditoría con un motivo opcional.
- Si otra persona cambió la misma pantalla mientras la editabas, no se guarda nada y se avisa.
- **Con el SLA apagado** no se muestra ni se avisa nada del SLA, pero se sigue calculando: al encenderlo, todo está al día.
- **La auditoría** (**Administración → Auditoría**, solo el Administrador) reúne tres registros que nadie puede modificar ni borrar. **Administrativa** muestra quién cambió qué, con el antes y el después y el motivo. **Accesos** muestra cada inicio de sesión, cada intento fallido con su causa y cada cierre de sesión, con la IP. **Tickets** muestra todo lo que pasó en cada ticket, también lo interno. Se filtra por fechas, persona, tipo de acción, entidad, resultado, IP o número de ticket.
- **Los avisos se apagan, no se inventan:** la pantalla de notificaciones solo permite apagar o encender los avisos que WorkDesk ya sabe enviar, así que ningún ajuste puede mandar algo interno a un Solicitante. Dos avisos son obligatorios.

---

## Los activos

**Activos**, en el menú del personal, dice qué equipos hay, en qué condición están y quién tiene cada uno.

- **Nuevo activo** pide el código de inventario (el de la etiqueta, que no se repite) y el tipo; lo demás se puede completar después.
- En la ficha, **Asignar** entrega el equipo a una persona. Si ya lo tenía alguien, **Reasignar** cierra esa asignación y abre la nueva; **Registrar devolución** lo deja disponible. El historial muestra todas.
- Un equipo que no sirve más no se borra: un Supervisor o el Administrador lo **da de baja** y sigue consultable con el filtro **Inventario → Dados de baja**.
- Cada persona ve los equipos que tiene en **Mi cuenta → Mis equipos**.
- **Tickets del equipo**, en la ficha, reúne todos los que se le vincularon y cada cuánto aparece uno.
- **Revisar reemplazo** marca los que ya cumplieron su vida útil o fallan seguido (3 tickets en 12 meses). El filtro **Ciclo de vida** los lista, y también las garantías por vencer. Con el planificador en marcha, los Supervisores y Administradores reciben un aviso. Los dos plazos se cambian en **Administración → Activos**.

**En un ticket**, la tarjeta **Equipos** muestra los que tiene quien lo pidió: **Vincular** deja anotado cuál falla. Para otro (una impresora, el equipo de otra persona), entra en **Gestionar** y búscalo.

**Importar muchos de una vez.** En **Activos** y en **Administración → Usuarios**, el botón **Importar** crea hasta 500 activos o 200 cuentas desde un CSV:

1. Pulsa **Descargar plantilla**, ábrela en Excel y completa una fila por equipo o por persona. La misma pantalla explica cada columna; las opcionales se pueden borrar.
2. Guárdala como CSV, súbela y pulsa **Revisar archivo**. Todavía no se guarda nada: si algo no vale, verás la fila, la columna y el motivo de cada problema.
3. Si todo está bien, **Importar**. Se guarda todo o nada.

Al importar usuarios, la última pantalla muestra la contraseña temporal de cada persona **una sola vez**: cópialas antes de salir.

## Los proyectos

**Proyectos**, en el menú del personal, reúne el trabajo planificado: lo que tiene un objetivo, un plazo y varias personas. El trabajo se divide en tareas.

- **Nuevo proyecto** pide solo el nombre y la forma de trabajo: Clásico, Kanban, Scrum o Personal. De ella salen los estados de partida, que después se cambian. Quien lo crea queda como Responsable.
- **Quién lo ve.** Uno *privado*, sus participantes y los Administradores. Uno *de equipo*, además, los Supervisores de su grupo. Solo un Supervisor o el Administrador crea proyectos de equipo.
- **Empezar, Pausar, Completar y Cancelar** están en el encabezado. Cancelar pide un motivo. Un proyecto terminado no admite cambios hasta **Reabrir**.
- **El resumen** dice cuánto avanzó, qué está atrasado o bloqueado y qué pasó últimamente. **Archivos** reúne los del proyecto y los de sus tareas, e **Historial**, todo lo que ocurrió.
- **Archivar** lo saca del listado sin cambiar su estado. Se encuentra con la vista **Archivados**.
- **La estrella** pone un proyecto primero en tu lista. Nadie más la ve.
- **Configuración**, solo para quien gestiona el proyecto, agrega y quita personas, ordena los estados de las tareas y define las etiquetas y los campos. Siempre queda un Responsable, y al menos un estado «Por hacer», uno «Hecha» y uno «Cancelada».
- **Eliminar** solo lo puede hacer el Administrador, y solo si el proyecto nunca tuvo contenido. Es para uno creado por error; los demás se cancelan o se archivan.

### Las tareas

**Nueva tarea**, en el encabezado del proyecto, pide solo el título. Quien participa en el proyecto crea tareas y edita las que creó o tiene asignadas; las demás las edita quien gestiona el proyecto.

- **Subtareas:** hasta tres niveles. El avance de una tarea dividida se calcula con sus partes, según lo que dura cada una; el de las demás se informa en su página. Sus fechas también se calculan: del primer día al último de sus partes.
- **Dependencias:** en la página de una tarea, quien gestiona el proyecto dice qué tiene que pasar antes, con una frase: «empieza cuando termina», «empieza junto con», «termina junto con» o «termina cuando empieza» otra tarea, y con días de espera si hacen falta. WorkDesk avisa si las fechas no lo cumplen o si alguien se adelanta, pero no lo impide.
- **Estado, avance, fechas, prioridad y responsables** se cambian con un clic sobre cada dato. Una tarea con subtareas se termina cuando todas lo están: WorkDesk lo sugiere.
- **Lista de verificación:** pasos cortos que se marcan con un clic.
- **Bloquear** deja escrito qué impide avanzar, sin cambiar el estado.
- **Conversación:** nombra a alguien con `@usuario` para avisarle. Siempre es interna: ningún Solicitante la ve.
- **Seguir** una tarea avisa de sus comentarios y cambios de estado. Quien la crea o la tiene asignada ya la sigue.
- **Vencimientos:** el planificador avisa el día laboral anterior y cuando la fecha pasó sin terminarla. Si no tiene responsable, avisa a los del proyecto.
- Una tarea no se elimina: se pasa a «Cancelada» y deja de contar en el avance.

### Mis tareas

**Mis tareas**, en el menú, reúne todo lo que tienes asignado, en proyectos y en tickets: lo vencido, lo de hoy, lo de los próximos 7 días y lo demás. Marca la casilla de una tarea para terminarla. Si es de un proyecto, el aviso ofrece **Deshacer**.

### Las tareas de un ticket

En el detalle de un ticket, la tarjeta **Tareas** permite dividirlo: cada tarea tiene un título y, si hace falta, una persona y una fecha. El Solicitante no las ve.

**Un ticket con tareas pendientes no se puede resolver** ni cerrar directamente: termínalas o quítalas antes. Sí se puede cancelar, marcar como duplicado o cerrar de forma excepcional.

### Las etiquetas y los campos

Cada proyecto puede tener datos que los demás no necesitan. Los define quien gestiona el proyecto, en **Configuración**.

- **Etiquetas:** un nombre y un color para agrupar tareas por tema, por ejemplo «Compras». Las tres vistas filtran por ellas.
- **Campos personalizados:** un dato más en cada tarea, por ejemplo «Proveedor» o «Fecha de entrega». Puede ser un texto, un número, una fecha, una lista de opciones, una persona, una casilla o un enlace. El tipo se elige al crearlo y después no se cambia.
- **Un número** se escribe `1.500` o `2,5`.
- **Archivar** esconde una etiqueta o un campo sin perder nada: al restaurarlo, cada tarea recupera lo que tenía.
- **Quitar una opción** de una lista deja de ofrecerla. Las tareas que ya la tienen la conservan.

### Unir proyectos, tickets y equipos

- **Desde un ticket,** el panel **Proyecto** lo vincula a una tarea que ya existe o crea una nueva. Solo muestra las tareas de los proyectos que puedes ver.
- **Desde una tarea, Tickets y equipos → Gestionar** busca un ticket o un equipo para vincularlo, o crea un ticket con el título y la descripción de la tarea. Revísalos: quien lo solicita los verá.
- **Una tarea por equipo:** en **Nueva tarea**, el enlace **Crea una tarea por cada uno** deja elegir varios equipos. Con «Renovar» se crea «Renovar NB-012 (Notebook Dell...)» para cada uno.
- Cerrar un ticket no cambia sus tareas. Cuando todos los de una tarea están cerrados, WorkDesk sugiere terminarla.

### La Lista, el Tablero, la Tabla y el Gantt

Son cuatro formas de ver las mismas tareas. Los filtros quedan en la dirección de la página: guárdala o compártela.

- **Lista:** todas las tareas, con las subtareas dentro de cada una. La flecha pliega una y **Plegar todo**, el resto. En la última fila, escribe un título y pulsa Enter para crear una tarea.
- **Una lista muy larga** muestra las primeras 500 tareas; **Mostrar todas**, al final, trae el resto.
- **Tablero:** una columna por estado. Arrastra una tarjeta para cambiar su estado o usa su botón de flechas, que también sirve con el teclado. **Carriles** separa las tarjetas por responsable, prioridad o tarea principal.
- **Tabla:** las tareas en columnas, por grupos, con la suma de los números de cada grupo. **Columnas** elige lo que se ve, **Agrupar** cambia los grupos y el título de una columna ordena por ella.
- **Gantt:** las tareas en el tiempo. Tiene su propia sección, más abajo.
- **Límite en curso:** si una columna supera el suyo, el número cambia de color. Es un aviso y no impide mover tareas.
- **Cambiar un dato:** haz clic en el estado, las fechas, los responsables, el avance o cualquier celda de la Tabla. Solo se ofrecen en las tareas que puedes editar.
- **Deshacer:** el aviso de cada cambio lo ofrece unos segundos. No deshace nada si otra persona modificó la tarea después.
- **El título** abre la tarea a un lado, sin salir de la vista. **Abrir** lleva a su página completa y Escape cierra el panel.
- **Buscar:** mira el título, la descripción y los comentarios. Con tilde encuentra más: «cotización» también trae «cotizaciones» y «cotizar».
- **Vistas** guarda los filtros, los grupos y las columnas con un nombre. Una vista es solo tuya, salvo que gestiones el proyecto y la compartas. Si cambias algo, dice «Con cambios»: guárdalo encima o como una vista nueva.
- **Varias tareas a la vez:** en la Lista o la Tabla, marca sus casillas y elige en la barra de abajo qué cambiar. El aviso dice cuántas cambiaron, y cuáles no y por qué. No se deshace en bloque.
- **«Hay novedades»** aparece cuando otra persona cambió algo del proyecto. Pulsa **Recargar** cuando quieras.
- **Atajos de teclado:** pulsa `?` para verlos. Se desactivan en **Mi cuenta**.

### El Gantt

Cada tarea con fechas es una barra, y las flechas dicen qué depende de qué. Por ahora se mira; las fechas se cambian desde la tarea (ver «Mover una tarea», más abajo).

- **Las barras:** el color es el de su estado y la franja de abajo, su avance. Una barra fina es una tarea con subtareas y un rombo, un hito. La línea vertical marca hoy, y los fines de semana y feriados van sombreados.
- **Señala una tarea** para ver su cadena: en azul, lo que va antes; en morado, lo que viene después. Las demás se atenúan. Con el teclado ocurre lo mismo al pasar por cada fila.
- **Una flecha en ámbar** es una dependencia que no se cumple. Señálala para saber qué fecha debería ser.
- **Ruta crítica** pinta en naranja las tareas que no pueden atrasarse sin atrasar el proyecto. Señala cualquier otra para saber cuánto puede atrasarse.
- **Días, Semanas y Meses** cambian la escala y **Hoy** vuelve a la fecha actual. Para moverte, arrastra el fondo.
- **Las flechas** se ven todas, solo al señalar una tarea o ninguna. El Gantt recuerda tu elección en cada proyecto.
- **Haz clic en una barra** para abrir la tarea a un lado.
- **En el celular,** la lista muestra solo los nombres y el cronograma se desliza con el dedo.

### Mover una tarea

Cambia sus fechas desde la Lista, la Tabla, el panel o su página. Si otras dependen de ella, WorkDesk las mueve por ti, pero antes te muestra qué va a pasar:

- **La vista previa** dice qué tareas se mueven, sus fechas de antes y después, y si cambia el término del proyecto. Nada cambia hasta que pulsas **Aplicar**.
- **Solo las posterga.** Si adelantas una tarea, las demás se quedan donde estaban. Cada una conserva los días laborales que dura.
- **No se mueven** las terminadas, las que están en curso ni las que tienen **Fecha fija**. Si una de ellas queda mal, se avisa qué fecha debería tener.
- **Fecha fija** se marca junto a las fechas. Sirve para lo que ya se acordó con alguien, como una entrega. Tú la puedes cambiar igual.
- **Si se mueve una tarea que no puedes editar,** no puedes aplicarlo, y la ventana dice a quién pedírselo.
- **Deshacer** devuelve todas a su lugar, mientras nadie las haya cambiado.
- **La holgura,** en la tarjeta **Planificación** de cada tarea, es cuántos días laborales puede atrasarse sin mover el término del proyecto. Si no tiene ninguna, dice **Ruta crítica**.

## La base de conocimiento

**Base de conocimiento**, en el menú lateral, la ven los cuatro roles:

- **Portada:** búsqueda, categorías, destacados y recientes. La búsqueda entiende el español («impresoras» encuentra «impresora») y no distingue tildes.
- **Quién ve qué:** el Solicitante, los artículos publicados y públicos; el Técnico, además sus propios borradores y los privados; el Supervisor y el Administrador, todo. Un artículo que no puedes leer responde como si no existiera.
- **Quién escribe:** el personal crea borradores; el Técnico edita los suyos mientras sean borradores; el Supervisor y el Administrador publican, retiran de publicación y destacan; solo el Administrador desactiva (no se borra nada). Cada acción tiene su confirmación y queda auditada.
- **En los tickets:** el personal vincula artículos a un ticket (también a uno cerrado) y crea un borrador a partir de la resolución, con el enlace **Crear artículo desde la resolución**. El Solicitante ve en su ticket los artículos públicos vinculados.
- **Posibles duplicados:** al crear un ticket, si hay tickets abiertos y recientes que parecen tratar de lo mismo, se muestran antes de crearlo. Nunca impide crear ni enseña tickets que no puedes ver.
- **Sugerencias al escribir:** en **Crear ticket**, mientras escribes el título, aparecen hasta cinco guías publicadas que podrías leer. Basta con que coincida una palabra significativa y lo que escribes no se guarda.

---

## Consultar y buscar tickets

La opción **Tickets** (para el personal) o **Mis tickets** (para el Solicitante), en el menú lateral, lista los tickets que cada persona puede ver:

- **Pestañas:** Todos, Abiertos y Cerrados, cada una con su contador. Se abre en **Abiertos**, que incluye todo lo que no está Cerrado (un ticket Resuelto sigue abierto porque espera la confirmación del solicitante).
- **Buscador:** acepta el número (`12` o `#12`), parte del título o de la descripción. El personal también puede escribir el nombre de un solicitante. La barra superior busca igual, en todas las pestañas.
- **Filtros:** estado y prioridad (y, para el personal, el SLA, incluida la opción «En riesgo»); y, en "Más filtros", categoría, ubicación, fechas de creación, de cierre y de resolución, «Solo en trabajo» (ni resueltos ni cerrados) y, para el personal, técnico («Sin asignar» incluido) y grupo; el Solicitante tiene además «Solo los que esperan tu revisión». Se pueden combinar entre sí y con el buscador. La tabla del personal muestra también los técnicos y el grupo de cada ticket.
- **Orden:** más recientes (por defecto), más antiguos, mayor prioridad primero o recién actualizados.
- **Paginación:** de 20 tickets por página; los enlaces conservan la búsqueda, los filtros y el orden.

Cada rol ve solo lo suyo desde la propia consulta a la base de datos: el personal ve todos los tickets y el Solicitante solo los que creó o donde es solicitante.

---

## Editar un ticket

Al abrir un ticket, el personal (Técnico, Supervisor y Administrador) ve dos botones; el Solicitante no los ve y, aunque abriera la dirección a mano, el servidor se lo impide:

- **Editar:** cambia el título, la descripción, la categoría y la ubicación. Solo se ofrecen valores activos, pero el valor que el ticket ya tiene se puede conservar aunque se haya desactivado después. Si no cambias nada, no se registra nada.
- **Cambiar prioridad:** pantalla aparte, porque **exige un motivo** (hasta 500 caracteres). Elegir la misma prioridad que ya tiene el ticket no genera ningún cambio.

Cosas que conviene saber:

- **Historial:** en el detalle, cada cambio muestra qué se modificó (por ejemplo, `Prioridad: «Media» → «Alta»`). El **motivo** de un cambio de prioridad lo ve solo el personal: el Solicitante ve qué cambió, pero no por qué.
- **Ediciones simultáneas:** si mientras editas un ticket otra persona lo modifica, al guardar verás un aviso y el formulario se recarga con los datos actuales, sin pisar su cambio. Además, mientras alguien tiene abierta la pantalla de editar (o de cambiar la prioridad), el ticket queda reservado para esa persona: las demás pueden consultarlo, pero no editarlo, y ven quién lo está editando.
- **Tickets cerrados:** no se editan ni se les cambia la prioridad; primero deben reabrirse (ver **Resolver, cerrar y reabrir**).

---

## El ciclo de vida de un ticket

Un ticket nace `Nuevo` y recorre estos estados. Cada cambio es una acción con su propia pantalla de confirmación y queda en el historial. Los nombres son los de fábrica: el Administrador puede renombrar los estados.

| Acción | Quién | Desde → hacia |
| --- | --- | --- |
| Asignar al primer técnico | Supervisor, Administrador; un Técnico se asigna a sí mismo | `Nuevo` → `Asignado` (automático) |
| Quitar al último técnico | los mismos | `Asignado` → `Nuevo` (automático) |
| Iniciar trabajo | Personal | `Nuevo` o `Asignado` → `En progreso` |
| Poner en espera | Personal | `En progreso` → `En espera` (con un motivo opcional) |
| Reactivar | Personal | `En espera` → `En progreso` |
| Resolver | Personal | `Nuevo`, `Asignado`, `En progreso` o `En espera` → `Resuelto` |
| Cierre directo | Personal | Esos cuatro → `Cerrado` (motivo «Cierre directo» o «Cancelación») |
| Confirmar la solución | Un solicitante del ticket | `Resuelto` → `Cerrado` |
| Rechazar la solución | Un solicitante del ticket (debe explicar qué falta) | `Resuelto` → `En progreso` |
| Cerrar sin validación (cierre excepcional) | Supervisor, Administrador (con un motivo) | `Resuelto` → `Cerrado` |
| Reabrir | Personal; un solicitante, solo un ticket cerrado y dentro del plazo | `Resuelto` o `Cerrado` → `En progreso` |

Dos ideas que atraviesan todo el flujo:

- **Un ticket cerrado siempre tiene fecha y motivo de cierre**, y es de solo lectura salvo para reabrirlo. Cancelar y marcar un duplicado no son estados: son un cierre con ese motivo.
- **Lo que el Solicitante no debe ver, no le llega por ninguna vía.** Las notas internas, el grupo, el escalamiento, las relaciones y los cambios de solicitantes quedan fuera de su historial; lo decide la consulta, no la plantilla.

Si dos personas actúan sobre el mismo ticket a la vez, la segunda recibe un aviso en lugar de pisar a la primera.

---

## Recorrido de prueba

Una lista de comprobación, de media hora si la sigues entera, para ver con tus propios ojos lo que hace WorkDesk en `v1.0.0`. Parte de una instalación terminada: los pasos 1 a 8 de la [preparación inicial](16_instalacion_y_operacion.md#preparación-inicial), es decir, con los usuarios de demostración (personas de cada rol), las categorías y ubicaciones de la demostración y los tickets de ejemplo ya cargados. Si prefieres no cargar los tickets de ejemplo, crea algunos a mano desde **Crear ticket**.

### Tener tickets con los que probar

Para ver la paginación, la búsqueda, los filtros y los historiales hacen falta muchos tickets. WorkDesk incluye un comando opcional que carga 108 tickets de demostración:

```bash
python -m flask --app src.workdesk seed-demo-tickets
```

**Antes de ejecutarlo** necesitas:

- los catálogos iniciales (`seed-catalogs`, paso 3) y los usuarios de demostración (`seed-demo`, paso 5), porque los tickets se crean a nombre de ese equipo.

**Qué crea**

- Tickets escritos como los escribiría gente real y poco técnica: títulos vagos («no puedo abrir el excel», «el wifi!!!!»), prisa, faltas de tilde, prioridades exageradas y, a veces, el problema equivocado (alguien dice «no tengo internet» y era un cable suelto). Otros los registra el personal a nombre de alguien, con un tono más ordenado.
- Un reparto realista: cerca de un 70 % lo crean Solicitantes y el resto el personal (con 0, 1 o 2 solicitantes); hay tickets en las cuatro categorías y en `Sin clasificar` (el usuario no siempre sabe elegir), en las cuatro prioridades, en ambas ubicaciones y algunos sin ubicación.
- Una cola creíble: lo viejo ya se atendió (32 tickets cerrados y 13 resueltos a la espera de confirmación) y lo abierto es en su mayoría reciente. De los 63 tickets activos, a media jornada unos 24 están dentro de plazo, 9 próximos a vencer y 27 vencidos; el SLA corre en horas laborales, así que esas cifras cambian con la hora a la que cargues la demostración. Quedan a propósito unos pocos tickets viejos que nadie atendió, para ver cómo se ve eso en los dashboards.
- Ocho tickets tienen además una historia posterior hecha por el personal: reclasificaciones, cambios de prioridad con motivo y títulos corregidos tras hablar con la persona. Quedan en el historial como en la aplicación real (el Solicitante ve qué cambió, pero no el motivo).
- Otros catorce, al final de la lista, ya han avanzado en el flujo (seis de ellos con grupo y técnicos asignados, uno solo con grupo y otro con dos técnicos). Los ocho primeros de ese bloque: quedan **En progreso** o **En espera**, con los cinco motivos de espera (uno con un texto libre) y un ticket que completó el ciclo iniciar, esperar y reactivar. El Solicitante ve que el ticket está en espera, pero no el motivo.
- Otros cuatro, también al final, muestran cambios de solicitantes después de crear el ticket: uno en el que el personal se equivocó de persona y la cambia por la correcta (con el motivo del retiro), uno que nació sin solicitante y al que después se agrega el jefe de bodega, uno al que se suma una segunda persona que luego se retira, y uno que creó un Solicitante a nombre de un colega: se le retira como solicitante pero, como lo creó, lo sigue viendo. Estos cambios son eventos internos del historial: el Solicitante no los ve.
- Otros cinco, al final de todo, tienen una conversación: respuestas del personal, comentarios del propio Solicitante y notas internas (un ticket con dos notas del equipo y un solo comentario público, para ver lo poco que ve el Solicitante). El Solicitante ve la conversación pública; las notas internas, solo el personal.
- Dos más, también al final, con archivos adjuntos reales (de texto: un registro de errores de un Solicitante, un diagnóstico del equipo y una lista `.csv` del ticket), guardados en `instance/uploads`. Así se puede probar la descarga y comprobar que los archivos de una nota interna no los ve el Solicitante.
- Siete más, al final de todo, recorren la resolución y el cierre: uno **Resuelto** esperando que la solicitante lo confirme (ella ve el aviso «¿Tu solicitud quedó resuelta?»), uno que la solicitante **confirmó** y se cerró con el motivo «Resolución validada», uno que la solicitante **rechazó** («Sigo sin poder entrar...») y que el técnico resolvió por segunda vez, un **cierre directo** sin solicitante (una mantención rutinaria), una **cancelación** (cierre directo con ese motivo), uno **Resuelto sin solicitante** que cerró un Supervisor con un **cierre excepcional** y uno que se cerró y el personal **reabrió** porque el problema volvió. Así la pestaña **Cerrados** tiene tickets y se puede probar cada camino.
- Cuatro más, al final de todo, con **duplicados y relaciones**: dos tickets de la bodega que repiten el del wifi (el personal los marca como duplicados y se cierran con el motivo «Duplicado», dejando al ticket del wifi como principal de ambos) y dos tickets que el personal relaciona con otros sin ser duplicados (una impresora y el wifi de la sala de reuniones). Solo el personal ve las relaciones.
- Fechas repartidas hasta unas nueve semanas atrás, **relativas al día en que lo ejecutes** y medidas en **tiempo laboral**: «hace 3 días» son tres días laborales antes de hoy, cada ticket se crea dentro de la jornada y los pasos posteriores del personal avanzan en horas laborales (el reloj salta noches, fines de semana y feriados). La jornada es la del calendario laboral vigente: el que guarde el Administrador en **Administración → SLA** o, si no hay ninguno, el de por defecto (lunes a viernes de 09:00 a 18:00, que se define en `DEMO_CALENDAR`, en `src/workdesk/worktime.py`). Nada queda fuera de ese calendario ni en el futuro, y si lo ejecutas un fin de semana, cuenta desde el último día laboral. Así los filtros por fecha y «Recién actualizados» se ven vivos en cualquier demostración.

**Cómo se comporta**

- **Puedes ejecutarlo de nuevo cuando quieras y no duplica nada.** Cada ticket de la lista tiene una `clave` estable, así que los que ya existen no se vuelven a crear: se **refrescan**. Sus fechas (creación, historial, solicitantes y última modificación) se recalculan respecto del día en que lo ejecutas, de modo que la demostración siempre parece reciente. Responde `Tickets demo creados: 0. Actualizados (ya existían): 108.`
- Un ticket demo se reconoce aunque después le cambien el título. Si lo editaste a mano mientras probabas, esa edición se desplaza junto con el ticket para que el historial siga en orden y nada quede en el futuro. El contenido (título, descripción, categoría, prioridad...) no se sobrescribe, y los tickets que creaste a mano no se tocan nunca.
- Crea las categorías (`Redes`, `Hardware`, `Correo` e `Impresoras`) y las ubicaciones (`Suc Lo Marcoleta` y `Suc Manuel Antonio Matta`) de la demostración que falten, y dice cuántas creó. Una que ya existe no se toca; si la desactivaste, la respeta: los tickets que la usan quedan en `Sin clasificar` o sin ubicación y el comando te avisa con un mensaje `Aviso:`.
- Si falta `seed-demo` o `seed-catalogs`, se detiene con un mensaje que dice qué ejecutar primero y no carga nada. Si algo falla a mitad de la carga, se revierte todo.
- Se niega a ejecutarse con `APP_ENV=production`.
- Los tickets que no avanzaron en el flujo quedan en `Nuevo`. Los de la resolución y el cierre quedan Resueltos o Cerrados, así que la pestaña **Cerrados** tiene contenido. El comando necesita que `seed-catalogs` haya cargado las transiciones entre estados y los tipos de relación: si cargaste los catálogos antes de esta versión, ejecútalo de nuevo (no duplica nada).

**Cómo mejorarlo.** Los textos están separados de la lógica: para cambiar un título, una prioridad o la antigüedad de un ticket, o para añadir más, se edita la lista de [`src/workdesk/seeds/demo_tickets_data.py`](../src/workdesk/seeds/demo_tickets_data.py) sin tocar el código que los carga. En el mismo archivo, `DEMO_CALENDAR` define los días laborales, la jornada y los feriados con los que se fechan los tickets (las horas de creación deben caer dentro de la jornada). Al volver a ejecutar el comando, los tickets ya cargados solo refrescan sus fechas: un cambio de texto, categoría o prioridad en la lista se ve en los tickets **nuevos** (los que tengan otra `clave`), pero no en los ya cargados. Para ver esos cambios en tickets existentes, recrea la base de desarrollo y vuelve a cargar los datos. Una vez cargado un ticket, no cambies su `clave`: es lo que lo identifica.

**Empezar de cero.** Recrear la base **borra todo lo que contiene** (usuarios, categorías, tickets...), así que hazlo solo en tu entorno de prueba. Detén WorkDesk (`Ctrl+C`) y, desde la consola de PostgreSQL como `postgres` (ver [Configuración de PostgreSQL](16_instalacion_y_operacion.md#configuración-de-postgresql)), ejecuta:

```sql
DROP DATABASE workdesk_dev;
CREATE DATABASE workdesk_dev OWNER workdesk_app;
```

Después repite la [preparación inicial](16_instalacion_y_operacion.md#preparación-inicial) desde el paso 1. `DROP DATABASE` falla si queda alguna conexión abierta: cierra WorkDesk y cualquier herramienta (pgAdmin, `psql`) conectada a esa base.

### Artículos de demostración

```bash
python -m flask --app src.workdesk seed-demo-articles
```

Carga 11 artículos de ejemplo con los servicios reales: publicados y borradores, públicos y privados, destacados y de distintas categorías. Si ya cargaste los tickets de demostración, vincula cinco artículos con su ticket. Necesita `seed-catalogs` y `seed-demo`, usa las categorías `Redes`, `Hardware`, `Correo` e `Impresoras` si existen (si no, la de respaldo, y te avisa), no repite un artículo ya cargado y no se ejecuta con `APP_ENV=production`.

### Activos de demostración

```bash
python -m flask --app src.workdesk seed-demo-assets
```

Carga 32 equipos (notebooks, impresoras, teléfonos, equipos de red y un servidor) con quién los tiene, quién los tuvo y desde cuándo. Hay de todo: disponibles, en reparación, uno extraviado, dos dados de baja, cuatro con «Revisar reemplazo» y dos con la garantía por vencer. Si ya cargaste los tickets de demostración, une cada equipo con los suyos: la impresora `IMP-0401` tiene tres. Necesita `seed-demo`, no repite un activo ya cargado y no se ejecuta con `APP_ENV=production`.

### Proyectos de demostración

```bash
python -m flask --app src.workdesk seed-demo-projects
```

Carga cuatro proyectos con 48 tareas, uno por cada forma de trabajar. Las fechas se cuentan desde el día en que lo ejecutas, así que siempre hay algo hecho, algo en curso y algo atrasado. Sus tareas dependen unas de otras, y hay una dependencia que no se cumple, para ver cómo se avisa, y una tarea con fecha fija.

| Proyecto | Forma de trabajo | Para ver |
| --- | --- | --- |
| Renovación de equipos de la sucursal | Clásico, de equipo | Fases con subtareas, costos y proveedores en la **Tabla**, dos vistas compartidas y una compra bloqueada |
| Mejoras de la red y el wifi | Kanban, de equipo | Un **Tablero** con límite en curso y tareas nacidas de tickets |
| Sistema de inventario de la bodega | Scrum, privado | Épicas, historias y errores, con la columna «En pruebas» |
| Certificación de redes | Personal, privado | El plan de una sola persona, `valentina.pizarro` |

Si ya cargaste los tickets y los equipos de demostración, une cada tarea con los suyos y agrega cinco tareas internas a dos tickets. Si los cargas después, repite el comando y completa los vínculos. También agrega las dependencias a los proyectos que cargaste con una versión anterior. Necesita `seed-demo` y `seed-catalogs`, no repite un proyecto ya cargado y no se ejecuta con `APP_ENV=production`.

### Usuarios de demostración

`seed-demo` crea estas cuentas, todas con la contraseña que escribiste al ejecutarlo. El username es lo que se escribe en el login.

| Rol | Usernames |
| --- | --- |
| Supervisor | `marcela.rojas`, `matias.fuentes` |
| Técnico | `diego.soto`, `valentina.pizarro`, `felipe.araya`, `francisca.munoz` |
| Solicitante | `lorena.torres`, `sebastian.vargas`, `constanza.herrera`, `ignacio.molina`, `paula.contreras`, `andres.silva` |

Tu cuenta de Administrador es la que creaste con `create-admin`. Para cambiar de usuario, cierra la sesión desde el menú del avatar (arriba a la derecha).

### 1. Como Administrador

1. Inicia sesión. La barra lateral muestra todas las opciones, entre ellas **Activos**, **Grupos** y **Administración**.
2. **Crear ticket:** envía el formulario incompleto (por ejemplo, solo con el título). Cada campo obligatorio que falta muestra su error y el formulario conserva lo que ya habías escrito. Luego créalo bien, marcando dos solicitantes (el buscador filtra la lista). Debes ver el aviso `Ticket #N creado correctamente.` y el detalle con estado `Nuevo`, el creador y los solicitantes.
3. **Tickets:** comprueba las pestañas **Todos**, **Abiertos** y **Cerrados** con sus contadores. Con los tickets de demostración verás `Todos 108`, `Abiertos 76` y `Cerrados 32` (más los que hayas creado tú, y antes de que el planificador cierre los Resueltos antiguos) y seis páginas de 20 en «Todos»; al cambiar de página se conserva lo que hayas filtrado.
4. **Buscar:** escribe `impresora`: con los tickets de demostración aparecen doce, porque la palabra está en títulos y en descripciones. Escribe `#7` y aparece solo el ticket 7. El buscador de la barra superior hace lo mismo.
5. **Filtrar y ordenar:** filtra por estado y por prioridad, abre **Más filtros** (categoría, ubicación y fechas) y combínalos con la búsqueda. **Limpiar filtros** los quita. Cambia **Ordenar por** a `Mayor prioridad primero`.
6. **Editar:** abre un ticket y pulsa **Editar**. Cambia el título y guarda: aparece `Ticket #N actualizado.` y el historial muestra `Título: «antes» → «después»`. Vuelve a guardar sin tocar nada: `No había cambios que guardar.`
7. **Cambiar prioridad:** pulsa **Cambiar prioridad**. Sin motivo, el formulario lo rechaza. Con un motivo, el historial muestra el cambio y `Motivo: ...`.
8. **Ediciones simultáneas:** abre el mismo ticket en dos pestañas del navegador (A y B) y pulsa **Editar** en ambas. Guarda en A. Al guardar en B aparece `Otra persona modificó este ticket mientras lo editabas...` y el formulario se recarga con los datos de A, sin pisar su cambio.
9. **Una historia con varias manos:** busca `bodega sin red` y abre ese ticket. Empezó como «se cayo el sistema», que una persona de la bodega clasificó como `Sin clasificar` con prioridad `Crítica`. En el historial verás cómo una técnica lo reclasificó a `Redes`, bajó la prioridad a `Alta` explicando el motivo (que tú, como personal, ves) y otro técnico corrigió el título. Es lo que ocurre en un soporte real: lo que se pide no siempre es el problema.
10. **Catálogos:** en **Administración → Categorías**, desactiva una categoría que ya usan tickets. Esos tickets la conservan, pero ya no aparece en **Crear ticket**. Reactívala cuando quieras.
11. **Grupos:** en **Administración → Grupos** ves los tres grupos de demostración (si ejecutaste `seed-demo`). Crea uno nuevo, ábrelo y designa a un supervisor responsable y agrega técnicos con los selectores de cada tarjeta. Prueba **Editar**, **Desactivar** (un grupo desactivado no admite cambios de técnicos ni de responsables) y **Reactivar**.
12. **Estados y transiciones:** en **Administración → Estados y transiciones** ves los seis estados con cuántos tickets hay en cada uno. Pulsa **Editar** en `En progreso`, cámbiale el nombre a `En curso` y guarda: el nuevo nombre aparece en el listado, el detalle y los botones, pero el historial de los tickets que ya pasaron por ahí conserva el que tenía entonces. Prueba a ponerle a otro estado un nombre que ya existe: lo rechaza. Más abajo están las transiciones, agrupadas por estado de origen, con quién ejecuta cada una. Algunas llevan la etiqueta **Protegida** (pasa el cursor para ver por qué): por ejemplo, confirmar la solución no se puede deshabilitar. Deshabilita **Iniciar trabajo** desde `Nuevo`: pide confirmación y, desde ahora, ese botón no se ofrece a los tickets `Nuevo`. Fíjate en el mismo botón desde `Asignado`: ahora aparece como **Protegida**, porque deshabilitarlo también dejaría `En progreso` sin camino de entrada desde `Nuevo`. Vuelve a habilitar la primera con **Habilitar**. Cada cambio queda registrado en la auditoría administrativa (**Administración → Auditoría**, paso 9 de la sección 6).
13. **Calendario laboral:** en **Administración → SLA** ves el calendario laboral. Mientras no hayas guardado ninguno dice **Por defecto (sin configurar)**: lunes a viernes de 09:00 a 18:00, sin feriados. Pulsa **Configurar calendario**. El horario de cada día es un texto: déjale al viernes `09:00-17:00` y escribe en el sábado `10:00-12:00`; si quieres una pausa de almuerzo, usa `09:00-13:00, 14:00-18:00`. En **Feriados** escribe uno por línea, por ejemplo `25-12-2026 Navidad` (también vale `2026-12-25`). Guarda: la pantalla pasa a decir **Configurado · versión 1** y resume el horario («Lunes a jueves · 09:00–18:00», «Viernes · 09:00–17:00»…). Vuelve a configurarlo, cambia una hora y guarda: ahora hay una **versión 2** y la 1 queda en la tabla de versiones como **Anterior**, tal como se guardó. Prueba a escribir `mañana` en un día, una hora de fin anterior a la de inicio, dos franjas que se solapan o un feriado sin nombre: cada error aparece junto a su campo y lo escrito no se pierde. Para ver el control de versiones, abre **Configurar calendario** en dos pestañas, guarda en una y luego en la otra: la segunda avisa de que otra persona guardó mientras editabas y no pisa el cambio. Si no cambias nada y guardas, avisa de que no hay cambios y no crea una versión. Si ejecutas `seed-demo-tickets` de nuevo con un calendario guardado, las fechas de los tickets de demostración respetan sus franjas y sus feriados.
14. **Objetivos de SLA:** en **Administración → SLA** ves, sobre el calendario, la tarjeta **Objetivos por prioridad** con una fila por prioridad: primera respuesta, resolución, umbral de aviso y si el reloj se pausa mientras el ticket está en espera. Si ejecutaste `seed-catalogs`, ya traen los valores iniciales (por ejemplo, Crítica: 30 min / 4 h / 75 %); si la tarjeta dice **Sin definir** en alguna, usa **Definir** o ejecuta `seed-catalogs` (no pisa nada). Pulsa **Editar** en `Alta`. Las duraciones se escriben como las dirías: `30 min`, `4 h` o `1 h 30 min` (son horas laborales: solo cuentan dentro del calendario). Cámbiale la resolución a `1 h 30 min` y guarda: pasa a mostrarse así en la tabla. Prueba a escribir `4` (te pide la unidad), `1,5 h` (no admite decimales), `2 días` (no admite días), una primera respuesta mayor que la resolución, o un umbral de `0` o de `101`: cada error aparece junto a su campo y todos a la vez, y lo escrito no se pierde. Vacía **Primera respuesta** para dejarla sin objetivo (la tabla dice «Sin objetivo») y desmarca la pausa para ver «No». Pulsa **Desactivar** en `Baja`: pide confirmación con un motivo opcional y la fila queda atenuada como **Inactiva** (esa prioridad ya no tiene SLA); **Reactivar** la devuelve con los mismos objetivos. Para ver el control de ediciones simultáneas, abre **Editar** en dos pestañas, guarda en una y luego en la otra: la segunda avisa de que otra persona modificó los objetivos y no pisa el cambio. Cada cambio queda en la auditoría administrativa. Los objetivos se aplican a los tickets de forma automática (ver el paso siguiente).
15. **SLA de un ticket:** además de verlo en la interfaz (paso 18), puedes comprobarlo con un comando. Crea un ticket de prioridad **Alta** y apunta su número. En la terminal ejecuta `python -m flask --app src.workdesk sla-status 12` (cambia 12 por el número). Verás la prioridad, `SLA: dentro de plazo`, lo consumido (`0 min de 6 h`), cuándo vence y la lista de períodos con uno solo, **vigente**. Después prueba, volviendo a ejecutar el comando tras cada paso: **Iniciar trabajo** y **Poner en espera** (aparece un período nuevo y `SLA: pausado`: el tiempo en espera no cuenta), **Reactivar** (otro período, otra vez corriendo), **Cambiar prioridad** a Crítica con un motivo (se cierra el período y se abre otro con el objetivo de 4 h, descontando lo ya consumido: el reloj no se reinicia) y **Resolver** (el último período se cierra y el reloj se detiene). Si **Reabres** el ticket, sigue contando donde iba. El SLA corre solo en horario laboral del calendario: de noche y en fin de semana el consumo no avanza. Si cargaste tickets de demostración, `sla-status` también funciona con ellos (los de más días suelen salir vencidos).
16. **Notificaciones:** en la barra superior, a la izquierda de tu nombre, hay una **campana**. Los avisos reales los generan los eventos de un ticket (ver el paso 17); para ver el centro sin provocar nada, carga avisos de ejemplo: con tickets ya cargados, ejecuta en la terminal `python -m flask --app src.workdesk seed-demo-notifications --username TU_USUARIO` (cambia `TU_USUARIO` por el usuario con el que entraste) y recarga la página: la campana muestra un **número azul** con los avisos sin leer. Púlsala: abre **Notificaciones** (también está en el menú lateral). Las no leídas tienen un punto y un fondo azul suave. Prueba **No leídas** (solo esas), **Marcar como leída** en una (el número baja), el título de una que tenga ticket (la marca como leída y abre el ticket) y **Marcar todas como leídas** (el número desaparece). Con la página abierta el número se actualiza solo cada 30 segundos. Cada persona ve solo los suyos: los avisos de ejemplo se crean por persona y el contador de cada una es independiente (los del personal hablan de asignaciones y SLA; los de un Solicitante, de cambios de estado y de la solución de su ticket). **La campana no mantiene viva una sesión abandonada:** su consulta automática no cuenta como actividad. Para verlo sin esperar media hora, pon `SESSION_IDLE_MINUTES=1` en tu `.env`, reinicia WorkDesk, entra y deja una página abierta, sin tocar nada, durante más de un minuto (la campana seguirá consultando sola); al pulsar cualquier enlace vuelves al login con «Tu sesión expiró». Devuelve el valor a `30` al terminar.
17. **Avisos reales:** necesitas dos personas a la vez (un navegador normal y una ventana de incógnito). Como Administrador (o Supervisor), abre un ticket de `paula.contreras` y pulsa **Asignar**: asígnalo a `diego.soto`. En la otra ventana, entra como `paula.contreras`: la campana muestra un **1** y el aviso dice que el ticket ya tiene técnico. Entra como `diego.soto`: tiene el aviso «Ticket asignado». Ahora, como `diego.soto`, pulsa **Iniciar trabajo** y **Resolver**: `paula.contreras` recibe «Ticket en progreso» y después «Revisa la solución»; tú, que no hiciste esos cambios, ya no recibes nada. Como `paula.contreras`, comenta en el ticket: `diego.soto` recibe «Respuesta del solicitante». Escribe una **nota interna** como Administrador: la recibe `diego.soto` y `paula.contreras` no recibe nada (ni el texto de la nota). Los avisos nunca copian el contenido de los comentarios: dicen quién escribió y en qué ticket.
18. **Indicadores de SLA:** abre **Tickets**. Junto a Estado y Prioridad hay un filtro **SLA** y la tabla tiene una columna **SLA** con una insignia por ticket (verde «Dentro de SLA», ámbar «Próximo a vencer», roja «Vencido», gris «Pausado» o «Sin SLA») y, debajo, el tiempo laboral que queda o que se pasó. Elige **Vencido** en el filtro y pulsa **Filtrar**: quedan solo los vencidos y los contadores de las pestañas cambian con ellos. En **Ordenar por** elige **SLA más urgente**: primero los que vencen antes. Abre un ticket: bajo el **Resumen** hay una tarjeta **SLA** con la barra de consumo, cuándo vence y, plegados, sus **Períodos**. Ahora **Cambiar prioridad** en uno con el SLA vencido o próximo a vencer: arriba aparece una **alerta** que avisa antes de confirmar. Bájale la prioridad (con un motivo): los Supervisores del grupo del ticket (o todos, si no tiene grupo) reciben el aviso «Prioridad bajada con el SLA en riesgo». Si tus tickets de ejemplo son anteriores a esta versión y no ves «Próximo a vencer», ejecuta antes `sla-rebuild`.
19. **Planificador (avisos de SLA y cierre automático):** se prueba en una segunda terminal y tiene un detalle: si tu base ya tenía tickets antes de actualizar a esta versión, la migración dejó como «ya avisados» los SLA que entonces estaban vencidos (para que la primera ejecución no te llene de avisos atrasados), así que el comando diría `0` en todo. Para ver los avisos hay que reiniciar esa marca en unos pocos períodos. Con `seed-demo-tickets` cargado:

    1. Abre `psql` conectado a `workdesk_dev` y ejecuta, una tras otra, estas dos sentencias (la primera elige hasta 3 SLA vencidos de tickets con técnico asignado; la segunda, hasta 2 próximos a vencer):

       ```sql
       UPDATE tickets_sla_periodos
       SET fecha_aviso_umbral_enviado = NULL, fecha_aviso_vencimiento_enviado = NULL
       WHERE id IN (
           SELECT p.id FROM tickets_sla_periodos p
           WHERE p.fecha_fin IS NULL AND p.fecha_vencimiento_resolucion <= now()
             AND EXISTS (SELECT 1 FROM tickets_tecnicos tt
                         WHERE tt.ticket_id = p.ticket_id AND tt.fecha_desasignacion IS NULL)
           ORDER BY p.id LIMIT 3
       );

       UPDATE tickets_sla_periodos
       SET fecha_aviso_umbral_enviado = NULL, fecha_aviso_vencimiento_enviado = NULL
       WHERE id IN (
           SELECT id FROM tickets_sla_periodos
           WHERE fecha_fin IS NULL AND fecha_umbral_aviso <= now()
             AND fecha_vencimiento_resolucion > now()
           ORDER BY id LIMIT 2
       );
       ```

       Responden `UPDATE 3` y `UPDATE 2` (menos si tu demostración tiene menos casos de cada tipo).
    2. En otra terminal (carpeta del proyecto, entorno virtual activado) ejecuta `python -m flask --app src.workdesk run-scheduler --once`. Imprime una línea como `SLA próximo a vencer: 2. SLA vencido: 3. Tickets cerrados automáticamente: 0. Errores: 0.` (los números son los de los dos `UPDATE`).
    3. Ejecútalo otra vez: todo `0`, porque ya avisó y no repite.
    4. Entra como `marcela.rojas` (Supervisor) y abre **Notificaciones**: están los avisos «SLA vencido» y «SLA próximo a vencer» con el nombre de cada ticket. Abre uno de los vencidos: en su historial aparece **SLA vencido**, hecho por **Sistema** (el incumplimiento queda registrado; solo lo ve el personal). Entra como el técnico asignado a uno de esos tickets (por ejemplo `diego.soto`): solo ve el de su ticket. Un Solicitante no recibe ninguno.
    5. **Cierre automático:** como Técnico, abre un ticket y pulsa **Resolver**. En `psql`: `UPDATE tickets SET fecha_resolucion = now() - interval '25 hours' WHERE public_id = '12';` (cambia `12` por su número; responde `UPDATE 1`). Ejecuta de nuevo el comando: ahora dice `Tickets cerrados automáticamente: 1`. El ticket queda **Cerrado** con motivo «Inactividad», el historial dice «Ticket cerrado» hecho por **Sistema** y su solicitante y su técnico reciben «Ticket cerrado automáticamente». Se puede reabrir como cualquier otro.

### 2. Como Solicitante

Cierra la sesión y entra, por ejemplo, como `paula.contreras`.

1. La barra lateral muestra **Dashboard**, **Mis tickets**, **Crear ticket** y **Mi cuenta**; no hay Administración.
2. **Mis tickets** lista solo los tickets que creó o donde figura como solicitante: con los datos de demostración, `paula.contreras` ve 12 (los 10 que escribió, uno que registró el personal a su nombre y otro en el que el personal la agregó como solicitante). Compáralo con lo que veías como Administrador.
3. Abre uno: ves la descripción, el resumen y el historial, pero no "Creado por" ni los solicitantes, y no hay botones **Editar**, **Cambiar prioridad** ni de cambio de estado.
4. Entra como `ignacio.molina`, busca `bodega sin red` y ábrelo: el historial muestra qué cambió (la categoría, la prioridad y el título) pero **no el motivo** de la prioridad, que solo ve el personal.
5. En la barra de direcciones, cambia el número por el de un ticket de otra persona (`/tickets/N`): aparece **Página no encontrada** (404), igual que con un número que no existe (`/tickets/9999`). No se puede deducir qué tickets existen.
6. Abre `/tickets/N/edit` con el número de un ticket propio: aparece **Acceso denegado** (403). Lo mismo con `/admin`.
7. **Crear ticket:** no hay sección de solicitantes; al crearlo, quedas registrado como su solicitante.
8. Abre un ticket tuyo: no ves **Gestionar** ni a los demás solicitantes, y `/tickets/N/requesters` responde **Acceso denegado** (403). Decidir quiénes más figuran en un ticket es del personal.
9. **Comentar:** en la pestaña **Conversación** de un ticket tuyo escribe un comentario y pulsa **Publicar** (el botón dice **Publicando…** mientras se guarda y un aviso abajo a la derecha confirma que se publicó): aparece con tu nombre, tu rol y la hora. No hay selector de tipo: un Solicitante escribe siempre comentarios públicos. Mientras pasen menos de 30 minutos (`COMMENT_EDIT_WINDOW_MINUTES`) ves **Editar** y **Eliminar** en los tuyos; después, ya no. Abre `intranet-credenciales` (`sebastian.vargas` es su creador): ves la conversación con soporte, pero ni rastro de las notas internas del equipo.
10. **Adjuntar:** en tu ticket puedes subir archivos (pestaña **Archivos**) o adjuntarlos a un mensaje (**Adjuntar archivos**, bajo el texto). Ves y descargas los tuyos y los del equipo en comentarios públicos, pero no los de una nota interna.
11. **Validar una solución:** abre `el lector de huella de la entrada no me reconoce` (es de `paula.contreras`, está Resuelto). Arriba aparece **«¿Tu solicitud quedó resuelta?»** y, en la tarjeta **Resolución**, lo que escribió el técnico. Pulsa **No, necesito más ayuda**: te pide explicar qué falta (sin texto no avanza); al enviar, el ticket vuelve a **En progreso** y el historial muestra tu motivo. Como técnico, vuelve a resolverlo; entra otra vez como `paula.contreras` y pulsa **Sí, está resuelto**: el ticket queda **Cerrado**, el resumen indica la fecha y el motivo «Resolución validada», y aparece **Reabrir ticket** (lo tienes disponible durante `REOPEN_WINDOW_DAYS` días desde el cierre; después, `/tickets/N/status/reopen` responde **Acceso denegado**). Tampoco puedes resolver ni cerrar tickets: `/tickets/N/status/resolve` y `/tickets/N/status/close` responden 403.
12. **Relaciones:** abre `otra vez sin wifi en la bodega` (`ignacio.molina`): está Cerrado con el motivo «Duplicado», pero no ves de qué ticket es duplicado ni hay tarjeta de **Relaciones**. `/tickets/N/relations` y `/tickets/N/duplicate` responden **Acceso denegado** (403): las relaciones las gestiona el personal.
13. **SLA:** no hay columna, filtro ni orden de SLA, y el detalle no tiene la tarjeta: el SLA es solo del personal. Si escribes `?sla=vencido` en la dirección del listado, se ignora.
14. **Notificaciones:** la barra lateral incluye **Notificaciones** y, arriba, la campana. Si cargaste avisos de ejemplo para esta persona (`seed-demo-notifications --username paula.contreras`, ver el paso 16 del Administrador), ves los suyos: un cambio de estado, una respuesta del equipo, la revisión de la solución de un ticket, un cierre y la creación de un ticket. No hay avisos de SLA ni de notas internas: eso es solo del personal.

### 3. Como Técnico

Entra, por ejemplo, como `diego.soto`.

1. **Tickets** muestra todos los tickets (con los datos de demostración, los 108), incluidos los que crearon otras personas.
2. Puede abrir y editar cualquier ticket y cambiar su prioridad con motivo.
3. **Cambiar el estado:** abre un ticket `Nuevo` y pulsa **Iniciar trabajo**: se abre un cuadro de confirmación (un modal; sin JavaScript, una pantalla) que muestra `Nuevo → En progreso`; al confirmar, el ticket queda **En progreso** y el historial registra `Estado: «Nuevo» → «En progreso»`. Ahora el botón es **Poner en espera**: elige un motivo (por ejemplo `Otro motivo`, que permite escribir una explicación) y confirma. En el historial, tú ves `Motivo de espera: ...`; el Solicitante ve solo el cambio de estado. Pulsa **Reactivar** para volver a En progreso.
4. Prueba el aviso de conflicto: abre un ticket en dos pestañas (A y B) y pulsa **Iniciar trabajo** en ambas. Confirma en A; al confirmar en B aparece, en el mismo cuadro, `Otra persona modificó este ticket mientras decidías...`. Prueba también **Cancelar**, la X o Escape: el cuadro se cierra sin cambiar nada.
5. **Asignarte un ticket:** abre un ticket `Nuevo` y pulsa **Asignarme**: queda **Asignado**, el resumen muestra tu nombre en **Técnico** y el historial registra `Técnico asignado` y el cambio de estado. El botón pasa a **Dejar ticket**; púlsalo y el ticket vuelve a `Nuevo`. Como técnico no ves **Asignar** ni **Escalar**: `/tickets/N/assignment` responde **Acceso denegado**.
6. **Solicitantes:** en el resumen de un ticket abierto, junto a **Solicitante(s)**, pulsa **Gestionar**. Agrega a otra persona con el selector (aparecen solo las personas activas con rol Solicitante que aún no lo son) y retírala con **Retirar**: pide confirmación y un motivo opcional, y avisa si la persona dejará de ver el ticket. El historial registra `Solicitante agregado` y `Solicitante retirado` (con el motivo), que solo ve el personal. Abre `Proyector de la sala chica no muestra imagen`: ahí se cambió a Constanza por Paula. Entra como `constanza.herrera`: ese ticket ya no aparece y su dirección responde **404**; en cambio `la impresora de proyectos dice error de conexion`, que ella creó, lo sigue viendo aunque el personal la retiró como solicitante (el creador original no cambia).
7. **Comentarios y notas internas:** en la pestaña **Conversación** escribe una **Respuesta pública** y luego elige **Nota interna** (esa opción solo la ve el personal): el compositor se tiñe de morado y avisa que el solicitante no la verá. La nota aparece con fondo morado, `NOTA INTERNA` y «Solo visible para soporte». Edita el comentario que acabas de escribir (**Editar** guarda el texto anterior en el historial, que no lo muestra) y elimínalo (**Eliminar** pide confirmación y lo oculta para todos). Ni editar ni eliminar cambian «Actualizado». Abre `switch-bodega-puertos`: tiene dos notas del equipo y un comentario público; entra después como `ignacio.molina` y comprueba que solo ve el comentario y que `Conversación` cuenta uno, no tres.
8. **Archivos adjuntos:** en la pestaña **Archivos** arrastra uno o varios archivos a la zona (o pulsa **Elegir archivos**), por ejemplo un `.pdf`, un `.png` o un `.zip` pequeño, y pulsa **Subir**: una barra muestra el progreso y aparecen como tarjetas con su tamaño, quién, cuándo y de dónde vienen. Una imagen muestra su miniatura y, al pulsarla, se abre el **visor** (acercar con + o la rueda, girar con R, pasar a la siguiente con las flechas, Esc para cerrar); el resto se **descarga** (nunca se abre en el navegador). **Descargar todo (.zip)** trae en un solo archivo los que puedes ver. Prueba un `.exe` o un archivo con la extensión cambiada a mano (un `.txt` renombrado a `.png`): se rechaza con un aviso y no se guarda nada. Escribe una **nota interna** y adjúntale un archivo: lo ve el personal, pero para el Solicitante no existe ni su descarga (404). Elimina un archivo con **Eliminar**: deja de verse y de descargarse, pero se conserva en `instance/uploads`. Abre `error-sistema-contable-log` para ver archivos de ejemplo (de un Solicitante y del equipo).
9. **Resolver, cerrar y reabrir:** abre un ticket en curso. Además de los botones de estado ves **Resolver** y **Cerrar ticket**. **Resolver** pide una explicación de la solución (opcional): el ticket queda **Resuelto** y espera al solicitante; tú no puedes confirmar por él (`/tickets/N/status/confirm` responde **Acceso denegado**). **Cerrar ticket** lo cierra sin pasar por Resuelto y deja elegir el motivo: **Cierre directo** o **Cancelación** (no hay un estado «Cancelado»). En un ticket cerrado, el resumen muestra cuándo y por qué se cerró y solo queda **Reabrir ticket**, que lo devuelve a **En progreso** conservando a los técnicos. Abre `impresora-contratos-rayas` (`la impresora de contratos imprime con rayas`): se cerró, se reabrió y el historial cuenta cada paso. Un Técnico no ve **Cerrar sin validación**: `/tickets/N/status/close-exceptional` responde 403.
10. **Relaciones y duplicados:** abre `el wifi de la bodega se cae todo el dia`: la tarjeta **Relaciones (2)** muestra sus dos duplicados («Su duplicado»). Abre uno (`otra vez sin wifi en la bodega`): está Cerrado con el motivo «Duplicado» y la tarjeta dice «Duplicado de». Para probarlo tú, abre un ticket en curso, pulsa **Gestionar** en **Relaciones** y relaciónalo con otro por su número (`12` o `#12`): aparece en los dos tickets, y puedes **Quitar** la relación (pide confirmación). Con **Marcar como duplicado** escribes el número del ticket principal: el ticket se cierra con el motivo «Duplicado» y queda vinculado. No se puede relacionar un ticket consigo mismo ni repetir una relación (tampoco al revés), ni marcar como duplicado de otro que ya es un duplicado; un ticket Resuelto no se cierra así. La relación de un duplicado cerrado no se quita: si lo reabres, sí.
11. **Bloqueo de edición:** necesitas dos usuarios del personal a la vez (por ejemplo, un navegador normal y una ventana de incógnito: `diego.soto` y `marcela.rojas`). Con `diego.soto` abre un ticket y pulsa **Editar**: la pantalla avisa de que el ticket queda reservado. Con `marcela.rojas` abre el mismo ticket: ves **«Diego Soto está editando este ticket»** y, si pulsas **Editar** (o **Cambiar prioridad**), una pantalla de solo lectura con quién edita y hasta cuándo; no puedes editar. Cuando `diego.soto` guarda o pulsa **Cancelar**, `marcela.rojas` ya puede editar (pulsa **Volver a intentar**). Si `diego.soto` cierra la pestaña sin guardar, el bloqueo se libera al salir; si apagas la conexión, expira solo a los 2 minutos (`EDIT_LOCK_TTL_SECONDS`). Los cambios de estado, la asignación y los comentarios no se bloquean. Con el mismo usuario en dos pestañas el bloqueo es compartido, y la versión del ticket sigue avisando si guardas sobre un cambio ajeno.
12. No ve **Administración**; `/admin` responde **Acceso denegado**.

### 4. Como Supervisor

Entra, por ejemplo, como `marcela.rojas` (o `matias.fuentes`).

1. La barra lateral muestra la opción **Grupos**. No hay Administración.
2. **Grupos** lista solo los grupos de los que eres responsable: `marcela.rojas` ve Soporte Redes y Aplicaciones; `matias.fuentes`, Soporte Usuarios y Aplicaciones. Cambia el número en la URL (`/groups/N`) por el de un grupo del que no eres responsable: **Página no encontrada** (404).
3. Abre un grupo tuyo: ves a los técnicos y a los responsables. **Agrega un técnico** con el selector y **retíralo** (con un motivo opcional). No hay **Editar**, **Desactivar** ni selector para designar responsables, y abrir `/groups/N/edit` responde **Acceso denegado** (403).
4. Como Administrador, retira a este supervisor del grupo y vuelve a entrar como él: el grupo ya no aparece y su dirección responde 404.
5. Como Administrador, cambia el rol de un técnico de un grupo (o desactívalo): en el grupo ya no figura como miembro, y la auditoría registra el cierre con el motivo.

**Asignar y escalar tickets.** Abre un ticket y pulsa **Asignar** (no ves **Asignarme**: solo un Técnico se asigna a sí mismo). En la pantalla asigna a un técnico, asigna a un segundo, quita a uno y elige un grupo con **Guardar grupo**. Luego pulsa **Escalar**: elige otro grupo y/u otro técnico y escribe el motivo; sin motivo, o sin cambiar nada, el formulario lo rechaza. En el historial verás `Ticket escalado` con el grupo y los técnicos de antes y de después, y el motivo. Como Solicitante, abre ese mismo ticket: ves **Atendido por** con el técnico actual, pero ni el grupo ni el escalamiento.

**Cierre excepcional.** Abre `Actualización de antivirus en los notebooks de la bodega` (Resuelto y sin solicitante, así que nadie puede confirmarlo) o cualquier ticket Resuelto: ves **Cerrar sin validación** (en **Más acciones** si no está a la vista), que pide un motivo obligatorio y cierra el ticket con el motivo «Cierre excepcional». Es una decisión del Supervisor y el Administrador; el historial la marca como excepcional y el texto lo ve solo el personal.

Un Técnico o un Solicitante que abre `/groups` recibe **Acceso denegado**: pertenecer a un grupo no cambia lo que ve ni lo que hace.

### 5. Dashboards, carga de trabajo y reasignación

1. **Dashboard del Solicitante.** Entra como `lorena.torres`: cuatro tarjetas (abiertos, en progreso, requieren tu revisión y cerrados recientes), un aviso con las soluciones por revisar, tus tickets y notificaciones recientes. Haz clic en cada tarjeta: el listado se abre filtrado y su total es la cifra de la tarjeta. No hay SLA, grupos ni carga.
2. **Dashboard del personal.** Entra como `marcela.rojas`: seis contadores (abiertos, sin asignar, críticos, fuera de SLA, próximos a vencer y en espera), los tickets prioritarios con su SLA, la carga compacta, los tickets por prioridad y la actividad reciente. Un aviso te dice si hay críticos sin asignar. Como `diego.soto` ves además **Mi trabajo**; como Administrador, un bloque de **Administración**.
3. **Carga de trabajo.** Abre **Carga de trabajo** (técnicos, supervisores y administradores): por técnico y por grupo, con una barra de distribución por prioridad y la insignia **Carga alta** (Valentina Pizarro con los datos de demostración). Filtra por grupo o prioridad: las cifras y los enlaces siguen coincidiendo con el listado. Un solicitante que abre `/workload` recibe **Acceso denegado**.
4. **Reportes.** Como `marcela.rojas`, abre **Reportes** y elige «Últimos 90 días»: las cuatro cifras, los gráficos y la tabla por técnico. Haz clic en cualquier número: el listado se abre filtrado y su pestaña «Todos» muestra esa cifra. Despliega «Ver como tabla» bajo el gráfico semanal. Pulsa **Excel**: el archivo trae las mismas cifras, una hoja por sección. En **Tickets**, filtra por una prioridad y pulsa **CSV**: el archivo trae exactamente esas filas, en ese orden. Como `diego.soto`, la tabla muestra solo su fila; un solicitante que abre `/reports` recibe **Acceso denegado**.
5. **Reasignación masiva.** Como `marcela.rojas`, abre **Reasignación**, elige a Valentina Pizarro, marca como destino a Diego Soto y a Felipe Araya, escribe un motivo y pulsa **Revisar la reasignación**: ves quién recibe cuántos tickets y todavía no cambió nada. **Confirmar** ejecuta (esto sí modifica tus datos de demostración) y muestra lo reasignado y lo omitido. Un técnico que abre `/reassign` recibe **Acceso denegado**.

### 6. Configuración y base de conocimiento

1. **Configuración.** Como Administrador abre **Administración → Archivos**, baja el tamaño máximo a `512` KB y guarda: el campo queda como «Valor propio» y, en **Crear ticket**, la ayuda dice «archivos de 512 KB». Pulsa **Restablecer** para volver al inicial.
2. **Ubicación obligatoria.** En **Creación de tickets** activa «Exigir la ubicación». Como `lorena.torres`, **Crear ticket** ya no ofrece «Sin ubicación» y no deja crearlo sin elegir una. Desactívala al terminar (los tickets de demostración tienen tickets sin ubicación).
3. **SLA apagado.** En **SLA** pulsa **Desactivar SLA** (con un motivo): el listado, el detalle y los dashboards dejan de mostrar el SLA. Actívalo de nuevo y todo vuelve, al día.
4. **Avisos.** En **Notificaciones** desmarca la casilla «Comentario nuevo» de la columna Solicitantes y guarda. Como `diego.soto` comenta un ticket de `lorena.torres`: ella ya no recibe el aviso. Enciéndelo de nuevo.
5. **Base de conocimiento.** Con los [artículos de demostración](#artículos-de-demostración) cargados, busca `impresora` como `lorena.torres`: solo ve los publicados y públicos. Como `diego.soto` abre **Gestionar artículos**, crea un borrador y comprueba que la solicitante no lo encuentra; como `marcela.rojas`, publícalo.
6. **Conocimiento en un ticket.** Como `diego.soto`, abre un ticket resuelto y pulsa **Crear artículo desde la resolución**: el borrador se propone con su título, categoría y solución, y queda vinculado al ticket.
7. **Posibles duplicados.** Como `lorena.torres`, crea un ticket titulado `la impresora no imprime`: antes de crearlo ves los tickets parecidos y **Crear de todos modos**.
8. **Liberar un bloqueo.** Con `diego.soto` editando un ticket, entra como `marcela.rojas` en ese ticket y pulsa **Liberar bloqueo**: la pantalla de Diego avisa que perdió la reserva.
9. **Auditoría.** Como Administrador abre **Administración → Auditoría**. En **Administrativa** verás lo que hiciste en los pasos anteriores (el tamaño de archivo, el SLA, los avisos), con el antes y el después en «Detalle». En **Accesos**, tus inicios de sesión. Si antes te equivocaste de contraseña, también ese intento fallido con su causa. En **Tickets**, filtra por un número para ver toda su historia, notas internas incluidas.

### 7. Los activos

Con los [activos de demostración](#activos-de-demostración) cargados:

1. Como `diego.soto`, abre **Activos** y filtra **Ciclo de vida → Revisar reemplazo**: aparecen cuatro equipos. Abre `IMP-0401` y verás por qué: tres tickets en 12 meses, con su lista.
2. Abre `NB-0102`: hoy lo tiene Sebastián y el historial muestra que antes fue de Constanza.
3. Abre el ticket `mi computador esta muy lento`, de Lorena: la tarjeta **Equipos** ya tiene su notebook y ofrece vincular la impresora que también está a su cargo.
4. Como `lorena.torres`, en **Mi cuenta → Mis equipos** solo están los suyos, y el ticket no muestra la tarjeta **Equipos**.
5. Como `marcela.rojas`, abre `NB-0104` y pulsa **Dar de baja**. Sale del listado y se encuentra con **Inventario → Dados de baja**, desde donde se reactiva.

### 8. Los proyectos

**Un vistazo, con los [proyectos de demostración](#proyectos-de-demostración) cargados:**

1. Como `marcela.rojas`, abre **Proyectos**: ves tres en curso, con su avance y sus próximos hitos. El de `valentina.pizarro` no aparece, porque es privado y no participas.
2. Abre «Renovación de equipos de la sucursal» y, en **Tabla**, elige **Vistas → Compras y entregas**: las compras por sede, con la suma de sus costos.
3. En **Lista**, abre «Comprar la estación de Proyectos»: está bloqueada, con el motivo, y unida al ticket que la pidió.
4. Abre el **Tablero** de «Mejoras de la red y el wifi»: «En curso» está en su límite, `3 / 3`, y el switch de la bodega va atrasado.
5. Como `valentina.pizarro`, abre **Mis tareas**: están juntas las de sus dos proyectos y la de un ticket.
6. Como `diego.soto`, abre el ticket `migrar las carpetas al servidor nuevo` e intenta resolverlo: un aviso nombra las tareas que faltan.

**Crear uno propio:**

1. Como `marcela.rojas`, abre **Proyectos → Nuevo proyecto**. Llámalo `Renovación de equipos`, elige **Kanban**, agrega a `diego.soto` y créalo: queda privado y en «Planificado».
2. Pulsa **Empezar** y márcalo con la estrella: en **Proyectos** aparece primero y suma en «En curso».
3. En **Configuración**, agrega el estado `En revisión` con la categoría «En curso» y súbelo un lugar. Intenta desactivar «Hecha»: no se puede, porque es el único de su categoría.
4. Como `diego.soto`, el proyecto aparece en su lista, pero sin **Editar** ni **Configuración**. Otro Técnico no lo ve: su dirección le responde 404.
5. Como `marcela.rojas`, **Más acciones → Cancelar proyecto** sin motivo muestra el error en la misma ventana. Escríbelo y confirma: el proyecto queda de solo lectura, con el motivo a la vista.
6. Como Administrador, apaga el módulo en **Administración → Proyectos**: la opción desaparece del menú de todos. Al encenderlo, el proyecto sigue ahí. Después puedes eliminarlo, porque nunca tuvo tareas.

**Las tareas:**

1. Como `marcela.rojas`, crea otro proyecto con `diego.soto`, elige **Clásico**, pulsa **Empezar** y después **Nueva tarea**: `Instalar los equipos`, con la fecha de ayer como término y `diego.soto` de responsable.
2. En su página, **Subtareas → Agregar** y crea `Preparar la imagen` y `Etiquetar`. Pasa la primera a «Hecha»: la tarea principal queda en 50 % sin que nadie lo escriba. Intenta pasar la principal a «Hecha»: no se puede, falta «Etiquetar».
3. Escribe `@diego.soto revisa esto` en la conversación, con un archivo. Como `diego.soto`, **Notificaciones** muestra que te asignaron la tarea y que te mencionaron.
4. En otra terminal, ejecuta `run-scheduler --once`: dice `Avisos de tareas: 1`. Repítelo: `0`, porque ya avisó.
5. Como `marcela.rojas`, en **Configuración**, quita a `diego.soto`: la ventana muestra su tarea y pide a quién pasarla.
6. **Completar** el proyecto avisa cuántas tareas quedan sin terminar. Después, la tarea se puede consultar pero no cambiar.

**Las dependencias:**

1. Como `marcela.rojas`, crea un proyecto **Clásico** con `diego.soto` y tres tareas: `Comprar`, de lunes a viernes de la próxima semana; `Instalar`, que empieza ese mismo viernes; y `Capacitar`, sin fechas.
2. Abre `Instalar`. En **Dependencias**, deja «empieza cuando termina», escribe `Comprar` en **Otra tarea** y pulsa **Agregar**. La vista previa muestra que `Instalar` pasa al lunes siguiente: pulsa **Aplicar**.
3. En **Planificación → Cambiar**, vuelve a poner el viernes como inicio: se guarda, y un aviso dice que debería empezar el lunes. Pulsa **Deshacer**.
4. Abre `Comprar` e intenta que empiece cuando termina `Instalar`: no se puede, y el mensaje muestra el círculo.
5. En `Instalar`, pulsa **Cambiar**, pon 2 días de espera y aplica la vista previa. Después pásala a «En curso»: el cambio se hace y un aviso dice que `Comprar` todavía no termina.
6. En `Capacitar`, agrega dos subtareas con fechas: las suyas se calculan solas y ya no se pueden escribir.
7. Como `diego.soto`, las dependencias se ven, pero sin botones para cambiarlas.

**El Gantt** (con los [proyectos de demostración](#proyectos-de-demostración) cargados):

1. Como `marcela.rojas`, abre «Renovación de equipos de la sucursal» y la pestaña **Gantt**: tres fases, un hito al final y la línea de hoy.
2. Señala `Renovar NB-0101`: en azul, todo lo que debe ocurrir antes; en morado, lo que viene después.
3. Señala la flecha ámbar que llega a `Borrar los discos`: dice qué fecha debería ser.
4. Pulsa **Meses** y luego **Días**: las barras se deslizan a su nuevo lugar. En **Días**, arrastra el fondo y vuelve con **Hoy**.
5. Pliega «Compra de equipos»: sus flechas pasan a la fase. Prueba **Plegar todo**.
6. Haz clic en la barra `Comprar bases y monitores` y cambia su término: la barra se alarga sin recargar la página.
7. Elige **Solo al señalar** y recarga: sigue elegido.
8. Filtra por `diego.soto` y guarda la vista en **Vistas**. Al abrirla, vuelve el mismo cronograma.
9. Cambia al tema oscuro y achica la ventana al ancho de un celular: se desliza de lado y se leen los nombres.

**La programación** (con los [proyectos de demostración](#proyectos-de-demostración) cargados):

1. Como `marcela.rojas`, abre el Gantt de «Renovación de equipos de la sucursal». Haz clic en la barra `Renovar PC-0201`, pulsa sus fechas, marca **Fecha fija** y guarda: aparece un alfiler junto a su nombre.
2. Haz clic en `Preparar la imagen` y atrasa su término dos semanas. En vez de guardarse, una ventana muestra las tareas que se mueven y el nuevo término del proyecto, y avisa que `Renovar PC-0201` tiene fecha fija. Pulsa **Cancelar**: nada cambió.
3. Repítelo y pulsa **Aplicar**: las barras se deslizan a su nuevo lugar. Pulsa **Deshacer**: vuelven todas. Aplícalo otra vez.
4. Pulsa **Ruta crítica**: en naranja, la cadena que decide el término del proyecto. Señala una barra gris: dice cuánto puede atrasarse.
5. Abre la página de `Preparar la imagen`: **Planificación** dice «Ruta crítica». Más abajo, **Historial** muestra el cambio, y el de `Renovar NB-0104` dice con qué tarea se movió.
6. Atrasa otra semana la misma tarea y deja abierta la vista previa. En otra ventana, cambia las fechas de `Renovar NB-0104`. Vuelve y pulsa **Aplicar**: no se aplica y se muestra cómo quedaría ahora.
7. Como `diego.soto`, atrasa `Preparar la imagen`, que es suya: no puede aplicarlo, porque también se mueven tareas de otras personas, y la ventana dice a quién pedírselo.

**La Lista y el Tablero:**

1. Como `marcela.rojas`, crea otro proyecto **Kanban** con `diego.soto` y abre **Lista**. Escribe `Pedir cotizaciones` en la última fila y pulsa Enter. Repite con `Comparar precios` y `Comprar`: el cursor queda listo para la siguiente.
2. Haz clic en «Sin responsable» de la primera, elige a `diego.soto` y guarda. El aviso ofrece **Deshacer**: púlsalo y la tarea vuelve a quedar sin responsable.
3. En **Tablero**, arrastra `Pedir cotizaciones` a «En curso». Con el teclado, llega con Tab al botón de flechas de otra tarjeta, pulsa Enter y elige el estado.
4. Haz clic en el título de una tarjeta: se abre a la derecha. Agrega un paso y un comentario, y recarga la página: el panel sigue abierto.
5. En **Configuración**, pon el límite 1 a «En curso» y mueve ahí una segunda tarea: la columna dice `2 / 1`.
6. Elige **Carriles → Responsable** y filtra. Copia la dirección y ábrela en otra pestaña: se ve lo mismo.
7. Como `diego.soto`, solo se mueven las tarjetas que tienes asignadas o que creaste.

**Mis tareas, los tickets y los equipos:**

1. Como `marcela.rojas`, abre un ticket En progreso. En **Tareas**, agrega `Pedir el repuesto` para `diego.soto`, con la fecha de hoy, y `Probar con el usuario`, sin responsable.
2. Pulsa **Resolver**: un aviso nombra las dos tareas pendientes y el ticket sigue como estaba.
3. En **Proyecto → Gestionar**, elige el proyecto de la prueba anterior en **Crear una tarea nueva** y créala con `diego.soto` como responsable. Al volver, el ticket la muestra con su estado y su avance.
4. Como `diego.soto`, abre **Mis tareas**: están las dos, cada una con su origen. Marca la del ticket: sale de la lista sin recargar la página. Marca la del proyecto y pulsa **Deshacer**: vuelve.
5. Como la persona que solicitó el ticket, ábrelo: no hay tareas, proyecto ni rastro de ellos en el historial.
6. Como `marcela.rojas`, termina la otra tarea: **Resolver** ya abre su formulario.
7. En el proyecto, **Nueva tarea → Crea una tarea por cada uno**: escribe `Renovar`, marca tres equipos y créalas. La ficha de cada equipo muestra su tarea.
8. En una de esas tareas, **Tickets y equipos → Gestionar → Crear un ticket**: llega con el título escrito y queda vinculado.

**Las etiquetas, los campos y la Tabla:**

1. Como `marcela.rojas`, abre la **Configuración** del proyecto Kanban de antes. Crea la etiqueta `Compras` y tres campos: `Costo` (número), `Sede` (lista, con `Norte` y `Sur`, una por línea) y `Aprobada` (casilla).
2. Abre **Tabla**: las tareas están agrupadas por estado y los tres campos ya son columnas. Haz clic en la celda **Costo** de `Pedir cotizaciones`, escribe `mucho` y guarda: pide un número. Escribe `1.500`.
3. Pon `250,5` en el costo de `Comparar precios`: la última fila suma `1.750,5`.
4. Marca **Aprobada** en una tarea: se guarda con un clic y el aviso ofrece **Deshacer**.
5. Elige **Agrupar: Sede** y pulsa **Filtrar**. Pon `Norte` en una tarea: pasa a su grupo. Haz clic en el título **Costo** para ordenar por él.
6. En **Columnas**, quita `Aprobada` y pulsa **Mostrar**. La dirección guarda la elección: cópiala y ábrela en otra pestaña.
7. Pon la etiqueta `Compras` a una tarea y filtra por ella en **Lista** y en **Tablero**.
8. En **Configuración**, archiva `Costo`: desaparece de la Tabla y de los datos de cada tarea, y solo queda en su historial. Restáuralo: los valores siguen ahí.
9. Como `diego.soto`, en **Tabla** solo cambias las tareas tuyas, y **Configuración** no aparece.

**Las vistas guardadas, la búsqueda y los cambios en grupo:**

1. Como `marcela.rojas`, abre la **Lista** del mismo proyecto. Crea `Contratar el camión` y escribe en su conversación `Falta la cotización del seguro`. Busca `cotización`: aparecen esa tarea y `Pedir cotizaciones`.
2. Pulsa **Vistas → Guardar como vista nueva**, llámala `Cotizaciones`, marca **Compartirla con el proyecto** y guarda. Cambia la búsqueda: el botón dice «Con cambios», y el menú ofrece **Guardar los cambios**.
3. Pulsa **Limpiar**, marca tres tareas y, en la barra de abajo, **Responsable**: agrega a `diego.soto`. Siguen marcadas: pulsa **Estado** y pásalas a «En curso».
4. Como `diego.soto`, en otro navegador, tienes dos avisos, uno por la asignación y otro por el cambio de estado, y no seis. Ves la vista `Cotizaciones`, pero no la puedes cambiar ni eliminar.
5. Deja abierto el **Tablero** como `marcela.rojas`. Como `diego.soto`, mueve una tarea. En menos de 30 segundos aparece «Hay novedades» en la otra ventana: pulsa **Recargar**.
6. Pulsa `?` para ver los atajos. En la Lista, prueba `j`, `j`, `x` y `/`. En **Mi cuenta**, desactívalos: dejan de funcionar y el botón del teclado desaparece.

### 9. El detalle del ticket, los archivos y el celular

1. **Pestañas.** Abre el ticket #64 como `marcela.rojas`: **Conversación**, **Archivos** e **Historial**. La pestaña elegida queda en la dirección, así que recargar la página la conserva. El historial es una línea de tiempo con un filtro por tipo de evento.
2. **Visor de imágenes.** En **Archivos**, arrastra una captura de pantalla al recuadro de subida (los tickets de demostración solo traen archivos de texto) y pulsa su miniatura: se abre el visor de WorkDesk, con zoom, rotación y galería, y se cierra con Escape. **Descargar todo** baja un ZIP con lo que esa persona puede ver.
3. **Confirmaciones en un modal.** Pulsa **Resolver** en un ticket En progreso: la confirmación se abre en una ventana sobre la página. En un ticket Resuelto, pulsa **Cerrar sin validación** (en **Más acciones**) y confirma sin escribir el motivo, que es obligatorio: el error aparece en la misma ventana. Con el JavaScript apagado, los mismos enlaces abren la pantalla de siempre.
4. **Sugerencias al crear un ticket.** Como `lorena.torres`, en **Crear ticket** escribe `impresora` en el título: debajo aparecen artículos de la base de conocimiento que podrían resolverlo antes de crear nada.
5. **En el celular.** Abre WorkDesk en un teléfono (o en las herramientas del navegador, con la vista de celular): el menú lateral se vuelve un panel, las tablas se convierten en tarjetas y ninguna pantalla se desplaza de lado.
6. **El tema claro u oscuro.** Abre el menú de tu nombre (arriba a la derecha): en **Tema** elige **Oscuro** y la pantalla cambia al instante, sin recargar. La elección se guarda en tu cuenta, así que la verás igual en otro navegador; también se elige en **Mi cuenta → Apariencia**, que funciona aunque el navegador no tenga JavaScript. **Sistema** (lo que tiene una cuenta nueva) sigue al tema de tu equipo, también si cambia con la página abierta. Al cerrar la sesión, el Login se ve con el tema de quien acaba de salir.

### Lo que todavía no verás

- Los avisos de SLA y el cierre automático solo ocurren mientras `run-scheduler` está en marcha (ver [Ejecutar el planificador](16_instalacion_y_operacion.md#ejecutar-el-planificador)). Crear un ticket no avisa a nadie.
- El aviso de quién edita no se actualiza solo: aparece al abrir o recargar la pantalla (la actualización en tiempo real es posterior al MVP).
- Los dashboards muestran solo cifras exactas: los gráficos y las comparaciones con el período anterior están en **Reportes**.
- Las excepciones de SLA y los avisos internos de sobrecarga son posteriores al MVP (EVO-33 y EVO-34 en `docs/13`).
