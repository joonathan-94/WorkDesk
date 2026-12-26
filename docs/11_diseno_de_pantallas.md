# 11_diseno_de_pantallas.md

# WorkDesk — Diseño de pantallas

**Versión:** 1.1
**Estado:** DEFINITIVO  
**Proyecto:** WorkDesk  
**Tipo de aplicación:** Sistema web de gestión de tickets de soporte TI  
**Enfoque:** responsive, accesible, modular y preparado para evolución futura  

---

## 1. Propósito

Este documento define la arquitectura de información, navegación, comportamiento de las principales vistas, componentes reutilizables, estados de interfaz, reglas responsive, criterios de accesibilidad, Design System, wireframes y mockups de WorkDesk.

Su objetivo es servir como referencia directa para la implementación del frontend y mantener consistencia entre diseño, experiencia de usuario y las reglas ya definidas en la documentación funcional y técnica del proyecto.

Este documento complementa, pero no reemplaza, las definiciones contenidas en:

- `01_vision_del_proyecto.md`
- `02_objetivos.md`
- `03_roles_y_permisos.md`
- `04_requisitos_funcionales.md`
- `05_requisitos_no_funcionales.md`
- `06_reglas_de_negocio.md`
- `07_casos_de_uso.md`
- `08_flujo_de_tickets.md`
- `09_modelo_de_datos.md`
- `10_arquitectura.md`

Ante un conflicto entre una decisión puramente visual y una regla funcional o de negocio previamente aprobada, prevalecen los documentos funcionales y técnicos definitivos.

---

## 2. Alcance

Esta especificación cubre:

- arquitectura de información;
- navegación por rol;
- jerarquía de pantallas;
- componentes comunes;
- estructura de formularios;
- filtros y tablas;
- dashboards;
- detalle y gestión de tickets;
- Base de conocimiento;
- Reportes;
- Administración;
- Carga de trabajo;
- configuración de SLA;
- comportamiento responsive;
- accesibilidad;
- estados de carga, error y vacío;
- Design System WorkDesk v1.0;
- wireframes;
- mockups de alta fidelidad.

No se define todavía:

- tema oscuro final;
- animaciones decorativas;
- prototipos interactivos;
- integraciones externas no contempladas por el MVP.

La identidad visual oficial, el logotipo, el isotipo y los recursos de branding base ya se encuentran definidos y deben considerarse parte de la referencia visual vigente de WorkDesk.

---

# 3. Principios de diseño

## 3.1. Personalidad visual

WorkDesk debe sentirse:

- profesional;
- moderno;
- tecnológico;
- sobrio;
- confiable;
- amigable;
- claro.

Las sensaciones principales que debe transmitir son:

1. **Orden**
2. **Control**
3. **Simplicidad**
4. **Tecnología**

La interfaz adopta una estética SaaS moderna y profesional, evitando una apariencia excesivamente corporativa, fría o genérica.

---

## 3.2. Principios UX

La interfaz debe:

- priorizar claridad sobre ornamentación;
- permitir comprender rápidamente el estado de una solicitud;
- mostrar primero la información que permite actuar;
- evitar exponer complejidad interna a usuarios que no la necesitan;
- reutilizar patrones y componentes;
- mantener terminología consistente;
- ofrecer navegación comprensible;
- mantener accesibles los filtros relevantes;
- proporcionar feedback después de acciones;
- evitar formularios innecesariamente extensos;
- mantener visibles las acciones principales;
- separar acciones frecuentes de acciones secundarias;
- utilizar modales u offcanvas cuando sea preferible mantener contexto;
- evitar pantallas independientes para operaciones que pueden resolverse contextualmente;
- destacar visualmente los tickets no cerrados frente a registros históricos;
- no depender exclusivamente del color para comunicar información.

---

## 3.3. Identidad gráfica oficial

WorkDesk dispone de una identidad visual oficial propia.

El isotipo está construido a partir de una `W` modular de formas redondeadas y superpuestas. Su lenguaje visual combina azul y cian, con una referencia sutil a un ticket mediante un ojal circular integrado en el módulo izquierdo.

La identidad debe transmitir:

- tecnología;
- orden;
- control;
- simplicidad;
- modernidad;
- confiabilidad.

El logotipo horizontal combina:

```text
[Isotipo] WorkDesk
```

En la variante principal para fondos claros:

- `Work` utiliza un tono oscuro coherente con `#111827`;
- `Desk` utiliza azul;
- el isotipo conserva su combinación azul/cian.

Para superficies oscuras existe una variante inversa:

- `Work` en blanco o blanco suave;
- `Desk` en azul;
- isotipo adaptado para mantener contraste adecuado.

Los recursos oficiales se encuentran en:

```text
src/workdesk/static/img/brand/
```

Archivos principales:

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

Estos recursos constituyen la identidad visual oficial y no deben rediseñarse, sustituirse ni recrearse de forma arbitraria durante la implementación.

La variante clara es la utilizada actualmente por la interfaz implementada.

Las variantes inversas van sobre fondos oscuros: la barra lateral y el panel de marca del Login (oscuros en los dos temas) y, desde `v1.1.0`, donde el fondo cambia con el tema, que lleva las dos variantes (sección 41.1, «La marca y las pantallas propias en oscuro»).

**Peso de los SVG de marca** (`v1.1.0`, entrega 1). Los seis `workdesk-*.svg` llevan el isotipo como un PNG de 1213 × 1170 incrustado en base64; hasta `v1.0.0` ese PNG aparecía repetido (en `href` y en `xlink:href`, y anidado como un SVG dentro de otro SVG) y los seis pesaban unos 9,35 MB. Ahora cada archivo lleva el PNG una sola vez, con los mismos bytes del original, y pesan unos 2,8 MB en total (de 327 a 614 KB cada uno). Se comprobó en un navegador, pixel a pixel, a los tamaños y densidades con que se usan, que se pintan exactamente igual (diferencia 0). La geometría no cambió: `layout.css` recorta el logotipo inverso de la barra lateral con las coordenadas de su interior (`viewBox` 1800 × 520, isotipo en x 24, y 30, 450 × 434). `tests/test_brand_assets.py` fija el tope de peso (700 KB), que la imagen aparezca una sola vez y esa geometría. Reducir además el PNG a 512 px bajaría los archivos a unos 110-190 KB, pero cambia algunos píxeles de los bordes a tamaños pequeños; queda como decisión opcional.

### 3.3.1. Aplicación del branding

El branding debe utilizarse de forma proporcional al contexto:

- Login: composición vertical oficial `workdesk-login-brand.svg`.
- Barra lateral, panel de marca del Login y cualquier superficie oscura: variantes inversas. Donde el fondo cambia con el tema (la marca del Login en el celular, el cambio de contraseña obligatorio y el isotipo de la barra superior del celular), las dos variantes: la principal con `wd-brand-light` y la inversa con `wd-brand-dark`.
- Presentación general: `workdesk-logo.svg`.
- Favicon: micro-isotipo optimizado para tamaños reducidos.
- Material de presentación: `workdesk-social-preview.png` (la original) y `workdesk-social-preview-v2.png`, la misma imagen con el logotipo oficial y el dashboard real de la aplicación en la pantalla del portátil (`v1.0.0`, entrega 7, aprobada por el autor). La original se conserva.

No deben introducirse isotipos, símbolos, colores de marca o variantes de logotipo adicionales sin una decisión explícita de diseño.

---

# 4. Arquitectura de información

## 4.1. Inventario de pantallas

| ID | Pantalla |
|---|---|
| UI-001 | Login |
| UI-002 | Dashboard |
| UI-003 | Listado de tickets |
| UI-004 | Crear ticket |
| UI-005 | Detalle y gestión de ticket |
| UI-006 | Carga de trabajo |
| UI-007 | Reasignación masiva |
| UI-008 | Centro de notificaciones |
| UI-009 | Base de conocimiento |
| UI-010 | Detalle de artículo |
| UI-011 | Editor de artículo |
| UI-012 | Reportes |
| UI-013 | Mi cuenta |
| UI-014 | Inicio de Administración |
| UI-015 | Gestión de usuarios |
| UI-016 | Crear / editar usuario |
| UI-017 | Gestión de grupos |
| UI-018 | Gestión de categorías |
| UI-019 | Gestión de prioridades |
| UI-020 | Gestión de ubicaciones |
| UI-021 | Estados y transiciones |
| UI-022 | Configuración de SLA |
| UI-023 | Configuración de cierre y reapertura |
| UI-024 | Configuración de notificaciones |
| UI-025 | Configuración de archivos |
| UI-026 | Políticas de retención |
| UI-027 | Auditoría administrativa |
| UI-028 | Respaldos y restauración |
| UI-029 | Estado del sistema |

---

## 4.2. Acciones contextuales

Las siguientes operaciones no requieren una pantalla principal independiente cuando puedan resolverse mediante interacción contextual dentro de UI-005 u otras vistas:

- asignar técnicos;
- autoasignar;
- modificar prioridad cuando el rol lo permita;
- cambiar estado;
- pasar a `En espera`;
- resolver;
- cerrar directamente;
- confirmar resolución;
- rechazar resolución;
- reabrir;
- escalar;
- relacionar tickets;
- vincular duplicados;
- añadir comentarios públicos;
- añadir notas internas;
- adjuntar archivos;
- vincular artículos de conocimiento.

Los patrones preferidos son:

- **modal** para confirmaciones, resolución, cierre o acciones de alto impacto;
- **offcanvas** para operaciones contextuales complejas como asignaciones o filtros avanzados;
- **dropdown** para acciones secundarias;
- **inline** para comentarios, edición simple o estados inmediatos.

---

# 5. Navegación por rol

## 5.1. Solicitante

```text
Dashboard
Mis tickets
Crear ticket
Base de conocimiento
Notificaciones
────────
Mi cuenta
```

---

## 5.2. Técnico

```text
Dashboard
Tickets
Crear ticket
Carga de trabajo
Base de conocimiento
Reportes
Notificaciones
────────
Mi cuenta
```

El módulo de Reportes se limita al alcance de información autorizado para el Técnico.

---

## 5.3. Supervisor

```text
Dashboard
Tickets
Crear ticket
Carga de trabajo
Reasignación
Base de conocimiento
Reportes
Notificaciones
────────
Mi cuenta
```

---

## 5.4. Administrador

```text
Dashboard
Tickets
Crear ticket
Carga de trabajo
Reasignación
Base de conocimiento
Reportes
Notificaciones
Administración
────────
Mi cuenta
```

---

## 5.5. Regla de navegación y autorización

Las opciones no autorizadas:

- no deben mostrarse deshabilitadas;
- no deben aparecer en sidebar;
- no deben ser accesibles mediante navegación directa;
- siempre deben protegerse en backend.

La interfaz nunca sustituye las validaciones de autorización del servidor.

---

# 6. Matriz de acceso por pantalla

Leyenda:

- **✓** acceso principal;
- **C** acceso condicionado por permisos/alcance;
- **—** sin acceso.

| Pantalla | Solicitante | Técnico | Supervisor | Administrador |
|---|:---:|:---:|:---:|:---:|
| Login | ✓ | ✓ | ✓ | ✓ |
| Dashboard | ✓ | ✓ | ✓ | ✓ |
| Listado de tickets | ✓* | ✓ | ✓ | ✓ |
| Crear ticket | ✓ | ✓ | ✓ | ✓ |
| Detalle de ticket | ✓* | ✓ | ✓ | ✓ |
| Carga de trabajo | — | ✓ | ✓ | ✓ |
| Reasignación masiva | — | — | ✓ | ✓ |
| Notificaciones | ✓ | ✓ | ✓ | ✓ |
| Base de conocimiento | ✓ | ✓ | ✓ | ✓ |
| Detalle de artículo | ✓ | ✓ | ✓ | ✓ |
| Editor de artículo | — | C | ✓ | ✓ |
| Reportes | — | C | ✓ | ✓ |
| Mi cuenta | ✓ | ✓ | ✓ | ✓ |
| Administración | — | — | — | ✓ |
| Usuarios | — | — | — | ✓ |
| Crear / editar usuario | — | — | — | ✓ |
| Grupos | — | — | C | ✓ |
| Categorías | — | — | — | ✓ |
| Prioridades | — | — | — | ✓ |
| Ubicaciones | — | — | — | ✓ |
| Estados y transiciones | — | — | — | ✓ |
| SLA | — | — | — | ✓ |
| Cierre y reapertura | — | — | — | ✓ |
| Notificaciones - configuración | — | — | — | ✓ |
| Archivos - configuración | — | — | — | ✓ |
| Retención | — | — | — | ✓ |
| Auditoría | — | — | — | ✓ |
| Respaldos | — | — | — | ✓ |
| Estado del sistema | — | — | — | ✓ |

\* Solo sobre tickets autorizados.

---

# 7. Reglas de visualización por rol

## 7.1. Solicitante

El Solicitante:

- visualiza solo tickets autorizados;
- visualiza comentarios públicos;
- nunca visualiza notas internas;
- no visualiza estructura operacional innecesaria;
- no administra grupos ni técnicos;
- no visualiza SLA operacional detallado;
- puede visualizar la prioridad;
- puede confirmar una resolución;
- puede rechazar una resolución y aportar observaciones;
- puede adjuntar archivos cuando corresponda.

La experiencia debe privilegiar lenguaje comprensible para usuario final.

Ejemplos:

- `Atendido por` en lugar de una estructura técnica compleja;
- `Requiere tu revisión` en lugar de términos internos de validación.

---

## 7.2. Técnico

El Técnico:

- accede a información operacional;
- consulta tickets autorizados;
- puede gestionar tickets incluso cuando no sea el único técnico asignado, según permisos;
- visualiza y crea notas internas;
- gestiona comentarios públicos;
- consulta grupo responsable;
- consulta técnicos asignados;
- consulta SLA;
- puede resolver;
- puede ejecutar cierre manual cuando corresponda;
- puede modificar la prioridad indicando un motivo obligatorio;
- si baja la prioridad con el SLA en riesgo o vencido, la interfaz lo advierte antes de confirmar.

---

## 7.3. Supervisor

Además de las capacidades operacionales correspondientes:

- puede modificar prioridad (con motivo obligatorio, igual que el Técnico y el Administrador);
- gestiona membresías y asignaciones de los grupos de los que es responsable;
- puede ejecutar escalamiento manual;
- puede utilizar reasignación;
- accede a reportes amplios;
- puede publicar contenido de conocimiento cuando tenga autorización.

---

## 7.4. Administrador

El Administrador:

- accede a Administración;
- gestiona parámetros;
- gestiona usuarios y estructura;
- configura SLA y políticas;
- consulta auditoría;
- gestiona respaldos;
- consulta estado del sistema;
- puede realizar eliminación física cuando las reglas lo permitan.

---

# 8. App Shell

## 8.1. Sidebar

Color:

```text
#111827
```

Dimensiones:

```text
Expandida: 248 px
Colapsada: 72 px
```

Características:

- icono + texto en estado expandido;
- iconos en estado colapsado;
- tooltip obligatorio para opciones colapsadas;
- estado activo claramente visible;
- pequeño acento azul;
- navegación accesible por teclado;
- botón `Contraer` en desktop.

En tablet y mobile la sidebar se reemplaza por `offcanvas`.

**Contraer y expandir (`v0.9.0`).** Nada salta de lugar, y cada pieza tiene su propio comportamiento:

- **Los iconos** están siempre en la misma columna, centrada en los 72 px de la barra contraída, así que no se mueven.
- **El isotipo** es el mismo en los dos estados: la misma imagen, de 32 px, en el mismo lugar.
- **El texto «WorkDesk»**, al lado del isotipo, es el del logotipo oficial, recortado por CSS (sin modificar el archivo), y es lo único de la marca que se desvanece.
- **Las etiquetas** no desaparecen de golpe:
  - al contraer se desvanecen enseguida (90 ms), antes de que la barra las corte;
  - al expandir aparecen cuando la barra ya tiene sitio, así nunca se ven cortadas ni en dos líneas.
- **El ancho** cambia en 240 ms con una curva que arranca decidida y frena suave (`--wd-duration-sidebar` y `--wd-ease-standard`).
- **El chevrón** del botón gira en lugar de cambiar de icono.
- **Con «reducir movimiento»** activado en el sistema, el cambio es inmediato.

Las etiquetas ocultas siguen siendo el nombre de cada enlace para un lector de pantalla, y el tooltip lo repite para quien usa el ratón.

---

## 8.2. Topbar

Altura:

```text
64 px
```

Incluye:

- búsqueda global;
- notificaciones;
- avatar;
- nombre;
- rol;
- menú de usuario.

Desktop:

```text
Buscar ticket por ID o texto...       🔔   TS Tony Soprano
                                           Supervisor
```

Mobile:

```text
☰  WorkDesk                     🔔  HS
```

---

## 8.3. Búsqueda global

Placeholder recomendado:

```text
Buscar ticket por ID o texto...
```

La búsqueda global no sustituye las búsquedas específicas de cada módulo.

**Implementación inicial (`v0.3.0`):** la topbar muestra el buscador a partir de pantallas medianas (en móvil se usa el buscador del propio listado). Al enviarlo lleva a `/tickets` con ese texto, buscando en **todas** las pestañas (para que un ticket cerrado también aparezca) y entre los tickets que el usuario puede ver.

Ejemplo en Listado:

```text
Buscar por ID, título o contenido...
```

Ejemplo en Base de conocimiento:

```text
Buscar artículos, soluciones o palabras clave...
```

---

# 9. Design System WorkDesk v1.0

## 9.1. Dirección visual

Tema principal:

- claro;
- poco agresivo visualmente;
- fondos ligeramente grisáceos;
- superficies claras;
- sidebar oscura.

El diseño debe quedar preparado para permitir un tema oscuro futuro mediante tokens semánticos. Las reglas concretas de implementación están en la sección 41.1.

Evitar:

- negro puro en grandes superficies;
- blanco puro como fondo general;
- gradientes;
- glassmorphism;
- sombras exageradas;
- neón;
- estética gamer;
- estética cyberpunk;
- exceso de iconografía;
- tarjetas excesivamente redondeadas.

---

## 9.2. Colores principales

```text
Primary                #1D4ED8
Sidebar                #111827
Background app         #F1F5F9
Surface / Cards        #FCFCFD
Text primary           #111827
Text secondary         #64748B
Border                 #DDE3EA
Success                #16A34A
Warning                #F59E0B
Danger                 #EF4444
Assigned / Purple      #7C3AED
```

---

## 9.3. Fondos semánticos

```text
Azul suave             #EFF6FF
Verde suave            #F0FDF4
Ámbar suave            #FFFBEB
Rojo suave             #FEF2F2
Morado suave           #F5F3FF
Gris suave             #F8FAFC
```

Los colores intensos deben concentrarse en:

- texto;
- iconos;
- indicadores;
- botones;
- pequeños badges.

Para áreas grandes se priorizan fondos semánticos suaves.

---

# 10. Tipografía

Familia principal:

```text
Inter
```

Escala:

| Uso | Tamaño |
|---|---:|
| Display | 32 px |
| H1 | 28 px |
| H2 | 24 px |
| H3 | 20 px |
| H4 | 18 px |
| Body | 15 px |
| Small | 13 px |
| Metadata | 12 px |

Pesos:

```text
H1 / H2       700
H3 / H4       600
Labels        600
Botones       500–600
Body          400
```

---

# 11. Espaciado, radios y sombras

## 11.1. Escala de spacing

```text
4 / 8 / 12 / 16 / 20 / 24 / 32 / 40 / 48 px
```

Separación habitual entre grandes bloques:

```text
24 px
```

Padding habitual de cards:

```text
20–24 px
```

---

## 11.2. Radios

```text
Input / botón       6 px
Card                8 px
Modal              10 px
Badge              pill
```

---

## 11.3. Sombras

- cards: sombra muy sutil;
- dropdowns: sombra moderada;
- modales: sombra moderada;
- evitar profundidad visual excesiva.

La jerarquía debe depender principalmente de:

- fondo;
- borde;
- espaciado;
- tipografía.

---

# 12. Iconografía

Biblioteca:

```text
Bootstrap Icons
```

Usos habituales:

```text
Dashboard             grid / speedometer
Tickets               ticket / file
Crear                 plus-circle
Carga de trabajo      people / chart
Reasignación          arrow-left-right
Base de conocimiento  book
Reportes              bar-chart
Notificaciones        bell
Administración        gear
Mi cuenta             person
Adjuntos              paperclip
SLA                    clock
Buscar                 search
```

Los iconos:

- complementan texto;
- no sustituyen acciones importantes;
- mantienen consistencia;
- no se utilizan como decoración innecesaria.

---

# 13. Avatares

En MVP:

```text
TS
BW
WW
HS
```

Se utilizan iniciales como fallback.

Preparación futura:

```text
si usuario tiene fotografía
→ mostrar fotografía

si no tiene fotografía
→ mostrar iniciales
```

La futura carga de fotografía puede incorporarse desde `Mi cuenta`.

---

# 14. Botones

## 14.1. Primario

- fondo `#1D4ED8`;
- texto blanco;
- radio 6 px;
- visualmente compacto;
- área interactiva accesible.

Ejemplos:

```text
Crear ticket
Guardar cambios
Resolver
```

---

## 14.2. Secundario

- fondo gris claro;
- texto oscuro;
- borde suave.

Ejemplos:

```text
Cancelar
Descartar
Asignar
```

---

## 14.3. Destructivo

El rojo sólido se reserva para acciones destructivas reales.

Ejemplos:

- eliminar físicamente;
- restauración de alto impacto;
- acciones irreversibles.

No deben mostrarse automáticamente en rojo:

- Resolver;
- Cerrar ticket;
- Reabrir;
- Cancelar formulario.

---

## 14.4. Tamaño

Desktop:

```text
36–40 px visualmente
```

Mobile / táctil:

```text
≈ 44 px o más de área interactiva
```

---

# 15. Formularios

Reglas:

- labels visibles sobre el campo;
- placeholder solo como ayuda;
- campos obligatorios marcados con `*`;
- asterisco rojo;
- indicación general `* Campos obligatorios` cuando ayude;
- ayuda contextual debajo del campo;
- tooltip solo cuando sea necesario;
- errores de validación inmediatamente debajo del campo;
- errores técnicos/globales mediante alert;
- no perder información ingresada por validación fallida.

Ejemplo:

```text
Título *
[____________________________]

Ingresa un título.
```

Acciones:

```text
[Cancelar] [Guardar]
```

alineadas habitualmente a la derecha.

---

# 16. Inputs y controles

Altura:

```text
40 px desktop
44 px en contexto táctil/mobile
```

Focus:

- borde azul;
- focus ring visible de 2 px;
- contraste suficiente.

Dropdowns y selects deben compartir lenguaje visual con inputs.

---

# 17. Cards

## 17.1. Estilo

```text
Fondo:      #FCFCFD
Borde:      #DDE3EA
Radius:     8 px
Sombra:     sutil
```

Las cards deben destacar mediante:

- contraste de superficie;
- jerarquía;
- espaciado;

y no mediante sombras fuertes.

---

## 17.2. KPI Cards

Estructura:

```text
Etiqueta
Valor principal
Indicador secundario
```

Mini gráficos permitidos únicamente cuando aporten tendencia real.

Preferidos en:

- Dashboard operacional;
- Reportes.

No se utilizan como decoración.

---

## 17.3. Cards navegables

Cuando una card representa un módulo:

- toda la superficie es clicable;
- hover suave;
- focus visible;
- flecha o affordance discreto.

---

# 18. Tablas

## 18.1. Estilo

- cabecera azul muy claro;
- texto semibold;
- filas claras;
- sin zebra stripes permanentes;
- separadores horizontales suaves;
- hover gris/azulado;
- selección azul suave;
- densidad media.

Altura aproximada:

```text
44–48 px
```

---

## 18.2. Acciones

Preferir:

```text
⋮
```

para acciones secundarias por fila.

El detalle se abre desde:

- ID;
- título.

No es obligatorio un botón `Ver`.

---

## 18.3. Paginación

Patrón:

```text
‹ 1 2 3 4 5 ›
```

Debe incluir:

```text
Mostrando 1–10 de N
```

cuando corresponda.

---

# 19. Filtros y ordenamiento

Patrón principal:

```text
Estado
Prioridad
Técnico
SLA
[Más filtros]
```

Filtros menos frecuentes pueden utilizar offcanvas.

Ejemplos:

- Categoría;
- Grupo;
- Solicitante;
- Ubicación;
- fechas.

Filtros activos pueden representarse mediante chips eliminables:

```text
Prioridad: Alta ×
```

pero solo cuando el filtro esté realmente activo.

La interfaz debe ofrecer una acción clara de limpieza.

Ordenamientos frecuentes:

- Más recientes;
- Más antiguos;
- Mayor prioridad;
- Menor prioridad;
- SLA más urgente;
- Título A–Z;
- Título Z–A.

---

# 20. Tabs

Patrón:

```text
Actividad | Archivos | Historial
─────────
```

La tab activa utiliza:

- texto de mayor jerarquía;
- línea inferior azul.

No se utilizan grandes botones para simular tabs salvo necesidad específica.

---

# 21. Timeline y actividad

Patrón:

```text
Avatar
Nombre
Rol / contexto
Fecha
Contenido
```

Se evita una línea cronológica decorativa excesiva.

Ejemplo:

```text
TS Tony Soprano
Técnico · Hace 8 min

Estamos revisando la configuración...
```

---

## 21.1. Nota interna

Debe diferenciarse claramente del comentario público:

- fondo morado muy suave;
- acento morado;
- icono;
- texto `NOTA INTERNA`;
- indicación `Solo visible para soporte`.

Las notas internas nunca se muestran al Solicitante.

---

# 22. Modales y offcanvas

## 22.1. Modal

Usar para:

- confirmaciones;
- Resolver;
- Cerrar;
- Reabrir;
- acciones destructivas;
- decisiones de alto impacto.

---

**Implementación (`v0.9.0`, entrega 8).** Las confirmaciones se abren en un modal como **mejora progresiva**: el enlace (`data-confirm-modal`) lleva a la pantalla de confirmación de siempre, y con JavaScript (`common/confirm-modal.js`) esa misma pantalla se pide al servidor y su formulario (`data-confirm`) se muestra en un `<dialog>` nativo, con el título y la descripción de la pantalla. No hay una segunda versión de cada confirmación que mantener.

- **Confirmar** envía el mismo formulario: si se guarda, se navega a la página de destino, que muestra su aviso; si falta algo (un motivo obligatorio) o alguien cambió el ticket, el error se muestra en el mismo modal, con el foco en el campo. Un doble clic envía una sola vez («Procesando…», sección 33).
- **Cerrar:** «Cancelar» (`data-modal-dismiss`), la X, Escape o un clic en el fondo (solo si empezó ahí: seleccionar texto y soltar fuera no cierra). Mientras se envía no se cierra. El foco vuelve al botón que lo abrió o, si estaba en «Más acciones», al botón del menú.
- **Los `id` del contenido llevan el prefijo `confirm-`**, y también lo que los nombra (`for`, `aria-describedby`, el contador...): el detalle del ticket tiene campos propios y una etiqueta podría apuntar al equivocado. Los scripts de la pantalla que la página aún no cargó (el motivo de espera) se cargan al abrirla.
- **Dónde:** las acciones de estado (también confirmar o rechazar una solución), eliminar un comentario o un archivo, quitar una relación, un solicitante o un artículo, marcar como duplicado, liberar un bloqueo y, en la administración, activar, desactivar, cambiar el rol, retirar de un grupo, las acciones de un artículo y el interruptor del SLA.
- **Siguen siendo pantallas:** editar el ticket y cambiar la prioridad (toman el bloqueo de edición), escalar y la asignación (formularios completos), restablecer una contraseña (muestra la temporal) y la reasignación masiva (tres pasos).
- **Sin JavaScript,** o si algo falla al cargarla, el enlace abre la pantalla de confirmación.
- **Aspecto:** hasta 560 px de ancho, sobre un velo oscuro, con la entrada suave de los avisos (sin animación con «reducir movimiento»). En el celular ocupa casi todo el ancho y los botones van a lo ancho, con «Cancelar» abajo.

## 22.2. Offcanvas

Usar para:

- Asignación;
- filtros avanzados;
- operaciones contextuales complejas.

Debe permitir conservar contexto de la página actual.

**Decisión (`v0.9.0`): no se usa.** La asignación tiene tres formularios (asignar, quitar y el grupo) y un panel lateral los apretaría sin ganar contexto; «Más filtros» del listado ya se pliega en la misma página (`<details>`). Las acciones que sí ganan con no salir de la página son las confirmaciones, y van en un modal (sección 22.1).

---

# 23. Feedback

## 23.1. Toast

Posición:

```text
superior derecha
```

Duración por defecto:

```text
5 segundos
```

Ejemplo:

```text
✓ Ticket #205 actualizado correctamente.
```

Los errores importantes pueden permanecer hasta cierre manual.

Información crítica no debe depender exclusivamente de un toast.

**Implementación (`v0.9.0`, entrega 6).** Solo los avisos de **éxito** son toasts (`common/toasts.js`), **abajo a la derecha** y durante **6 segundos** (si hay varios, se van uno tras otro), en una región `aria-live`, con su cruz para cerrarlos antes. Abajo, y no arriba como preveía este diseño, para no tapar la barra superior (la campana, el menú de la cuenta) ni las acciones de la cabecera de la página, que es donde la persona mira justo después de guardar. Los errores, las advertencias y la información siguen **dentro de la página**, hasta que la persona los cierre: hay que leerlos con calma. Sin JavaScript, el toast se queda hasta cerrarlo.

---

## 23.2. Feedback semántico

```text
Información    azul
Éxito          verde
Advertencia    ámbar
Error          rojo
```

---

# 24. Empty states

Patrón:

```text
Icono simple
Mensaje
Explicación breve
Acción cuando corresponda
```

Ejemplo:

```text
No hay tickets abiertos.

Actualmente no tienes trabajo pendiente.

[Crear ticket]
```

Evitar ilustraciones decorativas grandes.

---

# 25. Loading

Patrón principal:

- skeleton para páginas, tablas y cards;
- spinner pequeño para acciones puntuales.

Ejemplo:

```text
[ ⟳ Guardando... ]
```

**Implementación (`v0.9.0`).** Sin *skeletons*: las páginas llegan completas del servidor y no hay nada que se cargue después, así que no habría qué esperar (decisión de la fase, `12_roadmap.md`). El indicador es el del botón que se pulsó (`common/submit-feedback.js`): un spinner pequeño y su texto («Guardando…», «Publicando…», «Entrando…», o «Procesando…» si la pantalla no dice otro), que además impide el doble envío. Las subidas de archivos muestran una barra con el progreso real.

---

# 26. Adjuntos

En Crear ticket:

```text
Drag & drop + botón Seleccionar archivos
```

En detalle:

```text
Adjuntar archivo
```

Nunca depender exclusivamente de drag & drop.

**Implementación (`v0.9.0`, entrega 6; sección 41.2).** Un solo componente en «Crear ticket», el compositor y la pestaña Archivos (macro `file_drop`): arrastrar y soltar o **Elegir archivos**, la lista de lo elegido con su tamaño y **Quitar**, la comprobación del tipo y el tamaño antes de enviar, el progreso real y, en pantallas táctiles, **Tomar foto**. Envuelve el campo nativo: sin JavaScript se elige como siempre.

Un archivo agregado puede mostrarse:

```text
captura_error_vpn.png
248 KB
×
```

---

# 27. Estados y semántica visual

## 27.1. Estados estructurales

Los estados oficiales son exactamente:

1. Nuevo
2. Asignado
3. En progreso
4. En espera
5. Resuelto
6. Cerrado

No deben incorporarse como estados:

- Reabierto;
- Cancelado;
- Duplicado.

`Reabierto` es una acción del flujo.

---

## 27.2. Colores por estado

| Estado | Color | Tono (`models/tone.py`) |
|---|---|---|
| Nuevo | Azul grisáceo | `slate` |
| Asignado | Morado | `purple` |
| En progreso | Azul | `blue` |
| En espera | Ámbar | `amber` |
| Resuelto | Verde | `green` |
| Cerrado | Gris | `gray` |

**Implementación (`v0.9.0`, entrega 3).** Cada estado y prioridad guarda un **tono** de una paleta cerrada de ocho (gris, azul grisáceo, azul, morado, ámbar, naranja, verde y rojo), no un color. Cada tono es un trío de tokens (`--wd-tone-<tono>-bg`, `-text` y `-strong`, en `app.css`) y dos clases de `theme.css`: `badge-tone-<tono>` (la insignia) y `wd-fill-<tono>` (el relleno de una barra de un gráfico). La insignia, las barras de los reportes y la barra de la carga de trabajo leen el tono guardado, así que un mismo estado se ve igual en todas partes. El texto de cada tono contrasta al menos 4,5:1 con su fondo (hay un test). El Administrador puede elegir otro tono para un estado (UI-021), nunca el de otro estado ni el rojo.

---

# 28. Prioridades

Las cuatro prioridades son:

| Prioridad | Color | Tono |
|---|---|---|
| Baja | Gris / verde suave | `gray` |
| Media | Azul | `blue` |
| Alta | Naranja | `orange` |
| Crítica | Rojo | `red` |

El tono de las prioridades es fijo (UI-019). Desde `v0.9.0` también lo usan los gráficos: «Alta» es naranja en su insignia y en sus barras (antes, ámbar en los gráficos).

Siempre se muestra texto además del color.

---

# 29. SLA

## 29.1. Semántica

| Estado SLA | Tratamiento |
|---|---|
| Dentro de SLA | Verde |
| Próximo a vencer | Ámbar |
| Vencido | Rojo |
| Pausado | Gris |
| Sin SLA | Neutral |

---

## 29.2. Configuración

La configuración debe contemplar:

- prioridad;
- primera respuesta opcional;
- objetivo de resolución;
- umbral de aviso porcentual;
- calendario laboral;
- días hábiles;
- feriados;
- aviso próximo a vencer;
- aviso al vencer;
- aviso de escalamiento;
- pausa durante `En espera`.

Cuando el SLA se pausa durante `En espera`, al continuar el ticket se reanuda desde el tiempo restante; no se reinicia.

El SLA es informativo y no bloquea la operación.

---

# 30. Notificaciones

Notificación no leída:

- punto azul;
- fondo azul muy suave cuando corresponda.

Leída:

- sin punto;
- superficie normal.

El color rojo no debe utilizarse simplemente para representar una notificación pendiente.

**Implementación (`v0.5.0`, entrega 5).** El contador de la campana usa el azul principal con texto blanco, no rojo, por la regla anterior. El fondo azul muy suave y el texto sobre el azul son tokens nuevos de `static/css/app.css` (`--wd-primary-soft` y `--wd-on-primary`), con su valor del tema claro, para que el tema oscuro posterior los redefina sin tocar los componentes (sección 41.1). Una notificación sin leer no depende solo del color: además del punto y el fondo, lleva el texto «(no leída)» oculto visualmente para los lectores de pantalla.

---

# 31. Responsive

WorkDesk utiliza los breakpoints estándar de Bootstrap:

```text
sm     576 px
md     768 px
lg     992 px
xl    1200 px
xxl   1400 px
```

---

## 31.1. Desktop ≥ 992 px

- sidebar visible;
- sidebar expandida o colapsada;
- topbar completa;
- tablas completas;
- dashboards en grilla;
- paneles laterales cuando corresponda.

---

## 31.2. Tablet 768–991 px

- sidebar pasa a offcanvas;
- KPI en 2 × 2;
- columnas secundarias pueden apilarse;
- tablas reducen columnas;
- acciones menos frecuentes pueden agruparse.

---

## 31.3. Mobile < 768 px

- navegación mediante `☰`;
- topbar compacta;
- contenido en una columna;
- botones con zona táctil ampliada;
- formularios apilados;
- tablas complejas se convierten en cards o vistas reducidas;
- paneles laterales pasan al flujo vertical;
- búsqueda puede abrirse mediante acción específica.

**Implementación (`v0.9.0`, entrega 5).** Se comprueba en un navegador cada pantalla a 375, 768 y 992 px: ni la página ni una tabla se desplazan de lado.

- **Móvil:** las tablas son una lista de tarjetas; cada celda lleva delante el nombre de su columna (`table-stack`; sin JavaScript, la tabla se desplaza dentro de su recuadro). El listado de tickets tiene sus propias tarjetas.
- **Búsqueda:** un botón de lupa en la barra superior abre el buscador bajo ella.
- **Entre 768 y 1199 px:** las celdas van más apretadas y las columnas secundarias se ocultan (categoría y grupo en el listado, pausa en las políticas de SLA, técnicos y fecha en los dashboards, la barra de distribución en la carga de trabajo).

---

# 32. Accesibilidad

Objetivo:

- aproximación a WCAG AA;
- navegación por teclado;
- focus visible;
- contraste suficiente;
- labels reales;
- iconos acompañados por texto cuando la acción sea importante;
- no depender exclusivamente del color;
- uploader accesible;
- modales con gestión adecuada del foco;
- mensajes de error asociados al campo;
- controles táctiles suficientemente grandes;
- contenido comprensible sin hover obligatorio.

**Implementación (`v0.9.0`, entrega 4).**

- **Contraste AA en cada pantalla, comprobado.** Una auditoría en el navegador (`tests/accessibility_audit.js`) recorre cada pantalla con cada rol. Busca:
  - textos por debajo de 4,5:1 (3:1 si son grandes), contra el fondo real;
  - controles sin foco visible o con un anillo de menos de 3:1;
  - controles de menos de 24 × 24 px demasiado juntos (WCAG 2.5.8);
  - campos sin nombre.

  `tests/test_contrast.py` comprueba los pares de tokens que el diseño combina.
- **Gris secundario contextual** (`--wd-text-muted`): #64748b sobre las superficies, #5b6b80 sobre el fondo de la aplicación y en las listas, y el color del tono en las tarjetas teñidas.
- **Rojo y verde:**
  - los botones usan #dc2626 y #15803d, que su texto blanco lee bien;
  - el texto de error y los botones rojos con borde, #b91c1c.
- **Campos visibles:** el borde de un campo o una casilla llega a 3:1 (#7c8aa0); al pasar el ratón, #64748b.
- **Foco:** un anillo azul sólido de 2 px separado del control; en un campo, su borde y 1 px de sombra del mismo azul. En la barra lateral, el suyo (#93c5fd).
- **Formularios:** la ayuda y el error de cada campo quedan asociados a él (`aria-describedby`, macro `described_by`), con `aria-invalid` cuando hay error.
- **Teclado:** «Saltar al contenido» aparece como una píldora, sin desplazar la página, y lleva el foco al contenido.

---

# 33. Animaciones

Duraciones:

```text
Fast         150 ms
Normal       200 ms
Structural   300 ms
```

Usos:

```text
hover        150 ms
focus        150 ms
tabs         150–200 ms
dropdown     200 ms
modal        200–300 ms
sidebar      300 ms
offcanvas    300 ms
```

**Implementación (`v0.9.0`, entrega 4).** Las duraciones son tokens (`--wd-duration-fast`, 150 ms; `--wd-duration-normal`, 200 ms; la barra lateral, `--wd-duration-sidebar`, 240 ms, y su curva, `--wd-ease-standard`). Con «reducir movimiento» activado en el sistema no hay ninguna transición ni animación: todo cambia en el acto (`app.css`). Un `<details>` se abre y se cierra suave, sin JavaScript (`interpolate-size`); un navegador que no lo sepa hacer lo abre de golpe.

Evitar:

- rebotes;
- zoom exagerado;
- parallax;
- animaciones decorativas;
- elementos pulsantes sin necesidad.

---

# 34. Estados globales de interfaz

La aplicación debe contemplar:

- normal;
- loading;
- empty;
- sin resultados;
- error de validación;
- error interno;
- no autorizado;
- procesando;
- éxito;
- confirmación crítica;
- sesión expirada.

Estados específicos de tickets:

- ticket bloqueado temporalmente;
- conflicto de concurrencia;
- `En espera`;
- SLA próximo;
- SLA vencido;
- SLA pausado;
- Resuelto pendiente de validación;
- Cerrado;
- reapertura disponible según reglas.

---

**Estado vacío (`v0.9.0`).** Un componente común (`empty_state`): un icono, qué falta, una explicación breve y, si se puede, la acción que sigue («Crear ticket», «Limpiar filtros»). Distingue «todavía no hay nada» de «nada coincide con los filtros». En una pantalla completa lleva un marco discontinuo; dentro de una tarjeta, no.

---

# 35. Especificación de pantallas

## UI-001 — Login

### Objetivo

Autenticar mediante:

```text
Usuario
Contraseña
Iniciar sesión
```

### No incluye en MVP

- correo como identificador;
- registro;
- creación de cuenta;
- login social;
- recordar dispositivo;
- recuperación de contraseña;
- selector de rol;
- captcha.

### Diseño

- fondo `#F1F5F9`;
- card central de 400–440 px;
- composición oficial `workdesk-login-brand.svg` centrada sobre la card;
- botón primario full-width;
- mostrar/ocultar contraseña;
- Enter envía el formulario.

En el tema oscuro (`v1.1.0`) la composición pasa a `workdesk-login-brand-inverse.svg` (sección 41.1).

### Error

```text
Usuario o contraseña incorrectos.
```

No especificar cuál dato falló.

---

## UI-002 — Dashboard

El contenido depende del rol.

### Solicitante

Objetivo:

```text
Mis tickets
Acciones pendientes
Notificaciones
Crear ticket
```

KPIs recomendados:

- Tickets abiertos;
- En progreso;
- Requieren tu revisión;
- Cerrados recientemente.

Si existe una resolución pendiente:

```text
Tienes 1 solicitud pendiente de revisión.
[Revisar resolución]
```

No mostrar:

- carga de técnicos;
- grupos;
- SLA operacional;
- métricas globales.

**Implementación del Solicitante (`v0.6.0`, entrega 4).** Cuatro tarjetas-enlace (abiertos, en progreso, requieren tu revisión —teñida de ámbar si hay alguna— y cerrados en los últimos 7 días), el aviso de revisión con su botón, «Mis tickets recientes» (5, con «Atendido por» y la marca «Requiere tu revisión») y «Notificaciones recientes». No hay mini gráficos ni «respecto de ayer»: solo cifras que se pueden calcular exactamente. Las tarjetas usan los tokens `--wd-*` (nuevos: `--wd-success-soft`, `--wd-warning-soft` y `--wd-danger-soft`).

**Implementación del personal (`v0.6.0`, entrega 7).** Seis tarjetas-enlace (abiertos, sin asignar, críticos, fuera de SLA, próximos a vencer y en espera) y un aviso si hay críticos sin asignar; «Tickets abiertos prioritarios» (8, por prioridad y vencimiento, con su SLA), una carga de trabajo compacta y la actividad reciente (solo qué pasó, nunca el texto de un comentario). El Técnico añade «Mi trabajo» y el Administrador un bloque con usuarios por rol, calendario y políticas de SLA. Como en el dashboard del Solicitante, no hay mini gráficos ni comparaciones con ayer: solo cifras exactas.

### Técnico / Supervisor

KPIs:

- Tickets abiertos;
- Sin asignar;
- Críticos;
- Fuera de SLA.

Indicadores secundarios:

- Próximos a vencer SLA;
- En espera.

Áreas:

- Tickets abiertos prioritarios;
- Carga de trabajo;
- Actividad reciente.

### Administrador

Puede utilizar la base operacional, respetando sus permisos y acceso adicional a Administración.

---

## UI-003 — Listado de tickets

### Objetivo

Buscar, filtrar, ordenar y consultar tickets.

### Header

```text
Tickets
Consulta, filtra y gestiona las solicitudes registradas.
```

Tabs rápidas:

```text
Todos
Abiertos
Cerrados
```

Vista operacional recomendada:

```text
Abiertos
```

### Columnas

```text
□
ID
Título
Estado
Prioridad
Categoría
Grupo
Solicitante
Técnico(s)
SLA
Actualizado
⋮
```

Solicitante y Técnico(s) permanecen próximos para facilitar lectura.

### Filtros

Principales:

- Estado;
- Prioridad;
- Técnico;
- SLA.

`Más filtros`:

- Categoría;
- Grupo;
- Solicitante;
- Ubicación;
- fechas.

### Técnicos múltiples

```text
Tony Soprano +2
```

cuando sea preferible evitar múltiples nombres en una celda.

### Responsive

En notebook/tablet priorizar:

- ID;
- Título;
- Estado;
- Prioridad;
- Solicitante;
- Técnico(s);
- SLA.

En mobile utilizar cards.

**Implementación inicial (`v0.3.0`):** ruta `/tickets`, con la opción "Tickets" en el menú para el personal y "Mis tickets" para el Solicitante (mismo listado, con la visibilidad aplicada en la consulta; reglas en `docs/06`, RN-154).

- **Cabecera:** título y descripción según el rol, y el botón "Crear ticket".
- **Pestañas** Todos, Abiertos y Cerrados, cada una con su contador; Abiertos es la vista por defecto. "Abiertos" son todos los tickets que no están Cerrados (un ticket Resuelto sigue abierto). Los contadores respetan la búsqueda y los filtros activos.
- **Buscador** ("Número, título, contenido o solicitante" para el personal; "Número, título o contenido" para el Solicitante). **Filtros principales:** Estado y Prioridad, además de "Ordenar por". **Más filtros** (un `<details>` nativo que se abre solo si alguno está aplicado): Categoría, Ubicación y fechas de creación (desde y hasta). Los filtros de Técnico, Grupo y SLA aparecerán cuando existan esos datos. "Limpiar filtros" conserva la pestaña.
- **Orden:** Más recientes (por defecto), Más antiguos, Mayor prioridad primero y Recién actualizados.
- **Columnas:** ID (enlace al detalle), Título, Estado, Prioridad, Categoría, Solicitante(s) (solo el personal; el primero y "+N") y Actualizado (fecha y hora locales). Aún no hay columnas de Grupo, Técnico(s) ni SLA, ni selección múltiple ni menú de acciones por fila.
- **Móvil:** cada ticket se muestra como una tarjeta enlazada al detalle, en lugar de la tabla.
- **Paginación** de 20 tickets, con números de página, anterior y siguiente, y el texto "Mostrando 1–20 de N tickets". Los enlaces conservan pestaña, búsqueda, filtros y orden.
- **Estados vacíos** según el caso: sin tickets abiertos o cerrados, sin tickets todavía, o sin resultados para los criterios (con el enlace "Limpiar filtros").
- El detalle muestra la ruta de navegación "Tickets / #N" (o "Mis tickets / #N") y el botón "Cancelar" del formulario de creación vuelve a este listado.

**Implementación (`v0.6.0`, entrega 3).** La tabla del personal muestra ya **Técnico(s)** (el primero y cuántos más, o «Sin asignar») y **Grupo**. «Más filtros» añade, para el personal, **Técnico** (con «Sin asignar») y **Grupo**; para todos, **Cerrado desde** y «Solo en trabajo (ni resueltos ni cerrados)»; y para el Solicitante, «Solo los que esperan tu revisión». El filtro de SLA suma la opción «En riesgo (próximo o vencido)». Son el destino de los enlaces de los dashboards; técnico, grupo y SLA son solo del personal.

---

---

## UI-004 — Crear ticket

**Adjuntos (`v0.7.0`, entrega 8).** La primera sección tiene un campo para adjuntar archivos con sus límites vigentes. Si la pantalla se vuelve a mostrar (un error o el aviso de duplicados) pide elegirlos otra vez.

### Objetivo

Crear una solicitud sin exigir conocimiento de la estructura interna de soporte.

### Solicitante

Secciones:

1. Cuéntanos qué necesitas
2. Clasificación
3. Adjuntos

Campos:

```text
Título *
Descripción *
Categoría *
Prioridad *
Ubicación
```

### No mostrar al Solicitante

- Grupo responsable;
- técnicos;
- SLA;
- escalamiento;
- cola;
- responsable principal.

### Valores iniciales

- Prioridad puede iniciar en `Media`;
- Categoría puede admitir `Sin clasificar` cuando la configuración lo permita.

### Adjuntos

Drag & drop + selector de archivo.

### Después de crear

```text
Crear ticket
↓
Ticket creado
↓
Detalle del nuevo ticket
```

Toast:

```text
✓ Ticket #XXX creado correctamente.
```

**Implementación inicial (`v0.3.0`):**

- Ruta `/tickets/new`, con la opción "Crear ticket" en el menú lateral para los cuatro roles (activa solo en el formulario). Reglas en `docs/06` (RN-153).
- Tarjeta única con **secciones numeradas** (círculo con el número, título y una línea de ayuda), como en el mockup: 1. "Cuéntanos qué necesitas" (título y descripción), 2. "Clasificación" (categoría, prioridad y ubicación) y, solo para el personal, 3. "Solicitantes". La sección "Adjuntos" del mockup no se muestra hasta que existan los archivos adjuntos (`v0.4.0`), para no presentar como disponible algo que todavía no funciona.
- **Título** (hasta 200 caracteres) y **descripción** (hasta 2000), con las ayudas del mockup ("Resume el problema o solicitud en una frase." y "No incluyas contraseñas ni información sensible.") y un contador `n/2000` bajo la descripción.
- **Categoría** obligatoria: el desplegable empieza en "Selecciona una categoría" y `Sin clasificar` va siempre al final. **Prioridad** obligatoria, con `Media` preseleccionada. **Ubicación** opcional ("Sin ubicación") u obligatoria si así se configuró (RN-177). Solo se ofrecen valores activos.
- **Solicitantes** (solo Técnico, Supervisor y Administrador; opcional): lista de casillas con desplazamiento propio, ordenada por apellido, y un campo para filtrarla por nombre o usuario. El buscador es una mejora progresiva con JavaScript: sin JavaScript se ve la lista completa y el formulario funciona igual. El Solicitante no ve esta sección.
- Botones "Cancelar" (vuelve al dashboard hasta que exista el listado) y "Crear ticket". Los errores se muestran junto a cada campo y el formulario conserva lo escrito.
- Al crear, se muestra el aviso "Ticket #N creado correctamente." en el detalle del nuevo ticket.

---

## UI-005 — Detalle y gestión de ticket

La pantalla cambia según rol.

### Técnico / Supervisor

Header:

```text
#205
Sin acceso VPN
[En progreso] [Crítica]
```

Acciones habituales:

```text
Asignar
Cambiar estado
Resolver
Más
```

Layout:

```text
Contenido principal 70%
Resumen lateral     30%
```

Tabs:

```text
Actividad
Archivos
Historial
Relaciones
Conocimiento
```

Actividad:

- comentario público;
- nota interna;
- adjuntos;
- timeline.

Resumen:

- Estado;
- Prioridad;
- Categoría;
- Grupo responsable;
- Solicitante(s);
- Técnico(s);
- Ubicación;
- fechas;
- SLA.

### Solicitante

No muestra:

- notas internas;
- SLA detallado;
- grupo responsable;
- cambiar estado;
- resolver;
- escalamiento;
- asignación.

Tabs:

```text
Actividad
Archivos
Historial
```

Resumen simplificado:

- Estado;
- Prioridad;
- Categoría;
- Atendido por;
- Ubicación;
- Creado;
- Actualizado.

**Implementación inicial (`v0.3.0`)** — detalle mínimo de solo lectura, ruta `/tickets/<public_id>`:

- Cabecera con el número y el título, las insignias de estado y prioridad (colores de las secciones 27 y 28, siempre con su nombre) y la fecha de creación.
- Dos columnas (contenido y resumen lateral): tarjeta "Descripción", que conserva los saltos de línea y escapa cualquier HTML, y tarjeta "Historial" con el evento, la fecha y la persona; y la tarjeta "Resumen" con estado, prioridad, categoría, ubicación y fecha. El personal ve además "Creado por" y los solicitantes vigentes (o "Sin solicitante"); el Solicitante no.
- Las fechas se muestran en la zona horaria de la aplicación con el formato `dd-mm-aaaa hh:mm`.
- Un ticket al que el usuario no tiene acceso, o que no existe, responde con la misma página de error 404 (RN-153).
- Todavía **sin** pestañas (Actividad, Archivos, Historial, Relaciones, Conocimiento), comentarios, acciones de estado o asignación, "Atendido por" ni SLA: llegan en las siguientes versiones.

**Edición (`v0.3.0`)** — reglas en `docs/06` (RN-155):

- **Acciones:** el personal ve en la cabecera los botones "Editar" y "Cambiar prioridad" (secundarios, con icono), solo mientras el ticket no esté cerrado. En un ticket cerrado se muestra una nota que explica que primero debe reabrirse. El Solicitante no ve ninguno de los dos.
- **Pantallas separadas** (no modales, para que funcionen sin JavaScript), con la ruta de navegación "Tickets / #N / Editar" (o "Cambiar prioridad"):
  - **Editar** (`/tickets/<n>/edit`): título, descripción (con contador), categoría y ubicación. Se ofrecen los valores activos y el valor actual del ticket, marcado "(inactiva)" si se desactivó. Una nota recuerda que la prioridad se cambia desde su propia pantalla.
  - **Cambiar prioridad** (`/tickets/<n>/priority`): muestra la prioridad actual, un selector de la nueva (con "(actual)" junto a la vigente y ninguna preseleccionada) y el motivo obligatorio, con contador y la indicación "Queda registrado en el historial del ticket.".
- **Resumen:** se añade "Actualizado" (última modificación o, si nunca se modificó, la creación).
- **Historial:** cada evento muestra qué cambió (`Título: «a» → «b»`, `Descripción modificada.`, `Categoría: …`, `Ubicación: …`, `Prioridad: …`) y, solo para el personal, el motivo de un cambio de prioridad.
- **Conflicto de edición:** si otra persona modificó el ticket mientras se editaba, el guardado se rechaza con un aviso de error y se vuelve al formulario con los datos actuales.
- **Avisos:** "Ticket #N actualizado.", "La prioridad del ticket #N se actualizó.", "No había cambios que guardar." y "El ticket ya tiene esa prioridad.".

**Cambios de estado (`v0.4.0`, entrega 3)** — reglas en `docs/06` (RN-156):

- **Acciones:** el personal ve en la cabecera un botón primario por cada cambio de estado válido desde el estado actual (**Iniciar trabajo**, **Poner en espera** o **Reactivar**; uno o dos como máximo). El Solicitante no ve ninguno. En tickets `Resuelto` o `Cerrado` no se ofrece ninguno todavía.
- **Pantalla separada** (no modal, como Editar y Cambiar prioridad, para que funcione sin JavaScript; desde `v0.9.0`, con JavaScript se abre en un modal, sección 22.1), con la ruta de navegación "Tickets / #N / {acción}": muestra el estado actual y el de destino, una frase que explica el efecto y el botón de la acción. Los docs prefieren modales para las acciones de alto impacto: se añadieron en `v0.9.0` como mejora progresiva, reutilizando las mismas rutas (sección 22.1).
- **Poner en espera:** añade el selector "Motivo de espera" (opcional, con "Sin motivo" y los motivos activos) y una explicación libre con contador que solo se muestra, con JavaScript, al elegir un motivo que admita texto libre.
- **Historial:** el evento "Estado cambiado" muestra `Estado: «a» → «b»` a todos los roles. El personal ve además `Motivo de espera: …` y `Motivo: …` (el texto libre).
- **Avisos:** "El ticket #N pasó a «Estado»." y, si la acción ya no corresponde, "Esta acción no está disponible para el estado actual del ticket.".

**Asignación, grupo y escalamiento (`v0.4.0`, entrega 5)** — reglas en `docs/06` (RN-157):

- **Resumen:** el personal ve **Técnico(s)** (con «(inactivo)» si corresponde) y **Grupo**; el Solicitante ve solo **Atendido por** (o «Aún sin asignar») y nunca el grupo.
- **Técnico:** en la cabecera, **Asignarme** o **Dejar ticket** (un botón de un clic, reversible).
- **Supervisor y Administrador:** el botón **Asignar** abre la pantalla `/tickets/<n>/assignment` (separada, no un offcanvas, como el resto de acciones): tarjeta **Técnicos asignados** (con **Quitar** y un selector para asignar a otro técnico activo) y tarjeta **Grupo** (selector con «Sin grupo» y el botón **Guardar grupo**), con el enlace **Escalar**.
- **Escalar** (`/tickets/<n>/escalate`): muestra el grupo y los técnicos actuales, dos selectores opcionales (grupo y técnico; hay que elegir al menos uno), una nota de que un técnico reemplaza a los actuales y el motivo obligatorio con contador.
- **Historial:** `Técnico asignado: «…»`, `Técnico desasignado: «…»`, `Grupo: «a» → «b»` y `Ticket escalado` con las líneas de grupo y técnicos. Los dos últimos y el motivo solo los ve el personal.
- No se muestra ninguna de estas acciones en un ticket cerrado.

**Solicitantes del ticket (`v0.4.0`, entrega 6)** — reglas en `docs/06` (RN-158):

- **Acceso:** en el resumen, junto a **Solicitante(s)**, el personal ve el enlace **Gestionar** (solo con el ticket abierto). El Solicitante no lo ve, ni ve a los demás solicitantes (UI-005).
- **Pantalla Solicitantes** (`/tickets/<n>/requesters`, separada, con la ruta "Tickets / #N / Solicitantes"): tarjeta **Solicitantes actuales** (nombre y usuario, con el botón **Retirar** de cada uno y una nota con quién creó el ticket) y tarjeta **Agregar un solicitante** (selector con las personas activas con rol Solicitante que aún no lo son, con el formato «Apellido, Nombre (usuario)», como al crear el ticket).
- **Retirar** (`/tickets/<n>/requesters/<id>/remove`): pantalla de confirmación con una advertencia (la persona deja de ver el ticket, o lo sigue viendo si lo creó) y un motivo opcional con la indicación "Queda en el historial del ticket, solo visible para el personal.".
- **Historial:** `Solicitante agregado: «…»` y `Solicitante retirado: «…»` (con el motivo del retiro), solo para el personal: son eventos internos.
- No se muestra ninguna de estas acciones en un ticket cerrado.

**Comentarios y notas internas (`v0.4.0`, entrega 7)** — reglas en `docs/06` (RN-159):

- **Tarjeta «Actividad (n)»** en el detalle, entre la descripción y el historial (desde `v0.9.0` es la pestaña **Conversación**, sección 41.2). El número cuenta solo lo que el usuario puede ver. Cada comentario muestra un avatar con las iniciales, el nombre, el rol, la fecha, «(editado)» si corresponde y el texto (se conservan los saltos de línea y se escapa el HTML).
- **Nota interna:** fondo morado muy suave, acento morado, el texto `NOTA INTERNA` con un icono y «Solo visible para soporte» (UI-21.1). Usa los tokens `--wd-purple` y `--wd-purple-soft` (nuevos en `app.css`). El Solicitante nunca la recibe.
- **Formulario en línea** bajo la lista (los comentarios son *inline*, sección 4.2): el personal elige **Comentario público** (por defecto) o **Nota interna**, con su explicación; el Solicitante solo escribe comentarios públicos y no ve el selector. Texto obligatorio con contador de 5000 caracteres y botón **Publicar**. Si no pasa la validación se vuelve al detalle con los errores y lo escrito. En un ticket cerrado se sustituye por «Un ticket cerrado no admite comentarios nuevos.».
- **Editar y eliminar:** enlaces bajo cada comentario, solo para quien puede (el autor dentro del plazo; Supervisor y Administrador siempre) y mientras el ticket esté abierto. **Editar** abre una pantalla con el texto actual (el tipo no cambia); **Eliminar** abre una confirmación con el texto y el aviso de que dejará de mostrarse a todas las personas.
- **Historial:** `Comentario agregado`, `Comentario editado` y `Comentario eliminado`, con el tipo (`Comentario público` o `Nota interna`) y nunca el texto. Los de una nota interna solo los ve el personal.

**Archivos adjuntos (`v0.4.0`, entrega 8)** — reglas en `docs/06` (RN-160):

- **Tarjeta «Archivos (n)»** bajo «Actividad», con la lista de los archivos del ticket (clip, nombre como enlace de descarga, tamaño, quién y cuándo, y **Eliminar** si corresponde) y el formulario **Adjuntar archivos** (selector múltiple con los límites y las extensiones permitidas, y el botón **Subir**). Los archivos de un comentario o nota se muestran bajo él.
- **Formulario de comentarios:** añade **Adjuntar archivos (opcional)**; los archivos heredan la visibilidad del comentario (los de una nota interna no los ve el Solicitante). Si un archivo no es válido no se guarda nada y se vuelve al detalle con el texto escrito.
- **Eliminar** abre una confirmación aparte. En un ticket cerrado la tarjeta dice «Un ticket cerrado no admite archivos nuevos.» (se pueden seguir descargando).
- **Historial:** `Archivo adjuntado` y `Archivo eliminado` con el nombre; los de un archivo de nota interna solo los ve el personal.
- Las pestañas del diseño llegaron en `v0.9.0` (entrega 6): **Conversación**, **Archivos** e **Historial** (sección 41.2).
- **Resolución y cierre (`v0.4.0`, entrega 9).** La cabecera muestra los botones de estado que el usuario puede ejecutar ahora (principales: Iniciar, Poner en espera, Reactivar y Resolver; secundarios: Cerrar ticket, Cierre excepcional y Reabrir ticket). Cada uno abre su pantalla de confirmación. Una tarjeta **Resolución** muestra la explicación de la solución y el resumen indica **Resuelto** y **Cerrado** (con su motivo).
- **Relaciones (`v0.4.0`, entrega 10).** Solo el personal ve una tarjeta **Relaciones (n)** con los tickets relacionados, sus duplicados o aquel del que el ticket es duplicado (con número enlazado, título y estado) y el enlace **Gestionar**, que abre la pantalla de relaciones: la lista con **Quitar**, el formulario para relacionar con otro ticket por su número y el acceso a **Marcar como duplicado**, una pantalla de confirmación que explica que el ticket se cerrará con el motivo «Duplicado». El Solicitante no ve ni la tarjeta ni las pantallas; solo ve que su ticket se cerró como duplicado. La pestaña Relaciones del diseño sigue pendiente (hoy es una tarjeta).
- **Bloqueo de edición (`v0.4.0`, entrega 11).** Las pantallas de editar y de cambiar la prioridad avisan, bajo el encabezado, de que el ticket queda reservado mientras están abiertas. Si otra persona está editando, en su lugar se muestra una pantalla de solo lectura con un aviso azul («X está editando este ticket»), desde cuándo y hasta cuándo como máximo, los datos actuales y los botones «Volver a intentar» y «Volver al ticket». El detalle muestra ese mismo aviso al personal que podría editar. Si el bloqueo se pierde con la pantalla abierta, un aviso rojo explica que no podrá guardar y desactiva el botón de guardar.

**SLA en el listado y el detalle (`v0.5.0`, entrega 7; reglas en `docs/06`, RN-169).** Solo para el personal:

- **Listado:** columna «SLA» entre la prioridad y la categoría, con la insignia (sección 29: verde, ámbar, rojo, gris y neutro, siempre con su nombre y un icono) y debajo el tiempo laboral que queda («Quedan 30 min»), que se pasó («Excedido en 1 h») o «En pausa» / «Detenido». En móvil, la insignia en la tarjeta. El filtro «SLA» (Dentro de plazo, Próximo a vencer, Vencido, Pausado y Sin SLA) está junto a Estado y Prioridad, y «SLA más urgente» se suma a los órdenes. «Sin SLA» es una insignia neutra.
- **Detalle:** tarjeta «SLA» bajo el resumen, con la insignia, la barra de consumo, «5 h 30 min de 6 h (91 %)», cuándo vence (o «Detenido» / «En pausa»), la primera respuesta y, plegada, la lista de períodos con el motivo de cada cambio de prioridad.
- **Cambiar prioridad:** si el SLA está próximo a vencer o vencido, una alerta (ámbar o roja) advierte, antes de confirmar, que el tiempo consumido se conserva, que el incumplimiento no se borra y que se avisará a los Supervisores.
- El Solicitante no ve nada de esto, ni el filtro ni el orden.

---

## UI-005A — Resuelto pendiente de validación

Cuando un ticket entra en `Resuelto`, el Solicitante debe ver una acción clara:

```text
El equipo indicó que tu solicitud está resuelta.

¿Tu solicitud quedó resuelta?

[No, necesito más ayuda]
[Sí, está resuelto]
```

Confirmación:

```text
Resuelto
↓
Confirmación positiva
↓
Cerrado
```

Rechazo:

- solicita comentario;
- reabre el ticket;
- `Reabierto` no se convierte en estado estructural.

**Implementación (`v0.4.0`, entrega 9).** El aviso aparece solo para un solicitante vigente del ticket mientras está Resuelto, con la explicación de la solución a la vista, y reemplaza a los botones de cabecera para esas dos acciones. **Sí, está resuelto** abre una confirmación (comentario opcional) que cierra el ticket; **No, necesito más ayuda** abre una pantalla que exige explicar por qué y devuelve el ticket a En progreso. El motivo del rechazo se ve en el historial para el solicitante y para el personal. Un ticket cerrado ofrece **Reabrir ticket** al solicitante dentro del plazo y al personal siempre.

---

## UI-006 — Carga de trabajo

### Objetivo

Mostrar distribución actual del trabajo.

**«Sin actividad reciente» (`v0.8.0`, entrega 11, RN-184).** Con la marca encendida (`INACTIVE_TICKET_DAYS` mayor que 0), la pantalla suma:

- una quinta tarjeta, «Sin actividad reciente» («Ninguna acción del equipo en N días»);
- una columna «Sin actividad» en la tabla por técnico y en la de grupos.

Cada cifra enlaza con el listado filtrado (`sin_actividad=1`). Con la marca apagada no aparece nada de esto. El listado ofrece la misma casilla al personal, en «Más filtros».

No es un ranking de técnicos.

KPIs:

- Tickets activos asignados;
- Sin asignar;
- Críticos;
- SLA en riesgo.

Tabla por técnico:

```text
Técnico
Activos
En progreso
En espera
Críticos
SLA en riesgo
Distribución
Ver tickets
```

Las barras de distribución son comparativas, no representan capacidad máxima salvo que exista configuración explícita.

### Múltiples técnicos

Un ticket puede pertenecer a más de un técnico.

Por tanto:

> La suma de tickets por técnico puede ser superior al total de tickets únicos.

No debe interpretarse como error de cálculo.

### Sobrecarga

Si existe un parámetro configurado de carga elevada, puede mostrarse una advertencia visual.

La advertencia:

- no bloquea nuevas asignaciones;
- no convierte la pantalla en ranking;
- debe acompañarse de texto.

**Implementación (`v0.6.0`, entrega 6).** `/workload` para Técnico, Supervisor y Administrador: cuatro tarjetas enlazadas (activos, sin asignar, críticos, SLA en riesgo), tabla por técnico con barra de distribución por prioridad (comparativa y con texto equivalente), carga por grupo, filtros (grupo, prioridad, estado, técnico, búsqueda y orden), la nota de que la suma por técnico puede superar al total y la insignia «Carga alta» con texto. Cada número abre el listado que lo explica.

### Áreas secundarias

- Carga por grupo;
- Tickets sin asignar.

### Relación con Reasignación

```text
Carga de trabajo
→ analizar

Reasignación
→ modificar distribución
```

---

## UI-007 — Reasignación masiva

### Objetivo

Permitir al Supervisor/Administrador redistribuir múltiples tickets.

Debe incluir:

- selección de tickets;
- filtros;
- técnico/grupo actual;
- destino;
- resumen de la operación;
- confirmación previa.

No debe mezclarse con Carga de trabajo.

**Implementación (`v0.6.0`, entrega 9).** `/reassign` para el Supervisor y el Administrador, en tres pasos y sin modales: elegir (técnico de origen, sus tickets en trabajo con filtros por prioridad, estado y grupo, técnicos de destino con su carga actual como dato informativo, y el motivo), revisar (el reparto ticket por ticket y cuántos tickets recibe cada técnico, sin cambiar nada) y confirmar (resultado con lo reasignado y lo omitido). Con varios destinos los tickets se reparten por turnos. La carga de trabajo enlaza con esta pantalla, pero siguen siendo dos: una analiza, la otra modifica.
---

## UI-008 — Centro de notificaciones

### Objetivo

Consultar avisos generados por eventos del sistema.

Patrón:

- no leído: punto azul + fondo azul suave;
- leído: fondo normal.

Debe permitir:

- abrir la entidad relacionada;
- marcar como leído;
- filtrar cuando corresponda.

MVP prioriza notificaciones internas.

**Implementación (`v0.5.0`, entrega 5).** `GET /notifications`, para los cuatro roles, con el layout principal y la opción **Notificaciones** del menú (icono de campana, también marcada en sus pantallas):

- **Cabecera** con el botón «Marcar todas como leídas», que solo aparece si hay alguna sin leer.
- **Pestañas «Todas» y «No leídas»**, cada una con su contador, y una lista de 20 por página, de la más reciente a la más antigua, con paginación «Anterior / Siguiente».
- **Cada notificación** muestra su icono y el nombre del evento, la fecha en hora local, el título, el mensaje y el ticket asociado. Si tiene ticket, el título es el botón que la marca como leída y abre el ticket; las no leídas ofrecen además «Marcar como leída». Un aviso general es solo texto.
- **Estados vacíos** distintos para «Todas» («Todavía no tienes notificaciones…») y «No leídas» («No tienes notificaciones sin leer.»).
- **La campana** de la barra superior (desde cualquier pantalla con el layout principal) lleva al centro y muestra el número de no leídas, «99+» a partir de 100 y nada si no hay. No hay desplegable: un enlace con contador es más simple, accesible y no necesita JavaScript.
- Marcar y abrir son formularios POST con CSRF que conservan la pestaña y la página, y todo funciona sin JavaScript (el script solo actualiza el contador cada 30 segundos).

La configuración de notificaciones (UI-024) y sus eventos y destinatarios no forman parte de esta entrega.

---

## UI-009 — Base de conocimiento

**En los tickets (`v0.7.0`, entrega 7).** El detalle muestra la tarjeta *Base de conocimiento* (el personal, siempre, con «Gestionar»; el Solicitante, solo si hay artículos que puede leer). La pantalla del ticket busca artículos publicados, los vincula, los desvincula con confirmación y ofrece crear uno desde la resolución. Al crear un ticket, si hay otros parecidos se muestran en un aviso sobre el formulario, con enlaces que abren aparte y el botón «Crear de todos modos».

**Implementada (`v0.7.0`, entrega 6)** en `/knowledge`: buscador, categorías (las del catálogo de tickets que tengan artículos legibles, con su número), destacados, recientes, resultados paginados y «Crear ticket». La gestión del personal está en `/knowledge/manage`.

### Objetivo

Permitir autoservicio antes de crear una solicitud.

Flujo:

```text
Buscar
↓
Explorar categorías
↓
Encontrar artículo
↓
Leer solución
↓
Crear ticket si aún se necesita ayuda
```

### Solicitante

Header:

```text
Base de conocimiento
Encuentra guías y soluciones para resolver problemas frecuentes.
```

Buscador:

```text
Buscar artículos, soluciones o palabras clave...
```

Categorías ejemplo:

- Accesos;
- Correo;
- Hardware;
- Software;
- Redes;
- Aplicaciones.

Áreas:

- Explorar por categoría;
- Artículos destacados;
- Artículos recientes;
- CTA Crear ticket.

No mostrar:

- borradores;
- notas internas;
- métricas editoriales;
- valoraciones;
- favoritos;
- editor.

---

## UI-010 — Detalle de artículo

**Implementada** en `/knowledge/<id>`, con columna de lectura de unos 76 caracteres. El Solicitante ve título, categoría, fecha de publicación, texto y relacionados; el personal ve además autor y estado, y las acciones que le corresponden.

Debe contener:

- breadcrumb;
- título;
- categoría;
- contenido;
- fecha o metadata autorizada;
- artículos relacionados;
- acción para volver a Base de conocimiento.

El ancho de lectura debe ser controlado y no utilizar toda la pantalla.

---

## UI-011 — Editor de artículo

**Implementada** en `/knowledge/new` y `/knowledge/<id>/edit`. Guardar es la acción principal (también al pulsar Enter); «Publicar» aparece a quien puede. Publicar, retirar, destacar y desactivar tienen además su propia pantalla de confirmación desde el detalle. Ante un conflicto se conserva lo escrito.

Acceso según permisos.

Decisión de diseño adoptada:

- Técnico: puede crear/editar borradores autorizados;
- Supervisor: puede crear, editar y publicar;
- Administrador: gestión completa, incluida desactivación.

Debe incluir:

- título;
- contenido;
- categoría;
- visibilidad;
- estado editorial (Borrador o Publicado, Público o Privado y Destacado; un artículo nuevo es un borrador);
- acciones Guardar / Publicar según permiso.

---

## UI-012 — Reportes

### Objetivo

Analizar comportamiento y rendimiento de soporte.

Filtros:

- Periodo;
- Grupo;
- Técnico;
- Categoría;
- Prioridad.

Periodo ejemplo:

```text
Últimos 30 días
```

KPIs:

- Tickets creados;
- Tickets resueltos;
- Tiempo medio de resolución;
- Fuera de SLA.

Gráficos:

1. Tickets por estado — barras verticales.
2. Tickets por categoría — barras horizontales.
3. Tiempo medio de resolución — línea.
4. Tickets por prioridad — barras.

Tabla:

```text
Técnico
Gestionados
Resueltos
En curso
Prom. resolución
Fuera SLA
```

La pantalla:

- no debe emitir rankings de empleados;
- no debe mostrar medallas;
- no debe calificar automáticamente a una persona como mejor o peor.

Los gráficos son complementarios y deben disponer de equivalentes accesibles o información textual.

**Implementación (`v0.8.0`, entregas 5 y 6).** `/reports`, opción **Reportes** del menú del personal.

- **Filtros:** período (últimos 7, 30, 90 días, último año o fechas a elección, como mucho un año), grupo, técnico, categoría y prioridad. Un Técnico solo puede elegirse a sí mismo.
- **Cuatro tarjetas:** creados, resueltos, tiempo medio de resolución con su mediana y fuera de SLA (solo con el SLA encendido). Cada una dice en palabras cuánto cambió respecto del período anterior de la misma duración, sin flechas de color que juzguen si es bueno o malo.
- **Gráficos.** Los estados son columnas, y las categorías y las prioridades, barras horizontales: son HTML, con el nombre y la cifra como texto. Usan los colores de las insignias de estado y prioridad. La evolución semanal es un SVG con la media y la mediana (en línea discontinua) y su tabla en «Ver como tabla».
- **Tabla por técnico:** gestionados, en trabajo, resueltos, tiempo medio, mediana y fuera de SLA, por apellido, más «Sin asignar». Un Técnico ve solo su fila.
- **Cada cifra con tickets enlaza con su listado** y lleva un `aria-label` que dice qué cuenta.
- **Exportar** (entrega 7): en lugar del menú desplegable del mockup, dos botones, **CSV** y **Excel**. Son enlaces normales, sin JavaScript, y los tienen también el listado de tickets y la auditoría. Se omitieron los mini gráficos de las tarjetas: la evolución ya está en el gráfico semanal.

---

## UI-013 — Mi cuenta

Debe permitir:

- visualizar datos básicos;
- editar campos autorizados;
- cambiar la contraseña propia, indicando la actual;
- cerrar sesión.

**Cambio obligatorio de contraseña.** Cuando el usuario tiene una contraseña temporal, tras iniciar sesión es dirigido a esta pantalla en modo de cambio obligatorio: solo muestra el formulario de cambio de contraseña y la opción de cerrar sesión, sin sidebar ni navegación. El acceso al resto del sistema se bloquea también en backend.

Preparación futura:

- fotografía de perfil opcional.

No debe exponer permisos administrativos innecesarios.

**Implementación (`v0.2.0`):**

- `/account` usa el layout principal y está disponible para todos los roles. Se enlaza desde la opción "Mi cuenta" de la sidebar y desde el menú del avatar.
- Tarjeta **Mis datos**: nombre, usuario, correo y rol, con el aviso de que los gestiona un Administrador.
- Tarjeta **Información de contacto**: teléfono, cargo y departamento o área, editables. Muestra un aviso de éxito al guardar y otro informativo si no hubo cambios.
- Tarjeta **Seguridad**: enlace al cambio de contraseña.
- Tarjeta **Actividad reciente de tu cuenta** (`v0.8.0`): los últimos diez eventos de acceso de la propia cuenta (fecha, qué pasó y desde qué IP), con los intentos fallidos marcados con una insignia «Fallido» y el consejo de cambiar la contraseña y avisar al Administrador si alguno no se reconoce. Cada persona ve solo los suyos (RN-178).
- El cambio de contraseña en modo normal (`/account/password`) usa el layout principal con el botón "Volver a Mi cuenta". En modo obligatorio sigue siendo una pantalla aislada, sin navegación y con la opción de cerrar sesión.
- La fotografía de perfil queda como preparación futura.

---

## UI-014 — Administración

### Objetivo

Actuar como hub de configuración.

Secciones:

### Personas y organización

- Usuarios;
- Grupos.

### Configuración de tickets

- Categorías;
- Prioridades;
- Ubicaciones;
- Motivos de espera;
- Estados y transiciones;
- Comentarios y edición (`v0.7.0`).

### Operación y políticas

- SLA;
- Cierre y reapertura;
- Notificaciones;
- Archivos;
- Carga y planificador (`v0.7.0`);
- Retención.

### Sistema y seguridad

- Seguridad y sesión (`v0.7.0`);
- Auditoría;
- Respaldos;
- Estado del sistema.

Cada card:

- icono;
- título;
- descripción;
- metadata opcional;
- navegación completa desde la card.

**Implementación (`v0.2.0` a `v0.8.0`):** el hub muestra las cuatro secciones con todas sus tarjetas (definidas en `admin/hub.py`). En `v0.2.0` solo "Usuarios" estaba implementada; las demás se mostraban atenuadas con la etiqueta "Próximamente" y sin enlace, para reflejar el diseño sin presentar como disponible algo que todavía no existía. Cada sección se activó indicando su ruta en `admin/hub.py`, y desde `v0.8.0` todas las tarjetas existen y enlazan con su pantalla: hoy no se muestra ninguna «Próximamente».

La pantalla no debe convertirse en un formulario gigante.

---

## UI-015 — Gestión de usuarios

Debe permitir:

- buscar;
- filtrar;
- consultar estado;
- consultar rol;
- crear usuario;
- editar;
- activar/desactivar según permisos.

Patrón de tabla reutiliza UI-003.

**Implementación inicial (`v0.2.0`):**

- Columnas: nombre, usuario, correo, rol y estado (con una marca "Cambio de contraseña pendiente").
- Búsqueda por nombre, apellido, usuario o correo; filtros por rol y estado; orden por apellido y nombre.
- Paginación de 20 usuarios por página en la base de datos; los enlaces conservan la búsqueda y los filtros.
- Estado vacío ("No se encontraron usuarios con esos criterios.") y contador de resultados.
- El nombre de cada usuario enlaza con su pantalla de detalle, desde donde se administra la cuenta.

---

## UI-016 — Crear / editar usuario

Formulario administrativo con ancho controlado.

Debe reutilizar:

- labels superiores;
- errores inline;
- select de rol;
- estado;
- grupos cuando aplique;
- contraseña temporal al crear: campo para escribirla o botón "Generar", con indicación de la longitud mínima configurada (12 caracteres por defecto). Una contraseña generada se muestra una sola vez, con aviso de que no podrá consultarse después;
- acción "Restablecer contraseña" al editar, con confirmación explícita y el mismo mecanismo de contraseña temporal;
- botones Descartar / Guardar.

**Implementación inicial de la creación (`v0.2.0`):**

- Campos: nombre, apellido, usuario, correo, teléfono, cargo, departamento o área, rol y contraseña temporal. Nombre, apellido, usuario, correo y rol son obligatorios.
- Contraseña temporal: opción "Generar automáticamente" (por defecto) o "Escribirla yo", con botón mostrar u ocultar. Con JavaScript el campo manual solo se ve al elegir esa opción; sin JavaScript funciona igualmente y el servidor valida según el modo.
- Al crear, se muestra una pantalla de resultado con el resumen del usuario. Si la contraseña fue generada, aparece una sola vez con el aviso de que no podrá consultarse después; la respuesta no se guarda en caché.
- Los errores se muestran junto a cada campo y el formulario conserva lo escrito, salvo las contraseñas.
- Los campos de grupos se incorporan con los grupos.

**Administración de usuarios existentes (`v0.2.0`):**

- **Detalle** (`/users/<id>`): datos de la cuenta, rol, estado y las acciones disponibles, cada una en su propia pantalla. En la propia cuenta del Administrador se omiten las acciones que no puede ejecutar sobre sí mismo y se muestra el motivo.
- **Editar datos:** nombre, apellido, correo, teléfono, cargo y departamento o área. El usuario se muestra como texto fijo con el aviso de que no se puede cambiar.
- **Cambiar rol:** selector con el rol actual preseleccionado, aviso de que se cierran las sesiones del usuario y motivo opcional.
- **Desactivar y reactivar:** pantalla de confirmación con el efecto de la acción y motivo opcional. El botón de desactivar usa el color de peligro (rojo), reservado a las acciones destructivas.
- **Restablecer contraseña:** mismo selector de contraseña temporal que el alta (generada o escrita), con aviso de sus efectos. La contraseña generada se muestra una sola vez.
- Cuando una regla impide la acción (por ejemplo, cambiar el propio rol), se vuelve al detalle con un mensaje de error.

---

## UI-017 — Grupos

Debe permitir:

- listar grupos;
- crear;
- editar;
- consultar miembros;
- activar/desactivar según reglas;
- consultar y, el Administrador, designar a los supervisores responsables (puede haber varios);
- gestionar membresías: el Administrador en cualquier grupo y el Supervisor solo en los grupos de los que es responsable.

Crear, desactivar y configurar grupos es exclusivo del Administrador.

No asumir un único grupo por Técnico.

**Implementación (`v0.4.0`, entrega 4)** — reglas en `docs/06` (RN-146):

- **Acceso.** La matriz de la sección 6 se corrige: "Grupos" es del Administrador y, **condicionado a sus grupos (C)**, del Supervisor, que lo necesita para gestionar las membresías que RN-146 le asigna. El Técnico y el Solicitante no lo ven.
- **Navegación.** El Supervisor tiene la opción **Grupos** en su menú lateral (`/groups`). El Administrador llega desde la tarjeta **Grupos** del hub de Administración, con la ruta de navegación "Administración / Grupos".
- **Listado** (`/groups`): tabla con nombre, descripción, número de técnicos, responsables y estado, con filtro Todos / Activos / Inactivos. El Administrador ve todos y el botón **Nuevo grupo**; el Supervisor ve solo los suyos (y, si no tiene ninguno, un aviso).
- **Detalle** (`/groups/<id>`): cabecera con el estado y, solo para el Administrador, **Editar** y **Desactivar** o **Reactivar**. Dos tarjetas: **Supervisores responsables** (el Administrador designa y retira; un grupo sin responsable lo indica) y **Técnicos** (con su cantidad; el Administrador y el Supervisor responsable agregan desde un selector y retiran). Un grupo desactivado muestra un aviso y no ofrece cambiar ni a sus técnicos ni a sus responsables.
- **Pantallas separadas** (no modales; desde `v0.9.0`, con JavaScript las confirmaciones se abren en un modal sobre esa misma pantalla, sección 22.1), como el resto de acciones: alta y edición con nombre y descripción; confirmación con motivo opcional para desactivar, reactivar y retirar a un técnico o a un responsable. Agregar y designar se resuelven con un formulario de una línea en el propio detalle.

---

## UI-018 — Categorías

Debe permitir:

- listar;
- crear;
- editar;
- activar/desactivar;
- configurar relación propuesta con grupo cuando corresponda.

El Solicitante no está obligado a conocer grupos internos.

**Implementación inicial (`v0.3.0`):**

- Ruta `/admin/categories`, con la ruta de navegación "Administración / Categorías". La tabla muestra nombre, descripción, orden y estado, con un filtro Todos / Activos / Inactivos (sin paginación: es un catálogo corto) y el botón "Nueva categoría".
- Cada fila ofrece "Editar" y "Desactivar" o "Reactivar". La categoría de respaldo `Sin clasificar` muestra una insignia "Protegida" en lugar de "Desactivar".
- El formulario pide nombre (obligatorio), descripción y orden (opcionales); las categorías con número menor aparecen primero y las que no tienen número van al final. Los errores se muestran junto a cada campo y el formulario conserva lo escrito.
- Desactivar y reactivar usan una pantalla de confirmación con el efecto de la acción y un motivo opcional; el botón de desactivar usa el color de peligro (rojo).
- La relación con grupos se incorporará cuando existan los grupos.

---

## UI-019 — Prioridades

Debe contemplar exactamente:

- Baja;
- Media;
- Alta;
- Crítica.

Si la configuración permite parámetros, estos no deben alterar la semántica visual oficial sin revisión del Design System.

**Implementación inicial (`v0.3.0`):**

- Ruta `/admin/priorities`. La tabla muestra nombre, nivel, tono (la insignia de la prioridad, como en el resto de la aplicación), descripción y estado. No hay botón de alta: son exactamente cuatro.
- El formulario solo edita el nombre y la descripción. El nivel y el tono se muestran como texto fijo, con la indicación de que no se pueden cambiar porque forman parte de la semántica visual.
- Siempre debe quedar al menos una prioridad activa: la última muestra la insignia "Protegida" en lugar de "Desactivar".
- Los parámetros de SLA asociados a cada prioridad llegan con el SLA (`v0.5.0`).

---

## UI-020 — Ubicaciones

Debe permitir administrar ubicaciones disponibles para formularios y tickets.

La obligatoriedad del campo depende de configuración.

**Implementación inicial (`v0.3.0`):**

- Ruta `/admin/locations`, con la misma estructura que las categorías: tabla (nombre, tipo, descripción y estado), filtro por estado y acciones por fila.
- El formulario pide nombre (obligatorio), tipo y descripción (opcionales). El tipo es un selector con las opciones Sucursal, Oficina, Edificio, Piso, Área, Instalación y Otra, además de "Sin especificar".
- El nombre no puede repetirse (sin distinguir mayúsculas); si dos edificios tienen un "Piso 2", se nombran, por ejemplo, "Edificio A - Piso 2".
- La obligatoriedad de la ubicación al crear un ticket (RF-019) se configura en Administración, «Creación de tickets» (`v0.7.0`, RN-177): con ella activa, el formulario pide «Selecciona una ubicación» en lugar de ofrecer «Sin ubicación».

**Motivos de espera (`v0.4.0`):** pantalla complementaria sin código UI propio en este documento. Ruta `/admin/wait-reasons`, con la misma estructura que las categorías: tabla (nombre, descripción, texto libre, orden y estado), filtro por estado y acciones por fila. El formulario pide nombre (obligatorio), descripción y orden (opcionales) y la casilla "Permite añadir un texto libre" para la opción genérica "Otro motivo". Ningún motivo está protegido: el motivo de espera es opcional (RN-49). Estos motivos se ofrecen al poner un ticket en espera (`v0.4.0`, entrega 3).

---

## UI-021 — Estados y transiciones

Debe reflejar exactamente:

```text
Nuevo
Asignado
En progreso
En espera
Resuelto
Cerrado
```

Debe permitir consultar/configurar transiciones autorizadas cuando corresponda.

No agregar `Reabierto` como séptimo estado.

**Implementación (`v0.4.0`, entrega 12)** — reglas en `docs/06` (RN-164), exclusiva del Administrador:

- Ruta `/admin/states`, enlazada desde la tarjeta «Estados y transiciones» del hub, con dos tarjetas: **Estados** y **Transiciones**. «Administración» sigue marcada en el menú.
- **Estados:** tabla con el orden, la etiqueta del estado (con su código interno debajo), la descripción, cuántos tickets hay en él y el botón «Editar». Los seis aparecen siempre, sin botón de alta ni de baja. La etiqueta usa el mismo componente que el resto de la aplicación y la descripción se ve como ayuda al pasar el cursor.
- **Editar estado** (`/admin/states/<id>/edit`): solo el nombre visible (obligatorio, hasta 50 caracteres) y la descripción (opcional, hasta 300, con contador). Avisa de que el código no cambia y de que el historial conserva el nombre que el estado tenía en su momento. Desde `v0.9.0` también elige el **tono**: cada opción muestra la insignia del estado en ese tono, y las que ya usa otro estado se ven deshabilitadas con su nombre («en uso por «Cerrado»»); el rojo no se ofrece. El orden no se edita: es el del ciclo de vida, y la pantalla lo dice.
- **Transiciones:** un bloque por estado de origen, en el orden del flujo, con una fila por transición: estado de destino, acción (con su nombre neutro, por ejemplo «Confirmar la solución»), **quién la ejecuta** (los roles salen del catálogo de acciones; las automáticas explican cuándo ocurren) y si está habilitada o no, más quién y cuándo la modificó por última vez si se cambió.
- **Acciones por fila:** «Deshabilitar» (rojo, porque deja de ofrecer una acción) o «Habilitar». Las transiciones que no pueden deshabilitarse muestran la etiqueta **Protegida** con un candado; la razón va como ayuda al pasar el cursor y también en texto para lectores de pantalla. Los casos son dos: las esenciales para el flujo y las que dejarían algún estado sin entrada o sin salida.
- **Confirmación** (`/admin/transitions/<id>/deactivate` y `/activate`): pantalla propia, no un modal (desde `v0.9.0`, con JavaScript se abre en un modal sobre esa misma pantalla, sección 22.1), que explica el efecto con los nombres actuales de los estados («La acción … dejará de ofrecerse a los tickets que estén en …») y pide un motivo opcional que queda en la auditoría. Si una regla lo impide, se avisa y se vuelve a la lista; la regla se comprueba también al abrir la confirmación, para no ofrecer algo que no se puede hacer.
- Los textos de la pantalla no escriben a mano ningún nombre de estado: siempre usan el vigente.

---

## UI-022 — Configuración de SLA

### Header

```text
Administración / SLA

Configuración de SLA
Define los objetivos de atención y resolución según la prioridad del ticket.
```

### Estado general

```text
Aplicar SLA a los tickets [ON/OFF]
```

### Objetivos por prioridad

Tabla:

```text
Prioridad
Primera respuesta
Resolución
Umbral de aviso
```

La primera respuesta es opcional.

Debe poder representar:

```text
Sin objetivo
```

Ejemplos demostrativos:

| Prioridad | Primera respuesta | Resolución | Umbral |
|---|---:|---:|---:|
| Baja | 8 h | 24 h | 80 % |
| Media | 4 h | 12 h | 80 % |
| Alta | 2 h | 6 h | 75 % |
| Crítica | 30 min | 4 h | 75 % |

Estos valores son ejemplos visuales, no constantes obligatorias del sistema.

**Cómo es la tabla (implementada en `v0.5.0`, entrega 3; reglas en `docs/06`, RN-165).** Es una tarjeta de la propia pantalla «SLA» con una fila por prioridad, de menor a mayor nivel, y las columnas *Prioridad*, *Primera respuesta*, *Resolución*, *Umbral de aviso*, *Pausa en «En espera»* (con el nombre vigente del estado, que el Administrador puede renombrar), *Estado* y las acciones. Una primera respuesta o un umbral sin definir se muestran como «Sin objetivo» y «Sin aviso»; una prioridad sin política, como «Sin definir» con el botón **Definir**; y una política desactivada, atenuada con el botón **Reactivar**.

- **Cada acción tiene su pantalla, sin modales** (como el resto del área de administración; desde `v0.9.0`, con JavaScript las confirmaciones se abren en un modal sobre esa misma pantalla, sección 22.1): `/admin/sla/priorities/<id>/edit` define o edita los objetivos, y `/deactivate` y `/activate` piden una confirmación con motivo opcional. Todas son del Administrador.
- **Las duraciones son un texto**: «30 min», «4 h» o «1 h 30 min». Son horas laborales, así que no hay días (su duración depende del calendario) ni decimales, y un número suelto se rechaza porque no dice si son minutos u horas. Todos los errores se señalan a la vez junto a su campo y el formulario conserva lo escrito.
- **La pausa en espera es por política**, como en el modelo (`docs/09`, 20.2): una casilla en el formulario de cada prioridad en lugar del único interruptor del diseño inicial, que permite pausar el reloj en unas prioridades y en otras no.
- **El umbral de aviso** es opcional (1 a 100 %) y se propone en 80 % al definir una política nueva.
- **Si otra persona cambió la política mientras la pantalla estaba abierta**, no se guarda nada: se avisa y se vuelve al formulario con lo vigente (como con el calendario).
- **Interruptor general (`v0.7.0`, entrega 3).** La pantalla «SLA» empieza con la tarjeta *Aplicar SLA a los tickets* (estado, qué implica y un botón que abre la confirmación con motivo opcional, `/admin/sla/activate` y `/deactivate`). Apagado, ninguna pantalla muestra SLA. Los avisos configurables de «Alertas y comportamiento» se tratan con la configuración de notificaciones (UI-024).

### Calendario laboral

Debe existir acceso a configuración de:

- días;
- horarios;
- feriados;
- calendario utilizado por SLA.

Resumen:

```text
Calendario laboral
Lunes a viernes · Configurado

[Configurar calendario]
```

Mientras el Administrador no haya guardado ningún calendario, el resumen lo indica y el sistema usa el calendario por defecto (lunes a viernes de 09:00 a 18:00, sin feriados; `docs/09`, sección 40.8):

```text
Calendario laboral
Lunes a viernes · Por defecto (sin configurar)

[Configurar calendario]
```

La pantalla «Configurar calendario» se implementó en `v0.5.0` (entrega 2), junto al SLA, y es exclusiva del Administrador (RF-077 y RF-079). Muestra los días laborales con su franja de inicio y fin, la lista de feriados (fecha y nombre), la zona horaria y la versión vigente. Guardar crea una versión nueva y no altera las que ya usan períodos de SLA calculados (`docs/09`, sección 21). Se enlaza desde la tarjeta «SLA» del hub de administración.

**Cómo es la pantalla (implementada).**

- **«SLA»** (`/admin/sla`) es la pantalla de configuración del SLA. Muestra primero los objetivos por prioridad (ver arriba) y después el calendario laboral: el estado («Configurado · versión N» o «Por defecto (sin configurar)»), el horario resumido por días seguidos que comparten horas, la zona horaria, el número de feriados con los próximos cinco, quién y cuándo lo guardó, y la tabla de versiones (la vigente y las anteriores).
- **«Configurar calendario»** (`/admin/sla/calendar`) es un solo formulario con la zona horaria, el horario de cada día, los feriados y un motivo opcional. Funciona sin JavaScript y, como las demás pantallas de acción, no usa modales.
- **El horario de cada día es un texto**: `09:00-18:00`, o `09:00-13:00, 14:00-18:00` si hay una pausa de almuerzo; vacío significa que ese día no se trabaja. La hora de fin no se incluye (a las 18:00 ya no se trabaja). Un texto es más compacto que filas dinámicas y admite varias franjas por día, que es lo que permite el modelo (`docs/09`, 21.3).
- **Los feriados son otro texto, uno por línea**: `25-12-2026 Navidad` (también se acepta año-mes-día). Como cada guardado crea una versión, conviene poder pegar la lista del año de una vez. Cada línea con problemas se señala con su número.
- **La zona horaria** se escribe con ayuda de una lista de las zonas válidas y se rellena, la primera vez, con la de la aplicación (`APP_TIMEZONE`).
- **Los errores se señalan junto a su campo** y el formulario conserva lo escrito. Todos se informan a la vez.
- **Si otra persona guardó mientras la pantalla estaba abierta**, no se guarda nada: se avisa y se vuelve al formulario con lo vigente (lo escrito se pierde a propósito, como con la edición de un ticket). Guardar sin cambios tampoco crea una versión.

### Alertas y comportamiento

```text
[ON] Generar alerta de SLA próximo a vencer
[ON] Generar alerta al vencer el SLA
[ON] Generar aviso de escalamiento
[ON] Pausar SLA mientras el ticket esté En espera
```

La pausa en espera ya se configura por prioridad (ver «Objetivos por prioridad»). Los otros tres avisos se configurarán con `v0.7.0`.

### Ayuda semántica

```text
✓ Dentro de SLA
! Próximo a vencer
! Vencido
Ⅱ Pausado
```

El SLA es informativo y no impide continuar trabajando.

---

## UI-023 — Cierre y reapertura

**Implementada (`v0.7.0`, entrega 3)** en `/admin/settings/cierre`, con el mismo patrón que las demás pantallas de configuración (*Seguridad y sesión*, *Archivos*, *Comentarios y edición*, *Carga y planificador*): un formulario con todos los campos del grupo, la ayuda y el rango de cada uno, errores junto al campo, la marca «Valor propio» con el valor inicial y «Restablecer», y un motivo opcional. Confirmación del Solicitante: la validación ya es parte del flujo y no se configura.

Debe configurar:

- confirmación del Solicitante;
- reapertura;
- cierre automático;
- periodo configurable en horas/días cuando corresponda.

No duplicar configuración de SLA.

---

## UI-024 — Configuración de notificaciones

**Implementada (`v0.7.0`, entrega 4)** en `/admin/notifications`: una tabla con un evento por fila y una columna por destinatario (Solicitantes, Técnicos asignados, Supervisores y, desde `v1.2.0`, Administradores). Cada casilla explica cuándo ocurre el aviso; una pareja que no existe se muestra como «—» y las obligatorias aparecen marcadas y deshabilitadas con el motivo. Un motivo opcional y «Guardar cambios». Las casillas llevan un texto para lectores de pantalla con el evento y el destinatario, y la tabla se desplaza en pantallas angostas.

Debe permitir configurar eventos internos.

MVP:

- notificaciones internas.

No asumir obligatoriamente:

- SMS;
- push externo;
- email externo.

---

## UI-025 — Configuración de archivos

**Implementada (`v0.7.0`, entrega 3)** en `/admin/settings/archivos`: el tamaño máximo por archivo (en KB) y los archivos activos por ticket. Los tipos permitidos se muestran pero no se editan: son la lista blanca de seguridad.

Debe permitir definir:

- tipos permitidos;
- tamaño máximo;
- límites aplicables;
- políticas necesarias.

Evitar hardcodear en diseño un valor que todavía sea configurable.

---

## UI-026 — Retención

Debe permitir administrar políticas de conservación de información según reglas definidas.

**Implementación (`v0.8.0`, entrega 10).** Es la pantalla de configuración `/admin/settings/retencion`, desde la tarjeta **Retención** del hub, solo para el Administrador. Usa la misma plantilla que las demás pantallas de configuración.

- **Arriba, «Qué pasaría hoy»:** una tabla con cada política, su estado («Activa» o «Apagada»), su plazo y cuántos elementos se eliminarían hoy con ese plazo, esté encendida o no. Debajo, lo que se conserva siempre: tickets, historial y auditoría, y los logs con su rotación.
- **Debajo, el formulario:** para cada política, su interruptor y su plazo, con el rango junto al campo, más el motivo opcional para la auditoría.

---

## UI-027 — Auditoría

Debe permitir consultar eventos relevantes:

- cambios de estado;
- asignaciones;
- modificaciones;
- notas;
- acciones administrativas;
- eventos de seguridad autorizados.

Patrón recomendado:

- tabla;
- filtros;
- fecha;
- usuario;
- entidad;
- acción.

**Implementación (`v0.8.0`, entrega 4):**

- `/admin/audit`, solo el Administrador, desde la tarjeta **Auditoría** del hub.
- Tres pestañas: **Administrativa**, **Accesos** y **Tickets** (todos los eventos de todos los tickets, los internos marcados «Interno»).
- Filtros en una tarjeta, según la pestaña: desde y hasta (días locales), quién, qué pasó, sobre qué y su número, resultado, IP o número de ticket. «Limpiar» los quita.
- Tabla con la fecha, quién (o «Sistema»), qué pasó y sobre qué. El resultado va con insignia «Correcto» o «Fallido». El detalle (antes y después, motivo, IP y navegador) se despliega en la propia fila, sin JavaScript.
- 50 por página con la paginación numerada, que conserva los filtros. Estado vacío: «No hay registros con esos criterios».

---

## UI-028 — Respaldos y restauración

Debe permitir:

- crear respaldo manual;
- consultar respaldos;
- restaurar cuando corresponda;
- mostrar advertencias de alto impacto.

La restauración requiere confirmación explícita.

La arquitectura de respaldo contempla base de datos, archivos y manifest cuando corresponda.

**Implementación (`v0.8.0`, entrega 9).** La pantalla es `/admin/backups`, solo para el Administrador, desde la tarjeta **Respaldos** del hub. Es **de solo lectura**: crear y restaurar se hace con comandos en el servidor (RN-181 y RN-182), porque una restauración no puede ocurrir mientras la propia aplicación atiende peticiones. Muestra:

- la tabla de respaldos: fecha (y hace cuánto), archivo, tamaño, contenido, firma («De esta instalación» o el motivo, en ámbar) y migraciones («Al día» o «Anterior al código»);
- los restos de operaciones interrumpidas;
- las últimas diez creaciones y restauraciones de la auditoría, con su resultado y su error si fallaron;
- una tarjeta con los tres comandos. La restauración lleva una alerta roja de alto impacto: reemplaza la base y los adjuntos, se pierde lo posterior y hay que detener antes WorkDesk y el planificador.

---

## UI-029 — Estado del sistema

Debe mostrar estado operativo de componentes relevantes.

Ejemplo:

```text
● Operativo
```

El verde solo complementa el texto.

**Implementación (`v0.8.0`, entrega 9).** `/admin/system`, solo para el Administrador, desde la tarjeta **Estado del sistema** del hub.

- Arriba va el estado general: el peor de todos, con su punto de color y el texto «Operativo», «Requiere atención» o «Con fallos».
- Debajo, una tarjeta por pieza: aplicación, base de datos, migraciones, planificador, almacenamiento, respaldos y errores. Cada tarjeta lleva un borde izquierdo del color de su estado, el mismo texto, una frase y sus datos en una lista de definición.
- Los colores son tokens `--wd-success`, `--wd-warning` y `--wd-danger` (`static/css/system.css`), y siempre acompañan al texto.
- Se comprueba al abrir la página; no se actualiza sola.

---

# 36. Diseño responsive específico: Detalle Solicitante Mobile

El mockup mobile utiliza el mismo ticket de la vista desktop:

```text
#196 — Problema con correo
Estado: Resuelto
Prioridad: Media
```

Orden recomendado:

```text
Topbar mobile
↓
Volver a Mis tickets
↓
Título / estado / prioridad
↓
Validación pendiente
↓
Resumen
↓
Descripción
↓
Tabs
↓
Actividad
↓
Agregar comentario
```

Topbar:

```text
☰ WorkDesk   🔔 HS
```

La sidebar se abre como offcanvas.

### Validación

Botones verticales:

```text
[Sí, está resuelto]
[No, necesito más ayuda]
```

La acción primaria aparece primero.

---

# 37. Reglas de consistencia de datos en mockups

Los nombres, cantidades, tiempos y métricas utilizados en los mockups son datos ficticios para demostrar la interfaz.

No representan constantes de negocio.

Ejemplos:

- número de usuarios;
- número de categorías;
- número de tickets;
- tiempos SLA;
- cantidades de artículos;
- métricas de reportes.

Las reglas definitivas deben obtenerse de configuración o de la base de datos.

Los IDs ficticios reutilizados entre pantallas deben mantener consistencia narrativa cuando representen el mismo ticket.

---

# 38. Wireframes

Los wireframes constituyen la referencia estructural de media fidelidad.

Ubicación:

```text
docs/assets/wireframes/
```

Archivos:

```text
wf_01_login.png
wf_02_dashboard_solicitante.png
wf_03_dashboard_operacional.png
wf_04_listado_tickets.png
wf_05_crear_ticket.png
wf_06_detalle_ticket_solicitante.png
wf_07_detalle_ticket_tecnico.png
wf_08_administracion.png
```

---

## 38.1. Login

![Wireframe - Login](assets/wireframes/wf_01_login.png)

---

## 38.2. Dashboard Solicitante

![Wireframe - Dashboard Solicitante](assets/wireframes/wf_02_dashboard_solicitante.png)

---

## 38.3. Dashboard operacional

![Wireframe - Dashboard operacional](assets/wireframes/wf_03_dashboard_operacional.png)

---

## 38.4. Listado de tickets

![Wireframe - Listado de tickets](assets/wireframes/wf_04_listado_tickets.png)

---

## 38.5. Crear ticket

![Wireframe - Crear ticket](assets/wireframes/wf_05_crear_ticket.png)

---

## 38.6. Detalle Solicitante

![Wireframe - Detalle ticket Solicitante](assets/wireframes/wf_06_detalle_ticket_solicitante.png)

---

## 38.7. Detalle Técnico / Supervisor

![Wireframe - Detalle ticket Técnico](assets/wireframes/wf_07_detalle_ticket_tecnico.png)

---

## 38.8. Administración

![Wireframe - Administración](assets/wireframes/wf_08_administracion.png)

---

# 39. Mockups

Los mockups representan la referencia visual de alta fidelidad.

Ubicación:

```text
docs/assets/mockups/
```

El mockup maestro que establece el lenguaje visual general es:

```text
mockup_03_dashboard_operacional.png
```

Las restantes vistas reutilizan el mismo Design System.

---

## 39.1. Login

![Mockup - Login](assets/mockups/mockup_01_login.png)

---

## 39.2. Dashboard Solicitante

![Mockup - Dashboard Solicitante](assets/mockups/mockup_02_dashboard_solicitante.png)

---

## 39.3. Dashboard Técnico / Supervisor

![Mockup - Dashboard operacional](assets/mockups/mockup_03_dashboard_operacional.png)

---

## 39.4. Listado de tickets

![Mockup - Listado de tickets](assets/mockups/mockup_04_listado_tickets.png)

---

## 39.5. Crear ticket

![Mockup - Crear ticket](assets/mockups/mockup_05_crear_ticket.png)

---

## 39.6. Detalle Técnico / Supervisor

![Mockup - Detalle ticket Técnico](assets/mockups/mockup_06_detalle_ticket_tecnico.png)

---

## 39.7. Detalle Solicitante

![Mockup - Detalle ticket Solicitante](assets/mockups/mockup_07_detalle_ticket_solicitante.png)

---

## 39.8. Administración

![Mockup - Administración](assets/mockups/mockup_08_administracion.png)

---

## 39.9. Reportes

![Mockup - Reportes](assets/mockups/mockup_09_reportes.png)

---

## 39.10. Base de conocimiento

![Mockup - Base de conocimiento](assets/mockups/mockup_10_base_conocimiento.png)

---

## 39.11. Detalle Solicitante Mobile

![Mockup - Detalle ticket Solicitante Mobile](assets/mockups/mockup_11_detalle_ticket_solicitante_mobile.png)

---

## 39.12. Carga de trabajo

![Mockup - Carga de trabajo](assets/mockups/mockup_12_carga_trabajo.png)

---

## 39.13. Configuración de SLA

![Mockup - Configuración de SLA](assets/mockups/mockup_13_configuracion_sla.png)

---

Las maquetas 14 a 25 son las del módulo de proyectos. Están dibujadas con las hojas de estilo reales de WorkDesk y descritas en la sección 41.1 ter.

## 39.14. Proyectos (`v2.0.0`)

![Mockup - Proyectos](assets/mockups/mockup_14_proyectos.jpg)

---

## 39.15. Crear proyecto (`v2.0.0`)

![Mockup - Crear proyecto](assets/mockups/mockup_15_crear_proyecto.jpg)

---

## 39.16. Proyecto: resumen (`v2.0.0`)

![Mockup - Proyecto: resumen](assets/mockups/mockup_16_proyecto_resumen.jpg)

---

## 39.17. Proyecto: lista (`v2.0.0`)

![Mockup - Proyecto: lista](assets/mockups/mockup_17_proyecto_lista.jpg)

---

## 39.18. Proyecto: tablero (`v2.0.0`)

![Mockup - Proyecto: tablero](assets/mockups/mockup_18_proyecto_tablero.jpg)

---

## 39.19. Tarea en el panel lateral (`v2.0.0`)

![Mockup - Tarea en el panel lateral](assets/mockups/mockup_19_tarea_panel_lateral.jpg)

---

## 39.20. Proyecto: tabla (`v2.0.0`)

![Mockup - Proyecto: tabla](assets/mockups/mockup_20_proyecto_tabla.jpg)

---

## 39.21. Mis tareas (`v2.0.0`)

![Mockup - Mis tareas](assets/mockups/mockup_21_mis_tareas.jpg)

---

## 39.22. Ticket con tareas (`v2.0.0`)

![Mockup - Ticket con tareas](assets/mockups/mockup_22_ticket_con_tareas.jpg)

---

## 39.23. Proyecto: configuración (`v2.0.0`)

![Mockup - Proyecto: configuración](assets/mockups/mockup_23_proyecto_configuracion.jpg)

---

## 39.24. Tablero en tema oscuro (`v2.0.0`)

![Mockup - Tablero en tema oscuro](assets/mockups/mockup_24_tablero_oscuro.jpg)

---

## 39.25. Proyecto en el celular (`v2.0.0`)

![Mockup - Proyecto en el celular](assets/mockups/mockup_25_proyecto_mobile.jpg)

---

Las maquetas 26 a 36 son las de la planificación de proyectos, descritas en la sección 41.1 quater.

## 39.26. Gantt (`v2.1.0`)

![Mockup - Gantt](assets/mockups/mockup_26_gantt.jpg)

---

## 39.27. Gantt: flechas entre tareas largas que se superponen (`v2.1.0`)

![Mockup - Gantt: flechas entre tareas largas que se superponen](assets/mockups/mockup_27_gantt_flechas.jpg)

---

## 39.28. Gantt: la cadena de una tarea (`v2.1.0`)

![Mockup - Gantt: la cadena de una tarea](assets/mockups/mockup_28_gantt_cadena.jpg)

---

## 39.29. Gantt: vista previa al mover una tarea (`v2.1.0`)

![Mockup - Gantt: vista previa al mover una tarea](assets/mockups/mockup_29_gantt_vista_previa.jpg)

---

## 39.30. Gantt: ruta crítica en tema oscuro (`v2.1.0`)

![Mockup - Gantt: ruta crítica en tema oscuro](assets/mockups/mockup_30_gantt_ruta_critica_oscuro.jpg)

---

## 39.31. Gantt: unir dos tareas (`v2.1.0`)

![Mockup - Gantt: unir dos tareas](assets/mockups/mockup_31_gantt_unir_tareas.jpg)

---

## 39.32. Gantt: línea base (`v2.1.0`)

![Mockup - Gantt: línea base](assets/mockups/mockup_32_gantt_linea_base.jpg)

---

## 39.33. Dependencias de una tarea (`v2.1.0`)

![Mockup - Dependencias de una tarea](assets/mockups/mockup_33_tarea_dependencias.jpg)

---

## 39.34. Calendario (`v2.1.0`)

![Mockup - Calendario](assets/mockups/mockup_34_calendario.jpg)

---

## 39.35. Plantillas de proyecto (`v2.1.0`)

![Mockup - Plantillas de proyecto](assets/mockups/mockup_35_plantillas.jpg)

---

## 39.36. Gantt en el celular (`v2.1.0`)

![Mockup - Gantt en el celular](assets/mockups/mockup_36_gantt_celular.jpg)

---

# 40. Convención de archivos visuales

Estructura recomendada:

```text
docs/
└── assets/
    ├── diagrams/
    ├── images/
    ├── wireframes/
    │   ├── wf_01_login.png
    │   ├── wf_02_dashboard_solicitante.png
    │   ├── wf_03_dashboard_operacional.png
    │   ├── wf_04_listado_tickets.png
    │   ├── wf_05_crear_ticket.png
    │   ├── wf_06_detalle_ticket_solicitante.png
    │   ├── wf_07_detalle_ticket_tecnico.png
    │   └── wf_08_administracion.png
    └── mockups/
        ├── mockup_01_login.png
        ├── mockup_02_dashboard_solicitante.png
        ├── mockup_03_dashboard_operacional.png
        ├── mockup_04_listado_tickets.png
        ├── mockup_05_crear_ticket.png
        ├── mockup_06_detalle_ticket_tecnico.png
        ├── mockup_07_detalle_ticket_solicitante.png
        ├── mockup_08_administracion.png
        ├── mockup_09_reportes.png
        ├── mockup_10_base_conocimiento.png
        ├── mockup_11_detalle_ticket_solicitante_mobile.png
        ├── mockup_12_carga_trabajo.png
        ├── mockup_13_configuracion_sla.png
        ├── mockup_14_proyectos.jpg
        ├── mockup_15_crear_proyecto.jpg
        ├── mockup_16_proyecto_resumen.jpg
        ├── mockup_17_proyecto_lista.jpg
        ├── mockup_18_proyecto_tablero.jpg
        ├── mockup_19_tarea_panel_lateral.jpg
        ├── mockup_20_proyecto_tabla.jpg
        ├── mockup_21_mis_tareas.jpg
        ├── mockup_22_ticket_con_tareas.jpg
        ├── mockup_23_proyecto_configuracion.jpg
        ├── mockup_24_tablero_oscuro.jpg
        ├── mockup_25_proyecto_mobile.jpg
        ├── mockup_26_gantt.jpg
        ├── mockup_27_gantt_flechas.jpg
        ├── mockup_28_gantt_cadena.jpg
        ├── mockup_29_gantt_vista_previa.jpg
        ├── mockup_30_gantt_ruta_critica_oscuro.jpg
        ├── mockup_31_gantt_unir_tareas.jpg
        ├── mockup_32_gantt_linea_base.jpg
        ├── mockup_33_tarea_dependencias.jpg
        ├── mockup_34_calendario.jpg
        ├── mockup_35_plantillas.jpg
        └── mockup_36_gantt_celular.jpg
```

Reglas:

- nombres en minúscula;
- sin espacios;
- sin tildes;
- prefijo consistente;
- extensión `.png`, o `.jpg` desde la maqueta 14, que pesa mucho menos.

---

# 41. Design Tokens para implementación

Se recomienda utilizar variables semánticas.

Ejemplo conceptual:

```css
--wd-color-primary;
--wd-color-bg-app;
--wd-color-surface;
--wd-color-text;
--wd-color-text-muted;
--wd-color-border;

--wd-color-success;
--wd-color-warning;
--wd-color-danger;
--wd-color-assigned;

--wd-radius-sm;
--wd-radius-md;

--wd-space-1;
--wd-space-2;
--wd-space-3;

--wd-shadow-card;
--wd-shadow-overlay;
```

Evitar utilizar directamente nombres como:

```css
--blue;
--red;
--gray;
```

La convención semántica permite sustituir valores en un futuro tema oscuro sin reescribir componentes.

## 41.1. Reglas de implementación hasta el tema oscuro

El tema oscuro llega en `v1.1.0` (`docs/12`, sección 32) y se preparó desde `v0.9.0`. Reglas para todo el desarrollo de interfaz:

1. **Todo color es un token.** Los colores se expresan con las variables `--wd-*` (o con las variables de Bootstrap que `theme.css` ya mapea a ellas). Fuera de `app.css` no se escribe ningún color: ni hexadecimales, ni `rgb()`, ni los tres números que pide Bootstrap (`29, 78, 216`), ni nombres de color (`white`), en CSS, plantillas o scripts.
2. **Un color nuevo es un token nuevo.** Se añade en `static/css/app.css` con su valor del tema claro y un nombre por su función, no por su aspecto (`--wd-warning` o `--wd-sidebar-bg`, no `--wd-amber` o `--wd-gray-900`). La excepción son los **tonos** de las insignias y los avisos (`--wd-tone-red-bg`), que sí se nombran por su color: un estado o una prioridad elige un tono, y el tono es lo que el tema oscuro redefine.
3. **El tema claro actual es la referencia y no cambia sin una decisión explícita:** azul principal `#1D4ED8`, fondo `#F1F5F9`, superficies `#FFFFFF` (eran `#FCFCFD` hasta el rediseño de `v0.9.0`, entrega 6, sección 41.2), texto `#111827` y `#64748B`, bordes `#DDE3EA`, verde `#16A34A`, ámbar `#F59E0B`, rojo `#EF4444`, morado `#7C3AED` y sidebar `#111827`. El tema oscuro se deriva de ella conservando la jerarquía y el significado de cada color (el rojo sigue siendo destructivo, el ámbar advertencia...).
4. **Marca:** variante principal sobre fondos claros y variante inversa sobre oscuros (las inversas ya existen).
5. **Colores guardados en la base de datos:** los estados y las prioridades guardan un **tono** de una paleta cerrada, no un hexadecimal (`v0.9.0`, entrega 3; sección 27.2). Cada tono es un trío de tokens que el tema oscuro redefine.
6. **Sin estilos en línea.** La política de contenido no admite `style=` (revisión previa a `v0.9.0`): el largo de una barra dibujada en el servidor es una clase de `static/css/sizes.css` (`wd-w-42`, `wd-h-42`) y el color de una prioridad se muestra con su insignia.
7. **Cada script es un módulo** (`<script type="module">`), salvo el de Bootstrap y dos que aplican una preferencia antes de pintar: `common/sidebar-state.js` (la barra lateral contraída) y `common/theme-state.js` (el tema).

**El catálogo (`v0.9.0`, entrega 2).** `app.css` pasó a definir 75 tokens (hoy son 112, y 100 de ellos son colores: los que fija `LIGHT_THEME`); los 95 colores que `theme.css`, `layout.css`, `auth.css` y `errors.css` escribían a mano son ahora tokens, con el mismo valor. Están agrupados por función:

- **color principal:** `--wd-primary`, su `-hover`, su `-active`, `--wd-on-primary` (el texto sobre él) y `--wd-primary-soft`;
- **superficies y texto:** fondo, superficie, texto principal, secundario y de ejemplo (`--wd-text-placeholder`) y tres bordes (normal, `-strong` al pasar el ratón por un control y `-hover` en las tarjetas del hub);
- **controles:** el fondo de un campo o botón secundario y sus estados (`--wd-control-*`), la fila bajo el ratón, el círculo de los iconos del hub y el foco (`--wd-focus-ring`; el halo `--wd-focus-glow` de esta entrega se retiró en la entrega 4, cuando el foco pasó a un anillo sólido);
- **colores de estado:** éxito, advertencia y peligro con sus fondos suaves, el rojo de un botón destructivo al pasar el ratón y al pulsarlo, y el texto y el borde de un campo con error;
- **tonos** (gris, azul, verde, ámbar, naranja, rojo y morado): fondo y texto de una insignia y, los de los avisos, un fondo más claro y un borde;
- **barra lateral:** fondo, texto, texto destacado, el fondo de la opción bajo el ratón y de la activa, su acento, el foco y el separador; y el velo del móvil (`--wd-backdrop`);
- **para Bootstrap:** ocho colores también como tres números (`--wd-primary-rgb: 29, 78, 216`), porque Bootstrap arma sus transparencias con `rgba(var(--bs-primary-rgb), 0.5)`;
- **forma:** radio, la sombra de las tarjetas (`--wd-shadow-sm`) y la de los paneles.

`theme.css` ya no escribe ningún color: traduce cada variable de Bootstrap a su token.

**Cómo se comprobó que el tema claro no cambió.** Con las hojas de `main` y con las nuevas, sobre los mismos datos de demostración:

- 50 capturas de 25 pantallas con tres roles, a 1280 y a 390 px: 48 son idénticas byte a byte, y las dos de «Estado del sistema» difieren solo por las mediciones en vivo (el tiempo de respuesta de la base y el espacio libre);
- los colores calculados por el navegador de cada elemento de esas pantallas (13 416 elementos, 15 propiedades): ninguno cambia;
- cada declaración de las cinco hojas con los tokens ya sustituidos (605): todas resuelven al mismo valor, también las de `:hover`, `:focus-visible` y `:active`, que las capturas no ven. Las 9 declaraciones añadidas (el texto blanco de los botones y el velo del móvil) dan el mismo valor que antes ponía Bootstrap.

**Lo que vigilan los tests** (`tests/test_frontend_conventions.py`):

- ningún color fuera de `app.css`, y dentro solo en la definición de un token;
- todo `var(--wd-...)` que se usa existe (una errata no da ningún error: el navegador descarta la declaración en silencio) y todo token que existe se usa;
- cada token `-rgb` es su color en números, y cada color de Bootstrap que fija `theme.css` sale de un token;
- los colores del tema claro (`LIGHT_THEME`): cambiar uno es una decisión de diseño que se escribe en el test y en `app.css` a la vez.

**El ensayo del tema oscuro** (`tests/test_browser.py`). En cada pantalla, con cada rol, el test da a cada token otro valor y mira qué queda pintado como antes: nada. El tema oscuro será exactamente eso, otros valores para los mismos tokens.

**El cimiento del tema oscuro** (`v1.1.0`, entrega 2). Sin ningún cambio visible en el tema claro, deja listo lo que el tema oscuro necesita:

- **El mecanismo.** `static/js/common/theme-state.js` es el segundo script de WorkDesk que no es un módulo (el primero es `sidebar-state.js`): va en el `<head>` de `layouts/base.html`, sin `defer`, así que también lo aplican el Login, el cambio de contraseña y las páginas de error, y lo hace antes del primer pintado, sin parpadeo. Escribe en `<html>` dos atributos con el mismo valor (`light` o `dark`): `data-wd-theme`, que leerán los tokens de WorkDesk, y `data-bs-theme`, el modo oscuro propio de Bootstrap 5.3 (la flecha de los `<select>`, por ejemplo). La elección sale de `localStorage` (`workdesk.theme`): `dark` es oscuro, `system` sigue a `prefers-color-scheme` y cualquier otra cosa, o no poder leer el almacenamiento, es claro. En esa entrega nada escribía la clave y todo seguía claro; desde la entrega 6 la elección es de la cuenta y, sin ninguna, vale «Según el sistema» (ver «El selector», más abajo).
- **Bootstrap no pinta por su cuenta.** Su modo oscuro redefine unas 50 variables con sus grises azulados. Un test de navegador (`test_browser.py`) pone `data-bs-theme="dark"` con la paleta clara y exige que ningún color visible cambie, en cada pantalla con cada rol y en los componentes que no se ven al abrir una pantalla (el menú del usuario, «Más acciones», el modal de confirmación, un campo con error). Lo que encontró se tradujo a tokens: el separador de los menús desplegables (`--wd-border-translucent`, el mismo `rgba(0, 0, 0, 0.176)` de siempre) y el borde y el texto de un campo con error (`--bs-form-invalid-*`, que Bootstrap fijaba a `#dc3545`; ahora son los rojos de WorkDesk, `--wd-danger-strong` y `--wd-danger-text`: el único cambio visible del tema claro, un borde rojo algo distinto en un campo con error y con el foco). La única diferencia que el test admite es la flecha de los `<select>`: Bootstrap la dibuja con una imagen de un color fijo y, en su modo oscuro, con una clara, que es lo que un campo oscuro necesita.
- **Los tests leen el tema claro por su bloque.** `test_frontend_conventions.py` toma los tokens del bloque `:root` de `app.css`, para que el bloque del tema oscuro que llegará en la entrega 3 (con otros valores para los mismos nombres) no se confunda con el tema de referencia.

Desde la entrega 3, esa guardia mueve solo `data-bs-theme` (con `data-wd-theme="light"`): los colores oscuros los ponen los tokens, y el modo oscuro de Bootstrap sigue sin poder aportar ninguno.

**La paleta oscura** (`v1.1.0`, entrega 3). Un segundo bloque de `app.css`, `:root[data-wd-theme="dark"]`, da otro valor a cada uno de los 100 tokens de color; ningún componente cambia. Se activa con el atributo (en esa entrega, a mano desde la consola del navegador; desde la entrega 6, con el selector). Cómo se derivó del tema claro:

- **Escala de grises azulados** (la misma familia del tema claro: `#64748b`, `#94a3b8`, `#e2e8f0`...): el fondo es el más oscuro (`#0f172a`), las tarjetas, los menús y los modales suben un escalón (`#1e293b`) y la barra lateral baja uno (`#0a101d`), sin negro puro. La diferencia entre superficies la marcan los bordes (`#334155`), porque una sombra sobre un fondo oscuro casi no se ve; las sombras son negras y más densas.
- **Texto claro, nunca blanco puro:** principal `#e2e8f0`, secundario `#a3b1c6` (`#94a3b8` sobre el fondo).
- **El azul principal se aclara a `#60a5fa`** y el texto sobre él pasa a ser oscuro (`--wd-on-primary: #0b1220`): el azul del tema claro sobre un fondo oscuro no llega al contraste AA como enlace, y un azul que sí llega no lo alcanza con texto blanco encima. Lo mismo para los botones destructivo (`#f87171`) y de confirmar (`#4ade80`): los rellenos se aclaran y su texto es oscuro. Al pasar el ratón y al pulsar, se aclaran un poco más.
- **El significado no cambia:** el rojo sigue siendo lo destructivo, el ámbar la advertencia, el verde lo correcto y el morado las notas internas.
- **Tonos de las insignias y los avisos:** la insignia es un fondo oscuro de su matiz con el texto claro (`#1e3a8a` y `#bfdbfe` en el azul), la barra de un gráfico es el matiz vivo y el aviso, un fondo casi negro del matiz con su borde.
- **Lo que ya era oscuro no cambia:** el panel de marca del Login y el velo del móvil.

Los tests lo fijan como el tema claro: `DARK_THEME` (`test_frontend_conventions.py`) es la paleta aprobada, tiene un valor para cada token de color del tema claro (así uno nuevo no se puede olvidar) y cada token `-rgb` coincide con su color; `test_contrast.py` comprueba los pares AA en los dos temas, con once pares nuevos que el tema oscuro hizo mirar (un botón al pulsarlo, una fila bajo el ratón, una notificación sin leer, una nota interna, el icono del hub) y el texto de cada insignia sobre su fondo. La auditoría de todas las pantallas con los cuatro roles en oscuro es la entrega 5; una primera pasada por quince pantallas encontró dos cosas, arregladas aquí para los dos temas:

- el botón del menú del usuario no tenía el anillo de foco de WorkDesk y quedaba el del navegador, que en oscuro da 1,07:1;
- el menú desplegable tomaba el fondo de la aplicación y no el de una superficie (`--bs-dropdown-bg`), así que en el tema claro el nombre de usuario daba 4,34:1. Ahora es blanco, como una tarjeta: un cambio pequeño del tema claro, que corrige un fallo de contraste.

**La marca y las pantallas propias en oscuro** (`v1.1.0`, entrega 4). El Login, el cambio de contraseña obligatorio y las páginas de error tienen su propia hoja (`auth.css`, `errors.css`), pero desde `v0.9.0` toman todos sus colores de los tokens, así que con la paleta oscura ya se ven oscuros: la auditoría de accesibilidad en los dos temas, de escritorio y de celular (inicio de sesión, error de credenciales, página 404 y cambio obligatorio), no encontró nada. Lo único que no seguía al tema eran las imágenes de marca dibujadas sobre un fondo que cambia con él: la marca del Login en el celular y la del cambio de contraseña (su «Work» oscuro desaparecía sobre el fondo oscuro) y el isotipo de la barra superior del celular. Ahí la plantilla pone las dos variantes, la principal con la clase `wd-brand-light` y la inversa con `wd-brand-dark`, y `app.css` oculta la que no corresponde al atributo de tema (sin atributo, o sin JavaScript, se ve la principal). Las dos llevan `loading="lazy"`: el navegador no descarga la oculta, y la marca del Login pesa unos 600 KB. La barra lateral y el panel de marca del Login son oscuros en los dos temas y siguen con la inversa sola. Lo vigilan dos tests: `test_frontend_conventions.py` exige que toda imagen principal de la marca lleve su inversa al lado (y las dos, `lazy`), y `test_browser.py` comprueba, en los dos temas, qué variante se ve y que la otra no se pidió.

**La auditoría en los dos temas** (`v1.1.0`, entrega 5). La auditoría de accesibilidad del navegador (contraste AA, foco visible, tamaño de los controles y campos con nombre) corre ahora también con los colores del tema oscuro: en el recorrido de cada pantalla con los cuatro roles, en las pantallas que el recorrido no visita (inicio de sesión, página 404, filtros abiertos, barra lateral del celular y la solución que confirma un solicitante, a 1280 y a 390 px) y en una prueba nueva para lo que solo aparece al abrir algo: «Más acciones», una confirmación en un modal, el editor teñido de nota interna, el aviso de éxito con la nota ya publicada, el visor de imágenes, las sugerencias de la base de conocimiento y un archivo rechazado. En oscuro corre solo la auditoría: el ensayo del tema oscuro y la guardia del modo oscuro de Bootstrap miran de dónde sale cada color, que es lo mismo en los dos temas, y siguen corriendo en el claro.

Además de las pruebas, una revisión visual de 55 pantallas, cada una en claro y en oscuro lado a lado, cambió dos valores de la paleta oscura (el tema claro no cambia):

- **`--wd-control-bg`, de `#0f172a` a `#1e293b`.** Lo usan los botones secundarios, la paginación, los campos del Login y la búsqueda con el foco. En el tema claro es el blanco de la superficie; en el oscuro valía lo mismo que el fondo, que es también el color de los campos de la aplicación (Bootstrap los pinta con `--bs-body-bg`), así que un botón como «Cancelar» se veía igual que un campo, como un hueco en la tarjeta. Ahora es el color de la superficie, como en el claro: sobre una tarjeta, un botón plano con su borde; sobre el fondo, un botón que sobresale. Los campos de la aplicación siguen algo hundidos en la tarjeta, en los dos temas. `test_frontend_conventions.py` lo exige en los dos.
- **`--wd-purple-soft`, de `#2e1065` a `#352452`.** Tiñe áreas grandes (el editor en modo nota interna y cada nota publicada), y el violeta casi negro pesaba mucho más que el lavanda apenas visible del tema claro. Ahora es un morado apagado, que se distingue sin gritar.

Lo que encontró la auditoría, corregido para los dos temas (casi todo existía ya en el claro, en componentes que ninguna prueba abría):

- la cruz que cierra la barra lateral del celular tenía el anillo de foco azul de la página sobre la barra oscura (2,65:1 en el tema claro); ahora usa el de la barra (`--wd-sidebar-focus`);
- la cruz del modal de confirmación medía 23 × 23 px, por debajo de los 24 de WCAG 2.5.8 (su tamaño estaba en `em` y el encabezado tiene la letra más chica); ahora mide 26 px;
- en el tema claro, el texto secundario de una nota interna (el contador del editor, «Técnico», «Solo visible para soporte») daba 4,34:1 sobre el morado suave; ahora usa el gris de sobre el fondo (`--wd-text-secondary-on-background`, 4,96:1), con dos pares nuevos en `test_contrast.py`;
- las miniaturas del visor de imágenes son botones, que no heredan el color: tomaban el del navegador (negro en claro, blanco en oscuro) y no el de un token.

Y la propia auditoría (`tests/accessibility_audit.js`) mejoró en tres cosas. Un control que ya tenía el foco se saltaba: así nunca se midió esa cruz de la barra lateral, porque la trampa de foco de Bootstrap se lo devuelve cada vez que se enfoca algo de fuera; ahora se le quita el foco y se mide. Los colores se leen al final de las transiciones (al cambiar de tema, cada botón hace la suya). Y un `<dialog>` modal se mide contra su velo (`::backdrop`) y no contra la página, que queda debajo: el visor de imágenes es transparente sobre un velo oscuro, y en el tema claro se medía contra el fondo claro. Con eso, en oscuro el recorrido completo suma unos dos minutos de navegador repartidos entre los procesos de la suite.

**El selector** (`v1.1.0`, entrega 6). Cada persona elige «Según el sistema», «Claro» u «Oscuro», y la elección se guarda en su cuenta (`usuarios.preferencia_tema`): la ve igual en cualquier equipo. Una cuenta nueva, y quien no eligió nada, queda en «Según el sistema»: con el equipo en claro, WorkDesk se ve como siempre.

- **Dónde se elige.** En el menú del usuario, tres botones lado a lado (Sistema, Claro y Oscuro, con su icono; el elegido con el azul suave de lo seleccionado y `aria-pressed`), y en «Mi cuenta», la tarjeta **Apariencia**, con tres botones de opción, una línea que explica cada uno y «Guardar tema».
- **Cómo cambia.** Con JavaScript (`common/theme-switch.js`), al instante y sin recargar: el tema se aplica en la página y se guarda en segundo plano; «Mi cuenta» lo anuncia a los lectores de pantalla («Tema guardado: Oscuro.»). Sin JavaScript, el formulario de «Mi cuenta» guarda y vuelve con el aviso de siempre. Si la sesión terminó o la cuenta debe cambiar su contraseña, se navega adonde mande el servidor.
- **Sin parpadeo y sin sesión.** Con sesión, el layout escribe la elección en `<html>`; «Claro» y «Oscuro» ya llegan puestos desde el servidor (también sin JavaScript) y «Según el sistema» lo resuelve `theme-state.js` antes de pintar, que además sigue al sistema operativo si cambia con la página abierta. El script copia la elección al navegador, y de esa copia la toman el Login y las páginas de error: después de cerrar la sesión, el Login se ve con el tema de quien acaba de salir.

**Los componentes de Bootstrap también siguen a los tokens** (`v0.9.0`, entrega 4). Bootstrap escribe en su hoja los colores de algunos componentes (su azul es `#0d6efd`, no el `#1d4ed8` de WorkDesk). `theme.css` traduce los de los avisos, los botones con borde, el verde de confirmar, las pestañas, la paginación, las casillas, la barra de progreso, `table-light`, `text-bg-light`, `<code>` y el gris secundario. La cruz de cerrar es una máscara con el color de un token. El ensayo del tema oscuro ya no tiene excepciones.

---

## 41.1 bis. Pantallas de los activos (`v1.2.0`)

- **Listado** (`/assets`, opción «Activos» del menú del personal): búsqueda por código, marca, modelo, serie, IP o persona, y filtros por tipo, condición, asignación, ubicación, ciclo de vida («Revisar reemplazo» o «Garantía por vencer») e inventario (empieza por los que están en servicio). Vacío guiado y, en el celular, tarjetas.
- **Ficha** (`/assets/<id>`): los datos a la izquierda, quién lo tiene y el formulario para asignar o reasignar a la derecha, y debajo los tickets del equipo y el historial de asignaciones. La devolución, la baja y la reactivación se confirman en el modal, con un motivo opcional.
- **Alta y edición:** tres bloques (identificación, características, ubicación y ciclo de vida); solo el código, el tipo y la condición son obligatorios. Todos los errores aparecen a la vez, cada uno junto a su campo.
- **Condición:** verde operativo, ámbar en reparación, rojo extraviado y gris dado de baja, siempre con su nombre.
- **Ciclo de vida:** la insignia ámbar «Revisar reemplazo» acompaña a la condición en el listado y en la ficha, donde un aviso explica el motivo. La ficha suma el fin de la vida útil, si la garantía venció o está por vencer y la sección «Tickets del equipo»: total, últimos 12 meses, frecuencia y la lista, de 10 en 10.
- **«Mis equipos»**, en «Mi cuenta»: aparece solo si la persona tiene alguno.
- **Equipos del ticket:** en el detalle, una tarjeta «Equipos» solo para el personal, con los vinculados y, bajo «De quien lo solicita», los que tiene esa persona con un botón «Vincular». «Gestionar» abre `/tickets/<n>/assets`, con el buscador para cualquier otro y «Desvincular», que se confirma en el modal.
- **Importar** (`/assets/import` y `/users/import`, desde el botón de cada listado): subir el archivo, con la plantilla y la explicación de cada columna; revisar, con la vista previa o la tabla de problemas; y confirmar. Los usuarios terminan en una pantalla con las contraseñas temporales y «Copiar todas», que avisa de que no se verán de nuevo.

## 41.1 ter. Pantallas de los proyectos (`v2.0.0`)

> Diseño del 2026-12-25, antes de programar. Las maquetas están en la sección 39 (14 a 25) y las reglas en `06`, RN-190 a RN-201. Los datos son ficticios: «hoy» es el 13 de enero de 2027.

**Lo que existe.** Donde difiere de la maqueta, se dice por qué:

- **Menú:** «Proyectos» y «Mis tareas».
- **Portada:** cuatro indicadores de proyectos (En curso, Por empezar, En pausa y Atrasados), que abren el listado que cuentan; búsqueda, cinco filtros y siete vistas rápidas; y tarjetas, 12 por página, con los favoritos primero. Se abre en «Abiertos». Cada tarjeta muestra su avance. Sobre la búsqueda, «Mis próximas tareas» (tres) y «Próximos hitos» (los de los siguientes 30 días, hasta cuatro), solo si hay algo que mostrar. La maqueta los ponía a la derecha; arriba no angostan las tarjetas y en el celular se ven primero.
- **Crear y editar:** los tres bloques de la maqueta. La metodología se elige en tarjetas con su botón de opción a la vista. A un Técnico no se le muestran «Quién lo ve» ni «Grupo».
- **El proyecto:** encabezado con la estrella, «Editar», la acción que corresponde al estado y «Más acciones». Un proyecto terminado o archivado muestra un aviso con la fecha y, si se canceló, el motivo. Pestañas: **Resumen**, **Lista**, **Tablero**, **Tabla**, **Archivos**, **Historial** y **Configuración** (personas, estados, etiquetas y campos).
- **Resumen:** cuatro indicadores (avance, tareas hechas, las que vencen hoy con las atrasadas, y bloqueadas), «Necesitan atención» (atrasadas, que vencen hoy o bloqueadas), «Avance por tarea principal» (la maqueta decía «por fase», pero no todos los proyectos tienen fases), la actividad reciente, los datos, los tickets y equipos vinculados y las personas.
- **La tarea** (`/tasks/<n>`): una página completa. Descripción, subtareas, lista de verificación y, en pestañas, la conversación, los archivos y el historial; a la derecha, los datos, con el cambio de estado y el avance a mano, y «Tickets y equipos», con «Gestionar».
- **Lista** (`/projects/<n>/list`): el árbol completo, con las tareas que tienen subtareas en una fila destacada que se pliega. Lo plegado se recuerda mientras dure la pestaña del navegador. La última fila crea una tarea con su título y Enter. Muestra las primeras 500 tareas; si hay más, dice cuántas y ofrece «Mostrar todas» (`?todas=1`).
- **Tablero** (`/projects/<n>/board`): las columnas y tarjetas de la maqueta, con carriles opcionales por responsable, prioridad o tarea principal. Cada columna crea una tarea en su estado, salvo las de *Hecha*: una tarea no nace terminada. Las fechas de una tarjeta son día y mes.
- **Mover una tarjeta:** se arrastra o se usa su botón «Mover», que sirve con el teclado y sin JavaScript. Si el servidor rechaza el cambio, la tarjeta vuelve a su lugar y se dice por qué.
- **Tabla** (`/projects/<n>/table`): una fila por tarea, sin árbol, agrupada por estado al abrirla, con las columnas responsable, término, etiquetas y todos los campos del proyecto. Cada grupo dice cuántas tareas tiene y suma sus números, y una última fila da el total. El título de cada columna ordena por ella, y con otro clic, al revés. Con muchas columnas se desplaza de lado y el título de la tarea queda a la vista. Muestra 100 tareas por página.
- **«Columnas» y «Campos»,** en la barra de la Tabla, son menús: el primero elige lo que se ve y el segundo filtra por los campos personalizados.
- **Una casilla de la Tabla** se marca con un clic, sin abrir nada. Un enlace se abre en otra pestaña y tiene un lápiz al lado para cambiarlo.
- **Etiquetas:** en la tarea, en las tarjetas del Tablero y en la Tabla. La Lista no las muestra, como en su maqueta, para no alargar las filas.
- **Configuración:** cada etiqueta y cada campo dice cuántas tareas lo usan. Lo archivado queda al final de su tarjeta, con «Restaurar».
- **Filtros de las tres vistas:** texto o código, responsable, fecha, etiqueta (si el proyecto tiene) y, en la Lista y la Tabla, estado. Quedan en la dirección, así que se pueden compartir.
- **«Vistas»,** al comienzo de la barra de las tres: un menú con las del proyecto y las propias. El botón dice cuál está abierta y, si se cambió algo, «Con cambios». Desde ahí se guarda, se actualiza, se cambia el nombre y se elimina.
- **Seleccionar varias tareas,** en la Lista y la Tabla: una casilla a la izquierda de cada tarea que la persona puede cambiar, y otra en el encabezado para todas las que están a la vista. Con la primera aparece abajo una barra fija: cuántas son, Estado, Responsable, Prioridad, Etiquetas y «Quitar selección». Después de un cambio siguen marcadas. Sin JavaScript funciona igual, sin el contador ni la casilla del encabezado.
- **«Hay novedades»:** un aviso arriba y al centro, con «Recargar». En las vistas recarga en el mismo lugar; en la página de una tarea avisa si se perdería un texto a medio escribir.
- **Atajos de teclado:** los explica una ventana que abre `?` o el botón del teclado, al final de la barra. En el celular ese botón no se muestra. Se desactivan en «Mi cuenta».
- **Cambiar un dato en su lugar:** cada dato que la persona puede cambiar es un enlace a una página pequeña (`/tasks/<n>/fields/<dato>`). Con JavaScript se abre en un cuadro junto a él y la vista se actualiza sin recargar.
- **«Deshacer»** aparece en el aviso de esos cambios durante 12 segundos, y no se va mientras se tenga el mouse o el foco encima.
- **Panel lateral:** muestra la tarea sobre la Lista, el Tablero o la Tabla. La dirección termina en `#tarea-<n>`, así que recargar o compartir el enlace la vuelve a abrir. Lo que se estaba escribiendo se conserva al cambiar otro dato. En el celular ocupa toda la pantalla.
- **«Mis tareas»** (`/my-tasks`): las cuatro secciones de la maqueta y cuatro filtros: Pendientes, Proyectos, Tickets y Hechas. La casilla termina la tarea sin recargar la página, y el aviso de una de proyecto ofrece «Deshacer». En el celular, la fecha pasa debajo del título.
- **En el ticket,** solo para el personal: la tarjeta «Tareas», bajo la descripción, con cuántas están hechas, una casilla por tarea y «Agregar», que se abre en el modal. En la columna lateral, «Proyecto», con las tareas vinculadas, su estado y su avance. «Resolver» no se oculta: si falta algo, un aviso lo nombra.
- **Vincular:** una pantalla desde el ticket (`/tickets/<n>/project-tasks`: buscar una tarea o crear una en un proyecto) y otra desde la tarea (`/tasks/<n>/links`: buscar un ticket o un equipo, o crear un ticket con sus datos).
- **Crear tareas desde equipos** (`/projects/<n>/tasks/from-assets`, con un enlace en «Nueva tarea»): se buscan y se marcan, uno a uno o todos los de la lista. El texto «Renovar» se completa con cada equipo.
- **Menciones:** se escribe `@usuario`; con JavaScript, un botón por persona lo escribe en la conversación.
- **Un paso de la verificación** es un botón con papel de casilla: se marca con un clic o con Enter y funciona sin JavaScript.
- **Confirmaciones:** completar, pausar, cancelar, archivar, eliminar, quitar a una persona, un vínculo o la tarea de un ticket, desactivar un estado, archivar una etiqueta o un campo, bloquear una tarea y eliminar un comentario o un archivo usan el modal común y tienen su página sin JavaScript.
- **Administración:** «Proyectos» (el interruptor), «Tipos de proyecto» y «Tipos de tarea».
- **Tono de un estado o de una etiqueta:** no se ofrece el rojo, reservado para lo vencido y lo bloqueado.

**El diseño original,** tal como se aprobó:

- **Menú.** «Proyectos» y «Mis tareas», después de «Crear ticket» y solo para el personal.
- **Portada** (`/projects`, maqueta 14): cuatro indicadores, los proyectos en tarjetas con su avance, y a la derecha las próximas tareas de la persona y los hitos cercanos. Empieza por los que están en curso, con los favoritos primero.
- **Crear proyecto** (`/projects/new`, 15): tres bloques. Solo el nombre y la metodología son obligatorios. Quien lo crea queda como Responsable. Un Técnico no ve la opción «De equipo».
- **El proyecto** (`/projects/<n>`): el mismo encabezado en todas sus pestañas. Cada una es una dirección propia, así que funcionan sin JavaScript y se pueden compartir.
  - **Resumen** (16): avance, tareas hechas, las que vencen y las bloqueadas; avance por fase, actividad, datos, miembros y vínculos. La salud y las actualizaciones de estado llegan en `v2.3.0`.
  - **Lista** (17): las tareas en árbol, con las fases plegables. La última fila crea una tarea con su título y Enter.
  - **Tablero** (18 y 24): una columna por estado activo. Una tarea con subtareas no es una tarjeta: su nombre encabeza las de sus subtareas. Los estados de la categoría *Cancelada* no ocupan columna. «2 / 3» es el límite de tareas en curso; al pasarlo, cambia de color y avisa.
  - **Tabla** (20): columnas a elección, también los campos personalizados, agrupadas y con edición en la celda. Al seleccionar varias aparece la barra de acciones.
  - **Archivos** e **Historial**: como los de un ticket.
  - **Configuración** (23): miembros, estados, etiquetas y campos. Solo la ve quien gestiona el proyecto.
- **La tarea** (`/tasks/<n>`): una página completa y, con JavaScript, un panel lateral (19) sobre cualquier vista, sin perder el lugar.
- **«Mis tareas»** (`/my-tasks`, 21): Vencidas, Hoy, Próximos 7 días y Más adelante. Dice de qué proyecto o ticket viene cada una y se termina marcándola.
- **En el ticket** (22), solo para el personal: la tarjeta «Tareas», bajo la descripción, y el panel «Proyecto», en la columna lateral. Si hay tareas pendientes, al intentar resolver un aviso dice cuáles faltan. El botón «Resolver» no se oculta ni se bloquea: así la persona sabe por qué no puede.
- **Arrastrar una tarjeta** tiene siempre una alternativa: el menú de la tarjeta con «Mover a…», que se usa con el teclado y, sin JavaScript, es un formulario.
- **Celular** (25): las columnas del tablero se recorren de lado, las tablas se apilan como en el resto de WorkDesk y el panel de la tarea ocupa toda la pantalla.
- **Color:** solo tokens, en los dos temas. El estado, la etiqueta y el bloqueo llevan siempre su nombre; el rojo se reserva para lo vencido y lo bloqueado.

## 41.1 quater. Planificación de los proyectos (`v2.1.0`)

> Diseño del 2026-12-26, antes de programar. Las maquetas son las 26 a 36 de la sección 39 y las reglas están en `06`, RN-202 a RN-209. Las del Gantt no son dibujos: son capturas de un prototipo que funciona, con las hojas de estilo reales y datos parecidos a los de la maqueta 17.

**Construido hasta ahora:** la tarjeta «Dependencias» de la tarea (entrega 2). Sigue la maqueta 33, con dos diferencias. Si una dependencia no se cumple, debajo aparece qué fecha debería ser. Y si lo escrito en «Otra tarea» coincide con varias, una pantalla pregunta cuál. En el panel lateral se ven sin cambiarlas, con un enlace a la tarea. Donde las fechas se calculan dice «Se calculan con sus subtareas.» y no se ofrece editarlas.

Y el Gantt para ver (entrega 3), con lo que describe esta sección salvo editar y la línea base. Al construirlo cambió esto:

- **Nada pasa ya por detrás de una barra ajena.** El prototipo dejaba 5 casos en 5067 flechas, más 26 que rozaban un borde: no miraba la primera fila después de cada pasillo. Corregirlo sube los cruces de 395 a 429, y vale la pena, porque un cruce se lee y una flecha escondida no.
- **Los destellos de la cadena recorren las flechas cuatro veces** y se detienen: algo que se mueve sin parar cansa y distrae.
- **Un botón en la orilla** lleva a la barra de la tarea señalada cuando queda fuera de lo que se ve.
- **El fondo se arrastra** para recorrer el cronograma, y la escala y las flechas elegidas se recuerdan en cada proyecto.
- **Al abrir** se elige la escala en la que el proyecto cabe mejor, con hoy a la vista.
- **Un clic en una barra** abre su tarea en el panel lateral, como en las otras vistas.

Y la programación (entrega 4), con las maquetas 29, 30 y 33:

- **La vista previa es una ventana,** no una franja sobre el Gantt: así sirve igual desde la Lista, la Tabla, el panel, la página de la tarea y sin JavaScript. Dice cuántas tareas se mueven, cómo cambia el término del proyecto, cada tarea con sus fechas de antes y después y cuántos días se posterga. Reemplaza en el mismo cuadro al formulario de las fechas y se centra, porque junto al dato no cabe. La franja con las barras punteadas llega con el arrastre, en la entrega 5.
- **Lo que no se mueve solo** va arriba, en ámbar, con la fecha que debería tener.
- **Quien no puede aplicarla** ve la misma ventana sin «Aplicar» y con el nombre de quién sí puede. Las tareas que no puede editar llevan un candado.
- **Desde el formulario completo,** «Seguir editando» vuelve a él con todo lo escrito.
- **«Planificación»** es una tarjeta propia, la primera de la derecha: fechas, duración, holgura y fecha fija, con una frase que explica la holgura. Las fechas salieron de «Datos de la tarea». La línea base se suma en la entrega 6.
- **«Ruta crítica»** pinta en naranja las tareas y flechas que la forman y deja lo demás en gris, sin transparencia: los nombres se siguen leyendo con contraste AA. Una frase dice cuántas son y qué significa. El Gantt recuerda si está encendida.
- **Un alfiler** junto al nombre marca una fecha fija.

### Qué se tomó de otras herramientas

| Lo que hacen | Dónde se ve | En WorkDesk |
| --- | --- | --- |
| Flechas en ángulo recto que salen y entran por el lado que indica el tipo | Microsoft Project, DHTMLX | Igual, con esquinas redondeadas |
| Resaltar el camino de una tarea para no perderse entre líneas | Microsoft Project («Task Path») | Basta señalarla: azul lo que va antes, morado lo que va después |
| Ocultar todas las flechas | Microsoft Project | «Todas», «Solo al señalar» o «Ninguna» |
| Unir dos barras arrastrando desde un punto de su borde | Instagantt, Zoho Projects | Igual, y mientras se arrastra una frase dice qué significa |
| Al plegar una fase, sus flechas pasan a la fase en lugar de desaparecer | RadiantQ | Igual |
| Ruta crítica con su propio color | Microsoft Project, DHTMLX | Naranja; el rojo sigue reservado para lo vencido y lo bloqueado |

El problema conocido de estos diagramas es que, con muchas dependencias, las líneas se enciman y no se sabe de dónde vienen. Ocultarlas no lo resuelve (Microsoft Project oculta todas o ninguna), así que aquí el esfuerzo está en trazarlas bien.

### Las flechas

El trazado decide por dónde va cada una, en este orden:

1. **El lado dice el tipo.** «Empieza junto con» sale de la orilla izquierda de la primera y entra por la izquierda de la segunda, sin cruzar ninguna de las dos barras. «Empieza cuando termina» sale por la derecha. «Termina junto con» va de derecha a derecha. Un hito dura un instante, así que recibe por el lado que quede más cerca.
2. **No pasa por detrás de otra tarea** si hay otro camino: usa los pasillos entre filas.
3. **Las que comparten origen o destino comparten la línea** y se separan al final, como un peine.
4. **Las que no tienen relación se separan** 7 px, para que no parezcan una sola.
5. **Donde dos se cruzan, la horizontal se corta** un instante. Así se ve cuál sigue.
6. **Entre tareas seguidas, la flecha cae sobre el inicio de la siguiente:** es el camino más corto.
7. **Primero se trazan las cortas,** que tienen menos opciones; en una segunda vuelta, las que quedaron cruzadas buscan otro camino.

El nombre de una tarea va dentro de su barra si cabe; si no, al lado que ninguna flecha use. Si no hay lugar, queda solo en la lista.

**Medido en el prototipo,** con 30 trazados al azar (diez proyectos de 80 tareas en las tres escalas, 2343 flechas): 1 pasa por detrás de una barra, 7 tramos quedan encimados y hay 274 cruces, contra 490 antes de sumar la segunda vuelta y elegir el carril que menos cruza. Ninguna sale por el lado equivocado. Con 500 tareas y 434 flechas, trazarlas todas toma unos 20 ms.

### La vista

- **Pestaña «Gantt»,** después de «Tabla». A la izquierda, la lista plegable con las fechas y los días laborales; a la derecha, las barras. La lista y el encabezado quedan fijos al desplazarse, y el mes que se mira se lee siempre.
- **Barras:** el color es el del estado y una franja abajo muestra el avance. Una tarea con subtareas es una barra fina; un hito, un rombo. Los fines de semana y feriados van sombreados y una línea marca hoy.
- **Escalas:** Días, Semanas y Meses, y un botón «Hoy».
- **«Ruta crítica»** y **«Línea base»** se encienden y apagan. La línea base se dibuja como una franja gris bajo la barra actual.
- **Mover** una barra, **alargarla** por un borde o **unir** dos desde los círculos que aparecen al señalarla. Las que se desplazarían se ven con borde punteado mientras se arrastra, y la vista previa dice cuántas son y cómo cambia el término del proyecto, con «Aplicar» y «Cancelar».
- **Con el teclado:** Tab pasa de una barra a otra, las flechas la mueven un día y con Mayúsculas la alargan. Unir se hace en la tarjeta «Dependencias» de la tarea.
- **Movimiento:** las barras aparecen de izquierda a derecha al abrir; al cambiar de escala, plegar o aplicar un cambio, se deslizan a su nuevo lugar; y en la cadena resaltada unos destellos recorren las flechas en el sentido del trabajo. Con «reducir movimiento» no hay nada de esto.
- **La tarea** suma la tarjeta «Dependencias» (qué va antes y qué va después, con frases) y «Planificación», con la duración, la holgura y la línea base.
- **Calendario** (`/calendar`): una opción del menú del personal, por mes o semana, con las capas a la derecha.
- **Plantillas** (`/projects/templates`): una galería con una miniatura del cronograma. Se llega desde «Crear proyecto».
- **Celular:** la lista muestra solo el nombre y el cronograma se recorre de lado, sin editar.

**Lo que el prototipo dejó por resolver** al programarlo: con 500 tareas, cada paso del arrastre toma unos 45 ms, porque se dibujan todas las filas. La versión final dibuja solo las que están a la vista.

## 41.2. Rediseño de `v0.9.0` (entrega 6)

Una pasada sobre todo el sistema para que se sienta como un producto terminado: serio, sobrio y sutil. Sin fuentes nuevas (se mantiene la del sistema), sin librerías y sin nada externo: HTML, CSS, el Bootstrap que ya estaba y JavaScript propio, todo como mejora progresiva.

**Tokens nuevos** (`app.css`):

- **superficie blanca:** `--wd-surface` pasa de `#FCFCFD` a `#FFFFFF` sobre el mismo fondo `#F1F5F9`, decisión explícita del proyecto (el guardián `LIGHT_THEME` se actualizó a propósito);
- **elevación:** `--wd-shadow-xs`, `-sm`, `-md` y `-lg` (se conserva `--wd-shadow`);
- **radios:** `--wd-radius-sm` (6 px), `--wd-radius` (8 px), `--wd-radius-lg` (12 px) y `--wd-radius-pill`;
- **movimiento:** `--wd-duration-enter` (260 ms) y `--wd-ease-out`, además de los de la sección 33;
- **marca:** `--wd-brand-glow`, `--wd-brand-glow-accent` y `--wd-on-brand-muted`, solo para el panel del login.

**Componentes:**

- **Tarjetas** con borde y sombra suave; las que son un enlace (las del hub, los KPI, los artículos) se elevan 2 px bajo el ratón.
- **Cabeceras de tabla** en mayúsculas pequeñas; en listas y tablas los enlaces no se subrayan hasta pasar el ratón.
- **Insignias de estado con un punto** de su tono, en forma de píldora; los avisos con una barra izquierda de 4 px.
- **Barra lateral:** la opción activa lleva una barra de acento y su icono en azul. La barra superior es translúcida y fija.
- **Avisos de éxito como toast**, abajo a la derecha, en una región `aria-live`: se van solos a los 6 s (uno tras otro si hay varios) y tienen su cruz. Los errores y las advertencias siguen dentro de la página, porque hay que leerlos con calma. Sin JavaScript, el toast se queda hasta cerrarlo.
- **«Guardando…»:** al enviar un formulario POST, el botón muestra un indicador y su texto de trabajo (`data-busy-label`: «Publicando…», «Entrando…»; si no hay, «Procesando…») y un segundo envío no sale. El botón no se deshabilita, para no perder su `name` y su `value`. Al volver atrás, se restaura.
- **Transición entre páginas** (`@view-transition { navigation: auto; }`): un fundido breve de 200 ms, con la barra lateral y la superior fijas. Los navegadores que no la soportan la ignoran; con «reducir movimiento», no hay ninguna.
- **Menú «Más acciones»** (`<details class="action-menu">`): funciona sin JavaScript; con él, se cierra al hacer clic fuera o con Escape.

**Archivos:**

- **Subida** (`file_drop` en `_form_macros.html` y `common/file-drop.js`): envuelve el campo nativo, así que sin JavaScript funciona como siempre. Con él, se arrastra y suelta en toda la zona, se ve la lista de lo elegido (icono, nombre, tamaño y «Quitar»), se comprueba antes de enviar el tipo, el tamaño y la cantidad con los límites vigentes (el servidor vuelve a validarlo todo) y la subida muestra su progreso real. **«Tomar foto»** solo aparece en pantallas táctiles (`pointer: coarse`) y abre la cámara trasera.
- **Visor de imágenes** (`common/image-viewer.js`, sobre `<dialog>`): zoom de 0,25× a 8× (botones, rueda, doble clic y pellizco), desplazamiento con borde elástico, rotación, anterior y siguiente (flechas, deslizar o la tira de miniaturas), el nombre y quién lo subió, y «Descargar el original». Teclado: ←/→, + y −, 0 (restablecer), R (girar) y Esc; el foco vuelve a la miniatura al cerrar. Sin JavaScript, la miniatura descarga la imagen.
- **Pestaña Archivos:** tarjetas con miniatura o icono por tipo, su origen («Del ticket», «Comentario de...», «Nota interna de...»), un filtro por nombre y por tipo, y «Descargar todo (.zip)».

**Detalle del ticket (UI-005):**

- **Cabecera:** las acciones principales a la vista y el resto en «Más acciones». La insignia de prioridad lleva a «Cambiar prioridad» a quien puede usarla. «Cierre excepcional» pasa a llamarse **«Cerrar sin validación»** y «Poner en espera» explica que pausa el SLA.
- **Pestañas** Conversación, Archivos e Historial (`tickets/detail-tabs.js`), con el patrón de ARIA (flechas, Inicio y Fin) y la pestaña en la dirección de la página (`#archivos`): recargar o volver deja la misma, y un enlace a algo de dentro (`#comentario-12`) abre su pestaña y lo resalta. Sin JavaScript se ven una debajo de otra, con su título.
- **Compositor:** «Respuesta pública» o «Nota interna» como un control segmentado sobre dos radios nativos; con la nota interna, el compositor se tiñe de morado y avisa «el solicitante no la verá» (lo decide el radio marcado, con CSS: funciona sin JavaScript).
- **Historial como línea de tiempo:** un icono y un tono por tipo de evento (`EVENT_STYLES`, con un test que exige uno por evento), los eventos de la misma persona en el mismo instante agrupados en una entrada y un filtro «Todo», «Conversación» y «Cambios».
- **Tarjeta del solicitante** (solo el personal): correo con «Copiar», teléfono, cargo y «Ver sus tickets (N · M abiertos)», que abre el listado filtrado (`solicitante=<id>`, un filtro solo del personal).
- **SLA:** un texto destacado, «Quedan 1 h 45 min», «Vencido hace 20 min», «Detenido» o «En pausa».

**Listado:** cada fila lleva a su izquierda una barra del color de su prioridad; el número, el título y la categoría van juntos, y el grupo bajo los técnicos.

**Base de conocimiento (UI-009 y UI-010):** el buscador como protagonista (más alto, con la lupa dentro y el botón integrado), las categorías como chips con su icono genérico (`bi-folder2`), los destacados como tarjetas con extracto de dos líneas, los recientes como lista con su pin y «Lectura de N min», y al final «¿No encontraste lo que necesitabas?» con el acceso a «Crear ticket». El artículo se lee en una columna de ancho controlado con interlineado amplio.

**Sugerencias al crear un ticket (RN-185):** al escribir el título aparece, bajo él, «Esto podría ayudarte» con hasta 5 artículos; los enlaces se abren en otra pestaña (se avisa) para no perder lo escrito.

**Login:** desde 992 px, dos columnas: un panel de marca oscuro con la variante inversa del logotipo (`workdesk-login-brand-inverse.svg`, su uso documentado) y tres ventajas, y el formulario. En el móvil, la columna de siempre. La tarjeta entra suave y el botón dice «Entrando…».

**Dashboards y reportes:** el saludo «Hola, Nombre»; tarjetas KPI blancas con la cifra en el color de su tono, una barra de acento en las que piden atención y una flecha que aparece bajo el ratón; las barras de los reportes crecen una vez al cargar (sin animación con «reducir movimiento»). Las cifras usan números tabulares.

# 42. Integración con Bootstrap

La implementación debe aprovechar Bootstrap para:

- grid;
- responsive;
- offcanvas;
- modales;
- dropdowns;
- utilities;
- forms;
- breakpoints.

Bootstrap no debe impedir personalizar WorkDesk.

Se recomienda:

- definir variables y estilos propios;
- encapsular componentes visuales reutilizables;
- evitar depender completamente de estilos Bootstrap por defecto;
- mantener el Design System como fuente visual de verdad.

**Estado (`v0.2.0`).** Bootstrap 5.3.8 y Bootstrap Icons 1.13.1 están integrados y se sirven localmente desde `static/vendor/`, sin CDN (ver `10_arquitectura.md`, sección 31). Las pantallas con el layout principal (administración, usuarios y dashboard) usan componentes de Bootstrap con la paleta del Design System, definida en `static/css/theme.css`. El Login, el cambio de contraseña y las páginas de error mantienen su CSS propio y no cargan Bootstrap; se migrarán cuando se rediseñe "Mi cuenta".

**Implementación del app shell (`v0.2.0`):**

- **Sidebar** de 248 px sobre fondo `#111827`, con icono y texto; se puede contraer a 72 px (solo iconos, con la etiqueta como tooltip) mediante el botón "Contraer". La preferencia se recuerda en el navegador (`localStorage`). En pantallas menores a 992 px se reemplaza por un `offcanvas` que se abre desde la topbar.
- **Topbar** de 64 px con el avatar de iniciales, el nombre y el rol del usuario, y su menú (cambiar contraseña y cerrar sesión). En móvil muestra el botón de menú, la marca y el avatar.
- **Estado activo:** fondo suave y acento azul a la izquierda, con `aria-current="page"`. La opción Administración se marca activa en el hub y en las pantallas de usuarios.
- **Navegación por rol:** definida en `navigation.py` y filtrada en backend. Hoy incluye solo las pantallas que existen (Dashboard, Administración y Mi cuenta); el resto de las opciones de la sección 5 se añaden con su módulo. Las opciones no autorizadas no se muestran.
- **Accesibilidad:** enlace "Saltar al contenido", navegación por teclado, foco visible y etiquetas ARIA.
- El buscador de tickets de la topbar ya funciona (sección 8.3) y, desde `v0.5.0`, también la campana de notificaciones (sección 30 y UI-008), a la izquierda del menú del usuario; no se muestran controles que todavía no funcionan.
- **Avisos:** las categorías de mensaje (éxito, error, advertencia, información) se muestran como alertas de Bootstrap que se pueden cerrar.

---

# 43. Componentes reutilizables principales

La biblioteca UI de WorkDesk debe contemplar:

```text
App Shell
Sidebar
Topbar
Breadcrumb
Page Header

Button
Icon Button
Input
Textarea
Select
Checkbox
Radio
Toggle
Uploader

Card
KPI Card
Navigation Card

Badge
Alert
Toast

Tabs
Dropdown
Offcanvas
Modal

Table
Pagination
Search
Filters

Timeline
Attachment
Avatar

SLA Indicator
Priority Indicator
Status Indicator

Empty State
Loading State
Error State
```

---

# 44. Reglas de microcopy

El lenguaje debe ser:

- español;
- claro;
- directo;
- amable;
- sin tecnicismos innecesarios.

Preferir:

```text
Crear ticket
Guardar cambios
Publicar comentario
Resolver
Cancelar
```

Evitar, salvo necesidad funcional:

```text
Ejecutar operación
Procesar requerimiento
Confirmar transacción
```

---

# 45. Criterios de aceptación visual

Una pantalla de WorkDesk se considera consistente cuando:

- utiliza el App Shell correcto para el rol;
- aplica tokens aprobados;
- utiliza Inter;
- utiliza Bootstrap Icons;
- mantiene sidebar grafito;
- utiliza fondo claro no agresivo;
- mantiene cards claras y discretas;
- usa el azul únicamente como identidad/interacción;
- usa colores semánticos con moderación;
- no depende del color para comunicar estado;
- mantiene radios aprobados;
- mantiene densidad media;
- conserva focus visible;
- muestra labels reales;
- aplica responsive según breakpoints;
- no agrega funcionalidades no definidas;
- utiliza únicamente los recursos oficiales de identidad visual cuando corresponda;
- no introduce logotipos, isotipos o variantes de marca no aprobadas;
- mantiene la terminología funcional oficial.

---

# 46. Consideraciones para implementación

Durante desarrollo:

1. Crear primero App Shell y tokens.
2. Implementar componentes reutilizables.
3. Desarrollar pantallas siguiendo wireframe + mockup.
4. No copiar literalmente datos ficticios.
5. Respetar autorización desde backend.
6. Implementar estados Loading / Empty / Error desde el inicio.
7. Probar navegación con teclado.
8. Validar mobile en cada pantalla, no al final del proyecto.
9. Evitar hardcodear estados, prioridades o SLA en plantillas.
10. Reutilizar filtros, tablas, badges y cards.

---

# 47. Decisiones de diseño derivadas

Las siguientes decisiones fueron necesarias para completar la experiencia de usuario y deben mantenerse alineadas con permisos:

## Base de conocimiento

- Solicitante: consume artículos publicados y autorizados.
- Técnico: puede crear/editar borradores autorizados.
- Supervisor: puede crear, editar y publicar.
- Administrador: gestión completa, incluida desactivación.

## Reportes

- Solicitante: sin módulo dedicado.
- Técnico: reportes operacionales limitados a información autorizada.
- Supervisor: reportes operacionales amplios.
- Administrador: acceso global según permisos.

Estas reglas de interfaz deben verificarse siempre contra la autorización real del sistema.

---

# 48. Decisiones futuras fuera del MVP visual actual

Quedan abiertas para evolución:

- tema oscuro: hecho en `v1.1.0` (la paleta, las variantes inversas, la auditoría en los dos temas y el selector de cada persona);
- fotografías de perfil;
- sidebar compacta persistida por usuario;
- recuperación de contraseña;
- valoración de artículos;
- favoritos;
- analítica avanzada;
- gráficos adicionales;
- calendarios SLA avanzados;
- comportamiento multi-tenant;
- nuevas integraciones.

La identidad visual, el logotipo, el isotipo, el branding específico de Login y los favicons ya se encuentran definidos y no forman parte de las decisiones pendientes.

Ninguna de las decisiones futuras restantes debe asumirse implementada por aparecer como posibilidad futura.

---

# 49. Estado final del diseño

El diseño de pantallas de WorkDesk queda definido mediante:

```text
Arquitectura de información        ✅
Navegación por roles               ✅
29 vistas funcionales              ✅
Design System v1.0                 ✅
Componentes UI                     ✅
Responsive                         ✅
Accesibilidad                      ✅
8 wireframes                       ✅
13 mockups del MVP                 ✅
12 mockups de proyectos            ✅ (diseño de `v2.0.0`)
Revisión global de consistencia    ✅
Identidad visual oficial            ✅
Branding de Login                    ✅
Favicons e iconos base               ✅
```

Los wireframes definen la estructura.

Los mockups definen la apariencia visual.

El Design System define las reglas comunes que deben impedir divergencias entre pantallas.

---

# 50. Cierre

Con esta especificación se considera completada la fase de diseño de pantallas de WorkDesk.

El documento proporciona una referencia suficiente para comenzar posteriormente la implementación de la interfaz sin necesidad de redefinir la experiencia visual durante la codificación.

Cualquier modificación futura que afecte:

- estados;
- prioridades;
- permisos;
- SLA;
- navegación;
- componentes;
- Design System;

deberá revisarse contra este documento y los documentos funcionales anteriores para preservar consistencia.

---

**Fin del documento — `11_diseno_de_pantallas.md`**
