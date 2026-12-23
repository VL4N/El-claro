"""Los edificios del pueblo con calidad para Unreal. La forma sale de edificios.py y pueblo.py; las piezas, de casas_detalladas.py.

Uso:  blender --background --python arte/blender/edificios_detallados.py -- [vista|cerca|exportar] [huerto|taller|enfermeria|atalaya|muralla|muralla-tramo|forja]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import casas, edificios, pueblo
import casas_detalladas as D
from casas_detalladas import *
from pueblo import LANZAS
from telas import tela, corazon, pendon, bandera, ropa, tenido

def pinta(p, color):
    """Colorea el último bloque liso, sin perder sus sombras."""
    t = p.trozos[-1][1]; t[:, :3] = np.clip(t[:, :1] * np.array(tinta(color), np.float32), 0, 1)

def hoja(p, a, b, ancho, color):
    """Hoja con nervadura, borde ondulado y caída. En los repollos (hojas anchas) agrega otra más chica hacia el centro."""
    a, b = V(a), V(b); d = b - a; l = d.cross(V((0, 0, 1))).normalized(); arriba = l.cross(d).normalized(); r = p.rnd; F = r.uniform(0, 99); repollo = ancho > 0.2; tinte = r.uniform(0.8, 1.1)
    for lado in (1, -1):
        P, U, T = [], [], []
        for i in range(8):
            t = i / 7; w = ancho / 2 * (math.sin(math.pi * min(1, t * 0.86 + 0.1)) ** (0.55 if repollo else 0.8)) * (1 if t < 1 else 0.3)
            for j in range(7):
                s = (j - 3) / 3; onda = 0.12 * ancho * ruido(V((t * 4, s * 2, F))) * abs(s) * 2; curva = ancho * (0.34 * s * s + (0.25 if repollo else -0.3) * t * t)
                c = a + d * t + l * s * w + arriba * (curva + onda + 0.0015 * lado); P.append(tuple(c)); U.append((c.x, c.y + c.z)); nervio = max(0, 1 - abs(s) / 0.12) + 0.45 * max(0, 1 - abs((t * 5 + abs(s) * 1.4) % 1 - 0.5) / 0.14) * (abs(s) > 0.1)
                k = tinte * (0.55 + 0.4 * t) * (1 + 0.22 * nervio) * (1 if lado > 0 else 0.75); T.append((color[0] * k + 0.1 * nervio * repollo, color[1] * k, color[2] * k, 0))
        p.rejilla(np.array(P).reshape(8, 7, 3), U, T, "cal", tuple(arriba * lado))
    if repollo and ancho > 0.205: g = a + d * 0.1 + V((0, 0, 0.03)); hoja(p, g, g + d * 0.6 + V((0, 0, 0.09)), min(0.2001, ancho * 0.8), tuple(c * 1.12 for c in color))

PIEZAS = {"huerto": (edificios.huerto, 61), "taller": (edificios.taller, 62), "enfermeria": (edificios.enfermeria, 63), "atalaya": (pueblo.atalaya, 71), "muralla": (pueblo.muralla, 72), "muralla-tramo": (pueblo.tramo, 73), "forja": (pueblo.forja, 74)}
VISTAS = {"atalaya": (((14, -15, 13), (0, 0, 5), 50), ((7.5, -12.5, 1.75), (0, 0, 5.4), 28)), "muralla-tramo": (((7, -9, 6), (0, 0, 1.3), 50), ((2.6, -5, 1.75), (0, 0, 1.4), 30))}
CERCA = {"huerto": ((3.6, -5.2, 2.2), (0, -0.6, 0.6), 32), "taller": ((3.2, -6, 1.75), (-0.1, 0, 1.4), 30), "enfermeria": ((3.6, -6.4, 1.75), (0, 0, 1.5), 30), "muralla": ((3.4, -6.4, 1.75), (-0.2, 0, 1.6), 30), "forja": ((2.9, -6.2, 1.75), (-0.2, 0, 2.5), 24)}

def aro(p, centro, u, w, a, b, r, color=(0.8, 0.82, 0.85)):
    """Aro de hierro en el plano (u, w), de medio ancho a y medio alto b."""
    P, U, T = [], [], []; u, w, c = V(u), V(w), V(centro); n = u.cross(w)
    for i in range(25):
        g = 2 * math.pi * i / 24; o = u * a * math.cos(g) + w * b * math.sin(g); s = (u * b * math.cos(g) + w * a * math.sin(g)).normalized()
        for j in range(11): h = 2 * math.pi * j / 10; P.append(tuple(c + o + (s * math.cos(h) + n * math.sin(h)) * r)); U.append((i / 24, j / 10)); T.append((*color, 0))
    P = np.array(P).reshape(25, 11, 3); k = P[:, :-1].mean(1); p.rejilla(P, U, T, "hierro", lambda m: m - V(k[np.argmin(((k - np.array(m)) ** 2).sum(1))]))

def colgar(p, v, z, d):
    """Cadena de hierro: una argolla abraza la viga, otra la pieza, y entre las dos van los eslabones."""
    z0, z1, arriba = v.z, z, V((0, 0, 1)); lado = d.cross(arriba); R = 0.115
    for q in (z0, z1): aro(p, (v.x, v.y, q), lado, arriba, R, R, 0.013)
    alto = z0 - z1 - 2 * R; n = max(1, round(alto / 0.075)); paso = alto / n
    for i in range(n): aro(p, (v.x, v.y, z1 + R + paso * (i + 0.5)), d if i % 2 == 0 else lado, arriba, 0.03, paso / 2 + 0.012, 0.009)

def fuelle(p):
    """Dos tablas en forma de gota, cuero plegado que cierra todo alrededor, mangos, boquilla de hierro y dos caballetes."""
    alto = lambda x: 0.28 - 0.15 * (x + 0.75); n = 72; borde = []
    for i in range(n + 1):
        g = 2 * math.pi * i / n; x = -0.15 + 0.6 * math.cos(g); k = (x + 0.75) / 1.2; borde.append((x, math.copysign(0.33 * abs(math.sin(g)) ** 0.8 * (1 - 0.45 * k) + 0.07 * suave(0.5, 1, k) * abs(math.sin(g)) ** 0.3, math.sin(g)) if i % (n // 2) else 0))
    def gota(perfil, mat, color):
        P, U, T = [], [], []
        for s, a, b, luz in perfil:
            for x, y in borde:
                x = -0.15 + (x + 0.15) * s; y *= s; c = V((x, y, alto(x) * a + b)); q = 1 + 0.2 * ruido(c * 6) + 0.12 * ruido(V((x * 3, y * 40, 5))) * (mat == "madera"); P.append(tuple(c)); U.append((y / 0.5 + 0.3, x / 2) if mat == "madera" else (x, y + c.z)); T.append((*[min(1, k * luz * q) for k in color], 0))
        p.rejilla(np.array(P).reshape(len(perfil), n + 1, 3), U, T, mat, lambda m: V((m.x + 0.15, m.y, 0)) if mat == "cal" else m - V((m.x, m.y, math.copysign(alto(m.x), m.z))))
    pliegues = 5; gota([(0.95 - 0.13 * (0.5 - 0.5 * math.cos(2 * math.pi * pliegues * t)), 2 * t - 1, 0, 0.45 + 0.55 * (0.5 + 0.5 * math.cos(2 * math.pi * pliegues * t))) for t in [i / 50 for i in range(51)]], "cal", tinta((0.36, 0.25, 0.17)))
    for s in (-1, 1):
        gota([(0.02, s, -0.03, 0.9), (0.6, s, -0.03, 0.9), (0.98, s, -0.03, 0.8), (1.03, s, -0.02, 0.8), (1.03, s, 0.02, 0.9), (0.98, s, 0.03, 1), (0.6, s, 0.03, 1), (0.02, s, 0.03, 1)], "madera", (0.56, 0.39, 0.26))
        p.viga((-0.55, 0, 0.27 * s + 0.045 * s), (-1.15, 0, 0.36 * s + 0.045 * s), 0.07)
        for i in range(2, n, 4): x, y = borde[i]; p.bulto((x, y, alto(x) * s), (0.03, 0.03, 0.03), (0, 0, 0), "hierro", (0.8, 0.82, 0.85), 1)
    p.viga((0.36, 0, 0), (0.56, 0, 0), 0.2)           # taco donde entra la boquilla
    P, U, T = [], [], []
    for x, r in ((0.5, 0.075), (0.56, 0.075), (0.57, 0.06), (0.9, 0.05), (1.3, 0.04)):
        for j in range(21): h = 2 * math.pi * j / 20; P.append((x, r * math.cos(h), r * math.sin(h))); U.append((x, j / 20)); T.append((0.8, 0.82, 0.85, 0))
    p.rejilla(np.array(P).reshape(5, 21, 3), U, T, "hierro", lambda m: V((0, m.y, m.z)))
    for x in (-0.45, 0.2):
        z = -alto(x) - 0.075; p.viga((x, -0.32, z), (x, 0.32, z), 0.08)
        for s in (-1, 1): p.viga((x, s * 0.3, -0.75), (x, s * 0.24, z), 0.08)
        p.viga((x, -0.27, -0.55), (x, 0.27, -0.55), 0.05)

def tubo(p, a, b, tramos, mat, color, lados=14, comba=0.0, giro=0.0, veta=0.0):
    """Pieza torneada de a hacia b. tramos: (distancia desde a, medio ancho, medio espesor). Con 4 lados sale una hoja con nervio."""
    a, b = V(a), V(b); d = (b - a).normalized(); L = (b - a).length; u = d.cross(V((0, 1, 0))).normalized(); w = d.cross(u); u, w = u * math.cos(giro) + w * math.sin(giro), w * math.cos(giro) - u * math.sin(giro); P, U, T = [], [], []; F = p.rnd.uniform(0, 99); ejes = []
    for s, ra, rb in tramos:
        c = a + d * s + (u * math.sin(math.pi * s / L) + w * math.sin(2.2 * math.pi * s / L) * 0.4) * comba; ejes.append(c)
        for j in range(lados + 1):
            h = 2 * math.pi * j / lados; z = ruido(V((math.cos(h) * 1.5 + F, math.sin(h) * 1.5, s * 1.6))) + 0.6 * ruido(V((math.cos(h) * 5, math.sin(h) * 5 + F, s * 3))); q = 1 + 0.05 * veta * z; k = 0.92 + 0.22 * z
            P.append(tuple(c + u * ra * q * math.cos(h) + w * rb * q * math.sin(h))); U.append((0.03 + 0.28 * j / lados, F + s / 2)); T.append((*[min(1, k * x) for x in color], 0))
    E = np.array([tuple(c) for c in ejes]); p.rejilla(np.array(P).reshape(len(tramos), lados + 1, 3), U, T, mat, lambda m: m - V(E[np.argmin(((E - np.array(m)) ** 2).sum(1))]))

def lancero(p, rnd):
    """Armero con patas cruzadas y clavijas, y cinco lanzas distintas apoyadas de verdad en él."""
    r = random.Random(5); hierro = (0.85, 0.87, 0.9); cuero = tinta((0.31, 0.21, 0.14))
    for x in (0.75, 2.35):
        p.viga((x, -1.35, 0), (x, -1.35, 1.2), 0.1); p.viga((x, -1.62, 0.05), (x, -0.98, 0.05), 0.1); p.viga((x, -1.02, 0.08), (x, -1.32, 0.6), 0.06)
    p.viga((0.62, -1.35, 1.1), (2.48, -1.35, 1.1), 0.1); p.viga((0.75, -1.35, 0.35), (2.35, -1.35, 0.35), 0.07)
    for x0, x1, dd, largo in LANZAS:
        pie, punta = pueblo.apoyo(x0, x1, dd, largo, 0.044); eje = (punta - pie).normalized(); en = lambda s: pie + eje * s
        for s in (-1, 1): x = x0 + (x1 - x0) * 0.55 + s * 0.055; p.viga((x, -1.37, 1.12), (x, -1.52, 1.17), 0.028)      # clavijas: que no resbale de lado
        n = 36; tubo(p, pie, punta, [(0, 0.004, 0.004)] + [(largo * i / n, 0.022 - 0.005 * i / n, 0.022 - 0.005 * i / n) for i in range(n + 1)], "madera", [r.uniform(0.85, 1.3) * k for k in (0.62, 0.45, 0.3)], 14, r.uniform(-0.014, 0.014), r.uniform(0, 6), 1)
        tubo(p, pie, punta, [(-0.02, 0.003, 0.003), (0.03, 0.02, 0.02), (0.1, 0.026, 0.026), (0.102, 0.021, 0.021)], "hierro", hierro)                   # regatón
        for s0, vueltas in ((largo - 0.2, 6), (largo * 0.5, 13)):                                                                                        # amarre bajo la hoja y empuñadura
            tubo(p, en(0), punta, [(s0 + 0.012 * (i / 6), *([0.0235 + 0.0035 * abs(math.sin(math.pi * i / 6))] * 2)) for i in range(vueltas * 6 + 1)], "cal", [k * r.uniform(0.7, 1.2) for k in cuero])
        A, H = r.uniform(0.032, 0.05), r.uniform(0.24, 0.36); g = r.uniform(-0.5, 0.5); q = largo - 0.12
        tubo(p, pie, punta, [(q, 0.018, 0.018), (q + 0.002, 0.024, 0.024), (q + 0.02, 0.024, 0.024), (q + 0.022, 0.022, 0.022), (largo + 0.03, 0.013, 0.013)], "hierro", hierro)      # cubo de la hoja
        tubo(p, pie, punta, [(largo + H * t, max(0.0015, A * math.sin(math.pi * min(1, 0.1 + 0.9 * t ** 0.62)) ** 0.85), 0.011 * (1 - t) + 0.001) for t in [i / 24 for i in range(25)]], "hierro", hierro, 4, 0, g)

def relleno(p, nombre):
    """Núcleo oscuro dentro de los muros, para que no pase la luz por las juntas."""
    for c, t in {"taller": (((0, 2.37, 1.2), (4.7, 0.2, 2.3)), ((-2.37, 0.5, 0.88), (0.2, 3.0, 1.7))), "forja": (((-0.75, 0.95, 4.4), (0.5, 0.5, 2.2)),), "muralla-tramo": (((0, 0, 1.02), (5.8, 0.24, 2.0)),), "muralla": (((-0.35, 0.9, 1.25), (2.9, 2.2, 2.4)),)}.get(nombre, ()):
        p.d.piedra(c, t, (0, 0, 0), TODAS, (), (0.3, 0.27, 0.24), 0, 0, -9)

def hacer(nombre):
    empezar(); f, sem = PIEZAS[nombre]; r = random.Random(sem)
    for m in (casas, edificios, pueblo): m.pared, m.dos_aguas, m.en_punta, m.barril, m.zocalo, m.tela, m.hoja, m.pinta, m.corazon = D.pared, D.dos_aguas, D.en_punta, D.barril, D.zocalo, tela, hoja, pinta, corazon
    pueblo.colgar, pueblo.fuelle, pueblo.lancero, pueblo.bandera, edificios.pendon, edificios.ropa = colgar, fuelle, lancero, bandera, pendon, ropa
    p = CasaDetallada(r, nombre + "-detallada"); p.marco = None; p.encalada = False; f(p, r); p.marco = None; relleno(p, nombre); largo, fondo = (3.4, 0.4) if nombre == "muralla-tramo" else (2.8, 2.8)
    for _ in range(90):                               # hierba al borde del solar
        a, b = r.uniform(-1, 1), r.choice((-1, 1)); v = V((a * largo, b * (fondo + abs(r.gauss(0, 0.07))), 0)) if largo != fondo or r.random() < 0.5 else V((b * (largo + r.gauss(0, 0.06)), a * fondo, 0))
        p.d.hierba(v, r.randrange(8, 20), r.uniform(0.1, 0.3))
    return p.terminar()

if __name__ == "__main__":
    modo, n = sys.argv[-2:]; lejos, cerca = VISTAS.get(n) or (((9.2, -9.8, 8.6), (0, 0, 1.5), 50), CERCA[n]); entregar(hacer(n), n + "-detallada", modo, lejos, cerca)
