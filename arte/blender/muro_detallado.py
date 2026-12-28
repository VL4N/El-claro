"""Tramo de muro con calidad para Unreal: el desgaste es geometría, no solo foto. Ocupa la misma celda de 6 x 6 m que los livianos.

Uso:  blender --background --python arte/blender/muro_detallado.py -- [vista|exportar|antes] [semilla]
El color de vértice lleva dos cosas: RGB, el tono (sillar, mugre, sombra de las juntas), y alfa, cuánto musgo hay.
En Unreal el material mezcla la piedra y el musgo con ese alfa, igual que `material_mezcla` aquí.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *
import numpy as np

V = Vector; ruido = noise.noise
PASO, G, JUNTA = 0.055, 1.1, 0.02

class Detallada:
    def __init__(self, rnd): self.rnd = rnd; self.co, self.tono, self.caras, self.uvs = [], [], [], []

    def lineas(self, h):
        """Cortes de un lado: apretados en los bordes, que es donde se desgasta la piedra."""
        b = [0, 0.012, 0.03, 0.055, 0.085]; b = [x for x in b if x < h * 0.6]; libre = 2 * (h - b[-1]); n = max(1, round(libre / PASO))
        return [-h + x for x in b] + [-h + b[-1] + libre * i / n for i in range(1, n)] + [h - x for x in reversed(b)]

    def piedra(self, centro, tam, giro=(0, 0, 0), enteras=(), nada=(), tinte=(1, 1, 1), partido=5, grieta=0.3, musgo=0.0, fondo=0.28):
        """Sillar gastado. `enteras`: caras (eje, signo) visibles del todo; las demás solo se hacen hasta `fondo` metros desde el frente (-y)."""
        r = self.rnd; h = V(tam) / 2; s = V((r.uniform(-90, 90), r.uniform(-90, 90), r.uniform(-90, 90)))
        M = Matrix.Translation(centro) @ Matrix.Rotation(giro[2], 4, "Z") @ Matrix.Rotation(giro[1], 4, "Y") @ Matrix.Rotation(giro[0], 4, "X"); R = M.to_3x3()
        cortes = []                                   # trozos partidos: planos que se comen esquinas y bordes
        for _ in range(partido):
            d = V([r.choice((-1, 1)) * r.uniform(0.35, 1) for _ in range(3)])
            if r.random() < 0.65: d[r.randrange(3)] *= 0.12
            d.normalize(); tope = sum(abs(d[i]) * h[i] for i in range(3)); cortes.append((d, tope - r.uniform(0.035, 0.13) * (1.8 if r.random() < 0.22 else 1)))
        raja = (V((r.uniform(-1, 1), r.uniform(-0.3, 0.3), r.uniform(-0.5, 0.5))).normalized(), r.uniform(-0.25, 0.25) * h.x) if r.random() < grieta else None
        vistos = {}
        def vert(p):
            k = (round(p[0], 4), round(p[1], 4), round(p[2], 4))
            if k in vistos: return vistos[k]
            p = V(p); a = p + s; radio = min(0.05 + 0.045 * ruido(a * 1.7) + 0.02 * ruido(a * 6), min(h) * 0.7); radio = max(radio, 0.012)
            q = V([max(-(h[i] - radio), min(h[i] - radio, p[i])) for i in range(3)]); n = p - q
            n = n.normalized() if n.length > 1e-6 else V((0, -1, 0)); c = q + n * radio
            hoyo = max(0, 0.32 - noise.voronoi(a * 4.5)[0][0]) * suave(0.0, 0.35, ruido(a * 1.3)); baja = 0
            c += n * (0.026 * ruido(a * 1.1) + 0.014 * ruido(a * 3.3) + 0.007 * ruido(a * 8) + 0.0035 * ruido(a * 19) - 0.09 * hoyo)
            for d, tope in cortes:
                pasa = c.dot(d) - tope - 0.012 * ruido(a * 5) - 0.006 * ruido(a * 14)
                if pasa > 0: c -= d * pasa; baja = max(baja, min(1, pasa / 0.03))
            if raja:
                l = abs(p.dot(raja[0]) - raja[1] + 0.07 * ruido(a * 2.2) + 0.02 * ruido(a * 9)); hondo = max(0, 1 - l / 0.03) * suave(-0.35, 0.1, ruido(a * 0.9)); c -= n * 0.045 * hondo; baja -= hondo
            m = M @ c; nm = R @ n; e = m * 0.8
            # musgo: donde el agua se queda (arriba, abajo del muro, en las juntas) y a manchas
            orilla = max(suave(0.10, 0.0, h[i] - abs(p[i])) for i in (0, 2)); mancha = ruido(e) + 0.5 * ruido(e * 2.7) + 0.22 * ruido(e * 7)
            v = musgo + 0.62 * suave(0.25, 0.9, nm.z) + 0.3 * suave(1.5, 0.0, m.z) + 0.2 * orilla + 0.12 * hoyo * 5 + 0.8 * mancha - 0.36 - 0.3 * max(0, baja)
            v = suave(0.0, 0.42, v); c += n * v * (0.012 + 0.014 * ruido(a * 13) + 0.008 * ruido(a * 27)); m = M @ c
            # mugre que chorrea, fractura fresca más clara, hoyos oscuros
            lado = m.x if abs(nm.y) > abs(nm.x) else m.y; chorro = suave(0.0, 0.55, ruido(V((lado * 2.6, m.z * 0.22, 5))) + 0.3 * ruido(V((lado * 9, m.z * 0.5, 9))))
            t = (1 + 0.14 * ruido(a * 1.6)) * (1 - 0.42 * chorro * (1 - max(0, baja))) * (1 + 0.16 * max(0, baja)) * (1 - 0.5 * max(0, -baja)) * (1 - min(0.5, hoyo * 1.6)) * (0.72 + 0.28 * suave(0, 0.9, m.z))
            self.co.append(tuple(m)); self.tono.append((*[max(0, min(1, t * k * (1 - 0.15 * v))) for k in tinte], v)); vistos[k] = len(self.co) - 1; return vistos[k]
        L = [self.lineas(x) for x in h]
        for eje in range(3):
            a, b = (eje + 1) % 3, (eje + 2) % 3
            for sg in (-1, 1):
                if (eje, sg) in nada: continue
                g = r.uniform(0, 6.28); cg, sn = math.cos(g), math.sin(g); du, dv = r.random(), r.random(); f = FOTOS["piedra"][1]
                for i in range(len(L[a]) - 1):
                    for j in range(len(L[b]) - 1):
                        q = []
                        for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            p = [0, 0, 0]; p[eje] = sg * h[eje]; p[a] = L[a][x]; p[b] = L[b][y]; q.append(p)
                        if (eje, sg) not in enteras and eje != 1 and min(k[1] for k in q) > -h.y + fondo: continue
                        if sg < 0: q.reverse()
                        self.caras.append([vert(k) for k in q]); self.uvs.extend(((k[a] * cg - k[b] * sn) / f + du, (k[a] * sn + k[b] * cg) / f + dv) for k in q)

    def hierba(self, base, n, alto):
        """Mata de hojas finas, curvadas por su peso."""
        r = self.rnd
        for _ in range(n):
            g = r.uniform(0, 6.28); d = V((math.cos(g), math.sin(g), 0)); l = V((-d.y, d.x, 0)); a = alto * r.uniform(0.5, 1.15); o = V(base) + d * r.uniform(0, 0.05) + l * r.uniform(-0.05, 0.05); w = r.uniform(0.005, 0.011); vu = r.uniform(0.2, 0.9); k = r.uniform(0.75, 1); u = r.random(); ant = None
            for i in range(5):
                t = i / 4; c = o + d * vu * a * t * t * 0.8 + V((0, 0, a * (t - 0.35 * vu * t * t))); q = []
                for s in (-1, 1): self.co.append(tuple(c + l * s * w * (1 - t * 0.92))); self.tono.append((k * (0.45 + 0.55 * t), k * (0.5 + 0.5 * t), k * 0.35, 1)); q.append(len(self.co) - 1)
                if ant:
                    self.caras.append([ant[0], ant[1], q[1], q[0]]); self.uvs.extend([(u, t * 0.1), (u + 0.01, t * 0.1), (u + 0.01, t * 0.1 + 0.03), (u, t * 0.1 + 0.03)])
                ant = q

    def objeto(self, nombre):
        m = bpy.data.meshes.new(nombre); m.from_pydata(self.co, [], self.caras); uv = m.uv_layers.new(name="UV"); uv.data.foreach_set("uv", np.array(self.uvs, np.float32).ravel())
        c = m.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.array(self.tono, np.float32).ravel()); m.color_attributes.active_color = c
        m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); o = bpy.data.objects.new(nombre, m); bpy.context.scene.collection.objects.link(o); return o

def material_mezcla(base="piedra", otra="musgo"):
    """Dos fotos, por ejemplo piedra y musgo, mezcladas por el alfa del vértice. La foto del musgo rompe el borde, para que no se vea un degradado."""
    m = bpy.data.materials.new(f"{base}-y-{otra}"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    def foto(quien, fin, dato):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(RAIZ, "texturas", FOTOS[quien][0] + ("_cal" if quien == "cal" and fin == "diff" else "") + f"_{fin}_1k.jpg"), check_existing=True)
        if dato: t.image.colorspace_settings.name = "Non-Color"
        return t.outputs[0]
    def mezcla(a, c, f, modo="MIX"):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = modo; x.inputs[0].default_value = 1
        if f: L.new(f, x.inputs[0])
        L.new(a, x.inputs[6]); L.new(c, x.inputs[7]); return x.outputs[2]
    def cuenta(op, a, k, c=None):
        x = N.new("ShaderNodeMath"); x.operation = op; L.new(a, x.inputs[0]); x.inputs[1].default_value = k
        if c: L.new(c, x.inputs[1])
        x.use_clamp = op == "MULTIPLY"; return x.outputs[0]
    at = N.new("ShaderNodeVertexColor"); at.layer_name = "Color"; verde = foto(otra, "diff", False); gris = N.new("ShaderNodeRGBToBW"); L.new(verde, gris.inputs[0])
    f = cuenta("ADD", at.outputs[1], 0, cuenta("SUBTRACT", gris.outputs[0], 0.62)); f = cuenta("MULTIPLY", f, 5)
    L.new(mezcla(mezcla(foto(base, "diff", False), verde, f), at.outputs[0], None, "MULTIPLY"), b.inputs["Base Color"])
    sep = N.new("ShaderNodeSeparateColor"); L.new(mezcla(foto(base, "rough", True), foto(otra, "rough", True), f), sep.inputs[0]); L.new(sep.outputs[1], b.inputs["Roughness"])
    nm = N.new("ShaderNodeNormalMap"); L.new(mezcla(foto(base, "nor_gl", True), foto(otra, "nor_gl", True), f), nm.inputs["Color"]); L.new(nm.outputs[0], b.inputs["Normal"]); return m

def sombrear(o, fuerza=0.75, muestras=32):
    """Calcula la sombra de los rincones y la multiplica por el tono. Suave: Unreal agrega la suya."""
    m = o.data; c = m.color_attributes["Color"]; n = len(m.vertices); tono = np.empty(n * 4, np.float32); c.data.foreach_get("color", tono)
    s = m.color_attributes.new("sombra", "FLOAT_COLOR", "POINT"); m.color_attributes.active_color = s
    e = bpy.context.scene; e.render.engine = "CYCLES"; e.cycles.device = "CPU"; e.cycles.samples = muestras; e.render.bake.target = "VERTEX_COLORS"
    e.world = e.world or bpy.data.worlds.new("w"); e.world.light_settings.distance = 0.6
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type="AO")
    ao = np.empty(n * 4, np.float32); s.data.foreach_get("color", ao); k = 1 - fuerza + fuerza * np.clip(ao.reshape(-1, 4)[:, :1], 0, 1)
    tono = tono.reshape(-1, 4); tono[:, :3] *= k; c.data.foreach_set("color", tono.ravel()); m.color_attributes.remove(m.color_attributes["sombra"]); m.color_attributes.active_color = m.color_attributes["Color"]

def muro(sem, d=None):
    r = random.Random(sem); p = d or Detallada(r); p.rnd = r; altos = [r.uniform(0.8, 1.25) for _ in range(8)]; altos = [a * 8 / sum(altos) for a in altos]; z = 0; apoyos = []
    TINTES = ((1.0, 0.96, 0.9), (0.9, 0.92, 0.92), (1.0, 0.9, 0.78), (0.74, 0.77, 0.77), (0.98, 0.95, 0.92))
    for h, alto in enumerate(altos):
        falta = {6: 0.25, 7: 0.4}.get(h, 0)
        for cara in range(4):
            pasa = (cara + h) % 2 == 0; largo = 6.0 if pasa else 6.0 - 2 * G; n = r.choice((3, 3, 4)) if pasa else 2
            pesos = [r.uniform(0.7, 1.3) for _ in range(n)]; u = -largo / 2; g = math.pi / 2 * cara
            for i, peso in enumerate(pesos):
                l = largo * peso / sum(pesos); centro = u + l / 2; u += l
                if r.random() < falta: continue
                v = V((centro, -3 + G / 2 + r.uniform(-0.05, 0.06), z + alto / 2)); v.rotate(Matrix.Rotation(g, 3, "Z"))
                huella = [(round(math.cos(g) * a - math.sin(g) * b, 3), round(math.sin(g) * a + math.cos(g) * b, 3)) for a in (u - l + 0.1, centro, u - 0.1) for b in (-2.95, -1.95)]
                if h == 7 and any(not any(x0 <= x <= x1 and y0 <= y <= y1 for x0, x1, y0, y1 in apoyos) for x, y in huella): continue      # nada flota: la última hilada necesita la de abajo
                if h == 6: apoyos.append((min(q[0] for q in huella) - 0.15, max(q[0] for q in huella) + 0.15, min(q[1] for q in huella) - 0.1, max(q[1] for q in huella) + 0.1))
                enteras = {(1, -1)}
                if h >= 6: enteras |= {(0, -1), (0, 1), (1, 1), (2, 1)}
                if h == 5: enteras.add((2, 1))
                if pasa and i == 0: enteras.add((0, -1))
                if pasa and i == n - 1: enteras.add((0, 1))
                k = r.uniform(0.86, 1.04); tinte = [min(1, q * k) for q in r.choice(TINTES)]
                p.piedra(v, (l - JUNTA, G, alto - JUNTA), (r.uniform(-0.012, 0.012), r.uniform(-0.006, 0.006), g + r.uniform(-0.012, 0.012)), enteras, () if h >= 6 else ((1, 1),),
                         tinte, r.choice((4, 6, 8)) + (3 if h >= 6 else 0), 0.35, r.choice((0, 0, 0, 0.12, 0.3)))
        z += alto
    # tierra de las juntas y relleno a la vista arriba
    nucleo = sum(altos[:6])
    for cara in range(4):
        v = V((0, -2.35, nucleo / 2)); v.rotate(Matrix.Rotation(math.pi / 2 * cara, 3, "Z")); p.piedra(v, (5.4, 1.1, nucleo - 0.1), (0, 0, math.pi / 2 * cara), {(1, -1)}, ((0, 1), (0, -1), (1, 1), (2, -1), (2, 1)), (0.34, 0.29, 0.24), 0, 0, 0.1)
    p.piedra((0, 0, nucleo - 0.35), (4.2, 4.2, 0.6), (0, 0, 0), {(2, 1)}, ((2, -1), (0, 1), (0, -1), (1, 1), (1, -1)), (0.5, 0.42, 0.34), 0, 0, 0.25)
    todas = {(e, s) for e in range(3) for s in (-1, 1)}
    for _ in range(26): t = r.uniform(0.16, 0.75) ** 1.2; p.piedra((r.uniform(-1.7, 1.7), r.uniform(-1.7, 1.7), nucleo + t * 0.2), (t * 1.3, t, t * 0.75), [r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0, 3)], todas, (), r.choice(TINTES), 7, 0)
    for _ in range(46):                               # cascote al pie: corto, para no invadir el pasillo
        t = r.uniform(0.05, 0.24); g = math.pi / 2 * r.randrange(4); v = V((r.uniform(-3, 3), -3.05 - abs(r.gauss(0, 0.16)), t * 0.22)); v.rotate(Matrix.Rotation(g, 3, "Z"))
        p.piedra(v, (t * 1.4, t, t * 0.8), (r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.uniform(0, 6)), todas, (), r.choice(TINTES), 6, 0)
    zs = [sum(altos[:i]) for i in range(1, 6)]
    for _ in range(260):                              # hierba al pie y, menos, en las juntas y arriba
        g = math.pi / 2 * r.randrange(4); q = r.random()
        v = V((r.uniform(-2.9, 2.9), -3.0 - r.uniform(0, 0.12), 0)) if q < 0.72 else V((r.uniform(-2.8, 2.8), -2.93, r.choice(zs))) if q < 0.87 else V((r.uniform(-1.8, 1.8), r.uniform(-1.8, 1.8), nucleo))
        v.rotate(Matrix.Rotation(g, 3, "Z")); p.hierba(v, r.randrange(14, 32) if q < 0.72 else r.randrange(6, 12), r.uniform(0.14, 0.42) if q < 0.72 else r.uniform(0.1, 0.2))
    return d or p.objeto(f"Muro-detallado-{sem}")

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]; modo = args[0]; sem = int(args[1]) if len(args) > 1 else 1; empezar()
    if modo == "antes": bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, "modelos", f"muro-liviano-{sem}.gltf")); nombre = f"calidad-antes"
    else:
        o = muro(sem); o.data.materials.append(material_mezcla()); sombrear(o); nombre = "calidad-despues"
        print("LISTO", len(o.data.vertices), "vértices,", sum(len(f.vertices) - 2 for f in o.data.polygons), "triángulos", [round(x, 2) for x in o.dimensions])
    if modo == "exportar":
        o.data.materials.clear(); o.data.materials.append(material_foto("piedra")); os.makedirs(os.path.join(RAIZ, "modelos", "unreal"), exist_ok=True); ruta = os.path.join(RAIZ, "modelos", "unreal", f"muro-detallado-{sem}.gltf")
        bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_keep_originals=True, export_vertex_color="ACTIVE"); print("LISTO", os.path.getsize(ruta[:-5] + ".bin") // 1024, "KB")
    else:
        persona(2.5, -3.75); vista(nombre + "-lejos", (12.5, -15.5, 8.0), (0, 0, 3.9), ancho=800, alto=800, muestras=24)
        cam = bpy.context.scene.camera; cam.location = (-3.6, -6.4, 1.7); cam.rotation_euler = (V((0.4, -3, 1.75)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 32
        e = bpy.context.scene; e.render.resolution_x, e.render.resolution_y = 1080, 720; e.render.filepath = os.path.join(RAIZ, "vistas", nombre + "-cerca.png"); bpy.ops.render.render(write_still=True)
