"""Pinta la imagen de hojas recortadas que usan los árboles: a la izquierda un ramo de encina, a la derecha una rama de pino.

Uso:  blender --background --python arte/blender/hojas.py
Escribe arte/texturas/hojas.png (1024 x 512, con transparencia). Es un dibujo propio: no viene de ninguna foto.
"""
import bpy, math, os, random
import numpy as np

L = 1024; r = random.Random(5)
def lienzo(): return np.zeros((L, L, 3), np.float32), np.zeros((L, L), np.float32)
def trazo(img, alfa, a, b, g0, g1, color, veta=0.0, punta=False):
    """Pinta una forma alargada de a hacia b. Con `punta` tiene forma de hoja."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.hypot(*d); d /= l; m = max(g0, g1) + 2
    x0, x1 = int(max(0, min(a[0], b[0]) - m)), int(min(L, max(a[0], b[0]) + m)); y0, y1 = int(max(0, min(a[1], b[1]) - m)), int(min(L, max(a[1], b[1]) + m))
    if x1 <= x0 or y1 <= y0: return
    Y, X = np.mgrid[y0:y1, x0:x1]; u = ((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / l; v = -(X - a[0]) * d[1] + (Y - a[1]) * d[0]; t = np.clip(u, 0, 1)
    ancho = g0 * np.sin(np.pi * t ** 0.75) ** 0.8 if punta else g0 + (g1 - g0) * t
    den = (u >= 0) & (u <= 1) & (np.abs(v) <= ancho); luz = 1 + 0.22 * np.sign(v) * veta + 0.25 * veta * (t - 0.5)
    if veta: luz = np.where(np.abs(v) < g0 * 0.07, 1.35, luz)
    for c in range(3): img[y0:y1, x0:x1, c][den] = (color[c] * luz)[den]
    alfa[y0:y1, x0:x1][den] = 1

def encina():
    img, al = lienzo(); c = L / 2; ramas = []
    for i in range(15):
        a = i * 2.39996; k = L * 0.4 * math.sqrt((i + 0.6) / 15); fin = (c + k * math.cos(a), c + k * math.sin(a)); ramas.append((fin, a)); trazo(img, al, (c, c), fin, 6, 3, (0.2, 0.15, 0.1))
    for capa in range(3):
        for (fx, fy), a in ramas:
            for j in range(9):
                q = r.uniform(0.35, 1.05); x, y = c + (fx - c) * q + r.uniform(-34, 34), c + (fy - c) * q + r.uniform(-34, 34); g = a + r.uniform(-1.5, 1.5); l = r.uniform(66, 104); k = (0.5, 0.78, 1.05)[capa] * r.uniform(0.82, 1.15); am = r.uniform(0, 0.1)
                trazo(img, al, (x, y), (x + l * math.cos(g), y + l * math.sin(g)), l * 0.25, 0, ((0.34 + am) * k, 0.47 * k, 0.17 * k), 1.0, True)
    return img, al
def pino():
    img, al = lienzo(); c = L / 2
    def aguja(x, y, g, l, k): trazo(img, al, (x, y), (x + l * math.cos(g), y + l * math.sin(g)), 4.6, 1.6, (0.3 * k, 0.46 * k, 0.22 * k))
    ejes = [((c, 8), (c, L - 60))]
    for i in range(11):
        y = 60 + i * 78; l = (L * 0.46) * (1 - i / 11.5) ** 0.75 * min(1, 0.55 + i * 0.2)
        for s in (-1, 1): ejes.append(((c, y), (c + s * l, y + l * 0.62)))
    for capa in (0.5, 0.8, 1.1):
        for a, b in ejes:
            n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 6); g = math.atan2(b[1] - a[1], b[0] - a[0])
            for i in range(n):
                t = i / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                for s in (-1, 1): aguja(x, y, g + s * r.uniform(0.35, 1.0), r.uniform(40, 62) * (1 - 0.35 * t), capa * r.uniform(0.8, 1.2))
        for a, b in ejes: trazo(img, al, a, b, 5, 2, (0.2 * capa, 0.15 * capa, 0.1 * capa))
    return img, al

partes = []
for f in (encina, pino):
    img, al = f(); media = img[al > 0].mean(axis=0); img[al == 0] = media          # el fondo lleva el verde medio, para que de lejos no salga un borde negro
    q = lambda a: a.reshape(512, 2, 512, 2, *a.shape[2:]).mean(axis=(1, 3)); partes.append(np.dstack([q(img), q(al)]))
    print("LISTO", f.__name__, "cubre", round(float(al.mean()), 2))
final = np.clip(np.concatenate(partes, axis=1), 0, 1).astype(np.float32); ruta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "texturas", "hojas.png")
im = bpy.data.images.new("hojas", 1024, 512, alpha=True); im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(final.ravel()); im.file_format = "PNG"; im.filepath_raw = ruta; im.save(); print("LISTO", os.path.getsize(ruta) // 1024, "KB")
