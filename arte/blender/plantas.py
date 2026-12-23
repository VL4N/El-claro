"""Plantas del huerto detallado: repollos y tomateras. Cada hoja es una malla con su nervio, sus ondas y su color; la textura es `hoja`."""
from casas_detalladas import *

def lamina(p, P, tono, vive=None, grueso=0.0007):
    """Hoja de dos caras. P: filas de la base a la punta, columnas de lado a lado. tono: color por punto."""
    P = np.asarray(P, float); A, B = P.shape[:2]; N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; I, J = np.meshgrid(np.arange(A - 1), np.arange(B - 1), indexing="ij"); k = (I * B + J).ravel()
    if vive is not None: k = k[vive.ravel()]
    q = np.stack([k, k + B, k + B + 1, k + 1], 1); u = np.stack(np.meshgrid(np.linspace(0.01, 0.99, B), np.linspace(0.01, 0.99, A)), 2).reshape(-1, 2); T = np.concatenate([np.asarray(tono, float), np.zeros((A, B, 1))], 2)
    for s in (1, -1): h = q if s > 0 else q[:, ::-1]; t = T.copy(); t[..., :3] = t[..., :3] if s > 0 else t[..., :3] * 0.8 + 0.035; p.sumar(P + N * grueso * s, t, h, u[h.ravel()], "hoja")

def tallo(p, puntos, r0, r1, color, lados=6, mat="fruto"):
    """Tubo que sigue una lista de puntos y se afina."""
    C = np.array([tuple(c) for c in puntos], float); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; a = np.cross(D, [0.31, 0.17, 0.93]); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b = np.cross(D, a); g = np.linspace(0, 2 * np.pi, lados + 1); r = np.linspace(r0, r1, len(C))[:, None, None]
    P = C[:, None] + r * (a[:, None] * np.cos(g)[None, :, None] + b[:, None] * np.sin(g)[None, :, None]); n = len(C) * (lados + 1); p.rejilla(P, np.zeros((n, 2)), [(*color, 0)] * n, mat, lambda m: m - V(C[np.argmin(((C - np.array(m)) ** 2).sum(1))]))

def repollo(p, rnd, x, y, z, g):
    """Cogollo apretado de hojas envueltas y, alrededor, hojas abiertas, onduladas y comidas por las orugas."""
    r = rnd.uniform(0.22, 0.31); az = np.random.default_rng(rnd.randrange(10 ** 6)); azul = az.uniform(0, 1); O = np.array([x, y, z]); A, B = 17, 13; t = np.linspace(0, 1, A)[:, None]; s = np.linspace(-1, 1, B)[None]; up = np.array([0, 0, 1.0])
    verde = np.array([0.37, 0.60, 0.25]) * (1 - azul) + np.array([0.33, 0.54, 0.34]) * azul; claro = np.array([0.80, 0.98, 0.48]); Rh = r * 0.50; alto = r * 0.50
    def colorea(base, F, orilla):
        T = np.ones((A, B, 3)) * base; T *= (1 + 0.16 * np.sin(t * 5 + F) * np.cos(s * 3 + F))[..., None]; pie = np.clip(1 - t / 0.35, 0, 1) * np.clip(1 - np.abs(s) * 1.3, 0, 1); T = T * (1 - 0.6 * pie[..., None]) + np.array([0.75, 0.82, 0.62]) * 0.6 * pie[..., None]      # el nervio nace blanco
        e = np.clip((np.maximum(np.abs(s) * np.ones_like(t), t * np.ones_like(s)) - 0.86) / 0.14, 0, 1) * orilla; return T * (1 - e[..., None]) + np.array([0.50, 0.40, 0.14]) * e[..., None]
    f = np.linspace(-1.2, np.pi / 2, 15)[:, None]; e = np.linspace(0, 2 * np.pi, 25)[None]; q = Rh * 0.93 * (1 + 0.035 * np.sin(e * 3 + f * 2.5 + g) * np.cos(f)); P = np.stack([q * np.cos(f) * np.cos(e), q * np.cos(f) * np.sin(e), q * np.sin(f) * 0.96], 2) + O + up * (alto * 0.95); m0 = V(O + up * alto * 0.95)      # el corazón, cerrado
    T = np.ones((15, 25, 4)) * [*(claro * 0.92), 0]; T[..., :3] *= (0.9 + 0.1 * np.sin(e * 3 + f * 2.5 + g + 0.8))[..., None]; p.rejilla(P, np.stack(np.broadcast_arrays(0.2 + e / 7, 0.15 + (f + 1.2) / 3.6), 2).reshape(-1, 2), T.reshape(-1, 4), "hoja", lambda m: m - m0)
    for i in range(9):                                # cogollo: cada hoja se monta sobre la anterior, en espiral
        a = g + i * 2.39996; k = i / 8; R = Rh * (0.90 + 0.13 * k); F = az.uniform(0, 9); lat = -1.0 + (2.42 - 0.55 * k) * t; ancho = (1.15 + 0.2 * k) * np.sin(np.pi * np.clip(0.16 + 0.74 * t, 0, 1)) ** 0.55
        lon = a + s * ancho; abre = 1 + (0.03 + 0.12 * k) * np.clip(t - 0.75, 0, 1) * 3 + 0.05 * k * np.abs(s) ** 3; onda = 0.02 * np.abs(s) ** 2 * np.sin(t * 15 + F + 2 * s) + 0.012 * np.sin(s * 9 + F) * t; q = R * (abre + onda); eje = np.stack([np.cos(lon), np.sin(lon), np.zeros_like(lon)], 2); c0 = np.array([math.cos(a), math.sin(a), 0])
        P = O + up * (alto * 0.95) + eje * (q * np.cos(np.clip(lat, -1.5, 1.45)))[..., None] + up * (q * np.sin(lat * np.ones_like(s)) * 0.92)[..., None]
        lamina(p, P, colorea(claro * (1 - 0.75 * k) + verde * 1.15 * 0.75 * k, F, 0))
    for i in range(13):                               # hojas abiertas: las de afuera, caídas y más oscuras
        k = i / 12; a = g + 0.7 + i * 2.39996 + az.normal(0, 0.12); F = az.uniform(0, 9); L = r * (0.95 + 0.45 * k) * az.uniform(0.9, 1.1); d = np.array([math.cos(a), math.sin(a), 0]); l = np.array([-d[1], d[0], 0]); sube = 1.25 - 0.80 * k + az.normal(0, 0.08); dobla = 0.7 + 1.0 * k
        ang = sube - dobla * t[:, 0] ** 1.6 + 0.25 * (1 - k) * t[:, 0]; paso = L / (A - 1); cen = np.zeros((A, 3)); cen[1:] = (d * np.cos(ang[1:])[:, None] + up * np.sin(ang[1:])[:, None]).cumsum(0) * paso; nor = -d * np.sin(ang)[:, None] + up * np.cos(ang)[:, None]
        w = r * (0.60 + 0.12 * k) * (0.16 + 0.84 * np.sin(np.pi * np.clip(0.05 + 0.80 * t ** 1.15, 0, 1)) ** 0.8) * np.sqrt(np.clip(1 - t ** 7 * 0.75, 0, 1)); cuenco = (0.42 - 0.30 * k) * w * s ** 2; onda = 0.085 * r * np.abs(s) ** 2.2 * np.sin(t * 13 + F + np.sign(s) * 1.3) * (0.4 + t) + 0.035 * r * np.abs(s) * np.sin(t * 29 + F * 3 + s * 2) + 0.03 * r * t ** 3 * np.sin(s * 8 + F)
        borde = np.ones((A, B))                       # mordidas de oruga en la orilla
        for _ in range(az.integers(0, 4) if k > 0.35 else 0): borde -= az.uniform(0.12, 0.3) * np.exp(-((t - az.uniform(0.35, 0.95)) / 0.045) ** 2) * (s * az.choice([-1, 1]) > 0) * np.abs(s) ** 2
        P = O + up * 0.015 + d * r * 0.10 + cen[:, None] + l * (w * s * borde)[..., None] + nor[:, None] * (cuenco + onda)[..., None]; P[..., 2] = np.maximum(P[..., 2], z + 0.012 + 0.01 * np.abs(s) * np.sin(t * 9 + F))
        vieja = k > 0.8 and az.random() < 0.5; lamina(p, P, colorea(verde * (1.15 - 0.35 * k) * (1 - vieja * 0.3) + np.array([0.55, 0.48, 0.14]) * 0.55 * vieja, F, 0.25 + 0.4 * vieja))

def foliolo(p, o, d, n, largo, color, az):
    """Hojita de tomate: borde con lóbulos, doblada por el nervio y con la punta caída."""
    A, B = 10, 5; t = np.linspace(0, 1, A); s = np.linspace(-1, 1, B); l = np.cross(n, d); w = largo * 0.27 * np.sin(np.pi * np.clip(0.06 + 0.92 * t ** 0.85, 0, 1)) ** 0.8 * (1 + 0.30 * np.where(np.arange(A) % 3 == 1, 1, np.where(np.arange(A) % 3 == 2, 0.1, -0.7))); w[-1] = 0.0015; F = az.uniform(0, 9); caida = az.uniform(0.15, 0.4)
    P = o + d * (t * largo)[:, None, None] + l * (w[:, None] * s)[..., None] + n * ((0.30 * w[:, None] * np.abs(s) + 0.05 * largo * np.sin(t[:, None] * 9 + F) * np.abs(s)) - (caida * largo * t ** 2)[:, None])[..., None] - np.array([0, 0, 1]) * (0.12 * largo * t ** 2)[:, None, None]
    lamina(p, P, np.ones((A, B, 3)) * color * (0.8 + 0.3 * t)[:, None, None], None, 0.0005)

def tomate(p, c, r, madura, az):
    """Fruto achatado, con gajos apenas marcados y su estrella verde."""
    A, B = 11, 20; f = np.linspace(-np.pi / 2, np.pi / 2, A); g = np.linspace(0, 2 * np.pi, B + 1); F = az.uniform(0, 6); gajo = 1 + 0.045 * np.cos(g * 5 + F) * np.clip(np.sin(f) + 0.3, 0, 1)[:, None]; hondo = 1 - 0.28 * np.clip((f - 1.0) / 0.57, 0, 1) ** 2
    P = np.stack([np.cos(f)[:, None] * np.cos(g) * gajo * r, np.cos(f)[:, None] * np.sin(g) * gajo * r, (np.sin(f) * hondo * 0.84 * r)[:, None] * np.ones(B + 1)], 2) + np.array(c); rojo, naranja, verde = np.array([0.50, 0.018, 0.008]), np.array([0.62, 0.16, 0.015]), np.array([0.24, 0.34, 0.07]); k = np.clip(madura * 1.25 - 0.28 * (np.sin(f) * 0.5 + 0.5), 0, 1)[:, None]
    T = np.where(k > 0.5, naranja + (rojo - naranja) * (k * 2 - 1), verde + (naranja - verde) * k * 2)[:, None] * np.ones((1, B + 1, 1)); T = np.concatenate([T, np.zeros((A, B + 1, 1))], 2); m0 = V(c); p.rejilla(P, np.zeros((A * (B + 1), 2)), T.reshape(-1, 4), "fruto", lambda m: m - m0)
    top = np.array(c) + [0, 0, 0.62 * r]
    for i in range(5):
        a = F + i * 2 * math.pi / 5; d = np.array([math.cos(a), math.sin(a), 0]); l = np.array([-d[1], d[0], 0]); L = [(0, 0.10, 0.02), (0.35, 0.17, 0.10), (0.7, 0.09, 0.05), (1.0, 0.01, 0.16)]; lamina(p, [[top + d * r * e + l * r * w * s + np.array([0, 0, r * h]) for s in (-1, 0, 1)] for e, w, h in L], np.ones((4, 3, 3)) * [0.13, 0.24, 0.05], None, 0.0004)
    return top

def tomatera(p, rnd, x, y, z, g):
    """Tallo que trepa por la caña, atado con soga, hojas compuestas y racimos con frutos a distinto punto."""
    h = rnd.uniform(0.85, 1.05); az = np.random.default_rng(rnd.randrange(10 ** 6)); p.viga((x, y, z - 0.05), (x + 0.03, y, z + h), 0.035, tono=1, puntas=False); O = np.array([x, y, z]); verde = np.array([0.32, 0.50, 0.12]) * az.uniform(0.85, 1.15); tv = np.array([0.20, 0.30, 0.09]); alt = h * az.uniform(0.95, 1.08)
    eje = lambda t: O + np.array([0.03 * t + (0.030 + 0.012 * math.sin(t * 9)) * math.cos(g + t * 5), (0.030 + 0.012 * math.sin(t * 9)) * math.sin(g + t * 5), alt * t]); tallo(p, [eje(t) for t in np.linspace(0, 1, 26)], 0.0095, 0.004, tv * [1.15, 0.95, 0.9], 8)
    for q in (0.28, 0.62): p.d.rnd; c = eje(q); tallo(p, [c * 0.5 + np.array([x + 0.03 * q, y, c[2]]) * 0.5 + np.array([0.036 * math.cos(e), 0.036 * math.sin(e), 0.004 * math.sin(e * 3)]) for e in np.linspace(0, 6.4, 22)], 0.003, 0.003, (0.42, 0.33, 0.2), 5)
    n = 15
    for i in range(n):
        t = 0.10 + 0.90 * i / (n - 1); a = g + i * 2.39996 + az.normal(0, 0.2); L = (0.27 - 0.15 * t ** 2) * az.uniform(0.85, 1.12); d = np.array([math.cos(a), math.sin(a), 0]); b = eje(t); sube = 0.75 - 0.55 * (1 - t) + az.normal(0, 0.1); cen = [b]
        for e in np.linspace(0, 1, 9)[1:]: ang = sube - 1.35 * e ** 1.2; cen.append(cen[-1] + (d * math.cos(ang) + np.array([0, 0, math.sin(ang)])) * L / 8)
        cen = np.array(cen); seca = max(0, 0.30 - t) * 3 * az.uniform(0, 1); col = verde * az.uniform(0.85, 1.2) * (0.85 + 0.35 * t) * (1 - seca) + np.array([0.62, 0.50, 0.12]) * seca; tallo(p, cen, 0.0036, 0.0015, tv, 5); D = np.gradient(cen, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]
        for j, (k, m) in enumerate(((2, 0.40), (3, 0.26), (4, 0.52), (6, 0.50))):
            for s in (-1, 1):
                l = np.cross([0, 0, 1], d) * s; nn = np.cross(D[k], np.cross([0, 0, 1], D[k])); nn /= np.linalg.norm(nn); dd = l * 0.86 + D[k] * 0.5 + nn * az.normal(0.02, 0.15); dd /= np.linalg.norm(dd); nn = nn - dd * (nn @ dd); nn /= np.linalg.norm(nn); foliolo(p, cen[k], dd, nn, L * m * az.uniform(0.85, 1.1), col, az)
        dd = D[-1]; nn = np.cross(dd, np.cross([0, 0, 1], dd)); foliolo(p, cen[-1], dd, nn / np.linalg.norm(nn), L * 0.62, col, az)
    for i, t in enumerate((0.26, 0.44, 0.60, 0.76)):  # racimos: abajo los maduros
        a = g + 1.1 + i * 2.2 + az.normal(0, 0.3); d = np.array([math.cos(a), math.sin(a), 0]); b = eje(t); cen = [b + d * e * 0.20 + np.array([0, 0, 0.02 * math.sin(e * 3) - 0.09 * e ** 2]) for e in np.linspace(0, 1, 8)]; tallo(p, cen, 0.0034, 0.002, tv, 5); m = 4 if i < 3 else 3
        for j in range(m):
            q = cen[3 + j if m == 4 else 4 + j]; lado = np.array([-d[1], d[0], 0]) * (1 if j % 2 else -1); r = az.uniform(0.036, 0.050) * (1 - 0.09 * i); c = q + lado * r * 0.95 + d * r * 0.25 - np.array([0, 0, r * 1.0 + 0.008]); top = tomate(p, c, r, np.clip(1.05 - 0.22 * i - 0.09 * j + az.normal(0, 0.13), 0, 1), az); tallo(p, [q, (q + top) / 2 + np.array([0, 0, 0.007]), top], 0.0022, 0.0022, tv, 5)
