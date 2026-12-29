"""Baja los triángulos de los corredores detallados y les hace tres versiones según la distancia. Lo usa corredores_detallados.py.

El modelo entero (casi dos millones de triángulos) se usa solo para calcular: su relieve pasa a las normales, y el detalle de la cara, a tres imágenes.
"""
from cuerpo_detallado import *

NIVELS = ("cerca", "medio", "lejos")
# triángulos por pieza y nivel. "sin2" o "sin3": deshace esas subdivisiones de la malla. 0: no se hace.
TOPES = {"cabeza": ("sin2", "sin3", 1400), "ojos": (3600, 900, 240), "manos": (15000, 4200, 1200), "pantalon": (11000, 3200, 900), "tunica": (20000, 5500, 1500), "camisa": (8000, 2400, 700), "mangas": (13000, 3800, 1000), "chaleco": (9000, 2600, 700), "capa": (13000, 3600, 900), "capucha": (9000, 2600, 700), "catalejo": (2400, 700, 200), "otros": (1600, 400, 120), "panuelo": (14000, 3600, 900),
         "vincha": (3200, 1000, 300), "correajes": (17000, 4600, 1100), "brazales": (10000, 3000, 800), "botas": (17000, 4800, 1300), "puntadas": (9000, 0, 0), "hebilla": (8000, 1800, 300), "jaula": (9000, 2400, 600), "equipo": (20000, 5200, 1200), "canasta": (22000, 6000, 1200)}
# pelos: parte que queda y puntos por pelo. Los que quedan se ensanchan para tapar lo mismo.
PELOS = {"melena": ((0.26, 5), (0.085, 4), (0.028, 3)), "manos": ((0.30, 3), None, None), "cejas_y_pestanas": ((0.75, 4), (0.30, 3), (0.12, 2))}

def marcada(n, f):
    """Anota qué función hizo cada pieza. Gana la de más adentro."""
    def g(p, *a, **k):
        i = len(p.trozos); r = f(p, *a, **k)
        for j in range(i, len(p.trozos)): p.marcas.setdefault(j, n)
        return r
    return g

def triangulos(F, U):
    """Cuadros a triángulos, sin los que tienen dos puntos iguales."""
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); V = np.concatenate([U[:, [0, 1, 2]], U[:, [0, 2, 3]]]); ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); return T[ok], V[ok]

class Trozo:
    """Pedazo de malla: X puntos, F caras, U desplegado por esquina, C tono, N normal, W pesos, M material por cara."""
    def __init__(self, X, F, U, C, N, W, M): self.X, self.F, self.U, self.C, self.N, self.W, self.M = X, F, U, C, N, W, M

def juntar(L):
    n = np.cumsum([0] + [len(t.X) for t in L]); return Trozo(*[np.concatenate(q) for q in ([t.X for t in L], [t.F + a for t, a in zip(L, n)], [t.U for t in L], [t.C for t in L], [t.N for t in L], [t.W for t in L], [t.M for t in L])])

def malla(t, nombre, huesos_=None):
    """Objeto de Blender con todo lo del trozo."""
    k = t.F.shape[1]; m = bpy.data.meshes.new(nombre); m.vertices.add(len(t.X)); m.loops.add(len(t.F) * k); m.polygons.add(len(t.F)); m.vertices.foreach_set("co", t.X.astype(np.float32).ravel()); m.loops.foreach_set("vertex_index", t.F.astype(np.int32).ravel()); m.polygons.foreach_set("loop_start", np.arange(len(t.F), dtype=np.int32) * k)
    m.polygons.foreach_set("material_index", t.M.astype(np.int32)); m.polygons.foreach_set("use_smooth", np.ones(len(t.F), bool)); m.uv_layers.new(name="UV").data.foreach_set("uv", t.U.astype(np.float32).ravel()); m.color_attributes.new("Color", "FLOAT_COLOR", "POINT").data.foreach_set("color", t.C.astype(np.float32).ravel()); m.update(calc_edges=True); m.normals_split_custom_set_from_vertices(t.N.tolist()); m.color_attributes.active_color = m.color_attributes["Color"]
    o = bpy.data.objects.new(nombre, m); bpy.context.scene.collection.objects.link(o)
    if huesos_:
        W = np.round(t.W * 250) / 250
        for j, n in enumerate(huesos_):
            g = o.vertex_groups.new(name=n); w = W[:, j]; i = np.nonzero(w > 0)[0]; i = i[np.argsort(w[i], kind="stable")]
            for q in np.split(i, np.nonzero(np.diff(w[i]))[0] + 1):
                if len(q): g.add(q.tolist(), float(w[q[0]]), "REPLACE")
    return o

def leer(o, viejo):
    """Vuelve de Blender a trozo. Las normales y los pesos los toma del modelo entero, en el punto más cercano que mire para el mismo lado."""
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; n, c = len(m.vertices), len(m.loops); X = np.empty(n * 3, np.float32); m.vertices.foreach_get("co", X); X = X.reshape(-1, 3); g = np.array([len(p.vertices) for p in m.polygons]); V = np.empty(c, np.int32); m.loops.foreach_get("vertex_index", V); U = np.empty(c * 2, np.float32); m.uv_layers["UV"].data.foreach_get("uv", U); U = U.reshape(-1, 2); C = np.empty(n * 4, np.float32); m.color_attributes["Color"].data.foreach_get("color", C); M = np.empty(len(g), np.int32); m.polygons.foreach_get("material_index", M)
    ini = np.cumsum(np.r_[0, g[:-1]]); T, P = [], []
    for q in range(3, g.max() + 1):
        a = ini[g == q]
        for j in range(1, q - 1): T.append(np.stack([a, a + j, a + j + 1], 1)); P.append(M[g == q])
    T = np.concatenate(T); F = V[T]; Ni = np.zeros((n, 3)); e = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    for i in range(3): np.add.at(Ni, F[:, i], e)
    Ni /= np.linalg.norm(Ni, axis=1, keepdims=True) + 1e-20; I, _, D = Vecinos(viejo.X)(X, 8); va = (viejo.N[I] * Ni[:, None]).sum(2) - D / (D.min(1, keepdims=True) + 0.002) * 0.15; b = I[np.arange(n), va.argmax(1)]; return Trozo(X, F, U[T], C.reshape(-1, 4), viejo.N[b], viejo.W[b], np.concatenate(P))

def bajar(t, tope):
    """tope: cuántos triángulos, o "sinN" para deshacer N subdivisiones."""
    if isinstance(tope, int) and tope >= len(t.F) * (t.F.shape[1] - 2): return t
    if isinstance(tope, int) and t.F.shape[1] == 4: F, U = triangulos(t.F, t.U); M = t.M[:1].repeat(len(F)) if (t.M == t.M[0]).all() else np.concatenate([t.M, t.M])[:len(F)]; t = Trozo(t.X, F, U, t.C, t.N, t.W, M)
    o = malla(t, "baja"); d = o.modifiers.new("d", "DECIMATE")
    if isinstance(tope, str): d.decimate_type = "UNSUBDIV"; d.iterations = 2 * int(tope[3:])
    else: d.ratio = tope / len(t.F)
    r = leer(o, t); bpy.data.objects.remove(o)
    if isinstance(tope, str): r.U = uv_de_vuelta(t, r)
    return r

def uv_de_vuelta(t, r):
    """Deshacer subdivisiones desordena el desplegado. Los puntos que quedan son de la malla entera: cada esquina recupera el suyo, y en las costuras, el del lado de su cara."""
    I = Vecinos(t.X)(r.X, 1)[0][:, 0]; quien = {int(v): i for i, v in enumerate(I)}; de = {}; F, U = t.F, t.U
    for f, i in zip(*np.nonzero(np.isin(F, I))): de.setdefault(int(F[f, i]), []).append(U[f, i])
    cara = Vecinos(t.X[F].mean(1))(r.X[r.F].mean(1), 1)[0][:, 0]; cu = U.mean(1)[cara]; S = np.empty((len(r.F), 3, 2))
    for f in range(len(r.F)):
        for i in range(3): q = np.array(de[int(I[r.F[f, i]])]); S[f, i] = q[((q - cu[f]) ** 2).sum(1).argmin()]
        if np.ptp(S[f], axis=0).max() > 0.08:         # cruza de un pedazo a otro: busca la combinación más junta
            Q = [de[int(I[v])] for v in r.F[f]]; S[f] = min((np.array([a, b, d]) for a in Q[0] for b in Q[1] for d in Q[2]), key=lambda q: np.ptp(q, axis=0).max())
            if np.ptp(S[f], axis=0).max() > 0.08: S[f] = cu[f] + np.array([[0, 0], [0.001, 0], [0, 0.001]])
    return S

def ralear(t, k, parte, puntos, az):
    """Menos pelos, con menos puntos y más anchos. k: puntos que tenía cada uno."""
    n = len(t.X) // (2 * k); q = np.sort(az.choice(n, max(1, round(n * parte)), replace=False)); j = np.round(np.linspace(0, k - 1, puntos)).astype(int); f = lambda A: A.reshape(n, k, 2, -1)[q][:, j]; X = f(t.X); c = X.mean(2, keepdims=True); X = c + (X - c) * (1 / parte) ** 0.80; i, s = np.meshgrid(np.arange(len(q)), np.arange(puntos - 1), indexing="ij"); a = (i * puntos * 2 + s * 2).ravel(); F = np.concatenate([np.stack([a, a + 1, a + 3], 1), np.stack([a, a + 3, a + 2], 1)]); X = X.reshape(-1, 3); N = f(t.N).reshape(-1, 3); mal = (np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]) * N[F[:, 0]]).sum(1) < 0; F[mal] = F[mal][:, ::-1]
    return Trozo(X, F, np.zeros((len(F), 3, 2)), f(t.C).reshape(-1, 4), N, f(t.W).reshape(-1, t.W.shape[1]), np.full(len(F), t.M[0]))

# ---------- la cara en imágenes ----------
def desplegado_cara(U):
    """Junta en un cuadrado los ocho cuadros del desplegado de la base: arriba las dos mitades de la cabeza, abajo el resto (boca, oídos)."""
    c = np.floor(U.mean(1)).astype(int); t = c[:, 0] * 4 + c[:, 1]; R = U - c[:, None]; resto = {1: 0, 3: 1, 4: 2, 5: 3, 6: 4, 7: 5}; x0 = np.array([0 if q == 0 else 0.5 if q == 2 else resto[q] / 6 for q in t]); grande = np.isin(t, (0, 2))
    return np.stack([x0[:, None] + R[..., 0] * np.where(grande, 0.5, 1 / 6)[:, None], np.where(grande, 0.25, 0)[:, None] + R[..., 1] * np.where(grande, 0.75, 0.25)[:, None]], 2)

def hornear_cara(entera, baja, n, lado=4096):
    """Pasa color, rugosidad y relieve de la cabeza entera a tres imágenes que usa la liviana."""
    e = bpy.context.scene; e.render.engine = "CYCLES"; e.cycles.device = "CPU"; e.cycles.samples = 1; e.render.bake.target = "IMAGE_TEXTURES"; a = malla(entera, "entera"); b = malla(baja, "baja"); m = material_foto("piel").copy(); N, L = m.node_tree.nodes, m.node_tree.links; p = N["Principled BSDF"]; sale = N["Material Output"].inputs[0]; base_ = p.inputs["Base Color"].links[0].from_socket if "tono" not in N else N["tono"].inputs[6].links[0].from_socket; rug = p.inputs["Roughness"].links[0].from_socket
    em = N.new("ShaderNodeEmission"); mb = bpy.data.materials.new("horno"); mb.use_nodes = True; im = mb.node_tree.nodes.new("ShaderNodeTexImage"); mb.node_tree.nodes.active = im
    for o, q in ((a, m), (b, mb)): o.data.materials.append(q); o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), np.int32))
    bpy.ops.object.select_all(action="DESELECT"); a.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active = b
    for cual, de, px in (("diff", base_, lado), ("rough", rug, lado // 2), ("nor_gl", None, lado)):
        i = bpy.data.images.new("cara_" + cual, px, px); i.colorspace_settings.name = "sRGB" if cual == "diff" else "Non-Color"; im.image = i
        if de: L.new(de, em.inputs[0]); L.new(em.outputs[0], sale)
        else: L.new(p.outputs[0], sale)
        bpy.ops.object.bake(type="EMIT" if de else "NORMAL", use_selected_to_active=True, cage_extrusion=0.0025, max_ray_distance=0.006, margin=12, use_clear=True); i.filepath_raw = os.path.join(RAIZ, "texturas", f"cara-{n}_{cual}.jpg"); i.file_format = "JPEG"; i.save(quality=92)
    for o in (a, b): bpy.data.objects.remove(o)

def material_cara(n):
    m = material_foto("piel").copy(); m.name = "cara"; N, L = m.node_tree.nodes, m.node_tree.links
    for x in [x for x in N if x.type == "TEX_IMAGE"]:
        q = next(k for k in ("diff", "rough", "nor_gl") if k in x.image.filepath); x.image = bpy.data.images.load(os.path.join(RAIZ, "texturas", f"cara-{n}_{q}.jpg")); x.image.colorspace_settings.name = "sRGB" if q == "diff" else "Non-Color"
    return m

# ---------- todo junto ----------
def niveles(p, o, k, n, huesos_, por_defecto):
    """De la pieza p, ya armada en el objeto o, devuelve un objeto por nivel. k: altura del corredor."""
    c = np.empty(len(o.data.vertices) * 4, np.float32); o.data.color_attributes["Color"].data.foreach_get("color", c); c = c.reshape(-1, 4); grupos, i = {}, 0
    for j, (co, _, F, U, mat, nor) in enumerate(p.trozos):
        F = np.asarray(F); X = np.asarray(co, float) * k; q = Trozo(X, F, np.asarray(U, float).reshape(-1, 4, 2), c[i:i + len(X)], normales(X, F) if nor is None else np.asarray(nor, float), p.pesos[j] if len(p.pesos) > j else np.zeros((len(X), len(huesos_))), np.full(len(F), mat)); i += len(X); g = p.marcas.get(j, por_defecto)
        grupos.setdefault((g, j if j in p.hebras else -1), []).append(q)
    assert i == len(c); R = []; az = np.random.default_rng(5); cuenta = {}
    for v, nivel in enumerate(NIVELS):
        L = []
        for (g, j), T in grupos.items():
            t = juntar(T)
            if j >= 0:
                if PELOS[g][v] is None: continue
                r = ralear(t, p.hebras[j], *PELOS[g][v], az)
            elif g == "cabeza":
                t.U = desplegado_cara(t.U_base) if hasattr(t, "U_base") else desplegado_cara(p.uv_cara); r = bajar(t, TOPES[g][v])
                if v == 0: t.U = juntar(T).U; r.C[:] = 1; hornear_cara(t, r, n)
                r.C[:] = 1; r.M[:] = len(MATS)
            else:
                if not TOPES[g][v]: continue
                r = bajar(t, TOPES[g][v])
            cuenta.setdefault(g, [0, 0, 0])[v] += len(r.F); L.append(r)
        x = malla(juntar(L), p.nombre + "-" + nivel, huesos_); x["nivel"] = nivel; R.append(x)
    print("LISTO triángulos", p.nombre, cuenta, "total", [len(x.data.polygons) for x in R], flush=True); return R
