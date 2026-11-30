"""Genera ventas-2024.csv y ventas-2025.csv (datos ficticios, semilla fija).

Uso: python gen_ventas.py [directorio_salida]
Por defecto escribe en ../fixtures/ventas/.
"""
import csv
import datetime as dt
import random
import sys
from pathlib import Path

SEED = 20250101
REGIONES = ["Norte", "Sur", "Este", "Oeste", "Centro"]

# nombre, categoria, precio 2024, unidades medias por venta, peso 2024, peso 2025
PRODUCTOS = [
    ("Cafetera Industrial Aurora", "Electrodomésticos", 420.00, 3, 10, 14),
    ("Robot de Cocina Zeta",       "Electrodomésticos", 289.00, 3, 9, 12),
    ("Horno Compacto Brisa",       "Electrodomésticos", 199.00, 3, 8, 11),
    ("Aspiradora Vento",           "Electrodomésticos", 129.00, 4, 8, 6),   # cae en 2025
    ("Batidora Mini Pop",          "Electrodomésticos", 39.90,  6, 7, 7),
    ("Juego de Sartenes Roble",    "Menaje",            54.00,  5, 7, 7),
    ("Cuchillos Chef Serie 5",     "Menaje",            72.50,  4, 5, 5),
    ("Vajilla Costa 24 piezas",    "Menaje",            86.00,  4, 6, 5),
    ("Tarros Hermeticos Set 6",    "Menaje",            18.90,  9, 6, 6),
    ("Tabla de Corte Bambú",       "Menaje",            14.50,  10, 5, 5),
    ("Juego de Sábanas Lino",      "Textil",            48.00,  5, 6, 6),
    ("Edredón Nórdico Plus",       "Textil",            95.00,  3, 5, 4),   # cae en 2025
    ("Toallas Algodón Pack 4",     "Textil",            29.90,  8, 6, 6),
    ("Cortina Opaca Bruma",        "Textil",            35.00,  5, 4, 4),
    ("Cesta Fibra Reciclada",      "Hogar Eco",         22.00,  6, 0, 6),
    ("Vasos Vidrio Reciclado x6",  "Hogar Eco",         16.50,  8, 0, 6),
    ("Cojín Algodón Orgánico",     "Hogar Eco",         19.00,  6, 0, 5),
    ("Organizador Cartón Eco",     "Hogar Eco",         12.00,  8, 0, 4),
]

FILAS = {2024: 560, 2025: 740}


def generar(anio, rng):
    idx = 4 if anio == 2024 else 5
    pesos = [p[idx] for p in PRODUCTOS]
    inicio = dt.date(anio, 1, 1)
    dias = (dt.date(anio, 12, 31) - inicio).days
    filas = []
    for _ in range(FILAS[anio]):
        prod = rng.choices(PRODUCTOS, weights=pesos)[0]
        fecha = inicio + dt.timedelta(days=rng.randint(0, dias))
        unidades = max(1, round(rng.gauss(prod[3], prod[3] * 0.35)))
        precio = prod[2]
        if anio == 2025:
            precio = round(precio * 1.03, 2)  # subida del 3 %
        region = rng.choice(REGIONES)
        filas.append((fecha.isoformat(), prod[0], prod[1], unidades, "%.2f" % precio, region))
    filas.sort(key=lambda f: f[0])
    return filas


def main():
    salida = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "fixtures" / "ventas"
    salida.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    for anio in (2024, 2025):
        ruta = salida / ("ventas-%d.csv" % anio)
        with open(ruta, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["fecha", "producto", "categoria", "unidades", "precio_unitario", "region"])
            w.writerows(generar(anio, rng))
        print("escrito", ruta)


if __name__ == "__main__":
    main()
