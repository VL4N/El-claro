"""Los demás muros del laberinto con calidad para Unreal, más el arco de la salida, los escombros y las marcas. Mismas medidas que los livianos.

Uso:  blender --background --python arte/blender/muros_detallados.py -- [vista|cerca|exportar] [gigante|cornisa|nicho|derrumbe|musgo|bajo|arco|monton|pesado|marca-clara|marca-borrosa]
Los sillares son los de muro_detallado.py. Lo tallado (greca, nicho, puerta, marcas) es un relieve fino con el material `cantera`.
Los escombros se dejan caer con la física de Blender: por eso apoyan unos en otros.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from losa_detallada import *
from plantas import tallo
from piedras import roca, TONOS

TINTES = ((0.96, 0.95, 0.84), (0.86, 0.90, 0.85), (0.97, 0.90, 0.72), (0.72, 0.76, 0.72), (0.94, 0.94, 0.86))      # tiran a gris verdoso: la foto de la piedra es algo rosada
ALMAGRE = (0.78, 0.23, 0.13); AZUL = (0.09, 0.22, 0.66)
TIPOS = {   # hiladas, alto, piezas por lado, musgo, lo que falta en las dos últimas hiladas, tono, cuánto se tuercen
    "gigante":  dict(N=5, alto=8.2, piezas=(2, 2, 3), musgo=0.03, falta=(0.0, 0.40), tono=(0.80, 1.0), tuerce=0.035, sem=31),
    "cornisa":  dict(N=9, alto=8.3, piezas=(3, 3, 4), musgo=0.0, falta=(0.0, 0.0), tono=(0.90, 1.04), tuerce=0.010, sem=32),
    "nicho":    dict(N=7, alto=7.8, piezas=(3, 3, 4), musgo=0.02, falta=(0.0, 0.3), tono=(0.82, 1.0), tuerce=0.012, sem=33),
    "derrumbe": dict(N=8, alto=8.0, piezas=(3, 3, 4), musgo=0.08, falta=(0.1, 0.3), tono=(0.76, 0.98), tuerce=0.030, sem=37),
    "musgo":    dict(N=7, alto=7.2, piezas=(3, 3, 4), musgo=0.42, falta=(0.15, 0.4), tono=(0.72, 0.92), tuerce=0.035, sem=35)}

# ---------- relieves ----------
VAR = 0      # 0 la primera versión; "nicho-2" pide la segunda, con otras piedras y otro desgaste

class Cara:
    """Ruidos de una superficie labrada. U, W: metros a lo ancho y a lo alto."""
    def __init__(self, U, W, sem):
        sem += 1000 * VAR; self.U, self.W, self.sem = U, W, sem; T = 1024; pintor.az = np.random.default_rng(sem); lee = lambda f: pintor.tira(nube(T, T, f, f), W / 3 * T, U / 3 * T); self.a = [None] + [lee(f) for f in (3, 9, 26, 75, 180, 6)]; self.filo = 0.0030 * self.a[3] + 0.0016 * self.a[4]
    def surco(self, q, w): return paso(w + 0.005, w - 0.005, np.abs(q) + self.filo)
    def tramo(self, x0, z0, x1, z1, w):
        """Surco recto entre dos puntos."""
        dx, dz = x1 - x0, z1 - z0; t = np.clip(((self.U - x0) * dx + (self.W - z0) * dz) / (dx * dx + dz * dz), 0, 1); return self.surco(np.maximum(np.abs(self.U - x0 - t * dx), np.abs(self.W - z0 - t * dz)), w)
    def greca(self, x, z, alto, largo, w=0.017):
        """Greca corrida. x: a lo largo; z: desde el borde de abajo."""
        n = max(1, round(largo / 0.31)); l = largo / n; u = np.mod(x + largo / 2, l) / l; v = z / alto; inc = np.zeros_like(x)
        for x0, y0, x1, y1 in ((0.05, 0, 0.05, 1), (0.05, 1, 0.76, 1), (0.76, 0.28, 0.76, 1), (0.34, 0.28, 0.76, 0.28), (0.34, 0.28, 0.34, 0.66), (0.05, 0, 1.05, 0)): t = np.clip(((u - x0) * (x1 - x0) + (v - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); inc = np.maximum(inc, self.surco(np.maximum(np.abs(u - x0 - t * (x1 - x0)) * l, np.abs(v - y0 - t * (y1 - y0)) * alto), w))
        return inc * (np.abs(x) < largo / 2)
    def anillos(self, cx, cz, R, sep, w, cuadrado=False):
        """Laberinto de anillos, cada uno con su puerta y un paso cerrado."""
        x, z = self.U - cx, self.W - cz; rr = np.maximum(np.abs(x), np.abs(z)) if cuadrado else np.hypot(x, z); g = np.arctan2(z, x); inc = np.zeros_like(x); n = int((R - sep * 0.8) / sep) + 1
        for i in range(n):
            e = R - i * sep; ab = (-1.571, 0.0, 3.1416, 1.571)[i % 4] if cuadrado else (-1.57, 0.6, 2.7, -0.6, 1.9)[i % 5]; dif = np.abs(np.angle(np.exp(1j * (g - ab)))); inc = np.maximum(inc, self.surco(rr - e, w) * paso(sep * 0.50, sep * 0.55, dif * e)); d2 = np.abs(np.angle(np.exp(1j * (g - ab - (0.785 if cuadrado else 1.0)))))
            if i < n - 1 and not cuadrado: inc = np.maximum(inc, self.surco(d2 * rr, w * 0.9) * (d2 < 1) * (rr < e) * (rr > e - sep))
        return np.maximum(inc, paso(w * 2.6, w * 2.6 - 0.008, rr + self.filo))
    def signos(self, r, z, ancho, w=0.013, alto=0.2):
        """Una fila de escritura inventada: palos con uno o dos travesaños."""
        n = int(ancho / 0.21); inc = np.zeros_like(self.U)
        for i in range(n):
            x = -ancho / 2 + ancho / n * (i + 0.5); f = r.randrange(6); h = alto / 2; L = [((-0.05, -h, -0.05, h), (-0.05, h, 0.05, h)), ((-0.05, -h, -0.05, h), (-0.05, 0, 0.055, 0), (0.055, 0, 0.055, -h)), ((0, -h, 0, h), (-0.055, h, 0, h), (0, -h * 0.25, 0.055, -h * 0.25), (0.055, -h * 0.25, 0.055, -h)), ((-0.05, h, 0.05, h), (0.05, h, 0.05, -h), (0.05, -h, -0.05, -h)), ((-0.05, -h, -0.05, h), (0.05, -h, 0.05, h), (-0.05, 0, 0.05, 0)), ((-0.055, -h, 0.055, -h), (0, -h, 0, h * 0.5), (-0.03, h, 0.03, h))][f]
            for x0, z0, x1, z1 in L: inc = np.maximum(inc, self.tramo(x + x0, z + z0, x + x1, z + z1, w))
        return inc

def labrar(s, base, inc, fondo, pigmento=ALMAGRE, gasto=0.0, color=0.72, musgo=0.0):
    """Desgaste y color de una superficie tallada: cortes a filo, saltaduras, poros, grietas, tierra y pigmento en lo hondo."""
    _, A1, A2, A3, A4, A5, A6 = s.a; az = np.random.default_rng(s.sem + 9); gasta = np.clip(0.92 - 0.22 * A1 - 0.10 * A2 - gasto * (1 + 0.8 * A6), 0.06 if gasto else 0.35, 1); alto = base - fondo * inc * gasta * (1 + 0.10 * A4)
    salta = paso(1.55 - gasto, 1.62 - gasto, A2 + 0.45 * A3 + 0.12 * A4); alto = alto - salta * (0.012 + 0.006 * np.abs(A3) + 0.002 * A5); poro = paso(1.35, 2.0, A5 + 0.35 * A4 + 0.3 * A6); alto = alto - 0.0045 * poro; grieta = np.zeros_like(alto); cu, cw = s.U.mean(), s.W.mean(); medio = min(np.ptp(s.U), np.ptp(s.W)) / 2
    for _ in range(2): a = az.uniform(0, 3.14); q = (s.U - cu) * math.sin(a) - (s.W - cw) * math.cos(a) + az.uniform(-0.8, 0.8) * medio + 0.055 * A6 + 0.020 * A2 + 0.006 * A3 + 0.002 * A4; w = az.uniform(0.003, 0.0045); grieta = np.maximum(grieta, paso(w * 1.8, w * 0.6, np.abs(q))); alto = alto + 0.003 * np.sign(q) * paso(0.4, 0.0, np.abs(q))
    alto = alto + 0.0012 * A3 + 0.0010 * A4 + 0.0006 * A5 - 0.018 * grieta; P = np.array([0.98, 0.95, 0.88]) * (1 + 0.07 * A2 + 0.05 * A3 + 0.04 * A5)[..., None]; pon = lambda P, c, k: P * (1 - k[..., None]) + np.array(c) * k[..., None]; hondo = np.clip(inc * gasta, 0, 1); chorro = paso(0.3, 1.5, pintor.tira(nube(1024, 1024, 40, 3), s.W / 3 * 1024, s.U / 3 * 1024) + 0.4 * A6)
    P = pon(P, (0.50, 0.47, 0.42), 0.55 * paso(0.2, 1.5, A6 + 0.4 * A3)); P = pon(P, (0.92, 0.70, 0.46), 0.35 * paso(0.6, 1.8, A1 - 0.5 * A2)); P = pon(P, (0.42, 0.38, 0.33), 0.45 * chorro); P = pon(P, (0.95, 0.90, 0.80), 0.6 * salta); P = pon(P, (0.46, 0.35, 0.24), 0.75 * hondo); P = pon(P, pigmento, color * hondo * paso(-0.9, 0.3, A6 * 0.7 - A2 * 0.5 + 0.35 * A4)); P = pon(P, (0.30, 0.24, 0.18), np.maximum(0.85 * grieta, 0.6 * poro))
    return alto, np.clip(P, 0.02, 1), np.clip(0.70 * paso(0.9, 1.8, A6 + 0.5 * A3 + 0.5 * hondo + musgo * 1.5), 0, 0.85)

def panel(p, s, datos, M, faldas="", prof=0.10):
    """Pone un relieve mirando a -y de M. faldas: lados (i, d, a, b) que se doblan hacia atrás para cerrar el canto."""
    alto, P, mus = datos; h = alto.copy()
    for q in faldas: h[{"i": np.s_[:, 0], "d": np.s_[:, -1], "a": np.s_[-1], "b": np.s_[0]}[q]] -= prof
    A, B = h.shape; i, j = np.meshgrid(np.arange(A - 1), np.arange(B - 1), indexing="ij"); k = (i * B + j).ravel(); q = np.stack([k, k + 1, k + B + 1, k + B], 1); du, dv = p.rm.random(), p.rm.random(); uv = np.stack([(s.U + h) / 1.5 + du, (s.W + h) / 1.5 + dv], 2).reshape(-1, 2); viejo = p.marco; p.marco = M; p.sumar(np.stack([s.U, -h, s.W], 2), np.concatenate([P, mus[..., None]], 2), q, uv[q.ravel()], "cantera"); p.marco = viejo

def malla(x0, x1, z0, z1, d): return np.meshgrid(np.linspace(x0, x1, round((x1 - x0) / d) + 1), np.linspace(z0, z1, round((z1 - z0) / d) + 1))
def gira(cara, y=0, z=0): return Matrix.Rotation(math.pi / 2 * cara, 4, "Z") @ Matrix.Translation((0, y, z))

def friso(p, largo, alto, y, z, caras, sem, d=0.009):
    """Banda con greca. caras: qué lados (0 a 3) la llevan."""
    for c in caras:
        U, W = malla(-largo / 2, largo / 2, 0, alto, d); s = Cara(U, W, sem + c); inc = s.greca(U, W - 0.075, alto - 0.15, largo - 0.3); n = round(largo / 1.5)
        for k in range(1, n): inc = np.maximum(inc, s.surco(U + largo / 2 - largo * k / n, 0.004) * 1.2)
        panel(p, s, labrar(s, np.zeros_like(U), inc, 0.022), gira(c, y, z), "ab", 0.16)

# ---------- piezas comunes ----------
def caja(p, c, t, tono=(0.42, 0.40, 0.38)):
    """Relleno de tierra detrás de las juntas."""
    h = np.array(t) / 2
    for e in range(3):
        a, b = (e + 1) % 3, (e + 2) % 3
        for sg in (-1, 1): P = np.zeros((4, 3)); P[:, e] = sg * h[e]; P[:, a] = h[a] * np.array([-1, 1, 1, -1]); P[:, b] = h[b] * np.array([-1, -1, 1, 1]); P = P[::sg]; uv = P[:, [a, b]] / 2; p.sumar(P + np.array(c), [(*tono, 0)] * 4, [[0, 1, 2, 3]], uv, "tierra")

def relleno(p, sem, fz, lim=2.75, d=0.028, tope=99):
    """Tierra y cascote que llena el muro por dentro: es lo que se ve donde falta piedra."""
    x = np.linspace(-lim, lim, round(2 * lim / d) + 1); X, Y = np.meshgrid(x, x); s = Cara(X, Y, sem); _, A1, A2, A3, A4, A5, A6 = s.a; Z = fz(X, Y) + 0.07 * A1 + 0.045 * A2 + 0.018 * A3 + 0.006 * A4 - 1.3 * paso(2.1, lim, np.maximum(np.abs(X), np.abs(Y))); Z = np.minimum(Z, tope + 0.012 * A3); n = len(x); i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"); k = (i * n + j).ravel(); q = np.stack([k, k + 1, k + n + 1, k + n], 1); P = np.stack([X, Y, Z], 2).reshape(-1, 3)
    T = np.concatenate([(0.85 + 0.08 * A2 + 0.04 * A4)[..., None] * np.array([1, 0.97, 0.93]), 0.8 * paso(0.4, 1.4, A6 + 0.4 * A3)[..., None]], 2); C = P[q]; nn = np.abs(np.cross(C[:, 2] - C[:, 0], C[:, 3] - C[:, 1])); eje = nn.argmax(1); fila = np.arange(len(q)); uv = np.stack([C[fila, :, (eje + 1) % 3], C[fila, :, (eje + 2) % 3]], 2) / 2      # cada cara toma la foto desde el lado al que mira: no se estira
    p.sumar(P, T, q, uv.reshape(-1, 2), "tierra"); return lambda a, b: float(Z[int(np.clip(round((b + lim) / (2 * lim) * (n - 1)), 0, n - 1)), int(np.clip(round((a + lim) / (2 * lim) * (n - 1)), 0, n - 1))])

def piedrita(p, r, v, t, musgo=0.0): roca(p, r, v, (t * 1.4, t * 1.05, t * 0.8), (r.uniform(-0.35, 0.35), r.uniform(-0.35, 0.35), r.uniform(0, 6)), 6, [q * r.uniform(0.82, 1.05) for q in r.choice(TONOS)], musgo, 0.2, 0.024, v[2] < 0.5)

def pie(p, r, y=3.0, cascote=46, matas=190, caras=(0, 1, 2, 3), ancho=2.9):
    """Cascote y hierba al pie, cortos para no invadir el pasillo."""
    for _ in range(cascote): t = r.uniform(0.05, 0.22); v = V((r.uniform(-ancho, ancho), -y - 0.05 - abs(r.gauss(0, 0.15)), t * 0.22)); v.rotate(Matrix.Rotation(math.pi / 2 * r.choice(caras), 3, "Z")); piedrita(p, r, v, t)
    for _ in range(matas): v = V((r.uniform(-ancho, ancho), -y - r.uniform(0, 0.12), 0)); v.rotate(Matrix.Rotation(math.pi / 2 * r.choice(caras), 3, "Z")); p.d.hierba(v, r.randrange(14, 32), r.uniform(0.14, 0.42))

def hiedra(p, sem, H, tallos=34):
    """Hiedra que trepa por las cuatro caras y cuelga del remate. Cada hoja es una malla de cinco puntas."""
    az = np.random.default_rng(sem + 1000 * VAR); e = np.linspace(0, 1, 6); s = np.linspace(-1, 1, 5); w = np.array([0.16, 0.50, 0.40, 0.44, 0.22, 0.01]); base = np.stack([w[:, None] * s, np.repeat(e[:, None], 5, 1) + 0.10 * (1 - np.abs(s)) * 0 - 0.10 * np.abs(s) ** 2 * (e[:, None] < 0.3), 0.10 * np.abs(s) ** 1.5 * np.ones((6, 1)) - 0.22 * e[:, None] ** 2], 2).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(5), np.arange(4), indexing="ij"); cq = np.stack([i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j], 2).reshape(-1, 4); uvb = np.stack([np.tile((s + 1) / 2, 6), np.repeat(e, 5)], 1); C, D, N, R, T = [], [], [], [], []
    for k in range(tallos):
        cara = k % 4; cuelga = k % 5 < 2; m = Matrix.Rotation(math.pi / 2 * cara, 3, "Z"); x = az.uniform(-2.7, 2.7); z = H if cuelga else 0; largo = az.uniform(1.0, 3.2) if cuelga else az.uniform(2.0, H * 0.9); n = int(largo / 0.07); a = -1.57 if cuelga else 1.57; pts = []
        for q in range(n):
            a += az.normal(0, 0.20) + 0.10 * ((-1.57 if cuelga else 1.57) - a); x = np.clip(x + math.cos(a) * 0.07, -2.92, 2.92); z = max(0.02, z + math.sin(a) * 0.07); pts.append(m @ V((x, -3.045 - 0.02 * math.sin(q * 0.5) - (0.06 * math.exp(-q / 6) if cuelga else 0), z)))
        tallo(p, pts, 0.011, 0.003, (0.17, 0.12, 0.07), 6)
        for q, c in enumerate(pts):
            for _ in range(az.integers(1, 4)): u = az.uniform(0, 6.28); C.append(c + m @ V((0.05 * math.cos(u), -az.uniform(0.015, 0.07), 0.05 * math.sin(u)))); D.append(m @ V((0.8 * math.cos(u), -0.15, math.sin(u) * 0.8 - 0.55)).normalized()); N.append(m @ V((az.normal(0, 0.35), -1, 0.45 + az.normal(0, 0.3))).normalized()); R.append(az.uniform(0.05, 0.115) * (1 - 0.45 * q / n)); T.append(az.uniform(0.6, 1.1) * np.array([0.30, 0.46, 0.14]) * (1, 1, 1) if az.random() > 0.05 else np.array([0.55, 0.36, 0.12]))
    C, D, N, R, T = (np.array([tuple(q) for q in a]) if a is not R else np.array(a) for a in (C, D, N, R, T)); N -= D * (N * D).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; L = np.cross(D, N); n = len(C); P = C[:, None] + R[:, None, None] * (L[:, None] * base[None, :, :1] + D[:, None] * base[None, :, 1:2] + N[:, None] * base[None, :, 2:]); tono = np.repeat(np.concatenate([T, np.zeros((n, 1))], 1), 30, 0); q = (cq[None] + np.arange(n)[:, None, None] * 30).reshape(-1, 4); uv = np.tile(uvb[cq.ravel()], (n, 1))
    for sg in (1, -1): h = q if sg > 0 else q[:, ::-1]; u2 = uv if sg > 0 else uv.reshape(-1, 4, 2)[:, ::-1].reshape(-1, 2); p.sumar((P + N[:, None] * 0.0006 * sg).reshape(-1, 3), tono * (1 if sg > 0 else 0.8), h, u2, "hoja")

def caer(cuerpos, fijos=(), malla_fija=None, cuadros=170):
    """Deja caer cajas con la física de Blender y devuelve dónde quedó cada una: (centro, giro)."""
    e = bpy.context.scene; obs = []
    def caja_fisica(c, t, g, tipo):
        h = [q / 2 for q in t]; m = bpy.data.meshes.new("c"); m.from_pydata([(x * h[0], y * h[1], z * h[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = bpy.data.objects.new("c", m); e.collection.objects.link(o); o.location = c; o.rotation_euler = g; return pon(o, tipo, "BOX")
    def pon(o, tipo, forma):
        bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.rigidbody.object_add(type=tipo); b = o.rigid_body; b.collision_shape = forma; b.friction = 0.95; b.restitution = 0; b.use_margin = True; b.collision_margin = 0.002; b.linear_damping = 0.15; b.angular_damping = 0.35; return o
    todos = [caja_fisica((0, 0, -0.5), (40, 40, 1), (0, 0, 0), "PASSIVE")] + [caja_fisica(*q, "PASSIVE") for q in fijos]
    if malla_fija: m = bpy.data.meshes.new("t"); m.from_pydata(*malla_fija); o = bpy.data.objects.new("t", m); e.collection.objects.link(o); todos.append(pon(o, "PASSIVE", "MESH"))
    for c, t, g in cuerpos: o = caja_fisica(c, t, g, "ACTIVE"); o.rigid_body.mass = 2000 * t[0] * t[1] * t[2]; obs.append(o)
    e.rigidbody_world.point_cache.frame_end = cuadros; e.rigidbody_world.substeps_per_frame = 20; e.rigidbody_world.solver_iterations = 30
    for f in range(1, cuadros + 1): e.frame_set(f)
    dep = bpy.context.evaluated_depsgraph_get(); sale = []
    for o in obs: m = o.evaluated_get(dep).matrix_world.copy(); sale.append((m.translation.copy(), tuple(m.to_euler("XYZ"))))
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs + todos: bpy.data.objects.remove(o)
    bpy.ops.rigidbody.world_remove(); e.frame_set(1); return sale

# ---------- muros ----------
def techo(x, y): return 3.6 + 6.2 * suave(0.6, 6.6, math.hypot(x - 3, y + 3))       # el derrumbe: hasta dónde queda muro

def muro_tipo(tipo):
    T = TIPOS[tipo]; r = random.Random(T["sem"] + 50 * VAR); p = CasaDetallada(r, "muro-detallado-" + tipo + (f"-{VAR + 1}" if VAR else "")); p.marco = None; N = T["N"]; altos = [r.uniform(0.85, 1.15) for _ in range(N)]; cae = tipo == "derrumbe"
    if tipo == "cornisa": altos[-2] = 0.6; altos[0] = 1.5
    altos = [a * T["alto"] / sum(altos) for a in altos]; base = [sum(altos[:k]) for k in range(N + 1)]; puestas = []; fijos = []
    for h, alto in enumerate(altos):
        remate = h >= N - 2 and tipo != "cornisa"; falta = T["falta"][h - N + 2] if h >= N - 2 else 0; sale = {0: 0.10, N - 2: 0.26}.get(h, 0) if tipo == "cornisa" else 0; z = base[h]; hilada = []
        for cara in range(4):
            pasa = (cara + h) % 2 == 0; hueco = tipo == "nicho" and 2 <= h <= 4; largo = (6.0 if pasa else 6.0 - 2 * G) + 2 * sale; g = math.pi / 2 * cara
            if hueco: m = (largo - 2.6) / 2; tramos = [(-largo / 2 + m / 2, m), (largo / 2 - m / 2, m)]
            else:
                n = r.choice(T["piezas"]) if pasa else 2; pesos = [r.uniform(0.75, 1.25) for _ in range(n)]; u = -largo / 2; tramos = []
                for q in pesos: l = largo * q / sum(pesos); tramos.append((u + l / 2, l)); u += l
            for i, (centro, l) in enumerate(tramos):
                v = V((centro, -3 + G / 2 - sale + (0 if sale else r.uniform(-0.04, 0.05)), z + alto / 2)); v.rotate(Matrix.Rotation(g, 3, "Z")); cima = techo(v.x, v.y) if cae else 99; tira_dado = r.random()
                huella = [(math.cos(g) * a - math.sin(g) * b, math.sin(g) * a + math.cos(g) * b) for a in (centro - l / 2 + 0.12, centro, centro + l / 2 - 0.12) for b in (-2.9, -1.97)]
                if v.z > cima or tira_dado < falta: continue
                if h and (cae or remate) and not (tipo == "nicho" and h == 5) and not all(any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in puestas[-1]) for x, y in huella): continue      # nada flota
                hilada.append((min(q[0] for q in huella) - 0.16, max(q[0] for q in huella) + 0.16, min(q[1] for q in huella) - 0.12, max(q[1] for q in huella) + 0.12))
                suelto = remate or v.z > cima - 2.6; ent = {(1, -1)}
                if suelto: ent |= {(0, -1), (0, 1), (1, 1), (2, 1)}
                if h == N - 3 or (tipo == "cornisa" and h in (0, N - 2, N - 1)): ent.add((2, 1))
                if sale: ent |= {(2, -1), (0, 1), (0, -1)}
                if pasa and i == 0 or hueco and i == 1: ent.add((0, -1))
                if pasa and i == len(tramos) - 1 or hueco and i == 0: ent.add((0, 1))
                k = r.uniform(*T["tono"]); tam = (l - 0.012, G, alto - 0.012); giro = (r.uniform(-0.4, 0.4) * T["tuerce"], r.uniform(-0.2, 0.2) * T["tuerce"], g + r.uniform(-0.4, 0.4) * T["tuerce"]); grande = tipo == "gigante"
                p.d.piedra(v, tam, giro, ent, () if suelto or sale else ((1, 1),), [min(1, q * k) for q in r.choice(TINTES)], (1 if tipo == "cornisa" else r.choice((4, 6, 8)) + 3 * (suelto or grande)), 0.12 if tipo == "cornisa" else 0.55 if grande else 0.35, T["musgo"] + r.choice((0, 0, 0, 0.1, 0.25)), 0.55 if tipo == "nicho" else 0.30); fijos.append((v, tam, giro))
                if grande and h < 4 and r.random() < 0.75:          # tetones que quedaron de cuando se izó la piedra
                    for q in (-0.28, 0.28): w = V((centro + l * q, -2.95, z + alto * 0.22)); w.rotate(Matrix.Rotation(g, 3, "Z")); p.d.piedra(w, (0.34, 0.26, 0.24), (0, 0, g), TODAS, (), [min(1, x * k) for x in TINTES[0]], 2, 0, 0)
        puestas.append(hilada)
    nucleo = base[N - 2] if tipo != "cornisa" else base[N] - 0.3
    for a, b, y in ((0, base[2], 2.88), (base[2], base[5], 2.48), (base[5], nucleo, 2.88)) if tipo == "nicho" else ((0, 3.0 if cae else nucleo - 0.25, 2.88),): caja(p, (0, 0, (a + b) / 2), (2 * y, 2 * y, b - a - 0.02))
    if cae:                                       # detrás de lo que sigue en pie, tierra en columnas que bajan con la rotura
        for x in np.arange(-2.4, 2.5, 0.8):
            for y in np.arange(-2.4, 2.5, 0.8): b = min(nucleo - 0.4, techo(x, y) - 1.5); caja(p, (x, y, (2.9 + b) / 2), (0.8, 0.8, max(0.1, b - 2.9)))
    if tipo == "cornisa":                         # arriba, cerrado con losas; debajo de la cornisa, dentículos y una greca
        lado = (6 - 2 * G) / 3
        for x in (-1, 0, 1):
            for y in (-1, 0, 1): p.d.piedra((x * lado, y * lado, base[N] - 0.30 + r.uniform(-0.02, 0.02)), (lado - 0.01, lado - 0.01, 0.5), (0, 0, 0), {(2, 1)}, ((2, -1),), r.choice(TINTES), 4, 0.3, 0.1)
        for c in range(4):                        # dentículos: una sola banda tallada, con algunos rotos
            U, W = malla(-3.12, 3.12, 0, 0.25, 0.009); s = Cara(U, W, 340 + c); paso_d = 6.24 / 21; n = np.floor((U + 3.12) / paso_d).astype(int); x = (np.mod(U + 3.12, paso_d) - paso_d / 2); az = np.random.default_rng(1000 * VAR + 341 + c); largo = np.where(az.random(22) < 0.16, az.uniform(0.25, 0.7, 22), 1.0)[n]; d = np.minimum(0.088 - np.abs(x), W - 0.035) + 1.3 * s.filo
            panel(p, s, labrar(s, 0.17 * paso(-0.005, 0.006, d) * np.where(largo < 1, np.clip(largo + 0.10 * s.a[2] + 0.05 * s.a[3], 0.1, 1), 1), np.zeros_like(U), 0.02), gira(c, -3.03, base[N - 2] - 0.245), "b", 0.12)
        friso(p, 6.12, 0.46, -3.06, base[N - 2] - 0.70, range(4), 320)
    else:
        fz = (lambda X, Y: np.minimum(nucleo - 0.12, np.vectorize(techo)(X, Y) - 0.55)) if cae else (lambda X, Y: np.full_like(X, nucleo - 0.10)); en = relleno(p, T["sem"], fz, 2.5 if tipo == "nicho" else 2.75)      # el nicho entra 40 cm: la tierra no puede asomar
        for _ in range(60 if cae else 34): x, y = r.uniform(-1.9, 1.9), r.uniform(-1.9, 1.9); t = r.uniform(0.12, 0.70) ** 1.2; piedrita(p, r, (x, y, en(x, y) + t * 0.16), t, T["musgo"] * 0.6)
        for _ in range(70): x, y = r.uniform(-2.0, 2.0), r.uniform(-2.0, 2.0); p.d.hierba((x, y, en(x, y) - 0.01), r.randrange(8, 20), r.uniform(0.1, 0.3))
        if cae:                                   # sillares caídos, frenados en la pendiente
            x = np.linspace(-2.9, 2.9, 40); tv = [(a, b, en(a, b)) for b in x for a in x]; tc = [(j * 40 + i, j * 40 + i + 1, (j + 1) * 40 + i + 1, (j + 1) * 40 + i) for j in range(39) for i in range(39)]; cu = [((r.uniform(0.2, 2.1), r.uniform(-2.1, -0.2), 6.5 + 1.1 * i), [q * r.uniform(0.75, 1.1) for q in (1.25, 0.95, 0.8)], (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), r.uniform(0, 3))) for i in range(9)]
            for (c, t, _), (v, giro) in zip(cu, caer(cu, fijos, (tv, [], tc))):
                if max(abs(v.x), abs(v.y)) < 2.75 and v.z > 2: roca(p, r, v, [q * 1.08 for q in t], giro, 5, r.choice(TONOS), 0.05, 0.65, 0.02, False)
    if tipo == "nicho":
        z0, z1 = base[2] - 0.02, base[5] + 0.02; A = z1 - z0
        for c in range(4):                        # marcos uno dentro de otro, laberinto cuadrado y dos filas de escritura
            U, W = malla(-1.36, 1.36, 0, A, 0.009); s = Cara(U, W, 330 + c); d = np.minimum(1.30 - np.abs(U), np.minimum(W, A - W)) - 0.004 - np.abs(s.filo); esc = lambda e: paso(e - 0.006, e + 0.006, d); b = 0.13 * esc(0.012) - 0.10 * esc(0.30) + 0.05 * esc(0.36) - 0.06 * esc(0.52); zc = A * 0.60; inc = np.zeros_like(U)
            for largo, x, z in ((2.0, U, W - 0.09), (2.0, U, A - W - 0.09), (A - 0.62, W - A / 2, 1.30 - U - 0.09), (A - 0.62, W - A / 2, 1.30 + U - 0.09)): inc = np.maximum(inc, s.greca(x, z, 0.14, largo, 0.013) * (d < 0.29) * (np.abs(x) < largo / 2))
            inc = np.maximum(inc, s.surco(d - 0.44, 0.010)); dentro = d > 0.55; R = 0.64; b = b + 0.045 * paso(R + 0.075, R + 0.065, np.maximum(np.abs(U), np.abs(W - zc)) + s.filo) * dentro; inc = np.maximum(inc, s.anillos(0, zc, R - 0.05, 0.125, 0.022, not VAR % 2) * (np.maximum(np.abs(U), np.abs(W - zc)) < R + 0.02)); rs = random.Random(5 + c + 50 * VAR)
            for f in range(2 if zc - R - 0.60 > 0.45 else 1): inc = np.maximum(inc, s.signos(rs, zc - R - 0.24 - 0.27 * f, 1.25) * dentro)
            panel(p, s, labrar(s, b, inc, 0.024), gira(c, -2.60, z0))
    if tipo == "musgo": hiedra(p, 350, base[N - 2] + 0.1)
    pie(p, r, 3.1 if tipo == "cornisa" else 3.0, 60 if cae else 40, 300 if tipo == "musgo" else 170)
    for _ in range(120 if tipo in ("musgo", "derrumbe") else 40): v = V((r.uniform(-2.8, 2.8), -2.93, r.choice(base[1:N - 2]))); v.rotate(Matrix.Rotation(math.pi / 2 * r.randrange(4), 3, "Z")); (techo(v.x, v.y) > v.z + 0.6 or not cae) and not (tipo == "nicho" and base[2] - 0.1 < v.z < base[5]) and p.d.hierba(v, r.randrange(6, 12), r.uniform(0.1, 0.22))
    return p.terminar(), ((12.5, -15.5, 11.0), (0, 0, 3.7), 50), {"nicho": ((-2.6, -7.2, 2.6), (0.3, -2.8, 3.6), 32), "cornisa": ((-4.4, -7.0, 5.0), (-0.6, -3, 6.9), 36), "derrumbe": ((6.6, -7.4, 7.0), (0.9, -0.9, 4.2), 36)}.get(tipo, ((-3.8, -7.0, 1.8), (0.3, -3, 2.3), 32))

def bajo():
    r = random.Random(4 + 50 * VAR); p = CasaDetallada(r, "muro-detallado-bajo"); p.marco = None
    for h in range(2):
        for cara in range(4):
            pasa = (cara + h) % 2 == 0; largo = 6.0 if pasa else 6.0 - 2 * G; n = 3 if pasa else 2; pesos = [r.uniform(0.75, 1.25) for _ in range(n)]; u = -largo / 2; g = math.pi / 2 * cara
            for i, q in enumerate(pesos):
                l = largo * q / sum(pesos); v = V((u + l / 2, -3 + G / 2 + r.uniform(0, 0.04), 0.9 * (h + 0.5))); u += l; v.rotate(Matrix.Rotation(g, 3, "Z")); ent = {(1, -1)} | ({(2, 1), (1, 1), (0, 1), (0, -1)} if h else set()) | ({(0, -1)} if pasa and i == 0 else set()) | ({(0, 1)} if pasa and i == n - 1 else set())
                p.d.piedra(v, (l - 0.012, G, 0.888), (0, 0, g), ent, () if h else ((1, 1),), [q * r.uniform(0.88, 1) for q in r.choice(TINTES)], 4, 0.3, r.choice((0, 0, 0.2)))
    caja(p, (0, 0, 0.75), (5.76, 5.76, 1.4)); relleno(p, 41, lambda X, Y: np.full_like(X, 2.45), tope=1.70); lado = (6 - 2 * G) / 3
    for x in (-1, 0, 1):
        for y in (-1, 0, 1): p.d.piedra((x * lado, y * lado, 1.47 + r.uniform(-0.03, 0.02)), (lado - 0.015, lado - 0.015, 0.6), (0, 0, 0), {(2, 1)}, ((2, -1),), [q * r.uniform(0.8, 0.95) for q in r.choice(TINTES)], 5, 0.4, 0.05)
    pie(p, r, 3.0, 36, 170); return p.terminar(), ((10, -12, 9), (0, 0, 0.6), 50), ((-3.6, -6.6, 2.7), (0.2, -2.4, 1.0), 34)

def arco():
    VANO, ARR, FONDO, GRUESO = 3.2, 3.9, 3.0, 0.95; RADIO, PILAR = VANO / 2, (6 - VANO) / 2; TOP = ARR + RADIO + GRUESO + 0.25; r = random.Random(7); p = CasaDetallada(r, "Arco"); p.marco = None
    def pon(c, t, musgo=-0.05, giro=(0, 0, 0), nada=((2, -1),), partido=4): p.d.piedra(c, t, giro, TODAS, nada, [q * r.uniform(0.88, 1.02) for q in r.choice(TINTES)], partido, 0.25, musgo)
    for lado in (-1, 1):
        x = lado * (RADIO + PILAR / 2); pon((x, 0, 0.3), (PILAR, FONDO + 0.5, 0.64), 0.15)
        for h in range(4):                        # hiladas de una o dos piezas, trabadas
            z = 0.6 + 0.75 * (h + 0.5)
            for y, f in (((0, FONDO),) if h % 2 else ((-FONDO / 4, FONDO / 2), (FONDO / 4, FONDO / 2))): pon((x, y, z), (PILAR - 0.1, f - 0.008, 0.742))
        for cara in (-1, 1):                      # pilastras talladas
            U, W = malla(-0.30, 0.30, 0, 2.98, 0.008); s = Cara(U, W, 700 + 10 * lado + cara); inc = np.maximum(s.surco(0.235 - np.abs(U), 0.009), s.greca(W - 1.49, U + 0.15, 0.30, 2.6, 0.020)); panel(p, s, labrar(s, np.zeros_like(U), inc, 0.024), Matrix.Translation((x, 0, 0)) @ gira(0 if cara < 0 else 2, -(FONDO / 2 + 0.24), 0.62), "idab", 0.28)
        pon((x, 0, 3.75), (PILAR + 0.02, FONDO + 0.45, 0.34), 0, partido=3)
    n = 9; medio = RADIO + GRUESO / 2
    for i in range(n):                            # dovelas: sillares rectos doblados alrededor del vano
        clave = i == n // 2; cen, g = math.pi * (i + 0.5) / n, GRUESO + (0.3 if clave else 0); k0 = len(p.d.co); pon((0, 0, 6), (math.pi * medio / n - 0.012, FONDO + (0.5 if clave else 0.22), g), -0.12, nada=())
        for k in range(k0, len(p.d.co)): x, y, z = p.d.co[k]; R, a = RADIO + g / 2 + z - 6, cen + x / medio; p.d.co[k] = (-R * math.cos(a), y, ARR + R * math.sin(a))
    for cara in (0, 2):                           # medallón de la clave
        e, a = np.meshgrid(np.linspace(0, 0.36, 48), np.linspace(0, 2 * math.pi, 181), indexing="ij"); U, W = e * np.cos(a), e * np.sin(a); s = Cara(U, W, 740 + cara); inc = np.maximum(s.anillos(0, 0, 0.25, 0.085, 0.016), s.surco(e - 0.32, 0.008)); b = 0.05 * paso(0.355, 0.345, e); da = labrar(s, b, inc, 0.018); da = [np.concatenate([q[:, :-1], q[:, :1]], 1) for q in da]; medallon(p, s, da, gira(cara, -(FONDO / 2 + 0.25), ARR + RADIO + 0.62))
    pasos, fuera = 14, RADIO + GRUESO - 0.15
    for i in range(pasos): x0, x1 = -2.88 + 5.76 * i / pasos, -2.88 + 5.76 * (i + 1) / pasos; c = 0 if x0 * x1 < 0 else min(abs(x0), abs(x1)); z = ARR + (math.sqrt(fuera ** 2 - c ** 2) if c < fuera else 0); caja(p, ((x0 + x1) / 2, 0, (z + TOP) / 2), (x1 - x0, FONDO - 0.24, TOP - z))
    dz = (TOP - ARR) / 4
    for h in range(4):
        z0 = ARR + h * dz; x0 = max(0.25, math.sqrt(max(0, (RADIO + GRUESO) ** 2 - (z0 + dz * 0.85 - ARR) ** 2)) - 0.1)
        for lado in (-1, 1):
            largo = 2.95 - x0; m = 2 if largo > 1.7 else 1
            for k in range(m): l = largo / m; pon((lado * (x0 + l * (k + 0.5)), 0, z0 + dz / 2), (l - 0.01, FONDO, dz - 0.01), 0.1 if r.random() < 0.3 else -0.05, nada=())
    for i in range(4): pon((-2.3 + i * 1.535, 0, TOP + 0.21), (1.525, FONDO + 0.5, 0.44), 0.05, partido=2)
    friso(p, 6.12, 0.40, -(FONDO + 0.5) / 2 - 0.04, TOP + 0.01, (0, 2), 760)
    for x, l, m in ((-2.35, 1.2, 0), (-0.95, 1.5, 0.35), (2.2, 1.35, 0.1)): pon((x, r.uniform(-0.1, 0.1), TOP + 0.80), (l, FONDO - 0.6, 0.78), m, (0, 0, r.uniform(-0.06, 0.06)), (), 9)
    for _ in range(26): t = r.uniform(0.08, 0.35); piedrita(p, r, (r.uniform(-0.2, 2.7), r.uniform(-1.1, 1.1), TOP + 0.43 + t * 0.2), t, 0.1)
    for _ in range(60): p.d.hierba((r.uniform(-2.9, 2.9), r.uniform(-1.4, 1.4), TOP + 0.42), r.randrange(6, 16), r.uniform(0.1, 0.25))
    pon((0, 0, -0.02), (VANO + 0.2, FONDO + 0.5, 0.18), 0, partido=2)
    for lado in (-1, 1):
        for _ in range(16): t = r.uniform(0.05, 0.18); piedrita(p, r, (lado * r.uniform(1.75, 2.95), r.choice((-1, 1)) * r.uniform(1.8, 2.05), t * 0.2), t)
        for _ in range(60): p.d.hierba((lado * r.uniform(1.65, 2.95), r.choice((-1, 1)) * r.uniform(1.76, 1.9), 0), r.randrange(12, 28), r.uniform(0.12, 0.38))
    A = p.terminar(); q = CasaDetallada(random.Random(8), "Puerta"); q.marco = None; R = RADIO + 0.12; u, t = np.meshgrid(np.linspace(-1, 1, 311), np.linspace(0, 1, 501)); U = u * R; TOPE = ARR + np.sqrt(np.clip(R * R - U * U, 0, None)); W = t * TOPE
    for cara in (0, 2):                           # la puerta: una losa con el laberinto de la ciudad
        s = Cara(U, W, 780 + cara); cz = 3.15; rr = np.hypot(U, W - cz); d = np.minimum(R - 0.12 - np.abs(U), np.where(W > ARR, R - 0.12 - np.hypot(U, W - ARR), 9)); b = 0.05 * paso(0.24, 0.225, d + s.filo) + 0.045 * paso(1.235, 1.22, rr + s.filo); inc = np.maximum(s.anillos(0, cz, 1.12, 0.165, 0.034), s.surco(d - 0.12, 0.012)); inc = np.maximum(inc, s.greca(U, W - 0.36, 0.34, 2.4, 0.022)); rs = random.Random(9 + cara)
        for z in (0.98, 1.34): inc = np.maximum(inc, s.signos(rs, z, 2.3, 0.016, 0.24))
        panel(q, s, labrar(s, b, inc, 0.036), gira(cara, -0.25, 0))
    x = np.linspace(-1, 1, 311) * R; z = ARR + np.sqrt(np.clip(R * R - x * x, 0, None)); P = np.stack([np.stack([x, np.full_like(x, y), z], 1) for y in (-0.25, 0.25)]); q.rejilla(P, np.stack([np.tile(x, 2), np.repeat([0, 0.5], 311)], 1) / 1.5, [(0.7, 0.66, 0.6, 0.2)] * 622, "cantera", (0, 0, 1))
    return [A, q.terminar()], ((8.5, -11.5, 5.5), (0, 0, 3.7), 50), ((-1.6, -6.2, 1.8), (0.1, 0, 3.4), 27)

def medallon(p, s, datos, M):
    alto, P, mus = datos; viejo = p.marco; p.marco = M; du = p.rm.random(); X = np.stack([s.U, -alto, s.W], 2); p.rejilla(np.array(X), np.stack([(s.U + alto) / 1.5 + du, (s.W + alto) / 1.5], 2).reshape(-1, 2), np.concatenate([P, mus[..., None]], 2).reshape(-1, 4), "cantera", (0, -1, 0)); p.marco = viejo

def monticulo(p, sem, R, alto):
    """Polvo y tierra debajo de los escombros."""
    e, a = np.meshgrid(np.linspace(0, 1, 70), np.linspace(0, 2 * np.pi, 181), indexing="ij"); az = np.random.default_rng(sem); borde = R * (1 + 0.10 * np.sin(a * 3 + az.uniform(0, 6)) + 0.07 * np.sin(a * 5 + az.uniform(0, 6)) + 0.03 * np.sin(a * 11)); X, Y = e * borde * np.cos(a), e * borde * np.sin(a); s = Cara(X, Y, sem); Z = alto * (1 - e ** 2) ** 2 + (0.03 * s.a[2] + 0.012 * s.a[3] + 0.004 * s.a[4]) * (1 - e ** 4) - 0.012 * e ** 6; Z[:, -1] = Z[:, 0]; P = np.stack([X, Y, Z], 2)
    p.rejilla(P, (P[..., :2] / 2).reshape(-1, 2), np.concatenate([np.ones((70, 181, 3)) * (0.88 + 0.06 * s.a[2])[..., None], 0.6 * paso(0.8, 1.7, s.a[6])[..., None]], 2).reshape(-1, 4), "tierra", (0, 0, 1))

def escombros(cual):
    r = random.Random({"monton": 6, "pesado": 2}[cual] + 50 * VAR); p = CasaDetallada(r, "escombros-detallados-" + cual); p.marco = None
    if cual == "monton":
        cu = [((r.gauss(0, 0.42), r.gauss(0, 0.42), 0.6 + 0.42 * i), [t * r.uniform(0.9, 1.45), t * r.uniform(0.7, 1), t * r.uniform(0.55, 0.85)], (r.uniform(-0.7, 0.7), r.uniform(-0.7, 0.7), r.uniform(0, 3))) for i, t in enumerate(sorted([r.uniform(0.28, 0.80) for _ in range(44)], reverse=True))]; monticulo(p, 60, 2.1, 0.16)
    else:
        cu = [((-1.15, 0.1, 0.44), (1.1, 1.8, 0.86), (0, 0, 0.12)), ((0.35, 0, 1.75), (3.9, 2.1, 1.6), (0, 0.32, 0.1)), ((1.2, -1.75, 0.4), (1.1, 0.8, 0.6), (0.1, 0.05, 0.6))] + [((r.choice((-1, 1)) * r.uniform(1.3, 2.1), r.choice((-1, 1)) * r.uniform(1.3, 1.9), 0.5), [t * r.uniform(1, 1.4), t, t * 0.7], (r.uniform(-0.5, 0.5), 0.2, r.uniform(0, 3))) for t in [r.uniform(0.25, 0.5) for _ in range(8)]]; monticulo(p, 61, 2.5, 0.10)
    if cual == "monton":                          # primero caen dentro de un corral; después se quita y el montón se acomoda solo
        corral = [((1.75 * math.cos(a), 1.75 * math.sin(a), 10), (0.2, 1.6, 22), (0, 0, a)) for a in np.arange(8) * math.pi / 4]; cu = [(tuple(v), t, g) for (c, t, _), (v, g) in zip(cu, caer(cu, corral, cuadros=230))]
    for (c, t, _), (v, g) in zip(cu, caer(cu)):
        if math.hypot(v.x, v.y) < 2.8: roca(p, r, v, [q * 1.09 for q in t], g, r.choice((3, 4, 6)) if max(t) < 2 else 7, [q * r.uniform(0.82, 1.05) for q in r.choice(TONOS)], r.choice((-0.25, -0.1, 0, 0.15)), 0.7, 0.02 if max(t) < 2 else 0.03)
    for _ in range(110): t = 0.03 + r.expovariate(16); t = min(t, 0.25); a = r.uniform(0, 6.28); R = abs(r.gauss(1.5, 0.6)); R = min(R, 2.7); piedrita(p, r, (R * math.cos(a), R * math.sin(a), t * 0.15 + 0.10 * max(0, 1 - (R / 2.1) ** 2)), t)
    for _ in range(50): a = r.uniform(0, 6.28); R = r.uniform(1.2, 2.5); p.d.hierba((R * math.cos(a), R * math.sin(a), 0.0), r.randrange(8, 20), r.uniform(0.1, 0.3))
    return p.terminar(), ((5.5, -8.5, 5.0), (0, 0, 0.6), 50), ((-2.2, -4.2, 1.7), (0, 0, 0.55), 34)

def marca(cual):
    ANCHO, GROSOR, ALTO = 1.4, 0.45, 2.5; borrosa = cual == "borrosa"; r = random.Random(12 if borrosa else 11); p = CasaDetallada(r, "marca-detallada-" + cual); p.marco = None; pie_ = 0.10 if borrosa else 0.52
    p.bloque((0, 0, 0.14), (2.2, 1.4, 0.34), foto="musgo", tono=0.85, ocultas={(2, -1)})
    if borrosa: p.marco = Matrix.Rotation(math.radians(8), 4, "Y") @ Matrix.Rotation(math.radians(-8), 4, "X")
    else: p.bloque((0, 0, 0.42), (1.8, 0.95, 0.26), tono=0.82, ocultas={(2, -1)})
    U, W = malla(-ANCHO / 2, ANCHO / 2, 0, ALTO, 0.006); s = Cara(U, W, 800 + borrosa); cz = ALTO - 0.72; d = np.minimum(ANCHO / 2 - np.abs(U), np.minimum(W, ALTO - W)) + s.filo; b = 0.035 * paso(0.095, 0.085, d) - 0.10 * paso(0.012, 0.0, d); inc = s.anillos(0, cz, 0.44, 0.13, 0.024, True); rs = random.Random(3)
    for f in range(3): inc = np.maximum(inc, s.signos(rs, 1.08 - f * 0.33, 1.08, 0.017, 0.22))
    if borrosa: rota = paso(0.10, 0.0, 0.62 - U * 0.9 - (W - ALTO + 0.45) * 0.9 + 0.06 * s.a[2] + 0.02 * s.a[3]); b = b - 0.08 * rota; inc = inc * (1 - rota)
    al, P, mu = labrar(s, b, inc, 0.026, AZUL, 0.50 if borrosa else 0.0, 0.92 if borrosa else 0.95, 0.5 if borrosa else 0.0); panel(p, s, (al, P, mu), p.M() @ Matrix.Translation((0, -GROSOR / 2 - 0.03, pie_)), "idab", 0.12)
    m = p.M(); e = m.to_euler("XYZ"); p.d.piedra(m @ V((0, 0.02, pie_ + ALTO / 2)), (ANCHO - 0.01, GROSOR, ALTO), tuple(e), TODAS, ((2, -1),), (0.95, 0.92, 0.85), 9 if borrosa else 4, 0.4, 0.25 if borrosa else -0.05)
    if not borrosa: p.bloque((0, 0, pie_ + ALTO + 0.13), (ANCHO * 0.78, GROSOR * 1.05, 0.28), tono=0.85, ocultas={(2, -1)})
    p.marco = None
    for _ in range(26): t = r.uniform(0.04, 0.17); a = r.uniform(0, 6.28); piedrita(p, r, (1.25 * math.cos(a), 0.85 * math.sin(a), t * 0.2), t, 0.1)
    for _ in range(46): a = r.uniform(0, 6.28); p.d.hierba((1.15 * math.cos(a), 0.76 * math.sin(a), 0), r.randrange(12, 26), r.uniform(0.12, 0.34))
    return p.terminar(), ((3.4, -5.6, 2.6), (0, 0, 1.4), 50), ((-0.9, -2.9, 1.75), (0, 0, 1.75), 32)

if __name__ == "__main__":
    modo, pedido = sys.argv[-2:]; n, _, num = pedido.rpartition("-"); n, VAR = (n, int(num) - 1) if n and num.isdigit() else (pedido, 0); empezar()
    if n in ("1", "2", "3"): p = CasaDetallada(random.Random(0), "muro-detallado-" + n); p.marco = None; muro(int(n), p.d); entregar(p.terminar(), "muro-detallado-" + n, modo, ((12.5, -15.5, 8), (0, 0, 3.9), 50), ((-3.6, -6.4, 1.7), (0.4, -3, 1.75), 32)); sys.exit()      # los de sillares, con la hierba nueva
    o, lejos, cerca = {"bajo": bajo, "arco": arco}[n]() if n in ("bajo", "arco") else escombros(n) if n in ("monton", "pesado") else marca(n[6:]) if n.startswith("marca") else muro_tipo(n)
    nombre = "arco-detallado" if n == "arco" else "escombros-detallados-" + n if n in ("monton", "pesado") else "marca-detallada-" + n[6:] if n.startswith("marca") else "muro-detallado-" + n
    entregar(o, nombre + (f"-{VAR + 1}" if VAR else ""), modo, lejos, cerca)
