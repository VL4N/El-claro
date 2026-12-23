"""Lo que la ciudad construye: huerto, taller y enfermería. Mismos materiales que las casas; una celda de 6 x 6 cada uno.

Uso:  blender --background --python arte/blender/edificios.py -- [huerto|taller|enfermeria|todas]
La cámara del juego ve desde +x, -y y arriba: lo que cuenta qué es cada edificio va de ese lado.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casas import *

ROJO = (0.72, 0.12, 0.08)

def tela(p, punto, nx, ny, color, sube=0.012):
    """Paño de dos caras. punto(a, b) con a y b de 0 a 1."""
    for lado, k in ((1, 1.0), (-1, 0.5)):
        pts = [[punto(i / nx, j / ny) + Vector((0, 0, sube * lado)) for j in range(ny + 1)] for i in range(nx + 1)]
        p.red(pts, lambda c: (c.x / 2 + c.z / 3, c.y / 2 + c.z / 3), lambda c: tuple(q * k for q in color), "cal", (0.01, -0.02, lado))

def corazon(p, punto, ca, cb, ra, rb, color, sale, hacia):
    """Corazón cosido sobre un paño: sigue su forma. Centro (ca, cb) y medio tamaño (ra, rb), en coordenadas del paño.
    Es la señal de la enfermería. No se usa la cruz roja porque es un emblema protegido."""
    us = [math.copysign(1 - math.cos(k * math.pi / 12), k) if abs(k) < 6 else math.copysign(1, k) for k in range(-6, 7)]
    def borde(u):
        a = abs(u); return 0.35 + 0.55 * math.sqrt(max(0, 1 - (2 * a - 1) ** 2)), 0.35 - 1.3 * (1 - a) ** 0.8
    pts = [[punto(ca + ra * u, cb - rb * (borde(u)[0] * (1 - q / 3) + borde(u)[1] * q / 3)) + Vector(sale) for q in range(4)] for u in us]
    p.red(pts, lambda c: (c.x / 2, (c.y + c.z) / 2), lambda c: color, "cal", hacia)

def hoja(p, a, b, ancho, color):
    """Hoja doblada por el medio, visible de los dos lados."""
    a, b = Vector(a), Vector(b); d = b - a; l = d.cross(Vector((0, 0, 1))).normalized() * ancho / 2; m = a + d * 0.55 + Vector((0, 0, 0.04))
    for q in ((a, m - l, b), (a, b, m + l)):
        for r, k in ((q, 1.0), (q[::-1], 0.7)): p.cara([tuple(v) for v in r], "cal", tuple(c * k * 0.62 for c in color))

def pinta(p, color):
    """Cambia el color del último bloque."""
    p.bm.faces.ensure_lookup_table(); n = len(p.bm.faces); p.bm.faces.index_update()
    for f in p.bm.faces[p.antes:n]:
        for l in f.loops: l[p.color] = (*color, 1)

def tabla(p, a, b, ancho, grueso=0.05, tono=0.9): p.viga(a, b, ancho, grueso, tono=tono)

def ropa(p):
    """Túnica y mangas del espantapájaros."""
    tunica = lambda y: lambda a, b: Vector(((a - 0.5) * (0.62 + 0.35 * b), y * (0.1 + 0.16 * b), 1.5 - 0.85 * b))
    for s in (-1, 1):
        f = tunica(s); p.red([[f(i / 3, j / 3) for j in range(4)] for i in range(4)], lambda c: (c.x / 2, c.z / 2), lambda c: (0.72, 0.3, 0.2), "cal", (0, s, 0.1))
        p.red([[Vector((s * x, y, 1.5 - abs(y) * 2.2 - (0.04 if x > 0.5 else 0))) for y in (-0.1, 0, 0.1)] for x in (0.2, 0.45, 0.66)], lambda c: (c.x / 2, c.y / 2), lambda c: (0.72, 0.3, 0.2), "cal", (0, 0, 1))
        p.red([[Vector((s * x, y, z)) for y, z in ((-0.08, 1.46), (0.08, 1.46))] for x in (0.66, 0.85)], lambda c: (c.x / 3, c.y / 3), lambda c: (1, 0.9, 0.65), "paja", (0, 0, 1))

def pendon(p, punto, color):
    for s in (-1, 1):
        p.red([[punto(i / 4, j / 2) + Vector((0, 0.008 * s, 0)) for j in range(3)] for i in range(5)], lambda c: (c.x / 2, c.z / 2), lambda c: color, "cal", (0, s, 0))

def huerto(p, rnd):
    X0, X1, Y0, Y1 = -2.3, 2.3, -2.1, 2.1
    surcos = 5; w = (X1 - X0) / surcos; NY = 10; fase = 4.0
    def alto(x, y): return 0.1 + 0.11 * math.cos((x - X0) / w * 2 * math.pi + math.pi) + 0.04 * noise.noise(Vector((x * 2.2, y * 2.2, fase)))
    xs = [X0 + w * i / 4 for i in range(surcos * 4 + 1)]; ys = [Y0 + (Y1 - Y0) * j / NY for j in range(NY + 1)]
    def color(c):
        k = 0.42 + 1.6 * max(0, c.z - 0.02) + 0.12 * noise.noise(Vector((c.x * 2, c.y * 2, 1))); return (k * 0.95, k * 0.78, k * 0.66)
    p.red([[Vector((x, y, alto(x, y) if Y0 < y < Y1 and X0 < x < X1 else 0.0)) for y in ys] for x in xs], lambda c: (c.x / 2, c.y / 2), color, "barro", (0, 0, 1))
    for s in range(surcos):
        x = X0 + w * (s + 0.5)
        for k in range(7):
            y = Y0 + 0.35 + (Y1 - Y0 - 0.7) * k / 6 + rnd.uniform(-0.06, 0.06)
            if s == 2 and k == 3: continue                # ahí va el espantapájaros
            z = alto(x, y); g = rnd.uniform(0, 6)
            if s % 2 == 0:                                # repollos
                r = rnd.uniform(0.22, 0.31); v = rnd.uniform(0.85, 1.0)
                for i in range(6):
                    a = g + i * math.pi / 3; hoja(p, (x, y, z), (x + r * math.cos(a), y + r * math.sin(a), z + 0.17), r * 0.95, (0.62 * v, 1.0 * v, 0.42 * v))
                p.bloque((x, y, z + 0.11), (r * 0.75, r * 0.75, r * 0.7), giro=(0, 0, g), foto="cal", tono=1.0, canto=0.07, ocultas={(2, -1)}); pinta(p, (0.5 * v, 0.68 * v, 0.34 * v))
            else:                                         # matas con caña
                h = rnd.uniform(0.7, 0.95); p.viga((x, y, z), (x + 0.03, y, z + h), 0.04, tono=1, puntas=False)
                for i in range(7):
                    a = g + i * 2.4; q = z + 0.12 + (h - 0.1) * i / 7; r = 0.3 * (1 - 0.5 * i / 7)
                    hoja(p, (x, y, q), (x + r * math.cos(a), y + r * math.sin(a), q + 0.06), 0.2, (0.6, 0.92, 0.36))
                if rnd.random() < 0.8:
                    for i in range(2):
                        a = g + 1 + i * 2.6; p.bloque((x + 0.15 * math.cos(a), y + 0.15 * math.sin(a), z + h * (0.45 + 0.2 * i)), (0.13, 0.13, 0.15), foto="cal", tono=1, canto=0.04, ocultas={(2, -1)}); pinta(p, (0.85, 0.2, 0.07))
    # cerca de palos, con la entrada adelante
    B = 2.62
    for lado in range(4):
        G = Matrix.Rotation(math.pi / 2 * lado, 4, "Z"); p.marco = G
        for i in range(4):
            x = -B + 2 * B * i / 4; p.viga((x, -B, 0), (x + rnd.uniform(-0.05, 0.05), -B + rnd.uniform(-0.05, 0.05), rnd.uniform(0.85, 1.05)), 0.12)
        for z in (0.4, 0.75):
            for i in range(4):
                if lado == 0 and i == 1: continue
                a, b = -B + B * i / 2, -B + B * (i + 1) / 2; p.viga((a - 0.1, -B - 0.07, z + rnd.uniform(-0.06, 0.06)), (b + 0.1, -B - 0.07, z + rnd.uniform(-0.06, 0.06)), 0.07, tono=rnd.uniform(0.85, 1), puntas=False)
    p.marco = Matrix.Translation((0, 0, 0.1)) @ Matrix.Rotation(0.5, 4, "Z") @ Matrix.Rotation(0.05, 4, "Y")       # espantapájaros
    p.viga((0, 0, 0), (0, 0, 1.75), 0.09); p.viga((-0.72, 0, 1.4), (0.72, 0, 1.44), 0.07)
    ropa(p)
    p.bloque((0, 0, 1.78), (0.3, 0.3, 0.34), foto="paja", tono=1.0, canto=0.08)
    ala = [[Vector((r * math.cos(a), r * math.sin(a), z)) for a in [2 * math.pi * i / 8 for i in range(9)]] for r, z in ((0.4, 1.88), (0.19, 1.95), (0.1, 2.2), (0.01, 2.22))]
    p.red(ala, lambda c: (c.x / PAJA, c.y / PAJA), lambda c: (0.95, 0.8, 0.5), "paja", lambda m: Vector((m.x, m.y, 0.3)))
    p.marco = None

def taller(p, rnd):
    # muro de atrás, de sillares del laberinto, y el de la izquierda más bajo
    for cara, largo, filas in (("y", 4.9, 4), ("x", 3.1, 3)):
        for f in range(filas):
            u = 0.0 - (0.25 if f % 2 else 0)
            while u < largo - 0.2:
                l = min(rnd.uniform(0.8, 1.3), largo - u)
                if l > 0.25:
                    c = (-2.45 + max(u, 0) + l / 2, 2.35, 0.32 + 0.62 * f) if cara == "y" else (-2.35, 2.0 - max(u, 0) - l / 2, 0.32 + 0.62 * f)
                    p.bloque(c, (l - 0.03, 0.5, 0.6), giro=(0, 0, (0 if cara == "y" else math.pi / 2) + rnd.uniform(-0.03, 0.03)), foto="musgo" if rnd.random() < 0.12 else "piedra", tono=rnd.uniform(0.6, 0.9), ocultas={(2, -1)} if f else set())
                u += l
    # techo de tablas: alto atrás, bajo adelante
    atras, frente, y0, y1 = 3.15, 2.3, 2.75, -0.35
    z = lambda y: frente + (atras - frente) * (y - y1) / (y0 - y1)
    for x in (-2.35, 0.1, 2.45): p.viga((x, y1 + 0.2, 0), (x, y1 + 0.2, z(y1 + 0.2) - 0.1), 0.18)
    for x in (2.45,): p.viga((x, 2.35, 0), (x, 2.35, z(2.35) - 0.1), 0.18)
    for y in (y1 + 0.2, 2.35): p.viga((-2.75, y, z(y) - 0.12), (2.8, y, z(y) - 0.12), 0.17)
    x = -2.8
    while x < 2.75:
        w = rnd.uniform(0.26, 0.36); s = rnd.uniform(-0.12, 0.08)
        if not (-2.2 < x + w / 2 < -1.0): tabla(p, (x + w / 2, y1 + s, z(y1 + s) + rnd.uniform(0, 0.04)), (x + w / 2, y0, z(y0) + rnd.uniform(0, 0.04)), w - 0.015, 0.05, rnd.uniform(0.75, 1.0))
        else: tabla(p, (x + w / 2, y1 + s, z(y1 + s) + 0.02), (x + w / 2, 1.0, z(1.0) + 0.02), w - 0.015, 0.05, rnd.uniform(0.75, 1.0))
        x += w
    # fragua con chimenea
    cx, cy = -1.6, 1.55
    for f in range(8):
        a = 1.15 if f < 2 else 0.95 - 0.045 * f; g = 0.06 * rnd.uniform(-1, 1)
        for s in (-1, 1):
            c = Vector((s * a / 4, 0, 0)) if f % 2 else Vector((0, s * a / 4, 0)); t = (a / 2 - 0.02, a, 0.56) if f % 2 else (a, a / 2 - 0.02, 0.56)
            p.bloque((cx + c.x, cy + c.y, 0.29 + 0.57 * f), t, giro=(0, 0, g), tono=rnd.uniform(0.6, 0.85) * (1 - 0.045 * f), ocultas={(2, -1)})
    p.bloque((cx, cy, 2.3), (0.56, 0.56, 4.5), tono=0.22, canto=0.02, torcido=0, roto=0)
    for s in (-1, 1): p.bloque((cx, cy + s * 0.2, 4.64), (0.86, 0.38, 0.16), tono=0.72, canto=0.03, torcido=0.015)
    p.cara([(cx - 0.2, cy - 0.2, 4.73), (cx + 0.2, cy - 0.2, 4.73), (cx + 0.2, cy + 0.2, 4.73), (cx - 0.2, cy + 0.2, 4.73)], "piedra", (0.05, 0.045, 0.04))
    fx, fy = -1.3, -0.95                                   # hogar al frente, a la vista
    for i in range(7):
        a = i * 2 * math.pi / 7; p.bloque((fx + 0.52 * math.cos(a), fy + 0.52 * math.sin(a), 0.36), (0.36, 0.5, 0.72), giro=(0, 0, a), tono=rnd.uniform(0.5, 0.75), ocultas={(2, -1)})
    p.cara([(fx + 0.42 * math.cos(a), fy + 0.42 * math.sin(a), 0.6) for a in [i * math.pi / 4 for i in range(8)]], "piedra", (0.12, 0.09, 0.08))
    for i in range(9):
        a, r = rnd.uniform(0, 6.3), rnd.uniform(0, 0.3)
        p.bloque((fx + r * math.cos(a), fy + r * math.sin(a), 0.66), (0.16, 0.15, 0.13), giro=(0, 0, a), foto="cal", canto=0.03, ocultas={(2, -1)})
        pinta(p, rnd.choice(((1, 0.42, 0.08), (1, 0.22, 0.04), (0.16, 0.12, 0.1))))
    # yunque sobre un tocón
    ax, ay = 0.35, -1.55
    p.viga((ax, ay, 0), (ax, ay, 0.52), 0.5, tono=0.95)
    for c, t in (((0, 0, 0.58), (0.36, 0.24, 0.12)), ((0, 0, 0.7), (0.2, 0.15, 0.16)), ((0.04, 0, 0.84), (0.66, 0.24, 0.16)), ((0.44, 0, 0.86), (0.24, 0.12, 0.1))):
        p.bloque((ax + c[0], ay + c[1], c[2]), t, tono=0.3, canto=0.02, torcido=0.005, roto=0)
    p.viga((ax - 0.05, ay - 0.1, 0.95), (ax + 0.35, ay + 0.16, 0.97), 0.045, tono=1); p.bloque((ax - 0.05, ay - 0.1, 0.97), (0.12, 0.2, 0.11), giro=(0, 0, 0.6), tono=0.35, canto=0.015)
    # banco de trabajo a la derecha, con herramientas
    for k in range(3): tabla(p, (1.35 + 0.28 * k, -2.35, 0.82), (1.35 + 0.28 * k, -0.75, 0.82), 0.27, 0.07, rnd.uniform(0.85, 1))
    for x in (1.35, 1.9):
        for y in (-2.2, -0.9): p.viga((x, y, 0), (x, y, 0.8), 0.11)
    p.viga((1.4, -2.0, 0.89), (1.95, -1.75, 0.89), 0.05, tono=1); p.bloque((1.45, -1.98, 0.91), (0.14, 0.22, 0.1), giro=(0, 0, 0.4), tono=0.35, canto=0.015)
    p.bloque((1.7, -1.2, 0.95), (0.34, 0.24, 0.2), tono=0.8)
    p.viga((1.35, -1.5, 0.9), (2.0, -1.4, 0.9), 0.1, tono=1)
    # troncos y barril de agua
    for i, (x, zz) in enumerate(((2.55, 0.13), (2.78, 0.13), (2.66, 0.33))): p.viga((x, 0.3, zz), (x + 0.02, 2.0, zz), 0.22, tono=rnd.uniform(0.8, 1))
    barril(p, -0.45, -2.2, 0.32, 0.75)
    p.cara([(-0.45 + 0.24 * math.cos(a), -2.2 + 0.24 * math.sin(a), 0.76) for a in [i * math.pi / 4 for i in range(8)]], "cal", (0.16, 0.24, 0.27))

def enfermeria(p, rnd):
    X, Y, H, T = 2.15, 1.25, 2.05, 3.6
    p.marco = Matrix.Translation((-0.1, 1.2, 0))
    for a, b in (((-X, -Y), (X, -Y)), ((X, -Y), (X, Y)), ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y))): pared(p, a, b, H, "cal")
    for s in (-1, 1): pared(p, (s * X, -s * Y), (s * X, s * Y), H, "cal", base=H, pico=T - H - 0.1)
    esquinas(p, X, Y, H, 0.17); zocalo(p, X, Y, 0.4, saltar=((-1.45, -0.2, -Y),))
    puerta(p, -0.8, -Y, abierta=True); ventana(p, 1.15, -Y, 0.95)
    dos_aguas(p, X + 0.35, Y + 0.45, H - 0.42, T, musgo=0.2)
    p.marco = Matrix.Translation((-0.1, 1.2, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"); ventana(p, 0, -X, 0.95); p.marco = None
    # toldo blanco con la cruz roja
    x0, x1, ya, yb = -0.35, 2.55, -0.35, -2.45
    for x in (x0 + 0.1, x1 - 0.1): p.viga((x, yb + 0.08, 0), (x, yb + 0.08, 1.85), 0.1)
    for x in (x0 + 0.1, x1 - 0.1): p.viga((x, ya, 0), (x, ya, 2.5), 0.1)
    p.viga((x0 - 0.1, yb + 0.08, 1.85), (x1 + 0.1, yb + 0.08, 1.85), 0.08); p.viga((x0 - 0.1, ya, 2.5), (x1 + 0.1, ya, 2.5), 0.08)
    panio = lambda a, b: Vector((x0 - 0.05 + (x1 - x0 + 0.1) * a, ya + (yb - 0.12 - ya) * b, 2.58 - 0.64 * b - 0.13 * math.sin(math.pi * b) * (0.6 + 0.4 * math.sin(math.pi * a))))
    tela(p, panio, 6, 5, (1.0, 0.98, 0.93))
    corazon(p, panio, 0.5, 0.5, 0.25, 0.32, ROJO, (0, -0.01, 0.035), (0.01, -0.02, 1))
    # camillas: una bajo el toldo, otra al sol
    for x, y, g in ((1.6, -1.5, 0.0), (-1.55, -1.75, 0.18)):
        p.marco = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(g, 4, "Z")
        for s in (-1, 1):
            p.viga((s * 0.36, -1.0, 0.45), (s * 0.36, 1.0, 0.45), 0.08, tono=1)
            for q in (-0.8, 0.8): p.viga((s * 0.36, q, 0), (s * 0.36, q, 0.45), 0.08)
        tela(p, lambda a, b: Vector(((a - 0.5) * 0.78, -0.92 + 1.84 * b, 0.5 - 0.07 * math.sin(math.pi * a))), 3, 2, (0.95, 0.92, 0.84))
        tela(p, lambda a, b: Vector(((a - 0.5) * 0.86, -0.95 + 1.05 * b, 0.58 - 0.09 * (2 * a - 1) ** 2)), 4, 2, (0.66, 0.3, 0.24))
        p.bloque((0, 0.72, 0.56), (0.5, 0.28, 0.14), foto="cal", tono=1.0, canto=0.05)
    p.marco = None
    barril(p, -2.55, -0.75, 0.22, 0.45)
    p.viga((-2.65, -2.6, 0), (-2.65, -2.6, 3.3), 0.09); p.viga((-2.65, -2.6, 3.2), (-1.85, -2.6, 3.2), 0.05)             # bandera
    paño = lambda a, b: Vector((-2.58 + 0.7 * a, -2.6 - 0.05 * math.sin(a * 5), 3.17 - 0.95 * b))
    pendon(p, paño, ROJO)
    corazon(p, paño, 0.5, 0.5, 0.3, 0.27, (1, 0.98, 0.93), (0, -0.022, 0), (0, -1, 0))

if __name__ == "__main__":
    for nombre, f, sem in (("huerto", huerto, 61), ("taller", taller, 62), ("enfermeria", enfermeria, 63)):
        if sys.argv[-1] not in (nombre, "todas"): continue
        empezar(); rnd = random.Random(sem); p = Casa(rnd, nombre.capitalize()); p.marco = None
        f(p, rnd); p.marco = None
        exportar_liviano(nombre, [p.objeto()])
        persona(-2.9, -3.2); vista(nombre, (9.2, -9.8, 8.6), (0, 0, 1.4))
