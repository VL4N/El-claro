"""Los corredores con calidad para Unreal: cuerpo de anatomía real, ropa con caída calculada, cuero cosido y equipo.

Uso:  blender --background --python arte/blender/corredores_detallados.py -- [vista|cerca|exportar|<movimiento>] [rapido]
Con @medio o @lejos se pide otra versión: `-- vista@lejos rapido`. Ver aligerar.py.
Mismo esqueleto, mismos nombres de hueso y mismos movimientos que corredores.py, más los huesos de los dedos.
La tela y el cuero toman los pesos de la piel que tienen debajo: se mueven juntos. Los materiales `prenda`, `piel` y `pelo` se tiñen por corredor.
"""
import hashlib, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cuerpo_detallado import *
import aligerar
from corredores import MOVIMIENTOS, poner, peso, lineal
from mathutils.bvhtree import BVHTree

CURTIDO, CURTIDO2, HILO = (0.30, 0.155, 0.075), (0.17, 0.088, 0.046), (0.62, 0.52, 0.36)
ANTEBRAZO = ("lowerarm", "hand", *DEDOS); BRAZOS = ("upperarm", *ANTEBRAZO)
def arbol(P, F): return BVHTree.FromPolygons([tuple(q) for q in P], F.tolist())
def rayo(a, o, d, lejos=0.5):
    q = a.ray_cast(Vector(o), Vector(d), lejos); return q[3] if q[0] is not None else np.nan
def rellena(x):
    """Completa huecos (nan) en vueltas cerradas."""
    n = len(x); ok = ~np.isnan(x); i = np.arange(n); return x if ok.all() else np.interp(i, np.concatenate([i[ok] - n, i[ok], i[ok] + n]), np.tile(x[ok], 3))
def ondas(P, *f):
    """Suma de ruidos: (frecuencia, fuerza)."""
    s = P.shape[:-1]; Q = P.reshape(-1, 3); return sum(perlin(Q * np_(a) + i * 13.7) * b for i, (a, b) in enumerate(f)).reshape(s)

def cae(V_, F, fijos, choca, cuadros=40, crece=0.0, rigidez=0.25, propio=False, hacia=None, masa=0.25, gravedad=1.0, friccion=12, sep=0.004, quality=6):
    """Física de tela sobre el cuerpo. crece: cuánta tela sobra (0.08 = 8 %), que es lo que hace los pliegues. hacia: adónde se llevan los puntos fijos mientras cae. choca: lista de (puntos, caras)."""
    clave = hashlib.md5(b"".join([np.round(V_, 5).tobytes(), np.asarray(F).tobytes(), np.asarray(sorted(fijos)).tobytes(), repr((cuadros, crece, rigidez, propio, masa, gravedad, friccion, sep, quality)).encode()] + ([np.round(hacia, 5).tobytes()] if hacia is not None else []) + [np.round(q, 5).tobytes() for q, _ in choca])).hexdigest()[:14]; ruta = os.path.join(tempfile.gettempdir(), f"claro-tela-{clave}.npy")
    if os.path.exists(ruta): return np.load(ruta)
    import time; t0 = time.time(); e = bpy.context.scene; m = bpy.data.meshes.new("tela"); m.from_pydata(V_.tolist(), [], np.asarray(F).tolist()); o = bpy.data.objects.new("tela", m); e.collection.objects.link(o); extra = [o]; g = o.vertex_groups.new(name="fija"); g.add([int(i) for i in fijos] or [0], 1.0 if len(fijos) else 0.0, "REPLACE"); e.frame_set(1)
    if hacia is not None:
        o.shape_key_add(name="base"); k = o.shape_key_add(name="lleva"); k.data.foreach_set("co", hacia.astype(np.float32).ravel()); k.value = 0; k.keyframe_insert("value", frame=1); k.value = 1; k.keyframe_insert("value", frame=int(cuadros * 0.6))
    for P, C in choca:
        q = bpy.data.meshes.new("cuerpo"); q.from_pydata(P.tolist(), [], C.tolist()); k = bpy.data.objects.new("cuerpo", q); e.collection.objects.link(k); k.modifiers.new("choca", "COLLISION"); k.collision.thickness_outer = sep; k.collision.cloth_friction = friccion; extra.append(k)
    s = o.modifiers.new("tela", "CLOTH"); c = s.settings; c.quality = quality; c.mass = masa; c.air_damping = 2; c.tension_stiffness = c.compression_stiffness = 22; c.shear_stiffness = 6; c.bending_stiffness = rigidez; c.shrink_min = -crece; c.effector_weights.gravity = gravedad; s.collision_settings.distance_min = sep; s.collision_settings.collision_quality = 3; s.point_cache.frame_start, s.point_cache.frame_end = 1, cuadros
    if propio: s.collision_settings.use_self_collision = True; s.collision_settings.self_distance_min = propio
    if len(fijos): c.vertex_group_mass = "fija"
    for f in range(1, cuadros + 1): e.frame_set(f)
    R = np.empty(len(V_) * 3, np.float32); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get("co", R); R = R.reshape(-1, 3).astype(float)
    for k in extra: bpy.data.objects.remove(k)
    e.frame_set(1); np.save(f"{ruta}.{os.getpid()}.npy", R); os.replace(f"{ruta}.{os.getpid()}.npy", ruta); print("LISTO tela de", len(V_), "puntos en", round(time.time() - t0), "s", flush=True); return R
def caras_tubo(a, b): i, j = np.meshgrid(np.arange(a - 1), np.arange(b), indexing="ij"); i, j = i.ravel(), j.ravel(); k = (j + 1) % b; return np.stack([i * b + j, i * b + k, (i + 1) * b + k, (i + 1) * b + j], 1)
def cierra(P): return np.concatenate([P, P[:, :1]], 1)
def alisar(P, F, veces, fuerza=0.5, fijo=None):
    E = np.unique(np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0); n = np.bincount(E.ravel(), minlength=len(P))[:, None]; P = P.copy()
    for _ in range(veces):
        S = np.stack([np.bincount(E[:, 0], P[E[:, 1], i], len(P)) + np.bincount(E[:, 1], P[E[:, 0], i], len(P)) for i in range(P.shape[1])], 1) / np.maximum(n, 1); Q = P + (S - P) * fuerza
        if fijo is not None: Q[fijo] = P[fijo]
        P = Q
    return P
def bordes(F):
    """Vueltas abiertas de una malla: listas de puntos en orden."""
    E = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); k = np.sort(E, 1); u, inv, c = np.unique(k, axis=0, return_inverse=True, return_counts=True); sig = {int(a): int(b) for a, b in E[c[inv.ravel()] == 1]}; R = []
    while sig:
        a, b = sig.popitem(); L = [a]
        while b != a and b in sig: L.append(b); b = sig.pop(b)
        R.append(np.array(L))
    return sorted(R, key=len, reverse=True)

def puntadas(p, C, N, paso_=0.0062, r=0.00042, tono=HILO, corre=0.0, sale=0.0004):
    """Costura a lo largo de la línea C. corre: cuánto se aparta de la línea, hacia el costado."""
    C, N = np_(C), np_(N); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); n = int(s[-1] / paso_)
    if n < 2: return
    a = (np.arange(n) + 0.2) * paso_; b = a + paso_ * 0.62; D = np.gradient(C, axis=0); L = np.cross(D, N); L /= np.linalg.norm(L, axis=1, keepdims=True) + 1e-12; Q = C + L * corre + N * sale; en = lambda x: np.stack([np.interp(x, s, Q[:, i]) for i in range(3)], 1); nn = np.stack([np.interp((a + b) / 2, s, N[:, i]) for i in range(3)], 1); A, B_ = en(a), en(b); M_ = (A + B_) / 2 + nn * r * 1.2; hebra(p, A, M_, r, np_(tono)); hebra(p, M_, B_, r, np_(tono))

def relieve(P, vueltas=10):
    """Cuánto sobresale cada punto de una rejilla respecto de sus vecinos: 1 en lo alto del pliegue, -1 en lo hondo."""
    S = P.copy()
    for _ in range(vueltas): S[1:-1] = (S[:-2] + 2 * S[1:-1] + S[2:]) / 4; S[:, 1:-1] = (S[:, :-2] + 2 * S[:, 1:-1] + S[:, 2:]) / 4
    return P - S

def tejido(p, P, mat, color, metros=0.13, tubo=True, fino=2, dobla=(False, True), grueso=0.0011, sucio=None, revés=False, hilo=None, ancho_dobla=0.018):
    """Tela con dobladillo cosido. revés: además hace el forro; casi nunca conviene, porque al bajar triángulos asoma por la tela de afuera, y los materiales ya se ven de los dos lados. P en filas de arriba abajo. color: multiplicador del tono. sucio(P): cuánto barro, de 0 a 1."""
    P = afina(P, fino); T_ = P.transpose(1, 0, 2)
    if tubo: k = 3; T_ = np.concatenate([T_[-k - 1:-1], T_, T_[1:k + 1]]); T_ = afina(T_, fino)[k * fino:-k * fino]
    else: T_ = afina(T_, fino)
    P = T_.transpose(1, 0, 2); A, B_ = P.shape[:2]; da, db = np.gradient(P, axis=0), np.gradient(P, axis=1)
    if tubo: db[:, 0] = db[:, -1] = (P[:, 1] - P[:, -2]) / 2
    N = np.cross(db, da); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; c = P.mean(1, keepdims=True)
    if tubo and ((P - c) * N).sum() < 0: N = -N
    largo = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1); v = np.concatenate([[0], np.cumsum(largo)]); per = np.linalg.norm(np.diff(P, axis=1), axis=2); u = np.concatenate([[0], np.cumsum(per.mean(0))]); o = p.az.random(2)
    if tubo: u = u * max(1, round(u[-1] / metros)) * metros / u[-1]
    U = np.stack(np.broadcast_arrays(u[None] / metros + o[0], v[:, None] / metros + o[1]), 2); alza = np.zeros((A, B_)); k = 1 + ondas(P, (6, 0.16), (22, 0.12), (70, 0.06))
    for hay, d in ((dobla[0], v), (dobla[1], v[-1] - v)):
        if hay: d = d[:, None]; alza = alza + 0.0010 * liso3(ancho_dobla + 0.002, ancho_dobla - 0.002, d); k = k * (1 - 0.22 * bulbo(ancho_dobla + 0.0015, 0.0022, d)) * (1 + 0.16 * liso3(0.005, 0.0, d))
    cv = np.clip((relieve(P) * N).sum(2) / 0.0016, -1, 1); k = k * (1 + 0.20 * cv); T = np_(color) * k[..., None]; sol = np.clip(ondas(P, (4, 0.6), (15, 0.3)) + 0.10 + 0.22 * np.clip(cv, 0, 1), 0, 0.45)[..., None]; g = T.mean(2, keepdims=True); T = T * (1 - sol * 0.5) + (g * 1.2) * sol * 0.5
    if sucio is not None: q = np.clip(sucio(P) * (0.75 + ondas(P, (18, 0.8), (60, 0.6))), 0, 0.85)[..., None]; T = T * (1 - q) + g * np_((0.62, 0.50, 0.37)) * q
    def cara(X, t, lado):
        n0 = len(p.trozos); p.rejilla(X, U.reshape(-1, 2), np.concatenate([t, 0 * t[..., :1]], 2).reshape(-1, 4), mat, lambda q: (0, 0, 1)); q = p.trozos[n0]; h = q[2]; g_ = np.cross(q[0][h[:, 1]] - q[0][h[:, 0]], q[0][h[:, 3]] - q[0][h[:, 0]]); NN = (N * lado).reshape(-1, 3); mal = (g_ * NN[h[:, 0]]).sum(1).sum() < 0
        if mal: q = (q[0], q[1], h[:, ::-1], q[3].reshape(-1, 4, 2)[:, ::-1].reshape(-1, 2), q[4], q[5])
        p.trozos[n0] = (*q[:5], NN.astype(np.float32))
    Fu = P + N * (alza + grueso)[..., None]; De = P - N * grueso; cara(Fu, T, 1)
    if revés:
        cara(De, T * 0.72, -1)
        for i, sg in ((0, -1), (-1, 1)): X = np.stack([Fu[i], De[i]]); p.rejilla(X, np.stack([U[i], U[i] + [0, 0.01]]).reshape(-1, 2), np.concatenate([np.stack([T[i], T[i] * 0.8]), np.zeros((2, B_, 1))], 2).reshape(-1, 4), mat, tuple(da[i].mean(0) * sg))
    if hilo is not None:
        for hay, i in ((dobla[0], np.searchsorted(v, ancho_dobla - 0.003)), (dobla[1], A - 1 - np.searchsorted(v[-1] - v[::-1], ancho_dobla - 0.003))):
            if hay: puntadas(p, Fu[i], N[i], 0.0085, 0.00038, hilo)
    return P, N

def cinta(p, C, N, ancho, grueso, mat="cuero", color=CURTIDO, metros=0.25, cerrada=False, cose=True, perfil=None, lados=0, hilo=HILO, desgaste=0.5):
    """Correa: sección redondeada a lo largo de C, mirando hacia N. El canto queda gastado y con costura a los dos lados. ancho: uno, o uno por punto."""
    C, N = np_(C), np_(N); n = len(C); D = np.gradient(C, axis=0)
    if cerrada: D[0] = D[-1] = C[1] - C[-2]
    D /= np.linalg.norm(D, axis=1, keepdims=True); L = np.cross(D, N); L /= np.linalg.norm(L, axis=1, keepdims=True); N = np.cross(L, D); w = np.broadcast_to(np_(ancho), (n,))[:, None] / 2
    x = np_([-0.93, -0.99, -1, -0.985, -0.95, -0.85, -0.5, 0, 0.5, 0.85, 0.95, 0.985, 1, 0.99, 0.93, 0]); y = np_([0, 0.12, 0.4, 0.75, 0.95, 1, 1.0, 1.0, 1.0, 1, 0.95, 0.75, 0.4, 0.12, 0, 0]); x, y = np.append(x, x[0]), np.append(y, y[0]); on = 1 + 0.03 * perlin(np.stack([np.arange(n) * 0.11, np.zeros(n), np.zeros(n)], 1) + p.az.uniform(0, 50))[:, None]
    P = C[:, None] + L[:, None] * (x[None] * w * on)[..., None] + N[:, None] * (y[None] * grueso)[..., None]; top = (y > 0.9)[None]; P = P + N[:, None] * (top * ondas(P, (40, 0.0009), (130, 0.0004)))[..., None]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); per = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x) * float(w.mean()), np.diff(y) * grueso))]); o = p.az.random(2); U = np.stack(np.broadcast_arrays(per[None] / metros + o[0], s[:, None] / metros + o[1]), 2); canto = bulbo(0.97, 0.05, np.abs(x))[None]; k = 1 + ondas(P, (9, 0.25), (45, 0.22), (150, 0.10)); T = np_(color) * k[..., None]; T = T * (1 + desgaste * canto * (0.6 + ondas(P, (60, 1.2))))[..., None]; T = T * (1 - 0.35 * (y < 0.05))[None, :, None]
    q = np.concatenate([T, 0 * T[..., :1]], 2).reshape(-1, 4); a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing="ij"); kk = (i * b + j).ravel(); F = np.stack([kk, kk + 1, kk + b + 1, kk + b], 1); X = P.reshape(-1, 3); g = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 0]]); me = X[F].mean(1); cen = (C + N * grueso * 0.5)[i.ravel()]
    if (g * (me - cen)).sum() < 0: F = F[:, ::-1]
    p.sumar(X, q, F, U.reshape(-1, 2)[F.ravel()], mat)
    if not cerrada:
        for fila, sg in ((0, -1), (-1, 1)): e = P[fila]; cc = e.mean(0); p.rejilla(np.stack([e, cc + (e - cc) * 0.3, cc + (e - cc) * 0.01]), np.tile(U[fila], (3, 1)), np.tile(q.reshape(a, b, 4)[fila], (3, 1)), mat, tuple(D[fila] * sg))
    if cose:
        for sg in (-1, 1): m = float(np.mean(ancho)) / 2 - 0.0042; puntadas(p, C + N * (grueso * 1.0) + L * (w * sg - 0.0042 * sg), N, 0.0055, 0.00040, hilo)
    return P

def aro(a, c, u, w, n=120, sale=0.002, tenso=True, afuera=True, lejos=0.45, ancho=0.0):
    """Vuelta tirante alrededor del cuerpo, en el plano de u y w. Devuelve puntos y normales."""
    from mathutils.geometry import convex_hull_2d
    c, u, w = np_(c), np_(u) / np.linalg.norm(u), np_(w) / np.linalg.norm(w); g = np.linspace(0, 2 * np.pi, n, endpoint=False); d = u * np.cos(g)[:, None] + w * np.sin(g)[:, None]
    ej = np.cross(u, w)
    c0 = c
    def hasta(q, corre=0.0):
        c = c0 + ej * corre; o, r = Vector(c), 0.0
        for _ in range(8):
            z = a.ray_cast(o + Vector(q) * 1e-4, Vector(q), lejos - r)
            if z[0] is None: break
            r = (z[0] - Vector(c)).length; o = z[0]
            if not afuera: break
        return r or np.nan
    r = np.max([rellena(np_([hasta(q, k) for q in d])) for k in ((-ancho / 2, 0, ancho / 2) if ancho else (0,))], 0); X = np.stack([r * np.cos(g), r * np.sin(g)], 1)
    if tenso:
        h = X[convex_hull_2d([Vector(q) for q in X])]; hh = np.concatenate([h, h[:1]]); R = np.zeros(n)
        for i, q in enumerate(g):
            e = np_([math.cos(q), math.sin(q)]); A, B_ = hh[:-1], hh[1:]; s = B_ - A; den = e[0] * s[:, 1] - e[1] * s[:, 0]; t = (A[:, 0] * s[:, 1] - A[:, 1] * s[:, 0]) / np.where(np.abs(den) < 1e-12, 1e-12, den); k = (A[:, 0] * e[1] - A[:, 1] * e[0]) / np.where(np.abs(den) < 1e-12, 1e-12, den); ok = (t > 0) & (k >= -1e-6) & (k <= 1 + 1e-6); R[i] = t[ok].max() if ok.any() else r[i]
        r = R
    for _ in range(3): r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
    C = c + d * (r + sale)[:, None]; C = np.concatenate([C, C[:1]]); D = np.gradient(C, axis=0); D[0] = D[-1] = C[1] - C[-2]; N = np.cross(D, np.cross(u, w)); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign((N * (C - c)).sum()); return C, N

def hebilla(p, c, n, lado, ancho, alto, r=0.0026, color=(0.62, 0.42, 0.17)):
    """Hebilla de latón: marco, clavija y pasador. lado: hacia dónde corre la correa."""
    c, n, l = np_(c), np_(n) / np.linalg.norm(n), np_(lado) / np.linalg.norm(lado); v = np.cross(n, l); g = np.linspace(0, 2 * np.pi, 49); f = lambda q: np.sign(q) * np.abs(q) ** 0.45; C = c + l * (f(np.cos(g)) * ancho / 2)[:, None] + v * (f(np.sin(g)) * alto / 2)[:, None] + n * r * 1.2; t = lambda P, g_, s: np_(color) * (1 + ondas(P, (90, 0.7), (260, 0.5)))[..., None]; cano(p, C, np.full(49, r), "laton", t, 12, tapas=(False, False)); q = np.linspace(-1, 1, 9)[:, None]
    cano(p, c + l * q * ancho * 0.52 + n * (r * 2.6 + 0.0012 * (1 - q ** 2)), np.interp(q[:, 0], (-1, 1), (r * 0.9, r * 0.6)), "laton", t, 10); cano(p, c - l * ancho / 2 + v * q * alto * 0.5 + n * r * 1.2, np.full(9, r * 1.25), "laton", t, 12)

# ---------- prendas ----------
def pesos_tela(h, W, f, veces): return h._cuatro(alisar(W, np.asarray(f), veces))
def sigue(p, R, W, firme=None):
    """Lo hecho desde la última llamada se mueve con la tela (R, W) sobre la que está, y no con la piel más cercana: junto a la axila, la más cercana puede ser la del brazo. Cada hebilla se mueve entera, sin doblarse. firme: retoca los pesos de cada punto."""
    ve = Vecinos(R); a = len(p.pesos); L = []
    for t in p.trozos[a:]: X = t[0].astype(float); I, _, d = ve(X, 24); w = 1 / (d + 0.006) ** 2; w /= w.sum(1, keepdims=True); w = (W[I] * w[..., None]).sum(1); L.append(w if firme is None else firme(X, w))
    i = 0
    while i < len(L):
        k = i + 1
        if p.marcas.get(a + i) == "hebilla":
            while k < len(L) and p.marcas.get(a + k) == "hebilla": k += 1
            m = np.concatenate(L[i:k]).mean(0)
            for q in range(i, k): L[q] = np.repeat(m[None], len(L[q]), 0)
        i = k
    p.pesos += [p.h._cuatro(w) for w in L]
def pesos_manga(A, R, f, W, tunica_, v):
    """Pesos de la manga. Lo que queda debajo de la túnica se mueve igual que ella, así no asoma por el hombro. v: lugar a lo largo del brazo (0 hombro, 1 codo). Lejos del hombro solo manda el brazo: la parte de adentro, que descansa contra el torso, no se estira hacia él."""
    h = A.h; P, F = tunica_; q = np.array([n.startswith(BRAZOS) for n in h.nombres]); W = W.copy(); W[:, ~q] *= liso3(0.55, 0.25, v)[:, None]; W[v > 0.5, h.nombres.index("upperarm_l" if R[:, 0].mean() > 0 else "upperarm_r")] += 1e-6; W = pesos_tela(h, W / W.sum(1, keepdims=True), f, 12); a = arbol(P, F); N = normales(P, F); quita = np.zeros(len(P), bool); quita[np.concatenate(bordes(F))] = True; m = np.zeros((len(R), 1)); T = W.copy(); Wt = A.ropa[0][1]
    for i, q in enumerate(R):
        o, _, k, d = a.find_nearest(Vector(q), 0.025)
        if o is None or quita[F[k]].any() or (q - np_(o)) @ N[F[k]].mean(0) > 0: continue
        m[i] = 1; T[i] = Wt[F[k]].mean(0)
    brazo = W[:, [i for i, n in enumerate(h.nombres) if n.startswith(BRAZOS)]].sum(1); m = alisar(m, f, 6) * liso3(0.97, 0.75, brazo)[:, None]; return h._cuatro(W * (1 - m) + T * m)
def ropa(A): return np.concatenate([q[0] for q in A.ropa]), np.concatenate([q[1] for q in A.ropa])

class Armario:
    """Cuerpo, árboles de choque y prendas ya puestas."""
    def __init__(self, h):
        self.h = h; self.perneras = []; self.ropa = []; D = h.D; nb = int(D["base_puntos"]); la = D["base_lados"].astype(int); pts = D["base_caras"]; ini = np.concatenate([[0], np.cumsum(la)[:-1]]); self.Pb = h.P[:nb]; q = la == 4; self.Fb = np.stack([pts[ini[q] + i] for i in range(4)], 1); tr = np.stack([pts[ini[~q] + i] for i in (0, 1, 2, 2)], 1); self.todo = arbol(h.P, h.caras)
        W = h.W[:nb]; n = h.nombres; de = lambda *k: W[:, [i for i, z in enumerate(n) if z.startswith(k)]].sum(1); brazo = de("upperarm", "lowerarm", "hand", *DEDOS); self.sin_brazos = self.Fb[(brazo[self.Fb] < 0.5).all(1)]; self.tronco = arbol(h.P, h.caras[(h.W[:, [i for i, z in enumerate(n) if z.startswith(("upperarm", "lowerarm", "hand", *DEDOS))]].sum(1)[h.caras] < 0.55).all(1)])
    def choque(self, cuales=None): F = self.Fb if cuales is None else cuales; u, g = np.unique(F, return_inverse=True); return self.Pb[u], g.reshape(-1, 4)
    def tubo(self, a, b, t, lados, sale, frente=(0, -1, 0), arbol_=None, giro=0.0):
        """Tubo que sigue la piel alrededor del eje a-b. t: por dónde va (0 a 1). sale: metros sobre la piel, por fila."""
        a, b = np_(a), np_(b); e = (b - a) / np.linalg.norm(b - a); f = np_(frente) - e * (np_(frente) @ e); f /= np.linalg.norm(f); l = np.cross(e, f); g = np.linspace(0, 2 * np.pi, lados, endpoint=False) + np.pi + giro; X = []
        for k, q in enumerate(t):
            c = a + (b - a) * q; d = f * np.cos(g)[:, None] + l * np.sin(g)[:, None]; r = rellena(np_([rayo(arbol_ or self.todo, c, z) for z in d])); med = np.median(r); r = np.minimum(r, med * 1.45)
            for _ in range(2): r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
            X.append(c + d * (r + (sale[k] if np.ndim(sale) else sale))[:, None])
        return np.array(X)

def pantalon(p, A, color):
    h, m = A.h, A.h.m
    for s, l in ((1, "_l"), (-1, "_r")):
        ca, ro, to = (np_(h.huesos[n + l][1]) for n in ("thigh", "calf", "foot")); t = np.linspace(0.10, 1.0, 34); X = np.concatenate([A.tubo(ca, ro, t, 64, np.interp(t, (0.1, 0.5, 1), (0.006, 0.013, 0.013))), A.tubo(ro, to, np.linspace(0.03, 0.25, 9), 64, np.interp(np.linspace(0, 1, 9), (0, 0.4, 1), (0.013, 0.011, 0.002)))]); a, b = X.shape[:2]; F = caras_tubo(a, b); fijos = list(range(b)) + list(range((a - 1) * b, a * b))
        ax = np.interp(np.arange(a), (0, a - 1), (0, 1))[:, None]; R = cae(X.reshape(-1, 3), F, fijos, [A.choque(A.sin_brazos)], 34, 0.11, 0.18, sep=0.003).reshape(a, b, 3); R[-3:] = R[-3:] * 0.5 + X[-3:] * 0.5; A.perneras.append(R); tejido(p, cierra(R), "lino", color, 0.3, dobla=(False, False), revés=False, sucio=lambda P: 0.55 * liso3(0.75, 0.42, P[..., 2])); o = "_r" if l == "_l" else "_l"; p.cuelga(saca=(*BRAZOS, "thigh" + o, "calf" + o))      # cada pernera sigue solo a su pierna

def tunica(p, A, mat, largo, vuelo=0.05):
    """Cuerpo sin mangas y falda. El corpiño nace de la forma del tronco; la falda cae desde el cinturón."""
    h = A.h; z = h.zona; cint = 1.052; F = h.caras; cz = h.P[F].mean(1); ok = np.isin(z, (1, 19)) | ((cz[:, 2] > 1.06) & (cz[:, 2] < 1.36) & (np.abs(cz[:, 0]) < 0.17 * h.r['hombros']) & ~np.isin(z, (20, 21, 11, 12))); ok &= cz[:, 2] < 1.52; u, X, f, U = recorte(h.P, F, uv_parejo(h.P, F, h.uv.astype(float), 0.13), ok); N = normales(alisar(X, f, 40), f); L = alisar(X, f, 90); L = L + N * (0.0125 + 0.014 * bulbo(1.14, 0.09, L[:, 2]) + np.clip(((X - L) * N).sum(1), 0, None))[:, None]; ok2 = (L[f][..., 2] > cint - 0.012).all(1); u2, X, f, U = recorte(L, f, U, ok2); W = pesos_tela(h, h.W[u][u2], f, 25); B_ = bordes(f); fijos = np.unique(np.concatenate(B_)); abajo = min(B_, key=lambda q: X[q, 2].mean()); sisas = [q for q in B_ if q is not abajo and len(q) > 60]; print("LISTO bordes", [len(q) for q in B_], len(X))
    X = alisar(X, f, 6, fijo=None); meta = X.copy(); C, Nn = aro(A.tronco, (0, 0.0, cint), (1, 0, 0), (0, -1, 0), 120, 0.006); an = np.arctan2(X[abajo, 0], -X[abajo, 1]); ac = np.arctan2(C[:-1, 0], -C[:-1, 1]); o = np.argsort(ac); ac, Cc = ac[o], C[:-1][o]; ac = np.concatenate([ac[-3:] - 2 * np.pi, ac, ac[:3] + 2 * np.pi]); Cc = np.concatenate([Cc[-3:], Cc, Cc[:3]]); meta[abajo] = np.stack([np.interp(an, ac, Cc[:, i]) for i in range(3)], 1); R = cae(X, f, fijos, [A.choque(A.sin_brazos)], 32, 0.14, 0.07, hacia=meta, sep=0.004); R = alisar(R, f, 1, 0.4); N = normales(R, f)
    k = 1 + ondas(R, (6, 0.16), (22, 0.12), (70, 0.06)); cv = np.clip(((R - alisar(R, f, 14)) * N).sum(1) / 0.0016, -1, 1); k = k * (1 + 0.20 * cv); T = np.repeat((k * 0.80)[:, None], 3, 1); sol = np.clip(ondas(R, (5, 0.5), (17, 0.3)) + 0.35 * liso3(1.33, 1.46, R[:, 2]) + 0.2 * np.clip(cv, 0, 1), 0, 0.5)[:, None]; T = T * (1 + 0.40 * sol); mu = np.clip(0.5 * liso3(0.1, 0.5, ondas(R, (9, 0.8), (31, 0.4))) + 0.35 * liso3(1.12, 1.05, R[:, 2]), 0, 0.6)[:, None]; T = T * (1 - mu) + 0.8 * np_((0.70, 0.52, 0.36)) * mu * 0.8; p.sumar(R + N * 0.0012, np.concatenate([T, 0 * T[:, :1]], 1), f, U.reshape(-1, 2), mat, N); p.cuelga(W)
    for q in sisas:                                   # sisas y cuello: ribete cosido
        q = np.append(q, q[0]); Nq = alisa_linea(N[q], 40); Nq /= np.linalg.norm(Nq, axis=1, keepdims=True); cinta(p, alisa_linea(R[q], 30) + Nq * 0.0012, Nq, 0.013, 0.0022, mat, (0.66, 0.66, 0.66), 0.13, True, True, hilo=(0.75, 0.72, 0.62)); sigue(p, R, W)
    a, b = 30, 176; ang = np.linspace(-np.pi, np.pi, b, endpoint=False); top = np.stack([np.interp(ang, ac, Cc[:, i]) for i in range(3)], 1); q = np.linspace(0, 1, a); sale = np.stack([np.sin(ang), -np.cos(ang) * 0.9, 0 * ang], 1); onda = 0.008 * np.sin(ang * 13 + 1) + 0.006 * np.sin(ang * 7); G = np.stack([top + sale * ((vuelo + 0.055) * t ** 0.8 + onda * min(1, t * 4))[:, None] - np_([0, 0, 1]) * (cint - largo) * t for t in q]); R2 = cae(G.reshape(-1, 3), caras_tubo(a, b), list(range(b)), [(R1.reshape(-1, 3), caras_tubo(*R1.shape[:2])) for R1 in A.perneras] + [A.choque(A.sin_brazos)], 40, 0.03, 0.10, sep=0.007).reshape(a, b, 3)
    P, Nf = tejido(p, cierra(R2), mat, (0.86, 0.86, 0.86), 0.13, dobla=(False, True), hilo=(0.75, 0.72, 0.62), sucio=lambda P: 0.75 * liso3(largo + 0.12, largo - 0.01, P[..., 2]))
    k = len(p.pesos); p.cuelga(saca=("calf", *BRAZOS)); A.ropa += [(R, W), (p.trozos[k][0].astype(float)[::3], p.pesos[k][::3])]; return (R, f), P
def alisa_linea(C, v):
    C = C.copy()
    for _ in range(v): D = C[:-1]; D = (np.roll(D, 1, 0) + 2 * D + np.roll(D, -1, 0)) / 4; C = np.concatenate([D, D[:1]])
    return C

def debajo(X, T, sep=0.003, lejos=0.03):
    """Mete los puntos X por debajo de la prenda T = (puntos, caras), donde la prenda los cubre."""
    P, F = T; a = arbol(P, F); N = normales(P, F); quita = set(np.unique(np.concatenate(bordes(F))).tolist()); orilla = np.array([any(int(v) in quita for v in f) for f in F]); X = X.copy()
    for i, q in enumerate(X):
        o, n, k, d = a.find_nearest(Vector(q), lejos)
        if o is None or orilla[k]: continue
        n = N[F[k]].mean(0); n /= np.linalg.norm(n); s = (q - np_(o)) @ n
        if s > -sep: X[i] = q - n * (s + sep)
    return X

def camisa(p, A, color, tunica_, hasta=0.60):
    """Mangas arremangadas. Nacen debajo de la túnica, así el hombro queda cerrado."""
    h = A.h; F = h.caras; z = h.zona
    for s, l, i in ((1, "_l", 0), (-1, "_r", 1)):
        ho, co = (np_(h.huesos[n + l][1]) for n in ("upperarm", "lowerarm")); e = (co - ho) / np.linalg.norm(co - ho); cen = h.P[F].mean(1); t = ((cen - ho) @ e) / np.linalg.norm(co - ho); ok = ((z == HUECO["brazo"][i]) & (t < hasta)) | ((z == 1) & (np.linalg.norm(cen - ho, axis=1) < 0.125) & (cen[:, 0] * s > 0.05)); u, X, f, U = recorte(h.P, F, uv_parejo(h.P, F, h.uv.astype(float), 0.3), ok); N = normales(alisar(X, f, 10), f); tt = ((X - ho) @ e) / np.linalg.norm(co - ho); L = alisar(X, f, 25) + N * np.interp(tt, (0.1, 0.35, hasta), (0.0065, 0.016, 0.020))[:, None]
        B_ = bordes(f); puno = min(B_[:2], key=lambda q: L[q, 2].mean()); fijos = np.unique(np.concatenate(B_)); meta = L.copy(); c = L[puno].mean(0); g = L[puno] - c; g = g - e * (g @ e)[:, None]; meta[puno] = c + g * 0.90 - e * 0.004; R = cae(L, f, fijos, [A.choque()], 32, 0.10, 0.10, hacia=meta, sep=0.003); R = alisar(R, f, 1, 0.4); D = debajo(R, tunica_) - R
        for _ in range(10): D = np.where(np.linalg.norm(D, axis=1, keepdims=True) > 1e-5, D, 0) * 0.5 + 0.5 * alisar(D, f, 1, 1.0)      # se hunde de a poco, sin escalón en la sisa
        R = debajo(R + D, tunica_, 0.002); N = normales(R, f); T = np_(color) * (1 + ondas(R, (8, 0.22), (26, 0.16), (80, 0.08)))[:, None]; T = T * (1 - 0.35 * np.clip(ondas(R, (12, 0.9)), 0, 1)[:, None] * np_((0.5, 0.8, 1))); p.sumar(R + N * 0.001, np.concatenate([T, 0 * T[:, :1]], 1), f, U.reshape(-1, 2), "lino", N); W = pesos_manga(A, R, f, h.W[u], tunica_, tt); p.cuelga(W)
        C0_ = R[puno]; g = C0_ - C0_.mean(0); a1 = np.cross(e, [0, 1.0, 0]); a1 /= np.linalg.norm(a1); b1 = np.cross(e, a1); an = np.arctan2(g @ b1, g @ a1); o = np.argsort(an); r = np.hypot(g @ b1, g @ a1); q = np.linspace(-np.pi, np.pi, 91); rr = np.interp(q, an[o], r[o], period=2 * np.pi)
        for _ in range(4): rr[:-1] = (np.roll(rr[:-1], 1) + 2 * rr[:-1] + np.roll(rr[:-1], -1)) / 4; rr[-1] = rr[0]
        for k, (d, w) in enumerate(((-0.004, 0.0090), (0.010, 0.0085))):
            C = C0_.mean(0) + e * d + (a1 * np.cos(q)[:, None] + b1 * np.sin(q)[:, None]) * (rr * (1.02 - 0.03 * k) + 0.001)[:, None]; F0 = p.az.uniform(0, 90); cano(p, C, np.full(91, w), "lino", lambda P, g, s_: np_(color) * (0.95 + ondas(P, (20, 0.3), (80, 0.25)))[..., None], 18, (0.3, 0.3), None, (False, False), lambda P, g, s_: 0.0030 * ondas(P, (45, 1)) + 0.0016 * np.sin(g * 3 + s_ * 55 + F0)); sigue(p, R, W)

def panuelo(p, A, mat, tunica_, tono=(0.92, 0.92, 0.92), sem=1):
    """Pañuelo de cuello: un tubo de tela que se deja caer sobre los hombros, y dos puntas a la espalda."""
    h = A.h; b = 110; a = 30; ang = np.linspace(-np.pi, np.pi, b, endpoint=False); az = np.random.default_rng(sem); t = np.linspace(0, 1, a); X = []
    for q in t: rx, ry = np.interp(q, (0, 0.5, 1), (0.090, 0.098, 0.124)), np.interp(q, (0, 0.5, 1), (0.092, 0.102, 0.122)); z = 1.575 - 0.155 * q; w = 0.010 * math.sin(q * 14); X.append(np.stack([np.sin(ang) * (rx + w + 0.005 * np.sin(ang * 5 + q * 9)), -np.cos(ang) * (ry + w) - 0.022 + 0.030 * q, z - 0.022 * np.cos(ang) * (1 - q) - 0.018 * np.cos(ang) * q + 0.006 * np.sin(ang * 3 + q * 6)], 1))
    X = np.array(X); R = cae(X.reshape(-1, 3), caras_tubo(a, b), [], [tunica_, A.choque(A.sin_brazos)], 46, 0.06, 0.35, propio=0.0045, sep=0.010, friccion=30, quality=5).reshape(a, b, 3); print("LISTO pañuelo", R.reshape(-1, 3).min(0).round(3), R.reshape(-1, 3).max(0).round(3)); tejido(p, cierra(R), mat, tono, 0.13, dobla=(True, True), hilo=None, grueso=0.0016, ancho_dobla=0.008); p.cuelga(saca=BRAZOS); return R

def mangas(p, A, mat, color, tunica_, hasta=0.50, tapada=1.0):
    """Manga larga: del hombro, debajo de la túnica, hasta quedar metida en el brazal. hasta: parte del antebrazo. tapada: grosor de lo que siempre cubre la capa; más fina, no la atraviesa al levantar el brazo."""
    h = A.h; F = h.caras; z = h.zona; escala = 0.13 if mat == "prenda" else 0.3; R_ = []
    for s, l, i in ((1, "_l", 0), (-1, "_r", 1)):
        ho, co, mu = (np_(h.huesos[n + l][1]) for n in ("upperarm", "lowerarm", "hand")); e = (co - ho) / np.linalg.norm(co - ho); e2 = (mu - co) / np.linalg.norm(mu - co); lb, la = np.linalg.norm(co - ho), np.linalg.norm(mu - co); cen = h.P[F].mean(1); va = lambda X: np.where((X - co) @ (e + e2) > 0, 1 + ((X - co) @ e2) / la, ((X - ho) @ e) / lb)
        ok = (np.isin(z, (HUECO["brazo"][i], HUECO["antebrazo"][i])) & (va(cen) < 1 + hasta)) | ((z == 1) & (np.linalg.norm(cen - ho, axis=1) < 0.125 * h.r["hombros"] ** 0.7) & (cen[:, 0] * s > 0.05)); u, X, f, U = recorte(h.P, F, uv_parejo(h.P, F, h.uv.astype(float), escala), ok); N = normales(alisar(X, f, 10), f); v = va(X); L = alisar(X, f, 20) + N * np.interp(v, (0.1, 0.35, 0.95, 1.15, 1.34, 1 + hasta), (0.0065, 0.013, 0.014, 0.012, 0.0045, 0.0015))[:, None]
        fijos = np.unique(np.concatenate([*bordes(f), np.nonzero(v > 1.38)[0]])); R = cae(L, f, fijos, [A.choque()], 34, 0.15, 0.08, hacia=L, sep=0.003); R = alisar(R, f, 1, 0.4); q = liso3(1.28, 1.37, v)[:, None]; R = R * (1 - q) + L * q; D = debajo(R, tunica_) - R
        for _ in range(10): D = np.where(np.linalg.norm(D, axis=1, keepdims=True) > 1e-5, D, 0) * 0.5 + 0.5 * alisar(D, f, 1, 1.0)
        R = debajo(R + D, tunica_, 0.002); N = normales(R, f); cv = np.clip(((R - alisar(R, f, 14)) * N).sum(1) / 0.0016, -1, 1); T = np_(color) * ((1 + ondas(R, (8, 0.18), (26, 0.14), (80, 0.08))) * (1 + 0.20 * cv))[:, None]; mu = np.clip(ondas(R, (11, 0.9), (35, 0.4)) + 0.5 * bulbo(1.05, 0.12, v) * (N[:, 1] > 0), 0, 0.6)[:, None]; T = T * (1 - mu * np_((0.25, 0.32, 0.40))); eje = np.where((v < 1)[:, None], ho + e * ((R - ho) @ e)[:, None], R); fina = R + (eje - R) * ((1 - tapada) * np.interp(v, (0.0, 0.2, 0.78, 0.96), (0, 1, 1, 0)))[:, None]; p.sumar(fina + N * 0.001, np.concatenate([T, 0 * T[:, :1]], 1), f, U.reshape(-1, 2), mat, N); p.cuelga(pesos_manga(A, R, f, h.W[u], tunica_, v)); R_.append((R, f))
    return R_

def chaleco(p, A, tunica_, color=CURTIDO, abre=0.040):
    """Chaleco de cuero sobre la túnica, abierto al frente y cerrado con un cordón. Termina arriba del cinturón."""
    R, f = tunica_; W = A.ropa[0][1]; corte = lambda z: abre + 0.030 * liso3(1.30, 1.46, z); c = R[f].mean(1); ok = ~((c[:, 1] < 0) & (np.abs(c[:, 0]) < corte(c[:, 2]))) & (c[:, 2] > 1.080); u, X, f, _ = recorte(R, f, np.zeros((len(f), 4, 2)), ok); W = W[u]; N0 = normales(X, f); N = normales(alisar(X, f, 12), f); X = alisar(X, f, 10) + N * 0.0068; X = X + N * np.clip(((R[u] - X) * N).sum(1) + 0.0055, 0, None)[:, None]
    for q in bordes(f):
        if len(q) < 40: continue
        d = (X[q, 1] < 0) & (np.abs(X[q, 0]) < corte(X[q, 2]) + 0.012); X[q[d], 0] = np.sign(X[q[d], 0]) * corte(X[q[d], 2]); a = (X[q, 2] < 1.095); X[q[a], 2] = 1.0835; X[q] = alisa_linea(X[np.append(q, q[0])], 6)[:-1]
    N = normales(X, f); X = X + N * (0.0016 * ondas(X, (18, 0.8), (50, 0.5)))[:, None]; N = normales(X, f); cuero_sobre(p, X, f, N, color, 1 - 0.25 * liso3(0.05, 0.5, ondas(X, (7, 0.9)))); p.cuelga(W)
    for q in bordes(f):
        if len(q) < 40: continue
        q = np.append(q, q[0]); Nq = alisa_linea(N[q], 12); Nq /= np.linalg.norm(Nq, axis=1, keepdims=True); cinta(p, alisa_linea(X[q], 5) + Nq * 0.0004, Nq, 0.013, 0.0022, color=CURTIDO2, cerrada=True); sigue(p, X, W)
    ar = arbol(X, f); zs = np.linspace(1.115, 1.335, 6); ojal = {}      # ojales y cordón cruzado
    for z in zs:
        for s in (-1, 1): o, n, _, _ = ar.find_nearest(Vector((s * (corte(z) + 0.010), -0.2, z))); o, n = np_(o), np_(n); n = n * np.sign(-n[1]); ojal[s, z] = o + n * 0.0040; g = np.linspace(0, 2 * np.pi, 25); l = np.cross(n, [0, 0, 1.0]); cano(p, o + n * 0.0026 + (l * np.cos(g)[:, None] + np.cross(n, l) * np.sin(g)[:, None]) * 0.0034, np.full(25, 0.0010), "laton", (0.5, 0.34, 0.15), 8, tapas=(False, False))
    for s in (-1, 1):
        C = suavizar(np_([ojal[s * (1 if i % 2 else -1), z] + [0, -0.0012 * s - 0.0015, 0] for i, z in enumerate(zs)]), [0.0013] * 6, 0.004)[0]; cuerda(p, C, 0.0014, (0.50, 0.38, 0.22), 8); o = ojal[s * 1, zs[-1]]; q = np.linspace(0, 1, 20)[:, None]; cuerda(p, o + np_([-s * 0.030, -0.006, -0.085]) * q + np_([s * 0.012, -0.004, 0]) * np.sin(q * 4), 0.0014, (0.50, 0.38, 0.22), 12)
    sigue(p, X, W); A.ropa.append((X, W)); return X, f

def linea_abierta(L, veces):
    """Suaviza una línea sin mover sus puntas."""
    L = L.copy()
    for _ in range(veces): L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
    return L
def rejilla_abierta(a, b): i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing="ij"); k = (i * b + j).ravel(); return np.stack([k, k + 1, k + b + 1, k + b], 1)
def paño(p, R, mat, tono, orillas=True, **k):
    """Tela abierta con el lado bueno hacia afuera y las orillas dobladas."""
    d = np.cross(np.gradient(R, axis=1), np.gradient(R, axis=0)); c = R.reshape(-1, 3).mean(0) * [1, 1, 0] + np_([0, 0, 1]) * R[..., 2:3]
    if ((R - c) * d).sum() < 0: R = R[:, ::-1]
    P, N = tejido(p, R, mat, tono, 0.13, tubo=False, **k)
    if orillas:
        for j in (0, -1): cinta(p, P[:, j] - N[:, j] * 0.0014, N[:, j], 0.011, 0.0032, mat, tuple(np_(tono) * 0.9), 0.13, False, True, hilo=(0.75, 0.72, 0.62))
    return P, N

def capa(p, A, mat, choca, tono=(1.0, 1.0, 1.0), hasta=1.10):
    """Capa corta, abierta al frente. Nace por fuera de los hombros y los brazos, y cae encima de ellos."""
    a, b = 46, 150; q = np.linspace(0, 1, 60)[:, None]; z = 1.490 + (hasta - 1.490) * q ** 1.25; g0 = np.interp(q, (0, 0.10, 0.30, 1), (0.10, 0.14, 0.34, 0.50)); g = g0 + (2 * np.pi - 2 * g0) * np.linspace(0, 1, b)[None]; ar = junta_mallas(choca); eje = 0.012 + 0.02 * q; D = np.stack([np.sin(g), -np.cos(g), 0 * g], 2); r = np.zeros(g.shape)
    for f in range(60):
        o = np_([0, eje[f, 0], z[f, 0]]); h = np_([rayo(ar, o + d * 0.7, -d, 0.7) for d in D[f]]); r[f] = np.where(np.isnan(h), 0, 0.7 - h)
    r = np.maximum(r, 0.095); r = np.max([np.pad(r, ((0, 0), (2, 2)), mode="edge")[:, 2 + k:2 + k + b] for k in range(-2, 3)], 0); r = np.maximum.accumulate(r, 0)
    for _ in range(6): m = np.pad(r, ((1, 1), (1, 1)), mode="edge"); r = np.maximum(r, (m[:-2, 1:-1] + m[2:, 1:-1] + m[1:-1, :-2] + m[1:-1, 2:]) / 4)
    r = r + np.interp(q, (0, 0.1, 0.5, 1), (0.012, 0.014, 0.018, 0.026)); r = r * (1 + 0.055 * liso3(0.35, 1, q) * (1 + np.sin(g * 11 + 0.8 * np.sin(g * 2)))); X0 = np.stack([D[..., 0] * r, eje + D[..., 1] * r, z + 0 * g], 2); X = np.zeros((a, b, 3))
    for k in range(b): s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X0[:, k], axis=0), axis=1))]); X[:, k] = np.stack([np.interp(np.linspace(0, s[-1], a), s, X0[:, k, e]) for e in range(3)], 1)
    R = cae(X.reshape(-1, 3), rejilla_abierta(a, b), list(range(2 * b)) + [f * b + k for f in range(2, int(a * 0.8)) for k in (0, 1, b - 2, b - 1)], choca, 36, -0.01, 1.6, sep=0.010, masa=0.3); Fc = rejilla_abierta(a, b); orilla = np.zeros(a * b, bool); orilla[: 2 * b] = True; quieta = orilla.copy(); quieta[::b] = quieta[b - 1::b] = quieta[-b:] = True
    for _ in range(4):                                # plancha el fruncido y vuelve a sacarla de lo que tapa
        R[-b:] = linea_abierta(R[-b:], 60); R = alisar(R, Fc, 12, 0.5, np.nonzero(quieta)[0])
        d = R - np_([0, 0.022, 0]); d[:, 2] = 0; l = np.linalg.norm(d, axis=1); d /= l[:, None]; h = np_([rayo(ar, np_([0, 0.022, v[2]]) + q * 0.7, -q, 0.7) for v, q in zip(R, d)]); sale = np.where(np.isnan(h) | orilla, 0, 0.7 - h + 0.010 - l); sale = np.clip(sale, 0, 0.04).reshape(a, b)
        for _ in range(4): m = np.pad(sale, 1, mode="edge"); sale = np.maximum(sale, (m[:-2, 1:-1] + m[2:, 1:-1] + m[1:-1, :-2] + m[1:-1, 2:]) / 4)
        sale[:2] = 0; R = R + d * sale.reshape(-1, 1)
    R[-b:] = linea_abierta(R[-b:], 15); R = alisar(R, Fc, 3, 0.5, np.nonzero(quieta)[0]); u = np.linspace(0, 1, b); onda = (1 + np.sin(u * 62 + 1.4 * np.sin(u * 17))) * liso3(0.0, 0.10, np.minimum(u, 1 - u)); R = R + d * (0.0065 * liso3(0.30, 1.0, np.linspace(0, 1, a))[:, None] * onda[None]).reshape(-1, 1)      # pliegues que se abren hacia el ruedo
    R = R.reshape(a, b, 3); paño(p, R, mat, tono, dobla=(False, True), hilo=(0.75, 0.72, 0.62), grueso=0.0032, sucio=lambda P: 0.5 * liso3(1.20, 1.09, P[..., 2])); n = A.h.nombres
    W = p.h.pesos(R.reshape(-1, 3))                     # sigue del todo al brazo que tapa: si no, la manga la atraviesa al moverse
    for l in ("_l", "_r"):
        q = [i for i, x in enumerate(n) if x.endswith(l) and x.startswith(ANTEBRAZO)]; W[:, n.index("upperarm" + l)] += W[:, q].sum(1); W[:, q] = 0
    W = W.reshape(a, b, -1)
    for _ in range(25): m = np.pad(W, ((1, 1), (1, 1), (0, 0)), mode="edge"); W = (2 * W + m[:-2, 1:-1] + m[2:, 1:-1] + m[1:-1, :-2] + m[1:-1, 2:]) / 6
    W = p.h._cuatro(W.reshape(a * b, -1)); ve = Vecinos(R.reshape(-1, 3))
    for t in p.trozos[len(p.pesos):]: p.pesos.append(p.h._pasar(ve, W, t[0].astype(float)))
    return R.reshape(-1, 3), rejilla_abierta(a, b)

def capucha(p, A, mat, tono=(1.0, 1.0, 1.0)):
    """Capucha puesta: una tela doblada sobre la cabeza, con la costura atrás y pico."""
    h = A.h; a, b = 44, 121; th = np.linspace(0, np.pi, b)[None]; psi = (np.linspace(0, 1, a) * np.pi / 2)[:, None]; z = 1.462 + 0.338 * np.sin(th) ** 0.62; cu = np.interp(z, (1.462, 1.50, 1.58), (0.76, 0.84, 1.0)); xa = 0.121 * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** 0.55 * cu; ya = np.interp(z, (1.462, 1.52, 1.62, 1.80), (-0.072, -0.078, -0.098, -0.112)); yb = np.interp(z, (1.462, 1.50, 1.60, 1.70, 1.80), (0.082, 0.092, 0.128, 0.150, 0.158)); X = np.stack([xa * np.cos(psi) ** 0.85, ya + (yb - ya) * np.sin(psi), z + 0 * psi - 0.030 * np.sin(psi) ** 3 * np.sin(th) ** 4 + 0.012 * np.sin(np.pi * np.sin(psi)) * np.sin(th) ** 3], 2)
    id_ = np.arange(a * b).reshape(a, b); id_[-1] = np.minimum(id_[-1], id_[-1][::-1]); u, F = np.unique(id_.ravel()[rejilla_abierta(a, b)], return_inverse=True); F = F.reshape(-1, 4); lugar = np.searchsorted(u, id_); V_ = X.reshape(-1, 3)[u]; hc, inv = np.unique(h.cabeza_caras[::1], return_inverse=True); fijos = np.unique(np.concatenate([lugar[0], lugar[:, :3].ravel(), lugar[:, -3:].ravel()])); R = cae(V_, F, fijos, [A.choque(A.sin_brazos)], 40, 0.07, 0.14, sep=0.013); R = R[lugar]; paño(p, R, mat, tono, orillas=False, dobla=(True, False), hilo=(0.75, 0.72, 0.62), grueso=0.0016, ancho_dobla=0.014)
    k = p.trozos[len(p.pesos)][0]; C = afina(R[0][:, None], 2)[:, 0]; cano(p, C, np.full(len(C), 0.0050), mat, lambda P, g, s: np_(tono) * (0.92 + ondas(P, (30, 0.3), (90, 0.2)))[..., None], 14, (0.13, 0.13), None, (True, True), lambda P, g, s: 0.0008 * ondas(P, (60, 1))); C = afina(R[-1][: b // 2 + 1][:, None], 2)[:, 0]; n = h.nombres
    for t in p.trozos[len(p.pesos):]: P = t[0].astype(float); q = liso3(1.485, 1.575, P[:, 2]); W = np.zeros((len(P), len(n))); W[:, n.index("head")] = q; W[:, n.index("spine_03")] = 1 - q; p.pesos.append(W)

def broche(p, c, n):
    """Broche de latón que cierra la capa, con una cadena corta."""
    c, n = np_(c), np_(n) / np.linalg.norm(n); l = np.cross(n, [0, 0, 1.0]); l /= np.linalg.norm(l); v = np.cross(l, n); lat = lambda P, g, s: np_((0.62, 0.42, 0.17)) * (1 + ondas(P, (90, 0.7), (260, 0.5)))[..., None]; g = np.linspace(0, 2 * np.pi, 49)[:, None]
    cano(p, c + n * np.linspace(0, 0.0045, 6)[:, None], np_([0.0150, 0.0165, 0.0165, 0.0140, 0.0080, 0.001]), "laton", lat, 40); cano(p, c + n * 0.0030 + (l * np.cos(g) + v * np.sin(g)) * 0.0160, np.full(49, 0.0016), "laton", lat, 10, tapas=(False, False))
    for i in range(6): q = i * np.pi / 3; p.bulto(tuple(c + n * 0.0048 + (l * np.cos(q) + v * np.sin(q)) * 0.0100), (0.0040,) * 3, (0, 0, 0), "laton", (0.62, 0.42, 0.17), 1)

def catalejo(p, A, mallas):
    """Catalejo de latón y cuero, metido en el cinturón."""
    todo = junta_mallas(mallas); d = np_([-0.50, -0.866, 0]); e = np_([-0.10, -0.24, -1]); e /= np.linalg.norm(e); r = max(rayo(todo, (0, 0, z), d) for z in (0.90, 0.96, 1.02, 1.05)); o = np_([0, 0, 1.105]) + d * (r + 0.006); lat = lambda P, g, s: np_((0.62, 0.42, 0.17)) * (1 + ondas(P, (90, 0.5), (260, 0.5)))[..., None]; cu = lambda P, g, s: np_(CURTIDO) * (1 + ondas(P, (25, 0.4), (90, 0.3)))[..., None]
    def tramo(z, R, mat, tono): cano(p, o + e * np_(z)[:, None], R, mat, tono, 36, (0.25, 0.25))
    tramo((0, 0.003, 0.010, 0.013, 0.016, 0.070), (0.0125, 0.0165, 0.0165, 0.0140, 0.0135, 0.0135), "laton", lat); tramo((0.066, 0.068, 0.078, 0.080), (0.0150, 0.0175, 0.0175, 0.0165), "laton", lat); tramo((0.079, 0.081, 0.140, 0.205, 0.207), (0.0150, 0.0165, 0.0168, 0.0172, 0.0150), "cuero", cu); tramo((0.204, 0.206, 0.216, 0.220, 0.246, 0.250, 0.250), (0.0165, 0.0192, 0.0192, 0.0180, 0.0195, 0.0195, 0.0150), "laton", lat); p.cuelga(rigido=o + e * 0.06, saca=("thigh", *BRAZOS))

# ---------- cuero ----------
def caja_uv(X, F, N, metros):
    """Apoya la foto en cada cara según hacia dónde mira."""
    n = np.abs(N[F].mean(1)); eje = n.argmax(1); e = X[F]; return np.stack([np.where((eje == 0)[:, None], e[..., 1], e[..., 0]), np.where((eje == 2)[:, None], e[..., 1], e[..., 2])], 2) / metros
def cuero_sobre(p, X, F, N, color, extra=1.0, metros=0.25, mat="cuero"):
    k = extra * (1 + ondas(X, (7, 0.30), (30, 0.22), (110, 0.12))); T = np_(color) * np.broadcast_to(k, (len(X),))[:, None]; p.sumar(X, np.concatenate([T, 0 * T[:, :1]], 1), F, caja_uv(X, F, N, metros).reshape(-1, 2), mat, N)

def botas(p, A, alto=0.415):
    """Bota blanda: la pierna y el pie de la persona, engrosados y unidos (los dedos desaparecen), con suela cosida, vuelta y dos correas."""
    h = A.h; F = h.caras; z = h.zona
    for s, i, l in ((1, 0, "_l"), (-1, 1, "_r")):
        cen = h.P[F].mean(1); ok = (cen[:, 0] * s > 0) & (cen[:, 2] < alto + 0.045) & ~np.isin(z, (HUECO["muslo"][0], HUECO["muslo"][1])) & (z != HUECO["mano"][i]) & (z < 64); u, X, f, _ = recorte(h.P, F, h.uv, ok); N = normales(alisar(X, f, 6), f); to = np_(h.huesos["foot" + l][1]); X = X + N * np.interp(X[:, 2], (0, 0.05, 0.12, 0.30, 0.42), (0.0065, 0.0075, 0.0085, 0.0100, 0.0095))[:, None]; X[:, 2] = np.maximum(X[:, 2], X[:, 2].min() + 0.004); X[:, 2] += (0.015 - X[:, 2].min()) * liso3(0.30, 0.03, X[:, 2])
        m = bpy.data.meshes.new("bota"); m.from_pydata(X.tolist(), [], f.tolist()); import bmesh; b = bmesh.new(); b.from_mesh(m); bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary]); b.to_mesh(m); b.free(); o = bpy.data.objects.new("bota", m); bpy.context.scene.collection.objects.link(o); q = o.modifiers.new("r", "REMESH"); q.mode = "VOXEL"; q.voxel_size = 0.0036; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; X = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", X); X = X.reshape(-1, 3).astype(float); f = np.array([list(q.vertices) if len(q.vertices) == 4 else [*q.vertices, q.vertices[-1]] for q in e.polygons]); bpy.data.objects.remove(o)
        X = alisar(X, f, 14); d = np_(h.huesos["foot" + l][2]) - to; d[2] = 0; d /= np.linalg.norm(d); N = normales(X, f); av = (X - to) @ d; tob = bulbo(0.115, 0.055, X[:, 2]) + 0.55 * bulbo(0.25, 0.10, X[:, 2]); emp = bulbo(0.075, 0.035, av) * liso3(0.03, 0.06, X[:, 2]) * liso3(0.12, 0.07, X[:, 2]); w = perlin(X * [16, 16, 62] + s * 3); w2 = perlin(X * [30, 30, 95] + s * 9); X = X + N * (0.0052 * tob * (np.abs(w) * 2.2 - 0.5) + 0.0024 * tob * w2 + 0.0024 * emp * np.sin(av * 430 + 3 * w))[:, None]; X = alisar(X, f, 1, 0.5); ab = arbol(X, f); cx = X[X[:, 2] < 0.05][:, :2].mean(0)
        for v in np.nonzero(X[:, 2] < 0.085)[0]:      # la planta baja hasta la suela en todo el largo, también en el puente
            q = X[v]; x_, y_ = q[:2] + (cx - q[:2]) * 0.06; w0 = ab.ray_cast(Vector((x_, y_, -1)), Vector((0, 0, 1)), 1.2)[0]
            if w0 is not None and w0.z < 0.05: X[v, 2] -= (w0.z - 0.0150) * float(liso3(0.085, w0.z + 0.004, q[2]))
        X[:, 2] = np.maximum(X[:, 2], 0.0125)
        ok = (X[f][..., 2].max(1) < alto) & ~((N[f].mean(1)[:, 2] < -0.75) & (X[f][..., 2].max(1) < 0.016)); u, X, f, _ = recorte(X, f, np.zeros((len(f), 4, 2)), ok); N = normales(X, f); barro = liso3(0.13, 0.01, X[:, 2] + 0.05 * perlin(X * 25)); hondo = 1 - 0.55 * np.clip(0.25 - np.abs(perlin(X * [16, 16, 62] + s * 3)) * 2, 0, 1) * bulbo(0.115, 0.07, X[:, 2]); cuero_sobre(p, X, f, N, CURTIDO, hondo * (1 - 0.35 * barro)); p.cuelga(saca=("thigh",)); bot = arbol(X, f)
        # suela con vira cosida
        from mathutils.geometry import convex_hull_2d
        Q = X[X[:, 2] < 0.045][:, :2]; H = Q[convex_hull_2d([Vector(q) for q in Q])]; c = H.mean(0); g = np.linspace(0, 2 * np.pi, 121)[:-1]; ar = arbol(np.concatenate([np.column_stack([H, 0 * H[:, 0]]), np.column_stack([H, 0 * H[:, 0] + 1])]), np.array([[k, (k + 1) % len(H), (k + 1) % len(H) + len(H), k + len(H)] for k in range(len(H))])); r = rellena(np_([rayo(ar, (*c, 0.5), (math.cos(q), math.sin(q), 0)) for q in g])); D = np.stack([np.cos(g), np.sin(g)], 1); largo_ = ((D * r[:, None]) @ d[:2]); cost = np.abs((D * r[:, None]) @ np_([-d[1], d[0]])); r = r - 0.0045 * bulbo(-0.01, 0.045, largo_) * (cost > 0.015)
        for _ in range(4): r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4
        filas = [(-0.03, 0.0), (0.0, 0.0), (0.0022, 0.0015), (0.0030, 0.0060), (0.0022, 0.0082), (0.0034, 0.0092), (0.0050, 0.0130), (0.0042, 0.0165), (0.0008, 0.0172), (-0.012, 0.0172)]; S = np.array([[(c[0] + D[k][0] * (r[k] + a), c[1] + D[k][1] * (r[k] + a), zz) for k in range(120)] for a, zz in filas]); S = cierra(S); per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S[3], axis=0), axis=1))]); U = np.stack(np.broadcast_arrays(per[None] / 0.25, np.cumsum([0, .03, .003, .005, .003, .002, .004, .004, .004, .013])[:, None] / 0.25), 2); T = np_(CURTIDO2) * (0.75 + ondas(S, (40, 0.5), (130, 0.4)) + 0.45 * bulbo(4, 0.8, np.arange(10))[:, None] * -1)[..., None]; p.rejilla(S, U.reshape(-1, 2), np.concatenate([T, 0 * T[..., :1]], 2).reshape(-1, 4), "cuero", lambda q: Vector((q.x - c[0], q.y - c[1], (-1 if q.z < 0.004 else 1 if q.z > 0.0168 else 0)))); C = S[7]; puntadas(p, S[8] * 0.6 + S[7] * 0.4, np.tile((0, 0, 1.0), (121, 1)), 0.0070, 0.0005, HILO); p.cuelga(saca=("thigh",))
        # vuelta de arriba
        ro = np_(h.huesos["calf" + l][1]); ej = (to - ro) / (to - ro)[2]; pt = lambda zz: ro + ej * (zz - ro[2]); base_ = A.tubo(pt(alto + 0.02), pt(alto - 0.06), np.linspace(0, 1, 9), 72, 0.0); cc = np.stack([pt(alto + 0.02 - 0.08 * q) for q in np.linspace(0, 1, 9)])[:, None]; dir_ = base_ - cc; rad = np.linalg.norm(dir_, axis=2, keepdims=True); dir_ /= rad; g = np.linspace(-np.pi, np.pi, 72, endpoint=False); F0 = p.az.uniform(0, 50); V_ = [(0, 0.0085), (0, 0.0135), (1, 0.0190), (2, 0.0215), (3, 0.0225), (4, 0.0235), (5, 0.0245), (6, 0.0240)]; X = np.array([cc[k] + dir_[k] * (rad[k] + e_ + 0.0020 * np.sin(g * 3 + F0 + k * 0.3)[:, None] + 0.0016 * np.sin(g * 7 + F0)[:, None] * k / 6) + [0, 0, 0.006 * (q == 1)] + np_([0, 0, 1]) * (0.004 * np.sin(g * 2 + F0))[:, None] for q, (k, e_) in enumerate(V_)]); X = X + np.stack([np.zeros((8, 72))] * 2 + [ondas(X, (30, 0.004))], 2); tejido(p, cierra(X), "cuero", np_(CURTIDO) * 1.2, 0.25, dobla=(False, True), grueso=0.0014, hilo=HILO, ancho_dobla=0.008); p.cuelga(saca=("thigh",))
        for zz, an in ((0.315, 0.019), (0.150, 0.018)):          # correas
            c = pt(zz); C, Nn = aro(bot, c, (1, 0, 0), (0, -1, 0.10 if zz > 0.2 else 0.35), 90, 0.0004, lejos=0.2); cinta(p, C, Nn, an, 0.0030, color=CURTIDO2, cerrada=True, metros=0.25); k = int(np.argmax(C[:, 0] * s - C[:, 1] * 0.5)); hebilla(p, C[k] + Nn[k] * 0.0030, Nn[k], C[k + 1] - C[k - 1], 0.020, an * 1.35, 0.0017); p.cuelga(saca=("thigh",))

def brazales(p, A):
    h = A.h
    for s, l in ((1, "_l"), (-1, "_r")):
        co, mu = (np_(h.huesos[n + l][1]) for n in ("lowerarm", "hand")); t = np.linspace(0.36, 0.965, 16); X = A.tubo(co, mu, t, 72, np.interp(t, (0.36, 0.42, 0.9, 0.965), (0.0052, 0.0042, 0.0040, 0.0052))); c = X.mean(1, keepdims=True); X = X + (X - c) / np.linalg.norm(X - c, axis=2, keepdims=True) * (0.0022 * (np.abs(ondas(X, ((22, 22, 60), 1))) - 0.15))[..., None]; P, N = tejido(p, cierra(X), "cuero", CURTIDO, 0.25, dobla=(True, True), grueso=0.0015, hilo=HILO, ancho_dobla=0.007); e = (mu - co) / np.linalg.norm(mu - co); br = arbol(X.reshape(-1, 3), caras_tubo(16, 72)); a1 = np.cross(e, [0, 1.0, 0])
        # costura del cierre, con cordón cruzado
        k = int(np.argmax((P[P.shape[0] // 2] - P[P.shape[0] // 2].mean(0)) @ np_([s * 0.55, 0.35, 0]))) ; L = P[:, k]; Nl = N[:, k]; cinta(p, L[2:-2] + Nl[2:-2] * 0.0013, Nl[2:-2], 0.017, 0.0018, color=CURTIDO2, desgaste=0.8); D = np.gradient(L, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); Lat = np.cross(D, Nl); q = np.linspace(4, len(L) - 5, 9)
        for sg in (-1, 1): cuerda(p, suavizar(np_([L[int(v)] + Nl[int(v)] * (0.0052 + 0.0008 * sg) + Lat[int(v)] * 0.0115 * sg * (1 if i % 2 else -1) for i, v in enumerate(q)]), [0.0011] * 9, 0.004)[0], 0.0011, (0.50, 0.38, 0.22), 6)
        for v in (0.47, 0.84): C, Nn = aro(br, co + (mu - co) * v, a1, np.cross(e, a1), 80, 0.0016, lejos=0.15); cinta(p, C, Nn, 0.013, 0.0026, color=CURTIDO2, cerrada=True); j = int(np.argmax((C - C.mean(0)) @ np_([s * 0.8, -0.6, 0]))); hebilla(p, C[j] + Nn[j] * 0.0026, Nn[j], C[(j + 1) % 80] - C[j - 1], 0.015, 0.018, 0.0014)
        p.cuelga(saca=("hand", *DEDOS))

def faltriquera(p, c, tam, n, color=CURTIDO, inclina=0.0, cierre=True, tela=None):
    """Bolsa de cuero colgada: c es el centro de atrás, apoyado en la ropa; n, hacia dónde mira."""
    w, d, a = tam; n = np_(n); n[2] = 0; n /= np.linalg.norm(n); viejo = p.marco; p.marco = Matrix.Translation(Vector(c)) @ Matrix.Rotation(math.atan2(n[0], -n[1]), 4, "Z") @ Matrix.Rotation(inclina, 4, "Y"); F0 = p.az.uniform(0, 90); g = np.linspace(0, 2 * np.pi, 97); f = lambda q, e: np.sign(q) * np.abs(q) ** e
    v = np_([0.001, 0.30, 0.62, 0.86, 0.97, 1, 1.02, 1.04, 1.05, 1.04, 1.0, 0.96, 0.93, 0.90, 0.80, 0.5, 0.001]); z = np_([0, 0, 0.004, 0.012, 0.03, 0.07, 0.16, 0.30, 0.45, 0.60, 0.74, 0.86, 0.94, 0.98, 1.0, 1.005, 1.005]) - 0.5; P = np.array([np.stack([f(np.cos(g), 0.5) * w / 2 * q, -d / 2 - f(np.sin(g), 0.62) * d / 2 * q, 0 * g + zz * a], 1) for q, zz in zip(v, z)]); P = afina(P, 3); nn = P - P.mean(1, keepdims=True); nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9; P = P + nn * (ondas(P + F0, (26, 0.0060), (75, 0.0020)) * np.clip(np.linalg.norm(P[..., :2] - [0, -d / 2], axis=2) / (d * 0.3), 0, 1))[..., None]; X = P[:, :-1].reshape(-1, 3); Fq = caras_tubo(len(P), 96); N = normales(X, Fq)
    if (N * (X - [0, -d / 2, 0])).sum() < 0: Fq = Fq[:, ::-1]; N = -N
    cuero_sobre(p, X, Fq, N, color if tela is None else tela, mat="cuero" if tela is None else "lino", extra=1 - 0.25 * bulbo(0, a * 0.04, np.abs(X[:, 2]) - a * 0.48))
    # solapa: sale de atrás, pasa por arriba y cae al frente
    m = 40; k = np.linspace(0, 1, m); L = suavizar([(0, 0.001, a * 0.30), (0, 0.001, a * 0.49), (0, -d * 0.12, a * 0.535), (0, -d * 0.60, a * 0.540), (0, -d * 1.02, a * 0.50), (0, -d * 1.13, a * 0.36), (0, -d * 1.15, a * 0.10), (0, -d * 1.13, -a * 0.13)], [1] * 8, 0.004)[0]; m = len(L); s = np.linspace(0, 1, m); x = np.linspace(-1, 1, 41); an = w * 0.53 * np.where(s > 0.86, np.sqrt(np.clip(1 - ((s - 0.86) / 0.155) ** 2, 0.02, 1)) * 0.35 + 0.65 * np.clip(1 - (s - 0.86) * 0.9, 0, 1), 1); S = L[:, None] + np.stack([x[None] * an[:, None], 0.0045 * np.abs(x[None]) ** 3 * (s[:, None] > 0.4), 0 * x[None] + 0 * s[:, None]], 2); S = S + (ondas(S + F0, (30, 0.0030)) * (s[:, None] > 0.35))[..., None] * [0, -1, 0]; tejido(p, S, "cuero", np_(color) * 0.88, 0.25, tubo=False, fino=1, dobla=(False, False), grueso=0.0013); Nf = np.tile((0, -1.0, 0), (m, 1))
    dn = np.gradient(L, axis=0); dn /= np.linalg.norm(dn, axis=1, keepdims=True); Nl = np.cross([1.0, 0, 0], dn); Nl *= np.sign((Nl * (L - [0, -d / 2, 0])).sum())
    for sg in (-1, 1): puntadas(p, S[:, 20 + sg * 18] + Nl * 0.0014, Nl, 0.0058, 0.00042)
    puntadas(p, S[-2] + [0, -0.0014, 0.004], np.tile((0, -1.0, 0), (41, 1)), 0.0058, 0.00042)
    for xx in ((0,) if cierre is True else cierre or ()): i0 = int(m * 0.55); C = np.concatenate([L[i0:], L[-1:] + [0, 0.002, -a * 0.10], L[-1:] + [0, 0.004, -a * 0.20]]) + [xx * w, -0.0016, 0]; cinta(p, C, np.concatenate([Nl[i0:], Nl[-1:], Nl[-1:]]), min(0.018, w * 0.2), 0.0024, color=CURTIDO2); hebilla(p, L[int(m * 0.80)] + [xx * w, -0.0042, 0], (0, -1, 0), (0, 0, 1), min(0.022, w * 0.25), min(0.024, w * 0.28), 0.0016)
    p.marco = viejo

def junta_mallas(M): n = np.cumsum([0] + [len(P) for P, _ in M]); return arbol(np.concatenate([P for P, _ in M]), np.concatenate([np.asarray(F) + k for (_, F), k in zip(M, n)]))
def malla_tubo(P): return P[:, :-1].reshape(-1, 3), caras_tubo(P.shape[0], P.shape[1] - 1)

BOLSAS = ((2.05, 0.985, (0.125, 0.060, 0.130), 0.05), (-1.02, 0.995, (0.078, 0.044, 0.092), -0.06))
def correajes(p, A, mallas, lado=1, bolsas=BOLSAS, soga=True, cinto=0.0010, cruz=0.0015):
    """Cinturón, bandolera cruzada, bolsas y cuerda en la cadera. lado: de qué hombro sale la bandolera. bolsas: (ángulo desde el frente, altura, tamaño, inclinación)."""
    todo = junta_mallas(mallas); C, N = aro(todo, (0, 0, 1.049), (1, 0, 0), (0, -1, -0.05), 150, cinto, ancho=0.044); cinta(p, C, N, 0.044, 0.0042, color=CURTIDO, cerrada=True, metros=0.25); k = int(np.argmin(C[:, 1] + 5 * np.abs(C[:, 0]))); hebilla(p, C[k] + N[k] * 0.0044, N[k], (1, 0, 0), 0.050, 0.060, 0.0032)
    q = np.arange(k + 4, k + 21) % 150; C2 = C[q] + N[q] * 0.0046; C2[:, 2] -= np.linspace(0, 1, 17) ** 2 * 0.006; cinta(p, C2, N[q], np.r_[np.full(14, 0.040), 0.036, 0.026, 0.010], 0.0036, color=CURTIDO)
    for j in (3, 5, 7, 9): p.bulto(tuple(C2[j] + N[q[j]] * 0.0036), (0.0052, 0.0052, 0.0052), (0, 0, 0), "cuero", (0.012, 0.009, 0.007), 1)
    p.cuelga(saca=("thigh", *BRAZOS)); Cb, Nb = aro(todo, (0.02 * lado, 0.0, 1.24), (-0.135 * lado, 0, 0.185), (0, -1, 0), 170, cruz, ancho=0.036); cinta(p, Cb, Nb, 0.034, 0.0036, color=CURTIDO2, cerrada=True); j = int(np.argmin(Cb[:, 1] + 3 * np.abs(Cb[:, 2] - 1.20))); hebilla(p, Cb[j] + Nb[j] * 0.0038, Nb[j], Cb[j + 1] - Cb[j - 1], 0.034, 0.048, 0.0026); sigue(p, *ropa(A))
    def apoyo(ang, z, sale=0.002): d = np_([math.sin(ang), -math.cos(ang), 0]); r = max(rayo(todo, (0, 0, z + w), d) for w in (-0.05, 0, 0.05)); return np_([0, 0, z]) + d * (r + sale), d
    for ang, z, tam, inc in bolsas:
        c, d = apoyo(ang, z); faltriquera(p, c, tam, d, inclina=inc); l = np.cross(d, [0, 0, 1.0])
        for sg in (-1, 1): o = c + l * sg * tam[0] * 0.30; Q = np_([o + [0, 0, tam[2] * 0.30] + d * 0.002, o + [0, 0, tam[2] * 0.50] + d * 0.004, [*(o[:2] + d[:2] * 0.013), 1.052], [*(o[:2] + d[:2] * 0.012), 1.074], [*(o[:2] - d[:2] * 0.004), 1.077]]); Q = suavizar(Q, [1] * 5, 0.004)[0]; cinta(p, Q, np.tile(d, (len(Q), 1)), 0.016, 0.0024, color=CURTIDO2)
        p.cuelga(rigido=c, saca=("thigh", *BRAZOS))
    if not soga: return
    c, d = apoyo(-1.95, 0.955, 0.012); l = np.cross(d, [0, 0, 1.0])
    for i in range(4):                                # cuerda enrollada
        g = np.linspace(0, 2 * np.pi, 70); cuerda(p, c + d * (0.006 + 0.0085 * (i % 2) + 0.004 * i) + l * (np.cos(g) * (0.052 + 0.004 * i) + 0.004 * i)[:, None] + np_([0, 0, 1]) * (np.sin(g) * (0.082 - 0.003 * i) + 0.006 * np.sin(2 * g + i))[:, None], 0.0050, pelos=70)
    g = np.linspace(0, 2 * np.pi * 4, 130); cuerda(p, c + d * (0.018 + 0.017 * np.cos(g))[:, None] + l * (0.018 * np.sin(g))[:, None] + np_([0, 0, 1]) * (0.058 + 0.034 * g / g[-1])[:, None], 0.0042, pelos=60); p.cuelga(rigido=c, saca=("thigh", *BRAZOS))

def palo_forma(p, largo=1.09):
    """Relieve y tono de una rama descortezada, con nudos."""
    F1 = p.az.uniform(0, 90); nudos = p.az.uniform(0.08, 0.95, 6)
    ab = lambda P, g, s_: 0.0011 * perlin((P * [150, 150, 9] + F1).reshape(-1, 3)).reshape(P.shape[:2]) + 0.0009 * ondas(P + F1, (45, 1)) + 0.0032 * sum(bulbo(q, 0.010, s_ / largo) * bulbo(1, 0.5, np.cos(g - q * 40)) for q in nudos); pal = lambda P, g, s_: np_(MADERA_PALO) * (1 + 0.5 * perlin((P * [170, 170, 10] + F1).reshape(-1, 3)).reshape(P.shape[:2]) + ondas(P, (14, 0.25)))[..., None] * (1 - 0.5 * sum(bulbo(q, 0.007, s_ / largo) * bulbo(1, 0.4, np.cos(g - q * 40)) for q in nudos))[..., None]
    return ab, pal
def ata_en(p, o, eje, r, vueltas, gr=0.0034): eje = np_(eje) / np.linalg.norm(eje); u = np.cross(eje, [0.2, 1, 0.1]); u /= np.linalg.norm(u); v = np.cross(eje, u); g = np.linspace(0, vueltas * 2 * np.pi, vueltas * 30); cuerda(p, np_(o) + (u * np.cos(g)[:, None] + v * np.sin(g)[:, None]) * (r + gr) + eje * ((g / g[-1] - 0.5) * vueltas * gr * 1.95)[:, None], gr, pelos=25)

def manta(p, c, L_=0.33, rr=0.052, lana=(0.42, 0.33, 0.25)):
    """Manta de lana enrollada, con dos correas."""
    c = np_(c); x = np.linspace(-L_ / 2, L_ / 2, 40); F0 = p.az.uniform(0, 90); aprieta = lambda v: 1 - 0.16 * bulbo(0.095, 0.016, np.abs(v)); color = lambda P, g, s_: np_(lana) * (1 + ondas(P, (9, 0.3), (40, 0.25)))[..., None] * (1 - 0.45 * (np.abs(np.abs(P[..., 0]) - L_ * 0.40) < 0.008))[..., None]
    cano(p, np.stack([x, c[1] + 0 * x, c[2] + 0.004 * np.sin(x * 9)], 1), rr * aprieta(x), "lana", color, 72, (0.13, 0.13), None, (False, False), lambda P, g, s_: 0.0035 * ondas(P + F0, (28, 1)) + 0.0045 * liso3(0.30, 0.0, np.abs(((g + 1.2) % (2 * np.pi)) - np.pi)) - 0.002)
    for s in (-1, 1):                                 # la espiral de las puntas
        g = np.linspace(0, 2 * np.pi * 4.2, 230); ra = 0.006 + (rr - 0.010) * g / g[-1]; C = np.stack([np.full(230, s * (L_ / 2 - 0.004)), c[1] + ra * np.cos(g), c[2] + ra * np.sin(g)], 1); cano(p, C, np.full(230, 0.0050), "lana", tuple(np_(lana) * 0.95), 12, (0.13, 0.13), None, (True, True), lambda P, g_, s_: 0.0008 * ondas(P, (90, 1)))
        cc = np_([s * 0.095, c[1], c[2]]); g = np.linspace(0, 2 * np.pi, 61); Nn = np.stack([0 * g, np.cos(g), np.sin(g)], 1); cinta(p, cc + Nn * (rr * 0.84 + 0.0035), Nn, 0.020, 0.0030, color=CURTIDO2, cerrada=True); k = 12; hebilla(p, cc + Nn[k] * (rr * 0.84 + 0.0068), Nn[k], np.cross(Nn[k], [1.0, 0, 0]), 0.024, 0.028, 0.0017)

def tirantes(p, A, todo, arriba, abajo, alto=0.0022, tapa=None):
    """Del bulto de la espalda, por encima del hombro, por el pecho y bajo el brazo. arriba y abajo: dónde se agarran, del lado +x."""
    arriba, abajo = np_(arriba), np_(abajo); p.cuelga(de="spine_03"); R, W = ropa(A); esp = p.h.nombres.index("spine_03")
    for s in (-1, 1):
        C1, N1 = aro(todo, (s * 0.118 * A.h.r["hombros"], 0.0, 1.27), (0, -1, 0), (0, 0, 1), 160, alto, ancho=0.03); g = np.degrees(np.arctan2(C1[:, 2] - 1.27, -C1[:, 1])); q = np.nonzero((g[:-1] > -28) & (g[:-1] < 158))[0]; q = q[np.argsort(-g[q])]; C2, N2 = aro(todo, (0, 0, 1.115), (1, 0, 0), (0, -1, 0.35), 160, alto, ancho=0.03); h2 = np.degrees(np.arctan2(C2[:, 0] * s, -C2[:, 1])); q2 = np.nonzero((h2[:-1] > 52) & (h2[:-1] < 142))[0]; q2 = q2[np.argsort(h2[q2])]
        pts = np.concatenate([[arriba * np_([s, 1, 1])], C1[q][3::7], C2[q2][3::9], [abajo * np_([s, 1, 1])]]); C = suavizar(pts, [1] * len(pts), 0.006)[0]; N = []
        for v in C: o, n, _, _ = todo.find_nearest(Vector(v)); e = v - np_(o); n = np_(n); N.append(n if n @ (v - [0, 0, v[2]]) > -0.02 or v[2] > 1.4 else -n)
        N = np_(N)
        for _ in range(12): N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4
        N /= np.linalg.norm(N, axis=1, keepdims=True); an = np.interp(np.linspace(0, 1, len(C)), (0, 0.55, 0.75, 1), (0.036, 0.036, 0.022, 0.022)); k = int(len(C) * 0.60); d = 0 if tapa is None else int(np.argmax(C[:, 2])) + int(np.argmax(C[int(np.argmax(C[:, 2])):, 2] < tapa)); cinta(p, C[d:], N[d:], an[d:], 0.0042, color=CURTIDO)      # tapa: por encima de esa altura lo cubre la capa y no se hace
        hebilla(p, C[k] + N[k] * 0.0044, N[k], C[k + 1] - C[k - 1], 0.030, 0.040, 0.0022)
        def firme(X, w): q = liso3(0.02, 0.10, X[:, 1])[:, None]; w = w * (1 - q); w[:, esp] += q[:, 0]; return w
        sigue(p, R, W, firme)                         # por el pecho sigue a la ropa; atrás queda firme con el bulto

def vara(p, V0, V1, atada):
    """Vara con el farol colgado del travesaño. atada: (altura, punto al que la sujeta una cuerda)."""
    V0, V1 = np_(V0), np_(V1); ata = lambda *q: ata_en(p, *q); t = np.linspace(0, 1, 120)[:, None]; C = V0 + (V1 - V0) * t + np.stack([0.006 * np.sin(t[:, 0] * 7), 0.005 * np.sin(t[:, 0] * 5 + 1), 0 * t[:, 0]], 1); ab, pal = palo_forma(p)
    cano(p, C, np.linspace(0.0150, 0.0118, 120), "madera", pal, 40, (0.5, 2.0), None, (True, True), ab); B0, B1 = np_([0.222, 0.250, 1.968]), np_([0.398, -0.045, 2.052]); t = np.linspace(0, 1, 50)[:, None]; cano(p, B0 + (B1 - B0) * t + np_([0, 0, 0.006]) * np.sin(t * 3.1), np.linspace(0.0108, 0.0085, 50), "madera", pal, 32, (0.5, 2.0), None, (True, True), lambda P, g, s_: 0.6 * ab(P, g, s_))
    e = V1 - V0; cruce = V0 + e * ((1.985 - V0[2]) / e[2]); ata(cruce - np_([0, 0, 0.018]), e, 0.0135, 4); ata(cruce + np_([0, 0, 0.022]), e, 0.0130, 3); ata(cruce * 0.5 + (B0 + (B1 - B0) * 0.13) * 0.5, np_([0.9, 0.5, 0.75]), 0.0225, 3)
    for z_, a_ in atada: o = V0 + e * ((z_ - V0[2]) / e[2]); ata(o, e, 0.0150, 5); q = np.linspace(0, 1, 24)[:, None]; cuerda(p, o + (np_(a_) - o) * q + np_([0.012, 0.012, -0.004]) * np.sin(q * np.pi), 0.0032, pelos=8)
    viejo = p.marco; p.marco = Matrix.Translation((0.385, -0.01, 0)); arriba = jaula(p, 0, 1.745, 0.052); p.marco = viejo; o = B0 + (B1 - B0) * ((0.385 - B0[0]) / (B1[0] - B0[0])); z1, z0 = arriba - 0.004, o[2] + 0.002; n = max(2, round((z0 - z1) / 0.020)); l = (z0 - z1) / n; ata(o, B1 - B0, 0.0092, 3, 0.0022)
    for i in range(n): argolla(p, (0.385, -0.01, z1 + l * (i + 0.5)), (1, 0, 0) if i % 2 else (0, 1, 0), (0, 0, 1), 0.0055, l / 2 + 0.0026, 0.0018)

def espalda(mallas): return max(P[(np.abs(P[:, 0]) < 0.12) & (P[:, 2] > 1.05) & (P[:, 2] < 1.27), 1].max() for P in (np.asarray(m[0]) for m in mallas) if ((np.abs(P[:, 0]) < 0.12) & (P[:, 2] > 1.05) & (P[:, 2] < 1.27)).any()) + 0.004
def equipo(p, A, mallas, capa_=None):
    """Morral de lona con tapa de cuero, manta enrollada, y el farol en una vara por encima del hombro. Rígido, colgado de `spine_03`. LUZ es el mismo punto que en equipo.py."""
    todo = junta_mallas(mallas); y1 = espalda(mallas); y0 = max(y1, espalda([capa_])) if capa_ else y1; zc = 1.150; w, d, a = 0.285, 0.135, 0.270
    faltriquera(p, (0, y0, zc), (w, d, a), (0, 1, 0), color=CURTIDO, cierre=(-0.27, 0.27), tela=(0.52, 0.44, 0.29))
    for s in (-1, 1): faltriquera(p, (s * w * 0.505, y0 + d * 0.52, zc - 0.055), (0.090, 0.036, 0.115), (s, 0.0001, 0), color=CURTIDO2)
    manta(p, (0, y0 + 0.068, zc + a / 2 + 0.066)); tirantes(p, A, todo, (0.085, y1 + 0.012, zc + a * 0.44), (w * 0.42, y1 + 0.012, zc - a * 0.40), tapa=1.235 if capa_ else None)
    vara(p, (0.158, y0 + 0.112, 0.965), (0.250, 0.200, 2.045), [(z, (w * 0.44, y0 + d * 0.70, z - 0.006)) for z in (1.045, 1.235)]); p.cuelga(de="spine_03")

def armazon(p, A, mallas):
    """El equipo del fuerte: armazón de palos atados, con fardo de lona, manta y la vara del farol amarrada a un larguero."""
    todo = junta_mallas(mallas); y0 = espalda(mallas) + 0.018; ab, pal = palo_forma(p); cuero_ = (0, 0, 0)
    def palo(a, b, r=0.0145): t = np.linspace(0, 1, 60)[:, None]; a, b = np_(a), np_(b); cano(p, a + (b - a) * t + np.stack([0.0025 * np.sin(t[:, 0] * 6 + a[2] * 9), 0.0025 * np.sin(t[:, 0] * 5 + a[0] * 30), 0 * t[:, 0]], 1), np.linspace(r * 1.06, r * 0.95, 60), "madera", pal, 32, (0.5, 2.0), None, (True, True), ab)
    larg = lambda s, z: np_([s * (0.160 - 0.013 * (z - 0.86) / 0.8), y0 + 0.016 + 0.015 * (z - 0.86) / 0.8, z])
    for s in (-1, 1): palo(larg(s, 0.845), larg(s, 1.665), 0.0165)
    for z in (0.950, 1.180, 1.420, 1.605):
        palo(larg(-1, z) + [-0.040, 0.027, 0], larg(1, z) + [0.040, 0.027, 0], 0.0125)
        for s in (-1, 1): o = larg(s, z) + [0, 0.013, 0]; ata_en(p, o, (1, 0.2, 1), 0.0215, 3, 0.0030); ata_en(p, o, (1, -0.2, -1), 0.0215, 3, 0.0030)
    for s in (-1, 1): palo(larg(s, 0.885) + [s * 0.027, -0.012, 0], (s * 0.187, y0 + 0.255, 0.885), 0.0125); palo((s * 0.213, y0 + 0.225, 0.872), larg(s, 1.120) + [s * 0.052, 0.0, 0], 0.0095); ata_en(p, larg(s, 0.885) + [s * 0.013, 0, 0], (0, 1, 1), 0.0200, 4, 0.0030)
    palo((-0.225, y0 + 0.230, 0.911), (0.225, y0 + 0.230, 0.911), 0.0125)
    for s in (-1, 1): ata_en(p, (s * 0.187, y0 + 0.230, 0.898), (1, 1, 0.4), 0.0200, 4, 0.0030)
    for y in (0.075, 0.150): palo((-0.205, y0 + y, 0.909), (0.205, y0 + y, 0.909), 0.0110)
    faltriquera(p, (0, y0 + 0.056, 1.118), (0.290, 0.165, 0.385), (0, 1, 0), color=CURTIDO, cierre=(-0.27, 0.27), tela=(0.46, 0.35, 0.22)); manta(p, (0, y0 + 0.125, 1.398), 0.40, 0.060, (0.50, 0.44, 0.34))
    tirantes(p, A, todo, (0.100, y0 + 0.020, 1.420), (0.150, y0 + 0.012, 0.965), 0.0100); vara(p, (0.197, y0 + 0.030, 0.900), (0.250, max(0.200, y0 + 0.02), 2.045), [(z, larg(1, z)) for z in (1.06, 1.30, 1.53)]); p.cuelga(de="spine_03")

def vincha(p, A, mat, z=1.705):
    h = A.h; ar = arbol(h.C, h.cabeza_caras); q = np.linspace(-1, 1, 7); X = []; F0 = 3.0
    for i, w in enumerate(q):
        C, N = aro(ar, (0, -0.055, z + w * 0.0130 - 0.002), (1, 0, 0), (0, -1, 0.02), 130, 0.0); g = np.linspace(0, 2 * np.pi, 131); X.append(C + N * (0.0052 - 0.0016 * abs(w) ** 3 + 0.0015 * np.sin(w * 5 + np.sin(g * 3 + F0) * 1.8) + 0.0010 * np.sin(g * 9 + w * 4))[:, None] + np_([0, 0, 1]) * (0.0025 * np.sin(g * 2 + F0))[:, None])
    X = np.array(X)[::-1]; X[:, -1] = X[:, 0]; tejido(p, X, mat, (0.95, 0.95, 0.95), 0.13, dobla=(False, False), grueso=0.0012); at = X[3][int(np.argmax(X[3][:, 1]))]; n = np_([0, 1.0, 0]); g = np.linspace(0, 2 * np.pi, 60); nudo = at + n * 0.006 + np.stack([0.013 * np.sin(g), 0.004 * np.cos(g * 2), 0.010 * np.sin(2 * g)], 1); cano(p, nudo, np.full(60, 0.0068), mat, lambda P, g_, s: (0.85 + ondas(P, (50, 0.5)))[..., None] * np.ones(3), 16, (0.13, 0.13), None, (False, False), lambda P, g_, s: 0.0014 * np.sin(g_ * 4 + s * 60))
    for sg, l in ((-1, 0.165), (1, 0.125)):
        t = np.linspace(0, 1, 16)[:, None]; w = np.linspace(-1, 1, 7)[None]; caida_ = at + n * 0.010 + np_([sg * 0.030, 0.026, -l]) * t + np_([sg * 0.010, 0.020, 0.010]) * np.sin(t * 3); S = caida_[:, None] + np.stack([w * (0.008 + 0.009 * t ** 0.5), 0.006 * np.sin(w * 2.4 + t * 5 + sg) * (0.3 + t), 0.004 * np.sin(w * 2 + t * 4)], 2); S[..., 2] -= 0.010 * (w * sg) * (t > 0.99); tejido(p, S, mat, (0.9, 0.9, 0.9), 0.13, tubo=False, dobla=(False, True), ancho_dobla=0.006, hilo=(0.75, 0.72, 0.62))
    p.cuelga(de="head")

for _n in aligerar.TOPES.keys() | aligerar.PELOS.keys():
    if _n in globals(): globals()[_n] = aligerar.marcada(_n, globals()[_n])

SEXO = {"rapido": "hombre", "fuerte": "hombre", "ojo": "mujer"}
def vestir(n="rapido", con_equipo=False):
    r = dict(RASGOS[n]); r["brazo"] = {"rapido": -9, "fuerte": -5, "ojo": -8}[n]; r["capa"] = n == "ojo"; h = traer(r, SEXO[n], cara=CARAS[n]); A = Armario(h); tinte = lineal(r["color"], 1.0)
    material_corredor.tonos = {"piel": tuple(q / 0.8 for q in r["piel"]), "pelo": tuple(q / 0.25 for q in r["pelo"]), "prenda": tuple(min(1, q * 0.95) for q in tinte)}
    if n == "ojo": material_corredor.tonos["prenda"] = tuple(0.62 * q + 0.38 * w for q, w in zip(material_corredor.tonos["prenda"], (0.13, 0.15, 0.09))); material_corredor.tonos["pelo"] = tuple(q * k for q, k in zip(material_corredor.tonos["pelo"], (0.50, 0.42, 0.40)))
    p = Corredor(h, "corredor-detallado-" + n, {"rapido": 81, "fuerte": 82, "ojo": 83}[n]); mallas = PRENDAS[n](p, A, r); q = None
    if con_equipo: q = Corredor(h, "equipo-detallado-" + n, 221); armazon(q, A, mallas) if n == "fuerte" else equipo(q, A, mallas, getattr(p, "capa", None))
    return p, h, r, q
CARAS = {"fuerte": [((0.033, -0.142, 1.6605), (0.017, 0.02, 0.0042), (0, 0, -0.0016)), ((0.017, -0.158, 1.622), (0.010, 0.016, 0.011), (0.0030, -0.0012, 0)), ((0.0, -0.170, 1.640), (0.011, 0.016, 0.018), (0, -0.0022, 0)), ((0.058, -0.070, 1.553), (0.030, 0.045, 0.030), (0.0060, 0, -0.0015)), ((0.0, -0.160, 1.560), (0.026, 0.018, 0.015), (0, -0.0040, -0.0020)), ((0.026, -0.148, 1.684), (0.022, 0.016, 0.008), (0, -0.0028, -0.0010)), ((0.012, -0.158, 1.590), (0.018, 0.012, 0.010), (0.0010, -0.0018, 0))],
         "ojo": [((0.033, -0.142, 1.6605), (0.017, 0.02, 0.0042), (0, 0, -0.0010)), ((0.056, -0.075, 1.548), (0.030, 0.045, 0.030), (-0.0020, 0, 0))],
         "rapido": [((0.033, -0.142, 1.6605), (0.017, 0.02, 0.0042), (0, 0, -0.0016)), ((0.056, -0.075, 1.548), (0.030, 0.045, 0.030), (-0.0030, 0, 0)), ((0.0, -0.165, 1.572), (0.022, 0.012, 0.013), (0, -0.0012, 0)), ((0.045, -0.115, 1.610), (0.018, 0.022, 0.018), (0.0008, -0.0014, 0))]}

def rapido(p, A, r):
    h = A.h; cabeza(p, h, 1, hombros=0.108); ojos(p, h); cejas_y_pestanas(p, h); manos(p, h); melena(p, h, banda=(1.705, 0.013, 0.0)); lin = (0.80, 0.70, 0.54)
    pantalon(p, A, (0.33, 0.265, 0.20)); tun, falda = tunica(p, A, "prenda", 0.80); camisa(p, A, lin, tun); panuelo(p, A, "prenda", tun); vincha(p, A, "prenda"); M = [tun, malla_tubo(falda)]; correajes(p, A, M); brazales(p, A); botas(p, A); return M

def fuerte(p, A, r):
    h = A.h; cabeza(p, h, 2, barba=0.95, hombros=0.125); ojos(p, h, (0.030, 0.014, 0.007), 2); cejas_y_pestanas(p, h, sem=2); manos(p, h, 2, 1.40); melena(p, h, n=26000, largo=(0.009, 0.017), volumen=0.0075, sem=2, mecha=0.45)
    pantalon(p, A, (0.27, 0.205, 0.15)); tun, falda = tunica(p, A, "prenda", 0.74); mangas(p, A, "prenda", (0.84, 0.84, 0.84), tun); panuelo(p, A, "prenda", tun, sem=4); cha = chaleco(p, A, tun); M = [tun, malla_tubo(falda), cha]
    correajes(p, A, M, -1, ((0.80, 0.985, (0.098, 0.046, 0.112), 0.04), (-0.78, 0.990, (0.084, 0.042, 0.096), -0.04)), False, 0.0062, 0.0074); brazales(p, A); botas(p, A); return M

def ojo(p, A, r):
    h = A.h; cabeza(p, h, 3, barba=0.0, base_="mujer"); ojos(p, h, (0.030, 0.062, 0.040), 3); cejas_y_pestanas(p, h, sem=3); manos(p, h, 3, 1.40); melena(p, h, n=26000, largo=(0.030, 0.055), volumen=0.011, sem=3, donde=lambda f: f[:, 1] < -0.01); verde = (0.70, 0.70, 0.70)
    pantalon(p, A, (0.24, 0.235, 0.19)); tun, falda = tunica(p, A, "prenda", 0.70); man = mangas(p, A, "lino", (0.80, 0.70, 0.54), tun, tapada=0.62); M = [tun, malla_tubo(falda)]; correajes(p, A, M, 1, ((2.02, 0.950, (0.150, 0.060, 0.140), 0.03),), False, 0.0055, 0.0040); catalejo(p, A, M); brazales(p, A); botas(p, A)
    cinchas = []                                       # por donde pasan los tirantes del morral, para que la capa los cubra
    for s in (-1, 1): C1, _ = aro(junta_mallas(M), (s * 0.118 * h.r["hombros"], 0.0, 1.27), (0, -1, 0), (0, 0, 1), 160, 0.0085, ancho=0.03); cinchas.append((np.stack([C1 + [x, 0, 0] for x in (-0.020, 0.0, 0.020)]).reshape(-1, 3), rejilla_abierta(3, len(C1))))
    cap = capa(p, A, "prenda", [tun, *man, M[1], A.choque(), *cinchas], (0.72, 0.68, 0.60)); capucha(p, A, "prenda", (0.72, 0.68, 0.60)); V_ = cap[0].reshape(-1, 150, 3); broche(p, (V_[2, 0] + V_[2, -1]) / 2 + [0, -0.004, 0], (0, -1, 0.35)); p.cuelga(de="spine_03"); p.capa = cap; return M
PRENDAS = {"rapido": rapido, "fuerte": fuerte, "ojo": ojo}

def armar(p, h, r, nombre, equipo_=None):
    """Malla con esqueleto. Todo se agranda aquí con la altura del corredor."""
    o = p.terminar(); k = r["alto"]; W = np.concatenate(p.pesos); m = o.data; c = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", c); m.vertices.foreach_set("co", c * k); assert len(W) == len(m.vertices)
    d = bpy.data.armatures.new("Esqueleto-" + nombre); a = bpy.data.objects.new("Esqueleto-" + nombre, d); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode="EDIT")
    todos = {**h.huesos, "carga": huesos(r)["carga"]}
    for n, (padre, i, f) in todos.items():
        b = d.edit_bones.new(n); b.head, b.tail = Vector(i) * k, Vector(f) * k
        if padre: b.parent = d.edit_bones[padre]
    bpy.ops.object.mode_set(mode="OBJECT"); W = np.round(W * 250) / 250
    for j, n in enumerate(h.nombres):
        g = o.vertex_groups.new(name=n); w = W[:, j]
        i = np.nonzero(w > 0)[0]; i = i[np.argsort(w[i], kind="stable")]; corte = np.nonzero(np.diff(w[i]))[0] + 1
        for q in np.split(i, corte):
            if len(q): g.add(q.tolist(), float(w[q[0]]), "REPLACE")
    o.parent = a; q = o.modifiers.new("esqueleto", "ARMATURE"); q.object = a
    if equipo_:
        e = equipo_.terminar(); c = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get("co", c); e.data.vertices.foreach_set("co", c * k); e.vertex_groups.new(name="spine_03").add(range(len(c) // 3), 1.0, "REPLACE"); e.parent = a; q = e.modifiers.new("esqueleto", "ARMATURE"); q.object = a
    for b in a.pose.bones: b.rotation_mode = "QUATERNION"
    return (a, o, e) if equipo_ else (a, o)

def canasta(p):
    """Lo que trae del laberinto: mimbre tejido, con asas y piedras. Mismo lugar que en corredores.py; cuelga del hueso `carga`."""
    o = np_([0, -0.37, 1.04]); az = p.az; perfil = lambda z: (np.interp(z, (0, 0.03, 0.12, 0.23), (0.142, 0.155, 0.186, 0.205)), np.interp(z, (0, 0.03, 0.12, 0.23), (0.120, 0.132, 0.156, 0.170))); K = 34; mimbre = lambda k: (lambda P, g, s: np_((0.60, 0.42, 0.22)) * k * (1 + ondas(P, (12, 0.35), (60, 0.35)))[..., None]); g = np.linspace(0, 2 * np.pi, K * 6 + 1); filas = np.arange(0.006, 0.222, 0.0072)
    for i, z in enumerate(filas): a, b = perfil(z); f = 0.0042 * np.cos(g * K / 2 + np.pi * i); f[-1] = f[0]; cano(p, o + np.stack([(a + f) * np.cos(g), (b + f) * np.sin(g), z + 0.0009 * np.sin(g * 5 + i)], 1), np.full(len(g), 0.0040), "lino", mimbre(az.uniform(0.75, 1.15)), 8, (0.1, 0.1), None, (False, False))
    for k in range(K): w = 2 * np.pi * (k + 0.5) / K; zz = np.linspace(-0.004, 0.236, 12); a, b = perfil(zz); cano(p, o + np.stack([a * np.cos(w), b * np.sin(w), zz], 1), np.full(12, 0.0034), "lino", mimbre(0.8), 8, (0.1, 0.1))
    for m in range(3): a, b = perfil(0.23); h = np.linspace(0, 2 * np.pi, 241); q = h * 24 + m * 2.094; cano(p, o + np.stack([(a + 0.006 * np.cos(q)) * np.cos(h), (b + 0.006 * np.cos(q)) * np.sin(h), 0.234 + 0.006 * np.sin(q)], 1), np.full(241, 0.0050), "lino", mimbre(0.95), 9, (0.1, 0.1), None, (False, False))
    for s in (-1, 1): h = np.linspace(0, np.pi, 40); cuerda(p, o + np.stack([s * (0.200 + 0.030 * np.sin(h)), 0.055 * np.cos(h), 0.215 - 0.030 * np.sin(h)], 1), 0.0075, pelos=50)
    r, u = np.meshgrid(np.linspace(0.001, 1, 8), np.linspace(0, 2 * np.pi, 41), indexing="ij"); p.rejilla(o + np.stack([r * 0.142 * np.cos(u), r * 0.12 * np.sin(u), 0.004 + 0 * r], 2), np.stack([r * np.cos(u), r * np.sin(u)], 2).reshape(-1, 2), np.ones((r.size, 4)) * [0.35, 0.24, 0.13, 0], "lino", (0, 0, 1))
    from piedras import roca
    for x, y, z, d in ((-0.085, -0.02, 0.150, 0.066), (0.075, -0.045, 0.155, 0.070), (0.015, 0.065, 0.150, 0.064), (-0.015, -0.015, 0.205, 0.062), (0.105, 0.050, 0.160, 0.050), (-0.060, 0.070, 0.165, 0.048), (0.0, -0.085, 0.155, 0.052), (0.0, 0.0, 0.085, 0.10)): p.bulto(tuple(o + [x, y, z]), (d * 1.9, d * 1.6, d * 1.35), tuple(az.uniform(0, 3, 3)), "piedra", tuple(np_([0.80, 0.76, 0.68]) * az.uniform(0.75, 1.1)), 3)
    p.cuelga(de="spine_01")

# ---------- movimientos ----------
def escena(ancho, alto, muestras=24):
    e = bpy.context.scene; e.render.engine = "CYCLES"; e.cycles.device = "CPU"; e.cycles.samples = muestras; e.cycles.use_denoising = True; w = bpy.data.worlds.new("w"); w.use_nodes = True; f = w.node_tree.nodes["Background"]; f.inputs[0].default_value = (0.42, 0.50, 0.60, 1); f.inputs[1].default_value = 0.55; e.world = w
    for pos, en, tam, col in (((2.2, -3.0, 3.4), 190, 0.9, (1, 0.89, 0.76)), ((-2.6, 1.6, 2.6), 110, 1.2, (0.72, 0.84, 1)), ((-2.0, -2.6, 1.4), 25, 2.0, (1, 0.95, 0.9))): l = bpy.data.lights.new("l", "AREA"); l.energy, l.size, l.color = en, tam, col; k = bpy.data.objects.new("l", l); k.location = pos; k.rotation_euler = (Vector((0, 0, 1.15)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); e.collection.objects.link(k)
    bpy.ops.mesh.primitive_plane_add(size=30); s = bpy.data.materials.new("piso"); s.use_nodes = True; s.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.15, 0.13, 1); s.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9; bpy.context.object.data.materials.append(s); e.view_settings.view_transform = "AgX"; e.view_settings.look = "AgX - Medium High Contrast"; e.view_settings.exposure = 0.15; e.render.resolution_x, e.render.resolution_y = ancho, alto
def foto(ruta, pos, mira, lente):
    e = bpy.context.scene; c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); e.collection.objects.link(o); e.camera = o; o.location = pos; o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); c.lens = lente; e.render.filepath = ruta; bpy.ops.render.render(write_still=True)

def hacer(n, nivel="cerca", sombra=0.62):
    """Abre el corredor armado, con esqueleto. La primera vez, o si cambió el código, hace el modelo entero y sus tres niveles, y los guarda en la carpeta temporal."""
    aqui = os.path.dirname(os.path.abspath(__file__)); clave = hashlib.md5(b"".join(open(os.path.join(aqui, q), "rb").read().split(b"# ---------- salida")[0] for q in ("aligerar.py", "corredores.py", "cuerpo_detallado.py", "corredores_detallados.py", "luces_detalladas.py")) + n.encode()).hexdigest()[:12]; ruta = os.path.join(tempfile.gettempdir(), f"claro-corredor-{n}-{clave}.blend"); r = dict(RASGOS[n]); r["brazo"] = {"rapido": -9, "fuerte": -5, "ojo": -8}[n]; r["capa"] = n == "ojo"
    if not os.path.exists(ruta):
        p, h, r, q = vestir(n, True); a, o, e = armar(p, h, r, n, q); c = Corredor(h, "canasta-detallada", 222); canasta(c); k = c.terminar(); v = np.empty(len(k.data.vertices) * 3, np.float32); k.data.vertices.foreach_get("co", v); k.data.vertices.foreach_set("co", v * r["alto"]); H = [*h.nombres, "carga"]
        for x in (o, e, k):
            for m in MATS: x.data.materials.append(material_corredor(m))
            for w in (o, e, k): w.hide_render = w is not x and x is k or w is k and x is not k
            sombrear(x, sombra, 10)
        print("LISTO entero", {x.name: len(x.data.polygons) * 2 for x in (o, e, k)}, flush=True); L = []
        for x, q_, hu, falta in ((o, p, None, "otros"), (e, q, None, "equipo"), (k, c, "carga", "canasta")):
            if hu: q_.pesos = [np.eye(len(H))[[H.index(hu)]].repeat(len(t[0]), 0) for t in q_.trozos]
            else: q_.pesos = [np.concatenate([w, 0 * w[:, :1]], 1) for w in q_.pesos]
            L += aligerar.niveles(q_, x, r["alto"], n, H, falta)
        for x in (o, e, k): bpy.data.objects.remove(x)
        cara = aligerar.material_cara(n)
        for x in L:
            for m in MATS: x.data.materials.append(material_corredor(m) if m != "piedra" else material_foto("piedra"))
            x.data.materials.append(cara); x.parent = a; x.modifiers.new("esqueleto", "ARMATURE").object = a
        a["corredor"] = 1; propio = ruta + f".{os.getpid()}.blend"; bpy.ops.wm.save_as_mainfile(filepath=propio, compress=True); os.replace(propio, ruta)
    bpy.ops.wm.open_mainfile(filepath=ruta); a = next(x for x in bpy.data.objects if x.type == "ARMATURE")
    for x in [x for x in a.children if x["nivel"] != nivel]: bpy.data.objects.remove(x)
    d = {x.name.split("-")[0]: x for x in a.children}; k = d["canasta"]; k.hide_render = True; print("LISTO", n, nivel, {x.name: len(x.data.polygons) for x in d.values()}, "triángulos", flush=True); return a, r, d["corredor"], [d["equipo"]], k

# ---------- salida ----------
def puno(l, k): return {f"{d}_0{i}{l}": (0, -k * {1: 48, 2: 58, 3: 34}[i] * (1 if d != "thumb" else 0.0), 0) for d in DEDOS for i in (1, 2, 3)}
AGARRE = {"correr": (0.62, 0.62), "caminar": (0.10, 0.10), "cargar": (0.30, 0.30), "esperar": (0.30, 0.30), "trabajar": (0.45, 1.0), "anciano": (0.15, 0.15)}
ABRE = {"quieto": 6, "caminar": 8, "correr": 7, "cargar": 3, "esperar": 3, "anciano": 7, "llevado": 8, "trabajar": 8}      # grados que se abren los brazos: con la ropa gruesa, los ángulos del corredor liviano los meten en la cintura
def con_dedos(n, f):
    a, b = AGARRE.get(n, (0, 0)); extra = {**puno("_l", a), **puno("_r", b)}
    def g(t, r):
        q, sube = f(t, r); q = {**extra, **q}; d = np.interp(t, (0, 0.10, 0.45, 0.86), (6, 13, 13, 9)) if n == "caer" else ABRE.get(n, 0) + (10 if n == "trabajar" and r.get("capa") else 0)      # con capa, el brazo trabaja más separado del pecho
        if n == "trabajar" and r.get("capa"): x, y, z = q["upperarm_r"]; u = float(np.clip((x - 52) / 20, 0, 1)); q["upperarm_r"] = (x - 25 * u, y + 14 * u, z)      # con capa levanta menos el codo y lo abre más: si no, la manga la atraviesa
        for l in ("_l", "_r"): x, y, z = q["upperarm" + l]; q["upperarm" + l] = (x, y + float(d), z)
        return q, sube
    return g
MOVIMIENTOS = {n: (con_dedos(n, f), s, c) for n, (f, s, c) in MOVIMIENTOS.items()}

VISTAS = {"vista": ((1.35, -4.7, 1.55), (0.06, 0, 1.0), 62, 760, 1000), "vista-atras": ((1.9, 3.9, 1.75), (0.06, 0, 1.0), 58, 760, 1000), "cerca": ((0.42, -1.25, 1.55), (0.02, -0.02, 1.47), 78, 1000, 900), "cadera": ((-0.75, -1.35, 1.12), (0, 0, 0.95), 62, 1000, 800), "pies": ((0.95, -1.35, 0.55), (0, 0, 0.23), 62, 1000, 800)}
def exportar(a, r, o, resto, k, n, nivel):
    """Un archivo con esqueleto, cuerpo, equipo, canasta y los movimientos. Va a modelos/unreal/."""
    e = bpy.context.scene; k.hide_render = False
    for q in bpy.data.materials:
        if q.name in ("piel", "cara"): q.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0
    for x in (o, *resto, k):
        for i, q in enumerate(MATS):
            if MEZCLAS.get(q): x.data.materials[i] = material_foto(q)      # sin musgo: glTF no lleva la mezcla
        usa = np.unique([p.material_index for p in x.data.polygons]); [x.data.materials.__setitem__(i, None) for i in range(len(x.data.materials)) if i not in usa]
        assert max(len(v.groups) for v in x.data.vertices) <= 4, x.name
    a.animation_data_create(); fps = e.render.fps
    for q, (f, s, cps) in MOVIMIENTOS.items():
        ac = bpy.data.actions.new(q); a.animation_data.action = ac; m = round(s * cps)
        for i in range(m + 1):
            poner(a, r, *f(i / m, r)); z = i * fps / cps
            for b in a.pose.bones:
                if b.name != "carga": b.keyframe_insert("rotation_quaternion", frame=z)
            a.pose.bones["pelvis"].keyframe_insert("location", frame=z)
        a.animation_data.action = None; pista = a.animation_data.nla_tracks.new(); pista.name = q; pista.strips.new(q, 0, ac); pista.mute = True
    poner(a, r, {})
    bpy.ops.object.select_all(action="DESELECT"); [x.select_set(True) for x in (a, o, *resto, k)]; bpy.context.view_layer.objects.active = a; ruta = os.path.join(RAIZ, "modelos", "unreal", f"corredor-detallado-{n}" + ("" if nivel == "cerca" else "-" + nivel) + ".gltf")
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLTF_SEPARATE", use_selection=True, export_apply=False, export_keep_originals=True, export_vertex_color="ACTIVE", export_animation_mode="NLA_TRACKS", export_force_sampling=False, export_def_bones=False, export_rest_position_armature=True); print("LISTO exportado", os.path.getsize(ruta[:-5] + ".bin") // 1048576, "MB")

if __name__ == "__main__":
    modo, n = sys.argv[-2:]; modo, _, nivel = modo.partition("@"); nivel = nivel or "cerca"; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 60; bpy.context.scene.world = bpy.data.worlds.new("w")
    if modo in MOVIMIENTOS or ":" in modo:            # "correr" dibuja cuatro cuadros; "correr:0.2" uno solo
        q, *t = modo.split(":"); a, r, o, resto, k = hacer(n, nivel); escena(420, 520, 10); k.hide_render = q not in ("cargar", "esperar"); ims = []
        for x in ([float(v) for v in t] or ([0.25, 0.5, 0.75, 1] if q == "caer" else [0, 0.25, 0.5, 0.75])):
            poner(a, r, *MOVIMIENTOS[q][0](x, r)); ruta = os.path.join(tempfile.gettempdir(), f"claro-{n}-{q}-{os.getpid()}.png"); foto(ruta, (3.7, -2.7, 1.5), (0, 0, 0.92), 50); i = bpy.data.images.load(ruta, check_existing=False); b = np.empty(420 * 520 * 4, np.float32); i.pixels.foreach_get(b); ims.append(b.reshape(520, 420, 4))
        b = np.concatenate(ims, 1); i = bpy.data.images.new("t", b.shape[1], 520); i.pixels.foreach_set(b.ravel()); i.filepath_raw = os.path.join(RAIZ, "vistas", f"mov-detallado-{n}-{q}" + ("" if nivel == "cerca" else "-" + nivel) + ".png"); i.file_format = "PNG"; i.save(); print("LISTO", q)
    elif modo in VISTAS:
        a, r, *_ = hacer(n, nivel); poner(a, r, *MOVIMIENTOS["quieto"][0](0, r)); P = VISTAS[modo]; escena(P[3], P[4], 24); e_ = r["alto"] / 0.97; P = (tuple(np_(P[0]) * [1, 1, e_]), tuple(np_(P[1]) * [1, 1, e_]), P[2]); foto(os.path.join(RAIZ, "vistas", f"corredor-detallado-{n}" + ("" if modo == "vista" else "-" + modo.replace("vista-", "")) + ("" if nivel == "cerca" else "-" + nivel) + ".png"), *P[:3]); print("LISTO", modo)
    elif modo == "exportar": exportar(*hacer(n, nivel), n, nivel)
