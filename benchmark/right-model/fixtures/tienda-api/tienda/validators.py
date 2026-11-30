"""Validaciones de entrada."""
import re
from decimal import Decimal

_RE_CP = re.compile(r"^\d{5}$")


def validar_cantidad(cantidad):
    """La cantidad debe ser un entero positivo."""
    if not isinstance(cantidad, int) or isinstance(cantidad, bool):
        raise TypeError("La cantidad debe ser un entero")
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor que cero")
    return cantidad


def validar_precio(precio):
    """El precio no puede ser negativo."""
    precio = Decimal(precio)
    if precio < 0:
        raise ValueError("El precio no puede ser negativo")
    return precio


def validar_codigo_postal(cp):
    """Código postal español: cinco dígitos."""
    if not _RE_CP.match(str(cp)):
        raise ValueError("Código postal no válido: %r" % (cp,))
    return str(cp)
