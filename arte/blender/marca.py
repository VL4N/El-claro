"""Marca: inscripción de una generación anterior, en una estela de piedra. Clara y borrosa.

Uso:  blender --background --python arte/blender/marca.py -- [clara|borrosa|todas]
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import *

ANCHO, GROSOR, ALTO = 1.3, 0.42, 2.5

def trazos_laberinto(cx, cz, lado):
    """Tres cuadros concéntricos, cada uno abierto por un lado distinto: el laberinto visto desde arriba."""
    salida = []
    for k, abierto in ((1.0, 0), (0.66, 2), (0.32, 1)):
        h = lado / 2 * k
        for i, (x, z, horizontal) in enumerate(((0, h, True), (h, 0, False), (0, -h, True), (-h, 0, False))):
            if i == abierto:
                t = h * 0.62
                for s in (-1, 1):
                    d = s * (h - t / 2)
                    salida.append((cx + x + (d if horizontal else 0), cz + z + (0 if horizontal else d), t, horizontal))
            else:
                salida.append((cx + x, cz + z, 2 * h, horizontal))
    return salida

def trazos_letras(rnd, z, ancho):
    """Una línea de signos inventados, hechos de palotes."""
    salida, paso = [], 0.19
    n = int(ancho / paso)
    for i in range(n):
        x = -ancho / 2 + paso * (i + 0.5)
        forma = rnd.randrange(4)
        salida.append((x - 0.045, z, 0.15, False))
        if forma in (0, 2): salida.append((x, z + 0.06, 0.11, True))
        if forma in (1, 2): salida.append((x, z - 0.06, 0.11, True))
        if forma == 3: salida.append((x + 0.045, z, 0.15, False))
    return salida

def hacer(variante, sem):
    empezar()
    rnd = random.Random(sem)
    borrosa = variante == "borrosa"
    base = Pieza(rnd, "Base", musgo=0.6 if borrosa else 0.35)
    base.bloque((0, 0, 0.12), (2.1, 1.3, 0.34), paso=0.4, roturas=2)
    if not borrosa:
        base.bloque((0, 0, 0.4), (1.7, 0.9, 0.26), paso=0.4)
    p = Pieza(rnd, "Marca", musgo=0.55 if borrosa else 0.22)
    pie = 0.15 if borrosa else 0.48
    # cuerpo de la estela y hombros escalonados arriba
    p.bloque((0, 0, pie + ALTO / 2), (ANCHO, GROSOR, ALTO), paso=0.22, canto=0.05, desgaste=0.05 if borrosa else 0.015, roturas=4 if borrosa else 1, tono=1.0)
    if not borrosa:
        p.bloque((0, 0, pie + ALTO + 0.1), (ANCHO * 0.72, GROSOR * 0.96, 0.26), paso=0.22, roturas=0, tono=1.0)
    # marco en relieve
    frente = -GROSOR / 2
    if not borrosa:
        for x, z, sx, sz in ((0, pie + 0.14, 1.2, 0.08), (0, pie + ALTO - 0.1, 1.2, 0.08), (-0.56, pie + ALTO / 2, 0.08, ALTO - 0.2), (0.56, pie + ALTO / 2, 0.08, ALTO - 0.2)):
            p.bloque((x, frente - 0.01, z), (sx, 0.08, sz), canto=0.015, desgaste=0.005, roturas=0, musgo=0.1, tono=1.08)
    trazos = trazos_laberinto(0, pie + ALTO - 0.72, 0.86)
    for fila in range(4):
        trazos += trazos_letras(rnd, pie + 1.12 - fila * 0.25, 0.95)
    for x, z, largo, horizontal in trazos:
        if borrosa and rnd.random() < 0.5: continue
        if borrosa: largo *= rnd.uniform(0.5, 0.9)
        g = 0.034
        # los signos conservan un resto de pigmento azul: el color de las marcas en el juego
        color = PIEDRA.lerp(MARCA, 0.25 if borrosa else 0.8)
        p.bloque((x, frente - (0.004 if borrosa else 0.01), z), (largo if horizontal else g, 0.05, g if horizontal else largo),
                 color=color, canto=0.008, paso=2, desgaste=0, roturas=0, musgo=0, tono=0.75)
    o, b = p.objeto(), base.objeto()
    if borrosa:
        o.rotation_euler = (math.radians(-7), math.radians(9), math.radians(5)); o.location.z = -0.18
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    exportar(f"marca-{variante}", [o])
    persona(-1.9, -0.7)
    vista(f"marca-{variante}", (2.6, -7.2, 3.0), (-0.3, 0, 1.35))

pedido = sys.argv[-1]
for nombre, sem in (("clara", 4), ("borrosa", 9)):
    if pedido == nombre or pedido not in ("clara", "borrosa"):
        hacer(nombre, sem)
