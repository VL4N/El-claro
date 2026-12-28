"""Muestra de luz y materiales: un pasillo al atardecer con las piezas detalladas, un efecto por imagen.

Uso:  blender --background --python arte/blender/efectos.py -- [armar|prueba|todo] archivo.blend
`armar` junta las piezas y guarda la escena en ese archivo (tarda, y va una sola vez); los otros dos la abren y dibujan.
Genera: 1 solo color, 2 materiales PBR, 3 reflejos, 4 luces con brillo, 5 luz volumétrica, 6 corrección de color.
El brillo y el color se aplican a la imagen ya terminada, como hace el Post Process Volume de Unreal.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casas_detalladas import *
import losa_detallada, bosque_detallado
import pasillo
MUROS = [(-6, 0, "1", 0), (6, 0, "3", 1), (-6, 6, "gigante", 1), (6, 6, "2", 2), (-6, 12, "2", 0), (6, 12, "nicho", 0), (-6, 18, "nicho", 0), (6, 18, "1", 3), (-6, 24, "3", 3), (6, 24, "gigante", 2), (-6, 30, "1", 1), (6, 30, "2", 1), (0, 36, "3", 0)]
SUELOS = [(0, 0, "limpia-3"), (0, 6, "hundida"), (0, 12, "musgo"), (0, 18, "hundida-2"), (0, 24, "limpia-2"), (0, 30, "limpia")]
FUEGOS = [(-2.35, 7.5), (2.35, 14.5), (-2.2, 25.8), (2.2, 25.8)]

def nodos(nombre):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); return m, N, m.node_tree.links, N.new("ShaderNodeOutputMaterial")
def agua():
    """Charco: refleja según el ángulo y deja ver el fondo."""
    m, N, L, s = nodos("agua"); f = N.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.33; g = N.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = 0.03; t = N.new("ShaderNodeBsdfTransparent"); t.inputs[0].default_value = (0.50, 0.47, 0.40, 1); x = N.new("ShaderNodeMixShader"); L.new(f.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], s.inputs[0]); return m
def llama(x, y, z, r):
    """Fuego: lenguas que se afinan, blancas abajo y rojas en la punta."""
    m = bpy.data.materials.get("llama")
    if not m:
        m, N, L, s = nodos("llama"); e = N.new("ShaderNodeEmission"); e.inputs[1].default_value = 1; c = N.new("ShaderNodeVertexColor"); c.layer_name = "Color"; k = N.new("ShaderNodeVectorMath"); k.operation = "SCALE"; k.inputs[3].default_value = 26; L.new(c.outputs[0], k.inputs[0]); L.new(k.outputs[0], e.inputs[0]); w = N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value = 0.35; t = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(w.outputs[1], mx.inputs[0]); L.new(e.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], s.inputs[0])
    co, col, fa = [], [], []
    for _ in range(6):
        a, q, h, g = r.uniform(0, 6.28), r.uniform(0, 0.055), r.uniform(0.20, 0.46), r.uniform(0, 6); n0 = len(co)
        for i in range(15):
            t = i / 14; w = 0.062 * math.sin(math.pi * (0.12 + 0.88 * t ** 0.75)) ** 0.9 * (1 - 0.35 * t); cx, cy = x + q * math.cos(a) + 0.035 * t * math.sin(t * 6 + g), y + q * math.sin(a) + 0.035 * t * math.cos(t * 5 + g)
            for j in range(12): b = j * math.pi / 6; co.append((cx + w * math.cos(b), cy + w * math.sin(b), z + h * t)); col.append((1.0, 0.50 * (1 - t) ** 1.2 + 0.07, 0.13 * (1 - t) ** 3 + 0.004, 1))
        fa += [(n0 + i * 12 + j, n0 + i * 12 + (j + 1) % 12, n0 + (i + 1) * 12 + (j + 1) % 12, n0 + (i + 1) * 12 + j) for i in range(14) for j in range(12)]
    e = bpy.data.meshes.new("llama"); e.from_pydata(co, [], fa); c = e.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.array(col, np.float32).ravel()); e.polygons.foreach_set("use_smooth", [True] * len(fa)); e.materials.append(m); o = bpy.data.objects.new("llama", e); bpy.context.collection.objects.link(o); o.visible_shadow = False
    bpy.ops.object.light_add(type="POINT", location=(x, y, z + 0.28)); l = bpy.context.object.data; l.energy = 85; l.color = (1.0, 0.52, 0.22); l.shadow_soft_size = 0.10

def liso_o_pbr(plano):
    """plano: apaga relieve y rugosidad en todos los materiales, para ver qué aportan."""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for b in [q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"]:
            for i in ("Normal", "Roughness"):
                k = (m.name, i)
                if k not in cables and b.inputs[i].links: cables[k] = b.inputs[i].links[0].from_socket
                if plano and b.inputs[i].links: m.node_tree.links.remove(b.inputs[i].links[0])
                if not plano and k in cables: m.node_tree.links.new(cables[k], b.inputs[i])
            if plano: b.inputs["Roughness"].default_value = 1.0
def mojar(m):
    """Piedra mojada: más oscura y más pulida."""
    m = m.copy(); N, L = m.node_tree.nodes, m.node_tree.links; b = next(q for q in N if q.type == "BSDF_PRINCIPLED"); r = b.inputs["Roughness"].links[0].from_socket; k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.45; L.new(r, k.inputs[0]); L.new(k.outputs[0], b.inputs["Roughness"]); c = b.inputs["Base Color"].links[0].from_socket; g = N.new("ShaderNodeMix"); g.data_type = "RGBA"; g.blend_type = "MULTIPLY"; g.inputs[0].default_value = 1; g.inputs[7].default_value = (0.62, 0.60, 0.58, 1); L.new(c, g.inputs[6]); L.new(g.outputs[2], b.inputs["Base Color"]); return m

def dibujar(nombre):
    e = bpy.context.scene; e.render.image_settings.file_format = "OPEN_EXR"; e.render.image_settings.color_depth = "32"; e.render.filepath = os.path.join(TMP, nombre + ".exr"); bpy.ops.render.render(write_still=True); return leer(nombre)
def leer(nombre):
    im = bpy.data.images.load(os.path.join(TMP, nombre + ".exr")); w, h = im.size; q = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im); return q.reshape(h, w, 4)[..., :3].copy()
def brillo(C, k=0.38):
    """Lo que pasa de blanco se derrama alrededor, en tres anchos."""
    h, w = C.shape[:2]; luz = np.minimum(np.clip(C - 1.2, 0, None), 24); fy, fx = np.fft.fftfreq(2 * h)[:, None], np.fft.rfftfreq(2 * w)[None]; s = np.zeros_like(C)
    for c in range(3):
        F = np.fft.rfft2(luz[..., c], s=(2 * h, 2 * w))
        for ancho, peso in ((0.003, 0.9), (0.012, 0.6), (0.045, 0.55)): s[..., c] += peso * np.fft.irfft2(F * np.exp(-2 * (np.pi * ancho * w) ** 2 * (fx ** 2 + fy ** 2)), s=(2 * h, 2 * w))[:h, :w]
    return C + k * np.clip(s, 0, None)
def corregir(C):
    """Sombras azuladas, luces cálidas, más contraste y esquinas más oscuras."""
    h, w = C.shape[:2]; L = (C @ [0.2126, 0.7152, 0.0722])[..., None]; k = np.clip(np.log2(np.maximum(L, 1e-4) / 0.18) / 7 + 0.5, 0, 1); k = k * k * (3 - 2 * k); C = L + (C - L) * 1.18; C = np.clip(C, 0, None) * ((1 - k) * np.array([0.80, 0.98, 1.20]) + k * np.array([1.12, 1.01, 0.86])); C = 0.18 * (np.maximum(C, 1e-6) / 0.18) ** 1.14 * 1.12; y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; return C * (1 - 0.42 * np.clip((x * x * 0.8 + y * y * 0.7), 0, 1.4) ** 1.5)[..., None]
def guardar(C, nombre):
    h, w = C.shape[:2]; im = bpy.data.images.new(nombre, w, h, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"; im.pixels.foreach_set(np.concatenate([C, np.ones((h, w, 1))], 2).astype(np.float32).ravel()); e = bpy.context.scene; e.render.image_settings.file_format = "PNG"; e.render.image_settings.color_depth = "8"; im.save_render(os.path.join(RAIZ, "vistas", f"{PRE}{nombre}.png"), scene=e); print("LISTO", nombre, flush=True)

if __name__ == "__main__":
    modo, escena = sys.argv[-2:]; prueba = modo == "prueba"; PRE = "prueba-" if prueba else "efecto-"; TMP = os.path.join(bpy.app.tempdir); cables = {}; r = random.Random(3); pasillo.hechos = {}; mallas = {}
    if modo == "armar": empezar()
    else: bpy.ops.wm.open_mainfile(filepath=escena)
    if modo == "armar":
        def poner(n, x, y, g=0, z=0, e=1):
            if n not in mallas: mallas[n] = pasillo.traer(n); print("LISTO", n, flush=True)
            o = bpy.data.objects.new(n, mallas[n]); bpy.context.collection.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(g, 4, "Z") @ Matrix.Scale(e, 4); return o
        for x, y, n, g in MUROS: poner("muro-detallado-" + n, x, y, g * math.pi / 2)
        pisos = [poner("losa-detallada-" + n, x, y) for x, y, n in SUELOS]; bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, "modelos", "unreal", "arco-detallado.gltf"))
        for o in [q for q in bpy.context.selected_objects if q.type == "MESH"]:
            for a in o.data.color_attributes: a.name = "Color"
            for i, m in enumerate(o.data.materials): o.data.materials[i] = pasillo.hechos.setdefault(m.name.split(".")[0], None) or material(m.name.split(".")[0])
            o.matrix_world = Matrix.Translation((0, 29.2, 0)) @ o.matrix_world
        poner("escombros-detallados-monton", 1.75, 20.2, 0.6, 0, 0.42); poner("roca-detallada-1", -2.2, 12.4, 1)
        for i, (x, y) in enumerate(((-2.55, 4.2), (2.6, 9.8), (2.65, 5.2), (-2.6, 17), (-2.5, 21.5), (2.55, 24))): poner("mata-detallada-" + str(i % 3 + 1), x, y, i, 0, 0.75)
        for x, y in FUEGOS:
            bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, "modelos", "antorcha.gltf")); raiz = [q for q in bpy.context.selected_objects if q.parent is None]
            for o in raiz: o.location = o.location + V((x, y, 0))
        bpy.ops.wm.save_as_mainfile(filepath=escena); print("LISTO escena"); sys.exit()
    pisos = [o for o in bpy.data.objects if o.name.startswith("losa-detallada")]
    for x, y in FUEGOS: llama(x, y, 1.90, r)
    bpy.ops.object.light_add(type="SUN"); sol = bpy.context.object; sol.data.energy = 34.0; sol.data.angle = 0.012; sol.data.color = (1.0, 0.70, 0.42); sol.rotation_euler = V((-0.62, -0.12, -0.80)).to_track_quat("-Z", "Y").to_euler()
    y = 2.0
    while y < 60:                                     # tapan el sol a trechos, como copas de árboles fuera de cuadro: así entra en haces
        a = r.uniform(3.2, 4.6); bpy.ops.mesh.primitive_plane_add(size=1, location=(4.6, y + a / 2, 14), rotation=(0, math.pi / 2, 0)); q = bpy.context.object; q.scale = (13, a, 1); q.visible_camera = q.visible_glossy = q.visible_diffuse = False; y += a + r.uniform(1.2, 1.8)
    e = bpy.context.scene; e.world = bpy.data.worlds.new("cielo"); e.world.use_nodes = True; f = e.world.node_tree.nodes["Background"]; f.inputs[0].default_value = (0.36, 0.50, 0.78, 1); f.inputs[1].default_value = 0.32
    bpy.ops.object.camera_add(location=(-0.5, 0.4, 1.65)); cam = bpy.context.object; cam.rotation_euler = (V((0.15, 29, 2.45)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 27; e.camera = cam
    e.render.engine = "CYCLES"; e.cycles.device = "CPU"; e.cycles.samples = 20 if prueba else 56; e.cycles.use_denoising = True; e.cycles.max_bounces = 6; e.cycles.volume_bounces = 0; e.cycles.sample_clamp_indirect = 4; e.render.resolution_x, e.render.resolution_y = (560, 315) if prueba else (1280, 720); e.view_settings.view_transform = "AgX"; e.view_settings.look = "AgX - Medium High Contrast"; e.view_settings.exposure = 0.3; e.render.use_persistent_data = True
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 16, -0.7)); bpy.context.object.data.materials.append(material("tierra"))      # tapa el vacío bajo los muros
    lejos = cam.matrix_world.copy(); bpy.context.view_layer.update(); lejos = cam.matrix_world.copy(); cerca = Matrix.Translation((-0.7, 5.6, 1.35)) @ (V((-3.0, 8.0, 1.15)) - V((-0.7, 5.6, 1.35))).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    D = []
    for plano, n in ((True, "1-solo-color"), (False, "2-materiales-pbr")):
        liso_o_pbr(plano); cam.matrix_world = lejos; guardar(dibujar("a"), n); cam.matrix_world = cerca; D.append(dibujar("a"))
    cam.matrix_world = lejos; w = D[0].shape[1]; k = w // 4; D = np.concatenate([D[0][:, k:k + w // 2 - 4], np.ones((D[0].shape[0], 8, 3)), D[1][:, k:k + w // 2 - 4]], 1); guardar(D, "2b-detalle-pbr")
    # reflejos: piso mojado y charcos en lo hondo
    seco = {}
    for o in pisos:
        for i, m in enumerate(o.data.materials):
            if m.name.startswith(("cantera", "tierra", "piedra")): seco[m.name] = seco.get(m.name) or mojar(m); o.data.materials[i] = seco[m.name]
    n = 140; xs, ys = np.linspace(-3, 3, 30), np.linspace(-3, 33, n); X, Y = np.meshgrid(xs, ys); Z = np.array([[-0.024 + 0.050 * noise.noise(V((x * 0.42, y * 0.42, 5))) for x in xs] for y in ys]); g = bpy.data.meshes.new("charco"); g.from_pydata(np.stack([X, Y, Z], 2).reshape(-1, 3).tolist(), [], [(i * 30 + j, i * 30 + j + 1, i * 30 + 31 + j, i * 30 + 30 + j) for i in range(n - 1) for j in range(29)]); g.normals_split_custom_set_from_vertices([(0, 0, 1)] * (n * 30)); g.materials.append(agua()); bpy.context.collection.objects.link(bpy.data.objects.new("charco", g))
    C = dibujar("c"); guardar(C, "3-reflejos"); guardar(brillo(C), "4-luces-con-brillo")
    # luz volumétrica: aire con polvo y humedad
    m, N, L, s = nodos("aire"); v = N.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (0.92, 0.94, 1, 1); v.inputs["Density"].default_value = 0.024; v.inputs["Anisotropy"].default_value = 0.15; L.new(v.outputs[0], s.inputs[1]); bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 16, 5.5)); q = bpy.context.object; q.scale = (22, 46, 12); q.data.materials.append(m)
    D = dibujar("d"); D = brillo(D); guardar(D, "5-luz-volumetrica"); guardar(corregir(D), "6-correccion-de-color")
