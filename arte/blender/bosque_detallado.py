"""Árboles, rocas, tocón y matas con calidad para Unreal. Mismas medidas que bosque.py.

Uso:  blender --background --python arte/blender/bosque_detallado.py -- [vista|cerca|exportar] [encina|pino|joven|tocon|roca-1|roca-2|roca-3|mata-1|mata-2|mata-3]
Las ramas crecen solas: se reparten puntos por la copa y cada rama avanza hacia los que tiene cerca (colonización del espacio).
Cada hoja y cada aguja es geometría. La corteza sale en relieve de la misma foto que la pinta. Con `-2` al final sale otro ejemplar.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casas_detalladas import *
import casas_detalladas as base
from piedras import roca, TONOS
from telas_y_maderas import paso, tira
MEZCLAS["corteza"] = "musgo"; FOTOS["corteza"] = ("corteza", 0.8); MEZCLAS["follaje"] = None; FOTOS["follaje"] = ("hoja", 1); MATS += ["corteza", "follaje"]; VAR = 0
def _alto():
    """La altura de la corteza sale de la foto: lo hondo es oscuro."""
    im = bpy.data.images.load(os.path.join(RAIZ, "texturas", "corteza_diff_1k.jpg")); w, h = im.size; q = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(h, w, 4)[..., :3].mean(2); k = w // 512; q = q.reshape(512, k, 512, k).mean((1, 3)); bpy.data.images.remove(im); return np.clip((q - 0.20) / 0.35, 0, 1)
_material = base.material
def material_vista(q, exportando=False):
    """En la vista previa la hoja deja pasar luz, como lo hará el material Two Sided Foliage de Unreal; al archivo va el material simple."""
    if q != "follaje" or exportando: return _material(q, exportando)
    m = material_foto("follaje").copy(); m.name = "follaje-vista"; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; t = N.new("ShaderNodeBsdfTranslucent"); x = N.new("ShaderNodeMixShader"); x.inputs[0].default_value = 0.38; L.new(b.inputs["Base Color"].links[0].from_socket, t.inputs[0]); L.new(b.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], N["Material Output"].inputs[0]); return m
base.material = material_vista

def unidad(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def rama(p, C, R, tono, lados, relieve=1.0, raices=None, musgo=0.0, estira=1.0):
    """Tubo con corteza. C: centros; R: radios. raices: (ángulos, cuánto se abren) al pie."""
    C, R = np.asarray(C, float), np.asarray(R, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); D = unidad(np.gradient(C, axis=0)); a = np.zeros_like(D); v = np.cross(D[0], [0.3, 0.9, 0.2]); v /= np.linalg.norm(v)
    for i in range(len(C)): v = v - D[i] * (v @ D[i]); v /= np.linalg.norm(v); a[i] = v      # el marco no gira de golpe
    b = np.cross(D, a); g = np.linspace(0, 2 * np.pi, lados + 1)[None]; r = R[:, None] * np.ones_like(g); ancho = 2 * np.pi * R[0] / 0.8; vueltas = max(1, round(ancho)) if R[0] > 0.03 else ancho; vu = np.zeros(len(C)); vu[1:] = np.cumsum(np.diff(s) / (0.8 * np.maximum(2 * np.pi * (R[1:] + R[:-1]) / 2 / (0.8 * vueltas), 0.35) / estira)); U, W = np.broadcast_arrays(g / (2 * np.pi) * vueltas + p.az.random(), vu[:, None] + p.az.random())
    if raices:
        for ang, k in zip(*raices): dif = np.angle(np.exp(1j * (g - ang))); r = r + R[:, None] * k * np.exp(-np.clip(C[:, 2:3] + 0.05, 0, None) / 0.17) * np.exp(-(dif / 0.33) ** 2)
        r = r + R[:, None] * 0.25 * np.exp(-np.clip(C[:, 2:3] + 0.05, 0, None) / 0.22)
    if R[0] > 0.022: H = tira(ALTO, W * 512, U * 512); bulto = 0.07 * np.sin(g * 2 + s[:, None] * 3.1 + 1) + 0.05 * np.sin(g * 3 - s[:, None] * 5.3); r = r * (1 + bulto * min(1, R[0] / 0.1)) + relieve * (H - 0.6) * np.minimum(0.016, 0.13 * R[:, None])
    P = C[:, None] + r[..., None] * (a[:, None] * np.cos(g)[..., None] + b[:, None] * np.sin(g)[..., None]); P[:, -1] = P[:, 0]; norte = np.clip(0.55 + 0.45 * (P[..., 1] - C[:, None, 1]) / (r + 1e-6), 0, 1); mu = np.clip(musgo * norte * np.exp(-np.clip(P[..., 2], 0, None) / 0.8) * 1.3, 0, 0.85); T = np.concatenate([np.broadcast_to(np.array(tono), (*r.shape, 3)) * (0.92 + 0.08 * np.sin(s * 7))[:, None, None], mu[..., None]], 2)
    A, B = r.shape; i, j = np.meshgrid(np.arange(A - 1), np.arange(B - 1), indexing="ij"); k = (i * B + j).ravel(); q = np.stack([k, k + 1, k + B + 1, k + B], 1); p.sumar(P, T, q, np.stack([U, W], 2).reshape(-1, 2)[q.ravel()], "corteza"); return P[-1]

def suavizar(C, R, cada):
    """Pasa una curva por los puntos y la reparte cada tantos metros."""
    C, R = np.asarray(C, float), np.asarray(R, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); n = max(2, round(s[-1] / cada)) + 1; x = np.linspace(0, s[-1], n); i = np.clip(np.searchsorted(s, x, "right") - 1, 0, len(s) - 2); h = np.diff(s)[i]; t = ((x - s[i]) / h)[:, None]; G = np.gradient(C, s, axis=0)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * C[i] + (t ** 3 - 2 * t ** 2 + t) * h[:, None] * G[i] + (3 * t ** 2 - 2 * t ** 3) * C[i + 1] + (t ** 3 - t ** 2) * h[:, None] * G[i + 1], np.interp(x, s, R)

def crecer(az, troncos, bultos, puntos, avance=0.09, ve=0.75, mata=0.16, vueltas=140):
    """Colonización del espacio. Devuelve posiciones y padre de cada nudo."""
    X, padre = [], []
    for T in troncos:
        for i, q in enumerate(T): X.append(q); padre.append(-1 if i == 0 else len(X) - 2)
    X = [np.array(q, float) for q in X]; vol = np.array([np.prod(r) for _, r in bultos]); cual = az.choice(len(bultos), puntos, p=vol / vol.sum()); d = unidad(az.normal(size=(puntos, 3))) * az.random((puntos, 1)) ** (1 / 2.4); A = np.array([bultos[i][0] for i in cual]) + d * np.array([bultos[i][1] for i in cual])
    for _ in range(vueltas):
        P = np.array(X); d2 = ((A[:, None] - P[None]) ** 2).sum(-1); c = d2.argmin(1); m = np.sqrt(d2.min(1)); vivo = m < ve; 
        if not vivo.any(): break
        for k in np.unique(c[vivo]):
            e = unidad(unidad(A[vivo & (c == k)] - P[k]).sum(0) + az.normal(0, 0.18, 3)); q = P[k] + e * avance
            if ((P - q) ** 2).sum(1).min() > (avance * 0.5) ** 2: X.append(q); padre.append(int(k))
        P = np.array(X); A = A[np.sqrt(((A[:, None] - P[None]) ** 2).sum(-1).min(1)) > mata]
        if not len(A): break
    return np.array(X), np.array(padre)

def arbol(p, troncos, radio, bultos, puntos, corteza, hoja, por_nudo, tam, verdes, relieve, raices, musgo=0.6, estira=1.0, **kw):
    """Esqueleto, grosores (cada rama carga con las que salen de ella), corteza y hojas."""
    az = p.az; X, pa = crecer(az, troncos, bultos, puntos, **kw); n = len(X); hijos = [[] for _ in range(n)]; [hijos[q].append(i) for i, q in enumerate(pa) if q >= 0]; R = np.zeros(n)
    for i in range(n - 1, -1, -1): R[i] = 0.0032 if not hijos[i] else (sum(R[h] ** 2.35 for h in hijos[i]) + 0.0011 ** 2.35) ** (1 / 2.35)
    R0 = R.copy(); f = radio / R[0]; R = R * (1 + (f - 1) * np.clip((R0 / R[0]), 0, 1) ** 0.8)
    for i in range(n):                                # cada rama empieza donde el padre no la sigue
        if pa[i] >= 0 and i == max(hijos[pa[i]], key=lambda h: R[h]): continue
        c = [i]
        while hijos[c[-1]]: c.append(max(hijos[c[-1]], key=lambda h: R[h]))
        C, r = X[c], R[c].copy()
        if pa[i] >= 0: C = np.concatenate([X[pa[i]][None], C]); r = np.concatenate([[min(r[0] * 1.35, R[pa[i]] * 0.9)], r])
        if len(C) < 2: continue
        gordo = r[0]; C, r = suavizar(C, r, 0.009 if gordo > 0.08 else 0.016 if gordo > 0.03 else 0.05); r[-1] *= 0.4; L = int(np.clip(2 * np.pi * gordo / 0.008, 5, 170)); ra = None
        if pa[i] < 0 and raices: k = raices; ra = (np.arange(k) * 6.283 / k + az.normal(0, 0.25, k), az.uniform(0.7, 1.5, k))
        rama(p, C, r, corteza, L, relieve, ra, musgo, estira)
    # hojas: en los nudos finos, alrededor de la rama y mirando hacia la luz
    fino = np.where(R < 0.0085)[0]; fino = fino[pa[fino] >= 0]; quien = np.repeat(fino, por_nudo); m = len(quien); O = X[quien] - (X[quien] - X[pa[quien]]) * az.random((m, 1)); d = unidad(X[quien] - X[pa[quien]]); lado = unidad(az.normal(size=(m, 3))); lado = unidad(lado - d * (lado * d).sum(1)[:, None]); D = unidad(lado + d * az.uniform(0.2, 1.1, (m, 1)) + [0, 0, -0.12]); centro = X[fino].mean(0); fuera = unidad(O - centro); nor = unidad(fuera * 0.5 + [0, 0, 0.75] + az.normal(0, 0.42, (m, 3))); nor = unidad(nor - D * (nor * D).sum(1)[:, None])
    ext = np.linalg.norm((X[fino] - centro) / X[fino].std(0), axis=1); hondo = np.linalg.norm((O - centro) / X[fino].std(0), axis=1) / np.percentile(ext, 90); luz = 0.62 + 0.38 * np.clip(hondo, 0, 1) ** 1.5; v = np.array(verdes)[az.integers(len(verdes), size=m)] * (luz * az.uniform(0.8, 1.15, m))[:, None]
    hojas(p, O, D, nor, tam * az.uniform(0.65, 1.2, m), v, hoja, az); print("NUDOS", n, "HOJAS", m, flush=True)

def hojas(p, O, D, N, L, T, forma, az):
    """Muchas hojas de una vez. forma: medio ancho en cada fila, de la base a la punta."""
    w = np.array(forma); A = len(w); m = len(O); t = np.linspace(0, 1, A); S = np.cross(N, D); dobla = az.uniform(0.0, 0.5, m); cu = az.uniform(0.1, 0.45, m); P = []
    for s in (-1, 0, 1): P.append(O[:, None] + (L[:, None] * (0.14 + t))[..., None] * D[:, None] + (s * L[:, None] * w)[..., None] * S[:, None] + (L[:, None] * (np.abs(s) * w * cu[:, None] - dobla[:, None] * t ** 2 * 0.45 + 0.03 * s * np.sin(t * 9 + O[:, :1] * 40)))[..., None] * N[:, None])
    P = np.stack(P, 2); i, a, b = np.meshgrid(np.arange(m), np.arange(A - 1), np.arange(2), indexing="ij"); k = (i * A * 3 + a * 3 + b).ravel(); q = np.stack([k, k + 1, k + 4, k + 3], 1); uv = np.tile(np.stack([0.5 + 0.5 * np.array([-1, 0, 1])[None] * np.maximum(w, 0.05)[:, None] / w.max() * 0.95, np.repeat(t[:, None] * 0.96 + 0.02, 3, 1)], 2).reshape(-1, 2), (m, 1))
    C = np.concatenate([np.broadcast_to(T[:, None, None], (m, A, 3, 3)) * (0.85 + 0.2 * t)[None, :, None, None], np.zeros((m, A, 3, 1))], 3); p.sumar(P, C, q, uv[q.ravel()], "follaje")

ROBLE = (0.03, 0.13, 0.20, 0.16, 0.29, 0.21, 0.32, 0.20, 0.17, 0.02); OVAL = (0.02, 0.20, 0.31, 0.34, 0.28, 0.16, 0.01)
def encina(p):
    j = p.az.normal(0, 0.035, 6); T = [(0, 0, -0.10), (0.01, 0, 0.08), (0.02, 0, 0.25), (0.04 + j[0], 0.02, 0.55), (0.05 + j[1], 0.03, 0.9), (0.03 + j[2], j[3], 1.2), (0.0 + j[4], -0.02, 1.45)]
    B = [((0.05, 0.05, 3.65), (0.80, 0.80, 0.55)), ((1.25, -0.40, 2.85), (0.72, 0.66, 0.42)), ((-1.20, 0.45, 2.60), (0.75, 0.70, 0.42)), ((0.25, 1.20, 2.95), (0.72, 0.62, 0.42)), ((-0.35, -1.15, 2.75), (0.75, 0.62, 0.42)), ((0.65, -0.95, 3.35), (0.50, 0.50, 0.32)), ((-0.75, 0.0, 3.30), (0.55, 0.60, 0.36)), ((0.95, 0.65, 2.35), (0.45, 0.45, 0.28))]
    B = [(tuple(np.array(c) + p.az.normal(0, 0.13, 3)), r) for c, r in B]; arbol(p, [T], 0.150, B, 2600, (0.86, 0.84, 0.76), ROBLE, 17, 0.088, ((0.46, 0.66, 0.19), (0.55, 0.72, 0.21), (0.38, 0.57, 0.18), (0.68, 0.74, 0.25)), 1.0, 6, ve=1.9, mata=0.13)

def joven(p):
    T1 = [(0.05, -0.02, -0.08), (0.06, -0.025, 0.1), (0.10, -0.04, 0.5), (0.17, -0.06, 0.95), (0.21, -0.08, 1.35)]; T2 = [(-0.05, 0.03, -0.08), (-0.06, 0.035, 0.1), (-0.09, 0.05, 0.45), (-0.16, 0.10, 0.9), (-0.20, 0.12, 1.25)]
    B = [((0.28, -0.12, 2.3), (0.62, 0.58, 0.80)), ((-0.28, 0.18, 2.05), (0.58, 0.56, 0.70)), ((0.0, 0.0, 2.85), (0.45, 0.45, 0.52))]
    arbol(p, [T1, T2], 0.052, B, 1100, (0.80, 0.76, 0.66), OVAL, 13, 0.072, ((0.68, 0.88, 0.26), (0.80, 0.94, 0.30), (0.57, 0.78, 0.24)), 0.35, 0, 0.3, 2.4, ve=1.0, mata=0.12)
    for i in range(16): a = i * 2.4; q = 0.30 * math.sqrt((i + 0.5) / 16); p.mata((q * math.cos(a), q * math.sin(a), 0), 16, 0.30, p.az)

def agujas(p, A, B, por_metro, largo, T, az):
    """Agujas alrededor de cada brote, de A a B, inclinadas hacia la punta."""
    L = np.linalg.norm(B - A, axis=1); n = np.maximum(6, (L * por_metro).astype(int)); k = np.repeat(np.arange(len(A)), n); m = len(k); t = az.random(m); d = unidad(B - A)[k]; O = A[k] + (B - A)[k] * t[:, None] - np.array([0, 0, 1]) * (L[k] * 0.10 * t ** 2)[:, None]; lado = unidad(az.normal(size=(m, 3)) + [0, 0, 0.35]); lado = unidad(lado - d * (lado * d).sum(1)[:, None]); D = unidad(lado + d * az.uniform(0.6, 1.3, (m, 1))); S = unidad(np.cross(D, az.normal(size=(m, 3)))); l = (largo * az.uniform(0.7, 1.15, m) * (1 - 0.35 * t))[:, None]; w = 0.0021
    P = np.stack([O - S * w, O + S * w, O + D * l + S * w * 0.35, O + D * l - S * w * 0.35], 1); c = T[k] * az.uniform(0.75, 1.2, (m, 1)) * (0.8 + 0.45 * t[:, None]); C = np.concatenate([np.repeat(c[:, None], 4, 1) * np.array([0.8, 0.8, 1.1, 1.1])[None, :, None], np.zeros((m, 4, 1))], 2); q = np.arange(m * 4).reshape(-1, 4); p.sumar(P, C, q, np.tile([(0.24, 0.40), (0.25, 0.40), (0.25, 0.46), (0.24, 0.46)], (m, 1)), "follaje"); return m

def pino(p):
    az = p.az; ALT = 5.45; C = [(0, 0, -0.1), (0, 0, 0.1), (0.02, 0, 0.6), (0.035, 0.01, 1.4), (0.03, 0, 2.4), (0.015, -0.01, 3.6), (0, 0, 4.7), (0, 0, ALT)]; r = [0.125, 0.12, 0.112, 0.10, 0.082, 0.052, 0.024, 0.005]; Cs, rs = suavizar(C, r, 0.010); rama(p, Cs, rs, (0.92, 0.72, 0.56), 110, 0.85, (np.arange(5) * 1.257 + az.normal(0, 0.2, 5), az.uniform(0.6, 1.2, 5)), 0.5); eje = lambda z: np.array([np.interp(z, Cs[:, 2], Cs[:, k]) for k in range(3)]); SA, SB, ST = [], [], []; N = 138
    for i in range(N):
        t = i / (N - 1); z = 0.95 + (ALT - 1.10) * t ** 0.92 + az.normal(0, 0.05); l = (1.42 * (1 - t) ** 0.85 + 0.16) * az.uniform(0.78, 1.14); a = i * 2.39996 + az.normal(0, 0.15); d = np.array([math.cos(a), math.sin(a), 0]); sub = 0.55 * t + 0.05 + az.normal(0, 0.06); cae = 0.50 * (1 - t) + 0.08; s = np.linspace(0, 1, 9)
        P = eje(z) + d * (l * s)[:, None] * 0.95 + np.array([0, 0, 1]) * (l * (sub * s - cae * s ** 1.6 + 0.26 * (1 - t) * s ** 4))[:, None] + np.array([-d[1], d[0], 0]) * (l * 0.06 * np.sin(s * 5 + i))[:, None]; rb = 0.006 + 0.016 * l / 1.5; Q, rq = suavizar(P, np.linspace(rb, 0.0028, 9), 0.035); rama(p, Q, rq, (0.80, 0.62, 0.48), 9, 0.3); seco = t < 0.07 and i % 2 == 0; l = l * (0.55 if seco else 1)
        verde = np.array([0.30, 0.52, 0.23]) * az.uniform(0.85, 1.15); g = lambda e: np.array([np.interp(e, s, P[:, k]) for k in range(3)]); lat = np.cross(unidad(g(0.9) - g(0.1)), [0, 0, 1]); lat = unidad(lat); m = max(4, int(l / 0.062))
        for j in range(m + 1):                        # brotes a los dos lados, más cortos hacia la punta
            e = 0.16 + 0.84 * j / m
            if seco and az.random() < 0.72: continue
            if e < 0.42 - 0.3 * t and az.random() < 0.35: continue
            o = g(min(e, 0.999)); ad = unidad(g(min(1, e + 0.08)) - g(max(0, e - 0.08)))
            for lado in ((-1, 1) if j < m else (0,)):
                lb = (0.44 * l * (1 - e) ** 0.8 + 0.07) * az.uniform(0.8, 1.15) if lado else 0.10; dd = unidad(ad * (0.75 if lado else 1) + lat * lado * 0.85 + np.array([0, 0, az.normal(-0.06, 0.12)])); SA.append(o); SB.append(o + dd * lb); c = verde * (0.62 + 0.45 * e) * (0.85 + 0.2 * t) if not seco else np.array([0.52, 0.34, 0.16]); ST.append(c)
                if lb > 0.17:
                    for h in np.arange(0.3, 0.95, 0.075 / lb * 0.9): u = az.choice([-1, 1]); o2 = o + dd * lb * h - np.array([0, 0, 0.1 * lb * h * h]); d2 = unidad(dd * 0.8 + np.cross(dd, [0, 0, 1]) * u * 0.8 + np.array([0, 0, az.normal(0, 0.15)])); SA.append(o2); SB.append(o2 + d2 * 0.42 * lb * (1.05 - h) * az.uniform(0.9, 1.4) + d2 * 0.025); ST.append(c * 1.06)
        for e in np.linspace(0.3, 1, 7)[:-1]: SA.append(g(e)); SB.append(g(e + 0.117)); ST.append(verde * (0.6 + 0.4 * e))
    SA.append(eje(ALT - 0.3)); SB.append(eje(ALT) + [0, 0, 0.06]); ST.append(np.array([0.36, 0.60, 0.25])); SA, SB, ST = np.array(SA), np.array(SB), np.array(ST); lb = np.linalg.norm(SB - SA, axis=1); f = lb > 0.10
    palo(p, SA[f], SB[f]); print("BROTES", len(SA), "AGUJAS", agujas(p, SA, SB, 270, 0.036, ST, az), flush=True)
def palo(p, A, B, r=0.0022):
    """Palitos de tres caras para los brotes."""
    d = unidad(B - A); a = unidad(np.cross(d, [0.2, 0.3, 0.93])); b = np.cross(d, a); m = len(A); g = np.arange(3) * 2.0944; an = (a[:, None] * np.cos(g)[None, :, None] + b[:, None] * np.sin(g)[None, :, None]) * r; P = np.concatenate([A[:, None] + an, B[:, None] + an * 0.4 - [0, 0, 0]], 1); L = np.linalg.norm(B - A, axis=1); P[:, 3:, 2] -= (L * 0.10)[:, None]; k = np.arange(m)[:, None, None] * 6; q = (k + np.array([[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]])[None]).reshape(-1, 4); p.sumar(P, np.broadcast_to([0.75, 0.55, 0.40, 0], (m * 6, 4)), q, np.tile([(0, 0), (0.01, 0), (0.01, 0.1), (0, 0.1)], (len(q), 1)), "corteza")

def corte(p, c, n, borde, tono):
    """Cara cortada de un tronco: anillos que siguen el borde, astillas y rajas."""
    borde = np.asarray(borde)[:-1]; c = np.asarray(c, float); n = np.asarray(n, float); a = unidad(borde[0] - c); b = np.cross(n, a); f = np.linspace(1, 0, 22) ** 0.9; az = p.az; P = c + (borde - c)[None] * f[:, None, None]; x, y = ((P - c) @ a), ((P - c) @ b); rug = 0.0025 * np.sin(x * 260 + 4 * np.sin(y * 60)) + 0.004 * np.sin(x * 47 + y * 33 + 1); P = P + n * (rug)[..., None] * (f < 0.97)[:, None, None]; P = np.concatenate([P, P[:, :1]], 1); x, y = ((P - c) @ a), ((P - c) @ b); T = np.concatenate([np.broadcast_to(np.array(tono), (*x.shape, 3)) * (0.75 + 0.25 * np.clip((1 - f) * 7, 0, 1))[:, None, None], np.zeros((*x.shape, 1))], 2); p.rejilla(P, np.stack([0.5 + x / 0.5, 0.5 + y / 0.5], 2).reshape(-1, 2), T.reshape(-1, 4), "testa", n)

def tronquito(p, a, b, r, tono=(0.86, 0.84, 0.76)):
    a, b = np.array(a, float), np.array(b, float); s = np.linspace(0, 1, 8); lat = np.cross(unidad(b - a), [0, 0, 1]); C = a + (b - a) * s[:, None] + lat * (0.012 * np.sin(s * 4 + p.az.uniform(0, 6)))[:, None]; C, R = suavizar(C, r * (1 + 0.05 * np.sin(s * 5 + a[0] * 9)), 0.008); n0 = len(p.trozos); fin = rama(p, C, R, tono, 90, 1.0, None, 0.35, 1.7); P = p.trozos[n0][0].reshape(len(C), -1, 3); d = unidad(b - a); corte(p, C[-1], d, fin, (0.92, 0.72, 0.50)); corte(p, C[0], -d, P[0], (0.86, 0.66, 0.45))

def tocon(p):
    az = p.az; C, R = suavizar([(0, 0, -0.10), (0, 0, 0.05), (0.005, 0, 0.18), (0.01, 0, 0.36)], [0.20, 0.195, 0.19, 0.187], 0.007); fin = rama(p, C, R, (0.80, 0.78, 0.70), 170, 1.15, (np.arange(6) * 1.047 + az.normal(0, 0.25, 6), az.uniform(0.7, 1.5, 6)), 1.0); corte(p, C[-1], (0, 0, 1), fin, (0.74, 0.63, 0.50))
    for x, y, z, g, r in ((0.60, 0.02, 0.098, 0.15, 0.098), (0.605, 0.225, 0.092, 0.08, 0.092), (0.61, 0.13, 0.252, 0.20, 0.088), (0.80, 0.10, 0.070, 0.02, 0.070)): d = np.array([math.sin(g), -math.cos(g), 0]) * 0.42 * az.uniform(0.92, 1.05); o = np.array([x, y, z]); tronquito(p, o - d, o + d, r)
    for _ in range(46): a = az.uniform(0, 6.28); q = az.uniform(0.27, 0.62); e = az.uniform(0.02, 0.07); g = az.uniform(0, 3.14); d = np.array([math.cos(g), math.sin(g), 0]) * e / 2; o = np.array([q * math.cos(a), q * math.sin(a), 0.006]); l = np.array([-d[1], d[0], 0]) * az.uniform(0.2, 0.5); p.rejilla([[o - d - l, o - d + l], [o + d - l * 0.5, o + d + l * 0.6 + [0, 0, az.uniform(0, 0.02)]]], [(0.2, 0.2), (0.24, 0.2), (0.2, 0.3), (0.24, 0.3)], [(1.0, 0.82, 0.58, 0)] * 4, "testa", (0, 0, 1))      # astillas del hacha
    for _ in range(17): a = az.uniform(0, 6.28); q = az.uniform(0.25, 0.36); p.mata((q * math.cos(a), q * math.sin(a), 0), 15, az.uniform(0.12, 0.30), az)

ROCAS = {1: ((0.62, 0.50, 0.50), 9, 0.10), 2: ((0.42, 0.50, 0.62), 8, -0.05), 3: ((0.95, 0.72, 0.62), 11, 0.18)}
def piedra(p, n):
    (a, b, c), cortes, musgo = ROCAS[n]; r = random.Random(40 + n + 50 * VAR); az = p.az; roca(p, r, (0, 0, c * 0.30), (a * 2.1, b * 2.1, c * 1.95), (r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), r.uniform(0, 3)), cortes, TONOS[(n + VAR) % 5], musgo, 0.0, 0.009, True, 200, True)
    for i in range(4 + n): g = r.uniform(0, 6.28); t = r.uniform(0.05, 0.17); q = 0.95 + r.uniform(0, 0.25); roca(p, r, (a * q * math.cos(g), b * q * math.sin(g), t * 0.25), (t * 1.5, t * 1.1, t * 0.9), (r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.uniform(0, 6)), 5, TONOS[r.randrange(5)], musgo, 0.1, 0.012)
    for _ in range(26): g = az.uniform(0, 6.28); q = az.uniform(0.86, 1.08); p.mata((a * q * math.cos(g), b * q * math.sin(g), 0), int(az.uniform(10, 24)), az.uniform(0.10, 0.30), az)

def mata(p, n):
    """1: pasto bajo y tupido; 2: pasto alto, con espigas; 3: seco."""
    az = p.az; R, alto, m, seca = {1: (0.42, 0.20, 60, 0.12), 2: (0.34, 0.58, 40, 0.25), 3: (0.36, 0.42, 38, 0.85)}[n]
    for i in range(m): a = i * 2.39996 + az.normal(0, 0.3); q = R * math.sqrt((i + 0.5) / m) * az.uniform(0.85, 1.15); p.mata((q * math.cos(a), q * math.sin(a), 0), 26, alto * (1.15 - 0.5 * q / R) * az.uniform(0.75, 1.15), az, seca, 0.9 if n > 1 else 1.0, 0.045)
    if n == 1: k = 90; a = az.uniform(0, 6.28, k); q = R * np.sqrt(az.random(k)); O = np.stack([q * np.cos(a), q * np.sin(a), az.uniform(0.03, 0.09, k)], 1); O = np.repeat(O, 3, 0); g = np.tile(np.arange(3) * 2.094, k) + np.repeat(az.uniform(0, 6, k), 3); D = np.stack([np.cos(g), np.sin(g), g * 0 + 0.12], 1); palo(p, O[::3] * [1, 1, 0], O[::3] + [0, 0, 0.012], 0.0009); hojas(p, O, unidad(D), unidad(np.array([0, 0, 1]) - D * 0.12), np.full(3 * k, 0.017) * np.repeat(az.uniform(0.7, 1.3, k), 3), np.array([[0.34, 0.56, 0.18]]) * az.uniform(0.8, 1.15, (3 * k, 1)), (0.05, 0.30, 0.45, 0.42, 0.12), az)      # tréboles
    if n > 1:
        for _ in range(26):                           # espigas
            a, q = az.uniform(0, 6.28), R * 0.8 * math.sqrt(az.random()); h = alto * az.uniform(1.1, 1.5); d = np.array([math.cos(a), math.sin(a), 0]); s = np.linspace(0, 1, 9); C = d * q + d * (0.22 * h * s ** 2)[:, None] + np.array([0, 0, 1]) * (h * (s - 0.10 * s ** 3))[:, None]; A = C[:-1]; B = C[1:].copy(); B[:, 2] += np.linalg.norm(B - A, axis=1) * 0.10; palo(p, A, B, 0.0011); k = 22; e = np.linspace(0.76, 1, k); O = np.stack([np.interp(e, s, C[:, i]) for i in range(3)], 1); g = np.arange(k) * 2.4; D = unidad(np.stack([np.cos(g) * 0.35, np.sin(g) * 0.35, np.ones(k)], 1) + d * 0.35); N = unidad(np.stack([np.cos(g), np.sin(g), g * 0], 1)); N = unidad(N - D * (N * D).sum(1)[:, None]); hojas(p, O, D, N, 0.020 * np.linspace(1.15, 0.6, k), np.array([[0.95, 0.76, 0.42]]) * az.uniform(0.75, 1.1, (k, 1)), (0.04, 0.16, 0.13, 0.01), az)

VISTAS = {"encina": ((4.6, -6.8, 2.3), (0, 0, 2.1), 45, (1.9, -3.4, 1.7), (0.05, 0, 1.75), 34), "pino": ((5.0, -7.6, 2.6), (0, 0, 2.7), 45, (1.7, -3.2, 1.7), (0, 0, 1.75), 34), "joven": ((3.2, -4.8, 2.0), (0, 0, 1.7), 45, (1.1, -2.4, 1.7), (0, 0, 1.75), 34), "tocon": ((2.6, -3.2, 1.7), (0.25, 0, 0.15), 45, (0.95, -1.35, 0.85), (0.25, 0, 0.16), 32), "roca": ((3.0, -3.8, 1.8), (0, 0, 0.3), 45, (0.9, -1.7, 0.95), (0, 0, 0.36), 32), "mata": ((1.8, -2.4, 1.3), (0, 0, 0.2), 45, (0.55, -1.0, 0.55), (0, 0, 0.18), 34)}
if __name__ == "__main__":
    modo, pedido = sys.argv[-2:]; t = pedido.split("-"); n = t[0]; num = int(t[1]) if len(t) > 1 else 1; VAR = 0 if n in ("roca", "mata") else num - 1; empezar(); ALTO = _alto(); p = CasaDetallada(random.Random(sum(map(ord, n)) + 7 * num), pedido + "-detallado"); p.marco = None
    {"encina": encina, "pino": pino, "joven": joven, "tocon": tocon, "roca": lambda p: piedra(p, num), "mata": lambda p: mata(p, num)}[n](p); v = VISTAS[n]; entregar(p.terminar(), {"tocon": "tocon-detallado", "roca": "roca-detallada-" + str(num), "mata": "mata-detallada-" + str(num)}.get(n, f"arbol-detallado-{n}" + (f"-{num}" if num > 1 else "")), modo, v[:3], v[3:], sombra=0.35 if n in ("encina", "pino", "joven") else 0.55)
