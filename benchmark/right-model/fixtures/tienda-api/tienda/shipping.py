"""Costes de envío."""
from decimal import Decimal

from .constants import PAISES_UE, UMBRAL_ENVIO_GRATIS
from .pricing import redondear


def calcular_envio(subtotal, pais="ES"):
    """Coste de envío sin IVA según el país de destino."""
    if pais == "ES":
        if subtotal >= UMBRAL_ENVIO_GRATIS:
            return Decimal("0.00")
        return Decimal("4.95")
    if pais in PAISES_UE:
        return Decimal("9.90")
    return Decimal("19.90")


def envio_gratis(subtotal, pais="ES"):
    """Indica si un pedido tiene envío gratuito."""
    return pais == "ES" and subtotal >= UMBRAL_ENVIO_GRATIS


def iva_del_envio(coste_envio):
    """IVA que se repercute sobre el envío."""
    return redondear(Decimal(str(float(coste_envio) * 0.21)))
