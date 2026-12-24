"""Cuerpos configurables: `persona` (gente, espiritus, brutos) y `cosa` (objetos con cara).

Cada enemigo del catalogo es una llamada a `alta(nombre, ...)`. Los ganchos reciben `k`, con las
medidas del cuadro: hx, hy (cabeza), ty (torso), w (medio ancho), r (respiracion), g (golpe), col (retraso), anim, t.
"""
from types import SimpleNamespace as NS
import motor
from partes import *

CATALOGO = {}
def M(r, g, b, tipo='piel'): return material((r, g, b), tipo)
def T_(r, g, b): return material((r, g, b), 'tela')
def Me(r, g, b): return material((r, g, b), 'metal')
ORO, ACERO, MADERA, NEGRO, BLANCO = Me(240, 188, 62), Me(178, 196, 210), T_(132, 86, 50), T_(44, 42, 56), T_(238, 238, 236)
CARNE, MORENA, OSCURA = M(238, 186, 144), M(196, 132, 88), M(142, 88, 60)
osc = lambda m, q=.6: dict(m, med=m['med'] * q, osc=m['osc'] * q, cla=m['cla'] * (q + .1))

def pose_flota(anim, t):
    p = pose_suave(anim, t)
    if anim == 'idle': p['alto_y'] = 14 + 6 * math.sin(TAU * t / 2)
    elif anim == 'attack': p['alto_y'] += 14
    elif anim == 'damage': p['alto_y'] = 14
    else: p.update(giro=0., alto_y=kf(t, (0, 14), (.4, 26), (1., 0)), est=kf(t, (0, 1), (.08, .88), (.24, 1.06), (.5, 1.08), (.8, .7), (1.1, .22), (1.7, .16)), lag=p['lag'] * .8)
    return p
def pose_suave(anim, t):
    """Attack y damage terminan justo donde empieza idle; para capas u objetos que delatan el salto."""
    p = pose(anim, t)
    if anim in ('attack', 'damage'):
        i = pose('idle', 0.); fin = DURACION[anim] - 1 / 30; w = kf(t, (fin * .6, 0), (fin, 1))
        for c in ('lag', 'cola'): p[c] += (i[c] - p[c]) * w
    return p
def pose_cosa(anim, t):
    p = pose(anim, t); p['lag'] *= .75; return p

# ---------------------------------------------------------------- cara
def ojo_luz(c, x, y, d, p, luz, q=9.):
    """Ojo que brilla en la oscuridad."""
    if p['muerto'] > .5 or p['apretado'] > .5: return c.ojo(x, y, d, p, q / 17, tinta=luz)
    q = q * (1 + .05 * math.sin(motor.MOMENTO[1] * TAU) + .25 * p['enojo']); rx, ry = q * 1.75, max(1.4, q * 1.05 * p['ojo']); u = (c.X - x) / rx; v = np.sqrt(c01(1 - u * u))
    sup = y - ry * (.18 + .62 * u * d); inf = y + ry * .80 * v; m = np.minimum(c01(c.Y - sup + .5), c01(inf - c.Y + .5)) * (np.abs(u) < 1)
    c.suma(luz, np.exp(-(np.hypot((c.X - x) / 1.3, c.Y - y) / q / 1.5) ** 2) * .42); c.mezcla(luz, m); c.mezcla((255, 255, 244), m * ss(.75, .15, np.abs(u)) * ss(.9, .2, np.abs(c.Y - y - ry * .15) / ry) * .85)
def ojos(c, x, y, sep, p, e=1., cejas=None, luz=None, q=9., **o):
    for d in (-1, 1):
        if luz: ojo_luz(c, x + d * sep, y, d, p, luz, q * e)
        else:
            c.ojo(x + d * sep, y, d, p, e, **o)
def mancha(c, x, y, rx, ry, color, a=1., suave=.12): c.mezcla(color, ss(1 + suave, 1 - suave, np.hypot((c.X - x) / rx, (c.Y - y) / ry)) * a); return c
def linea(c, pts, g, color, a=1.):
    m = np.maximum.reduce([c.segmento(*q, *w, g) for q, w in zip(pts, pts[1:])]); c.mezcla(color, m * a); return c
def brilla(c, x, y, r, luz, a=.6): c.suma(luz, np.exp(-(np.hypot(c.X - x, c.Y - y) / r) ** 2) * a); return c
def poli(c, pts, color, a=1.):
    c.mezcla(color, ss(-.12, .12, poligono(pts, 8).f(c.X, c.Y)[0]) * a); return c
def estrella(x, y, r, n=5, r2=.45, ang=-90): return [polar(x, y, ang + i * 180 / n, r if i % 2 == 0 else r * r2) for i in range(2 * n)]
def rayo(x, y, e): return [(x + a * e, y + b * e) for a, b in ((4, -26), (-14, 4), (-2, 4), (-7, 26), (15, -7), (3, -7), (12, -26))]
def rombo(x, y, a, b): return [(x, y - b), (x + a, y), (x, y + b), (x - a, y)]
def corazon(x, y, r): return funde(.3, capsula(x - r * .45, y - r * .2, x, y + r * .7, r * .5, r * .12), capsula(x + r * .45, y - r * .2, x, y + r * .7, r * .5, r * .12))
def engrane(L, x, y, r, a, mat=ORO, n=8):
    L.dibuja(funde(.05, elipse(x, y, r * .78, r * .78), *[capsula(*polar(x, y, a + i * 360 / n, r * .5), *polar(x, y, a + i * 360 / n, r * .92), r * .16) for i in range(n)]), mat, volumen=.3); L.dibuja(elipse(x, y, r * .3, r * .3), osc(mat, .4), volumen=.3, contacto=.1)
def nota(L, x, y, e, mat): L.dibuja(elipse(x, y, 11 * e, 8 * e, -20), mat, contacto=.1); L.dibuja(capsula(x + 9 * e, y - 2 * e, x + 9 * e, y - 40 * e, 2.6 * e), mat, contacto=.1); L.dibuja(capsula(x + 9 * e, y - 40 * e, x + 22 * e, y - 26 * e, 4 * e, 2.4 * e), mat, contacto=.1)
def llama(L, x, y, r, t, base=(255, 120, 30)):
    s = 4 * math.sin(t * TAU * 2); L.dibuja(funde(.4, elipse(x, y, r, r), capsula(x, y, x + s, y - r * 2.1, r * .8, r * .1)), material(base, 'gel'), contacto=0); L.dibuja(funde(.4, elipse(x, y + r * .15, r * .55, r * .6), capsula(x, y, x + s * .6, y - r * 1.15, r * .45, r * .08)), material((255, 232, 120), 'gel'), contacto=0)
def fase(k, n=1): return (k.t / DURACION[k.anim] * n) % 1
def flotan(L, k, dib, pts, n=1):
    """Objetos que levitan alrededor: dib(L, x, y, i)."""
    for i, (x, y) in enumerate(pts): dib(L, x + 3 * k.col, y + 6 * math.sin(TAU * (fase(k, n) + i * .29)), i)

# ---------------------------------------------------------------- sombreros
def g_ala(L, k, m, cinta=NEGRO, alto=46, ala=92, w=50, dy=0):
    x, y = k.hx, k.hy - k.ry * .62 + dy; L.dibuja(elipse(x, y, ala, 17), m, volumen=.5); L.dibuja(poligono([(x - w, y), (x - w * .86, y - alto), (x + w * .86, y - alto), (x + w, y)], 26, 5), m, contacto=.25); L.dibuja(poligono([(x - w - 1, y - 1), (x - w * .97, y - 13), (x + w * .97, y - 13), (x + w + 1, y - 1)], 7, 3), cinta, contacto=.15)
def g_copa(L, k, m, cinta): g_ala(L, k, m, cinta, 84, 80, 48)
def g_corona(L, k, m=ORO, gemas=((226, 50, 60), (60, 130, 230), (50, 180, 100)), e=1., dy=0):
    x, y = k.hx, k.hy - k.ry * .74 + dy; q = [(-52, 0), (-58, -42), (-33, -20), (-18, -54), (0, -24), (18, -54), (33, -20), (58, -42), (52, 0)]; L.dibuja(poligono([(x + a * e, y + b * e) for a, b in q], 10, 3), m)
    for i, a in enumerate((-30, 0, 30)): L.dibuja(elipse(x + a * e, y - 8 * e, 6.5 * e, 6.5 * e), material(gemas[i % len(gemas)], 'gel'), contacto=.2)
def g_plumas(L, k, cols, banda=ORO, largo=62, abre=16, r=10):
    n = len(cols); x, y = k.hx, k.hy - k.ry * .66
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)): q = i - (n - 1) / 2; L.dibuja(funde(.3, capsula(x + q * 12, y, *polar(x + q * 12, y, -90 + q * abre - 5 * k.col, largo - abs(q) * 5), r * .7, r)), cols[i], contacto=.25)
    if banda: L.dibuja(capsula(x - 57, y + 8, x + 57, y + 8, 9), banda)
def g_banda(L, k, m, dy=0): c = L.pieza(elipse(k.hx, k.hy, k.rx + 2, k.ry + 2), m, contacto=0); c.A = c.A * c01(9 - np.abs(c.Y - (k.hy - k.ry * .52 + dy) - ((c.X - k.hx) / 30) ** 2) + .5); L.pon(c)
def g_boina(L, k, m): L.dibuja(funde(.4, elipse(k.hx - 6, k.hy - k.ry * .72, 72, 24, -6), elipse(k.hx - 26, k.hy - k.ry * .86, 46, 22)), m); L.dibuja(capsula(k.hx - 14, k.hy - k.ry - 12, k.hx - 10, k.hy - k.ry - 24, 4), m)
def g_gorra(L, k, m, d=-1): L.dibuja(poligono([(k.hx + a, k.hy - k.ry * .42 + b) for a, b in ((-72, 0), (-66, -36), (-34, -58), (34, -58), (66, -36), (72, 0))], 30, 4), m); L.dibuja(elipse(k.hx + d * 66, k.hy - k.ry * .40, 46, 11, d * 6), m)
def g_quepis(L, k, m, banda=ORO): x, y = k.hx, k.hy - k.ry * .60; L.dibuja(poligono([(x - 56, y), (x - 66, y - 46), (x + 66, y - 46), (x + 56, y)], 22, 4), m); L.dibuja(capsula(x - 54, y - 6, x + 54, y - 6, 6), banda, contacto=.15); L.dibuja(elipse(x, y + 5, 56, 11), NEGRO, volumen=.5); L.dibuja(poligono(estrella(x, y - 28, 11), 4), banda, contacto=.15)
def g_punta(L, k, m, banda=ORO, alto=106): x, y = k.hx, k.hy - k.ry * .60; L.dibuja(elipse(x, y, 86, 16), m, volumen=.5); L.dibuja(funde(.2, capsula(x, y - 8, x + 4 - 6 * k.col, y - alto * .6, 48, 20), capsula(x + 4 - 6 * k.col, y - alto * .6, x + 14 - 16 * k.col, y - alto, 20, 5)), m, contacto=.2); L.dibuja(capsula(x - 47, y - 5, x + 47, y - 5, 7), banda, contacto=.15); L.dibuja(elipse(x + 14 - 16 * k.col, y - alto - 6, 9, 9), banda, contacto=.15)
def g_casco(L, k, m, visor=(20, 22, 34), penacho=None):
    if penacho: L.dibuja(cadena(curva(k.hx, k.hy - k.ry + 4, -80 - 14 * k.col, 92, 130, 6), 17, 7), penacho)
    c = L.pieza(funde(.5, elipse(k.hx, k.hy - 6, k.rx + 6, k.ry + 5), elipse(k.hx, k.hy + 26, k.rx - 8, 42)), m); mancha(c, k.hx, k.hy + 2, k.rx - 14, 25, visor); linea(c, [(k.hx, k.hy - k.ry - 8), (k.hx, k.hy - 26)], 4, m['cla'], .5)
    for d in (-1, 1): mancha(c, k.hx + d * (k.rx - 6), k.hy + 30, 4, 4, m['osc'], .8)
    return c
# ---------------------------------------------------------------- pelo y barba
def p_corto(L, k, m): L.dibuja(funde(.4, *[elipse(k.hx + a, k.hy - k.ry * b, rr, rr * .72) for a, b, rr in ((-46, .60, 30), (-16, .86, 36), (22, .86, 36), (50, .60, 28))]), m, contacto=.3)
def p_largo(L, k, m, largo=110): 
    for d in (-1, 1): L.dibuja(funde(.4, capsula(k.hx + d * 40, k.hy - 34, k.hx + d * 66 - 5 * k.col, k.hy + 20, 34, 26), capsula(k.hx + d * 66 - 5 * k.col, k.hy + 20, k.hx + d * 62 - 16 * k.col, k.hy + largo, 26, 11)), m)
def p_flequillo(L, k, m): L.dibuja(funde(.4, *[elipse(k.hx + d * 30, k.hy - k.ry * .78, 44, 25, d * 26) for d in (-1, 1)]), m, contacto=.28)
def barba(L, k, m, largo=62, w=46): L.dibuja(funde(.45, elipse(k.hx, k.hy + k.ry * .66, w, 24), capsula(k.hx, k.hy + k.ry * .7, k.hx - 9 * k.col, k.hy + k.ry * .7 + largo, w * .7, 7)), m, contacto=.3)
def bigote(L, k, m, w=34, dy=0):
    for d in (-1, 1): L.dibuja(cadena([(k.hx + d * 3, k.hy + 22 + dy), (k.hx + d * w * .6, k.hy + 25 + dy), (k.hx + d * w * 1.15, k.hy + 14 + dy)], 7.5, 2), m, contacto=.25)
def lentes(L, k, m=NEGRO, r=25, sep=30, dy=-4):
    for d in (-1, 1): L.dibuja(aro(k.hx + d * sep, k.hy + dy, r, 3.6), m, contacto=.1)
    L.dibuja(capsula(k.hx - sep + r, k.hy + dy, k.hx + sep - r, k.hy + dy, 3), m, contacto=.1)
def aro(x, y, r, g, ry=None):
    ry = ry or r
    return Forma((x - r - g * 2, y - ry - g * 2, x + r + g * 2, y + ry + g * 2), lambda X, Y: (1 - ((np.hypot((X - x) / r, (Y - y) / ry) - 1) * min(r, ry) / g) ** 2, np.float32(g)))
# ---------------------------------------------------------------- lo que llevan en la mano: f(L, P, k); P(l, d) = punto a lo largo del mango
def a_espada(filo=ACERO, puno_=ORO, largo=100, w=9): return lambda L, P, k: (L.dibuja(capsula(*P(-20), *P(16), 6), MADERA), L.dibuja(poligono([P(18, -w), P(largo - 16, -w), P(largo, 0), P(largo - 16, w), P(18, w)], w, 1), filo), L.dibuja(capsula(*P(18, -18), *P(18, 18), 5.5), puno_, contacto=.25), L.dibuja(elipse(*P(-23), 8, 8), puno_))
def a_baston(orbe=None, mango=MADERA, largo=92, r=15): return lambda L, P, k: (L.dibuja(capsula(*P(-92), *P(largo), 6.5, 6), mango), orbe and (L.dibuja(elipse(*P(largo + 8), r, r), material(orbe, 'gel'), contacto=.2)))
def a_martillo(cab=ACERO, e=1.): return lambda L, P, k: (L.dibuja(capsula(*P(-24), *P(74), 6.5), MADERA), L.dibuja(poligono([P(62, -30 * e), P(62, 30 * e), P(62 + 34 * e, 30 * e), P(62 + 34 * e, -30 * e)], 12, 3), cab))
def a_pico(L, P, k): L.dibuja(capsula(*P(-26), *P(78), 6.5), MADERA); L.dibuja(funde(.2, capsula(*P(80, 0), *P(66, 46), 10, 3), capsula(*P(80, 0), *P(66, -46), 10, 3)), ACERO)
def a_antorcha(L, P, k): L.dibuja(capsula(*P(-24), *P(46), 7, 10), MADERA); llama(L, *P(60), 17, k.t)
def a_guitarra(L, P, k):
    b = T_(206, 132, 62); L.dibuja(capsula(*P(-20), *P(48), 6.5), osc(b, .5)); L.dibuja(capsula(*P(-24), *P(-38), 9), osc(b, .4)); c = L.pieza(funde(.3, elipse(*P(62), 25, 25), elipse(*P(94), 33, 33)), b, volumen=.5)
    if c: mancha(c, *P(72), 9, 9, (50, 28, 18)); [linea(c, [P(30, q), P(104, q)], .7, (250, 240, 210), .9) for q in (-3, 0, 3)]; L.pon(c)
def a_llave(L, P, k): L.dibuja(aro(*P(78), 17, 6), ORO); L.dibuja(capsula(*P(-14), *P(62), 6), ORO); [L.dibuja(capsula(*P(q), *P(q, 16), 5), ORO, contacto=.1) for q in (0, 14)]
def a_canon(m, luz): return lambda L, P, k: (L.dibuja(capsula(*P(-26), *P(30), 17), osc(m, .55)), L.dibuja(capsula(*P(28), *P(66), 11), osc(m, .4)), L.dibuja(elipse(*P(66), 11, 11), material(luz, 'gel'), contacto=.1), k.anim == 'attack' and .54 < k.t < .74 and L.dibuja(poligono(estrella(*P(86), 34 * kf(k.t, (.54, .4), (.6, 1), (.74, .1)), 7, .4, k.t * 300), 12), material((255, 214, 90), 'gel'), contacto=0))
def a_tijeras(L, P, k): [(L.dibuja(poligono([P(14, 0), P(92, q * 24 * (1.2 - abs(k.g))), P(20, q * 11)], 6, 1), ACERO), L.dibuja(aro(*P(-6, -q * 11), 10, 4), osc(ACERO, .5))) for q in (-1, 1)]
def a_frasco(col): return lambda L, P, k: (L.dibuja(elipse(*P(34), 23, 23), material(col, 'gel')), L.dibuja(capsula(*P(4), *P(16), 10), material((206, 230, 236), 'gel')), L.dibuja(capsula(*P(-4), *P(0), 10), MADERA))
def a_libro(col): return lambda L, P, k: (L.dibuja(poligono([P(-6, -30), P(44, -30), P(44, 30), P(-6, 30)], 7, 2), T_(*col)), L.dibuja(poligono([P(0, -25), P(40, -25), P(40, 25), P(0, 25)], 5, 0), T_(246, 238, 214), contacto=0), L.dibuja(capsula(*P(-6, 0), *P(44, 0), 2.5), T_(*col), contacto=.2))
def a_spray(L, P, k): L.dibuja(capsula(*P(-14), *P(28), 15), ACERO); L.dibuja(capsula(*P(-2), *P(12), 15.5), M(52, 214, 190), contacto=0); L.dibuja(capsula(*P(40), *P(46), 9), M(255, 62, 142))
def a_orbe(luz): return lambda L, P, k: L.dibuja(elipse(*P(26 + 8 * abs(k.g)), 15 + 7 * abs(k.g), 15 + 7 * abs(k.g)), material(luz, 'gel'), contacto=.1)
def a_lanza(punta=ORO, mango=MADERA): return lambda L, P, k: (L.dibuja(capsula(*P(-86), *P(80), 6), mango), L.dibuja(poligono([P(76, -13), P(118, 0), P(76, 13)], 9, 1), punta))
def a_latigo(m=MADERA): return lambda L, P, k: (L.dibuja(capsula(*P(-14), *P(16), 7), m), L.dibuja(cadena([P(16 + i * 17, 9 * math.sin(i * 1.1 - k.t * 9)) for i in range(6)], 5, 1.6), m))

# cada ataque: brazo del golpe y brazo contrario, (hombro, codo) en reposo, cargado y al golpear. El contrario se refleja.
def tiros(): import tiros as m; return m   # flechas y hechizos; se carga al usarlo porque depende de este modulo
ATAQUES = dict(tajo=(((72, 42), (-26, -88), (52, 38)), ((54, 104), (48, 96), (66, 84))),
               zarpa=(((56, 104), (-34, -96), (98, 156)), ((54, 104), (70, 86), (34, 62))),
               puno=(((78, -84), (112, -62), (100, 160)), ((78, -92), (76, -100), (88, -64))),
               aplasta=(((56, 104), (-62, -100), (84, 100)),) * 2, aliento=(((56, 104), (74, 128), (22, 58)),) * 2, salto=(((56, 104), (-48, -88), (72, 100)),) * 2)
def ataque_de(c):
    """El golpe sale de la anatomia: arma, cuerpo enorme, garras, una pierna o punos."""
    if c.ataque: return c.ataque
    if c.arma: return 'tajo'
    if c.una_pierna or c.brazos is None and c.tipo == 'cosa': return 'salto'
    if c.cuerpo == 'bruto': return 'aplasta'
    return 'zarpa' if c.garras else 'puno'
def _angulos(k, c, otro):
    if c.tiro: return tiros().angulos(k, c, otro)
    a, b, z = (c.angulos or ATAQUES[ataque_de(c)])[otro]; g = k.g; v = b if g < 0 else z; r = 2 * k.r; return tuple(m + (n - m) * abs(g) + r for m, n in zip(a, v))
def _brazo_arma(L, k, sx, sy, c, r):
    g = k.g; at = ataque_de(c); a1, a2 = _angulos(k, c, 0); ar = c.ang + ((118 if c.arma else 40) if g >= 0 else 50) * g if not c.tiro else tiros().giro_arma(k, c)
    if k.anim == 'death': ar -= 30 * c01((k.t - .5) / .4)
    A, B = (72, 70) if c.tipo != 'cosa' else (56, 54); cx, cy = polar(sx, sy, a1, A); mx, my = polar(cx, cy, a2, B); P = lambda l, d=0.: polar(*polar(0, 0, ar, l), ar + 90, d); E = 1.18 if c.cuerpo == 'bruto' or c.tipo == 'cosa' else 1.3; f_ = kf(k.t, (.46, 0), (.54, 1), (.60, 1), (.72, 0)) if k.anim == 'attack' else 0
    if c.tiro: v = P(*c.tiro[3].get('punta', (106, 0) if at == 'hechizo' else (0, 30))); k.punta = (mx + E * v[0], my + E * v[1])
    if at == 'puno' and g > 0:   # el puno viene hacia el jugador: brazo en escorzo
        ex, ey = 256 + 16, sy + (c.puno_y or 52); cx, cy = cx + (sx - 4 - cx) * g, cy + (sy + 44 - cy) * g; mx, my = mx + (ex - mx) * g, my + (ey - my) * g; R = 27 + (c.puno_r or 24) * g
        if f_ > .05: (c.impacto or destello_)(L, mx, my, (R + 50) * f_)
        r3 = r[2] + (R * .74 - r[2]) * g; b = L.pieza(funde(.25, elipse(sx, sy, r[0] * 1.18, r[0] * 1.12), capsula(sx, sy, cx, cy, r[0], r[1] * 1.1), capsula(cx, cy, mx, my, r[1] * 1.1, r3)), c.manga)
        if b:
            u, v = math.degrees(math.atan2(cy - sy, cx - sx)), math.degrees(math.atan2(my - cy, mx - cx)); q = lambda f: (cx + (mx - cx) * f, cy + (my - cy) * f)
            relieve(b, elipse(*polar(sx, sy, u, r[0] * .3), r[0] * 1.2, r[0] * .9, u)); [relieve(b, elipse(*polar(*q(.34), v + 90, d * r[1] * .62), r[1] * 1.5, r[1] * .62, v)) for d in (-1, 1)]
            if c.aura is not False: vena(b, [(sx + 6, sy - 8), (sx + 14, sy + 10), (cx - 4, cy - 10), (cx + 6, cy + 4), polar(*q(.3), v + 90, 8), polar(*q(.55), v + 90, -7), q(.8)], c.aura, motor.MOMENTO)
            L.pon(b)
        (c.guante or puno)(L, mx, my, 90, c.mano, R); return
    if k.anim == 'attack' and c.arma and c.estela and not c.tiro:
        px_, py_ = polar(mx, my, ar, 96 * E); dx, dy = px_ - sx, py_ - sy; R = min(205, math.hypot(dx, dy)); f = math.degrees(math.atan2(dy, dx)); L.estela(sx, sy, R * .62, R, max(-88, f - 100), f, c.estela, f_ * .6)
    brazo_fiero(L, sx, sy, cx, cy, mx, my, r, c, 1)
    if c.arma: L.local(0, 0, mx, my, E); c.arma(L, P, k); L.local()
    if c.garras and not c.arma: mano_garra(L, mx, my, a2, c.mano if c.mano else c.piel, c.garras, 1, c.dedos)
    else: (c.guante or puno)(L, mx, my, ar + 90 if c.arma else a2, c.mano, 27 if c.tipo != 'cosa' else 22)
    if at == 'zarpa' and f_ > .02:   # tres surcos en el aire
        R = math.hypot(mx - sx, my - sy) + 16; f = math.degrees(math.atan2(my - sy, mx - sx))
        for i in range(3): L.estela(sx, sy, R - 7 - i * 17, R + 3 - i * 17, f - 92, f + 6, c.estela or (255, 250, 236), f_ * .85)
def destello_(L, x, y, r):
    q = L.pieza(poligono(estrella(x, y, r, 9, .60, 12), 12), BLANCO, contacto=0)
    if q: u = np.hypot(q.X - x, q.Y - y)[..., None] / r; q.C[:] = f32((255, 250, 226)) * (1 - c01(u)) + f32((255, 186, 74)) * c01(u); L.pon(q, .92)
def polvo(L, k, c):
    """Lo que levanta un golpe contra el suelo."""
    if k.anim == 'attack' and ataque_de(c) in ('aplasta', 'salto'):
        L.particulas(gotas(k.t, .57, 9, 230, 9, SUELO - 6, g=420, r0=15, abre_x=96), T_(168, 156, 136)); L.particulas(gotas(k.t, .57, 6, 420, 4, SUELO - 8, g=1300, r0=8, abre_x=70), T_(92, 84, 80))
def brazo_fiero(L, sx, sy, cx, cy, mx, my, r, c, d):
    """Deltoides, biceps, triceps y antebrazo marcados."""
    qx, qy = cx + (mx - cx) * .30, cy + (my - cy) * .30; u = math.degrees(math.atan2(cy - sy, cx - sx)); v = math.degrees(math.atan2(my - cy, mx - cx)); hx, hy = sx + (cx - sx) * .55, sy + (cy - sy) * .55
    b = L.pieza(funde(.22, elipse(sx, sy, r[0] * 1.16, r[0] * 1.06), capsula(sx, sy, cx, cy, r[0] * .96, r[1] * .90), elipse(hx, hy, r[1] * 1.75, r[1] * 1.20, u), capsula(cx, cy, mx, my, r[1] * .88, r[2] * .92), elipse(qx, qy, r[1] * 1.75, r[1] * 1.28, v)), c.manga)
    if not b: return
    q = 1. if c.manga is c.piel or c.tipo == 'cosa' else .6
    relieve(b, elipse(*polar(sx, sy, u, r[0] * .30), r[0] * 1.28, r[0] * .92, u), q)
    for lado, e in ((1, 1.), (-1, .8)): relieve(b, elipse(*polar(hx, hy, u + 90, lado * r[1] * .52), r[1] * 1.45 * e, r[1] * .60 * e, u), q); relieve(b, elipse(*polar(qx, qy, v + 90, lado * r[1] * .48), r[1] * 1.65 * e, r[1] * .50 * e, v), q * .9)
    if c.aura is not False: vena(b, [polar(sx, sy, u + 60 * d, r[0] * .5), polar(*polar(sx, sy, u, 26), u + 90, 7 * d), polar(*polar(sx, sy, u, 44), u + 90, -5 * d), (cx, cy), polar(*polar(cx, cy, v, 20), v + 90, 6 * d), polar(*polar(cx, cy, v, 38), v + 90, -5 * d), (mx, my)], c.aura, motor.MOMENTO)
    if c.puas is not False:
        lado = -1 if d > 0 else 1
        for i, (q, l) in enumerate(((.18, 26), (.46, 21), (.72, 15))): L.dibuja(cono(*polar(*polar(cx, cy, v, q * 70), v + 90 * lado, r[1] * .95), v + 118 * lado, l, 8 - i), c.puas, contacto=.3)
        for i, (a, l) in enumerate(((-58, 34), (-24, 28))): L.dibuja(cono(*polar(sx, sy, a if d > 0 else 180 - a, r[0] * .85), a if d > 0 else 180 - a, l, 11 - i * 2), c.puas, contacto=.3)
    L.pon(b)
def vena(c, pts, color, momento, g=1.7):
    """Grieta de energia que late y se enciende al atacar."""
    anim, t = momento; f = kf(t, (0, .55), (.30, 1.25), (.62, 1.3), (1, .55)) if anim == 'attack' else .55 + .18 * math.sin(TAU * t) if anim == 'idle' else .55 * (1 - kf(t, (.3, 0), (1.1, 1)) if anim == 'death' else 1)
    m = np.maximum.reduce([np.exp(-(dist_seg(c, *a, *b) / 6.) ** 2) for a, b in zip(pts, pts[1:])]); c.suma(color, m * .50 * f); linea(c, pts, g, color, min(1, f * 1.3)); linea(c, pts, g * .45, (255, 255, 240), min(1, f)); np.clip(c.C, 0, 255, out=c.C)
def dist_seg(c, ax, ay, bx, by): q = c01(((c.X - ax) * (bx - ax) + (c.Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2 + 1e-6)); return np.hypot(c.X - ax - q * (bx - ax), c.Y - ay - q * (by - ay))
def vivo(m):
    """Color de energia a partir del color del enemigo."""
    b = m['med']; r = float(b.max() - b.min()); q = (b - b.min()) / max(r, 1); return tuple(40 + 215 * q) if r > 26 else (255, 128, 44)
def mano_garra(L, x, y, a, m, unas, d=1, e=1.):
    """Mano abierta de dedos curvos rematados en garra."""
    dedos = []; puntas = []
    for i in range(4):
        q = i - 1.5; b = polar(*polar(x, y, a, 9 * e), a + 90, q * 7.5 * e); c_ = polar(*b, a + q * 15, 13 * e); f = polar(*c_, a + q * 9 + d * 26, 10 * e); dedos.append(cadena([b, c_, f], 5.6 * e, 4 * e, .3)); puntas.append((f, a + q * 7 + d * 40))
    L.dibuja(funde(.2, elipse(x, y, 14 * e, 14 * e), *dedos), m, contacto=.25)
    for f, g in puntas: L.dibuja(cono(*f, g, 19 * e, 4.6 * e), unas, contacto=.15)
def _brazo_izq(L, k, sx, sy, c, r):
    a1, a2 = _angulos(k, c, 1)
    if c.izq: a1, a2 = 54 - 20 * k.g, 104 - 30 * k.g
    a1, a2 = 180 - a1, 180 - a2; A, B = (72, 70) if c.tipo != 'cosa' else (56, 54); cx, cy = polar(sx, sy, a1, A); x, y = polar(cx, cy, a2, B); brazo_fiero(L, sx, sy, cx, cy, x, y, r, c, -1)
    if c.garras and not c.izq: mano_garra(L, x, y, a2, c.mano if c.mano else c.piel, c.garras, -1, c.dedos)
    else: (c.guante or puno)(L, x, y, a2, c.mano, 27 if c.tipo != 'cosa' else 22)
    if c.izq: c.izq(L, lambda l, d=0.: polar(*polar(x, y, a2 - 150, l), a2 - 60, d), k)

BASE_P = dict(cab=.585, dedos=1.5, cuerpo='normal', piel=CARNE, ropa=NEGRO, manga=None, mano=None, pantalon=None, zapato=T_(60, 44, 40), w=50, rx=70, ry=64, dy=0, lb=1., grueso=1., capucha=None, luz=None, ojo={}, sep=30, e=.92, cejas=(48, 32, 26),
              boca=26, boca_dy=34, tinta=(46, 24, 22), nariz=None, pelo=None, pelo_mat=T_(52, 36, 30), atras=None, pecho=None, cara=None, gorro=None, frente=None, arma=None, izq=None, garras=None, ang=-58., estela=(240, 246, 255), sin_boca=False, orejas=True, cola=None, adorno=0, forma=None)
def _cabeza_loc(L, k, c):
    """La cabeza se dibuja a tamano de diseno y se encoge sobre el cuello: proporciones de adulto."""
    L.local(256, 286, 256 + 9 * k.g + 1.5 * k.col, k.cuello, c.cab, c.cab * 1.06)
def completa(c):
    if c.aura is None: c.aura = c.luz or vivo(c.ropa if c.tipo != 'cosa' else c.mat)
    if c.puas is None: c.puas = c.garras or osc(c.ropa if c.tipo != 'cosa' else c.extrem, .7)
    return c
def _cuerpo_loc(L, k): L.local(256, 272, 256, k.hombros, 1.16, 1.30)
def persona(p, px, ss_, c):
    k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1], r=p['resp'], g=p['golpe'], col=p['cola'], p=p, w=c.w, rx=c.rx * .90, ry=c.ry); L = Lienzo(p, 355., c.w * 1.1 + 34., px, ss_); k.L = L
    k.ty = 330 - 2.5 * k.r; k.hy = 222 - 4 * k.r + 5 * max(-k.g, 0); k.hx = 256; w, ty, hx, hy = c.w, k.ty, k.hx, k.hy; bru = c.cuerpo == 'bruto'; talar = c.cuerpo in ('tunica', 'vestido', 'flota', 'saco')
    k.hombros = 146 - 3 * k.r + (10 if bru else 0); k.cuello = k.hombros + (16 if bru else 7) + 6 * abs(k.g); y0 = k.hombros; S = w * (1.74 if bru else 1.60) + 12; p = k.p = dict(p, cx=p['cx'] - (30 if c.arma else 0) * max(k.g, 0)); L.p = {**POSE, **p}; w = k.w = w * (.94 if bru else 1.); gr = c.grueso * (1.18 if bru else .98); ra = tuple(v * max(gr, .86) for v in (29, 22, 19))
    k.S = S; cu = lambda: _cuerpo_loc(L, k); ca = lambda: _cabeza_loc(L, k, c); no = L.local; bare = c.ropa is c.piel
    if c.atras: cu(); c.atras(L, k); no()
    if c.pelo == 'largo': ca(); p_largo(L, k, c.pelo_mat, 210); no()
    doble = ataque_de(c) in ('aplasta', 'salto', 'puno', 'aliento', 'disparo', 'hechizo')
    if not c.sin_brazos and not doble: _brazo_izq(L, k, 256 - S, y0 + 20, c, ra)
    if c.base: c.base(L, k)
    if c.cuerpo in ('normal', 'saco', 'bruto') and not c.sin_piernas:
        for d in ((-1, 1) if not c.una_pierna else (0,)):
            hx_, rx_, px_ = 256 + d * w * .50, 256 + d * (w * .74 + 13), 256 + d * (w * .80 + 13); m = c.pantalon; rr = min(1.16, gr * 1.05) if not c.una_pierna else gr * 1.3
            L.dibuja(funde(.25, capsula(hx_, 298, rx_, 352, 32 * rr, 19 * rr), elipse(rx_ - d * 2, 322, 27 * rr, 34 * rr, d * -18), capsula(rx_, 352, px_, 408, 19 * rr, 12 * rr), elipse(px_ + d * 1, 374, 19 * rr, 24 * rr)), m) if c.una_pierna else pierna(L, hx_, rx_, px_, d, rr, m)
            if c.garras and c.zapato is None: pie(L, px_ + d * 3, 418, d or 1, c.piel, r=30)
            else: L.dibuja(funde(.25, capsula(px_, 392, px_ + d * 2, 412, 16 * rr, 17 * rr), elipse(px_ + d * 14, 421, 29, 11)), c.zapato or c.piel)
    L.dibuja(funde(.4, capsula(256, y0 + 22, 256, y0 - 26, 38 * gr, 25 * gr), *[capsula(256 + d * 14, y0 - 12, 256 + d * S * .70, y0 + 10, 22 * gr, 17 * gr) for d in (-1, 1)]), c.piel if not c.capucha else c.capucha)   # trapecios
    sil = [(-S, y0 + 4), (-S * .55, y0 - 8), (S * .55, y0 - 8), (S, y0 + 4), (S * 1.02, y0 + 34)]
    if talar:
        an, fl = dict(tunica=1.42, vestido=1.62, flota=1.35, saco=1.18)[c.cuerpo], 9 * k.col; fin = 376 if c.cuerpo == 'saco' else 426; W = w * an + 10; n = 9
        bajo = [(W - 2 * W * i / (n - 1) - fl - 4 * math.sin(i * 2.1 + 3 * k.r * .4), fin - (0 if i % 2 else (20 if c.cuerpo != 'vestido' else 9) + 9 * math.sin(i * 1.7))) for i in range(n)]
        sil += [(w * .92, y0 + 112), (W * .92 - fl * .6, fin - 70)] + bajo + [(-W * .92 - fl * .6, fin - 70), (-w * .92, y0 + 112), (-S * 1.02, y0 + 34)]
    else: sil += [(w * (.98 if bru else .86), y0 + 106), (w * .92, y0 + 158), (-w * .92, y0 + 158), (-w * (.98 if bru else .86), y0 + 106), (-S * 1.02, y0 + 34)]
    pecho_ = [elipse(256 + d * S * .44, y0 + 38, S * .62, 48) for d in (-1, 1)] + [capsula(256, y0 + 60, 256, y0 + 134, w * .98, w * (.80 if bru else .76))]
    f = funde(.32, *pecho_, poligono([(256 + x, y) for x, y in [(-w * .80, y0 + 90), (w * .80, y0 + 90)] + sil[5:-3]], w * .42, 3)) if talar else funde(.32, *pecho_); cu(); fl_ = c.forma(k) if c.forma else None; no()
    if fl_: cu(); L.dibuja(fl_, c.ropa); no()
    b = L.pieza(f, c.ropa)
    if talar:
        for i in range(5): xo = (i - 2) * w * .50; b.mezcla((6, 6, 12), ss(9, 1, np.abs(b.X - 256 - xo * (1 + (b.Y - y0) / 420) + 3 * np.sin(b.Y / 26 + i * 2) + 9 * k.col * c01((b.Y - 260) / 170))) * ss(y0 + 90, y0 + 190, b.Y) * .55)
        b.mezcla((6, 6, 12), ss(300, 440, b.Y) * .42)
    if c.aura is not False and not talar: [vena(b, [(256 + d * S * .62, y0 + 6), (256 + d * S * .42, y0 + 30), (256 + d * S * .30, y0 + 58), (256 + d * w * .50, y0 + 84), (256 + d * w * .40, y0 + 116)], c.aura, motor.MOMENTO) for d in (-1, 1)]
    musculos(b, y0, w, S, (1. if bare else .55) * (1 if c.musculo is None else c.musculo), talar)
    if c.pecho: cu(); bx, by = b.X, b.Y; a_, b_, u_, v_, ex_, ey_ = L.loc; b.X, b.Y = a_ + (bx - u_) / ex_, b_ + (by - v_) / ey_; c.pecho(b, k); b.X, b.Y = bx, by; no()
    L.pon(b)
    if not talar and not bare and not c.sin_piernas: L.dibuja(capsula(256 - w * .86, y0 + 142, 256 + w * .86, y0 + 142, 9), osc(c.pantalon, .55)); L.dibuja(poligono(rect_(256, y0 + 142, 13, 11), 5, 2), ACERO)
    if c.medio: cu(); c.medio(L, k); no()
    ca()
    if c.capucha:
        L.dibuja(funde(.35, elipse(hx, hy, c.rx + 8, c.ry + 12), capsula(hx, hy - 52, hx + 10 - 14 * k.col, hy - 96, 26, 6), elipse(hx, hy + 52, 74, 32)), c.capucha); h = L.pieza(elipse(hx, hy + 10, c.rx - 14, c.ry - 6), osc(c.piel, .5), contacto=.5, volumen=-.5)
    elif c.cabeza: h = c.cabeza(L, k)
    else:
        if c.orejas: [L.dibuja(elipse(hx + d * (k.rx - 1), hy + 6, 9, 17, d * 12), c.piel) for d in (-1, 1)]
        h = L.pieza(funde(.35, elipse(hx, hy - 10, k.rx, c.ry), capsula(hx, hy + 14, hx, hy + 38, k.rx * .80, k.rx * .56)), c.piel); craneo(h, hx, hy, k.rx, c.ry)
    if c.pinta: c.pinta(h, k)
    if c.sin_ojos is None: ojos(h, hx, hy + (-4 if c.ojo_y is None else c.ojo_y), c.sep * .84, p, c.e * (.90 if c.luz else .74), c.cejas, c.luz or (None if c.colmillos or c.aura is False else c.aura), tinta=c.luz if c.luz else c.tinta, **c.ojo)
    if not c.sin_boca: h_boca(h, k, c)
    L.pon(h)
    if c.nariz: L.dibuja(poligono([(hx - 5, hy - 6), (hx + 5, hy - 6), (hx + 11, hy + 18), (hx, hy + 23), (hx - 11, hy + 18)], 8, 2), c.nariz if isinstance(c.nariz, dict) else c.piel, contacto=.3)
    if c.pelo in ('corto', 'largo'): (p_corto if c.pelo == 'corto' else p_flequillo)(L, k, c.pelo_mat)
    if c.cara: c.cara(L, k)
    if c.gorro: c.gorro(L, k)
    ancla = L.fijo(hx, hy - c.ry - c.adorno); no()
    if c.delante: cu(); c.delante(L, k); no()
    if not c.sin_brazos:
        if doble: _brazo_izq(L, k, 256 - S, y0 + 20, c, ra)
        _brazo_arma(L, k, 256 + S, y0 + 20, c, ra)
    if c.sobre: c.sobre(L, k)
    polvo(L, k, c)
    if c.frente: cu(); c.frente(L, k); no()
    if c.tiro: tiros().vuelo(L, k, c, y0)
    if c.chispas and k.anim in ('damage', 'death'): L.particulas(gotas(k.t, .03, 7, 380, 5, 240, r0=8, abre_y=70, abre_x=80), c.chispas)
    L.ancla(ancla, (256, y0 + 40), min(44, c.rx * c.cab * .95), 1.15); return L.imagen(), L.sombra()
def gema(L, x, y, r, col, f=1., marco=None, forma=None):
    """Piedra encendida con marco."""
    F = forma or (lambda r: elipse(x, y, r, r))
    if marco: L.dibuja(F(r * 1.34), marco, contacto=.4)
    c = L.pieza(F(r), M(*col, 'gel'), contacto=0)
    if c: u = np.hypot(c.X - x, c.Y - y)[..., None] / r; c.C += (f32(col) - c.C) * min(1, .5 + .4 * f); c.C += (255 - c.C) * c01(1 - u * 1.5) * min(1, .55 + .4 * f); L.pon(c)
def pulso(k): return kf(k.t, (0, .55), (.28, 1.1), (.62, 1.2), (1, .55)) if k.anim == 'attack' else .55 + .16 * math.sin(TAU * k.t) if k.anim == 'idle' else .55 * (1 - kf(k.t, (.3, 0), (1.1, 1))) if k.anim == 'death' else .9
def calavera(L, x, y, r, m, luz=None, cuernos=None):
    if cuernos: [cuerno(L, x + d * r * .7, y - r * .45, -28 if d > 0 else 208, r * 1.5, r * .30, cuernos, -52 * d) for d in (-1, 1)]
    c = L.pieza(funde(.3, elipse(x, y - r * .1, r, r * .86), capsula(x - r * .28, y + r * .7, x + r * .28, y + r * .7, r * .42)), m)
    if not c: return
    for d in (-1, 1):
        poli(c, [(x + d * r * .12, y + r * .02), (x + d * r * .66, y - r * .34), (x + d * r * .74, y + r * .18), (x + d * r * .36, y + r * .34)], (10, 8, 12))
        if luz: brilla(c, x + d * r * .42, y + r * .06, r * .24, luz, .9)
    poli(c, [(x, y + r * .30), (x + r * .15, y + r * .60), (x - r * .15, y + r * .60)], (12, 10, 12)); [linea(c, [(x + q * r * .19, y + r * .74), (x + q * r * .19, y + r * 1.05)], r * .045, (14, 10, 12), .9) for q in (-1.5, -.5, .5, 1.5)]; L.pon(c)
def fauces(L, k, m, claro, w=42, luz=None, y0=0):
    """Hocico de reptil o dragon visto de frente, con mandibula articulada."""
    x, y = k.hx, k.hy + y0; ab = max(k.p['boca'], .10); j = y + 32 + 40 * ab
    L.dibuja(funde(.3, elipse(x, j + 7, w * .74, 17), elipse(x, j - 8, w * .94, 15)), claro, contacto=.45); c = L.pieza(elipse(x, y + 28 + 20 * ab, w * .86, 11 + 25 * ab), dict(M(70, 12, 20), brillo=0), contacto=0, volumen=-.4)
    if c and luz: brilla(c, x, y + 24 + 20 * ab, 30, luz, .25 + 1.5 * ab)
    L.pon(c)
    for q in (-.72, -.38, .38, .72): L.dibuja(cono(x + q * w, j + 6 - 5 * abs(q), -90, 13 + 14 * ab, 5), MARFIL, contacto=.15)
    c = L.pieza(funde(.35, elipse(x, y + 1, w * .76, 25), elipse(x, y + 19, w, 18)), m, contacto=.5)
    if c:
        for d in (-1, 1): mancha(c, x + d * w * .36, y + 14, 6.5, 4, (8, 5, 8), 1., .3); relieve(c, elipse(x + d * w * .40, y + 12, 13, 11), .8); surco(c, [(x + d * 10, y - 6), (x + d * 24, y - 12), (x + d * 34, y - 8)], 2, .5)
        L.pon(c)
    for q, l in ((-.88, 17), (-.60, 27), (-.26, 14), (.26, 14), (.60, 27), (.88, 17)): L.dibuja(cono(x + q * w, y + 27 + 5 * (1 - abs(q)), 90, l, 5.6), MARFIL, contacto=.15)
def capa_luz(L, forma, dentro, fuera, x, y, r, al=1., borde=.35):
    """Energia sin volumen: color del centro al borde y contorno difuminado."""
    c = L.pieza(forma, BLANCO, contacto=0)
    if not c: return
    u = c01(np.hypot(c.X - x, c.Y - y) / r)[..., None]; c.C[:] = f32(dentro) * (1 - u) + f32(fuera) * u; F = forma.f(c.X, c.Y)[0]; L.pon(c, al * ss(0, borde, F))
def fuego(L, x, y, ang, largo, ancho, f, t, tonos=((214, 44, 14), (255, 128, 20), (255, 214, 70), (255, 252, 224))):
    """Chorro de fuego: lenguas que nacen en (x, y) y se abren. f va de 0 a 1."""
    if f <= .02: return
    for j, (e, q) in enumerate(((1., 1.), (.80, .86), (.56, .66), (.32, .42))):
        F = []
        for i in range(7):
            a = ang + (i - 3) * ancho * .17 * e + 7 * math.sin(t * 34 + i * 2.3 + j); l = largo * q * f * (1 - .10 * abs(i - 3) + .12 * math.sin(t * 41 + i * 3.1)); p = polar(x, y, ang + (a - ang) * .5, l * .5); F.append(cadena([(x, y), p, polar(x, y, a, l)], 9 * e, 24 * e * (.5 + .5 * f), .25) if i % 2 else cadena([(x, y), p, polar(x, y, a, l * 1.12)], 13 * e, 9 * e, .25))
        capa_luz(L, funde(.5, *F), tonos[min(3, j + 1)], tonos[j], x, y, largo * q, .96, .5)
def escamas(c, x0, y0, x1, y1, paso=13, a=.35):
    """Malla de escamas sobre una zona."""
    X, Y = c.X / paso, c.Y / (paso * .62); f = np.floor(Y); u = (X + .5 * (f % 2)) % 1 - .5; v = Y - f; d = np.abs(np.hypot(u * 1.9, v * .95 - .05) - .92); m = ss(.16, .02, d) * ss(x0 - 8, x0 + 8, c.X) * ss(x1 + 8, x1 - 8, c.X) * ss(y0 - 8, y0 + 8, c.Y) * ss(y1 + 8, y1 - 8, c.Y); c.C *= (1 - m * a)[..., None]
def rect_(x, y, a, b): return [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)]
def surco(c, pts, g, a=.5):
    """Pliegue: linea oscura con su borde iluminado debajo."""
    linea(c, pts, g, (8, 6, 12), a); linea(c, [(x + 1, y + g * 1.5) for x, y in pts], g * .5, (255, 236, 206), a * .16)
def relieve(c, forma, q=1.):
    """Abulta un musculo sobre una pieza ya pintada, sin tapar sus dibujos."""
    F, prof = forma.f(c.X, c.Y); h = abs(float(c.X[0, 1] - c.X[0, 0])) if c.X.shape[1] > 1 else 1.; H = np.sqrt(np.clip(F, 0, None) + 1e-3) * prof * .62; hy, hx = np.gradient(H, h); inv = 1 / np.sqrt(hx * hx + hy * hy + 1)
    luz = c01(hx * inv * .50 + hy * inv * .70 + inv * .56) - .56; m = c01(F * 7)
    c.C *= (1 + luz * m * q * np.where(luz > 0, .75, 1.25))[..., None]; c.C *= (1 - np.exp(-(np.maximum(-F, 0) / .16) ** 2) * (F < 0) * .26 * q)[..., None]; return c
def musculos(b, y0, w, S, q=1., talar=False):
    """Cuerpo entrenado: pectorales, abdomen, oblicuos y dorsales."""
    for d in (-1, 1):
        if not talar: relieve(b, elipse(256 + d * w * .80, y0 + 86, w * .24, 34, d * 16), q * .8)
        relieve(b, elipse(256 + d * S * .37, y0 + 38, S * .37, 29, d * 7), q * 1.15)
        if not talar:
            for i in range(3): relieve(b, elipse(256 + d * w * .235, y0 + 82 + i * 21, w * .215, 10.5), q)
            for i in range(3): relieve(b, elipse(256 + d * w * (.60 - i * .03), y0 + 84 + i * 17, w * .13, 9, d * -28), q * .75)
def pierna(L, hx, rx, px, d, r, m):
    c = L.pieza(funde(.25, capsula(hx, 288, rx, 350, 32 * r, 20 * r), elipse(rx - d * 2, 316, 27 * r, 40 * r, d * -16), capsula(rx, 352, px, 408, 19 * r, 12 * r), elipse(px + d, 376, 20 * r, 24 * r)), m)
    if c:
        for a, b_, u, v, g in ((rx + d * 9 * r, 314, 12 * r, 35 * r, d * -14), (rx - d * 12 * r, 320, 10 * r, 30 * r, d * -20), (rx + d, 351, 11 * r, 11 * r, 0), (px + d * 7 * r, 376, 9 * r, 21 * r, d * -6), (px - d * 8 * r, 378, 8 * r, 18 * r, d * 4)): relieve(c, elipse(a, b_, u, v, g), .55)
        L.pon(c)
def craneo(h, x, y, rx, ry):
    """Pomulos hundidos, frente arrugada y sombra bajo el ceno."""
    for d in (-1, 1): mancha(h, x + d * rx * .74, y + 27, 13, 24, (8, 6, 12), .42, .75); surco(h, [(x + d * 12, y + 20), (x + d * 25, y + 35), (x + d * 25, y + 47)], 1.8, .40)
    surco(h, [(x - 25, y - 45), (x, y - 40), (x + 25, y - 45)], 1.8, .38); [surco(h, [(x + d * 5, y - 32), (x + d * 7, y - 16)], 2., .5) for d in (-1, 1)]

def h_boca(h, k, c):
    x, y, p = k.hx, k.hy + c.boca_dy, k.p; w = c.boca * .92; t = c.luz or c.tinta
    if p['boca'] < .12 and not c.colmillos and p['muerto'] < .5:   # labios apretados: gesto serio
        q = [(x - w, y + 2.5), (x - w * .5, y), (x, y + .5), (x + w * .5, y), (x + w, y + 2.5)]; linea(h, q, 2.8, tuple(v * .35 for v in c.tinta) if not c.luz else t); surco(h, [(x - w * .45, y + 12), (x, y + 14), (x + w * .45, y + 12)], 1.8, .35)
        if c.colmillos is None and c.garras: [poli(h, [(x + d * w * .52 - 3.6, y - 1), (x + d * w * .52 + 3.6, y - 1), (x + d * w * .52, y + 11)], (226, 214, 178)) for d in (-1, 1)]
    elif c.luz: h.boca(x, y, p, .9, ancho=c.boca, tinta=c.luz, dentro=tuple(v * .35 for v in c.luz), lengua=c.luz)
    else: h.boca(x, y, p, .95, ancho=c.boca, tinta=c.tinta)


BASE_C = dict(mat=NEGRO, forma=None, detalle=None, atras=None, frente=None, cara=(210, 32, 1.), boca_dy=40, boca=26, luz=None, ojo={}, cejas=(40, 26, 24), tinta=(40, 24, 26), extrem=T_(70, 62, 66), mano=BLANCO, zapato=T_(120, 62, 48), brazos=(62, 300), piernas=26, w=70, alto=300., arma=None, izq=None, garras=None, ang=-58., estela=(240, 246, 255), lb=.95, volumen=1., cima=130, ala=1., radio=46, borde=None, sin_boca=False)
def cosa(p, px, ss_, c):
    """Objeto con cara, brazos y piernas de luchador. forma(k) da la silueta; detalle(capa, k) la decora."""
    k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1], r=p['resp'], g=p['golpe'], col=p['cola'], p=p, w=c.w); p = k.p = dict(p, cx=p['cx'] - (24 if c.arma else 0) * max(k.g, 0)); L = Lienzo(p, c.alto + 30, c.w + 26., px, ss_); k.L = L; k.hx, k.hy = 256 + 3 * k.g, c.cara[0] - 3 * k.r; k.rx = k.ry = 60; k.ty = c.brazos[1] + 28 if c.brazos else 300; c.manga = c.manga or c.extrem
    sube = 46 if c.piernas else 0; cu = lambda: L.local(256, 392, 256, 392 - sube, 1.); no = L.local; ra = (23, 19, 16.); doble = ataque_de(c) in ('aplasta', 'salto', 'puno'); sx, sy = (c.brazos[0] + 10, c.brazos[1] - sube - 22) if c.brazos else (0, 0)
    if c.atras: cu(); c.atras(L, k); no()
    if c.piernas:
        for d in (-1, 1): hx, rx, px_ = 256 + d * c.piernas, 256 + d * (c.piernas + 13), 256 + d * (c.piernas + 12); L.dibuja(funde(.25, capsula(hx, 334, rx, 366, 23, 15), capsula(rx, 366, px_, 410, 15, 10), elipse(px_ + d * 2, 384, 14.5, 17)), c.extrem); L.dibuja(funde(.25, capsula(px_, 402, px_ + d * 2, 414, 12, 14), elipse(px_ + d * 12, 421, 27, 11)), c.zapato)
    if c.brazos and not doble: _brazo_izq(L, k, 256 - sx, sy, c, ra)
    cu(); b = L.pieza(c.forma(k), c.mat, volumen=c.volumen)
    if c.detalle: c.detalle(b, k)
    if c.cara and not c.sin_cara:
        for d in (-1, 1):   # cuencas hundidas, grietas de energia y ojos encendidos
            x, y, e = k.hx + d * c.cara[1], k.hy, c.cara[2]; b.C *= (1 - .80 * ss(1.5, .7, np.hypot((b.X - x) / (30 * e), (b.Y - y) / (24 * e))))[..., None]; linea(b, [(k.hx + d * 7 * e, y - 11 * e), (x + d * 26 * e, y - 27 * e)], 5 * e, (10, 7, 12))
            if c.aura is not False: vena(b, [(x + d * 22 * e, y + 10 * e), (x + d * 30 * e, y + 26 * e), (x + d * 20 * e, y + 42 * e), (x + d * 29 * e, y + 62 * e)], c.aura, motor.MOMENTO)
        ojos(b, k.hx, k.hy, c.cara[1], p, c.cara[2], c.cejas, c.luz or c.aura or (255, 128, 44), 13., tinta=c.luz or c.aura or c.tinta)
        if not c.sin_boca: b.boca(k.hx, k.hy + c.boca_dy, p, c.cara[2], ancho=c.boca * 1.15, tinta=c.luz or c.tinta)
    L.pon(b)
    if c.medio: c.medio(L, k)
    ancla = L.fijo(256, c.cima); no()
    if c.brazos:
        if doble: _brazo_izq(L, k, 256 - sx, sy, c, ra)
        _brazo_arma(L, k, 256 + sx, sy, c, ra)
    polvo(L, k, c)
    if c.frente: cu(); c.frente(L, k); no()
    if c.chispas and k.anim in ('damage', 'death'): L.particulas(gotas(k.t, .03, 7, 380, 5, 240, r0=8, abre_y=70, abre_x=80), c.chispas)
    L.ancla(ancla, (256, sy if c.brazos else 290), c.radio, c.ala); return L.imagen(), L.sombra()

class Conf(NS):
    def __getattr__(s, n):
        if n.startswith('__'): raise AttributeError(n)
        return None
def pose_ataque(base, at, muerde):
    """Adapta la actuacion al golpe. La mordida (boca muy abierta) queda para quien ataca con la boca."""
    def f(anim, t):
        p = base(anim, t)
        if anim != 'attack': return p
        if not muerde: p['boca'] *= .38
        p['esc'] = 1 + (p['esc'] - 1) * .55
        if at == 'salto': p.update(alto_y=p['alto_y'] * .3 + kf(t, (.28, 0), (.44, 74), (.575, 0)), est=kf(t, (0, 1), (.24, .76), (.31, .76), (.42, 1.12), (.54, 1.04), (.60, .78), (.74, 1.04), (.88, .99), (1, 1)))
        if at == 'aplasta': p.update(lag=p['lag'] * .35, est=kf(t, (0, 1), (.26, 1.07), (.42, 1.08), (.58, .70), (.68, .73), (.84, 1.03), (1, 1)))
        if at in ('puno', 'disparo', 'hechizo'): p.update(lag=p['lag'] * .5)
        return p
    return f
def alta(nombre, titulo, tipo='persona', pose_=None, dibuja=None, fina=None, paletas=None, variantes=True, **c):
    if dibuja: f = dibuja
    else:
        conf = Conf(**{**(BASE_P if tipo == 'persona' else BASE_C), **c}); conf.tipo = tipo; conf.tiro = tiros().TIROS.get(nombre) if tipo == 'persona' else None; conf.ataque = conf.tiro[0] if conf.tiro else conf.ataque; completa(conf) if tipo == 'cosa' else None
        if tipo == 'persona': conf.manga = conf.manga or conf.ropa; conf.mano = conf.mano or conf.piel; conf.pantalon = conf.pantalon or osc(conf.ropa, .7); completa(conf)
        f = lambda p, px, ss_: (persona if tipo == 'persona' else cosa)(p, px, ss_, conf)
    po = pose_ or (pose_flota if c.get('cuerpo') == 'flota' else pose_suave if tipo == 'persona' else pose_cosa)
    if not dibuja: po = pose_ataque(po, ataque_de(conf), conf.muerde)
    CATALOGO[nombre] = NS(ACTUAL=nombre, NOMBRE=titulo, pose_de=po, dibuja=f, ALFA_FINA=fina or (('attack',) if c.get('arma') else ()), PALETAS=paletas or {}, SIN_VARIANTES=not variantes)
