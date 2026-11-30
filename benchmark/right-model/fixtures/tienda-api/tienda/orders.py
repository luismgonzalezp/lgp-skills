"""Creación y ciclo de vida de pedidos."""
from decimal import Decimal

from .constants import IVA_GENERAL, TRANSICIONES
from .customers import descuento_fidelidad
from .models import Pedido
from .pricing import apply_discount, precio_linea, redondear
from .shipping import calcular_envio


def calcular_totales(lineas, cliente):
    """Calcula base, IVA, envío y total de un pedido."""
    base = sum((precio_linea(l.producto, l.cantidad) for l in lineas), Decimal("0"))
    base = apply_discount(base, descuento_fidelidad(cliente))
    iva = redondear(base * IVA_GENERAL)
    envio = calcular_envio(base, cliente.pais)
    return {
        "base": base,
        "iva": iva,
        "envio": envio,
        "total": redondear(base + iva + envio),
    }


def crear_pedido(id, cliente, lineas):
    if not lineas:
        raise ValueError("Un pedido necesita al menos una línea")
    pedido = Pedido(id=id, cliente=cliente, lineas=list(lineas))
    pedido.totales = calcular_totales(pedido.lineas, cliente)
    return pedido


def cambiar_estado(pedido, nuevo_estado):
    permitidos = TRANSICIONES.get(pedido.estado, set())
    if nuevo_estado not in permitidos:
        raise ValueError("No se puede pasar de %s a %s" % (pedido.estado, nuevo_estado))
    pedido.estado = nuevo_estado
    return pedido
