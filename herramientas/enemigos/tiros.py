"""Ataques a distancia: flechas y hechizos que vuelan hacia el jugador.

TIROS[enemigo] = (modo, color, proyectil, opciones). `alta` lo consulta por nombre.
modo: 'disparo' (arco: apunta y suelta) o 'hechizo' (alza el arma, reune energia y la lanza).
proyectil(L, x, y, e, k): lo que vuela; e crece de .5 a 1.8 porque se acerca. punta: (largo, lado) de donde sale en el arma.
"""
from cuerpos import *
SALE, LLEGA = .40, .60
def _r(k, v=300): return v * k.t
def bola(dentro, fuera, r=25):
    def f(L, x, y, e, k):
        capa_luz(L, elipse(x, y, r * 1.9 * e, r * 1.9 * e), fuera, fuera, x, y, r * 2 * e, .42, 1.); capa_luz(L, poligono(suave([polar(x, y, _r(k) + i * 22.5, r * e * (1.32 if i % 2 else .92)) for i in range(16)], 3), r * e * .6, 1), dentro, fuera, x, y, r * 1.3 * e, 1., .3)
    return f
def con_halo(col, dib, r=34):
    """Un objeto solido envuelto en energia."""
    def f(L, x, y, e, k): capa_luz(L, elipse(x, y, r * 1.6 * e, r * 1.6 * e), (255, 255, 240), col, x, y, r * 1.5 * e, .62, 1.); dib(L, x, y, e, k)
    return f
def _calavera(col):
    return con_halo(col, lambda L, x, y, e, k: ([capa_luz(L, poligono(suave([(x + o * 11 * e, y - 6 * e), (x + o * 17 * e, y - (40 + 8 * math.sin(_r(k, 40) + o)) * e), (x + o * 27 * e, y + 4 * e)], 3), 9 * e, 1), (250, 235, 255), col, x, y, 50 * e, .9, .6) for o in (-1, 0, 1)], calavera(L, x, y, 25 * e, M(236, 226, 214), col)))
def _reloj(col):
    def d(L, x, y, e, k): from engranes import reloj; reloj(L, x, y, 24 * e, ORO, k, col, rot=_r(k, 500))
    return con_halo(col, d)
def _libro(col):
    def d(L, x, y, e, k): from engranes import libro_; [libro_(L, *polar(x, y, _r(k, 500) + i * 120, 20 * e), .52 * e, m, k, col, _r(k, 400) + i * 60) for i, m in enumerate((T_(150, 60, 170), T_(70, 90, 190), T_(180, 60, 80)))]; gema(L, x, y, 11 * e, col, 1.2)
    return con_halo(col, d)
def _mascara(col):
    def d(L, x, y, e, k): from grieta import mascara_; mascara_(L, x, y, 27 * e, M(240, 234, 226), col, -1)
    return con_halo(col, d)
def _cristal(col):
    def d(L, x, y, e, k): from bestias import cristales; cristales(L, [(x, y, a + _r(k, 260), (34 if i % 2 else 46) * e, 11 * e) for i, a in enumerate(range(0, 360, 45))], M(226, 238, 250, 'gel')); gema(L, x, y, 12 * e, col, 1.2)
    return con_halo(col, d)
def _sol(col, piedra):
    return con_halo(col, lambda L, x, y, e, k: ([L.dibuja(cono(*polar(x, y, a + _r(k, 200), 20 * e), a + _r(k, 200), 24 * e, 8 * e), ORO, contacto=.3) for a in range(0, 360, 36)], L.dibuja(elipse(x, y, 25 * e, 25 * e), ORO, contacto=.4), gema(L, x, y, 17 * e, piedra, 1.2)))
def _iris(L, x, y, e, k):
    for i, c in enumerate(((255, 70, 70), (255, 160, 50), (255, 240, 90), (80, 230, 120), (80, 160, 255), (180, 100, 255))): capa_luz(L, aro(x, y, (46 - i * 5) * e, 3.6 * e), c, c, x, y, 60 * e, .95, .5)
    bola((255, 255, 250), (255, 226, 120), 15)(L, x, y, e, k)
def _fuego(L, x, y, e, k):
    capa_luz(L, elipse(x, y, 46 * e, 46 * e), (255, 190, 70), (255, 90, 20), x, y, 46 * e, .5, 1.)
    for c, q, n in (((214, 44, 14), 1.25, 0), ((255, 128, 20), 1., 1), ((255, 220, 90), .68, 2), ((255, 253, 230), .36, 3)): capa_luz(L, poligono(suave([polar(x, y, i * 30 + _r(k, 220) + n * 14, 29 * q * e * (1.36 if i % 2 else .84)) for i in range(12)], 3), 12 * e, 1), c, c, x, y, 40 * e, .96, .35)
def _pintura(L, x, y, e, k):
    for i, c in enumerate(((60, 255, 220), (255, 60, 190), (255, 230, 60))): a = i * 120 + _r(k, 260); p = polar(x, y, a, 13 * e); L.dibuja(funde(.4, elipse(*p, 19 * e, 17 * e), *[elipse(*polar(*p, a + q, 24 * e), 6 * e, 6 * e) for q in (-50, 0, 50)]), M(*c, 'gel'), contacto=.2)
def _notas(col):
    def f(L, x, y, e, k):
        from engranes import nota_
        for i in range(2): capa_luz(L, aro(x, y, (30 + 17 * i) * e, 3.4 * e), (240, 255, 250), col, x, y, 60 * e, .8 - .25 * i, .8)
        for i in range(3): nota_(L, *polar(x, y, _r(k, 260) + i * 120, 17 * e), .95 * e, M(*col, 'gel'))
    return f
def _voz(col):
    def f(L, x, y, e, k): [capa_luz(L, aro(x, y, (12 + 13 * i) * e, (5 - i * .7) * e), (255, 250, 244), col, x, y, 64 * e, .95 - .16 * i, .6) for i in range(4)]
    return f
def _flecha(col):
    """En escorzo: la punta crece hacia el jugador y el astil se pierde hacia el arco."""
    H_ = M(200, 252, 255, 'gel')
    def f(L, x, y, e, k):
        a, b = k.punta; g = math.degrees(math.atan2(y - b + 24, x - a)); Q = lambda l, d: polar(*polar(x, y, g, l * e), g + 90, d * e); o = 74
        capa_luz(L, elipse(*Q(-12, 0), 50 * e, 50 * e), (235, 255, 255), col, *Q(-12, 0), 50 * e, .8, 1.); L.dibuja(poligono([Q(-o, 2.5), Q(-10, 5), Q(-10, -5), Q(-o, -2.5)], 4 * e, 1), H_, contacto=0)
        [L.dibuja(poligono([Q(-o + 24, s * 2), Q(-o + 8, s * 12), Q(-o - 8, s * 12), Q(-o + 4, s * 2)], 4 * e, 1), M(90, 200, 220, 'gel'), contacto=.2) for s in (-1, 1)]
        c = L.pieza(poligono([Q(38, 0), Q(-14, 24), Q(-4, 6), Q(-4, -6), Q(-14, -24)], 9 * e, .8), H_, contacto=.3); c and linea(c, [Q(-4, 0), Q(34, 0)], 2 * e, (255, 255, 255)); L.pon(c)
    return f

H = 'hechizo'
TIROS = dict(
    arquerofantasma=('disparo', (110, 230, 240), _flecha((110, 230, 240)), dict(meta=(-6, 196))),
    bochica=(H, (255, 226, 120), _iris, {}), chaman=(H, (190, 110, 255), _calavera((190, 110, 255)), {}), guardiantiempo=(H, (255, 200, 70), _reloj((255, 200, 70)), {}),
    bibliotecario=(H, (190, 130, 255), _libro((190, 130, 255)), {}), reymascaras=(H, (210, 90, 255), _mascara((210, 90, 255)), {}), alquimistasal=(H, (170, 225, 255), _cristal((170, 225, 255)), {}),
    virrey=(H, (230, 110, 255), bola((255, 240, 255), (230, 110, 255)), {}), cuentero=(H, (255, 150, 40), _fuego, {}), bacata=(H, (80, 255, 190), _sol((80, 255, 190), (80, 255, 190)), {}),
    sacerdotecarmesi=(H, (255, 90, 40), _fuego, dict(punta=(120, 0))), ultimavela=(H, (255, 150, 40), _fuego, dict(punta=(140, 0))),
    grafitero=(H, (255, 60, 190), _pintura, dict(punta=(100, 0), arma=(-40, 128))), musicoseptima=(H, (90, 255, 230), _notas((90, 255, 230)), dict(punta=(94, -74), arma=(-60, -78))), oradorinfinito=(H, (255, 110, 100), _voz((255, 110, 100)), dict(punta=(108, 0), arma=(-60, 150))))

# (hombro, codo) en reposo, cargado y al soltar; brazo del arma y brazo libre
BRAZOS = dict(disparo=(((72, 42), (108, 173), (110, 166)), ((54, 104), (133, 220), (92, 176))), hechizo=(((72, 42), (10, -58), (62, -14)), ((54, 104), (112, 196), (58, 62))))
GIRO = dict(disparo=(-12, -12), hechizo=(-84, -112))
def _mezcla(t, a, b, z): v = a + (b - a) * kf(t, (.02, 0), (.27, 1)); v += (z - b) * kf(t, (.42, 0), (.50, 1)); return v + (a - z) * kf(t, (.66, 0), (.91, 1))
def angulos(k, c, otro):
    a, b, z = BRAZOS[c.ataque][otro]; r = 2 * k.r
    return tuple((_mezcla(k.t, *v) if k.anim == 'attack' else v[0]) + r for v in zip(a, b, z))
def giro_arma(k, c):
    b, z = c.tiro[3].get('arma', GIRO[c.ataque]); return _mezcla(k.t, c.ang, b, z) if k.anim == 'attack' else c.ang
def vuelo(L, k, c, y0):
    """Energia que se reune en la punta, proyectil que crece hacia el jugador y estallido."""
    if k.anim != 'attack' or not .06 < k.t < .84: return
    _, col, dib, o = c.tiro; t = k.t; x0, y1 = k.punta; dx, dy = o.get('meta', (0, 118)); X, Y = 256 + dx, y0 + dy; claro = tuple(min(255, v + 110) for v in col); L.local()
    if t < SALE:
        q = kf(t, (.06, 0), (.36, 1)); r = 9 + 21 * q; capa_luz(L, elipse(x0, y1, r * 1.7, r * 1.7), claro, col, x0, y1, r * 1.7, .75 * q, 1.)
        for i in range(8): u = 1 - (t * 3.2 + i * .37) % 1; p = polar(x0, y1, i * 45 + 200 * t, 10 + 46 * u); capa_luz(L, elipse(*p, 4.6 * (1.2 - u), 4.6 * (1.2 - u)), claro, col, *p, 6, q, .8)
        if c.ataque == 'hechizo': dib(L, x0, y1, .18 + .42 * q, k)
    elif t < LLEGA:
        u = ((t - SALE) / (LLEGA - SALE)); f = u ** 1.15; e = .7 + 1.6 * u ** 1.6; x, y = x0 + (X - x0) * f, y1 + (Y - y1) * f
        if c.ataque == 'hechizo': d = math.degrees(math.atan2(y - y1, x - x0)) + 90; w = 20 * e; capa_luz(L, poligono([(x0, y1), polar(x, y, d, w), polar(x, y, d + 180, w)], 12, 1), claro, col, x, y, math.hypot(x - x0, y - y1) + 1, .62 * (1 - .5 * f), 1.)
        dib(L, x, y, e, k)
    else:
        q = (t - LLEGA) / (.84 - LLEGA); s = 1 - (1 - q) ** 2.2; r = 46 + 52 * s; al = (1 - q) ** 1.1
        r *= 1.12; capa_luz(L, elipse(X, Y, r * 1.1, r * 1.1), claro, col, X, Y, r, .75 * al, 1.); [capa_luz(L, poligono(estrella(X, Y, r * z, n, .30, g + 30 * q), 7), (255, 255, 250), w, X, Y, r * z, .95 * al, .5) for z, n, g, w in ((1.25, 7, 10, col), (.80, 7, 36, claro))]; capa_luz(L, aro(X, Y, r * 1.08, 5 * (1 - q) + 1), claro, col, X, Y, r * 1.2, .9 * al, .8)
        for i in range(9): p = polar(X, Y, i * 40 + 13, 40 + 80 * s); capa_luz(L, elipse(*p, 7 * (1 - q) + 1, 7 * (1 - q) + 1), claro, col, *p, 8, al, .8)
