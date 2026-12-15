"""Arco de la salida: ocupa una celda entera, de la misma piedra que los muros pero más trabajado.

Uso:  blender --background --python arte/blender/arco.py -- [cerrado|abierto|todos]
El archivo lleva dos nodos: "Arco" y "Puerta". Abrir es bajar la puerta HUNDIR metros dentro del suelo,
así que el juego puede animarla con el mismo modelo cerrado.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *

VANO, ARRANQUE = 3.2, 3.9            # ancho del paso y altura donde empieza la curva
RADIO = VANO / 2
FONDO = 2.6                          # el arco no llena los 6 m de fondo: deja umbral a los dos lados
HUNDIR = 5.25

def hacer(variante, sem):
    empezar()
    rnd = random.Random(sem)
    p = Pieza(rnd, "Arco", musgo=0.3)
    ancho_pilar = (6 - VANO) / 2
    for lado in (-1, 1):
        x = lado * (RADIO + ancho_pilar / 2)
        p.bloque((x, 0, 0.3), (ancho_pilar, FONDO + 0.5, 0.64), canto=0.08, paso=0.5)                  # zócalo
        for h in range(4):
            z0 = 0.6 + h * 0.75
            p.bloque((x, 0, z0 + 0.375), (ancho_pilar - 0.12 + rnd.uniform(-0.03, 0.03), FONDO, 0.72), paso=0.5)
        p.bloque((x, 0, 3.75), (ancho_pilar, FONDO + 0.3, 0.34), canto=0.05, paso=0.5)                # imposta
        # pilastra en relieve al frente y atrás
        for cara in (-1, 1):
            p.bloque((x, cara * (FONDO / 2 + 0.08), 2.1), (0.55, 0.34, 3.0), canto=0.04, paso=0.5, roturas=1, tono=1.1)
    # dovelas: nueve cuñas, la clave más grande
    n, grueso = 9, 0.95
    for i in range(n):
        clave = i == n // 2
        a0, a1 = math.pi * i / n + 0.012, math.pi * (i + 1) / n - 0.012
        r0, r1 = RADIO, RADIO + grueso + (0.22 if clave else 0)
        f = FONDO / 2 + (0.2 if clave else 0.08)
        antes = set(p.bm.verts)
        ejes = [[-1, -0.94, 0, 0.94, 1], [-1, -0.6, 0, 0.6, 1], [-1, -0.9, 0, 0.9, 1]]
        hechos = {}
        def vert(u, y, r):
            k = (u, y, r)
            if k not in hechos:
                borde = sum(abs(c) == 1 for c in k) > 1
                e = 0.985 if borde else 1
                ang = (a0 + a1) / 2 + (a1 - a0) / 2 * u * e
                rad = (r0 + r1) / 2 + (r1 - r0) / 2 * r * (0.95 if borde else 1)
                q = Vector((-rad * math.cos(ang), f * y * (0.97 if borde else 1), ARRANQUE + rad * math.sin(ang)))
                hechos[k] = p.bm.verts.new(q + 0.03 * noise.noise_vector(q * 1.5 + p.azar))
            return hechos[k]
        for eje in range(3):
            s, t = (eje + 1) % 3, (eje + 2) % 3
            for lado in (-1, 1):
                for a in range(4):
                    for b in range(4):
                        cara = []
                        for c, d in ((a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1)):
                            k = [0, 0, 0]; k[eje] = lado; k[s] = ejes[s][c]; k[t] = ejes[t][d]
                            cara.append(vert(*k))
                        p.bm.faces.new(cara if lado < 0 else cara[::-1]).smooth = True
        nuevos = [v for v in p.bm.verts if v not in antes]
        p._pintar(nuevos, PIEDRA, 0.2, 1.15 if clave else rnd.uniform(0.92, 1.1))
    # relleno sobre los hombros: hiladas que se cortan contra la curva
    for h in range(4):
        z = ARRANQUE + 0.02 + h * 0.72 + 0.36
        dz = max(0, z - 0.36 - ARRANQUE); fuera = RADIO + grueso - 0.18
        x0 = math.sqrt(max(0, fuera ** 2 - dz ** 2)) if dz < fuera else 0
        if x0 > 2.85: continue
        for lado in (-1, 1):
            largo = 2.95 - x0
            partes = 2 if largo > 1.8 else 1
            for k in range(partes):
                l = largo / partes
                p.bloque((lado * (x0 + l * (k + 0.5)), 0, z), (l - 0.03, FONDO - 0.15, 0.7), paso=0.6)
    # cornisa y remate roto
    techo = ARRANQUE + 4 * 0.72 + 0.04
    for i in range(4):
        p.bloque((-2.3 + i * 1.535, 0, techo + 0.17), (1.5, FONDO + 0.5, 0.36), canto=0.06, paso=0.5, tono=1.08)
    for x, l in ((-2.35, 1.2), (-0.9, 1.5), (2.2, 1.35)):
        p.bloque((x, rnd.uniform(-0.1, 0.1), techo + 0.35 + 0.38), (l, FONDO - 0.5, 0.78), giro=(0, 0, rnd.uniform(-0.05, 0.05)), paso=0.5, roturas=3)
    # umbral
    p.bloque((0, 0, 0.0), (VANO + 0.1, FONDO + 0.5, 0.12), canto=0.03, paso=0.8, color=LOSA, roturas=0)

    # puerta: losa de piedra que cierra el vano, con el laberinto tallado
    q = Pieza(rnd, "Puerta", musgo=0.18)
    alto = ARRANQUE + RADIO
    col, filas = 16, []
    fondo_puerta = 0.5
    def techo_en(x): return ARRANQUE + math.sqrt(max(0, (RADIO + 0.1) ** 2 - x * x))
    xs = [-(RADIO + 0.08) + 2 * (RADIO + 0.08) * i / col for i in range(col + 1)]
    for y in (-fondo_puerta / 2, fondo_puerta / 2):
        filas.append([[q.bm.verts.new((x, y, 0.02 + (techo_en(x) - 0.02) * j / 14)) for j in range(15)] for x in xs])
    for lado, g in enumerate(filas):
        for i in range(col):
            for j in range(14):
                c = (g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1])
                q.bm.faces.new(c if lado == 0 else c[::-1])
    for i in range(col):
        q.bm.faces.new((filas[0][i][14], filas[0][i + 1][14], filas[1][i + 1][14], filas[1][i][14]))
    q._pintar(list(q.bm.verts), PIEDRA, 0.18, 0.72)
    for cara in (-1, 1):
        y = cara * (fondo_puerta / 2 + 0.03)
        # anillos concéntricos abiertos por lados distintos, y la ciudad en el centro
        cz = 3.15
        for r, hueco in ((1.22, 90), (0.88, 270), (0.54, 0)):
            tramos = max(10, int(r * 18))
            for t in range(tramos):
                a = 360 * (t + 0.5) / tramos
                if abs((a - hueco + 180) % 360 - 180) < 13 / r: continue
                largo = 2 * math.pi * r / tramos
                a = math.radians(a)
                q.bloque((r * math.cos(a), y, cz + r * math.sin(a)), (largo * 1.06, 0.12, 0.13), giro=(0, math.pi / 2 - a, 0), canto=0.02, paso=2, desgaste=0, roturas=0, musgo=0.05, tono=1.1)
        q.bloque((0, y, cz), (0.3, 0.16, 0.3), giro=(0, math.pi / 4, 0), canto=0.03, paso=2, desgaste=0, roturas=0, musgo=0, tono=1.2)
        for z in (0.45, 1.35):
            q.bloque((0, y, z), (2.9, 0.12, 0.16), canto=0.03, paso=0.8, desgaste=0.01, roturas=0, musgo=0.2, tono=1.05)
    arco, puerta = p.objeto(), q.objeto()
    if variante == "abierto":
        puerta.location.z = -HUNDIR
    exportar(f"arco-{variante}", [arco, puerta], 2048)
    persona(-0.9, -3.0)
    vista(f"arco-{variante}", (7.5, -16, 5.5), (0, 0, 3.7))

pedido = sys.argv[-1]
for nombre in ("cerrado", "abierto"):
    if pedido == nombre or pedido not in ("cerrado", "abierto"):
        hacer(nombre, 7)
