"""Piedra suelta partida: caras planas de fractura, cantos vivos, poros y grano fino. La usan los escombros y el cascote.

Es un poliedro (caja más planos de rotura al azar) con el relieve calculado con numpy, así que se pueden hacer cientos.
"""
from casas_detalladas import *
MEZCLAS["cantera"] = "musgo"; FOTOS["cantera"] = ("cantera", 1.5)
if "cantera" not in MATS: MATS.append("cantera")
_t = np.random.default_rng(99).permutation(256); _t = np.concatenate([_t, _t, _t]); _g = np.random.default_rng(98).normal(size=(256, 3)); _g /= np.linalg.norm(_g, axis=1)[:, None]

TONOS = ((0.98, 0.95, 0.88), (0.86, 0.86, 0.82), (0.96, 0.89, 0.77), (0.74, 0.74, 0.71), (0.93, 0.92, 0.86))

def perlin(P):
    """Ruido 3D para muchos puntos a la vez, más o menos entre -1 y 1."""
    i = np.floor(P).astype(int); f = P - i; i &= 255; u = f * f * f * (f * (f * 6 - 15) + 10); s = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): h = _t[_t[_t[i[..., 0] + a] + i[..., 1] + b] + i[..., 2] + c]; s = s + ((_g[h] * (f - np.array([a, b, c]))).sum(-1)) * (u[..., 0] if a else 1 - u[..., 0]) * (u[..., 1] if b else 1 - u[..., 1]) * (u[..., 2] if c else 1 - u[..., 2])
    return s * 1.7

def roca(p, r, centro, tam, giro=(0, 0, 0), cortes=5, tinte=(0.95, 0.94, 0.86), musgo=0.0, labrada=0.6, paso_m=0.02, piso=True, tope=64, redonda=False):
    """labrada: qué parte de las caras de la caja conserva la talla del sillar; el resto es rotura. piso: se mancha de tierra abajo."""
    az = np.random.default_rng(r.randrange(10 ** 9)); h = np.array(tam) / 2; S = az.uniform(-80, 80, 3); chica = min(1.0, float(h.min()) / 0.12); N, D, F = [], [], []
    for e in range(3):
        for sg in (-1, 1): n = np.zeros(3); n[e] = sg; n += az.normal(0, 0.045, 3); n /= np.linalg.norm(n); N.append(n); D.append((np.abs(n) * h).sum() * az.uniform(0.86, 0.94)); F.append(az.random() > labrada)
    if redonda:                                   # peñasco: muchas caras repartidas alrededor, sin restos de la caja
        N, D, F = [], [], []; k = np.arange(20) + 0.5; z = 1 - k / 10; a = k * 2.39996 + az.uniform(0, 6); q = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1) + az.normal(0, 0.22, (20, 3))
        for n in q / np.linalg.norm(q, axis=1)[:, None]: N.append(n); D.append(np.linalg.norm(n * h) * az.uniform(0.70, 0.98)); F.append(az.random() < 0.75)
    for _ in range(0 if redonda else cortes):                       # roturas: la mayoría se come un canto o una esquina
        n = az.choice([-1, 1], 3) * az.uniform(0.35, 1, 3); k = az.integers(3)
        if az.random() < 0.6: n[k] *= 0.12
        n = n / h ** 0.6; n /= np.linalg.norm(n); D.append((np.abs(n) * h).sum() * az.uniform(0.62, 0.88)); N.append(n); F.append(True)
    N, D, F = np.array(N), np.array(D), np.array(F, float); giros, corre = az.uniform(0, 6.28, len(N)), az.random((len(N), 2)); R = np.array((Matrix.Rotation(giro[2], 3, "Z") @ Matrix.Rotation(giro[1], 3, "Y") @ Matrix.Rotation(giro[0], 3, "X"))); m = int(np.clip(2 * h.max() / paso_m, 7, tope)); g = np.tan(np.linspace(-1, 1, m + 1) * 0.72) / math.tan(0.72); Q, CF, n0 = [], [], 0
    for e in range(3):
        a, b = (e + 1) % 3, (e + 2) % 3
        for sg in (-1, 1):
            q = np.zeros((m + 1, m + 1, 3)); q[..., e] = sg; q[..., a], q[..., b] = np.meshgrid(g, g, indexing="ij"); Q.append((q * h).reshape(-1, 3)); i, j = np.meshgrid(np.arange(m), np.arange(m), indexing="ij"); k = (i * (m + 1) + j).ravel() + n0; c = np.stack([k, k + m + 1, k + m + 2, k + 1], 1); CF.append(c if sg > 0 else c[:, ::-1]); n0 += (m + 1) ** 2
    Q = np.concatenate(Q); dir_ = Q / np.linalg.norm(Q, axis=1)[:, None]; dn = dir_ @ N.T; q0 = dir_ * h.min() ; W = dir_ * np.linalg.norm(h) * 0.6 + S
    basto = perlin(W * 5) + 0.5 * perlin(W * 11); fino = perlin(W * 24) + 0.6 * perlin(W * 52); concha = np.abs(perlin(W * 7 + 9)) ; escal = 0.5 - np.abs((perlin(W * 3.1 + 20) * 3) % 1 - 0.5)      # escalones de la fractura
    hunde = np.stack([(0.004 * basto + 0.0022 * fino) * (1 - f) + (0.016 * basto + 0.012 * concha + 0.016 * escal + 0.004 * fino) * f for f in F], 1) * (0.35 + 0.65 * chica); rad = np.where(dn > 0.08, (D - hunde) / np.maximum(dn, 0.08), 1e9); orden = np.partition(rad, 1, axis=1); cual = rad.argmin(1); L = orden[:, 0]; canto = np.exp(-(orden[:, 1] - L) / (0.012 * chica + 0.002)); L = L - 0.007 * chica * canto * (1 + 0.9 * basto) - 0.03 * chica * canto * np.clip(perlin(W * 9 + 40) - 0.25, 0, 1)      # cantos vivos, saltados de a trechos
    P = dir_ * L[:, None]; X = P + S; poro = np.clip(perlin(X * 34) - 0.30, 0, 1) * np.clip(perlin(X * 5) + 0.35, 0, 1); P = P - dir_ * (0.030 * poro * chica)[:, None]; P = P - dir_ * (0.0016 * chica * perlin(X * 95))[:, None]; rota = F[cual]; M = P @ R.T + np.array(centro); nz = (N[cual] @ R.T)[:, 2] + 0.25 * fino * 0.3
    # color: cara vieja, gris y sucia; rotura, más clara y ocre; canto gastado claro; abajo, tierra
    man = perlin(M * 2.3) + 0.5 * perlin(M * 6); T = np.array(tinte)[None] * (1 + 0.13 * man + 0.05 * fino + 0.05 * perlin(X * 60))[:, None]; pon = lambda T, c, k: T * (1 - k[:, None]) + np.array(c) * k[:, None]; T = pon(T, (0.56, 0.54, 0.48), 0.55 * (1 - rota) * np.clip(0.55 + man, 0, 1)); T = pon(T, (1.0, 0.86, 0.64), 0.40 * rota * np.clip(0.4 + basto, 0, 1)); T = pon(T, (1.0, 0.98, 0.90), 0.45 * canto * np.clip(0.6 + basto, 0, 1)); T *= (1 - 0.55 * np.clip(poro * 4, 0, 1))[:, None]
    if piso: T = pon(T, (0.52, 0.42, 0.30), 0.75 * np.clip(1 - (M[:, 2] - 0.06 * man) / 0.16, 0, 1)); T = pon(T, (0.60, 0.50, 0.37), 0.45 * np.clip(nz, 0, 1) * np.clip(0.3 + basto, 0, 1))
    v = np.clip((musgo + 0.55 * np.clip(nz, 0, 1) - 0.35 * rota + 0.75 * man - 0.34) / 0.45, 0, 0.9) * (1 - 0.6 * canto); uv = []
    for c in CF:                                  # la foto se apoya en cada cara de la roca: así no se estira
        k = cual[c[:, 0]]; e = np.abs(N[k]).argmax(1); fila = np.arange(len(c))[:, None], np.arange(4)[None]; x, y = P[c][(*fila, ((e + 1) % 3)[:, None])], P[c][(*fila, ((e + 2) % 3)[:, None])]; w = giros[k][:, None]; uv.append((np.stack([x * np.cos(w) - y * np.sin(w), x * np.sin(w) + y * np.cos(w)], 2) / 1.5 + corre[k][:, None]).reshape(-1, 2))
    _, uno, otra = np.unique(np.round(Q, 5), axis=0, return_index=True, return_inverse=True); otra = otra.ravel(); viejo = p.marco; p.marco = None; p.sumar(M[uno], np.clip(np.concatenate([T, v[:, None]], 1), 0.02, 1)[uno], otra[np.concatenate(CF)], np.concatenate(uv), "cantera"); p.marco = viejo
