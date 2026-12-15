"""Losas del suelo: una celda de 6 x 6 m. Variantes: limpia, musgo y grietas.

Uso:  blender --background --python arte/blender/losa.py -- [limpia|musgo|grietas|todas]
La cara de arriba queda en z = 0. Se puede girar de a 90 grados para que no se note la repetición.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *

JUNTA, GROSOR = 0.07, 0.3

def repartir(rnd, x0, y0, x1, y1):
    """Parte la celda en losas desiguales."""
    ancho, largo = x1 - x0, y1 - y0
    if max(ancho, largo) < 2.6 or (ancho * largo < 7 and rnd.random() < 0.5):
        return [(x0, y0, x1, y1)]
    corte = rnd.choice((0.4, 0.5, 0.6))
    if ancho >= largo:
        m = x0 + ancho * corte
        return repartir(rnd, x0, y0, m, y1) + repartir(rnd, m, y0, x1, y1)
    m = y0 + largo * corte
    return repartir(rnd, x0, y0, x1, m) + repartir(rnd, x0, m, x1, y1)

def partir(rnd, x0, y0, x1, y1):
    """Grieta quebrada de lado a lado: devuelve los dos pedazos."""
    vertical = (y1 - y0) >= (x1 - x0)
    n = 5
    pts = []
    for i in range(n + 1):
        t = i / n; d = rnd.uniform(-0.11, 0.11)
        pts.append(Vector((x0 + (x1 - x0) * t, y0 + (y1 - y0) * (0.5 + d))) if vertical else Vector((x0 + (x1 - x0) * (0.5 + d), y0 + (y1 - y0) * t)))
    h = 0.022
    if vertical:
        s = Vector((0, h))
        return [[Vector((x0, y0)), Vector((x1, y0))] + [p - s for p in reversed(pts)], [p + s for p in pts] + [Vector((x1, y1)), Vector((x0, y1))]]
    s = Vector((h, 0))
    return [[Vector((x0, y0))] + [p - s for p in pts] + [Vector((x0, y1))], [Vector((x1, y1))] + [p + s for p in reversed(pts)] + [Vector((x1, y0))]]

def hacer(variante, sem):
    empezar()
    rnd = random.Random(sem)
    p = Pieza(rnd, "Losa", musgo={"limpia": 0.0, "musgo": 0.22, "grietas": 0.03}[variante])
    # tierra bajo las juntas
    p.prisma([Vector(c) for c in ((-3, -3), (3, -3), (3, 3), (-3, 3))], -GROSOR, -0.07, color=TIERRA, canto=0.001, musgo=0, tono=1)
    losas = repartir(rnd, -3, -3, 3, 3)
    partidas = set(rnd.sample(range(len(losas)), min(4, len(losas)))) if variante == "grietas" else set()
    for i, (x0, y0, x1, y1) in enumerate(losas):
        j = JUNTA / 2
        caja = (x0 + j, y0 + j, x1 - j, y1 - j)
        if i in partidas:
            for pedazo in partir(rnd, *caja):
                hundido = rnd.uniform(0, 0.035)
                p.prisma(pedazo, -GROSOR, -hundido, color=LOSA, canto=0.025)
        else:
            alto = GROSOR - rnd.uniform(0, 0.02)
            p.bloque(((x0 + x1) / 2, (y0 + y1) / 2, -GROSOR + alto / 2), (caja[2] - caja[0], caja[3] - caja[1], alto),
                     color=LOSA, canto=0.035, paso=0.5 if variante == "musgo" else 0.9, desgaste=0.012, roturas=0)
    if variante != "limpia":
        # el musgo sale por las juntas
        for _ in range(16 if variante == "musgo" else 6):
            x0, y0, x1, y1 = rnd.choice(losas)
            if rnd.random() < 0.5: x, y = rnd.choice((x0, x1)), rnd.uniform(y0, y1)
            else: x, y = rnd.uniform(x0, x1), rnd.choice((y0, y1))
            r = rnd.uniform(0.1, 0.28)
            x, y = max(-2.9 + r, min(2.9 - r, x)), max(-2.9 + r, min(2.9 - r, y))
            p.mata(x, y, -0.01, r)
    o = p.objeto()
    exportar(f"losa-{variante}", [o])
    persona(-1.6, -1.4)
    vista(f"losa-{variante}", (7, -9, 8.5), (0, 0, 0), suelo=-GROSOR)

pedido = sys.argv[-1]
for nombre, sem in (("limpia", 3), ("musgo", 8), ("grietas", 5)):
    if pedido in (nombre, "todas") or pedido not in ("limpia", "musgo", "grietas"):
        hacer(nombre, sem)
