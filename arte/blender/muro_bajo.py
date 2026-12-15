"""Muro para la vista de corte: la misma piedra, cortada a 1,8 m y maciza, para que se lea como en un plano.

Uso:  blender --background --python arte/blender/muro_bajo.py
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

empezar()
rnd = random.Random(4)
p = Liviana(rnd, "MuroBajo"); p.frente = 1
G, ALTO, JUNTA = 1.1, 0.9, 0.012
for h in range(2):
    for cara in range(4):
        pasa = (cara + h) % 2 == 0
        largo = 6.0 if pasa else 6.0 - 2 * G
        n = 3 if pasa else 2
        pesos = [rnd.uniform(0.75, 1.25) for _ in range(n)]; u = -largo / 2
        for i, peso in enumerate(pesos):
            l = largo * peso / sum(pesos); centro = u + l / 2; u += l
            g = math.pi / 2 * cara
            v = Vector((centro, -3 + G / 2 + rnd.uniform(0, 0.04), ALTO * (h + 0.5))); v.rotate(Matrix.Rotation(g, 3, "Z"))
            ocultas = {(2, -1)} | ({(1, 1), (2, 1)} if h == 0 else set())
            p.bloque(v, (l - JUNTA, G, ALTO - JUNTA), giro=(0, 0, g), foto="musgo" if rnd.random() < 0.12 else "piedra",
                     ocultas=ocultas, roto=0.08, torcido=0.015, fondo=0.9 if h else 0.5)
# relleno: losas gruesas al ras
p.frente = None
lado = (6 - 2 * G) / 3
for x in range(3):
    for y in range(3):
        p.bloque(((x - 1) * lado, (y - 1) * lado, 1.45 + rnd.uniform(-0.04, 0.02)), (lado - 0.02, lado - 0.02, 0.6), tono=rnd.uniform(0.6, 0.78),
                 foto="musgo" if rnd.random() < 0.12 else "piedra", roto=0.1, torcido=0.02, ocultas={(2, -1), (0, 1), (0, -1), (1, 1), (1, -1)})
exportar_liviano("muro-bajo", [p.objeto()])
persona(-1.6, -4.3)
vista("muro-bajo", (10, -12, 9), (0, 0, 0.6))
