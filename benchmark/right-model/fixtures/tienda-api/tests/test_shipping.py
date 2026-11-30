import unittest
from decimal import Decimal

from tienda.shipping import calcular_envio, iva_del_envio


class TestEnvio(unittest.TestCase):
    def test_espana_bajo_umbral(self):
        self.assertEqual(calcular_envio(Decimal("49.99")), Decimal("4.95"))

    def test_espana_en_el_umbral_es_gratis(self):
        self.assertEqual(calcular_envio(Decimal("50.00")), Decimal("0.00"))

    def test_union_europea(self):
        self.assertEqual(calcular_envio(Decimal("500"), "FR"), Decimal("9.90"))

    def test_resto_del_mundo(self):
        self.assertEqual(calcular_envio(Decimal("500"), "US"), Decimal("19.90"))

    def test_iva_del_envio(self):
        self.assertEqual(iva_del_envio(Decimal("10.00")), Decimal("2.10"))


if __name__ == "__main__":
    unittest.main()
