"""Losas del suelo para el juego: una celda de 6 x 6 m. Variantes: limpia, musgo y rota.

Uso:  blender --background --python arte/blender/losa_liviana.py -- [limpia|musgo|rota|todas]
La foto cubre 2 m, o sea tres veces justas por celda: el dibujo sigue de una celda a otra si NO se giran.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

CLARO = Vector((0.82, 0.8, 0.72))

def piso(p, rnd, saltar=()):
    """Cuadrícula de 1 m con el tono apenas manchado. Los bordes quedan parejos para que no se noten las celdas."""
    tono = {(x, y): 1 if x in (-3, 3) or y in (-3, 3) else rnd.uniform(0.72, 1.08) for x in range(-3, 4) for y in range(-3, 4)}
    for x in range(-3, 3):
        for y in range(-3, 3):
            if (x, y) in saltar: continue
            f = p.cara([(x, y, 0), (x + 1, y, 0), (x + 1, y + 1, 0), (x, y + 1, 0)], "losa")
            for l in f.loops: l[p.color] = (*(CLARO * tono[(round(l.vert.co.x), round(l.vert.co.y))]), 1)

def manchon(p, rnd, x, y, radio):
    """Mata de musgo de borde irregular, un poco levantada."""
    n = 14; fase = rnd.uniform(0, 6)
    radios = [radio * (0.85 + 0.13 * math.sin(2 * i * 2 * math.pi / n + fase) + rnd.uniform(-0.09, 0.09)) for i in range(n)]
    def aro(k, z): return [Vector((x + r * k * math.cos(i * 2 * math.pi / n), y + r * k * math.sin(i * 2 * math.pi / n), z)) for i, r in enumerate(radios)]
    fuera, dentro = aro(1, 0.004), aro(0.75, 0.025)
    for i in range(n):
        j = (i + 1) % n
        p.cara([fuera[i], fuera[j], dentro[j], dentro[i]], "musgo", (0.62, 0.68, 0.5))
        p.cara([dentro[i], dentro[j], Vector((x, y, 0.04))], "musgo", (0.85, 0.9, 0.7))

def hacer(variante, sem):
    empezar()
    rnd = random.Random(sem)
    p = Liviana(rnd, "Losa")
    if variante == "rota":
        hueco = {(-1, -1), (0, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (-2, 0)}
        piso(p, rnd, hueco)
        for x, y in hueco:                                    # tierra en el fondo, y paredes del hueco
            p.cara([(x, y, -0.22), (x + 1, y, -0.22), (x + 1, y + 1, -0.22), (x, y + 1, -0.22)], "piedra", (0.3, 0.25, 0.17))
            for dx, dy, a, b in ((-1, 0, (0, 1), (0, 0)), (1, 0, (1, 0), (1, 1)), (0, -1, (0, 0), (1, 0)), (0, 1, (1, 1), (0, 1))):
                if (x + dx, y + dy) not in hueco:
                    q0, q1 = (x + a[0], y + a[1]), (x + b[0], y + b[1])
                    p.cara([(*q1, -0.22), (*q0, -0.22), (*q0, 0), (*q1, 0)], "piedra", (0.4, 0.37, 0.3))
        for x, y in hueco:                                    # cada losa se partió y se hundió a su manera
            corte = rnd.uniform(0.35, 0.65)
            for c, l in ((corte / 2, corte), (corte + (1 - corte) / 2, 1 - corte)):
                if rnd.random() < 0.18: continue
                p.bloque((x + c, y + 0.5, -0.1 + rnd.uniform(-0.06, 0.02)), (l - 0.05, 0.94, 0.16), giro=(rnd.uniform(-0.07, 0.07), rnd.uniform(-0.08, 0.08), rnd.uniform(-0.1, 0.1)),
                         foto="musgo" if rnd.random() < 0.2 else "piedra", tono=rnd.uniform(0.7, 0.95), canto=0.03, torcido=0.06, roto=0.3, ocultas={(2, -1)})
    else:
        piso(p, rnd)
        if variante == "musgo":
            for _ in range(5): manchon(p, rnd, rnd.uniform(-2.1, 2.1), rnd.uniform(-2.1, 2.1), rnd.uniform(0.3, 0.75))
    exportar_liviano(f"losa-liviana-{variante}", [p.objeto()])
    persona(-1.6, -1.9)
    vista(f"losa-liviana-{variante}", (7, -9, 8.5), (0, 0, 0), suelo=-0.3)

for nombre, sem in (("limpia", 3), ("musgo", 8), ("rota", 5)):
    if sys.argv[-1] == nombre or sys.argv[-1] not in ("limpia", "musgo", "rota"): hacer(nombre, sem)
