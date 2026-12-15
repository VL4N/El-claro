"""Un pasillo armado con los .glb exportados, para ver las piezas juntas y a escala.

Uso:  blender --background --python arte/blender/conjunto.py
Solo escribe arte/vistas/conjunto.png. No exporta nada.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *

empezar()
rnd = random.Random(1)
cargados = {}
def poner(nombre, x, y, cuartos=0, z=0):
    if nombre not in cargados:
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(RAIZ, "modelos", nombre + ".glb"))
        cargados[nombre] = [o for o in bpy.data.objects if o not in antes]
        for o in cargados[nombre]: o.hide_render = True
    for o in cargados[nombre]:
        c = o.copy(); c.hide_render = False
        c.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(cuartos * math.pi / 2, 4, "Z") @ o.matrix_world
        bpy.context.scene.collection.objects.link(c)

CELDA = 6
for f in range(-1, 5):
    poner(rnd.choice(("losa-limpia", "losa-musgo", "losa-grietas")), 0, f * CELDA, rnd.randrange(4))
    for lado in (-1, 1):
        if (lado, f) == (1, 1):                       # un pasillo que se abre a la derecha, por donde entra el sol
            for k in (1, 2): poner("losa-grietas", k * CELDA, f * CELDA, k)
        else:
            poner(f"muro-{rnd.randint(1, 3)}", lado * CELDA, f * CELDA, rnd.randrange(4))
poner("arco-cerrado", 0, 4 * CELDA)
poner("marca-clara", -1.7, 1.5 * CELDA)
poner("escombros-livianos", 1.2, 2.6 * CELDA, 1)
persona(0.3, 1.3 * CELDA)
vista("conjunto", (0.9, -7.5, 2.6), (-0.1, 14, 3.4), suelo=-0.3, lente=26, ancho=1280, alto=800, muestras=96)
