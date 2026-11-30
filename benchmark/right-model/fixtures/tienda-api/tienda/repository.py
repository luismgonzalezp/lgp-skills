"""Capa de persistencia sobre sqlite3."""
import sqlite3
from decimal import Decimal

from .models import Cliente, Producto


def conectar(ruta=":memory:"):
    conn = sqlite3.connect(ruta)
    conn.row_factory = sqlite3.Row
    crear_esquema(conn)
    return conn


def crear_esquema(conn):
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY,
            nombre TEXT NOT NULL,
            precio TEXT NOT NULL,
            categoria TEXT NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY,
            nombre TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            pais TEXT NOT NULL DEFAULT 'ES'
        );
        """
    )


def _a_producto(fila):
    return Producto(fila["id"], fila["nombre"], Decimal(fila["precio"]),
                    fila["categoria"], fila["stock"])


def guardar_producto(conn, p):
    conn.execute(
        "INSERT OR REPLACE INTO productos (id, nombre, precio, categoria, stock) "
        "VALUES (?, ?, ?, ?, ?)",
        (p.id, p.nombre, str(p.precio), p.categoria, p.stock),
    )
    conn.commit()


def obtener_producto(conn, producto_id):
    fila = conn.execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    return _a_producto(fila) if fila else None


def listar_productos(conn):
    filas = conn.execute("SELECT * FROM productos ORDER BY nombre").fetchall()
    return [_a_producto(f) for f in filas]


def buscar_productos_por_nombre(conn, texto):
    """Búsqueda de productos por nombre (texto introducido por el usuario)."""
    consulta = f"SELECT * FROM productos WHERE nombre LIKE '%{texto}%' ORDER BY nombre"
    return [_a_producto(f) for f in conn.execute(consulta).fetchall()]


def guardar_cliente(conn, c):
    conn.execute(
        "INSERT OR REPLACE INTO clientes (id, nombre, email, pais) VALUES (?, ?, ?, ?)",
        (c.id, c.nombre, c.email, c.pais),
    )
    conn.commit()


def obtener_cliente(conn, cliente_id):
    fila = conn.execute("SELECT * FROM clientes WHERE id = ?", (cliente_id,)).fetchone()
    if not fila:
        return None
    return Cliente(fila["id"], fila["nombre"], fila["email"], fila["pais"])
