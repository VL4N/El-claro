"""Aclara la foto del barro para las paredes encaladas y la tela. Escribe arte/texturas/clay_plaster_cal_diff_1k.jpg.

Uso:  blender --background --python arte/blender/cal.py
"""
import bpy, os
import numpy as np
T = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "texturas")
img = bpy.data.images.load(os.path.join(T, "clay_plaster_diff_1k.jpg")); img.colorspace_settings.name = "Non-Color"
n = img.size[0]; a = np.empty(n * n * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(-1, 4)
gris = a[:, :3].mean(1, keepdims=True); gris = gris - gris.mean()
a[:, :3] = np.clip(np.array([[0.86, 0.835, 0.78]]) + gris * 1.6 + (a[:, :3] - a[:, :3].mean(0)) * 0.4, 0, 1)
s = bpy.data.images.new("cal", n, n, is_data=True); s.pixels.foreach_set(a.ravel())
s.file_format = "JPEG"; s.filepath_raw = os.path.join(T, "clay_plaster_cal_diff_1k.jpg"); s.save(quality=88); print("LISTO cal")
