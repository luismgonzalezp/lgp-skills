import unittest
from decimal import Decimal

from tienda.cart import Carrito

from datos import producto


class TestCarrito(unittest.TestCase):
    def setUp(self):
        self.carrito = Carrito()
        self.p1 = producto(1, "Taza", "10.00")
        self.p2 = producto(2, "Plato", "4.50")

    def test_carrito_nuevo_esta_vacio(self):
        self.assertTrue(self.carrito.esta_vacio())
        self.assertEqual(self.carrito.subtotal(), Decimal("0.00"))

    def test_anadir_acumula_cantidad(self):
        self.carrito.anadir(self.p1, 2)
        self.assertEqual(self.carrito.anadir(self.p1, 3), 5)
        self.assertEqual(self.carrito.num_articulos(), 5)

    def test_subtotal_varias_lineas(self):
        self.carrito.anadir(self.p1, 2)
        self.carrito.anadir(self.p2, 2)
        self.assertEqual(self.carrito.subtotal(), Decimal("29.00"))

    def test_quitar(self):
        self.carrito.anadir(self.p1)
        self.carrito.quitar(1)
        self.assertTrue(self.carrito.esta_vacio())

    def test_quitar_inexistente(self):
        with self.assertRaises(KeyError):
            self.carrito.quitar(99)

    def test_vaciar(self):
        self.carrito.anadir(self.p1)
        self.carrito.anadir(self.p2)
        self.carrito.vaciar()
        self.assertEqual(self.carrito.lineas(), [])

    def test_cantidad_invalida(self):
        with self.assertRaises(ValueError):
            self.carrito.anadir(self.p1, 0)


if __name__ == "__main__":
    unittest.main()
