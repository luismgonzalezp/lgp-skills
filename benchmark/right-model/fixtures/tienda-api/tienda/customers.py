"""Gestión de clientes."""
import re
from decimal import Decimal

from .models import Cliente

_RE_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.IGNORECASE)


def validar_email(email):
    return bool(_RE_EMAIL.match(email or ""))


def crear_cliente(id, nombre, email, pais="ES"):
    if not nombre.strip():
        raise ValueError("El nombre es obligatorio")
    if not validar_email(email):
        raise ValueError("Email no válido: %r" % (email,))
    return Cliente(id=id, nombre=nombre.strip(), email=email.lower(), pais=pais)


def descuento_fidelidad(cliente):
    """Porcentaje de descuento por antigüedad (pedidos previos)."""
    if cliente.pedidos_previos >= 20:
        return Decimal("5")
    if cliente.pedidos_previos >= 5:
        return Decimal("2")
    return Decimal("0")


def es_cliente_vip(cliente):
    """Un cliente es VIP con 20 pedidos o más de 2000 euros gastados."""
    return cliente.pedidos_previos >= 20 or cliente.total_gastado >= Decimal("2000")


def registrar_compra(cliente, importe):
    cliente.pedidos_previos += 1
    cliente.total_gastado += Decimal(importe)
    return cliente
