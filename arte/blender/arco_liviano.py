"""Arco de la salida para el juego: ocupa una celda, más trabajado que los muros.

Uso:  blender --background --python arte/blender/arco_liviano.py
Un solo archivo con dos nodos, "Arco" y "Puerta". La puerta viene cerrada; abrir es bajarla HUNDIR metros.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

VANO, ARRANQUE, FONDO, GRUESO, HUNDIR = 3.2, 3.9, 3.0, 0.95, 5.6
RADIO, PILAR = VANO / 2, (6 - VANO) / 2
TECHO = ARRANQUE + RADIO + GRUESO + 0.25

rnd = random.Random(7)
empezar()
p = Liviana(rnd, "Arco")
for lado in (-1, 1):
    x = lado * (RADIO + PILAR / 2)
    p.bloque((x, 0, 0.3), (PILAR, FONDO + 0.5, 0.64), canto=0.09, foto="musgo" if lado < 0 else "piedra", ocultas={(2, -1)})
    for h in range(4):
        p.bloque((x, 0, 0.6 + 0.75 * (h + 0.5)), (PILAR - 0.1, FONDO, 0.74), ocultas={(2, -1), (2, 1)})
    for cara in (-1, 1):
        p.bloque((x, cara * (FONDO / 2 + 0.08), 2.1), (0.6, 0.36, 3.0), tono=0.98, canto=0.05, ocultas={(1, -cara), (2, -1), (2, 1)})
    p.bloque((x, 0, 3.75), (PILAR + 0.02, FONDO + 0.45, 0.34), canto=0.05, tono=0.98)
# dovelas: bloques rectos doblados alrededor del vano
n = 9
for i in range(n):
    clave = i == n // 2
    centro, g = math.pi * (i + 0.5) / n, GRUESO + (0.3 if clave else 0)
    medio = RADIO + GRUESO / 2
    def doblar(q, centro=centro, g=g):
        r, a = RADIO + g / 2 + q.z, centro + q.x / medio
        return Vector((-r * math.cos(a), q.y, ARRANQUE + r * math.sin(a)))
    p.bloque((0, 0, 0), (math.pi * medio / n - 0.02, FONDO + (0.5 if clave else 0.22), g), tono=1.0 if clave else rnd.uniform(0.72, 0.98),
             canto=0.05, torcido=0.015, deformar=doblar)
# relleno oscuro detrás de los hombros: aquí quedaban huecos en la versión anterior
pasos, fuera = 14, RADIO + GRUESO - 0.15
for i in range(pasos):
    x0, x1 = -2.9 + 5.8 * i / pasos, -2.9 + 5.8 * (i + 1) / pasos
    cerca = 0 if x0 * x1 < 0 else min(abs(x0), abs(x1))
    z = ARRANQUE + (math.sqrt(fuera ** 2 - cerca ** 2) if cerca < fuera else 0)
    p.caja(((x0 + x1) / 2, 0, (z + TECHO) / 2), (x1 - x0, FONDO - 0.25, TECHO - z), color=(0.2, 0.19, 0.16), sin={(2, 1), (2, -1)})
hiladas = 4; dz = (TECHO - ARRANQUE) / hiladas
for h in range(hiladas):
    z0 = ARRANQUE + h * dz
    x0 = max(0.25, math.sqrt(max(0, (RADIO + GRUESO) ** 2 - (z0 + dz * 0.85 - ARRANQUE) ** 2)) - 0.1)      # el sillar se mete un poco detrás de la dovela
    for lado in (-1, 1):
        largo = 2.95 - x0; partes = 2 if largo > 1.7 else 1
        for k in range(partes):
            l = largo / partes
            p.bloque((lado * (x0 + l * (k + 0.5)), 0, z0 + dz / 2), (l - 0.012, FONDO, dz - 0.012), foto="musgo" if rnd.random() < 0.15 else "piedra", ocultas={(2, -1), (2, 1)})
for i in range(4):
    p.bloque((-2.3 + i * 1.535, 0, TECHO + 0.17), (1.52, FONDO + 0.55, 0.36), tono=rnd.uniform(0.85, 1), canto=0.06)
for x, l, foto in ((-2.35, 1.2, "piedra"), (-0.95, 1.5, "musgo"), (2.2, 1.35, "piedra")):
    p.bloque((x, rnd.uniform(-0.1, 0.1), TECHO + 0.72), (l, FONDO - 0.6, 0.78), giro=(0, 0, rnd.uniform(-0.06, 0.06)), foto=foto, roto=0.3, ocultas={(2, -1)})
p.caja((0, 0, 0.02), (VANO + 0.2, FONDO + 0.5, 0.1), color=(0.72, 0.7, 0.6), sin={(2, -1)})
p.asentar()

# puerta: una losa con el laberinto tallado
q = Liviana(rnd, "Puerta")
G, R = 0.5, RADIO + 0.12
borde = [Vector((-R, 0, 0.0)), Vector((R, 0, 0.0))] + [Vector((R * math.cos(a), 0, ARRANQUE + R * math.sin(a))) for a in [math.pi * i / 12 for i in range(13)]]
gris = (0.6, 0.6, 0.54)
for cara in (-1, 1):
    pts = [v + Vector((0, cara * G / 2, 0)) for v in borde]
    q.cara(pts if cara < 0 else pts[::-1], "piedra", gris)
    y, cz = cara * (G / 2 + 0.03), 3.1
    atras = {(1, -cara)}
    for r, hueco in ((1.24, 90), (0.86, 270), (0.48, 0)):
        t = max(9, int(r * 15))
        for i in range(t):
            a = 360 * (i + 0.5) / t
            if abs((a - hueco + 180) % 360 - 180) < 15 / r: continue
            a = math.radians(a)
            q.caja((r * math.cos(a), y, cz + r * math.sin(a)), (2 * math.pi * r / t + 0.05, 0.13, 0.15), giro=math.pi / 2 - a, color=(0.95, 0.94, 0.84), sin=atras)
    q.caja((0, y, cz), (0.3, 0.16, 0.3), giro=math.pi / 4, color=(1, 0.98, 0.88), sin=atras)
    for z in (0.5, 1.4): q.caja((0, y, z), (VANO - 0.15, 0.12, 0.18), color=(0.9, 0.89, 0.8), sin=atras)
# canto de arriba de la puerta, que es lo que asoma cuando está hundida
for a, b in zip(borde[2:], borde[3:]):
    m = Vector((0, G / 2, 0)); q.cara([a - m, a + m, b + m, b - m], "piedra", gris)
q.asentar()
arco, puerta = p.objeto(), q.objeto()
exportar_liviano("arco-liviano", [arco, puerta])
persona(-0.9, -3.2)
vista("arco-liviano-cerrado", (7.5, -16, 5.5), (0, 0, 3.7))
puerta.location.z = -HUNDIR
bpy.context.scene.render.filepath = os.path.join(RAIZ, "vistas", "arco-liviano-abierto.png")
bpy.ops.render.render(write_still=True)
