"""Las cuatro luces con calidad para Unreal. Mismas medidas y mismo punto de llama que luces.py (LLAMAS).

Uso:  blender --background --python arte/blender/luces_detalladas.py -- [vista|cerca|exportar|noche] [hoguera|antorcha|candil|farol]
Van apagadas, salvo las brasas de la hoguera (material `brasa`, con luz propia). `noche` les pone una llama de muestra.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bosque_detallado as B
from bosque_detallado import *
from piedras import perlin
from luces import LLAMAS
for _q, _m in (("forja", 0.3), ("carbon", 0.4), ("brasa", 0.4), ("terracota", 0.4), ("tierra", 2.0)):
    FOTOS[_q] = ({"brasa": "carbon"}.get(_q, _q), _m); MEZCLAS[_q] = "musgo" if _q == "tierra" else None
    if _q not in MATS: MATS.append(_q)
_antes = base.material
def _con_brasa(q, exportando=False):
    m = _antes(q, exportando)
    if q == "brasa" and "emi" not in m.node_tree.nodes: N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.name = "emi"; t.image = bpy.data.images.load(os.path.join(RAIZ, "texturas", "carbon_emi_1k.jpg")); L.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 6
    return m
base.material = _con_brasa
MADERA_PALO = (0.50, 0.385, 0.27); SOGA = (0.62, 0.49, 0.30)

def marco(C):
    """Dirección y dos ejes de cada punto de una curva, sin que el marco gire de golpe."""
    D = unidad(np.gradient(C, axis=0)); a = np.zeros_like(D); v = np.cross(D[0], [0.3, 0.9, 0.2]); v /= np.linalg.norm(v)
    for i in range(len(C)): v = v - D[i] * (v @ D[i]); v /= np.linalg.norm(v); a[i] = v
    return D, a, np.cross(D, a)
def cano(p, C, R, mat, tono, lados=16, escala=(0.3, 0.3), forma=None, tapas=(True, True), suma=None):
    """Tubo por los puntos C con radios R. forma(g, s): cuánto se aparta del círculo. suma(P, g, s): metros que se agregan. tono: color, o función(P, g, s)."""
    C = np.asarray(C, float); R = np.broadcast_to(np.asarray(R, float), (len(C),)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])[:, None]; D, a, b = marco(C); g = np.linspace(0, 2 * np.pi, lados + 1)[None]; dire = a[:, None] * np.cos(g)[..., None] + b[:, None] * np.sin(g)[..., None]
    r = R[:, None] * (forma(g, s) if forma else 1) * np.ones_like(g); P = C[:, None] + r[..., None] * dire
    if suma: r = r + suma(P, g, s); P = C[:, None] + r[..., None] * dire
    P[:, -1] = P[:, 0]; o = p.az.random(2); U = g * R.mean() / escala[0] + o[0]; W = s / escala[1] + o[1]; U, W = np.broadcast_arrays(U, W); T = tono(P, g, s) if callable(tono) else np.broadcast_to(np.array(tono, float), (*r.shape, 3)); T = np.concatenate([T, np.zeros((*r.shape, 1))], 2)
    A, n = r.shape; i, j = np.meshgrid(np.arange(A - 1), np.arange(n - 1), indexing="ij"); k = (i * n + j).ravel(); q = np.stack([k, k + 1, k + n + 1, k + n], 1); p.sumar(P, T, q, np.stack([U, W], 2).reshape(-1, 2)[q.ravel()], mat)
    for hay, fila, sg in ((tapas[0], 0, -1), (tapas[1], -1, 1)):
        if hay: f = np.array([1, 0.5, 0.02])[:, None, None]; Q = C[fila] + (P[fila][None] - C[fila]) * f; x, y = (Q - C[fila]) @ a[fila], (Q - C[fila]) @ b[fila]; p.rejilla(Q, np.stack([x / escala[0] + o[0], y / escala[0] + o[1]], 2).reshape(-1, 2), np.repeat(T[fila][None], 3, 0).reshape(-1, 4), mat, tuple(D[fila] * sg))
CUADRADA = lambda g, s: 0.92 / (np.abs(np.cos(g)) ** 7 + np.abs(np.sin(g)) ** 7) ** (1 / 7) * (1 + 0 * s)
def barra(p, puntos, r, cuadrada=True, tono=(1, 1, 1), afina=None, lados=20):
    """Hierro forjado: sección cuadrada con cantos comidos y golpes de martillo."""
    C, R = suavizar(puntos, afina or [r] * len(puntos), max(0.004, r * 0.7)); F = p.az.uniform(0, 90); cano(p, C, R, "forja", tono, lados, (0.3, 0.3), CUADRADA if cuadrada else None, (True, True), lambda P, g, s: 0.10 * r * perlin(P * 45 + F) + 0.05 * r * perlin(P * 110 + F))
def argolla(p, c, u, w, a, b, r):
    g = np.linspace(0, 2 * np.pi, 33)[:, None]; C = np.array(c, float) + np.array(u, float) * a * np.cos(g) + np.array(w, float) * b * np.sin(g); cano(p, C, [r] * 33, "forja", (1, 1, 1), 10, (0.3, 0.3), None, (False, False))
def chapa(p, c, tam, giro=0.0, tono=(1, 1, 1)):
    """Plancha de hierro. La foto se apoya en cada cara, así el óxido no se estira."""
    p.bulto(c, tam, (0, 0, giro), "forja", tono, 0.2, 3.3); co, T, q, uv, m, nor = p.trozos[-1]; e = co[q].astype(float); n = np.abs(np.cross(e[:, 2] - e[:, 0], e[:, 3] - e[:, 1])); eje = n.argmax(1); uv = np.stack([np.where((eje == 0)[:, None], e[..., 1], e[..., 0]), np.where((eje == 2)[:, None], e[..., 1], e[..., 2])], 2) / 0.3 + p.az.random(2); p.trozos[-1] = (co, T, q, uv.reshape(-1, 2).astype(np.float32), m, nor)
def remache(p, c, r=0.006): p.bulto(c, (r * 2, r * 2, r * 2), (0, 0, 0), "forja", (1.2, 1.15, 1.1), 1, 3.3)

def cuerda(p, C, r, tono=SOGA, pelos=60):
    """Soga de tres cabos torcidos, con pelusa."""
    paso_ = r * 7; C = np.asarray(C, float); cano(p, C, [r] * len(C), "lino", lambda P, g, s: np.array(tono) * ((0.50 + 0.50 * np.abs(np.sin(1.5 * (g - s * 2 * np.pi / paso_)))) * (0.92 + 0.16 * perlin(P * 30)))[..., None], 18, (0.12, 0.12), lambda g, s: 0.72 + 0.34 * np.abs(np.sin(1.5 * (g - s * 2 * np.pi / paso_))) ** 0.8)
    k = p.az.integers(1, len(C) - 1, pelos); d = unidad(p.az.normal(size=(pelos, 3))); O = C[k] + d * r * 0.8; hebra(p, O, O + d * p.az.uniform(0.004, 0.016, (pelos, 1)) + unidad(C[k + 1] - C[k]) * 0.008, 0.0004, np.array(tono) * 1.15)
def hebra(p, A, B_, r, tono):
    n0 = len(p.trozos); palo(p, A, B_, r); t = p.trozos[n0]; t[1][:, :3] = np.clip(tono, 0, 1); p.trozos[n0] = (*t[:4], MATS.index("lino"), t[5])
def amarre(p, z, radio, vueltas, r=0.008, x=0.0, y=0.0):
    """Soga enrollada en un poste, con el nudo y las dos puntas colgando."""
    n = vueltas * 40; t = np.linspace(0, 1, n); g = t * vueltas * 2 * np.pi; g0 = p.az.uniform(0, 6); R = radio + r * 0.75; C = np.stack([x + R * np.cos(g + g0), y + R * np.sin(g + g0), z + (t - 0.5) * vueltas * r * 1.95 + 0.0015 * np.sin(g * 1.7)], 1); cuerda(p, C, r)
    f = np.array([math.cos(g0), math.sin(g0), 0]); l = np.array([-f[1], f[0], 0]); o = np.array([x, y, z]) + f * (R + r * 0.9); q = np.linspace(0, 2 * np.pi, 40)[:, None]; cuerda(p, o + l * r * 1.9 * np.sin(q) + np.array([0, 0, 1]) * r * 1.6 * np.sin(2 * q) + f * r * 0.8 * np.cos(q), r, pelos=15)
    for sg in (-1, 1): h = p.az.uniform(0.06, 0.12); e = np.linspace(0, 1, 26)[:, None]; cuerda(p, o + l * sg * (r + 0.018 * np.sin(e * 2.2)) + f * 0.012 * np.sin(e * 3) - np.array([0, 0, 1]) * h * e, r * 0.9, pelos=25)

def poste(p, alto, r, tizne=None, base_=(0, 0), lados=80):
    """Palo descortezado: rajas de secado, nudos, veta, humedad al pie. tizne: altura desde la que está ahumado."""
    az = p.az; C, R = suavizar([(base_[0], base_[1], -0.10), (base_[0] + 0.004, base_[1], alto * 0.25), (base_[0] + 0.012, base_[1] + 0.008, alto * 0.5), (base_[0] + 0.005, base_[1], alto * 0.8), (base_[0], base_[1], alto)], [r * 1.12, r * 1.05, r, r * 0.95, r * 0.92], 0.009); F = az.uniform(0, 90)
    rajas = [(az.uniform(0, 6.28), az.uniform(0, alto), az.uniform(0.15, 0.45), az.uniform(0.02, 0.045)) for _ in range(int(5 + alto * 4))]; nudos = [(az.uniform(0, 6.28), az.uniform(0.15, alto * 0.95), az.uniform(0.012, 0.022)) for _ in range(int(2 + alto * 2.5))]; dif = lambda g, a: np.angle(np.exp(1j * (g - a)))
    def campos(P, g, s):
        raja = np.zeros(P.shape[:2]); nudo = raja.copy(); z = P[..., 2]
        for a, c, l, w in rajas: raja = np.maximum(raja, np.exp(-(dif(g, a + 0.12 * np.sin(z * 9 + a)) / w) ** 2) * np.exp(-((z - c) / l) ** 4))
        for a, c, t in nudos: nudo = np.maximum(nudo, np.exp(-((dif(g, a) * r) ** 2 + ((z - c) * 0.7) ** 2) / t ** 2))
        return raja, nudo
    def suma(P, g, s): raja, nudo = campos(P, g, s); q = np.stack([np.cos(g) * 1.6 + F, np.sin(g) * 1.6 + 0 * F, 0 * g], 2) + s[..., None] * [0, 0, 1.3]; veta = perlin(P * [70, 70, 5] + F); return r * 0.10 * perlin(q) + 0.0011 * veta - 0.16 * r * raja + 0.12 * r * nudo
    def tono(P, g, s):
        raja, nudo = campos(P, g, s); z = P[..., 2]; k = (1 + 0.22 * perlin(P * [70, 70, 5] + F) + 0.14 * perlin(P * 4 + F)) * (1 - 0.7 * raja) * (1 - 0.35 * nudo); gris = np.clip(0.45 + 0.5 * perlin(P * 2.2 + F + 5), 0, 1)[..., None]; T = (np.array(MADERA_PALO) * (1 - gris) + np.array([0.50, 0.46, 0.40]) * gris) * k[..., None]; T = T * (1 - 0.55 * paso(0.35, 0.0, z + 0.10 * perlin(P * 9)))[..., None]
        return T if tizne is None else T * (1 - 0.88 * paso(tizne - 0.22, tizne + 0.04, z + 0.07 * perlin(P * 11)))[..., None]
    cano(p, C, R, "madera", tono, lados, (0.5, 2.0), None, (False, False), suma); return C[-1]
def testa_palo(p, z, r, x=0, y=0): g = np.linspace(0, 2 * np.pi, 61); corte(p, (x, y, z), (0, 0, 1), np.stack([x + r * np.cos(g), y + r * np.sin(g), 0 * g + z], 1), (0.62, 0.50, 0.37))

def calce(p, n, lejos, t0, t1, tonos=TONOS):
    """Piedras clavadas al pie, tierra removida entre ellas y algo de hierba."""
    r = p.rnd; az = p.az; q = np.linspace(0.02, 1, 16)[:, None]; g = np.linspace(0, 2 * np.pi, 49)[None]; L = lejos * 1.9; P = np.stack([q * L * np.cos(g), q * L * np.sin(g), 0 * q * g], 2); z = perlin(P * 16 + 3) * 0.012 + perlin(P * 40) * 0.005; P[..., 2] = (0.035 * (1 - q ** 2) + z * (1 - q ** 4)) - 0.012 * q ** 6; P[:, -1] = P[:, 0]; k = 0.80 + 0.25 * perlin(P * 12); p.rejilla(P, (P[..., :2] / 2).reshape(-1, 2), np.stack([k, k * 0.97, k * 0.93, 0.25 * np.clip(perlin(P * 5), 0, 1)], 2).reshape(-1, 4), "tierra", (0, 0, 1))
    for i in range(n): a = 2 * math.pi * i / n + r.uniform(-0.2, 0.2); t = r.uniform(t0, t1); roca(p, r, (lejos * math.cos(a), lejos * math.sin(a), t * 0.32), (t * 1.5, t * 1.1, t * 1.15), (r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), a + r.uniform(-0.5, 0.5)), 6, r.choice(tonos), 0.05, 0.1, 0.006, True, 48, True)
    for _ in range(n * 2): a = r.uniform(0, 6.28); t = r.uniform(0.02, 0.045); d = lejos * r.uniform(1.2, 1.9); roca(p, r, (d * math.cos(a), d * math.sin(a), t * 0.2), (t * 1.5, t, t * 0.8), (0, 0, r.uniform(0, 6)), 5, r.choice(tonos), 0, 0.1, 0.006)
    for _ in range(n * 2 + 2): a = az.uniform(0, 6.28); d = lejos * az.uniform(1.25, 1.8); p.mata((d * math.cos(a), d * math.sin(a), 0), int(az.uniform(8, 16)), az.uniform(0.07, 0.18), az)

def lona_brea(p):
    """Cabeza de la antorcha: tiras de trapo enrolladas y empapadas en brea."""
    az = p.az; C, R = suavizar([(0, 0, 1.50), (0, 0, 1.54), (0, 0, 1.64), (0, 0, 1.75), (0, 0, 1.86), (0, 0, 1.94), (0, 0, 1.975)], [0.052, 0.072, 0.102, 0.112, 0.112, 0.092, 0.050], 0.0025); F = az.uniform(0, 90); alto = 0.047
    banda = lambda g, z: ((z + 0.013 * np.sin(g * 2 + F) + 0.006 * np.sin(g * 5 + z * 40)) / alto - g / (2 * np.pi)) % 1; quema = lambda P: paso(1.66, 1.88, P[..., 2] + 0.05 * perlin(P * 14 + F))
    def suma(P, g, s): f = banda(g, P[..., 2]); return 0.0085 * (paso(0, 0.10, f) * (1 - 0.65 * f)) + 0.0035 * perlin(P * [22, 22, 60] + F) + 0.0022 * perlin(P * 75 + F) + quema(P) * 0.005 * perlin(P * 34)
    def tono(P, g, s): f = banda(g, P[..., 2]); q = quema(P)[..., None]; brea = np.clip(0.55 + 0.8 * perlin(P * 9 + F), 0, 1)[..., None]; T = np.array([0.36, 0.25, 0.14]) * (1 - brea) + np.array([0.085, 0.050, 0.028]) * brea; T = T * (0.45 + 0.55 * paso(0, 0.16, f) * paso(1.02, 0.88, f))[..., None]; return T * (1 - q) + np.array([0.022, 0.020, 0.019]) * q
    cano(p, C, R, "lino", tono, 120, (0.14, 0.14), None, (False, True), suma)
    for _ in range(70): a = az.uniform(0, 6.28); z = az.uniform(1.55, 1.95); r = np.interp(z, C[:, 2], R) + 0.004; o = np.array([r * math.cos(a), r * math.sin(a), z]); d = unidad(np.array([math.cos(a + az.normal(0, 0.8)), math.sin(a + az.normal(0, 0.8)), az.normal(-0.4, 0.5)])); hebra(p, o[None], (o + d * az.uniform(0.008, 0.03))[None], 0.0006, (0.13, 0.09, 0.06) if z < 1.75 else (0.03, 0.028, 0.026))
    for _ in range(9):                                # chorros de brea por el palo
        a = az.uniform(0, 6.28); z0 = az.uniform(1.47, 1.53); l = az.uniform(0.05, 0.22); t = np.linspace(0, 1, 14); q = np.stack([(0.0515 + 0.001 * t) * np.cos(a + 0.1 * np.sin(t * 5)), (0.0515 + 0.001 * t) * np.sin(a + 0.1 * np.sin(t * 5)), z0 - l * t], 1); cano(p, q, 0.0035 + 0.003 * t ** 4, "fruto", (0.018, 0.012, 0.008), 8)

def antorcha(p):
    poste(p, 1.6, 0.055, 1.52); calce(p, 5, 0.13, 0.09, 0.13); amarre(p, 1.1, 0.056, 7); lona_brea(p)
    for i in range(4):                                # canasta de hierro: brazos que abrazan la lona y se abren arriba
        a = math.pi / 4 + i * math.pi / 2 + p.az.normal(0, 0.04); c, s = math.cos(a), math.sin(a); perfil = ((0.061, 1.36), (0.063, 1.46), (0.092, 1.55), (0.140, 1.66), (0.160, 1.78), (0.165, 1.90), (0.180, 1.97), (0.202, 2.005), (0.208, 1.985)); barra(p, [(q * c, q * s, z) for q, z in perfil], 0.0085, True, afina=[0.010] * 3 + [0.0088] * 3 + [0.0075, 0.006, 0.004]); remache(p, (0.176 * c, 0.176 * s, 1.785))
    g = np.linspace(0, 2 * np.pi, 97)
    for z, r, h in ((1.785, 0.172, 0.017), (1.40, 0.069, 0.016)):          # zunchos: arriba ata los brazos, abajo los sujeta al palo
        perfil = ((0, -1), (0.0045, -1), (0.0055, -0.8), (0.0055, 0.8), (0.0045, 1), (0, 1), (0, -1)); P = np.array([[((r + e) * math.cos(q), (r + e) * math.sin(q), z + h * k) for q in g] for e, k in perfil]); U = np.stack(np.broadcast_arrays(g[None] * r / 0.3, np.array([0, 0.01, 0.02, 0.10, 0.11, 0.12, 0.2])[:, None]), 2); m = np.array([0, 0, z]); p.rejilla(P, U.reshape(-1, 2), np.ones((7 * 97, 4)) * [1, 1, 1, 0], "forja", lambda q, r=r, z=z: V((q.x, q.y, 0)) if math.hypot(q.x, q.y) > r + 0.003 else V((-q.x, -q.y, 0)))

def vela(p, x, y, z, h=0.09, r=0.030):
    """Vela de sebo a medio gastar, con el charco, los chorros y el pabilo quemado."""
    az = p.az; F = az.uniform(0, 90); cera = (0.80, 0.66, 0.40); e = [(r * 1.75, 0.0), (r * 1.7, 0.004), (r * 1.25, 0.008), (r * 1.03, 0.016), (r, h * 0.5), (r * 0.98, h * 0.93), (r * 0.90, h), (r * 0.70, h - 0.004), (r * 0.30, h - 0.008), (r * 0.02, h - 0.007)]; g = np.linspace(0, 2 * np.pi, 41)
    P = np.array([[(x + q * (1 + 0.05 * math.sin(a * 3 + F) * (k > 2) + (0.16 * math.sin(a * 5 + F) if k < 3 else 0)) * math.cos(a), y + q * (1 + 0.05 * math.sin(a * 3 + F) * (k > 2) + (0.16 * math.sin(a * 5 + F) if k < 3 else 0)) * math.sin(a), z + w + (0.005 * math.sin(a + F) if k > 4 else 0)) for a in g] for k, (q, w) in enumerate(e)]); T = np.ones((len(e), 41, 4)) * [*cera, 0]; T[-3:, :, :3] *= 0.8; p.rejilla(P, np.zeros((len(e) * 41, 2)), T.reshape(-1, 4), "fruto", lambda q: V((q.x - x, q.y - y, (q.z - z - h * 0.55) * (0.02 if q.z < z + h * 0.9 else 6))))
    for _ in range(6): a = az.uniform(0, 6.28); l = az.uniform(0.3, 0.95) * h; t = np.linspace(0, 1, 12); cano(p, np.stack([x + (r * 1.02) * np.cos(a) + 0 * t, y + r * 1.02 * np.sin(a) + 0 * t, z + h - 0.004 - l * t], 1), 0.0028 + 0.0026 * t ** 3, "fruto", cera, 10)
    cano(p, [(x, y, z + h - 0.010), (x, y, z + h + 0.004), (x + 0.002, y, z + h + 0.012), (x + 0.005, y + 0.001, z + h + 0.017)], [0.0016, 0.0016, 0.0014, 0.001], "carbon", (0.8, 0.8, 0.8), 8)

def jaula(p, x, z, g):
    """Farol de hierro sin vidrio: base, cuatro montantes, travesaños, puerta con pestillo, techo de chapa y vela."""
    az = p.az; q = math.sqrt(2) * g; h = g * 2.5; e = g / 0.15; esq = [(x + q * math.cos(i * math.pi / 2), q * math.sin(i * math.pi / 2)) for i in range(4)]; lado = 2 * g; F = az.uniform(0, 90)
    chapa(p, (x, 0, z - 0.012 * e), (lado * 1.16, lado * 1.16, 0.022 * e), math.pi / 4); chapa(p, (x, 0, z - 0.028 * e), (lado * 0.98, lado * 0.98, 0.014 * e), math.pi / 4)
    for i in range(4):
        (ax, ay), (bx, by) = esq[i], esq[(i + 1) % 4]; barra(p, [(ax, ay, z - 0.004), (ax, ay, z + h * 0.5), (ax, ay, z + h + 0.004)], 0.0085 * e); remache(p, (x + (ax - x) * 1.02, ay * 1.02, z + 0.002), 0.008 * e)
        for t in (0.07, 0.93): barra(p, [(ax, ay, z + h * t), ((ax + bx) / 2, (ay + by) / 2, z + h * t), (bx, by, z + h * t)], 0.0055 * e)
        c = lambda f, t: (ax + (bx - ax) * f, ay + (by - ay) * f, z + h * t)
        if i == 3:                                    # la puerta: marco propio, bisagras y pestillo
            sale = np.array([(ax + bx) / 2 - x, (ay + by) / 2, 0]); sale = sale / np.linalg.norm(sale) * 0.012 * e; d = lambda f, t: tuple(np.array(c(f, t)) + sale)
            for a, b in ((d(0.10, 0.12), d(0.10, 0.88)), (d(0.90, 0.12), d(0.90, 0.88)), (d(0.10, 0.12), d(0.90, 0.12)), (d(0.10, 0.88), d(0.90, 0.88)), (d(0.10, 0.5), d(0.90, 0.5))): barra(p, [a, tuple((np.array(a) + b) / 2), b], 0.0042 * e)
            for t in (0.25, 0.75): cano(p, [d(0.04, t - 0.035), d(0.04, t), d(0.04, t + 0.035)], [0.0075 * e] * 3, "forja", (1, 1, 1), 12)
            cano(p, [d(0.93, 0.5), tuple(np.array(d(0.93, 0.5)) + sale * 0.8), tuple(np.array(d(0.93, 0.5)) + sale * 1.6)], [0.004 * e, 0.004 * e, 0.0085 * e], "forja", (1.1, 1.1, 1.1), 12)
        else: barra(p, [c(0.5, 0.07), c(0.5, 0.5), c(0.5, 0.93)], 0.0038 * e); barra(p, [c(0, 0.5), c(0.5, 0.5), c(1, 0.5)], 0.0038 * e)
    # techo: chapa doblada en cuatro aguas, con vuelo, costuras y respiradero
    perfil = [(1.00, 0.004), (1.30, -0.012), (1.32, -0.006), (1.31, 0.004), (1.02, 0.075), (0.72, 0.205), (0.45, 0.360), (0.33, 0.44)]; N = 33; P, U = [], []
    for k, (m, w) in enumerate(perfil):
        f = []
        for j in range(4 * (N - 1) + 1): i, t = (j // (N - 1)) % 4, (j % (N - 1)) / (N - 1); a0, a1 = i * math.pi / 2, (i + 1) * math.pi / 2; u = np.array([math.cos(a0) * (1 - t) + math.cos(a1) * t, math.sin(a0) * (1 - t) + math.sin(a1) * t]) * q * m; hunde = 0.010 * e * math.sin(math.pi * t) * math.sin(math.pi * k / 7) * (0.6 + 0.8 * noise.noise(V((i * 3 + F, t * 3, k * 0.6)))); f.append((x + u[0], u[1], z + h + w * g * 1.9 - hunde * (k > 2)))
        P.append(f); U += [(((j % (N - 1)) / (N - 1) - 0.5 + (j == 4 * (N - 1))) * lado * m / 0.3 + 0.37 * (j // (N - 1)), math.hypot(w * 1.9 * g, (1.3 - m) * g) / 0.3) for j in range(len(f))]
    P, U = np.array(P), np.array(U).reshape(len(perfil), -1, 2)
    for i in range(4): u = U[:, i * (N - 1):(i + 1) * (N - 1) + 1].copy(); u[:, -1] = 2 * u[:, -2] - u[:, -3]; p.rejilla(P[:, i * (N - 1):(i + 1) * (N - 1) + 1], u.reshape(-1, 2), np.ones((len(perfil) * N, 4)) * [1.0, 0.97, 0.94, 0], "forja", lambda c: V((c.x - x, c.y, 0.3 * q)) if c.z > z + h - 0.004 else V((0, 0, -1)))
    P2 = np.array(P[3:]) - [0, 0, 0.004]; p.rejilla(P2, U[3:].reshape(-1, 2), np.ones((P2.shape[0] * P2.shape[1], 4)) * [0.4, 0.38, 0.36, 0], "forja", lambda c: V((x - c.x, -c.y, -0.3 * q)))
    zt = z + h + 0.44 * g * 1.9
    for i in range(4): c, s = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2); barra(p, [(x + q * m * c, q * m * s, z + h + w * g * 1.9 + 0.002) for m, w in perfil[3:]], 0.0040 * e)
    chapa(p, (x, 0, zt + 0.004), (lado * 0.52, lado * 0.52, 0.012 * e), math.pi / 4); r = 0.17 * lado
    for i in range(6): a = i * math.pi / 3; cano(p, [(x + r * math.cos(a), r * math.sin(a), zt), (x + r * math.cos(a), r * math.sin(a), zt + 0.02 * e), (x + r * math.cos(a), r * math.sin(a), zt + 0.04 * e)], [0.004 * e] * 3, "forja", (1, 1, 1), 8)
    p.bulto((x, 0, zt + 0.045 * e), (r * 2.9, r * 2.9, 0.028 * e), (0, 0, 0), "forja", (1, 1, 1), 0.8, 3.3); arriba = zt + 0.058 * e; argolla(p, (x, 0, arriba + 0.018 * e), (1, 0, 0), (0, 0, 1), 0.020 * e, 0.020 * e, 0.0042 * e)
    cano(p, [(x, 0, z - 0.002), (x, 0, z + 0.004), (x, 0, z + 0.010)], [0.052 * e + 0.012, 0.055 * e + 0.012, 0.058 * e + 0.012], "forja", (0.9, 0.85, 0.8), 32); vela(p, x, 0, z + 0.010, 0.085, 0.024 + 0.008 * (e - 0.66)); return arriba + 0.036 * e

def candil(p):
    poste(p, 1.06, 0.05); testa_palo(p, 1.06, 0.046); calce(p, 4, 0.115, 0.075, 0.115); amarre(p, 0.8, 0.050, 6, 0.007); jaula(p, 0, 1.11, 0.1); chapa(p, (0, 0, 1.066), (0.125, 0.125, 0.014), 0.0)
    for i in range(4): a = i * math.pi / 2; c, s = math.cos(a), math.sin(a); barra(p, [(0.0505 * c, 0.0505 * s, 0.93), (0.052 * c, 0.052 * s, 1.0), (0.056 * c, 0.056 * s, 1.052), (0.066 * c, 0.066 * s, 1.076)], 0.0055); remache(p, (0.0575 * c, 0.0575 * s, 0.97), 0.006)

def farol(p):
    p.viga((0, 0, -0.10), (0, 0, 3.04), 0.155); calce(p, 7, 0.20, 0.13, 0.20); p.viga((-0.22, 0, 2.86), (0.84, 0, 2.86), 0.10); p.viga((0.05, 0, 2.38), (0.35, 0, 2.83), 0.075, 0.08)
    for z in (2.72, 2.02): amarre(p, z, 0.103, 5, 0.010)
    for x, z in ((0, 2.86), (0.325, 2.80), (0.095, 2.45)):                   # clavijas de madera en las uniones
        cano(p, [(x, -0.095, z), (x, 0, z), (x, 0.095, z)], [0.013, 0.014, 0.012], "madera", (0.62, 0.45, 0.29), 12, (0.5, 2.0))
    arriba = jaula(p, 0.62, 2.16, 0.15); barra(p, [(0.62, 0.062, 2.80), (0.62, 0.064, 2.89), (0.62, 0.045, 2.922), (0.62, 0, 2.925), (0.62, -0.045, 2.922), (0.62, -0.064, 2.89), (0.62, -0.062, 2.80), (0.62, -0.035, 2.775), (0.62, 0, 2.768), (0.62, 0.035, 2.775), (0.62, 0.062, 2.80)], 0.0065); z0, z1 = 2.768, arriba - 0.012; n = max(2, round((z0 - z1) / 0.040)); l = (z0 - z1) / n      # abrazadera y cadena
    for i in range(n): argolla(p, (0.62, 0, z1 + l * (i + 0.5)), (1, 0, 0) if i % 2 else (0, 1, 0), (0, 0, 1), 0.011, l / 2 + 0.005, 0.0038)

def leno(p, a, b, r, quemado, alto_c):
    """Leño con corteza que se vuelve carbón. quemado(P): 0 sano, 1 carbón."""
    az = p.az; a, b = np.array(a, float), np.array(b, float); s = np.linspace(0, 1, 8); lat = unidad(np.cross(b - a, [0, 0, 1.0]) + 1e-6); C = a + (b - a) * s[:, None] + lat * (0.014 * np.sin(s * 3.6 + az.uniform(0, 6)))[:, None]; q0, q1 = quemado(a[None])[0], quemado(b[None])[0]; R = r * (1 + 0.05 * np.sin(s * 5 + az.uniform(0, 6))); C, R = suavizar(C, R, 0.007); t = np.linspace(0, 1, len(C)); punta = np.zeros_like(t)
    if q1 > 0.6: R = R * (1 - 0.45 * paso(0.55, 1, t)) * np.sqrt(np.clip((1 - t) / 0.035, 0.02, 1))
    n0 = len(p.trozos); fin = rama(p, C, R, (0.98, 0.78, 0.58), 90, 0.5, None, 0, 1.7); co, T, q, uv, _, nor = p.trozos.pop(); F = az.uniform(0, 90); Q = np.clip(quemado(co) + 0.22 * perlin(co * 11 + F) * 1.0, 0, 1); T = T.copy(); T[:, :3] *= (1 - 0.90 * paso(0.12, 0.5, Q))[:, None]; T[:, 3] = 0; malo = Q[q].mean(1) > 0.5; eje = np.repeat(C, 91, 0); d = unidad(co - eje); U = np.tile(np.linspace(0, 1, 91), len(C)) * 2 * np.pi * r / 0.4; W = np.repeat(t * np.linalg.norm(b - a) / 0.4, 91); H = tira(alto_c, W * 512, U * 512 + F); co = co + (d * (0.007 * (H - 0.7) * paso(0.4, 0.6, Q) * np.minimum(1, np.repeat(R, 91) / 0.03))[:, None]).astype(np.float32)
    for cual, mat in ((~malo, "corteza"), (malo, "carbon")):
        if not cual.any(): continue
        usa, nuevo = np.unique(q[cual], return_inverse=True); Tm = T[usa].copy()
        if mat == "carbon": z = np.clip(0.42 + 0.35 * perlin(co[usa] * 9) + 0.8 * np.clip(Q[usa] - 0.85, 0, 1) * 3, 0.22, 1.0); Tm[:, :3] = z[:, None]; uv2 = np.stack([U, W], 1)[q[cual]].reshape(-1, 2)
        else: uv2 = uv.reshape(-1, 4, 2)[cual].reshape(-1, 2)
        p.sumar(co[usa], Tm, nuevo.reshape(-1, 4), uv2, mat)
    if q0 < 0.6: corte(p, C[0], -unidad(b - a), co[:91], (0.80, 0.62, 0.42))

def hoguera(p):
    r, az = p.rnd, p.az; im = bpy.data.images.load(os.path.join(RAIZ, "texturas", "carbon_diff_1k.jpg")); w, h = im.size; q = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(q); alto_c = np.clip(q.reshape(h, w, 4)[::2, ::2, 0] / 0.22, 0, 1); bpy.data.images.remove(im); n0 = len(p.trozos)
    for i in range(12):                               # el cerco: piedras distintas, clavadas y tiznadas por dentro
        a = 2 * math.pi * i / 12 + r.uniform(-0.05, 0.05); d = r.uniform(0.84, 0.90); t = r.uniform(0.40, 0.50); roca(p, r, (d * math.cos(a), d * math.sin(a), 0.075), (r.uniform(0.30, 0.40), t * 1.02, r.uniform(0.27, 0.40)), (r.uniform(-0.15, 0.15), r.uniform(-0.15, 0.15), a), 7, TONOS[r.randrange(5)], -0.05, 0.1, 0.008, True, 64, True)
    for _ in range(26): a = r.uniform(0, 6.28); d = r.choice((r.uniform(0.60, 0.70), r.uniform(1.08, 1.22))); t = r.uniform(0.03, 0.10); roca(p, r, (d * math.cos(a), d * math.sin(a), t * 0.25), (t * 1.5, t * 1.1, t * 0.9), (r.uniform(-0.3, 0.3), 0, r.uniform(0, 6)), 5, TONOS[r.randrange(5)], 0, 0.1, 0.008)
    for k in range(n0, len(p.trozos)): co, T = p.trozos[k][:2]; rad = np.hypot(co[:, 0], co[:, 1]); z = perlin(co * 6 + 7); T[:, :3] *= (1 - 0.90 * paso(1.00, 0.80, rad + 0.09 * z))[:, None]; T[:, 3] *= paso(0.8, 1.05, rad)
    m = 150; x = np.linspace(-0.92, 0.92, m); X, Y = np.meshgrid(x, x, indexing="ij"); d = np.hypot(X, Y); P = np.stack([X, Y, 0 * X], 2); z = 0.075 * np.exp(-(d / 0.42) ** 2) + 0.014 * perlin(P * 6) + 0.007 * perlin(P * 19) + 0.0035 * perlin(P * 50); P[..., 2] = np.where(d < 0.88, np.maximum(z, 0.004), -0.02); k = np.clip(0.62 + 0.55 * perlin(P * 5 + 2) + 0.25 * perlin(P * 23), 0, 1) * paso(0.80, 0.45, d); T = np.array([0.075, 0.068, 0.062]) * (1 - k[..., None]) + np.array([0.52, 0.50, 0.47]) * k[..., None]; p.rejilla(P, (P[..., :2] / 1.0).reshape(-1, 2), np.concatenate([T, 0 * k[..., None]], 2).reshape(-1, 4), "cal", (0, 0, 1))      # ceniza
    alto = lambda x, y: 0.075 * math.exp(-(math.hypot(x, y) / 0.42) ** 2)
    for i in range(135):                              # carbones: los del centro siguen encendidos
        a = r.uniform(0, 6.28); d = 0.62 * r.random() ** 0.75; t = r.uniform(0.022, 0.065); x, y = d * math.cos(a), d * math.sin(a); k0 = len(p.trozos); roca(p, r, (x, y, alto(x, y) + t * 0.25), (t * 1.5, t, t * 0.85), (r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0, 6)), 6, (0.9, 0.9, 0.9), -9, 0.0, 0.007, False, 24)
        co, T, q, uv, _, nor = p.trozos[k0]; T = np.concatenate([np.full((len(co), 3), 0.95), np.zeros((len(co), 1))], 1).astype(np.float32); p.trozos[k0] = (co, T, q, (uv * 1.5 / 0.4).astype(np.float32), MATS.index("brasa" if d < 0.36 + 0.1 * r.random() else "carbon"), nor)
    for i in range(8):                                # leños apoyados en punta: arriba, donde da el fuego, son carbón
        a = 2 * math.pi * i / 8 + r.uniform(-0.14, 0.14); l = r.uniform(0.52, 0.64); e = r.uniform(0.05, 0.12); g = a + r.uniform(0.25, 0.6); leno(p, (l * math.cos(a), l * math.sin(a), 0.045), (-e * math.cos(g), -e * math.sin(g), r.uniform(0.60, 0.88)), r.uniform(0.048, 0.072), lambda c, z0=r.uniform(0.10, 0.30): paso(z0, z0 + 0.30, c[..., 2]), alto_c)
    for a, x, z in ((0.4, 0.27, 0.10), (1.9, -0.26, 0.095)): d = np.array([math.cos(a), math.sin(a), 0]) * 0.50; o = np.array([-math.sin(a) * x, math.cos(a) * x, z]); leno(p, o - d, o + d * 0.9, 0.070, lambda c: paso(0.50, 0.28, np.hypot(c[..., 0], c[..., 1])), alto_c)
    for _ in range(34): a = az.uniform(0, 6.28); d = az.uniform(1.04, 1.22); p.mata((d * math.cos(a), d * math.sin(a), 0), int(az.uniform(9, 20)), az.uniform(0.08, 0.22), az, 0.45)

PIEZAS = {"hoguera": (hoguera, 201), "antorcha": (antorcha, 202), "candil": (candil, 203), "farol": (farol, 204)}; NOMBRES = {"hoguera": "hoguera-detallada", "antorcha": "antorcha-detallada", "candil": "candil-detallado", "farol": "farol-detallado"}
VISTAS = {"hoguera": ((3.4, -4.2, 2.6), (0, 0, 0.25), 45, (1.35, -1.75, 1.35), (0, 0, 0.26), 32), "antorcha": ((2.8, -4.2, 1.9), (0, 0, 1.0), 45, (0.50, -0.95, 1.95), (0, 0, 1.70), 40), "candil": ((2.2, -3.2, 1.6), (0, 0, 0.7), 45, (0.45, -0.80, 1.42), (0, 0, 1.18), 38), "farol": ((3.4, -5.2, 2.2), (0.2, 0, 1.6), 45, (1.35, -1.35, 2.25), (0.45, 0, 2.48), 36)}
def crear(n): f, sem = PIEZAS[n]; p = CasaDetallada(random.Random(sem), NOMBRES[n]); p.marco = None; f(p); return p.terminar()
def noche():
    """Las cuatro encendidas, para ver el tamaño de cada luz. La llama es una muestra: en Unreal van partículas."""
    from efectos import llama
    r = random.Random(4)
    for n, x, tam, fuerza in (("hoguera", -2.3, 1.9, 700), ("antorcha", 0.0, 1.0, 200), ("candil", 1.35, 0.20, 35), ("farol", 2.5, 0.26, 90)):
        o = crear(n); o.location = (x, 0, 0); [o.data.materials.append(material(q)) for q in MATS]; lx, ly, lz = LLAMAS[n]; antes = set(bpy.data.objects); llama(0, 0, 0, r); z = lz - (0.10 if n == "antorcha" else 0.0) + (0.02 if tam < 0.5 else 0)
        for q in set(bpy.data.objects) - antes:
            if q.type == "MESH": q.location = (x + lx, ly, z); q.scale = (tam * (0.8 if tam < 0.5 else 1),) * 2 + (tam,)
            else: q.location = (x + lx, ly, z + 0.28 * tam + 0.03); q.data.energy = fuerza; q.data.shadow_soft_size = 0.05 * tam + 0.01
    vista_ = bpy.context.scene; render = bpy.ops.render.render; bpy.ops.mesh.primitive_plane_add(size=60); from comun import tierra; bpy.context.object.data.materials.append(tierra()); w = bpy.data.worlds.new("noche"); w.use_nodes = True; f = w.node_tree.nodes["Background"]; f.inputs[0].default_value = (0.10, 0.16, 0.34, 1); f.inputs[1].default_value = 0.22; vista_.world = w
    bpy.ops.object.camera_add(location=(0.4, -8.6, 2.0)); cam = bpy.context.object; cam.rotation_euler = (V((0.3, 0, 1.5)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 36; e = vista_; e.camera = cam; e.render.engine = "CYCLES"; e.cycles.device = "CPU"; e.cycles.samples = 64; e.cycles.use_denoising = True; e.render.resolution_x, e.render.resolution_y = 1200, 640; e.view_settings.view_transform = "AgX"; e.view_settings.look = "AgX - Medium High Contrast"; e.view_settings.exposure = 0.6; e.render.filepath = os.path.join(RAIZ, "vistas", "luces-detalladas-noche.png"); render(write_still=True); print("LISTO noche")

if __name__ == "__main__":
    modo, n = sys.argv[-2:] if sys.argv[-1] != "noche" else ("noche", ""); empezar(); B.ALTO = B._alto()
    if modo == "noche": noche()
    else: v = VISTAS[n]; entregar(crear(n), NOMBRES[n], modo, v[:3], v[3:], sombra=0.6)
