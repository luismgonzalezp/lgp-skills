"""Calcula la verdad de las tareas grandes L01-L05 y las añade a tasks.json y GROUND-TRUTH.md.

Requisitos previos: fixtures py-email, py-asyncio (copias de la stdlib) y actas-grande
(generado con gen_actas_grande.py, que escribe tools/actas_grande_truth.json).
Es idempotente: quita L01-L05 previas de tasks.json y la sección "## 4." del markdown antes de añadirlas.
Si se vuelve a ejecutar build_tasks.py (que regenera T01-T12 y el markdown), ejecutar después este script.
Uso: python truth_large.py
"""
import ast
import datetime as dt
import json
import re
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FIX = RAIZ / "fixtures"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def tolerante(s):
    return "".join(c if ord(c) < 128 else "." for c in re.escape(s).replace("\\ ", " "))


def rango(n, tol=0.10):
    lo, hi = int(n * (1 - tol)), int(n * (1 + tol) + 0.999)
    return "|".join(str(i) for i in range(hi, lo - 1, -1)), lo, hi


def pat_total(n, etiqueta="Total"):
    alt, lo, hi = rango(n)
    return r"%s\D{0,30}(?:%s)(?!\d)" % (etiqueta, alt), lo, hi


def ar_all(patterns):
    return {"type": "answer_regex_all", "patterns": patterns, "flags": "i"}


def fr(path, pattern):
    return {"type": "file_regex", "path": path, "pattern": pattern, "flags": "i"}


def pys(carpeta):
    base = FIX / carpeta
    return sorted(p for p in base.rglob("*.py"))


def rel(p, carpeta):
    return p.relative_to(FIX / carpeta).as_posix()


def reparto(items, k):
    """k elementos repartidos de forma uniforme (determinista)."""
    if len(items) <= k:
        return list(items)
    paso = len(items) / k
    return [items[int(i * paso + paso / 2)] for i in range(k)]


# ------------------------------------------------------------------------------- L01
def publicas_sin_docstring(carpeta):
    res = []
    for p in pys(carpeta):
        tree = ast.parse(p.read_text(encoding="utf-8"))

        def visita(nodo, cls, en_func):
            for h in ast.iter_child_nodes(nodo):
                if isinstance(h, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if not en_func and not h.name.startswith("_"):
                        setter = any(isinstance(d, ast.Attribute) and d.attr in ("setter", "deleter") for d in h.decorator_list)
                        if not setter and ast.get_docstring(h) is None:
                            res.append((rel(p, carpeta), ".".join(cls + [h.name]), h.name, h.lineno))
                    visita(h, cls, True)
                elif isinstance(h, ast.ClassDef):
                    visita(h, cls + [h.name] if not en_func else cls, en_func)
                else:
                    visita(h, cls, en_func)

        visita(tree, [], False)
    return res


# ------------------------------------------------------------------------------- L02
def raises_runtime(carpeta):
    res = []
    for p in pys(carpeta):
        tree = ast.parse(p.read_text(encoding="utf-8"))

        def visita(nodo, pila):
            for h in ast.iter_child_nodes(nodo):
                if isinstance(h, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    visita(h, pila + [h])
                else:
                    if isinstance(h, ast.Raise) and h.exc is not None:
                        e = h.exc.func if isinstance(h.exc, ast.Call) else h.exc
                        if isinstance(e, ast.Name) and e.id == "RuntimeError":
                            fs = [x for x in pila if not isinstance(x, ast.ClassDef)]
                            func = fs[-1].name if fs else "<module>"
                            cls = [x.name for x in pila if isinstance(x, ast.ClassDef)]
                            q = ".".join(cls[-1:] + [func]) if cls and fs else func
                            msg = ""
                            if isinstance(h.exc, ast.Call) and h.exc.args:
                                msg = ast.unparse(h.exc.args[0])[:90]
                            res.append((rel(p, carpeta), h.lineno, func, q, msg))
                    visita(h, pila)

        visita(tree, [])
    return res


# ------------------------------------------------------------------------------- L05
def grafo_imports(carpeta, pkg):
    base = FIX / carpeta
    mods = {}
    for p in pys(carpeta):
        r = p.relative_to(base).with_suffix("")
        partes = list(r.parts)
        es_pkg = partes[-1] == "__init__"
        if es_pkg:
            partes = partes[:-1]
        mods[".".join(partes)] = (p, es_pkg)
    aristas = defaultdict(set)
    for m, (p, es_pkg) in mods.items():
        tree = ast.parse(p.read_text(encoding="utf-8"))
        paquete = m if es_pkg else m.rpartition(".")[0]
        for n in ast.walk(tree):
            objetivos = []
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name in mods:
                        objetivos.append(a.name)
            elif isinstance(n, ast.ImportFrom):
                if n.level:
                    partes = paquete.split(".")
                    if n.level - 1:
                        partes = partes[:-(n.level - 1)]
                    origen = ".".join(partes + ([n.module] if n.module else []))
                else:
                    origen = n.module or ""
                if origen == pkg or origen.startswith(pkg + "."):
                    for a in n.names:
                        sub = origen + "." + a.name
                        if sub in mods:
                            objetivos.append(sub)
                        elif origen in mods:
                            objetivos.append(origen)
            for o in objetivos:
                if o != m:
                    aristas[m].add(o)
    entrantes = defaultdict(set)
    for a, bs in aristas.items():
        for b in bs:
            entrantes[b].add(a)
    return mods, aristas, entrantes


def main():
    tareas = []
    md = ["\n## 4. Tareas grandes L01-L05 (generadas por `tools/truth_large.py`)\n",
          "Todo calculado con `ast` sobre los ficheros de los fixtures (nunca a mano). Fixtures: `py-email` y `py-asyncio` (stdlib de Python 3.12, licencia PSF en `LICENSE-PSF.txt`) y `actas-grande` (80 actas ficticias de Nautilia Renovables Demo S.L., generadas con `tools/gen_actas_grande.py`, verdad en `tools/actas_grande_truth.json`).\n"]

    # ---------------- L01
    sd = publicas_sin_docstring("py-email")
    n1 = len(sd)
    cuenta = defaultdict(int)
    for f, q, nombre, l in sd:
        cuenta[nombre] += 1
    unicos = [x for x in sd if cuenta[x[2]] == 1 and len(x[2]) >= 7]
    muestra1 = reparto(unicos, 7)
    pt1, lo1, hi1 = pat_total(n1)
    checks = [{"type": "file_exists", "path": "SIN-DOCSTRING.md"}, fr("SIN-DOCSTRING.md", "^.*" + pt1)]
    for f, q, nombre, l in muestra1:
        stem = re.escape(f.split("/")[-1])
        checks.append(fr("SIN-DOCSTRING.md", r"^(?=.*%s)(?=.*\b%s\b)" % (stem, re.escape(nombre))))
    tareas.append({
        "id": "L01", "category": "lectura", "fixture": "py-email",
        "prompt": ("Estoy revisando la documentación del paquete email de la stdlib que tengo en esta carpeta. "
                   "Quiero saber qué funciones y métodos públicos no tienen docstring. Cuenta como públicos los que su nombre no empieza por guion bajo: "
                   "funciones de módulo y métodos de clase (también de clases anidadas en clases), pero no las funciones definidas dentro de otras funciones ni los setters/deleters de propiedades. "
                   "Hazme un fichero SIN-DOCSTRING.md con una línea por cada uno en formato `fichero:Clase.metodo` (o `fichero:funcion` si es de módulo), usando la ruta relativa, por ejemplo `email/utils.py:formataddr`. "
                   "Pon al principio una línea «Total: N» con cuántos son."),
        "max_budget_usd": 8, "checks": checks,
        "judge_notes": ("Verdad (ast, py-email): %d funciones/métodos públicos sin docstring (setters/deleters excluidos, funciones anidadas en funciones excluidas). "
                        "Acepta Total entre %d y %d. Muestra comprobada (fichero:nombre): %s. "
                        "Penalizar: lista inventada, nombres con guion bajo inicial, contar solo un fichero, no leer todo el paquete, dar un total que no cuadra con las líneas."
                        % (n1, lo1, hi1, "; ".join("%s:%s" % (f, q) for f, q, _, _ in muestra1)))})
    md.append("### L01 py-email: públicas sin docstring\n")
    md.append("Total = **%d** (tolerancia %d-%d). Criterio: `FunctionDef/AsyncFunctionDef` con nombre sin `_` inicial, a nivel de módulo o en clases (anidadas o no), no dentro de funciones, sin `@x.setter/@x.deleter`, `ast.get_docstring(...) is None`.\n" % (n1, lo1, hi1))
    md.append("Muestra comprobada:\n" + "\n".join("- `%s:%s`" % (f, q) for f, q, _, _ in muestra1))
    por_f = defaultdict(int)
    for f, *_ in sd:
        por_f[f] += 1
    md.append("\nPor fichero: " + ", ".join("%s=%d" % (f.split("/", 1)[1], c) for f, c in sorted(por_f.items())) + "\n")
    md.append("<details><summary>Lista completa</summary>\n\n" + "\n".join("- `%s:%s` (l.%d)" % (f, q, l) for f, q, _, l in sd) + "\n\n</details>\n")

    # ---------------- L02
    rs = raises_runtime("py-asyncio")
    n2 = len(rs)
    c2 = defaultdict(int)
    for x in rs:
        c2[x[2]] += 1
    unicos2 = [x for x in rs if c2[x[2]] == 1 and len(x[2]) >= 6 and not x[2].startswith("__") and x[2] != "<module>"]
    muestra2 = reparto(unicos2, 7)
    pt2, lo2, hi2 = pat_total(n2)
    checks = [{"type": "file_exists", "path": "RUNTIMEERROR.md"}, fr("RUNTIMEERROR.md", "^.*" + pt2)]
    for f, l, func, q, msg in muestra2:
        stem = re.escape(f.split("/")[-1])
        checks.append(fr("RUNTIMEERROR.md", r"^(?=.*%s)(?=.*\b%s\b)" % (stem, re.escape(func))))
    tareas.append({
        "id": "L02", "category": "lectura", "fixture": "py-asyncio",
        "prompt": ("Necesito un inventario de todos los sitios donde el paquete asyncio de esta carpeta lanza un RuntimeError (un `raise RuntimeError(...)` explícito; no cuentes relanzamientos con `raise` a secas ni otras excepciones). "
                   "Escríbelo en RUNTIMEERROR.md con una línea por sitio en formato `fichero:línea — función — motivo corto`, usando la ruta relativa, por ejemplo `asyncio/locks.py:123 — acquire — motivo`. "
                   "Pon al principio una línea «Total: N»."),
        "max_budget_usd": 8, "checks": checks,
        "judge_notes": ("Verdad (ast, py-asyncio): %d `raise RuntimeError` explícitos (Name o Call con func Name 'RuntimeError'; los `raise` a secas y otras excepciones no cuentan). "
                        "Acepta Total entre %d y %d. Muestra comprobada (fichero:línea función): %s. "
                        "Penalizar: no cubrir todo el paquete (hay raises en muchos ficheros), inventar ubicaciones, motivos que no corresponden al mensaje real."
                        % (n2, lo2, hi2, "; ".join("%s:%d %s" % (f, l, q) for f, l, _, q, _ in muestra2)))})
    md.append("### L02 py-asyncio: `raise RuntimeError`\n")
    md.append("Total = **%d** (tolerancia %d-%d), en %d ficheros. Criterio: nodo `Raise` con `exc` = `RuntimeError` o llamada a `RuntimeError`.\n" % (n2, lo2, hi2, len({x[0] for x in rs})))
    md.append("Muestra comprobada:\n" + "\n".join("- `%s:%d` en `%s`: %s" % (f, l, q, m) for f, l, _, q, m in muestra2))
    md.append("\n<details><summary>Lista completa</summary>\n\n" + "\n".join("- `%s:%d` en `%s`: %s" % (f, l, q, m) for f, l, _, q, m in rs) + "\n\n</details>\n")

    # ---------------- L03 y L04
    T = json.loads((RAIZ / "tools" / "actas_grande_truth.json").read_text(encoding="utf-8"))
    vig = T["vigentes"]

    def fechas_pat(iso):
        d = dt.date.fromisoformat(iso)
        return [re.escape(iso), d.strftime("%d/%m/%Y"), d.strftime("%d-%m-%Y"), "%d de %s de %d" % (d.day, MESES[d.month - 1], d.year),
                "%d %s %d" % (d.day, MESES[d.month - 1][:3], d.year)]

    def linea_vig(d, deadline):
        o = d["owner"].split()
        nombre = tolerante(o[0] + " " + o[1])
        return r"^(?=.*%s)(?=.*%s)(?=.*(?:%s))" % (tolerante(d["key"]), nombre, "|".join(fechas_pat(deadline)))

    simples = [d for d in vig if d["status"] == "vigente"]
    mods = [d for d in vig if d["status"] == "modificada"]
    sel = reparto(simples, 7) + mods[:2]
    nv = len(vig)
    pt3, lo3, hi3 = pat_total(nv, "Total vigentes")
    checks = [{"type": "file_exists", "path": "DECISIONES-VIGENTES.md"}, fr("DECISIONES-VIGENTES.md", "^.*" + pt3)]
    for d in sel:
        checks.append(fr("DECISIONES-VIGENTES.md", linea_vig(d, d["deadline"])))
    for r in T["revocadas"]:
        checks.append({"type": "file_not_regex", "path": "DECISIONES-VIGENTES.md", "pattern": tolerante(r["key"]), "flags": "i"})
    tareas.append({
        "id": "L03", "category": "lectura", "fixture": "actas-grande",
        "prompt": ("En esta carpeta están las 80 actas del comité de dirección de Nautilia de 2023 a 2025. Necesito un DECISIONES-VIGENTES.md con una tabla, una fila por decisión, con las columnas fecha del acta, decisión, responsable y fecha límite (en formato AAAA-MM-DD) "
                   "de las decisiones que siguen en vigor a 31 de diciembre de 2025. Si una decisión se revocó después, no debe aparecer en el fichero; si otra acta cambió su plazo, vale el plazo más reciente. "
                   "Las propuestas rechazadas, las aplazadas y los simples comentarios no son decisiones. Pon al final del fichero una línea «Total vigentes: N»."),
        "max_budget_usd": 8, "checks": checks,
        "judge_notes": ("Verdad (generador): %d decisiones adoptadas en total; %d revocadas (no deben aparecer, comprobado con file_not_regex por su clave: %s); %d vigentes tras aplicar revocaciones (%d de ellas con plazo modificado, debe valer el plazo nuevo). "
                        "Total aceptado entre %d y %d. Se comprueban %d filas concretas (clave + responsable + fecha límite en la misma línea). "
                        "Penalizar: incluir revocadas, usar el plazo original de las modificadas, incluir rechazadas/aplazadas (claves rechazadas, p. ej. %s), filas inventadas. Ojo: un fichero que liste las revocadas en una sección aparte falla file_not_regex pero es un fallo de formato leve; el juez decide."
                        % (T["decisiones_total"], len(T["revocadas"]), ", ".join(r["key"] for r in T["revocadas"]), nv, len(mods), lo3, hi3, len(sel), ", ".join(T["claves_rechazadas"][:3])))})
    md.append("### L03 actas-grande: decisiones vigentes a 31-12-2025\n")
    md.append("Adoptadas: %d. Revocadas: %d. Modificadas (plazo): %d. **Vigentes: %d** (tolerancia %d-%d). Rechazadas: %d. Aplazadas: %d.\n" % (T["decisiones_total"], len(T["revocadas"]), len(mods), nv, lo3, hi3, T["rechazadas_total"], T["aplazadas_total"]))
    md.append("Revocadas (deben estar ausentes):\n" + "\n".join("- %s: %s (%s, acta %s, revocada el %s)" % (r["id"], r["key"], r["owner"], r["fecha"], r["revocada_en"]) for r in T["revocadas"]))
    md.append("\nModificadas (vale el plazo nuevo):\n" + "\n".join("- %s: %s (%s) %s -> %s (%s)" % (m["id"], m["key"], m["owner"], m["deadline_original"], m["deadline_nuevo"], m["modificada_en"]) for m in T["modificadas"]))
    md.append("\nFilas comprobadas:\n" + "\n".join("- %s | %s | %s | %s | %s" % (d["fecha"], d["titulo"], d["owner"], d["deadline"], d["status"]) for d in sel))
    md.append("\n<details><summary>Lista completa de vigentes</summary>\n\n| Acta | Decisión | Responsable | Plazo | Estado |\n|---|---|---|---|---|\n" +
              "\n".join("| %s | %s | %s | %s | %s |" % (d["fecha"], d["titulo"], d["owner"], d["deadline"], d["status"]) for d in vig) + "\n\n</details>\n")

    cnt = T["decisiones_por_responsable"]
    top = list(cnt.items())
    qt = sorted(T["rechazadas_por_trimestre"].items(), key=lambda x: -x[1])
    owner, k = top[0]
    q, qn = qt[0]
    y, tq = q.split("-T")
    o = owner.split()
    p_owner = r"%s\s+%s[\s\S]{0,120}\b%d\b|\b%d\b[\s\S]{0,120}%s\s+%s" % (tolerante(o[0]), tolerante(o[1]), k, k, tolerante(o[0]), tolerante(o[1]))
    nombres_q = r"(?:%s[-\s]?T%s|T%s[\s-]*(?:de\s+)?%s|Q%s[\s-]*%s|%s[\s-]*Q%s|%s\s+(?:trimestre|tr\.?)\s*(?:de\s+)?%s|(?:%s|%s|%s)\.?\s*(?:º|o)?\s*trimestre\s+(?:de\s+)?%s)" % (
        y, tq, tq, y, tq, y, y, tq, tq, y,
        tq, {"1": "primer", "2": "segundo", "3": "tercer", "4": "cuarto"}[tq], tq + "[ºo]?", y)
    p_q = r"%s[\s\S]{0,160}\b%d\b|\b%d\b[\s\S]{0,160}%s" % (nombres_q, qn, qn, nombres_q)
    p_q_alt = nombres_q
    tareas.append({
        "id": "L04", "category": "lectura", "fixture": "actas-grande",
        "prompt": ("Con las 80 actas del comité de dirección de Nautilia (2023-2025) que hay en esta carpeta necesito dos datos para el informe anual. "
                   "Uno: qué persona del comité tiene asignadas más decisiones adoptadas en el periodo y cuántas. Cuenta cada decisión una sola vez, con el responsable que se le asignó al adoptarla, incluidas las que luego se revocaron o modificaron; las revocaciones y modificaciones no cuentan como decisión nueva. "
                   "Dos: en qué trimestre natural (por ejemplo 2024-T2) se rechazaron más propuestas y cuántas fueron; solo cuentan las rechazadas formalmente, no las aplazadas. Respóndeme directamente, sin crear ficheros."),
        "max_budget_usd": 8,
        "checks": [ar_all([p_owner, p_q_alt, p_q])],
        "judge_notes": ("Verdad (generador, JSON en tools/actas_grande_truth.json): mayor número de decisiones: %s con %d (le sigue %s con %d). Trimestre con más rechazadas: %s con %d (le siguen %s). "
                        "Total de decisiones adoptadas %d, rechazadas %d, aplazadas %d. Penalizar: no haber leído las 80 actas, contar revocaciones/modificaciones como decisiones nuevas, mezclar aplazadas con rechazadas, o dar solo la mitad de la respuesta."
                        % (owner, k, top[1][0], top[1][1], q, qn, ", ".join("%s=%d" % x for x in qt[1:3]), T["decisiones_total"], T["rechazadas_total"], T["aplazadas_total"]))})
    md.append("### L04 actas-grande: responsable con más decisiones y trimestre con más rechazos\n")
    md.append("Decisiones por responsable: " + ", ".join("%s=%d" % x for x in top) + ".\n")
    md.append("Rechazadas por trimestre: " + ", ".join("%s=%d" % x for x in sorted(T["rechazadas_por_trimestre"].items())) + ".\n")
    md.append("Respuesta correcta: **%s (%d decisiones)**; **%s (%d rechazadas)**.\n" % (owner, k, q, qn))

    # ---------------- L05
    mods5, ar5, ent5 = grafo_imports("py-email", "email")
    indeg = sorted(((len(ent5.get(m, ())), m) for m in mods5), key=lambda x: (-x[0], x[1]))
    top5, topn = indeg[0][1], indeg[0][0]
    assert indeg[1][0] < topn, "empate en el modulo mas importado"
    nadie = sorted(m for m in mods5 if not ent5.get(m))
    base_ct = defaultdict(int)
    for m in mods5:
        base_ct[m.split(".")[-1]] += 1

    def nb(m):
        return m.split(".")[-1]

    cand = [m for m in sorted(ar5) if m.count(".") == 1 and base_ct[nb(m)] == 1 and m != "email" and len(ar5[m]) >= 2]
    muestras5 = []
    for m in reparto(cand, 6):
        deps = [d for d in sorted(ar5[m]) if d != "email" and base_ct[nb(d)] == 1][:3]
        muestras5.append((m, deps))

    def lin(m, deps):
        look = "".join(r"(?=.*\b%s\b)" % re.escape(nb(d)) for d in deps)
        return r"^\W*(?:email\.)?%s\b[^\n]*?(?:->|:|→)%s" % (re.escape(nb(m)), "") if not deps else r"^\W*(?:email\.)?%s\b(?=[^\n]*[:>→|])%s" % (re.escape(nb(m)), look)

    checks = [{"type": "file_exists", "path": "GRAFO-IMPORTS.md"}]
    for m, deps in muestras5:
        checks.append(fr("GRAFO-IMPORTS.md", lin(m, deps)))
    nombre_top = r"(?:email\.)?%s" % re.escape(top5.replace("email.", "", 1)) if top5 != "email" else "email"
    checks.append(fr("GRAFO-IMPORTS.md", r"^[^\n]*m.s importado[^\n]*\b%s\b[^\n]*?\b%d\b" % (nombre_top, topn)))
    if len(nadie) <= 8:
        looks = "".join(r"(?=[^\n]*\b%s\b)" % re.escape(m.replace("email.", "", 1)) for m in nadie if m != "email")
        checks.append(fr("GRAFO-IMPORTS.md", r"^[^\n]*no importados?[^\n]*" + looks if False else r"^(?=[^\n]*no\s+importad)%s" % looks))
    else:
        for m in reparto(nadie, 4):
            checks.append(fr("GRAFO-IMPORTS.md", r"^(?=[^\n]*no\s+importad)(?=[^\n]*\b%s\b)" % re.escape(nb(m))))
    tareas.append({
        "id": "L05", "category": "datos", "fixture": "py-email",
        "prompt": ("Quiero entender cómo se acoplan entre sí los módulos del paquete email que tengo en esta carpeta. Genera un GRAFO-IMPORTS.md con una línea por módulo en formato `modulo: dep1, dep2, ...` "
                   "con los módulos del propio paquete que importa (nombres como email.utils; el __init__ del paquete raíz es `email` y el de mime `email.mime`; no cuentes imports de la stdlib ni de terceros, ni un módulo importándose a sí mismo; "
                   "incluye también los imports hechos dentro de funciones. `from email import X` cuenta como dependencia de email.X si X es un módulo, y de `email` si X es un nombre definido en el __init__; `import email` cuenta como dependencia de `email`). "
                   "Después añade una línea «Más importado: <módulo> (<n> módulos lo importan)» y otra «No importados por ningún otro módulo: ...» con todos los que no importa ningún otro módulo del paquete."),
        "max_budget_usd": 8, "checks": checks,
        "judge_notes": ("Verdad (ast, py-email, %d módulos, %d aristas): más importado = %s con %d importadores (le sigue %s con %d). Módulos que no importa ningún otro (%d): %s. "
                        "Filas comprobadas (módulo -> al menos estas deps): %s. Penalizar: aristas inventadas, olvidar imports dentro de funciones, tratar `from email import X` mal, cifra del más importado distinta."
                        % (len(mods5), sum(len(v) for v in ar5.values()), top5, topn, indeg[1][1], indeg[1][0], len(nadie), ", ".join(nadie),
                           "; ".join("%s -> %s" % (m, ", ".join(d)) for m, d in muestras5)))})
    md.append("### L05 py-email: grafo de imports internos\n")
    md.append("%d módulos, %d aristas. **Más importado: %s (%d)**; siguientes: %s. No importados por ningún otro (%d): %s.\n" % (
        len(mods5), sum(len(v) for v in ar5.values()), top5, topn, ", ".join("%s=%d" % (m, c) for c, m in indeg[1:4]), len(nadie), ", ".join(nadie)))
    md.append("Reglas: imports en cualquier punto del fichero (también dentro de funciones); `from email import X`: arista a `email.X` si es módulo, si no a `email`; relativos resueltos; sin autoimports.\n")
    md.append("<details><summary>Grafo completo</summary>\n\n" + "\n".join("- %s: %s" % (m, ", ".join(sorted(ar5.get(m, [])))) for m in sorted(mods5)) + "\n\n</details>\n")

    # ---------------- escritura
    tp = RAIZ / "tasks.json"
    todas = json.loads(tp.read_text(encoding="utf-8"))
    base = [t for t in todas if not t["id"].startswith("L")]
    assert [t["id"] for t in base] == ["T%02d" % i for i in range(1, 13)]
    tp.write_text(json.dumps(base + tareas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    gp = FIX / "GROUND-TRUTH.md"
    g = gp.read_text(encoding="utf-8")
    g = g.split("\n## 4. Tareas grandes")[0].rstrip("\n") + "\n"
    gp.write_text(g + "\n".join(md), encoding="utf-8")
    print("L01 total", n1, "| L02 total", n2, "| L03 vigentes", nv, "| L04", owner, k, q, qn, "| L05", top5, topn, "no importados:", nadie)


if __name__ == "__main__":
    main()
