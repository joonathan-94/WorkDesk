"""La versión de WorkDesk, escrita en un solo lugar.

La muestra «Estado del sistema» (solo el Administrador) y la dice el README; una prueba
comprueba que coinciden. No se publica en `/health`, que cualquiera puede consultar: saber la
versión exacta solo le sirve a quien busca un fallo conocido de esa versión.

Sigue el versionado semántico (`MAYOR.MENOR.PARCHE`) y coincide con la etiqueta de Git de la
publicación (`v1.1.0`).
"""

VERSION = "1.1.0"
