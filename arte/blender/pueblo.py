"""Atalaya, muralla y forja: lo que suma el sistema del pueblo (docs/09-el-pueblo.md). Mismos materiales que las casas.

Uso:  blender --background --python arte/blender/pueblo.py -- [atalaya|muralla|muralla-tramo|forja|todas]
Atalaya, muralla y forja ocupan 6 x 6 y el juego las pone a media escala, como los demás edificios.
`muralla-tramo` es cada pedazo del muro que rodea el claro: va a tamaño real, 6,9 m de largo.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edificios import *

ORO = (1.0, 0.68, 0.12)

def hilada(p, rnd, a, b, z, alto, fondo, tono=(0.62, 0.9), musgo=0.12, corrida=False, primera=False):
    """Fila de sillares de a hasta b."""
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = b - a; largo = d.length; d.normalize(); g = math.atan2(d.y, d.x)
    u = 0.0
    while u < largo - 0.05:
        l = rnd.uniform(0.75, 1.3) * (0.55 if corrida and u == 0 else 1)
        if largo - u - l < 0.5: l = largo - u
        c = a + d * (u + l / 2)
        p.bloque((c.x, c.y, z + alto / 2), (l - 0.025, fondo, alto - 0.02), giro=(0, 0, g + rnd.uniform(-0.015, 0.015)), foto="musgo" if rnd.random() < musgo else "piedra",
                 tono=rnd.uniform(*tono), canto=0.045, ocultas=set() if primera else {(2, -1)})
        u += l

def bandera(p, x, y, z0, z1, color, largo=1.3):
    p.viga((x, y, z0), (x, y, z1), 0.09)
    paño = lambda a, b: Vector((x + 0.05 + largo * a, y - 0.12 * math.sin(a * 5), z1 - 0.08 - 0.8 * b * (1 - 0.45 * a) - 0.18 * a))
    for s in (-1, 1):
        p.red([[paño(i / 5, j / 2) + Vector((0, 0.008 * s, 0)) for j in range(3)] for i in range(6)], lambda c: (c.x / 2, c.z / 2), lambda c: color, "cal", (0, s, 0))

def atalaya(p, rnd):
    B, A, H = 1.75, 1.25, 6.6                             # media base abajo, media base arriba, altura del piso
    en = lambda sx, sy, z: Vector((sx * (B + (A - B) * z / H), sy * (B + (A - B) * z / H), z))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.bloque((sx * B, sy * B, 0.22), (0.8, 0.8, 0.5), giro=(0, 0, rnd.uniform(-0.2, 0.2)), tono=rnd.uniform(0.6, 0.85), ocultas={(2, -1)})
            p.viga(en(sx, sy, 0.4), en(sx, sy, H), 0.24, tono=rnd.uniform(0.85, 1))
    esq = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for k in range(4):
        q, r = esq[k], esq[(k + 1) % 4]
        for z in (2.4, 4.5): p.viga(en(*q, z), en(*r, z), 0.15, tono=0.85)
        for z0, z1 in ((0.6, 2.4), (2.4, 4.5), (4.5, 6.4)):     # riostras, alternadas
            s = (k + int(z0)) % 2; p.viga(en(*(q if s else r), z0), en(*(r if s else q), z1), 0.11, tono=rnd.uniform(0.75, 0.95), puntas=False)
    P = 1.75                                              # plataforma
    for y in (-1.2, 0, 1.2): p.viga((-P, y, H), (P, y, H), 0.18, tono=0.8)
    for i in range(9):
        x = -P + 2 * P * (i + 0.5) / 9; tabla(p, (x, -P + rnd.uniform(-0.1, 0.02), H + 0.13), (x, P, H + 0.13), 2 * P / 9 - 0.02, 0.07, rnd.uniform(0.8, 1))
    for sx in (-1, 1):
        for sy in (-1, 1): p.viga((sx * 1.6, sy * 1.6, H + 0.1), (sx * 1.6, sy * 1.6, H + 2.5), 0.15)
    for k in range(4):
        q, r = esq[k], esq[(k + 1) % 4]; a, b = Vector((q[0] * 1.6, q[1] * 1.6, 0)), Vector((r[0] * 1.6, r[1] * 1.6, 0)); n = 6
        for i in range(n):                                # parapeto de tablones, desparejo
            f0, f1 = a.lerp(b, (i + 0.06) / n), a.lerp(b, (i + 0.94) / n); m = (f0 + f1) / 2
            if k == 0 and i in (2, 3): continue           # por ahí sube la escalera
            p.marco = Matrix.Translation(m) @ Matrix.Rotation(math.pi / 2 * k, 4, "Z")
            p.viga((0, 0, H + 0.15), (0, 0, H + 1.0 + rnd.uniform(-0.12, 0.1)), (f1 - f0).length, 0.06, tono=rnd.uniform(0.75, 1)); p.marco = None
    en_punta(p, 2.15, H + 2.25, H + 4.1)
    for s in (-1, 1): p.viga((s * 0.27, -3.0, 0), (s * 0.27, -1.72, H + 0.95), 0.1, tono=1)     # escalera
    for i in range(15):
        t = 0.05 + i * 0.062; z = t * (H + 0.95); y = -3.0 + 1.28 * t; p.viga((-0.32, y, z), (0.32, y, z), 0.06, tono=0.95, puntas=False)
    bandera(p, 0, 0, H + 3.9, H + 5.7, (0.16, 0.36, 0.66))
    barril(p, 1.1, 0.9, 0.3, 0.8)
    for i in range(5): p.bloque((rnd.uniform(-0.6, 0.9), rnd.uniform(-0.4, 1.0), 0.16), (rnd.uniform(0.4, 0.7), 0.45, 0.35), giro=(0, 0, rnd.uniform(0, 3)), tono=rnd.uniform(0.55, 0.8), ocultas={(2, -1)})

def lanza(p, a, b):
    p.viga(a, b, 0.06, tono=1, puntas=False); b = Vector(b); d = (b - Vector(a)).normalized()
    p.bloque(b + d * 0.14, (0.11, 0.05, 0.36), tono=0.5, canto=0.02, torcido=0.01, roto=0)

# (x al pie, x arriba, distancia del pie al armero, largo): cada una apoyada a su manera
LANZAS = ((0.93, 0.86, 0.42, 2.05), (1.16, 1.33, 0.55, 2.2), (1.55, 1.44, 0.36, 1.9), (1.83, 1.93, 0.6, 2.12), (2.2, 2.06, 0.47, 2.28))

def apoyo(x0, x1, d, largo, gr):
    """Pie y punta de una lanza de grosor gr que descansa en el travesaño del armero (y = -1.35, z = 1.1)."""
    pie = Vector((x0, -1.4 - gr / 2 - d, 0.02)); toca = Vector((x0 + (x1 - x0) * 0.55, -1.4 - gr / 2, 1.1)); return pie, pie + (toca - pie).normalized() * largo

def lancero(p, rnd):
    p.viga((0.75, -1.35, 0), (0.75, -1.35, 1.15), 0.1); p.viga((2.35, -1.35, 0), (2.35, -1.35, 1.15), 0.1); p.viga((0.65, -1.35, 1.1), (2.45, -1.35, 1.1), 0.1)
    for q in LANZAS: lanza(p, *apoyo(*q, 0.06))

def muralla(p, rnd):
    """Puesto de guardia: un bastión de sillares con escalera, almenas y lanzas."""
    X0, X1, Y0, Y1, H = -2.2, 1.5, -0.6, 2.4, 2.8; filas = 4; h = H / filas; f = 0.6
    for k in range(filas):
        pr = k == 0; z = k * h; c = k % 2 == 1
        hilada(p, rnd, (X0, Y0 + f / 2), (X1, Y0 + f / 2), z, h, f, corrida=c, primera=pr)
        hilada(p, rnd, (X1 - f / 2, Y0 + f), (X1 - f / 2, Y1), z, h, f, corrida=not c, primera=pr)
        hilada(p, rnd, (X1 - f, Y1 - f / 2), (X0, Y1 - f / 2), z, h, f, corrida=c, primera=pr)
        hilada(p, rnd, (X0 + f / 2, Y1 - f), (X0 + f / 2, Y0 + f), z, h, f, corrida=not c, primera=pr)
    p.cara([(X0 + 0.3, Y0 + 0.3, H - 0.12), (X1 - 0.3, Y0 + 0.3, H - 0.12), (X1 - 0.3, Y1 - 0.3, H - 0.12), (X0 + 0.3, Y1 - 0.3, H - 0.12)], "losa", (0.7, 0.68, 0.62))
    L = 0.62                                              # almenas
    def almenas(a, b, n, saltar=()):
        a, b = Vector((*a, 0)), Vector((*b, 0)); g = math.atan2((b - a).y, (b - a).x)
        for i in range(n):
            if i in saltar: continue
            c = a.lerp(b, i / (n - 1)); p.bloque((c.x, c.y, H + 0.36), (L, 0.5, 0.76), giro=(0, 0, g + rnd.uniform(-0.04, 0.04)), foto="musgo" if rnd.random() < 0.15 else "piedra", tono=rnd.uniform(0.7, 0.95), canto=0.05, ocultas={(2, -1)})
    almenas((X0 + 0.3, Y0 + 0.3), (X1 - 0.3, Y0 + 0.3), 4); almenas((X0 + 0.3, Y1 - 0.3), (X1 - 0.3, Y1 - 0.3), 4)
    almenas((X1 - 0.3, Y0 + 0.3), (X1 - 0.3, Y1 - 0.3), 3, (0, 1, 2)); almenas((X0 + 0.3, Y0 + 0.3), (X0 + 0.3, Y1 - 0.3), 3, (0, 2))
    n = 7                                                 # escalera de piedra, del lado derecho
    for i in range(n):
        z = H * (n - i) / (n + 0.4); y = Y0 + 0.55 + i * 0.0; x = X1 + 0.2 + i * 0.25
        p.bloque((x, 1.5, z / 2), (0.27, 1.15, z), giro=(0, 0, rnd.uniform(-0.02, 0.02)), tono=rnd.uniform(0.65, 0.9), canto=0.035, ocultas={(2, -1), (0, -1)})
    p.cara([(-1.0, Y0 - 0.02, 0), (0.1, Y0 - 0.02, 0), (0.1, Y0 - 0.02, 1.75), (-1.0, Y0 - 0.02, 1.75)], "madera", (0.12, 0.1, 0.09))      # puerta
    for i in range(4): tabla(p, (-0.86 + i * 0.275, Y0 - 0.06, 0.02), (-0.86 + i * 0.275, Y0 - 0.06, 1.72), 0.26, 0.07, rnd.uniform(0.8, 1))
    for z in (0.45, 1.3): p.viga((-1.0, Y0 - 0.12, z), (0.1, Y0 - 0.12, z), 0.1, 0.05, tono=0.7)
    p.bloque((-0.45, Y0 - 0.06, 1.92), (1.5, 0.32, 0.34), tono=0.9, canto=0.04)
    bandera(p, X0 + 0.55, Y1 - 0.9, H - 0.1, H + 2.9, (0.72, 0.3, 0.12), 1.5)
    lancero(p, rnd)
    for x, y, r in ((-1.75, -1.35, 0.42), (-2.3, -1.75, 0.36)):      # sillares para reparar
        p.bloque((x, y, 0.28), (0.9, 0.6, 0.55), giro=(0, 0, r), tono=0.85, ocultas={(2, -1)})
    p.bloque((-1.95, -1.5, 0.8), (0.85, 0.55, 0.5), giro=(0, 0, 0.9), tono=0.78)

def tramo(p, rnd):
    """Pedazo de muro entre una esquina y una puerta. Vale igual girado media vuelta."""
    M2, F, filas, h = 3.45, 0.56, 3, 0.72
    for k in range(filas): hilada(p, rnd, (-M2 + 0.75, 0), (M2 - 0.75, 0), k * h, h, F, corrida=k % 2 == 1, primera=k == 0, musgo=0.16)
    for i in range(5):
        if i == 3: continue                               # una almena caída
        p.bloque((-2.2 + i * 1.1, 0, filas * h + 0.26), (0.62, F - 0.04, 0.54), giro=(0, 0, rnd.uniform(-0.04, 0.04)), foto="musgo" if i == 1 else "piedra", tono=rnd.uniform(0.7, 0.95), canto=0.05, ocultas={(2, -1)})
    for s in (-1, 1):                                     # pilares de los extremos
        for k in range(4): p.bloque((s * (M2 - 0.39), 0, 0.36 + k * 0.72), (0.76, 0.76, 0.7), giro=(0, 0, rnd.uniform(-0.03, 0.03)), foto="musgo" if rnd.random() < 0.15 else "piedra", tono=rnd.uniform(0.65, 0.9), canto=0.05, ocultas={(2, -1)})
        p.bloque((s * (M2 - 0.39), 0, 2.98), (0.9, 0.9, 0.2), tono=0.95, canto=0.04)

def llave(p, o, largo, gx=0.0):
    """Llave dorada acostada en el plano local xz de `o`."""
    antes = p.marco; p.marco = o
    n = 10; R, r = largo * 0.19, largo * 0.045
    aro = [[Vector(((R + r * math.cos(b)) * math.cos(a), r * math.sin(b) * 1.2, (R + r * math.cos(b)) * math.sin(a))) for b in [2 * math.pi * j / 6 for j in range(7)]] for a in [2 * math.pi * i / n for i in range(n + 1)]]
    centro = lambda m: m - Vector((m.x, 0, m.z)).normalized() * R
    p.red(aro, lambda c: (c.x, c.z), lambda c: ORO, "cal", centro)
    for c, t in (((R + largo * 0.36, 0, 0), (largo * 0.74, r * 2.2, r * 2.2)), ((R + largo * 0.66, 0, -largo * 0.1), (r * 2, r * 2, largo * 0.16)), ((R + largo * 0.53, 0, -largo * 0.08), (r * 2, r * 2, largo * 0.12))):
        p.bloque(c, t, foto="cal", canto=0.015, torcido=0, roto=0); pinta(p, ORO)
    p.marco = antes

def colgar(p, v, z, d):
    """Gancho desde la viga, en v, hasta la pieza colgada, cuyo eje pasa a la altura z y va en la dirección d."""
    p.viga(v, (v.x, v.y, z), 0.04, tono=0.4, puntas=False)

def fuelle(p):
    """Acostado sobre x, con la boquilla hacia +x. El suelo queda en z = -0.75."""
    cuero = (0.42, 0.25, 0.15); alto = lambda x: 0.28 - 0.15 * (x + 0.75)
    for s in (-1, 1):
        tabla(p, (-0.75, 0, 0.28 * s), (0.45, 0, 0.1 * s), 0.62, 0.06, 1.0); p.viga((-0.6, 0, 0.29 * s), (-1.1, 0, 0.36 * s), 0.07)
        p.red([[Vector((x, s * y * w, z * alto(x))) for y, z in ((1, 1), (0.82, 0), (1, -1))] for x, w in ((-0.7, 0.3), (0.0, 0.3), (0.45, 0.22))], lambda c: (c.x / 2, c.z / 2), lambda c: cuero, "cal", (0, s, 0))
    p.red([[Vector((-0.7 + (0.05 if z == 0 else 0), y, z * 0.27)) for z in (-1, 0, 1)] for y in (-0.3, 0.3)], lambda c: (c.y / 2, c.z / 2), lambda c: cuero, "cal", (-1, 0, 0))
    p.viga((0.4, 0, 0), (1.15, 0, 0), 0.1, tono=0.5)
    for x in (-0.45, 0.2):
        z = -alto(x) - 0.07; p.viga((x, -0.3, z), (x, 0.3, z), 0.08)
        for s in (-1, 1): p.viga((x, s * 0.26, -0.75), (x, s * 0.22, z), 0.08)

def forja(p, rnd):
    cx, cy = -0.75, 0.95                                  # horno redondo de piedra con la boca encendida
    for k in range(6):
        R = (1.5, 1.46, 1.36, 1.18, 0.95, 0.72)[k]; n = (11, 11, 10, 9, 8, 6)[k]; h = 0.56; desv = (k % 2) * math.pi / n
        for i in range(n):
            a = 2 * math.pi * i / n + desv; dif = abs((a + math.pi / 4 + math.pi) % (2 * math.pi) - math.pi)
            if k < 2 and dif < 0.42: continue             # la boca mira a la cámara
            p.bloque((cx + (R - 0.25) * math.cos(a), cy + (R - 0.25) * math.sin(a), k * h + h / 2), (0.55, 2 * math.pi * R / n * 0.97, h - 0.02), giro=(0, 0, a), tono=rnd.uniform(0.5, 0.82) * (1 - 0.05 * k),
                     foto="musgo" if rnd.random() < 0.06 else "piedra", canto=0.05, ocultas={(2, -1), (0, -1)})
    for k in range(4):                                    # chimenea
        s = 0.95 - 0.06 * k; p.bloque((cx, cy, 3.36 + 0.28 + k * 0.56), (s, s, 0.55), giro=(0, 0, rnd.uniform(-0.06, 0.06) + 0.3 * (k % 2)), tono=rnd.uniform(0.45, 0.7) * (1 - 0.08 * k), canto=0.05, ocultas={(2, -1)})
    p.bloque((cx, cy, 5.62), (1.0, 1.0, 0.18), tono=0.6, canto=0.03); p.cara([(cx + 0.3 * math.cos(a), cy + 0.3 * math.sin(a), 5.73) for a in [i * math.pi / 4 for i in range(8)]], "piedra", (0.05, 0.045, 0.04))
    d = Vector((math.cos(-math.pi / 4), math.sin(-math.pi / 4), 0)); l = Vector((-d.y, d.x, 0)); o = Vector((cx, cy, 0))
    q = lambda f, s, z: tuple(o + d * f + l * s + Vector((0, 0, z)))
    p.cara([q(0.75, -0.85, 0.0), q(0.75, 0.85, 0.0), q(0.75, 0.85, 1.3), q(0.75, -0.85, 1.3)], "cal", (1.0, 0.3, 0.04))             # resplandor del fondo
    p.cara([q(1.5, -0.7, 0.3), q(1.5, 0.7, 0.3), q(0.7, 0.7, 0.5), q(0.7, -0.7, 0.5)], "cal", (0.9, 0.2, 0.03))
    for i in range(12):
        c = q(rnd.uniform(0.85, 1.5), rnd.uniform(-0.45, 0.45), rnd.uniform(0.42, 0.6)); p.bloque(c, (0.22, 0.2, 0.18), giro=(0, 0, rnd.uniform(0, 3)), foto="cal", canto=0.04, ocultas={(2, -1)})
        pinta(p, rnd.choice(((1, 0.55, 0.1), (1, 0.32, 0.05), (1, 0.75, 0.25), (0.15, 0.11, 0.1))))
    g = -math.pi / 4
    p.bloque(q(1.36, 0, 0.17), (0.5, 1.25, 0.34), giro=(0, 0, g), tono=0.6, ocultas={(2, -1)}); p.bloque(q(1.3, 0, 1.28), (0.56, 1.5, 0.32), giro=(0, 0, g), tono=0.8)        # umbral y dintel
    p.marco = Matrix.Translation((-2.55, -0.55, 0.75)) @ Matrix.Rotation(0.95, 4, "Z"); fuelle(p); p.marco = None
    ax, ay = 1.35, -1.75                                  # yunque con la llave recién hecha
    p.viga((ax, ay, 0), (ax, ay, 0.55), 0.62, tono=0.95)
    for c, t in (((0, 0, 0.62), (0.46, 0.32, 0.14)), ((0, 0, 0.77), (0.26, 0.2, 0.18)), ((0.02, 0, 0.94), (0.86, 0.34, 0.18)), ((0.56, 0, 0.96), (0.32, 0.17, 0.11))):
        p.bloque((ax + c[0], ay + c[1], c[2]), t, tono=0.3, canto=0.02, torcido=0.005, roto=0)
    a, b = Vector((1.25, 0.25, 2.95)), Vector((2.75, 1.75, 2.95))      # letrero con la llave grande, de frente a la cámara
    p.viga((a.x, a.y, 0), (a.x, a.y, 3.15), 0.16); p.viga(a - (b - a) * 0.08, b, 0.12); p.viga((a.x, a.y, 2.25), a.lerp(b, 0.4), 0.09, puntas=False)
    for k, z in ((0.42, 2.585), (0.88, 2.3)): colgar(p, a.lerp(b, k), z, (b - a).normalized())
    v = a.lerp(b, 0.42); llave(p, Matrix.Translation((v.x, v.y, 2.3)) @ Matrix.Rotation(math.pi / 4, 4, "Z"), 1.5)
    for i in range(14):                                   # montón de carbón
        a, r = rnd.uniform(0, 6.3), rnd.uniform(0, 0.55); p.bloque((-1.6 + r * math.cos(a), -2.3 + r * math.sin(a) * 0.8, 0.12 + (0.55 - r) * 0.5), (0.34, 0.3, 0.26), giro=(0, 0, a), tono=rnd.uniform(0.1, 0.2), canto=0.05, ocultas={(2, -1)})
    barril(p, 2.45, -1.2, 0.34, 0.8); p.cara([(2.45 + 0.26 * math.cos(a), -1.2 + 0.26 * math.sin(a), 0.81) for a in [i * math.pi / 4 for i in range(8)]], "cal", (0.16, 0.24, 0.27))
    p.viga((-0.3, -2.75, 0.14), (0.75, -2.5, 0.14), 0.22, tono=0.9); p.viga((-0.25, -2.45, 0.13), (0.7, -2.2, 0.13), 0.2, tono=1)

if __name__ == "__main__":
    for nombre, f, sem, cam, mira in (("atalaya", atalaya, 71, (14, -15, 13), (0, 0, 5)), ("muralla", muralla, 72, (9.2, -9.8, 8.6), (0, 0, 1.6)), ("muralla-tramo", tramo, 73, (7, -9, 6), (0, 0, 1.3)), ("forja", forja, 74, (9.2, -9.8, 8.6), (0, 0, 2))):
        if sys.argv[-1] not in (nombre, "todas"): continue
        empezar(); rnd = random.Random(sem); p = Casa(rnd, nombre.capitalize()); p.marco = None
        f(p, rnd); p.marco = None
        exportar_liviano(nombre, [p.objeto()])
        persona(-2.9, -3.2 if nombre != "muralla-tramo" else -1.5); vista(nombre, cam, mira)
