"""Suelos para el juego: una celda de 6 x 6 m. Variantes: limpia, musgo, hundida, levantada, tierra y tallada.

Uso:  blender --background --python arte/blender/losa_liviana.py -- [variante|todas]
La foto cubre 2 m, o sea tres veces justas por celda: el dibujo sigue de una celda a otra si NO se giran.
Las piedras que faltan, se hunden o se levantan siguen las juntas de la foto (FILAS), así todas tienen la misma figura.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

CLARO = Vector((0.82, 0.8, 0.72))
# Juntas de rock_tile_floor medidas en la foto, sobre 480: dónde empieza cada hilada (desde arriba) y sus juntas verticales
FILAS = [(1, (27, 142, 224, 316, 410)), (98, (104, 195, 370)), (194, (35, 161, 237, 431)), (290, (84, 202, 316, 467)), (385, (10, 143, 222, 354))]
FONDO = -0.2

def hiladas():
    """Lista de (y0, y1, [(x0, x1, entera)]) que cubre la celda. `entera`: no la corta el borde."""
    filas = []
    for j in range(-3, 3):
        for k, (arriba, juntas) in enumerate(FILAS):
            abajo = FILAS[k + 1][0] if k < 4 else 481
            y1, y0 = 2 * (j + 1 - arriba / 480), 2 * (j + 1 - abajo / 480)
            if y1 <= -3 or y0 >= 3: continue
            xs = [2 * (i + q / 480) for i in range(-3, 3) for q in juntas]
            piedras = [(max(a, -3), min(b, 3), a > -2.95 and b < 2.95 and y0 > -2.95 and y1 < 2.95) for a, b in zip(xs, xs[1:]) if b > -3 and a < 3]
            filas.append((max(y0, -3), min(y1, 3), piedras))
    return sorted(filas)

class Suelo:
    def __init__(self, p, rnd): self.p, self.rnd, self.filas, self.fuera = p, rnd, hiladas(), set()
    def enteras(self, dentro):
        """Piedras enteras cuyo centro cumple dentro(x, y)."""
        return [(f, i) for f, (y0, y1, ps) in enumerate(self.filas) for i, (a, b, ok) in enumerate(ps) if ok and dentro((a + b) / 2, (y0 + y1) / 2)]
    def rect(self, t):
        y0, y1, ps = self.filas[t[0]]; a, b, _ = ps[t[1]]; return a, b, y0, y1
    def plano(self, recorte=None):
        """Lo que sigue en su sitio: cada hilada en tramos seguidos. `recorte` (x, y) deja libre un rectángulo centrado."""
        for f, (y0, y1, ps) in enumerate(self.filas):
            tramos = []
            for i, (a, b, _) in enumerate(ps):
                if (f, i) in self.fuera: continue
                if tramos and abs(tramos[-1][1] - a) < 1e-6: tramos[-1][1] = b
                else: tramos.append([a, b])
            for a, b in tramos:
                partes = [(a, b, y0, y1)]
                if recorte and y1 > -recorte[1] and y0 < recorte[1]:
                    rx, ry = recorte
                    partes = [(a, min(b, -rx), y0, y1), (max(a, rx), b, y0, y1), (max(a, -rx), min(b, rx), y0, -ry), (max(a, -rx), min(b, rx), ry, y1)]
                for x0, x1, v0, v1 in partes:
                    if x1 - x0 > 1e-6 and v1 - v0 > 1e-6: self.p.cara([(x0, v0, 0), (x1, v0, 0), (x1, v1, 0), (x0, v1, 0)], "losa", CLARO)
    def pared(self, q0, q1, z):
        self.p.cara([(*q1, z), (*q0, z), (*q0, 0), (*q1, 0)], "losa", (0.34, 0.31, 0.25))
    def hueco(self, z=FONDO, color=(0.42, 0.34, 0.23)):
        """Fondo de tierra y paredes de lo que falta."""
        rnd = self.rnd
        for f, i in self.fuera:
            a, b, y0, y1 = self.rect((f, i))
            cara = self.p.cara([(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)], "piedra", color)
            for l in cara.loops:
                k = 0.8 + 0.35 * noise.noise(Vector((l.vert.co.x * 1.7, l.vert.co.y * 1.7, 3)))
                l[self.p.color] = (color[0] * k, color[1] * k, color[2] * k, 1)
            if (f, i - 1) not in self.fuera: self.pared((a, y1), (a, y0), z)
            if (f, i + 1) not in self.fuera: self.pared((b, y0), (b, y1), z)
            for g, y in ((f - 1, y0), (f + 1, y1)):
                if not 0 <= g < len(self.filas): continue
                for j, (c, d, _) in enumerate(self.filas[g][2]):
                    u, w = max(a, c), min(b, d)
                    if w - u > 1e-6 and (g, j) not in self.fuera: self.pared(*(((u, y), (w, y)) if g < f else ((w, y), (u, y))), z)
    def piedra(self, t, z=0.0, inclina=0.0, foto="losa", tono=1.0, corre=0.0, base=-0.2):
        """Una piedra suelta con su figura y su trozo de foto. `z` es cuánto sube o baja."""
        rnd, p = self.rnd, self.p
        a, b, y0, y1 = self.rect(t); j, c = 0.012, 0.035
        cx, cy = (a + b) / 2, (y0 + y1) / 2
        p.marco = (Matrix.Translation((cx + rnd.uniform(-corre, corre), cy + rnd.uniform(-corre, corre), z)) @ Matrix.Rotation(rnd.uniform(-1, 1) * corre * 1.5, 4, "Z")
                   @ Matrix.Rotation(rnd.uniform(-1, 1) * inclina, 4, "X") @ Matrix.Rotation(rnd.uniform(-1, 1) * inclina * 0.6, 4, "Y") @ Matrix.Translation((-cx, -cy, 0)))
        e = [(a + j, y0 + j), (b - j, y0 + j), (b - j, y1 - j), (a + j, y1 - j)]
        s = (1, 1), (-1, 1), (-1, -1), (1, -1)
        d = [(x + q * c * rnd.uniform(0.7, 1.6), y + w * c * rnd.uniform(0.7, 1.6)) for (x, y), (q, w) in zip(e, s)]
        col = CLARO * tono if foto == "losa" else Vector((0.8, 0.85, 0.66)) * tono
        p.cara([(*q, 0) for q in d], foto, col)
        for i in range(4):
            k = (i + 1) % 4
            p.cara([(*e[i], -0.022), (*e[k], -0.022), (*d[k], 0), (*d[i], 0)], foto, col * 0.85)
            p.cara([(*e[i], base), (*e[k], base), (*e[k], -0.022), (*e[i], -0.022)], foto, col * 0.5)
        p.marco = None

def mancha(rnd, focos):
    """Zona irregular: varios círculos con el borde ondulado."""
    fase = rnd.uniform(0, 50)
    return lambda x, y: any(math.hypot(x - a, y - b) < r * (1 + 0.45 * noise.noise(Vector((x * 1.3, y * 1.3, fase)))) for a, b, r in focos)

def guijarros(p, rnd, sitios, z, n):
    for _ in range(n):
        a, b, y0, y1 = rnd.choice(sitios); t = rnd.uniform(0.07, 0.2)
        p.bloque((rnd.uniform(a, b), rnd.uniform(y0, y1), z + t * 0.25), (t * 1.4, t, t * 0.8), giro=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3)), tono=rnd.uniform(0.6, 0.95), canto=0.02, ocultas={(2, -1)})

def hacer(variante, sem):
    empezar()
    rnd = random.Random(sem)
    p = Liviana(rnd, "Losa"); s = Suelo(p, rnd)
    if variante == "limpia": s.plano()
    elif variante == "musgo":                             # piedras enteras cubiertas, en dos zonas
        sitio = s.enteras(mancha(rnd, ((-1.2, 0.9, 1.3), (1.3, -1.2, 1.0), (1.9, 1.7, 0.6))))
        s.fuera = set(sitio); s.plano()
        for t in sitio:
            if rnd.random() < 0.82: s.piedra(t, rnd.uniform(0.0, 0.03), 0.02, "musgo", rnd.uniform(0.7, 1.0), base=-0.04)
            else: s.piedra(t, 0, 0, base=-0.04)
    elif variante == "hundida":                           # el centro cedió: más hondo cuanto más adentro
        focos = ((-0.3, 0.1, 1.5), (1.0, -0.7, 0.9))
        sitio = s.enteras(mancha(rnd, focos)); s.fuera = set(sitio); s.plano(); s.hueco(-0.3)
        for t in sitio:
            a, b, y0, y1 = s.rect(t); r = min(math.hypot((a + b) / 2 - x, (y0 + y1) / 2 - y) / q for x, y, q in focos)
            if rnd.random() < 0.28 * (1.4 - r): continue
            s.piedra(t, -0.2 * max(0, 1 - r) - rnd.uniform(0.01, 0.05), 0.13, tono=rnd.uniform(0.75, 0.95), corre=0.02, base=-0.14)
    elif variante == "levantada":                         # algo empujó desde abajo: un lomo de piedras sueltas
        eje = lambda x: 0.9 * math.sin(x * 0.9 + 0.6)
        sitio = s.enteras(lambda x, y: abs(y - eje(x)) < 0.75 and abs(x) < 2.6); s.fuera = set(sitio); s.plano()
        for t in sitio:
            a, b, y0, y1 = s.rect(t); x, y = (a + b) / 2, (y0 + y1) / 2
            sube = 0.26 * (1 - abs(y - eje(x)) / 0.85) * (1 - (abs(x) / 3) ** 3)
            s.piedra(t, sube + rnd.uniform(0, 0.03), 0.16, "musgo" if rnd.random() < 0.1 else "losa", rnd.uniform(0.85, 1.12), corre=0.02, base=-0.4)
    elif variante == "tierra":                            # se llevaron las piedras: quedan pocas sueltas
        sitio = s.enteras(mancha(rnd, ((-0.8, -0.6, 1.7), (0.9, 0.9, 1.5)))); s.fuera = set(sitio); s.plano(); s.hueco(-0.09, (0.55, 0.45, 0.31))
        for t in sitio:
            if rnd.random() < 0.16: s.piedra(t, rnd.uniform(-0.05, 0.0), 0.05, tono=rnd.uniform(0.8, 1.0), corre=0.04, base=-0.1)
        guijarros(p, rnd, [s.rect(t) for t in sitio], -0.09, 14)
    else:                                                 # tallada: losa grande con marcos, encajada en el pavimento
        L = 1.4; s.plano((L, L))
        p.cara([(-L, -L, -0.12), (L, -L, -0.12), (L, L, -0.12), (-L, L, -0.12)], "piedra", (0.4, 0.38, 0.32))
        for q0, q1 in (((L, -L), (L, L)), ((L, L), (-L, L)), ((-L, L), (-L, -L)), ((-L, -L), (L, -L))): s.pared(q0, q1, -0.12)
        for lado, e, z in ((2.7, 0.36, 0.0), (1.75, 0.22, -0.01)):
            for k in range(4):
                p.marco = Matrix.Rotation(math.pi / 2 * k, 4, "Z")
                p.bloque(((e) / 2, -(lado - e) / 2, z - 0.07), (lado - e - 0.02, e, 0.16), tono=rnd.uniform(0.82, 1.0), canto=0.03, torcido=0.008, roto=0.25, ocultas={(2, -1)})
        p.marco = None
        p.bloque((0, 0, -0.06), (0.8, 0.8, 0.14), giro=(0, 0, math.pi / 4), tono=0.95, canto=0.04, torcido=0.01, ocultas={(2, -1)})
    exportar_liviano(f"losa-liviana-{variante}", [p.objeto()])
    persona(-2.4, -2.4)
    vista(f"losa-liviana-{variante}", (6, -7.6, 7.6), (0, 0, 0), suelo=-0.45)

for nombre, sem in (("limpia", 3), ("musgo", 8), ("hundida", 5), ("levantada", 2), ("tierra", 4), ("tallada", 6)):
    if sys.argv[-1] in (nombre, "todas"): hacer(nombre, sem)
