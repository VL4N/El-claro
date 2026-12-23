"""Telas de la versión detallada: la caída la calcula la física de Blender y el tejido es la textura `lino`.

Lo usan casas_detalladas.py y edificios_detallados.py. Los colores imitan tintes de planta: rubia (rojo), índigo (azul), gualda y nogal.
"""
from casas_detalladas import *

def tenido(color):
    """Color de tinte vegetal: lo que se ve en pantalla, menos saturado y más oscuro."""
    c = np.array(tinta(color)); g = c @ [0.3, 0.55, 0.15]; return (c * 0.8 + g * 0.2) * (0.92 if g > 0.5 else 0.85) + 0.012

def malla(punto, paso=0.045):
    """Puntos de un paño punto(a, b) cada `paso` metros."""
    la, lb = (sum((punto(*q[i + 1]) - punto(*q[i])).length for i in range(12)) for q in ([(i / 12, 0.5) for i in range(13)], [(0.5, i / 12) for i in range(13)])); a, b = max(6, round(la / paso)), max(6, round(lb / paso))
    return np.array([[tuple(punto(i / a, j / b)) for j in range(b + 1)] for i in range(a + 1)])

def caida(P, fija, holgura=0.0, viento=None, cuadros=45, mesa=None, sem=1, tubo=False, rigidez=0.6):
    """Deja caer el paño P. fija(i, j): puntos atados. viento: (dirección, fuerza). mesa: caja (centro, tamaño) sobre la que cae. Devuelve los puntos finales."""
    a, b = P.shape[:2]; az = np.random.default_rng(sem); Q = P + az.normal(0, 0.003, P.shape); bb = b - 1 if tubo else b; ats = [i * bb + j for i in range(a) for j in range(bb) if fija(i, j)]
    Q = Q[:, :bb].reshape(-1, 3); Q[ats] = P[:, :bb].reshape(-1, 3)[ats]; m = bpy.data.meshes.new("tela"); m.from_pydata(Q.tolist(), [], [(i * bb + j, i * bb + (j + 1) % bb, (i + 1) * bb + (j + 1) % bb, (i + 1) * bb + j) for i in range(a - 1) for j in range(b - 1)])
    e = bpy.context.scene; o = bpy.data.objects.new("tela", m); e.collection.objects.link(o); extra = [o]; g = o.vertex_groups.new(name="fija"); g.add(ats or [0], 1.0 if ats else 0.0, "REPLACE")
    s = o.modifiers.new("tela", "CLOTH"); c = s.settings; c.quality = 7; c.mass = 0.25; c.air_damping = 1.5; c.tension_stiffness = c.compression_stiffness = 20; c.shear_stiffness = 8; c.bending_stiffness = rigidez; c.shrink_min = -holgura; s.point_cache.frame_start, s.point_cache.frame_end = 1, cuadros
    if ats: c.vertex_group_mass = "fija"
    if mesa:
        bpy.ops.mesh.primitive_cube_add(size=1, location=mesa[0]); k = bpy.context.object; k.scale = mesa[1]; k.modifiers.new("choca", "COLLISION"); k.collision.thickness_outer = 0.012; k.collision.cloth_friction = 25; extra.append(k); s.collision_settings.distance_min = 0.008; s.collision_settings.collision_quality = 4
    if viento:
        bpy.ops.object.effector_add(type="WIND", location=(0, 0, 0)); k = bpy.context.object; k.rotation_mode = "QUATERNION"; k.rotation_quaternion = V((0, 0, 1)).rotation_difference(V(viento[0])); k.field.strength = viento[1]; k.field.noise = viento[1] * 0.5; k.field.seed = sem; extra.append(k)
    for f in range(1, cuadros + 1): e.frame_set(f)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); R = np.empty(len(ev.data.vertices) * 3); ev.data.vertices.foreach_get("co", R); R = R.reshape(a, bb, 3)
    for k in extra: bpy.data.objects.remove(k)
    e.frame_set(1); return np.concatenate([R, R[:, :1]], 1) if tubo else R

def pano(p, P, color, libre=(), roto=0.0, grueso=0.0016, fino=2, sem=1, orden=0):
    """Paño de dos caras hecho con la malla P. color: uno solo o función(a, b). libre: bordes sin dobladillo ("a0", "a1", "b0", "b1"), con hilos sueltos y, según `roto`, mordidos."""
    P = afina(afina(P, fino).transpose(1, 0, 2), fino).transpose(1, 0, 2); A, B = P.shape[:2]; az = np.random.default_rng(sem); F = az.uniform(0, 90)
    da, db = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(da, db); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; sa = np.concatenate([np.zeros((1, B)), np.linalg.norm(np.diff(P, axis=0), axis=2).cumsum(0)]); sb = np.concatenate([np.zeros((A, 1)), np.linalg.norm(np.diff(P, axis=1), axis=2).cumsum(1)], 1)
    lej = {"a0": sa, "a1": sa[-1:] - sa, "b0": sb, "b1": sb[:, -1:] - sb}; T = np.zeros((A, B, 4), np.float32); alza = np.zeros((A, B)); vive = np.ones((A, B), bool); U = np.stack([sb / 0.3 + F, sa / 0.3 + F], 2)
    orilla = np.min([lej[q] for q in lej if q not in libre] or [np.full((A, B), 9.0)], 0); suelta = np.min([lej[q] for q in libre] or [np.full((A, B), 9.0)], 0)
    for i in range(A):
        for j in range(B):
            c = V(P[i, j]); q = color(i / (A - 1), j / (B - 1)) if callable(color) else color; k = 0.92 + 0.2 * ruido(c * 1.6 + V((F, 0, 0))) + 0.1 * ruido(c * 7); sol = suave(-0.2, 0.6, ruido(c * 0.9 + V((0, F, 0)))) * 0.16; mugre = suave(0.1, 0.6, ruido(c * 2.4 + V((0, 0, F)))) * 0.28 + 0.35 * suave(0.12, 0, suelta[i, j]) * (0.5 + ruido(c * 5))
            if orilla[i, j] < 0.028: alza[i, j] = 0.0022; k *= 0.93                                          # dobladillo
            elif orilla[i, j] < 0.04: k *= 0.7
            q = np.array(q) * k; q = q * (1 - sol) + (q.mean() * 0.6 + 0.16) * sol; q = q * (1 - max(0, mugre)) + np.array([0.12, 0.085, 0.05]) * max(0, mugre); T[i, j, :3] = q
            if roto and suelta[i, j] < roto * max(0, 0.25 + 1.5 * ruido(V((c.x * 7 + F, c.y * 7, c.z * 7))) + 0.5 * ruido(V((c.x * 25, c.y * 25, c.z * 25 + F)))): vive[i, j] = False
    ok = vive[:-1, :-1] & vive[1:, :-1] & vive[1:, 1:] & vive[:-1, 1:]
    if roto:                                          # los jirones que quedaron sueltos se quitan: solo vale lo unido al resto
        une = np.zeros_like(ok); une[np.unravel_index(np.argmax(np.where(ok, suelta[:-1, :-1], -1)), ok.shape)] = True
        while True:
            s = une.copy(); s[1:] |= une[:-1]; s[:-1] |= une[1:]; s[:, 1:] |= une[:, :-1]; s[:, :-1] |= une[:, 1:]; s &= ok
            if (s == une).all(): break
            une = s
        if (ok & ~une).any(): print("LISTO jirones quitados:", int((ok & ~une).sum()))
        ok = une; vive[:] = False
        for x, y in ((0, 0), (1, 0), (0, 1), (1, 1)): vive[x:A - 1 + x, y:B - 1 + y] |= ok
    ok = ok.ravel(); I, J = np.meshgrid(np.arange(A - 1), np.arange(B - 1), indexing="ij"); k = (I * B + J).ravel()[ok]; q = np.stack([k, k + B, k + B + 1, k + 1], 1); u = U.reshape(-1, 2)
    for lado in (1, -1):
        C = P + N * ((grueso + alza) * lado + orden)[..., None]; t = T.copy(); t[..., :3] *= 1 if lado > 0 else 0.82; h = q if lado > 0 else q[:, ::-1]; p.sumar(C, t, h, u[h.ravel()], "lino")
    # hilos sueltos: salen de donde se acaba la tela
    hilos = []
    for q, eje, sg in (("a0", 0, -1), ("a1", 0, 1), ("b0", 1, -1), ("b1", 1, 1)):
        if q not in libre: continue
        L = P if eje == 0 else P.transpose(1, 0, 2); W = vive if eje == 0 else vive.T; TT = T if eje == 0 else T.transpose(1, 0, 2)
        if sg < 0: L, W, TT = L[::-1], W[::-1], TT[::-1]
        for j in range(L.shape[1] - 1):
            f = np.nonzero(W[:, j] & W[:, j + 1])[0]
            if not len(f) or f[-1] < 1: continue
            i = f[-1]; d = L[i] - L[i - 1]; o = L[i, j]; ln = L[i, j + 1] - o; m = max(1, int(np.linalg.norm(ln) / 0.0035)); dj = d[j] / (np.linalg.norm(d[j]) + 1e-9); lj = ln / (np.linalg.norm(ln) + 1e-9)
            for e in (np.arange(m) + az.random(m)) / m: hilos.append((o + ln * e, dj + lj * az.normal(0, 0.35), lj, az.uniform(0.008, 0.03) * (2.2 if az.random() < 0.06 else 1), TT[i, j]))
    if hilos:
        o, d, l, g, t = (np.array(x) for x in zip(*hilos)); n = len(o); o = o - d * 0.004; filas = []
        for e in (0, 0.5, 1): c = o + d * g[:, None] * e - np.array([0, 0, 0.5]) * (g * e * e)[:, None]; filas += [c - l * 0.0007, c + l * 0.0007]
        co = np.stack(filas, 1).reshape(-1, 3); k = np.arange(n)[:, None] * 6; q = np.concatenate([k + [0, 1, 3, 2], k + [2, 3, 5, 4]], 1).reshape(-1, 4); q = np.concatenate([q, q[:, ::-1]]); p.sumar(co, np.repeat(t, 6, 0), q, np.tile([[0.1, 0.1], [0.105, 0.1], [0.105, 0.15], [0.1, 0.15]], (len(q), 1)), "lino")
    return P

def amarres(p, puntos, eje, r=0.05):
    """Vueltas de soga que atan la tela a un palo de dirección eje."""
    u = V(eje).normalized(); a = u.orthogonal().normalized(); b = u.cross(a)
    for c in puntos:
        c = V(c); P, U, T = [], [], []
        for i in range(61):
            g = 2 * math.pi * 3 * i / 60; o = a * math.cos(g) + b * math.sin(g); m = c + o * r + u * (0.011 * (i / 20 - 1.5))
            for j in range(7): h = 2 * math.pi * j / 6; P.append(tuple(m + (o * math.cos(h) + u * math.sin(h)) * 0.0055)); U.append((j / 60, i / 20)); k = 0.75 + 0.25 * math.sin(i * 1.7 + j); T.append((0.50 * k, 0.38 * k, 0.22 * k, 0))
        P = np.array(P).reshape(61, 7, 3); k = P[:, :-1].mean(1); p.rejilla(P, U, T, "lino", lambda m: m - V(k[np.argmin(((k - np.array(m)) ** 2).sum(1))]))

def lona(p, punto, color, atados="b", sem=1):
    """Toldo atado por dos lados opuestos, que hace panza entre los amarres."""
    P = malla(punto); a, b = P.shape[:2]; n = b if atados == "a" else a; paso = max(2, round((n - 1) / 6)); nudo = lambda i, j: (i in (0, a - 1) and (j % paso == 0 or j == b - 1)) if atados == "a" else (j in (0, b - 1) and (i % paso == 0 or i == a - 1))
    Q = caida(P, nudo, 0.03, cuadros=50, sem=sem); p.telas[id(punto)] = (punto, Q); pano(p, Q, color, (), 0, sem=sem); return P, nudo

def toldo(p, tela, raya):
    punto = lambda a, b: tela(a * 5, b * 4); y0, y1 = punto(1, 0).y, punto(1, 1).y; R, C = tenido((0.62, 0.2, 0.12)), tenido((0.9, 0.84, 0.72))
    P, nudo = lona(p, punto, lambda a, b: R if round(b * 4) % 2 else C, "a", 3); amarres(p, [P[-1, j] + [-0.12, 0, -0.08] for j in range(P.shape[1]) if nudo(P.shape[0] - 1, j)], (0, 1, 0), 0.068)

def tela(p, punto, nx, ny, color, sube=0.012):
    c = tenido(color)
    if color[0] > 0.98: P, nudo = lona(p, punto, tenido((0.93, 0.89, 0.78)), "b", 4); return
    if color == (0.66, 0.3, 0.24):                    # manta de lana, con franjas en las puntas
        c = tenido((0.50, 0.20, 0.13)); F = tenido((0.80, 0.70, 0.50)); az = p.rm; P = malla(lambda a, b: V(((a - 0.5) * 1.24 + 0.03 * b, -0.97 + 1.12 * b, 0.60 + 0.02 * math.sin(a * 17 + b * 5))), 0.035); Q = caida(P, lambda i, j: False, 0, None, 38, ((0, 0, 0.44), (0.80, 2.02, 0.12)), az.randrange(99), rigidez=1.2)
        pano(p, Q, lambda a, b: F if 0.07 < b < 0.10 or 0.12 < b < 0.135 or 0.87 < b < 0.90 or 0.845 < b < 0.86 else c, ("b0", "b1"), 0, 0.004, sem=az.randrange(99)); return
    P = malla(punto, 0.05); P[..., 2] = 0.50; a = P.shape[0]; pano(p, caida(P, lambda i, j: i in (0, a - 1), 0.02, cuadros=30), tenido((0.88, 0.83, 0.72)), (), 0, sem=6)      # lona de la camilla

def corazon(p, punto, ca, cb, ra, rb, color, sale, hacia):
    """Aplique cosido: sigue la tela ya caída."""
    Q = p.telas[id(punto)][1]; A, B = Q.shape[:2]; da, db = np.gradient(Q, axis=0), np.gradient(Q, axis=1); N = np.cross(da, db); N /= np.linalg.norm(N, axis=2, keepdims=True); sg = np.sign(N.mean((0, 1)) @ np.array(hacia, float))
    def lee(M, a, b): x, y = max(0, min(A - 1.001, a * (A - 1))), max(0, min(B - 1.001, b * (B - 1))); i, j = int(x), int(y); f, g = x - i, y - j; return (M[i, j] * (1 - g) + M[i, j + 1] * g) * (1 - f) + (M[i + 1, j] * (1 - g) + M[i + 1, j + 1] * g) * f
    n = 44; filas = []
    for k in range(-n, n + 1):
        u = math.copysign(1 - math.cos(abs(k) / n * math.pi / 2), k); a = abs(u); y0, y1 = 0.35 + 0.55 * math.sqrt(max(0, 1 - (2 * a - 1) ** 2)), 0.35 - 1.3 * (1 - a) ** 0.8
        filas.append([lee(Q, ca + ra * u, cb - rb * (y0 * (1 - q / 24) + y1 * q / 24)) + sg * 0.005 * lee(N, ca + ra * u, cb - rb * (y0 * (1 - q / 24) + y1 * q / 24)) for q in range(25)])
    pano(p, np.array(filas), tenido((0.60, 0.10, 0.07)) if color[1] < 0.5 else tenido((0.88, 0.83, 0.72)), (), 0, 0.001, 1, 8)

def pendon(p, punto, color):
    P = malla(punto, 0.03); P[..., 1] = -2.6 + 0.012 * np.sin(np.linspace(0, 19, P.shape[0]))[:, None]; a = P.shape[0]; paso = max(2, (a - 1) // 5); nudo = lambda i, j: j == 0 and (i % paso == 0 or i == a - 1)
    Q = caida(P, nudo, 0.03, ((0.5, 1, 0), 25), 55, sem=5); p.telas[id(punto)] = (punto, Q); pano(p, Q, tenido((0.60, 0.10, 0.07)), ("b1",), 0.05, sem=5); amarres(p, [P[i, 0] + [0, 0, 0.03] for i in range(a) if nudo(i, 0)], (1, 0, 0), 0.034)

def bandera(p, x, y, z0, z1, color, largo=1.3):
    """Bandera atada al asta, con viento flojo: cuelga y se dobla."""
    p.viga((x, y, z0), (x, y, z1), 0.07); P = malla(lambda a, b: V((x + 0.055 + largo * a, y + 0.02 * math.sin(a * 9), z1 - 0.1 - 0.85 * b * (1 - 0.35 * a) - 0.15 * a)), 0.035); b = P.shape[1]; paso = max(2, (b - 1) // 4); nudo = lambda i, j: i == 0 and (j % paso == 0 or j == b - 1)
    Q = caida(P, nudo, 0.0, ((1, -0.35, 0.12), VIENTO), 70, sem=int(largo * 10)); franja = tenido((0.86, 0.76, 0.52)); c = tenido(color); pano(p, Q, lambda a, b: franja if 0.44 < b < 0.56 else c, ("a1",), 0.16, sem=int(largo * 10)); amarres(p, [P[0, j] - [0.055, 0, 0] for j in range(b) if nudo(0, j)], (0, 0, 1), 0.043)
VIENTO = 3000

def ropa(p):
    """Túnica vieja del espantapájaros: un saco colgado del palo, con mangas anchas y ruedo roto."""
    c = tenido((0.52, 0.27, 0.17)); n = 60; filas = []
    for i in range(27):
        t = i / 26; r = []
        for j in range(n + 1): g = 2 * math.pi * j / n; pliegue = 1 + 0.16 * t * math.sin(g * 9 + 1) + 0.06 * t * math.sin(g * 5); r.append(((0.25 + 0.10 * t) * math.cos(g) * pliegue, (0.055 + 0.17 * t) * math.sin(g) * pliegue, 1.47 + 0.02 * math.cos(g) - 0.86 * t))
        filas.append(r)
    pano(p, caida(np.array(filas), lambda i, j: i == 0, 0.02, ((0.6, -1, 0), 40), 50, tubo=True, sem=9), c, ("a1",), 0.13, fino=4, sem=9)
    for s in (-1, 1):
        filas = [[(s * (0.2 + 0.5 * i / 14), (0.06 + 0.05 * i / 14) * math.sin(2 * math.pi * j / 30), 1.40 + (0.055 + 0.03 * i / 14) * math.cos(2 * math.pi * j / 30) - 0.02 * i / 14) for j in range(31)] for i in range(15)]
        pano(p, caida(np.array(filas), lambda i, j: i == 0 or j in (0, 1, 29), 0.02, None, 40, tubo=True, sem=11 + s), c, ("a1",), 0.05, fino=3, sem=11 + s); az = p.az
        for _ in range(46): a = V((s * 0.62, az.normal(0, 0.03), 1.42 + az.normal(0, 0.025))); b = a + V((s * az.uniform(0.1, 0.26), az.normal(0, 0.05), az.normal(-0.04, 0.05))); l = V((0, 0.0022, 0.0012)); p.sumar([a - l, a + l, b + l * 0.4, b - l * 0.4], [(0.85, 0.75, 0.5, 0)] * 4, [[0, 1, 2, 3], [3, 2, 1, 0]], [(0.3, 0.3), (0.31, 0.3), (0.31, 0.35), (0.3, 0.35)] * 2, "paja")
    amarres(p, [(0, 0, 1.52)], (0, 0, 1), 0.056)
