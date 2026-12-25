"""Descripción de cada pantalla de catálogo.

Todas comparten las mismas plantillas (listado, formulario y
confirmación). Este módulo guarda lo que cambia entre ellas: textos, rutas,
columnas y la plantilla de sus campos. Es solo presentación; las reglas
están en `catalogs.service`.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogScreen:
    title: str
    description: str
    singular: str
    # Columnas del listado, en orden; cada clave la dibuja la plantilla.
    columns: tuple[str, ...]
    fields_template: str
    list_endpoint: str
    edit_endpoint: str
    deactivate_endpoint: str
    activate_endpoint: str
    created_message: str
    updated_message: str
    deactivated_message: str
    activated_message: str
    duplicate_message: str
    empty_message: str
    # None cuando el catálogo no admite altas desde la interfaz.
    new_label: str | None = None
    new_endpoint: str | None = None


CATEGORIES = CatalogScreen(
    title="Categorías",
    description="Clasificación de las solicitudes.",
    singular="categoría",
    columns=("nombre", "descripcion", "orden", "estado"),
    fields_template="catalogs/_fields_category.html",
    list_endpoint="catalogs.categories_list",
    new_endpoint="catalogs.category_new",
    new_label="Nueva categoría",
    edit_endpoint="catalogs.category_edit",
    deactivate_endpoint="catalogs.category_deactivate",
    activate_endpoint="catalogs.category_activate",
    created_message="La categoría «{name}» fue creada.",
    updated_message="La categoría «{name}» se actualizó.",
    deactivated_message=(
        "La categoría «{name}» fue desactivada. Ya no se puede elegir en "
        "tickets nuevos."
    ),
    activated_message="La categoría «{name}» fue reactivada.",
    duplicate_message="Ya existe una categoría con ese nombre.",
    empty_message="No hay categorías con esos criterios.",
)

PRIORITIES = CatalogScreen(
    title="Prioridades",
    description="Niveles de prioridad de los tickets.",
    singular="prioridad",
    columns=("nombre", "nivel", "tono", "descripcion", "estado"),
    fields_template="catalogs/_fields_priority.html",
    list_endpoint="catalogs.priorities_list",
    edit_endpoint="catalogs.priority_edit",
    deactivate_endpoint="catalogs.priority_deactivate",
    activate_endpoint="catalogs.priority_activate",
    created_message="La prioridad «{name}» fue creada.",
    updated_message="La prioridad «{name}» se actualizó.",
    deactivated_message=(
        "La prioridad «{name}» fue desactivada. Ya no se puede elegir en "
        "tickets nuevos."
    ),
    activated_message="La prioridad «{name}» fue reactivada.",
    duplicate_message="Ya existe una prioridad con ese nombre.",
    empty_message="No hay prioridades con esos criterios.",
)

LOCATIONS = CatalogScreen(
    title="Ubicaciones",
    description="Sedes, oficinas y áreas disponibles en los tickets.",
    singular="ubicación",
    columns=("nombre", "tipo", "descripcion", "estado"),
    fields_template="catalogs/_fields_location.html",
    list_endpoint="catalogs.locations_list",
    new_endpoint="catalogs.location_new",
    new_label="Nueva ubicación",
    edit_endpoint="catalogs.location_edit",
    deactivate_endpoint="catalogs.location_deactivate",
    activate_endpoint="catalogs.location_activate",
    created_message="La ubicación «{name}» fue creada.",
    updated_message="La ubicación «{name}» se actualizó.",
    deactivated_message=(
        "La ubicación «{name}» fue desactivada. Ya no se puede elegir en "
        "tickets nuevos."
    ),
    activated_message="La ubicación «{name}» fue reactivada.",
    duplicate_message="Ya existe una ubicación con ese nombre.",
    empty_message="No hay ubicaciones con esos criterios.",
)

PROJECT_TYPES = CatalogScreen(
    title="Tipos de proyecto",
    description="Clasificación de los proyectos.",
    singular="tipo de proyecto",
    columns=("nombre", "descripcion", "orden", "estado"),
    fields_template="catalogs/_fields_project_type.html",
    list_endpoint="catalogs.project_types_list",
    new_endpoint="catalogs.project_type_new",
    new_label="Nuevo tipo de proyecto",
    edit_endpoint="catalogs.project_type_edit",
    deactivate_endpoint="catalogs.project_type_deactivate",
    activate_endpoint="catalogs.project_type_activate",
    created_message="El tipo de proyecto «{name}» fue creado.",
    updated_message="El tipo de proyecto «{name}» se actualizó.",
    deactivated_message=(
        "El tipo de proyecto «{name}» fue desactivado. Los proyectos que ya lo tienen lo "
        "conservan."
    ),
    activated_message="El tipo de proyecto «{name}» fue reactivado.",
    duplicate_message="Ya existe un tipo de proyecto con ese nombre.",
    empty_message="No hay tipos de proyecto con esos criterios.",
)

TASK_TYPES = CatalogScreen(
    title="Tipos de tarea",
    description="Clasificación de las tareas de los proyectos.",
    singular="tipo de tarea",
    columns=("nombre", "icono", "descripcion", "orden", "estado"),
    fields_template="catalogs/_fields_task_type.html",
    list_endpoint="catalogs.task_types_list",
    new_endpoint="catalogs.task_type_new",
    new_label="Nuevo tipo de tarea",
    edit_endpoint="catalogs.task_type_edit",
    deactivate_endpoint="catalogs.task_type_deactivate",
    activate_endpoint="catalogs.task_type_activate",
    created_message="El tipo de tarea «{name}» fue creado.",
    updated_message="El tipo de tarea «{name}» se actualizó.",
    deactivated_message=(
        "El tipo de tarea «{name}» fue desactivado. Las tareas que ya lo tienen lo conservan."
    ),
    activated_message="El tipo de tarea «{name}» fue reactivado.",
    duplicate_message="Ya existe un tipo de tarea con ese nombre.",
    empty_message="No hay tipos de tarea con esos criterios.",
)

WAIT_REASONS = CatalogScreen(
    title="Motivos de espera",
    description=(
        "Motivos opcionales con los que se puede poner un ticket en espera."
    ),
    singular="motivo de espera",
    columns=("nombre", "descripcion", "texto_libre", "orden", "estado"),
    fields_template="catalogs/_fields_wait_reason.html",
    list_endpoint="catalogs.wait_reasons_list",
    new_endpoint="catalogs.wait_reason_new",
    new_label="Nuevo motivo de espera",
    edit_endpoint="catalogs.wait_reason_edit",
    deactivate_endpoint="catalogs.wait_reason_deactivate",
    activate_endpoint="catalogs.wait_reason_activate",
    created_message="El motivo de espera «{name}» fue creado.",
    updated_message="El motivo de espera «{name}» se actualizó.",
    deactivated_message=(
        "El motivo de espera «{name}» fue desactivado. Ya no se puede elegir "
        "al poner un ticket en espera."
    ),
    activated_message="El motivo de espera «{name}» fue reactivado.",
    duplicate_message="Ya existe un motivo de espera con ese nombre.",
    empty_message="No hay motivos de espera con esos criterios.",
)
