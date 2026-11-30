import unittest
from decimal import Decimal

from tienda.orders import calcular_totales, cambiar_estado, crear_pedido

from datos import cliente, linea, producto


class TestPedidos(unittest.TestCase):
    def test_totales_cliente_nuevo_envio_gratis(self):
        t = calcular_totales([linea(producto(precio="30.00"), 2)], cliente())
        self.assertEqual(t["base"], Decimal("60.00"))
        self.assertEqual(t["iva"], Decimal("12.60"))
        self.assertEqual(t["envio"], Decimal("0.00"))
        self.assertEqual(t["total"], Decimal("72.60"))

    def test_totales_con_descuento_de_fidelidad(self):
        t = calcular_totales([linea(producto(precio="30.00"), 2)],
                             cliente(pedidos_previos=5))
        self.assertEqual(t["base"], Decimal("58.80"))
        self.assertEqual(t["iva"], Decimal("12.35"))
        self.assertEqual(t["total"], Decimal("71.15"))

    def test_pedido_pequeno_paga_envio(self):
        t = calcular_totales([linea(producto(precio="10.00"), 1)], cliente())
        self.assertEqual(t["envio"], Decimal("4.95"))
        self.assertEqual(t["total"], Decimal("17.05"))

    def test_pedido_de_diez_unidades_aplica_descuento_por_volumen(self):
        t = calcular_totales([linea(producto(precio="5.00"), 10)], cliente())
        self.assertEqual(t["base"], Decimal("47.50"))

    def test_pedido_sin_lineas(self):
        with self.assertRaises(ValueError):
            crear_pedido(1, cliente(), [])

    def test_crear_pedido_guarda_totales(self):
        pedido = crear_pedido(7, cliente(), [linea()])
        self.assertEqual(pedido.estado, "nuevo")
        self.assertIn("total", pedido.totales)

    def test_cambio_de_estado_valido(self):
        pedido = crear_pedido(1, cliente(), [linea()])
        cambiar_estado(pedido, "pagado")
        cambiar_estado(pedido, "enviado")
        self.assertEqual(pedido.estado, "enviado")

    def test_cambio_de_estado_invalido(self):
        pedido = crear_pedido(1, cliente(), [linea()])
        with self.assertRaises(ValueError):
            cambiar_estado(pedido, "entregado")


if __name__ == "__main__":
    unittest.main()
