"""Prepara las ruinas para el juego web: una sola geometría empaquetada y las texturas comprimidas.

Uso:  blender --background --python arte/blender/empaquetar_web.py
Lee arte/modelos/*.gltf y arte/texturas/*.jpg. Escribe juego/arte/ruinas.json, ruinas.bin y las imágenes .jpg.
Los datos se reducen: normales y colores en 8 bits, posiciones y UV en 32.
"""
import bpy, json, os, struct
import numpy as np

ARTE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(os.path.dirname(ARTE), "juego", "arte")
os.makedirs(SALIDA, exist_ok=True)
MODELOS = ["muro-bajo", "muro-liviano-1", "muro-liviano-2", "muro-gigante", "muro-cornisa", "muro-nicho", "muro-derrumbe", "muro-musgo", "losa-liviana-limpia", "losa-liviana-musgo", "losa-liviana-hundida", "losa-liviana-levantada", "losa-liviana-tierra", "losa-liviana-tallada",
           "marca-liviana-clara", "marca-liviana-borrosa", "escombros-livianos-monton", "escombros-livianos-pesado", "arco-liviano", "casa-1", "casa-2", "casa-3", "huerto", "taller", "enfermeria", "atalaya", "muralla", "muralla-tramo", "forja",
           "arbol-1", "arbol-2", "arbol-3", "tocon", "roca-1", "roca-2", "hoguera", "antorcha", "candil", "farol", "vivero"]
TIPO = {5126: "f", 5123: "H", 5125: "I", 5121: "B"}
CUANTOS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

todo, indice = bytearray(), {}
def guardar(datos):
    while len(todo) % 4: todo.append(0)
    d = len(todo); todo.extend(datos); return d

for nombre in MODELOS:
    j = json.load(open(os.path.join(ARTE, "modelos", nombre + ".gltf"), encoding="utf-8"))
    crudo = open(os.path.join(ARTE, "modelos", nombre + ".bin"), "rb").read()
    def leer(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = CUANTOS[a["type"]]
        assert "byteStride" not in v
        datos = struct.unpack_from("<%d%s" % (a["count"] * k, TIPO[a["componentType"]]), crudo, v.get("byteOffset", 0) + a.get("byteOffset", 0))
        escala = {5121: 255, 5123: 65535}.get(a["componentType"], 1) if a.get("normalized") else 1
        return [x / escala for x in datos] if escala > 1 else list(datos), k
    for nodo in j["nodes"]:
        if "mesh" not in nodo: continue
        assert "translation" not in nodo and "rotation" not in nodo, nombre
        for p in j["meshes"][nodo["mesh"]]["primitives"]:
            A = p["attributes"]
            pos, _ = leer(A["POSITION"]); nor, _ = leer(A["NORMAL"]); uv, _ = leer(A["TEXCOORD_0"]); color, kc = leer(A["COLOR_0"]); idx, _ = leer(p["indices"])
            n = len(pos) // 3
            byte = lambda x: max(0, min(255, round(x * 255)))
            pieza = {"foto": j["materials"][p["material"]]["name"], "n": n, "i": len(idx),
                     "pos": guardar(struct.pack("<%df" % len(pos), *pos)),
                     "nor": guardar(b"".join(struct.pack("<4b", *[max(-127, min(127, round(c * 127))) for c in nor[v * 3:v * 3 + 3]], 0) for v in range(n))),
                     "uv": guardar(struct.pack("<%df" % len(uv), *uv)),
                     "color": guardar(b"".join(struct.pack("<4B", *[byte(c) for c in color[v * kc:v * kc + 3]], 255) for v in range(n))),
                     "idx": guardar(struct.pack("<%dH" % len(idx), *idx))}
            clave = "puerta" if nodo["name"].startswith("Puerta") else nombre.replace("-liviano", "").replace("-liviana", "").replace("escombros-livianos", "escombros").replace("escombross", "escombros")
            indice.setdefault(clave, []).append(pieza)
open(os.path.join(SALIDA, "ruinas.bin"), "wb").write(todo)
json.dump(indice, open(os.path.join(SALIDA, "ruinas.json"), "w", newline="\n"), separators=(",", ":"))
print("LISTO", {k: sum(p["i"] for p in v) // 3 for k, v in indice.items()}, len(todo) // 1024, "KB")

FOTOS = {"piedra": "rock_boulder_dry", "musgo": "mossy_rock", "losa": "rock_tile_floor", "madera": "weathered_planks", "barro": "clay_plaster", "paja": "reed_roof_04", "cal": "clay_plaster_cal"}
for nombre, archivo in FOTOS.items():
    for tipo, fin, lado, calidad in (("color", "diff", 1024, 72), ("relieve", "nor_gl", 1024, 72), ("rugosidad", "rough", 512, 70)):
        if nombre == "cal" and tipo != "color": continue      # usa el relieve y la rugosidad del barro
        img = bpy.data.images.load(os.path.join(ARTE, "texturas", f"{archivo}_{fin}_1k.jpg"))
        img.colorspace_settings.name = "Non-Color"
        if lado != 1024: img.scale(lado, lado)
        # se copia a una imagen nueva: así las originales no se tocan y las de un solo canal también se pueden guardar
        datos = np.empty(lado * lado * 4, dtype=np.float32); img.pixels.foreach_get(datos)
        nueva = bpy.data.images.new(f"{nombre}-{tipo}", lado, lado, is_data=True); nueva.pixels.foreach_set(datos)
        ruta = os.path.join(SALIDA, f"{nombre}-{tipo}.jpg")
        nueva.file_format = "JPEG"; nueva.filepath_raw = ruta; nueva.save(quality=calidad)
        print("LISTO", os.path.basename(ruta), os.path.getsize(ruta) // 1024, "KB")
import shutil
shutil.copyfile(os.path.join(ARTE, "texturas", "hojas.png"), os.path.join(SALIDA, "hojas.png"))      # la única con transparencia
