"""El equipo de viaje: morral a la espalda y farol colgado de una vara, por encima del hombro. Deja las manos libres.

Uso:  blender --background --python arte/blender/equipo.py -- [exportar|vista]
Un solo modelo para los tres cuerpos, dibujado sobre el cuerpo de pie y de altura 1. Va rígido, colgado del hueso `spine_03`;
el juego lo agranda con la altura de cada uno. LUZ es el punto donde brilla el farol.
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bosque
from luces import *

LUZ = (0.385, -0.01, 1.83); LONA = (0.78, 0.63, 0.42)
def equipo(p):
    for dz, t in ((0.0, (0.33, 0.14, 0.25)),):        # el morral, con tapa y hebillas
        p.bloque((0, 0.265, 0.85), t, foto="cal", canto=0.035, torcido=0.01, roto=0); pinta(p, LONA)
        p.bloque((0, 0.342, 0.905), (0.34, 0.02, 0.15), foto="cal", canto=0.008, torcido=0.004, roto=0); pinta(p, CUERO)
        for x in (-0.09, 0.09): p.bloque((x, 0.355, 0.85), (0.028, 0.014, 0.12), foto="cal", canto=0.004, torcido=0, roto=0); pinta(p, CUERO2)
    for x in (-0.115, 0.115): p.tubo([((x, 0.2, 0.95), 0.016, 0.006), ((x * 1.05, 0.165, 1.2), 0.016, 0.006), ((x * 0.95, 0.13, 1.42), 0.016, 0.006)], liso(CUERO2), n=6, tapas=(True, True))
    p.tubo([((0.215, 0.235, 0.74), 0.017, 0.017), ((0.225, 0.225, 1.3), 0.016, 0.016), ((0.25, 0.2, 2.03), 0.013, 0.013)], tela_color(p, PALO), foto="madera", n=6, tapas=(True, True))
    for z in (0.8, 0.94): p.tubo([((0.217, 0.234, z - 0.015), 0.024, 0.024), ((0.218, 0.234, z + 0.015), 0.024, 0.024)], liso((0.7, 0.58, 0.4)), foto="paja", n=6)
    p.tubo([((0.235, 0.24, 1.985), 0.011, 0.011), ((0.395, -0.04, 2.045), 0.009, 0.009)], tela_color(p, PALO), foto="madera", n=5, tapas=(True, True))
    p.tubo([((0.385, -0.01, 2.04), 0.005, 0.005), ((0.385, -0.01, 1.95), 0.005, 0.005)], liso(HIERRO), foto="cal", n=4)
    p.marco = Matrix.Translation((0.385, -0.01, 0)); jaula(p, 0, 1.76, 0.052); p.marco = None

bosque.MODELOS["equipo"] = (equipo, 221)
def poner_equipo(a, r):
    """Cuelga una copia del equipo del esqueleto `a`, como hace el juego."""
    o = bosque.crear("equipo"); b = a.pose.bones["spine_03"]; bpy.context.view_layer.update()
    o.matrix_world = a.matrix_world @ b.matrix @ b.bone.matrix_local.inverted() @ Matrix.Scale(r["alto"], 4); return o

if __name__ == "__main__":
    empezar()
    if sys.argv[-1] == "exportar": exportar_liviano("equipo", [bosque.crear("equipo")])
    else:
        foto_tenida(); x = -3.0
        for n in RASGOS:
            for giro, f, t in ((0.5, quieto, 0.0), (math.pi + 0.6, correr, 0.2)):
                a, r = hacer(n); poner(a, r, *f(t, r)); a.pose.bones["carga"].scale = (0, 0, 0); a.location = (x, 0, 0); a.rotation_euler = (0, 0, giro); poner_equipo(a, r); x += 1.2
        vista("equipo", (0, -8.6, 2.9), (0, 0, 1.0), lente=50, ancho=1500, alto=720, muestras=64)
