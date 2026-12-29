"""Saca de Human Base Meshes (Blender Studio, CC0) los dos cuerpos realistas y los guarda livianos: hombre.npz y mujer.npz.

Uso:  blender --background --disable-autoexec human_base_meshes_bundle.blend --python arte/fuentes/sacar_humano.py -- arte/fuentes
cuerpo: nivel 2 (169.362 puntos). cabeza: nivel 3, solo del cuello para arriba. Medidas en metros, en enteros de 16 bits (dividir por ESCALA).
base_*: la malla sin subdividir; sus puntos son los primeros de `cuerpo`.
grupo: la zona del cuerpo de cada cara (torso, cada tramo de dedo, oreja...), como la dejó pintada el autor de la malla.
"""
import bpy, os, sys, numpy as np
ESCALA = 16000
def lee(o, nivel):
    for q in o.modifiers: q.levels = nivel; q.show_viewport = True
    bpy.context.view_layer.update(); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", v); f = np.empty(len(m.loops), np.int32); m.loops.foreach_get("vertex_index", f); u = np.empty(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get("uv", u)
    s = np.empty(len(m.polygons), np.int32); m.attributes[".sculpt_face_set"].data.foreach_get("value", s); return v.reshape(-1, 3), f.reshape(-1, 4), u.reshape(-1, 4, 2), s
for sexo, n in (("male", "hombre"), ("female", "mujer")):
    D = {}; o = bpy.data.objects[f"GEO-body_{sexo}_realistic"]
    if o.name not in bpy.context.view_layer.objects: bpy.context.scene.collection.objects.link(o)
    v, f, u, s = lee(o, 2); D.update(cuerpo=np.round(v * ESCALA).astype(np.int16), caras=f, uv=u, grupo=s.astype(np.uint8)); b = o.data; lados = np.empty(len(b.polygons), np.int32); b.polygons.foreach_get('loop_total', lados); puntas = np.empty(len(b.loops), np.int32); b.loops.foreach_get('vertex_index', puntas); D.update(base_lados=lados.astype(np.uint8), base_caras=puntas, base_puntos=len(b.vertices)); c = np.add.reduceat(v[puntas], np.concatenate([[0], np.cumsum(lados)[:-1]])) / lados[:, None]; arriba = (c[:, 2] > 1.30 * v[:, 2].max() / 1.684) & (np.abs(c[:, 0]) < 0.13)
    v, f, u, s = lee(o, 3); k = np.repeat(arriba, lados * 16); usa, g = np.unique(f[k], return_inverse=True); D.update(cabeza=np.round(v[usa] * ESCALA).astype(np.int16), cabeza_caras=g.reshape(-1, 4).astype(np.int32), cabeza_uv=u[k], cabeza_grupo=s[k].astype(np.uint8))
    D["ojos"] = np.array([[*(bpy.data.objects[f"{o.name}.eye.{l}"].matrix_world.translation - o.matrix_world.translation), 0.0139 * bpy.data.objects[f"{o.name}.eye.{l}"].scale[0]] for l in "LR"]); print("SACADO", n, D["cuerpo"].shape, D["cabeza"].shape, D["ojos"].tolist())
    np.savez_compressed(os.path.join(sys.argv[-1], n + ".npz"), **D)
