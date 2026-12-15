"""Escombros para el juego: un montón que se puede levantar, y un sillar entero que no.

Uso:  blender --background --python arte/blender/escombros_livianos.py -- [monton|pesado|todos]
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

def suelto(p, rnd, x, y, z, tam, inclinado):
    p.bloque((x, y, z), (tam * rnd.uniform(0.9, 1.5), tam * rnd.uniform(0.7, 1.0), tam * rnd.uniform(0.6, 0.85)),
             giro=(rnd.uniform(-inclinado, inclinado), rnd.uniform(-inclinado, inclinado), rnd.uniform(0, math.pi)),
             foto="musgo" if rnd.random() < 0.2 else "piedra", roto=0.35, torcido=0.07, canto=0.05)

def corona(p, rnd, cuantos, radio, z, tam, inclinado, fase=0.0):
    """Reparte sillares en ronda, sin encimarlos."""
    for i in range(cuantos):
        a = fase + 2 * math.pi * (i + rnd.uniform(-0.22, 0.22)) / cuantos; r = radio * rnd.uniform(0.85, 1.15)
        suelto(p, rnd, r * math.cos(a), r * math.sin(a), z * rnd.uniform(0.9, 1.1), tam, inclinado)

def hacer(variante, sem):
    empezar()
    rnd = random.Random(sem); p = Liviana(rnd, "Escombros")
    if variante == "monton":
        # un montón bajo: cada capa se mete un poco en la de abajo
        corona(p, rnd, 8, 1.45, 0.24, 0.85, 0.15)
        corona(p, rnd, 4, 0.5, 0.34, 0.95, 0.1, 0.4)
        corona(p, rnd, 5, 0.78, 0.72, 0.75, 0.3, 0.7)
        suelto(p, rnd, 0.05, 0.1, 1.08, 0.75, 0.3)
        corona(p, rnd, 9, 2.35, 0.07, 0.28, 0.3)
    else:
        # recostado: un extremo en el suelo y el otro sobre un sillar más chico
        p.bloque((-1.15, 0.1, 0.4), (1.1, 1.8, 0.86), giro=(0, 0, 0.12), tono=0.75, roto=0.3)
        p.bloque((0.1, 0, 0), (3.9, 2.1, 1.7), giro=(0.0, 0.3, 0.1), tono=0.95, canto=0.1, roto=0.5, torcido=0.12, apoyar=0.06)
        p.bloque((1.2, -1.55, 0), (1.1, 0.8, 0.6), giro=(0.1, 0.05, 0.6), foto="musgo", tono=0.9, roto=0.4, apoyar=0.08)
        corona(p, rnd, 7, 2.45, 0.07, 0.3, 0.3)
    p.asentar(0.5)
    exportar_liviano(f"escombros-livianos-{variante}", [p.objeto()])
    persona(-2.7, -1.7)
    vista(f"escombros-livianos-{variante}", (5.5, -8.5, 5.0), (0, 0, 0.7))

for nombre, sem in (("monton", 6), ("pesado", 2)):
    if sys.argv[-1] == nombre or sys.argv[-1] not in ("monton", "pesado"): hacer(nombre, sem)
