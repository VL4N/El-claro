"""Lo que cubre el claro al empezar: encina, pino, árbol joven, tocón con leña y dos rocas.

Uso:  blender --background --python arte/blender/bosque.py -- [exportar|vista]
Las hojas son una imagen recortada (hojas.py) sobre planos cruzados, con un bulto oscuro adentro para que no se vea a través.
Los planos llevan la normal de la copa entera, no la suya: así la luz la recorre como a un volumen y no se notan.
Hay unos sesenta árboles en pantalla: ninguno debe pasar de 900 triángulos.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from corredores import *

CORTEZA = (0.34, 0.27, 0.2)
FOTOS["hojas"] = ("hojas", 1)
def material_hojas():
    m = bpy.data.materials.new("hojas"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.9
    im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(RAIZ, "texturas", "hojas.png")); tono = N.new("ShaderNodeVertexColor"); tono.layer_name = "Color"
    por = N.new("ShaderNodeMix"); por.data_type = "RGBA"; por.blend_type = "MULTIPLY"; por.inputs[0].default_value = 1; L.new(im.outputs[0], por.inputs[6]); L.new(tono.outputs[0], por.inputs[7]); L.new(por.outputs[2], b.inputs["Base Color"])
    corta = N.new("ShaderNodeMath"); corta.operation = "ROUND"; L.new(im.outputs[1], corta.inputs[0]); L.new(corta.outputs[0], b.inputs["Alpha"])
def al_azar(r):
    while True:
        v = V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
        if 0.05 < v.length < 1: return v.normalized()

class Planta(Cuerpo):
    def bola(self, centro, radio, deforma, color, foto="cal", nivel=2, escala=0.5):
        """Esfera de triángulos deformada. `deforma(d)` da el radio en la dirección d; `color(punto, d)` el color."""
        m = bmesh.new(); bmesh.ops.create_icosphere(m, subdivisions=nivel, radius=1); centro = V(centro); vs = {}; n = 0
        for v in m.verts:
            d = v.co.normalized(); q = deforma(d); vs[v.index] = (self.bm.verts.new(centro + V((d.x * radio[0], d.y * radio[1], d.z * radio[2])) * q), d)
        for f in m.faces:
            g = self.bm.faces.new([vs[v.index][0] for v in f.verts]); g.normal_update(); g.smooth = True; eje = max(range(3), key=lambda i: abs(g.normal[i]))
            quien = foto(g) if callable(foto) else foto; g.material_index = list(FOTOS).index(quien); n += 1
            for l, v in zip(g.loops, f.verts):
                c = l.vert.co; l[self.uv].uv = [(c.y * escala, c.z * escala), (c.x * escala, c.z * escala), (c.x * escala, c.y * escala)][eje]; l[self.color] = (*color(c, vs[v.index][1]), 1)
        m.free(); return n

    def plano(self, p, u, w, normal, color, mitad, pliegue=0.0):
        """Ramo de hojas: un plano (el material se ve de los dos lados), centrado en p, con medio ancho u y medio alto w. `mitad`: 0 encina, 1 pino.
        `normal(q)` da la normal en cada punto; `color(q)` el tono."""
        capa = self.bm.verts.layers.float_vector.get("normal") or self.bm.verts.layers.float_vector.new("normal"); eje = u.cross(w).normalized() * pliegue
        for x0, x1 in ((-1, 0), (0, 1)) if pliegue else ((-1, 1),):
            esq = [(x0, -1), (x1, -1), (x1, 1), (x0, 1)]
            lugar = lambda a, b: p + u * a + w * b - eje * abs(a); cara = (lugar(*esq[1]) - lugar(*esq[0])).cross(lugar(*esq[3]) - lugar(*esq[0]))
            orden = esq if cara.dot(normal(lugar((x0 + x1) / 2, 0))) > 0 else esq[::-1]      # el frente, hacia la luz de la copa
            vs = []
            for a, b in orden: v = self.bm.verts.new(lugar(a, b)); v[capa] = normal(v.co).normalized(); vs.append(v)
            f = self.bm.faces.new(vs); f.smooth = True; f.material_index = list(FOTOS).index("hojas")
            for l, (a, b) in zip(f.loops, orden): l[self.uv].uv = ((mitad + (a * 0.98 + 1) / 2) / 2, (b * 0.98 + 1) / 2); l[self.color] = (*color(l.vert.co), 1)

def copa(p, centro, radio, hojas, tam, suelo, techo, todo, tinte=(1, 1, 1)):
    """Un bulto de follaje. `todo`: centro de la copa entera, del que salen las normales."""
    r = p.rnd; s = r.uniform(0, 99); centro, todo = V(centro), V(todo); luz = lambda z: 0.4 + 0.62 * suave(suelo, techo, z)
    p.bola(centro, radio, lambda d: 0.6 + 0.14 * noise.noise(d * 1.8 + V((s, 0, 0))), lambda c, d: tuple(q * luz(c.z) * 0.42 for q in (0.16, 0.22, 0.08)), nivel=1)
    for i in range(hojas):
        z = 1 - 2 * (i + 0.5) / hojas; a = i * 2.39996 + s; h = math.sqrt(1 - z * z); d = V((h * math.cos(a), h * math.sin(a), z)); q = centro + V((d.x * radio[0], d.y * radio[1], d.z * radio[2])) * r.uniform(0.62, 0.86)
        n = (d + al_azar(r) * 0.75).normalized(); u = Matrix.Rotation(r.uniform(0, 6.28), 3, n) @ n.orthogonal().normalized(); w = n.cross(u); k = r.uniform(0.82, 1.12); m = tam * r.uniform(0.85, 1.15) / 2
        p.plano(q, u * m, w * m, lambda c: (c - todo) + V((0, 0, 0.35)), lambda c, k=k: tuple(min(1, luz(c.z) * k * x) for x in tinte), 0)

def tronco(p, puntos, n=7):
    p.tubo(puntos, tela_color(p, CORTEZA), foto="madera", n=n, esc=0.7, tapas=(False, True), desp=lambda t, v, co: 0.14 * puntos[0][1] * math.sin(2 * math.pi * t * 3 + 1) * max(0, 1 - v * 3))

def encina(p):
    tronco(p, [((0, 0, -0.05), 0.3, 0.3), ((0.02, 0, 0.25), 0.19, 0.19), ((0.08, 0.03, 0.9), 0.15, 0.15), ((0.02, -0.04, 1.6), 0.14, 0.13), ((-0.05, 0, 2.3), 0.09, 0.09)])
    for b, r in (((0.75, -0.3, 2.35), 0.07), ((-0.7, 0.35, 2.25), 0.07), ((0.1, 0.65, 2.4), 0.06)): b = V(b); p.tubo([(V((0.03, -0.02, 1.35)), r * 1.2, r * 1.2), (V((b.x * 0.5, b.y * 0.5, 1.85)), r, r), (b, r * 0.6, r * 0.6)], tela_color(p, CORTEZA), foto="madera", n=5, esc=0.7)
    for c, r, h in (((0.0, 0.0, 3.4), (1.1, 1.1, 0.95), 15), ((0.9, -0.35, 2.75), (0.82, 0.78, 0.65), 10), ((-0.85, 0.4, 2.65), (0.85, 0.8, 0.65), 10), ((0.15, 0.9, 2.8), (0.78, 0.72, 0.62), 9), ((-0.25, -0.85, 2.7), (0.8, 0.75, 0.62), 10)): copa(p, c, r, h, 1.25, 1.9, 4.2, (0, 0, 2.6))

def pino(p):
    tronco(p, [((0, 0, -0.05), 0.24, 0.24), ((0, 0, 0.22), 0.15, 0.15), ((0.03, 0, 2.2), 0.11, 0.11), ((0, 0, 5.3), 0.02, 0.02)])
    r = p.rnd; ramas = 66
    for i in range(ramas):                            # en espiral, sin pisos
        t = i / (ramas - 1); z = 0.95 + 4.3 * t ** 0.9 + r.uniform(-0.1, 0.1); l = (1.5 * (1 - t) ** 0.85 + 0.3) * r.uniform(0.75, 1.12); a = i * 2.39996 + r.uniform(-0.3, 0.3); cae = 0.45 - 1.0 * t + r.uniform(-0.15, 0.15)
        d = V((math.cos(a), math.sin(a), -cae)).normalized(); lado = V((-math.sin(a), math.cos(a), r.uniform(-0.25, 0.25))).normalized(); k = (0.72 + 0.3 * t) * r.uniform(0.85, 1.12)
        p.plano(V((0, 0, z)) + d * l * 0.5, lado * l * 0.46, d * l * 0.5, lambda c: V((c.x, c.y, 0)) + V((0, 0, 0.55)), lambda c, k=k, l=l: (min(1, k * (0.55 + 0.5 * min(1, math.hypot(c.x, c.y) / l))),) * 3, 1, 0.2 * l)
    p.bola((0, 0, 2.5), (0.42, 0.42, 1.6), lambda d: 1 - 0.55 * max(0, d.z), lambda c, d: (0.035, 0.055, 0.03), nivel=1)

def joven(p):
    for b, r in (((0.28, -0.1, 1.9), 0.06), ((-0.25, 0.15, 1.8), 0.055)): b = V(b); tronco(p, [(V((b.x * 0.15, b.y * 0.15, -0.05)), r * 1.7, r * 1.7), (V((b.x * 0.3, b.y * 0.3, 0.6)), r, r), (b, r * 0.5, r * 0.5)], n=5)
    for c, r, h in (((0.28, -0.12, 2.35), (0.55, 0.52, 0.75), 9), ((-0.28, 0.18, 2.1), (0.52, 0.5, 0.65), 9), ((0.0, 0.0, 2.9), (0.4, 0.4, 0.5), 6)): copa(p, c, r, h, 0.85, 1.3, 3.3, (0, 0, 2.0), (1.0, 0.98, 0.72))
    copa(p, (0.05, 0.1, 0.2), (0.4, 0.36, 0.22), 6, 0.6, 0, 0.6, (0, 0, -0.2))

def tocon(p):
    tronco(p, [((0, 0, -0.04), 0.33, 0.33), ((0, 0, 0.14), 0.22, 0.22), ((0.01, 0, 0.36), 0.19, 0.19)], n=9)
    p.tubo([((0.01, 0, 0.361), 0.185, 0.185), ((0.01, 0, 0.372), 0.02, 0.02)], liso((0.78, 0.6, 0.38)), foto="madera", n=9, tapas=(False, True))
    for x, y, z, g in ((0.62, 0.1, 0.1, 0.15), (0.6, 0.34, 0.1, 0.1), (0.63, 0.22, 0.28, 0.2)):       # leña apilada
        d = V((math.sin(g), -math.cos(g), 0)) * 0.42; o = V((x, y - 0.1, z))
        p.tubo([(o - d, 0.1, 0.1), (o + d, 0.095, 0.095)], tela_color(p, CORTEZA), foto="madera", n=7, esc=0.7)
        for s in (-1, 1): p.tubo([(o + d * s, 0.097, 0.097), (o + d * s * 1.012, 0.01, 0.01)], liso((0.75, 0.58, 0.37)), foto="madera", n=7, tapas=(False, True))
    copa(p, (-0.3, 0.2, 0.08), (0.2, 0.2, 0.1), 3, 0.5, 0, 0.4, (0, 0, -0.4))

def roca(p, radio, cortes):
    planos = [(al_azar(p.rnd), p.rnd.uniform(0.62, 0.9)) for _ in range(cortes)]; s = p.rnd.uniform(0, 99); alto = radio[2]
    def deforma(d):
        k = 1.0
        for n, h in planos:
            c = d.dot(n)
            if c > 0: k = min(k, h / c)
        return k * (1 + 0.05 * noise.noise(d * 4 + V((s, 0, 0))))
    def color(c, d): k = (0.5 + 0.5 * suave(-0.05, alto * 0.8, c.z)) * (0.82 + 0.25 * noise.noise(c * 2.2)); return (k * 0.9, k * 0.93, k * 0.86)
    musgo = lambda f: "musgo" if f.normal.z > 0.45 and noise.noise(f.calc_center_median() * 1.7 + V((s, 3, 0))) > 0.05 else "piedra"
    p.bola((0, 0, alto * 0.42), radio, deforma, color, musgo, 3, 0.55)
def roca_1(p): roca(p, (0.62, 0.5, 0.5), 13)
def roca_2(p): roca(p, (0.42, 0.5, 0.62), 12)

MODELOS = {"arbol-1": (encina, 91), "arbol-2": (pino, 92), "arbol-3": (joven, 93), "tocon": (tocon, 94), "roca-1": (roca_1, 97), "roca-2": (roca_2, 99)}
def crear(n):
    f, semilla = MODELOS[n]; p = Planta(random.Random(semilla), n); p.marco = None; f(p); tiene = p.bm.verts.layers.float_vector.get("normal"); o = p.objeto()
    if tiene:                                         # normales de la copa; el resto, las suyas
        o.modifiers.clear(); q = o.data.attributes["normal"].data; o.data.normals_split_custom_set_from_vertices([tuple(q[i].vector) if V(q[i].vector).length > 0.5 else tuple(v.normal) for i, v in enumerate(o.data.vertices)])
    print("LISTO", n, len(o.data.polygons)); return o

if __name__ == "__main__":
    empezar(); material_hojas()
    if sys.argv[-1] == "exportar":
        for n in MODELOS: exportar_liviano(n, [crear(n)])
    else:
        for n, x in zip(MODELOS, (-5.2, -1.7, 1.2, 3.2, 5.0, 6.3)): crear(n).location = (x, 0, 0)
        persona(-3.4, -1.2)
        vista("bosque", (0.4, -16, 5.5), (0.4, 0, 2.1), lente=42, ancho=1500, alto=760, muestras=64)
