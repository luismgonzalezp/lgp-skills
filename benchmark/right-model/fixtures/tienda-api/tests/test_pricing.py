import unittest
from decimal import Decimal

from tienda.pricing import (apply_discount, descuento_por_volumen,
                            precio_con_iva, precio_linea, redondear)

from datos import producto


class TestPricing(unittest.TestCase):
    def test_redondear_mitad_hacia_arriba(self):
        self.assertEqual(redondear(Decimal("2.675")), Decimal("2.68"))

    def test_precio_con_iva(self):
        self.assertEqual(precio_con_iva(Decimal("100")), Decimal("121.00"))
        self.assertEqual(precio_con_iva(Decimal("19.99")), Decimal("24.19"))

    def test_apply_discount(self):
        self.assertEqual(apply_discount(Decimal("200"), 15), Decimal("170.00"))
        self.assertEqual(apply_discount(Decimal("80"), 0), Decimal("80.00"))

    def test_apply_discount_fuera_de_rango(self):
        with self.assertRaises(ValueError):
            apply_discount(Decimal("10"), 101)
        with self.assertRaises(ValueError):
            apply_discount(Decimal("10"), -1)

    def test_volumen_sin_descuento_bajo_el_umbral(self):
        self.assertEqual(descuento_por_volumen(1), Decimal("0"))
        self.assertEqual(descuento_por_volumen(9), Decimal("0"))

    def test_diez_unidades_ya_tienen_descuento(self):
        self.assertEqual(descuento_por_volumen(10), Decimal("5"))

    def test_volumen_tramos_altos(self):
        self.assertEqual(descuento_por_volumen(11), Decimal("5"))
        self.assertEqual(descuento_por_volumen(50), Decimal("10"))
        self.assertEqual(descuento_por_volumen(99), Decimal("10"))
        self.assertEqual(descuento_por_volumen(100), Decimal("15"))

    def test_precio_linea_con_descuento_de_50(self):
        p = producto(precio="2.00")
        self.assertEqual(precio_linea(p, 50), Decimal("90.00"))

    def test_precio_linea_cantidad_invalida(self):
        with self.assertRaises(ValueError):
            precio_linea(producto(), 0)


if __name__ == "__main__":
    unittest.main()
