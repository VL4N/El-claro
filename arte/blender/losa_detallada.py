"""Suelos del laberinto con calidad para Unreal: una celda de 6 x 6 m, las mismas seis variantes que losa_liviana.py.

Uso:  blender --background --python arte/blender/losa_detallada.py -- [vista|cerca|exportar] [limpia|musgo|hundida|levantada|tierra|tallada]
Hay más de una de cada una: `limpia-2`, `musgo-2`... Cada celda tiene su propio trazado de losas, para que el piso no se repita. Las piedras que toca el borde salen siempre iguales,
así cualquier variante empalma con cualquier otra si NO se giran. Las de adentro cambian en cada variante.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casas_detalladas import *
from plantas import lamina
from piedras import roca, TONOS
import telas_y_maderas as pintor
from telas_y_maderas import nube, paso
MEZCLAS["tierra"] = "musgo"; FOTOS["tierra"] = ("tierra", 2.0); MEZCLAS["cantera"] = "musgo"; FOTOS["cantera"] = ("cantera", 1.5)
for q in ("tierra", "cantera"):
    if q not in MATS: MATS.append(q)
NT = 136; N = NT * 3; D = 2 / NT
SEMILLAS = {"limpia": 3, "musgo": 8, "hundida": 5, "levantada": 2, "tierra": 4, "tallada": 6}

def piedras(sem, onda_x, onda_y):
    """Trazado del piso, distinto en cada celda. Las hiladas y las piedras que tocan el borde son siempre las mismas: por eso empalman."""
    fijo = random.Random(77); r = random.Random(sem * 131 + 5); k = np.arange(N + 1); X, Y = np.meshgrid(-3 + k * D, -3 + k * D); XW, YW = X + onda_x, Y + onda_y; IDS = np.zeros((N + 1, N + 1), int); CX, CY, HX, HY = (np.zeros((N + 1, N + 1)) for _ in range(4))
    def corte(r, x0, x1):
        a = []; s = 0
        while s < x1 - x0 - 0.2: a.append(r.uniform(0.34, 1.05)); s += a[-1]
        a = a or [1]; s = sum(a); c = [x0]
        for q in a: c.append(c[-1] + q * (x1 - x0) / s)
        return list(zip(c, c[1:]))
    altos = [fijo.uniform(0.28, 0.54) for _ in range(15)]; altos = [a * 6 / sum(altos) for a in altos]; y = -3 - altos[0] / 2; ys = [y]
    for a in altos: ys.append(ys[-1] + a)
    puntas = [(fijo.uniform(0.18, 0.5), fijo.uniform(0.18, 0.5)) for _ in altos]; grandes = {}; q = 1
    while q < 14:                                 # losas grandes que ocupan dos hiladas
        if r.random() < 0.42 and q < 13: x0 = r.uniform(-2.1, 1.1); grandes[q] = (x0, x0 + r.uniform(0.6, 1.05)); q += 2
        else: q += 1
    L = []
    for q in range(15):
        a, b = puntas[q]; L.append((q, 3 - b, 3 + a, ys[q], ys[q + 1])); g = grandes.get(q) or grandes.get(q - 1); rr = fijo if q == 0 else r
        for j, (x0, x1) in enumerate(corte(rr, -3 + a, 3 - b) if not g else corte(rr, -3 + a, g[0]) + corte(rr, g[1], 3 - b)): L.append((50 + j if q == 0 else 1000 + q * 100 + j, x0, x1, ys[q], ys[q + 1]))
        if q in grandes: L.append((5000 + q, *grandes[q], ys[q], ys[q + 2]))
    for n, x0, x1, y0, y1 in L:
        for sx in (-6, 0, 6):
            for sy in (0, 6): m = (XW >= x0 + sx) & (XW < x1 + sx) & (YW >= y0 + sy) & (YW < y1 + sy); IDS[m] = n; CX[m] = (x0 + x1) / 2 + sx; CY[m] = (y0 + y1) / 2 + sy; HX[m] = (x1 - x0) / 2; HY[m] = (y1 - y0) / 2
    return X, Y, XW, YW, IDS, CX, CY, HX, HY

def talla(X, Y, sem):
    """Losa de ceremonia: marco con greca, segundo marco y laberinto redondo, cortados a cincel. Devuelve altura, color y musgo de cada punto."""
    az = np.random.default_rng(sem + 500); T = 1024; lee = lambda f: pintor.tira(pintor.nube(T, T, f, f), (Y + 1.5) / 3 * T, (X + 1.5) / 3 * T); pintor.az = np.random.default_rng(sem + 501); A1, A2, A3, A4, A5, A6 = lee(3), lee(9), lee(26), lee(75), lee(180), lee(6)
    M = np.maximum(np.abs(X), np.abs(Y)); cara = np.where(np.abs(X) > np.abs(Y), np.where(X > 0, 0, 1), np.where(Y > 0, 2, 3)); lado = np.where(np.abs(X) > np.abs(Y), Y * np.sign(X), -X * np.sign(Y)); rr = np.hypot(X, Y); g = np.arctan2(Y, X); filo = 0.0030 * A3 + 0.0016 * A4
    surco = lambda q, w: paso(w + 0.004, w - 0.004, np.abs(q) + filo)                                             # paredes casi rectas y fondo plano
    canto = lambda c: np.where(c > 0, -0.007 * np.clip(1 - c / 0.011, 0, 1) ** 2, np.maximum(c * 9, -0.12))      # borde del bloque: bisel corto y pared
    alto = np.full_like(X, -0.12); tono = np.ones_like(X); inc = np.zeros_like(X); orilla = np.full_like(X, 9.0)
    for e0, e1, z, cortes in ((0.995, 1.385, 0.006, (-0.46, 0.46)), (0.705, 0.965, -0.010, (-0.12,))):
        c = np.minimum(M - e0, e1 - M)
        if e0 > 0.9: c = np.minimum(c, np.abs(np.abs(lado) - M) * 0.707)                                          # ingletes de las esquinas
        for q in cortes: c = np.minimum(c, np.abs(lado - q))
        c = c - 0.004 - np.abs(filo) - 0.016 * paso(1.0, 2.2, A3 + 0.5 * A2) - 0.045 * paso(1.7, 2.1, A2 + 0.4 * A3); num = (cara * 4 + sum((lado > q).astype(int) for q in cortes) + (20 if e0 < 0.9 else 0)).astype(int); az2 = np.random.default_rng(sem + int(e0 * 100)); R = az2.uniform(-1, 1, (40, 4)); h = z + canto(c) + 0.005 * R[num, 0] + 0.010 * R[num, 1] * X + 0.010 * R[num, 2] * Y
        gana = h > alto; alto = np.where(gana, h, alto); tono = np.where(gana, 1 + 0.13 * R[num, 3], tono); orilla = np.where(gana, c, orilla)
    c = 0.675 - rr - np.abs(filo) - 0.014 * paso(1.0, 2.2, A3 + 0.5 * A2); h = 0.012 + canto(c); gana = h > alto; alto = np.where(gana, h, alto); orilla = np.where(gana, c, orilla)
    u = np.mod(lado + 0.155, 0.31) / 0.31; v = (M - 1.055) / 0.265
    for x0, y0, x1, y1 in ((0, 0, 0, 1), (0, 1, 0.76, 1), (0.76, 0.28, 0.76, 1), (0.34, 0.28, 0.76, 0.28), (0.34, 0.28, 0.34, 0.66), (0, 0, 1, 0)): t = np.clip(((u - x0) * (x1 - x0) + (v - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); inc = np.maximum(inc, surco(np.maximum(np.abs(u - x0 - t * (x1 - x0)) * 0.31, np.abs(v - y0 - t * (y1 - y0)) * 0.265), 0.017) * (np.abs(lado) < 0.93))
    inc *= (M > 1.02) * (M < 1.35); inc = np.maximum(inc, surco(M - 0.79, 0.008)); inc = np.maximum(inc, surco(M - 0.88, 0.008)); inc = np.maximum(inc, surco(M - 0.835, 0.013) * (np.mod(lado, 0.09) < 0.055))      # greca; en el segundo marco, dos filetes y una fila de muescas
    for i, ab in enumerate((-1.57, 0.6, 2.7, -0.6, 1.9)):                                                          # laberinto: anillos con una puerta cada uno
        e = 0.60 - i * 0.105; ang = np.abs(np.angle(np.exp(1j * (g - ab)))) * e; inc = np.maximum(inc, surco(rr - e, 0.021) * paso(0.050, 0.056, ang))
        if i < 4: inc = np.maximum(inc, surco(np.abs(np.angle(np.exp(1j * (g - ab - 1.0)))) * rr, 0.019) * (np.abs(np.angle(np.exp(1j * (g - ab - 1.0)))) < 1) * (rr < e) * (rr > e - 0.105))
    inc = np.maximum(inc, paso(0.070, 0.062, rr + filo)); gasta = np.clip(0.88 - 0.22 * A1 - 0.10 * A2, 0.30, 1); fondo = np.where(M > 0.99, 0.020, np.where(rr < 0.69, 0.024, 0.014)); alto -= fondo * inc * gasta * (1 + 0.10 * A4)
    # golpes, saltaduras y grietas: roturas con filo, no ondas
    salta = paso(1.55, 1.62, A2 + 0.45 * A3 + 0.12 * A4); alto -= salta * (0.012 + 0.006 * np.abs(A3) + 0.002 * A5); poro = paso(1.35, 2.0, A5 + 0.35 * A4 + 0.3 * A6); alto -= 0.0045 * poro; grieta = np.zeros_like(X)
    for a, d, w in ((0.51, 0.20, 0.0045), (2.05, -0.55, 0.0035), (1.25, 0.95, 0.0030)): q = X * math.sin(a) - Y * math.cos(a) + d + 0.055 * A6 + 0.020 * A2 + 0.006 * A3 + 0.002 * A4; grieta = np.maximum(grieta, paso(w * 1.8, w * 0.6, np.abs(q))); alto += 0.0035 * np.sign(q) * paso(0.5, 0.0, np.abs(q))
    alto += 0.0012 * A3 + 0.0010 * A4 + 0.0006 * A5 - 0.018 * grieta
    # color: piedra vieja; tierra en lo hondo, cantos gastados claros, mugre y restos de almagre en los surcos
    P = np.array([0.98, 0.95, 0.88]) * (tono * (1 + 0.07 * A2 + 0.05 * A3 + 0.04 * A5))[..., None]; pon = lambda P, c, k: P * (1 - k[..., None]) + np.array(c) * k[..., None]; hondo = np.clip(inc * gasta, 0, 1)
    P = pon(P, (0.50, 0.47, 0.42), 0.55 * paso(0.2, 1.5, A6 + 0.4 * A3)); P = pon(P, (0.92, 0.70, 0.46), 0.35 * paso(0.6, 1.8, A1 - 0.5 * A2)); P = pon(P, (1.0, 1.0, 0.95), 0.6 * paso(0.012, 0.0, np.abs(orilla)) * (1 - hondo)); P = pon(P, (0.95, 0.90, 0.80), 0.6 * salta)
    P = pon(P, (0.46, 0.35, 0.24), 0.80 * hondo); P = pon(P, (0.78, 0.23, 0.13), 0.72 * hondo * paso(-0.3, 0.7, A6 * 0.7 - A2 * 0.5 + 0.35 * A4) * ((M > 0.99) | (rr < 0.69))); P = pon(P, (0.30, 0.24, 0.18), np.maximum(0.85 * grieta, 0.6 * poro)); P = pon(P, (0.42, 0.33, 0.23), 0.8 * paso(0.004, -0.004, orilla))
    return alto, np.clip(P, 0.02, 1), np.clip(0.75 * paso(0.7, 1.6, A6 + 0.5 * A3 + 0.6 * hondo) + 0.35 * paso(0.02, 0.0, orilla) * paso(0, 1, A2), 0, 0.85)

def hacer(variante):
    nombre = variante; variante, _, num = variante.partition("-"); num = int(num or 1); empezar(); sem = SEMILLAS[variante] + 20 * (num - 1); r = random.Random(sem); k = -3 + np.arange(N + 1) * D; lejos = np.clip((3 - np.maximum(*np.abs(np.meshgrid(k, k)))) / 0.45, 0, 1); lejos = lejos * lejos * (3 - 2 * lejos)
    def rep(f, orden, n=N, peso=lejos):            # ruido igual en todos los bordes y propio de cada celda adentro
        s = []
        for q in (5, 1000 + sem): pintor.az = np.random.default_rng(q * 50 + orden); s.append(np.pad(nube(n, n, 3 * f, 3 * f), ((0, 1), (0, 1)), mode="wrap"))
        return (s[0] * (1 - peso) + s[1] * peso) / np.sqrt((1 - peso) ** 2 + peso ** 2)
    bajo, medio, fino, orilla, otro, manchas = (rep(f, i) for i, f in enumerate((2, 6, 18, 11, 4, 3))); X, Y, XW, YW, IDS, CX, CY, HX, HY = piedras(sem, 0.016 * rep(1.5, 7) + 0.007 * orilla, 0.016 * rep(1.5, 8) + 0.007 * rep(11, 9)); U, W = XW - CX, YW - CY; dentro = (np.abs(CX) + HX < 2.9) & (np.abs(CY) + HY < 2.9)
    pintor.az = np.random.default_rng(sem); lib = lambda *q: nube(N + 1, N + 1, *q); L1, L2, L3, L4 = lib(5, 5), lib(16, 16), lib(48, 48), lib(3, 3); vuelta = (num - 1) * 2.0; gira = lambda f: [(a * math.cos(vuelta) - b * math.sin(vuelta), a * math.sin(vuelta) + b * math.cos(vuelta), q) for a, b, q in f]
    # datos de cada piedra: fijos por número en el borde, libres adentro
    unicas, donde, inv = np.unique(IDS.ravel(), return_index=True, return_inverse=True); inv = inv.reshape(IDS.shape); azar = np.zeros((len(unicas), 10)); info = []
    for q, w in enumerate(donde):
        i, j = divmod(w, N + 1); azar[q] = np.random.default_rng(int(IDS[i, j]) * 1000 + sem if dentro[i, j] else 900 + int(IDS[i, j])).random(10); info.append((CX[i, j], CY[i, j], HX[i, j], HY[i, j], bool(dentro[i, j])))
    info = np.array(info, float); K = azar[inv]; alza, gx, gy, falta = np.zeros(len(unicas)), (azar[:, 0] - 0.5) * 0.030, (azar[:, 1] - 0.5) * 0.030, np.zeros(len(unicas), bool); alza += (azar[:, 2] - 0.5) * 0.018; adentro = info[:, 4] > 0; cx, cy = info[:, 0], info[:, 1]
    tierra = -0.020 + 0.006 * medio + 0.003 * fino; verdor = 0.0; az = np.random.default_rng(sem + 70)
    onda = np.array([ruido(V((a * 1.3, b * 1.3, sem * 3.1))) for a, b in zip(cx, cy)]); zona = lambda focos: np.min([np.hypot(cx - a, cy - b) / (q * (1 + 0.45 * onda)) for a, b, q in focos], 0); campo = lambda focos: np.min([np.hypot(X - a, Y - b) / (q * (1 + 0.18 * L1)) for a, b, q in focos], 0)
    if variante == "musgo": f = gira(((-1.2, 0.9, 1.3), (1.3, -1.2, 1.0), (1.7, 1.5, 0.6))); verdor = 1.35 * paso(1.15, 0.35, campo(f)) * lejos
    if variante == "hundida":
        f = gira(((-0.3, 0.1, 1.5), (1.0, -0.7, 0.9))); d = zona(f); s = (d < 1) & adentro; h = np.clip(1 - d, 0, 1); alza[s] += -0.24 * h[s] ** 0.8 - 0.05 * azar[s, 3]; gx[s] += (azar[s, 4] - 0.5) * 0.30; gy[s] += (azar[s, 5] - 0.5) * 0.24; falta = s & (azar[:, 6] < 0.34 * (1.4 - d)); tierra -= 0.30 * paso(1.05, 0.25, campo(f)) * lejos; verdor = 0.35 * paso(1.1, 0.4, campo(f)) * lejos
    if variante == "levantada":
        eje = lambda x: 0.9 * np.sin(x * 0.9 + 0.6 + 2.2 * (num - 1)); d = np.abs(cy - eje(cx)); s = (d < 0.8) & (np.abs(cx) < 2.6) & adentro; h = (1 - d / 0.9) * (1 - (np.abs(cx) / 3) ** 3); alza[s] += 0.27 * h[s] + 0.03 * azar[s, 3]; gx[s] += (azar[s, 4] - 0.5) * 0.24; gy[s] += (azar[s, 5] - 0.5) * 0.20 - 0.20 * np.sign(cy - eje(cx))[s] * h[s]; falta = s & (azar[:, 6] < 0.07); tierra += 0.20 * np.exp(-((Y - eje(X)) / 0.42) ** 2) * (1 - np.clip(np.abs(X) / 2.8, 0, 1) ** 3) * lejos
    if variante == "tierra": f = gira(((-0.8, -0.6, 1.7), (0.9, 0.9, 1.5))); s = (zona(f) < 1) & adentro; falta = s & (azar[:, 6] > 0.17); q = s & ~falta; alza[q] -= 0.02 + 0.03 * azar[q, 3]; gx[q] += (azar[q, 4] - 0.5) * 0.12; gy[q] += (azar[q, 5] - 0.5) * 0.12; c = paso(1.1, 0.5, campo(f)) * lejos; tierra += c * (-0.055 + 0.022 * L1 + 0.012 * L2 + 0.004 * L3); verdor = 0.25 * c
    if variante == "limpia":                       # cada limpia tiene su propia mancha: una zona vencida, húmeda o con piedras de menos
        falta = adentro & (azar[:, 6] < 0.03); f = [(*az.uniform(-1.5, 1.5, 2), az.uniform(0.6, 1.1)) for _ in range(2)]; d = zona(f); s = (d < 1) & adentro; alza[s] -= 0.045 * (1 - d[s]) * (num % 2); falta |= s & (azar[:, 6] < 0.16 * (num > 1)); verdor = (0.25 + 0.25 * (num % 3)) * paso(1.1, 0.2, campo(f)) * lejos
    tierra += 0.006 * L2 * lejos
    # relieve de cada losa: borde gastado, esquinas partidas, centro pulido por las pisadas y alguna raja
    dx, dy = HX - np.abs(U), HY - np.abs(W); R = 0.035 + 0.045 * K[..., 7]; ex, ey = np.clip(R - dx, 0, None), np.clip(R - dy, 0, None); d = R - np.hypot(ex, ey) - 0.010 - 0.007 * orilla - 0.004 * fino; mella = np.clip(0.9 * orilla + 0.6 * otro - 1.1, 0, 1.4) * 0.035 * paso(0.16, 0.0, np.minimum(dx, dy)); d2 = np.clip((d - mella * 0.6) / (R * 0.8), -1, 1)
    perfil = np.where(d2 > 0, -0.022 * (1 - np.sqrt(1 - (1 - np.clip(d2, 0, 1)) ** 2 + 1e-9)) * 1.0, -0.022 + 0.09 * d2) - mella * 0.5; pul = np.clip(1 - np.maximum(np.abs(U / HX), np.abs(W / HY)), 0, 1); a = (K[..., 8] - 0.5) * 2.6 + 0.4; g = U * np.sin(a) - W * np.cos(a) + 0.030 * otro + 0.012 * medio + 0.004 * fino; raja = paso(0.013, 0.0, np.abs(g)) * (K[..., 9] < 0.30); escalon = 0.010 * (K[..., 9] < 0.15) * np.sign(g)
    H = perfil + 0.0042 * medio + 0.0022 * fino + 0.003 * bajo - 0.010 * pul ** 0.7 * (K[..., 3] > 0.35) - 0.026 * raja + escalon + alza[inv] + gx[inv] * U + gy[inv] * W; H = np.where(falta[inv], -9.0, H)
    tono = (0.80 + 0.28 * K[..., 2]) * (1 + 0.05 * medio + 0.03 * fino); clase = np.zeros_like(IDS); COL = np.array([1.02, 0.99, 0.92]) * tono[..., None] * (1 - 0.55 * raja)[..., None]; COL = COL * np.where(K[..., 5:6] > 0.75, [1.0, 0.93, 0.82], [1, 1, 1])
    if variante == "tallada":                         # la losa de ceremonia tiene su propia malla, tres veces más fina: ver talla()
        S = np.maximum(np.abs(X), np.abs(Y)) < 1.42; H = np.where(S, talla(X, Y, sem)[0], H); clase[S] = 1; tierra = np.where(S, -0.040 + 0.005 * L2, tierra)
    gana = paso(-0.004, 0.004, tierra - H); Z = np.maximum(H, tierra); suave_ = gana[..., None]; polvo = np.clip(0.30 * paso(0.3, 1.6, manchas + 0.5 * medio) + 0.35 * paso(0.05, 0.0, H - tierra), 0, 0.6)[..., None]; suelo = np.array([0.52, 0.42, 0.29]) * (0.82 + 0.10 * medio + 0.08 * fino + 0.10 * L2 * lejos)[..., None]; COL = COL * (1 - polvo) + np.array([0.50, 0.40, 0.28]) * polvo; COL = COL * (1 - suave_) + suelo * suave_
    # musgo: en las juntas, a manchas y donde lo pide la variante
    v = 0.62 * paso(0.045, 0.0, np.where(H < -1, 9, H - tierra)) * paso(-0.5, 0.9, manchas) + 0.50 * paso(1.1, 2.0, otro + 0.5 * medio) + verdor * (0.75 + 0.30 * L2 + 0.2 * L3) - 0.25 * pul * (1 - np.clip(verdor, 0, 1)); v = np.clip(v, 0, 1); Z = Z + 0.020 * v * np.clip(0.55 + 0.35 * fino + 0.25 * medio, 0, 1.5) * paso(0.2, 0.7, v)
    I, J = np.meshgrid(np.arange(N), np.arange(N), indexing="ij"); k = (I * (N + 1) + J).ravel(); q = np.stack([k, k + 1, k + N + 2, k + N + 1], 1)
    # la piedra y la tierra son dos capas que se cruzan: así el borde sale limpio, sin escalones
    HP = np.maximum(H + 0.012 * v * np.clip(0.55 + 0.35 * fino + 0.25 * medio, 0, 1.5) * paso(0.2, 0.7, v), tierra - 0.06); P2 = np.stack([X, Y, HP], 2).reshape(-1, 3); T = np.concatenate([np.clip(COL, 0.02, 1), v[..., None]], 2).reshape(-1, 4); q0 = q[((H - tierra).ravel()[q] > -0.035).any(1) & ~(clase.ravel()[q] == 1).all(1)]; e = P2[q0]; n = np.cross(e[:, 2] - e[:, 0], e[:, 3] - e[:, 1]); n /= np.linalg.norm(n, axis=1)[:, None]; tieso = n[:, 2] < 0.45; quien = np.where(tieso, 1, clase.ravel()[q0[:, 0]])
    p = CasaDetallada(r, "losa-detallada-" + nombre); p.marco = None
    for c, mat, esc in ((0, "cantera", 1.5), (1, "cantera", 1.5)):
        s = quien == c
        if not s.any(): continue
        h = q0[s]; usa, nuevo = np.unique(h, return_inverse=True); uv = P2[h][..., :2] / esc; giro = K[..., 4].ravel()[h[:, 0]][:, None] * 6.28; uv = np.stack([uv[..., 0] * np.cos(giro) - uv[..., 1] * np.sin(giro), uv[..., 0] * np.sin(giro) + uv[..., 1] * np.cos(giro)], 2) + K.reshape(-1, 10)[h[:, 0]][:, None, 5:7]      # cada losa sale de otra parte de la cantera
        if c == 1: pend = tieso[s]; w = P2[h]; eje = np.abs(n[s][:, 0]) > np.abs(n[s][:, 1]); uv[pend] = np.stack([np.where(eje[:, None], w[..., 1], w[..., 0]), w[..., 2]], 2)[pend] / esc
        p.sumar(P2[usa], T[usa], nuevo.reshape(h.shape), uv.reshape(-1, 2), mat)
    if variante == "tallada":
        nf = 97 * 3; w = np.arange(-nf, nf + 1) * D / 3; XT, YT = np.meshgrid(w, w); h, c, mus = talla(XT, YT, sem); a, b = np.meshgrid(np.arange(2 * nf), np.arange(2 * nf), indexing="ij"); k = (a * (2 * nf + 1) + b).ravel(); qf = np.stack([k, k + 1, k + 2 * nf + 2, k + 2 * nf + 1], 1); qf = qf[(h.ravel()[qf] > -0.066).any(1)]; pf = np.stack([XT, YT, h], 2).reshape(-1, 3); e = pf[qf]; n = np.cross(e[:, 2] - e[:, 0], e[:, 3] - e[:, 1]); n /= np.linalg.norm(n, axis=1)[:, None]
        uv = e[..., :2].copy(); s = n[:, 2] < 0.40; eje = np.abs(n[:, 0]) > np.abs(n[:, 1]); uv[s] = np.stack([np.where(eje[:, None], e[..., 1], e[..., 0]), e[..., 2]], 2)[s]; usa, nuevo = np.unique(qf, return_inverse=True); p.sumar(pf[usa], np.concatenate([c, mus[..., None]], 2).reshape(-1, 4)[usa], nuevo.reshape(qf.shape), uv.reshape(-1, 2) / 1.5, "cantera")
    def doble(m):                                     # el doble de puntos: la tierra lleva más detalle que la losa
        a = np.zeros((2 * N + 1, 2 * N + 1)); a[::2, ::2] = m; a[1::2, ::2] = (m[1:] + m[:-1]) / 2; a[:, 1::2] = (a[:, 2::2] + a[:, :-1:2]) / 2; return a
    N2 = 2 * N; lejos2 = doble(lejos); rep2 = lambda f, o: rep(f, 20 + o, N2, lejos2); terron, grano, seco = rep2(22, 1), rep2(60, 2), rep2(5, 3); HF, VF = doble(np.maximum(H, tierra - 0.06)), doble(v); ZT = doble(tierra); junto = np.clip((HF - ZT + 0.03) / 0.03, 0, 1)
    ZT = ZT + 0.0032 * np.abs(terron) - 0.002 + 0.0012 * grano + 0.005 * junto + 0.016 * VF * paso(0.2, 0.7, VF) * np.clip(0.6 + 0.3 * terron, 0, 1.4); xs = -3 + np.arange(N2 + 1) * D / 2; XF, YF = np.meshgrid(xs, xs); PT = np.stack([XF, YF, ZT], 2).reshape(-1, 3); I, J = np.meshgrid(np.arange(N2), np.arange(N2), indexing="ij"); k = (I * (N2 + 1) + J).ravel(); qt = np.stack([k, k + 1, k + N2 + 2, k + N2 + 1], 1); qt = qt[((ZT - HF).ravel()[qt] > -0.004).any(1)]
    tt = (0.86 + 0.07 * seco + 0.04 * terron - 0.16 * junto)[..., None] * np.array([1, 0.97, 0.93]); TT = np.concatenate([np.clip(tt, 0.3, 1), np.clip(VF * 1.1 - 0.12, 0, 1)[..., None]], 2).reshape(-1, 4); usa, nuevo = np.unique(qt, return_inverse=True); p.sumar(PT[usa], TT[usa], nuevo.reshape(qt.shape), (PT[qt][..., :2] / 2).reshape(-1, 2), "tierra")
    # piedritas medio enterradas y hojas secas
    libre = np.argwhere((ZT - HF > 0.004) & (np.maximum(np.abs(XF), np.abs(YF)) < 2.93)); cuanta = int(min(2600, len(libre) * (D / 2) ** 2 * 520)); az2 = np.random.default_rng(sem + 40); sitio = libre[az2.integers(0, len(libre), cuanta)]; radio = np.clip(0.0035 + az2.exponential(0.0032, cuanta), 0, 0.022); fi = np.linspace(-1.5, 1.5, 5); gi = np.linspace(0, 2 * np.pi, 8)[:-1]; base = np.stack([np.cos(fi)[:, None] * np.cos(gi), np.cos(fi)[:, None] * np.sin(gi), np.sin(fi)[:, None] * np.ones(7)], 2).reshape(-1, 3)
    bola = base[None] * (1 + az2.normal(0, 0.10, (cuanta, 35, 1))) * np.stack([az2.uniform(0.9, 1.5, cuanta), az2.uniform(0.7, 1.0, cuanta), az2.uniform(0.45, 0.8, cuanta)], 1)[:, None] * radio[:, None, None]; g = az2.uniform(0, 6.28, cuanta)[:, None]; x, y = bola[..., 0] * np.cos(g) - bola[..., 1] * np.sin(g), bola[..., 0] * np.sin(g) + bola[..., 1] * np.cos(g); cen = PT.reshape(N2 + 1, N2 + 1, 3)[sitio[:, 0], sitio[:, 1]]; bola = np.stack([x, y, bola[..., 2]], 2) + cen[:, None] + np.array([0, 0, 0.15]) * radio[:, None, None]
    a, b = np.meshgrid(np.arange(4), np.arange(7), indexing="ij"); cq = np.stack([a * 7 + b, a * 7 + (b + 1) % 7, (a + 1) * 7 + (b + 1) % 7, (a + 1) * 7 + b], 2).reshape(-1, 4); caras = (cq[None] + np.arange(cuanta)[:, None, None] * 35).reshape(-1, 4); bp = bola.reshape(-1, 3); col = np.array([[0.95, 0.90, 0.80], [0.80, 0.66, 0.50], [0.62, 0.60, 0.56]])[az2.integers(0, 3, cuanta)] * az2.uniform(0.65, 1, (cuanta, 1)); p.sumar(bp, np.repeat(np.concatenate([col, np.zeros((cuanta, 1))], 1), 35, 0), caras, (bp[caras][..., :2] * 0.9 + bp[caras][..., 2:] * 0.4).reshape(-1, 2), "piedra")
    ZZ = np.maximum(ZT, HF)
    for _ in range({"limpia": 16, "tallada": 14}.get(variante, 30)):
        x, y = az2.uniform(-2.8, 2.8, 2) if az2.random() < 0.35 else PT.reshape(N2 + 1, N2 + 1, 3)[tuple(libre[az2.integers(len(libre))])][:2]; L = az2.uniform(0.035, 0.075); g = az2.uniform(0, 6.28); d = np.array([math.cos(g), math.sin(g), 0]); l = np.array([-d[1], d[0], 0]); e = np.linspace(0, 1, 9)[:, None]; s = np.linspace(-1, 1, 5)[None]; w = L * 0.30 * np.sin(np.pi * np.clip(0.04 + 0.94 * e ** 0.9, 0, 1)) ** 0.8; rul = az2.uniform(0.1, 0.5)
        P = d * ((e - 0.5) * L * np.ones_like(s))[..., None] + l * (w * s)[..., None] + np.array([x, y, 0]); ii, jj = np.clip(np.round((P[..., 1] + 3) / D * 2).astype(int), 0, N2), np.clip(np.round((P[..., 0] + 3) / D * 2).astype(int), 0, N2); P[..., 2] = ZZ[ii, jj].max() * 0.6 + ZZ[ii, jj].mean() * 0.4 + 0.002 + rul * w * s ** 2 + rul * L * 0.35 * (e - 0.4) ** 2 + 0.002 * np.sin(e * 9 + g); lamina(p, P, np.ones((9, 5, 3)) * np.array([[0.62, 0.36, 0.13], [0.50, 0.27, 0.10], [0.66, 0.48, 0.18], [0.36, 0.21, 0.10]][az2.integers(4)]) * az2.uniform(0.7, 1.05), None, 0.0004)
    # lo suelto: hierba en las juntas, piedritas y pedazos de losa
    alto_en = lambda x, y: float(Z[int(round((y + 3) / D)), int(round((x + 3) / D))]); junta = np.argwhere((H - tierra < 0.004) & (np.maximum(np.abs(X), np.abs(Y)) < 2.9) & (v > 0.12)); cuantas = {"limpia": 45, "musgo": 150, "hundida": 110, "levantada": 80, "tierra": 130, "tallada": 50}[variante]
    for i, j in junta[az.integers(0, len(junta), cuantas)]: p.d.hierba((X[i, j], Y[i, j], Z[i, j] - 0.004), int(az.integers(5, 17)), az.uniform(0.05, 0.19))
    for _ in range({"limpia": 14, "tallada": 12, "musgo": 12}.get(variante, 46)):
        x, y = (float(q) for q in az.uniform(-2.8, 2.8, 2)); t = az.uniform(0.025, 0.07) * (1 if az.random() < 0.8 or variante in ("limpia", "tallada", "musgo") else 2.4); roca(p, r, (x, y, alto_en(x, y) + t * 0.2), (t * 1.6, t * 1.1, t * 0.8), (az.normal(0, 0.25), az.normal(0, 0.25), az.uniform(0, 6)), 6, TONOS[az.integers(5)], -0.2, 0.2, 0.02, False)
    return p.terminar()

if __name__ == "__main__": modo, n = sys.argv[-2:]; entregar(hacer(n), "losa-detallada-" + n, modo, ((6, -7.6, 7.6), (-0.6, -0.4, 0.2), 50), ((0.7, -3.0, 1.5), (0.0, -0.6, -0.1), 34), -0.6)
