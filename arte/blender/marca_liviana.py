"""Marca para el juego: inscripción en una estela. Clara y borrosa.

Uso:  blender --background --python arte/blender/marca_liviana.py -- [clara|borrosa|todas]
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from liviano import *

ANCHO, GROSOR, ALTO = 1.4, 0.45, 2.5

def laberinto(cz, lado):
    """Tres cuadros concéntricos, cada uno abierto por otro lado: el laberinto visto desde arriba."""
    for k, abierto in ((1.0, 0), (0.64, 2), (0.28, 1)):
        h = lado / 2 * k
        for i, (x, z, acostado) in enumerate(((0, h, True), (h, 0, False), (0, -h, True), (-h, 0, False))):
            if i != abierto: yield x, cz + z, 2 * h + 0.05, acostado
            else:
                t = h * 0.62
                for s in (-1, 1):
                    d = s * (h - t / 2); yield x + (d if acostado else 0), cz + z + (0 if acostado else d), t, acostado

def letras(rnd, z, ancho):
    paso = 0.24; n = int(ancho / paso)
    for i in range(n):
        x, forma = -ancho / 2 + ancho / n * (i + 0.5), rnd.randrange(4)
        yield x - 0.06, z, 0.2, False
        if forma in (0, 2): yield x, z + 0.08, 0.13, True
        if forma in (1, 2): yield x, z - 0.08, 0.13, True
        if forma == 3: yield x + 0.06, z, 0.2, False

def hacer(variante, sem):
    empezar()
    rnd = random.Random(sem); borrosa = variante == "borrosa"
    p = Liviana(rnd, "Marca")
    p.bloque((0, 0, 0.14), (2.2, 1.4, 0.34), foto="musgo", tono=0.9, ocultas={(2, -1)}, canto=0.05)
    pie = 0.1 if borrosa else 0.52
    if borrosa: p.marco = Matrix.Rotation(math.radians(8), 4, "Y") @ Matrix.Rotation(math.radians(-8), 4, "X")
    else: p.bloque((0, 0, 0.42), (1.8, 0.95, 0.26), tono=0.82, ocultas={(2, -1)}, canto=0.04)
    p.bloque((0, 0, pie + ALTO / 2), (ANCHO, GROSOR, ALTO), tono=0.9, canto=0.07 if borrosa else 0.04, roto=0.5 if borrosa else 0.1, torcido=0.05 if borrosa else 0.01, ocultas={(2, -1)})
    frente = -GROSOR / 2
    if borrosa:
        p.bloque((0.45, 0.02, pie + ALTO - 0.1), (0.6, GROSOR + 0.06, 0.4), foto="musgo", tono=0.9, ocultas={(2, -1)})
        p.bloque((-0.5, 0.0, pie + 0.3), (0.5, GROSOR + 0.08, 0.7), foto="musgo", tono=0.85, ocultas={(2, -1)})
    else:
        p.bloque((0, 0, pie + ALTO + 0.12), (ANCHO * 0.74, GROSOR * 0.95, 0.28), tono=0.85, ocultas={(2, -1)})
        for x, z, sx, sz in ((0, pie + 0.1, 1.36, 0.09), (0, pie + ALTO - 0.06, 1.36, 0.09), (-0.64, pie + ALTO / 2, 0.09, ALTO - 0.2), (0.64, pie + ALTO / 2, 0.09, ALTO - 0.2)):
            p.caja((x, frente - 0.02, z), (sx, 0.1, sz), color=(0.82, 0.83, 0.74), sin={(1, 1)})
    trazos = list(laberinto(pie + ALTO - 0.72, 0.92))
    for fila in range(3): trazos += letras(rnd, pie + 1.08 - fila * 0.33, 1.0)
    # los signos conservan pigmento azul, el color de las marcas en el juego: se tienen que ver desde lejos
    for x, z, largo, acostado in trazos:
        if borrosa:
            if rnd.random() < 0.45: continue
            largo *= rnd.uniform(0.5, 0.95)
        g = 0.055
        p.caja((x, frente - 0.005, z), (largo if acostado else g, 0.07, g if acostado else largo),
               color=(0.36, 0.43, 0.5) if borrosa else (0.1, 0.25, 0.72), sin={(1, 1)})
    p.marco = None
    p.asentar()
    exportar_liviano(f"marca-liviana-{variante}", [p.objeto()])
    persona(-1.9, -0.7)
    vista(f"marca-liviana-{variante}", (2.6, -7.2, 3.0), (-0.3, 0, 1.4))

for nombre, sem in (("clara", 4), ("borrosa", 9)):
    if sys.argv[-1] == nombre or sys.argv[-1] not in ("clara", "borrosa"): hacer(nombre, sem)
