"""Muros distintos entre sí, para que el laberinto no repita siempre el mismo. Todos ocupan 6 x 6 m.

Uso:  blender --background --python arte/blender/muro_tipos.py -- gigante|cornisa|nicho|derrumbe|musgo
Cada tipo cambia el tamaño de los sillares, el remate y la silueta.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

tipo = sys.argv[-1]
TIPOS = {   # hiladas, alto total, piezas por lado, musgo, sillares que faltan en las dos últimas hiladas, tono
    "gigante":  dict(hiladas=5, alto=8.2, piezas=(2, 2, 3), musgo=0.06, falta=(0.0, 0.45), tono=(0.72, 1.0), canto=0.11, torcido=0.07),
    "cornisa":  dict(hiladas=9, alto=8.3, piezas=(3, 3, 4), musgo=0.02, falta=(0.0, 0.0), tono=(0.82, 1.0), canto=0.04, torcido=0.015),
    "nicho":    dict(hiladas=7, alto=7.8, piezas=(3, 3, 4), musgo=0.05, falta=(0.0, 0.3), tono=(0.72, 0.98), canto=0.05, torcido=0.02),
    "derrumbe": dict(hiladas=8, alto=8.0, piezas=(3, 3, 4), musgo=0.12, falta=(0.1, 0.3), tono=(0.6, 0.95), canto=0.07, torcido=0.05),
    "musgo":    dict(hiladas=7, alto=7.2, piezas=(3, 3, 4), musgo=0.62, falta=(0.15, 0.5), tono=(0.6, 0.9), canto=0.09, torcido=0.06),
}
T = TIPOS[tipo]
empezar()
rnd = random.Random("muro " + tipo)
p = Liviana(rnd, "Muro"); p.frente = 1
JUNTA, G, N = 0.012, 1.1, T["hiladas"]
NUCLEO = 5.0 if tipo == "nicho" else 5.6
altos = [rnd.uniform(0.85, 1.15) for _ in range(N)]
if tipo == "cornisa": altos[-2] = 0.6; altos[0] = 1.5
altos = [a * T["alto"] / sum(altos) for a in altos]

def techo(x, y):
    """Hasta qué altura queda muro en ese punto. Solo el derrumbe pierde una esquina, en escalera."""
    if tipo != "derrumbe": return 99
    return 3.6 + 6.2 * suave(0.6, 6.6, math.hypot(x - 3, y + 3))

def foto(h): return "musgo" if rnd.random() < T["musgo"] * (1.5 if h == 0 or h >= N - 2 else 1) else "piedra"

z = 0
for h, alto in enumerate(altos):
    remate = h >= N - 2 and tipo != "cornisa"
    falta = T["falta"][h - N + 2] if h >= N - 2 else 0
    sale = {0: 0.1, N - 2: 0.26}.get(h, 0) if tipo == "cornisa" else 0        # zócalo y cornisa sobresalen
    for cara in range(4):
        pasa = (cara + h) % 2 == 0
        hueco = tipo == "nicho" and 2 <= h <= 4
        largo = (6.0 if pasa else 6.0 - 2 * G) + 2 * sale
        if hueco:                                       # deja libre el centro de la cara
            m = (largo - 2.6) / 2
            tramos = [(-largo / 2 + m / 2, m), (largo / 2 - m / 2, m)]
        else:
            n = rnd.choice(T["piezas"]) if pasa else 2
            pesos = [rnd.uniform(0.75, 1.25) for _ in range(n)]; u = -largo / 2; tramos = []
            for peso in pesos:
                l = largo * peso / sum(pesos); tramos.append((u + l / 2, l)); u += l
        g = math.pi / 2 * cara
        for i, (centro, l) in enumerate(tramos):
            v = Vector((centro, -3 + G / 2 - sale + rnd.uniform(-0.03, 0.04) * (T["torcido"] / 0.03), z + alto / 2)); v.rotate(Matrix.Rotation(g, 3, "Z"))
            cima = techo(v.x, v.y)
            if v.z > cima or rnd.random() < falta: continue
            suelto = remate or v.z > cima - 2.2          # se le ve más de una cara
            esquina = pasa and i in (0, len(tramos) - 1)
            ocultas = {(2, -1)} if not sale else set()
            if not suelto: ocultas.add((1, 1))
            if not suelto and h < N - 3 and not (tipo == "cornisa" and h == 0): ocultas.add((2, 1))
            if not suelto and not hueco:
                if not (esquina and i == 0): ocultas.add((0, -1))
                if not (esquina and i == len(tramos) - 1): ocultas.add((0, 1))
            p.bloque(v, (l - JUNTA, G, alto - JUNTA), giro=(0, 0, g + rnd.uniform(-0.3, 0.3) * T["torcido"]), foto=foto(h), tono=rnd.uniform(*T["tono"]),
                     ocultas=ocultas, fondo=0.8 if suelto or esquina or sale or hueco else 0.45, canto=T["canto"], torcido=T["torcido"])
    z += alto
p.frente = None
base = [sum(altos[:k]) for k in range(N + 1)]

# núcleo: cuatro columnas, para que la parte caída quede más baja
for sx in (-1, 1):
    for sy in (-1, 1):
        c = NUCLEO / 4
        arriba = min(base[N - 2], techo(sx * 1.2, sy * 1.2) - 0.5)
        p.bloque((sx * c, sy * c, arriba / 2), (NUCLEO / 2, NUCLEO / 2, arriba - 0.08), tono=0.4 if tipo == "derrumbe" else 0.16, torcido=0, roto=0, canto=0.02, ocultas={(2, -1), (0, -sx), (1, -sy)} if tipo != "derrumbe" else {(2, -1)})

if tipo == "cornisa":                                   # remate cerrado con losas
    lado = (6 - 2 * G) / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.bloque((sx * lado / 2, sy * lado / 2, base[N] - 0.32), (lado - 0.02, lado - 0.02, 0.5), tono=rnd.uniform(0.6, 0.8), foto=foto(1), canto=0.04, ocultas={(2, -1), (0, 1), (0, -1), (1, 1), (1, -1)})
else:
    for _ in range(7 if tipo == "musgo" else 5):        # cascote arriba
        t = rnd.uniform(0.7, 1.4); x, y = rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5)
        p.bloque((x, y, min(base[N - 2], techo(x, y) - 0.5) + t * 0.2), (t * 1.3, t, t * 0.7), giro=(rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 3)),
                 foto=foto(N), tono=rnd.uniform(0.5, 0.85), ocultas={(2, -1)})

if tipo == "nicho":                                     # losa hundida con marcos tallados, uno dentro de otro
    z0, z1 = base[2], base[5]; medio, alto = (z0 + z1) / 2, z1 - z0
    for cara in range(4):
        p.marco = Matrix.Rotation(math.pi / 2 * cara, 4, "Z")
        p.bloque((0, -2.5, medio), (2.9, 0.2, alto), tono=0.55, canto=0.02, torcido=0, roto=0, ocultas={(2, -1), (2, 1), (0, 1), (0, -1), (1, 1)})
        for k, (a, b) in enumerate(((2.3, alto - 0.3), (1.45, alto - 1.15))):
            e = 0.24; y = -2.64 - 0.02 * k
            for s in (-1, 1):
                p.bloque((s * (a - e) / 2, y, medio), (e, 0.2, b), tono=0.85, canto=0.03, torcido=0.01, roto=0.1, ocultas={(1, 1)})
                p.bloque((0, y, medio + s * (b - e) / 2), (a - 2 * e, 0.2, e), tono=0.85, canto=0.03, torcido=0.01, roto=0.1, ocultas={(1, 1), (0, 1), (0, -1)})
        p.bloque((0, -2.66, medio), (0.42, 0.24, 0.42), giro=(0, math.pi / 4, 0), tono=0.95, canto=0.04, torcido=0.01, ocultas={(1, 1)})
    p.marco = None
if tipo == "derrumbe":                                  # lo caído queda al pie, dentro de la celda
    for x, y, zz, t in ((1.9, -1.9, 3.5, 1.3), (2.3, -0.7, 3.9, 1.0), (0.8, -2.3, 3.9, 1.0), (1.2, -1.2, 4.1, 0.9)):
        p.bloque((x, y, min(zz, techo(x, y)) ), (t * 1.4, t, t * 0.8), giro=(rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.uniform(0, 3)), foto=foto(0), tono=rnd.uniform(0.65, 0.95), roto=0.3)

exportar_liviano(f"muro-{tipo}", [p.objeto()])
persona(-1.6, -4.3)
vista(f"muro-{tipo}", (12.5, -15.5, 11.0), (0, 0, 3.7))
