"""El vivero con calidad para Unreal: mismas medidas y mismo reparto que vivero.py, con cada material hecho geometría.

Uso:  blender --background --python arte/blender/vivero_detallado.py -- [vista|cerca|exportar]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from luces_detalladas import *
from telas import pano, tenido

def suelo(p):
    """Tierra pisada: más clara y lisa en los pasillos, con los bordes que se pierden en el pasto."""
    n = 230; x = np.linspace(-2.9, 2.9, n); X, Y = np.meshgrid(x, x, indexing="ij"); P = np.stack([X, Y, 0 * X], 2); borde = np.maximum(np.abs(X), np.abs(Y)) + 0.16 * perlin(P * 1.7) + 0.05 * perlin(P * 7); d = paso(2.82, 2.55, borde); P[..., 2] = d * (0.020 + 0.010 * perlin(P * 1.6 + 4) + 0.005 * perlin(P * 9) + 0.0022 * perlin(P * 30)) - 0.012 * (1 - d); k = (1.18 + 0.14 * perlin(P * 1.3) + 0.08 * perlin(P * 12)) * (0.85 + 0.15 * d); T = np.stack([np.minimum(k, 1.6), k * 0.95, k * 0.86, 0.55 * paso(0.95, 0.4, d) + 0.25 * np.clip(perlin(P * 2.2), 0, 1)], 2)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"); vive = (borde[:-1, :-1] < 2.88).ravel(); q = (i * n + j).ravel()[vive]; q = np.stack([q, q + n, q + n + 1, q + 1], 1); usa, nuevo = np.unique(q, return_inverse=True); p.sumar(P.reshape(-1, 3)[usa], T.reshape(-1, 4)[usa], nuevo.reshape(-1, 4), (P.reshape(-1, 3)[q][..., :2] / 2).reshape(-1, 2), "tierra")
    r = p.rnd
    for _ in range(70):                               # cascote suelto, fuera de los canteros
        a, b = r.uniform(-2.6, 2.6), r.uniform(-2.7, 1.1); t = r.uniform(0.014, 0.045)
        if all(abs(a - c) > 0.68 for c in (-1.75, 0.05, 1.8)) or b > 0.7: roca(p, r, (a, b, 0.018 + t * 0.15), (t * 1.5, t, t * 0.8), (0, 0, r.uniform(0, 6)), 5, TONOS[r.randrange(5)], 0, 0.1, 0.007)

ALTO_T = 0.30
def cantero(p, x, y0, y1, ancho):
    """Cajón de tablas con estacas en las esquinas y tierra negra con terrones."""
    g = ancho / 2; r = p.rnd
    for s in (-1, 1):
        for z in (0.085, 0.262): tabla(p, (x + s * g, y0 - 0.02, z), (x + s * g, y1 + 0.02, z + r.uniform(-0.006, 0.006)), 0.170, 0.045, r.uniform(0.75, 1.0))
    for y in (y0, y1):
        for z in (0.085, 0.262): tabla(p, (x - g + 0.03, y, z), (x + g - 0.03, y, z + r.uniform(-0.006, 0.006)), 0.170, 0.045, r.uniform(0.75, 1.0))
    for s in (-1, 1):
        for y, e in ((y0, 1), (y1, -1)): p.viga((x + s * (g - 0.055), y + e * 0.055, -0.02), (x + s * (g - 0.055), y + e * 0.055, 0.42 + r.uniform(-0.03, 0.03)), 0.078)
    m, n = 90, round((y1 - y0) / 0.0125); F = r.uniform(0, 50); X, Y = np.meshgrid(np.linspace(x - g + 0.01, x + g - 0.01, m), np.linspace(y0 + 0.01, y1 - 0.01, n), indexing="ij"); P = np.stack([X, Y, 0 * X + F], 2); terron = np.abs(perlin(P * 13)); z = 0.020 * perlin(P * 4) + 0.030 * terron + 0.010 * perlin(P * 34) + 0.005 * perlin(P * 75); lomo = 0.018 * np.cos((X - x) / g * 2 * np.pi); P[..., 2] = ALTO_T - 0.02 + z - lomo; k = 0.40 + 1.9 * z + 0.05 * perlin(P * 6); T = np.stack([k, k * 0.90, k * 0.80, 0 * k], 2); p.rejilla(P, (P[..., :2] / 1.3).reshape(-1, 2), T.reshape(-1, 4), "tierra", (0, 0, 1))
    for _ in range(int(26 * (y1 - y0))): t = r.uniform(0.010, 0.026); roca(p, r, (x + r.uniform(-0.9, 0.9) * g, r.uniform(y0 + 0.08, y1 - 0.08), ALTO_T + t * 0.1), (t * 1.4, t, t * 0.8), (0, 0, r.uniform(0, 6)), 5, (0.45, 0.38, 0.32) if r.random() < 0.7 else TONOS[2], 0, 0, 0.005, False, 12)
    for _ in range(9): a, b = r.choice((-1, 1)) * g * r.uniform(1.06, 1.14), r.uniform(y0, y1); p.mata((x + a, b, 0.012), r.randrange(8, 18), r.uniform(0.07, 0.2), p.az)
def tabla(p, a, b, ancho, grueso, tono=0.9):
    """Tabla de canto o acostada. viga() toma el grosor hacia el lado y el ancho hacia arriba: aquí se dice cuál es cuál."""
    p.viga(a, b, *((grueso, ancho)), tono=tono) if abs(b[2] - a[2]) < abs(b[0] - a[0]) + abs(b[1] - a[1]) else p.viga(a, b, ancho, grueso, tono=tono)
def tabla_plana(p, a, b, ancho, grueso, tono=0.9): p.viga(a, b, ancho, grueso, tono=tono)

def pinito(p, x, y, z, h):
    """Pino de vivero: guía derecha, pisos de ramas cortas y brotes claros en las puntas."""
    az = p.az; O = np.array([x, y, z]); C, R = suavizar(O + np.array([[0, 0, -0.04], [0.004, 0, h * 0.3], [az.normal(0, 0.01), az.normal(0, 0.01), h * 0.7], [az.normal(0, 0.008), 0, h]]), np.array([0.017, 0.014, 0.008, 0.002]) * (0.45 + 0.6 * h), 0.02); rama(p, C, R, (0.86, 0.66, 0.50), 12, 0.3); eje = lambda t: np.array([np.interp(t * h, C[:, 2] - z, C[:, k]) for k in range(3)]); A, B_, T = [], [], []; pisos = int(5 + 7 * h); verde = np.array([0.40, 0.68, 0.29]) * az.uniform(0.9, 1.12)
    for i in range(pisos):
        t = 0.10 + 0.82 * i / (pisos - 1); m = 5; l = h * (0.36 * (1 - t) ** 0.8 + 0.07)
        for j in range(m):
            a = j * 6.283 / m + i * 1.1 + az.normal(0, 0.15); d = unidad(np.array([math.cos(a), math.sin(a), 0.15 + 0.75 * t + az.normal(0, 0.08)])); q = l * az.uniform(0.8, 1.15); o = eje(t + az.normal(0, 0.012)); lat = np.array([-math.sin(a), math.cos(a), 0]); sube = np.array([0, 0, 0.12 * q]); A += [o, o + d * q * 0.5]; B_ += [o + d * q * 0.52, o + d * q + sube]; T += [verde * 0.75, verde * 1.05]
            for e in (0.35, 0.58, 0.78):
                for s in (-1, 1): k = o + d * q * e; A.append(k); B_.append(k + unidad(d * 0.8 + lat * s * 0.8 + [0, 0, 0.12]) * q * 0.40 * (1.15 - e)); T.append(verde * (0.75 + 0.4 * e))
    A.append(eje(0.86)); B_.append(eje(1.0) + [0, 0, 0.03]); T.append(verde * 1.25); A.append(eje(0.05)); B_.append(eje(0.86)); T.append(verde * 0.7); A, B_, T = np.array(A), np.array(B_), np.array(T); palo(p, A[:-1], B_[:-1], 0.0016); agujas(p, A, B_, 430, 0.022 + 0.012 * h, T, az)

def roblecito(p, x, y, z, h):
    """Roble joven: tallo fino con unas pocas ramas y hojas grandes, lobuladas."""
    az = p.az; O = np.array([x, y, z]); t = np.linspace(0, 1, 7); C = O + np.stack([0.03 * h * np.sin(t * 4 + az.uniform(0, 6)), 0.03 * h * np.sin(t * 3 + az.uniform(0, 6)), -0.04 + (h * 0.92 + 0.04) * t], 1); C[:, :2] += O[:2] - C[0, :2]; R0 = 0.006 + 0.010 * h; Q, R = suavizar(C, R0 * (1 - 0.8 * t), 0.02); rama(p, Q, R, (0.80, 0.74, 0.64), 12, 0.3); A, D = [], []; nr = int(4 + 9 * h); g0 = az.uniform(0, 6)
    for i in range(nr):
        e = 0.32 + 0.62 * i / (nr - 1); o = np.array([np.interp(e, t, C[:, k]) for k in range(3)]); a = g0 + i * 2.39996; l = h * (0.34 * (1.15 - e) + 0.05) * az.uniform(0.85, 1.2); d = unidad(np.array([math.cos(a), math.sin(a), 0.55 + 0.5 * e])); s = np.linspace(0, 1, 5)[:, None]; q = o + d * l * s - np.array([0, 0, 1]) * 0.10 * l * s ** 2; Qr, Rr = suavizar(q, R0 * 0.42 * (1 - 0.7 * s[:, 0]), 0.03); rama(p, Qr, Rr, (0.78, 0.72, 0.55), 7, 0)
        for u in np.linspace(0.35, 1.0, max(3, int(2 + l / 0.045))): A.append([np.interp(u, s[:, 0], q[:, k]) for k in range(3)]); D.append(d)
    for u in np.linspace(0.55, 1, 4): A.append([np.interp(u, t, C[:, k]) for k in range(3)]); D.append(np.array([0, 0, 1.0]))
    A, D = np.repeat(np.array(A), 3, 0), np.repeat(np.array(D), 3, 0); m = len(A); lado = unidad(az.normal(size=(m, 3))); lado = unidad(lado - D * (lado * D).sum(1)[:, None]); Dh = unidad(lado + D * az.uniform(0.2, 0.9, (m, 1)) + [0, 0, -0.10]); N = unidad(np.array([0, 0, 1.0]) + az.normal(0, 0.35, (m, 3))); N = unidad(N - Dh * (N * Dh).sum(1)[:, None]); claro = az.random((m, 1)) ** 2
    hojas(p, A, Dh, N, (0.052 + 0.045 * h) * az.uniform(0.7, 1.2, m), (np.array([0.44, 0.66, 0.19]) * (1 - claro) + np.array([0.70, 0.86, 0.28]) * claro) * az.uniform(0.85, 1.12, (m, 1)), ROBLE, az)

def maceta(p, x, y, z, r, h, llena=True, acostada=None):
    """Maceta torneada: labio grueso, pared con espesor, desconches y tierra adentro."""
    az = p.az; F = az.uniform(0, 90); perfil = [(0.02, 0.0), (0.60, 0.0), (0.67, 0.012), (0.69, 0.04), (0.80, 0.42), (0.925, 0.80), (0.935, 0.815), (1.07, 0.822), (1.09, 0.84), (1.10, 0.96), (1.08, 0.99), (1.03, 1.0), (0.97, 0.99), (0.95, 0.96), (0.86, 0.72), (0.62, 0.07), (0.02, 0.06)]
    e, w = zip(*perfil); s = np.linspace(0, len(e) - 1, 16 * (len(e) - 1) // 2 + 1); e, w = np.interp(s, range(len(e)), e), np.interp(s, range(len(w)), w); g = np.linspace(0, 2 * np.pi, 73)[None]; E = np.repeat(e[:, None], 73, 1); W = np.repeat(w[:, None], 73, 1); Q = np.stack([np.cos(g) * E, np.sin(g) * E, W * 1.7], 2) * r; falta = np.clip(perlin(Q * 26 + F) - 0.42, 0, 1) * np.clip((W - 0.78) / 0.2, 0, 1) * (E > 0.96); E = E * (1 + 0.008 * np.sin(g * 2 + F) + 0.006 * perlin(Q * 12 + F)) - 0.16 * falta; P = np.stack([np.cos(g) * E * r, np.sin(g) * E * r, (W - 0.10 * falta) * h], 2); P[:, -1] = P[:, 0]
    largo = np.concatenate([[0], np.cumsum(np.hypot(np.diff(e) * r, np.diff(w) * h))]); o = az.random(2); U = np.stack(np.broadcast_arrays(g * max(1, round(2 * math.pi * r / 0.4)) / (2 * np.pi) + o[0], largo[:, None] / 0.4 + o[1]), 2); k = az.uniform(0.82, 1.12) * (1 - 0.35 * paso(0.20, 0.0, W) * (E > 0.5)) * (1 + 0.5 * np.clip(falta * 4, 0, 1)); dentro = (s > 12.5)[:, None]; k = np.where(dentro, k * 0.62, k); T = np.stack([k, k * az.uniform(0.94, 1.05), k * az.uniform(0.9, 1.1), 0 * k], 2)
    M = Matrix.Translation((x, y, z)) @ (Matrix.Rotation(acostada, 4, "Z") @ Matrix.Rotation(math.radians(98), 4, "Y") if acostada is not None else Matrix.Identity(4)); viejo = p.marco; p.marco = M; mitad = int((s <= 11.6).sum()); lim = np.searchsorted(s, 11.6)
    p.rejilla(P[:lim + 1], U[:lim + 1].reshape(-1, 2), T[:lim + 1].reshape(-1, 4), "terracota", lambda c: V((c.x, c.y, 0)) if c.z > 0.01 else V((0, 0, -1))); p.rejilla(P[lim:], U[lim:].reshape(-1, 2), T[lim:].reshape(-1, 4), "terracota", lambda c: V((-c.x, -c.y, 0.2 * r)))
    if llena: q = np.linspace(0.01, 0.94, 22)[:, None]; P = np.stack([q * r * np.cos(g), q * r * np.sin(g), 0 * g * q], 2); b = perlin(P * 40 + F); P[..., 2] = h * 0.90 + 0.007 * b + 0.012 * np.abs(perlin(P * 18 + F)); P[:, -1] = P[:, 0]; k = 0.42 + 0.14 * b; p.rejilla(P, (P[..., :2] / 1.2).reshape(-1, 2), np.stack([k, k * 0.9, k * 0.8, 0 * k], 2).reshape(-1, 4), "tierra", (0, 0, 1))
    p.marco = viejo

def tunel(p):
    """Aros de vara verde clavados en el cantero y un lienzo encima, recogido adelante para airear los brotes."""
    cx, az = -1.75, p.az; ys = (-2.3, -1.6, -0.9, -0.2, 0.45); t = np.linspace(0, 1, 11)
    for y in ys: C = np.stack([cx - 0.55 * np.cos(np.pi * t), y + 0.012 * np.sin(t * 7 + y), 0.24 + 0.84 * np.sin(np.pi * t)], 1); C, R = suavizar(C, 0.0125 * (1 + 0.12 * np.sin(t * 9 + y * 5)), 0.02); rama(p, C, R, (0.92, 0.80, 0.58), 14, 0.25)
    def punto(a, b): y = -1.0 + 1.52 * b; cerca = min(abs(y - q) for q in ys); hunde = 0.050 * (1 - math.exp(-(cerca / 0.17) ** 2)) * math.sin(math.pi * a) ** 0.5; onda = 0.009 * ruido(V((a * 9, y * 2.2, 3))) + 0.006 * math.sin(a * 60 + 3 * math.sin(y * 5)) * math.exp(-(cerca / 0.10) ** 2) * (0.4 + math.sin(math.pi * a)); k = 1 - hunde + onda; q = abs(2 * a - 1); pie = suave(0.70, 0.90, q); ancho = (0.575 * k) * (1 - pie) + (0.612 + 0.003 * math.sin(y * 13)) * pie; x = math.cos(math.pi * a); x = x * (1 - pie) + math.copysign(1, x) * pie; return V((cx - ancho * x, y, 0.265 + 0.835 * k * math.sin(math.pi * a) - 0.065 * suave(0.85, 1, q)))
    P = np.array([[tuple(punto(i / 60, j / 50)) for j in range(51)] for i in range(61)]); lienzo = tenido((0.94, 0.91, 0.82)); pano(p, P, lambda a, b: np.array(lienzo) * (1 - 0.30 * suave(0.12, 0, min(a, 1 - a))), ("b1",), 0.0, 0.0016, 1, 11)
    C = np.stack([cx - (0.592 + 0.070 * np.abs(np.cos(np.pi * t)) ** 6) * np.cos(np.pi * t), -1.03 + 0.015 * np.sin(t * 8), 0.24 + 0.892 * np.sin(np.pi * t)], 1); C, R = suavizar(C, 0.047 * (1 + 0.10 * np.sin(t * 13)), 0.008); F = az.uniform(0, 90); giro = lambda g, s: (g * 1.0 + s * 9) % (2 * np.pi)      # el sobrante, enrollado
    cano(p, C, R, "lino", lambda P, g, s: np.array(lienzo) * (0.60 + 0.40 * paso(0.0, 0.8, giro(g, s)))[..., None] * (1 + 0.12 * perlin(P * 9))[..., None], 60, (0.3, 0.3), None, (True, True), lambda P, g, s: 0.006 * paso(0.0, 0.5, giro(g, s)) - 0.006 * giro(g, s) / 6.28 + 0.007 * perlin(P * [14, 40, 14] + F) + 0.003 * perlin(P * 45 + F))
    for a in (0.22, 0.5, 0.78): c = np.array([cx - (0.592 + 0.070 * abs(math.cos(math.pi * a)) ** 6) * math.cos(math.pi * a), -1.03 + 0.015 * math.sin(a * 8), 0.24 + 0.892 * math.sin(math.pi * a)]); n = np.array([-math.cos(math.pi * a), 0, math.sin(math.pi * a)]); q = np.linspace(0, 2 * np.pi, 40)[:, None]; cuerda(p, c + n * 0.052 * np.cos(q) + np.array([0, 1, 0]) * 0.052 * np.sin(q), 0.0045, pelos=12)      # atado con soga
    for s in (-1, 1): p.viga((cx + s * 0.628, -0.93, 0.262), (cx + s * 0.628, 0.50, 0.262), 0.022, 0.050, tono=1.05)      # listón clavado que aprieta el borde contra la tabla

def techo(p, X, YA, YB):
    """Una sola caída de paja, sobre cabios y cañas que se ven desde abajo."""
    L = X + 0.35; y0, y1 = YA - 0.40, YB + 0.35; z = lambda y: 2.45 + (YA - y) * 0.5; grueso = 0.20; a, b = 34, round(2 * L / 0.07); t = np.linspace(0, 1, a)[:, None]; x = np.linspace(-L, L, b)[None]; largo = math.hypot(y1 - y0, (y1 - y0) * 0.5); Y = y0 + (y1 - y0) * t
    S = np.stack([x + 0 * t, Y + 0 * x, z(Y) + grueso - 0.03 * np.sin(np.pi * t) + 0 * x], -1).astype(np.float32); p.faldon(S, (0, 1, 0), largo, 2 * L * largo, 0.5); az = p.az
    p.rejilla(S[::3, ::6] - np.array([0, 0, grueso - 0.01], np.float32), np.stack([S[::3, ::6, 0], S[::3, ::6, 1]], -1).reshape(-1, 2) / 1.7, [(0.34, 0.30, 0.23, 0)] * (S[::3, ::6].shape[0] * S[::3, ::6].shape[1]), "paja", (0, 0, -1))
    def tajo(A, afuera, u):                           # canto cortado de la paja, con las puntas sueltas
        f = np.array(afuera, float); q = np.linspace(0, 1, 5); G = np.stack([A + f * 0.03 * math.sin(math.pi * k) - np.array([0, 0, (grueso - 0.01) * k]) for k in q], 1).astype(np.float32); n = len(A); T = np.ones((n, 5, 4), np.float32) * np.array([0.92, 0.74, 0.60, 0.48, 0.34])[None, :, None] * np.array([1, 0.95, 0.80, 0]); T[..., :3] *= (0.85 + 0.35 * az.random((n, 1, 1))); p.rejilla(G, np.stack([u[:, None] + np.zeros((n, 5)), np.arange(5)[None] * 0.03 + np.zeros((n, 5)) + 0.3], -1), T, "paja", tuple(f)); N = np.broadcast_to(np.array([0, 0, 0.35]) + f, G.shape).copy(); N /= np.linalg.norm(N, axis=-1, keepdims=True); D = np.broadcast_to(f * 1.0 + np.array([0, 0, -0.35]), G.shape).copy(); D /= np.linalg.norm(D, axis=-1, keepdims=True); p.hebras(G.transpose(1, 0, 2), N.transpose(1, 0, 2), D.transpose(1, 0, 2), int(np.linalg.norm(A[-1] - A[0]) * 2600), 0.075, 0.0035, 0.008, (T * 1.4).transpose(1, 0, 2), 0)
    tajo(S[0], (0, -1, 0), S[0, :, 0] / 3.4); tajo(S[:, 0], (-1, 0, 0), S[:, 0, 1] / 3.4); tajo(S[:, -1], (1, 0, 0), S[:, -1, 1] / 3.4)
    for i in range(9): c = -X - 0.2 + (2 * X + 0.4) * i / 8; p.viga((c, y0 + 0.05, z(y0 + 0.05) - 0.052), (c + p.rnd.uniform(-0.02, 0.02), y1 - 0.05, z(y1 - 0.05) - 0.052), 0.066)
    for i in range(9): c = y0 + 0.10 + (y1 - y0 - 0.2) * i / 8; h = z(c) - 0.006; q = np.linspace(-L + 0.05, L - 0.05, 9); C, R = suavizar(np.stack([q, c + 0.008 * np.sin(q * 3 + i), 0 * q + h], 1), [0.012] * 9, 0.05); rama(p, C, R, (0.95, 0.80, 0.58), 10, 0.2)
    for s in (0.12, 0.90):                            # varas que aprietan la paja, atadas cada tanto
        k = int(s * (a - 1)); C = S[k, ::4].astype(float) + [0, 0, 0.040]; C, R = suavizar(C, [0.014] * len(C), 0.03); rama(p, C, R, (0.90, 0.74, 0.54), 12, 0.25)

def barril_abierto(p, x, y):
    """El barril de casas_detalladas, sin tapa y con agua."""
    sigue = p.viga; p.viga = lambda *a, **k: None; barril(p, x, y, 0.33, 0.8); p.viga = sigue; g = np.linspace(0, 2 * np.pi, 53)[None]; t = np.linspace(0.45, 1, 9)[:, None]; r = 0.33 * (0.82 + 0.18 * np.sin(np.pi * t)); borde = r - 0.026; P = np.stack([x + borde * np.cos(g), y + borde * np.sin(g), 0.8 * t + 0.01 + 0 * g], 2); junta = 0.55 + 0.45 * np.minimum(1, np.abs(np.sin(g * 6.5)) * 6); k = 0.30 * junta * (0.6 + 0.4 * t); p.rejilla(P, np.stack(np.broadcast_arrays(g * 0.6, t * 0.4), 2).reshape(-1, 2), np.stack([k, k * 0.76, k * 0.55, 0 * k + 0.2], 2).reshape(-1, 4), "madera", lambda c: V((x - c.x, y - c.y, 0)))
    P = np.stack([P[-1], P[-1] * 0 + np.stack([x + (r[-1] + 0.002) * np.cos(g[0]), y + (r[-1] + 0.002) * np.sin(g[0]), 0 * g[0] + 0.812], 1)]); p.rejilla(P, np.stack([np.repeat(g * 0.6, 2, 0), np.array([[0.0], [0.015]]) + 0 * g], 2).reshape(-1, 2), [(0.50, 0.38, 0.27, 0)] * 106, "madera", (0, 0, 1))      # canto de las duelas
    q = np.linspace(0.001, 1, 14)[:, None]; R = 0.315 * 1.0 * 0.90; P = np.stack([x + q * R * np.cos(g), y + q * R * np.sin(g), 0.70 + 0.0018 * np.sin(q * 38) * np.exp(-q * 2.5) + 0 * g], 2); p.rejilla(P, np.zeros((14 * 53, 2)), np.ones((14 * 53, 4)) * [0.020, 0.030, 0.026, 0], "fruto", (0, 0, 1)); az = p.az; m = 5; a = az.uniform(0, 6.28, m); d = R * np.sqrt(az.random(m)) * 0.85; O = np.stack([x + d * np.cos(a), y + d * np.sin(a), 0 * a + 0.704], 1); D = np.stack([np.cos(a * 3), np.sin(a * 3), 0 * a], 1); hojas(p, O, D, np.tile([0, 0, 1.0], (m, 1)), np.full(m, 0.06), np.array([[0.62, 0.44, 0.16]]) * az.uniform(0.7, 1.2, (m, 1)), ROBLE, az)

def pala(p):
    """Pala de hierro con cabo de madera, apoyada en el poste de la esquina."""
    a, b = np.array([2.545, 0.90, 0.02]), np.array([2.515, 1.06, 1.42]); d = unidad(b - a); en = lambda s: a + d * s; C, R = suavizar([en(0.30), en(0.7), en(1.1), en(1.36)], [0.0185, 0.017, 0.0165, 0.018], 0.01); F = p.az.uniform(0, 90); cano(p, C, R, "madera", lambda P, g, s: np.array([0.62, 0.46, 0.30]) * (0.9 + 0.2 * perlin(P * [60, 60, 5] + F))[..., None], 20, (0.5, 2.0), None, (True, True), lambda P, g, s: 0.0008 * perlin(P * [60, 60, 6] + F)); lat = unidad(np.cross(d, [0, 1.0, 0])); cano(p, [en(1.37) - lat * 0.06, en(1.375), en(1.37) + lat * 0.06], [0.013, 0.015, 0.013], "madera", (0.58, 0.42, 0.27), 16, (0.5, 2.0)); cano(p, [en(0.24), en(0.30), en(0.42)], [0.024, 0.022, 0.0205], "forja", (1, 1, 1), 20); nor = np.cross(lat, d); t = np.linspace(0, 1, 18)[:, None]; s = np.linspace(-1, 1, 17)[None]; ancho = 0.098 * np.where(t < 0.55, 0.55 + 0.45 * paso(0, 0.45, t), 1.0) * (1 - 0.12 * paso(0.7, 1, t)); hondo = 0.018 * (1 - s ** 2) * (1 - 0.6 * t); P = (a + d * 0.0)[None, None] + d * ((1 - t) * 0.29 + 0 * s + 0.02 * np.abs(s) ** 2 * t)[..., None] + lat * (s * ancho)[..., None] + nor * (hondo - 0.01)[..., None]
    P[0] = en(0.27) + lat * (s[0] * 0.045)[:, None] + nor * (0.018 * (1 - s[0] ** 2))[:, None]; tierra_ = 1 - 0.45 * paso(0.5, 1.0, t + 0.2 * perlin(P * 20)); T = np.stack([tierra_, tierra_ * 0.95, tierra_ * 0.88, 0 * tierra_], 2)
    for sg in (1, -1): p.rejilla(P + nor * 0.0018 * sg, np.stack(np.broadcast_arrays(s * 0.33, t), 2).reshape(-1, 2), T.reshape(-1, 4), "forja", tuple(nor * sg))

def vivero(p):
    r = p.rnd; suelo(p)
    for x in (-1.75, 0.05, 1.8): cantero(p, x, -1.75 if x > 1 else -2.4, 0.55, 1.15)
    for i in range(4):                                # pinos, de mayor a menor
        for s in (-1, 1): pinito(p, 0.05 + s * 0.28, 0.2 - i * 0.74, ALTO_T, (1.15 - 0.17 * i) * r.uniform(0.92, 1.08))
    for i in range(3):                                # robles
        for s in (-1, 1): roblecito(p, 1.8 + s * 0.28, 0.15 - i * 0.76, ALTO_T, (1.1 - 0.17 * i) * r.uniform(0.92, 1.08))
    tunel(p)
    for i in range(3):
        for j in range(3): (roblecito if (i + j) % 2 == 0 else pinito)(p, -2.1 + 0.35 * j, -2.10 + i * 0.42, ALTO_T, r.uniform(0.28, 0.40))
    X, YA, YB = 2.45, 1.15, 2.6
    for x in (-X, 0, X): p.viga((x, YA, -0.05), (x, YA, 2.24), 0.13); p.viga((x, YB, -0.05), (x, YB, 1.54), 0.13)
    p.viga((-X - 0.15, YA, 2.30), (X + 0.15, YA, 2.30), 0.12); p.viga((-X - 0.15, YB, 1.58), (X + 0.15, YB, 1.58), 0.12); techo(p, X, YA, YB)
    for x, s in ((-X, 1), (0, 1), (0, -1), (X, -1)): p.viga((x + s * 0.05, YA, 1.86), (x + s * 0.42, YA, 2.26), 0.065)      # riostras
    for i in range(5): z = 0.17 + i * 0.285; tabla(p, (-X - 0.04, YB - 0.085, z), (X + 0.04, YB - 0.085, z + r.uniform(-0.01, 0.01)), 0.268, 0.032, r.uniform(0.75, 0.95))
    for y in (1.50, 1.78, 2.06): tabla_plana(p, (-1.9, y, 0.85), (1.3, y, 0.85 + r.uniform(-0.004, 0.004)), 0.268, 0.05, r.uniform(0.9, 1.05))      # la mesa
    for x in (-1.75, 1.15):
        for y in (1.47, 2.08): p.viga((x, y, -0.02), (x, y, 0.82), 0.085)
        p.viga((x, 1.42, 0.775), (x, 2.13, 0.775), 0.07); p.viga((x, 1.47, 0.24), (x, 2.08, 0.24), 0.06)
    for i in range(6):
        x = -1.7 + i * 0.52; y = 1.6 + 0.1 * (i % 2); maceta(p, x, y, 0.876, 0.14, 0.24, i != 3)
        if i != 3: (pinito if i % 2 else roblecito)(p, x, y, 1.09, r.uniform(0.4, 0.5))
    for x, y, g in ((-1.45, 2.0, 0.10), (-1.20, 2.02, 0.095)): maceta(p, x, y, 0.876, g, g * 1.7, False)
    maceta(p, 0.62, 1.98, 0.876 + 0.110, 0.10, 0.17, False, 0.5)      # una volcada
    for x, y, g, h in ((0.95, -2.56, 0.2, 0.75), (1.45, -2.45, 0.17, 0.6), (-0.86, -2.45, 0.18, 0.65)): maceta(p, x, y, 0.018, g, g * 1.7); (pinito if x > 1 else roblecito)(p, x, y, g * 1.55, h)
    barril_abierto(p, 2.05, 1.75); pala(p)
    for _ in range(110): a, b = r.uniform(-1, 1), r.choice((-1, 1)); q = 2.72 + r.gauss(0, 0.08); v = (a * 2.8, b * q, 0) if r.random() < 0.5 else (b * q, a * 2.8, 0); p.mata(v, r.randrange(12, 28), r.uniform(0.1, 0.3), p.az)

if __name__ == "__main__":
    modo = sys.argv[-1]; empezar(); B.ALTO = B._alto(); p = CasaDetallada(random.Random(211), "vivero-detallado"); p.marco = None; vivero(p); entregar(p.terminar(), "vivero-detallado", modo, ((8.4, -9.0, 6.4), (0, 0, 0.9), 50), ((2.6, -5.4, 1.75), (-0.1, 0, 0.95), 28), sombra=0.55)
