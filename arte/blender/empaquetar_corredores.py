"""Prepara los corredores para el juego web: cuerpo, esqueleto y movimientos de los tres, en un solo archivo.

Uso:  python arte/blender/empaquetar_corredores.py        (después de corredores.py y equipo.py -- exportar; no necesita Blender)
Lee arte/modelos/corredor-*.gltf y equipo.gltf. Escribe juego/arte/corredores.json y corredores.bin. Las texturas son las de empaquetar_web.py.
"""
import json, os, struct

ARTE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(os.path.dirname(ARTE), "juego", "arte")
TIPO = {5126: ("f", 1), 5123: ("H", 65535), 5125: ("I", 1), 5121: ("B", 255)}; CUANTOS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
RANURAS = {"prenda": "cal", "piel": "cal", "pelo": "paja"}      # lo que el juego tiñe, y la foto que usa
todo, indice = bytearray(), {}
def guardar(datos):
    while len(todo) % 4: todo.append(0)
    d = len(todo); todo.extend(datos); return d
def flotantes(x): return guardar(struct.pack("<%df" % len(x), *x))

byte = lambda x: max(0, min(255, round(x * 255)))
for nombre in ("rapido", "fuerte", "ojo", "equipo"):
    archivo = os.path.join(ARTE, "modelos", nombre if nombre == "equipo" else f"corredor-{nombre}"); j = json.load(open(archivo + ".gltf", encoding="utf-8")); crudo = open(archivo + ".bin", "rb").read()
    def leer(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = CUANTOS[a["type"]]; assert "byteStride" not in v
        t, tope = TIPO[a["componentType"]]; datos = struct.unpack_from("<%d%s" % (a["count"] * k, t), crudo, v.get("byteOffset", 0) + a.get("byteOffset", 0))
        return [x / tope for x in datos] if a.get("normalized") else list(datos)
    if nombre == "equipo":                            # sin esqueleto: va rígido, colgado de un hueso
        partes = []
        for p in j["meshes"][0]["primitives"]:
            A = p["attributes"]; pos, nor, uv, color, idx = (leer(x) for x in (A["POSITION"], A["NORMAL"], A["TEXCOORD_0"], A["COLOR_0"], p["indices"])); n = len(pos) // 3; kc = len(color) // n
            partes.append({"foto": j["materials"][p["material"]]["name"], "n": n, "i": len(idx), "pos": flotantes(pos), "uv": flotantes(uv), "nor": guardar(b"".join(struct.pack("<4b", *[max(-127, min(127, round(c * 127))) for c in nor[v * 3:v * 3 + 3]], 0) for v in range(n))),
                           "color": guardar(b"".join(struct.pack("<4B", *[byte(c) for c in color[v * kc:v * kc + 3]], 255) for v in range(n))), "idx": guardar(struct.pack("<%dH" % len(idx), *idx))})
        indice[nombre] = {"partes": partes}; print("LISTO", nombre, sum(p["i"] for p in partes) // 3, "triángulos,", len(partes), "materiales"); continue
    piel = j["skins"][0]; orden = piel["joints"]; padre = {h: i for i, n in enumerate(j["nodes"]) for h in n.get("children", [])}
    huesos = [{"n": j["nodes"][i]["name"], "padre": orden.index(padre[i]) if padre.get(i) in orden else -1, "t": j["nodes"][i].get("translation", [0, 0, 0]), "r": j["nodes"][i].get("rotation", [0, 0, 0, 1])} for i in orden]
    partes = []
    for p in next(m for m in j["meshes"])["primitives"]:
        A = p["attributes"]; pos, nor, uv, color, hu, pe, idx = (leer(x) for x in (A["POSITION"], A["NORMAL"], A["TEXCOORD_0"], A["COLOR_0"], A["JOINTS_0"], A["WEIGHTS_0"], p["indices"])); n = len(pos) // 3; kc = len(color) // n
        pesos = []
        for v in range(n):                            # en 8 bits tienen que seguir sumando el total
            q = [byte(x) for x in pe[v * 4:v * 4 + 4]]; q[q.index(max(q))] += 255 - sum(q); pesos += q
        ranura = j["materials"][p["material"]]["name"].split("-")[0]
        partes.append({"foto": RANURAS.get(ranura, ranura), "tinte": ranura if ranura in RANURAS else "", "n": n, "i": len(idx), "pos": flotantes(pos), "uv": flotantes(uv), "hu": guardar(bytes(hu)), "pe": guardar(bytes(pesos)),
                       "nor": guardar(b"".join(struct.pack("<4b", *[max(-127, min(127, round(c * 127))) for c in nor[v * 3:v * 3 + 3]], 0) for v in range(n))),
                       "color": guardar(b"".join(struct.pack("<4B", *[byte(c) for c in color[v * kc:v * kc + 3]], 255) for v in range(n))), "idx": guardar(struct.pack("<%dH" % len(idx), *idx))})
    clips = {}
    for a in j["animations"]:
        pistas = []
        for c in a["channels"]:
            que, nodo, s = c["target"]["path"], j["nodes"][c["target"]["node"]]["name"], a["samplers"][c["sampler"]]
            if que == "scale" or (que == "translation" and nodo != "pelvis"): continue
            t, v = leer(s["input"]), leer(s["output"]); k = 4 if que == "rotation" else 3
            if all(abs(x - v[i % k]) < 1e-5 for i, x in enumerate(v)): t, v = t[:1], v[:k]
            pistas.append({"h": nodo, "q": "quaternion" if k == 4 else "position", "n": len(t), "t": flotantes(t), "v": flotantes(v)})
        clips[a["name"]] = {"dura": max(max(leer(s["input"])) for s in a["samplers"]), "pistas": pistas}
    indice[nombre] = {"huesos": huesos, "inversas": flotantes(leer(piel["inverseBindMatrices"])), "partes": partes, "clips": clips}
    print("LISTO", nombre, sum(p["i"] for p in partes) // 3, "triángulos,", len(partes), "materiales,", len(huesos), "huesos,", list(clips))
open(os.path.join(SALIDA, "corredores.bin"), "wb").write(todo); json.dump(indice, open(os.path.join(SALIDA, "corredores.json"), "w", newline="\n"), separators=(",", ":"))
print("LISTO", len(todo) // 1024, "KB")
