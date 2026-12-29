"""Las tres casas con calidad para Unreal. La forma sale de casas.py; aquí se rehace cada material como geometría.

Uso:  blender --background --python arte/blender/casas_detalladas.py -- [vista|cerca|exportar] [1|2|3]
Paja hebra por hebra, barro caído que deja ver el entramado, vigas torcidas y rajadas, sillares de muro_detallado.py.
El alfa del color de vértice mezcla una segunda foto: musgo en piedra, paja y madera; cal en el barro (ver MEZCLAS).
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import casas
from muro_detallado import *

MEZCLAS = {"piedra": "musgo", "madera": "musgo", "paja": "musgo", "barro": "cal", "cal": "cal", "hierro": None, "testa": None, "lino": None, "hoja": None, "fruto": None, "losa": "musgo"}; MATS = list(MEZCLAS)
FOTOS.update(madera=("roble", 2.0), testa=("testa", 0.5), lino=("lino", 0.3), hoja=("hoja", 1))      # solo aquí: las livianas siguen con weathered_planks
MADERAS = ((0.42, 0.29, 0.19), (0.30, 0.205, 0.14), (0.52, 0.38, 0.25), (0.36, 0.27, 0.195), (0.46, 0.39, 0.32)); CANA = (0.60, 0.575, 0.53)      # tonos de viga, y el gris de la intemperie
TODAS = {(e, s) for e in range(3) for s in (-1, 1)}

def tinta(color):
    """Las versiones livianas guardan el color como se ve en pantalla; aquí el vértice guarda luz. Sin esto los rojos salen rosados."""
    return tuple(c ** 1.8 for c in color)

def material(q, exportando=False):
    if q == "fruto":                                  # cáscara lisa y brillante: el color es el del vértice
        if q in bpy.data.materials: return bpy.data.materials[q]
        m = bpy.data.materials.new(q); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.28; c = N.new("ShaderNodeVertexColor"); c.layer_name = "Color"; L.new(c.outputs[0], b.inputs["Base Color"]); return m
    if MEZCLAS[q] is None and q != "hierro": return material_foto(q)
    if q != "hierro": return material_foto(q) if exportando else material_mezcla(q, MEZCLAS[q])
    if "hierro" in bpy.data.materials: return bpy.data.materials["hierro"]
    m = bpy.data.materials.new("hierro"); m.use_nodes = True; N = m.node_tree.nodes; b = N["Principled BSDF"]; b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = 0.55; b.inputs["Base Color"].default_value = (0.09, 0.09, 0.1, 1); return m

def afina(P, K):
    """Agrega K - 1 filas suaves entre cada dos filas de puntos."""
    n = len(P); x = np.linspace(0, n - 1, (n - 1) * K + 1); i = np.clip(x.astype(int), 0, n - 2); t = (x - i)[:, None, None]; g = np.gradient(P, axis=0); A, B, C, D = P[i], P[i + 1], g[i], g[i + 1]
    return A * (2 * t ** 3 - 3 * t ** 2 + 1) + C * (t ** 3 - 2 * t ** 2 + t) + B * (3 * t ** 2 - 2 * t ** 3) + D * (t ** 3 - t ** 2)

class CasaDetallada(casas.Casa):
    def __init__(self, rnd, nombre):
        super().__init__(rnd, nombre); self.d = Detallada(rnd); self.rm = random.Random(nombre); self.telas = {}; self.trozos = []; self.az = np.random.default_rng(rnd.randrange(10 ** 6)); self.d.hierba = self.hierba
    def hierba(self, base, n, alto):
        """Reemplaza la hierba de Detallada. Gasta los mismos números al azar que ella: así las piedras que vienen después no cambian."""
        for _ in range(n * 8): self.d.rnd.random()
        viejo = self.marco; self.marco = None; self.mata(base, round(n * 1.7) + 2, alto, np.random.default_rng([abs(int(q * 1000)) for q in base] + [n])); self.marco = viejo
    def mata(self, base, n, alto, az, seca=0.22, ancho=1.0, radio=0.05, verde=(0.62, 0.86, 0.26)):
        """Mata de hierba: hojas dobladas por el nervio, con torsión, unas verdes y otras secas. Las normales miran arriba, así no se ve negra."""
        A = 7; t = np.linspace(0, 1, A)[None, :, None]; g = az.uniform(0, 6.283, n); d = np.stack([np.cos(g), np.sin(g), g * 0], 1)[:, None]; giro = g + az.normal(0, 0.5, n); l = np.stack([-np.sin(giro), np.cos(giro), g * 0], 1)[:, None]; largo = (alto * az.uniform(0.45, 1.15, n))[:, None, None]; cae = az.uniform(0.1, 1.0, n)[:, None, None] ** 1.3; o = np.array(base, float) + d * az.uniform(0, 1, n)[:, None, None] ** 0.7 * radio + l * az.uniform(-0.5, 0.5, n)[:, None, None] * radio
        up = np.array([0, 0, 1.0]); eje = o + d * cae * largo * t ** 2 * 0.85 + up * largo * (t - 0.45 * cae * t ** 2.4) - up * 0.01; w = (az.uniform(0.0022, 0.0048, n)[:, None, None] * ancho * (0.7 + 1.3 * largo)) * (0.55 + 0.9 * t) * np.clip(1 - t ** 3, 0.03, 1); tor = az.normal(0, 0.9, n)[:, None, None] * t; lado = l * np.cos(tor) + d * np.sin(tor); pliegue = d * np.cos(tor) - l * np.sin(tor)
        P = np.stack([eje - lado * w + pliegue * w * 0.55, eje, eje + lado * w + pliegue * w * 0.55], 2)
        s = (az.random(n) < seca)[:, None, None]; k = az.uniform(0.75, 1.15, n)[:, None, None]; tono = np.array(verde) * (1 + az.normal(0, 0.10, (n, 1, 3))); punta = np.clip((t - az.uniform(0.55, 1.1, n)[:, None, None]) / 0.35, 0, 1); paja = np.array([1.0, 0.82, 0.46]); T = np.where(s, paja * k, tono * k) * (0.42 + 0.58 * t ** 0.6); T = T * (1 - 0.8 * punta) + paja * 0.8 * k * 0.8 * punta; T = T * (1 - 0.35 * np.exp(-t * 9)) + np.array([0.9, 0.85, 0.6]) * 0.3 * np.exp(-t * 9)
        C = np.concatenate([np.repeat(T[:, :, None], 3, 2) * np.array([0.93, 1.06, 0.93])[None, None, :, None], np.zeros((n, A, 3, 1))], 3); i, a, b = np.meshgrid(np.arange(n), np.arange(A - 1), np.arange(2), indexing="ij"); c = (i * A * 3 + a * 3 + b).ravel(); q = np.stack([c, c + 1, c + 4, c + 3], 1); uv = np.stack(np.broadcast_arrays(np.array([0.36, 0.5, 0.64])[None, None], np.linspace(0.05, 0.95, A)[None, :, None], ), 3).reshape(-1, 2); uv = np.tile(uv, (n, 1)); F = np.repeat(pliegue[:, :, None] * np.ones((n, A, 1))[:, :, None], 3, 2).reshape(-1, 3); X = P.reshape(-1, 3)
        geo = np.cross(X[q[:, 2]] - X[q[:, 0]], X[q[:, 3]] - X[q[:, 1]]); alreves = (geo * F[q[:, 0]]).sum(1) < 0
        for cara in (1, -1): h = np.where((alreves == (cara > 0))[:, None], q[:, ::-1], q); NN = F * cara * 0.55 + up * 0.75; NN /= np.linalg.norm(NN, axis=1)[:, None]; self.sumar(X + F * cara * 0.0003, C.reshape(-1, 4), h, uv[h.ravel()], "hoja", NN)      # dos caras: el revés de una sola quedaría negro
    def M(self): return self.marco or Matrix.Identity(4)
    def sumar(self, co, tono, caras, uvs, mat, nor=None):
        co = np.asarray(co, np.float32).reshape(-1, 3)
        if self.marco:
            m = np.array(self.marco, np.float32); co = co @ m[:3, :3].T + m[:3, 3]; nor = None if nor is None else nor @ m[:3, :3].T
        self.trozos.append((co, np.clip(np.asarray(tono, np.float32).reshape(-1, 4), 0, 1), np.asarray(caras, np.int32).reshape(-1, 4), np.asarray(uvs, np.float32).reshape(-1, 2), MATS.index(mat), nor))
    def rejilla(self, P, uv, tono, mat, hacia):
        """Superficie de puntos en filas. uv y tono, uno por punto."""
        P = np.asarray(P, np.float32); a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing="ij"); k = (i * b + j).ravel(); q = np.stack([k, k + 1, k + b + 1, k + b], 1); c = P.reshape(-1, 3)
        n = np.cross(c[q[:, 1]] - c[q[:, 0]], c[q[:, 3]] - c[q[:, 0]])
        if (sum(V(n[e]).dot(V(hacia(V(c[q[e]].mean(0))))) for e in range(len(q))) if callable(hacia) else n.sum(0) @ np.asarray(tuple(hacia), np.float32)) < 0: q = q[:, ::-1]
        self.sumar(c, tono, q, np.asarray(uv, np.float32).reshape(-1, 2)[q.ravel()], mat)

    def clavo(self, c, n, r=0.009):
        """Cabeza de clavo forjado: ocho lados desparejos y un poco de panza."""
        a = n.orthogonal().normalized(); b = n.cross(a); g = self.rm.uniform(0, 6); L = [(r * self.rm.uniform(0.85, 1.15)) for _ in range(8)]; P = []
        for k, s in ((1, 0), (1, 0.004), (0.55, 0.0065), (0.02, 0.007)): P.append([tuple(c + (a * math.cos(g + math.pi / 4 * (j % 8)) + b * math.sin(g + math.pi / 4 * (j % 8))) * L[j % 8] * k + n * s) for j in range(9)])
        self.rejilla(P, [(0, 0)] * 36, [(0.55, 0.36, 0.26, 0)] * 36, "hierro", lambda m: (m - c) + n * 0.002)

    def bulto(self, centro, tam, giro, mat, color, e, uv=0.5):
        """Pieza lisa y cerrada. e: 0.2 caja de bordes suaves, 1 bola, 1.6 punta de lanza."""
        pot = lambda x: math.copysign(abs(x) ** e, x); c = V(centro); R = (Matrix.Rotation(giro[2], 4, "Z") @ Matrix.Rotation(giro[1], 4, "Y") @ Matrix.Rotation(giro[0], 4, "X")).to_3x3(); P, U, T = [], [], []; F = self.rnd.uniform(0, 99); h = V(tam) / 2; A, B = (32, 16) if e < 0.7 else (20, 12)
        for i in range(B + 1):
            f = (i / B - 0.5) * math.pi
            for j in range(A + 1):
                g = 2 * math.pi * j / A + math.pi / 4; q = V((h.x * pot(math.cos(f)) * pot(math.cos(g)), h.y * pot(math.cos(f)) * pot(math.sin(g)), h.z * pot(math.sin(f)))); z = ruido(q * 9 + V((F, 0, 0))); q *= 1 + 0.035 * z; k = 0.95 + 0.25 * z
                P.append(tuple(c + R @ q)); U.append((j / A * (h.x + h.y) * 4 * uv, q.z * uv)); T.append((*[k * x for x in color], 0))
        self.rejilla(np.array(P).reshape(B + 1, A + 1, 3), U, T, mat, lambda m: m - c)

    def bloque(self, centro, tam, giro=(0, 0, 0), foto="piedra", tono=0.9, ocultas=(), canto=0.05, **_):
        if foto in ("cal", "paja"):                   # `pinta` las colorea después
            e = 0.2 if canto <= 0.02 else 0.5 if tam[0] > 0.4 else 0.8 if foto == "paja" else 1; self.bulto(centro, [x * (1 if e < 0.7 else 1.15) for x in tam], giro, foto, (1, 0.96, 0.92), e); return
        if canto <= 0.02 and (tono or 1) <= 0.5 and max(tam) < 2:      # yunques, martillos y puntas de lanza
            punta = tam[2] > 3 * tam[0]; self.bulto(centro, tam, (-0.32, 0, 0) if punta else giro, "hierro", (0.9, 0.92, 0.95), 1.6 if punta else 0.2); return
        m = self.M(); g = math.atan2(m[1][0], m[0][0]); k = min(1, (tono or 0.9) * 1.12); r = self.rnd
        self.d.piedra(m @ V(centro), [t * 1.03 for t in tam], (giro[0], giro[1], giro[2] + g), TODAS, ocultas, [k * q for q in r.choice(((1, 0.96, 0.9), (0.92, 0.93, 0.92), (1, 0.92, 0.82)))], r.choice((4, 6)), 0.25, 0.3 if foto == "musgo" else -0.08)
    def cara(self, puntos, foto="piedra", color=(0.8, 0.8, 0.75), origen=(0, 0)):
        color = tinta(color) if foto == "cal" else color; n = len(puntos); q = [[k, k + 1, n - 2 - k, n - 1 - k] for k in range(n // 2 - 1)]
        self.sumar(puntos, [(*color, 0)] * n, q, [(puntos[v][0] / 2 + puntos[v][2] / 3, puntos[v][1] / 2 + puntos[v][2] / 2) for c in q for v in c], {"cal": "cal", "losa": "piedra"}.get(foto, "madera"))

    def viga(self, a, b, grosor=0.16, ancho=None, tono=0.9, puntas=True):
        """Viga labrada a hacha: cantos comidos, golpes de azuela, rajas de secado, color propio y anillos en las puntas."""
        a, b = V(a), V(b); d = b - a; largo = d.length; d.normalize(); u = d.cross(V((0, 0, 1)) if abs(d.z) < 0.9 else V((0, 1, 0))).normalized(); w = d.cross(u); r = self.rnd; z = self.rm
        g, h = grosor / 2, (ancho or grosor) / 2; lena = not ancho and (grosor in (0.19, 0.22) or grosor >= 0.5); palo = not ancho and grosor <= 0.075; fino = min(g, h); s = r.uniform(0, 99); r.choice(casas.JUNTAS); r.random()      # estos dos solo conservan el azar de las demás piezas
        fr = (0.02, 0.1, 0.24, 0.41, 0.59, 0.76, 0.9, 0.98); esq = [(g, h), (-g, h), (-g, -h), (g, -h)]; sec = []; arco = 0
        for i in range(4):
            (x0, y0), (x1, y1) = esq[i], esq[(i + 1) % 4]; l = math.hypot(x1 - x0, y1 - y0)
            for f in fr: sec.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, i, f, arco + l * f))
            arco += l
        if lena or palo: sec = [(*q[:4], q[4] * math.pi / 4) for q in sec]; arco *= math.pi / 4      # redondo: menos contorno que el cuadrado
        n = max(2, round(largo / 0.045)); NS = len(sec); co, to = [], []; M = self.M(); base = V(z.choices(MADERAS, (4, 2, 2, 3, 3))[0]) * z.uniform(0.82, 1.15) * min(1.1, tono + 0.08); cana = z.uniform(-0.25, 0.35); blando = z.uniform(0.7, 1.4)
        for i in range(n + 1):
            t = largo * i / n; tuerce = (u * ruido(V((t * 0.6, s, 1))) + w * ruido(V((t * 0.6, s, 7)))) * 0.018 * min(1, largo / 1.5) * min(1, fino / 0.04); punta = min(t, largo - t)
            for x, y, lado, f, _ in sec:
                if lena or palo: k = g / math.hypot(x, y) * (1 + 0.05 * ruido(V((x / g + s, y / g, t * 1.2)))); x, y = x * k, y * k; canto = 0
                else:
                    e = lado if f < 0.5 else (lado + 1) % 4; R = fino * min(0.75, 0.22 * blando + 0.45 * max(0, ruido(V((t * 1.1, s + e * 5, 4)))) + 0.12 * suave(0.05, 0, punta)); qx, qy = max(-(g - R), min(g - R, x)), max(-(h - R), min(h - R, y)); m = math.hypot(x - qx, y - qy); canto = 0
                    if abs(x) > g - R and abs(y) > h - R and m > 1e-6: x, y = qx + (x - qx) * R / m, qy + (y - qy) * R / m; canto = 1
                m0 = M @ (a + d * t + u * x + w * y); n2 = (u * x + w * y).normalized(); veta = ruido(V((x * 30 + s, y * 30, t * 1.1))); az = ruido(V((t * 6.5, s + lado * 9 + f * 0.8, 2)))                     # az: hachazos
                raja = suave(0.09, 0, abs(ruido(V((x * 14, y * 14 + s, t * 0.5))))) * suave(0.0, 0.3, ruido(V((s, lado + 0.3, t * 0.9)))) * min(1, fino / 0.05)
                podre = suave(0.32, 0.02, m0.z + 0.1 * ruido(m0 * 5)) * max(0, 0.25 + ruido(V((x * 18 + s, y * 18, t * 7)))); mella = canto * suave(0.18, 0.42, ruido(V((t * 5.5, s + e * 7, 9)))) if not (lena or palo) else 0      # pudrición al ras del suelo y cantos saltados
                baja = min(0.55 * fino, 0.3 * fino * podre + min(0.02, 0.4 * fino) * mella + 0.0035 * abs(az) * (not palo) + 0.0016 * veta + 0.011 * raja + 0.012 * suave(0.12, 0, punta) * max(0, ruido(V((t * 9, s + lado * 3, f * 4))))); p = a + d * t + u * x + w * y + tuerce - n2 * baja; p += d * ((t < 1e-6) - (t > largo - 1e-6)) * min(0.022, 0.25 * fino) * max(0, 0.3 + 1.2 * ruido(V((x * 45 + s, y * 45, t))));  co.append(p); m = M @ p; nz = (M.to_3x3() @ n2).z if self.marco else n2.z
                gris = suave(0.0, 0.8, 0.28 - 0.5 * mella + cana + 0.3 * max(0, nz) + 0.35 * ruido(m * 0.9) + 0.18 * canto + 0.12 * veta); humedo = suave(0.45, 0, m.z + 0.12 * ruido(m * 3)); k = (1 + 0.2 * veta + 0.12 * ruido(m * 2.2) + 0.1 * canto) * (1 - 0.7 * raja) * (1 - 0.5 * humedo) * (1 - 0.45 * min(1, podre * 1.6)) * (1 - 0.3 * mella)
                verde = suave(0.3, 0.65, ruido(m * 1.3) + 0.35 * nz + 0.35 * humedo - 0.18) * 0.7; to.append((*[k * (q * (1 - gris) + c * gris * (0.75 + 0.25 * tono)) for q, c in zip(base, CANA)], verde))
        x0, v0 = z.random(), z.random(); q, uv = [], []; dd = np.array(d)
        for i in range(n):
            for j in range(NS):
                k = (j + 1) % NS; q.append((i * NS + j, i * NS + k, (i + 1) * NS + k, (i + 1) * NS + j)); f0, f1 = x0 + sec[j][4] / 0.5, x0 + (sec[k][4] + (arco if k == 0 else 0)) / 0.5; v, vv = v0 + largo * i / n / 2, v0 + largo * (i + 1) / n / 2; uv += [(f0, v), (f1, v), (f1, vv), (f0, vv)]
        q = np.array(q); c = np.array([tuple(p) for p in co]); m = c[q[:NS]].mean(1) - (c[:NS].mean(0) + dd * largo / n / 2); s0 = np.cross(c[q[:NS, 1]] - c[q[:NS, 0]], c[q[:NS, 3]] - c[q[:NS, 0]]); uv = np.array(uv).reshape(-1, 4, 2); dentro = (m * s0).sum() < 0
        if dentro: q, uv = q[:, ::-1], uv[:, ::-1]
        self.sumar(c, to, q, uv.reshape(-1, 2), "madera")
        if max(g, h) >= 0.06 and max(g, h) > 2.2 * fino and largo > 0.5 and not self.sin_clavos:      # tablas: clavos de hierro cerca de las puntas, con el óxido chorreado
            cara, lado = (w, u) if g > h else (u, w); madera = self.trozos[-1][1]; col = np.array(to)
            for t in (0.09, largo - 0.09):
                for k in (-0.55, 0.55):
                    for sg in (-1, 1):
                        i = round(t / largo * n); fila = c[i * NS:(i + 1) * NS]; ob = a + d * t + lado * max(g, h) * (k + z.uniform(-0.08, 0.08)); v = [(V(q) - ob).length if (V(q) - ob).dot(cara) * sg > 0 else 9 for q in fila]; j = int(np.argmin(v)); o = V(fila[j]); self.clavo(o + cara * sg * 0.001, cara * sg)
                        r2 = c[:len(col)] - fila[j]; r2[:, 2] *= np.where(r2[:, 2] < 0, 0.28, 1); peso = np.exp(-(r2 ** 2).sum(1) / 0.0018)[:, None]; col[:, :3] = col[:, :3] * (1 - 0.8 * peso) + np.array([0.20, 0.075, 0.03]) * 0.8 * peso
            madera[:] = np.clip(col, 0, 1)
        cx, cy = (0.5 + z.uniform(-0.4, 0.4) * grosor, 0.5 + z.uniform(-0.4, 0.4) * grosor) if not lena else (0.5, 0.5); clara = V((0.74, 0.60, 0.44)) if lena else V(base) * 1.1 + V((0.09, 0.075, 0.06))
        for ini, sg in ((0, -1), (n * NS, 1)):
            C = c[ini:ini + NS]; H = NS // 2; q = np.array([[i, i + 1, NS - 2 - i, NS - 1 - i] for i in range(H - 1)]); T = [(*(clara * (0.75 if i % 8 in (0, 7) else 1)), 0) for i in range(NS)]; e = C[q]; nn = np.cross(e[:, 1] - e[:, 0], e[:, 3] - e[:, 0]).sum(0)
            if nn @ dd * sg < 0: q = q[:, ::-1]
            o = C.mean(0); P = np.stack([(C - o) @ np.array(u) / 0.5 + cx, (C - o) @ np.array(w) / 0.5 + cy], 1); self.sumar(C, T, q, P[q.ravel()], "testa")

    def red(self, pts, uv, color, foto, hacia):
        """Superficie de casas.py con la malla afinada. Las telas van aparte, en telas.py."""
        P = np.array([[tuple(q) for q in f] for f in pts], float)
        def cuantos(P): return max(1, min(9, round(np.linalg.norm(np.diff(P, axis=0), axis=-1).max() / 0.045)))
        P = afina(P, cuantos(P)); Q = P.transpose(1, 0, 2); KB = cuantos(Q); P = afina(Q, KB).transpose(1, 0, 2); U, T = [], []; tierra = foto == "barro"
        for i in range(P.shape[0]):
            for j in range(P.shape[1]):
                c = V(P[i, j]); col = tinta(color(c)) if foto == "cal" else color(c); U.append(tuple(uv(c))); k = 0.92 + 0.22 * ruido(c * 2.3)
                if tierra: z = 0.03 * ruido(c * 5) + 0.022 * abs(ruido(c * 13)); P[i, j, 2] += z; k = 0.95 + 7 * z       # terrones
                T.append((*[q * k for q in col], 0))
        self.rejilla(P, U, T, foto, hacia)

    def hebras(self, S, N, abajo, n, largo, ancho, alza, tono, verde, pesa=None, cuelga=0.0, desde=0.0):
        """Paja suelta sobre una superficie S (filas t, columnas x), con normales N y dirección cuesta `abajo`."""
        z = self.az; a, b = S.shape[:2]; t = z.random(n); t = np.sqrt(t) if pesa else t; t = desde + (1 - desde) * t; x = z.random(n) * (b - 1.001); y = t * (a - 1.001); i, j = y.astype(int), x.astype(int); fy, fx = (y - i)[:, None], (x - j)[:, None]
        toma = lambda A: (A[i, j] * (1 - fx) + A[i, j + 1] * fx) * (1 - fy) + (A[i + 1, j] * (1 - fx) + A[i + 1, j + 1] * fx) * fy
        o, nn, ab, tt = toma(S), toma(N), toma(abajo), toma(tono); lado = np.cross(nn, ab); lado /= np.linalg.norm(lado, axis=1)[:, None] + 1e-9; l = (z.uniform(0.6, 1.4, n) * largo)[:, None]; w = (z.uniform(0.6, 1.4, n) * ancho)[:, None]
        dd = ab + lado * z.normal(0, 0.13, n)[:, None]; dd /= np.linalg.norm(dd, axis=1)[:, None]; h = np.abs(z.normal(0, alza, n))[:, None] + 0.004; filas = []
        for e, sube in ((0.0, 0.0), (0.5, 0.75), (1.0, 1.0)): c = o + dd * l * e + nn * h * sube - np.array([0, 0, cuelga]) * e * e; q = w * (1 - 0.55 * e); filas += [c - lado * q, c + lado * q]
        co = np.stack(filas, 1).reshape(-1, 3); k = np.arange(n)[:, None] * 6; q = np.concatenate([k + [1, 0, 2, 3], k + [3, 2, 4, 5]], 1).reshape(-1, 4); br = z.uniform(0.72, 1.3, n)[:, None]; seco = z.uniform(0.75, 1.0, n)[:, None]
        T = np.concatenate([np.clip(tt[:, :3] * br * [0.97, 0.99, 1.12] * np.concatenate([np.ones((n, 2)), seco], 1), 0, 1), tt[:, 3:] * verde], 1); T = np.repeat(T, 6, 0); T[::6, :3] *= 0.6; T[1::6, :3] *= 0.6
        uo = z.random(n)[:, None]; vo = z.uniform(0.15, 0.7, n)[:, None]; r = np.array([[0, 0], [1, 0], [1, 1], [0, 1], [0, 1], [1, 1], [1, 2], [0, 2]]); r = r[[1, 0, 3, 2, 5, 4, 7, 6]]; uv = np.stack([uo + r[:, 0] * 0.004, vo + 0.2 - r[:, 1] * 0.05], 2)
        nh = nn + z.normal(0, 0.22, (n, 3)); nh /= np.linalg.norm(nh, axis=1)[:, None]      # la normal es la del techo, apenas movida: así la luz lo recorre entero
        self.sumar(co, T, q, uv.reshape(-1, 2), "paja", np.repeat(nh, 6, 0).astype(np.float32))

    def faldon(self, S, afuera, largo, area, musgo):
        """Una caída del techo: S[t, x] es la cara de arriba. Capas, hebras y alero."""
        a, b = S.shape[:2]; F = self.rnd.uniform(0, 50)
        def normal(S): dt, dx = np.gradient(S, axis=0), np.gradient(S, axis=1); n = np.cross(dt, dx); n *= np.sign((n * [0, 0, 1]).sum(-1, keepdims=True)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; return n, dt / (np.linalg.norm(dt, axis=-1, keepdims=True) + 1e-9)
        N, _ = normal(S); T = np.ones((a, b, 4), np.float32); capas = 5
        for i in range(a):
            for j in range(b):
                c = V(S[i, j]); t = i / (a - 1); q = t * capas + 0.35 * ruido(V((c.x * 1.7, c.y * 0.6 + F, 1))) + 0.12 * ruido(V((c.x * 7, F, c.y))); e = q % 1
                S[i, j] += N[i, j] * (0.042 * e + 0.03 * ruido(c * 1.6) + 0.012 * ruido(c * 6)); k = (0.94 + 0.3 * ruido(V((c.x * 0.8, c.y * 0.8, c.z + F)))) * (0.6 + 0.4 * suave(0, 0.2, e)) * (0.9 + 0.12 * e)
                v = suave(0.05, 0.5, ruido(V((c.x * 0.75 + 9, c.y * 0.75, F))) + 0.3 * ruido(c * 3)) * musgo; T[i, j] = (k, k * 0.97, k * 0.88, v)
        N, ab = normal(S); L = np.linalg.norm(np.diff(S, axis=1), axis=-1).cumsum(1); U = np.zeros((a, b, 2)); U[:, 1:, 0] = L / casas.PAJA; U[:, :, 0] += F - U[:, b // 2, 0][:, None]; U[..., 1] = 0.92 - np.linspace(0, 1, a)[:, None] * largo / casas.PAJA; base = T.copy(); base[..., :3] *= 0.72
        self.rejilla(S, U, base, "paja", (afuera[0], afuera[1], 1)); n = int(area * 950); self.hebras(S, N, ab, n, 0.34, 0.0042, 0.012, T, 0.9, pesa=self.punta)
        self.hebras(S, N, ab, n // 7, 0.22, 0.0035, 0.045, T, 0.5, pesa=self.punta)                                             # las que se despeinan
        # alero: corte grueso de paja, más hebras que cuelgan
        f = np.array(afuera, np.float32); borde = S[-1]; fondo = [borde + f * 0.0, borde + f * 0.015 - [0, 0, 0.08], borde - f * 0.02 - [0, 0, 0.17], borde - f * 0.1 - [0, 0, 0.27]]; E = np.stack(fondo).astype(np.float32)
        E[1:3] += (self.az.normal(0, 0.012, (2, b, 1)) * f).astype(np.float32); te = np.repeat(T[-1][None], 4, 0) * np.array([0.9, 0.62, 0.45, 0.3])[:, None, None]; ue = np.stack([np.repeat(U[-1, :, 0][None], 4, 0), np.arange(4)[:, None] * 0.03 + np.zeros((4, b))], -1); self.rejilla(E, ue, te, "paja", (*afuera[:2], -0.2))
        self.hebras(S, N, ab, int(np.linalg.norm(S[-1, -1] - S[-1, 0]) * 1500), 0.17, 0.0045, 0.012, T, 0.5, cuelga=0.05, desde=0.955)
        NE = np.broadcast_to(f, E.shape).copy(); AE = np.broadcast_to(np.array([0, 0, -1.0]) - f * 0.25, E.shape).copy(); self.hebras(E, NE, AE, int(np.linalg.norm(S[-1, -1] - S[-1, 0]) * 1300), 0.1, 0.004, 0.01, te * 1.5, 0.2)
    punta = sin_clavos = False                         # sin_clavos: tablas apiladas, todavía sin usar

    def terminar(self):
        d = self.d
        if d.co: self.trozos.append((np.array(d.co, np.float32), np.array(d.tono, np.float32), np.array(d.caras, np.int32), np.array(d.uvs, np.float32), 0, None))
        n = 0; F, C, T, U, I, NN = [], [], [], [], [], []
        for co, to, q, uv, m, nor in self.trozos: NN.append(np.zeros((len(co), 3), np.float32) if nor is None else nor); F.append(q + n); C.append(co); T.append(to); U.append(uv); I.append(np.full(len(q), m, np.int32)); n += len(co)
        F, C, T, U, I = (np.concatenate(x) for x in (F, C, T, U, I)); m = bpy.data.meshes.new(self.nombre); m.vertices.add(len(C)); m.loops.add(len(F) * 4); m.polygons.add(len(F)); m.vertices.foreach_set("co", C.ravel()); m.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); m.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 4)
        m.polygons.foreach_set("material_index", I); m.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); m.uv_layers.new(name="UV").data.foreach_set("uv", U.ravel()); c = m.color_attributes.new("Color", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", T.ravel()); m.update(calc_edges=True); nn = np.empty(len(C) * 3, np.float32); m.vertices.foreach_get("normal", nn); nn = nn.reshape(-1, 3); NN = np.concatenate(NN); hay = np.abs(NN).sum(1) > 0; nn[hay] = NN[hay]; m.normals_split_custom_set_from_vertices(nn.tolist()); m.color_attributes.active_color = m.color_attributes["Color"]
        o = bpy.data.objects.new(self.nombre, m); bpy.context.scene.collection.objects.link(o); return o

def pared(p, a, b, alto, foto="barro", base=0.0, tono=1.0, pico=0.0):
    r = p.rnd; a, b = V((*a, 0)), V((*b, 0)); d = b - a; largo = d.length; d.normalize(); fuera = V((d.y, -d.x, 0)); F = r.uniform(0, 50); tope = lambda s: alto + pico * (1 - abs(2 * s / largo - 1))
    if foto == "madera":                              # tablones uno por uno, con un fondo oscuro detrás
        s = 0
        while s < largo - 0.03:
            w = min(r.uniform(0.15, 0.23), largo - s); m = s + w / 2; z1 = min(tope(s + 0.01), tope(s + w - 0.01)) + (0.06 if pico else 0); q = a + d * m - fuera * r.uniform(0, 0.012)
            if z1 - base > 0.08: p.viga(q + V((0, 0, base + r.uniform(0, 0.02))), q + V((0, 0, z1)), w - 0.008 if abs(d.x) > 0.5 else 0.045, 0.045 if abs(d.x) > 0.5 else w - 0.008, tono=r.uniform(0.72, 1.1))
            s += w
        f = a - fuera * 0.06; g = b - fuera * 0.06; p.cara([(f.x, f.y, base), (g.x, g.y, base), (g.x, g.y, alto), (f.x, f.y, alto)], color=(0.05, 0.045, 0.04)); return
    H = alto + pico - base; ns, nz = round(largo / 0.035), round(H / 0.035); cal = 0.75 if foto == "cal" else r.uniform(0.1, 0.3) if p.encalada else -2
    def roto(s, z): c = V((s * 0.75 + F, z * 0.95, F)); return ruido(c) + 0.35 * ruido(c * 3) + 0.15 * ruido(c * 9) - 0.5 + 0.12 * suave(1.0, 0.3, z)
    P, U, T = [], [], []
    for i in range(nz + 1):
        fp, fu, ft = [], [], []
        for j in range(ns + 1):
            s = largo * j / ns; z = base + (tope(s) - base) * i / nz; c = V((s + F, z, F)); hueco = suave(0.0, 0.05, roto(s, z)); orilla = suave(-0.09, 0, roto(s, z)) * (1 - hueco); v = noise.voronoi(c * 2.4 + V((0.12 * ruido(c * 4), 0.12 * ruido(c * 5), 0)))[0]; grieta = max(0, 1 - (v[1] - v[0]) / 0.035) * suave(-0.15, 0.25, ruido(c * 0.8)) * (1 - hueco)
            capa = suave(-0.13, 0.13, cal + ruido(c * 1.1 + V((7, 0, 0))) + 0.45 * ruido(c * 3.7) + 0.2 * ruido(c * 11) - 0.45 * suave(0.9, 0.2, z)) * (1 - hueco)
            sale = 0.022 * ruido(c * 1.2) + 0.01 * ruido(c * 3.5) + 0.004 * ruido(c * 12) + 0.006 * capa + 0.008 * orilla - 0.075 * hueco - 0.012 * grieta; q = a + d * s + fuera * sale; fp.append((q.x, q.y, z)); fu.append((s / 2 + F, z / 2))
            chorro = suave(0.05, 0.5, ruido(V((s * 3, z * 0.25, F))) + 0.3 * ruido(V((s * 10, z * 0.6, F)))); k = tono * (0.6 + 0.4 * suave(0.15, 1.1, z)) * (1 - 0.28 * chorro) * (1 - 0.6 * grieta) * (1 - 0.72 * hueco) * (0.95 + 0.2 * ruido(c * 1.4)); ft.append((k, k * 0.96, k * (0.9 - 0.06 * (1 - capa)), capa))
        P.append(fp); U.append(fu); T.append(ft)
    p.rejilla(P, U, T, "barro", tuple(fuera))
    # entramado de varas: solo donde el barro se cayó
    def vara(pts, g):
        k = 6; co, to, q, uv = [], [], [], []; x0 = r.random()
        for i, c in enumerate(pts):
            e = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); w = e.cross(fuera).normalized()
            for j in range(k): t = 2 * math.pi * j / k; co.append(tuple(c + fuera * math.cos(t) * g + w * math.sin(t) * g)); l = 0.75 + 0.35 * math.cos(t); to.append((l, l * 0.9, l * 0.72, 0))
        for i in range(len(pts) - 1):
            for j in range(k): n = (j + 1) % k; q.append((i * k + j, i * k + n, (i + 1) * k + n, (i + 1) * k + j)); uv += [(x0, i * 0.03), (x0 + 0.01, i * 0.03), (x0 + 0.01, i * 0.03 + 0.03), (x0, i * 0.03 + 0.03)]
        p.sumar(co, to, q, uv, "paja")
    def tramos(puntos, g):
        t = []
        for s, z, c in puntos:
            if roto(s, z) > -0.03 and base < z < tope(s): t.append(c)
            else:
                if len(t) > 2: vara(t, g)
                t = []
        if len(t) > 2: vara(t, g)
    P0 = lambda s, z, e: a + d * s + fuera * (-0.045 + e) + V((0, 0, z)); paso = 0.26
    for i in range(1, int(largo / paso)): tramos([(i * paso, z, P0(i * paso, z, 0)) for z in np.arange(base, alto + pico, 0.05)], 0.02)
    for i in range(int(H / 0.042)): z = base + 0.042 * i; f = r.uniform(0, 0.02); tramos([(s, z, P0(s, z + 0.006 * ruido(V((s * 3, z * 9, 0))), 0.024 * math.cos(math.pi * s / paso + math.pi * (i % 2)) + 0.004)) for s in np.arange(0.02 + f, largo, 0.05)], 0.0115)

def dos_aguas(p, L, run, alero, cumbre, grueso=0.24, musgo=0.5):
    caida = cumbre - alero; largo = math.hypot(run, caida); a, b = 46, round(2 * L / 0.07); t = np.linspace(0, 1, a)[:, None]; x = np.linspace(-L, L, b)[None]; F = p.rnd.uniform(0, 50)
    for s in (-1, 1):
        S = np.stack([x + 0 * t, s * run * t + 0 * x, cumbre - caida * t - 0.1 * np.sin(np.pi * t) + grueso + 0 * x], -1).astype(np.float32)
        S[..., 0] *= 1 + 0.012 * np.array([[ruido(V((k * 5, j > 0, F))) for j in (-1, 1)] for k in t[:, 0]]).mean(1)[:, None]; p.faldon(S, (0, s, 0), largo, 2 * L * largo, musgo)
        c = np.stack([S[:, b // 2] * 0 + S[:, e] for e in (0, -1)], 1); tc = lambda k: [(k, k * 0.93, k * 0.78, 0)] * (2 * a)
        bajo = c - np.array([0, s * 0.02, grueso + 0.05], np.float32); p.rejilla(bajo, np.zeros((a, 2, 2)) + 0.4, tc(0.22), "paja", (0, 0, -1))
        for e, k in ((-1, 0), (1, 1)):                # canto del hastial: tajo de paja y puntas sueltas
            G = np.stack([c[:, k] + np.array([e * 0.02 * math.sin(math.pi * q), 0, 0]) * 1 + (bajo[:, k] - c[:, k]) * q for q in (0, 0.33, 0.66, 1)], 1).astype(np.float32); T = np.ones((a, 4, 4), np.float32) * np.array([[0.75, 0.55, 0.42, 0.3]]).T[None] * np.array([1, 0.95, 0.82, 0]); u = np.stack([np.linspace(0, 0.8, a)[:, None] + np.zeros((a, 4)), np.arange(4)[None] * 0.03 + np.zeros((a, 4)) + 0.3], -1)
            p.rejilla(G, u, T, "paja", (e, 0, 0)); N = np.broadcast_to(np.array([e, 0, 0.0]), G.shape).copy(); A = np.gradient(G, axis=0); A /= np.linalg.norm(A, axis=-1, keepdims=True); p.hebras(G, N, A, int(largo * 1300), 0.15, 0.004, 0.02, T * 1.5, 0)
    # cumbrera: rollo de paja con hebras que la cruzan
    LC = L + 0.05; n = round(2 * LC / 0.06); ang = np.radians(np.linspace(-35, 215, 25)); xs = np.linspace(-LC, LC, n); R = np.zeros((25, n, 3), np.float32); T = np.ones((25, n, 4), np.float32)
    for j, x0 in enumerate(xs):
        ata = min(abs(x0 - (-L * 0.82 + L * 1.64 * k / 4)) for k in range(5)); f = 1 - 0.1 * math.exp(-(ata / 0.07) ** 2)
        for i, q in enumerate(ang): m = f * (1 + 0.09 * ruido(V((x0 * 2, q * 1.5, F))) + 0.05 * ruido(V((x0 * 9, q * 1.2, F)))); R[i, j] = (x0, 0.33 * math.cos(q) * m, cumbre + grueso - 0.05 + 0.25 * math.sin(q) * m); k = 0.85 + 0.35 * ruido(V((x0 * 9, q, F))) - 0.25 * math.exp(-(ata / 0.05) ** 2); T[i, j] = (k, k * 0.96, k * 0.84, 0.8 * suave(0.1, 0.5, ruido(V((x0, q, F + 3)))) * musgo)
    u = np.stack([xs[None] / casas.PAJA + np.zeros((25, n)), 0.35 + np.linspace(0, 0.25, 25)[:, None] + np.zeros((25, n))], -1); p.rejilla(R, u, T * [0.75, 0.75, 0.75, 1], "paja", (0, 0, 1))
    for e, j in ((-1, 0), (1, n - 1)): 
            centro = np.array([xs[j] + e * 0.03, 0, cumbre + grueso]); q = np.array([1.0, 0.75, 0.5, 0.25, 0.04])[:, None, None]; D = (R[None, :, j] * q + centro * (1 - q)).astype(np.float32); tc = np.ones((5, 25, 4), np.float32) * [0.5, 0.45, 0.36, 0]
            p.rejilla(D, np.stack([D[..., 1], D[..., 2]], -1) / casas.PAJA + 0.4, tc, "paja", (e, 0, 0)); m = 2600; k = p.az.random((m, 1)) ** 0.5; g = p.az.integers(0, 25, m); o = R[g, j] * k + centro * (1 - k); o[:, 2] -= p.az.random(m) * 0.03       # las puntas cortadas de la paja
            for w in range(0, m, 2): l = V((0, *p.az.normal(0, 1, 2))).normalized() * 0.006; a0 = V(o[w]) - V((e * 0.05, 0, 0)); b0 = V(o[w]) + V((e * p.az.uniform(0.01, 0.05), *p.az.normal(0, 0.012, 2))); z = p.az.uniform(0.6, 1); pts = [tuple(v) for v in (a0 - l, a0 + l, b0 + l, b0 - l)]; p.sumar(pts + pts, [(z * 0.35,) * 3 + (0,)] * 2 + [(z, z * 0.95, z * 0.85, 0)] * 2 + [(z * 0.35,) * 3 + (0,)] * 2 + [(z, z * 0.95, z * 0.85, 0)] * 2, [[0, 1, 2, 3], [7, 6, 5, 4]], [(0.3, 0.3), (0.304, 0.3), (0.304, 0.33), (0.3, 0.33)] * 2, "paja")
    N = R - np.array([0, 0, cumbre + grueso - 0.05]); N[..., 0] = 0; N /= np.linalg.norm(N, axis=-1, keepdims=True); A = np.gradient(R, axis=0); A /= np.linalg.norm(A, axis=-1, keepdims=True)
    p.hebras(R[12:], N[12:], A[12:], int(L * 2600), 0.2, 0.004, 0.01, T[12:], 0.6); p.hebras(R[12::-1], N[12::-1], -A[12::-1], int(L * 2600), 0.2, 0.004, 0.01, T[12::-1], 0.6)
    for k in range(5):
        x = -L * 0.82 + L * 1.64 * k / 4
        for s in (-1, 1): p.viga((x - 0.06 * s, -s * 0.2, cumbre + grueso + 0.4), (x + 0.1 * s, s * 0.6, cumbre + grueso - 0.3), 0.055, tono=1.1)

def en_punta(p, run, alero, cumbre, grueso=0.24):
    caida = cumbre - alero; largo = math.hypot(run, caida); a, b = 52, 62; t = np.linspace(0, 1, a)[:, None]; c = np.linspace(-1, 1, b)[None]; p.punta = True
    for k in range(4):
        q = math.pi / 2 * k; x, y = (0.06 + (run - 0.06) * t) * c, -(0.06 + (run - 0.06) * t) * (1 - 0.05 * np.abs(c) ** 6); z = cumbre - caida * t - 0.14 * np.sin(np.pi * t) + grueso - 0.05 * np.abs(c) ** 8 * t
        S = np.stack([x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q), z], -1).astype(np.float32); p.faldon(S, (math.sin(q), -math.cos(q), 0), largo, run * largo, 0.75)
    p.punta = False; e = run - 0.1; p.cara([(-e, -e, alero - 0.03), (-e, e, alero - 0.03), (e, e, alero - 0.03), (e, -e, alero - 0.03)], color=(0.1, 0.08, 0.06))
    p.viga((0, 0, cumbre), (0.03, 0.02, cumbre + grueso + 0.55), 0.11)
    for g in (0.4, 2.0, 3.6, 5.2): p.viga((0, 0, cumbre + grueso + 0.2), (0.5 * math.cos(g), 0.5 * math.sin(g), cumbre - 0.18), 0.05, tono=1.1)

def zocalo(p, X, Y, alto=0.5, filas=1, saltar=()):
    """Como el de casas.py, pero la piedra que llega a la puerta se corta ahí, y la fila de arriba apoya en la de abajo."""
    r = p.rnd
    for lado, (mx, my) in enumerate(((X, Y), (Y, X), (X, Y), (Y, X))):
        g = math.pi / 2 * lado; R = Matrix.Rotation(g, 3, "Z"); tapa = lambda s: any(a - 0.08 < q.x < b + 0.08 and abs(q.y - y) < 0.5 for q in [R @ V((s, -my, 0))] for a, b, y in saltar)
        for f in range(filas):
            u = -mx - (0.1 if (lado + f) % 2 else -0.28)
            while u < mx - 0.2:
                l = min(r.uniform(0.6, 1.15), mx + 0.1 - u); libres = [s for s in np.arange(u, u + l + 0.001, 0.02) if not tapa(s)]; u += l
                if not libres or libres[-1] - libres[0] < 0.22: continue
                a, b = libres[0], libres[-1]; h = alto * (r.uniform(1.04, 1.14) if filas > 1 and f == 0 else r.uniform(0.85, 1.12))
                p.bloque(R @ V(((a + b) / 2, -my - 0.02 + r.uniform(-0.03, 0.03), alto * f + h / 2 - 0.03)), (b - a - 0.02, 0.36, h), giro=(0, 0, g + r.uniform(-0.03, 0.03)), foto="musgo" if r.random() < 0.14 else "piedra", tono=r.uniform(0.6, 0.92), ocultas={(2, -1), (1, 1)})

def barril(p, x, y, r=0.3, h=0.8):
    n = 13; R = lambda t: r * (0.82 + 0.18 * math.sin(math.pi * t))
    for i in range(n):                                # duelas
        g0, g1 = 2 * math.pi * (i + 0.02) / n, 2 * math.pi * (i + 0.98) / n; k = p.rnd.uniform(0.8, 1.15); tinte = V(p.rm.choice(MADERAS[:4])).lerp(V((0.5, 0.35, 0.24)), 0.6); u0 = (p.rnd.choice(casas.JUNTAS) + 6) / 480; sal = p.rnd.uniform(-0.004, 0.004); v0 = p.rnd.random(); P, U, T = [], [], []
        for a in range(15):
            t = a / 14
            P.append([(x + (R(t) + sal - (0.008 if j in (0, 5) else 0)) * math.cos(g0 + (g1 - g0) * j / 5), y + (R(t) + sal - (0.008 if j in (0, 5) else 0)) * math.sin(g0 + (g1 - g0) * j / 5), h * t + 0.01) for j in range(6)]); U.append([(u0 + 0.058 * j, v0 + h * t / 2) for j in range(6)])
            T.append([tuple(tinte * k * (0.6 + 0.4 * suave(0, 0.3, t)) * (0.55 if j in (0, 5) else 1)) + (0.5 * suave(0.35, 0, t + 0.3 * ruido(V((i, t * 3, x)))),) for j in range(6)])
        m = (g0 + g1) / 2; p.rejilla(P, U, T, "madera", (math.cos(m), math.sin(m), 0))
    for t in (0.1, 0.3, 0.7, 0.9):                    # aros de hierro
        for i in range(8): g = [math.pi / 4 * (i + j / 4) for j in range(5)]; p.rejilla([[(x + (R(t) + e) * math.cos(q), y + (R(t) + e) * math.sin(q), h * t + z) for q in g] for e, z in ((0, -0.022), (0.011, -0.02), (0.011, 0.02), (0, 0.022))], np.zeros((4, 5, 2)) + 0.3, [(0.85, 0.76, 0.68, 0)] * 20, "hierro", (math.cos(g[2]), math.sin(g[2]), 0))
    q = R(1) * 0.93
    for i in range(5): s = -q + 2 * q * (i + 0.5) / 5; l = math.sqrt(max(0.01, q * q - s * s)); p.viga((x - l, y + s, h - 0.03), (x + l, y + s, h - 0.03), 2 * q / 5 - 0.006, 0.03, tono=0.95)

def hacer_detallada(n):
    """Corre casas.hacer con las piezas cambiadas por las detalladas y devuelve el objeto."""
    import telas; guarda = {}
    class C(CasaDetallada):
        encalada = n != 2
        def objeto(self): guarda["p"] = self; return None
    casas.Casa, casas.pared, casas.dos_aguas, casas.en_punta, casas.barril, casas.zocalo, casas.toldo = C, pared, dos_aguas, en_punta, barril, zocalo, telas.toldo; casas.exportar_liviano = casas.persona = casas.vista = lambda *a, **k: None; casas.hacer(n); p = guarda["p"]; p.marco = None; r = p.rnd
    X, Y, cx = ((2.15, 1.6, 0), (1.5, 1.9, -0.45), (1.7, 1.7, 0))[n - 1]
    for _ in range(120):                              # hierba y piedritas al pie
        l = r.randrange(4); s = r.uniform(-1, 1); v = V((s * X, -Y - 0.2 - abs(r.gauss(0, 0.12)), 0)) if l == 0 else V((s * X, Y + 0.2 + abs(r.gauss(0, 0.12)), 0)) if l == 1 else V(((X + 0.2 + abs(r.gauss(0, 0.12))) * (1 if l == 2 else -1), s * Y, 0))
        v.x += cx
        if l == 0 and abs(v.x - (-0.7, -0.45, 0.35)[n - 1]) < 0.75: continue
        if r.random() < 0.8: p.d.hierba(v, r.randrange(8, 22), r.uniform(0.1, 0.34))
        else: t = r.uniform(0.04, 0.13); p.d.piedra(v + V((0, 0, t * 0.2)), (t * 1.4, t, t * 0.8), (0, 0, r.uniform(0, 6)), TODAS, (), (0.9, 0.88, 0.84), 5, 0)
    return p.terminar()

def entregar(o, nombre, modo, lejos, cerca, suelo=0.0, sombra=0.7):
    """Pone los materiales, calcula la sombra, saca las vistas y exporta. lejos y cerca: (cámara, adónde mira, lente)."""
    obs = o if isinstance(o, list) else [o]           # el arco trae dos objetos: marco y puerta
    for o in obs:
        for q in MATS: o.data.materials.append(material(q))
        sombrear(o, sombra, 24 if modo == "exportar" else 8); print("LISTO", nombre, o.name, len(o.data.polygons) * 2, "triángulos", [round(x, 2) for x in o.dimensions], flush=True)
    for cual, (camara, mira, lente), ancho, alto in (("cerca", cerca, 800, 560), ("vista", lejos, 640, 640)):
        if modo not in (cual, "exportar"): continue
        for q in [q for q in bpy.data.objects if q not in obs]: bpy.data.objects.remove(q)      # `vista` pone sol, suelo y cámara cada vez
        if cual == "vista": persona(-2.9, -3.2)
        vista(nombre + ("-cerca" if cual == "cerca" else ""), camara, mira, lente=lente, ancho=ancho, alto=alto, muestras=12, suelo=suelo)
    if modo == "exportar":
        for o in obs:
            for i, q in enumerate(MATS): o.data.materials[i] = material(q, True)
        os.makedirs(os.path.join(RAIZ, "modelos", "unreal"), exist_ok=True); ruta = os.path.join(RAIZ, "modelos", "unreal", nombre + ".gltf"); bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in obs]
        bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLTF_SEPARATE", use_selection=True, export_apply=True, export_keep_originals=True, export_vertex_color="ACTIVE"); print("LISTO", nombre, os.path.getsize(ruta[:-5] + ".bin") // 1024, "KB")

if __name__ == "__main__":
    modo, n = sys.argv[-2], int(sys.argv[-1]); entregar(hacer_detallada(n), f"casa-detallada-{n}", modo, ((9.2, -9.8, 7.4), (0, 0, 1.75), 50), ((3.4, -5.6, 1.75), (0.35, 0, 1.6), 34))
