"""Carrito de la compra en memoria."""
from decimal import Decimal

from .models import LineaPedido
from .pricing import precio_linea, redondear
from .validators import validar_cantidad


class Carrito:
    def __init__(self):
        self._lineas = {}

    def anadir(self, producto, cantidad=1):
        validar_cantidad(cantidad)
        if producto.id in self._lineas:
            self._lineas[producto.id].cantidad += cantidad
        else:
            self._lineas[producto.id] = LineaPedido(producto, cantidad)
        return self._lineas[producto.id].cantidad

    def quitar(self, producto_id):
        if producto_id not in self._lineas:
            raise KeyError("El producto %s no está en el carrito" % producto_id)
        del self._lineas[producto_id]

    def vaciar(self):
        self._lineas.clear()

    def lineas(self):
        return list(self._lineas.values())

    def num_articulos(self):
        return sum(l.cantidad for l in self._lineas.values())

    def subtotal(self):
        total = Decimal("0")
        for linea in self._lineas.values():
            total += precio_linea(linea.producto, linea.cantidad)
        return redondear(total)

    def esta_vacio(self):
        return not self._lineas
