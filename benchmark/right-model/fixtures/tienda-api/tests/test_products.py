import unittest

from tienda.products import (buscar_por_nombre, descontar_stock,
                             filtrar_por_categoria, reponer_stock)

from datos import producto


class TestProductos(unittest.TestCase):
    def setUp(self):
        self.catalogo = [
            producto(1, "Taza azul", "5.00", "hogar", 3),
            producto(2, "Taza roja", "5.50", "hogar", 8),
            producto(3, "Libreta", "2.00", "papeleria", 20),
        ]

    def test_filtrar_por_categoria(self):
        self.assertEqual([p.id for p in filtrar_por_categoria(self.catalogo, "hogar")], [1, 2])

    def test_buscar_ignora_mayusculas(self):
        self.assertEqual([p.id for p in buscar_por_nombre(self.catalogo, "TAZA")], [1, 2])

    def test_descontar_stock(self):
        self.assertEqual(descontar_stock(self.catalogo[0], 2), 1)

    def test_descontar_stock_insuficiente(self):
        with self.assertRaises(ValueError):
            descontar_stock(self.catalogo[0], 4)

    def test_reponer_stock(self):
        self.assertEqual(reponer_stock(self.catalogo[0], 7), 10)


if __name__ == "__main__":
    unittest.main()
