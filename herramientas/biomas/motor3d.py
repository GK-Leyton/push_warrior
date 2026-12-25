"""Motor de biomas: geometria por distancias (SDF), luz horneada por capas y bucle perfecto.

La geometria se calcula una sola vez. Cada luz queda en su propia imagen y en cada
cuadro solo se suman con su intensidad del momento: asi todo late sin recalcular nada.
"""
import colorsys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

F = np.float32
TAU = 2 * np.pi


def v(*a): return np.array(a, F)
def norma(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6)
def mezcla(a, b, t): return a + (b - a) * t
def tramo(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
VARIANTE = ''            # '', 'angel' o 'evil'


def lineal(*c):
    """Color de pantalla a lineal. Las versiones angelical y malvada cambian aqui TODOS los colores de la escena."""
    c = np.array(c, float) / 255
    if VARIANTE:
        h, l, s = colorsys.rgb_to_hls(*c); oro = .05 < h < .18 and s > .4; vivo = s > .8 and l > .5
        if VARIANTE == 'angel': c = np.array(colorsys.hls_to_rgb(h, .25 + .72 * l, s) if oro else colorsys.hls_to_rgb(.58, .5 + .4 * l, .75) if vivo else colorsys.hls_to_rgb(.6, .36 + .62 * l, s * .5))
        else: c = np.array(colorsys.hls_to_rgb(.03, l * .82, 1.) if oro else colorsys.hls_to_rgb(.985, .5, .95) if vivo else colorsys.hls_to_rgb(.97, l * .6, s * .4))
    return (np.clip(c, 0, 1) ** 2.2).astype(F)


# ---------- ruido ----------
def azar(i, j, k):
    n = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 2147483647 % 4294967291) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff).astype(F) / 65535


_TABLA = np.random.default_rng(99).random(64 ** 3, dtype=F)


def ruido(p):
    """Ruido de valor 3D, 0..1. Se repite cada 64 unidades, fuera de lo que alcanza a verse."""
    p = np.asarray(p, F); fl = np.floor(p); f = p - fl; i = fl.astype(np.int32); f = f * f * (3 - 2 * f); x, y, z = f[..., 0], f[..., 1], f[..., 2]
    X, Y, Z = [((i[..., k] & 63) << s, ((i[..., k] + 1) & 63) << s) for k, s in ((0, 12), (1, 6), (2, 0))]; T = _TABLA.take
    def cara(a): u = [T(a | Y[b] | Z[0]) for b in (0, 1)]; w = [T(a | Y[b] | Z[1]) for b in (0, 1)]; u = [q + (v_ - q) * z for q, v_ in zip(u, w)]; return u[0] + (u[1] - u[0]) * y
    c0 = cara(X[0]); return c0 + (cara(X[1]) - c0) * x


def fbm(p, n=5):
    r = 0; a = .5; s = 0
    for _ in range(n):
        r = r + a * ruido(p); s += a; a *= .5; p = p * 2.03 + 17.1
    return r / s


# ---------- figuras: reciben puntos (N,3) y devuelven distancia ----------
def caja(c, m, r=.05, giro=0., cono=0.):
    """Caja de medias medidas `m`; `cono` la afina hacia arriba."""
    c = v(*c); m = np.array(m, F); s, k = np.sin(giro), np.cos(giro)
    def f(p):
        q = p - c; x = k * q[:, 0] - s * q[:, 2]; z = s * q[:, 0] + k * q[:, 2]; y = q[:, 1]
        e = 1 - cono * np.clip((y / m[1] + 1) / 2, 0, 1)
        d = np.stack([np.abs(x) - m[0] * e, np.abs(y) - m[1], np.abs(z) - m[2] * e], -1) + r
        return (np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - r) * (.85 if cono else 1)
    f.centro, f.radio = c, float(np.linalg.norm(m)) + r; return f


def roca(c, t, semilla, caras=16, estira=(1, 1, 1)):
    """Pena tallada: interseccion de planos al azar."""
    c = v(*c); g = np.random.default_rng(semilla); n = norma(g.normal(size=(caras, 3))).astype(F); h = (g.uniform(.62, 1, caras) * t).astype(F); e = np.array(estira, F); m = float(e.min())
    def f(p): return ((((p - c) / e) @ n.T) - h).max(-1) * m
    f.centro, f.radio = c, float(t * 1.7 * e.max()); return f


def cristal(c, alto, ancho, eje=(0, 1, 0), lados=6):
    c = v(*c); u = norma(v(*eje)); a = norma(np.cross(u, v(.3, .2, 1))); b = np.cross(u, a)
    n = np.array([np.cos(i * TAU / lados) * a + np.sin(i * TAU / lados) * b for i in range(lados)], F); k = ancho / alto * 2.2
    def f(p):
        q = p - c; h = q @ u; r = (q @ n.T).max(-1)
        return np.maximum(np.maximum(r - ancho, (r + k * (h - alto * .62)) / np.hypot(1, k)), -h - alto * .3)
    f.centro, f.radio = c, alto * 1.3; return f


def aro(c, R, w, h, cortes=()):
    """Aro vertical de seccion rectangular; `cortes` = (angulo, medio ancho) que faltan."""
    c = v(*c)
    def f(p):
        q = p - c; r = np.hypot(q[:, 0], q[:, 1]) - R; d = np.stack([np.abs(r) - w, np.abs(q[:, 2]) - h], -1) + .05
        o = np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - .05; a = np.arctan2(q[:, 1], q[:, 0])
        for an, me in cortes:
            da = np.abs((a - an + np.pi) % TAU - np.pi); o = np.maximum(o, (me - da) * R * .8)
        return o
    f.centro, f.radio = c, R + w + h; return f


def disco(c, R, h, muesca=0., semilla=0):
    c = v(*c); g = np.random.default_rng(semilla); fa = g.uniform(0, TAU, 6)
    def f(p):
        q = p - c; a = np.arctan2(q[:, 2], q[:, 0]); r = np.hypot(q[:, 0], q[:, 2])
        borde = R - muesca * sum(np.abs(np.sin(a * k / 2 + fa[i])) / (i + 1) for i, k in enumerate((5, 11, 17, 29)))
        d = np.stack([r - borde, np.abs(q[:, 1]) - h], -1) + .04
        return (np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - .04) * .7
    f.centro, f.radio = c, R + h; return f


class Mundo:
    def __init__(s): s.piezas = []
    def pon(s, f, material): s.piezas.append((f, material)); return s
    def cerca(s, c, r, hasta=None):
        """Solo las piezas que tocan la bola (c, r), o el tramo que va de ella hasta otro punto."""
        m = Mundo()
        for f, k in s.piezas:
            q = f.centro - c
            if hasta is not None: d = hasta - c; q = q - d * np.clip(q @ d / max(d @ d, 1e-9), 0, 1)
            if np.linalg.norm(q) <= f.radio + r: m.piezas.append((f, k))
        return m
    def cono(s, o, eje, coseno):
        """Las piezas que caen dentro de un cono de vision."""
        m = Mundo(); th = np.arccos(coseno)
        for f, k in s.piezas:
            q = f.centro - o; D = np.linalg.norm(q); R = f.radio + .06
            if D <= R or np.arccos(np.clip(q @ eje / D, -1, 1)) - np.arcsin(R / D) <= th: m.piezas.append((f, k))
        return m
    def dist(s, p, material=False):
        d = np.full(len(p), 1e3, F); m = np.zeros(len(p), np.int16)
        for f, k in s.piezas:
            cota = np.linalg.norm(p - f.centro, axis=-1) - f.radio; ve = np.flatnonzero(cota < np.minimum(d, 1.)); lejos = np.maximum(cota, .5)
            x = np.where(cota < 1., d, np.minimum(d, lejos)); 
            if len(ve): x[ve] = np.minimum(d[ve], f(p[ve]).astype(F))
            if material: m[x < d] = k
            d = x
        return (d, m) if material else d


class Camara:
    def __init__(s, pos, mira, campo, n):
        s.pos = v(*pos); s.z = norma(v(*mira) - s.pos); s.x = norma(np.cross(v(0, 1, 0), s.z)); s.y = np.cross(s.z, s.x); s.campo = campo; s.n = n
        e = (np.arange(n) + .5) / n * 2 - 1; X, Y = np.meshgrid(e, -e); s.rayos = norma(s.z + campo * (X[..., None] * s.x + Y[..., None] * s.y)).astype(F)
    def pantalla(s, p):
        q = np.asarray(p, F) - s.pos; z = q @ s.z; return .5 + (q @ s.x) / z / s.campo / 2, .5 - (q @ s.y) / z / s.campo / 2


def marcha(m, o, d, tmax, pasos=150, eps=.0025):
    t = np.zeros(len(d), F); vivo = np.arange(len(d)); toca = np.zeros(len(d), bool)
    for _ in range(pasos):
        q = m.dist(o[vivo] + d[vivo] * t[vivo, None]); t[vivo] += q * .92
        cerca = q < eps * (1 + t[vivo] * .3); toca[vivo[cerca]] = True; vivo = vivo[~cerca & (t[vivo] < tmax)]
        if not len(vivo): break
    return t, toca


class Capa:
    """Geometria vista desde la camara, lista para iluminar."""
    def __init__(s, mundo, cam, tmax=60):
        n = cam.n; s.n, s.mundo, s.cam = n, mundo, cam; q = 60; I = np.arange(n * n).reshape(n, n); R = cam.rayos.reshape(-1, 3); o = cam.pos; L = []; s.grupos = []; e = .004; ini = 0; K = np.array(((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)), F)
        for y in range(0, n, q):   # por baldosas: cada una solo conoce las piezas que tiene delante
            for x in range(0, n, q):
                ii = I[y:y + q, x:x + q].ravel(); d = R[ii]; eje = norma(d.mean(0)); m = mundo.cono(o, eje, min((d @ eje).min(), 1.))
                if not m.piezas: continue
                t, toca = marcha(m, np.broadcast_to(o, d.shape), d, tmax); h = np.flatnonzero(toca)
                if not len(h): continue
                p = o + d[h] * t[h, None]; N = norma(sum(k * m.dist(p + e * k)[:, None] for k in K)); c = (p.min(0) + p.max(0)) / 2; r = float(np.linalg.norm(p - c, axis=-1).max()); v_ = mundo.cerca(c, r + 1.2); ao = np.ones(len(h), F)
                for al, w in ((.08, 1.6), (.2, .9), (.5, .45), (1.1, .2)): ao -= w * .5 * np.maximum(al - v_.dist(p + N * al), 0)
                L.append((ii[h], t[h], d[h], p, N, m.dist(p, True)[1], ao)); s.grupos.append((slice(ini, ini + len(h)), c, r)); ini += len(h)
        s.i, s.t, s.d, s.p, s.N, s.m, s.ao = (np.concatenate([a[k] for a in L]) for k in range(7)); s.ao = np.clip(s.ao, .08, 1).astype(F)
    def relieve(s, escala, fuerza, sel=None):
        """Arruga la superficie sin tocar la geometria."""
        k = slice(None) if sel is None else np.flatnonzero(sel); p = s.p[k] * escala; b = fbm(p, 4); e = .06
        g = np.stack([fbm(p + e * np.eye(3, dtype=F)[i], 4) - b for i in range(3)], -1) / e; N = s.N[k]
        s.N[k] = norma(N - fuerza * (g - (g * N).sum(-1, keepdims=True) * N))
    def sombra(s, L, largo, k=9):
        """Sombra suave hacia una luz en L."""
        res = np.ones(len(s.p), F)
        for sl, c, rad in s.grupos:
            p = s.p[sl]; d = L - p; D = np.linalg.norm(d, axis=-1); d = d / D[:, None]; hacia = L - c; hacia = c + hacia * min(1, largo / np.linalg.norm(hacia)); m = s.mundo.cerca(c, rad + .6, hacia); t = np.full(len(d), .06, F); r = np.ones(len(d), F); o = p + s.N[sl] * .02; vivo = np.arange(len(d))
            for _ in range(48):
                q = m.dist(o[vivo] + d[vivo] * t[vivo, None]); r[vivo] = np.minimum(r[vivo], np.clip(k * q / t[vivo], 0, 1)); t[vivo] += np.clip(q, .04, 1.2)
                vivo = vivo[(r[vivo] > .01) & (t[vivo] < np.minimum(largo, D[vivo]))]
                if not len(vivo): break
            res[sl] = r
        return res
    def luz(s, L, color, alb, brillo, dureza=30, caida=0., sombra=1., envuelve=.0):
        """Difusa + especular de una luz puntual. `caida` = distancia a la que baja a la mitad."""
        d = L - s.p; D = np.linalg.norm(d, axis=-1, keepdims=True); d = d / D; nl = (s.N * d).sum(-1); dif = np.clip((nl + envuelve) / (1 + envuelve), 0, 1)
        h = norma(d - s.d); esp = np.clip((s.N * h).sum(-1), 0, 1) ** dureza * (nl > 0); a = 1 / (1 + (D[:, 0] / caida) ** 2) if caida else 1.
        return ((alb * dif[:, None] + np.asarray(brillo)[..., None] * esp[:, None]) * color * (a * sombra * s.ao ** .5)[:, None]).astype(F)
    def imagen(s, c):
        r = np.zeros((s.n * s.n, c.shape[1] if c.ndim > 1 else 1), F); r[s.i] = c if c.ndim > 1 else c[:, None]; return r.reshape(s.n, s.n, -1)


def reduce(im, k=2):
    n = im.shape[0] // k; return im[:n * k, :n * k].reshape(n, k, n, k, -1).mean((1, 3)).astype(F)


# ---------- tiempo: todo vuelve al inicio en u = 1 ----------
def late(u, ciclos, fase=0.): return .5 + .5 * np.sin(TAU * (ciclos * u + fase))


def fluye(campo, dx, dy, u, salto=211):
    """Arrastra `campo` sin fin: dos copias desfasadas que se relevan. (dx, dy) en pixeles por bucle."""
    n, m = campo.shape; Y, X = np.mgrid[0:n, 0:m].astype(F); r = 0; w2 = 0
    for f in (0, .5):
        k = (u + f) % 1; w = 1 - abs(2 * k - 1); r = r + w * map_coordinates(campo, [Y - dy * (k - .5) + f * salto, X - dx * (k - .5) + f * 137], order=1, mode='mirror', prefilter=False); w2 += w * w
    return (r - campo.mean()) / np.sqrt(w2) + campo.mean()   # iguala el contraste al relevarse


def tono(c, expo=1.):
    """Lineal a pantalla, con hombro suave para que los brillos no se quemen."""
    x = np.maximum(c * expo, 0); x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); return np.clip(x, 0, 1) ** (1 / 2.2)


def resplandor(c, umbral, partes):
    b = np.maximum(c - umbral, 0); p = b[::4, ::4]; r = 0
    for s, w in partes: r = r + w * np.stack([gaussian_filter(p[..., k], s / 4) for k in range(3)], -1)
    n = c.shape[0]; e = np.linspace(0, r.shape[0] - 1, n, dtype=F); Y, X = np.meshgrid(e, e, indexing='ij')
    return c + np.stack([map_coordinates(r[..., k], [Y, X], order=1, mode='nearest') for k in range(3)], -1)


def puntos(im, x, y, radio, color, fuerza):
    """Suma destellos redondos con precision menor a un pixel."""
    n = im.shape[0]
    for a, b, r, f, c in zip(x, y, radio, fuerza, color):
        if f <= .002: continue
        R = int(np.ceil(r * 3)) + 1; i, j = int(a), int(b); x0, x1, y0, y1 = max(i - R, 0), min(i + R + 1, n), max(j - R, 0), min(j + R + 1, n)
        if x0 >= x1 or y0 >= y1: continue
        d = np.exp(-(((np.arange(x0, x1) - a) ** 2)[None] + ((np.arange(y0, y1) - b) ** 2)[:, None]) / (r * r)); im[y0:y1, x0:x1] += (d * f)[..., None].astype(F) * c
