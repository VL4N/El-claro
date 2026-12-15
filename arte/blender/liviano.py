"""Piezas livianas para el juego: pocos triángulos y piedra fotografiada compartida.

El detalle fino lo pone la textura. El vértice solo lleva el tono de cada sillar y la sombra de las juntas,
que se multiplican por la foto. Se exporta .gltf + .bin, y las imágenes quedan una sola vez en arte/texturas/.
"""
from comun import *

FOTOS = {"piedra": ("rock_boulder_dry", 1.8), "musgo": ("mossy_rock", 2.6), "losa": ("rock_tile_floor", 2.0),
         "madera": ("weathered_planks", 2.0), "barro": ("clay_plaster", 2.0), "paja": ("reed_roof_04", 3.4),
         "cal": ("clay_plaster", 2.0)}                    # barro encalado y tela: el mismo relieve, con el color aclarado (cal.py)   # archivo y metros que cubre la foto

def material_foto(nombre):
    m = bpy.data.materials.get(nombre)
    if m: return m
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    ruta = os.path.join(RAIZ, "texturas", FOTOS[nombre][0])
    color = N.new("ShaderNodeTexImage"); color.image = bpy.data.images.load(ruta + ("_cal" if nombre == "cal" else "") + "_diff_1k.jpg")
    tono = N.new("ShaderNodeVertexColor"); tono.layer_name = "Color"
    por = N.new("ShaderNodeMix"); por.data_type = "RGBA"; por.blend_type = "MULTIPLY"; por.inputs[0].default_value = 1
    L.new(color.outputs[0], por.inputs[6]); L.new(tono.outputs[0], por.inputs[7]); L.new(por.outputs[2], b.inputs["Base Color"])
    # rugosidad: lo claro es mate, lo oscuro brilla. glTF la lee del canal verde
    rug = N.new("ShaderNodeTexImage"); rug.image = bpy.data.images.load(ruta + "_rough_1k.jpg"); rug.image.colorspace_settings.name = "Non-Color"
    sep = N.new("ShaderNodeSeparateColor"); L.new(rug.outputs[0], sep.inputs[0]); L.new(sep.outputs[1], b.inputs["Roughness"])
    rel = N.new("ShaderNodeTexImage"); rel.image = bpy.data.images.load(ruta + "_nor_gl_1k.jpg"); rel.image.colorspace_settings.name = "Non-Color"
    nm = N.new("ShaderNodeNormalMap"); L.new(rel.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"])
    return m

class Liviana:
    def __init__(self, rnd, nombre):
        self.rnd, self.nombre, self.bm = rnd, nombre, bmesh.new()
        self.color = self.bm.loops.layers.float_color.new("Color")
        self.uv = self.bm.loops.layers.uv.new("UV")

    def bloque(self, centro, tam, giro=(0, 0, 0), foto="piedra", tono=None, canto=0.06, roto=0.14, torcido=0.03, ocultas=(), fondo=0.3, deformar=None, apoyar=None):
        """Sillar de 44 triángulos o menos. `ocultas`: caras que nadie ve, como ((1, 1),) para +y."""
        rnd, bm = self.rnd, self.bm
        self.antes = len(bm.faces)
        mitad = Vector(tam) / 2
        matriz = Matrix.Translation(centro) @ Matrix.Rotation(giro[2], 4, "Z") @ Matrix.Rotation(giro[1], 4, "Y") @ Matrix.Rotation(giro[0], 4, "X")
        tono = rnd.uniform(0.62, 1.0) if tono is None else tono
        calor = rnd.uniform(-0.04, 0.04)
        base = Vector((tono * (0.9 + calor), tono * 0.95, tono * (0.86 - calor)))   # la foto es algo rosada: se lleva al gris cálido de la paleta
        ver = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    e = Vector([s * h + rnd.uniform(-1, 1) * min(torcido, h * 0.1) for s, h in zip((sx, sy, sz), mitad)])
                    c = canto * rnd.uniform(0.6, 1.5) * (rnd.uniform(1.8, 3.6) if rnd.random() < roto else 1)
                    for eje in range(3):              # un vértice por cada cara que toca la esquina
                        p = e.copy()
                        for k, s in enumerate((sx, sy, sz)):
                            if k != eje: p[k] -= s * min(c, mitad[k] * 0.6)
                        ver[(sx, sy, sz, eje)] = bm.verts.new(p)
        def v(eje, s, otros):
            k = [0, 0, 0]; k[eje] = s
            for e, o in otros: k[e] = o
            return tuple(k)
        caras = []
        for eje in range(3):
            a, b = (eje + 1) % 3, (eje + 2) % 3
            for s in (-1, 1):
                caras.append(([ver[(*v(eje, s, ((a, i), (b, j))), eje)] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], {(eje, s)}))
                for t in (-1, 1):                    # cantos: entre la cara (eje, s) y la (a, t)
                    caras.append(([ver[(*v(eje, s, ((a, t), (b, -1))), eje)], ver[(*v(eje, s, ((a, t), (b, 1))), eje)],
                                   ver[(*v(eje, s, ((a, t), (b, 1))), a)], ver[(*v(eje, s, ((a, t), (b, -1))), a)]], {(eje, s), (a, t)}))
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    caras.append(([ver[(sx, sy, sz, e)] for e in range(3)], {(0, sx), (1, sy), (2, sz)}))
        azar = [Vector((rnd.random(), rnd.random())) for _ in range(6)]
        metros = FOTOS[foto][1]
        lados = {}
        for verts, toca in caras:
            if toca <= set(ocultas): continue          # los cantos que dan a una cara visible se quedan
            f = bm.faces.new(verts); f.normal_update()
            if f.normal.dot(f.calc_center_median()) < 0: f.normal_flip()
            f.smooth = True; f.material_index = list(FOTOS).index(foto)
            n = f.normal; eje = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                co = l.vert.co
                u, w = [(co.y, co.z), (co.x, co.z), (co.x, co.y)][eje]
                l[self.uv].uv = Vector((u, w)) / metros + azar[eje * 2 + (n[eje] > 0)]
                # lo que mira a la junta queda oscuro; el frente, claro
                cara_v = next(k[3] for k, q in ver.items() if q is l.vert)
                l[self.color] = (*(base * self.sombra(cara_v, co, fondo)), 1)
        usados = [q for q in ver.values() if q.link_faces]
        for q in ver.values():
            if not q.link_faces: bm.verts.remove(q)
        for q in usados:
            q.co = matriz @ q.co
            if deformar: q.co = deformar(q.co)
            if self.marco: q.co = self.marco @ q.co
        if apoyar is not None: self._dejar_caer(usados, apoyar)
        return usados
    marco = None                                  # transformación extra, para inclinar un conjunto de bloques
    _dejar_caer = Pieza._dejar_caer

    def cara(self, puntos, foto="piedra", color=(0.8, 0.8, 0.75), origen=(0, 0)):
        """Cara plana suelta, con su propia normal. Los puntos van en sentido antihorario vistos de frente."""
        bm = self.bm
        f = bm.faces.new([bm.verts.new(p) for p in puntos]); f.normal_update()
        f.material_index = list(FOTOS).index(foto); f.smooth = False
        eje = max(range(3), key=lambda i: abs(f.normal[i]))
        for l in f.loops:
            c = l.vert.co
            l[self.uv].uv = (Vector([(c.y, c.z), (c.x, c.z), (c.x, c.y)][eje]) + Vector(origen)) / FOTOS[foto][1]
            l[self.color] = (*color, 1)
        if self.marco:
            for v in f.verts: v.co = self.marco @ v.co
        return f

    def caja(self, centro, tam, giro=0.0, foto="piedra", color=(0.2, 0.19, 0.17), sin=()):
        """Caja de 12 triángulos o menos. `giro` es alrededor del eje y; `sin` son caras que no se ven."""
        m = Matrix.Translation(centro) @ Matrix.Rotation(giro, 4, "Y")
        h = Vector(tam) / 2 + Vector((0, self.rnd.uniform(0, 0.012), 0))      # grosor apenas distinto: dos caras en el mismo plano parpadean
        for eje in range(3):
            a, b = (eje + 1) % 3, (eje + 2) % 3
            for s in (-1, 1):
                if (eje, s) in sin: continue
                pts = []
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = [0, 0, 0]; p[eje] = s * h[eje]; p[a] = i * h[a]; p[b] = j * h[b]
                    pts.append(m @ Vector(p))
                self.cara(pts if s > 0 else pts[::-1], foto, color)

    def asentar(self, alto=0.7, oscuro=0.55):
        """Oscurece lo que está pegado al suelo, para que la pieza no parezca flotar."""
        for f in self.bm.faces:
            for l in f.loops:
                k = oscuro + (1 - oscuro) * suave(0, alto, l.vert.co.z)
                c = l[self.color]; l[self.color] = (c[0] * k, c[1] * k, c[2] * k, 1)

    def sombra(self, cara, co, fondo):
        return 1.0 if cara == self.frente else fondo if self.frente is not None else 1.0
    frente = None

    def objeto(self):
        self.bm.normal_update()
        malla = bpy.data.meshes.new(self.nombre)
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        self.bm.to_mesh(malla); self.bm.free()
        usadas = sorted({f.material_index for f in malla.polygons})
        for i in usadas: malla.materials.append(material_foto(list(FOTOS)[i]))
        for f in malla.polygons: f.material_index = usadas.index(f.material_index)
        o = bpy.data.objects.new(self.nombre, malla)
        bpy.context.scene.collection.objects.link(o)
        mod = o.modifiers.new("normales", "WEIGHTED_NORMAL"); mod.weight = 100; mod.keep_sharp = False
        return o

def exportar_liviano(nombre, objetos):
    ruta = os.path.join(RAIZ, "modelos", nombre + ".gltf")
    bpy.ops.object.select_all(action="DESELECT")
    for o in objetos: o.select_set(True)
    bpy.context.view_layer.objects.active = objetos[0]
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_keep_originals=True)
    tris = sum(len(p.vertices) - 2 for o in objetos for p in o.data.polygons)
    print(f"LISTO {nombre}: {tris} triángulos, {os.path.getsize(ruta[:-5] + '.bin') // 1024} KB sin contar las texturas compartidas")
