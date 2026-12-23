"""Espantapájaros detallado: cabeza de arpillera cosida, sombrero de paja, túnica remendada con soga a la cintura y paja que se escapa.

El frente mira hacia -y. Todo va en las coordenadas del palo (p.marco)."""
from telas import *
from plantas import tallo
HILO = (0.055, 0.04, 0.03); SOGA = (0.50, 0.38, 0.22)

def manojo(p, o, d, n, largo, abre, grueso=0.02, cae=0.25):
    """Puñado de paja que sale de o hacia d."""
    az = p.az; o, d = np.array(o, float), np.array(d, float); d /= np.linalg.norm(d); a = np.cross(d, [0.2, 0.3, 0.93]); a /= np.linalg.norm(a); b = np.cross(d, a); r = np.sqrt(az.random(n)) * grueso; g = az.uniform(0, 6.283, n); f = a * np.cos(g)[:, None] + b * np.sin(g)[:, None]
    q = o + f * r[:, None]; v = d + f * (abre * (0.3 + r / grueso))[:, None] + az.normal(0, abre * 0.35, (n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; L = largo * az.uniform(0.45, 1.15, n)[:, None]; l = np.cross(v, az.normal(0, 1, (n, 3))); l /= np.linalg.norm(l, axis=1)[:, None]; w = az.uniform(0.0014, 0.0028, n)[:, None]; filas = []
    dobla = az.normal(0, 0.12, (n, 3)) * L
    for e in (0, 0.4, 0.75, 1): c = q + v * L * e + dobla * e * e - np.array([0, 0, cae]) * L * e * e; filas += [c - l * w * (1 - 0.5 * e), c + l * w * (1 - 0.5 * e)]
    k = np.arange(n)[:, None] * 8; h = np.concatenate([k + [0, 1, 3, 2], k + [2, 3, 5, 4], k + [4, 5, 7, 6]], 1).reshape(-1, 4); h = np.concatenate([h, h[:, ::-1] + 8 * n]); T = np.repeat(np.concatenate([np.array([1.0, 0.86, 0.56]) * az.uniform(0.55, 1.0, n)[:, None], np.zeros((n, 1))], 1), 8, 0); T[0::8, :3] *= 0.55; T[1::8, :3] *= 0.55
    p.sumar(np.tile(np.stack(filas, 1).reshape(-1, 3), (2, 1)), np.tile(T, (2, 1)), h, np.tile([[0.3, 0.3], [0.306, 0.3], [0.306, 0.34], [0.3, 0.34]], (len(h), 1)), "paja")

def puntada(p, a, b, fuera, r=0.0026, color=HILO):
    a, b, f = (np.array(q, float) for q in (a, b, fuera)); tallo(p, [a + (b - a) * e + f * (0.0065 * math.sin(math.pi * e) - 0.002) for e in np.linspace(0, 1, 7)], r, r, color, 6, "lino")

def soga(p, C, r=0.0075):
    """Soga retorcida que sigue los puntos C: tres cabos."""
    C = np.array(C, float); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; a = np.cross(D, [0.13, 0.21, 0.97]); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b = np.cross(D, a); s = np.concatenate([[0], np.linalg.norm(np.diff(C, axis=0), axis=1).cumsum()])
    for i in range(3): g = s / (r * 6.5) * 2 * np.pi / 1.4 + i * 2.094; tallo(p, C + (a * np.cos(g)[:, None] + b * np.sin(g)[:, None]) * r * 0.55, r * 0.62, r * 0.62, [q * (0.8 + 0.12 * i) for q in SOGA], 6, "lino")

def cabeza(p):
    alturas = [1.455, 1.495, 1.535, 1.562, 1.60, 1.66, 1.74, 1.82, 1.89, 1.94, 1.965]; radios = [0.125, 0.098, 0.060, 0.056, 0.098, 0.142, 0.163, 0.157, 0.128, 0.075, 0.004]; nz, ng = 60, 96
    e = np.linspace(0, len(alturas) - 1, nz); Z = afina(np.array([[[z, r, 0]] for z, r in zip(alturas, radios)], float), 8)[:, 0]; Z = Z[np.linspace(0, len(Z) - 1, nz).astype(int)]
    def punto(g, z):
        r = np.interp(z, Z[:, 0], Z[:, 1]); f = math.exp(-((z - 1.55) / 0.055) ** 2); arriba = suave(1.86, 1.95, z); r *= 1 + 0.13 * f * math.sin(g * 13 + 0.6 * math.sin(g * 3)) + 0.05 * suave(1.58, 1.60, z) * suave(1.80, 1.62, z) * math.sin(g * 13 + 0.6 * math.sin(g * 3)) + 0.06 * arriba * math.sin(g * 8)
        c = V((r * math.cos(g), r * math.sin(g) * 0.94, z)); k = ruido(V((math.cos(g) * 1.4, math.sin(g) * 1.4, z * 9))) * 0.012 + ruido(c * 24) * 0.0035; hundido = sum(0.013 * math.exp(-(((g - 4.712 - q) / 0.17) ** 2 + ((z - 1.775) / 0.024) ** 2)) for q in (-0.42, 0.42)); nariz = 0.018 * math.exp(-(((g - 4.712) / 0.14) ** 2 + ((z - 1.735) / 0.03) ** 2)); s = (r + (k - hundido + nariz) * suave(1.965, 1.93, z)) / max(r, 1e-4); return np.array([c.x * s, c.y * s, z])
    P, U, T = [], [], []
    for z in Z[:, 0]:
        for j in range(ng + 1):
            g = 2 * math.pi * j / ng; q = punto(g, z); P.append(q); U.append((g * 0.16 / 0.3, z / 0.3)); c = V(q); m = 0.95 + 0.25 * ruido(c * 9) + 0.12 * ruido(c * 30); pliegue = 1 - 0.35 * math.exp(-((z - 1.55) / 0.03) ** 2); sucio = suave(0.0, 0.5, ruido(c * 6 + V((4, 0, 0)))) * 0.35; T.append((*(np.array([0.62, 0.47, 0.28]) * m * pliegue * (1 - sucio) + np.array([0.16, 0.11, 0.06]) * sucio), 0))
    eje = V((0, 0, 1.75)); p.rejilla(np.array(P).reshape(nz, ng + 1, 3), U, T, "lino", lambda m: V((m.x, m.y, (m.z - 1.75) * 0.3)))
    en = lambda a, z, alza=0.003: punto(4.712 + a, z) + np.array([math.cos(4.712 + a), math.sin(4.712 + a), 0]) * alza; fuera = lambda a: np.array([math.cos(4.712 + a), math.sin(4.712 + a), 0])
    # ojo izquierdo: botón de madera; derecho: cruz de hilo
    a, z = -0.42, 1.778; c, f = en(a, z, 0.006), fuera(a); l = np.cross([0, 0, 1], f); arriba = np.array([0, 0, 1.0]); disco = [[c + (l * math.cos(g) + arriba * math.sin(g)) * r + f * h for g in np.linspace(0, 2 * math.pi, 21)] for r, h in ((0.023, -0.006), (0.024, 0.003), (0.0215, 0.006), (0.018, 0.0035), (0.0005, 0.0035))]
    p.rejilla(disco, [(0.3 + 0.05 * q[0], 0.4 + 0.05 * q[2]) for fila in disco for q in fila], [(0.30, 0.18, 0.10, 0)] * 105, "madera", V(f))
    for s in (-1, 1): puntada(p, c + (l * 0.007 * s + arriba * 0.007) + f * 0.004, c - (l * 0.007 * s + arriba * 0.007) + f * 0.004, f, 0.0016)
    for s in (-1, 1): puntada(p, en(0.42 - 0.13, 1.778 - 0.022 * s), en(0.42 + 0.13, 1.778 + 0.022 * s), fuera(0.42), 0.0036)
    boca = [(q, 1.672 + 0.030 * (q / 0.55) ** 2 + 0.004 * math.sin(q * 13)) for q in np.linspace(-0.55, 0.55, 12)]                  # boca torcida
    for (a0, z0), (a1, z1) in zip(boca, boca[1:]): puntada(p, en(a0, z0), en(a1, z1), fuera((a0 + a1) / 2), 0.0028)
    for a0, z0 in boca[1:-1:2]: puntada(p, en(a0 - 0.02, z0 - 0.015), en(a0 + 0.02, z0 + 0.015), fuera(a0), 0.0024)
    for z in np.arange(1.60, 1.90, 0.021): puntada(p, en(1.55, z), en(1.70, z + 0.008), fuera(1.62), 0.0022)                       # costura del costado
    soga(p, [(0.066 * math.cos(g), 0.063 * math.sin(g), 1.545 + 0.011 * g / 6.283) for g in np.linspace(0, 12.7, 150)], 0.0062); soga(p, [(0.05 * math.sin(e * 2.2) * e + 0.01, -0.066 - 0.035 * e, 1.55 - 0.12 * e) for e in np.linspace(0, 1, 26)], 0.0055)
    for g in np.linspace(0, 6.28, 53)[:-1] + p.az.normal(0, 0.04, 52): manojo(p, (0.103 * math.cos(g), 0.097 * math.sin(g), 1.447), (math.cos(g + p.az.normal(0, 0.25)), math.sin(g), -0.8), 7, 0.085 * p.az.uniform(0.7, 1.3), 0.15, 0.006, 0.35)      # sale por debajo del borde de la bolsa, sin tocarla
    for a, z in ((1.62, 1.70), (-2.1, 1.83)): manojo(p, en(a, z, -0.01), fuera(a), 14, 0.07, 0.35, 0.007)                        # descosidos
    # sombrero: ladeado, ala vencida, trenza en espiral y hebras sueltas
    marco = p.marco; p.marco = p.M() @ Matrix.Translation((0.012, 0.0, 1.868)) @ Matrix.Rotation(0.13, 4, "Y") @ Matrix.Rotation(-0.10, 4, "X"); perfil = [(0.003, 0.300), (0.050, 0.292), (0.088, 0.262), (0.112, 0.200), (0.136, 0.115), (0.157, 0.030), (0.180, 0.004), (0.245, -0.004), (0.315, -0.020), (0.385, -0.052)]
    L = afina(np.array([[[r, z, 0]] for r, z in perfil], float), 9)[:, 0]; largo = np.concatenate([[0], np.linalg.norm(np.diff(L[:, :2], axis=0), axis=1).cumsum()]); na, nb = len(L), 120; S = np.zeros((na, nb + 1, 3)); T = np.ones((na, nb + 1, 4)); UV = np.zeros((na, nb + 1, 2))
    for i in range(na):
        r, z = L[i, :2]; ala = suave(0.17, 0.38, r)
        for j in range(nb + 1):
            g = 2 * math.pi * j / nb; trenza = (largo[i] / 0.017 + j / nb) % 1; panza = math.sin(math.pi * trenza); q = V((math.cos(g), math.sin(g), i * 0.05)); abolla = 0.028 * suave(0.12, 0.25, z) * math.exp(-((math.cos(g - 4.4) - 1) / 0.35) ** 2) + 0.010 * ruido(q * 1.7); rr = max(0.002, r - abolla * suave(0.02, 0.09, r) + 0.0032 * panza + ala * 0.022 * ruido(q * 2.1))
            S[i, j] = (rr * math.cos(g), rr * math.sin(g), z + ala * (0.040 * math.sin(g * 2 + 0.8) + 0.018 * math.sin(g * 5) - 0.03 * max(0, math.cos(g - 0.9))) + 0.003 * panza); k = (0.62 + 0.38 * panza) * (0.95 + 0.22 * ruido(q * 5)) * (0.9 + 0.1 * math.sin(j * 1.9 + i * 2)); T[i, j] = (k, k * 0.88, k * 0.62, 0); UV[i, j] = (g * 0.9, largo[i] * 0.35)
    N = np.cross(np.gradient(S, axis=0), np.gradient(S, axis=1)); N *= np.sign(N[..., 2:].mean()); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; N[0] = (0, 0, 1); ab = np.gradient(S, axis=0); ab /= np.linalg.norm(ab, axis=2, keepdims=True) + 1e-9
    p.rejilla(S, UV.reshape(-1, 2), T.reshape(-1, 4), "paja", (0, 0, 1)); D = T.copy(); D[..., :3] *= 0.55; p.rejilla(S - N * 0.006, UV.reshape(-1, 2), D.reshape(-1, 4), "paja", (0, 0, -1)); giro = np.stack([-S[..., 1], S[..., 0], np.zeros(S.shape[:2])], 2); giro /= np.linalg.norm(giro, axis=2, keepdims=True) + 1e-9
    p.hebras(S[3:], N[3:], giro[3:], 2600, 0.055, 0.0017, 0.0022, T[3:], 0); p.hebras(S[3:], N[3:], ab[3:], 420, 0.05, 0.0015, 0.010, T[3:], 0); p.hebras(S[-10:], N[-10:], ab[-10:], 900, 0.055, 0.0018, 0.004, T[-10:], 0, cuelga=0.012, desde=0.6)
    i0 = int(np.argmin(np.abs(L[:, 1] - 0.060))); i1 = int(np.argmin(np.abs(L[:, 1] - 0.022)))                                                      # cinta
    pano(p, S[i0 - 2:i1 + 2] + N[i0 - 2:i1 + 2] * 0.006, tenido((0.26, 0.30, 0.38)), (), 0, 0.001, 1, 21); p.marco = marco

def ropa(p):
    """Túnica vieja: un saco ceñido con soga, mangas anchas, ruedo roto y dos remiendos."""
    c = tenido((0.56, 0.31, 0.19)); n = 72; filas = []; IC = 11
    for i in range(29):
        t = i / 28; r = []; cint = math.exp(-((i - IC) / 2.6) ** 2)
        for j in range(n + 1): g = 2 * math.pi * j / n; pl = 1 + (0.05 + 0.15 * t) * math.sin(g * 9 + 1) + 0.06 * t * math.sin(g * 5); ax, ay = (0.25 + 0.11 * t) * (1 - 0.36 * cint), (0.06 + 0.17 * t) * (1 - 0.10 * cint); r.append((ax * math.cos(g) * pl, ay * math.sin(g) * pl, 1.47 + 0.02 * math.cos(g) - 0.86 * t))
        filas.append(r)
    F = np.array(filas); Q = caida(F, lambda i, j: i in (0, IC), 0.02, ((0.6, -1, 0), 40), 50, tubo=True, sem=9); pano(p, Q, c, ("a1",), 0.13, fino=4, sem=9); afuera = lambda M: M - np.stack([M[..., 0] * 0, M[..., 1] * 0, M[..., 2]], -1)
    cin = F[IC]; g = np.linspace(0, 1, 160); ida = np.stack([np.interp(g, np.linspace(0, 1, n + 1), cin[:, q]) for q in range(3)], 1); rad = ida * [1, 1, 0]; rad /= np.linalg.norm(rad, axis=1)[:, None]
    for h in (-0.009, 0.007): soga(p, ida + rad * 0.009 + [0, 0, h], 0.0078)
    nudo = ida[int(0.72 * 159)] + rad[int(0.72 * 159)] * 0.018; soga(p, [nudo + [0.017 * math.cos(q), 0.010 * math.sin(q * 2) - 0.004, 0.019 * math.sin(q)] for q in np.linspace(0, 6.3, 40)], 0.0078)
    for s, l in ((-1, 0.20), (1, 0.27)):
        cen = [nudo + [s * 0.045 * e + 0.006 * math.sin(e * 7), -0.03 * math.sin(e * 2.4) - 0.012, -l * e] for e in np.linspace(0, 1, 34)]; soga(p, cen, 0.0068); manojo(p, cen[-1], (0, 0, -1), 14, 0.03, 0.2, 0.005)
    for i0, i1, j0, j1, col in ((14, 21, 55, 61, (0.72, 0.58, 0.32)), (3, 8, 47, 52, (0.30, 0.36, 0.44))):                            # remiendos, con puntadas flojas
        M = Q[i0:i1, j0:j1]; o = afuera(M); o /= np.linalg.norm(o, axis=2, keepdims=True); R = pano(p, M + o * 0.007, tenido(col), (), 0, 0.001, 3, i0); A, B = R.shape[:2]; m = R.mean((0, 1)); f = m * [1, 1, 0]; f = f / np.linalg.norm(f)
        for borde in (R[0], R[-1], R[:, 0], R[:, -1]):
            for k in range(2, len(borde) - 1, 3): v = borde[k] - m; v = v / np.linalg.norm(v); puntada(p, borde[k] - v * 0.010 + f * 0.002, borde[k] + v * 0.008 + f * 0.001, f, 0.0017, (0.75, 0.66, 0.45))
    for s in (-1, 1):
        eje = lambda x: 1.42 + x * 0.02 / 0.72                                   # altura del palo, que está inclinado
        filas = []
        for i in range(17):
            e = i / 16; x = s * (0.12 + 0.54 * e); r = 0.057 + 0.022 * min(1, e * 2.2); fila = []
            for g in np.linspace(0, 2 * math.pi, 31):
                b = max(0, -math.cos(g)); pl = 1 + 0.10 * b * math.sin(e * 17 + 1.3 * math.sin(g) + s) + 0.05 * math.sin(g * 5 + e * 4) * suave(0.1, 0.5, 1 - math.cos(g)); fila.append((x + s * 0.03 * b * e, r * pl * math.sin(g), eje(x) + 0.004 + r * pl * math.cos(g) * (1 + b * (0.25 + 1.15 * e))))      # la boca de la manga cuelga
            filas.append(fila)
        M = caida(np.array(filas), lambda i, j: i == 0 or (j % 30 <= 4 or j % 30 >= 26), 0.02, None, 40, tubo=True, sem=11 + s)     # el tercio de arriba apoya en el palo; el resto cuelga
        dy, dz = M[..., 1], M[..., 2] - eje(M[..., 0]); d = np.hypot(dy, dz) + 1e-9; k = np.maximum(1, np.linspace(0.055, 0.060, len(M))[:, None] / d); M[..., 1] = dy * k; M[..., 2] = eje(M[..., 0]) + dz * k      # la tela no entra en el palo
        pano(p, M, c, ("a1",), 0.05, fino=3, sem=11 + s)
        for j in range(-8, 9): g = j * 0.27; h = np.array([0, math.sin(g), math.cos(g)]); o = np.array([s * 0.12, 0, eje(s * 0.12) + 0.004]) + h * 0.061; puntada(p, o + [s * 0.016, 0, 0], o - [s * 0.012, 0, 0], h, 0.0019, (0.75, 0.66, 0.45))      # cosida al hombro
        manojo(p, (s * 0.54, 0, eje(s * 0.54) - 0.01), (s, 0, -0.12), 260, 0.34, 0.17, 0.036, 0.5); soga(p, [(s * 0.665 + 0.004 * q / 6.283, 0.052 * math.cos(q), eje(s * 0.665) + 0.052 * math.sin(q)) for q in np.linspace(0, 12.7, 110)], 0.0055)      # manos: atados de paja
    for q in np.linspace(0, 6.28, 13): manojo(p, (0.17 * math.cos(q), 0.12 * math.sin(q), 0.66), (0.4 * math.cos(q), 0.4 * math.sin(q), -1), 26, 0.17, 0.2, 0.05, 0)
