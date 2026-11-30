"""Interfaz de línea de comandos de la tienda."""
import argparse
from decimal import Decimal

from . import config, repository
from .pricing import apply_discount, precio_con_iva
from .products import productos_bajo_stock
from .shipping import envio_gratis


def _parser():
    p = argparse.ArgumentParser(prog="tienda", description="Tienda Demo S.L.")
    sub = p.add_subparsers(dest="orden", required=True)
    sub.add_parser("listar", help="Lista todos los productos")
    b = sub.add_parser("buscar", help="Busca productos por nombre")
    b.add_argument("texto")
    pr = sub.add_parser("precio", help="Precio final con IVA y descuento")
    pr.add_argument("precio")
    pr.add_argument("--descuento", default="0")
    sub.add_parser("bajo-stock", help="Productos con poco stock")
    e = sub.add_parser("envio", help="Consulta si hay envío gratis")
    e.add_argument("subtotal")
    e.add_argument("--pais", default="ES")
    return p


def main(argv=None):
    args = _parser().parse_args(argv)
    conn = repository.conectar(config.DB_PATH)
    if args.orden == "listar":
        for prod in repository.listar_productos(conn):
            print("%s\t%s\t%s EUR" % (prod.id, prod.nombre, precio_con_iva(prod.precio)))
    elif args.orden == "buscar":
        for prod in repository.buscar_productos_por_nombre(conn, args.texto):
            print("%s\t%s" % (prod.id, prod.nombre))
    elif args.orden == "precio":
        rebajado = apply_discount(Decimal(args.precio), args.descuento)
        print("%s EUR" % precio_con_iva(rebajado))
    elif args.orden == "bajo-stock":
        for prod in productos_bajo_stock(repository.listar_productos(conn)):
            print("%s\t%s unidades" % (prod.nombre, prod.stock))
    elif args.orden == "envio":
        print("gratis" if envio_gratis(Decimal(args.subtotal), args.pais) else "de pago")
    return 0
