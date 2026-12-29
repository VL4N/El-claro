"""Pinta las texturas de la versión detallada: roble viejo, testa (el corte del tronco) y lino. Hechas aquí, sin fotos de nadie.

Uso:  blender --background --python arte/blender/telas_y_maderas.py -- [roble|testa|lino|hoja|tierra|cantera|corteza|forja|carbon|terracota|piel|cuero|sarga|todas]
roble: 0,5 m de ancho por 2 m de largo, con la veta vertical. testa: 0,5 x 0,5 m, con el centro del tronco en el medio. lino: 0,3 x 0,3 m.
Las tres salen claras: el color de cada viga o paño lo pone el vértice. roble y lino se repiten sin costura.
"""
import os, sys
import bpy, numpy as np
DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "texturas"); az = np.random.default_rng(7)

def nube(alto, ancho, fx, fy, caida=1.0):
    """Ruido que se repite. fx y fy: cuántas ondas entran a lo ancho y a lo alto."""
    kx = np.fft.rfftfreq(ancho) * ancho / fx; ky = np.fft.fftfreq(alto) * alto / fy; k2 = kx[None] ** 2 + ky[:, None] ** 2
    n = np.fft.irfft2(np.fft.rfft2(az.standard_normal((alto, ancho))) * np.exp(-k2 * caida), s=(alto, ancho)); return (n - n.mean()) / n.std()

def paso(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def tira(q, y, x):
    """Lee q en (y, x) con decimales, dando la vuelta en los bordes."""
    h, w = q.shape; y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int); fy, fx = y - y0, x - x0; g = lambda a, b: q[a % h, b % w]
    return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy

def guardar(nombre, color, altura, rug, mx, my):
    """color lineal 0-1, altura en metros, mx y my: metros por punto."""
    h, w = altura.shape; dx = (np.roll(altura, -1, 1) - np.roll(altura, 1, 1)) / (2 * mx); dy = (np.roll(altura, -1, 0) - np.roll(altura, 1, 0)) / (2 * my); n = np.stack([-dx, -dy, np.ones_like(dx)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
    s = np.clip(color, 0, 1); s = np.where(s < 0.0031308, s * 12.92, 1.055 * np.maximum(s, 1e-6) ** (1 / 2.4) - 0.055)
    for fin, q in (("diff", s), ("nor_gl", n * 0.5 + 0.5), ("rough", np.repeat(np.clip(rug, 0, 1)[..., None], 3, 2))):
        im = bpy.data.images.new(nombre + fin, w, h); im.colorspace_settings.name = "Non-Color" if fin != "diff" else "sRGB"; im.pixels.foreach_set(np.concatenate([q, np.ones((h, w, 1))], 2).astype(np.float32).ravel())
        im.filepath_raw = os.path.join(DIR, f"{nombre}_{fin}_1k.jpg"); im.file_format = "JPEG"; im.save(quality=90)

def roble():
    """La veta corre a lo alto, pero en fibras cortas que se cortan y se cruzan: si son muy largas, la madera parece estirada."""
    h, w = 4096, 2048; Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    corre = 13 * nube(h, w, 2, 2) + 4 * nube(h, w, 8, 8) + 1.2 * nube(h, w, 30, 40); nudo = np.zeros((h, w)); anillo = np.zeros((h, w))
    for _ in range(9):                                                 # nudos: la veta los rodea
        cy, cx, r = az.uniform(0, h), az.uniform(0, w), az.uniform(12, 40); dy = (Y - cy + h / 2) % h - h / 2; dx = (X - cx + w / 2) % w - w / 2; d = np.sqrt((dy / 1.3) ** 2 + dx ** 2) * (1 + 0.12 * np.sin(np.arctan2(dy, dx) * 3 + cx))
        corre += np.sign(dx) * -r * 1.1 * np.exp(-(dx / (r * 2.6)) ** 2 - (dy / (r * 4)) ** 2) * (1 - np.exp(-np.abs(dx) / 5)); nudo = np.maximum(nudo, paso(r * 1.15, r * 0.75, d)); anillo += np.exp(-(d / r) ** 4) * np.sin(d * 0.6)
    c = X + corre
    veta = tira(nube(h, w, 60, 9), Y, c); fina = tira(nube(h, w, 230, 36), Y, c); pelos = tira(nube(h, w, 520, 110), Y, c); banda = tira(nube(h, w, 14, 3), Y, c); mancha = nube(h, w, 4, 14); grano = nube(h, w, 420, 1200)
    g = tira(nube(h, w, 40, 9), Y, c + 3 * nube(h, w, 24, 60)); raja = paso(0.07, 0.0, np.abs(g)) * paso(0.2, 1.1, nube(h, w, 9, 14))                    # rajas cortas de secado
    gg = tira(nube(h, w, 130, 24), Y, c); pelo = paso(0.12, 0.0, np.abs(gg)) * paso(0, 1.0, nube(h, w, 16, 26))
    salta = nube(h, w, 26, 34) + 0.5 * tira(nube(h, w, 120, 60), Y, c); costra = paso(1.05, 1.3, salta); filo = costra * (1 - costra) * 4                   # donde se levantó la capa gris y asoma madera cruda
    polilla = np.zeros((h, w)); surco = np.zeros((h, w))
    for _ in range(16):                                                # agujeros de polilla, en grupos
        cy, cx = az.uniform(0, h), az.uniform(0, w)
        for _ in range(az.integers(5, 22)):
            y, x, r = cy + az.normal(0, 130), cx + az.normal(0, 60), az.uniform(1.8, 4.2); a, b = np.meshgrid(np.arange(int(y) - 9, int(y) + 10), np.arange(int(x) - 9, int(x) + 10), indexing="ij"); d = np.hypot(a - y, b - x); a %= h; b %= w; polilla[a, b] = np.maximum(polilla[a, b], paso(r, r - 1.4, d))
    for _ in range(9):                                                 # galerías que hizo la larva bajo la corteza
        y, x, g0 = az.uniform(0, h), az.uniform(0, w), az.uniform(0, 6.28)
        for _ in range(az.integers(60, 190)):
            g0 += az.normal(0, 0.28); y += 3 * np.sin(g0); x += 2.2 * np.cos(g0); a, b = np.meshgrid(np.arange(int(y) - 5, int(y) + 6), np.arange(int(x) - 5, int(x) + 6), indexing="ij"); d = np.hypot(a - y, b - x); a %= h; b %= w; surco[a, b] = np.maximum(surco[a, b], paso(3.6, 2.0, d))
    golpe = np.zeros((h, w))
    for _ in range(26):                                                # tajos y raspones cruzados
        cy, cx, l, g0 = az.uniform(0, h), az.uniform(0, w), az.uniform(20, 90), az.normal(0, 0.45); dy = (Y - cy + h / 2) % h - h / 2; dx = (X - cx + w / 2) % w - w / 2; a = dx * np.cos(g0) + dy * np.sin(g0); b = -dx * np.sin(g0) + dy * np.cos(g0); golpe = np.maximum(golpe, paso(2.6, 0.4, np.abs(b)) * paso(l, l * 0.6, np.abs(a)))
    liquen = paso(1.5, 1.9, nube(h, w, 60, 240) + 0.6 * nube(h, w, 12, 40)); agua = paso(0.5, 1.6, nube(h, w, 5, 12) + 0.25 * tira(nube(h, w, 90, 20), Y, c))
    luz = 0.40 + 0.025 * banda + 0.045 * veta + 0.05 * fina + 0.03 * pelos + 0.018 * grano + 0.025 * mancha
    luz = np.clip(luz, 0.12, 0.72) * (1 + 0.14 * costra) * (1 - 0.35 * filo) * (1 - 0.3 * agua) * (1 - 0.85 * raja) * (1 - 0.45 * pelo) * (1 - 0.55 * nudo) * (1 + 0.16 * anillo) * (1 - 0.9 * polilla) * (1 - 0.4 * surco) * (1 - 0.45 * golpe)
    calor = np.clip(0.5 + 0.08 * banda + 0.12 * mancha + 0.5 * nudo + 0.6 * costra - 0.25 * agua, 0, 1)[..., None]; color = luz[..., None] * (np.array([1.0, 0.94, 0.86]) * (1 - calor) + np.array([1.08, 0.86, 0.66]) * calor); lq = (0.55 * liquen)[..., None]; color = color * (1 - lq) + np.array([0.43, 0.45, 0.36]) * lq
    alt = 0.0006 * veta + 0.0005 * fina + 0.00022 * pelos + 0.00006 * grano - 0.005 * raja - 0.0012 * pelo + 0.0016 * nudo + 0.0003 * anillo - 0.0012 * costra - 0.003 * polilla - 0.0012 * surco - 0.0016 * golpe + 0.0003 * liquen
    guardar("roble", color, alt, 0.84 + 0.04 * fina - 0.12 * nudo + 0.1 * raja - 0.06 * costra, 0.5 / w, 2.0 / h)

def testa():
    n = 1024; Y, X = np.mgrid[0:n, 0:n].astype(float); x, y = X - n / 2, Y - n / 2; a = np.arctan2(y, x); d = np.hypot(x, y) + 9 * nube(n, n, 5, 5) + 2 * nube(n, n, 20, 20)
    grueso = np.interp(np.arange(2000), np.arange(0, 2000, 20), az.uniform(0.7, 1.3, 100)); fase = np.cumsum(grueso) / 13; f = np.interp(np.clip(d, 0, 1999), np.arange(2000), fase); an = f % 1
    raja = np.zeros((n, n))
    for _ in range(17):                                                # rajas de secado, desde el centro hacia afuera
        g, r0, r1 = az.uniform(-np.pi, np.pi), az.uniform(0, 60), az.uniform(120, 480); q = np.abs((a - g - 0.05 * np.sin(d / 40 + g * 9) + np.pi) % (2 * np.pi) - np.pi) * d; raja = np.maximum(raja, paso(1 + 3.5 * np.clip((d - r0) / (r1 - r0), 0, 1), 0.3, q) * (d > r0) * (d < r1))
    luz = (0.46 - 0.17 * paso(0.55, 0.97, an) + 0.02 * nube(n, n, 300, 300) + 0.03 * nube(n, n, 6, 6)) * (1 - 0.8 * raja) * (0.82 + 0.18 * paso(0, 60, d))
    guardar("testa", luz[..., None] * np.array([1.05, 0.9, 0.7]), -0.0006 * paso(0.55, 0.97, an) - 0.004 * raja + 0.0001 * nube(n, n, 260, 260), 0.9 + 0.05 * raja, 0.5 / n, 0.5 / n)

def lino():
    n = 1024; H = 128; Y, X = np.mgrid[0:n, 0:n].astype(float); X = X + 1.0 * nube(n, n, 9, 14); Y = Y + 1.0 * nube(n, n, 14, 9)
    u, v = X / n * H, Y / n * H; iu, iv = np.floor(u).astype(int) % H, np.floor(v).astype(int) % H; lu, lv = np.sin(np.pi * (u % 1)), np.sin(np.pi * (v % 1))
    gu, gv = az.uniform(0.75, 1.1, H), az.uniform(0.75, 1.1, H); gu[az.integers(0, H, 7)] = 1.35; gv[az.integers(0, H, 7)] = 1.35      # hilos más gruesos, como en el telar
    par = (iu + iv) % 2 == 0; urd = lu ** 0.6 * gu[iu] * (0.55 + 0.45 * lv); tra = lv ** 0.6 * gv[iv] * (0.55 + 0.45 * lu); alto = np.where(par, urd, tra * 0.98); hilo = np.where(par, gu[iu], gv[iv])
    luz = (0.42 + 0.36 * np.clip(alto, 0, 1.2)) * (0.86 + 0.14 * hilo) * (1 + 0.03 * nube(n, n, 5, 5) + 0.03 * nube(n, n, 200, 200))
    guardar("lino", luz[..., None] * np.array([1.0, 0.97, 0.9]), 0.0006 * alto + 0.0001 * nube(n, n, 200, 200), 0.93 - 0.05 * alto, 0.3 / n, 0.3 / n)

def hoja():
    """Una hoja entera: base abajo, punta arriba, nervio al medio. Clara, para teñirla con el vértice."""
    n = 1024; Y, X = np.mgrid[0:n, 0:n].astype(float); x = X / n * 2 - 1 + 0.012 * nube(n, n, 3, 4); y = Y / n; a = np.abs(x)
    medio = paso(0.045 * (1.15 - y), 0.012 * (1.15 - y), a); f = (y - 0.42 * a ** 0.8 + 0.006 * nube(n, n, 6, 6)) * 8 + 0.5 * (x > 0); d = np.abs(f - np.round(f)) / 8; lado = paso(0.011 * (1.2 - a), 0.003, d) * paso(1.02, 0.8, a)
    f2 = (a + 0.5 * (y - np.round(f) / 8)) * 15 + 0.25 * nube(n, n, 14, 14); fino = paso(0.10, 0.02, np.abs(f2 - np.round(f2))); red = paso(0.16, 0.0, np.abs(nube(n, n, 60, 60))); panza = np.clip(d * 16, 0, 1)
    nervio = np.maximum(medio, np.maximum(lado * 0.85, fino * 0.3)); luz = 0.46 + 0.03 * nube(n, n, 8, 8) + 0.02 * nube(n, n, 200, 200) + 0.03 * panza - 0.035 * red + 0.24 * nervio
    guardar("hoja", luz[..., None] * (np.array([0.95, 1.0, 0.9]) * (1 - nervio[..., None]) + np.array([1.08, 1.0, 0.95]) * nervio[..., None]), 0.004 * medio + 0.0022 * lado + 0.0005 * fino + 0.0014 * panza - 0.0003 * red, 0.52 + 0.1 * red + 0.05 * nube(n, n, 20, 20), 0.2 / n, 0.2 / n)

def tierra():
    """Tierra pisada con granos, piedritas, grietas finas y restos de raíz. 2 x 2 m, se repite sin costura."""
    n = 2048; m = 2 / n; A = 0.0022 * nube(n, n, 24, 24) + 0.0012 * nube(n, n, 70, 70) + 0.0006 * nube(n, n, 200, 200) + 0.00025 * nube(n, n, 600, 600); humedo = nube(n, n, 4, 4) + 0.5 * nube(n, n, 14, 14); grumo = nube(n, n, 90, 90); fino = nube(n, n, 420, 420)
    luz = 1 + 0.13 * grumo + 0.13 * fino - 0.17 * paso(0.0, 1.6, humedo) + 0.05 * nube(n, n, 9, 9); C = np.array([0.178, 0.136, 0.094]) * luz[..., None] * (1 + np.array([0.05, 0, -0.06]) * nube(n, n, 7, 7)[..., None]); g = nube(n, n, 13, 13) + 0.25 * nube(n, n, 60, 60); grieta = paso(0.030, 0.0, np.abs(g)) * paso(0.3, 1.1, nube(n, n, 5, 5)); A -= 0.003 * grieta; C *= (1 - 0.55 * grieta)[..., None]; R = 0.90 + 0.04 * fino - 0.10 * paso(0.4, 1.8, humedo)
    for _ in range(15000):                                             # granos y piedritas, cada uno con su color
        r = min(9.0, 1.1 + az.exponential(1.15)); cy, cx = az.uniform(0, n, 2); k = int(r * 1.6) + 2; iy = np.arange(int(cy) - k, int(cy) + k + 1); ix = np.arange(int(cx) - k, int(cx) + k + 1); a = az.uniform(0, 3.14); y, x = np.meshgrid(iy - cy, ix - cx, indexing="ij"); u = x * np.cos(a) + y * np.sin(a); v = (y * np.cos(a) - x * np.sin(a)) * az.uniform(1.1, 1.6)
        d = np.hypot(u, v) / r * (1 + 0.12 * np.sin(np.arctan2(v, u) * 3 + cx)); q = np.ix_(iy % n, ix % n); s = paso(1.05, 0.80, d); som = paso(1.7, 1.0, d) * (1 - s) * 0.35; col = np.array([[0.36, 0.32, 0.26], [0.27, 0.20, 0.14], [0.20, 0.17, 0.14], [0.42, 0.38, 0.32]][az.integers(4)]) * az.uniform(0.7, 1.15)
        C[q] = C[q] * (1 - som)[..., None] * (1 - s[..., None]) + col * s[..., None]; A[q] += s * r * m * 0.55 * np.sqrt(np.clip(1 - d ** 2 * 0.8, 0, 1)); R[q] = R[q] * (1 - s) + 0.75 * s
    for _ in range(420):                                               # raicitas y pajitas
        L = int(az.uniform(15, 60)); a = az.uniform(0, 6.28) + np.cumsum(az.normal(0, 0.07, L)); y, x = (az.uniform(0, n) + np.cumsum(np.sin(a))), (az.uniform(0, n) + np.cumsum(np.cos(a))); col = np.array([0.40, 0.29, 0.16]) * az.uniform(0.45, 1.05)
        for w in (0, 1): q = (y.astype(int) % n, (x.astype(int) + w) % n); C[q] = col; A[q] += 0.0011
    guardar("tierra", C, A, R, m, m)

def cantera():
    """Piedra de cantera labrada: grano, poros, golpes de cincel y costras de liquen. 1,5 x 1,5 m, se repite sin costura."""
    n = 2048; m = 1.5 / n; grano = nube(n, n, 640, 640); medio = nube(n, n, 170, 170); ancho = nube(n, n, 40, 40); veta = nube(n, n, 5, 26); A = 0.00022 * grano + 0.00055 * medio + 0.0008 * ancho; luz = 1 + 0.10 * grano + 0.09 * medio + 0.06 * ancho + 0.05 * veta
    C = np.array([0.345, 0.312, 0.250]) * luz[..., None] * (1 + np.array([0.06, 0.0, -0.08]) * nube(n, n, 6, 6)[..., None]); R = 0.90 + 0.03 * grano
    def sello(cy, cx, k): iy = np.arange(int(cy) - k, int(cy) + k + 1); ix = np.arange(int(cx) - k, int(cx) + k + 1); y, x = np.meshgrid(iy - cy, ix - cx, indexing="ij"); return y, x, np.ix_(iy % n, ix % n)
    for _ in range(1500):                                              # golpes de cincel: surcos cortos, casi paralelos
        y, x, q = sello(*az.uniform(0, n, 2), 34); a = 0.75 + az.normal(0, 0.16); u = x * np.cos(a) + y * np.sin(a); v = y * np.cos(a) - x * np.sin(a); s = np.exp(-(v / 2.6) ** 2) * paso(1, 0.6, np.abs(u) / az.uniform(12, 32)) * az.uniform(0.3, 1); A[q] -= 0.0011 * s; C[q] *= (1 - 0.20 * s)[..., None]
    zona = nube(n, n, 7, 7)
    for _ in range(16000):                                             # poros: agrupados, unos pocos grandes
        cy, cx = az.uniform(0, n, 2)
        if zona[int(cy), int(cx)] < az.normal(0, 0.8): continue
        r = min(11, 0.9 + az.exponential(1.5)); y, x, q = sello(cy, cx, int(r * 1.8) + 2); d = np.hypot(x, y * az.uniform(0.7, 1.4)) / r * (1 + 0.2 * np.sin(np.arctan2(y, x) * 3 + cx)); s = paso(1.1, 0.55, d); A[q] -= s * min(r, 5) * m * 0.75; C[q] *= (1 - 0.55 * s)[..., None]
    for _ in range(5000):                                              # cristales claros y oscuros
        r = az.uniform(0.8, 2.2); y, x, q = sello(*az.uniform(0, n, 2), 4); s = paso(1.1, 0.6, np.hypot(x, y) / r); C[q] *= (1 + s * az.choice([-0.35, 0.45]))[..., None]
    for tono, umbral in (((0.52, 0.51, 0.43), 1.15), ((0.13, 0.125, 0.11), 1.35), ((0.42, 0.33, 0.13), 1.75)):       # liquen gris, negro y ocre
        k = nube(n, n, 16, 16) + 0.55 * nube(n, n, 60, 60) + 0.25 * nube(n, n, 220, 220); s = paso(umbral, umbral + 0.35, k) * 0.7; C = C * (1 - s)[..., None] + np.array(tono) * (1 + 0.12 * grano)[..., None] * s[..., None]; A += 0.0004 * s
    guardar("cantera", C, A, R, m, m)

def placas(X, Y, cols, filas):
    """Distancia a la frontera entre celdas estiradas, y el número de cada celda."""
    a, b = X.shape[1] / cols, X.shape[0] / filas; jx, jy = az.uniform(0.05, 0.95, (2, filas, cols)); u, v = X / a, Y / b; cu, cv = np.floor(u).astype(int), np.floor(v).astype(int); d1 = np.full(X.shape, 9.0); d2 = d1.copy(); quien = np.zeros(X.shape, int)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): fi, co = (cv + i) % filas, (cu + j) % cols; d = np.hypot(cu + j + jx[fi, co] - u, (cv + i + jy[fi, co] - v) * 0.9); cerca = d < d1; d2 = np.where(cerca, d1, np.minimum(d2, d)); quien = np.where(cerca, fi * cols + co, quien); d1 = np.minimum(d1, d)
    return d2 - d1, az.random(filas * cols)[quien]

def corteza():
    """Corteza vieja: placas alargadas separadas por grietas hondas, con fibras, escamas y liquen. 0,8 x 0,8 m, se repite sin costura."""
    n = 2048; m = 0.8 / n; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); X = X + 42 * nube(n, n, 5, 4) + 13 * nube(n, n, 18, 14) + 4 * nube(n, n, 60, 60); Y = Y + 50 * nube(n, n, 6, 5) + 12 * nube(n, n, 24, 24)
    g, k = placas(X, Y, 15, 5); g2, k2 = placas(X, Y, 34, 17); fibra = nube(n, n, 170, 14); fino = nube(n, n, 300, 90); grano = nube(n, n, 420, 420); hondo = paso(0.30, 0.02, g + 0.03 * fibra); placa = paso(0.0, 0.55, g); esc = paso(0.13, 0.0, g2 + 0.02 * grano) * paso(0.05, 0.4, g)
    A = 0.011 * placa ** 0.7 + 0.0012 * k2 * placa - 0.0022 * esc + 0.0007 * fibra + 0.0004 * fino + 0.0002 * grano; luz = (0.30 + 0.07 * (k - 0.5) + 0.05 * (k2 - 0.5) + 0.022 * fibra + 0.02 * fino + 0.015 * grano) * (1 - 0.80 * hondo) * (1 - 0.45 * esc) * (1 + 0.25 * placa)
    C = luz[..., None] * (np.array([1.0, 0.92, 0.82]) * (1 - hondo[..., None]) + np.array([1.15, 0.80, 0.55]) * hondo[..., None])
    for tono, umbral in (((0.46, 0.49, 0.40), 1.2), ((0.40, 0.36, 0.16), 1.9)): q = nube(n, n, 14, 14) + 0.5 * nube(n, n, 60, 60) + 0.3 * nube(n, n, 200, 200); s = paso(umbral, umbral + 0.4, q) * 0.6 * placa; C = C * (1 - s)[..., None] + np.array(tono) * (1 + 0.1 * grano)[..., None] * s[..., None]
    guardar("corteza", C, A, 0.88 + 0.06 * hondo - 0.03 * k, m, m)

def forja():
    """Hierro forjado viejo: golpes de martillo, costra negra y óxido en lo hondo. 0,3 x 0,3 m."""
    n = 1024; m = 0.3 / n; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); Xd = X + 9 * nube(n, n, 9, 9); Yd = Y + 9 * nube(n, n, 9, 9); g, k = placas(Xd, Yd, 13, 15); fino = nube(n, n, 190, 190); medio = nube(n, n, 50, 50); golpe = paso(0.0, 0.8, g)
    ox = paso(0.35, 1.5, nube(n, n, 7, 7) + 0.55 * nube(n, n, 34, 34) + 0.3 * fino - 0.8 * golpe + 0.3); pica = paso(1.5, 2.3, nube(n, n, 120, 120)) * (0.35 + 0.65 * ox); gasto = paso(0.9, 1.8, 0.8 * medio + 0.7 * golpe + 0.5 * (k - 0.5)) * (1 - ox)
    C = np.array([0.075, 0.070, 0.068])[None, None] * (1 + 0.25 * (k - 0.5) + 0.14 * medio + 0.10 * fino)[..., None]; C = C * (1 - 0.7 * gasto)[..., None] + np.array([0.20, 0.19, 0.18]) * 0.7 * gasto[..., None]; o = np.array([0.30, 0.115, 0.040]) * (0.75 + 0.22 * medio + 0.2 * fino)[..., None]; C = C * (1 - 0.8 * ox)[..., None] + np.clip(o, 0, 1) * 0.8 * ox[..., None]; C = C * (1 - 0.6 * pica)[..., None]
    guardar("forja", C, -0.0011 * golpe + 0.0005 * (k - 0.5) + 0.00016 * medio + 0.00010 * fino * (0.4 + ox) - 0.0007 * pica, 0.50 + 0.38 * ox - 0.16 * gasto + 0.03 * medio, m, m)

def carbon():
    """Madera hecha carbón: cuadros partidos por grietas, con ceniza en los cantos. Además `carbon_emi`: el fuego que queda en las grietas. 0,4 x 0,4 m."""
    n = 1024; m = 0.4 / n; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); X = X + 10 * nube(n, n, 7, 7) + 3 * nube(n, n, 40, 40); Y = Y + 10 * nube(n, n, 7, 7) + 3 * nube(n, n, 40, 40); g, k = placas(X, Y, 13, 9); g2, _ = placas(X, Y, 34, 20); fibra = nube(n, n, 170, 20); fino = nube(n, n, 220, 220)
    hondo = paso(0.16, 0.0, g); menor = paso(0.08, 0.0, g2) * (1 - hondo); bloque = paso(0.0, 0.4, g); ceniza = paso(0.5, 1.7, nube(n, n, 6, 6) + 0.5 * nube(n, n, 40, 40) + 0.6 * bloque - 0.2) * (1 - hondo)
    C = np.array([0.030, 0.029, 0.031])[None, None] * (1 + 0.3 * fibra + 0.5 * (k - 0.5))[..., None] * (1 - 0.75 * hondo - 0.4 * menor)[..., None]; C = C * (1 - 0.6 * ceniza)[..., None] + np.array([0.36, 0.34, 0.32]) * (1 + 0.15 * fino)[..., None] * 0.6 * ceniza[..., None]
    guardar("carbon", C, 0.0042 * bloque ** 0.7 + 0.0010 * (k - 0.5) - 0.0009 * menor + 0.00022 * fibra, 0.62 + 0.3 * ceniza + 0.2 * hondo - 0.12 * k, m, m)
    vivo = paso(-0.9, 1.2, nube(n, n, 4, 4) + 0.4 * nube(n, n, 24, 24)); E = np.clip(paso(0.30, 0.0, g) ** 1.6 + 0.35 * menor, 0, 1) * vivo; E = np.stack([E, 0.42 * E ** 1.6, 0.05 * E ** 3], 2); s = np.where(E < 0.0031308, E * 12.92, 1.055 * np.maximum(E, 1e-6) ** (1 / 2.4) - 0.055); im = bpy.data.images.new("emi", n, n); im.pixels.foreach_set(np.concatenate([s, np.ones((n, n, 1))], 2).astype(np.float32).ravel()); im.filepath_raw = os.path.join(DIR, "carbon_emi_1k.jpg"); im.file_format = "JPEG"; im.save(quality=90)

def terracota():
    """Barro cocido torneado: líneas del torno a lo ancho, sales blancas, poros y verdín. 0,4 x 0,4 m."""
    n = 1024; m = 0.4 / n; torno = nube(n, n, 1.2, 75); torno2 = nube(n, n, 2.5, 230); mancha = nube(n, n, 5, 5); medio = nube(n, n, 30, 30); fino = nube(n, n, 260, 260); poro = paso(2.1, 2.8, nube(n, n, 150, 150)); sal = paso(0.55, 1.9, nube(n, n, 6, 4) + 0.5 * nube(n, n, 40, 26) + 0.25 * fino); humo = paso(0.9, 2.0, nube(n, n, 4, 5) + 0.3 * medio)
    C = np.array([0.56, 0.245, 0.125])[None, None] * (1 + 0.07 * mancha + 0.05 * medio + 0.045 * torno + 0.03 * torno2 + 0.05 * fino)[..., None]; C = C * (1 - 0.55 * sal)[..., None] + np.array([0.66, 0.58, 0.48]) * 0.55 * sal[..., None]; C = C * (1 - 0.35 * humo)[..., None] + np.array([0.20, 0.12, 0.07]) * 0.35 * humo[..., None]; C = C * (1 - 0.6 * poro)[..., None]
    guardar("terracota", C, 0.00035 * torno + 0.00016 * torno2 + 0.00009 * fino + 0.0003 * medio - 0.0010 * poro + 0.00012 * sal, 0.84 + 0.08 * sal - 0.04 * mancha, m, m)

def piel():
    """Piel de cerca: poros, surcos finos que los unen y manchas leves. Casi blanca: el tono de cada persona va en el material. 0,08 x 0,08 m."""
    n = 1024; m = 0.08 / n; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); X = X + 5 * nube(n, n, 12, 12); Y = Y + 5 * nube(n, n, 12, 12); g, k = placas(X, Y, 74, 74); g2, k2 = placas(X + 7, Y + 3, 30, 34); poro = paso(1.35, 2.3, nube(n, n, 78, 78)); fino = nube(n, n, 260, 260); medio = nube(n, n, 24, 24); mancha = nube(n, n, 5, 5)
    surco = paso(0.24, 0.0, g); surco2 = paso(0.10, 0.0, g2); luz = 0.80 * (1 + 0.020 * mancha + 0.020 * medio + 0.012 * fino) * (1 - 0.10 * surco - 0.06 * surco2 - 0.12 * poro); rojo = np.clip(0.5 + 0.22 * mancha + 0.18 * medio, 0, 1)[..., None]
    guardar("piel", luz[..., None] * (np.array([1.0, 1.0, 1.0]) * (1 - rojo) + np.array([1.04, 0.93, 0.91]) * rojo), -0.000080 * surco - 0.000085 * surco2 - 0.00015 * poro + 0.000022 * k + 0.000008 * fino + 0.00002 * medio, 0.50 + 0.10 * surco + 0.10 * poro - 0.05 * k + 0.03 * medio, m, m)

def cuero():
    """Cuero curtido y usado: grano, arrugas, rayones claros y grasa oscura en lo hondo. Claro, para teñirlo con el vértice. 0,25 x 0,25 m."""
    n = 1024; m = 0.25 / n; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); X = X + 6 * nube(n, n, 10, 10); Y = Y + 6 * nube(n, n, 10, 10); g, k = placas(X, Y, 92, 92); g2, k2 = placas(X + 5 * nube(n, n, 30, 30), Y, 17, 20); fino = nube(n, n, 260, 260); medio = nube(n, n, 34, 34); mancha = nube(n, n, 6, 6)
    grano = paso(0.0, 0.45, g); arruga = paso(0.09, 0.0, g2 + 0.03 * medio) * paso(-0.4, 0.9, nube(n, n, 8, 8)); raya = np.zeros((n, n))
    for _ in range(46):
        cy, cx, l, g0 = az.uniform(0, n), az.uniform(0, n), az.uniform(20, 150), az.uniform(0, 3.14); dy = (Y - cy + n / 2) % n - n / 2; dx = (X - cx + n / 2) % n - n / 2; a = dx * np.cos(g0) + dy * np.sin(g0); b = -dx * np.sin(g0) + dy * np.cos(g0) + 0.0012 * a * a * az.normal(); raya = np.maximum(raya, az.uniform(0.3, 1) * paso(1.7, 0.2, np.abs(b)) * paso(l, l * 0.5, np.abs(a)))
    gasto = paso(0.5, 1.7, 0.8 * nube(n, n, 9, 9) + 0.5 * medio + 0.3 * grano); graso = paso(0.6, 1.8, mancha + 0.35 * medio)
    luz = 0.52 * (1 + 0.05 * mancha + 0.04 * medio + 0.03 * fino + 0.06 * (k - 0.5)) * (0.80 + 0.20 * grano) * (1 - 0.24 * arruga) * (1 + 0.30 * raya) * (1 + 0.22 * gasto) * (1 - 0.30 * graso); c = np.clip(0.6 * gasto + 0.6 * raya, 0, 1)[..., None]
    guardar("cuero", luz[..., None] * (np.array([1.03, 0.98, 0.92]) * (1 - c) + np.array([1.0, 0.96, 0.90]) * c), 0.00011 * grano - 0.00022 * arruga - 0.00016 * raya + 0.00003 * fino + 0.00012 * medio, 0.72 + 0.10 * gasto + 0.08 * raya + 0.08 * arruga - 0.10 * graso, m, m)

def sarga():
    """Lana tejida en diagonal, algo afieltrada, con pelusa y bolitas. Clara, para teñirla. 0,2 x 0,2 m."""
    n = 1024; m = 0.2 / n; H = 96; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); X = X + 1.4 * nube(n, n, 9, 12); Y = Y + 1.4 * nube(n, n, 12, 9); u, v = X / n * H, Y / n * H; iu, iv = np.floor(u).astype(int) % H, np.floor(v).astype(int) % H; fu, fv = u % 1, v % 1
    gu, gv = az.uniform(0.82, 1.1, H), az.uniform(0.82, 1.1, H); sobre = (iu + iv) % 4 < 2; urd = np.sin(np.pi * fu) ** 0.7 * gu[iu] * (0.75 + 0.25 * np.sin(np.pi * ((v + iu) % 4 - 0) / 2) ** 2); tra = np.sin(np.pi * fv) ** 0.7 * gv[iv] * 0.80; alto = np.where(sobre, urd, tra); torsion = 0.5 + 0.5 * np.sin(2 * np.pi * (np.where(sobre, v + fu * 0.8, u + fv * 0.8)) * 3)
    pelusa = nube(n, n, 330, 60) + nube(n, n, 60, 330); bola = paso(2.4, 3.1, nube(n, n, 70, 70)); suave_ = paso(0.2, 1.6, nube(n, n, 5, 5)); alto = alto * (1 - 0.35 * suave_) + 0.35 * suave_ * 0.7
    luz = (0.42 + 0.34 * np.clip(alto, 0, 1.2) + 0.05 * torsion * alto) * (1 + 0.022 * pelusa + 0.035 * nube(n, n, 5, 5) + 0.03 * nube(n, n, 40, 40)) * (1 + 0.10 * bola)
    guardar("sarga", luz[..., None] * np.array([1.0, 0.985, 0.965]), 0.00055 * alto + 0.00006 * pelusa + 0.0007 * bola + 0.00006 * torsion, 0.95 - 0.04 * alto, m, m)

if __name__ == "__main__":
    for q in (roble, testa, lino, hoja, tierra, cantera, corteza, forja, carbon, terracota, piel, cuero, sarga):
        if sys.argv[-1] in (q.__name__, "todas"): az = np.random.default_rng(7); q(); print("LISTO", q.__name__)
