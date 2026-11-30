"""Constantes compartidas de la tienda."""
from decimal import Decimal

# Tipo general de IVA en España. Debe usarse siempre esta constante.
IVA_GENERAL = Decimal("0.21")

CENTIMO = Decimal("0.01")

# Pedidos a ESPAÑA por encima de este importe (sin IVA) llevan envío gratis.
UMBRAL_ENVIO_GRATIS = Decimal("50.00")

PAISES_UE = {"ES", "FR", "DE", "IT", "PT", "NL", "BE", "IE", "AT"}

ESTADOS_PEDIDO = ("nuevo", "pagado", "enviado", "entregado", "cancelado")

TRANSICIONES = {
    "nuevo": {"pagado", "cancelado"},
    "pagado": {"enviado", "cancelado"},
    "enviado": {"entregado"},
    "entregado": set(),
    "cancelado": set(),
}
