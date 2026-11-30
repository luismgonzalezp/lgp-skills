"""Genera fixtures/actas-grande/ (80 actas ficticias 2023-2025) y tools/actas_grande_truth.json.

Empresa ficticia: Nautilia Renovables Demo S.L. Todo es determinista (semilla fija; si la
semilla no cumple los márgenes de unicidad de L04 se prueba la siguiente, también fija).
Uso: python gen_actas_grande.py
"""
import datetime as dt
import json
import random
import shutil
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
OUT = RAIZ / "fixtures" / "actas-grande"
TRUTH = RAIZ / "tools" / "actas_grande_truth.json"

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]

# nombre, cargo, afinidad de tipos de decisión
PERSONAS = [
    ("Casilda Mendizábal Ferro", "Dirección General"),
    ("Ezequiel Barrantes Olmo", "Dirección Financiera"),
    ("Leocadia Quintana Sáez", "Dirección de Operaciones"),
    ("Aurelio Tejedor Barral", "Dirección Comercial"),
    ("Presentación Arjona Vela", "Dirección de Personas"),
    ("Baltasar Cordero Nieto", "Dirección de Tecnología"),
    ("Ximena Landaluce Prat", "Dirección de Ingeniería"),
    ("Teodosio Ballesteros Ugarte", "Dirección de Compras"),
    ("Rosendo Zubiri Caballé", "Responsable de Seguridad y Salud"),
]
NOMBRES = [p[0] for p in PERSONAS]


def corto(n):
    p = n.split()
    return "%s. %s" % (p[0][0], p[1])


def fl(d):
    return "%d de %s de %d" % (d.day, MESES[d.month - 1], d.year)


def fin_de_mes(y, m):
    return (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))


# ------------------------------------------------------------------ pools de claves únicas
SIL1 = ["Sol", "Arc", "Bri", "Cier", "Dal", "Eol", "Fer", "Gal", "Hel", "Ibe", "Kal", "Lum", "Mar",
        "Nor", "Orb", "Pol", "Qua", "Ren", "Sel", "Tor", "Uni", "Val", "Xan", "Zef", "Alt", "Bor"]
SIL2 = ["vex", "anta", "lux", "zon", "ira", "ora", "tek", "mar", "dix", "ona", "ex", "ium", "ara", "ent"]
LUG1 = ["Val", "Monte", "Villa", "Peña", "Fuente", "Torre", "Casa", "Cerro", "Prado", "Cuesta"]
LUG2 = ["olmedo", "seco", "alta", "verde", "blanca", "ferrada", "nueva", "sorda", "umbría", "llana", "grande"]
CIUDADES = ["Albacete", "Badajoz", "Burgos", "Cáceres", "Castellón", "Ciudad Real", "Córdoba", "Cuenca",
            "Girona", "Granada", "Huelva", "Jaén", "León", "Lleida", "Logroño", "Murcia", "Ourense",
            "Pamplona", "Salamanca", "Santander", "Segovia", "Teruel", "Toledo", "Valladolid", "Zamora"]
CONCEPTOS = ["drones de inspección", "almacenamiento en baterías", "flota de furgonetas eléctricas",
             "sala de formación", "monitorización remota", "laboratorio de pruebas", "marquesinas solares",
             "software de planificación", "repuestos críticos", "cubierta del almacén", "cargadores de vehículos",
             "ciberseguridad industrial", "señalización de obra", "equipos de altura", "estación meteorológica",
             "impresión de planos", "mejora de la climatización", "plataforma de licitaciones",
             "seguro de obra", "sistema de videovigilancia", "grúas autopropulsadas", "oficina de Sevilla",
             "app de partes de trabajo", "gestión documental", "certificación energética", "cuadros eléctricos",
             "banco de pruebas de inversores", "campaña en ferias", "revisión de la nave", "stock de módulos"]
TEMAS = ["trabajos en altura", "primeros auxilios", "soldadura de campo", "protocolos de ciberseguridad",
         "gestión de proyectos", "inglés técnico", "normativa de baja tensión", "conducción eficiente",
         "atención al cliente", "prevención de riesgos eléctricos", "lectura de planos", "uso de drones",
         "gestión de la energía", "liderazgo de equipos", "excel avanzado", "legislación de autoconsumo"]
CERTS = ["ISO 9001", "ISO 14001", "ISO 45001", "ISO 27001", "ISO 50001", "sello de huella de carbono",
         "certificado de instalador autorizado", "homologación de proveedor de red"]
COMPONENTES = ["inversores", "módulos fotovoltaicos", "estructuras de fijación", "cableado de continua",
               "baterías", "transformadores", "seguidores solares", "equipos de protección"]
PERFILES = ["técnicos de instalación", "técnicos de mantenimiento", "ingenieros de proyecto",
            "comerciales", "peones especialistas", "delineantes", "supervisores de obra"]

_usadas = set()


def unica(rnd, gen):
    for _ in range(500):
        k = gen()
        if k not in _usadas:
            _usadas.add(k)
            return k
    raise RuntimeError("pool agotado")


def marca(rnd):
    return unica(rnd, lambda: rnd.choice(SIL1) + rnd.choice(SIL2))


def lugar(rnd):
    return unica(rnd, lambda: rnd.choice(LUG1) + rnd.choice(LUG2))


# ------------------------------------------------------------------ tipos de decisión
# cada tipo devuelve dict(key, inf, nom, area, afin) ; afin = indices de personas con más peso
def tipo(rnd, nombre=None):
    try:
        return _tipo(rnd, nombre)
    except RuntimeError:
        return _tipo(rnd, rnd.choice(["proveedor", "parque", "oferta", "herramienta", "cliente"]))


def _tipo(rnd, nombre=None):
    t = nombre or rnd.choice(["proveedor", "parque", "oferta", "contratacion", "formacion", "herramienta",
                              "partida", "certificacion", "cliente", "proveedor", "parque", "partida"])
    if t == "proveedor":
        k = marca(rnd)
        c = rnd.choice(COMPONENTES)
        return dict(t=t, key=k, inf="cambiar el proveedor de %s a %s" % (c, k),
                    nom="el cambio de proveedor de %s a %s" % (c, k), area="Compras", afin=[7, 2, 6])
    if t == "parque":
        k = lugar(rnd)
        mw = rnd.choice([2, 4, 5, 8, 12, 20, 35])
        return dict(t=t, key=k, inf="iniciar la construcción del parque solar de %s (%d MWp)" % (k, mw),
                    nom="el inicio de las obras del parque solar de %s (%d MWp)" % (k, mw),
                    area="Ingeniería y obra", afin=[6, 2, 0])
    if t == "oferta":
        k = lugar(rnd)
        return dict(t=t, key=k, inf="presentar oferta para el concurso de %s" % k,
                    nom="la presentación de oferta al concurso de %s" % k, area="Comercial", afin=[3, 0, 6])
    if t == "contratacion":
        k = unica(rnd, lambda: rnd.choice(CIUDADES))
        n = rnd.choice([1, 2, 2, 3, 4])
        p = rnd.choice(PERFILES)
        return dict(t=t, key=k, inf="incorporar a %d %s en la delegación de %s" % (n, p, k),
                    nom="la incorporación de %d %s en la delegación de %s" % (n, p, k),
                    area="Personas y organización", afin=[4, 2, 0])
    if t == "formacion":
        k = unica(rnd, lambda: rnd.choice(TEMAS))
        return dict(t=t, key=k, inf="organizar un curso de %s para toda la plantilla de obra" % k,
                    nom="un curso de %s para la plantilla de obra" % k,
                    area="Personas y organización", afin=[4, 8, 2])
    if t == "herramienta":
        k = marca(rnd) + "Soft"
        return dict(t=t, key=k, inf="implantar la herramienta %s" % k, nom="la implantación de la herramienta %s" % k,
                    area="Tecnología", afin=[5, 1, 6])
    if t == "partida":
        k = unica(rnd, lambda: rnd.choice(CONCEPTOS))
        imp = rnd.choice([8, 12, 15, 18, 24, 30, 45, 60, 85]) * 1000
        return dict(t=t, key=k, inf="aprobar una partida de %s EUR para %s" % (f"{imp:,}".replace(",", "."), k),
                    nom="una partida de %s EUR para %s" % (f"{imp:,}".replace(",", "."), k),
                    area="Finanzas", afin=[1, 7, 0])
    if t == "certificacion":
        k = unica(rnd, lambda: rnd.choice(CERTS))
        return dict(t=t, key=k, inf="iniciar el proceso para obtener la certificación %s" % k,
                    nom="el proceso de certificación %s" % k, area="Operaciones", afin=[2, 8, 0])
    if t == "cliente":
        k = marca(rnd) + " Energía"
        return dict(t=t, key=k, inf="firmar el contrato marco de mantenimiento con %s" % k,
                    nom="el contrato marco de mantenimiento con %s" % k, area="Comercial", afin=[3, 0, 2])
    raise ValueError(t)


# ------------------------------------------------------------------ frases de decisión
def plazo_txt(rnd, base, dl):
    """Redacta el plazo de formas distintas; devuelve el texto (la fecha real es dl)."""
    opts = [
        lambda: "antes del %s" % fl(dl),
        lambda: "a más tardar el %s" % fl(dl),
        lambda: "como máximo el %s" % dl.strftime("%d/%m/%Y"),
        lambda: "para el %s, %s" % (DIAS[dl.weekday()], fl(dl)),
        lambda: "con fecha límite %s" % dl.strftime("%d/%m/%Y"),
        lambda: "con el plazo del %s" % fl(dl),
    ]
    if dl == fin_de_mes(dl.year, dl.month):
        opts.append(lambda: "antes de que acabe %s de %d" % (MESES[dl.month - 1], dl.year))
        opts.append(lambda: "para finales de %s de %d" % (MESES[dl.month - 1], dl.year))
    if (dl - base).days % 7 == 0 and 2 <= (dl - base).days // 7 <= 12:
        n = (dl - base).days // 7
        opts.append(lambda: "en un plazo de %d semanas desde esta reunión" % n)
        opts.append(lambda: "dentro de %d semanas" % n)
    return rnd.choice(opts)()


def frase_decision(rnd, d, base, proposer):
    pl = plazo_txt(rnd, base, d["deadline"])
    o = d["owner"]
    cap = d["inf"][0].upper() + d["inf"][1:]
    pats = [
        "El comité aprueba %s. %s se encargará de ello y deberá tenerlo resuelto %s." % (d["nom"], o, pl),
        "Se acuerda %s. Responsable: %s; plazo: %s." % (d["inf"], o, pl),
        "Tras el debate, se decide %s. La ejecución queda a cargo de %s, %s." % (d["inf"], o, pl),
        "%s defiende %s y, sin votos en contra, el comité lo aprueba. Corresponde a %s llevarlo a cabo %s." % (proposer, d["nom"], o, pl),
        "Por unanimidad se aprueba %s, cuyo seguimiento asume %s %s." % (d["nom"], o, pl),
        "Queda aprobado %s. %s será la persona responsable y se compromete a cerrarlo %s." % (d["nom"], o, pl),
        "%s. Así lo acuerda el comité, con %s como responsable y con la obligación de hacerlo %s." % (cap, o, pl),
        "Se da luz verde a %s; el comité encomienda a %s su ejecución %s." % (d["nom"], o, pl),
    ]
    return rnd.choice(pats)


MOTIVOS = ["por su coste, que el comité considera desproporcionado", "porque no encaja con el plan estratégico vigente",
           "por falta de garantías técnicas suficientes", "por el riesgo financiero que supondría en el ejercicio actual",
           "porque el retorno previsto es inferior al mínimo exigido", "por el escaso apoyo de los presentes",
           "porque ya existe una alternativa interna más barata", "por incertidumbre regulatoria"]
CUANDO = ["la próxima revisión trimestral", "después del verano", "cuando se cierre el ejercicio",
          "el momento en que haya ofertas comparables", "el segundo semestre", "que Finanzas confirme la tesorería",
          "que se publique la nueva normativa", "una reunión posterior sin fecha fijada"]


def frase_rechazo(rnd, r, proposer):
    m = rnd.choice(MOTIVOS)
    pats = [
        "%s propone %s. Tras analizarlo, el comité rechaza la propuesta %s." % (proposer, r["inf"], m),
        "Se plantea %s, pero no obtiene apoyo suficiente y queda rechazada." % r["nom"],
        "El comité descarta %s %s; no se tomará ninguna medida al respecto." % (r["nom"], m),
        "%s sugiere %s. La propuesta se rechaza %s." % (proposer, r["inf"], m),
        "En relación con %s, la votación sale desfavorable y el comité no la aprueba." % r["nom"],
    ]
    return rnd.choice(pats)


def frase_aplaza(rnd, r, proposer, otro, fecha):
    c = rnd.choice(CUANDO)
    pats = [
        "%s expone %s. El comité considera que faltan datos y aplaza el asunto hasta %s." % (proposer, r["nom"], c),
        "Se emplaza la decisión sobre %s a %s; por ahora no se adopta ningún acuerdo." % (r["nom"], c),
        "Sobre %s, el comité no resuelve hoy y lo deja para %s." % (r["nom"], c),
        "%s sugiere que %s se ocupe de %s antes del %s, pero el comité no adopta ninguna decisión y lo aplaza hasta %s." % (proposer, otro, r["nom"], fl(fecha), c),
    ]
    return rnd.choice(pats)


def frase_revoca(rnd, d, fecha_orig):
    pats = [
        "El comité deja sin efecto el acuerdo del %s relativo a %s. Queda anulado y %s queda liberado/a de esa responsabilidad." % (fl(fecha_orig), d["nom"], d["owner"]),
        "Se revoca la decisión adoptada el %s sobre %s: las circunstancias han cambiado y ya no se llevará a cabo." % (fl(fecha_orig), d["nom"]),
        "Por unanimidad se anula el acuerdo del %s respecto a %s. No habrá ninguna actuación más en este sentido." % (fl(fecha_orig), d["nom"]),
        "El comité revoca lo acordado el %s sobre %s, que queda cancelado a todos los efectos." % (fl(fecha_orig), d["nom"]),
    ]
    return rnd.choice(pats)


def frase_modifica(rnd, d, fecha_orig, nuevo_dl, base):
    pl = plazo_txt(rnd, base, nuevo_dl)
    pats = [
        "Se modifica el acuerdo del %s sobre %s: %s mantiene la responsabilidad, pero el nuevo plazo es %s." % (fl(fecha_orig), d["nom"], d["owner"], pl),
        "El comité amplía el plazo fijado el %s para %s. %s seguirá al frente, ahora %s." % (fl(fecha_orig), d["nom"], d["owner"], pl),
        "Sobre el acuerdo del %s (%s), se reprograma la entrega: continúa %s como responsable y el plazo pasa a ser %s." % (fl(fecha_orig), d["nom"], d["owner"], pl),
    ]
    return rnd.choice(pats)


# ------------------------------------------------------------------ relleno
def n(rnd, a, b):
    return rnd.randint(a, b)


def pct(rnd):
    return "%d,%d %%" % (n(rnd, 0, 14), n(rnd, 0, 9))


def eur(rnd, a, b):
    return "{:,}".format(n(rnd, a, b) * 1000).replace(",", ".")


def S(rnd, area, p):
    """Una frase de relleno del área, con números aleatorios. p = persona que habla."""
    c = corto(p)
    if area == "Operaciones":
        t = [
            "%s informa de que durante el último periodo se han ejecutado %d visitas de mantenimiento preventivo, con %d incidencias abiertas y %d ya cerradas." % (p, n(rnd, 40, 190), n(rnd, 3, 25), n(rnd, 2, 20)),
            "La disponibilidad media de las plantas en explotación se sitúa en el %d,%d %%, %s del 98,5 %% contractual." % (n(rnd, 96, 99), n(rnd, 0, 9), rnd.choice(["por encima del objetivo, que es", "ligeramente por debajo del objetivo, que es", "en línea con el objetivo, que es"])),
            "%s explica que el equipo de campo ha tenido que repetir %d intervenciones por falta de repuestos y pide revisar el stock mínimo." % (c, n(rnd, 2, 9)),
            "Se revisan los partes de trabajo del mes: %d horas de cuadrilla, de las cuales un %d %% corresponde a correctivo." % (n(rnd, 900, 3200), n(rnd, 12, 38)),
            "El tiempo medio de resolución de averías baja a %d,%d horas, lo que %s los compromisos con los clientes principales." % (n(rnd, 3, 9), n(rnd, 0, 9), rnd.choice(["cumple", "mejora", "sigue sin cubrir del todo"])),
            "%s recuerda que las tormentas de la semana pasada provocaron %d paradas parciales y que no se han detectado daños de importancia." % (c, n(rnd, 1, 7)),
            "En cuanto a la logística, los plazos de entrega de material han pasado de %d a %d días de media." % (n(rnd, 6, 14), n(rnd, 4, 16)),
        ]
    elif area == "Finanzas":
        t = [
            "%s presenta el cierre mensual: la facturación asciende a %s EUR, un %s %s del presupuesto." % (p, eur(rnd, 300, 1400), pct(rnd), rnd.choice(["por encima", "por debajo"])),
            "El EBITDA acumulado del ejercicio es de %s EUR y el margen bruto se mantiene en el %d %%." % (eur(rnd, 400, 2600), n(rnd, 18, 34)),
            "%s señala que el periodo medio de cobro se ha situado en %d días, %s respecto al trimestre anterior." % (c, n(rnd, 48, 95), rnd.choice(["tres días más", "cuatro días menos", "sin cambios apreciables", "cinco días más"])),
            "La posición de tesorería es de %s EUR y las líneas de crédito disponibles alcanzan los %s EUR." % (eur(rnd, 200, 1800), eur(rnd, 500, 2500)),
            "Se comenta la evolución de los costes de financiación: el tipo medio de la deuda es del %d,%d %% y no se prevén renegociaciones inmediatas." % (n(rnd, 3, 6), n(rnd, 0, 9)),
            "%s advierte de que la factura pendiente de un cliente de la zona centro, por %s EUR, supera los 90 días y se reclamará formalmente." % (c, eur(rnd, 20, 180)),
            "El desvío en la partida de subcontratas es del %s, que %s explica por el encarecimiento puntual del alquiler de maquinaria." % (pct(rnd), c),
        ]
    elif area == "Comercial":
        t = [
            "%s resume la cartera: hay %d ofertas abiertas por un total de %s EUR, con una probabilidad media de cierre del %d %%." % (p, n(rnd, 8, 40), eur(rnd, 1500, 9000), n(rnd, 20, 55)),
            "El número de solicitudes de autoconsumo residencial ha subido un %s respecto al mismo mes del año anterior." % pct(rnd),
            "%s comenta que dos clientes industriales han pedido revisar las condiciones de precio de sus contratos de mantenimiento." % c,
            "La tasa de conversión de presupuestos a contratos se queda en el %d %%, y el equipo comercial plantea reforzar el seguimiento telefónico." % n(rnd, 15, 42),
            "%s da cuenta de la asistencia a un encuentro sectorial en el que se han recogido %d contactos cualificados." % (c, n(rnd, 12, 70)),
            "Se analiza la competencia: dos operadores han bajado sus tarifas de operación y mantenimiento en torno a un %d %%." % n(rnd, 3, 9),
            "El pedido medio de instalación pasa a ser de %s EUR, %s." % (eur(rnd, 8, 40), rnd.choice(["al alza", "a la baja", "estable"])),
        ]
    elif area == "Personas y organización":
        t = [
            "%s indica que la plantilla actual es de %d personas y que la rotación voluntaria de los últimos doce meses es del %s." % (p, n(rnd, 118, 176), pct(rnd)),
            "El absentismo del mes se sitúa en el %s, sin concentración en ningún centro concreto." % pct(rnd),
            "%s informa de que han finalizado los procesos de selección abiertos y de que quedan %d vacantes por cubrir." % (c, n(rnd, 1, 9)),
            "Se repasa el calendario de vacaciones de verano: el %d %% de las solicitudes ya está confirmado." % n(rnd, 30, 90),
            "%s comenta el resultado de la encuesta interna: la valoración global es de %d,%d sobre 10." % (c, n(rnd, 6, 8), n(rnd, 0, 9)),
            "La negociación del convenio sectorial sigue abierta; %s mantendrá informado al comité de cualquier novedad." % p,
            "Se informa de %d incorporaciones y %d bajas durante el periodo, en línea con lo previsto." % (n(rnd, 1, 8), n(rnd, 0, 6)),
        ]
    elif area == "Tecnología":
        t = [
            "%s explica que la migración de los servidores avanza según el calendario y que se han resuelto %d de los %d avisos del último mes." % (p, n(rnd, 20, 60), n(rnd, 60, 90)),
            "No se han registrado caídas relevantes del sistema de monitorización; la disponibilidad fue del %d,%d %%." % (n(rnd, 98, 99), n(rnd, 1, 9)),
            "%s señala que se han bloqueado %d intentos de acceso sospechosos y recuerda la importancia del doble factor." % (c, n(rnd, 30, 400)),
            "La integración entre el sistema de partes y el de facturación está en fase de pruebas, con %d casos pendientes de validar." % n(rnd, 3, 25),
            "%s presenta el consumo de licencias: se utilizan %d de las %d contratadas." % (c, n(rnd, 90, 140), n(rnd, 140, 180)),
            "Se actualizó la política de copias de seguridad y la última restauración de prueba se completó en %d minutos." % n(rnd, 15, 90),
        ]
    elif area == "Ingeniería y obra":
        t = [
            "%s repasa las obras en curso: %d proyectos activos, con una potencia conjunta de %d MWp y un avance medio del %d %%." % (p, n(rnd, 4, 12), n(rnd, 20, 95), n(rnd, 25, 80)),
            "El retraso en la conexión a red de una de las plantas es de %d semanas por la tramitación con la distribuidora." % n(rnd, 2, 14),
            "%s comenta que las visitas de replanteo han detectado %d desviaciones menores respecto al proyecto, ya corregidas." % (c, n(rnd, 1, 8)),
            "Se recibieron %d de los %d lotes de módulos previstos; el resto llegará la semana próxima según el proveedor." % (n(rnd, 3, 9), n(rnd, 9, 14)),
            "%s informa de que las inspecciones de calidad de obra arrojan un índice de conformidad del %d %%." % (c, n(rnd, 88, 99)),
            "La licencia de obra de una de las instalaciones del norte sigue pendiente de resolución municipal desde hace %d semanas." % n(rnd, 3, 16),
        ]
    elif area == "Compras":
        t = [
            "%s informa de que el precio de los módulos ha variado un %s en el mercado spot y recomienda cerrar compras a plazo." % (p, pct(rnd)),
            "%s presenta el ranking de proveedores del trimestre: %d de ellos cumplen el plazo pactado en más del 95 %% de los pedidos." % (c, n(rnd, 6, 18)),
            "Se han recibido %d ofertas para el suministro de cableado y todas se mantienen dentro del rango previsto." % n(rnd, 3, 7),
        ]
    else:  # Seguridad y salud
        t = [
            "%s detalla que en el periodo se han registrado %d incidentes sin baja y %d con baja, y la tasa de frecuencia sigue por debajo de la media del sector." % (p, n(rnd, 0, 6), n(rnd, 0, 2)),
            "Se han completado %d inspecciones de seguridad en obra y %d simulacros de evacuación." % (n(rnd, 8, 30), n(rnd, 0, 4)),
            "%s recuerda que la renovación de los equipos de protección individual vence a final de trimestre." % c,
            "La mutua ha emitido el informe anual de siniestralidad: no hay hallazgos que exijan medidas urgentes.",
        ]
    return t


REACC = ["El comité toma nota.", "No hay objeciones por parte de los presentes.", "Se abre un breve turno de preguntas sin mayores consecuencias.",
         "Los asistentes valoran positivamente la evolución.", "Se pide mantener el seguimiento en próximas reuniones.",
         "Queda constancia en acta.", "El comité lo da por informado.", "No se plantean cambios por el momento.",
         "Varios miembros piden más detalle para la próxima reunión.", "Se acuerda revisar el dato el mes siguiente, sin más trámite."]
AREAS = ["Operaciones", "Finanzas", "Comercial", "Personas y organización", "Tecnología", "Ingeniería y obra", "Compras", "Seguridad y salud"]
TITULOS = {
    "Operaciones": ["Operaciones y mantenimiento", "Informe de operaciones", "Explotación de plantas", "Operaciones"],
    "Finanzas": ["Situación financiera", "Finanzas y tesorería", "Cierre y presupuesto", "Finanzas"],
    "Comercial": ["Área comercial", "Comercial y mercado", "Cartera y ventas", "Comercial"],
    "Personas y organización": ["Personas y organización", "Equipo y recursos humanos", "Personas"],
    "Tecnología": ["Sistemas y tecnología", "Tecnología", "Informática y sistemas"],
    "Ingeniería y obra": ["Ingeniería y obra", "Proyectos y obras", "Ingeniería"],
    "Compras": ["Compras y proveedores", "Aprovisionamiento", "Compras"],
    "Seguridad y salud": ["Seguridad y salud", "Prevención de riesgos", "Seguridad laboral"],
}
CAB = ["# ACTA DEL COMITÉ DE DIRECCIÓN — %s", "# ACTA DE LA REUNIÓN DEL COMITÉ DE DIRECCIÓN, %s", "# Comité de Dirección · acta del %s",
       "# ACTA N.º %s DEL COMITÉ DE DIRECCIÓN"]
LUGARES = ["Sala de juntas de la sede", "Sala Cierzo, planta 2", "videoconferencia", "Sala de reuniones de la nave de Getafe", "Sala de juntas (formato mixto)"]
CIERRES = ["Se levanta la sesión a las %s h.", "Sin más asuntos que tratar, se cierra la reunión a las %s.", "Se da por terminada la reunión a las %s h.", "Termina la sesión a las %s."]


def gen(seed):
    rnd = random.Random(seed)
    _usadas.clear()
    # fechas: martes alternos desde 2023-01-10 + 2 extraordinarias
    fechas = []
    d = dt.date(2023, 1, 10)
    while d <= dt.date(2025, 12, 23):
        fechas.append(d)
        d += dt.timedelta(days=14)
    while len(fechas) < 80:
        e = rnd.choice(fechas) + dt.timedelta(days=7)
        if e not in fechas and e <= dt.date(2025, 12, 30):
            fechas.append(e)
    fechas = sorted(fechas)[:80]
    N = len(fechas)
    ev = [dict(dec=[], rej=[], apl=[], rev=[], mod=[]) for _ in range(N)]

    decs = []
    pesos = [0, 1, 1, 1, 2, 2, 2, 3]
    for i in range(N):
        k = rnd.choice([0, 0, 1, 1, 1, 2, 2, 3]) if i < N - 1 else rnd.choice([1, 2])
        for _ in range(k):
            ty = tipo(rnd)
            w = [1] * len(PERSONAS)
            for j in ty["afin"]:
                w[j] += 3
            ty["owner"] = rnd.choices(NOMBRES, w)[0]
            ty["proposer"] = rnd.choice(NOMBRES)
            ty["deadline"] = fechas[i] + dt.timedelta(days=rnd.choice([14, 21, 28, 35, 42, 49, 56, 70, 84, 105, 126]) + (0 if rnd.random() < .5 else rnd.randint(0, 6)))
            if rnd.random() < .3:
                ty["deadline"] = fin_de_mes(ty["deadline"].year, ty["deadline"].month)
            ty["id"] = "D%03d" % (len(decs) + 1)
            ty["acta"] = i
            ty["date"] = fechas[i]
            ty["status"] = "vigente"
            ty["orig_deadline"] = ty["deadline"]
            decs.append(ty)
            ev[i]["dec"].append(ty)
    for i in range(N):
        for _ in range(rnd.choice([0, 0, 1, 1, 2])):
            r = tipo(rnd)
            r["proposer"] = rnd.choice(NOMBRES)
            ev[i]["rej"].append(r)
        for _ in range(rnd.choice([0, 0, 1, 1])):
            r = tipo(rnd)
            r["proposer"] = rnd.choice(NOMBRES)
            r["otro"] = rnd.choice(NOMBRES)
            ev[i]["apl"].append(r)
    # revocaciones y modificaciones (7 actas posteriores)
    cand_actas = rnd.sample(range(24, N - 2), 7)
    tipos_cambio = ["rev", "rev", "rev", "mod", "mod", "mod", "mod"]
    usados = set()
    cambios = []
    for ai, tc in zip(sorted(cand_actas), tipos_cambio):
        pool = [d for d in decs if d["acta"] <= ai - 8 and d["id"] not in usados]
        d = rnd.choice(pool)
        usados.add(d["id"])
        if tc == "rev":
            d["status"] = "revocada"
            d["revocada_en"] = fechas[ai]
            ev[ai]["rev"].append(d)
        else:
            nd = fechas[ai] + dt.timedelta(days=rnd.choice([28, 42, 56, 70, 84]))
            if nd <= d["deadline"]:
                nd = d["deadline"] + dt.timedelta(days=42)
            d["status"] = "modificada"
            d["modificada_en"] = fechas[ai]
            d["deadline"] = nd
            ev[ai]["mod"].append(d)
        cambios.append((tc, d["id"], fechas[ai]))
    return rnd, fechas, ev, decs, cambios


def verificar(fechas, ev, decs):
    """Márgenes de unicidad para L04. Devuelve (ok, datos)."""
    cnt = Counter(d["owner"] for d in decs)
    top = cnt.most_common()
    q = Counter()
    for i, e in enumerate(ev):
        d = fechas[i]
        q["%d-T%d" % (d.year, (d.month - 1) // 3 + 1)] += len(e["rej"])
    qt = q.most_common()
    keys = [x["key"].lower() for x in decs] + [x["key"].lower() for e in ev for g in ("rej", "apl") for x in e[g]]
    if any(a != b and a in b for a in keys for b in keys):
        return False, cnt, q
    ok = top[0][1] - top[1][1] >= 3 and qt[0][1] - qt[1][1] >= 2 and 6 <= qt[0][1]
    return ok, cnt, q


def relleno_area(rnd, area, k, asist, usadas):
    out = []
    for _ in range(k):
        p = rnd.choice(asist)
        c = [x for x in S(rnd, area, p) if x[:30] not in usadas]
        if not c:
            continue
        fr = rnd.sample(c, min(len(c), rnd.randint(2, 4)))
        usadas.update(x[:30] for x in fr)
        out.append(" ".join(fr) + " " + rnd.choice(REACC))
    return out


def render(rnd, i, fecha, e, asist):
    h = rnd.choice(CAB)
    tx = ["%d/%d" % (i + 1, fecha.year)] if "N.º" in h else [fl(fecha)]
    lines = [h % tx[0], ""]
    lines.append("**Empresa:** Nautilia Renovables Demo S.L. (entidad ficticia; documento generado para pruebas)")
    lines.append("**Fecha:** %s, %s" % (DIAS[fecha.weekday()], fl(fecha)))
    lines.append("**Lugar:** %s" % rnd.choice(LUGARES))
    hi = "%d:%02d" % (rnd.choice([8, 9, 9, 10, 16]), rnd.choice([0, 0, 30]))
    lines.append("**Hora de inicio:** %s" % hi)
    lines.append("**Asistentes:** " + ", ".join(corto(a) for a in asist) + ".")
    aus = [x for x in NOMBRES if x not in asist]
    if aus:
        lines.append("**Excusan su ausencia:** " + ", ".join(corto(a) for a in aus) + ".")
    lines += ["", "---", ""]
    # secciones
    areas = set(rnd.sample(AREAS, rnd.randint(4, 6)))
    for grupo in ("dec", "rej", "apl", "rev", "mod"):
        for x in e[grupo]:
            areas.add(x["area"] if "area" in x else "Finanzas")
    orden = [a for a in AREAS if a in areas]
    target = rnd.randint(3300, 6300)
    # frases de eventos por área
    frases = {a: [] for a in orden}
    for d in e["dec"]:
        frases[d["area"]].append(("dec", frase_decision(rnd, d, fecha, d["proposer"])))
    for r in e["rej"]:
        frases[r["area"]].append(("rej", frase_rechazo(rnd, r, r["proposer"])))
    for r in e["apl"]:
        frases[r["area"]].append(("apl", frase_aplaza(rnd, r, r["proposer"], r["otro"], fecha + dt.timedelta(days=rnd.randint(20, 70)))))
    for d in e["rev"]:
        frases[d["area"]].append(("rev", frase_revoca(rnd, d, d["date"])))
    for d in e["mod"]:
        frases[d["area"]].append(("mod", frase_modifica(rnd, d, d["date"], d["deadline"], fecha)))
    usadas = set()
    parrafos = {a: relleno_area(rnd, a, rnd.randint(1, 2), asist, usadas) for a in orden}
    cuerpo = lambda: sum(len(s.encode()) for a in orden for s in parrafos[a]) + sum(len(f.encode()) for a in orden for _, f in frases[a]) + 400
    guard = 0
    while cuerpo() < target and guard < 120:
        a = rnd.choice(orden)
        parrafos[a] += relleno_area(rnd, a, 1, asist, usadas)
        guard += 1
    for a in orden:
        lines.append("## " + rnd.choice(TITULOS[a]))
        lines.append("")
        pars = list(parrafos[a])
        eventos = [f for _, f in frases[a]]
        # intercala eventos entre párrafos
        res = []
        while pars or eventos:
            if eventos and (not pars or rnd.random() < .5):
                res.append(eventos.pop(0))
            else:
                res.append(pars.pop(0))
        lines += [r + "\n" for r in res]
    lines.append("## Ruegos y preguntas")
    lines.append("")
    lines.append(rnd.choice(["No se formulan ruegos ni preguntas.", "Se toma nota de un par de cuestiones menores sin trascendencia para el acta.",
                             "%s pregunta por el calendario de la próxima reunión; se mantiene el habitual." % rnd.choice(NOMBRES)]))
    lines.append("")
    lines.append(rnd.choice(CIERRES) % ("%d:%02d" % (int(hi.split(":")[0]) + rnd.choice([1, 2]), rnd.choice([0, 15, 30, 45]))))
    return "\n".join(lines) + "\n"


def main():
    for seed in range(1, 200):
        rnd, fechas, ev, decs, cambios = gen(seed)
        ok, cnt, q = verificar(fechas, ev, decs)
        if ok:
            break
    else:
        raise SystemExit("ninguna semilla cumple los márgenes")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    rr = random.Random(seed * 7919)
    tam = []
    for i, f in enumerate(fechas):
        asist = [x for x in NOMBRES if rr.random() < .9]
        if len(asist) < 6:
            asist = NOMBRES[:7]
        txt = render(rr, i, f, ev[i], asist)
        (OUT / ("acta-%s.md" % f.isoformat())).write_text(txt, encoding="utf-8", newline="\n")
        tam.append(len(txt.encode()))
    vig = [d for d in decs if d["status"] != "revocada"]
    truth = {
        "seed": seed,
        "n_actas": len(fechas),
        "bytes_total": sum(tam), "bytes_min": min(tam), "bytes_max": max(tam),
        "decisiones_total": len(decs),
        "vigentes": [dict(id=d["id"], fecha=d["date"].isoformat(), key=d["key"], titulo=d["inf"][0].upper() + d["inf"][1:],
                          owner=d["owner"], deadline=d["deadline"].isoformat(), status=d["status"],
                          deadline_original=d["orig_deadline"].isoformat()) for d in vig],
        "revocadas": [dict(id=d["id"], fecha=d["date"].isoformat(), key=d["key"], owner=d["owner"],
                           revocada_en=d["revocada_en"].isoformat()) for d in decs if d["status"] == "revocada"],
        "modificadas": [dict(id=d["id"], key=d["key"], owner=d["owner"], deadline_original=d["orig_deadline"].isoformat(),
                             deadline_nuevo=d["deadline"].isoformat(), modificada_en=d["modificada_en"].isoformat())
                        for d in decs if d["status"] == "modificada"],
        "decisiones_por_responsable": dict(cnt.most_common()),
        "rechazadas_por_trimestre": dict(sorted(q.items())),
        "rechazadas_total": sum(q.values()),
        "aplazadas_total": sum(len(e["apl"]) for e in ev),
        "claves_rechazadas": [r["key"] for e in ev for r in e["rej"]],
        "claves_aplazadas": [r["key"] for e in ev for r in e["apl"]],
    }
    TRUTH.write_text(json.dumps(truth, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("seed", seed, "actas", len(fechas), "bytes", sum(tam), min(tam), max(tam),
          "decisiones", len(decs), "vigentes", len(vig), "rev/mod", len(truth["revocadas"]), len(truth["modificadas"]))
    print(cnt.most_common(3), sorted(q.items(), key=lambda x: -x[1])[:3])


if __name__ == "__main__":
    main()
