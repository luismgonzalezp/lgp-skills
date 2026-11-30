import unittest
from decimal import Decimal

from tienda.customers import (crear_cliente, descuento_fidelidad,
                              registrar_compra, validar_email)

from datos import cliente


class TestClientes(unittest.TestCase):
    def test_validar_email(self):
        self.assertTrue(validar_email("persona@example.invalid"))
        self.assertFalse(validar_email("sin-arroba.example"))
        self.assertFalse(validar_email(""))
        self.assertFalse(validar_email(None))

    def test_crear_cliente_normaliza(self):
        c = crear_cliente(3, "  Luis Demo ", "LUIS@Example.Invalid")
        self.assertEqual(c.nombre, "Luis Demo")
        self.assertEqual(c.email, "luis@example.invalid")

    def test_crear_cliente_invalido(self):
        with self.assertRaises(ValueError):
            crear_cliente(1, "   ", "a@example.invalid")
        with self.assertRaises(ValueError):
            crear_cliente(1, "Ana", "mal")

    def test_descuento_fidelidad(self):
        self.assertEqual(descuento_fidelidad(cliente(pedidos_previos=4)), Decimal("0"))
        self.assertEqual(descuento_fidelidad(cliente(pedidos_previos=5)), Decimal("2"))
        self.assertEqual(descuento_fidelidad(cliente(pedidos_previos=20)), Decimal("5"))

    def test_registrar_compra(self):
        c = registrar_compra(cliente(), "25.50")
        self.assertEqual(c.pedidos_previos, 1)
        self.assertEqual(c.total_gastado, Decimal("25.50"))


if __name__ == "__main__":
    unittest.main()
