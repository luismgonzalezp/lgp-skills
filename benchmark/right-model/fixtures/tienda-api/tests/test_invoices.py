import unittest

from tienda.invoices import generar_factura, numero_factura
from tienda.orders import crear_pedido

from datos import cliente, linea


class TestFacturas(unittest.TestCase):
    def test_numero_factura(self):
        self.assertEqual(numero_factura(2025, 42), "F2025-00042")

    def test_factura_recoge_datos_del_pedido(self):
        pedido = crear_pedido(9, cliente(), [linea()])
        f = generar_factura(pedido, 2025, 1)
        self.assertEqual(f.numero, "F2025-00001")
        self.assertEqual(f.pedido_id, 9)
        self.assertEqual(f.cliente_nombre, "Ana Prueba")
        self.assertEqual(f.base, pedido.totales["base"])


if __name__ == "__main__":
    unittest.main()
