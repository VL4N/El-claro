"""Las luces del pueblo: hoguera, antorcha, candil de edificio y farol de puerta.

Uso:  blender --background --python arte/blender/luces.py -- [exportar|vista]
Los modelos van apagados: la llama la pone el juego (en Unreal, un sistema de partículas) en el punto que dice LLAMAS.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bosque import *

# dónde nace la llama de cada pieza, en metros (x, y, z de Blender). El juego repite estos números en LUCES.
LLAMAS = {"hoguera": (0, 0, 0.12), "antorcha": (0, 0, 1.98), "candil": (0, 0, 1.2), "farol": (0.62, 0, 2.28)}
HIERRO = (0.1, 0.095, 0.09); PALO = (0.42, 0.32, 0.22)

def piedra(p, centro, radio):
    s = p.rnd.uniform(0, 99); cortes = [(al_azar(p.rnd), p.rnd.uniform(0.65, 0.92)) for _ in range(8)]
    def deforma(d): return min([1.0] + [h / d.dot(n) for n, h in cortes if d.dot(n) > 0])
    def color(c, d):                                  # tiznada del lado del fuego
        k = 0.78 + 0.2 * noise.noise(c * 3 + V((s, 0, 0))); hollin = suave(0.95, 0.6, math.hypot(c.x, c.y)) * 0.7; return (k * (1 - hollin), k * 0.97 * (1 - hollin), k * 0.9 * (1 - hollin))
    p.bola(centro, radio, deforma, color, "piedra", 1, 0.55)

def leno(p, a, b, r, quemado):
    """Leño de a hasta b. `quemado(c)`: 0 madera sana, 1 carbón."""
    base = tela_color(p, CORTEZA); a, b = V(a), V(b)
    def color(c, t, v): q = quemado(c); m = base(c, t, v); return tuple(x * (1 - q) + 0.03 * q for x in m)
    p.tubo([(a, r * 0.95, r * 0.95), (a.lerp(b, 0.5), r, r), (b, r * 0.8, r * 0.8)], color, foto="madera", n=7, esc=0.7)

def hoguera(p):
    r = p.rnd; n = 11
    for i in range(n):
        a = 2 * math.pi * i / n + r.uniform(-0.08, 0.08); d = r.uniform(0.82, 0.9); piedra(p, (d * math.cos(a), d * math.sin(a), 0.08), (r.uniform(0.2, 0.26), r.uniform(0.2, 0.26), r.uniform(0.16, 0.23)))
    def ceniza(c, t=0, v=0): k = 0.1 + 0.28 * max(0, 0.5 + noise.noise(c * 5)) * suave(0.15, 0.7, math.hypot(c.x, c.y)); return (k, k * 0.97, k * 0.93)
    p.tubo([((0, 0, 0.0), 0.82, 0.82), ((0, 0, 0.05), 0.55, 0.55), ((0, 0, 0.1), 0.08, 0.08)], ceniza, foto="cal", n=14, tapas=(False, True))
    for i in range(7):                                # leños apoyados en punta
        a = 2 * math.pi * i / 7 + r.uniform(-0.15, 0.15); l = r.uniform(0.5, 0.6); leno(p, (l * math.cos(a), l * math.sin(a), 0.04), (-0.09 * math.cos(a), -0.09 * math.sin(a), r.uniform(0.72, 0.9)), r.uniform(0.055, 0.075), lambda c: suave(0.05, 0.4, c.z))
    for a, x in ((0.4, 0.28), (1.9, -0.25)):          # y dos echados
        d = V((math.cos(a), math.sin(a), 0)) * 0.48; o = V((-math.sin(a) * x, math.cos(a) * x, 0.12)); leno(p, o - d, o + d, 0.075, lambda c: suave(0.5, 0.2, math.hypot(c.x, c.y)))

def poste(p, alto, r, n=6): p.tubo([((0, 0, -0.1), r * 1.2, r * 1.2), ((0.015, 0.01, alto * 0.5), r, r), ((0, 0, alto), r * 0.9, r * 0.9)], tela_color(p, PALO), foto="madera", n=n, esc=0.7)
def calces(p, n, lejos):
    for i in range(n): a = 2 * math.pi * i / n + p.rnd.uniform(-0.2, 0.2); q = p.rnd.uniform(0.1, 0.14); p.bola((lejos * math.cos(a), lejos * math.sin(a), 0.05), (q, q, q * 0.8), lambda d: 0.95, lambda c, d: (0.75, 0.73, 0.67), "piedra", 1, 0.55)
def soga(p, z, r): p.tubo([((0, 0, z - 0.05), r, r), ((0, 0, z), r * 1.18, r * 1.18), ((0, 0, z + 0.05), r, r)], liso((0.62, 0.52, 0.36)), foto="paja", n=6)

def antorcha(p):
    poste(p, 1.6, 0.055); calces(p, 4, 0.13); soga(p, 1.1, 0.062)
    brea = lambda c, t, v: (0.16, 0.11, 0.07) if c.z < 1.75 else (0.05, 0.04, 0.035)
    p.tubo([((0, 0, 1.52), 0.06, 0.06), ((0, 0, 1.64), 0.105, 0.105), ((0, 0, 1.86), 0.115, 0.115), ((0, 0, 1.97), 0.07, 0.07)], brea, foto="cal", n=8)
    for i in range(4):                                # canasta de hierro
        a = math.pi / 4 + i * math.pi / 2; c, s = math.cos(a), math.sin(a); p.tubo([((0.06 * c, 0.06 * s, 1.5), 0.013, 0.013), ((0.16 * c, 0.16 * s, 1.72), 0.013, 0.013), ((0.18 * c, 0.18 * s, 2.0), 0.01, 0.01)], liso(HIERRO), foto="cal", n=4)
    p.tubo([((0, 0, 1.76), 0.172, 0.172), ((0, 0, 1.8), 0.176, 0.176)], liso(HIERRO), foto="cal", n=8)

def jaula(p, x, z, g):
    """Farol de hierro sin vidrio, con la base en z. `g` es el medio ancho."""
    q = math.sqrt(2) * g; h = g * 2.5
    p.tubo([((x, 0, z - 0.03), q * 1.1, q * 1.1), ((x, 0, z + 0.02), q * 1.1, q * 1.1)], liso(HIERRO), foto="cal", n=4)
    for i in range(4): a = i * math.pi / 2; c, s = q * math.cos(a), q * math.sin(a); p.tubo([((x + c, s, z), 0.014, 0.014), ((x + c, s, z + h), 0.014, 0.014)], liso(HIERRO), foto="cal", n=4)
    p.tubo([((x, 0, z + h), q * 1.3, q * 1.3), ((x, 0, z + h + g * 0.9), q * 0.35, q * 0.35), ((x, 0, z + h + g * 1.2), q * 0.3, q * 0.3)], liso(tuple(k * 1.4 for k in HIERRO)), foto="cal", n=4)
    p.tubo([((x, 0, z), 0.035, 0.035), ((x, 0, z + 0.09), 0.03, 0.03)], liso((0.85, 0.78, 0.6)), foto="cal", n=6)          # la vela

def candil(p):
    poste(p, 1.08, 0.05); calces(p, 3, 0.11); soga(p, 0.8, 0.058); jaula(p, 0, 1.11, 0.1)

def farol(p):
    poste(p, 3.0, 0.085, 7); calces(p, 5, 0.19); soga(p, 2.72, 0.092); soga(p, 2.05, 0.092)
    p.viga((-0.2, 0, 2.82), (0.82, 0, 2.82), 0.09); p.viga((0.04, 0, 2.1), (0.5, 0, 2.78), 0.07)
    p.tubo([((0.62, 0, 2.8), 0.012, 0.012), ((0.62, 0, 2.6), 0.012, 0.012)], liso(HIERRO), foto="cal", n=4); jaula(p, 0.62, 2.16, 0.15)

MODELOS = {"hoguera": (hoguera, 201), "antorcha": (antorcha, 202), "candil": (candil, 203), "farol": (farol, 204)}
def crear(n):
    f, semilla = MODELOS[n]; p = Planta(random.Random(semilla), n); p.marco = None; f(p); o = p.objeto(); print("LISTO", n, sum(len(q.vertices) - 2 for q in o.data.polygons)); return o

if __name__ == "__main__":
    empezar()
    if sys.argv[-1] == "exportar":
        for n in MODELOS: exportar_liviano(n, [crear(n)])
    else:
        for n, x in zip(MODELOS, (-1.9, 0.0, 1.1, 2.2)): crear(n).location = (x, 0, 0)
        persona(-0.75, 0.6)
        vista("luces", (0.4, -8.5, 3.6), (0.4, 0, 1.35), lente=48, ancho=1400, alto=800, muestras=64)
