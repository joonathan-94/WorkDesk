# Política de seguridad

## Versiones con soporte

| Versión | Recibe correcciones de seguridad |
| --- | --- |
| 1.1.x | Sí |
| Anteriores a 1.1.0 | No |

## Cómo informar de un fallo de seguridad

Si encuentras un fallo de seguridad en WorkDesk, **no abras un issue público**: cualquiera podría aprovecharlo antes de que esté corregido.

Infórmalo de forma privada desde la pestaña **Security** del repositorio, con **Report a vulnerability**. Si esa opción no aparece, escríbeme a través de mi perfil de GitHub ([joonathan-94](https://github.com/joonathan-94)) pidiendo un canal privado, sin incluir los detalles del fallo en el primer mensaje.

Ayuda mucho que el informe incluya:

- la versión de WorkDesk (se ve en **Administración → Estado del sistema**) y el sistema operativo;
- qué se puede hacer con el fallo y con qué rol (sin sesión, Solicitante, Técnico, Supervisor o Administrador);
- los pasos para reproducirlo, idealmente sobre una instalación con los datos de demostración.

No uses datos reales de personas en el informe.

## Qué esperar

WorkDesk es un proyecto personal mantenido por una sola persona. Respondo en cuanto pueda, con el objetivo de confirmar la recepción en una semana. Si el fallo se confirma, lo corrijo en una versión nueva y lo cuento en sus notas, dando el crédito a quien lo informó si así lo desea.

## Alcance

WorkDesk está pensado para ejecutarse en un equipo o servidor propio, dentro de una red de confianza, con el servidor de Flask. Quedan fuera del alcance de esta política:

- exponer WorkDesk directamente a Internet;
- una instalación con la configuración de desarrollo en un entorno real (por ejemplo, `APP_ENV=development` o `SESSION_COOKIE_SECURE=false` con HTTPS);
- fallos de las dependencias de terceros, que se informan a sus propios proyectos.

Las decisiones de seguridad de WorkDesk y sus limitaciones conocidas (como la cookie de sesión, que sigue siendo válida hasta caducar aunque se cierre sesión desde otra copia) están en [`docs/10_arquitectura.md`](docs/10_arquitectura.md), sección 60, «Límites conocidos de la sesión y del servidor».
