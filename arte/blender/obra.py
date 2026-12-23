"""Un edificio en obra: cimientos, tramo de andamio, tres montones de material y las herramientas de quien trabaja.

Uso:  blender --background --python arte/blender/obra.py -- [exportar|vista]
Los cimientos y el andamio rodean un solar (6 x 6, como los edificios: el juego los pone a media escala). El andamio va por tramos de
TRAMO metros que se apilan girados un cuarto de vuelta; el último se estira mientras suben las paredes.
El martillo y el hacha están dibujados en la mano derecha del cuerpo de pie y de altura 1; cuelgan del hueso `hand_r`, como el equipo.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bosque
from luces import *

TRAMO = 1.9; CUERDA = (0.78, 0.68, 0.48); NUEVA = 1.25          # madera recién cortada: más clara que la de los edificios
TIERRA = (0.4, 0.31, 0.22)

def atado(p, x, y, z, r):
    p.tubo([((x, y, z - 0.07), r, r), ((x, y, z), r * 1.15, r * 1.15), ((x, y, z + 0.07), r, r)], liso(CUERDA), foto="paja", n=5)

def cimientos(p):
    r = p.rnd; n = 12; f = 7.3
    def alto(x, y):                                   # tierra removida: un reborde alrededor, pisada adentro
        d = max(abs(x), abs(y)); return -0.02 if d > 2.95 else 0.04 + 0.16 * suave(1.9, 2.5, d) * suave(2.95, 2.6, d) + 0.05 * noise.noise(V((x * 1.6, y * 1.6, f)))
    q = [-3 + 6 * i / n for i in range(n + 1)]
    p.red([[V((x * (1 + 0.03 * noise.noise(V((x, y, 3)))), y * (1 + 0.03 * noise.noise(V((x, y, 9)))), alto(x, y))) for y in q] for x in q], lambda c: (c.x / 2, c.y / 2),
          lambda c: tuple(k * (0.85 + 0.5 * noise.noise(c * 1.9)) for k in TIERRA), "barro", (0, 0, 1))
    for lado in range(4):                             # hilada de piedra en la zanja, con huecos: todavía se está poniendo
        p.marco = Matrix.Rotation(lado * math.pi / 2, 4, "Z"); x = -2.1
        while x < 1.75:
            l = r.uniform(0.5, 0.85); h = r.uniform(0.26, 0.4)
            if r.random() > 0.14: p.bloque((x + l / 2, -2.1, h / 2), (l - 0.04, 0.42, h), giro=(0, 0, r.uniform(-0.05, 0.05)), foto="piedra", tono=r.uniform(0.85, 1.05), canto=0.05, ocultas={(2, -1)})
            x += l
    p.marco = None
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):  # estacas y soga
        p.viga((x * 2.72, y * 2.72, -0.05), (x * 2.76, y * 2.76, 0.95), 0.13, tono=NUEVA); atado(p, x * 2.75, y * 2.75, 0.72, 0.1)
    for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        p.tubo([((2.75 * (a[0] + (b[0] - a[0]) * t), 2.75 * (a[1] + (b[1] - a[1]) * t), 0.72 - 0.2 * math.sin(math.pi * t)), 0.026, 0.026) for t in (0, 0.25, 0.5, 0.75, 1)], liso(CUERDA), foto="paja", n=4)
    p.viga((0.9, -1.2, 0.12), (1.5, 0.5, 0.12), 0.08, tono=NUEVA); p.bloque((0.8, -1.5, 0.1), (0.34, 0.4, 0.06), giro=(0, 0, 0.34), foto="cal", canto=0.02, torcido=0.01, roto=0); pinta(p, HIERRO)      # pala en el suelo

def andamio(p):
    """Un tramo: cuatro parantes, dos largueros por lado, riostras y tablones en dos lados opuestos."""
    r = p.rnd; L = 2.92; H = TRAMO
    for x in (-L, L):
        for y in (-L, L):
            p.tubo([((x, y, -0.05), 0.085, 0.085), ((x, y, H), 0.075, 0.075)], tela_color(p, (0.66, 0.5, 0.33)), foto="madera", n=6, esc=0.7); atado(p, x, y, H - 0.16, 0.1)
    for s in (-1, 1):
        p.viga((-L - 0.25, s * L, H - 0.2), (L + 0.25, s * L, H - 0.2), 0.1, tono=NUEVA); p.viga((s * L, -L - 0.25, H - 0.1), (s * L, L + 0.25, H - 0.1), 0.1, tono=NUEVA)
        for t in (-1.5, 0, 1.5): p.viga((t, s * (L + 0.12), H - 0.1), (t, s * (L - 0.72), H - 0.1), 0.08, tono=NUEVA * 0.9)
        for i in range(3):                            # tablones disparejos
            y = s * (L - 0.06 - 0.22 * i); p.viga((-L - r.uniform(0.0, 0.3), y, H - 0.03), (L + r.uniform(0.0, 0.3), y, H - 0.03), 0.2, 0.05, tono=NUEVA * r.uniform(0.85, 1.05))
        p.viga((s * L, -s * L, 0.1), (s * L, s * L * 0.9, H - 0.15), 0.07, tono=NUEVA * 0.9)

def escalera(p):
    for x in (-0.28, 0.28): p.viga((x, -0.75, 0), (x, 0.0, TRAMO + 0.5), 0.085, tono=NUEVA)
    for k in range(6): t = (k + 0.6) / 6.4; p.viga((-0.34, -0.75 + 0.75 * t, (TRAMO + 0.5) * t), (0.34, -0.75 + 0.75 * t, (TRAMO + 0.5) * t), 0.06, tono=NUEVA * 1.05)

# los montones van a tamaño real, no a media escala: los carga la gente
def troncos(p):
    r = p.rnd
    for x, z in ((-0.22, 0.11), (0.0, 0.11), (0.22, 0.11), (-0.11, 0.3), (0.11, 0.3)):
        g = r.uniform(0.095, 0.115); y = r.uniform(-0.06, 0.06)
        p.tubo([((x, y - 0.5, z), g, g), ((x, y + 0.5, z), g * 0.93, g * 0.93)], tela_color(p, CORTEZA), foto="madera", n=7, esc=0.7)
        for s in (-1, 1): p.tubo([((x, y + s * 0.5, z), g, g), ((x, y + s * 0.505, z), 0.01, 0.01)], liso((0.95, 0.72, 0.45)), foto="cal", n=7, tapas=(False, True))
    for s in (-1, 1): p.viga((s * 0.36, -0.3, 0), (s * 0.36, -0.3, 0.3), 0.05, tono=NUEVA)

def sillares(p):
    r = p.rnd
    for x, y, z in ((-0.2, -0.25, 0), (0.2, -0.25, 0), (-0.2, 0.2, 0), (0.2, 0.22, 0), (-0.12, 0.0, 0.24), (0.22, -0.1, 0.24)):
        p.bloque((x, y, z + 0.12), (0.36, 0.4, 0.24), giro=(0, 0, r.uniform(-0.15, 0.15)), foto="piedra", tono=r.uniform(0.9, 1.1), canto=0.03, ocultas={(2, -1)})

def tablas(p):
    r = p.rnd
    for x in (-0.3, 0.3): p.viga((x, -0.25, 0.04), (x, 0.25, 0.04), 0.07, tono=0.9)
    for k in range(4):
        for j in range(3 if k < 3 else 2): d = r.uniform(-0.05, 0.05); p.viga((-0.55 + d, -0.17 + 0.17 * j, 0.1 + 0.05 * k), (0.55 + d, -0.17 + 0.17 * j + r.uniform(-0.02, 0.02), 0.1 + 0.05 * k), 0.155, 0.04, tono=NUEVA * r.uniform(0.85, 1.08))
    p.bloque((0.2, 0.0, 0.36), (0.3, 0.26, 0.16), giro=(0, 0, 0.4), foto="cal", canto=0.06, torcido=0.03, roto=0); pinta(p, (0.82, 0.7, 0.5))       # saco de clavos

# herramientas, en la mano derecha: la izquierda de la imagen. Las tres manos casi coinciden; se toma la del medio
MANO = V((-0.308, -0.075, 0.8))
def mango(p, largo): p.tubo([(MANO + V((0, 0.1, 0)), 0.017, 0.017), (MANO + V((0, -largo, 0)), 0.014, 0.014)], liso((0.72, 0.52, 0.32)), foto="madera", n=6, tapas=(True, True))
def martillo(p):
    mango(p, 0.26); p.bloque(MANO + V((0, -0.26, -0.005)), (0.062, 0.062, 0.15), foto="cal", canto=0.012, torcido=0.002, roto=0); pinta(p, (0.2, 0.19, 0.18))
def hacha(p):
    mango(p, 0.36); p.bloque(MANO + V((0, -0.34, -0.005)), (0.04, 0.07, 0.07), foto="cal", canto=0.008, torcido=0.002, roto=0); pinta(p, HIERRO)
    a, b = MANO + V((0, -0.34, -0.03)), MANO + V((0, -0.34, -0.15))
    for s in (-1, 1):                                 # la hoja se abre hacia el filo
        o = V((0.013 * s, 0, 0)); q = [a + o + V((0, 0.03, 0)), a + o - V((0, 0.03, 0)), b - V((0, 0.075, 0)), b + V((0, 0.07, 0))]
        p.cara([tuple(k) for k in (q if s < 0 else q[::-1])], "cal", (0.42, 0.42, 0.42))

PIEZAS = {"obra-cimientos": (cimientos, 231), "obra-andamio": (andamio, 232), "obra-escalera": (escalera, 233), "obra-troncos": (troncos, 234), "obra-sillares": (sillares, 235), "obra-tablas": (tablas, 236), "martillo": (martillo, 237), "hacha": (hacha, 238)}
bosque.MODELOS.update(PIEZAS)
def poner_herramienta(a, r, cual):
    o = bosque.crear(cual); b = a.pose.bones["hand_r"]; bpy.context.view_layer.update()
    o.matrix_world = a.matrix_world @ b.matrix @ b.bone.matrix_local.inverted() @ Matrix.Scale(r["alto"], 4); return o

if __name__ == "__main__":
    empezar()
    if sys.argv[-1] == "exportar":
        for n in PIEZAS: exportar_liviano(n, [bosque.crear(n)])
    else:
        foto_tenida()
        def pon(n, x, y, z=0, giro=0, e=1.0, alto=1.0): o = bosque.crear(n); o.location = (x, y, z); o.rotation_euler = (0, 0, giro); o.scale = (e, e, e * alto); return o
        for x, sube in ((-4.6, 0), (0, 0.42), (4.6, 1)):
            pon("obra-cimientos", x, 0, e=0.5)
            if sube:
                antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, "modelos", "casa-1.gltf"))
                for o in set(bpy.data.objects) - antes:
                    if o.parent is None: o.location = (x, 0, 0); o.scale = (0.5, 0.5, 0.5 * sube)
                h = 4.31 * sube; k = 0
                while h > 0.05: pon("obra-andamio", x, 0, k * TRAMO * 0.5, k * math.pi / 2, 0.5, min(1, h / TRAMO)); h -= TRAMO; k += 1
                pon("obra-escalera", x + 0.8, -1.5, e=0.5)
        pon("obra-troncos", -2.7, -0.9); pon("obra-sillares", -2.7, 0.3); pon("obra-tablas", -2.7, 1.2, giro=1.5)
        for i, (n, x, y, g, t, que) in enumerate((("rapido", -5.2, -2.2, 2.9, 0.4, "martillo"), ("fuerte", -0.6, -2.3, 3.3, 0.7, "martillo"), ("ojo", 3.7, -2.4, 2.6, 0.1, "hacha"))):
            a, r = hacer(n); poner(a, r, *trabajar(t, r)); a.pose.bones["carga"].scale = (0, 0, 0); a.location = (x, y, 0); a.rotation_euler = (0, 0, g); poner_herramienta(a, r, que)
        vista("obra", (9.5, -13.5, 8.2), (0, -0.2, 0.8), lente=58, ancho=1500, alto=800, muestras=64)
