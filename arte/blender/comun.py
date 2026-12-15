"""Lo que comparten los modelos de las ruinas: piedra gastada, musgo, exportación y vista previa.

La forma se arma con pocos polígonos. En los vértices va pintado el tono de cada sillar y, en el alfa, las ganas
que tiene el musgo de crecer ahí (arriba y cerca del suelo). Con eso un material de Blender calcula vetas, manchas,
liquen, grietas y relieve, y todo se hornea en dos texturas (color y normales) que viajan dentro del .glb.
Medidas en metros. El suelo está en z = 0 y la pieza centrada en su celda de 6 x 6.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, noise

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def lineal(hexa):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return Vector([v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c])

# paleta de docs/08-direccion-de-arte.md
PIEDRA, LOSA, MUSGO, TIERRA = lineal("#9a9484"), lineal("#b5ae9b"), lineal("#6f8050"), lineal("#4d473b")
MARCA = lineal("#5f82c2")

def semilla(defecto=1):
    return int(sys.argv[-1]) if sys.argv[-1].isdigit() else defecto

def suave(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

class Pieza:
    """Una malla que se va armando por bloques, con color por vértice."""
    def __init__(self, rnd, nombre, musgo=0.4):
        self.rnd, self.nombre, self.musgo = rnd, nombre, musgo
        self.bm = bmesh.new()
        self.capa = self.bm.verts.layers.float_color.new("Color")
        self.azar = Vector([rnd.uniform(-50, 50) for _ in range(3)])

    def _pintar(self, verts, color, musgo, tono):
        self.bm.normal_update()
        for v in verts:
            c = color * tono * (1 + 0.16 * noise.noise(v.co * 1.3 + self.azar))
            ganas = 0.0
            if musgo > 0:
                mancha = noise.noise(v.co * 0.8 + self.azar * 2) + 0.4 * noise.noise(v.co * 3.1 + self.azar)
                ganas = max(0.0, mancha + 0.55 * max(0, v.normal.z) + 0.35 * suave(1.6, 0, v.co.z) + musgo)
            v[self.capa] = (*c, ganas)

    def bloque(self, centro, tam, giro=(0, 0, 0), color=PIEDRA, canto=0.06, paso=0.8, desgaste=0.03,
               roturas=1, musgo=None, tono=None, apoyar=None):
        """Sillar con cantos redondeados, superficie irregular y esquinas rotas."""
        rnd, bm = self.rnd, self.bm
        mitad = Vector(tam) / 2
        canto = min(canto, min(mitad) * 0.45)
        ejes = []
        for h in mitad:
            n = max(1, round((2 * h - 2 * canto) / paso))
            ejes.append([-h] + [-h + canto + (2 * h - 2 * canto) * i / n for i in range(n + 1)] + [h])
        golpes = [(Vector([rnd.choice((-1, 1)) * h for h in mitad]), rnd.uniform(0.18, 0.42) * min(1.0, min(tam)))
                  for _ in range(roturas)]
        desfase = Vector([rnd.uniform(-50, 50) for _ in range(3)])
        matriz = Matrix.Translation(centro) @ Matrix.Rotation(giro[2], 4, "Z") @ Matrix.Rotation(giro[1], 4, "Y") @ Matrix.Rotation(giro[0], 4, "X")
        hechos = {}
        def vert(p):
            clave = tuple(round(c, 5) for c in p)
            if clave not in hechos:
                q = Vector([max(-h + canto, min(h - canto, c)) for c, h in zip(p, mitad)])
                d = Vector(p) - q
                r = q + d.normalized() * canto
                r += d.normalized() * desgaste * noise.noise(r * 1.7 + desfase)
                for esquina, radio in golpes:
                    lejos = (Vector(p) - esquina).length
                    if lejos < radio * 1.6:
                        r = r.lerp(Vector((0, 0, 0)), 0.28 * (1 - lejos / (radio * 1.6)) * min(1, radio / max(0.2, r.length) * 1.6))
                hechos[clave] = bm.verts.new(matriz @ r)
            return hechos[clave]
        for eje in range(3):
            u, w = (eje + 1) % 3, (eje + 2) % 3
            for lado in (-1, 1):
                for i in range(len(ejes[u]) - 1):
                    for j in range(len(ejes[w]) - 1):
                        cara = []
                        for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            p = [0, 0, 0]; p[eje] = lado * mitad[eje]; p[u] = ejes[u][a]; p[w] = ejes[w][b]
                            cara.append(vert(p))
                        f = bm.faces.new(cara if lado > 0 else cara[::-1]); f.smooth = True
        verts = list(hechos.values())
        if apoyar is not None:
            self._dejar_caer(verts, apoyar)
        self._pintar(verts, color, self.musgo if musgo is None else musgo, rnd.uniform(0.86, 1.12) if tono is None else tono)
        return verts

    def _dejar_caer(self, verts, hundir):
        """Baja el bloque hasta tocar lo que ya hay debajo, o el suelo."""
        from mathutils.bvhtree import BVHTree
        propios = set(verts)
        otras = [f for f in self.bm.faces if f.verts[0] not in propios]
        arbol = None
        if otras:
            ids, puntos = {}, []
            for f in otras:
                for v in f.verts:
                    if v not in ids: ids[v] = len(puntos); puntos.append(v.co.copy())
            arbol = BVHTree.FromPolygons(puntos, [[ids[v] for v in f.verts] for f in otras])
        alza = 20 - min(v.co.z for v in verts)
        for v in verts: v.co.z += alza
        baja = min(v.co.z for v in verts)
        if arbol:
            for v in verts:
                golpe = arbol.ray_cast(v.co, Vector((0, 0, -1)))
                if golpe[0]: baja = min(baja, golpe[3])
        for v in verts: v.co.z -= baja + hundir

    def prisma(self, poli, z0, z1, color=PIEDRA, canto=0.04, musgo=None, tono=None):
        """Losa con la planta que se le dé (puntos en sentido antihorario), para pedazos partidos."""
        bm, n = self.bm, len(poli)
        dentro = []
        for i, p in enumerate(poli):
            a, b = (p - poli[i - 1]).normalized(), (poli[(i + 1) % n] - p).normalized()
            m = Vector((-a.y - b.y, a.x + b.x))
            dentro.append(p + m.normalized() * canto if m.length > 1e-4 else p.copy())
        aros = [[bm.verts.new((p.x, p.y, z)) for p in pts] for pts, z in ((poli, z0), (poli, z1 - canto), (dentro, z1))]
        for bajo, alto in zip(aros, aros[1:]):
            for i in range(n):
                f = bm.faces.new((bajo[i], bajo[(i + 1) % n], alto[(i + 1) % n], alto[i])); f.smooth = False
        tapa = bm.faces.new(aros[2])
        bmesh.ops.triangulate(bm, faces=[tapa])
        self._pintar([v for a in aros for v in a], color, self.musgo if musgo is None else musgo,
                     self.rnd.uniform(0.9, 1.08) if tono is None else tono)

    def mata(self, x, y, z, radio, alto=0.05):
        """Mata de musgo: un bulto chato."""
        bm, n = self.bm, 8
        cima = bm.verts.new((x, y, z + alto)); cima[self.capa] = (*MUSGO, 2)
        aros = []
        for r, h in ((0.6, 0.75), (1, -0.2)):
            aro = []
            for i in range(n):
                a = i * 2 * math.pi / n; k = radio * r * (1 + 0.35 * noise.noise(Vector((x * 3 + math.cos(a), y * 3 + math.sin(a), r))))
                v = bm.verts.new((x + k * math.cos(a), y + k * math.sin(a), z + alto * h)); v[self.capa] = (*MUSGO, 2 if r < 1 else 1.4)
                aro.append(v)
            aros.append(aro)
        for i in range(n):
            j = (i + 1) % n
            for f in ((cima, aros[0][i], aros[0][j]), (aros[0][i], aros[1][i], aros[1][j], aros[0][j])):
                bm.faces.new(f).smooth = True

    def objeto(self):
        malla = bpy.data.meshes.new(self.nombre)
        self.bm.to_mesh(malla); self.bm.free()
        malla.color_attributes.active_color_index = 0
        malla.color_attributes.render_color_index = 0
        malla.materials.append(material_ruina())
        o = bpy.data.objects.new(self.nombre, malla)
        bpy.context.scene.collection.objects.link(o)
        return o

def empezar():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def material_ruina():
    """Piedra vieja por nodos. Solo vive en Blender: al exportar se hornea."""
    m = bpy.data.materials.get("ruina")
    if m: return m
    m = bpy.data.materials.new("ruina"); m.use_nodes = True
    arbol = m.node_tree; N, L = arbol.nodes, arbol.links
    def con(a, b):
        if isinstance(a, (int, float)): b.default_value = a
        else: L.new(a, b)
    def mate(op, a, b=0.0, c=None):
        n = N.new("ShaderNodeMath"); n.operation = op; con(a, n.inputs[0]); con(b, n.inputs[1])
        if c is not None: con(c, n.inputs[2])
        return n.outputs[0]
    def rango(x, a, b, c=0.0, d=1.0):
        n = N.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; con(x, n.inputs[0])
        for i, v in enumerate((a, b, c, d)): n.inputs[i + 1].default_value = v
        return n.outputs[0]
    def mezcla(f, a, b, modo="MIX"):
        n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = modo; con(f, n.inputs[0])
        for x, e in ((a, n.inputs[6]), (b, n.inputs[7])):
            if hasattr(x, "is_output"): L.new(x, e)
            else: e.default_value = (*x, 1)
        return n.outputs[2]
    coord = N.new("ShaderNodeTexCoord").outputs["Object"]
    def ruido(escala, detalle=6, aspereza=0.6, torcer=0.0):
        n = N.new("ShaderNodeTexNoise"); L.new(coord, n.inputs["Vector"])
        for k, v in (("Scale", escala), ("Detail", detalle), ("Roughness", aspereza), ("Distortion", torcer)): n.inputs[k].default_value = v
        return n.outputs[0]
    def gris(x):
        n = N.new("ShaderNodeCombineColor")
        for e in n.inputs: con(x, e) if e.type == "VALUE" and e.name in ("Red", "Green", "Blue") else None
        return n.outputs[0]

    vc = N.new("ShaderNodeVertexColor"); vc.layer_name = "Color"
    color, ganas = vc.outputs["Color"], vc.outputs["Alpha"]
    grande, medio, fino, grano = ruido(0.9, 4, 0.55, 0.6), ruido(4.5, 8, 0.65, 0.4), ruido(22, 6, 0.7), ruido(90, 3, 0.7)

    # grietas: bordes de celdas de Voronoi torcidas, solo en algunas zonas
    torcido = N.new("ShaderNodeMix"); torcido.data_type = "VECTOR"; torcido.inputs[0].default_value = 0.22
    n = N.new("ShaderNodeTexNoise"); L.new(coord, n.inputs["Vector"]); n.inputs["Scale"].default_value = 2.6; n.inputs["Detail"].default_value = 6
    L.new(coord, torcido.inputs[4]); L.new(n.outputs[1], torcido.inputs[5])
    vor = N.new("ShaderNodeTexVoronoi"); vor.feature = "DISTANCE_TO_EDGE"; vor.inputs["Scale"].default_value = 1.15
    L.new(torcido.outputs[1], vor.inputs["Vector"])
    grieta = mate("MULTIPLY", rango(vor.outputs["Distance"], 0.0, 0.014, 1, 0), rango(ruido(1.1, 2), 0.52, 0.6))
    # picaduras de la piedra
    picos = rango(ruido(34, 3, 0.5), 0.60, 0.72)
    picos = mate("MULTIPLY", picos, rango(medio, 0.42, 0.6))

    c = mezcla(1.0, color, gris(rango(grande, 0.3, 0.7, 0.72, 1.14)), "MULTIPLY")
    c = mezcla(1.0, c, gris(rango(medio, 0.3, 0.7, 0.68, 1.2)), "MULTIPLY")
    c = mezcla(1.0, c, gris(rango(grano, 0.3, 0.7, 0.8, 1.16)), "MULTIPLY")
    c = mezcla(mate("MULTIPLY", rango(ruido(1.7, 5, 0.6, 1.0), 0.5, 0.68), 0.45), c, (0.23, 0.16, 0.085))        # óxido y tierra
    c = mezcla(mate("MULTIPLY", rango(ruido(2.4, 7, 0.7, 0.8), 0.54, 0.68), 0.6), c, (0.075, 0.07, 0.058))       # mugre oscura
    liquen = mate("MULTIPLY", rango(ruido(7, 5, 0.75, 0.3), 0.6, 0.65), rango(ruido(0.8, 2), 0.48, 0.6))
    c = mezcla(mate("MULTIPLY", liquen, 0.65), c, (0.46, 0.46, 0.36))
    c = mezcla(mate("MULTIPLY", picos, 0.5), c, (0.09, 0.08, 0.065))
    c = mezcla(mate("MULTIPLY", grieta, 0.85), c, (0.03, 0.027, 0.02))

    # musgo: el borde lo decide el ruido fino, para que no sea una mancha de aerógrafo
    borde = mate("ADD", mate("MULTIPLY", mate("SUBTRACT", medio, 0.5), 1.5), mate("MULTIPLY", mate("SUBTRACT", fino, 0.5), 0.9))
    musgo = rango(mate("ADD", ganas, borde), 0.92, 1.12)
    verde = mezcla(rango(fino, 0.35, 0.65), (0.028, 0.042, 0.012), (0.115, 0.145, 0.038))
    verde = mezcla(mate("MULTIPLY", rango(grande, 0.45, 0.65), 0.45), verde, (0.17, 0.15, 0.05))
    c = mezcla(musgo, c, verde)
    # mugre en los rincones y las juntas
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.35; ao.samples = 6
    c = mezcla(1.0, c, gris(rango(ao.outputs["AO"], 0.15, 0.85, 0.3, 1.0)), "MULTIPLY")

    alto = mate("ADD", mate("MULTIPLY", medio, 0.05), mate("MULTIPLY", fino, 0.018))
    alto = mate("ADD", alto, mate("MULTIPLY", grano, 0.004))
    alto = mate("SUBTRACT", alto, mate("MULTIPLY", grieta, 0.03))
    alto = mate("SUBTRACT", alto, mate("MULTIPLY", picos, 0.012))
    alto = mate("ADD", alto, mate("MULTIPLY", musgo, mate("MULTIPLY_ADD", fino, 0.05, 0.012)))
    bulto = N.new("ShaderNodeBump"); bulto.inputs["Distance"].default_value = 1.0; bulto.inputs["Strength"].default_value = 0.85
    L.new(alto, bulto.inputs["Height"])
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.93
    L.new(c, b.inputs["Base Color"]); L.new(bulto.outputs["Normal"], b.inputs["Normal"])
    emite = N.new("ShaderNodeEmission"); emite.name = "emite"; L.new(c, emite.inputs["Color"])
    return m

def hornear(o, lado=1024):
    """Pasa el material de nodos a dos imágenes y deja el objeto con un material simple que glTF entiende."""
    esc = bpy.context.scene
    esc.render.engine = "CYCLES"; esc.cycles.device = "CPU"
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    o.data.uv_layers.new(name="UV")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=3 / lado)
    bpy.ops.object.mode_set(mode="OBJECT")
    m = material_ruina(); N, L = m.node_tree.nodes, m.node_tree.links
    sale = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    destino = N.new("ShaderNodeTexImage"); N.active = destino
    esc.render.bake.margin = 6
    imagenes = {}
    for tipo, muestras in (("color", 12), ("normal", 4)):
        img = bpy.data.images.new(f"{o.name}-{tipo}", lado, lado)
        if tipo == "normal": img.colorspace_settings.name = "Non-Color"
        destino.image = img
        fuente = N["emite"].outputs[0] if tipo == "color" else N["Principled BSDF"].outputs[0]
        L.new(fuente, sale.inputs["Surface"])
        esc.cycles.samples = muestras
        bpy.ops.object.bake(type="EMIT" if tipo == "color" else "NORMAL")
        img.pack(); imagenes[tipo] = img
    L.new(N["Principled BSDF"].outputs[0], sale.inputs["Surface"]); N.remove(destino)
    f = bpy.data.materials.new(f"{o.name}-piedra"); f.use_nodes = True
    N, L = f.node_tree.nodes, f.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.93
    t = N.new("ShaderNodeTexImage"); t.image = imagenes["color"]; L.new(t.outputs[0], b.inputs["Base Color"])
    t = N.new("ShaderNodeTexImage"); t.image = imagenes["normal"]
    nm = N.new("ShaderNodeNormalMap"); L.new(t.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"])
    o.data.materials.clear(); o.data.materials.append(f)

def material(nombre, color, rugosidad=0.9):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rugosidad
    return m

def exportar(nombre, objetos, lado=1024):
    for o in objetos: hornear(o, lado)
    os.makedirs(os.path.join(RAIZ, "modelos"), exist_ok=True)
    ruta = os.path.join(RAIZ, "modelos", nombre + ".glb")
    bpy.ops.object.select_all(action="DESELECT")
    for o in objetos: o.select_set(True)
    bpy.context.view_layer.objects.active = objetos[0]
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_apply=True,
                              export_vertex_color="NONE", export_image_format="JPEG", export_image_quality=82)
    tris = sum(len(p.vertices) - 2 for o in objetos for p in o.data.polygons)
    print(f"LISTO {nombre}: {tris} triángulos, {os.path.getsize(ruta) // 1024} KB")

def persona(x, y, z=0):
    mat = bpy.data.materials.get("persona") or material("persona", (0.18, 0.44, 0.70), 0.6)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.5, location=(x, y, z + 0.75)); bpy.context.object.data.materials.append(mat)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(x, y, z + 1.6)); bpy.context.object.data.materials.append(mat)

def tierra():
    """Suelo de tierra de las vistas previas. No se exporta."""
    m = material("tierra", (0.2, 0.16, 0.1)); N, L = m.node_tree.nodes, m.node_tree.links
    r = N.new("ShaderNodeTexNoise"); r.inputs["Scale"].default_value = 1.2; r.inputs["Detail"].default_value = 12; r.inputs["Roughness"].default_value = 0.7
    L.new(N.new("ShaderNodeTexCoord").outputs["Object"], r.inputs["Vector"])
    rampa = N.new("ShaderNodeValToRGB"); L.new(r.outputs[0], rampa.inputs[0])
    rampa.color_ramp.elements[0].position = 0.35; rampa.color_ramp.elements[0].color = (0.07, 0.075, 0.03, 1)
    rampa.color_ramp.elements[1].position = 0.65; rampa.color_ramp.elements[1].color = (0.23, 0.18, 0.11, 1)
    L.new(rampa.outputs[0], N["Principled BSDF"].inputs["Base Color"])
    b = N.new("ShaderNodeBump"); b.inputs["Distance"].default_value = 0.12; L.new(r.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"])
    return m

def vista(nombre, camara, mira, suelo=0.0, lente=50, ancho=720, alto=720, muestras=64):
    """Misma luz y mismo suelo para todas las piezas, así se pueden comparar."""
    bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, suelo))
    bpy.context.object.data.materials.append(tierra())
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 20)); sol = bpy.context.object
    sol.data.energy = 4.5; sol.data.angle = 0.02; sol.data.color = (1.0, 0.86, 0.68); sol.rotation_euler = (math.radians(50), 0, math.radians(-38))
    esc = bpy.context.scene
    mundo = bpy.data.worlds.new("cielo"); mundo.use_nodes = True
    fondo = mundo.node_tree.nodes["Background"]
    fondo.inputs[0].default_value = (0.50, 0.62, 0.78, 1); fondo.inputs[1].default_value = 0.75
    esc.world = mundo
    bpy.ops.object.camera_add(location=camara); cam = bpy.context.object
    cam.rotation_euler = (Vector(mira) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lente
    esc.camera = cam
    esc.render.engine = "CYCLES"; esc.cycles.device = "CPU"; esc.cycles.samples = muestras; esc.cycles.use_denoising = True
    esc.render.resolution_x, esc.render.resolution_y = ancho, alto
    esc.view_settings.view_transform = "AgX"; esc.view_settings.look = "AgX - Medium High Contrast"; esc.view_settings.exposure = 0.35
    os.makedirs(os.path.join(RAIZ, "vistas"), exist_ok=True)
    esc.render.filepath = os.path.join(RAIZ, "vistas", nombre + ".png")
    bpy.ops.render.render(write_still=True)
