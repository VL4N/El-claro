"""Casas de la ciudad: barro, tablones y paja sobre piedra rescatada de las ruinas. Unos 4 m de alto, en una celda de 6 x 6.

Uso:  blender --background --python arte/blender/casas.py -- [1|2|3|todas]
1: techo a dos aguas y pila de leña. 2: de tablones, con toldo. 3: techo en punta, sobre un muro viejo.
En el juego la cámara ve las caras +x y -y: ahí van puertas y ventanas.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

JUNTAS = (29, 80, 133, 189, 242, 296, 350, 404)          # dónde empieza cada tablón en la foto, sobre 480
PAJA = 3.4                                                # metros que cubre la foto; el 7 % de arriba es la cumbrera

class Casa(Liviana):
    def red(self, pts, uv, color, foto, hacia):
        """Superficie de puntos en filas, con vértices compartidos para que se vea redondeada. `hacia` dice cuál es el lado de afuera."""
        bm, M = self.bm, self.marco or Matrix.Identity(4)
        vs = [[bm.verts.new(q) for q in fila] for fila in pts]
        caras = []
        for i in range(len(vs) - 1):
            for j in range(len(vs[0]) - 1):
                f = bm.faces.new([vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]]); f.normal_update()
                if f.normal.dot(hacia(f.calc_center_median()) if callable(hacia) else Vector(hacia)) < 0: f.normal_flip()
                f.smooth = True; f.material_index = list(FOTOS).index(foto); caras.append(f)
        for f in caras:
            for l in f.loops: l[self.uv].uv = uv(l.vert.co); l[self.color] = (*color(l.vert.co), 1)
        for fila in vs:
            for q in fila: q.co = M @ q.co

    def viga(self, a, b, grosor=0.16, ancho=None, tono=0.9, puntas=True):
        """Madera de a hasta b, con la veta a lo largo."""
        a, b = Vector(a), Vector(b); d = (b - a); largo = d.length; d.normalize()
        u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((0, 1, 0))).normalized(); w = d.cross(u)
        g, h = grosor / 2, (ancho or grosor) / 2
        esq = [u * g + w * h, w * h - u * g, -u * g - w * h, u * g - w * h]
        x0 = (self.rnd.choice(JUNTAS) + 5) / 480; v0 = self.rnd.random(); c = [t * tono for t in (1.0, 0.94, 0.86)]
        M = self.marco or Matrix.Identity(4)
        def cara(ps, uvs, col):
            f = self.bm.faces.new([self.bm.verts.new(M @ p) for p in ps]); f.normal_update(); f.material_index = list(FOTOS).index("madera"); f.smooth = False
            if f.normal.dot(M.to_3x3() @ (sum(ps, Vector()) / len(ps) - (a + b) / 2 if col is c else ps[0] - (a + b) / 2)) < 0: f.normal_flip()
            orden = {tuple(round(k, 5) for k in M @ p): q for p, q in zip(ps, uvs)}
            for l in f.loops: l[self.uv].uv = orden[tuple(round(k, 5) for k in l.vert.co)]; l[self.color] = (*col, 1)
        for i in range(4):
            j = (i + 1) % 4; m = min((esq[i] - esq[j]).length / 2, 0.1)
            cara([a + esq[i], a + esq[j], b + esq[j], b + esq[i]], [(x0, v0), (x0 + m, v0), (x0 + m, v0 + largo / 2), (x0, v0 + largo / 2)], c)
        if puntas:
            for q in (a, b): cara([q + e for e in esq], [(x0, v0), (x0 + 0.05, v0), (x0 + 0.05, v0 + 0.05), (x0, v0 + 0.05)], [k * 0.8 for k in c])

def pared(p, a, b, alto, foto="barro", base=0.0, tono=1.0, pico=0.0):
    """Pared de a hasta b (x, y), apenas ondulada, sucia abajo y manchada. `pico`: cuánto sube el centro, para los hastiales."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = (b - a); n = max(2, round(d.length / 0.7)); n += n % 2
    fuera = Vector((d.y, -d.x, 0)).normalized(); fase = p.rnd.uniform(0, 50); m = FOTOS[foto][1]
    pts = []
    for i in range(4):
        fila = []
        for j in range(n + 1):
            q = a + d * j / n; tope = alto + pico * (1 - abs(2 * j / n - 1)); z = base + (tope - base) * i / 3
            bulto = 0.05 * noise.noise(Vector((q.x * 1.1 + fase, q.y * 1.1, z * 1.3))) if foto in ("barro", "cal") and 0 < j < n else 0
            fila.append(q + fuera * bulto + Vector((0, 0, z)))
        pts.append(fila)
    def color(c):
        k = tono * (0.62 + 0.38 * suave(0.2, 1.3, c.z)) * (0.92 + 0.2 * noise.noise(Vector((c.x * 0.9, c.y * 0.9, c.z * 0.9 + fase))))
        k *= 0.72 + 0.28 * suave(0.0, 0.6, alto + 0.15 - c.z) if not pico else 1      # sombra del alero
        return (k, k * 0.97, k * 0.92)
    p.red(pts, lambda c: ((c - a).dot(d.normalized()) / m + fase, c.z / m), color, foto, fuera)

def paja_color(fase, musgo=0.5):
    def color(c):
        k = 0.9 + 0.3 * noise.noise(Vector((c.x * 0.8, c.y * 0.8, c.z + fase)))
        v = musgo * suave(0.1, 0.5, noise.noise(Vector((c.x * 0.7 + 9, c.y * 0.7, fase))))
        return (min(1, k * (1 - 0.45 * v)), min(1, k * (0.95 - 0.12 * v)), min(1, k * (0.82 - 0.4 * v)))
    return color

def ondula(x, y, fase): return 0.07 * noise.noise(Vector((x * 1.1 + fase, y * 1.1, 2)))

def dos_aguas(p, L, run, alero, cumbre, grueso=0.24, musgo=0.5):
    """Techo de paja con la cumbrera a lo largo de x. L: mitad del largo; run: mitad del ancho, con aleros."""
    fase = p.rnd.uniform(0, 50); col = paja_color(fase, musgo); NX, NT = 8, 4
    caida = cumbre - alero; largo = math.hypot(run, caida)
    z = lambda t: cumbre - caida * t - 0.1 * math.sin(math.pi * t)
    xs = [-L + 2 * L * i / NX for i in range(NX + 1)]
    for s in (-1, 1):
        def top(x, t): return Vector((x, s * run * t, z(t) + grueso + ondula(x, s * run * t, fase)))
        uv = lambda c: (c.x / PAJA + fase, 0.92 - abs(c.y) / run * largo / PAJA)
        p.red([[top(x, j / NT) for x in xs] for j in range(NT + 1)], uv, col, "paja", (0, s * caida, run))
        oscuro = lambda c: tuple(k * 0.5 for k in col(c))
        p.red([[top(x, 1) for x in xs], [Vector((x, s * (run - 0.1), z(1) - 0.02)) for x in xs]], lambda c: (c.x / PAJA, c.z / PAJA), oscuro, "paja", (0, s, -0.3))
        p.red([[Vector((x, s * (run - 0.1), z(1) - 0.02)) for x in (-L, L)], [Vector((x, 0, z(0) - 0.02)) for x in (-L, L)]], lambda c: (c.x / PAJA, abs(c.y) / PAJA), lambda c: (0.2, 0.17, 0.12), "paja", (0, 0, -1))
        for e in (-L, L):
            p.red([[top(e, j / NT) for j in range(NT + 1)], [Vector((e, s * (run - 0.1 * (j == NT)) * j / NT, z(j / NT) - 0.02)) for j in range(NT + 1)]],
                  lambda c: (c.y / PAJA, c.z / PAJA), lambda c: tuple(k * 0.6 for k in col(c)), "paja", (e, 0, 0))
    # cumbrera: rollo de paja atado con varas cruzadas
    arco = [math.radians(a) for a in (-28, 10, 50, 90, 130, 170, 208)]
    LC = L + 0.04
    rollo = [[Vector((-LC + 2 * LC * i / 6, 0.3 * math.cos(a), cumbre + grueso - 0.06 + 0.22 * math.sin(a) + ondula(i, 0, fase) * 0.5)) for a in arco] for i in range(7)]
    p.red(rollo, lambda c: (c.y / PAJA * 1.4 + c.x / PAJA, 0.5 + c.x / PAJA * 0.3), lambda c: tuple(k * 0.82 for k in col(c)), "paja", lambda m: Vector((0, m.y, m.z - cumbre - grueso + 0.1)))
    for e in (-1, 1): p.red([[Vector((e * LC, q.y, q.z)) for q in rollo[0][:4]], [Vector((e * LC, q.y, q.z)) for q in rollo[0][:2:-1]]], lambda c: (c.y / PAJA, c.z / PAJA), lambda c: (0.5, 0.44, 0.34), "paja", (e, 0, 0))
    for k in range(5):
        x = -L * 0.82 + L * 1.64 * k / 4
        for s in (-1, 1): p.viga((x - 0.06 * s, -s * 0.16, cumbre + grueso + 0.3), (x + 0.1 * s, s * 0.55, cumbre + grueso - 0.22 - 0.1), 0.055, tono=1.0, puntas=False)

def en_punta(p, run, alero, cumbre, grueso=0.24):
    fase = p.rnd.uniform(0, 50); col = paja_color(fase, 0.8); NT = 4
    caida = cumbre - alero; largo = math.hypot(run, caida); z = lambda t: cumbre - caida * t - 0.14 * math.sin(math.pi * t)
    for k in range(4):
        G = Matrix.Rotation(math.pi / 2 * k, 3, "Z")
        def top(c, t):
            r = 0.06 + (run - 0.06) * t; q = G @ Vector((c * r, -r, 0))
            return Vector((q.x, q.y, z(t) + grueso + ondula(q.x, q.y, fase)))
        cs = (-1, -0.6, -0.2, 0.2, 0.6, 1); lado = G @ Vector((1, 0, 0)); afuera = G @ Vector((0, -1, 0))
        uv = lambda c: (c.dot(lado) / PAJA + fase + k * 0.3, 0.92 - (cumbre + grueso - c.z) / caida * largo / PAJA * 0.97)
        p.red([[top(c, j / NT) for c in cs] for j in range(NT + 1)], uv, col, "paja", afuera * caida + Vector((0, 0, run)))
        abajo = [G @ Vector((c * (run - 0.1), -(run - 0.1), alero - 0.02)) for c in cs]
        p.red([[top(c, 1) for c in cs], abajo], lambda c: (c.dot(lado) / PAJA, c.z / PAJA), lambda c: tuple(q * 0.5 for q in col(c)), "paja", afuera + Vector((0, 0, -0.3)))
    p.cara([(-run + 0.1, -run + 0.1, alero - 0.02), (-run + 0.1, run - 0.1, alero - 0.02), (run - 0.1, run - 0.1, alero - 0.02), (run - 0.1, -run + 0.1, alero - 0.02)], "paja", (0.2, 0.17, 0.12))
    p.viga((0, 0, cumbre), (0.03, 0.02, cumbre + grueso + 0.55), 0.1)
    for a in (0.4, 2.0, 3.6, 5.2): p.viga((0, 0, cumbre + grueso + 0.18), (0.42 * math.cos(a), 0.42 * math.sin(a), cumbre - 0.2), 0.05, tono=1.0, puntas=False)

def zocalo(p, X, Y, alto=0.5, filas=1, saltar=()):
    """Sillares recuperados del laberinto. Ninguno calza del todo."""
    for lado, (mx, my) in enumerate(((X, Y), (Y, X), (X, Y), (Y, X))):
        g = math.pi / 2 * lado
        for f in range(filas):
            u = -mx - (0.1 if (lado + f) % 2 else -0.28)
            while u < mx - 0.2:
                l = min(p.rnd.uniform(0.6, 1.15), mx + 0.1 - u); h = alto * p.rnd.uniform(0.85, 1.12)
                v = Vector((u + l / 2, -my - 0.02 + p.rnd.uniform(-0.03, 0.03), alto * f + h / 2 - 0.03)); v.rotate(Matrix.Rotation(g, 3, "Z"))
                if not any(a < v.x < b and abs(v.y - y) < 0.5 for a, b, y in saltar):
                    p.bloque(v, (l - 0.03, 0.36, h), giro=(0, 0, g + p.rnd.uniform(-0.03, 0.03)), foto="musgo" if p.rnd.random() < 0.14 else "piedra", tono=p.rnd.uniform(0.6, 0.92), canto=0.05, ocultas={(2, -1), (1, 1)})
                u += l

def puerta(p, x, y, ancho=0.95, alto=1.95, abierta=False):
    """Puerta en una cara -y: hueco oscuro, marco y hoja de tablones."""
    p.cara([(x - ancho / 2, y - 0.07, 0), (x + ancho / 2, y - 0.07, 0), (x + ancho / 2, y - 0.07, alto), (x - ancho / 2, y - 0.07, alto)], "madera", (0.05, 0.045, 0.04))
    for s in (-1, 1): p.viga((x + s * (ancho / 2 + 0.06), y - 0.1, 0), (x + s * (ancho / 2 + 0.06), y - 0.1, alto + 0.02), 0.14, 0.2, tono=1.0)
    p.viga((x - ancho / 2 - 0.24, y - 0.11, alto + 0.08), (x + ancho / 2 + 0.24, y - 0.11, alto + 0.08), 0.22, 0.17, tono=1.0)
    ang = -1.15 if abierta else 0; n = 4; marco = p.marco
    p.marco = (marco or Matrix.Identity(4)) @ Matrix.Translation((x - ancho / 2, y - 0.12, 0)) @ Matrix.Rotation(ang, 4, "Z")
    for i in range(n): p.viga((ancho * (i + 0.5) / n, 0, 0.04), (ancho * (i + 0.5) / n, 0, alto - 0.03 - p.rnd.uniform(0, 0.05)), ancho / n - 0.015, 0.05, tono=p.rnd.uniform(0.75, 1.0))
    for z in (0.4, 1.5): p.viga((0.05, -0.045, z), (ancho - 0.05, -0.045, z + 0.03), 0.05, 0.12, tono=0.8)
    p.marco = marco
    p.bloque((x, y - 0.42, 0.06), (ancho + 0.35, 0.5, 0.16), tono=0.8, canto=0.04, ocultas={(2, -1)})

def ventana(p, x, y, z, l=0.62, h=0.6, tela=None):
    p.cara([(x - l / 2, y - 0.07, z), (x + l / 2, y - 0.07, z), (x + l / 2, y - 0.07, z + h), (x - l / 2, y - 0.07, z + h)], "madera", (0.06, 0.05, 0.04))
    for s in (-1, 1):
        p.viga((x + s * (l / 2 + 0.04), y - 0.09, z - 0.04), (x + s * (l / 2 + 0.04), y - 0.09, z + h + 0.04), 0.09, 0.12, tono=1.0)
        for i in range(2):                                # postigos abiertos contra la pared
            q = x + s * (l / 2 + 0.17 + 0.155 * i); p.viga((q, y - 0.1, z - 0.02), (q, y - 0.1, z + h + p.rnd.uniform(-0.02, 0.03)), 0.145, 0.04, tono=p.rnd.uniform(0.75, 1.0))
    for q in (z - 0.06, z + h + 0.06): p.viga((x - l / 2 - 0.1, y - 0.1, q), (x + l / 2 + 0.1, y - 0.1, q), 0.14, 0.1, tono=1.0)
    p.viga((x, y - 0.08, z), (x, y - 0.08, z + h), 0.05, tono=0.8, puntas=False)

def barril(p, x, y, r=0.3, h=0.8):
    n = 9; perfil = ((0, 0.82), (0.5, 1.0), (1, 0.82)); tono = p.rnd.uniform(0.8, 1)
    aros = [[Vector((x + r * k * math.cos(2 * math.pi * i / n), y + r * k * math.sin(2 * math.pi * i / n), h * t)) for i in range(n + 1)] for t, k in perfil]
    p.red(aros, lambda c: (math.atan2(c.y - y, c.x - x) / (2 * math.pi) * 0.9, c.z / 2), lambda c: (tono, tono * 0.92, tono * 0.82), "madera", lambda m: Vector((m.x - x, m.y - y, 0)))
    f = p.cara([tuple(q) for q in aros[-1][:-1]], "madera", (0.6, 0.55, 0.48))

def esquinas(p, X, Y, alto, g=0.2):
    for sx in (-1, 1):
        for sy in (-1, 1): p.viga((sx * X, sy * Y, 0.1), (sx * X + p.rnd.uniform(-0.03, 0.03), sy * Y, alto), g)
    for s in (-1, 1):
        p.viga((-X - 0.3, s * Y, alto), (X + 0.3, s * Y, alto + p.rnd.uniform(-0.03, 0.03)), g * 0.95)
        p.viga((s * X, -Y - 0.15, alto - 0.04), (s * X, Y + 0.15, alto - 0.04), g * 0.85)

def caja_paredes(p, X, Y, alto, foto, pico=0.0):
    pared(p, (-X, -Y), (X, -Y), alto, foto); pared(p, (X, -Y), (X, Y), alto, foto)
    pared(p, (X, Y), (-X, Y), alto, foto); pared(p, (-X, Y), (-X, -Y), alto, foto)
    if pico:
        for s in (-1, 1): pared(p, (s * X, -s * Y), (s * X, s * Y), alto, "madera", base=alto, tono=1.0, pico=pico)

def toldo(p, tela, raya):
    for lado, k in ((1, 1.0), (-1, 0.4)):
        p.red([[tela(i, j) + Vector((0, 0, 0.012 * lado)) for j in range(5)] for i in range(6)], lambda c: (c.y / 2, c.x / 2), lambda c: tuple(q * k for q in raya(c)), "barro", (0, 0, lado))

def hacer(n):
    empezar(); rnd = random.Random(40 + n); p = Casa(rnd, "Casa"); p.marco = None
    R4 = Matrix.Rotation(math.pi / 2, 4, "Z")
    if n == 1:
        X, Y, H, T = 2.15, 1.6, 2.05, 3.75
        caja_paredes(p, X, Y, H, "barro", pico=T - H - 0.1); esquinas(p, X, Y, H)
        zocalo(p, X, Y, 0.45, saltar=((-1.35, -0.1, -Y),))
        puerta(p, -0.7, -Y); ventana(p, 1.05, -Y, 0.95)
        p.marco = R4; ventana(p, 0.1, -X, 0.95); p.marco = None
        for x in (-1.5, -0.5, 0.5, 1.5):                  # puntas de los cabios bajo el alero
            for s in (-1, 1): p.viga((x, s * (Y - 0.2), H + 0.12), (x, s * (Y + 0.42), H - 0.36), 0.1)
        dos_aguas(p, X + 0.4, Y + 0.5, H - 0.42, T)
        for f in range(3):                                # leña contra la pared
            for i in range(5 - f):
                y = -1.0 + 0.24 * i + 0.12 * f; p.viga((X + 0.2, y, 0.13 + 0.2 * f), (X + 0.72 + rnd.uniform(-0.06, 0.06), y, 0.13 + 0.2 * f), 0.19, tono=rnd.uniform(0.75, 1))
        barril(p, 2.0, -2.1)
    elif n == 2:                                          # cumbrera hacia el frente: el hastial mira a -y
        X, Y, H, T = 1.9, 1.5, 2.15, 3.9
        p.marco = R4 @ Matrix.Translation((0, 0.45, 0))   # se corre hacia -x para dejar sitio al toldo
        pared(p, (-X, -Y), (X, -Y), H, "madera"); pared(p, (X, -Y), (X, Y), H, "barro"); pared(p, (X, Y), (-X, Y), H, "madera"); pared(p, (-X, Y), (-X, -Y), H, "barro")
        for s in (-1, 1): pared(p, (s * X, -s * Y), (s * X, s * Y), H, "madera", base=H, pico=T - H - 0.1)
        esquinas(p, X, Y, H); zocalo(p, X, Y, 0.4, saltar=((-X - 0.6, -X + 0.6, 0.0), (-X - 0.6, -X + 0.6, 0.4), (-X - 0.6, -X + 0.6, -0.4)))
        ventana(p, 0.55, -Y, 0.95)
        dos_aguas(p, X + 0.4, Y + 0.45, H - 0.42, T, musgo=0.9)
        p.marco = Matrix.Translation((-0.45, 0, 0)); puerta(p, 0, -X, abierta=True)
        p.viga((-0.55, -X - 0.02, 2.95), (0.55, -X - 0.02, 2.95), 0.1)
        p.marco = None
        x0, x1 = 1.1, 2.75; y0, y1 = -1.75, 0.9           # toldo
        for y in (y0, y1): p.viga((x1, y, 0), (x1 + 0.02, y, 1.75), 0.11)
        p.viga((x1, y0 - 0.15, 1.75), (x1, y1 + 0.15, 1.72), 0.09)
        def tela(i, j):
            a, b = i / 5, j / 4; return Vector((x0 + (x1 + 0.12 - x0) * a, y0 - 0.1 + (y1 - y0 + 0.2) * b, 2.2 - 0.38 * a - 0.16 * math.sin(math.pi * a) * (0.6 + 0.4 * math.sin(math.pi * b))))
        raya = lambda c: (1.0, 0.5, 0.36) if round((c.y - y0 + 0.1) / ((y1 - y0 + 0.2) / 4)) % 2 else (1.0, 0.92, 0.85)
        toldo(p, tela, raya)
        barril(p, 1.75, 0.45); barril(p, 2.3, 0.2, 0.25, 0.65)
        for c, t in (((1.75, -0.75, 0.3), 0.6), ((2.25, -1.1, 0.22), 0.44), ((1.8, -0.8, 0.8), 0.38)):
            g = rnd.uniform(-0.3, 0.3)
            for s in (-1, 0, 1): p.viga((c[0] - t / 2, c[1] + s * t / 3, c[2]), (c[0] + t / 2, c[1] + s * t / 3 + g * 0.1, c[2]), t / 3 - 0.01, t, tono=rnd.uniform(0.8, 1))
    else:                                                 # sobre los restos de un muro del laberinto
        X, Y, H, T = 1.65, 1.65, 2.3, 4.25
        caja_paredes(p, X, Y, H, "barro"); esquinas(p, X, Y, H)
        zocalo(p, X, Y, 0.55, filas=2, saltar=((-0.2, 0.85, -Y),))
        puerta(p, 0.35, -Y, alto=1.85); p.marco = R4; ventana(p, 0.0, -X, 1.25, 0.6, 0.5); p.marco = None
        en_punta(p, X + 0.55, H - 0.38, T)
        for i, (x, y, l, h) in enumerate(((-2.35, -1.5, 0.95, 0.9), (-2.4, -0.5, 0.9, 0.85), (-2.35, -1.25, 0.9, 0.7))):
            p.bloque((x, y, h / 2 + (0.88 if i == 2 else 0)), (0.85, l, h), giro=(0, 0, rnd.uniform(-0.08, 0.08)), foto="musgo" if i == 1 else "piedra", tono=0.85, ocultas={(2, -1)})
        for y in (0.6, 1.05): p.viga((2.75, y, 0), (1.95, y, 2.45), 0.08)                   # escalera
        for k in range(6):
            t = (k + 0.7) / 6.6; p.viga((2.75 - 0.8 * t, 0.55, 2.45 * t), (2.75 - 0.8 * t, 1.1, 2.45 * t), 0.055, tono=1, puntas=False)
        barril(p, -1.2, -2.15)
    p.marco = None
    exportar_liviano(f"casa-{n}", [p.objeto()])
    persona(-2.6, -2.75)
    vista(f"casa-{n}", (9.2, -9.8, 7.4), (0, 0, 1.75))

if __name__ == "__main__":
    for n in (1, 2, 3):
        if sys.argv[-1] in (str(n), "todas"): hacer(n)
