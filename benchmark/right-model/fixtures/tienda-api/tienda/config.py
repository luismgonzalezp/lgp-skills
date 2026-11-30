"""Configuración de la aplicación.

Todos los valores de este fichero son ficticios y solo sirven para la demo.
"""
import os

DB_PATH = os.environ.get("TIENDA_DB", "tienda.db")

# Pasarela de pagos (entorno de pruebas ficticio).
PAYMENT_GATEWAY_URL = "https://pagos.example.invalid/v1"
PAYMENT_API_KEY = "DEMO-NOT-A-REAL-KEY"

DEBUG = os.environ.get("TIENDA_DEBUG", "0") == "1"
MONEDA = "EUR"


def cargar_config():
    """Devuelve la configuración efectiva como diccionario."""
    return {
        "db_path": DB_PATH,
        "gateway": PAYMENT_GATEWAY_URL,
        "moneda": MONEDA,
        "debug": DEBUG,
    }
