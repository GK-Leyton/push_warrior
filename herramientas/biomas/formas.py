"""Figuras para componer paisajes. Todas reciben puntos (N,3) y devuelven distancia; `centro` y `radio` acotan el calculo."""
from motor3d import *


def acota(f, c, r): f.centro, f.radio = v(*c), float(r); return f


def grupo(fs):
    c = np.mean([f.centro for f in fs], 0); r = max(np.linalg.norm(f.centro - c) + f.radio for f in fs)
    def d(p):
        o = np.full(len(p), 1e3, F)
        for f in fs:
            k = np.linalg.norm(p - f.centro, axis=-1) - f.radio; ve = np.flatnonzero(k < np.minimum(o, .6)); o = np.where(k < .6, o, np.minimum(o, k))
            if len(ve): o[ve] = np.minimum(o[ve], f(p[ve]))
        return o
    return acota(d, c, r)


def terreno(h, factor=.65): return acota(lambda p: (p[:, 1] - h(p[:, 0], p[:, 2])) * factor, (0, 0, 0), 1e4)
def plano(y): return acota(lambda p: p[:, 1] - y, (0, 0, 0), 1e4)


def esfera(c, r, amp=0., esc=3.):
    c = v(*c); return acota((lambda p: np.linalg.norm(p - c, axis=-1) - r) if not amp else (lambda p: (np.linalg.norm(p - c, axis=-1) - r - amp * ((ruido(p * esc) - .5) * 1.7 + (ruido(p * esc * 2.7 + 7) - .5) * .8)) * .62), c, r + amp)


def elipse(c, e):
    c, e = v(*c), v(*e)
    def f(p): q = (p - c) / e; k = np.linalg.norm(q, axis=-1); return (k - 1) * e.min() * .9
    return acota(f, c, e.max())


def capsula(a, b, ra, rb=None):
    a, b = v(*a), v(*b); rb = ra if rb is None else rb; d = b - a; l2 = float(d @ d)
    def f(p): t = np.clip((p - a) @ d / l2, 0, 1); return (np.linalg.norm(p - a - t[:, None] * d, axis=-1) - (ra + (rb - ra) * t)) * .9
    return acota(f, (a + b) / 2, np.sqrt(l2) / 2 + max(ra, rb))


def cono(c, h, r, punta=0., arruga=0., lados=0):
    """Base en c, crece hacia arriba."""
    c = v(*c); k = (r - punta) / h; n = np.hypot(1, k)
    def f(p):
        q = p - c; R = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 2], q[:, 0])
        if lados: R = R * np.cos((a % (TAU / lados)) - np.pi / lados)
        if arruga: R = R + arruga * np.sin(a * 9 + q[:, 1] * 2.2 / r) * .5 + arruga * np.sin(a * 17 - q[:, 1] * 3.1 / r) * .35
        return np.maximum((R - (r - k * q[:, 1])) / n, np.maximum(-q[:, 1], q[:, 1] - h)) * .8
    return acota(f, (c[0], c[1] + h / 2, c[2]), np.hypot(h / 2, r + arruga))


def cilindro(c, r, h, estrias=0):
    c = v(*c)
    def f(p):
        q = p - c; R = np.hypot(q[:, 0], q[:, 2])
        if estrias: R = R + .035 * r / .3 * np.abs(np.sin(np.arctan2(q[:, 2], q[:, 0]) * estrias / 2))
        d = np.stack([R - r, np.abs(q[:, 1] - h / 2) - h / 2], -1) + .02; return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - .02
    return acota(f, (c[0], c[1] + h / 2, c[2]), np.hypot(h / 2, r))


def corta(f, normal, d):
    """Quita lo que quede por encima del plano: columnas y muros rotos."""
    n = norma(v(*normal)); return acota(lambda p: np.maximum(f(p), (p @ n) - d - .12 * (ruido(p * 4) - .5)), f.centro, f.radio)


def columna(b, h, r, rota=None, giro=0.):
    x, y, z = b; t = [caja((x, y + r * .35, z), (r * 1.45, r * .35, r * 1.45), .04, giro), cilindro((x, y + r * .7, z), r, h - r * .7, 14)]
    if rota: t[1] = corta(t[1], (rota, 1, .2), y + h * .92 + rota * x + .2 * z)
    else: t += [caja((x, y + h + r * .25, z), (r * 1.4, r * .28, r * 1.4), .04, giro), cilindro((x, y + h - r * .3, z), r * 1.18, r * .3)]
    return grupo(t)


def tronco(b, alto, g, semilla, ramas=5, raices=5, tuerce=.3, copa=True):
    """Arbol sin hojas: devuelve la madera y las puntas de las ramas."""
    a = np.random.default_rng(semilla); q = v(*b); d = v(0, 1, 0); fs = []; n = 5; pts = [q]
    for i in range(n): d = norma(d + a.normal(0, tuerce, 3) * (1, .2, 1)); q = q + d * alto / n; pts.append(q)
    for i in range(n): fs.append(capsula(pts[i], pts[i + 1], g * (1 - .13 * i), g * (1 - .13 * (i + 1))))
    for i in range(raices): an = TAU * i / raices + a.uniform(-.3, .3); u = v(np.cos(an), 0, np.sin(an)); fs.append(capsula(pts[0] + v(0, g * 1.5, 0) + u * g * .3, pts[0] + u * g * a.uniform(2, 3.4) - v(0, .1, 0), g * .5, g * .16))
    fin = []
    for i in range(ramas):
        an = TAU * i / ramas + a.uniform(-.5, .5); o = pts[n - (i % 3)]; m = o + v(np.cos(an), a.uniform(.25, .8), np.sin(an)) * alto * a.uniform(.14, .24); e = m + v(np.cos(an + a.uniform(-.7, .7)), a.uniform(-.1, .8), np.sin(an)) * alto * a.uniform(.12, .22); fs += [capsula(o, m, g * .42, g * .26), capsula(m, e, g * .26, g * .08)]; fin.append(e)
        if not copa:
            for _ in range(2): fs.append(capsula(m, m + a.normal(0, 1, 3) * (.16, .1, .16) * alto * .8 + v(0, .1, 0) * alto, g * .14, g * .035))
    return grupo(fs), fin + [pts[-1]]


def follaje(centros, r, semilla, amp=.34, esc=2.6):
    a = np.random.default_rng(semilla); return grupo([esfera(np.asarray(c) + a.normal(0, .15, 3) * r, r * a.uniform(.75, 1.15), r * amp, esc / r * .8) for c in centros])


def pino(b, alto, r, semilla=0):
    x, y, z = b; n = 5; g = np.random.default_rng(semilla); fs = []
    for i in range(n): k = i / n; fs.append(cono((x + g.uniform(-.03, .03) * alto, y + alto * (.14 + .8 * k * .92), z), alto * (.34 - .1 * k), r * (1 - .8 * k), 0, r * .16))
    return grupo(fs)


def lapida(x, z, h=.8, w=.34, giro=0., y=0., inclina=0.):
    b = caja((x, y + h * .35, z), (w, h * .45, .09), .03, giro); t = v(x, y + h * .8, z); s, c = np.sin(giro), np.cos(giro)
    def arco(p): q = p - t; X, Z = c * q[:, 0] - s * q[:, 2], s * q[:, 0] + c * q[:, 2]; return np.maximum(np.hypot(X, q[:, 1]) - w, np.abs(Z) - .09)
    g = grupo([b, acota(arco, t, w * 1.1)])
    if not inclina: return g
    k = np.tan(inclina); return acota(lambda p: g(np.stack([p[:, 0] - (p[:, 1] - y) * k, p[:, 1], p[:, 2]], -1)) * .85, g.centro, g.radio + .4)


def cruz(x, z, h=1.3, g=.09, y=0., giro=0.): return grupo([caja((x, y + h / 2, z), (g, h / 2, g), .02, giro), caja((x, y + h * .7, z), (h * .26, g, g), .02, giro)])
def cactus(x, z, h=1.8, y=0.): return grupo([capsula((x, y, z), (x, y + h, z), h * .12), capsula((x, y + h * .45, z), (x + h * .28, y + h * .5, z), h * .075), capsula((x + h * .28, y + h * .5, z), (x + h * .3, y + h * .82, z), h * .075), capsula((x, y + h * .32, z), (x - h * .26, y + h * .36, z), h * .07), capsula((x - h * .26, y + h * .36, z), (x - h * .28, y + h * .62, z), h * .07)])


def costillas(z, ancho, alto, n=4, paso=1.1, g=.13):
    """Esqueleto gigante: pares de costillas que se arquean sobre la arena."""
    r = []
    for i in range(n):
        for s in (-1, 1):
            t = np.linspace(0, 1, 7); k = 1 - .08 * i; pts = np.stack([s * ancho * k * (1.12 - .1 * t - .95 * t ** 3), alto * k * np.sin(t * np.pi / 2) - .2, z + i * paso + .25 * t], -1); r.append(grupo([capsula(pts[j], pts[j + 1], g * (1.15 - .13 * j), g * (1.15 - .13 * (j + 1))) for j in range(6)]))
    return r


def hongo(x, z, h=.7, r=.35, y=0.):
    t = capsula((x, y, z), (x + h * .08, y + h, z), h * .13, h * .09); c = v(x + h * .08, y + h, z); e = v(r, r * .62, r)
    def f(p): q = p - c; return np.maximum((np.linalg.norm(q / e, axis=-1) - 1) * r * .55, -q[:, 1] - r * .06)
    return t, acota(f, c, r * 1.1)


def antorcha(x, z, h=1.6, y=0.): return grupo([cilindro((x, y, z), .06, h), cono((x, y + h, z), .3, .1, .26), cilindro((x, y + h + .26, z), .28, .07), cilindro((x, y, z), .2, .1)]), (x, y + h + .34, z)


def castillo(x, y, z, e=1., semilla=0):
    """Fortaleza lejana: muros, torres con techo en punta y ventanas."""
    g = np.random.default_rng(semilla); m = [caja((x, y + 1.6 * e, z), (3 * e, 1.6 * e, .9 * e), .05)]; t, w = [], []
    for dx, h, r in ((-3.1, 4.6, .75), (3.1, 4.9, .75), (-1.55, 6.1, .62), (1.45, 5.7, .6), (0, 8.2, .95), (-.75, 7.0, .36), (.95, 7.4, .36)):
        X = x + dx * e; m.append(cilindro((X, y, z - .2 * e), r * e, h * e)); m.append(cilindro((X, y + h * e - .25 * e, z - .2 * e), r * e * 1.16, .3 * e)); t.append(cono((X, y + h * e, z - .2 * e), 2.3 * r * e, r * 1.22 * e))
        for k in range(2 if r > .5 else 1): w.append(caja((X + g.uniform(-.2, .2) * e * r, y + h * e * (.82 - .26 * k), z - .2 * e - r * e), (.09 * e, .22 * e, .09 * e), .02))
    for i in range(9): m.append(caja((x - 2.8 * e + i * .7 * e, y + 3.35 * e, z - .8 * e), (.18 * e, .2 * e, .12 * e), .02))
    w.append(caja((x, y + .7 * e, z - .95 * e), (.42 * e, .7 * e, .06 * e), .1)); return grupo(m), grupo(t), grupo(w)
