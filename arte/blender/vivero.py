"""El vivero: canteros con arbolitos, un túnel de tela para los brotes y un cobertizo con la mesa de macetas. Una celda de 6 x 6.

Uso:  blender --background --python arte/blender/vivero.py -- [exportar|vista]
La cámara del juego ve desde +x, -y y arriba. La esquina (2,4, -2,6) queda libre: ahí va el candil.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bosque
from bosque import *
from edificios import tela, tabla

BARRO = (0.78, 0.42, 0.27); TIERRA = (0.3, 0.22, 0.16)
def maceta(p, x, y, z, r, h):
    p.tubo([((x, y, z), r * 0.68, r * 0.68), ((x, y, z + h * 0.85), r * 0.95, r * 0.95), ((x, y, z + h * 0.86), r * 1.1, r * 1.1), ((x, y, z + h), r * 1.1, r * 1.1)], tela_color(p, BARRO), foto="barro", n=8)
    p.tubo([((x, y, z + h * 0.9), r, r), ((x, y, z + h * 0.94), r * 0.05, r * 0.05)], liso(TIERRA), foto="barro", n=8, tapas=(False, True))
def pinito(p, x, y, z, h):
    r = p.rnd; g = r.uniform(0, 6); base = V((x, y, z)); p.tubo([(base, 0.03, 0.03), (base + V((0, 0, h * 0.95)), 0.008, 0.008)], liso(CORTEZA), foto="madera", n=4)
    for i in range(15):
        t = i / 14; a = g + i * 2.39996; l = h * (0.42 - 0.26 * t); d = V((math.cos(a), math.sin(a), -0.15 + 1.1 * t * t)).normalized(); lado = V((-math.sin(a), math.cos(a), 0)); k = r.uniform(0.85, 1.05)
        p.plano(base + V((0, 0, h * (0.12 + 0.68 * t))) + d * l * 0.5, lado * l * 0.3, d * l * 0.5, lambda c: (c - base) + V((0, 0, 0.2)), lambda c, k=k: (k, k, k), 1)
def roblecito(p, x, y, z, h):
    b = V((x, y, z)); p.tubo([(b, 0.028, 0.028), (b + V((0.02, 0, h * 0.7)), 0.018, 0.018)], liso(CORTEZA), foto="madera", n=4)
    copa(p, (x, y, z + h * 0.72), (h * 0.3, h * 0.3, h * 0.3), 6, h * 0.62, z, z + h, (x, y, z + h * 0.4), (1.0, 1.0, 0.8))
def cantero(p, x, y0, y1, ancho):
    g = ancho / 2; alto = 0.34
    for s in (-1, 1): tabla(p, (x + s * g, y0, alto / 2), (x + s * g, y1, alto / 2), 0.06, alto, 0.95)
    for y in (y0, y1): tabla(p, (x - g, y, alto / 2), (x + g, y, alto / 2), 0.06, alto, 0.9)
    for s in (-1, 1):
        for y in (y0, y1): p.viga((x + s * g, y, 0), (x + s * g, y, alto + 0.1), 0.1)
    f = p.rnd.uniform(0, 50); n = 8
    pts = [[V((x - g + ancho * i / 4, y0 + (y1 - y0) * j / n, 0.27 + 0.06 * noise.noise(V((i + f, j * 0.8, 0))) + 0.03 * (i % 2))) for j in range(n + 1)] for i in range(5)]
    p.red(pts, lambda c: (c.x / 2, c.y / 2), lambda c: tuple(q * (0.9 + 0.5 * noise.noise(c * 3)) for q in TIERRA), "barro", (0, 0, 1))

def vivero(p):
    r = p.rnd
    piso = lambda c: tuple(q * (0.75 + 0.3 * noise.noise(c * 1.3)) for q in (0.5, 0.41, 0.29))
    p.red([[V((x * (0.97 + 0.07 * noise.noise(V((x, y, 3)))), y * (0.97 + 0.07 * noise.noise(V((x, y, 8)))), 0.02 if abs(x) < 2.7 and abs(y) < 2.7 else -0.01)) for y in [-2.75 + 5.5 * j / 10 for j in range(11)]] for x in [-2.75 + 5.5 * i / 10 for i in range(11)]], lambda c: (c.x / 2, c.y / 2), piso, "cal", (0, 0, 1))
    for x in (-1.75, 0.05, 1.8): cantero(p, x, -1.75 if x > 1 else -2.4, 0.55, 1.15)
    for i in range(4):                                # pinos, de mayor a menor
        for s in (-1, 1): pinito(p, 0.05 + s * 0.28, 0.2 - i * 0.74, 0.28, (1.15 - 0.17 * i) * r.uniform(0.92, 1.08))
    for i in range(3):                                # robles
        for s in (-1, 1): roblecito(p, 1.8 + s * 0.28, 0.15 - i * 0.76, 0.28, (1.1 - 0.17 * i) * r.uniform(0.92, 1.08))
    # el túnel: aros de vara y una tela recogida a medias, con los brotes asomando adelante
    for y in (-2.3, -1.6, -0.9, -0.2, 0.45):
        arco = [V((-1.75 - 0.56 * math.cos(math.pi * i / 6), y, 0.3 + 0.78 * math.sin(math.pi * i / 6))) for i in range(7)]; p.tubo([(q, 0.022, 0.022) for q in arco], liso((0.6, 0.48, 0.32)), foto="madera", n=4)
    tela(p, lambda a, b: V((-1.75 - 0.59 * math.cos(math.pi * a), -1.0 + 1.55 * b, 0.3 + (0.81 - 0.04 * math.sin(math.pi * 2 * b * 2) ** 2) * math.sin(math.pi * a))), 8, 5, (0.96, 0.93, 0.84))
    p.tubo([((-1.75 - 0.6 * math.cos(math.pi * i / 6), -1.03, 0.3 + 0.82 * math.sin(math.pi * i / 6)), 0.06, 0.06) for i in range(7)], liso((0.9, 0.86, 0.76)), foto="cal", n=5)
    for i in range(3):
        for j in range(3): roblecito(p, -2.1 + 0.35 * j, -2.15 + i * 0.4, 0.28, r.uniform(0.3, 0.42)) if (i + j) % 2 == 0 else pinito(p, -2.1 + 0.35 * j, -2.15 + i * 0.4, 0.28, r.uniform(0.32, 0.45))
    # cobertizo del fondo: techo de paja que cae hacia atrás
    X, YA, YB = 2.45, 1.15, 2.6
    for x in (-X, 0, X): p.viga((x, YA, 0), (x, YA, 2.35), 0.13); p.viga((x, YB, 0), (x, YB, 1.65), 0.13)
    p.viga((-X - 0.15, YA, 2.35), (X + 0.15, YA, 2.35), 0.12); p.viga((-X - 0.15, YB, 1.65), (X + 0.15, YB, 1.65), 0.12)
    f = r.uniform(0, 50); paja = paja_color(f, 0.6)
    z = lambda y: 2.45 + (YA - y) * 0.5; alto = lambda x, y, g: V((x, y, z(y) + g + 0.05 * noise.noise(V((x * 1.4 + f, y, 1)))))
    xs = [-X - 0.35 + (2 * X + 0.7) * i / 8 for i in range(9)]; ys = [YA - 0.4, YA + 0.3, YA + 1.05, YB + 0.35]; uv = lambda c: (c.x / 3.4, (c.y * 1.1 + c.z) / 3.4)
    p.red([[alto(x, y, 0.2) for y in ys] for x in xs], uv, paja, "paja", (0, 0.4, 1))
    p.red([[alto(x, y, 0.0) for y in ys] for x in xs], uv, lambda c: (0.3, 0.26, 0.2), "paja", (0, -0.4, -1))
    for y, s in ((ys[0], -1), (ys[-1], 1)): p.red([[alto(x, y, g) for g in (0.0, 0.2)] for x in xs], uv, lambda c: (0.8, 0.72, 0.55), "paja", (0, s, 0))
    for x, s in ((xs[0], -1), (xs[-1], 1)): p.red([[alto(x, y, g) for g in (0.0, 0.2)] for y in ys], lambda c: (c.y / 3.4, c.z / 3.4), lambda c: (0.8, 0.72, 0.55), "paja", (s, 0, 0))
    for i in range(5): tabla(p, (-X, YB, 0.2 + i * 0.3), (X, YB, 0.2 + i * 0.3), 0.04, 0.28, r.uniform(0.75, 0.9))
    for y in (1.5, 1.78, 2.06): tabla(p, (-1.9, y, 0.85), (1.3, y, 0.85), 0.27, 0.06, r.uniform(0.95, 1.05))      # la mesa
    for x in (-1.8, 1.2):
        for y in (1.45, 2.1): p.viga((x, y, 0), (x, y, 0.83), 0.09)
    for i in range(6):
        x = -1.7 + i * 0.52; maceta(p, x, 1.6 + 0.1 * (i % 2), 0.88, 0.14, 0.24)
        if i != 3: (pinito if i % 2 else roblecito)(p, x, 1.6 + 0.1 * (i % 2), 1.1, r.uniform(0.4, 0.5))
    # adelante: macetas para llevar, barril de agua, pala
    for x, y, g, h in ((0.95, -2.35, 0.2, 0.75), (1.4, -2.45, 0.17, 0.6), (-0.87, -2.4, 0.18, 0.65)): maceta(p, x, y, 0.02, g, g * 1.7); pinito(p, x, y, g * 1.5, h) if x > 1 else roblecito(p, x, y, g * 1.5, h)
    p.tubo([((2.1, 1.75, 0), 0.27, 0.27), ((2.1, 1.75, 0.4), 0.33, 0.33), ((2.1, 1.75, 0.8), 0.28, 0.28)], tela_color(p, (0.55, 0.42, 0.3)), foto="madera", n=10)
    p.tubo([((2.1, 1.75, 0.72), 0.28, 0.28), ((2.1, 1.75, 0.725), 0.02, 0.02)], liso((0.2, 0.28, 0.3)), foto="cal", n=10, tapas=(False, True))
    p.viga((2.52, 0.95, 0.25), (2.48, 1.07, 1.5), 0.05); tabla(p, (2.53, 0.9, 0.02), (2.52, 0.95, 0.35), 0.22, 0.03, 0.4)

bosque.MODELOS["vivero"] = (vivero, 211)
if __name__ == "__main__":
    empezar(); material_hojas(); o = bosque.crear("vivero")
    if sys.argv[-1] == "exportar": exportar_liviano("vivero", [o])
    else: persona(-2.9, -3.4); vista("vivero", (9.2, -9.8, 8.6), (0, 0, 1.0))
