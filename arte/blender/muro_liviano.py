"""Tramo de muro para el juego: 6 x 6 m, unos 8 de alto, piedra fotografiada y pocos triángulos.

Uso:  blender --background --python arte/blender/muro_liviano.py -- [semilla]
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

sem = semilla()
empezar()
rnd = random.Random(sem)
p = Liviana(rnd, "Muro")
p.frente = 1                                   # el frente de cada sillar es su cara ±y
altos = [rnd.uniform(0.8, 1.25) for _ in range(8)]
altos = [a * 8 / sum(altos) for a in altos]
JUNTA, G = 0.012, 1.1
z = 0
for h, alto in enumerate(altos):
    remate = h >= 6
    falta = {6: 0.25, 7: 0.6}.get(h, 0)
    for cara in range(4):
        pasa = (cara + h) % 2 == 0
        largo = 6.0 if pasa else 6.0 - 2 * G
        n = rnd.choice((3, 3, 4)) if pasa else 2
        pesos = [rnd.uniform(0.7, 1.3) for _ in range(n)]
        u = -largo / 2
        for i, peso in enumerate(pesos):
            l = largo * peso / sum(pesos); centro = u + l / 2; u += l
            if rnd.random() < falta: continue
            g = math.pi / 2 * cara
            v = Vector((centro, -3 + G / 2 + rnd.uniform(-0.04, 0.06), z + alto / 2)); v.rotate(Matrix.Rotation(g, 3, "Z"))
            esquina = pasa and i in (0, n - 1)
            ocultas = {(2, -1)}
            if not remate: ocultas.add((1, 1))
            if h < 5: ocultas.add((2, 1))        # arriba y abajo van contra otra hilada
            if not remate and not (esquina and i == 0): ocultas.add((0, -1))
            if not remate and not (esquina and i == n - 1): ocultas.add((0, 1))
            foto = "musgo" if rnd.random() < (0.3 if h <= 1 else 0.2 if remate else 0.05) else "piedra"
            p.bloque(v, (l - JUNTA, G, alto - JUNTA), giro=(rnd.uniform(-0.012, 0.012), 0, g + rnd.uniform(-0.012, 0.012)),
                     foto=foto, ocultas=ocultas, fondo=0.8 if remate or esquina else 0.45)
    z += alto
nucleo = sum(altos[:6])
p.frente = None
# relleno oscuro detrás de las juntas, y cascote arriba
p.bloque((0, 0, nucleo / 2), (5.6, 5.6, nucleo - 0.08), tono=0.16, torcido=0, roto=0, canto=0.02, ocultas={(2, -1)})
for _ in range(6):
    t = rnd.uniform(0.6, 1.3)
    p.bloque((rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), nucleo + t * 0.2), (t * 1.3, t, t * 0.7),
             giro=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3)), foto=rnd.choice(("piedra", "piedra", "musgo")), tono=rnd.uniform(0.5, 0.85), ocultas={(2, -1)})
exportar_liviano(f"muro-liviano-{sem}", [p.objeto()])
persona(-1.6, -4.3)
vista(f"muro-liviano-{sem}", (12.5, -15.5, 8.0), (0, 0, 3.9))
