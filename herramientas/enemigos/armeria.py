"""Taller de guerra: armaduras, yelmos, armas y cuerpos para armar enemigos al nivel de El Estrellado.

Casi todo son fabricas de ganchos para `alta`. Ganchos de cabeza y torso: coordenadas de diseno
(cabeza centrada en k.hx, k.hy; torso de y=262 a y=410). `sobre` y `lados`: coordenadas del lienzo.
"""
from cuerpos import *
CUERO, HIERRO, BRONCE, PLATA, OSA, NEGR = T_(92, 58, 36), Me(78, 80, 94), Me(172, 112, 58), Me(190, 200, 214), M(212, 200, 164, 'hueso'), Me(40, 40, 52)
def junta(*fs): return lambda *a: [f(*a) for f in fs if f]
def lados(k): return [(d, 256 + d * k.S, k.hombros + 18) for d in (-1, 1)]
def pies(k): return [(d, 256 + d * (k.w * .74 + 13), 256 + d * (k.w * .80 + 13)) for d in (-1, 1)]    # rodilla y tobillo
def _a(d, a): return a if d > 0 else 180 - a
def esp(d, x, y, pts): return [(x + d * a, y + b) for a, b in pts]
def dos(f): return lambda L, k: [f(L, k, d) for d in (-1, 1)]

# ---------------------------------------------------------------- hombros
def puas_h(m, angs=((-108, 38), (-70, 56), (-32, 46)), r=13, curvo=0, base=22):
    return lambda L, k: [(cuerno(L, *polar(x, y, _a(d, a), base), _a(d, a), l, r, m, curvo * d) if curvo else L.dibuja(cono(*polar(x, y, _a(d, a), base), _a(d, a), l, r), m, contacto=.35)) for d, x, y in lados(k) for a, l in angs]
def hombreras(m, borde=None, tipo='placa', joya=None, e=1.):
    borde = borde or m
    def f(L, k):
        for d, x, y in lados(k):
            P = lambda *v: esp(d, x, y, [(a * e, b * e) for a, b in v])
            if tipo == 'placa':
                for i in range(3): r = 43 - i * 8; L.dibuja(poligono(suave(P((-r * .9, 14 - i * 14), (-r * .5, -9 - i * 12), (r * .5, -10 - i * 12), (r, 12 - i * 14), (r * .3, 25 - i * 14), (-r * .4, 21 - i * 14))), 11, 1), (m, borde, m)[i], contacto=.5)
            elif tipo == 'domo': L.dibuja(poligono(suave(P((-42, -6), (-24, -34), (12, -37), (40, -12), (42, 14), (10, 6), (-26, 13))), 16, 1), m, contacto=.45); L.dibuja(cadena(P((-31, 12), (8, 5), (41, 14)), 4.4, 4.4), borde, contacto=.35); [L.dibuja(elipse(*P((a, b))[0], 3.6, 3.6), borde, contacto=.2) for a, b in ((-24, -2), (-4, -8), (18, -7))]
            elif tipo == 'pico': L.dibuja(poligono(P((-40, 8), (-30, -20), (0, -34), (34, -40), (66, -62), (50, -22), (44, 12), (10, 4)), 14, 2), m, contacto=.45); L.dibuja(cadena(P((-36, 9), (8, 3), (42, 11), (52, -22), (64, -58)), 4, 3), borde, contacto=.35)
            elif tipo == 'roca': L.dibuja(poligono(P((-46, -8), (-28, -34), (18, -38), (46, -14), (45, 18), (16, 28), (-28, 21)), 17, 3), m, contacto=.5); L.dibuja(poligono(P((-22, -20), (4, -29), (24, -18), (8, -8)), 6, 2), borde, contacto=.3)
            elif tipo == 'charretera': L.dibuja(poligono(suave(P((-36, -12), (-10, -30), (26, -26), (44, -4), (24, 6), (-20, 2))), 12, 1), m, contacto=.45); [L.dibuja(cadena([P((q, 0))[0], P((q + 3, 18))[0], P((q + 2 - 5 * k.col * d, 38))[0]], 4.4, 3), borde, contacto=.3) for q in range(-22, 44, 8)]; L.dibuja(cadena(P((-30, 0), (4, 5), (43, -1)), 5, 5), borde, contacto=.35)
            elif tipo == 'calavera': calavera(L, *P((2, -8))[0], 27 * e, m, joya)
            elif tipo == 'piel': [L.dibuja(cono(*P((a, b))[0], _a(d, g), 36, 12), m, contacto=.3) for a, b, g in ((-30, 0, 118), (-14, 6, 100), (6, 8, 84), (26, 4, 62), (36, -8, 34), (30, -22, 0), (12, -30, -40), (-10, -30, -80), (-28, -20, -116))]; L.dibuja(elipse(x, y - 8, 34, 24), borde, contacto=.4)
            if joya and tipo != 'calavera': gema(L, *P((3, -14))[0], 8.5, joya, pulso(k), borde)
    return f
def brotes(m, n=5, l=46, r=11, base=16, desde=-120, hasta=-8, semilla=3):
    """Cristales, plumas, hojas o llamas que salen de los hombros."""
    def f(L, k):
        R = np.random.RandomState(semilla); q = [(desde + (hasta - desde) * i / (n - 1), l * R.uniform(.62, 1.15)) for i in range(n)]
        for d, x, y in lados(k):
            for a, h in sorted(q, key=lambda v: v[1]): p = polar(x, y, _a(d, a), base); g = _a(d, a); L.dibuja(poligono([polar(*p, g + 90, r * .8), polar(*polar(*p, g, h * .62), g + 90, r), polar(*p, g, h), polar(*polar(*p, g, h * .5), g - 90, r * .9), polar(*p, g - 90, r * .8)], r * .9, .6), m, contacto=.35)
    return f
def melena_h(m, l=44, r=13, n=7):
    """Cuello de pelo o plumas que rodea la nuca, detras de la cabeza."""
    return lambda L, k: [L.dibuja(cono(256 + d * (8 + i * 13), 278 - 3 * i, _a(d, -80 + i * 17) - 5 * k.col, l * (1 - .04 * i), r), m, contacto=.3) for d in (-1, 1) for i in range(n - 1)]

# ---------------------------------------------------------------- piernas y brazos
def grebas(m, borde=None, joya=None, pico=True):
    borde = borde or m
    def f(L, k):
        for d, rx, px in pies(k):
            L.dibuja(poligono(suave([(rx - 18, 339), (rx, 326), (rx + 18, 339), (rx + 13, 362), (rx, 375), (rx - 13, 362)]), 9, 1), m, contacto=.45); pico and L.dibuja(cono(rx, 346, 90, 26, 9), borde, contacto=.3); joya and gema(L, rx, 345, 5.5, joya, pulso(k))
            L.dibuja(poligono([(px - 16, 372), (px + 16, 372), (px + 18, 402), (px - 18, 402)], 10, 2), m, contacto=.4); [L.dibuja(capsula(px - 18, y, px + 18, y, 4), borde, contacto=.3) for y in (375, 401)]
            L.dibuja(poligono(suave([(px - d * 18, 408), (px + d * 8, 404), (px + d * 36, 416), (px + d * 43, 429), (px - d * 18, 430)]), 9, 1), m, contacto=.35); L.dibuja(poligono([(px + d * 24, 415), (px + d * 37, 417), (px + d * 44, 429), (px + d * 24, 430)], 6, 1), borde, contacto=.3)
    return f
def puno_frente(L, x, y, r, m, borde, mat, joya=None):
    """Puno acorazado que llega de frente al jugador."""
    L.dibuja(elipse(x, y - r * .12, r * 1.16, r * 1.02), borde); L.dibuja(poligono(suave([(x - r * .98, y - r * .50), (x, y - r * .84), (x + r * .98, y - r * .50), (x + r * 1.04, y + r * .30), (x + r * .70, y + r * .80), (x - r * .70, y + r * .80), (x - r * 1.04, y + r * .30)]), r * .5, 2), m, contacto=.45); joya and gema(L, x, y - r * .56, r * .17, joya, 1.2, borde)
    for i in range(4): q = x + (i - 1.5) * r * .47; L.dibuja(poligono(suave([(q - r * .21, y - r * .10), (q + r * .21, y - r * .10), (q + r * .21, y + r * .62), (q - r * .21, y + r * .62)]), r * .18, 2), mat, contacto=.5); L.dibuja(elipse(q, y - r * .16, r * .225, r * .20), borde, contacto=.45)
    L.dibuja(funde(.2, capsula(x - r * .72, y + r * .52, x + r * .10, y + r * .66, r * .25, r * .20)), mat, contacto=.5)
def brazal(m, borde=None, joya=None, puas=0):
    """Guantelete completo: brazalete con ribete, placa de nudillos y pinchos."""
    borde = borde or m
    def f(L, x, y, a, mat, r):
        if r > 38: return puno_frente(L, x, y, r, m, borde, mat, joya)
        P = lambda l, d: polar(*polar(x, y, a, l * r), a + 90, d * r); L.dibuja(poligono([P(-1.75, -.80), P(-1.75, .80), P(-.62, 1.06), P(-.62, -1.06)], r * .4, 2), m); [L.dibuja(capsula(*P(q, -w), *P(q, w), r * .14), borde, contacto=.35) for q, w in ((-1.70, .80), (-.68, 1.04))]
        for i in range(puas): L.dibuja(cono(*P(-1.45 + i * .36, .85), a + 62, r * .7, r * .2), borde, contacto=.3)
        L.dibuja(funde(.2, elipse(x, y, r * 1.04, r), *[elipse(*P(.66, q * .5), r * .34, r * .34) for q in (-1.4, -.47, .47, 1.4)]), mat, contacto=.35)
        L.dibuja(poligono([P(-.45, -.62), P(-.45, .62), P(.42, .78), P(.42, -.78)], r * .3, 2), m, contacto=.4)
        for q in (-1.15, -.38, .38, 1.15): L.dibuja(elipse(*P(.62, q * .6), r * .21, r * .21), borde, contacto=.3)
        joya and gema(L, *P(-.05, 0), r * .24, joya, 1., borde)
    return f

# ---------------------------------------------------------------- torso
def coraza(m, borde=None, joya=None, tipo='pectoral'):
    borde = borde or m
    def f(L, k):
        if tipo == 'pectoral':
            for d in (-1, 1):
                L.dibuja(poligono(suave([(256 + d * 2, 276), (256 + d * 38, 262), (256 + d * 70, 268), (256 + d * 76, 292), (256 + d * 58, 318), (256 + d * 22, 324), (256 + d * 2, 314)]), 16, 1), m, contacto=.45); L.dibuja(cadena([(256 + d * 74, 292), (256 + d * 57, 317), (256 + d * 22, 324), (256 + d * 3, 316)], 4, 4), borde, contacto=.35)
                for i in range(2): y = 332 + i * 21; L.dibuja(poligono(suave([(256 + d * 2, y), (256 + d * (50 - i * 4), y - 6), (256 + d * (48 - i * 3), y + 13), (256 + d * 2, y + 19)]), 8, 1), m if i else osc(m, .8), contacto=.4)
        elif tipo == 'peto':
            c = L.pieza(poligono(suave([(200, 268), (232, 262), (256, 274), (280, 262), (312, 268), (318, 300), (304, 344), (288, 372), (224, 372), (208, 344), (194, 300)]), 24, 1), m, contacto=.45)
            if c: [relieve(c, elipse(256 + d * 28, 296, 30, 23, d * 8), 1.) for d in (-1, 1)]; [relieve(c, elipse(256 + d * 15, 334 + i * 18, 15, 10), .8) for d in (-1, 1) for i in range(2)]; L.pon(c)
            L.dibuja(cadena([(200, 268), (232, 263), (256, 275), (280, 263), (312, 268)], 4.6, 4.6), borde, contacto=.4); [L.dibuja(cadena([(256 + d * 62, 298), (256 + d * 50, 342), (256 + d * 33, 370)], 4, 3.4), borde, contacto=.35) for d in (-1, 1)]
        elif tipo == 'correas': [L.dibuja(cadena([(256 + d * 60, 270), (256, 318), (256 - d * 50, 360)], 8, 8), m, contacto=.4) for d in (-1, 1)]; [L.dibuja(elipse(256 + d * a, b, 4.4, 4.4), borde, contacto=.25) for d in (-1, 1) for a, b in ((44, 283), (24, 300), (24, 336), (40, 351))]; L.dibuja(elipse(256, 318, 20, 19), borde, contacto=.4)
        elif tipo == 'solapas':
            for d in (-1, 1): L.dibuja(poligono([(256 + d * 30, 256), (256 + d * 66, 262), (256 + d * 74, 292), (256 + d * 48, 300), (256 + d * 52, 316), (256 + d * 6, 384), (256 + d * 2, 340)], 9, 2), m, contacto=.45); L.dibuja(cadena([(256 + d * 66, 263), (256 + d * 73, 291), (256 + d * 49, 300), (256 + d * 52, 316), (256 + d * 7, 382)], 2.8, 2.8), borde, contacto=.3)
        elif tipo == 'costillas': [L.dibuja(cadena([(256 + d * 5, 278 + i * 17), (256 + d * (54 - i * 4) * .6, 272 + i * 17), (256 + d * (56 - i * 5), 284 + i * 17), (256 + d * (38 - i * 4), 298 + i * 17)], 6, 3, .2), m, contacto=.4) for i in range(5) for d in (-1, 1)]; L.dibuja(cadena([(256, 270), (256, 352)], 8, 6), m, contacto=.4)
        if joya: y = dict(correas=318, peto=304, costillas=302).get(tipo, 298); gema(L, 256, y, 14, joya, pulso(k), borde)
    return f
def cinto(m=CUERO, hebilla=BRONCE, joya=None, forma='campeon', y=380):
    def f(L, k):
        L.dibuja(capsula(256 - k.w * .84, y, 256 + k.w * .84, y, 11), m, contacto=.4); [L.dibuja(poligono(rect_(256 + d * 34, y, 9, 10), 5, 2), hebilla, contacto=.3) for d in (-1, 1)]
        if forma == 'campeon': L.dibuja(poligono([(236, y - 17), (276, y - 17), (287, y), (276, y + 17), (236, y + 17), (225, y)], 9, 2), hebilla, contacto=.4)
        elif forma == 'calavera': calavera(L, 256, y - 1, 19, hebilla, joya); return
        elif forma == 'redondo': L.dibuja(elipse(256, y, 21, 20), hebilla, contacto=.4)
        elif forma == 'rombo': L.dibuja(poligono(rombo(256, y, 27, 22), 9, 2), hebilla, contacto=.4)
        joya and gema(L, 256, y, 9, joya, pulso(k))
    return f
def faldon(m, borde=None, n=5, largo=42, punta=True, y=382):
    """Tiras de cuero, tela o placas bajo el cinto."""
    borde = borde or m
    def f(L, k):
        for q in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
            o = q - (n - 1) / 2; x = 256 + o * 100 / n; w = 58 / n; l = largo * (1.15 - .10 * abs(o)); s = -4 * k.col - o * 1.5; L.dibuja(poligono([(x - w, y), (x + w, y), (x + w + s * .5, y + l * .78), (x + s, y + l) if punta else (x + w * .8 + s, y + l), (x - w + s * .5, y + l * .78)], 7, 2), m, contacto=.4); L.dibuja(elipse(x + s * .4, y + l * .66, 3.8, 3.8), borde, contacto=.25)
    return f
def telas(m, borde=None, largo=66, ancho=22, y=384):
    """Pano central largo con ribete."""
    borde = borde or m
    return lambda L, k: (L.dibuja(poligono([(256 - ancho, y), (256 + ancho, y), (256 + ancho * 1.05 - 5 * k.col, y + largo * .8), (256 - 9 * k.col, y + largo), (256 - ancho * 1.05 - 5 * k.col, y + largo * .8)], 10, 2), borde, contacto=.4), L.dibuja(poligono([(256 - ancho + 5, y), (256 + ancho - 5, y), (256 + ancho - 5 - 5 * k.col, y + largo * .72), (256 - 8 * k.col, y + largo - 9), (256 - ancho + 5 - 5 * k.col, y + largo * .72)], 9, 2), m, contacto=.2))
def ropaje(m, borde, joya=None):
    """Tunica abierta: estola central, ribetes y broche."""
    def f(L, k):
        for d in (-1, 1): L.dibuja(poligono(suave([(256 + d * 16, 258), (256 + d * 58, 258), (256 + d * 44, 300), (256 + d * 22, 350), (256 + d * 25, 426), (256 + d * 6, 432), (256 + d * 3, 330)]), 9, 1), m, contacto=.4); L.dibuja(cadena([(256 + d * 57, 260), (256 + d * 43, 300), (256 + d * 21, 350), (256 + d * 25 - 4 * k.col, 428)], 3.6, 3.6), borde, contacto=.35)
        joya and gema(L, 256, 312, 14, joya, pulso(k), borde)
    return f
def grietas(pts, col, g=2.3): return lambda b, k: [vena(b, q, col, (k.anim, k.t), g) for q in pts]
RAYOS = [[(256 + d * a, y) for a, y in q] for d in (-1, 1) for q in (((10, 312), (30, 298), (26, 282), (52, 270)), ((12, 330), (34, 338), (30, 356), (46, 370)))]
def nucleo(x, y, r, col, a=.8): return lambda b, k: brilla(b, x, y, r, col, a * pulso(k))

# ---------------------------------------------------------------- espalda
def capa(m, forro=None, w=112, y1=404, rota=20, n=9):
    def f(L, k):
        for j, (mm, ww, yy) in enumerate(((forro or osc(m, .6), w + 14, y1 + 8), (m, w, y1))):
            q = [(256 + (i - (n - 1) / 2) * ww * 2 / (n - 1) - 20 * k.col + 5 * math.sin(TAU * fase(k) + i), yy + (rota if i % 2 else -rota * .3) + rota * .2 * math.sin(i * 2.3 + j)) for i in range(n)]; c = L.pieza(poligono([(196, 262), (316, 262)] + q[::-1], 36, 3), mm)
            if c: [c.mezcla((8, 6, 14), ss(8, 1, np.abs(c.X - 256 - o * ww * .5 * (1 + (c.Y - 270) / 300) + 20 * k.col * c01((c.Y - 270) / 140))) * .45) for o in (-1.5, -.75, 0, .75, 1.5)]; L.pon(c)
    return f
def aleteo(k, quieto=.25):
    if k.anim == 'attack': return kf(k.t, (0, quieto), (.30, 1.5), (.58, -.9), (.84, .5), (1, quieto))
    if k.anim == 'death': return kf(k.t, (0, quieto), (.2, 1.), (.9, -1.5))
    return quieto + .25 * math.sin(TAU * fase(k))
def alas(m, hueso, tipo='murcielago', e=1.4):
    def f(L, k):
        L.local()
        for d in (-1, 1): (ala_murcielago(L, 256 + d * 38, k.hombros + 8, d, e * plegada(k.p, d), aleteo(k), m, hueso) if tipo == 'murcielago' else ala_plumas(L, 256 + d * 36, k.hombros + 20, d, e * plegada(k.p, d), aleteo(k), m))
        L.local(256, 272, 256, k.hombros, 1.16, 1.30)
    return f
def rayos_s(col, n=13, r0=70, r1=118, cy=196, m=None):
    """Resplandor de puntas doradas detras de la cabeza."""
    def f(L, k):
        L.local(); y = k.cuello - 34; p = pulso(k)
        for i in range(n): a = -180 + 180 * i / (n - 1); l = (r1 - r0) * (1. if i % 2 else .66) * (1 + .12 * p); L.dibuja(cono(*polar(256, y, a, r0 * .62), a, l + r0 * .38, 9), m or M(*col, 'metal'), contacto=.2)
        L.dibuja(aro(256, y, r0 * .74, 6), m or M(*col, 'metal'), contacto=.3); L.local(256, 272, 256, k.hombros, 1.16, 1.30)
    return f
def orbita(dib, n=5, rx=160, ry=30, y=214, vueltas=1):
    """dib(L, x, y, i, z): objetos que giran alrededor (z = -1 detras, 1 delante)."""
    def f(L, k):
        if k.anim == 'death' and k.t > .9: return
        L.local()
        for i in range(n): a = TAU * (fase(k) * (vueltas if k.anim == 'idle' else 0) + i / n); dib(L, 256 + rx * math.cos(a), y + ry * math.sin(a) + 12 * math.sin(i * 2.1), i, math.sin(a))
        L.local(256, 272, 256, k.hombros, 1.16, 1.30)
    return f
def cola_(m, r=30, l=190, giro=-126, puas=None, punta=None, y=346):
    def f(L, k):
        L.local(); p = curva(286, y, 34, l, giro - 22 * k.col, 8); L.dibuja(cadena(p, r, 5, .4), m)
        if puas:
            for i in range(1, 7): a = math.degrees(math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0])); q = r - (r - 5) / 8 * i; L.dibuja(cono(*polar(*p[i], a + 90, q * .8), a + 70, 25 - 1.6 * i, 8), puas, contacto=.3)
        punta and punta(L, *p[-1], math.degrees(math.atan2(p[-1][1] - p[-2][1], p[-1][0] - p[-2][0])), k); L.local(256, 272, 256, k.hombros, 1.16, 1.30)
    return f

# ---------------------------------------------------------------- cuerpos sin piernas
def b_serpiente(m, vientre, puas=None, r=58):
    """Torso que nace de una cola enroscada."""
    def f(L, k):
        s = 5 * k.col; q = plegada(k.p, 1); L.dibuja(cadena(curva(330, 408, -10, 130 * q, -110 - 16 * k.col, 7), 22, 4, .4), m)
        for y, rx, ry in ((402, 122, 26), (374, 100, 27)):
            c = L.pieza(elipse(256 - s * .4, y, rx, ry), m)
            if c: escamas(c, 100, y - 30, 412, y + 30, 14, .36); c.mezcla(vientre['med'], ss(y + ry * .30, y + ry * .62, c.Y) * .75); [surco(c, [(256 + i * 15, y + ry * .30), (256 + i * 16, y + ry)], 1.8, .45) for i in range(-7, 8)]; L.pon(c)
        c = L.pieza(funde(.3, capsula(256, 270, 256 - s, 340, k.w * .92, r * .98), capsula(256 - s, 340, 262, 374, r, r * .8)), m)
        if c: escamas(c, 150, 290, 362, 400, 14, .36); poli(c, [(226, 280), (286, 280), (290, 392), (222, 392)], vientre['med'], .85); [surco(c, [(222, 306 + i * 14), (256, 311 + i * 14), (290, 306 + i * 14)], 2.2, .55) for i in range(6)]; L.pon(c)
        if puas: [L.dibuja(cono(256 + d * (92 - i * 22), 362 - i * 4, _a(d, -50 - i * 14), 26, 8), puas, contacto=.3) for d in (-1, 1) for i in range(3)]
    return f
def b_humo(m, luz=None, n=5):
    """Cuerpo que se deshace en jirones de humo o agua."""
    def f(L, k):
        for i in range(n): o = i - (n - 1) / 2; s = 9 * math.sin(TAU * fase(k) + i * 1.7) - 12 * k.col; L.dibuja(cadena([(256 + o * 20, 300), (256 + o * 27 + s * .4, 350), (256 + o * 24 + s, 392), (256 + o * 34 + s * 1.7, 424 - 12 * (i % 2))], 34 - 3 * abs(o), 3, .4), m if i % 2 else osc(m, .75), contacto=.3)
        c = L.pieza(funde(.4, capsula(256, 290, 256 - 6 * k.col, 360, k.w * .95, k.w * .55)), m, contacto=.3); luz and c and brilla(c, 256, 330, 50, luz, .4 * pulso(k)); L.pon(c)
    return f
def b_tentaculos(m, ventosa=None, n=7, r=24, luz=None):
    def f(L, k):
        for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2) % 2):
            o = i - (n - 1) / 2; d = 1 if o >= 0 else -1; s = math.sin(TAU * fase(k) + i * 1.9); p = [(256 + o * 14, 318), (256 + o * 30, 368 + 3 * s), (256 + o * 42 + d * 8, 408), (256 + o * 50 + d * (16 + 5 * s), 422), (256 + o * 50 + d * (34 + 4 * s), 404 - 8 * s)]; c = L.pieza(cadena(p, r, 4, .4), m, contacto=.4)
            if c and ventosa: [mancha(c, p[j][0] + (p[j + 1][0] - p[j][0]) * h, p[j][1] + (p[j + 1][1] - p[j][1]) * h + 5, 4.6 - j, 4 - j * .8, ventosa, .85, .3) for j in range(3) for h in (.2, .6)]
            if c and luz: vena(c, p[:4], luz, (k.anim, k.t), 1.6)
            L.pon(c)
        L.dibuja(funde(.4, elipse(256, 316, k.w * 1.0, 46), elipse(256, 340, k.w * .9, 30)), m, contacto=.4)
    return f
def b_patas(m, luz=None, n=4, punta=None, e=1., sube=0):
    """Patas de insecto o arana a los lados."""
    def f(L, k):
        for i in range(n):
            for d in (-1, 1):
                s = 3 * math.sin(TAU * fase(k) + i * 1.6 + (d > 0)); a = (60 + i * 26, 300 - i * 2); b = (128 + i * 17 - i * i * 3, 214 + i * 34 + s); c_ = (126 + i * 12 - i * i * 11, 428 - i * 2); q = plegada(k.p, d); P = [(256 + d * v[0] * (q if v is not a else 1), v[1]) for v in ((40, 312), a, (b[0] * e, b[1] - sube * (1 - i * .22)), ((b[0] * .5 + c_[0] * .5 + 20) * e, 330 + i * 16 - sube * .5), (c_[0] * e, c_[1]))]
                c = L.pieza(funde(.15, capsula(*P[0], *P[2], 15, 11), elipse(*P[2], 13, 13), capsula(*P[2], *P[3], 12, 8), capsula(*P[3], *P[4], 8, 2.4)), m, contacto=.4)
                if c and luz: vena(c, [P[2], P[3], P[4]], luz, (k.anim, k.t), 1.5)
                L.pon(c); L.dibuja(cono(*P[2], _a(d, -60), 24, 7), punta or m, contacto=.3)
    return f

# ---------------------------------------------------------------- cabezas
def cab_titan(m, vena_=None, orejas=True, pelo=None, atras=None, quijada=29, grietas_=None, pinta=None):
    """Rostro de coloso: mandibula cuadrada, pomulos y ceno."""
    def f(L, k):
        x, y = k.hx, k.hy; atras and atras(L, k)
        if orejas: [L.dibuja(elipse(x + d * 58, y + 4, 9, 17, d * 12), m) for d in (-1, 1)]
        h = L.pieza(funde(.28, elipse(x, y - 12, 59, 54), capsula(x - 22, y + 34, x + 22, y + 34, quijada), capsula(x - 12, y + 50, x + 12, y + 50, 15)), m); craneo(h, x, y + 2, 58, 58)
        for d in (-1, 1): h.C *= (1 - .62 * ss(1.4, .5, np.hypot((h.X - x - d * 25) / 24, (h.Y - y + 3) / 15)))[..., None]; relieve(h, elipse(x + d * 36, y + 13, 17, 9, d * -24), 1.); relieve(h, elipse(x + d * 25, y - 17, 26, 9, d * 16), 1.2)
        relieve(h, elipse(x, y + 52, 17, 11), .9)
        if vena_: [vena(h, q, vena_, (k.anim, k.t), 1.9) for q in (grietas_ or ([(48, -26), (36, -6), (46, 12), (34, 30)], [(-50, 4), (-38, 20), (-42, 38)])) for q in [[(x + a, y + b) for a, b in q]]]
        pinta and pinta(h, k); return h
    return f
def nariz_(m): return lambda L, k: L.dibuja(poligono([(k.hx - 6, k.hy - 4), (k.hx + 6, k.hy - 4), (k.hx + 12, k.hy + 17), (k.hx, k.hy + 23), (k.hx - 12, k.hy + 17)], 9, 2), m, contacto=.35)
def cejas_(m, g=1.): return lambda L, k: [L.dibuja(poligono(suave([(k.hx + d * 5, k.hy - 7), (k.hx + d * 16, k.hy - 19 * g), (k.hx + d * 56, k.hy - 34 * g), (k.hx + d * 58, k.hy - 25), (k.hx + d * 30, k.hy - 14), (k.hx + d * 8, k.hy + 1)]), 7, 1), m, contacto=.45) for d in (-1, 1)]
def barba_(m, l=70, n=7, trenza=None):
    """Barba espesa de mechones afilados."""
    def f(L, k):
        x, y = k.hx, k.hy
        for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)): o = i - (n - 1) / 2; L.dibuja(cadena([(x + o * 13, y + 36 - abs(o) * 7), (x + o * 13 - 2 * k.col, y + 40 + l * .5 - abs(o) * 7), (x + o * 8 - 9 * k.col, y + 40 + l * (1 - .13 * abs(o)))], 14, 2.5, .3), m, contacto=.35)
        [L.dibuja(cadena([(x + d * 2, y + 26), (x + d * 20, y + 28), (x + d * 38, y + 42)], 9, 3, .3), m, contacto=.4) for d in (-1, 1)]
        if trenza: [L.dibuja(capsula(x - 9 - 6 * k.col, y + 34 + l * q, x + 9 - 6 * k.col, y + 34 + l * q, 4.5), trenza, contacto=.3) for q in (.55, .72)]
    return f
def melena_(m, puntas=None, l=1., angs=((-150, 62, 17), (-30, 62, 17), (-128, 88, 20), (-52, 88, 20), (-106, 112, 23), (-74, 112, 23), (-90, 126, 24)), cae=0):
    """Pelo en mechones afilados; `puntas` los enciende."""
    def f(L, k):
        x, y = k.hx, k.hy; p = pulso(k)
        for i, (a, h, r) in enumerate(angs):
            h *= l; s = 6 * math.sin(TAU * (fase(k) + i * .23)) - 11 * k.col; b = polar(x, y - 22, a, 38); g = cae * (1 if math.cos(math.radians(a)) > 0 else -1); m1 = polar(*b, a + g * .4, h * .5); t = polar(*m1, a + g + s * 2.2, h * .55); c = L.pieza(cadena([b, m1, t], r, 1.5, .3), m, contacto=.35)
            if c and puntas: q = np.hypot(c.X - b[0], c.Y - b[1])[..., None] / h; c.C += (f32(puntas) - c.C) * ss(.62, 1.12, q) * min(1, .55 + .35 * p)
            L.pon(c)
    return f
CAE = ((-168, 128, 22), (-12, 128, 22), (-150, 124, 24), (-30, 124, 24), (176, 116, 18), (4, 116, 18))   # melena larga que cae a los lados
def yelmo(m, borde=None, tipo='T', luz=(255, 170, 40), cresta=None, cuernos=None, joya=None, alto=1.):
    """Casco de guerra. tipo: T, ranuras, barrotes, corinto, cubo o pico."""
    borde = borde or m
    def f(L, k):
        x, y = k.hx, k.hy
        if cresta: [L.dibuja(cadena([polar(x, y - 12, a, 50), polar(x, y - 12, a - 4 * k.col, 86), polar(x, y - 12, a - 12 * k.col, 116 * alto - 6 * abs(i - 3))], 12, 3, .3), cresta, contacto=.35) for i, a in enumerate((-138, -122, -106, -90, -74, -58, -42))]
        if cuernos: [cuerno(L, x + d * 50, y - 28, _a(d, -22), 104, 17, cuernos, -66 * d) for d in (-1, 1)]
        if tipo == 'cubo': h = L.pieza(poligono([(x - 56, y - 58), (x, y - 68), (x + 56, y - 58), (x + 58, y + 36), (x, y + 60), (x - 58, y + 36)], 26, 3), m)
        elif tipo == 'pico': h = L.pieza(funde(.2, elipse(x, y - 12, 60, 54), poligono([(x - 54, y - 6), (x + 54, y - 6), (x + 30, y + 40), (x, y + 72), (x - 30, y + 40)], 24, 2)), m)
        else: h = L.pieza(funde(.3, elipse(x, y - 10, 61, 57), poligono([(x - 58, y - 10), (x + 58, y - 10), (x + 48, y + 46), (x + 18, y + 60), (x - 18, y + 60), (x - 48, y + 46)], 22, 3)), m)
        N = (6, 5, 10)
        if tipo in ('T', 'corinto'): poli(h, [(x - 50, y - 20), (x - 6, y - 6), (x + 6, y - 6), (x + 50, y - 20), (x + 46, y + 8), (x + 13, y + 13), (x + 9, y + 60), (x - 9, y + 60), (x - 13, y + 13), (x - 46, y + 8)], N, .97)
        elif tipo == 'pico': poli(h, [(x - 48, y - 22), (x - 8, y - 2), (x + 8, y - 2), (x + 48, y - 22), (x + 40, y + 8), (x, y + 16), (x - 40, y + 8)], N, .97); [surco(h, [(x + d * (8 + i * 9), y + 26), (x + d * (5 + i * 6), y + 44 - i * 4)], 2.6, .9) for d in (-1, 1) for i in range(2)]
        else: poli(h, [(x - 50, y - 16), (x, y - 6), (x + 50, y - 16), (x + 48, y + 7), (x, y + 12), (x - 48, y + 7)], N, .97); [linea(h, [(x + q * 12, y + 22), (x + q * 11, y + 46)], 3, N, .9) for q in (-2, -1, 0, 1, 2)]
        if tipo == 'barrotes': [linea(h, [(x + q * 17, y - 18), (x + q * 17, y + 12)], 3, borde['med'], 1.) for q in (-2, -1, 0, 1, 2)]
        linea(h, [(x, y - 68), (x, y - 14)], 4.5, borde['med'], .9); [linea(h, [(x + d * 53, y - 24), (x + d * 24, y - 18), (x + d * 6, y - 8)], 3.6, borde['med'], .95) for d in (-1, 1)]
        joya and gema(L, x, y - 40, 1, joya); return h
    return f
def corona_(m, joya=None, n=5, alto=46, y=-42, w=58):
    """Corona de puas de guerra."""
    def f(L, k):
        x, yy = k.hx, k.hy + y
        for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)): o = (i - (n - 1) / 2) / ((n - 1) / 2); L.dibuja(poligono([(x + o * w - 11, yy + 4 - 7 * (1 - o * o)), (x + o * (w + 8), yy - alto * (1.12 - .34 * abs(o))), (x + o * w + 11, yy + 4 - 7 * (1 - o * o))], 7, 1), m, contacto=.35)
        L.dibuja(cadena([(x - w - 3, yy + 5), (x - w * .5, yy + 11), (x, yy + 13), (x + w * .5, yy + 11), (x + w + 3, yy + 5)], 9.5, 9.5), m, contacto=.45); joya and [gema(L, x + o * 32, yy + 12 - abs(o) * 3, 8 if not o else 5.5, joya, pulso(k)) for o in (-1, 0, 1)]
    return f
def cuernos_c(m, pares=((46, -40, -44, 98, 16, -60),)): return lambda L, k: [cuerno(L, k.hx + d * a, k.hy + b, _a(d, g), l, r, m, c * d) for a, b, g, l, r, c in pares for d in (-1, 1)]
def antes(cab, *fs):
    """Dibuja algo detras de la cabeza y luego la cabeza."""
    def f(L, k): [g(L, k) for g in fs]; return cab(L, k)
    return f

# ---------------------------------------------------------------- armas: f(L, P, k)
def _filo(c, k, pts, luz): c and luz and vena(c, pts, luz, (k.anim, k.t), 2.)
def espadon(filo=ACERO, guarda=BRONCE, luz=None, l=126, w=15, mango=CUERO):
    def f(L, P, k):
        L.dibuja(capsula(*P(-28), *P(18), 7), mango); [L.dibuja(capsula(*P(a, -7), *P(a + 4, 7), 2.8), guarda, contacto=.2) for a in (-16, -5, 6)]; L.dibuja(elipse(*P(-32), 10, 10), guarda)
        c = L.pieza(poligono([P(20, -w * .8), P(34, -w * 1.15), P(l - 26, -w), P(l, 0), P(l - 26, w), P(34, w * 1.15), P(20, w * .8)], w, .6), filo)
        if c: linea(c, [P(30, 0), P(l - 24, 0)], 3.2, (30, 32, 42), .5); [linea(c, [P(34, s * w * .8), P(l - 22, s * w * .7)], 1.2, (250, 252, 255), .7) for s in (-1, 1)]; _filo(c, k, [P(28), P(48, 3), P(66, -3), P(86, 3), P(l - 18)], luz); L.pon(c)
        L.dibuja(cadena([P(24, -28), P(17, -14), P(17, 14), P(24, 28)], 6.5, 6.5), guarda, contacto=.35); [L.dibuja(cono(*P(24, s * 27), math.degrees(math.atan2(P(1, s)[1] - P(0)[1], P(1, s)[0] - P(0)[0])), 17, 6.5), guarda, contacto=.2) for s in (-1, 1)]; luz and gema(L, *P(18), 7, luz, pulso(k))
    return f
def hacha(filo=ACERO, mango=CUERO, borde=BRONCE, luz=None, doble=True, l=98):
    def f(L, P, k):
        L.dibuja(capsula(*P(-52), *P(l + 10), 6.5, 6.5), mango); [L.dibuja(capsula(*P(a, -6), *P(a + 4, 6), 3), borde, contacto=.25) for a in (-44, -8, 6, 60)]
        for s in ((-1, 1) if doble else (1,)):
            c = L.pieza(poligono(suave([P(l - 24, s * 5), P(l - 40, s * 34), P(l - 34, s * 50), P(l - 2, s * 56), P(l + 28, s * 46), P(l + 28, s * 30), P(l + 6, s * 5)]), 12, .6), filo, contacto=.4)
            if c: linea(c, [P(l - 34, s * 45), P(l - 2, s * 50), P(l + 25, s * 41)], 1.8, (250, 252, 255), .8); _filo(c, k, [P(l - 8, s * 8), P(l - 14, s * 22), P(l + 2, s * 30), P(l - 4, s * 44)], luz); L.pon(c)
        L.dibuja(elipse(*P(l - 5), 13, 13), borde, contacto=.4); L.dibuja(cono(*P(l + 6), math.degrees(math.atan2(P(1)[1] - P(0)[1], P(1)[0] - P(0)[0])), 30, 8), borde, contacto=.3); luz and gema(L, *P(l - 5), 7, luz, pulso(k))
    return f
def mazo(cab=HIERRO, borde=BRONCE, mango=CUERO, luz=None, l=82, e=1., puas=None):
    def f(L, P, k):
        L.dibuja(capsula(*P(-34), *P(l), 7), mango); L.dibuja(elipse(*P(-38), 10, 10), borde); [L.dibuja(capsula(*P(a, -6), *P(a + 4, 6), 3), borde, contacto=.25) for a in (-20, -8, 4)]
        if puas: [L.dibuja(cono(*P(l + 18, s * 34 * e), math.degrees(math.atan2(P(0, s)[1] - P(0)[1], P(0, s)[0] - P(0)[0])), 28, 13), puas, contacto=.3) for s in (-1, 1)]
        c = L.pieza(poligono([P(l - 8, -38 * e), P(l - 8, 38 * e), P(l + 6, 44 * e), P(l + 36, 44 * e), P(l + 48, 38 * e), P(l + 48, -38 * e), P(l + 36, -44 * e), P(l + 6, -44 * e)], 16, 3), cab, contacto=.4)
        if c: surco(c, [P(l + 40, -30 * e), P(l + 26, -14 * e)], 2, .6); _filo(c, k, [P(l + 4, -30 * e), P(l + 24, -14 * e), P(l + 14, 6), P(l + 30, 30 * e)], luz); L.pon(c)
        [L.dibuja(capsula(*P(l - 8, s * 30 * e), *P(l + 48, s * 30 * e), 5), borde, contacto=.35) for s in (-1, 1)]
    return f
def lanza_(punta=ACERO, mango=CUERO, borde=BRONCE, luz=None, l=96, tri=False, tela=None):
    def f(L, P, k):
        L.dibuja(capsula(*P(-104), *P(l), 6.5), mango); [L.dibuja(capsula(*P(a, -7), *P(a, 7), 4), borde, contacto=.25) for a in (-100, -46, 40, l - 8)]
        if tela: L.dibuja(cadena([P(l - 12, 4), P(l - 34, 16), P(l - 58, 14 - 10 * k.col)], 9, 3), tela, contacto=.3); L.dibuja(cadena([P(l - 12, -4), P(l - 30, -16), P(l - 50, -18 - 10 * k.col)], 9, 3), tela, contacto=.3)
        for s in ((-1, 1) if tri else ()): L.dibuja(cadena([P(l - 2, 0), P(l + 6, s * 24), P(l + 40, s * 25)], 7, 5, .2), punta, contacto=.35); L.dibuja(cono(*P(l + 34, s * 25), math.degrees(math.atan2(P(1)[1] - P(0)[1], P(1)[0] - P(0)[0])), 28, 8), punta, contacto=.3)
        c = L.pieza(poligono([P(l - 4, -8), P(l + 12, -18), P(l + 56, 0), P(l + 12, 18), P(l - 4, 8)], 12, .6), punta, contacto=.35); c and linea(c, [P(l), P(l + 46)], 1.8, (250, 252, 255), .7); _filo(c, k, [P(l + 2), P(l + 14, 4), P(l + 26, -3), P(l + 42)], luz); L.pon(c)
    return f
def baculo(remate, mango=CUERO, borde=BRONCE, l=92, nudos=True):
    """remate(L, x, y, a, k): lo que corona el baculo."""
    def f(L, P, k):
        L.dibuja(cadena([P(-104), P(-40, 4), P(20, -4), P(l)], 7, 7), mango); nudos and [L.dibuja(capsula(*P(a, -7), *P(a, 7), 4), borde, contacto=.3) for a in (-96, -22, 26, l - 6)]; remate(L, *P(l + 14), math.degrees(math.atan2(P(1)[1] - P(0)[1], P(1)[0] - P(0)[0])), k)
    return f
def r_orbe(col, garra=BRONCE, r=17):
    return lambda L, x, y, a, k: ([cuerno(L, *polar(x, y, a + 180, 14), a + s * 62, r * 2.7, 6.5, garra, -s * 100) for s in (-1, 1)], gema(L, *polar(x, y, a, 8), r * (1 + .12 * pulso(k)), col, pulso(k)))
def r_calavera(luz, m=OSA, r=20): return lambda L, x, y, a, k: calavera(L, *polar(x, y, a, 8), r, m, luz, m)
def latigo_(m, luz=None, puas=None, n=8, paso=17):
    def f(L, P, k):
        L.dibuja(capsula(*P(-20), *P(18), 8), CUERO); p = [P(18 + i * paso, 11 * math.sin(i * 1.1 - k.t * 7 * (k.anim != 'idle') - TAU * fase(k)) * min(1, i / 2)) for i in range(n)]; c = L.pieza(cadena(p, 8, 3), m); luz and c and vena(c, p, luz, (k.anim, k.t), 1.8); L.pon(c)
        if puas: [L.dibuja(cono(*p[i], math.degrees(math.atan2(p[i][1] - p[i - 1][1], p[i][0] - p[i - 1][0])) + s * 70, 16, 5), puas, contacto=.2) for i in range(2, n) for s in (-1, 1)]
    return f

# ---------------------------------------------------------------- bestia de cuatro patas, de frente y al acecho
def fiera4(nombre, titulo, piel, vientre, cabeza, aura, w=1., pata=None, unas=OSA, lomo=None, cola=None, pinta=None, sobre=None, atras=None, chispas=None, frente=None, peso=None, **otro):
    """cabeza(L, k) dibuja la cabeza completa centrada en k.hx, k.hy (y su boca con k.p['boca'])."""
    pata = pata or piel
    def dib(p, px, ss_):
        k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1], r=p['resp'], g=p['golpe'], col=p['cola'], p=p, w=62 * w); g = k.g; L = Lienzo(p, 330., 120. * w, px, ss_); k.L = L
        car, gol = max(-g, 0), max(g, 0); X, Y = 256, 250 - 3 * k.r + 16 * car - 6 * gol; k.S, k.hombros, k.by = 92 * w, Y - 46, Y; k.hx, k.hy = 256 + 2 * g, Y - 34 + 24 * car + 34 * gol; k.rx, k.ry = 63, 62; k.cuello = k.hy
        if atras: atras(L, k)
        if cola: cola(L, k)
        for d in (-1, 1):    # patas traseras
            x = X + d * 74 * w; c = L.pieza(funde(.3, elipse(x, 318, 40, 56, d * -10), capsula(x + d * 12, 350, x + d * 18, 408, 24, 16)), osc(pata, .7)); c and relieve(c, elipse(x + d * 6, 316, 22, 42, d * -12), .8); L.pon(c); _zarpa(L, x + d * 20, 416, d, osc(pata, .75), unas, 22)
        c = L.pieza(funde(.35, elipse(X, Y + 34, 96 * w, 76), *[elipse(X + d * 62 * w, Y - 4, 52 * w, 54) for d in (-1, 1)]), piel)
        if c:
            mancha(c, X, Y + 78, 58 * w, 50, vientre['med'], .8, .5)
            for d in (-1, 1): relieve(c, elipse(X + d * 60 * w, Y - 8, 40 * w, 40, d * 14), 1.); relieve(c, elipse(X + d * 30 * w, Y + 54, 28 * w, 30, d * 12), .9); aura and vena(c, [(X + d * 84 * w, Y + 16), (X + d * 66 * w, Y + 30), (X + d * 74 * w, Y + 48), (X + d * 54 * w, Y + 64)], aura, (k.anim, k.t), 2.)
            pinta and pinta(c, k); L.pon(c)
        lomo and lomo(L, k)
        for d in (-1, 1):    # patas delanteras; la derecha lanza el zarpazo
            sx, sy = X + d * 80 * w, Y + 6; fx, fy = X + d * 88 * w, 412; cx, cy = X + d * 100 * w, 338
            if d > 0: fx += (330 - fx) * gol + 50 * car; fy += (352 - fy) * gol - 226 * car; cx += (366 - cx) * gol + 44 * car; cy += (278 - cy) * gol - 84 * car
            c = L.pieza(funde(.25, elipse(sx, sy, 42 * w, 46), capsula(sx, sy + 10, cx, cy, 34 * w, 25), elipse(cx, cy, 25, 26), capsula(cx, cy, fx, fy - 6, 25, 17)), pata, contacto=.45)
            if c: u = math.degrees(math.atan2(fy - cy, fx - cx)); relieve(c, elipse(sx + d * 2, sy - 4, 34 * w, 34), 1.); relieve(c, elipse((sx * .4 + cx * .6), (sy * .4 + cy * .6), 27, 17, math.degrees(math.atan2(cy - sy, cx - sx))), .9); [relieve(c, elipse(*polar((cx * 2 + fx) / 3, (cy * 2 + fy) / 3, u + 90, s * 10), 25, 9, u), .8) for s in (-1, 1)]; aura and vena(c, [(sx + d * 8, sy - 6), (sx + d * 18, sy + 18), (cx - d * 6, cy - 22), (cx + d * 4, cy), ((cx + fx) / 2, (cy + fy) / 2)], aura, (k.anim, k.t), 2.); L.pon(c)
            if d > 0 and abs(g) > .25: mano_garra(L, fx, fy, 90 if g > 0 else -70, pata, unas, 1, 2.0)
            else: _zarpa(L, fx, fy + 4, d, pata, unas, 27)
        if k.anim == 'attack': f_ = kf(k.t, (.46, 0), (.54, 1), (.60, 1), (.72, 0)); f_ > .02 and [L.estela(X + 70, Y, 118 - i * 17, 128 - i * 17, -40, 62, (255, 250, 236), f_ * .85) for i in range(3)]
        sobre and sobre(L, k); cabeza(L, k); frente and frente(L, k)
        if chispas and k.anim in ('damage', 'death'): L.particulas(gotas(k.t, .03, 7, 380, 5, 240, r0=8, abre_y=70, abre_x=80), chispas)
        L.ancla(L.fijo(k.hx, k.hy - 58), (256, Y), 46, 1.15); return L.imagen(), L.sombra()
    alta(nombre, titulo, dibuja=dib, pose_=pose_ataque(pose_suave, 'zarpa', True), **otro)
    if peso: CATALOGO[nombre].PESO = peso
def _zarpa(L, x, y, d, m, unas, r=26):
    L.dibuja(funde(.25, elipse(x, y, r, r * .55), *[elipse(x + q * r * .62, y + 6, r * .38, r * .36) for q in (-1, 0, 1)]), m, contacto=.4); [L.dibuja(cono(x + q * r * .66, y + 8, 62 + (1 - q) * 28, r * .62, r * .17), unas, contacto=.2) for q in (-1, 0, 1)]
def cab_bestia(m, claro, hocico=1., orejas=None, luz=None, ojo=(255, 190, 40), melena=None, pinta=None, cuernos=None, lengua=(150, 40, 50), dientes=OSA, nariz=(20, 16, 20), ancho=1.):
    """Cabeza de fiera de frente: hocico articulado, colmillos y ojos encendidos."""
    def f(L, k):
        x, y = k.hx, k.hy; ab = max(k.p['boca'], .20); melena and melena(L, k); cuernos and cuernos(L, k); orejas and orejas(L, k)
        h = L.pieza(funde(.35, elipse(x, y - 14, 60 * ancho, 46), elipse(x, y + 12, 50 * ancho, 38)), m, contacto=.5)
        if h:
            for d in (-1, 1): h.C *= (1 - .74 * ss(1.4, .5, np.hypot((h.X - x - d * 29) / 23, (h.Y - y + 14) / 15)))[..., None]; relieve(h, elipse(x + d * 38 * ancho, y + 8, 19, 14, d * -24), 1.)
            pinta and pinta(h, k); ojos(h, x, y - 13, 29, k.p, 1., None, ojo, 10.5, tinta=ojo); L.pon(h)
        for d in (-1, 1): L.dibuja(poligono(suave([(x + d * 5, y - 14), (x + d * 18, y - 32), (x + d * 56, y - 47), (x + d * 58, y - 35), (x + d * 32, y - 25), (x + d * 9, y - 7)]), 8, 1), osc(m, .7), contacto=.45)
        w = 34 * hocico; j = y + 32 + 34 * ab; L.dibuja(funde(.3, elipse(x, j + 5, w * .72, 15), elipse(x, j - 8, w * .92, 14)), osc(claro, .8), contacto=.45); c = L.pieza(elipse(x, y + 28 + 17 * ab, w * .84, 9 + 22 * ab), dict(M(54, 10, 18), brillo=0), contacto=0, volumen=-.4)
        if c: mancha(c, x, y + 38 + 24 * ab, w * .5, 9 + 6 * ab, lengua, .9, .3); luz and brilla(c, x, y + 26 + 17 * ab, 26, luz, 1.2 * ab); L.pon(c)
        for q in (-.62, -.26, .26, .62): L.dibuja(cono(x + q * w, j + 2 - 4 * abs(q), -90, (13 if abs(q) < .5 else 20) + 10 * ab, 5), dientes, contacto=.15)
        c = L.pieza(funde(.35, capsula(x, y - 16, x, y + 8, 17, 23 * hocico), elipse(x - w * .46, y + 20, w * .60, 16), elipse(x + w * .46, y + 20, w * .60, 16)), claro, contacto=.45)
        if c: [surco(c, [(x + d * 7, y - 4 + i * 7), (x + d * 20, y - 9 + i * 7)], 1.8, .55) for i in range(3) for d in (-1, 1)]; surco(c, [(x, y + 12), (x, y + 32)], 1.8, .7); [mancha(c, x + d * (w * .4 + i * 5), y + 20 + (i % 2) * 5, 1.6, 1.6, (30, 20, 24), .8) for d in (-1, 1) for i in range(3)]; L.pon(c)
        L.dibuja(funde(.3, elipse(x, y + 6, 13 * hocico, 9), elipse(x, y + 13, 7, 6)), M(*nariz, 'gel'), contacto=.3)
        for q, l in ((-.74, 30), (-.34, 13), (.34, 13), (.74, 30)): L.dibuja(cono(x + q * w, y + 29, 90, l, 6), dientes, contacto=.15)
    return f
def orejas_(m, dentro, a=-58, l=58, r=21, x0=40, y0=-34): return lambda L, k: [(L.dibuja(poligono(suave([polar(k.hx + d * x0, k.hy + y0, _a(d, a) + 90, r), polar(k.hx + d * x0, k.hy + y0, _a(d, a), l), polar(k.hx + d * x0, k.hy + y0, _a(d, a) - 90, r)], 3), 12, 1), m, contacto=.35), L.dibuja(poligono(suave([polar(k.hx + d * x0, k.hy + y0, _a(d, a) + 90, r * .5), polar(k.hx + d * x0, k.hy + y0, _a(d, a), l * .78), polar(k.hx + d * x0, k.hy + y0, _a(d, a) - 90, r * .5)], 3), 7), dentro, contacto=0, volumen=-.5)) for d in (-1, 1)]
def collar4(m, borde, joya=None, puas=None):
    """Collar de guerra para bestias."""
    def f(L, k):
        x, y = k.hx, k.hy + 62; L.dibuja(cadena([(x - 62, y - 26), (x - 34, y + 2), (x, y + 10), (x + 34, y + 2), (x + 62, y - 26)], 11, 11), m, contacto=.45); [L.dibuja(cono(x + q * 22, y + 12 - q * q * 6, 90 - q * 20, 26, 8), puas or borde, contacto=.3) for q in (-2, -1, 1, 2)]; joya and gema(L, x, y + 12, 12, joya, pulso(k), borde)
    return f
def espinas(m, n=7, l=48, ancho=1., luz=None):
    """Cresta de espinas sobre el lomo de una bestia."""
    def f(L, k):
        for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
            o = (i - (n - 1) / 2) / ((n - 1) / 2); x, y, a = 256 + o * 86 * ancho, k.by - 48 + 22 * o * o, -90 + o * 42 - 5 * k.col; h = l * (1 - .35 * abs(o)); c = L.pieza(cono(x, y, a, h, 13), m, contacto=.35)
            if c and luz: w = ss(.6, 0, np.hypot(c.X - x, c.Y - y)[..., None] / h); c.C += (f32(luz) - c.C) * w * min(1, .4 + .5 * pulso(k))
            L.pon(c)
    return f
__all__ = [n for n in dict(globals()) if not n.startswith('__')]   # tambien los ayudantes con guion bajo
