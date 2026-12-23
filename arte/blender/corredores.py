"""Corredores: tres cuerpos según su rasgo (rápido, fuerte, buen ojo). Miden 1,7 a 1,85 m y miran hacia -y.

Uso:  blender --background --python arte/blender/corredores.py -- [vista|cerca|arriba|exportar|quieto|caminar|correr|cargar|caer|llevado|esperar|anciano|trabajar]
La ropa va en capas de tubos que se solapan. Cada capa sigue las articulaciones de `medidas`, que serán los huesos.
Lo que lleva el color del corredor se ve desde arriba: túnica, pañuelo, capa o manto.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edificios import *

V = Vector
def lineal(hexa, sube=0.82):
    """Color del juego llevado a lineal y compensado por el tono de la tela."""
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [k / 12.92 if k < 0.04045 else ((k + 0.055) / 1.055) ** 2.4 for k in c]; gris = sum(c) / 3
    return tuple(min(1, sube * (k * 0.8 + gris * 0.2)) for k in c)      # algo lavado: tela teñida, no plástico

CUERO, CUERO2, LINO, OSCURO = (0.125, 0.072, 0.043), (0.07, 0.044, 0.03), (0.5, 0.43, 0.33), (0.09, 0.078, 0.07)
class Tinte(tuple):
    """Color que el juego cambia por corredor: en el modelo queda el sombreado en gris claro y el tono va en el material."""
    def __new__(cls, ranura, real, base=0.8):
        t = super().__new__(cls, (base,) * 3); t.ranura, t.tono, t.base = ranura, tuple(q / base for q in real), base; return t
    def por(self, k): q = Tinte(self.ranura, (1, 1, 1), self.base * k); q.tono = self.tono; return q
RANURAS = {"prenda": "cal", "piel": "cal", "pelo": "paja"}      # materiales que se tiñen, y la foto que usan
for _r, _f in RANURAS.items(): FOTOS[_r] = FOTOS[_f]
def ranura(color, foto): return list(FOTOS).index(getattr(color, "ranura", None) or foto)

RASGOS = {
    "rapido": dict(alto=0.97, ancho=0.88, grueso=0.86, hombros=0.92, color="#2f6fb3", piel=(0.5, 0.27, 0.16), pelo=(0.05, 0.032, 0.022), calza=(0.2, 0.17, 0.14)),
    "fuerte": dict(nariz=1.25, alto=1.03, ancho=1.24, grueso=1.3, hombros=1.22, color="#c2452d", piel=(0.36, 0.18, 0.1), pelo=(0.025, 0.02, 0.018), calza=(0.17, 0.13, 0.095)),
    "ojo": dict(nariz=0.85, alto=1.0, ancho=1.0, grueso=1.0, hombros=1.0, color="#3d8f4f", piel=(0.62, 0.38, 0.25), pelo=(0.2, 0.09, 0.035), calza=(0.15, 0.15, 0.125)),
}

def medidas(r):
    """Articulaciones del lado derecho de la imagen (+x). El otro lado es el espejo."""
    a, h = r["ancho"], r["hombros"]
    return dict(cadera=V((0.092 * a, 0, 0.93)), rodilla=V((0.112 * a, -0.02, 0.5)), tobillo=V((0.125 * a, 0.025, 0.1)), punta=V((0.15 * a, -0.17, 0.035)),
                hombro=V((0.178 * h, 0.005, 1.415)), codo=V((0.178 * h + 0.085, 0.03, 1.15)), muñeca=V((0.178 * h + 0.125, -0.035, 0.915)), mano=V((0.178 * h + 0.13, -0.075, 0.8)))

class Cuerpo(Casa):
    def parte(self, nombre):
        """Marca lo hecho desde la última llamada: de qué huesos cuelga (ver `peso`)."""
        capa = self.bm.verts.layers.int.get("parte") or self.bm.verts.layers.int.new("parte")
        for v in self.bm.verts:
            if v[capa] == 0: v[capa] = PARTES.index(nombre) + 1
    def tubo(self, anillos, color, foto="cal", n=12, esc=1.6, tapas=(False, False), desp=None, sup=1.0, abierto=None):
        """Superficie alrededor de una línea. Cada anillo: (centro, radio al costado, radio al frente[, eje]).
        `desp(angulo, t, punto)` empuja hacia afuera, en metros. `abierto`=(desde, hasta) deja un hueco, en vueltas; 0 es el frente."""
        bm, M = self.bm, self.marco or Matrix.Identity(4)
        an = [(V(q[0]), q[1], q[2], V(q[3]).normalized() if len(q) > 3 else None) for q in anillos]
        filas, lar = [], [0.0]
        for i, (c, ru, rv, eje) in enumerate(an):
            if i: lar.append(lar[-1] + (c - an[i - 1][0]).length + abs(ru - an[i - 1][1]) * 0.7)
            d = eje or (an[min(i + 1, len(an) - 1)][0] - an[max(i - 1, 0)][0]).normalized()
            f = V((0, -1, 0)) if abs(d.y) < 0.8 else V((0, 0, 1)); u = f.cross(d).normalized(); f = d.cross(u).normalized() * (1 if abs(d.y) < 0.8 else 1)
            if f.dot(V((0, -1, 0)) if abs(d.y) < 0.8 else V((0, 0, 1))) < 0: f = -f
            if (u.x if abs(u.x) > 0.1 else u.z) < 0: u = -u      # mismo sentido en todos los anillos, para que no se tuerza
            fila = []
            for j in range(n + (1 if abierto else 0)):
                t = j / n if not abierto else abierto[1] + (1 - abierto[1] + abierto[0]) * j / n
                a = 2 * math.pi * t; s, k = math.sin(a), math.cos(a)
                q = u * ru * math.copysign(abs(s) ** sup, s) + f * rv * math.copysign(abs(k) ** sup, k)
                p = c + q
                if desp: p = p + (q.normalized() if q.length > 1e-6 else d) * desp(t % 1, i / (len(an) - 1), p)
                fila.append((bm.verts.new(p), t))
            filas.append(fila)
        per = max(2 * math.pi * (q[1] + q[2]) / 2 for q in an)
        mat = ranura(color, foto); nuevas = []; x0, y0 = self.rnd.random(), self.rnd.random()
        def cara(vs, uvs, fuera):
            f = bm.faces.new(vs); f.normal_update()
            if f.normal.dot(fuera) < 0: f.normal_flip()
            f.smooth = True; f.material_index = mat; m = dict(zip(vs, uvs))
            for l in f.loops: l[self.uv].uv = (x0 + m[l.vert][0] * esc / 2, y0 + m[l.vert][1] * esc / 2); l[self.color] = (*color(l.vert.co, m[l.vert][2], m[l.vert][3]), 1)
            nuevas.append(f)
        for i in range(len(filas) - 1):
            m = len(filas[i])
            for j in range(m if not abierto else m - 1):
                k = (j + 1) % m; A, B, C, D = filas[i][j], filas[i][k], filas[i + 1][k], filas[i + 1][j]
                tb = B[1] if k else (1.0 if not abierto else B[1]); ti, tk = i / (len(an) - 1), (i + 1) / (len(an) - 1)
                cen = (A[0].co + B[0].co + C[0].co + D[0].co) / 4; fuera = cen - (an[i][0] + an[i + 1][0]) / 2
                cara([A[0], B[0], C[0], D[0]], [(A[1] * per, lar[i], A[1], ti), (tb * per, lar[i], tb, ti), (tb * per, lar[i + 1], tb, tk), (A[1] * per, lar[i + 1], A[1], tk)], fuera)
        for lado, fila, otra in ((0, 0, 1), (1, -1, -2)):
            if tapas[lado]:
                c = sum((v.co for v, _ in filas[fila]), V()) / len(filas[fila]); cv = bm.verts.new(c); m = len(filas[fila])
                for j in range(m):
                    A, B = filas[fila][j], filas[fila][(j + 1) % m]
                    cara([A[0], B[0], cv], [(A[1] * per, lar[fila], A[1], lado), (A[1] * per + 0.03, lar[fila], A[1], lado), (A[1] * per, lar[fila] + 0.03, A[1], lado)], an[fila][0] - an[otra][0])
        for v in {v for f in nuevas for v in f.verts}: v.co = M @ v.co
        return nuevas

def liso(c, k=1.0):
    f = lambda co, t, v: tuple(min(1, q * k) for q in c); f.ranura = getattr(c, "ranura", None); return f
def tela_color(p, c, sucio=0.0, borde=0.0):
    """Color con manchas, más oscuro en los pliegues y hacia el ruedo."""
    s = p.rnd.uniform(0, 50)
    def f(co, t, v):
        k = 0.92 + 0.3 * noise.noise(V((co.x * 7 + s, co.y * 7, co.z * 5))) - sucio * max(0, v - 0.55) * 1.2 - (borde if v > 0.97 else 0)
        return tuple(max(0.004, min(1, q * k)) for q in c)
    f.ranura = getattr(c, "ranura", None); return f
def arrugas(s, fuerza, fa=3, fv=7):
    return lambda t, v, co: fuerza * noise.noise(V((math.cos(2 * math.pi * t) * fa * 0.5 + s, math.sin(2 * math.pi * t) * fa * 0.5, v * fv)))

def espejo(p, f):
    for s in (-1, 1): f(s, lambda q, s=s: V((q.x * s, q.y, q.z)))

def piernas(p, r, m):
    g = r["grueso"]
    def una(s, E):
        ca, ro, to, pu = (E(m[k]) for k in ("cadera", "rodilla", "tobillo", "punta")); sem = p.rnd.uniform(0, 99)
        p.tubo([(ca + V((0, 0, 0.04)), 0.074 * g, 0.085 * g), (ca.lerp(ro, 0.25), 0.078 * g, 0.086 * g), (ca.lerp(ro, 0.5), 0.076 * g, 0.082 * g), (ca.lerp(ro, 0.75), 0.066 * g, 0.072 * g), (ro + V((0, 0, 0.02)), 0.061 * g, 0.067 * g),
                (ro + V((0, 0, -0.05)), 0.059 * g, 0.063 * g), (ro.lerp(to, 0.35), 0.062 * g, 0.07 * g)], tela_color(p, r["calza"]), n=10, desp=arrugas(sem, 0.018 * g))
        # bota: caña con vuelta, pie y suela
        a = ro.lerp(to, 0.26); p.tubo([(a + V((0, 0, 0.012)), 0.064 * g, 0.071 * g), (a + V((0, 0, 0.015)), 0.076 * g, 0.083 * g), (a + V((0, 0, -0.05)), 0.075 * g, 0.082 * g), (a + V((0, 0, -0.055)), 0.066 * g, 0.073 * g), (ro.lerp(to, 0.6), 0.058 * g, 0.066 * g), (ro.lerp(to, 0.85), 0.048 * g, 0.054 * g), (to + V((0, 0, -0.02)), 0.048 * g, 0.06 * g), (to + V((0, 0, -0.065)), 0.047 * g, 0.066 * g)],
               tela_color(p, CUERO), n=10, desp=arrugas(sem + 5, 0.008))
        d = V((pu.x - to.x, pu.y - to.y, 0)); e = d.normalized()
        pie = lambda q, z: V((to.x, to.y, z)) + e * q
        an = 0.9 + 0.1 * g
        p.tubo([(pie(-0.062, 0.05), 0.02 * an, 0.028, e), (pie(-0.045, 0.052), 0.038 * an, 0.046, e), (pie(0.02, 0.06), 0.043 * an, 0.056, e), (pie(0.09, 0.052), 0.047 * an, 0.046, e), (pie(0.15, 0.042), 0.05 * an, 0.036, e), (pie(0.195, 0.036), 0.041 * an, 0.029, e), (pie(0.222, 0.033), 0.02 * an, 0.018, e)],
               tela_color(p, CUERO, 0), n=10, tapas=(True, True), sup=0.85)
        p.tubo([(pie(-0.068, 0.012), 0.03 * an, 0.012, e), (pie(-0.04, 0.012), 0.044 * an, 0.013, e), (pie(0.09, 0.012), 0.052 * an, 0.013, e), (pie(0.16, 0.012), 0.054 * an, 0.013, e), (pie(0.215, 0.014), 0.036 * an, 0.012, e), (pie(0.232, 0.016), 0.015 * an, 0.009, e)], liso(OSCURO, 0.6), n=8, tapas=(True, True), sup=0.6)
        for z in (0.62, 0.86):                        # correas de la bota
            c = ro.lerp(to, z); k = 0.061 if z < 0.7 else 0.053; p.tubo([(c + V((0, 0, 0.012)), k * g, (k + 0.006) * g), (c + V((0, 0, 0.01)), (k + 0.005) * g, (k + 0.012) * g), (c - V((0, 0, 0.01)), (k + 0.004) * g, (k + 0.011) * g), (c - V((0, 0, 0.012)), (k - 0.002) * g, (k + 0.005) * g)], liso(CUERO2), n=10)
    espejo(p, una)

def brazos(p, r, m, manga, hasta=1.0, brazal=True):
    """`hasta`: 1 manga larga, 0.5 hasta el codo."""
    g = r["grueso"]
    def uno(s, E):
        ho, co, mu, ma = (E(m[k]) for k in ("hombro", "codo", "muñeca", "mano")); sem = p.rnd.uniform(0, 99)
        piel = tela_color(p, r["piel"])
        inicio = ho + V((-0.045 * s, 0, 0.004))
        p.tubo([(ho.lerp(co, 0.35), 0.047 * g, 0.05 * g), (ho.lerp(co, 0.7), 0.044 * g, 0.047 * g), (co, 0.039 * g, 0.041 * g), (co.lerp(mu, 0.25), 0.043 * g, 0.043 * g), (co.lerp(mu, 0.6), 0.036 * g, 0.037 * g), (mu, 0.026 * g, 0.03 * g)], piel, n=10, esc=0.6)
        largo = [(inicio, 0.056 * g, 0.068 * g), (ho + V((0.012 * s, 0, -0.014)), 0.061 * g, 0.07 * g), (ho.lerp(co, 0.25), 0.064 * g, 0.068 * g), (ho.lerp(co, 0.5), 0.06 * g, 0.062 * g)]
        if hasta > 0.6: largo += [(ho.lerp(co, 0.8), 0.053 * g, 0.056 * g), (co, 0.05 * g, 0.053 * g), (co.lerp(mu, 0.2), 0.052 * g, 0.053 * g), (co.lerp(mu, 0.5), 0.047 * g, 0.048 * g)]
        else: largo += [(ho.lerp(co, 0.62), 0.062 * g, 0.064 * g)]
        p.tubo(largo, tela_color(p, manga, 0, 0.25), n=10, tapas=(True, False), desp=arrugas(sem, 0.014 * g))
        if brazal:
            p.tubo([(co.lerp(mu, 0.36), 0.046 * g, 0.046 * g), (co.lerp(mu, 0.37), 0.052 * g, 0.052 * g), (co.lerp(mu, 0.65), 0.044 * g, 0.045 * g), (co.lerp(mu, 0.95), 0.036 * g, 0.039 * g), (co.lerp(mu, 0.97), 0.028 * g, 0.032 * g)], tela_color(p, CUERO), n=10)
            for q in (0.48, 0.8): c = co.lerp(mu, q); k = 0.052 - 0.014 * (q - 0.4); p.tubo([(c.lerp(mu, -0.04), k * g, k * g), (c, (k + 0.003) * g, (k + 0.003) * g), (c.lerp(mu, 0.07), (k - 0.002) * g, (k - 0.002) * g)], liso(CUERO2), n=8)
        # mano: palma, dedos recogidos y pulgar
        h = 0.92 + 0.12 * g; d = (ma - mu).normalized()
        p.tubo([(mu - d * 0.01, 0.022 * h, 0.028 * h), (mu + d * 0.03, 0.021 * h, 0.038 * h), (mu + d * 0.075, 0.021 * h, 0.044 * h), (mu + d * 0.1, 0.018 * h, 0.042 * h)], piel, n=8, esc=0.6, tapas=(False, True), sup=0.85)
        for i in range(4):
            b = mu + d * (0.094 + 0.004 * (i in (1, 2))) * h + V((0, (-0.031 + i * 0.0205) * h, 0)); q = b + d * 0.042 * h + V((-0.008 * s, 0, 0)); w = q + V((-0.026 * s, 0.003, -0.022)) * h
            p.tubo([(b, 0.0105 * h, 0.0105 * h), (q, 0.0098 * h, 0.0098 * h), (w, 0.007 * h, 0.007 * h)], piel, n=5, esc=0.6, tapas=(False, True))
        b = mu + d * 0.028 * h + V((-0.004 * s, -0.028 * h, 0)); q = b + V((-0.008 * s, -0.026, -0.03)) * h; w = q + V((-0.008 * s, -0.004, -0.033)) * h
        p.tubo([(b, 0.015 * h, 0.015 * h), (q, 0.0125 * h, 0.0125 * h), (w, 0.008 * h, 0.008 * h)], piel, n=6, esc=0.6, tapas=(False, True))
    espejo(p, uno)

def torso(p, r, color, largo=0.72, vuelo=1.0):
    a, h = r["ancho"], r["hombros"]; q = (a + 1) / 2
    an = [(1.475, 0.07, 0.066), (1.462, 0.105 * h, 0.078 * q), (1.435, 0.155 * h, 0.092 * q), (1.39, 0.18 * h, 0.108 * q), (1.31, 0.18 * h, 0.122 * q), (1.22, 0.166 * (a + h) / 2, 0.118 * q), (1.12, 0.15 * a, 0.108 * a), (1.05, 0.148 * a, 0.108 * a), (1.0, 0.16 * a, 0.12 * a), (0.92, 0.196 * a, 0.15 * a)]
    z = 0.92
    while z - 0.07 > largo: z -= 0.07; k = (0.92 - z) / 0.2; an.append((z, (0.205 + 0.022 * k * vuelo) * a, (0.156 + 0.026 * k * vuelo) * a))
    an.append((largo, (0.208 + 0.03 * vuelo) * a, (0.16 + 0.034 * vuelo) * a))
    s = p.rnd.uniform(0, 99); base = arrugas(s, 0.012, 3, 9)
    def desp(t, v, co):
        falda = max(0, 1.0 - co.z) / 0.3; return base(t, v, co) + falda * 0.017 * math.sin(2 * math.pi * t * 7 + s)
    p.tubo([((0, 0.004, z), x, y) for z, x, y in an], tela_color(p, color, 0.35, 0.3), n=20, desp=desp)
    p.tubo([((0, 0.004, largo + 0.03), (0.18 + 0.03 * vuelo) * a, (0.135 + 0.034 * vuelo) * a), ((0, 0.004, 0.9), 0.12 * a, 0.09 * a)], liso(color, 0.12), n=14, tapas=(False, True))
    # cinturón con hebilla
    k = 0.155 * a, 0.114 * a
    p.tubo([((0, 0.004, 1.072), k[0], k[1]), ((0, 0.004, 1.07), k[0] + 0.011, k[1] + 0.011), ((0, 0.004, 1.03), k[0] + 0.014, k[1] + 0.014), ((0, 0.004, 1.026), k[0] + 0.002, k[1] + 0.002)], tela_color(p, CUERO), n=20)
    p.bloque((0.0, -k[1] - 0.012, 1.049), (0.05, 0.012, 0.046), foto="cal", canto=0.004, torcido=0, roto=0); pinta(p, (0.5, 0.36, 0.14))

def cabeza(p, r, vello=False):
    """Cabeza de 16 por 13: la cara sale de empujar la malla."""
    g = (r["ancho"] + 2) / 3
    p.tubo([((0, 0.018, 1.44), 0.056 * g, 0.058 * g), ((0, 0.012, 1.49), 0.052 * g, 0.054 * g), ((0, 0.006, 1.55), 0.051 * g, 0.056 * g)], tela_color(p, r["piel"]), n=12, esc=0.5)
    perfil = [(1.512, 0.018, 0.02, -0.045), (1.52, 0.037, 0.045, -0.032), (1.54, 0.054, 0.07, -0.014), (1.565, 0.063, 0.083, -0.004), (1.59, 0.068, 0.09, 0.0), (1.612, 0.071, 0.094, 0.003), (1.632, 0.073, 0.097, 0.005),
              (1.652, 0.074, 0.099, 0.006), (1.675, 0.076, 0.101, 0.007), (1.7, 0.076, 0.1, 0.008), (1.725, 0.07, 0.093, 0.01), (1.748, 0.055, 0.074, 0.011), (1.763, 0.032, 0.043, 0.012), (1.768, 0.008, 0.01, 0.012)]
    def desp(t, v, co):
        x = abs(co.x); f = 1 if co.y < 0 else 0; z = co.z
        G = lambda c, w, q: math.exp(-((q - c) / w) ** 2)
        e = 0.004 * G(0, 0.014, x) * G(1.63, 0.02, z)      # nariz
        e -= 0.013 * G(0.031, 0.016, x) * G(1.648, 0.011, z)                                             # cuencas
        e += 0.005 * G(0.03, 0.026, x) * G(1.672, 0.009, z) + 0.004 * G(0.045, 0.016, x) * G(1.612, 0.014, z)     # cejas y pómulos
        e += 0.005 * G(0, 0.02, x) * G(1.575, 0.008, z) - 0.004 * G(0, 0.022, x) * G(1.589, 0.005, z) + 0.005 * G(0, 0.018, x) * G(1.53, 0.012, z)      # boca y mentón
        return e * f
    piel = r["piel"]
    def col(co, t, v):
        x, z = abs(co.x), co.z; k = 1.0; c = piel
        if co.y < -0.03:
            k -= 0.35 * math.exp(-((x - 0.031) / 0.017) ** 2 - ((z - 1.65) / 0.01) ** 2)
            if x < 0.028 and abs(z - 1.584) < 0.012: c = (piel[0] * 0.8, piel[1] * 0.55, piel[2] * 0.55)
        if z < 1.535: k *= 0.8
        return tuple(q * k for q in c)
    col.ranura = "piel"
    p.tubo([((0, y, z), x * g, w) for z, x, w, y in perfil], col, n=24, esc=0.4, tapas=(True, True), desp=desp, sup=0.92)
    n = r.get("nariz", 1.0)                           # nariz: puente, punta y aletas
    p.tubo([((0, -0.092, 1.664), 0.005, 0.004), ((0, -0.0985, 1.648), 0.0062 * n, 0.007), ((0, -0.104, 1.63), 0.008 * n, 0.0095), ((0, -0.1085, 1.616), 0.0115 * n, 0.0115), ((0, -0.105, 1.6075), 0.0135 * n, 0.01), ((0, -0.099, 1.603), 0.008 * n, 0.006)], col, n=10, esc=0.4, tapas=(True, True))
    labio = tuple(q * k for q, k in zip(piel, (0.72, 0.5, 0.5)))
    boca = liso(labio); boca.ranura = "piel"
    for z, w, e in ((1.5875, 0.023, 0.0032), (1.5815, 0.019, 0.0042)):
        p.tubo([((-w * g, -0.0885, z - 0.001), 0.001, 0.001), ((-w * 0.5 * g, -0.0965, z + 0.0005), e, e), ((0, -0.0985, z), e, e), ((w * 0.5 * g, -0.0965, z + 0.0005), e, e), ((w * g, -0.0885, z - 0.001), 0.001, 0.001)], boca, n=6)
    for s in (-1, 1):                                 # ojos, cejas y orejas
        o = V((0.031 * s * g, -0.0825, 1.6485))
        for w, h, c, y in ((0.0135, 0.0062, (0.75, 0.72, 0.66), 0), (0.0062, 0.0062, (0.03, 0.02, 0.015), -0.0012)):
            p.cara([tuple(o + V((w * math.cos(a), y + 0.25 * abs(w * math.cos(a)) * (1 if y == 0 else 0), h * math.sin(a)))) for a in [i * math.pi / 4 for i in range(8)]], "cal", c)
        p.tubo([((0.016 * s * g, -0.0955, 1.6695), 0.003, 0.0035), ((0.033 * s * g, -0.0945, 1.6725), 0.0028, 0.0035), ((0.05 * s * g, -0.079, 1.6655), 0.002, 0.0025)], liso((0.035, 0.022, 0.015)), n=5, tapas=(True, True))
        p.tubo([((0.069 * s * g, 0.012, 1.604), 0.008, 0.009), ((0.076 * s * g, 0.014, 1.622), 0.008, 0.014), ((0.079 * s * g, 0.018, 1.645), 0.008, 0.018), ((0.076 * s * g, 0.02, 1.66), 0.006, 0.011)], liso(piel, 0.9), n=7, tapas=(True, True))

def pelo(p, r, largo=0.0, volumen=0.012):
    """Casquete con nacimiento irregular. `largo`: cuánto baja por la nuca."""
    g = (r["ancho"] + 2) / 3; s = p.rnd.uniform(0, 99)
    def z0(t):
        a = abs((t + 0.5) % 1 - 0.5) * 2               # 0 al frente, 1 atrás
        return 1.706 - 0.05 * suave(0.22, 0.4, a) - (0.075 + largo) * suave(0.5, 0.72, a)
    bm = p.bm; n, m = 24, 7; filas = []
    for i in range(m + 1):
        fila = []
        for j in range(n):
            t = j / n; a = 2 * math.pi * t; z = z0(t); k = i / m; ang = k * math.pi / 2
            base = min(1.0, 0.98 + 0.02 * k); zz = z + (1.774 + volumen * 0.8 - z) * math.sin(ang) ** 0.9
            rad = 1.0 if zz < 1.69 else math.sqrt(max(0.0, 1 - ((zz - 1.69) / (1.776 + volumen * 0.8 - 1.69)) ** 2))
            e = volumen * (0.25 if i == 0 else 1) + 0.006 * noise.noise(V((math.sin(a) * 4 + s, math.cos(a) * 4, zz * 30)))
            if i == m: rad, e = 0.01, 0      # coronilla cerrada
            cuello = 1 - 0.28 * suave(1.6, 1.52, zz)
            fila.append(bm.verts.new((math.sin(a) * (0.077 * g * rad * cuello + e), 0.008 - math.cos(a) * (0.1 * rad * cuello + e), zz)))
        filas.append(fila)
    for i in range(m):
        for j in range(n):
            k = (j + 1) % n
            try: f = bm.faces.new([filas[i][j], filas[i][k], filas[i + 1][k], filas[i + 1][j]])
            except ValueError: continue
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - V((0, 0.008, 1.64))) < 0: f.normal_flip()
            f.smooth = True; f.material_index = ranura(r["pelo"], "paja")
            for l in f.loops:
                q = l.vert.co; w = math.atan2(q.x, -q.y); l[p.uv].uv = (w * 0.12, 0.3 + q.z * 0.5); kk = 1.3 + 0.8 * noise.noise(V((w * 9, q.z * 12, s))); l[p.color] = (*[c * kk * 2.0 for c in r["pelo"]], 1)

def bolsa(p, c, t, giro=0.0, color=CUERO):
    p.bloque(c, t, giro=(0, 0, giro), foto="cal", canto=0.014, torcido=0.004, roto=0); pinta(p, color)
    d = Matrix.Rotation(giro, 3, "Z") @ V((0, -t[1] / 2 - 0.004, t[2] * 0.2))
    p.bloque(V(c) + d, (t[0] * 1.04, 0.012, t[2] * 0.62), giro=(0, 0, giro), foto="cal", canto=0.005, torcido=0.003, roto=0); pinta(p, tuple(k * 0.7 for k in color))

def correa(p, puntos, ancho=0.02, color=CUERO2):
    p.tubo([(q, ancho, 0.006) if len(q) == 3 else q for q in puntos], liso(color), n=6, tapas=(True, True))

def bandolera(p, r, s=1, alto=0.0, color=CUERO2):
    """Correa cruzada que rodea el torso, de un hombro a la cadera contraria."""
    a, h = r["ancho"], r["hombros"]; q = (a + 1) / 2; pts = []
    for i in range(17):
        w = 2 * math.pi * i / 16; x = math.cos(w); z = 1.25 + alto + 0.185 * x; y = -math.sin(w)
        rx = (0.1 * h if x > 0 else 0.168 * a); pts.append((V((s * x * (rx + 0.012), y * (0.125 * q + 0.012) + 0.004, z + (0.02 if x > 0.8 else 0)))))
    bm = p.bm; filas = []
    for i, c in enumerate(pts[:-1]):
        d = (pts[(i + 1) % 16] - pts[i - 1 if i else 15]).normalized(); f = V((c.x, c.y, 0)).normalized(); l = d.cross(f).normalized() * 0.02; filas.append([bm.verts.new(c + l), bm.verts.new(c - l), bm.verts.new(c - l + f * 0.008), bm.verts.new(c + l + f * 0.008)])
    for i in range(16):
        A, B = filas[i], filas[(i + 1) % 16]; cen = sum((v.co for v in A + B), V()) / 8
        for j in range(4):
            k = (j + 1) % 4; g = bm.faces.new([A[j], A[k], B[k], B[j]]); g.normal_update()
            if g.normal.dot(g.calc_center_median() - cen) < 0: g.normal_flip()
            g.material_index = list(FOTOS).index("cal"); g.smooth = False
            for lo in g.loops: lo[p.uv].uv = (i / 16 + lo.vert.co.z, lo.vert.co.x); lo[p.color] = (*color, 1)

def pañuelo(p, r, color, caida=True, z=1.47):
    s = p.rnd.uniform(0, 99); q = (r["ancho"] + 1) / 2
    for k, (dz, ru, w) in enumerate(((0.0, 0.088, 0.034), (0.032, 0.076, 0.028))):
        an = []
        for i in range(17):
            a = 2 * math.pi * i / 16; an.append(V((math.sin(a) * ru * q, 0.004 - math.cos(a) * (ru + 0.006) * q - 0.008, z + dz - 0.022 * math.cos(a) + 0.006 * math.sin(3 * a + k))))
        bm = p.bm; filas = []
        for i in range(16):
            c = an[i]; f = V((c.x, c.y, 0)).normalized()
            filas.append([bm.verts.new(c + f * math.cos(b) * w * (1 + 0.25 * noise.noise(V((i * 0.9, b, s + k)))) * 0.8 + V((0, 0, math.sin(b) * w))) for b in [2 * math.pi * j / 8 for j in range(8)]])
        col = tela_color(p, color)
        for i in range(16):
            for j in range(8):
                A = [filas[i][j], filas[(i + 1) % 16][j], filas[(i + 1) % 16][(j + 1) % 8], filas[i][(j + 1) % 8]]; g = bm.faces.new(A); g.normal_update()
                if g.normal.dot(g.calc_center_median() - (an[i] + an[i + 1]) / 2) < 0: g.normal_flip()
                g.smooth = True; g.material_index = ranura(color, "cal")
                for lo, uv in zip(g.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lo[p.uv].uv = ((i + uv[0]) * 0.06, (j + uv[1]) * 0.05); lo[p.color] = (*col(lo.vert.co, 0, 0), 1)
    if caida:                                         # puntas que cuelgan por la espalda
        for x, l in ((0.035, 0.42), (-0.03, 0.33)):
            y = 0.125 * q; pun = [(V((x, 0.085, z)), 0.03, 0.013), (V((x * 1.3, y + 0.022, z - 0.07)), 0.04, 0.01), (V((x * 1.5, y + 0.035, z - 0.2)), 0.043, 0.008), (V((x * 2.0, y + 0.03, z - l + 0.06)), 0.045, 0.007), (V((x * 2.2, y + 0.04, z - l)), 0.04, 0.005)]
            p.tubo(pun, tela_color(p, color, 0.2), n=8, tapas=(True, True), desp=arrugas(s + x, 0.01, 4, 6))

def rapido(p, r):
    m = medidas(r); c = r["tinte"]
    piernas(p, r, m); p.parte("pierna"); brazos(p, r, m, LINO, 0.5); p.parte("brazo"); torso(p, r, c, 0.8, 0.6); p.parte("torso"); cabeza(p, r); p.parte("cabeza"); pelo(p, r, 0.0, 0.014); p.parte("pelo"); pañuelo(p, r, c); p.parte("espalda")
    g = (r["ancho"] + 2) / 3                           # vincha del color
    p.tubo([((0, 0.008, 1.712), 0.086 * g, 0.113), ((0, 0.008, 1.71), 0.09 * g, 0.117), ((0, 0.008, 1.688), 0.092 * g, 0.12), ((0, 0.008, 1.684), 0.086 * g, 0.113)], tela_color(p, c), n=20)
    for x in (0.02, -0.018): p.tubo([(V((x * 0.5, 0.12, 1.7)), 0.012, 0.008), (V((x, 0.142, 1.66)), 0.017, 0.005), (V((x * 1.8, 0.15, 1.58)), 0.016, 0.004)], tela_color(p, c), n=6, tapas=(True, True))
    p.parte("pelo"); bandolera(p, r, -1); p.parte("torso"); bolsa(p, (0.155, 0.075, 0.99), (0.11, 0.065, 0.12), 2.1); bolsa(p, (-0.15, -0.06, 1.0), (0.07, 0.05, 0.085), -1.0)
    for i in range(3):                                # cuerda enrollada en la cadera
        a = [V((-0.162 - 0.012 * i, 0.06 + 0.062 * math.cos(2 * math.pi * j / 12), 0.93 + 0.085 * math.sin(2 * math.pi * j / 12))) for j in range(13)]
        p.tubo([(q, 0.009, 0.009) for q in a], liso((0.85, 0.66, 0.4)), foto="paja", n=5, esc=2)
    p.parte("cadera")

def fuerte(p, r):
    m = medidas(r); c = r["tinte"]; a, h = r["ancho"], r["hombros"]; q = (a + 1) / 2
    piernas(p, r, m); p.parte("pierna"); brazos(p, r, m, c, 1.0); p.parte("brazo"); torso(p, r, c, 0.74, 0.8); p.parte("torso"); cabeza(p, r); p.parte("cabeza"); pelo(p, r, -0.02, 0.008); p.parte("pelo"); pañuelo(p, r, c, False, 1.455); p.parte("espalda")
    s = p.rnd.uniform(0, 99)                          # chaleco de cuero abierto al frente
    p.tubo([((0, 0.004, z), x, y) for z, x, y in ((1.46, 0.12 * h, 0.092 * q), (1.437, 0.168 * h, 0.106 * q), (1.39, 0.19 * h, 0.122 * q), (1.31, 0.19 * h, 0.136 * q), (1.22, 0.177 * (a + h) / 2, 0.132 * q), (1.12, 0.164 * a, 0.124 * a), (1.03, 0.17 * a, 0.13 * a), (0.95, 0.2 * a, 0.16 * a))],
           tela_color(p, CUERO, 0.2, 0.3), n=20, abierto=(-0.09, 0.09), desp=arrugas(s, 0.008))
    bandolera(p, r, 1, 0.0); p.parte("torso")
    y0 = 0.135 * q + 0.045                            # armazón de carga: largueros, travesaños y fardo
    for x in (-0.16, 0.16): p.viga((x, y0 + 0.02, 0.86), (x * 0.92, y0 + 0.035, 1.66), 0.034, tono=1)
    for z in (0.95, 1.18, 1.42, 1.6): p.viga((-0.19, y0 + 0.025, z), (0.19, y0 + 0.03, z), 0.026, tono=0.9)
    p.viga((-0.17, y0 + 0.02, 0.89), (-0.17, y0 + 0.23, 0.89), 0.03); p.viga((0.17, y0 + 0.02, 0.89), (0.17, y0 + 0.23, 0.89), 0.03); p.viga((-0.19, y0 + 0.22, 0.9), (0.19, y0 + 0.22, 0.9), 0.03)
    p.tubo([(V((-0.2, y0 + 0.14, 1.44)), 0.06, 0.06), (V((-0.19, y0 + 0.14, 1.44)), 0.085, 0.085), (V((0, y0 + 0.14, 1.445)), 0.092, 0.09), (V((0.19, y0 + 0.14, 1.44)), 0.085, 0.085), (V((0.2, y0 + 0.14, 1.44)), 0.06, 0.06)], tela_color(p, LINO), n=12, tapas=(True, True), desp=arrugas(s, 0.012))
    for x in (-0.11, 0.11): p.tubo([(V((x - 0.014, y0 + 0.14, 1.442)), 0.093, 0.093), (V((x + 0.014, y0 + 0.14, 1.442)), 0.093, 0.093)], liso(CUERO2), n=12)
    p.bloque((0, y0 + 0.135, 1.13), (0.31, 0.19, 0.42), foto="cal", canto=0.05, torcido=0.012, roto=0); pinta(p, (0.36, 0.27, 0.17))
    for x in (-0.09, 0.09): p.bloque((x, y0 + 0.14, 1.13), (0.026, 0.2, 0.43), foto="cal", canto=0.012, torcido=0, roto=0); pinta(p, CUERO2)
    p.parte("espalda")
    for x in (-0.1, 0.1):                             # tirantes
        p.tubo([(V((x, y0 + 0.01, 1.42)), 0.02, 0.007), (V((x * 1.05, 0.09 * q, 1.478)), 0.021, 0.007), (V((x * 1.1, 0.0, 1.489)), 0.021, 0.007), (V((x * 1.15, -0.095 * q, 1.45)), 0.021, 0.007), (V((x * 1.2, -0.138 * q, 1.37)), 0.021, 0.007), (V((x * 1.35, -0.142 * q, 1.24)), 0.021, 0.007), (V((x * 1.75, -0.07, 1.14)), 0.02, 0.007)], liso(CUERO2), n=6, tapas=(True, True))
    p.parte("torso"); bolsa(p, (0.185, -0.07, 0.985), (0.09, 0.06, 0.1), 1.0); p.parte("cadera")

def ojo(p, r):
    m = medidas(r); c = r["tinte"]; h = r["hombros"]
    piernas(p, r, m); p.parte("pierna"); brazos(p, r, m, LINO, 1.0); p.parte("brazo"); torso(p, r, c.por(0.75), 0.7, 1.0); p.parte("torso"); cabeza(p, r); p.parte("cabeza"); pelo(p, r, 0.0, 0.006); p.parte("pelo")
    s = p.rnd.uniform(0, 99); col = tela_color(p, c, 0.25, 0.25)
    pliegue = lambda t, v, co: 0.016 * v * math.sin(2 * math.pi * t * 9 + s) + arrugas(s, 0.012)(t, v, co)      # capa corta, abierta al frente
    capa = ((1.485, 0.088, 0.09, 0.012), (1.474, 0.16 * h, 0.105, 0.012), (1.458, 0.25 * h, 0.125, 0.014), (1.4, 0.295 * h, 0.15, 0.018), (1.3, 0.318 * h, 0.172, 0.024), (1.2, 0.342 * h, 0.19, 0.03), (1.1, 0.36 * h, 0.204, 0.036), (1.02, 0.37 * h, 0.212, 0.04))
    p.tubo([((0, y, z), a, b) for z, a, b, y in capa], col, n=26, abierto=(-0.11, 0.11), desp=pliegue)
    p.tubo([((0, y, z + 0.002), a - 0.012, b - 0.012) for z, a, b, y in capa[2:]], liso(c, 0.2), n=26, abierto=(-0.11, 0.11), desp=lambda t, v, co: pliegue(t, 0.25 + 0.75 * v, co))
    dentro = list(p.bm.faces)[-26 * 5:]
    for f in dentro: f.normal_flip()
    p.parte("capa")
    # capucha puesta: se abre al frente y cae en punta atrás
    cap = lambda k: [(V((0, 0.0, 1.475)), 0.098 - k, 0.102 - k), (V((0, 0.006, 1.52)), 0.1 - k, 0.106 - k), (V((0, 0.012, 1.58)), 0.104 - k, 0.116 - k), (V((0, 0.018, 1.65)), 0.106 - k, 0.126 - k), (V((0, 0.024, 1.71)), 0.1 - k, 0.126 - k), (V((0, 0.034, 1.765)), 0.084 - k, 0.112 - k), (V((0, 0.046, 1.796)), 0.048 - k, 0.076 - k), (V((0, 0.062, 1.812)), 0.02, 0.034)]
    ab = (-0.145, 0.145); arr = arrugas(s + 9, 0.009)
    p.tubo(cap(0), col, n=22, abierto=ab, desp=arr, tapas=(False, True)); p.tubo(cap(0.009), liso(c, 0.22), n=22, abierto=ab, desp=arr)
    for f in list(p.bm.faces)[-22 * 7:]: f.normal_flip()
    borde = []                                        # vuelta del borde, une las dos telas
    for k in range(13):
        t = k / 12; a = math.pi * t; borde.append((V((math.cos(a) * 0.083, -0.058 - 0.012 * math.sin(a) + (0.03 if t in (0, 1) else 0), 1.5 + 0.272 * math.sin(a) ** 0.75)), 0.011, 0.011))
    p.tubo(borde, col, n=6, tapas=(True, True))
    p.parte("cabeza")
    p.tubo([(V((0, -0.112, 1.474)), 0.004, 0.004), (V((0, -0.114, 1.474)), 0.022, 0.022), (V((0, -0.122, 1.474)), 0.019, 0.019)], liso((0.75, 0.5, 0.16)), n=10, tapas=(True, True))          # broche
    p.parte("espalda")                                # catalejo en el cinturón y morral
    e = V((0.15, -0.35, -1)).normalized(); o = V((-0.165, -0.085, 1.06))
    p.tubo([(o, 0.02, 0.02), (o + e * 0.004, 0.027, 0.027), (o + e * 0.03, 0.027, 0.027), (o + e * 0.034, 0.022, 0.022), (o + e * 0.12, 0.022, 0.022), (o + e * 0.124, 0.026, 0.026), (o + e * 0.21, 0.026, 0.026), (o + e * 0.214, 0.031, 0.031), (o + e * 0.24, 0.031, 0.031)],
           lambda co, t, v: (0.7, 0.45, 0.14) if v < 0.3 or v > 0.8 else CUERO, n=10, tapas=(True, True))
    bolsa(p, (0.205, 0.03, 0.9), (0.2, 0.08, 0.18), math.pi / 2, (0.3, 0.2, 0.12)); p.parte("cadera"); p.tubo([(V((0.2, -0.03, 0.98)), 0.016, 0.006), (V((0.17, -0.1, 1.1)), 0.016, 0.006), (V((0.1, -0.125, 1.22)), 0.016, 0.006)], liso(CUERO2), n=6, tapas=(True, True)); p.parte("torso")

def canasta(p):
    """Lo que trae del laberinto. Va en su propio hueso, `carga`: con escala 0 no se ve."""
    o = V((0, -0.37, 1.04))
    p.tubo([(o, 0.14, 0.12), (o + V((0, 0, 0.02)), 0.155, 0.132), (o + V((0, 0, 0.12)), 0.185, 0.155), (o + V((0, 0, 0.2)), 0.2, 0.165), (o + V((0, 0, 0.215)), 0.213, 0.178), (o + V((0, 0, 0.235)), 0.208, 0.172), (o + V((0, 0, 0.23)), 0.18, 0.148), (o + V((0, 0, 0.16)), 0.16, 0.13)],
           liso((0.9, 0.7, 0.45)), foto="paja", n=14, esc=2.4, tapas=(True, False))
    for x, y, z, d in ((-0.09, -0.02, 0.2, 0.13), (0.07, -0.05, 0.21, 0.14), (0.02, 0.06, 0.21, 0.13), (-0.02, -0.02, 0.28, 0.12), (0.11, 0.05, 0.2, 0.1)):
        p.bloque(o + V((x, y, z)), (d, d * 0.85, d * 0.75), giro=(p.rnd.random(), p.rnd.random(), p.rnd.random() * 3), foto="cal", canto=0.02, torcido=0.015, roto=0); pinta(p, (0.33, 0.31, 0.27))
    p.parte("carga")

# ---------- esqueleto ----------
# Nombres del maniquí de Unreal, para poder usar allí sus animaciones. `_l` es la izquierda del personaje: +x.
PARTES = ["pierna", "brazo", "torso", "cabeza", "pelo", "espalda", "cadera", "capa", "carga"]
def huesos(r):
    m = medidas(r)
    h = {"pelvis": (None, V((0, 0, 0.96)), V((0, 0, 1.06))), "spine_01": ("pelvis", V((0, 0, 1.06)), V((0, 0, 1.24))), "spine_03": ("spine_01", V((0, 0, 1.24)), V((0, 0, 1.49))),
         "head": ("spine_03", V((0, 0.01, 1.51)), V((0, 0.01, 1.77))), "carga": ("spine_01", V((0, -0.37, 1.04)), V((0, -0.37, 1.2)))}
    for s, l in ((1, "_l"), (-1, "_r")):
        E = lambda n: V((m[n].x * s, m[n].y, m[n].z))
        for n, padre, a, b in (("thigh", "pelvis", "cadera", "rodilla"), ("calf", "thigh" + l, "rodilla", "tobillo"), ("foot", "calf" + l, "tobillo", "punta"), ("upperarm", "spine_03", "hombro", "codo"), ("lowerarm", "upperarm" + l, "codo", "muñeca"), ("hand", "lowerarm" + l, "muñeca", "mano")):
            h[n + l] = (padre, E(a), E(b))
    return h

def peso(parte, q, m):
    """Cuánto sigue un punto del cuerpo en reposo a cada hueso."""
    x, z = q.x, q.z; l = "_l" if x > 0 else "_r"; ax = abs(x); S = suave
    if parte == "pierna":
        a, b, c = S(0.89, 1.0, z), S(0.565, 0.435, z), S(0.135, 0.075, z); return {"pelvis": a, "thigh" + l: (1 - a) * (1 - b), "calf" + l: b * (1 - c), "foot" + l: b * c}
    if parte == "brazo":
        a = 0.75 * S(m["hombro"].x + 0.03, m["hombro"].x - 0.05, ax); b, c = S(m["codo"].z + 0.045, m["codo"].z - 0.045, z), S(m["muñeca"].z + 0.025, m["muñeca"].z - 0.02, z)
        return {"spine_03": a * (1 - b), "upperarm" + l: (1 - a) * (1 - b), "lowerarm" + l: b * (1 - c), "hand" + l: b * c}
    if parte == "torso":
        a, b, f, i = S(1.12, 1.0, z), S(1.12, 1.3, z), 0.85 * S(0.98, 0.76, z), S(-0.08, 0.08, x)
        return {"spine_03": b, "spine_01": max(0, 1 - a - b), "pelvis": a * (1 - f), "thigh_l": a * f * i, "thigh_r": a * f * (1 - i)}
    if parte == "cabeza": a = S(1.49, 1.57, z); return {"head": a, "spine_03": 1 - a}
    if parte == "capa": a = 0.6 * S(0.12, 0.27, ax) * S(1.47, 1.3, z); return {"spine_03": 1 - a, "upperarm" + l: a}
    return {{"pelo": "head", "espalda": "spine_03", "cadera": "pelvis", "carga": "carga"}[parte]: 1.0}

def armar(nombre, o, pesos, r):
    k = r["alto"]; d = bpy.data.armatures.new("Esqueleto-" + nombre); a = bpy.data.objects.new("Esqueleto-" + nombre, d); bpy.context.scene.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode="EDIT")
    for n, (padre, ini, fin) in huesos(r).items():
        b = d.edit_bones.new(n); b.head, b.tail = ini * k, fin * k
        if padre: b.parent = d.edit_bones[padre]
    bpy.ops.object.mode_set(mode="OBJECT")
    grupos = {n: o.vertex_groups.new(name=n) for n in huesos(r)}
    for i, w in enumerate(pesos):
        tot = sum(w.values())
        for n, q in w.items():
            if q / tot > 0.01: grupos[n].add([i], q / tot, "REPLACE")
    o.parent = a; mod = o.modifiers.new("esqueleto", "ARMATURE"); mod.object = a
    for b in a.pose.bones: b.rotation_mode = "QUATERNION"
    return a

# ---------- movimientos ----------
# Cada uno es una función del tiempo (0 a 1) que da grados por hueso: brazos y piernas (adelante, afuera, giro); tronco y cabeza (inclina, ladea, gira).
# La altura no se escribe: la pelvis baja hasta que el punto más bajo del cuerpo toca el suelo. Así ningún pie flota ni se hunde.
sen, cos, PI2 = math.sin, math.cos, 2 * math.pi
def ciclo(t, f):
    """Junta las dos piernas y los dos brazos: la derecha hace lo mismo medio paso después."""
    d = {}
    for l, fase in (("_l", 0), ("_r", 0.5)):
        for n, v in f(PI2 * (t + fase), 1 if l == "_l" else -1).items(): d[n + l] = v
    return d
def quieto(t, r):
    w = PI2 * t; a = r["brazo"]; b = sen(2 * w)
    d = ciclo(0, lambda f, s: {"thigh": (1, 1, 4), "calf": (-3, 0, 0), "foot": (0, 0, 0), "upperarm": (2 + b * 0.8, a, 0), "lowerarm": (13 + b, 0, 0), "hand": (4, 0, 0)})
    return {**d, "spine_01": (0.6 * b, 1.2 * sen(w), 1.5 * sen(w)), "spine_03": (1.5 * b, -1.2 * sen(w), 0), "head": (-1.5 * b + 1, 0, 9 * sen(w))}, 0
def caminar(t, r):
    w = PI2 * t; a = r["brazo"]
    d = ciclo(t, lambda f, s: {"thigh": (5 + 23 * sen(f), 0, 2), "calf": (-(7 + 52 * max(0, cos(f - 0.1)) ** 1.6 + 6 * max(0, -cos(f))), 0, 0), "foot": (4 + 10 * max(0, sen(f)) - 18 * max(0, -sen(f + 0.5)) ** 2, 0, 0),
                               "upperarm": (-20 * sen(f), a, 0), "lowerarm": (18 - 8 * sen(f), 0, 0), "hand": (5, 0, 0)})
    return {**d, "pelvis": (2, 0, -4 * sen(w)), "spine_01": (2, 0, 3 * sen(w)), "spine_03": (2, 0, 6 * sen(w)), "head": (-4, 0, -5 * sen(w))}, 0
def correr(t, r):
    w = PI2 * t; a = r["brazo"]
    d = ciclo(t, lambda f, s: {"thigh": (14 + 39 * sen(f), 0, 2), "calf": (-(18 + 82 * max(0, cos(f + 0.15)) ** 1.3 + 8 * max(0, -cos(f))), 0, 0), "foot": (2 + 12 * max(0, sen(f)) - 32 * max(0, -sen(f + 0.35)) ** 1.5, 0, 0),
                               "upperarm": (-6 - 38 * sen(f), a + 3, 0), "lowerarm": (82 - 14 * sen(f), 0, -14), "hand": (6, 0, 0)})
    return {**d, "pelvis": (7, 0, -7 * sen(w)), "spine_01": (4, 0, 5 * sen(w)), "spine_03": (4, 0, 11 * sen(w)), "head": (-13, 0, -9 * sen(w))}, 0.055 * sen(w) ** 2
def cargar(t, r):
    w = PI2 * t; b = r["brazo"]
    d = ciclo(t, lambda f, s: {"thigh": (12 + 27 * sen(f), 1, 4), "calf": (-(16 + 58 * max(0, cos(f - 0.05)) ** 1.5 + 8 * max(0, -cos(f))), 0, 0), "foot": (3 + 10 * max(0, sen(f)) - 22 * max(0, -sen(f + 0.45)) ** 2, 0, 0),
                               "upperarm": (24 + 1.5 * sen(2 * w), b, 0), "lowerarm": (66, 0, 10), "hand": (6, 0, 0)})
    return {**d, "pelvis": (1, 1.5 * sen(w), -4 * sen(w)), "spine_01": (-3, 0, 2 * sen(w)), "spine_03": (-2, 0, 2 * sen(w)), "head": (4, 0, 0)}, 0.012 * sen(w) ** 2
def esperar(t, r):
    """Quieto, con la canasta en las manos."""
    d = quieto(t, r)[0]; e = cargar(0, r)[0]
    return {**d, **{n: e[n] for n in e if "arm" in n or "hand" in n}, "spine_01": (-3, 0, 0), "spine_03": (-2, 0, 0)}, 0
def anciano(t, r):
    w = sen(2 * PI2 * t); g = sen(PI2 * t); d = ciclo(0, lambda f, s: {"thigh": (17, 2, 6), "calf": (-24, 0, 0), "foot": (9, 0, 0), "upperarm": (8 + w, -5, 0), "lowerarm": (30, 0, 14), "hand": (10, 0, 0)})
    return {**d, "pelvis": (4, 0, 0), "spine_01": (13 + 0.6 * w, g, 0), "spine_03": (17 + 1.2 * w, -g, 0), "head": (-22 - w, 0, 12 * g)}, 0
def mezcla(poses, t):
    for (a, p), (b, q) in zip(poses, poses[1:]):
        if t <= b:
            k = (t - a) / (b - a); k = k * k * (3 - 2 * k); c = (0, 0, 0)
            return {n: tuple(u + (v - u) * k for u, v in zip(p.get(n, c), q.get(n, c))) for n in {*p, *q}}
    return poses[-1][1]
def caer(t, r):
    a = r["brazo"]; q = quieto(0, r)[0]
    flojo = {**q, "thigh_l": (22, 2, 4), "thigh_r": (10, 2, 4), "calf_l": (-52, 0, 0), "calf_r": (-40, 0, 0), "foot_l": (28, 0, 0), "foot_r": (26, 0, 0), "spine_01": (12, 0, 4), "spine_03": (14, 0, 6), "head": (18, 0, 0), "upperarm_l": (14, a, 0), "upperarm_r": (4, a, 0)}
    rodillas = {**flojo, "pelvis": (6, 0, 4), "thigh_l": (14, 6, 6), "thigh_r": (2, 6, 4), "calf_l": (-108, 0, 0), "calf_r": (-100, 0, 0), "foot_l": (-38, 0, 0), "foot_r": (-38, 0, 0), "spine_01": (16, 0, 4), "spine_03": (14, 0, 6), "upperarm_l": (42, a + 6, 0), "upperarm_r": (30, a + 4, 0), "lowerarm_l": (40, 0, 0), "lowerarm_r": (34, 0, 0)}
    suelo = {"pelvis": (86, 0, 10), "thigh_l": (5, 16, 8), "thigh_r": (-1, 5, 4), "calf_l": (-20, 0, 0), "calf_r": (-5, 0, 0), "foot_l": (-58, 0, 0), "foot_r": (-58, 0, 0), "spine_01": (2, 0, 3), "spine_03": (1, 0, 5), "head": (-6, 0, 58),
             "upperarm_l": (170, 22, 0), "upperarm_r": (-2, 34, 0), "lowerarm_l": (6, 18, 0), "lowerarm_r": (5, 0, 0), "hand_l": (0, 0, 0), "hand_r": (0, 0, 0)}
    return mezcla([(0, q), (0.22, flojo), (0.5, rodillas), (0.86, suelo), (1, suelo)], t), 0
def trabajar(t, r):
    """Golpea con la herramienta de la mano derecha; con la izquierda sostiene la pieza. El golpe cae en t = 0,62."""
    a = r["brazo"]
    pie = {"pelvis": (6, 0, -6), "thigh_l": (26, 2, 4), "calf_l": (-30, 0, 0), "foot_l": (-2, 0, 0), "thigh_r": (-8, 3, 8), "calf_r": (-18, 0, 0), "foot_r": (20, 0, 0), "upperarm_l": (38, a + 2, 0), "lowerarm_l": (52, 0, 22), "hand_l": (8, 0, 0)}
    arriba = {**pie, "spine_01": (2, 0, -8), "spine_03": (0, 0, -14), "head": (2, 0, 16), "upperarm_r": (72, a + 12, 0), "lowerarm_r": (104, 0, 8), "hand_r": (-14, 0, 0)}
    golpe = {**pie, "spine_01": (13, 0, 5), "spine_03": (12, 0, 9), "head": (-4, 0, -8), "upperarm_r": (52, a + 2, 0), "lowerarm_r": (34, 0, 14), "hand_r": (16, 0, 0)}
    rebote = {**golpe, "spine_01": (11, 0, 3), "spine_03": (9, 0, 5), "lowerarm_r": (50, 0, 12), "hand_r": (4, 0, 0)}
    return mezcla([(0, rebote), (0.4, arriba), (0.5, arriba), (0.62, golpe), (0.7, golpe), (1, rebote)], t), 0
def llevado(t, r):
    """Doblado sobre el hombro de quien lo rescata. El juego lo sube a su altura."""
    w = sen(PI2 * t) * 4
    return {"pelvis": (62, 0, 0), "spine_01": (38, 0, 0), "spine_03": (34, 0, 0), "head": (22 + w, 0, 8), "thigh_l": (44 + w, 0, 0), "thigh_r": (38 - w, 0, 0), "calf_l": (-18, 0, 0), "calf_r": (-24, 0, 0), "foot_l": (-30, 0, 0), "foot_r": (-30, 0, 0),
            "upperarm_l": (46 + w, -6, 0), "upperarm_r": (40 - w, -6, 0), "lowerarm_l": (10, 0, 0), "lowerarm_r": (14, 0, 0)}, 0
MOVIMIENTOS = {"quieto": (quieto, 4.0, 10), "caminar": (caminar, 1.0, 30), "correr": (correr, 0.6, 40), "cargar": (cargar, 0.75, 32), "caer": (caer, 1.3, 30), "esperar": (esperar, 4.0, 10), "anciano": (anciano, 5.0, 8), "llevado": (llevado, 1.0, 12), "trabajar": (trabajar, 1.1, 30)}      # función, segundos y cuadros por segundo

def poner(a, r, pose, sube=0.0):
    k = r["alto"]; R = Matrix.Rotation
    for b in a.pose.bones:
        x, y, z = (math.radians(q) for q in pose.get(b.name, (0, 0, 0))); n = b.name
        if n.endswith(("_l", "_r")):
            s = 1 if n.endswith("_l") else -1; x, y, z = -x, -y * s, z * s
        D = R(x, 3, "X") @ R(y, 3, "Y") @ R(z, 3, "Z"); q = b.bone.matrix_local.to_3x3()
        b.rotation_quaternion = (q.inverted() @ D @ q).to_quaternion(); b.location = (0, 0, 0)
    bpy.context.view_layer.update(); m = medidas(r); g = r["ancho"]; toca = []
    for s, l in ((1, "_l"), (-1, "_r")):
        for hueso, q in (("foot", (m["tobillo"].x, 0.095, 0)), ("foot", (m["punta"].x, -0.2, 0.0)), ("calf", (m["rodilla"].x, -0.07 * g, 0.5)), ("lowerarm", (m["codo"].x, 0.07, m["codo"].z)), ("hand", (m["mano"].x, -0.08, 0.8)), ("hand", (m["mano"].x - 0.03, -0.1, 0.8)),
                         ("pelvis", (0.08, -0.15 * g, 0.95)), ("spine_03", (0.08, -0.135 * g, 1.32)), ("head", (0.0, -0.1, 1.6)), ("head", (0.075, 0, 1.62))):
            h = hueso + l if hueso + l in a.pose.bones else hueso; b = a.pose.bones[h]
            toca.append((b.matrix @ b.bone.matrix_local.inverted() @ (V((q[0] * s, q[1], q[2])) * k)).z)
    b = a.pose.bones["pelvis"]; b.location = b.bone.matrix_local.to_3x3().inverted() @ V((0, 0, (sube - min(toca)) * 1.0)); bpy.context.view_layer.update()

def animar(a, r):
    a.animation_data_create()
    for n, (f, seg, cps) in MOVIMIENTOS.items():
        total = round(seg * cps); ac = bpy.data.actions.new(n); a.animation_data.action = ac
        for i in range(total + 1):
            poner(a, r, *f(i / total, r)); cuadro = i * 60 / cps
            for b in a.pose.bones:
                if b.name == "carga": continue
                b.keyframe_insert("rotation_quaternion", frame=cuadro)
                if b.name == "pelvis": b.keyframe_insert("location", frame=cuadro)
        a.animation_data.action = None
        pista = a.animation_data.nla_tracks.new(); pista.name = n; tira = pista.strips.new(n, 0, ac); pista.mute = True
    poner(a, r, {})

def hacer(nombre):
    """Devuelve el esqueleto; la malla cuelga de él."""
    r = RASGOS[nombre]; r["brazo"] = {"rapido": -9, "fuerte": -5, "ojo": -8}[nombre]; crudo = dict(r)
    r = {**r, "tinte": Tinte("prenda", lineal(r["color"])), "piel": Tinte("piel", r["piel"]), "pelo": Tinte("pelo", r["pelo"], 0.22)}
    p = Cuerpo(random.Random({"rapido": 81, "fuerte": 82, "ojo": 83}[nombre]), "Corredor-" + nombre); p.marco = None
    {"rapido": rapido, "fuerte": fuerte, "ojo": ojo}[nombre](p, r); p.parte("espalda"); canasta(p)
    capa = p.bm.verts.layers.int["parte"]; m = medidas(r); p.bm.verts.index_update(); pesos = [peso(PARTES[v[capa] - 1], v.co, m) for v in p.bm.verts]
    for v in p.bm.verts: v.co *= r["alto"]
    o = p.objeto(); print("LISTO", nombre, len(o.data.polygons), "triángulos")
    tonos = {"prenda": r["tinte"], "piel": r["piel"], "pelo": r["pelo"]}
    for s in o.material_slots:                        # tono propio de cada uno en lo que se tiñe
        n = s.material.name
        if n not in tonos: continue
        mat = s.material.copy(); mat.name = n + "-" + nombre; s.material = mat; N, L = mat.node_tree.nodes, mat.node_tree.links; b = N["Principled BSDF"].inputs["Base Color"]
        mz = N.new("ShaderNodeMix"); mz.data_type = "RGBA"; mz.blend_type = "MULTIPLY"; mz.inputs["Factor"].default_value = 1; L.new(b.links[0].from_socket, mz.inputs[6]); mz.inputs[7].default_value = (*tonos[n].tono, 1); L.new(mz.outputs[2], b)
    return armar(nombre, o, pesos, r), r

def foto_tenida():
    """Las ranuras usan la foto de otro material."""
    for n, base in RANURAS.items(): m = material_foto(base).copy(); m.name = n

if __name__ == "__main__":
    modo = sys.argv[-1]; empezar(); foto_tenida(); bpy.context.scene.render.fps = 60
    if modo == "exportar":
        for n in RASGOS:
            a, r = hacer(n); animar(a, r); ruta = os.path.join(RAIZ, "modelos", "corredor-" + n + ".gltf"); bpy.ops.object.select_all(action="DESELECT")
            a.select_set(True); a.children[0].select_set(True); bpy.context.view_layer.objects.active = a
            bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_keep_originals=True, export_animation_mode="NLA_TRACKS", export_force_sampling=False, export_def_bones=False, export_rest_position_armature=True)
            print("LISTO", n, os.path.getsize(ruta[:-5] + ".bin") // 1024, "KB"); bpy.data.objects.remove(a.children[0]); bpy.data.objects.remove(a)
    elif modo in MOVIMIENTOS:                         # tira de cuadros de un movimiento, los tres cuerpos
        f = MOVIMIENTOS[modo][0]
        for j, n in enumerate(RASGOS):
            for i in range(6):
                a, r = hacer(n); poner(a, r, *f(i / (5 if modo == "caer" else 6), r)); a.pose.bones["carga"].scale = (1, 1, 1) if modo in ("cargar", "esperar") else (0, 0, 0)
                a.location = (i * 1.25 - 3.1, j * 2.2, 0); a.rotation_euler = (0, 0, math.radians(62))
        vista("mov-" + modo, (0, -11, 6.4), (0, 2.1, 0.6), lente=50, ancho=1400, alto=1000, muestras=24)
    else:
        for i, n in enumerate(RASGOS):
            for dx, giro in ((i * 0.95 - 2.4, 0.35), (i * 0.95 + 0.5, math.pi + 0.5)):
                a, r = hacer(n); poner(a, r, quieto(0, r)[0]); a.pose.bones["carga"].scale = (0, 0, 0); a.location = (dx, 0, 0); a.rotation_euler = (0, 0, giro)
        if modo == "cerca": vista("corredores-cerca", (-1.2, -5, 1.95), (-1.45, 0, 1.42), lente=68, ancho=1500, alto=720, muestras=64)
        elif modo == "arriba": vista("corredores-arriba", (28, -28, 27), (-0.3, 0, 0.7), lente=230, ancho=1000, alto=480, muestras=48)
        else: vista("corredores", (0, -8.2, 2.5), (0, 0, 0.93), lente=52, ancho=1500, alto=720, muestras=64)
