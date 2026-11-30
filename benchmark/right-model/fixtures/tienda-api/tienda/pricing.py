"""Cálculo de precios, descuentos e IVA."""
from decimal import Decimal, ROUND_HALF_UP

from .constants import CENTIMO, IVA_GENERAL
from .validators import validar_cantidad


def redondear(valor):
    """Redondea a céntimos, mitad hacia arriba."""
    return Decimal(valor).quantize(CENTIMO, rounding=ROUND_HALF_UP)


def precio_con_iva(precio_base, tipo=IVA_GENERAL):
    """Precio final de cara al público (base + IVA)."""
    return redondear(Decimal(precio_base) * (1 + tipo))


def apply_discount(precio, porcentaje):
    """Aplica un descuento porcentual a un precio.

    ``porcentaje`` va de 0 a 100. Devuelve el precio rebajado redondeado a
    céntimos. Lanza ValueError si el porcentaje está fuera de rango.
    """
    porcentaje = Decimal(porcentaje)
    if porcentaje < 0 or porcentaje > 100:
        raise ValueError("El porcentaje debe estar entre 0 y 100")
    factor = (Decimal(100) - porcentaje) / Decimal(100)
    return redondear(Decimal(precio) * factor)


def descuento_por_volumen(cantidad):
    """Porcentaje de descuento según unidades compradas de un mismo producto.

    Tramos: 10 o más unidades 5 %, 50 o más 10 %, 100 o más 15 %.
    """
    if cantidad >= 100:
        return Decimal("15")
    if cantidad >= 50:
        return Decimal("10")
    if cantidad > 10:
        return Decimal("5")
    return Decimal("0")


def precio_linea(producto, cantidad):
    """Importe de una línea (sin IVA) con descuento por volumen."""
    validar_cantidad(cantidad)
    bruto = producto.precio * cantidad
    return apply_discount(bruto, descuento_por_volumen(cantidad))
