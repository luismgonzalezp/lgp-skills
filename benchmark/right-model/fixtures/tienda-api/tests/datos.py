"""Datos de prueba compartidos (todos ficticios)."""
from decimal import Decimal

from tienda.models import Cliente, LineaPedido, Producto


def producto(id=1, nombre="Cafetera Demo", precio="30.00", categoria="hogar", stock=10):
    return Producto(id, nombre, Decimal(precio), categoria, stock)


def cliente(id=1, pedidos_previos=0, pais="ES"):
    return Cliente(id, "Ana Prueba", "ana@example.invalid", pais, pedidos_previos)


def linea(prod=None, cantidad=1):
    return LineaPedido(prod or producto(), cantidad)
