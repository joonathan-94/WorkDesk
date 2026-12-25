"""Los equipos de demostración: qué son, quién los tiene y qué tickets les tocaron.

Cuentan la misma historia que los tickets de `demo_tickets_data.py`: el notebook de Andrés que se
calentaba está en reparación y ya tiene uno nuevo, y la impresora de Contabilidad acumuló tantas
fallas que conviene reemplazarla. Todas las fechas son relativas al día en que se cargan.
"""

from dataclasses import dataclass

MARCOLETA = "Suc Lo Marcoleta"
MATTA = "Suc Manuel Antonio Matta"


@dataclass(frozen=True)
class DemoHolder:
    """Quién tuvo el equipo, desde hace cuántos días y, si lo devolvió, hasta cuándo."""

    username: str
    since: int
    until: int | None = None
    reason: str | None = None


@dataclass(frozen=True)
class DemoAsset:
    code: str
    kind: str
    brand: str
    model: str
    serial: str
    # Meses desde la entrega; la garantía y la vida útil se cuentan desde ese día.
    delivered: int
    life: int | None = None
    warranty: int | None = None
    # Días que faltan para que termine la garantía (en lugar de `warranty`).
    warranty_in_days: int | None = None
    location: str | None = None
    system: str | None = None
    processor: str | None = None
    memory: str | None = None
    ip: str | None = None
    notes: str | None = None
    holders: tuple[DemoHolder, ...] = ()
    # La condición en que queda después de las entregas y devoluciones.
    condition: str = "OPERATIVO"
    # Hace cuántos días se dio de baja, y por qué.
    retired: int | None = None
    retired_reason: str | None = None
    # Las claves de sus tickets en `demo_tickets_data.py`.
    tickets: tuple[str, ...] = ()


DEMO_ASSETS = (
    # --- Notebooks -------------------------------------------------------------------------
    DemoAsset(
        "NB-0101", "PORTATIL", "Dell", "Latitude 5420", "DL5420-7K2P9",
        delivered=38, life=48, warranty=36, location=MATTA,
        system="Windows 11 Pro", processor="Intel Core i5-1145G7", memory="8 GB",
        ip="192.168.20.31",
        holders=(DemoHolder("lorena.torres", 1150),),
        tickets=("computador-lento", "error-sistema-contable-log"),
    ),
    DemoAsset(
        "NB-0102", "PORTATIL", "Lenovo", "ThinkPad E14", "LNE14-4M8Q1",
        delivered=26, life=48, warranty=36, location=MARCOLETA,
        system="Windows 11 Pro", processor="Intel Core i5-1235U", memory="16 GB",
        ip="192.168.10.42",
        holders=(
            DemoHolder("constanza.herrera", 780, 300, "Cambio de puesto"),
            DemoHolder("sebastian.vargas", 300),
        ),
        tickets=("pantalla-azul",),
    ),
    DemoAsset(
        "NB-0103", "PORTATIL", "HP", "ProBook 440 G8", "HP440-2T6R3",
        delivered=41, life=48, warranty=36, location=MATTA,
        system="Windows 11 Pro", processor="Intel Core i5-1135G7", memory="8 GB",
        ip="192.168.20.35",
        holders=(DemoHolder("constanza.herrera", 299),),
        tickets=("notebook-sin-bateria",),
    ),
    DemoAsset(
        "NB-0104", "PORTATIL", "HP", "ProBook 440 G7", "HP440-9B1X7",
        delivered=52, life=48, warranty=36, location=MARCOLETA,
        system="Windows 10 Pro", processor="Intel Core i5-10210U", memory="8 GB",
        ip="192.168.10.57",
        notes="Se reemplaza por el NB-0112.",
        holders=(DemoHolder("ignacio.molina", 1570),),
        tickets=("respaldo-notebook", "cargador-notebook-bodega"),
    ),
    DemoAsset(
        "NB-0105", "PORTATIL", "Dell", "Latitude 5440", "DL5440-3C5V8",
        delivered=14, life=48, warranty=36, location=MATTA,
        system="Windows 11 Pro", processor="Intel Core i5-1345U", memory="16 GB",
        ip="192.168.20.38",
        holders=(DemoHolder("paula.contreras", 420),),
    ),
    DemoAsset(
        "NB-0106", "PORTATIL", "Lenovo", "ThinkPad P52", "LNP52-6H3D2",
        delivered=62, life=60, warranty=36, location=MARCOLETA,
        system="Windows 10 Pro", processor="Intel Core i7-8750H", memory="16 GB",
        notes="Se apaga por temperatura: en revisión del ventilador y la pasta térmica.",
        holders=(
            DemoHolder("andres.silva", 1800, 9, "Se calienta y se apaga con el programa de planos"),
        ),
        condition="EN_REPARACION",
        tickets=("notebook-sobrecalentamiento", "notebook-lento-proyectos"),
    ),
    DemoAsset(
        "NB-0107", "PORTATIL", "Lenovo", "ThinkPad P16s", "LNP16-8W4N5",
        delivered=1, life=60, warranty=36, location=MARCOLETA,
        system="Windows 11 Pro", processor="Intel Core i7-1360P", memory="32 GB",
        ip="192.168.10.61",
        notes="Reemplaza al NB-0106. Lleva el programa de planos.",
        holders=(DemoHolder("andres.silva", 9),),
        tickets=("impresora-notebook-nuevo",),
    ),
    DemoAsset(
        "NB-0108", "PORTATIL", "Dell", "Latitude 5440", "DL5440-1F7J4",
        delivered=14, life=48, warranty=36,
        system="Windows 11 Pro", processor="Intel Core i5-1345U", memory="16 GB",
        holders=(DemoHolder("diego.soto", 415),),
    ),
    DemoAsset(
        "NB-0109", "PORTATIL", "Dell", "Latitude 5440", "DL5440-5S9L6",
        delivered=14, life=48, warranty=36,
        system="Windows 11 Pro", processor="Intel Core i5-1345U", memory="16 GB",
        holders=(DemoHolder("valentina.pizarro", 415),),
    ),
    DemoAsset(
        "NB-0110", "PORTATIL", "Dell", "Latitude 7440", "DL7440-2G8Z1",
        delivered=14, life=48, warranty=36,
        system="Windows 11 Pro", processor="Intel Core i7-1365U", memory="16 GB",
        holders=(DemoHolder("marcela.rojas", 415),),
    ),
    DemoAsset(
        "NB-0111", "PORTATIL", "HP", "ProBook 450 G6", "HP450-7Q3M9",
        delivered=70, life=48, warranty=36,
        system="Windows 10 Pro", processor="Intel Core i5-8265U", memory="8 GB",
        holders=(DemoHolder("felipe.araya", 2000, 415),),
        retired=400, retired_reason="La placa falló y repararla costaba más que reemplazarlo",
    ),
    DemoAsset(
        "NB-0112", "PORTATIL", "Dell", "Latitude 5450", "DL5450-4R6K8",
        delivered=1, life=48, warranty=36, location=MARCOLETA,
        system="Windows 11 Pro", processor="Intel Core Ultra 5 125U", memory="16 GB",
        notes="Reservado para la bodega, en reemplazo del NB-0104.",
    ),
    # --- Computadores de escritorio y monitores --------------------------------------------
    DemoAsset(
        "PC-0201", "ESCRITORIO", "HP", "ProDesk 400 G6", "HPD40-3J5T7",
        delivered=50, life=60, warranty=36, location=MARCOLETA,
        system="Windows 10 Pro", processor="Intel Core i5-9500", memory="8 GB",
        ip="192.168.10.20",
        holders=(DemoHolder("ignacio.molina", 1500),),
        tickets=("computador-bodega-ruido",),
    ),
    DemoAsset(
        "PC-0202", "ESCRITORIO", "Lenovo", "ThinkCentre M70q", "LNM70-8P2C4",
        delivered=30, life=60, warranty=36, location=MATTA,
        system="Windows 11 Pro", processor="Intel Core i5-10400T", memory="8 GB",
        notes="Computador de la recepción. No enciende: se envió a garantía.",
        holders=(DemoHolder("constanza.herrera", 890, 2, "No enciende"),),
        condition="EN_REPARACION",
        tickets=("pc-no-enciende-recepcion",),
    ),
    DemoAsset(
        "MON-0301", "MONITOR", "Samsung", "S24R350", "SM24R-6D9F1",
        delivered=35, life=72, warranty_in_days=20, location=MATTA,
        holders=(DemoHolder("paula.contreras", 1060),),
        tickets=("monitor-sin-imagen", "monitor-parpadea-escritorio"),
    ),
    DemoAsset(
        "MON-0302", "MONITOR", "LG", "24MP400", "LG24M-1Y4H8",
        delivered=28, life=72, warranty=24, location=MATTA,
        holders=(DemoHolder("constanza.herrera", 840),),
        tickets=("monitor-parpadea",),
    ),
    # --- Impresoras ------------------------------------------------------------------------
    DemoAsset(
        "IMP-0401", "IMPRESORA", "HP", "LaserJet Pro M404dn", "HP404-5N8B2",
        delivered=44, life=60, warranty=12, location=MATTA, ip="192.168.20.200",
        notes="Impresora de Contabilidad, en el pasillo.",
        holders=(DemoHolder("lorena.torres", 1330),),
        tickets=(
            "impresora-no-imprime",
            "impresora-finanzas-atascada",
            "impresora-contabilidad-atasco",
        ),
    ),
    DemoAsset(
        "IMP-0402", "IMPRESORA", "Brother", "MFC-L5750DW", "BR575-7X3G6",
        delivered=33, life=60, warranty=24, location=MATTA, ip="192.168.20.201",
        notes="Multifuncional de Recursos humanos.",
        holders=(DemoHolder("paula.contreras", 990),),
        tickets=("impresora-contratos", "scanner-rrhh"),
    ),
    DemoAsset(
        "IMP-0403", "IMPRESORA", "Kyocera", "ECOSYS M2540dn", "KY254-2V9R4",
        delivered=2, life=60, warranty=24, location=MATTA, ip="192.168.20.202",
        notes="Multifuncional de Administración. Reemplaza a la IMP-0390.",
        holders=(DemoHolder("constanza.herrera", 32),),
        tickets=("impresora-nueva-administracion",),
    ),
    DemoAsset(
        "IMP-0390", "IMPRESORA", "HP", "LaserJet P2055dn", "HP205-9L1W5",
        delivered=110, life=60, warranty=12, location=MATTA,
        holders=(DemoHolder("constanza.herrera", 1200, 32, "Reemplazada por la IMP-0403"),),
        retired=30, retired_reason="Reemplazada por la IMP-0403",
    ),
    DemoAsset(
        "IMP-0404", "IMPRESORA", "Epson", "EcoTank L6270", "EP627-4K7S3",
        delivered=22, life=48, warranty=24, location=MARCOLETA, ip="192.168.10.200",
        notes="Impresora de Proyectos.",
        holders=(DemoHolder("andres.silva", 660),),
        tickets=("impresora-proyectos-a-nombre-de",),
    ),
    DemoAsset(
        "IMP-0405", "IMPRESORA", "Zebra", "ZD421", "ZB421-8E2P7",
        delivered=17, life=60, warranty=24, location=MARCOLETA, ip="192.168.10.201",
        notes="Etiquetas de despacho.",
        holders=(DemoHolder("ignacio.molina", 510),),
        tickets=("etiquetas-despacho",),
    ),
    # --- Teléfonos, tabletas y periféricos -------------------------------------------------
    DemoAsset(
        "TEL-0501", "TELEFONO", "Yealink", "T31P", "YL31P-3A6U9",
        delivered=31, life=72, warranty=24, location=MATTA, ip="192.168.20.110",
        holders=(DemoHolder("constanza.herrera", 930),),
        tickets=("telefono-sin-tono",),
    ),
    DemoAsset(
        "TEL-0502", "TELEFONO", "Samsung", "Galaxy A54", "SMA54-7B4Q2",
        delivered=19, life=36, warranty=24, system="Android 14", memory="8 GB",
        holders=(DemoHolder("sebastian.vargas", 570),),
        tickets=("correo-celular",),
    ),
    DemoAsset(
        "TEL-0503", "TELEFONO", "Motorola", "Moto G54", "MTG54-1H8N6",
        delivered=16, life=36, warranty=12, system="Android 14", memory="8 GB",
        notes="Se perdió en un despacho. La línea está bloqueada.",
        holders=(DemoHolder("ignacio.molina", 480, 60, "Extraviado en un despacho"),),
        condition="EXTRAVIADO",
    ),
    DemoAsset(
        "TAB-0511", "TABLETA", "Samsung", "Galaxy Tab A9+", "SMTA9-5M3J8",
        delivered=8, life=36, warranty=12, location=MARCOLETA, system="Android 14",
        memory="4 GB", notes="Para inventarios y visitas a terreno: se presta por el día.",
    ),
    DemoAsset(
        "PER-0601", "PERIFERICO", "Honeywell", "Voyager 1450g", "HW145-9R7D3",
        delivered=17, life=60, warranty=36, location=MARCOLETA,
        notes="Lector de códigos de la bodega.",
        holders=(DemoHolder("ignacio.molina", 510),),
        tickets=("pistola-lectora",),
    ),
    # --- Infraestructura -------------------------------------------------------------------
    DemoAsset(
        "RED-0701", "RED", "Cisco", "CBS250-24T-4G", "CS250-6T1V4",
        delivered=39, life=84, warranty=60, location=MARCOLETA, ip="192.168.10.2",
        notes="Switch principal de la sucursal: bodega y sala de ventas.",
        holders=(DemoHolder("valentina.pizarro", 1180),),
        tickets=("switch-intermitencia", "switch-bodega-puertos"),
    ),
    DemoAsset(
        "RED-0702", "RED", "Ubiquiti", "UniFi U6 Lite", "UB6LT-2C8X5",
        delivered=24, life=60, warranty_in_days=12, location=MARCOLETA, ip="192.168.10.5",
        notes="Punto de acceso wifi de la bodega.",
        holders=(DemoHolder("valentina.pizarro", 720),),
        tickets=("wifi-bodega",),
    ),
    DemoAsset(
        "SRV-0801", "SERVIDOR", "Dell", "PowerEdge T340", "DLT34-4Z9K1",
        delivered=61, life=60, warranty=36, location=MATTA, ip="192.168.20.10",
        system="Windows Server 2019", processor="Intel Xeon E-2224", memory="32 GB",
        notes="Servidor de archivos. Sus carpetas se están migrando al servidor nuevo.",
        holders=(DemoHolder("francisca.munoz", 1830),),
        tickets=("disco-lleno-servidor", "migracion-servidor-archivos"),
    ),
    DemoAsset(
        "OTR-0901", "OTRO", "APC", "Smart-UPS 1500", "AP150-8S5F7",
        delivered=36, life=60, warranty=24, location=MARCOLETA,
        notes="UPS de la bodega.",
        holders=(DemoHolder("valentina.pizarro", 1080),),
        tickets=("ups-bodega-mantencion",),
    ),
    DemoAsset(
        "OTR-0902", "OTRO", "Epson", "PowerLite E20", "EPE20-3W6M2",
        delivered=20, life=60, warranty=24, location=MARCOLETA,
        notes="Proyector de la sala chica.",
        tickets=("proyector-sala-chica",),
    ),
)
