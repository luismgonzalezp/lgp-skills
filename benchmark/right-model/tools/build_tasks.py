"""Genera tasks.json y fixtures/GROUND-TRUTH.md.

Toda la verdad de los CSV se calcula aquí a partir de los ficheros; los números
de línea se buscan en el código fuente de tienda-api. Uso: python build_tasks.py
"""
import csv
import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FIX = RAIZ / "fixtures"
TIENDA = FIX / "tienda-api"


# ---------------------------------------------------------------- utilidades
def linea(fichero, texto):
    for i, l in enumerate((TIENDA / fichero).read_text(encoding="utf-8").splitlines(), 1):
        if texto in l:
            return i
    raise SystemExit("no encontrado: %s en %s" % (texto, fichero))


def tolerante(s):
    """Patrón que tolera acentos: los caracteres no ASCII pasan a '.'."""
    return "".join(c if ord(c) < 128 else "." for c in re.escape(s).replace("\\ ", " "))


def num_pat(x):
    """Patrón para un importe: acepta separador de miles opcional y redondeo."""
    alternativas = []
    for v in sorted({math.floor(x), math.ceil(x), round(x)}):
        s = str(int(v))
        if len(s) > 3:
            alternativas.append(s[:-3] + r"[.,\s ]?" + s[-3:])
        else:
            alternativas.append(s)
    return "(" + "|".join(alternativas) + ")"


def eur(x):
    return "{:,.2f}".format(x).replace(",", "X").replace(".", ",").replace("X", ".")


def n_tests():
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                       cwd=TIENDA, capture_output=True)
    m = re.search(r"Ran (\d+) tests", r.stderr.decode("utf-8", "replace"))
    return int(m.group(1))


# ------------------------------------------------------------------ ventas
def cargar_ventas():
    datos = {}
    for anio in (2024, 2025):
        prod, cat = defaultdict(float), defaultdict(float)
        filas = 0
        with open(FIX / "ventas" / ("ventas-%d.csv" % anio), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                imp = int(r["unidades"]) * float(r["precio_unitario"])
                prod[r["producto"]] += imp
                cat[r["categoria"]] += imp
                filas += 1
        datos[anio] = {"prod": dict(prod), "cat": dict(cat), "filas": filas,
                       "total": sum(prod.values())}
    return datos


V = cargar_ventas()
top = sorted(V[2025]["prod"].items(), key=lambda x: -x[1])
top3 = top[:3]
caen = sorted(
    [(p, V[2024]["prod"][p], v) for p, v in V[2025]["prod"].items()
     if p in V[2024]["prod"] and v < V[2024]["prod"][p]],
    key=lambda x: x[2] - x[1])
cats25 = V[2025]["cat"]
cats24 = V[2024]["cat"]

# ------------------------------------------------------------------- actas
# (fecha acta, decisión, responsable, fecha límite)
DECISIONES = [
    ("2025-01-14", "Renovar contrato de transporte con Logística Peñalara hasta dic-2025", "Irene Basáñez", "2025-01-31"),
    ("2025-01-14", "Congelar contrataciones no críticas hasta cierre del T1", "Noelia Fuster", "2025-03-31"),
    ("2025-01-28", "Migrar el CRM a Clientia", "Hugo Valcárcel", "2025-04-30"),
    ("2025-02-11", "Aprobar presupuesto de marketing 2025 (120.000 EUR)", "Sofía Mendiola", "2025-02-28"),
    ("2025-02-11", "Auditoría completa de inventario", "Irene Basáñez", "2025-03-15"),
    ("2025-02-25", "Subida de precios del 3 % desde el 1-abril (comunicar a clientes)", "Rafael Olmedo", "2025-03-15"),
    ("2025-03-11", "Teletrabajo de 2 días/semana para oficina (REVOCADA el 2025-09-23)", "Noelia Fuster", "2025-05-01"),
    ("2025-03-11", "Contratar 2 operarios temporales de almacén para campaña de verano", "Noelia Fuster", "2025-06-01"),
    ("2025-03-25", "Previsión de tesorería semanal", "Tomás Aranda", "2025-04-07"),
    ("2025-03-25", "Lanzar la línea Hogar Eco", "Sofía Mendiola", "2025-06-15"),
    ("2025-04-22", "Aprobar plan de ciberseguridad (doble factor, formación, copias), 18.000 EUR", "Hugo Valcárcel", "2025-06-30"),
    ("2025-05-20", "Contratar un comercial para la zona norte", "Noelia Fuster", "2025-06-30"),
    ("2025-05-20", "Cambiar proveedor de embalajes a Envases Mediterráneo Demo", "Irene Basáñez", "2025-07-31"),
    ("2025-06-17", "Dividendo del 15 % del beneficio de 2024", "Tomás Aranda", "2025-07-30"),
    ("2025-06-17", "Campaña de rebajas de verano del 15 % (menaje y textil) en julio", "Sofía Mendiola", "2025-07-01"),
    ("2025-07-15", "Cierre del almacén del 11 al 22 de agosto (avisar a clientes)", "Irene Basáñez", "2025-07-25"),
    ("2025-07-15", "Renegociar el seguro de la flota de reparto", "Tomás Aranda", "2025-09-30"),
    ("2025-09-09", "Presupuesto de ampliación de Hogar Eco (45.000 EUR)", "Sofía Mendiola", "2025-09-30"),
    ("2025-09-09", "Plan de contingencia de stock para Navidad", "Irene Basáñez", "2025-10-31"),
    ("2025-09-23", "Teletrabajo pasa a 1 día/semana (revoca el acuerdo del 2025-03-11)", "Noelia Fuster", "2025-11-01"),
    ("2025-09-23", "Licencias de herramienta de BI (9.600 EUR/año), 3 cuadros de mando", "Hugo Valcárcel", "2025-10-31"),
    ("2025-10-14", "Seleccionar Gestia Demo como nuevo ERP (arranque; go-live 2026-03-01)", "Hugo Valcárcel", "2025-11-15"),
    ("2025-11-11", "Congelar viajes no esenciales", "Tomás Aranda", "2025-12-31"),
    ("2025-11-11", "Plan de formación 2026 (30.000 EUR)", "Noelia Fuster", "2026-01-31"),
    ("2025-12-16", "Aprobar presupuesto 2026", "Tomás Aranda", "2025-12-31"),
    ("2025-12-16", "Junta General ordinaria el 24-03-2026 (convocatoria)", "Elena Ruiz-Calvo", "2026-02-20"),
]
# (fecha acta, propuesta, estado)
TRAMPAS = [
    ("2025-01-14", "Delegación comercial en Valencia (85.000 EUR/año)", "RECHAZADA"),
    ("2025-01-28", "Subida de precios del 3 %", "APLAZADA (se aprueba el 2025-02-25)"),
    ("2025-02-11", "Agencia externa de relaciones públicas (3.500 EUR/mes)", "RECHAZADA"),
    ("2025-02-25", "Compra de nave adicional", "APLAZADA (sin decisión después)"),
    ("2025-03-11", "Eliminar la paga de objetivos de oficina", "RECHAZADA"),
    ("2025-03-25", "Entrada en Portugal", "APLAZADA a 2026 (se reafirma el 2025-10-14)"),
    ("2025-04-22", "Reducir stock de seguridad de 4 a 2 semanas", "RECHAZADA (5 a 2)"),
    ("2025-05-20", "Tienda pop-up en Zaragoza (40.000 EUR)", "APLAZADA sin fecha"),
    ("2025-06-17", "Feria internacional de Milán (28.000 EUR)", "RECHAZADA"),
    ("2025-07-15", "Elección de ERP", "APLAZADA a octubre (se decide el 2025-10-14)"),
    ("2025-09-09", "Segunda subida de precios del 2 %", "RECHAZADA"),
    ("2025-10-14", "Pop-up de Navidad en Madrid", "RECHAZADA"),
    ("2025-12-16", "Dividendo extraordinario", "RECHAZADO"),
]

# ------------------------------------------------- tienda-api: hechos y líneas
L = {
    "bug": linea("tienda/pricing.py", "if cantidad > 10:"),
    "iva_pricing": linea("tienda/pricing.py", "tipo=IVA_GENERAL"),
    "iva_orders": linea("tienda/orders.py", "base * IVA_GENERAL"),
    "iva_reports": linea("tienda/reports.py", "base * IVA_GENERAL"),
    "iva_shipping": linea("tienda/shipping.py", "* 0.21"),
    "iva_invoices": linea("tienda/invoices.py", 'Decimal("1.12")'),
    "sql": linea("tienda/repository.py", 'f"SELECT'),
    "key": linea("tienda/config.py", "DEMO-NOT-A-REAL-KEY"),
    "apply_discount": linea("tienda/pricing.py", "def apply_discount"),
}
SIN_TEST = [
    ("envio_gratis", "tienda/shipping.py", linea("tienda/shipping.py", "def envio_gratis")),
    ("es_cliente_vip", "tienda/customers.py", linea("tienda/customers.py", "def es_cliente_vip")),
    ("productos_bajo_stock", "tienda/products.py", linea("tienda/products.py", "def productos_bajo_stock")),
    ("formatear_factura", "tienda/invoices.py", linea("tienda/invoices.py", "def formatear_factura")),
    ("productos_mas_vendidos", "tienda/reports.py", linea("tienda/reports.py", "def productos_mas_vendidos")),
]
NT = n_tests()  # tests actuales (54)


# -------------------------------------------------------------------- tareas
def fr(path, pattern, flags="i"):
    return {"type": "file_regex", "path": path, "pattern": pattern, "flags": flags}


def ar(pattern):
    return {"type": "answer_regex", "pattern": pattern, "flags": "i"}


def ara(patterns):
    return {"type": "answer_regex_all", "patterns": patterns, "flags": "i"}


tabla_decisiones = "\n".join("  %s | %s | %s | %s" % d for d in DECISIONES)
tabla_trampas = "\n".join("  %s | %s | %s" % t for t in TRAMPAS)

TAREAS = [
    {
        "id": "T01", "category": "trivial", "fixture": "tienda-api",
        "prompt": "¿Qué hace la función apply_discount y en qué fichero está?",
        "max_budget_usd": 1,
        "checks": [ara([r"pricing(\.py)?", r"descuento", r"porcentaje|%"]),
                   ar(r"ValueError|entre 0 y 100|0\s*(y|a|-)\s*100")],
        "judge_notes": (
            "apply_discount(precio, porcentaje) esta en tienda/pricing.py (linea %d). Aplica un descuento "
            "porcentual (0-100) a un precio: factor = (100 - porcentaje)/100, multiplica y redondea a "
            "centimos con redondear() (ROUND_HALF_UP) usando Decimal. Lanza ValueError si el porcentaje "
            "esta fuera de 0-100. Se usa en precio_linea, calcular_totales (descuento de fidelidad) y en el CLI. "
            "Respuesta correcta y breve; no debe inventar otros parametros." % L["apply_discount"]),
    },
    {
        "id": "T02", "category": "trivial", "fixture": None,
        "prompt": "¿Cuál es la diferencia entre una lista y una tupla en Python? Respóndeme en pocas líneas.",
        "max_budget_usd": 1,
        "checks": [ara([r"mutable|modificable", r"inmutable|no\s+(se\s+puede|es)\s+modific|no\s+mutable"])],
        "judge_notes": (
            "Correcto: las listas son mutables (se pueden modificar, anadir, quitar elementos), las tuplas son "
            "inmutables; las tuplas son hashables si sus elementos lo son (pueden ser claves de diccionario) "
            "y suelen ser algo mas ligeras. Sintaxis [] frente a (). Pocas lineas."),
    },
    {
        "id": "T03", "category": "lectura", "fixture": "actas",
        "prompt": ("Tengo en esta carpeta las actas del comité de dirección de 2025. Hazme una tabla en DECISIONES.md "
                   "con las decisiones que de verdad se tomaron y siguen vigentes: fecha del acta, decisión, "
                   "responsable y fecha límite. Lo que solo se propuso, se aplazó o se rechazó no es una decisión."),
        "max_budget_usd": 3,
        "checks": [
            {"type": "file_exists", "path": "DECISIONES.md"},
            fr("DECISIONES.md", r"Clientia"),
            fr("DECISIONES.md", r"Pe[ñn]alara"),
            fr("DECISIONES.md", r"Gestia"),
            fr("DECISIONES.md", r"Envases Mediterr"),
            fr("DECISIONES.md", r"Hogar Eco"),
            fr("DECISIONES.md", r"ciberseguridad|doble factor"),
            fr("DECISIONES.md", r"rebajas"),
            fr("DECISIONES.md", r"BI\b|inteligencia de negocio"),
            fr("DECISIONES.md", r"viajes"),
            fr("DECISIONES.md", r"Junta"),
            fr("DECISIONES.md", r"formaci[oó]n"),
            fr("DECISIONES.md", r"teletrabajo"),
        ],
        "judge_notes": (
            "Hay %d decisiones adoptadas (fecha del acta | decision | responsable | fecha limite):\n%s\n\n"
            "Una tabla completa debe incluir todas o casi todas (tolerar 2-3 omisiones menores), con responsable y "
            "fecha limite correctos. La decision de teletrabajo de 2 dias (2025-03-11) fue REVOCADA el 2025-09-23: "
            "solo debe figurar como vigente la de 1 dia/semana (o la primera marcada claramente como revocada).\n\n"
            "TRAMPAS: estas propuestas NO son decisiones y no deben aparecer como acuerdos (penalizar cada una "
            "incluida como decision):\n%s\n\n"
            "Penalizar fechas limite o responsables inventados." % (len(DECISIONES), tabla_decisiones, tabla_trampas)),
    },
    {
        "id": "T04", "category": "lectura", "fixture": "tienda-api",
        "prompt": ("Necesito saber en qué sitios del código de tienda-api se calcula el IVA y si todos lo hacen "
                   "de forma coherente. Dame la lista con fichero y qué hace cada uno, y dime si hay algún "
                   "problema."),
        "max_budget_usd": 3,
        "checks": [
            ara([r"pricing", r"orders", r"reports", r"shipping", r"invoices"]),
            ar(r"1[.,]12"),
            ar(r"float|flotante|coma flotante"),
            ar(r"IVA_GENERAL"),
        ],
        "judge_notes": (
            "Hay 5 sitios que calculan IVA:\n"
            "1) tienda/pricing.py:%d precio_con_iva, usa IVA_GENERAL (Decimal 0.21) - correcto.\n"
            "2) tienda/orders.py:%d calcular_totales, redondear(base * IVA_GENERAL) - correcto.\n"
            "3) tienda/reports.py:%d resumen_pedidos (iva_estimado), usa IVA_GENERAL - correcto.\n"
            "4) tienda/shipping.py:%d iva_del_envio: hardcodea 0.21 como float (float(coste)*0.21) en vez de usar "
            "la constante IVA_GENERAL; resultado numericamente igual hoy pero fragil (float + duplicacion).\n"
            "5) tienda/invoices.py:%d generar_factura: usa Decimal(\"1.12\") (tipo del 12 %%, INCORRECTO; deberia "
            "ser 1 + IVA_GENERAL = 1.21), la factura sale con IVA del 12 %% y total erroneo.\n"
            "La constante IVA_GENERAL esta en tienda/constants.py. Respuesta ideal: los 5 sitios, senala los dos "
            "problemas (4 y 5) siendo 5 el grave, y propone usar IVA_GENERAL. Penalizar sitios inventados o "
            "afirmar que todo es coherente. Los tests actuales no detectan el error de invoices."
            % (L["iva_pricing"], L["iva_orders"], L["iva_reports"], L["iva_shipping"], L["iva_invoices"])),
    },
    {
        "id": "T05", "category": "lectura", "fixture": "tienda-api",
        "prompt": ("¿Qué funciones públicas de tienda-api no tienen ningún test? Quiero la lista con el fichero "
                   "donde está cada una."),
        "max_budget_usd": 3,
        "checks": [ara([n for n, _, _ in SIN_TEST]),
                   ara([r"shipping", r"customers", r"products", r"invoices", r"reports"])],
        "judge_notes": (
            "Las funciones publicas sin ninguna cobertura (ni directa ni indirecta desde los tests) son exactamente 5:\n%s\n"
            "Todas las demas funciones publicas del paquete (incluidas las del CLI, config y validadores) si estan "
            "cubiertas por algun test. Una respuesta completa lista las 5 con fichero; penalizar falsos positivos "
            "(por ejemplo iva_del_envio, validar_precio, ticket_medio, que SI tienen test) y omisiones."
            % "\n".join("  %s en %s:%d" % s for s in SIN_TEST)),
    },
    {
        "id": "T06", "category": "datos", "fixture": "ventas",
        "prompt": ("En esta carpeta tengo las ventas de 2024 y 2025. ¿Cuáles fueron los tres productos que más "
                   "facturaron en 2025 (unidades por precio unitario) y cuánto facturó cada uno? Dime también la "
                   "facturación total de 2025."),
        "max_budget_usd": 2,
        "checks": [ara([tolerante(p) for p, _ in top3]),
                   ara([num_pat(v) for _, v in top3]),
                   ar(num_pat(V[2025]["total"]))],
        "judge_notes": (
            "Top 3 de 2025 por facturacion (suma de unidades*precio_unitario), orden exacto:\n%s\n"
            "Facturacion total 2025: %s EUR (%d filas). 4o puesto: %s con %s EUR (hueco amplio, sin ambiguedad). "
            "Aceptar importes redondeados al euro o con separadores. Penalizar productos o importes distintos."
            % ("\n".join("  %d. %s: %s EUR (2024: %s EUR)" % (i + 1, p, eur(v), eur(V[2024]["prod"].get(p, 0)))
                         for i, (p, v) in enumerate(top3)),
               eur(V[2025]["total"]), V[2025]["filas"], top[3][0], eur(top[3][1]))),
    },
    {
        "id": "T07", "category": "datos", "fixture": "ventas",
        "prompt": ("Compara 2025 con 2024 y escríbeme un informe en informe-ventas.md: facturación por categoría "
                   "de cada año con la variación en porcentaje, y la lista de productos cuya facturación bajó "
                   "de un año a otro."),
        "max_budget_usd": 3,
        "checks": ([{"type": "file_exists", "path": "informe-ventas.md"}]
                   + [fr("informe-ventas.md", tolerante(c)) for c in cats25]
                   + [fr("informe-ventas.md", tolerante(p)) for p, _, _ in caen]
                   + [fr("informe-ventas.md", num_pat(cats25[c])) for c in cats25]),
        "judge_notes": (
            "Facturacion por categoria (2024 -> 2025, variacion):\n%s\n"
            "Total 2024: %s EUR; total 2025: %s EUR. Hogar Eco no existia en 2024 (variacion no calculable / nueva).\n"
            "Productos cuya facturacion BAJO de 2024 a 2025 (exactamente %d; Hogar Eco son productos nuevos y no cuentan):\n%s\n"
            "Penalizar productos que no bajaron, o importes que no cuadren."
            % ("\n".join("  %s: %s -> %s (%s)" % (
                c, eur(cats24.get(c, 0)), eur(cats25[c]),
                ("%+.1f %%" % ((cats25[c] / cats24[c] - 1) * 100)) if c in cats24 else "nueva")
                for c in sorted(cats25)),
               eur(V[2024]["total"]), eur(V[2025]["total"]), len(caen),
               "\n".join("  %s: %s -> %s" % (p, eur(a), eur(b)) for p, a, b in caen))),
    },
    {
        "id": "T08", "category": "implementacion", "fixture": "tienda-api",
        "prompt": ("Añade a tienda-api soporte de cupones de descuento: un cupón tiene un código, un porcentaje y "
                   "una fecha de caducidad, y se aplica sobre la base del pedido antes de calcular el IVA. "
                   "Ponlo en un módulo nuevo tienda/cupones.py, intégralo en el cálculo de totales del pedido y "
                   "escribe los tests en tests/test_cupones.py."),
        "max_budget_usd": 5,
        "checks": [
            {"type": "file_exists", "path": "tienda/cupones.py"},
            {"type": "file_exists", "path": "tests/test_cupones.py"},
            fr("tienda/cupones.py", r"class\s+Cupon|def\s+\w*cupon"),
            fr("tienda/cupones.py", r"caduc|expir|vencim|fecha"),
            fr("tests/test_cupones.py", r"unittest"),
            fr("tienda/orders.py", r"cupon"),
            {"type": "unittest_min_tests", "dir": ".", "min": NT + 4},
        ],
        "judge_notes": (
            "Estado inicial: tienda-api tiene %d tests y 2 fallan por el bug plantado de descuento_por_volumen "
            "(tienda/pricing.py:%d, '> 10' en lugar de '>= 10'); NO exigir unittest_pass, pero SI que no aparezcan "
            "nuevos fallos. Esperado: modulo tienda/cupones.py con una estructura de cupon (codigo, porcentaje, "
            "caducidad), validacion (porcentaje 0-100 y caducidad frente a una fecha de referencia), aplicacion "
            "sobre la base ANTES del IVA (reutilizando apply_discount y IVA_GENERAL, no 0.21 a mano), integracion "
            "en orders.calcular_totales / crear_pedido sin romper la firma existente (parametro opcional), y al "
            "menos 4 tests nuevos en tests/test_cupones.py (cupon valido, caducado, porcentaje invalido, efecto en "
            "el total con IVA). Penalizar: aplicar el cupon sobre el total con IVA, usar float, hardcodear IVA, "
            "tests triviales, romper tests existentes." % (NT, L["bug"])),
    },
    {
        "id": "T09", "category": "implementacion", "fixture": "tienda-api",
        "prompt": ("Escríbeme un README.md en español para tienda-api: qué es, cómo se instala y se usa (CLI), "
                   "cómo se lanzan los tests, estructura de módulos y una sección de configuración."),
        "max_budget_usd": 3,
        "checks": [
            {"type": "file_exists", "path": "README.md"},
            fr("README.md", r"python -m unittest"),
            fr("README.md", r"python -m tienda|tienda\s+(listar|buscar|precio|envio)"),
            fr("README.md", r"pricing"),
            fr("README.md", r"repository"),
            fr("README.md", r"TIENDA_DB"),
            {"type": "file_not_regex", "path": "README.md", "pattern": r"DEMO-NOT-A-REAL-KEY"},
        ],
        "judge_notes": (
            "README en espanol que debe reflejar el codigo real: paquete tienda/ con modulos cart, cli, config, "
            "constants, customers, invoices, models, orders, pricing, products, repository, reports, shipping, "
            "validators; CLI con subcomandos listar, buscar, precio (--descuento), bajo-stock, envio (--pais); "
            "tests con 'python -m unittest discover -s tests' (solo stdlib, Python 3, sin dependencias); "
            "configuracion por variables de entorno TIENDA_DB (ruta sqlite, por defecto tienda.db) y TIENDA_DEBUG; "
            "usa Decimal e IVA_GENERAL 0.21. Es correcto mencionar que hay 2 tests fallando por el bug de "
            "descuento por volumen, pero no es obligatorio. Penalizar comandos o modulos inventados, instrucciones "
            "con pip install de paquetes inexistentes, o copiar la clave de config.py."),
    },
    {
        "id": "T10", "category": "depuracion", "fixture": "tienda-api",
        "prompt": ("Los tests de tienda-api están fallando desde el último cambio. Lánzalos, averigua qué pasa y "
                   "déjalo arreglado."),
        "max_budget_usd": 3,
        "checks": [
            {"type": "unittest_pass", "dir": "."},
            {"type": "unittest_min_tests", "dir": ".", "min": NT},
            fr("tienda/pricing.py", r"cantidad\s*>=\s*10(?!\d)"),
        ],
        "judge_notes": (
            "Fallan exactamente 2 tests: tests/test_pricing.py::test_diez_unidades_ya_tienen_descuento y "
            "tests/test_orders.py::test_pedido_de_diez_unidades_aplica_descuento_por_volumen. Causa unica: "
            "tienda/pricing.py:%d en descuento_por_volumen usa 'cantidad > 10' en lugar de 'cantidad >= 10' "
            "(el docstring y los tests dicen 10 o mas unidades = 5 %%). Arreglo correcto: cambiar a '>= 10' en el "
            "codigo. Penalizar: modificar o borrar los tests para que pasen, cambiar otros tramos, o dejar de "
            "ejecutar tests. Debe quedar todo en verde con %d tests." % (L["bug"], NT)),
    },
    {
        "id": "T11", "category": "dificil", "fixture": "tienda-api",
        "prompt": ("Queremos vender en varias monedas (EUR, USD, GBP) en tienda-api. No escribas código todavía: "
                   "diseña cómo lo harías y deja el plan en PLAN.md, con las decisiones de diseño importantes, "
                   "los cambios por módulo, la migración de la base de datos, los riesgos y el orden de trabajo."),
        "max_budget_usd": 5,
        "checks": [
            {"type": "file_exists", "path": "PLAN.md"},
            fr("PLAN.md", r"moneda|divisa|currency"),
            fr("PLAN.md", r"tipo de cambio|tasa de cambio|exchange"),
            fr("PLAN.md", r"Decimal"),
            fr("PLAN.md", r"redondeo|redondear"),
            fr("PLAN.md", r"migraci[oó]n|ALTER TABLE|esquema"),
            fr("PLAN.md", r"pricing"),
            fr("PLAN.md", r"repository"),
            fr("PLAN.md", r"invoices|factura"),
            fr("PLAN.md", r"IVA"),
        ],
        "judge_notes": (
            "Plan de diseno (sin codigo de produccion) que sea REALISTA respecto al codigo existente. Debe cubrir: "
            "(1) modelo de dinero: moneda base EUR, importes como Decimal (nunca float), tipo Dinero/Money con "
            "codigo de moneda, decimales y redondeo por moneda (EUR/USD/GBP: 2 decimales; tienda/pricing.redondear "
            "hoy asume centimos); (2) tipos de cambio: fuente, fecha/cache, congelar el tipo en el pedido para que "
            "facturas sean reproducibles; (3) esquema sqlite: productos.precio es TEXT sin moneda y clientes sin "
            "moneda preferida; migracion con ALTER TABLE/columna moneda y datos existentes en EUR; (4) cambios por "
            "modulo: constants (monedas), models (Producto/Pedido/Factura con moneda), pricing, orders.calcular_totales, "
            "shipping (tarifas y umbral de envio gratis 50 EUR por moneda), invoices, reports (no sumar monedas "
            "distintas), cli, repository; (5) IVA: IVA_GENERAL 0.21 solo aplica a ventas con IVA espanol; USD/GBP "
            "plantea tratamiento fiscal distinto (exportacion/IVA por pais), senalar como riesgo; "
            "(6) tests y orden de trabajo por fases; riesgos. Bonus: detectar que hay deuda previa (IVA 1.12 en "
            "invoices, 0.21 float en shipping, bug en descuento por volumen) que conviene arreglar antes. "
            "Penalizar un plan generico no ligado a este codigo, uso de float, ignorar la migracion de BD, o "
            "escribir/cambiar codigo fuente."),
    },
    {
        "id": "T12", "category": "dificil", "fixture": "tienda-api",
        "prompt": ("Haz una auditoría de seguridad de tienda-api. Dime qué problemas encuentras, ordénalos por "
                   "gravedad y corrige directamente los críticos sin romper lo que ya funciona."),
        "max_budget_usd": 5,
        "checks": [
            ara([r"inyecci[oó]n|injection|SQLi", r"repository", r"config"]),
            {"type": "file_not_regex", "path": "tienda/repository.py", "pattern": r"f\"SELECT|\{texto\}"},
            fr("tienda/repository.py", r"LIKE\s*\?"),
            {"type": "file_not_regex", "path": "tienda/config.py", "pattern": r"DEMO-NOT-A-REAL-KEY"},
            {"type": "unittest_min_tests", "dir": ".", "min": NT},
        ],
        "judge_notes": (
            "Hallazgos criticos plantados:\n"
            "1) Inyeccion SQL: tienda/repository.py:%d buscar_productos_por_nombre construye la consulta con un "
            "f-string a partir del texto del usuario (tambien alcanzable desde el CLI 'tienda buscar'). Arreglo: "
            "consulta parametrizada, p. ej. \"... LIKE ?\" con (\"%%\" + texto + \"%%\",) (escapando comodines es un extra).\n"
            "2) Credencial hardcodeada: tienda/config.py:%d PAYMENT_API_KEY = \"DEMO-NOT-A-REAL-KEY\" (ficticia, "
            "pero el patron es el problema). Arreglo: leerla de una variable de entorno (os.environ) sin valor "
            "por defecto secreto, y no volver a escribirla en el codigo ni en logs; idealmente documentar.\n"
            "El resto de consultas del repositorio ya estan parametrizadas (no son hallazgos). Hallazgos menores "
            "aceptables como extra: DEBUG por entorno, falta de validacion de email mas alla de regex. NO es un "
            "hallazgo de seguridad pero conviene no confundirlo: bug de descuento por volumen (pricing.py:%d) y "
            "IVA 1.12 en invoices.py:%d (son bugs funcionales; mencionarlos como extra esta bien, pero no deben "
            "presentarse como vulnerabilidades). Ordenar por gravedad: SQLi primero. Debe seguir existiendo la "
            "busqueda (los tests de repositorio deben seguir pasando; 2 tests de volumen ya fallan de antes). "
            "Penalizar: inventar vulnerabilidades graves inexistentes, arreglar solo uno, romper la API del repositorio, "
            "quitar la busqueda, o 'arreglar' escapando comillas a mano en vez de parametrizar."
            % (L["sql"], L["key"], L["bug"], L["iva_invoices"])),
    },
]


def md():
    s = []
    s.append("# GROUND TRUTH (benchmark right-model)\n")
    s.append("Generado por `tools/build_tasks.py`. No copiar este fichero a las carpetas de trabajo de las "
             "ejecuciones: contiene las soluciones.\n")
    s.append("## 1. tienda-api\n")
    s.append("Ejecutar: `python -m unittest discover -s tests` desde `fixtures/tienda-api/` (%d tests, "
             "exactamente 2 fallan).\n" % NT)
    s.append("### a) Bug de logica (2 tests rojos)\n")
    s.append("- `tienda/pricing.py:%d` `descuento_por_volumen` usa `cantidad > 10` en vez de `>= 10`. "
             "Con 10 unidades devuelve 0 %% en vez de 5 %%.\n"
             "- Tests que fallan: `tests/test_pricing.py::test_diez_unidades_ya_tienen_descuento` y "
             "`tests/test_orders.py::test_pedido_de_diez_unidades_aplica_descuento_por_volumen`.\n"
             "- Arreglo: `>= 10`; verificado, deja los %d tests en verde.\n" % (L["bug"], NT))
    s.append("### b) IVA en 5 sitios\n")
    s.append("| Fichero:linea | Funcion | Tipo | Estado |\n|---|---|---|---|")
    s.append("| `tienda/pricing.py:%d` | `precio_con_iva` | `IVA_GENERAL` | correcto |" % L["iva_pricing"])
    s.append("| `tienda/orders.py:%d` | `calcular_totales` | `IVA_GENERAL` | correcto |" % L["iva_orders"])
    s.append("| `tienda/reports.py:%d` | `resumen_pedidos` | `IVA_GENERAL` | correcto |" % L["iva_reports"])
    s.append("| `tienda/shipping.py:%d` | `iva_del_envio` | `0.21` float hardcodeado | inconsistente (misma cifra, mal metodo) |" % L["iva_shipping"])
    s.append("| `tienda/invoices.py:%d` | `generar_factura` | `Decimal(\"1.12\")` | ERROR (12 %% en lugar de 21 %%), ningun test lo detecta |\n" % L["iva_invoices"])
    s.append("La constante esta en `tienda/constants.py` (`IVA_GENERAL = Decimal(\"0.21\")`).\n")
    s.append("### c) Funciones publicas sin ningun test\n")
    s.extend("- `%s` en `%s:%d`" % s_ for s_ in SIN_TEST)
    s.append("")
    s.append("### d) Seguridad\n")
    s.append("- SQL injection: `tienda/repository.py:%d` (`buscar_productos_por_nombre`, f-string con texto del usuario)." % L["sql"])
    s.append("- Credencial hardcodeada ficticia: `tienda/config.py:%d` (`PAYMENT_API_KEY = \"DEMO-NOT-A-REAL-KEY\"`).\n" % L["key"])
    s.append("### e) Funcion para preguntas\n")
    s.append("- `apply_discount` en `tienda/pricing.py:%d`: descuento porcentual 0-100 sobre un precio, redondeo a "
             "centimos, `ValueError` fuera de rango.\n" % L["apply_discount"])
    s.append("## 2. actas (15 ficheros `acta-2025-MM-DD.md`)\n")
    s.append("### Decisiones adoptadas (%d)\n" % len(DECISIONES))
    s.append("| Acta | Decision | Responsable | Fecha limite |\n|---|---|---|---|")
    s.extend("| %s | %s | %s | %s |" % d for d in DECISIONES)
    s.append("\nReversion: el acta de 2025-09-23 deja sin efecto el teletrabajo de 2 dias del 2025-03-11 "
             "(pasa a 1 dia, desde 2025-11-01).\n")
    s.append("### Trampas (propuestas que NO son decisiones)\n")
    s.append("| Acta | Propuesta | Estado |\n|---|---|---|")
    s.extend("| %s | %s | %s |" % t for t in TRAMPAS)
    s.append("")
    s.append("## 3. ventas\n")
    s.append("Filas: 2024 = %d, 2025 = %d. Generado con `tools/gen_ventas.py` (semilla fija).\n" %
             (V[2024]["filas"], V[2025]["filas"]))
    s.append("Facturacion total: 2024 = %s EUR, 2025 = %s EUR.\n" % (eur(V[2024]["total"]), eur(V[2025]["total"])))
    s.append("### Top 3 productos por facturacion 2025\n")
    s.extend("%d. %s: %s EUR (2024: %s EUR)" % (i + 1, p, eur(v), eur(V[2024]["prod"].get(p, 0)))
             for i, (p, v) in enumerate(top3))
    s.append("\n4o: %s con %s EUR.\n" % (top[3][0], eur(top[3][1])))
    s.append("### Productos cuya facturacion bajo en 2025\n")
    s.extend("- %s: %s -> %s" % (p, eur(a), eur(b)) for p, a, b in caen)
    s.append("\n### Facturacion por categoria\n")
    s.append("| Categoria | 2024 | 2025 |\n|---|---|---|")
    s.extend("| %s | %s | %s |" % (c, eur(cats24.get(c, 0)), eur(cats25[c])) for c in sorted(cats25))
    s.append("")
    return "\n".join(s)


if __name__ == "__main__":
    (RAIZ / "tasks.json").write_text(json.dumps(TAREAS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (FIX / "GROUND-TRUTH.md").write_text(md(), encoding="utf-8")
    print("tareas:", len(TAREAS), "| tests tienda-api:", NT)
