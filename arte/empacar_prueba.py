"""Junta en un .zip lo necesario para la primera prueba en Unreal: una casa, un corredor y el martillo.

    python arte/empacar_prueba.py

Escribe arte/modelos/unreal/prueba-unreal.zip, que no se sube a git. Las carpetas quedan
como en el proyecto, porque cada .gltf busca sus imágenes en ../../texturas.
"""
import json, os, sys, zipfile

RAIZ = os.path.dirname(os.path.abspath(__file__))
UNREAL = os.path.join(RAIZ, "modelos", "unreal")
MODELOS = ["casa-detallada-1", "corredor-detallado-fuerte", "corredor-detallado-fuerte-medio", "corredor-detallado-fuerte-lejos", "martillo-detallado"]
MEZCLA = ["mossy_rock_diff_1k.jpg", "mossy_rock_nor_gl_1k.jpg", "mossy_rock_rough_1k.jpg", "clay_plaster_cal_diff_1k.jpg"]    # el musgo y la cal: ningún .gltf las nombra
VISTAS = ["casa-detallada-1.png", "casa-detallada-1-cerca.png", "corredor-detallado-fuerte.png", "corredor-detallado-fuerte-cerca.png", "mov-detallado-fuerte-trabajar.png", "obra-detallada-mano-fuerte.png"]

archivos = {}    # nombre dentro del .zip -> archivo
for m in MODELOS:
    g = os.path.join(UNREAL, m + ".gltf")
    if not os.path.exists(g): sys.exit(f"Falta {m}.gltf. Se genera con los scripts de arte/blender (ver arte/README.md).")
    d = json.load(open(g, encoding="utf-8")); archivos[f"modelos/unreal/{m}.gltf"] = g
    for x in d["buffers"] + d.get("images", []):
        f = os.path.normpath(os.path.join(UNREAL, x["uri"])); archivos[os.path.relpath(f, RAIZ).replace("\\", "/")] = f
for t in MEZCLA: archivos["texturas/" + t] = os.path.join(RAIZ, "texturas", t)
for v in VISTAS: archivos["vistas/" + v] = os.path.join(RAIZ, "vistas", v)
archivos["10-prueba-en-unreal.md"] = os.path.join(RAIZ, "..", "docs", "10-prueba-en-unreal.md")
faltan = [n for n, f in archivos.items() if not os.path.exists(f)]
if faltan: sys.exit("Faltan archivos: " + ", ".join(faltan))
salida = os.path.join(UNREAL, "prueba-unreal.zip")
with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
    for n, f in sorted(archivos.items()): z.write(f, n)
print(f"LISTO {len(archivos)} archivos, {os.path.getsize(salida) / 1e6:.0f} MB: {salida}")
