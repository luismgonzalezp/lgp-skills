import unittest

from tienda import repository

from datos import cliente, producto


class TestRepositorio(unittest.TestCase):
    def setUp(self):
        self.conn = repository.conectar(":memory:")
        repository.guardar_producto(self.conn, producto(1, "Cafetera", "49.90"))
        repository.guardar_producto(self.conn, producto(2, "Azucar moreno", "6.50"))

    def tearDown(self):
        self.conn.close()

    def test_guardar_y_obtener_producto(self):
        p = repository.obtener_producto(self.conn, 1)
        self.assertEqual(p.nombre, "Cafetera")
        self.assertEqual(str(p.precio), "49.90")

    def test_obtener_producto_inexistente(self):
        self.assertIsNone(repository.obtener_producto(self.conn, 99))

    def test_listar_ordenado_por_nombre(self):
        nombres = [p.nombre for p in repository.listar_productos(self.conn)]
        self.assertEqual(nombres, ["Azucar moreno", "Cafetera"])

    def test_buscar_por_nombre(self):
        res = repository.buscar_productos_por_nombre(self.conn, "Cafetera")
        self.assertEqual([p.id for p in res], [1])

    def test_guardar_y_obtener_cliente(self):
        repository.guardar_cliente(self.conn, cliente(5))
        c = repository.obtener_cliente(self.conn, 5)
        self.assertEqual(c.email, "ana@example.invalid")
        self.assertIsNone(repository.obtener_cliente(self.conn, 6))


if __name__ == "__main__":
    unittest.main()
