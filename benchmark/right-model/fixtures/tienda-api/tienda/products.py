"""Lógica de catálogo y stock."""
from .validators import validar_cantidad


def filtrar_por_categoria(productos, categoria):
    return [p for p in productos if p.categoria == categoria]


def buscar_por_nombre(productos, texto):
    texto = texto.lower()
    return [p for p in productos if texto in p.nombre.lower()]


def productos_bajo_stock(productos, minimo=5):
    """Productos cuyo stock está por debajo del mínimo indicado."""
    return sorted((p for p in productos if p.stock < minimo), key=lambda p: p.stock)


def descontar_stock(producto, cantidad):
    validar_cantidad(cantidad)
    if producto.stock < cantidad:
        raise ValueError("Stock insuficiente de %s" % producto.nombre)
    producto.stock -= cantidad
    return producto.stock


def reponer_stock(producto, cantidad):
    validar_cantidad(cantidad)
    producto.stock += cantidad
    return producto.stock
