"""La obra con calidad para Unreal: cimientos, tramo de andamio, escalera, tres montones de material, martillo y hacha.

Uso:  blender --background --python arte/blender/obra_detallada.py -- [vista|cerca|exportar] [cimientos|andamio|escalera|troncos|sillares|tablas|martillo|hacha]
Mismas medidas y mismo reparto que obra.py: el andamio va por tramos de TRAMO metros que se apilan girados un cuarto de vuelta.
Con `-2` al final sale otro ejemplar, para no repetir. `-- conjunto 1` dibuja una casa en obra con todas las piezas.
El martillo y el hacha están con el origen donde se agarran y el mango a lo largo de Y; cuelgan del hueso `hand_r`, en el hueco de los dedos cerrados (ver poner_herramienta).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from luces_detalladas import *
from vivero_detallado import tabla, tabla_plana

MEZCLAS["acero"] = None; MATS.append("acero"); _sin_acero = base.material
def _con_acero(q, exportando=False):
    if q != "acero": return _sin_acero(q, exportando)
    if q in bpy.data.materials: return bpy.data.materials[q]
    m = bpy.data.materials.new(q); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = 0.42; k = N.new("ShaderNodeVertexColor"); k.layer_name = "Color"; L.new(k.outputs[0], b.inputs["Base Color"]); return m
base.material = _con_acero
TRAMO = 1.9; PALO = (0.60, 0.46, 0.31); NUEVA = 1.05; CLARA = (0.80, 0.64, 0.44)
MANO = np.zeros(3); Z = np.array([0, 0, 1.0])
v3 = lambda *q: np.array(q, float)

# ---------- piezas sueltas
def soga(p, C, r=0.008, tono=SOGA, pelos=6):
    """Soga de tres cabos con pocos triángulos: las filas de puntos giran con los cabos, así los surcos quedan nítidos."""
    C = np.asarray(C, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); n = max(6, round(s[-1] / (r * 1.7))) + 1; x = np.linspace(0, s[-1], n); C = np.stack([np.interp(x, s, C[:, i]) for i in range(3)], 1); D, a, b = marco(C); F = p.az.uniform(0, 90)
    j = np.arange(10); hondo = (j % 3 == 0)[None] * 1.0; g = (j * 2 * np.pi / 9)[None] + (x / (r * 11) * 2 * np.pi)[:, None]; P = C[:, None] + (r * (1.06 - 0.40 * hondo))[..., None] * (a[:, None] * np.cos(g)[..., None] + b[:, None] * np.sin(g)[..., None]); P[:, -1] = P[:, 0]
    k = (1.12 - 0.78 * hondo) * (1 + 0.30 * perlin(P * 22 + F) + 0.16 * perlin(P * 160 + F)); T = np.concatenate([np.array(tono) * k[..., None], 0 * k[..., None]], 2); U = np.stack([j[None] / 9 * 0.35 + 0 * k, x[:, None] / 0.12 + 0 * k], 2) + p.az.random(2); q0, q1 = np.meshgrid(np.arange(n - 1), np.arange(9), indexing="ij"); m = (q0 * 10 + q1).ravel(); q = np.stack([m, m + 1, m + 11, m + 10], 1); p.sumar(P, np.clip(T, 0, 1), q, U.reshape(-1, 2)[q.ravel()], "lino")
    for e, sg in ((0, -1), (-1, 1)): p.rejilla(np.stack([P[e], C[e] + (P[e] - C[e]) * 0.02]), np.zeros((20, 2)), np.concatenate([T[e], T[e]]), "lino", tuple(D[e] * sg))
    if pelos: k = p.az.integers(1, n - 1, pelos); d = unidad(p.az.normal(size=(pelos, 3))); O = C[k] + d * r * 0.8; hebra(p, O, O + d * p.az.uniform(0.004, 0.014, (pelos, 1)), 0.0004, np.array(tono) * 1.15)

def cruce(p, ca, da, ra, db, rb, n, vueltas=2, r=0.0075, puntas=True):
    """Amarre de dos palos que se tocan: el A, con centro ca, y el B, apoyado del lado n. La soga sigue el contorno de los dos, así no los atraviesa."""
    da, db, n = (unidad(np.asarray(q, float)) for q in (da, db, n)); cb = ca + n * (ra + rb); f = np.linspace(0, 2 * np.pi, 181)[:-1]; m = np.stack([np.cos(f), np.sin(f)], 1)
    for k, sg in enumerate((1, -1)):
        e = unidad(da + db * sg); h = unidad(np.cross(n, e))
        for j in range(vueltas):
            d = (j - (vueltas - 1) / 2) * r * 2.1; mejor, P = np.full(len(f), -9.0), np.zeros((len(f), 2))
            for z, dd, R in ((0, da, ra), (ra + rb, db, rb)):
                A = R / math.sqrt(max(0.1, 1 - (dd @ e) ** 2)); c = np.array([d * (dd @ e) / (dd @ h), z]); w = np.sqrt((A * m[:, 0]) ** 2 + (R * m[:, 1]) ** 2); sop = m @ c + w; q = c + np.stack([A * A * m[:, 0], R * R * m[:, 1]], 1) / w[:, None]; gana = sop > mejor; mejor[gana] = sop[gana]; P[gana] = q[gana]
            P = P + m * r * (0.70 + 1.55 * k); P = np.concatenate([P, P[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); x = np.linspace(0, s[-1], 33); P = np.stack([np.interp(x, s, P[:, i]) for i in (0, 1)], 1); C = ca + e * P[:, :1] + n * P[:, 1:] + h * (d + 0.0012 * np.sin(x * 60 + j))[:, None]; soga(p, C, r, pelos=2)
    if puntas:                                        # el nudo y dos puntas que cuelgan
        o = cb + n * (rb + r * 3.4); l = unidad(np.cross(n, Z) if abs(n[2]) < 0.8 else np.cross(n, [1.0, 0.2, 0])); q = np.linspace(0, 2 * np.pi, 22)[:, None]; w = np.cross(n, l); soga(p, o + l * r * 2.0 * np.sin(q) + w * r * 1.7 * np.sin(2 * q) + n * r * 0.7 * np.cos(q), r, pelos=0)
        for sg in (-1, 1): e = np.linspace(0, 1, 12)[:, None]; largo = p.az.uniform(0.05, 0.12); soga(p, o + l * sg * (r + 0.022 * np.sin(e * 2)) + n * 0.012 * np.sin(e * 3) - Z * largo * e if abs(n[2]) < 0.8 else o + l * sg * (r + largo * e) + n * (0.010 * np.sin(e * 3) - 0.004), r * 0.9, pelos=3)

def puntal(p, a, b, r0, r1=None, lados=26, cada=0.035, tono=PALO, comba=0.012, corteza_=0.5, humedo=False):
    """Palo redondo recién pelado: apenas torcido, con nudos, rajas, golpes de hachuela y restos de corteza interior."""
    az = p.az; a, b = np.asarray(a, float), np.asarray(b, float); r1 = r1 or r0 * 0.9; L = np.linalg.norm(b - a); d = (b - a) / L; u = unidad(np.cross(d, [0.31, 0.2, 0.93] if abs(d[2]) < 0.9 else [0, 1.0, 0])); w = np.cross(d, u); t = np.linspace(0, 1, 7); f0, f1 = az.uniform(0, 6, 2); o = lambda f, k: np.sin(t * np.pi) * np.sin(t * k + f)
    C, R = suavizar(a + (b - a) * t[:, None] + comba * min(1, L / 2) * (u * o(f0, 4)[:, None] + w * o(f1, 3)[:, None]), r0 + (r1 - r0) * t, cada); F = az.uniform(0, 90); r = r0
    rajas = [(az.uniform(0, 6.28), az.uniform(0, L), az.uniform(0.15, 0.5), az.uniform(0.09, 0.15)) for _ in range(int(3 + L * 1.6))]; nudos = [(az.uniform(0, 6.28), az.uniform(0.1, L - 0.1), az.uniform(0.18, 0.30) * r) for _ in range(int(2 + L * 1.8))]; dif = lambda g, c: np.angle(np.exp(1j * (g - c)))
    def campos(P, g, s):
        raja = np.zeros(P.shape[:2]); nudo = raja.copy()
        for c, z, l, k in rajas: raja = np.maximum(raja, np.exp(-(dif(g, c + 0.15 * np.sin(s * 5 + c)) / k) ** 2) * np.exp(-((s - z) / l) ** 4))
        for c, z, k in nudos: nudo = np.maximum(nudo, np.exp(-((dif(g, c) * r) ** 2 + ((s - z) * 0.6) ** 2) / k ** 2))
        return raja, nudo, np.stack([np.cos(g) * 1.1 + F + 0 * s, np.sin(g) * 1.1 + 0 * s, s * 1.6 + 0 * g], 2)
    def suma(P, g, s): raja, nudo, q = campos(P, g, s); return r * (0.08 * perlin(q) + 0.05 * perlin(q * [2.4, 2.4, 5]) - 0.13 * raja + 0.14 * nudo)
    def color(P, g, s):
        raja, nudo, q = campos(P, g, s); k = (1 + 0.20 * perlin(q * [9, 9, 1.4]) + 0.16 * perlin(q * 1.7 + 7)) * (1 - 0.6 * raja) * (1 - 0.45 * nudo); piel_ = np.clip((perlin(q * [1.6, 1.6, 1.1] + 30) - 0.12) / 0.22, 0, 1)[..., None] * corteza_; T = np.array(tono) * (1 - piel_) + np.array([0.33, 0.205, 0.125]) * piel_; T = T * k[..., None]
        return T * (1 - 0.6 * paso(0.40, 0.05, P[..., 2] + 0.10 * perlin(P * 9)))[..., None] if humedo else T
    cano(p, C, R, "madera", color, lados, (0.5, 2.0), None, (False, False), suma); co = p.trozos[-1][0]
    if p.marco: raise ValueError("puntal va sin marco")
    corte(p, C[0], -d, co[:lados + 1], CLARA); corte(p, C[-1], d, co[-lados - 1:], CLARA); return C

def forjado(p, O, l, w, n, est, tono=(1, 1, 1), curva=0.0, filo=None, m=28, pot=0.6):
    """Hierro cerrado hecho por secciones. est: (avance, corrimiento, medio ancho, medio grueso) a lo largo de l; w: ancho; n: grueso."""
    E = np.array(est, float); t = np.linspace(0, len(E) - 1, (len(E) - 1) * 5 + 1); E = np.stack([np.interp(t, np.arange(len(E)), E[:, i]) for i in range(4)], 1); g = np.linspace(0, 2 * np.pi, m + 1)[None]; c, s = (np.sign(q) * np.abs(q) ** pot for q in (np.cos(g), np.sin(g))); F = p.az.uniform(0, 90)
    P = np.asarray(O, float) + np.asarray(l, float) * E[:, 0, None, None] + np.asarray(w, float) * (E[:, 1, None] + E[:, 2, None] * c)[..., None] + np.asarray(n, float) * (E[:, 3, None] * s - curva * c * c * np.minimum(1, E[:, 2, None] / 0.05))[..., None]; P += np.asarray(n, float) * (0.0006 * perlin(P * 90 + F))[..., None]; P[:, -1] = P[:, 0]
    k = 1 + 0.18 * perlin(P * 30 + F); T = np.array(tono) * k[..., None]
    if filo: z = (np.abs(E[:, 0, None] + 0.0022 * perlin(P * 45) - filo[0]) < filo[1])[..., None]; T = np.where(z, np.array([0.46, 0.45, 0.43]) * (0.85 + 0.25 * perlin(P * [40, 40, 400]))[..., None], T)      # acero limpio: donde se afila o golpea
    A, B_ = P.shape[:2]; i, j = np.meshgrid(np.arange(A - 1), np.arange(B_ - 1), indexing="ij"); k = (i * B_ + j).ravel(); q = np.stack([k, k + 1, k + B_ + 1, k + B_], 1); X = P.reshape(-1, 3); e = X[q] - X.mean(0)
    if (np.cross(e[:, 2] - e[:, 0], e[:, 3] - e[:, 1]) * e.mean(1)).sum() < 0: q = q[:, ::-1]
    e = X[q]; nn = np.abs(np.cross(e[:, 2] - e[:, 0], e[:, 3] - e[:, 1]) @ np.stack([w, n, l], 1)); eje = nn.argmax(1)[:, None]; W, N, L_ = (e @ np.asarray(k, float) for k in (w, n, l)); uv = np.stack([np.where(eje == 0, N, W), np.where(eje == 2, N, L_)], 2) / 0.3 + p.az.random(2)      # la foto se apoya en cada cara
    T = np.concatenate([np.clip(T, 0, 1), 0 * T[..., :1]], 2).reshape(-1, 4); limpio = z.reshape(-1)[q].mean(1) > 0.5 if filo else np.zeros(len(q), bool)
    for cual, mat in ((~limpio, "forja"), (limpio, "acero")):
        if cual.any(): p.sumar(X, T, q[cual], uv[cual].reshape(-1, 2), mat)

# ---------- cimientos
def cimientos(p):
    r, az = p.rnd, p.az; n = 224; x = np.linspace(-3.06, 3.06, n); X, Y = np.meshgrid(x, x, indexing="ij"); S = az.uniform(0, 90); P = np.stack([X, Y, 0 * X + S], 2); d = np.maximum(np.abs(X), np.abs(Y)); gr = 0.05 * perlin(P * 1.7) + 0.025 * perlin(P * 6); dd = d + gr
    adentro = 0.10 + 0.018 * perlin(P * 1.3 + 4) + 0.010 * perlin(P * 7) + 0.23 * np.exp(-(((X - 0.90) ** 2 + (Y + 1.02) ** 2) / 0.36 ** 2)) * (1 + 0.35 * perlin(P * 6)); zanja = 0.014 + 0.010 * perlin(P * 8); monte = (0.10 + 0.13 * np.clip(0.6 + perlin(P * 1.1 + 9), 0.1, 1.3)) * paso(2.40, 2.56, dd) * paso(2.99, 2.68, dd); terron = np.abs(perlin(P * 11)); suelto = np.clip(paso(2.40, 2.5, dd) + np.exp(-(((X - 0.90) ** 2 + (Y + 1.02) ** 2) / 0.42 ** 2)), 0, 1)
    en = paso(1.80, 1.86, dd); H = adentro * (1 - en) + zanja * en + monte + suelto * (0.045 * terron + 0.012 * perlin(P * 30)) + 0.004 * perlin(P * 40); fuera = paso(2.80, 2.99, dd); H = H * (1 - fuera) - 0.014 * fuera; Q = np.stack([X, Y, H], 2)
    k = 0.98 + 0.13 * perlin(P * 1.5) + 0.08 * perlin(P * 14); k = k * (1 - 0.42 * en * (1 - paso(2.36, 2.46, dd))) * (1 - 0.20 * suelto) + 0.9 * suelto * (0.5 * terron - 0.12); T = np.stack([k, k * 0.94, k * 0.86, 0.5 * paso(0.3, 0.9, fuera)], 2); i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"); vive = (dd[:-1, :-1] < 3.03).ravel(); q = (i * n + j).ravel()[vive]; q = np.stack([q, q + n, q + n + 1, q + 1], 1); usa, nuevo = np.unique(q, return_inverse=True); uv = (Q[..., :2] + Q[..., 2:] * [0.7, 0.6]) / 2
    p.sumar(Q.reshape(-1, 3)[usa], T.reshape(-1, 4)[usa], nuevo.reshape(-1, 4), uv.reshape(-1, 2)[q].reshape(-1, 2), "tierra"); alto = lambda a, b: float(H[int(np.clip(round((a + 3.06) / 6.12 * (n - 1)), 0, n - 1)), int(np.clip(round((b + 3.06) / 6.12 * (n - 1)), 0, n - 1))])
    # hilada de sillares nuevos, con huecos: todavía se está poniendo
    for lado in range(4):
        G = lado * math.pi / 2; c, s = math.cos(G), math.sin(G); gira = lambda a, b: (a * c - b * s, a * s + b * c); m = 7; l = az.uniform(0.75, 1.25, m); l = l / l.sum() * 4.16; e = -2.30; hueco = set(az.choice(np.arange(1, m), 1 if lado % 2 else 2, replace=False).tolist())
        s_ = np.linspace(-2.28, 1.84, 150); v = np.linspace(-0.23, 0.23, 18); A, B_ = np.meshgrid(s_, v, indexing="ij"); W = np.stack([A + lado * 9, B_, 0 * A], 2); bo = np.abs(B_) + 0.05 * perlin(W * 5) + 0.025 * perlin(W * 16); z = -0.02 + 0.075 * paso(0.19, 0.12, bo) * (1 + 0.35 * perlin(W * 9) + 0.22 * np.abs(perlin(W * 24))); M_ = np.stack([A * c - (B_ - 2.09) * s, A * s + (B_ - 2.09) * c, z], 2); k = 0.50 + 0.16 * perlin(W * 5) + 0.10 * perlin(W * 19); p.rejilla(M_, np.stack([A, B_], 2).reshape(-1, 2), np.stack([k, k * 0.92, k * 0.78, 0 * k], 2).reshape(-1, 4), "cal", (0, 0, 1))      # lecho de mortero
        for i, a in enumerate(l):
            h = r.uniform(0.29, 0.40)
            if i not in hueco: roca(p, r, (*gira(e + a / 2, -2.09 + r.uniform(-0.015, 0.015)), 0.035 + h / 2), (a * 1.03, 0.43, h * 1.06), (0, 0, G + r.uniform(-0.03, 0.03)), 2, TONOS[r.randrange(5)], -0.5, 0.93, 0.030, False, 30)
            elif r.random() < 0.75: b = r.uniform(-1.42, -1.30); q = gira(e + a / 2, b); roca(p, r, (*q, alto(*q) + 0.145), (a * 0.98, 0.42, 0.32), (r.uniform(-0.04, 0.04), 0.03, G + r.uniform(-0.45, 0.45)), 2, TONOS[r.randrange(5)], -0.5, 0.9, 0.030, False, 30)      # el sillar que espera su lugar
            e += a
    for _ in range(64):                               # cascote de la zanja y del borde
        g = r.uniform(0, 6.28); f = r.uniform(2.46, 2.88) if r.random() < 0.7 else r.uniform(0.4, 1.7); a, b = f * math.cos(g), f * math.sin(g); e = f / max(abs(a), abs(b)); a, b = a * e, b * e; t = r.uniform(0.018, 0.065); roca(p, r, (a, b, alto(a, b) + t * 0.2), (t * 1.5, t * 1.1, t * 0.9), (0, 0, g), 5, TONOS[r.randrange(5)], -0.4, 0.1, 0.010, True, 12)
    # estacas y soga
    E = [(-2.73, -2.73), (2.73, -2.73), (2.73, 2.73), (-2.73, 2.73)]
    for a, b in E: puntal(p, (a, b, -0.05), (a + r.uniform(-0.03, 0.03), b + r.uniform(-0.03, 0.03), 0.97 + r.uniform(-0.03, 0.03)), 0.052, 0.050, 30, 0.02, comba=0.004, humedo=True); amarre(p, 0.72, 0.054, 3, 0.0085, a, b)
    for k in range(4):
        a, b = np.array(E[k]), np.array(E[(k + 1) % 4]); f = unidad(b - a); lat = np.array([f[1], -f[0]]); a, b = a + lat * 0.066, b + lat * 0.066; t = np.linspace(0, 1, 150)[:, None]; soga(p, np.concatenate([a + (b - a) * t, 0.72 - 0.19 * np.sin(np.pi * t) + 0.008 * np.sin(t * 25)], 1), 0.0085, pelos=90)
    # artesa con mortero y pala
    o = np.array([-0.95, 0.75]); z0 = alto(*o) + 0.015
    for s in (-1, 1): tabla(p, (o[0] - 0.46, o[1] + s * 0.27, z0 + 0.10), (o[0] + 0.46, o[1] + s * 0.27, z0 + 0.10), 0.20, 0.032, 0.9); tabla(p, (o[0] + s * 0.42, o[1] - 0.25, z0 + 0.10), (o[0] + s * 0.42, o[1] + 0.25, z0 + 0.10), 0.19, 0.032, 0.9)
    A, B_ = np.meshgrid(np.linspace(-0.405, 0.405, 60), np.linspace(-0.255, 0.255, 40), indexing="ij"); W = np.stack([A, B_, 0 * A + 3], 2); z = 0.085 + 0.045 * np.exp(-((A + 0.12) ** 2 + B_ ** 2) / 0.05) + 0.012 * perlin(W * 9) + 0.007 * np.abs(perlin(W * 24)); k = 0.60 + 1.6 * (z - 0.10) + 0.08 * perlin(W * 12); p.rejilla(np.stack([A + o[0], B_ + o[1], z + z0], 2), W[..., :2].reshape(-1, 2), np.stack([k, k * 0.94, k * 0.82, 0 * k], 2).reshape(-1, 4), "cal", (0, 0, 1))
    a, b = v3(1.55, 0.42, 0.150), v3(0.98, -0.86, 0.375); puntal(p, a, b, 0.018, 0.017, 14, 0.02, comba=0.006, corteza_=0.1); f = unidad(b - a); w = unidad(np.cross(f, Z)); m = np.cross(w, f); forjado(p, b - f * 0.10, f, w, m, [(0, 0, 0.0001, 0.0001), (0.002, 0, 0.024, 0.024), (0.10, 0, 0.026, 0.023), (0.135, 0, 0.055, 0.010), (0.155, 0, 0.098, 0.0032), (0.29, 0, 0.100, 0.0028), (0.36, 0, 0.082, 0.0026), (0.41, 0, 0.045, 0.0022), (0.43, 0, 0.004, 0.0014)], (0.95, 0.92, 0.9), -0.020, (0.43, 0.035), 32, 0.9)
    for _ in range(46): g = r.uniform(-1, 1) * 2.9; f = r.choice((-1, 1)) * r.uniform(2.82, 2.97); a, b = (g, f) if r.random() < 0.5 else (f, g); p.mata((a, b, max(-0.005, alto(a, b) - 0.02)), r.randrange(7, 15), r.uniform(0.08, 0.20), az)

# ---------- andamio y escalera
def andamio(p):
    """Un tramo. Los palos se apoyan uno sobre otro, como los de verdad: parante, larguero, travesaño y tablón."""
    r = p.rnd; L = 2.92; H = TRAMO; RP, RL, RT = 0.082, 0.058, 0.050; D = L - RP - RL; zx = H - 0.225; zt = zx + RL + RT; zy = zt
    for x in (-L, L):
        for y in (-L, L): puntal(p, (x, y, -0.05), (x + r.uniform(-0.012, 0.012), y + r.uniform(-0.012, 0.012), H + 0.02), RP, RP * 0.94, 30, 0.03, comba=0.006)
    X, Y, U = v3(1, 0, 0), v3(0, 1, 0), Z
    for s in (-1, 1):
        for y, ra in ((s * D, RL), (s * (L - 0.80), RL * 0.95)): puntal(p, (-L - r.uniform(0.14, 0.32), y, zx), (L + r.uniform(0.14, 0.32), y, zx), ra, ra * 0.96, 20, 0.05, comba=0.003)      # largueros de afuera y de adentro
        puntal(p, (s * D, -L - r.uniform(0.14, 0.30), zy), (s * D, L + r.uniform(0.14, 0.30), zy), RT * 1.02, RT * 0.96, 20, 0.05, comba=0.003)
        for x in (-L, L): cruce(p, v3(x, s * L, zx), U, RP, X, RL, v3(0, -s, 0), 3)                    # parante con larguero
        for x in (-D, D): cruce(p, v3(x, s * D, zx), X, RL, Y, RT, U, 2, puntas=False); cruce(p, v3(x, s * (L - 0.80), zx), X, RL * 0.95, Y, RT, U, 2, puntas=False)
        for x in (-1.45, 0.02, 1.5):
            x += r.uniform(-0.08, 0.08); puntal(p, (x, s * (L + 0.16), zt), (x + r.uniform(-0.03, 0.03), s * (L - 1.0), zt), RT * 0.94, RT * 0.88, 18, 0.04, comba=0.004); cruce(p, v3(x, s * D, zx), X, RL, Y, RT * 0.94, U, 2, puntas=False)
        y = L - RP - 0.030; zp = zt + RT + 0.030
        for i in range(3):                                                                             # tablones disparejos, separados de los parantes
            a = r.uniform(0.205, 0.235); y -= a / 2; tabla_plana(p, (-L - r.uniform(0.02, 0.30), s * y, zp), (L + r.uniform(0.02, 0.30), s * (y + r.uniform(-0.006, 0.006)), zp + r.uniform(-0.002, 0.002)), a, 0.044, NUEVA * r.uniform(0.82, 1.08)); y -= a / 2 + 0.014
        b = s * (L + RP + 0.043); e0, e1 = v3(b, -s * (L + 0.14), 0.13), v3(b, s * (L + 0.14), H - 0.42); puntal(p, e0, e1, 0.043, 0.038, 18, 0.05, comba=0.008); f = unidad(e1 - e0)
        for yy in (-s * L, s * L): t = (yy - e0[1]) / (e1[1] - e0[1]); cruce(p, v3(s * L, yy, e0[2] + (e1[2] - e0[2]) * t), U, RP, f, 0.041, v3(s, 0, 0), 2)

def escalera(p):
    r = p.rnd; a, b = v3(0, -0.75, 0), v3(0, 0, TRAMO + 0.5); f = unidad(b - a); n = np.cross(v3(1, 0, 0), f)
    for x in (-0.27, 0.27): puntal(p, a + v3(x * 1.06, 0, 0), b + v3(x * 0.92, 0, 0), 0.040, 0.034, 24, 0.022, comba=0.008, humedo=True)
    for k in range(7):
        t = (k + 0.7) / 7.4; o = a + (b - a) * t; g = 0.27 * (1.06 - 0.14 * t); puntal(p, o + v3(-g - 0.065, 0, r.uniform(-0.006, 0.006)), o + v3(g + 0.065, 0, r.uniform(-0.006, 0.006)), 0.0195, 0.0185, 14, 0.03, comba=0.004, corteza_=0.15)
        if k in (0, 3, 6):                            # tres peldaños van atados; los demás, encajados con cuña
            for s in (-1, 1): cruce(p, o + v3(s * g, 0, 0) - n * 0.012, f, 0.036, v3(1, 0, 0), 0.016, -n, 2, 0.0055)

# ---------- montones: a tamaño real, los carga la gente
def suelto(p, n, R, tipo="corteza"):
    """Astillas o cascajo alrededor de un montón."""
    r = p.rnd
    for _ in range(n):
        g, f = r.uniform(0, 6.28), R * (0.75 + 0.5 * r.random()); c = (f * math.cos(g), f * math.sin(g))
        if tipo == "piedra": t = r.uniform(0.012, 0.040); roca(p, r, (*c, t * 0.25), (t * 1.6, t * 1.1, t * 0.8), (0, 0, g), 5, TONOS[r.randrange(5)], -0.5, 0.1, 0.008, False, 10)
        else: l = r.uniform(0.03, 0.09); h = r.uniform(0, 3.1); w = v3(math.cos(h), math.sin(h), 0) * l / 2; o = v3(*c, 0.006); k0 = len(p.trozos); p.bulto(tuple(o), (l, l * 0.35, 0.007), (r.uniform(-0.15, 0.15), r.uniform(-0.1, 0.1), h), "madera", [q * r.uniform(0.75, 1.1) for q in CLARA], 0.7, 0.5)

def troncos(p):
    r, az = p.rnd, p.az; F = 0.112; filas = [(x, 0.108) for x in (-0.226, 0, 0.226)] + [(x, 0.108 + 0.190) for x in (-0.113, 0.113)]
    for x, z in filas:
        g = r.uniform(0.098, 0.106); y = r.uniform(-0.06, 0.06); t = np.linspace(-0.5, 0.5, 6); C = np.stack([x + 0.004 * np.sin(t * 7 + x * 30), t + y, z + 0 * t], 1); C, R = suavizar(C, g * (1 - 0.05 * (t + 0.5)), 0.012); n0 = len(p.trozos); rama(p, C, R, (0.98, 0.80, 0.62), 72, 0.45, None, 0, 1.7); co = p.trozos[n0][0]; corte(p, C[0], v3(0, -1, 0), co[:73], (0.86, 0.68, 0.46)); corte(p, C[-1], v3(0, 1, 0), co[-73:], (0.86, 0.68, 0.46))
    for s in (-1, 1): puntal(p, (s * 0.372, -0.30, -0.03), (s * 0.380, -0.30, 0.34), 0.024, 0.022, 14, 0.02, comba=0.002, humedo=True); puntal(p, (s * 0.372, 0.30, -0.03), (s * 0.378, 0.30, 0.31), 0.024, 0.022, 14, 0.02, comba=0.002, humedo=True)
    suelto(p, 26, 0.60)

def sillares(p):
    r = p.rnd
    for y in (-0.30, 0.30): puntal(p, (-0.44, y, 0.030), (0.44, y, 0.030), 0.030, 0.028, 16, 0.03, comba=0.002, corteza_=0.8)      # durmientes, para poder meter la soga
    for x, y, z in ((-0.205, -0.225, 0), (0.205, -0.225, 0), (-0.205, 0.225, 0), (0.205, 0.225, 0), (-0.13, -0.03, 1), (0.255, 0.04, 1)): roca(p, r, (x, y, 0.176 + z * 0.232), (0.40, 0.44, 0.255), (0, 0, r.uniform(-0.05, 0.05) + z * r.uniform(-0.12, 0.12)), 2, TONOS[r.randrange(5)], -0.5, 0.92, 0.020, False, 24)
    suelto(p, 30, 0.62, "piedra")

def saco(p, x, y, z, alto=0.27, R=0.125):
    """Saco de lino atado, medio lleno, con el peso abajo."""
    F = p.az.uniform(0, 90); q = np.array([(0.02, 0.0), (0.75, 0.002), (1.0, 0.05), (1.10, 0.20), (1.02, 0.42), (0.72, 0.60), (0.34, 0.71), (0.23, 0.76), (0.30, 0.83), (0.50, 0.94), (0.58, 1.0), (0.54, 1.005), (0.42, 0.93), (0.20, 0.82), (0.02, 0.80)]); C, Rr = suavizar(np.stack([0 * q[:, 0] + x, 0 * q[:, 0] + y, z + q[:, 1] * alto], 1), q[:, 0] * R, 0.005); t = (C[:, 2] - z) / alto; pl = (0.02 + 0.16 * paso(0.42, 0.74, t))[:, None]
    suma = lambda P, g, s: Rr[:, None] * (pl * (0.6 * np.sin(9 * g + F + 1.2 * np.sin(s * 14)) + 0.4 * np.sin(14 * g + 2 * F)) + 0.17 * perlin(P * [11, 11, 14] + F) * (t[:, None] > 0.02) * (t[:, None] < 0.6))
    cano(p, C, Rr, "lino", lambda P, g, s: np.array([0.66, 0.55, 0.39]) * ((0.92 + 0.22 * perlin(P * 8 + F) + 0.10 * np.sin(9 * g + F) * pl[:, :1] * 5) * (0.72 + 0.28 * paso(0.0, 0.25, t))[:, None])[..., None], 72, (0.16, 0.16), None, (False, False), suma); g = np.linspace(0, 6 * np.pi, 80); soga(p, np.stack([x + R * 0.29 * np.cos(g), y + R * 0.29 * np.sin(g), z + alto * 0.755 + (g / g[-1] - 0.5) * 0.017], 1), 0.0042)

def tablas(p):
    r = p.rnd; g = 0.042; z0 = 0.070; p.sin_clavos = True
    for x in (-0.32, 0.32): p.viga((x, -0.29, 0.033), (x, 0.29, 0.033), 0.068, tono=0.8)
    for k in range(4):
        if k == 2:                                    # listones entre capas, para que se seque
            for x in (-0.36, 0.36): p.viga((x, -0.27, z0 + 0.010), (x, 0.27, z0 + 0.010), 0.018, 0.030, tono=1.0)
            z0 += 0.021
        for j in range(3 if k < 3 else 2): d = r.uniform(-0.05, 0.05); tabla_plana(p, (-0.56 + d, -0.178 + 0.178 * j, z0 + g / 2), (0.56 + d + r.uniform(-0.03, 0.03), -0.178 + 0.178 * j + r.uniform(-0.008, 0.008), z0 + g / 2), 0.166, 0.036, NUEVA * r.uniform(0.85, 1.1))
        z0 += g
    saco(p, 0.22, -0.10, z0 - 0.004)
    for _ in range(9): a, h = r.uniform(-0.12, 0.06), r.uniform(0, 6.28); o = v3(a, r.uniform(-0.22, 0.0), z0 + 0.002); w = v3(math.cos(h), math.sin(h), 0); cano(p, np.stack([o, o + w * 0.035, o + w * 0.062]), [0.0028, 0.0024, 0.0006], "forja", (1.1, 1.05, 1.0), 6); p.bulto(tuple(o), (0.010, 0.010, 0.006), (0, 0, h), "forja", (1.1, 1.05, 1.0), 1, 3.3)      # clavos volcados
    suelto(p, 16, 0.68)

# ---------- herramientas
def mango(p, largo, r=0.0130):
    """Mango de fresno: ovalado, más fino en el medio y con pomo; oscuro donde se agarra."""
    y = np.array([0.105, 0.098, 0.06, 0.0, -largo * 0.5, -largo * 0.85, -largo - 0.030]); C, R = suavizar(MANO + np.stack([0 * y, y, 0 * y], 1), r * np.array([0.75, 1.18, 1.10, 1.0, 0.92, 0.98, 0.92]), 0.006); F = p.az.uniform(0, 90)
    cano(p, C, R, "madera", lambda P, g, s: np.array([0.66, 0.49, 0.31]) * ((1 + 0.22 * perlin(P * [160, 9, 160] + F)) * (1 - 0.32 * np.exp(-((P[..., 1] - MANO[1]) / 0.06) ** 2)))[..., None], 20, (0.22, 0.9), lambda g, s: 1 + 0.13 * np.cos(2 * g), (True, False)); corte(p, C[-1], v3(0, -1, 0), p.trozos[-2][0][-21:], (0.70, 0.55, 0.37))
def martillo(p):
    mango(p, 0.26); O = MANO + [0, -0.26, 0]; Yd, Xd = v3(0, 1, 0), v3(1, 0, 0)
    forjado(p, O, Z, Yd, Xd, [(-0.080, 0, 0.0001, 0.0001), (-0.0795, 0, 0.024, 0.024), (-0.074, 0, 0.030, 0.030), (-0.055, 0, 0.029, 0.029), (-0.036, 0, 0.022, 0.022), (-0.020, 0, 0.026, 0.026), (0.020, 0, 0.026, 0.026), (0.036, 0, 0.022, 0.021), (0.060, 0, 0.026, 0.013), (0.078, 0, 0.027, 0.005), (0.081, 0, 0.026, 0.001), (0.0812, 0, 0.0001, 0.0001)], (0.85, 0.83, 0.82), filo=(-0.080, 0.0045), m=28, pot=0.42)
def hacha(p):
    mango(p, 0.36, 0.0135); O = MANO + [0, -0.34, 0]; Yd, Xd = v3(0, 1, 0), v3(1, 0, 0)
    forjado(p, O, -Z, Yd, Xd, [(-0.044, 0, 0.0001, 0.0001), (-0.0435, 0, 0.026, 0.017), (-0.036, 0, 0.030, 0.021), (-0.018, 0, 0.031, 0.024), (0.018, 0, 0.030, 0.024), (0.036, 0, 0.027, 0.016), (0.060, 0.003, 0.029, 0.0105), (0.090, 0.010, 0.042, 0.0072), (0.118, 0.018, 0.060, 0.0046), (0.134, 0.022, 0.069, 0.0026), (0.142, 0.023, 0.066, 0.0011), (0.148, 0.023, 0.045, 0.0007), (0.152, 0.023, 0.012, 0.0004)], (0.80, 0.78, 0.77), filo=(0.152, 0.022), m=32, pot=0.62)

# ---------- salida
PIEZAS = {"cimientos": (cimientos, 231), "andamio": (andamio, 232), "escalera": (escalera, 233), "troncos": (troncos, 234), "sillares": (sillares, 235), "tablas": (tablas, 236), "martillo": (martillo, 237), "hacha": (hacha, 238)}
_m = tuple(MANO + [0, -0.10, -0.01]); _h = (((1.05, -0.92, 0.45), _m, 85), ((0.65, -0.55, 0.25), _m, 75)); _s = (((1.9, -2.3, 1.5), (0, 0, 0.18), 50), ((0.85, -1.15, 0.72), (0, 0, 0.18), 42))
VISTAS = {"cimientos": (((7.6, -8.2, 5.6), (0, 0, 0.1), 50), ((-0.6, -5.1, 1.75), (0.25, -1.3, 0.22), 34)), "andamio": (((7.8, -8.8, 5.0), (0, 0, 0.9), 50), ((4.9, -4.6, 2.45), (2.45, -2.6, 1.55), 48)), "escalera": (((2.9, -4.2, 1.9), (0, -0.3, 1.2), 45), ((0.75, -1.9, 1.25), (0.05, -0.4, 1.0), 40)), "troncos": _s, "sillares": _s, "tablas": _s, "martillo": _h, "hacha": (_h[0], ((0.72, -0.78, 0.18), tuple(MANO + [0, -0.18, -0.05]), 62))}
def nombre(n): return ("obra-" if n.partition("-")[0] not in ("martillo", "hacha") else "") + (n[:-2] + "-detallado-2" if n.endswith("-2") else n + "-detallado")
def crear(n): q = n.partition("-")[0]; f, sem = PIEZAS[q]; p = CasaDetallada(random.Random(sem + (1000 if n.endswith("-2") else 0)), nombre(n)); p.marco = None; f(p); return p.terminar()

def poner_herramienta(a, r, o):
    """Cuelga el martillo o el hacha de la mano derecha de un corredor detallado."""
    import re
    bpy.context.view_layer.update(); b = a.pose.bones["hand_r"]; inv = b.matrix.inverted(); C = []
    for d in ("index", "middle", "ring", "pinky"):    # el centro del rulo de cada dedo cerrado
        q = sorted((k for k in a.pose.bones if re.match(d + r"_0\d_r$", k.name)), key=lambda k: k.name); P = np.array([inv @ k.head for k in q] + [inv @ q[-1].tail]); m = P.mean(0); w = np.linalg.svd(P - m)[2]; X = (P - m) @ w[:2].T; s = np.linalg.lstsq(np.c_[2 * X, np.ones(4)], (X ** 2).sum(1), rcond=None)[0]; C.append(m + s[:2] @ w[:2])
    C = np.array(C); m = C.mean(0); y = np.linalg.svd(C - m)[2][0]; y = y if y[2] > 0 else -y; z = np.array([0, -1.0, 0]); z = unidad(z - y * (z @ y)); x = np.cross(y, z); M = Matrix(np.block([[np.stack([x, y, z], 1), m[:, None]], [np.zeros((1, 3)), 1]]).tolist()); print("LISTO agarre", [[round(k, 3) for k in f] for f in M][:3]); o.matrix_world = a.matrix_world @ b.matrix @ M; return o
def conjunto(cual):
    """Una casa a medio levantar con todas las piezas (`1`), o la mano que trabaja, de cerca (`mano-fuerte`, `mano-ojo`)."""
    import corredores_detallados as K
    n = cual[5:] or "fuerte"; n = "fuerte" if cual == "1" else n; a, r, o, resto, canasta = K.hacer(n, "medio" if cual == "1" else "cerca"); B.ALTO = B._alto(); canasta.hide_render = True
    def pon(q, x=0, y=0, z=0, giro=0.0): m = crear(q); [m.data.materials.append(base.material(k)) for k in MATS]; m.location = (x, y, z); m.rotation_euler = (0, 0, giro); return m
    K.poner(a, r, *K.MOVIMIENTOS["trabajar"][0](0.12, r)); h = pon("hacha" if n == "ojo" else "martillo"); e = bpy.context.scene; e.render.engine = "CYCLES"
    if cual != "1": poner_herramienta(a, r, h); m = h.matrix_world @ V((0, -0.06, 0)); vista(f"obra-detallada-{cual}", tuple(m + V((-0.75, -0.55, 0.22))), tuple(m), lente=60, ancho=800, alto=600, muestras=20); print("LISTO", cual); return
    a.location = (-0.6, -3.75, 0); a.rotation_euler = (0, 0, 3.3); poner_herramienta(a, r, h)
    pon("cimientos"); pon("andamio"); pon("escalera", 1.35, -2.95 - 0.02); pon("troncos", -4.1, -2.0, 0, 0.15); pon("sillares", -4.2, -0.3, 0, 0.3); pon("tablas", 3.9, -3.3, 0, 1.2); antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, "modelos", "unreal", "casa-detallada-1.gltf"))
    for q in set(bpy.data.objects) - antes:
        if q.parent is None: q.scale = (q.scale[0], q.scale[1], q.scale[2] * 0.42)
    vista("obra-detallada", (7.6, -10.6, 4.6), (-0.3, -0.6, 0.75), lente=44, ancho=1400, alto=760, muestras=24); print("LISTO conjunto")

if __name__ == "__main__" and sys.argv[-2] == "conjunto": conjunto(sys.argv[-1])
elif __name__ == "__main__":
    modo, n = sys.argv[-2:]; empezar(); B.ALTO = B._alto(); v = VISTAS[n.partition("-")[0]]; entregar(crear(n), nombre(n), modo, *v, suelo=-0.25 if "obra" not in nombre(n) else 0.0, sombra=0.6)
