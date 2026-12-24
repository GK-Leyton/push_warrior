"""Disenos hechos a mano sobre el esqueleto fiero: goblin, hombre lobo, Parca y Llorona."""
from cuerpos import *
from cat_1_salvajes import _capa
import cat_2_mito   # los catalogos se cargan antes para que estos disenos manden
HUE_S = material((206, 190, 150), 'hueso')      # garras y dientes sucios
VERDE = M(98, 138, 58)
def _cab_goblin(L, k):
    x, y = k.hx, k.hy
    for d in (-1, 1):
        q = plegada(k.p, d); L.dibuja(poligono(suave([(x + d * 40, y - 26), (x + d * 96 * q, y - 54 + 6 * k.col), (x + d * 158 * q, y - 74 + 15 * k.col), (x + d * 112 * q, y - 20 + 8 * k.col), (x + d * 84 * q, y - 12), (x + d * 78 * q, y + 4), (x + d * 44, y + 18)]), 16, 1), VERDE)
        L.dibuja(poligono(suave([(x + d * 56, y - 18), (x + d * 100 * q, y - 42 + 6 * k.col), (x + d * 136 * q, y - 60 + 14 * k.col), (x + d * 100 * q, y - 22 + 8 * k.col), (x + d * 58, y + 2)]), 12), M(120, 58, 50), contacto=0, volumen=-.6)
        L.dibuja(aro(x + d * 104 * q, y - 16 + 9 * k.col, 8, 2.6), ORO, contacto=.1)
    h = L.pieza(funde(.35, elipse(x, y - 14, 62, 50), elipse(x, y - 24, 66, 26), capsula(x, y + 10, x, y + 44, 48, 26)), VERDE); craneo(h, x, y, 62, 58)
    surco(h, [(x + 14, y - 58), (x + 30, y - 34), (x + 44, y + 14)], 2.4, .6)
    for a, b, r in ((-44, -36, 5), (-36, -46, 3.4), (46, 34, 4)): mancha(h, x + a, y + b, r, r, (46, 70, 24), .7, .4)
    return h
alta('goblin', 'Goblin', aura=(190, 255, 60), piel=VERDE, ropa=VERDE, pantalon=T_(104, 66, 40), zapato=None, garras=HUE_S, w=45, cab=.70, colmillos=True, sep=31, e=.98, boca=34, boca_dy=38, cejas=None, cabeza=_cab_goblin, adorno=-6, ojo=dict(blanco=(255, 206, 40), iris=(200, 50, 10), rpup=11), tinta=(26, 36, 12), chispas=M(120, 30, 26),
     cara=lambda L, k: L.dibuja(poligono(suave([(k.hx - 8, k.hy - 10), (k.hx + 8, k.hy - 10), (k.hx + 17, k.hy + 16), (k.hx + 3, k.hy + 36), (k.hx - 15, k.hy + 18)]), 11, 1), VERDE, contacto=.35),
     medio=lambda L, k: (L.dibuja(cadena([(256 - 52, 280), (256, 318), (256 + 44, 356)], 6, 6), T_(74, 46, 30), contacto=.35), [L.dibuja(cono(256 - 44 + i * 21, 288 + i * 17, 100, 17, 4.5), HUE_S, contacto=.2) for i in range(4)], L.dibuja(poligono([(212, 372), (300, 372), (304, 404), (288, 420 + 3 * k.col), (274, 402), (256, 432 + 4 * k.col), (238, 402), (222, 418 + 3 * k.col), (208, 402)], 9, 2), T_(96, 58, 34))),
     arma=lambda L, P, k: (L.dibuja(capsula(*P(-20), *P(16), 6.5), T_(66, 42, 28)), (lambda c: c and (linea(c, [P(26, -4), P(88, -2)], 1.4, (236, 244, 250), .8), [mancha(c, *P(a, b), 6, 4, (126, 26, 22), .8, .6) for a, b in ((78, 6), (92, 0), (58, 9))], L.pon(c)))(L.pieza(poligono([P(18, -11), P(60, -15), P(112, 2), P(74, 14), P(66, 7), P(52, 15), P(44, 8), P(18, 11)], 9, .5), ACERO)), L.dibuja(capsula(*P(18, -17), *P(18, 17), 5.5), Me(120, 96, 58), contacto=.3)))
PELO, PELO2 = M(70, 62, 66), M(116, 102, 98)
def _cab_lobo(L, k):
    x, y = k.hx, k.hy
    for d in (-1, 1):
        L.dibuja(poligono(suave([(x + d * 20, y - 44), (x + d * 34, y - 88 + 3 * k.col), (x + d * 60, y - 118 + 7 * k.col), (x + d * 68, y - 70), (x + d * 62, y - 30)]), 15, 1), PELO); L.dibuja(poligono([(x + d * 38, y - 54), (x + d * 56, y - 100 + 6 * k.col), (x + d * 60, y - 50)], 9), M(66, 36, 40), contacto=0, volumen=-.6)
        for i, (a, b, l) in enumerate(((44, 34, 46), (56, 14, 48), (60, -10, 40), (30, 50, 40))): L.dibuja(cono(x + d * a, y + b, (52 - i * 13 if i < 3 else 74) if d > 0 else 180 - (52 - i * 13 if i < 3 else 74), l, 15), PELO, contacto=.3)
    h = L.pieza(funde(.4, elipse(x, y - 14, 58, 50), elipse(x, y + 20, 48, 40)), PELO); surco(h, [(x, y - 52), (x, y - 20)], 2.4, .5)
    for d in (-1, 1): [surco(h, [(x + d * (14 + i * 9), y - 52 + i * 4), (x + d * (10 + i * 8), y - 34 + i * 3)], 1.8, .4) for i in range(3)]
    return h
def _hocico(L, k):
    x, y = k.hx, k.hy; ab = max(k.p['boca'], .16)
    m = L.pieza(funde(.35, elipse(x, y + 30 + 16 * ab, 32, 24 + 18 * ab), capsula(x, y - 6, x, y + 20, 15, 27)), PELO2, contacto=.45); q = dict(k.p, boca=ab * 1.15); [surco(m, [(x + d * 6, y + 2 + i * 7), (x + d * 19, y - 2 + i * 7)], 1.8, .55) for i in range(3) for d in (-1, 1)]
    m.boca(x, y + 34 + 10 * ab, q, 1.05, ancho=26, tinta=(14, 8, 10)); L.pon(m); L.dibuja(funde(.3, elipse(x, y + 15, 13, 9), elipse(x, y + 21, 7, 7)), M(26, 22, 28, 'gel'), contacto=.25)
def _melena(L, k):
    for d in (-1, 1):
        for i in range(6): L.dibuja(cono(256 + d * (16 + i * 13), 276 - 5 * abs(i - 2), (-68 + i * 17) if d > 0 else (248 - i * 17), 40 - 2 * i, 13), PELO, contacto=.3)
alta('vanhellsing', 'Van Hellsing', ataque='salto', piel=PELO, ropa=PELO, pantalon=osc(PELO, .85), cuerpo='bruto', w=58, garras=HUE_S, zapato=None, grueso=1.12, dedos=2.0, sin_boca=True, luz=(255, 190, 40), sep=27, e=.9, cab=.72, cabeza=_cab_lobo, cara=_hocico, adorno=20, chispas=M(130, 24, 24),
     atras=lambda L, k: (L.dibuja(cadena(curva(292, 384, 24, 150, -96 - 24 * k.col, 7), 14, 5), PELO), _melena(L, k)), pecho=lambda b, k: (mancha(b, 256, k.ty + 4, 34, 58, (130, 114, 106), .75, .4), [surco(b, [(272 + i * 11, k.ty - 40), (258 + i * 11, k.ty + 2)], 2.6, .0 + .8) for i in range(3)], [linea(b, [(272 + i * 11, k.ty - 38), (259 + i * 11, k.ty)], 1.4, (150, 40, 38), .9) for i in range(3)]))
def a_guadana(L, P, k):
    L.dibuja(capsula(*P(-104), *P(98), 5.5, 5), T_(70, 50, 38)); [L.dibuja(capsula(*P(a, -5), *P(a + 6, 5), 3), HUE_S, contacto=.1) for a in (60, 70, 80)]
    c = L.pieza(poligono(suave([P(88, -12), P(104, -8), P(108, 26), P(92, 66), P(52, 100), P(72, 62), P(80, 28), P(80, 4)], 4), 8, .5), ACERO)
    if c: linea(c, [P(102, 6), P(100, 34), P(84, 68)], 1.3, (240, 250, 255), .8); L.pon(c)
    L.dibuja(elipse(*P(94, -2), 9, 9), Me(90, 86, 96), contacto=.3)
MORT = T_(46, 46, 66)
def _calavera(h, k):
    x, y = k.hx, k.hy; B = (206, 194, 160)
    mancha(h, x, y - 4, 42, 38, B, 1., .06); mancha(h, x, y + 34, 24, 22, B, 1., .08); mancha(h, x - 4, y - 24, 30, 12, (236, 228, 200), .5, .6)
    for d in (-1, 1): mancha(h, x + d * 38, y + 24, 14, 13, (12, 10, 18), .95, .3); poli(h, suave([(x + d * 6, y - 2), (x + d * 14, y - 13), (x + d * 34, y - 20), (x + d * 36, y + 4), (x + d * 22, y + 14), (x + d * 9, y + 9)]), (8, 6, 14))
    poli(h, [(x, y + 8), (x + 7, y + 24), (x, y + 20), (x - 7, y + 24)], (10, 8, 16)); ab = 15 * k.p['boca']
    poli(h, [(x - 20, y + 31), (x + 20, y + 31), (x + 15, y + 42 + ab), (x - 15, y + 42 + ab)], (14, 10, 16)); [poli(h, [(x + q * 6.4 - 2.6, y + 30), (x + q * 6.4 + 2.6, y + 30), (x + q * 6.4, y + 38)], (240, 230, 200)) or poli(h, [(x + q * 5.6 - 2.4, y + 44 + ab), (x + q * 5.6 + 2.4, y + 44 + ab), (x + q * 5.6, y + 37 + ab)], (226, 214, 180)) for q in (-2, -1, 0, 1, 2)]
    surco(h, [(x + 12, y - 40), (x + 18, y - 28), (x + 13, y - 20)], 1.6, .8)
def _harapos(L, k):
    n = 9; q = [(256 + (i - 4) * 24 - 16 * k.col, 392 + (26 if i % 2 else -8) + 6 * math.sin(i * 2.3)) for i in range(n)]
    L.dibuja(poligono([(200, 276), (312, 276)] + q[::-1], 40, 3), osc(MORT, .6))
alta('reaper', 'Reaper', puas=HUE_S, cuerpo='flota', piel=T_(24, 22, 34), ropa=MORT, capucha=MORT, mano=HUE_S, garras=HUE_S, w=48, cab=.74, luz=(70, 255, 190), sep=22, e=.62, sin_boca=True, pinta=_calavera, atras=_harapos, arma=a_guadana, ang=-86, estela=(120, 255, 206), adorno=30, chispas=M(70, 255, 190, 'gel'),
     medio=lambda L, k: (L.dibuja(funde(.3, *[elipse(256 + d * 40, k.ty - 48, 34, 17, d * 20) for d in (-1, 1)]), osc(MORT, .8), contacto=.4), L.dibuja(cadena([(214, 356), (256, 364), (298, 356)], 4.5, 4.5), T_(120, 96, 66)), L.dibuja(elipse(256, 366, 12, 13), HUE_S), [L.dibuja(elipse(256 + d * 5, 365, 3.4, 4), NEGRO, contacto=0) for d in (-1, 1)]))
SUDARIO, AZAB = T_(186, 190, 204), T_(26, 24, 38)
def _cara_llorona(h, k):
    x, y = k.hx, k.hy
    for d in (-1, 1): mancha(h, x + d * 26, y - 2, 23, 25, (6, 5, 12), 1., .35); poli(h, [(x + d * 18, y + 10), (x + d * 34, y + 10), (x + d * 31, y + 60), (x + d * 27, y + 40), (x + d * 22, y + 66)], (10, 8, 20), .85)
def _boca_llorona(L, k):
    x, y = k.hx, k.hy; ab = .30 + .7 * k.p['boca']; c = L.pieza(funde(.3, elipse(x, y + 36 + 12 * ab, 13 + 5 * ab, 12 + 25 * ab)), dict(M(20, 8, 16), brillo=0), contacto=.3, volumen=-.5)
    if c: [poli(c, [(x + q * 6 - 3, y + 22), (x + q * 6 + 3, y + 22), (x + q * 6, y + 34 + 5 * ab)], (214, 206, 186)) for q in (-2, -1, 0, 1, 2)]; L.pon(c)
    for i, (a, b, la, r) in enumerate(((-58, -30, 236, 17), (-44, -44, 190, 13), (58, -30, 226, 17), (46, -44, 176, 13), (-20, -56, 96, 9), (24, -56, 70, 8))):
        s = 5 * math.sin(TAU * (fase(k) + i * .19)) - 9 * k.col; L.dibuja(cadena([(x + a * .5, y - 52), (x + a, y + 6), (x + a * 1.12 + s * .4, y + la * .55), (x + a * .96 + s, y + la)], r, 2.5), AZAB, contacto=.35)
    L.dibuja(funde(.4, *[elipse(x + d * 26, y - 52, 42, 24, d * 28) for d in (-1, 1)]), AZAB, contacto=.3)
alta('llorona', 'La Llorona', cuerpo='flota', piel=M(172, 182, 196), ropa=SUDARIO, musculo=.25, garras=T_(40, 36, 50), mano=M(172, 182, 196), w=42, cab=.72, grueso=.88, dedos=1.8, puas=False, luz=(170, 226, 255), sep=26, e=.58, sin_boca=True, orejas=False, pelo='largo', pelo_mat=AZAB, pinta=_cara_llorona, cara=_boca_llorona, adorno=10, chispas=M(110, 190, 240, 'gel'),
     pecho=lambda b, k: ([surco(b, [(256 + d * 22, k.ty + 20), (256 + d * 14, k.ty + 60)], 2.6, .5) for d in (-1, 1)], [mancha(b, x, y, r, r * 1.6, (92, 84, 92), .45, .7) for x, y, r in ((228, 372, 16), (288, 350, 12), (262, 396, 18))]))

PIEDRA, MUSGO, AMBAR = material((104, 104, 112), 'piedra'), T_(72, 104, 50), (255, 172, 44)
def _placas(b, k):
    for q in ([(204, 292), (232, 306), (226, 336), (250, 350)], [(306, 286), (286, 312), (296, 344)], [(256, 352), (270, 372), (262, 392)]): surco(b, q, 2.6, .85); linea(b, q, 1.3, AMBAR, .45 + .4 * max(k.g, 0) + .15 * k.r)
    poli(b, [(238, 300), (274, 300), (256, 334)], (20, 14, 10), .9); brilla(b, 256, 311, 22, AMBAR, .7 + .2 * k.r); poli(b, [(244, 303), (268, 303), (256, 326)], AMBAR)
    for x, y, r in ((216, 284, 15), (300, 356, 13), (236, 384, 11)): mancha(b, x, y, r, r * .6, (74, 108, 48), .85, .4)
def _cab_golem(L, k):
    x, y = k.hx, k.hy; L.dibuja(poligono([(x - 46, y + 22), (x + 46, y + 22), (x + 34, y + 60), (x - 34, y + 60)], 14, 4), osc(PIEDRA, .85), contacto=.3)
    h = L.pieza(poligono([(x - 58, y - 44), (x - 34, y - 64), (x + 40, y - 60), (x + 60, y - 36), (x + 56, y + 24), (x + 26, y + 44), (x - 28, y + 44), (x - 56, y + 22)], 20, 4), PIEDRA); poli(h, [(x - 56, y - 20), (x + 56, y - 20), (x + 50, y + 12), (x + 8, y + 4), (x - 8, y + 4), (x - 50, y + 12)], (12, 10, 12), .92)
    surco(h, [(x + 14, y - 62), (x + 4, y - 42), (x + 18, y - 26)], 2.4, .8); [surco(h, [(x + q * 14, y + 22), (x + q * 13, y + 40)], 2.6, .8) for q in (-1, 0, 1)]; mancha(h, x - 34, y - 56, 24, 9, (74, 108, 48), .9, .4); return h
def _rocas(L, k):
    for d in (-1, 1): L.dibuja(poligono([(256 + d * a, b) for a, b in ((44, 276), (58, 246), (92, 240), (116, 262), (112, 296), (78, 306))], 17, 3), PIEDRA, contacto=.4); L.dibuja(elipse(256 + d * 82, 247, 24, 8, d * 8), MUSGO, contacto=.15)
alta('golem', 'Golem', cuerpo='bruto', piel=PIEDRA, ropa=PIEDRA, pantalon=PIEDRA, zapato=osc(PIEDRA, .7), w=62, grueso=1.25, cab=.66, luz=AMBAR, sep=25, e=.8, sin_boca=True, cabeza=_cab_golem, pecho=_placas, medio=_rocas, adorno=2, chispas=PIEDRA)

# ---------------------------------------------------------------- El Estrellado: coloso cosmico agrietado por la estrella de su pecho
VIOL, NOCHE, ORO_E, SOL = M(112, 66, 162), Me(56, 42, 92), Me(236, 176, 52), (255, 206, 72)
_pulso = pulso
def _estrella_luz(L, x, y, r, f, marco=ORO_E, ang=-90):
    L.dibuja(poligono(estrella(x, y, r * 1.26, 5, .52, ang), r * .22, 1.5), marco, contacto=.4); c = L.pieza(poligono(estrella(x, y, r, 5, .50, ang), r * .5), M(255, 196, 60, 'gel'), contacto=0)
    if c: u = np.hypot(c.X - x, c.Y - y)[..., None] / r; c.C += (f32((255, 236, 150)) - c.C) * c01(1.1 - u) * min(1, .55 + .4 * f); c.C += (255 - c.C) * c01(1 - u * 2.1) * min(1, .5 + .4 * f); L.pon(c)
def _guantelete(L, x, y, a, mat, r):
    """Puno acorazado: placas en los nudillos y nucleo de energia."""
    if r > 38: return _puno_frente(L, x, y, r)
    atras = polar(x, y, a, -r * .72); L.dibuja(capsula(*polar(x, y, a, -r * 1.25), *atras, r * .84, r * 1.02), NOCHE); L.dibuja(capsula(*polar(*polar(x, y, a, -r * 1.02), a + 90, -r * .84), *polar(*polar(x, y, a, -r * 1.02), a + 90, r * .84), r * .17), ORO_E, contacto=.3)
    L.dibuja(elipse(x, y, r * 1.08, r * 1.02), NOCHE)
    for d in (-1.5, -.5, .5, 1.5): p = polar(*polar(x, y, a, r * .62), a + 90, d * r * .50); L.dibuja(elipse(*p, r * .30, r * .33), NOCHE, contacto=.35); L.dibuja(cono(*polar(*p, a, r * .12), a + d * 6, r * .52, r * .17), ORO_E, contacto=.3)
    _estrella_luz(L, *polar(x, y, a, -r * .16), r * .36, 1.2, ang=a + 180)
def _puno_frente(L, x, y, r):
    """El guantelete visto de frente, llegando al jugador."""
    L.dibuja(elipse(x, y - r * .12, r * 1.16, r * 1.02), ORO_E); L.dibuja(poligono(suave([(x - r * .98, y - r * .50), (x, y - r * .84), (x + r * .98, y - r * .50), (x + r * 1.04, y + r * .30), (x + r * .70, y + r * .80), (x - r * .70, y + r * .80), (x - r * 1.04, y + r * .30)]), r * .5, 2), NOCHE, contacto=.45)
    for i in range(4):
        q = x + (i - 1.5) * r * .47; L.dibuja(poligono(suave([(q - r * .21, y - r * .10), (q + r * .21, y - r * .10), (q + r * .21, y + r * .62), (q - r * .21, y + r * .62)]), r * .18, 2), NOCHE, contacto=.5)
        L.dibuja(elipse(q, y - r * .20, r * .235, r * .215), ORO_E, contacto=.45); L.dibuja(cono(q, y - r * .20, -90 + (i - 1.5) * 14, r * .42, r * .13), ORO_E, contacto=.2)
    L.dibuja(funde(.2, capsula(x - r * .72, y + r * .52, x + r * .10, y + r * .66, r * .25, r * .20)), NOCHE, contacto=.5)
def _golpe_estrella(L, x, y, r):
    for n, r2, e, col, al in ((5, .46, 1.38, (255, 168, 36), .92), (10, .55, 1.02, (255, 226, 96), .96), (5, .46, .98, (255, 253, 230), 1.)):
        q = L.pieza(poligono(estrella(x, y, r * e, n, r2, 90), 10), BLANCO, contacto=0)
        if q: u = c01(np.hypot(q.X - x, q.Y - y)[..., None] / (r * e)); q.C[:] = f32(col) * (1 - u * .25) + (1 - u) * 26; L.pon(q, al)
def _melena_e(L, k):
    x, y = k.hx, k.hy; f = _pulso(k)
    for i, (a, l, r) in enumerate(((-150, 62, 17), (-30, 62, 17), (-128, 88, 20), (-52, 88, 20), (-106, 112, 23), (-74, 112, 23), (-90, 126, 24))):
        s = 6 * math.sin(TAU * (fase(k) + i * .23)) - 11 * k.col; bx, by = polar(x, y - 22, a, 38); m1 = polar(bx, by, a, l * .5); t = polar(*m1, a + s * 2.2, l * .55)
        c = L.pieza(cadena([(bx, by), m1, t], r, 1.5, .3), M(46, 34, 82), contacto=.35)
        if c: d = np.hypot(c.X - bx, c.Y - by)[..., None] / l; c.C += (f32(SOL) - c.C) * ss(.62, 1.12, d) * min(1, .55 + .35 * f); L.pon(c)
def _cab_estrellado(L, k):
    x, y = k.hx, k.hy; f = _pulso(k); _melena_e(L, k)
    for d in (-1, 1): L.dibuja(elipse(x + d * 58, y + 4, 9, 17, d * 12), VIOL)
    h = L.pieza(funde(.28, elipse(x, y - 12, 59, 54), capsula(x - 22, y + 34, x + 22, y + 34, 29), capsula(x - 12, y + 50, x + 12, y + 50, 15)), VIOL); craneo(h, x, y + 2, 58, 58)
    for d in (-1, 1): relieve(h, elipse(x + d * 36, y + 13, 17, 9, d * -24), 1.); relieve(h, elipse(x + d * 25, y - 15, 25, 9, d * 16), 1.1)
    relieve(h, elipse(x, y + 52, 17, 11), .9)
    for q in ([(x + 48, y - 26), (x + 36, y - 6), (x + 46, y + 12), (x + 34, y + 30)], [(x - 50, y + 4), (x - 38, y + 20), (x - 42, y + 38)]): vena(h, q, SOL, (k.anim, k.t), 1.9)
    return h
def _cara_estrellado(L, k):
    x, y = k.hx, k.hy; g_banda(L, k, ORO_E, 4)
    L.dibuja(poligono([(x - 6, y - 4), (x + 6, y - 4), (x + 12, y + 17), (x, y + 23), (x - 12, y + 17)], 9, 2), VIOL, contacto=.35); _estrella_luz(L, x, y - 40, 19, _pulso(k))
def _pecho_estrellado(b, k):
    x, y, f = 256, k.ty - 14, _pulso(k)
    for i in range(26): u, v = (i * 73 % 97) / 97, (i * 41 % 89) / 89; mancha(b, 256 + (u - .5) * 150, 266 + v * 118, 1.5, 1.3, (224, 200, 255), .35 + .55 * abs(math.sin(TAU * (fase(k) + i * .17))), .8)
    brilla(b, x, y, 46, SOL, .42 * f)
    for i, a in enumerate((-162, -128, -52, -18, 20, 52, 90, 128, 160)):
        l = (62, 40, 40, 62, 50, 58, 74, 58, 50)[i]; q = [polar(x, y, a, 18), polar(x, y, a + 11, 18 + l * .34), polar(x, y, a - 8, 18 + l * .68), polar(x, y, a + 5, 18 + l)]; vena(b, q, SOL, (k.anim, k.t), 2.1)
        vena(b, [q[2], polar(*q[2], a + 46, l * .28)], SOL, (k.anim, k.t), 1.2)
def _armadura_e(L, k):
    f = _pulso(k); _estrella_luz(L, 256, k.ty - 14, 25, f)
    y = 388; L.dibuja(capsula(256 - k.w * .74, y - 2, 256 + k.w * .74, y - 2, 11), NOCHE, contacto=.4)
    for d in (-1, 1): L.dibuja(poligono(rect_(256 + d * 33, y - 2, 11, 11), 6, 2), ORO_E, contacto=.3)
    L.dibuja(poligono([(236, y - 17), (276, y - 17), (286, y - 1), (276, y + 16), (236, y + 16), (226, y - 1)], 9, 2), ORO_E, contacto=.4); L.dibuja(poligono(estrella(256, y, 12), 5), NOCHE, contacto=.2)
def _hombros_e(L, k):
    for d in (-1, 1):   # rodilleras y botas
        rx, px_ = 256 + d * (k.w * .74 + 13), 256 + d * (k.w * .80 + 13)
        L.dibuja(poligono(suave([(rx - 17, 340), (rx, 328), (rx + 17, 340), (rx + 13, 362), (rx, 374), (rx - 13, 362)]), 9, 1), NOCHE, contacto=.45); L.dibuja(cono(rx, 350, 90, 24, 9), ORO_E, contacto=.3); _estrella_luz(L, rx, 347, 8, _pulso(k))
        L.dibuja(capsula(px_ - 19, 392, px_ + 19, 392, 4.5), ORO_E, contacto=.3); L.dibuja(poligono([(px_ + d * 14, 412), (px_ + d * 36, 414), (px_ + d * 42, 428), (px_ + d * 12, 429)], 7, 2), ORO_E, contacto=.35)
    for d in (-1, 1):
        X, Y = 256 + d * (k.w * 1.62 + 12), k.hombros + 12
        for a, l in ((-100, 40), (-66, 56), (-32, 46)): q = a if d > 0 else 180 - a; L.dibuja(cono(*polar(X, Y, q, 25), q, l, 14), ORO_E, contacto=.35)
        L.dibuja(poligono(suave([(X - d * 42, Y - 8), (X - d * 22, Y - 34), (X + d * 14, Y - 36), (X + d * 40, Y - 10), (X + d * 41, Y + 14), (X + d * 10, Y + 5), (X - d * 26, Y + 12)]), 15, 1), NOCHE, contacto=.45)
        L.dibuja(cadena([(X - d * 30, Y + 11), (X + d * 8, Y + 4), (X + d * 40, Y + 13)], 4, 4), ORO_E, contacto=.3); _estrella_luz(L, X + d * 2, Y - 14, 10, _pulso(k))
def _chispa_e(L, x, y, r, a):
    c = L.pieza(poligono(estrella(x, y, r, 4, .36, a), 5), BLANCO, contacto=0)
    if c: u = c01(np.hypot(c.X - x, c.Y - y)[..., None] / r); c.C[:] = f32((255, 250, 220)) * (1 - u) + f32((255, 190, 60)) * u; L.pon(c)
def _esquirlas(L, k):
    for i in range(5):
        a = 360 * (fase(k) * (1 if k.anim == 'idle' else 0) + i / 5); z = math.sin(math.radians(a)); x, y = 256 + 150 * math.cos(math.radians(a)), 236 + 30 * z + 14 * math.sin(i * 2.1)
        _chispa_e(L, x, y, 10 + 3 * z, a * 2)
def _frente_e(L, k):
    if k.anim == 'attack' and .2 < k.t < .56:   # la energia se junta en el puno
        for i in range(7): q = 1 - ((k.t - .2) / .36 + i * .13) % 1; a = i * 51; p = polar(336, 214, a, 20 + 74 * q); _chispa_e(L, *p, 8 * q + 3, a)
alta('elestrellado', 'El Estrellado', cuerpo='bruto', piel=VIOL, ropa=VIOL, pantalon=osc(VIOL, .55), zapato=NOCHE, mano=NOCHE, w=60, grueso=1.22, cab=.70, aura=SOL, angulos=(((52, 98), (98, -30), (100, 160)), ((52, 98), (36, 74), (30, 66))), puno_y=96, puas=False, ataque='puno', puno_r=34, guante=_guantelete, impacto=_golpe_estrella, sep=27, e=.86, boca_dy=38, boca=25, tinta=(30, 14, 46), colmillos=False,
     cabeza=_cab_estrellado, cara=_cara_estrellado, pecho=_pecho_estrellado, medio=_armadura_e, sobre=_hombros_e, atras=_esquirlas, frente=_frente_e, adorno=62, chispas=M(255, 206, 80, 'gel'))
CATALOGO['elestrellado'].PESO = 1800
