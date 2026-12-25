"""El importador CSV común (EVO-48; docs/06, RN-187).

- `reader.py`: del archivo a filas (codificación, separador, encabezados, límites).
- `runner.py`: ejecuta las filas, todas o ninguna; la vista previa es la misma ejecución deshecha.
- `views.py`: las tres pantallas (subir, revisar y confirmar), iguales para cualquier importación.

Qué columnas tiene cada una y cómo se crea una fila lo dice su área, con un `ImportSpec`:
`assets/importer.py` y `users/importer.py`.
"""
