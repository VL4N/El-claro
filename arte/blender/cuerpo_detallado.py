"""El cuerpo de los corredores detallados: anatomía, pesos, piel, ojos y pelo. Lo usa corredores_detallados.py.

La malla sale de arte/fuentes/hombre.npz y mujer.npz (Human Base Meshes de Blender Studio, CC0; ver sacar_humano.py). Aquí se la lleva a las
medidas de corredores.py (mismo esqueleto, más los huesos de los dedos), se le cambian los rasgos y se pinta.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corredores as liviano
from luces_detalladas import *
from corredores import medidas, huesos, RASGOS
from mathutils.kdtree import KDTree

FUENTES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fuentes"); ALTO_BASE = 1.768
DEDOS = {"thumb": (80, 81, 82, 83), "index": (76, 77, 78, 79), "middle": (72, 73, 74, 75), "ring": (68, 69, 70, 71), "pinky": (64, 65, 66, 67)}      # zonas de la malla: tres tramos y la uña, lado +x
# los mismos tramos del lado -x
DEDOS_R = {"thumb": (84, 85, 86, 87), "index": (88, 89, 90, 91), "middle": (92, 93, 94, 95), "ring": (96, 97, 98, 99), "pinky": (100, 101, 102, 103)}
HUECO = dict(torso=1, abdomen=19, pelvis=18, muslo=(24, 23), pierna=(15, 16), pie=(14, 13), brazo=(21, 20), antebrazo=(12, 11), mano=(9, 10), oreja=(4, 5), ojo=(2, 3), labio=(7, 8), menton=22, cabeza=17)
np_ = lambda q: np.array(q, float)
def liso3(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bulbo(c, w, x): return np.exp(-((x - c) / w) ** 2)

class Vecinos:
    """Puntos más cercanos, con pesos por distancia."""
    def __init__(self, P):
        self.a = KDTree(len(P))
        for i, q in enumerate(P): self.a.insert(q, i)
        self.a.balance()
    def __call__(self, Q, n=6):
        I = np.zeros((len(Q), n), int); D = np.zeros((len(Q), n))
        for i, q in enumerate(Q):
            for k, (_, j, d) in enumerate(self.a.find_n(q, n)): I[i, k] = j; D[i, k] = d
        W = 1 / (D + 1e-4) ** 2; return I, W / W.sum(1, keepdims=True), D

def girar(a, b):
    """Matriz que lleva la dirección a hacia b por el camino más corto."""
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())

class Humano:
    """Cuerpo llevado a las medidas de un corredor, en altura 1 (después se multiplica por r["alto"])."""
    def __init__(self, r, sexo="hombre", grosor=1.0, cara=None):
        D = self.D = np.load(os.path.join(FUENTES, sexo + ".npz")); V0 = D["cuerpo"] / 16000.0; self.caras, self.uv, self.zona = D["caras"], D["uv"], D["grupo"]; k = ALTO_BASE / V0[:, 2].max(); V0 = V0 * k
        C0 = D["cabeza"] / 16000.0 * k; ojos = D["ojos"] * k; m = medidas(r); self.r, self.m, self.k = r, m, k
        J0 = self._juntas(V0); H0 = self._huesos_base(J0); self.nombres = list(H0)
        W0 = self._pesos_calor(V0, H0); ve = Vecinos(V0[:D["base_puntos"]]); self.W, self.Wc = (self._pasar(ve, W0, q) for q in (V0, C0))
        H1 = self._huesos_meta(H0, J0, r); self.huesos = H1; self.J0 = J0
        # cada hueso gira, se estira a lo largo y engorda a lo ancho; los pesos mezclan
        T = []
        for n in self.nombres:
            a0, b0 = (np_(q) for q in H0[n][1:]); a1, b1 = (np_(q) for q in H1[n][1:]); d0, d1 = b0 - a0, b1 - a1; l0, l1 = np.linalg.norm(d0), np.linalg.norm(d1); R = girar(d0, d1); e = d0 / l0; g = self._grosor(n, r, grosor); largo = l1 / l0 if n not in ("head", "hand_l", "hand_r") else g
            if any(n.startswith(q) for q in DEDOS): largo = g
            S = np.eye(3) * g + np.outer(e, e) * (largo - g)
            if n in ("pelvis", "spine_01", "spine_03"): S = np.diag([{"pelvis": r["ancho"], "spine_01": (r["ancho"] + r["hombros"]) / 2, "spine_03": r["hombros"]}[n], 0.35 + 0.65 * r["ancho"], l1 / l0]); R = np.eye(3)
            T.append((R @ S, a1 - R @ S @ a0))
        A = np.array([q[0] for q in T]); B_ = np.array([q[1] for q in T]); lleva = lambda P, W: np.einsum("vb,bij,vj->vi", W, A, P) + W @ B_
        self.P, self.C = lleva(V0, self.W), lleva(C0, self.Wc); ih = self.nombres.index("head"); self.g_cabeza = self._grosor("head", r, grosor); self.ojos = np.concatenate([ojos[:, :3] @ A[ih].T + B_[ih], ojos[:, 3:] * self.g_cabeza], 1)
        self.R = [q[0] for q in T]
        self.cabeza_caras, self.cabeza_uv, self.cabeza_zona = D["cabeza_caras"], D["cabeza_uv"], D["cabeza_grupo"]; self.a_cara = lambda P: (P - B_[ih]) @ np.linalg.inv(A[ih]).T      # de la cabeza ajustada a la cabeza de la base
        self.C0 = C0
        if cara: self._rasgos(cara, C0, A[ih])
        self.arbol = None
    def centro(self, V0, a, b):
        """Centro de la frontera entre dos zonas."""
        z = self.zona; A, B_ = (np.unique(self.caras[np.isin(z, q)]) for q in (a, b)); return V0[np.intersect1d(A, B_)].mean(0)
    def _juntas(self, V0):
        J = {}
        for l, i, dd, s in (("_l", 0, DEDOS, 1), ("_r", 1, DEDOS_R, -1)):
            h = HUECO; J["codo" + l] = self.centro(V0, [h["brazo"][i]], [h["antebrazo"][i]]); J["muñeca" + l] = self.centro(V0, [h["antebrazo"][i]], [h["mano"][i]]); J["rodilla" + l] = self.centro(V0, [h["muslo"][i]], [h["pierna"][i]]); J["tobillo" + l] = self.centro(V0, [h["pierna"][i]], [h["pie"][i]]) + [0, 0, 0.012]
            hombro = self.centro(V0, [h["brazo"][i]], [h["torso"]]); J["hombro" + l] = hombro + np_([0.012 * s, 0, 0.055]); J["cadera" + l] = np_([0.092 * s, 0.004, 0.93])
            pie = V0[np.unique(self.caras[np.isin(self.zona, [h["pie"][i], 25 if s > 0 else 26])])]; q = J["tobillo" + l]; J["punta" + l] = np_([q[0] + 0.050 * s, q[1] - 0.170, q[2] - 0.177 * 0.327])      # misma caída que el hueso del pie en corredores.py: así la planta queda a nivel
            for n, (a, b, c, u) in dd.items():
                J[n + "_01" + l], J[n + "_02" + l], J[n + "_03" + l] = self.centro(V0, [h["mano"][i]], [a]), self.centro(V0, [a], [b]), self.centro(V0, [b], [c, u]); t = V0[np.unique(self.caras[np.isin(self.zona, [c, u])])]; d = J[n + "_03" + l] - J[n + "_02" + l]; d /= np.linalg.norm(d); J[n + "_fin" + l] = J[n + "_03" + l] + d * ((t - J[n + "_03" + l]) @ d).max()
            J["mano" + l] = (J["middle_01" + l] + J["ring_01" + l]) / 2
        return J
    def _huesos_base(self, J):
        h = {"pelvis": (None, (0, 0, 0.96), (0, 0, 1.06)), "spine_01": ("pelvis", (0, 0, 1.06), (0, 0, 1.24)), "spine_03": ("spine_01", (0, 0, 1.24), (0, 0, 1.49)), "head": ("spine_03", (0, 0.01, 1.51), (0, 0.01, 1.77))}
        for l in ("_l", "_r"):
            for n, p, a, b in (("thigh", "pelvis", "cadera", "rodilla"), ("calf", "thigh" + l, "rodilla", "tobillo"), ("foot", "calf" + l, "tobillo", "punta"), ("upperarm", "spine_03", "hombro", "codo"), ("lowerarm", "upperarm" + l, "codo", "muñeca"), ("hand", "lowerarm" + l, "muñeca", "mano")): h[n + l] = (p, J[a + l], J[b + l])
            for n in DEDOS:
                for i in (1, 2, 3): h[f"{n}_0{i}{l}"] = ("hand" + l if i == 1 else f"{n}_0{i - 1}{l}", J[f"{n}_0{i}{l}"], J[f"{n}_0{i + 1}{l}"] if i < 3 else J[f"{n}_fin{l}"])
        return h
    def _grosor(self, n, r, g):
        if n == "head": return (r["ancho"] + 5) / 6
        if n.startswith(("hand", *DEDOS)): return 0.80 + 0.17 * r["grueso"]
        return (0.45 + 0.55 * r["grueso"]) * g
    def _huesos_meta(self, H0, J0, r):
        """Los huesos de corredores.py. Los dedos salen de la mano ya girada, con la curva de una mano suelta."""
        H = {n: q for n, q in huesos(r).items() if n != "carga"}; H = {n: (q[0], np_(q[1]), np_(q[2])) for n, q in H.items()}
        for s, l in ((1, "_l"), (-1, "_r")):
            a0, b0 = np_(H0["hand" + l][1]), np_(H0["hand" + l][2]); a1, b1 = H["hand" + l][1:]; R = girar(b0 - a0, b1 - a1); g = self._grosor("hand", r, 1); ancho = J0["index_01" + l] - J0["pinky_01" + l]; ancho /= np.linalg.norm(ancho); eje = R @ ancho * s      # eje de los nudillos
            for n in DEDOS:
                pos = a1 + R @ (np_(H0[n + "_01" + l][1]) - a0) * g; G = R; curva = {"thumb": (4, 10, 14), "index": (14, 20, 12), "middle": (20, 26, 15), "ring": (24, 30, 17), "pinky": (26, 30, 17)}[n]; junta = {"thumb": 0, "index": -6, "middle": -1, "ring": 5, "pinky": 11}[n]
                giro = lambda e, w: np.array(Matrix.Rotation(math.radians(w), 3, Vector(e))); palma = np.cross(R @ ((b0 - a0) / np.linalg.norm(b0 - a0)), eje); G = giro(palma, junta * 0.8) @ G
                for i in (1, 2, 3):
                    nm = f"{n}_0{i}{l}"; e = eje if n != "thumb" else (lambda q: q / np.linalg.norm(q))(eje * 0.35 - palma * 0.94 * s * 0 + R @ ((b0 - a0) / np.linalg.norm(b0 - a0)) * 0.6); G = giro(e, -curva[i - 1]) @ G; d = G @ (np_(H0[nm][2]) - np_(H0[nm][1])) * g; H[nm] = (H0[nm][0], pos, pos + d); pos = pos + d
        return {n: H[n] for n in H0}
    def _pesos_calor(self, V0, H0):
        """Pesos automáticos de Blender sobre la malla sin subdividir."""
        D = self.D; nb = int(D["base_puntos"]); la = D["base_lados"].astype(int); pts = D["base_caras"]; ini = np.concatenate([[0], np.cumsum(la)[:-1]]); me = bpy.data.meshes.new("base"); me.from_pydata(V0[:nb].tolist(), [], [pts[i:i + n].tolist() for i, n in zip(ini, la)]); o = bpy.data.objects.new("base", me); bpy.context.scene.collection.objects.link(o)
        d = bpy.data.armatures.new("base"); a = bpy.data.objects.new("base-h", d); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode="EDIT")
        for n, (p, i, f) in H0.items():
            b = d.edit_bones.new(n); b.head, b.tail = i, f
            if p: b.parent = d.edit_bones[p]
        bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); a.select_set(True); bpy.context.view_layer.objects.active = a; bpy.ops.object.parent_set(type="ARMATURE_AUTO")
        W = np.zeros((nb, len(H0))); idx = {g.index: self.nombres.index(g.name) for g in o.vertex_groups}
        for v in me.vertices:
            for g in v.groups: W[v.index, idx[g.group]] = g.weight
        solos = W.sum(1) < 1e-6; print("LISTO pesos: puntos sin hueso", int(solos.sum()))
        if solos.any(): ve = Vecinos(V0[:nb][~solos]); I, w, _ = ve(V0[:nb][solos], 3); W[solos] = (W[~solos][I] * w[..., None]).sum(1)
        bpy.data.objects.remove(o); bpy.data.objects.remove(a); return self._cuatro(W)
    @staticmethod
    def _cuatro(W):
        """Cuatro huesos por punto como máximo, que es lo que lee glTF."""
        c = np.sort(W, 1)[:, -4][:, None]; W = np.where(W >= c, W, 0); W = np.where(W < 0.01, 0, W); return W / W.sum(1, keepdims=True)
    def _pasar(self, ve, W, Q, n=4): I, w, _ = ve(Q, n); return self._cuatro((W[I] * w[..., None]).sum(1))
    def pesos(self, Q, n=8, saca=()):
        """Pesos para la ropa: los de la piel que tiene debajo. Así tela y piel se mueven juntas."""
        import hashlib, tempfile; Q = np.asarray(Q, float); W_ = self.W.astype(np.float32); clave = hashlib.md5(b"".join([np.round(Q, 5).tobytes(), np.round(self.P, 4).astype(np.float32).tobytes(), np.round(W_, 3).tobytes(), repr((n, tuple(saca), self.nombres)).encode()])).hexdigest()[:14]; ruta = os.path.join(tempfile.gettempdir(), f"claro-pesos-{clave}.npy")
        if os.path.exists(ruta): return np.load(ruta)
        if self.arbol is None: self.arbol = {}
        if saca not in self.arbol: fuera = [i for i, h in enumerate(self.nombres) if h.startswith(tuple(saca))] if saca else []; k = np.arange(0, len(self.P), 3); k = k[self.W[k][:, fuera].sum(1) < 0.35]; self.arbol[saca] = (Vecinos(self.P[k]), k, fuera)      # la mano cuelga junto a la cadera: la falda no debe seguirla
        ve, k, fuera = self.arbol[saca]; I, w, _ = ve(Q, n); W = (self.W[k][I] * w[..., None]).sum(1); W[:, fuera] = 0; W = self._cuatro(W); np.save(f"{ruta}.{os.getpid()}.npy", W); os.replace(f"{ruta}.{os.getpid()}.npy", ruta); return W
    def _rasgos(self, cara, C0, A): 
        """Cambia la cara: cada rasgo es (centro, radios, corrimiento), en metros sobre la cabeza de la base. Simétrico."""
        d = np.zeros_like(C0)
        for (c, rad, mueve) in cara:
            for s in ((1, -1) if abs(c[0]) > 1e-6 else (1,)): q = (C0 - np_(c) * [s, 1, 1]) / np_(rad); d += np.exp(-(q ** 2).sum(1))[:, None] * np_(mueve) * [s, 1, 1]
        self.C += d @ A.T
    def zonas(self, *q): return np.isin(self.zona, np.concatenate([np.atleast_1d(x) for x in q]))

# ---------- materiales ----------
for _q, _m in (("piel", 0.08), ("cuero", 0.25), ("prenda", 0.2), ("lana", 0.2), ("pelo", 1), ("ojo", 1), ("laton", 0.3)):
    FOTOS[_q] = ({"prenda": "sarga", "lana": "sarga", "laton": "forja"}.get(_q, _q), _m); MEZCLAS[_q] = None
    if _q not in MATS: MATS.append(_q)
_previo = base.material
def material_corredor(q, exportando=False):
    """`prenda`, `piel` y `pelo` llevan el tono de cada corredor en el material (ver Corredor.tonos), así el juego los puede cambiar."""
    if q in bpy.data.materials and q in ("pelo", "ojo", "laton", "piel", "prenda"): return bpy.data.materials[q]
    if q in ("pelo", "ojo", "laton"):
        m = bpy.data.materials.new(q); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; c = N.new("ShaderNodeVertexColor"); c.layer_name = "Color"; L.new(c.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = {"pelo": 0.62, "ojo": 0.05, "laton": 0.36}[q]
        if q == "laton": b.inputs["Metallic"].default_value = 1
        if q == "pelo": m.use_backface_culling = False; b.inputs["Specular IOR Level"].default_value = 0.22
    else: m = _previo(q, exportando)
    tono = material_corredor.tonos.get(q)
    if tono is not None and "tono" not in m.node_tree.nodes:
        N, L = m.node_tree.nodes, m.node_tree.links; e = N["Principled BSDF"].inputs["Base Color"]; x = N.new("ShaderNodeMix"); x.name = "tono"; x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs["Factor"].default_value = 1; L.new(e.links[0].from_socket, x.inputs[6]); x.inputs[7].default_value = (*tono, 1); L.new(x.outputs[2], e)
    if q == "piel" and not exportando: b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Subsurface Weight"].default_value = 0.22; b.inputs["Subsurface Radius"].default_value = (1.0, 0.32, 0.18); b.inputs["Subsurface Scale"].default_value = 0.006
    if q == "piel" and exportando: m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0
    return m
material_corredor.tonos = {}
base.material = material_corredor

def traer(r, sexo="hombre", cara=None):
    """El cuerpo ya ajustado; lo guarda en la carpeta temporal, porque calcularlo tarda."""
    import hashlib, pickle, tempfile
    propio = open(os.path.abspath(__file__), encoding="utf-8").read().split("# ---------- materiales")[0]; ruta = os.path.join(tempfile.gettempdir(), "claro-cuerpo-" + hashlib.md5(repr((sorted((k, v) for k, v in r.items() if isinstance(v, (int, float))), sexo, cara, propio)).encode()).hexdigest()[:12] + ".pkl")
    if os.path.exists(ruta): h = pickle.load(open(ruta, "rb")); h.D = np.load(os.path.join(FUENTES, sexo + ".npz")); h.m = {n: V(q) for n, q in h.m.items()}; return h
    h = Humano(r, sexo, cara=cara); h.D = h.a_cara = h.arbol = None; h.m = {n: tuple(q) for n, q in h.m.items()}; propio = f"{ruta}.{os.getpid()}"; f = open(propio, "wb"); pickle.dump(h, f); f.close(); os.replace(propio, ruta); return traer(r, sexo, cara)      # de una vez: puede haber otro proceso leyéndolo

def normales(P, F):
    n = np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]); N = np.zeros_like(P)
    for i in range(4): np.add.at(N, F[:, i], n)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def recorte(P, F, U, ok):
    """Se queda con las caras ok y los puntos que usan."""
    usa, g = np.unique(F[ok], return_inverse=True); return usa, P[usa], g.reshape(-1, 4), U[ok]
def uv_parejo(P, F, U, metros):
    """Lleva cada pedazo del desplegado a la misma escala real."""
    c = np.floor(U.mean(1)).astype(int); t = c[:, 0] + 100 * c[:, 1]; a3 = np.linalg.norm(np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]]), axis=1) / 2; e, g = U[:, 2] - U[:, 0], U[:, 3] - U[:, 1]; a2 = np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]) / 2; R = U.copy()
    for q in np.unique(t): k = t == q; R[k] = U[k] * math.sqrt(a3[k].sum() / (a2[k].sum() + 1e-12)) / metros
    return R

class Corredor(CasaDetallada):
    """Junta las piezas y anota de qué hueso cuelga cada una."""
    def __init__(self, h, nombre, sem):
        super().__init__(random.Random(sem), nombre); self.marco = None; self.h = h; self.pesos = []; self.marcas = {}; self.hebras = {}      # quién hizo cada trozo y cuáles son pelos: ver aligerar.py
    def cuelga(self, W=None, de=None, rigido=None, saca=()):
        """Para lo hecho desde la última llamada. W: pesos ya sabidos. de: un hueso. rigido: punto del cuerpo del que toma los pesos toda la pieza. Sin nada: cada punto sigue a la piel que tiene debajo."""
        for t in self.trozos[len(self.pesos):]:
            n = len(t[0])
            if W is not None: w = W
            elif de: w = np.zeros((n, len(self.h.nombres))); w[:, self.h.nombres.index(de)] = 1
            elif rigido is not None: w = np.repeat(self.h.pesos(np_([rigido]), 24, saca), n, 0)
            else: w = self.h.pesos(t[0].astype(float), 8, saca)
            assert len(w) == n; self.pesos.append(w)

# ---------- piel ----------
# Boca de cada base, en metros: centro en x, media boca, altura del corte en el centro, cuánto baja en la comisura, alto del labio de arriba y del de abajo, nariz (x, z)
BOCA = {"hombre": (0.0, 0.0300, 1.5776, 0.0018, 0.0090, 0.0112, 0.0125, 1.6085), "mujer": (-0.0005, 0.0248, 1.5803, 0.0024, 0.0102, 0.0122, 0.0088, 1.6118)}
def pintar_cara(C0, zona_v, piel_base=0.8, sem=1, barba=0.5, base_="hombre"):
    """Cuánto se aparta cada punto del tono de la piel. C0: punto en la cabeza de la base."""
    x, y, z = np.abs(C0[:, 0]), C0[:, 1], C0[:, 2]; sx = C0[:, 0]; n1 = perlin(C0 * 35 + sem); n2 = perlin(C0 * 110 + sem * 3); n3 = perlin(C0 * 420 + sem); n4 = perlin(C0 * 900 + sem); T = np.ones((len(C0), 3)) * (1 + 0.09 * n1 + 0.08 * n2 + 0.05 * n3)[:, None]; frente = (y < -0.05)
    def hacia(k, c): nonlocal T; T = T * (1 - np.clip(k, 0, 1)[:, None]) + T * np_(c) * np.clip(k, 0, 1)[:, None]
    rojo = 0.75 * bulbo(0.043, 0.020, x) * bulbo(1.612, 0.020, z) + 0.8 * bulbo(0, 0.016, x) * bulbo(1.618, 0.013, z) * (y < -0.14) + 0.7 * bulbo(0.018, 0.007, x) * bulbo(1.610, 0.010, z) + 0.35 * bulbo(0, 0.018, x) * bulbo(1.545, 0.012, z); hacia(rojo * frente * (0.8 + 0.5 * n2), (1.02, 0.80, 0.76)); hacia(np.isin(zona_v, (4, 5)) * (0.7 + 0.5 * n1), (1.03, 0.76, 0.70))
    hacia(0.8 * bulbo(0.034, 0.019, x) * bulbo(1.637, 0.007, z) * frente, (0.80, 0.68, 0.70)); hacia(0.75 * bulbo(0.035, 0.017, x) * bulbo(1.6625, 0.005, z) * frente, (0.80, 0.66, 0.62)); hacia(0.5 * bulbo(0.016, 0.007, x) * bulbo(1.653, 0.012, z) * frente, (0.80, 0.70, 0.70))
    parp = np.sqrt(((x - 0.034) / 0.0150) ** 2 + ((z - 1.6515) / 0.0082) ** 2); hacia(0.75 * liso3(1.22, 0.95, parp) * frente, (0.82, 0.55, 0.52))
    b = barba * frente * liso3(0.15, 0.95, np.maximum(liso3(1.600, 1.570, z) * liso3(1.515, 1.532, z) * 1.0, bulbo(0, 0.026, x) * bulbo(1.594, 0.0075, z)) + 0.10 * n2); b = b * (1 - 0.8 * bulbo(0.019, 0.010, x) * bulbo(1.560, 0.010, z)); hacia(b * 0.55, (0.60, 0.63, 0.68)); hacia(b * liso3(0.15, 0.45, n4) * 0.55, (0.45, 0.44, 0.46))
    bx, bw, bz, cae_, hs, hi, nx, nz = BOCA[base_]; xb = np.abs(sx - bx); t = np.clip(xb / bw, 0, 1); corte = bz - cae_ * t ** 3; arriba = corte + hs * (1 - t ** 2) ** 0.75 - 0.0015 * bulbo(0, 0.0045, xb); abajo = corte - hi * (1 - t ** 2.2) ** 0.8
    lab = liso3(0.0012, -0.0010, z - arriba) * liso3(-0.0014, 0.0012, z - abajo) * liso3(1.0, 0.93, xb / bw) * (y < -0.115); surco = perlin(np.stack([sx * 620, z * 45, 0 * x], 1) + sem) + 0.5 * perlin(np.stack([sx * 1300, z * 90, 0 * x], 1) + sem); tono = np.where((z > corte)[:, None], np_((0.80, 0.50, 0.49)), np_((0.90, 0.575, 0.555))) * (1 + 0.16 * surco + 0.10 * n3)[:, None]; T = T * (1 - 0.88 * lab[:, None]) + tono * 0.88 * lab[:, None]
    hacia(0.9 * bulbo(0, 0.0011, z - corte) * liso3(1.06, 0.92, xb / bw) * (y < -0.11), (0.45, 0.28, 0.27)); hacia((np.isin(zona_v, (7, 8)) & (lab < 0.3)) * 1.0, (0.35, 0.15, 0.14)); dentro = bulbo(nx, 0.0055, x) * bulbo(nz, 0.0042, z) * (y > (-0.163 if base_ == "hombre" else -0.168)) * (y < -0.12); hacia(dentro, (0.35, 0.18, 0.16))
    az = np.random.default_rng(sem)
    for _ in range(5): c = az.uniform((-0.07, 1.53), (0.07, 1.71)); d = np.hypot(sx - c[0], z - c[1]) * (1 + 0.25 * n2); hacia(liso3(1, 0.5, d / az.uniform(0.0008, 0.0016)) * frente * 0.7, (0.45, 0.33, 0.30))                       # lunares
    pecas = liso3(0.30, 0.46, perlin(C0 * 300 + 9)) * bulbo(0.028, 0.032, x) * bulbo(1.625, 0.022, z) * frente; hacia(pecas * 0.45, (0.70, 0.55, 0.48)); mugre = liso3(0.12, 0.55, perlin(C0 * [38, 38, 60] + sem * 7) + 0.4 * n2) * (0.30 + 0.5 * liso3(0.02, 0.07, x)); hacia(mugre * 0.55, (0.62, 0.55, 0.48)); hacia(0.5 * liso3(1.52, 1.47, z), (0.78, 0.74, 0.72))
    return T * piel_base

def linea_pelo(C0):
    """Altura donde nace el pelo, según el lado."""
    t = np.arctan2(np.abs(C0[:, 0]), -(C0[:, 1] + 0.055)) / np.pi; return np.interp(t, (0, 0.16, 0.24, 0.31, 0.37, 0.405, 0.475, 0.50, 0.60, 0.66, 0.74, 1), (1.722, 1.7225, 1.727, 1.712, 1.690, 1.640, 1.636, 1.668, 1.668, 1.625, 1.580, 1.563))

def cabeza(p, h, sem=1, barba=0.5, pelo=(0.05, 0.032, 0.022), hombros=1.0, base_="hombre"):
    F, z = h.cabeza_caras, h.cabeza_zona; C0 = h.C0; zv = np.zeros(len(C0), int); zv[F.ravel()] = np.repeat(z, 4)
    T = pintar_cara(C0, zv, 0.8, sem, barba, base_); raiz = liso3(-0.006, 0.010, C0[:, 2] - linea_pelo(C0) + 0.006 * perlin(C0 * 90)) * np.isin(zv, (17,)); T = T * (1 - 0.72 * raiz[:, None] * np_((0.95, 1, 1.02))); cen = h.C[F].mean(1); ok = (np.abs(cen[:, 0]) < hombros) | (cen[:, 2] > 1.495)      # el hombro que tapa la ropa no se hace: la atravesaría al moverse
    p.uv_cara = h.cabeza_uv.astype(float)[ok]
    usa, P, f, U = recorte(h.C, F, uv_parejo(h.C, F, h.cabeza_uv.astype(float), 0.08), ok); p.sumar(P, np.concatenate([T[usa], np.zeros((len(usa), 1))], 1), f, U.reshape(-1, 2), "piel", normales(P, f)); p.cuelga(W=h.Wc[usa])

def ojos(p, h, iris=(0.060, 0.027, 0.012), sem=1):
    """Globo pintado: blanco con venas, borde oscuro del iris, fibras y pupila. La córnea sobresale un poco."""
    az = np.random.default_rng(sem)
    for lado, (cx, cy, cz, r) in enumerate(h.ojos):
        t = np.concatenate([np.linspace(0, 0.60, 44), np.linspace(0.64, 1.75, 20)]); g = np.linspace(0, 2 * np.pi, 73); A, G = np.meshgrid(t, g, indexing="ij"); s = 1 if lado == 0 else -1; giro = -0.035 * s
        rr = r * (1.0 + 0.030 * np.clip(1 - (A / 0.52) ** 2, 0, 1)); X = np.stack([rr * np.sin(A) * np.cos(G), -rr * np.cos(A), rr * np.sin(A) * np.sin(G)], 2); X = X @ np_([[math.cos(giro), math.sin(giro), 0], [-math.sin(giro), math.cos(giro), 0], [0, 0, 1]]) + [cx, cy, cz]
        fib = perlin(np.stack([np.cos(G) * 9, np.sin(G) * 9, A * 3 + lado * 7], 2).reshape(-1, 3)).reshape(A.shape); fib2 = perlin(np.stack([np.cos(G) * 22, np.sin(G) * 22, A * 5], 2).reshape(-1, 3)).reshape(A.shape); R = 0.500; pu = 0.190; e = np.clip((A - pu) / (R - pu), 0, 1)
        I = np_(iris) * (0.75 + 0.9 * fib + 0.7 * fib2 + 0.9 * bulbo(0.28, 0.20, e))[..., None]; I = I * (1 - 0.80 * liso3(0.70, 1.0, e))[..., None] + np_((0.040, 0.018, 0.005)) * (0.8 * bulbo(0.12, 0.10, e))[..., None]; I = np.clip(I, 0.002, 1); ven = liso3(0.05, 0.0, np.abs(perlin(X.reshape(-1, 3) * [260, 260, 420] + 5).reshape(A.shape))) * liso3(0.55, 1.15, A)
        B_ = np_((0.47, 0.415, 0.38)) * (1 - 0.22 * liso3(0.6, 1.2, A))[..., None]; B_ = B_ * (1 - 0.40 * ven[..., None] * np_((0.2, 1, 1))) * (1 - 0.18 * liso3(0.65, 1.15, A)[..., None] * np_((0.1, 1, 1))); T = np.where((A < pu)[..., None], 0.004, I); m = liso3(R - 0.012, R + 0.030, A)[..., None]; T = T * (1 - m) + B_ * m
        sombra = 1 - 0.60 * liso3(-0.0005, 0.0050, X[..., 2] - cz); T = T * sombra[..., None]; n0 = len(p.trozos); p.rejilla(X, np.zeros((A.size, 2)), np.concatenate([T, 0 * T[..., :1]], 2).reshape(-1, 4), "ojo", lambda c: c - Vector((cx, cy, cz))); q = p.trozos[n0]; N = X.reshape(-1, 3) - [cx, cy, cz]; p.trozos[n0] = (*q[:5], N / np.linalg.norm(N, axis=1, keepdims=True))
    p.cuelga(de="head")

def cintas(p, L, N, ancho, T, mat="pelo"):
    """Pelos como cintas: L (pelos, puntos, 3), N la dirección en que miran, ancho por punto, T color por punto."""
    n, k = L.shape[:2]; p.hebras[len(p.trozos)] = k; d = np.gradient(L, axis=1); w = np.cross(d, N); w /= np.linalg.norm(w, axis=2, keepdims=True) + 1e-12; W = np.broadcast_to(ancho, (n, k))[..., None] / 2; P = np.stack([L - w * W, L + w * W], 2); nn = np.cross(w, d); nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-12; nn *= np.sign((nn * N).sum(2, keepdims=True) + 1e-12); M_ = np.stack([nn - w * 0.5, nn + w * 0.5], 2); M_ /= np.linalg.norm(M_, axis=3, keepdims=True)
    i, j = np.meshgrid(np.arange(n), np.arange(k - 1), indexing="ij"); a = (i * k * 2 + j * 2).ravel(); q = np.stack([a, a + 1, a + 3, a + 2], 1); X = P.reshape(-1, 3); g = np.cross(X[q[:, 2]] - X[q[:, 0]], X[q[:, 3]] - X[q[:, 1]]); mal = (g * M_.reshape(-1, 3)[q[:, 0]]).sum(1) < 0; q[mal] = q[mal][:, ::-1]; C = np.concatenate([np.repeat(T[:, :, None], 2, 2), np.zeros((n, k, 2, 1))], 3).reshape(-1, 4); p.sumar(X, C, q, np.zeros((len(q) * 4, 2)), mat, M_.reshape(-1, 3))

def cejas_y_pestanas(p, h, tono=(0.42, 0.42, 0.42), sem=1):
    az = np.random.default_rng(sem); C0 = h.C0; F, z = h.cabeza_caras, h.cabeza_zona; N = normales(h.C, F)
    # cejas
    cx, cz = (0.0135, 0.020, 0.030, 0.041, 0.050, 0.0575), (1.6680, 1.6705, 1.6745, 1.6775, 1.6745, 1.6685); medio = np.interp(np.abs(C0[:, 0]), cx, cz); alto = np.interp(np.abs(C0[:, 0]), cx, (0.0030, 0.0040, 0.0039, 0.0031, 0.0021, 0.0009)); e = (C0[:, 2] - medio) / alto; ok = np.nonzero((np.abs(C0[:, 0]) > 0.012) & (np.abs(C0[:, 0]) < 0.0585) & (C0[:, 1] < -0.085) & (np.abs(e) < 1))[0]
    k = az.choice(ok, 1300); O = h.C[k] + az.normal(0, 0.0004, (len(k), 3)); s = np.sign(C0[k, 0]); t = np.clip((np.abs(C0[k, 0]) - 0.0135) / 0.044, 0, 1); n = N[k]; g = np.interp(t, (0, 0.18, 0.5, 1), (1.25, 0.65, 0.12, -0.55)) - 0.35 * e[k] + az.normal(0, 0.13, len(k)); d = np.stack([s * np.cos(g), 0 * g, np.sin(g)], 1); d -= n * (d * n).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True); l = az.uniform(0.0050, 0.0090, len(k)) * (1 - 0.35 * t); q = np.linspace(0, 1, 5)[None, :, None]
    L = O[:, None] + d[:, None] * l[:, None, None] * q + n[:, None] * (0.0011 * np.sin(q * 2.2) + 0.0002); L[..., 2] -= 0.0010 * q[..., 0] ** 2; cintas(p, L, np.repeat(n[:, None], 5, 1), 0.00026 * (1 - 0.75 * q[..., 0]), np_(tono) * az.uniform(0.6, 1.2, (len(k), 1, 1)) * np.ones((1, 5, 1)))
    # pestañas: nacen en el borde del párpado, donde empieza el hueco del ojo
    for lado, zo in enumerate((2, 3)):
        oc = h.ojos[lado]; borde = np.intersect1d(F[z == 17], F[z == zo]); B_ = h.C[borde]; c = B_.mean(0); an = np.arctan2(B_[:, 2] - c[2], (B_[:, 0] - c[0])); orden = np.argsort(an); B_, an = B_[orden], an[orden]; Bc = np.concatenate([B_[-3:], B_, B_[:3]]); ac = np.concatenate([an[-3:] - 2 * np.pi, an, an[:3] + 2 * np.pi]); sale = 1 if lado == 0 else -1
        for arriba, cuantas, largo in ((True, 150, 0.0080), (False, 80, 0.0042)):
            a = np.sort(az.uniform(0.10, np.pi - 0.42, cuantas)) if arriba else -np.sort(az.uniform(0.30, np.pi - 0.80, cuantas)); a = a if sale > 0 else np.where(arriba, np.pi - a, -np.pi - a); O = np.stack([np.interp(a, ac, Bc[:, i]) for i in range(3)], 1); f = O - oc[:3]; f /= np.linalg.norm(f, axis=1, keepdims=True); O = O + f * 0.0007; u = np.clip((O[:, 0] - c[0]) / 0.015, -1, 1); v = 1 if arriba else -1; l = largo * az.uniform(0.7, 1.1, cuantas) * (0.75 + 0.25 * u * sale)
            q = np.linspace(0, 1, 6)[None, :, None]; d = np.stack([u * 0.55 + az.normal(0, 0.10, cuantas), -np.ones(cuantas), np.full(cuantas, 0.02 * v)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); L = O[:, None] + l[:, None, None] * (d[:, None] * (q - 0.25 * q ** 2) + np_([0, 0, v]) * (0.62 * q ** 2 - (0.16 * q if arriba else 0))); cintas(p, L, np.tile(np_([0, -0.5, v * 0.9]), (cuantas, 6, 1)), 0.00024 * (1 - 0.8 * q[..., 0]), np.ones((cuantas, 6, 3)) * 0.10)
    p.cuelga(de="head")

def melena(p, h, n=21000, largo=(0.030, 0.052), volumen=0.017, sem=1, tono=0.5, banda=None, mecha=0.75, donde=None):
    """Pelo corto y revuelto, por mechones. banda: (altura, medio ancho) de la vincha: ahí queda aplastado."""
    az = np.random.default_rng(sem); C0, F, z = h.C0, h.cabeza_caras, h.cabeza_zona; N = normales(h.C, F); f0 = C0[F].mean(1); ok = (z == 17) & (f0[:, 2] > linea_pelo(f0) + 0.004 * perlin(f0 * 120)) & (True if donde is None else donde(f0)); fi = np.nonzero(ok)[0]; ar = np.linalg.norm(np.cross(h.C[F[fi, 2]] - h.C[F[fi, 0]], h.C[F[fi, 3]] - h.C[F[fi, 1]]), axis=1); nace = lambda c: (lambda k, b: ((h.C[F[k]] * b).sum(1), (N[F[k]] * b).sum(1)))(az.choice(fi, c, p=ar / ar.sum()), (lambda b: (b / b.sum(1, keepdims=True))[..., None])(az.random((c, 4)) + 0.01))
    ve = Vecinos(h.C[::3]); Pv, Nv = h.C[::3], N[::3]; tope = h.C[np.argmax(h.C[:, 2])] + [0.010, 0.022, 0]; S = 9
    def peina(O, n0, l, azar):
        u = O - tope; u = u + np_([0.45, -0.10, 0]) * liso3(-0.02, -0.10, O[:, 1:2] - tope[1]) * 0.06; d = u - n0 * (u * n0).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; rem = np.stack([perlin(O * 28 + i * 17) for i in range(3)], 1) * 1.1; L = [O]; q = O; alza = az.uniform(0.35, 0.95, len(O))[:, None] if azar else 0.7
        for i in range(1, S):
            s = i / (S - 1); w = n0 * alza * (1 - s) ** 1.5 * 1.1 + d + rem * (0.35 + 0.45 * s) + np_([0, 0, -0.45 * s]); w /= np.linalg.norm(w, axis=1, keepdims=True); q = q + w * (l / (S - 1))[:, None]; I, _, D = ve(q, 1); c, m = Pv[I[:, 0]], Nv[I[:, 0]]; a = ((q - c) * m).sum(1); lim = volumen * (0.45 + 0.75 * az.random(len(q)) if azar else 0.8) * (0.55 + 0.45 * liso3(1.66, 1.73, q[:, 2]))
            if banda: b = np.abs(q[:, 2] - banda[0] - banda[2] * (q[:, 1] + 0.05)); lim = np.where(b < banda[1] * 1.7, np.minimum(lim, 0.0022 + 0.010 * liso3(banda[1], banda[1] * 1.7, b)), lim)
            q = q + m * (np.clip(a, 0.0012, lim) - a)[:, None]; L.append(q)
        return np.stack(L, 1)
    Og, ng = nace(1100); G = peina(Og, ng, az.uniform(*largo, len(Og)), False); O, n0 = nace(n); vg = Vecinos(Og); I = vg(O, 1)[0][:, 0]; L = peina(O, n0, az.uniform(*largo, n) * az.uniform(0.75, 1.05, n), True); s = np.linspace(0, 1, S)[None, :, None]; junta = mecha * az.uniform(0.5, 1.15, n)[:, None, None]; L = L + (G[I] - L) * np.clip(junta * s ** 1.2, 0, 0.93); L += np.cumsum(az.normal(0, 0.00035, L.shape), 1) * s
    I2, _, _ = ve(L.reshape(-1, 3), 1); m = Nv[I2[:, 0]].reshape(L.shape); k = tono * (az.uniform(0.55, 1.45, n) * az.uniform(0.75, 1.25, len(Og))[I])[:, None, None] * (0.55 + 0.75 * s ** 0.7); T = np.clip(k * (np.ones(3) + az.normal(0, 0.05, (n, 1, 3))), 0, 1); cintas(p, L, m, 0.00062 * np.interp(s[..., 0], (0, 0.6, 1), (0.8, 1, 0.18)), T * np.ones((1, S, 3))); p.cuelga(de="head"); return L

def manos(p, h, sem=1, desde=0.42):
    """Brazo y mano hasta donde los tapa la manga. desde: parte del brazo, contada del hombro al codo."""
    F, z = h.caras, h.zona; sirve = h.zonas(HUECO["brazo"], HUECO["antebrazo"], HUECO["mano"]) | (z >= 64); alto_ = h.m["hombro"].z + (h.m["codo"].z - h.m["hombro"].z) * desde; sirve &= h.P[F][..., 2].max(1) < alto_; usa, P, f, U = recorte(h.P, F, uv_parejo(h.P, F, h.uv.astype(float), 0.08), sirve); zf = z[sirve]; una = np.isin(zf, [d[3] for d in (*DEDOS.values(), *DEDOS_R.values())]); uv = np.zeros(len(usa)); uv[f[una].ravel()] = 1
    n1, n2 = perlin(P * 40 + sem), perlin(P * 150 + sem); n3 = perlin(P * 420 + sem); T = np.ones((len(P), 3)) * (1 + 0.11 * n1 + 0.09 * n2 + 0.07 * n3)[:, None] * (1 - np.clip(n1 * 0.9, 0, 0.3)[:, None] * np_((0.1, 0.45, 0.5))); N = normales(P, f)
    nudo = np.zeros(len(P)); punta = np.zeros(len(P))
    for l in ("_l", "_r"):
        for d in DEDOS:
            for i in (1, 2, 3): nudo += np.exp(-(np.linalg.norm(P - h.huesos[f"{d}_0{i}{l}"][1], axis=1) / 0.0105) ** 2)
            punta += np.exp(-(np.linalg.norm(P - h.huesos[f"{d}_03{l}"][2], axis=1) / 0.010) ** 2)
    nudo, punta = np.clip(nudo, 0, 1)[:, None], np.clip(punta, 0, 1)[:, None]; T = T * (1 - nudo + nudo * np_((0.92, 0.72, 0.68))) * (1 - 0.6 * punta + 0.6 * punta * np_((1.0, 0.78, 0.74))); u = uv[:, None]; T = T * (1 - u) + np_((1.12, 0.96, 0.92)) * (0.95 + 0.1 * n2)[:, None] * u; mugre = np.clip(liso3(0.05, 0.5, n1 + 0.5 * n2) * 0.75 * liso3(alto_, 1.0, P[:, 2]) + 0.35 * liso3(0.25, 0.5, perlin(P * [60, 60, 22] + 4)) + 0.30 * nudo[:, 0], 0, 1)[:, None]; T = T * (1 - mugre) + T * np_((0.60, 0.52, 0.45)) * mugre
    borde = np.zeros(len(P)); a = np.unique(f[una]); b = np.unique(f[~una]); borde[np.intersect1d(a, b)] = 1; T = T * (1 - 0.55 * borde[:, None]); p.sumar(P, np.concatenate([T * 0.8, 0 * T[:, :1]], 1), f, U.reshape(-1, 2), "piel", N); p.cuelga(W=h.W[usa])
    az = np.random.default_rng(sem); ve = np.nonzero((P[:, 2] < alto_ - 0.02) & (P[:, 2] > h.m["muñeca"].z - 0.02) & (N[:, 1] > -0.75) & (np.abs(P[:, 0]) > 0.1))[0]; k = az.choice(ve, 5200); O, n = P[k], N[k]; d = np_([0, 0.75, -1.0]) + az.normal(0, 0.28, (len(k), 3)); d -= n * (d * n).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True); l = az.uniform(0.004, 0.011, len(k))[:, None, None]; q = np.linspace(0, 1, 4)[None, :, None]; cintas(p, O[:, None] + d[:, None] * l * q + n[:, None] * (0.0018 * np.sin(q * 2.4)), np.repeat(n[:, None], 4, 1), 0.00013 * (1 - 0.7 * q[..., 0]), np.full((len(k), 4, 3), 0.7)); p.cuelga(saca=("spine",))      # vello
