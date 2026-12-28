"""Pedazo de laberinto armado con las piezas detalladas ya exportadas, para ver si algo se repite.

Uso:  blender --background --python arte/blender/pasillo.py -- [adentro|arriba]
Regla de reparto, la misma que conviene en Unreal: una pieza no se usa si ya está a dos celdas o menos; los muros se giran al azar en
cuatro posiciones y los suelos no se giran, porque empalman por sus bordes.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casas_detalladas import *
import losa_detallada      # agrega las texturas de tierra y cantera
MAPA = ["#######", "#.....#", "#.###.#", "#.#...#", "#.#.###", "#.....#", "#######"]      # la primera fila es la del fondo
MUROS = {"1": 4, "2": 4, "3": 4, "gigante": 3, "gigante-2": 3, "musgo": 2, "musgo-2": 2, "cornisa": 1, "cornisa-2": 1, "nicho": 1, "nicho-2": 1, "derrumbe": 1, "derrumbe-2": 1}
SUELOS = {"limpia": 3, "limpia-2": 3, "limpia-3": 3, "limpia-4": 3, "musgo": 2, "musgo-2": 2, "tierra": 2, "tierra-2": 2, "levantada": 1, "levantada-2": 1, "hundida": 1, "hundida-2": 1, "tallada": 0.4}
EXTRAS = {(1, 4): "escombros-detallados-monton-2", (5, 4): "marca-detallada-clara"}

def repartir(pesos, celdas, r, lejos=2):
    puesto = {}
    for c in celdas:
        libres = [q for q in pesos if all(puesto.get((c[0] + i, c[1] + j)) != q for i in range(-lejos, lejos + 1) for j in range(-lejos, lejos + 1))] or list(pesos); veces = [pesos[q] / (1 + 2 * list(puesto.values()).count(q)) for q in libres]; puesto[c] = r.choices(libres, veces)[0]
    return puesto

def traer(nombre):
    """Importa la pieza una sola vez y le pone los materiales con musgo mezclado, que el glTF no puede llevar."""
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, "modelos", "unreal", nombre + ".gltf")); o = [q for q in bpy.data.objects if q not in antes and q.type == "MESH"][0]; m = o.data; m.color_attributes[0].name = "Color"; m.color_attributes.active_color = m.color_attributes["Color"]
    for i, q in enumerate(m.materials):
        n = q.name.split(".")[0]
        if n not in hechos: q.name = "viejo"; hechos[n] = material(n)
        m.materials[i] = hechos[n]
    o.parent = None; giro = o.matrix_world.copy(); m.transform(giro); bpy.data.objects.remove(o); return m

if __name__ == "__main__":
    modo = sys.argv[-1]; empezar(); r = random.Random(4); hechos, mallas = {}, {}; F = MAPA[::-1]; todas = [(x, y) for y in range(len(F)) for x in range(len(F[0]))]
    muros = repartir(MUROS, [c for c in todas if F[c[1]][c[0]] == "#"], r); suelos = repartir(SUELOS, [c for c in todas if F[c[1]][c[0]] == "."], r)
    pon = [("muro-detallado-" + q, c, r.randrange(4)) for c, q in muros.items()] + [("losa-detallada-" + q, c, 0) for c, q in suelos.items()] + [(q, c, r.randrange(4)) for c, q in EXTRAS.items()]
    if modo == "adentro": pon = [q for q in pon if q[1][0] <= 3 and q[1][1] <= 6]
    for n, (x, y), g in pon:
        if n not in mallas: mallas[n] = traer(n)
        o = bpy.data.objects.new(n, mallas[n]); bpy.context.collection.objects.link(o); o.matrix_world = Matrix.Translation((x * 6, y * 6, 0)) @ Matrix.Rotation(g * math.pi / 2, 4, "Z")
    print("PIEZAS", len(mallas), "distintas de", len(pon), flush=True)
    if modo == "adentro": persona(7.2, 17); vista("pasillo-detallado-adentro", (5.2, 4.6, 1.8), (6.4, 20, 2.3), suelo=-0.6, lente=22, ancho=960, alto=600, muestras=16)
    else: vista("pasillo-detallado-arriba", (18, -14, 44), (18, 15.5, 0), suelo=-0.6, lente=36, ancho=960, alto=800, muestras=12)
    print("LISTO", modo)
