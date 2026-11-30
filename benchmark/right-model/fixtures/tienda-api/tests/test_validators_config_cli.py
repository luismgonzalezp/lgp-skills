import contextlib
import io
import unittest
from decimal import Decimal
from unittest import mock

from tienda import cli, config
from tienda.validators import (validar_cantidad, validar_codigo_postal,
                               validar_precio)


class TestValidadores(unittest.TestCase):
    def test_cantidad(self):
        self.assertEqual(validar_cantidad(3), 3)
        with self.assertRaises(ValueError):
            validar_cantidad(-1)
        with self.assertRaises(TypeError):
            validar_cantidad(1.5)
        with self.assertRaises(TypeError):
            validar_cantidad(True)

    def test_precio(self):
        self.assertEqual(validar_precio("3.50"), Decimal("3.50"))
        with self.assertRaises(ValueError):
            validar_precio("-0.01")

    def test_codigo_postal(self):
        self.assertEqual(validar_codigo_postal("28001"), "28001")
        with self.assertRaises(ValueError):
            validar_codigo_postal("2800")


class TestConfigYCli(unittest.TestCase):
    def test_cargar_config(self):
        cfg = config.cargar_config()
        self.assertEqual(cfg["moneda"], "EUR")
        self.assertIn("db_path", cfg)

    def test_cli_precio(self):
        salida = io.StringIO()
        with mock.patch.object(config, "DB_PATH", ":memory:"), \
                contextlib.redirect_stdout(salida):
            codigo = cli.main(["precio", "100", "--descuento", "10"])
        self.assertEqual(codigo, 0)
        self.assertEqual(salida.getvalue().strip(), "108.90 EUR")


if __name__ == "__main__":
    unittest.main()
