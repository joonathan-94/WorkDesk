"""Los proyectos de demostración: uno por cada forma de trabajo.

Son los mismos equipos, personas y tickets del resto de la demostración: la sucursal que renueva sus
computadores, la red que falla en la bodega, el sistema que la bodega pidió y una certificación
personal. Las fechas son **días hábiles contados desde el día de la carga**: -3 es hace tres y 5,
dentro de cinco. Lo que ya ocurrió (crear, comentar, cambiar de estado) lleva siempre uno negativo.
"""

from dataclasses import dataclass, field

MARCELA, MATIAS = "marcela.rojas", "matias.fuentes"
DIEGO, VALENTINA = "diego.soto", "valentina.pizarro"
FELIPE, FRANCISCA = "felipe.araya", "francisca.munoz"

TODO, DOING, DONE = "Por hacer", "En curso", "Hecha"


@dataclass(frozen=True)
class DemoTask:
    title: str
    # El plan: inicio y término. Un hito solo tiene término, y las de una tarea con subtareas
    # salen de ellas.
    start: int | None = None
    end: int | None = None
    who: tuple[str, ...] = ()
    kind: str = "TAREA"
    priority: str | None = None
    hours: str | None = None
    description: str | None = None
    labels: tuple[str, ...] = ()
    # Por el nombre del campo. Una fecha es un día hábil; una lista, el nombre de su opción.
    values: dict[str, str | int] = field(default_factory=dict)
    steps: tuple[tuple[str, bool], ...] = ()
    tickets: tuple[str, ...] = ()
    assets: tuple[str, ...] = ()
    # A qué tareas del mismo proyecto espera: su título, el tipo y los días de espera.
    waits: tuple[tuple[str, str, int], ...] = ()
    # La historia: cuándo se creó (si no lo dice, con su tarea madre o al día siguiente del
    # proyecto), a qué estados pasó, qué se dijo, cuánto lleva y si está detenida.
    created: int | None = None
    # En qué estado nace; si no lo dice, en el primero de «Por hacer».
    state: str | None = None
    moves: tuple[tuple[int, str], ...] = ()
    # Si la programación no la mueve.
    fixed: bool = False
    comments: tuple[tuple[int, str, str], ...] = ()
    progress: tuple[int, int] | None = None
    blocked: tuple[int, str] | None = None
    children: tuple["DemoTask", ...] = ()


@dataclass(frozen=True)
class DemoView:
    """Una vista compartida. En `params`, «campo:Sede» y «etiqueta:Compras» son los de su proyecto."""

    name: str
    kind: str
    params: dict[str, tuple[str, ...]]


@dataclass(frozen=True)
class DemoProject:
    name: str
    goal: str
    method: str
    kind: str
    lead: str
    members: tuple[str, ...]
    # Cuándo se creó y, en días también, el plan.
    created: int
    start: int
    end: int
    priority: str | None = None
    # Con grupo es de equipo; sin él, privado.
    group: str | None = None
    leads: tuple[str, ...] = ()
    labels: tuple[tuple[str, str], ...] = ()
    fields: tuple[tuple[str, str, str], ...] = ()
    views: tuple[DemoView, ...] = ()
    tasks: tuple[DemoTask, ...] = ()
    favorite_of: tuple[str, ...] = ()


@dataclass(frozen=True)
class DemoTicketTask:
    """Una tarea interna de un ticket de la demostración."""

    ticket: str
    title: str
    who: str
    due: int
    done: bool = False


RENEWAL = DemoProject(
    name="Renovación de equipos de la sucursal",
    goal=(
        "Reemplazar los computadores que ya cumplieron su vida útil en las dos sucursales, sin que "
        "nadie pierda un día de trabajo ni sus archivos."
    ),
    method="CLASICO",
    kind="TI",
    lead=MATIAS,
    leads=(MARCELA,),
    members=(DIEGO, FELIPE, FRANCISCA),
    group="Soporte Usuarios",
    priority="ALTA",
    created=-24,
    start=-20,
    end=20,
    labels=(("Compras", "purple"), ("Instalación", "blue"), ("Espera proveedor", "amber")),
    fields=(
        ("Proveedor", "TEXTO", ""),
        ("Costo", "NUMERO", ""),
        ("Entrega", "FECHA", ""),
        ("Sede", "LISTA", "Lo Marcoleta\nManuel Antonio Matta"),
        ("Aprobada", "CASILLA", ""),
    ),
    views=(
        DemoView(
            "Compras y entregas",
            "tabla",
            {
                "etiqueta": ("etiqueta:Compras",),
                "agrupar": ("campo:Sede",),
                "col": ("estado", "responsable", "termino", "campo:Proveedor", "campo:Costo",
                        "campo:Entrega", "campo:Aprobada"),
            },
        ),
        DemoView("Atrasadas", "lista", {"fecha": ("vencidas",)}),
    ),
    favorite_of=(MARCELA,),
    tasks=(
        DemoTask(
            "Planificación", kind="ENTREGABLE",
            moves=((-20, DOING), (-13, DONE)),
            children=(
                DemoTask(
                    "Levantar los equipos que cumplieron su vida útil", start=-20, end=-17, hours="12",
                    who=(FELIPE,), moves=((-20, DOING), (-17, DONE)),
                    tickets=("inventario-notebooks-csv",),
                    comments=(
                        (-18, FELIPE, "Son cuatro notebooks y dos de escritorio. El inventario ya está al día."),
                    ),
                ),
                DemoTask(
                    "Definir el modelo para cada área", start=-16, end=-14, hours="6", who=(MATIAS,),
                    waits=(("Levantar los equipos que cumplieron su vida útil", "FI", 0),),
                    moves=((-16, DOING), (-14, DONE)),
                    description="Ventas y Bodega: 16 GB de memoria. Proyectos necesita tarjeta gráfica.",
                ),
                DemoTask(
                    "Aprobar el presupuesto", start=-14, end=-13, who=(MARCELA,), priority="ALTA",
                    waits=(("Definir el modelo para cada área", "FF", 1),),
                    moves=((-14, DOING), (-13, DONE)),
                ),
            ),
        ),
        DemoTask(
            "Compra de equipos", kind="ENTREGABLE", moves=((-12, DOING),),
            children=(
                DemoTask(
                    "Pedir las cotizaciones", start=-12, end=-9, hours="4", who=(FELIPE,),
                    labels=("Compras",), moves=((-12, DOING), (-9, DONE)),
                    waits=(("Aprobar el presupuesto", "FI", 0),),
                    values={"Proveedor": "Austral Computación", "Sede": "Lo Marcoleta"},
                    comments=(
                        (-9, FELIPE, "Llegaron las tres. La de Austral es la única con entrega en dos semanas."),
                    ),
                ),
                DemoTask(
                    "Comprar los notebooks de Ventas y Bodega", start=-8, end=0, who=(MARCELA,),
                    priority="ALTA", labels=("Compras",), progress=(-2, 70), moves=((-8, DOING),),
                    waits=(("Pedir las cotizaciones", "FI", 0),),
                    values={
                        "Proveedor": "Austral Computación", "Costo": "4.798.000", "Entrega": 4,
                        "Sede": "Lo Marcoleta", "Aprobada": "si",
                    },
                    steps=(
                        ("Enviar la orden de compra", True),
                        ("Confirmar la fecha de entrega", True),
                        ("Recibir la factura", False),
                    ),
                    comments=(
                        (-3, MARCELA, "@felipe.araya el proveedor confirmó la entrega. ¿Queda lugar en la bodega?"),
                        (-2, FELIPE, "Sí, despejé el estante de la entrada."),
                    ),
                ),
                DemoTask(
                    "Comprar la estación de Proyectos", start=-6, end=-1, who=(FRANCISCA,),
                    labels=("Compras", "Espera proveedor"), progress=(-4, 40), moves=((-6, DOING),),
                    waits=(("Pedir las cotizaciones", "FI", 2),),
                    blocked=(-4, "El proveedor no tiene stock de la tarjeta gráfica"),
                    values={
                        "Proveedor": "Gráfica Sur", "Costo": "2.390.000", "Entrega": 7,
                        "Sede": "Lo Marcoleta", "Aprobada": "si",
                    },
                    tickets=("licencia-autocad",),
                ),
                DemoTask(
                    "Comprar bases y monitores", start=0, end=3, who=(FELIPE,), labels=("Compras",),
                    waits=(("Pedir las cotizaciones", "FI", 0),),
                    values={
                        "Proveedor": "Austral Computación", "Costo": "865.500", "Entrega": 8,
                        "Sede": "Manuel Antonio Matta",
                    },
                ),
            ),
        ),
        DemoTask(
            "Instalación", kind="ENTREGABLE",
            children=(
                DemoTask(
                    "Preparar la imagen con los programas de cada área", start=-3, end=4, hours="16",
                    who=(DIEGO,), labels=("Instalación",), progress=(-1, 50), moves=((-3, DOING),),
                    waits=(("Comprar los notebooks de Ventas y Bodega", "II", 5),),
                    steps=(
                        ("Windows y controladores", True),
                        ("Office, antivirus y VPN", True),
                        ("Programa de planos", False),
                        ("Prueba en un equipo limpio", False),
                    ),
                ),
                DemoTask(
                    "Renovar NB-0104 (bodega)", start=5, end=6, who=(DIEGO,), labels=("Instalación",),
                    values={"Sede": "Lo Marcoleta"}, assets=("NB-0104", "NB-0112"),
                    waits=(
                        ("Preparar la imagen con los programas de cada área", "FI", 0),
                        ("Comprar los notebooks de Ventas y Bodega", "FI", 0),
                    ),
                    tickets=("respaldo-notebook",),
                    description="Respaldar primero los archivos: el equipo se apaga solo.",
                ),
                DemoTask(
                    "Renovar NB-0101 (Contabilidad)", start=6, end=7, who=(DIEGO,),
                    labels=("Instalación",), values={"Sede": "Manuel Antonio Matta"},
                    assets=("NB-0101",), waits=(("Renovar NB-0104 (bodega)", "II", 1),),
                ),
                DemoTask(
                    # Se acordó con la bodega: no se mueve sola.
                    "Renovar PC-0201 (bodega)", start=8, end=9, labels=("Instalación",), fixed=True,
                    values={"Sede": "Lo Marcoleta"}, assets=("PC-0201",),
                    waits=(
                        ("Renovar NB-0101 (Contabilidad)", "FI", 0),
                        ("Comprar bases y monitores", "FI", 0),
                    ),
                ),
                DemoTask(
                    "Acompañar a cada persona el primer día", start=5, end=16, who=(FELIPE, DIEGO),
                    waits=(("Renovar NB-0104 (bodega)", "II", 0),),
                ),
            ),
        ),
        DemoTask("Borrar los discos y dar de baja los equipos antiguos", start=16, end=20, who=(FRANCISCA,),
                 # Un día antes de lo que debería: el Gantt lo muestra como no cumplida.
                 assets=("NB-0106",), waits=(("Acompañar a cada persona el primer día", "FI", 0),)),
        DemoTask("Entrega final a las sucursales", kind="HITO", end=20, who=(MARCELA,),
                 waits=(("Renovar PC-0201 (bodega)", "FI", 0),
                        ("Borrar los discos y dar de baja los equipos antiguos", "FI", 0))),
    ),
)

NETWORK = DemoProject(
    name="Mejoras de la red y el wifi",
    goal="Terminar con los cortes de la bodega y la sala de reuniones, un problema a la vez.",
    method="KANBAN",
    kind="INFRAESTRUCTURA",
    lead=MARCELA,
    members=(VALENTINA, DIEGO),
    group="Soporte Redes",
    priority="MEDIA",
    created=-32,
    start=-30,
    end=30,
    labels=(("Wifi", "blue"), ("Cableado", "slate"), ("Seguridad", "purple")),
    fields=(("Sede", "LISTA", "Lo Marcoleta\nManuel Antonio Matta"),),
    tasks=(
        DemoTask("Medir la señal en las dos sucursales", start=-29, end=-25, who=(VALENTINA,), created=-30,
                 labels=("Wifi",), moves=((-29, DOING), (-25, DONE))),
        DemoTask("Ordenar y rotular el gabinete de la bodega", start=-22, end=-18, who=(DIEGO,), created=-26,
                 labels=("Cableado",), values={"Sede": "Lo Marcoleta"}, moves=((-22, DOING), (-18, DONE))),
        DemoTask("Cambiar la clave del wifi de visitas", start=-9, end=-8, who=(VALENTINA,), created=-12,
                 labels=("Wifi", "Seguridad"), tickets=("wifi-visitas-clave",),
                 moves=((-9, DOING), (-8, DONE))),
        DemoTask(
            "Instalar un segundo punto de acceso en la bodega", start=-6, end=1, who=(VALENTINA,), created=-15,
            priority="ALTA", labels=("Wifi",), values={"Sede": "Lo Marcoleta"}, progress=(-2, 60),
            moves=((-6, DOING),), tickets=("wifi-bodega", "wifi-bodega-otra-vez"), assets=("RED-0702",),
            steps=(("Pasar el cable hasta el techo", True), ("Montar el equipo", True), ("Probar con la pistola lectora", False)),
            comments=((-2, VALENTINA, "El equipo ya está montado. Falta probarlo con la bodega funcionando."),),
        ),
        DemoTask(
            "Reemplazar el switch de la bodega", start=-4, end=-1, who=(DIEGO,), created=-10,
            priority="CRITICA", labels=("Cableado",), values={"Sede": "Lo Marcoleta"}, progress=(-3, 30),
            moves=((-4, DOING),), tickets=("switch-bodega-puertos",), assets=("RED-0701",),
            blocked=(-2, "Hay que cortar la red un sábado y falta la autorización de la bodega"),
            comments=((-2, DIEGO, "@marcela.rojas ¿me ayudas a coordinar el corte con Ignacio?"),),
        ),
        DemoTask("Punto de red en la sala de reuniones", start=-1, end=2, who=(VALENTINA,), created=-5,
                 labels=("Cableado",), tickets=("punto-red-sala-reuniones",), moves=((-1, DOING),),
                 values={"Sede": "Manuel Antonio Matta"}),
        DemoTask("Mejorar la señal de la sala de reuniones", start=3, end=6, who=(VALENTINA,), created=-4,
                 priority="ALTA", labels=("Wifi",), tickets=("cobertura-wifi-reuniones",),
                 waits=(("Punto de red en la sala de reuniones", "FI", 0),),
                 values={"Sede": "Manuel Antonio Matta"}),
        DemoTask("Separar la red de visitas de la interna", start=6, end=10, who=(DIEGO,), created=-8,
                 waits=(("Reemplazar el switch de la bodega", "FI", 0),),
                 labels=("Seguridad",)),
        DemoTask("Renovar la garantía del punto de acceso", end=8, created=-3, labels=("Wifi",),
                 assets=("RED-0702",)),
        DemoTask("Avisar cuando se cae un enlace", created=-7, state="Ideas", labels=("Seguridad",)),
        DemoTask("Plano de la red de cada sucursal", created=-6, state="Ideas", labels=("Cableado",)),
    ),
)

INVENTORY = DemoProject(
    name="Sistema de inventario de la bodega",
    goal="Que la bodega sepa qué tiene y dónde está, sin la planilla que hoy se corrige a mano.",
    method="SCRUM",
    kind="DESARROLLO",
    lead=FRANCISCA,
    members=(MARCELA, FELIPE),
    created=-28,
    start=-25,
    end=35,
    labels=(("Interfaz", "blue"), ("Datos", "purple"), ("Terreno", "green")),
    fields=(
        ("Módulo", "LISTA", "Productos\nMovimientos\nInformes"),
        ("Versión", "TEXTO", ""),
        ("Probada por", "PERSONA", ""),
    ),
    views=(DemoView("Por módulo", "tabla", {"agrupar": ("campo:Módulo",)}),),
    favorite_of=(FRANCISCA,),
    tasks=(
        DemoTask(
            "Productos", kind="EPICA", created=-26, values={"Módulo": "Productos"},
            moves=((-25, DOING), (-6, DONE)),
            children=(
                DemoTask("Como bodeguero, quiero buscar un producto por su código", kind="HISTORIA",
                         start=-25, end=-20, hours="10", who=(FRANCISCA,), labels=("Interfaz",),
                         values={"Módulo": "Productos", "Versión": "0.1", "Probada por": FELIPE},
                         moves=((-25, DOING), (-21, "En pruebas"), (-20, DONE))),
                DemoTask("Cargar los productos desde la planilla actual", start=-19, end=-14, hours="14",
                         who=(FRANCISCA,), labels=("Datos",),
                         values={"Módulo": "Productos", "Versión": "0.1", "Probada por": FELIPE},
                         moves=((-19, DOING), (-15, "En pruebas"), (-14, DONE)),
                         comments=((-14, FELIPE, "Revisé 50 productos al azar y coinciden con el estante."),)),
                DemoTask("Los códigos con cero inicial se guardan sin el cero", kind="ERROR", start=-9, end=-6,
                         hours="3", who=(FRANCISCA,), priority="ALTA", created=-10, labels=("Datos",),
                         values={"Módulo": "Productos", "Versión": "0.2", "Probada por": FELIPE},
                         moves=((-9, DOING), (-7, "En pruebas"), (-6, DONE))),
            ),
        ),
        DemoTask(
            "Movimientos", kind="EPICA", created=-20, values={"Módulo": "Movimientos"},
            moves=((-12, DOING),),
            children=(
                DemoTask("Como bodeguero, quiero registrar una entrada con la pistola lectora",
                         kind="HISTORIA", start=-12, end=-2, hours="18", who=(FRANCISCA,), progress=(-3, 90),
                         labels=("Interfaz", "Terreno"), assets=("PER-0601",), tickets=("pistola-lectora",),
                         values={"Módulo": "Movimientos", "Versión": "0.2", "Probada por": FELIPE},
                         moves=((-12, DOING), (-3, "En pruebas"))),
                DemoTask("Como bodeguero, quiero registrar una salida con su destino", kind="HISTORIA",
                         start=-5, end=4, hours="12", who=(FRANCISCA,), progress=(-1, 35), labels=("Interfaz",),
                         values={"Módulo": "Movimientos", "Versión": "0.2"}, moves=((-5, DOING),),
                         waits=(("Como bodeguero, quiero registrar una entrada con la pistola lectora", "II", 3),)),
                DemoTask("La salida acepta más unidades de las que hay", kind="ERROR", start=1, end=3, hours="4",
                         who=(FRANCISCA,), priority="ALTA", created=-2, labels=("Datos",),
                         values={"Módulo": "Movimientos", "Versión": "0.2"},
                         description="Con 3 unidades en el estante se puede registrar una salida de 5."),
                DemoTask("Usar la tableta para inventariar en terreno", kind="MEJORA", start=6, end=12,
                         hours="16", who=(FELIPE,), labels=("Terreno",), assets=("TAB-0511",),
                         values={"Módulo": "Movimientos", "Versión": "0.3"},
                         waits=(("Como bodeguero, quiero registrar una salida con su destino", "FI", 0),
                                ("La salida acepta más unidades de las que hay", "FI", 0))),
            ),
        ),
        DemoTask(
            "Informes", kind="EPICA", created=-20, state="Por planificar", values={"Módulo": "Informes"},
            children=(
                DemoTask("Como jefe de bodega, quiero saber qué productos se están acabando", kind="HISTORIA",
                         state="Por planificar", hours="10", labels=("Datos",), values={"Módulo": "Informes"}),
                DemoTask("Exportar el inventario a Excel", kind="MEJORA", state="Por planificar", hours="5",
                         values={"Módulo": "Informes"}),
            ),
        ),
        DemoTask("Primera versión en uso en la bodega", kind="HITO", end=15, who=(FRANCISCA,), created=-20,
                 waits=(("Usar la tableta para inventariar en terreno", "FI", 0),)),
    ),
)

CERTIFICATION = DemoProject(
    name="Certificación de redes",
    goal="Rendir el examen con todos los temas estudiados y dos ensayos aprobados.",
    method="PERSONAL",
    kind="PERSONAL",
    lead=VALENTINA,
    members=(),
    created=-19,
    start=-18,
    end=25,
    labels=(("Teoría", "slate"), ("Práctica", "green")),
    favorite_of=(VALENTINA,),
    tasks=(
        DemoTask("Inscribirse y pagar el examen", start=-18, end=-17, who=(VALENTINA,),
                 moves=((-18, DOING), (-17, DONE))),
        DemoTask("Estudiar direccionamiento y subredes", start=-16, end=-8, hours="12", who=(VALENTINA,),
                 labels=("Teoría",), moves=((-16, DOING), (-8, DONE)),
                 waits=(("Inscribirse y pagar el examen", "FI", 0),)),
        DemoTask("Estudiar redes inalámbricas", start=-7, end=0, hours="10", who=(VALENTINA,),
                 labels=("Teoría",), progress=(-1, 75), moves=((-7, DOING),),
                 waits=(("Estudiar direccionamiento y subredes", "FI", 0),),
                 steps=(("Canales y bandas", True), ("Seguridad", True), ("Diseño de cobertura", True), ("Ejercicios", False))),
        DemoTask("Practicar VLAN con el switch de pruebas", start=1, end=8, hours="8", who=(VALENTINA,),
                 labels=("Práctica",), waits=(("Estudiar redes inalámbricas", "FI", 0),)),
        DemoTask("Primer ensayo del examen", start=10, end=10, hours="3", who=(VALENTINA,), labels=("Práctica",),
                 waits=(("Practicar VLAN con el switch de pruebas", "FI", 0),)),
        DemoTask("Repasar lo que falló y repetir el ensayo", start=11, end=18, who=(VALENTINA,), labels=("Práctica",),
                 waits=(("Primer ensayo del examen", "FI", 0),)),
        DemoTask("Rendir el examen", kind="HITO", end=22, who=(VALENTINA,),
                 waits=(("Repasar lo que falló y repetir el ensayo", "FI", 0),)),
    ),
)

DEMO_PROJECTS = (RENEWAL, NETWORK, INVENTORY, CERTIFICATION)

DEMO_TICKET_TASKS = (
    DemoTicketTask("switch-piso-2-caido", "Revisar la fuente de poder del switch", VALENTINA, -1, done=True),
    DemoTicketTask("switch-piso-2-caido", "Conseguir un switch de reemplazo", DIEGO, 1),
    DemoTicketTask("migracion-servidor-archivos", "Copiar las carpetas de Finanzas", DIEGO, 0, done=True),
    DemoTicketTask("migracion-servidor-archivos", "Revisar los permisos con cada área", VALENTINA, 2),
    DemoTicketTask("migracion-servidor-archivos", "Apagar el servidor antiguo", DIEGO, 5),
)
