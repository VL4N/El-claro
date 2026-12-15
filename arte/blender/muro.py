"""Tramo de muro de las ruinas: ocupa una celda de 6 x 6 m y mide unos 8 de alto.

Uso:  blender --background --python arte/blender/muro.py -- [semilla]
La semilla cambia los sillares, qué falta en el remate y dónde crece el musgo.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *

sem = semilla()
empezar()
rnd = random.Random(sem)
p = Pieza(rnd, "Muro", musgo=0.3)

# hiladas de alto desigual que suman 8 m
altos = [rnd.uniform(0.85, 1.2) for _ in range(8)]
altos = [a * 8 / sum(altos) for a in altos]
JUNTA = 0.025
z = 0
for h, alto in enumerate(altos):
    falta = {6: 0.22, 7: 0.55}.get(h, 0)        # el remate está roto
    for cara in range(4):
        # las esquinas se traban: en una hilada pasan unas caras, en la siguiente las otras
        pasa = (cara + h) % 2 == 0
        largo = 6.0 if pasa else 6.0 - 2 * 1.1
        n = rnd.choice((3, 3, 4)) if pasa else 2
        pesos = [rnd.uniform(0.75, 1.25) for _ in range(n)]
        u = -largo / 2
        for peso in pesos:
            l = largo * peso / sum(pesos)
            centro = u + l / 2; u += l
            if rnd.random() < falta: continue
            sale = rnd.uniform(-0.05, 0.03)       # ninguno queda a plomo con el vecino
            g = math.pi / 2 * cara
            v = Vector((centro, -3 + 0.55 - sale, z + alto / 2)); v.rotate(Matrix.Rotation(g, 3, "Z"))
            p.bloque(v, (l - JUNTA, 1.1, alto - JUNTA), giro=(rnd.uniform(-0.012, 0.012), rnd.uniform(-0.01, 0.01), g + rnd.uniform(-0.01, 0.01)),
                     canto=rnd.uniform(0.05, 0.09), paso=0.7, desgaste=0.07, roturas=rnd.choice((1, 2, 3)))
    z += alto
# relleno: cascote a la vista donde falta el remate
nucleo = sum(altos[:6])
p.bloque((0, 0, nucleo / 2), (4.4, 4.4, nucleo), paso=1.1, desgaste=0.15, roturas=0, color=TIERRA)
for _ in range(16):
    t = rnd.uniform(0.35, 1.0)
    p.bloque((rnd.uniform(-1.7, 1.7), rnd.uniform(-1.7, 1.7), 0), (t * 1.3, t, t * 0.7), giro=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3)),
             desgaste=0.06, roturas=2, apoyar=0.06)

exportar(f"muro-{sem}", [p.objeto()], 2048)
persona(-1.6, -4.3)
vista(f"muro-{sem}", (12.5, -15.5, 8.0), (0, 0, 3.9))
