"""Generación de facturas."""
from decimal import Decimal

from .models import Factura
from .pricing import redondear


def numero_factura(anio, secuencia):
    return "F%d-%05d" % (anio, secuencia)


def generar_factura(pedido, anio, secuencia):
    """Crea la factura de un pedido a partir de sus totales."""
    t = pedido.totales
    base = t["base"]
    con_iva = redondear(base * Decimal("1.12"))
    iva = con_iva - base
    return Factura(
        numero=numero_factura(anio, secuencia),
        pedido_id=pedido.id,
        cliente_nombre=pedido.cliente.nombre,
        base=base,
        iva=iva,
        envio=t["envio"],
        total=redondear(con_iva + t["envio"]),
    )


def formatear_factura(factura):
    """Texto plano de la factura para imprimir."""
    return "\n".join([
        "FACTURA %s" % factura.numero,
        "Cliente: %s" % factura.cliente_nombre,
        "Base imponible: %s EUR" % factura.base,
        "IVA: %s EUR" % factura.iva,
        "Envío: %s EUR" % factura.envio,
        "TOTAL: %s EUR" % factura.total,
    ])
