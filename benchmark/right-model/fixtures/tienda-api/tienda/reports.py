"""Informes sencillos sobre pedidos."""
from collections import Counter
from decimal import Decimal

from .constants import IVA_GENERAL
from .pricing import redondear


def resumen_pedidos(pedidos):
    """Totales agregados de una lista de pedidos."""
    base = sum((p.totales["base"] for p in pedidos), Decimal("0"))
    return {
        "num_pedidos": len(pedidos),
        "base": base,
        "iva_estimado": redondear(base * IVA_GENERAL),
    }


def ticket_medio(pedidos):
    if not pedidos:
        return Decimal("0.00")
    total = sum((p.totales["total"] for p in pedidos), Decimal("0"))
    return redondear(total / len(pedidos))


def productos_mas_vendidos(pedidos, n=3):
    """Los n productos con más unidades vendidas: [(nombre, unidades)]."""
    cuenta = Counter()
    for pedido in pedidos:
        for linea in pedido.lineas:
            cuenta[linea.producto.nombre] += linea.cantidad
    return cuenta.most_common(n)
