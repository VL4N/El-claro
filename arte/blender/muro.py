"""Tramo de muro de las ruinas de El Claro, hecho en Blender por script.

Uso:  python arte/blender/muro.py [semilla]
Escribe arte/modelos/muro-<semilla>.glb y una vista previa en arte/vistas/.
Medidas de docs/08-direccion-de-arte.md: una celda son 6 m; el muro mide 6 x 6 m de planta y unos 8 de alto.
"""
import bpy, bmesh, random, sys, os, math
from mathutils import Vector

semilla = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 1
rnd = random.Random(semilla)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

bpy.ops.wm.read_factory_settings(use_empty=True)

ANCHO, FONDO, ALTO = 6.0, 6.0, 8.0
HILADAS = 8
alto_hilada = ALTO / HILADAS

def material(nombre, color, rugosidad=0.9):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rugosidad
    return m

# tres tonos de piedra y musgo: cada sillar recibe uno, así el muro no es una mancha uniforme
piedras = [material(f"piedra{i}", c) for i, c in enumerate([(0.33, 0.31, 0.26), (0.29, 0.27, 0.23), (0.37, 0.35, 0.30)])]
musgo = material("musgo", (0.16, 0.22, 0.09), 1.0)

def sillar(x, y, z, sx, sy, sz, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    o = bpy.context.object
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    # cantos gastados
    bev = o.modifiers.new("canto", "BEVEL"); bev.width = 0.07; bev.segments = 2
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="canto")
    o.data.materials.append(mat)
    # nada está del todo recto en una ruina
    o.rotation_euler = (rnd.uniform(-0.012, 0.012), rnd.uniform(-0.012, 0.012), rnd.uniform(-0.01, 0.01))
    return o

piezas = []
junta = 0.04
for h in range(HILADAS):
    z = h * alto_hilada + alto_hilada / 2
    # las hiladas de arriba están rotas: faltan sillares
    rota = h >= HILADAS - 2
    for cara in ("frente", "fondo", "izq", "der"):
        n = 3 if h % 2 == 0 else 2          # juntas alternadas
        largo = ANCHO / n
        for i in range(n):
            if rota and rnd.random() < (0.55 if h == HILADAS - 1 else 0.25):
                continue
            centro = -ANCHO / 2 + largo * (i + 0.5)
            grosor = 1.1 + rnd.uniform(-0.08, 0.12)
            az = alto_hilada - junta + rnd.uniform(-0.05, 0.02)
            mat = musgo if (h <= 1 and rnd.random() < 0.25) or rnd.random() < 0.06 else rnd.choice(piedras)
            if cara == "frente":  o = sillar(centro, -FONDO / 2 + grosor / 2, z, largo - junta, grosor, az, mat)
            elif cara == "fondo": o = sillar(centro, FONDO / 2 - grosor / 2, z, largo - junta, grosor, az, mat)
            elif cara == "izq":   o = sillar(-ANCHO / 2 + grosor / 2, centro, z, grosor, largo - junta, az, mat)
            else:                 o = sillar(ANCHO / 2 - grosor / 2, centro, z, grosor, largo - junta, az, mat)
            piezas.append(o)
# relleno interior, para que no se vea hueco por las roturas
piezas.append(sillar(0, 0, (ALTO - 2 * alto_hilada) / 2, ANCHO - 1.6, FONDO - 1.6, ALTO - 2 * alto_hilada, piedras[1]))
# manchas de musgo en lo alto
for _ in range(5):
    piezas.append(sillar(rnd.uniform(-2.2, 2.2), rnd.uniform(-2.2, 2.2), ALTO - 2 * alto_hilada + 0.06, rnd.uniform(0.8, 1.6), rnd.uniform(0.8, 1.6), 0.12, musgo))

bpy.ops.object.select_all(action="DESELECT")
for o in piezas: o.select_set(True)
bpy.context.view_layer.objects.active = piezas[0]
bpy.ops.object.join()
muro = bpy.context.object
muro.name = "Muro"
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
tris = sum(len(p.vertices) - 2 for p in muro.data.polygons)

os.makedirs(os.path.join(RAIZ, "modelos"), exist_ok=True)
glb = os.path.join(RAIZ, "modelos", f"muro-{semilla}.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True)

# ---- vista previa: suelo, una persona de 1,8 m para la escala, sol bajo
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
bpy.context.object.data.materials.append(material("suelo", (0.42, 0.40, 0.34)))
bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.5, location=(-1.6, -4.3, 0.75))
bpy.context.object.data.materials.append(material("persona", (0.18, 0.44, 0.70), 0.6))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(-1.6, -4.3, 1.68))
bpy.context.object.data.materials.append(bpy.data.materials["persona"])
bpy.ops.object.light_add(type="SUN", location=(0, 0, 20)); sol = bpy.context.object
sol.data.energy = 3.2; sol.data.angle = 0.05; sol.rotation_euler = (math.radians(58), 0, math.radians(-38))
mundo = bpy.data.worlds.new("cielo"); mundo.use_nodes = True
mundo.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.66, 0.70, 1); mundo.node_tree.nodes["Background"].inputs[1].default_value = 0.7
bpy.context.scene.world = mundo
bpy.ops.object.camera_add(location=(12.5, -15.5, 9.5)); cam = bpy.context.object
cam.rotation_euler = (Vector((0, 0, 3.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 50
esc = bpy.context.scene
esc.camera = cam
esc.render.engine = "CYCLES"; esc.cycles.device = "CPU"; esc.cycles.samples = 48; esc.cycles.use_denoising = False
esc.render.resolution_x = 720; esc.render.resolution_y = 720
esc.view_settings.view_transform = "Standard"
os.makedirs(os.path.join(RAIZ, "vistas"), exist_ok=True)
esc.render.filepath = os.path.join(RAIZ, "vistas", f"muro-{semilla}.png")
bpy.ops.render.render(write_still=True)
print(f"MURO listo: {tris} triángulos, {os.path.getsize(glb) // 1024} KB -> {glb}")
