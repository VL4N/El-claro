"""Escombros: sillares caídos del muro. Livianos (un montón) y pesados (un bloque entero).

Uso:  blender --background --python arte/blender/escombros.py -- [livianos|pesados|todos]
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *

def suelto(p, rnd, radio, tam, inclinado=0.35):
    a, r = rnd.uniform(0, 2 * math.pi), radio * math.sqrt(rnd.random())
    medida = [tam * rnd.uniform(0.75, 1.5), tam * rnd.uniform(0.7, 1.0), tam * rnd.uniform(0.55, 0.85)]
    p.bloque((r * math.cos(a), r * math.sin(a), 0), medida,
             giro=(rnd.uniform(-inclinado, inclinado), rnd.uniform(-inclinado, inclinado), rnd.uniform(0, math.pi)),
             canto=0.05, paso=0.6, desgaste=0.06, roturas=2, apoyar=0.05)

def hacer(variante, sem):
    empezar()
    rnd = random.Random(sem)
    p = Pieza(rnd, "Escombros", musgo=0.3 if variante == "livianos" else 0.42)
    if variante == "livianos":
        for _ in range(7): suelto(p, rnd, 1.35, 0.8, 0.2)
        for _ in range(5): suelto(p, rnd, 0.7, 0.62, 0.4)
        for _ in range(12): suelto(p, rnd, 2.1, 0.24, 0.6)
    else:
        # un sillar entero, del tamaño de los del muro y más, recostado sobre otro
        p.bloque((-1.05, 0.25, 0), (1.0, 1.7, 0.8), giro=(0.03, 0.05, 0.2), paso=0.5, desgaste=0.06, roturas=3, apoyar=0.1)
        p.bloque((0.1, 0, 1.2), (3.7, 2.0, 1.7), giro=(0.04, 0.2, 0.14), canto=0.09, paso=0.4, desgaste=0.09, roturas=3, apoyar=0.0)
        for _ in range(9): suelto(p, rnd, 2.5, 0.26, 0.5)
    exportar(f"escombros-{variante}", [p.objeto()])
    persona(-2.7, -1.7)
    vista(f"escombros-{variante}", (5.5, -8.5, 5.0), (0, 0, 0.7))

pedido = sys.argv[-1]
for nombre, sem in (("livianos", 6), ("pesados", 2)):
    if pedido == nombre or pedido not in ("livianos", "pesados"):
        hacer(nombre, sem)
