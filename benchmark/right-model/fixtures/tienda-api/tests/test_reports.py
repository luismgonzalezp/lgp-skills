import unittest
from decimal import Decimal

from tienda.orders import crear_pedido
from tienda.reports import resumen_pedidos, ticket_medio

from datos import cliente, linea, producto


class TestInformes(unittest.TestCase):
    def setUp(self):
        p = producto(precio="30.00")
        self.pedidos = [
            crear_pedido(1, cliente(), [linea(p, 2)]),  # base 60.00, total 72.60
            crear_pedido(2, cliente(), [linea(p, 4)]),  # base 120.00, total 145.20
        ]

    def test_resumen(self):
        r = resumen_pedidos(self.pedidos)
        self.assertEqual(r["num_pedidos"], 2)
        self.assertEqual(r["base"], Decimal("180.00"))
        self.assertEqual(r["iva_estimado"], Decimal("37.80"))

    def test_ticket_medio(self):
        self.assertEqual(ticket_medio(self.pedidos), Decimal("108.90"))

    def test_ticket_medio_sin_pedidos(self):
        self.assertEqual(ticket_medio([]), Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
