"""Modelos de dominio: productos, clientes, líneas y pedidos."""
from dataclasses import dataclass, field
from decimal import Decimal
from typing import List, Optional


@dataclass
class Producto:
    id: int
    nombre: str
    precio: Decimal  # precio base, sin IVA
    categoria: str = "general"
    stock: int = 0


@dataclass
class Cliente:
    id: int
    nombre: str
    email: str
    pais: str = "ES"
    pedidos_previos: int = 0
    total_gastado: Decimal = Decimal("0")


@dataclass
class LineaPedido:
    producto: Producto
    cantidad: int


@dataclass
class Pedido:
    id: int
    cliente: Cliente
    lineas: List[LineaPedido] = field(default_factory=list)
    estado: str = "nuevo"
    totales: Optional[dict] = None


@dataclass
class Factura:
    numero: str
    pedido_id: int
    cliente_nombre: str
    base: Decimal
    iva: Decimal
    envio: Decimal
    total: Decimal
