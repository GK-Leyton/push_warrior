"""Pradera Esmeralda, dibujada al nivel de El Estrellado (la referencia de calidad)."""
import fieras
globals().update({n: v for n, v in vars(fieras).items() if not n.startswith("__")})   # tambien los ayudantes con guion bajo
HIERRO, BRONCE = Me(78, 80, 94), Me(172, 112, 58)
def lados(k): return [(d, 256 + d * k.S, k.hombros + 18) for d in (-1, 1)]     # centros de los hombros, en el lienzo
def bandas(L, k, m, y=392, w=19, g=4.5): [L.dibuja(capsula(256 + d * (k.w * .80 + 13) - w, y, 256 + d * (k.w * .80 + 13) + w, y, g), m, contacto=.3) for d in (-1, 1)]
def rodillas(L, k, m, borde): 
    for d in (-1, 1): x = 256 + d * (k.w * .74 + 13); L.dibuja(poligono(suave([(x - 17, 338), (x, 326), (x + 17, 338), (x + 13, 362), (x, 374), (x - 13, 362)]), 9, 1), m, contacto=.45); L.dibuja(cono(x, 344, 90, 26, 9), borde, contacto=.3)
def muneq(m, borde, r_=1.1):
    """Puno con brazalete ancho."""
    def f(L, x, y, a, mat, r):
        if r <= 38: L.dibuja(capsula(*polar(x, y, a, -r * 1.3), *polar(x, y, a, -r * .7), r * .84, r * .94), m); [L.dibuja(capsula(*polar(*polar(x, y, a, -r * q), a + 90, -r * .84), *polar(*polar(x, y, a, -r * q), a + 90, r * .84), r * .13), borde, contacto=.3) for q in (.72, 1.36)]
        puno(L, x, y, a, mat, r)
    return f

# ---------------------------------------------------------------- Slime: coloso de gelatina que se trago a sus victimas
GEL, GELO, NUC = dict(M(22, 122, 66, 'gel'), borde=.9), M(10, 66, 42, 'gel'), (190, 255, 70)
HV = M(170, 196, 120)
def _base_slime(L, k):
    f = 1 + .03 * k.r; q = [elipse(256, 412, 128 * f, 26), capsula(256, 330, 256, 366, 74, 66), elipse(256, 394, 108, 36), elipse(196 - 6 * k.col, 420, 62, 15), elipse(322 - 6 * k.col, 421, 66, 14)]; c = L.pieza(funde(.35, *q), GEL)
    if c: brilla(c, 256, 420, 80, NUC, .28); [mancha(c, x, y, r, r, (170, 255, 170), .35, .5) for x, y, r in ((176, 408, 6), (214, 392, 4), (318, 400, 7), (342, 414, 4), (290, 382, 4))]; [c.mezcla((235, 255, 235), c.segmento(x, y, x + 26, y - 6, 2.4) * .55) for x, y in ((168, 396), (300, 384))]; L.pon(c)
def _pecho_slime(b, k):
    f = pulso(k); brilla(b, 256, k.ty - 8, 60, NUC, .55 * f)
    for i in range(9): q = (fase(k) + i * .37) % 1; mancha(b, 256 + 62 * math.sin(i * 2.4) + 4 * math.sin(TAU * (q + i * .2)), 392 - 130 * q, 3 + i % 3, 3 + i % 3, (190, 255, 180), .5 * math.sin(math.pi * q), .5)
    for d in (-1, 1): b.mezcla((225, 255, 225), b.segmento(256 + d * 62 - 16, 282, 256 + d * 62 + 6, 276, 3) * .5)
def _dentro_slime(L, k):
    y = 4 * math.sin(TAU * fase(k)); f = pulso(k); gema(L, 256, k.ty - 12, 19, NUC, f)
    for (x, yy, a) in ((206, 316, 40), (304, 322, -35), (236, 366, 10)): p, q = polar(x, yy + y, a, 17), polar(x, yy + y, a, -17); L.dibuja(funde(.2, capsula(*p, *q, 4), *[elipse(z[0] + dx, z[1] + dy, 5, 5) for z in (p, q) for dx, dy in ((-3, -3), (3, 3))]), HV, contacto=.3)
    calavera(L, 286, 368 - y, 15, HV)
    c = L.pieza(elipse(256, k.ty - 14, k.S * .50, 66), GEL, contacto=0)   # velo de gelatina encima de lo que lleva dentro
    if c: c.C[:] = f32((26, 150, 80)); L.pon(c, .30)
def _cab_slime(L, k):
    x, y = k.hx, k.hy; s = 10 * k.col; h = L.pieza(funde(.4, elipse(x, y - 2, 66, 58), elipse(x, y + 40, 78, 34), capsula(x, y - 34, x + 4 - s * .5, y - 74, 38, 20), capsula(x + 4 - s * .5, y - 74, x + 20 - s * 1.6, y - 104, 19, 6)), GEL)
    brilla(h, x, y + 26, 60, NUC, .22); h.mezcla((235, 255, 235), h.segmento(x - 40, y - 24, x - 22, y - 50, 4.5) * .65); h.mezcla((235, 255, 235), h.disco(x - 46, y - 8, 4) * .6)
    for d in (-1, 1): h.C *= (1 - .75 * ss(1.4, .5, np.hypot((h.X - x - d * 29) / 27, (h.Y - y + 2) / 20)))[..., None]; linea(h, [(x + d * 8, y - 12), (x + d * 54, y - 34)], 5.5, (3, 26, 18))
    return h
def _baba(L, k):
    x, y = k.hx, k.hy; h = L.pieza(elipse(x, y + 32, 52, 30), GEL, contacto=0); q = dict(k.p, boca=max(k.p['boca'], .24))
    if h: h.C[:] = f32((16, 84, 50)); h.A = h.A * 0 + h.A * 0; 
    c = L.pieza(funde(.4, elipse(x, y + 30, 54, 28)), GEL, contacto=0, volumen=.5); c.boca(x, y + 30, q, 1.05, ancho=40, tinta=(2, 24, 16), dentro=(20, 60, 30), lengua=(90, 190, 60)); L.pon(c)
    for i, dx in enumerate((-30, 12, 34)): l = 10 + 9 * ((fase(k) + i * .37) % 1); L.dibuja(capsula(x + dx, y + 42, x + dx, y + 46 + l, 3.4, 4.6), GEL, contacto=.1)
def _puno_slime(L, x, y, a, mat, r):
    c = L.pieza(funde(.35, elipse(x, y, r * 1.28, r * 1.20), *[elipse(*polar(*polar(x, y, a, r * .85), a + 90, d * r * .62), r * .46, r * .52) for d in (-1.2, -.4, .4, 1.2)]), GEL)
    if c: brilla(c, x, y, r, NUC, .35); c.mezcla((235, 255, 235), c.segmento(x - r * .6, y - r * .4, x - r * .1, y - r * .75, r * .12) * .6); L.pon(c)
    if k_goteo(): L.dibuja(capsula(x + r * .3, y + r, x + r * .3, y + r * (1.3 + .4 * math.sin(TAU * motor.MOMENTO[1])), 4, 6), GEL, contacto=.1)
def k_goteo(): return motor.MOMENTO[0] == 'idle'
def _sobre_slime(L, k):
    for d, x, y in lados(k):
        for a, l, r in ((-96, 38, 15), (-60, 46, 14), (-26, 34, 12)): q = a if d > 0 else 180 - a; L.dibuja(cadena([polar(x, y, q, 18), polar(x, y, q + 10 * d, 18 + l * .5), polar(x, y, q - 6 * d, 18 + l + 3 * k.r)], r, 3, .3), GEL, contacto=.2)
def _salpica(L, k):
    if k.anim == 'attack': L.particulas(gotas(k.t, .575, 13, 480, 4, SUELO - 20, r0=17), GEL)
    if k.anim in ('damage', 'death'): L.particulas(gotas(k.t, .03, 9, 430, 11, 250, r0=13, abre_y=80), GEL)
def pose_gelatina(anim, t):
    """Al morir se derrite: se hincha, se desploma y queda hecho charco."""
    p = pose(anim, t)
    if anim == 'death': p.update(giro=0., alto_y=0., lag=p['lag'] * .4, est=kf(t, (0, 1), (.08, .86), (.24, 1.10), (.42, 1.06), (.72, .52), (.84, .60), (1.15, .30), (1.7, .24)))
    return p
alta('slime', 'Slime', pose_=pose_gelatina, cuerpo='bruto', piel=GEL, ropa=GEL, sin_piernas=True, base=_base_slime, w=58, grueso=1.3, cab=.80, aura=NUC, luz=NUC, puas=False, sep=34, e=1.05, ojo_y=2, sin_boca=True, orejas=False, ataque='aplasta', guante=_puno_slime, cabeza=_cab_slime, cara=_baba, pecho=_pecho_slime, medio=_dentro_slime, sobre=_sobre_slime, frente=lambda L, k: (L.local(), _salpica(L, k)), adorno=46)

# ---------------------------------------------------------------- Goblin: caudillo de guerra
CUERO, HUESO_S = T_(86, 54, 34), HUE_S; RUNA = (176, 255, 50)
def _cab_caudillo(L, k):
    x, y = k.hx, k.hy
    for i in range(7): a = -90 + (i - 3) * 15; L.dibuja(cadena([polar(x, y - 24, a, 34), polar(x, y - 24, a - 4 * k.col, 66), polar(x, y - 24, a - 11 * k.col, 104 - 5 * abs(i - 3))], 12, 2, .3), M(150, 34, 30), contacto=.35)
    h = _cab_goblin(L, k)
    for d in (-1, 1): poli(h, [(x + d * 12, y + 12), (x + d * 56, y + 2), (x + d * 54, y + 12), (x + d * 14, y + 21)], (190, 36, 30), .85); poli(h, [(x + d * 20, y + 24), (x + d * 50, y + 18), (x + d * 48, y + 26)], (190, 36, 30), .75)
    L.dibuja(capsula(x - 55, y - 40, x + 55, y - 40, 7), CUERO, contacto=.3); return h
def _cara_caudillo(L, k):
    x, y = k.hx, k.hy; L.dibuja(poligono(suave([(x - 9, y - 12), (x + 9, y - 12), (x + 19, y + 14), (x + 4, y + 35), (x - 17, y + 16)]), 12, 1), VERDE, contacto=.4); L.dibuja(aro(x + 1, y + 33, 7.5, 2.4), ORO, contacto=.2); calavera(L, x, y - 46, 14, HUESO_S, RUNA)
    for d in (-1, 1): L.dibuja(cono(x + d * 25, y + 49, -90 + d * 10, 26, 6.5), HUESO_S, contacto=.3)
def _pecho_caudillo(b, k):
    for d in (-1, 1): vena(b, [(256 + d * 54, k.ty - 40), (256 + d * 40, k.ty - 26), (256 + d * 50, k.ty - 12), (256 + d * 30, k.ty - 4)], RUNA, (k.anim, k.t), 2.2)
    [surco(b, [(218 + i * 9, k.ty - 14), (228 + i * 9, k.ty + 22)], 2.2, .8) for i in range(3)]
def _correas(L, k):
    L.dibuja(cadena([(200, 278), (256, 322), (300, 356)], 8, 8), CUERO, contacto=.4); L.dibuja(cadena([(312, 278), (256, 322), (212, 356)], 8, 8), CUERO, contacto=.4); L.dibuja(elipse(256, 322, 19, 17), HIERRO, contacto=.4); gema(L, 256, 322, 10, RUNA, pulso(k))
    L.dibuja(poligono([(204, 366), (308, 366), (314, 398), (298, 420 + 3 * k.col), (280, 400), (256, 432 + 4 * k.col), (232, 400), (214, 418 + 3 * k.col), (198, 398)], 10, 2), CUERO, contacto=.4); L.dibuja(capsula(206, 366, 306, 366, 10), T_(54, 36, 26), contacto=.3)
    for i, x in enumerate((222, 256, 290)): calavera(L, x, 368 + 2 * (i == 1), 12 if i == 1 else 9, HUESO_S, RUNA if i == 1 else None)
def _hombros_caudillo(L, k):
    for d, x, y in lados(k):
        for a, l in ((-108, 34), (-72, 50), (-36, 42)): q = a if d > 0 else 180 - a; L.dibuja(cono(*polar(x, y, q, 22), q, l, 11), HUESO_S, contacto=.35)
        L.dibuja(poligono(suave([(x - d * 38, y - 6), (x - d * 18, y - 32), (x + d * 16, y - 32), (x + d * 38, y - 8), (x + d * 36, y + 16), (x, y + 6), (x - d * 26, y + 14)]), 14, 1), HIERRO, contacto=.45)
        if d > 0: calavera(L, x + 2, y - 8, 17, HUESO_S, RUNA)
        else: [L.dibuja(elipse(x + q, y - 8 - abs(q) * .1, 4, 4), BRONCE, contacto=.2) for q in (-20, 0, 20)]
    bandas(L, k, CUERO, 396, 18, 7); rodillas(L, k, HIERRO, HUESO_S)
def _alfanjon(L, P, k):
    L.dibuja(capsula(*P(-26), *P(18), 7), CUERO); L.dibuja(elipse(*P(-30), 9, 9), BRONCE); L.dibuja(capsula(*P(18, -20), *P(18, 20), 6.5), BRONCE, contacto=.3)
    c = L.pieza(poligono([P(20, -11), P(58, -17), P(104, -22), P(122, -4), P(116, 16), P(98, 27), P(92, 16), P(78, 26), P(72, 14), P(58, 23), P(52, 11), P(38, 18), P(34, 10), P(20, 11)], 10, .5), ACERO)
    if c: linea(c, [P(28, -7), P(60, -12), P(102, -16)], 1.6, (240, 246, 250), .8); [mancha(c, *P(a, b), r, r * .8, (120, 20, 18), .8, .6) for a, b, r in ((96, 18, 8), (110, 6, 6), (76, 18, 5))]; vena(c, [P(30, 0), P(48, 3), P(62, -3), P(80, 3), P(98, -1)], RUNA, (k.anim, k.t), 1.6); L.pon(c)
alta('goblin', 'Goblin', aura=RUNA, piel=VERDE, ropa=VERDE, pantalon=osc(VERDE, .72), zapato=None, garras=HUE_S, w=50, grueso=1.16, cab=.70, colmillos=True, puas=False, sep=31, e=.98, boca=34, boca_dy=40, cabeza=_cab_caudillo, cara=_cara_caudillo, pecho=_pecho_caudillo, medio=_correas, sobre=_hombros_caudillo, guante=muneq(CUERO, HIERRO), adorno=34, ojo=dict(blanco=(255, 206, 40), iris=(200, 50, 10), rpup=11), tinta=(26, 36, 12), chispas=M(120, 30, 26), arma=_alfanjon, estela=(214, 255, 150))

# ---------------------------------------------------------------- Birdman: aguila de guerra
PLU, PLUO, CREMA, PICO = M(112, 66, 38), M(70, 40, 28), M(196, 168, 120), Me(226, 160, 40); FUE = (255, 150, 40)
def plumas(L, pts, m, largo, r, ang, abre=0):
    """Hilera de plumas afiladas en los puntos dados."""
    n = len(pts)
    for i, (x, y) in enumerate(pts): a = ang + abre * (i - (n - 1) / 2); L.dibuja(poligono(suave([polar(x, y, a + 90, r), polar(*polar(x, y, a, largo * .6), a + 90, r * .8), polar(x, y, a, largo), polar(*polar(x, y, a, largo * .6), a - 90, r * .8), polar(x, y, a - 90, r)], 3), r * .9, .5), m, contacto=.35)
def _alas_aguila(L, k):
    L.local(); al = math.sin(TAU * fase(k)) * .5 + .3
    if k.anim == 'attack': al = kf(k.t, (0, .3), (.28, 1.7), (.44, 1.2), (.58, -1.2), (.82, .5), (1, .3))
    if k.anim == 'death': al = kf(k.t, (0, .3), (.2, 1), (.9, -1.7))
    for d in (-1, 1): ala_plumas(L, 256 + d * 34, k.hombros + 26, d, 1.02 * plegada(k.p, d), al, PLUO)
def _cab_aguila(L, k):
    x, y = k.hx, k.hy
    for i, a in enumerate((-138, -118, -98, -80, -60, -40)): L.dibuja(cadena([polar(x, y - 10, a, 36), polar(x, y - 10, a - 5 * k.col, 70), polar(x, y - 10, a - 13 * k.col, 112 - 6 * abs(i - 2.5))], 13, 2.5, .3), M(186, 34, 34), contacto=.35)
    plumas(L, [(x + q * 15, y + 32 - abs(q) * 5) for q in (-4, -3, -2, 2, 3, 4)], PLU, 48, 13, 90, -13)
    h = L.pieza(funde(.35, elipse(x, y - 10, 58, 52), elipse(x, y + 18, 48, 36)), PLU)
    for d in (-1, 1): poli(h, suave([(x + d * 6, y + 6), (x + d * 20, y - 16), (x + d * 56, y - 34), (x + d * 58, y + 4), (x + d * 34, y + 26)]), CREMA['med'], .85); h.C *= (1 - .72 * ss(1.4, .5, np.hypot((h.X - x - d * 27) / 24, (h.Y - y + 4) / 18)))[..., None]; poli(h, [(x + d * 5, y + 2), (x + d * 12, y - 15), (x + d * 62, y - 42), (x + d * 58, y - 22), (x + d * 24, y - 7)], (30, 16, 12))
    return h
def _pico(L, k):
    x, y = k.hx, k.hy; ab = max(k.p['boca'], .08); L.dibuja(poligono(suave([(x - 15, y + 16), (x + 15, y + 16), (x + 9, y + 38 + 26 * ab), (x, y + 46 + 28 * ab), (x - 9, y + 38 + 26 * ab)]), 9, 1), osc(PICO, .7), contacto=.35)
    c = L.pieza(poligono(suave([(x - 13, y - 14), (x + 13, y - 14), (x + 23, y + 4), (x + 17, y + 24), (x + 5, y + 40), (x, y + 56), (x - 5, y + 40), (x - 17, y + 24), (x - 23, y + 4)]), 17, 1), PICO, contacto=.5)
    if c: [poli(c, [(x + d * 6, y + 3), (x + d * 14, y - 2), (x + d * 14, y + 5)], (30, 12, 8)) for d in (-1, 1)]; linea(c, [(x, y - 8), (x, y + 44)], 2, (255, 236, 170), .5); L.pon(c)
def _pecho_aguila(b, k):
    mancha(b, 256, k.ty + 8, 40, 66, CREMA['med'], .8, .3)
    for f in range(7):
        for q in range(-3, 4): x, y = 256 + q * 17 + (f % 2) * 8.5, 282 + f * 17; surco(b, [(x - 7, y - 3), (x, y + 5), (x + 7, y - 3)], 1.7, .42)
def _arnes_aguila(L, k):
    [L.dibuja(cadena([(256 + d * 62, 276), (256 + d * 34, 300), (256, 318)], 8, 9), BRONCE, contacto=.4) for d in (-1, 1)]; gema(L, 256, 318, 15, FUE, pulso(k), BRONCE)
    L.dibuja(capsula(208, 372, 304, 372, 10), T_(74, 40, 30), contacto=.4); plumas(L, [(256 + q * 14, 376) for q in (-3, 3, -2, 2, -1, 1, 0)], M(150, 34, 34), 50, 11, 90 + 4 * k.col, 0); L.dibuja(poligono(rombo(256, 374, 20, 17), 8, 2), BRONCE, contacto=.4)
def _hombros_aguila(L, k):
    for d, x, y in lados(k):
        plumas(L, [polar(x, y, a if d > 0 else 180 - a, 20) for a in (70, 40, 10, -20)], PLUO, 46, 13, 52 if d > 0 else 128, -16 * d); plumas(L, [polar(x, y - 6, a if d > 0 else 180 - a, 12) for a in (60, 20, -20)], PLU, 40, 13, 34 if d > 0 else 146, -20 * d)
        L.dibuja(poligono(suave([(x - d * 34, y - 4), (x - d * 14, y - 32), (x + d * 18, y - 30), (x + d * 34, y - 6), (x + d * 10, y + 4)]), 13, 1), BRONCE, contacto=.45); L.dibuja(cono(x + d * 6, y - 26, -90 + d * 26, 40, 11), PICO, contacto=.3)
    rodillas(L, k, BRONCE, PICO)
alta('birdman', 'Birdman', piel=PLU, ropa=PLU, pantalon=PLUO, zapato=None, garras=M(44, 34, 34, 'hueso'), mano=PICO, w=52, grueso=1.12, cab=.72, aura=FUE, puas=False, dedos=1.75, orejas=False, sep=31, e=.92, sin_boca=True, ataque='salto', cabeza=_cab_aguila, cara=_pico, atras=_alas_aguila, pecho=_pecho_aguila, medio=_arnes_aguila, sobre=_hombros_aguila, adorno=34, chispas=PLU)

# ---------------------------------------------------------------- Lizardman: cocodrilo gladiador
LAG, LAGO, VIE, CRE = M(52, 112, 62), M(28, 72, 46), M(160, 168, 96), M(226, 112, 34); AMB = (255, 176, 30)
def _cola_lag(L, k):
    L.local(); q = plegada(k.p, 1); p = curva(286, 344, 38, 190, -128 - 22 * k.col, 8); L.dibuja(cadena(p, 32, 5, .4), LAGO)
    for i in range(1, 7): a = math.degrees(math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0])); r = 32 - 3.8 * i; L.dibuja(cono(*polar(*p[i], a + 90, r * .8), a + 72, 24 - 1.6 * i, 8), CRE, contacto=.3)
def _cab_lag(L, k):
    x, y = k.hx, k.hy
    for i, a in enumerate((-150, -128, -108, -90, -72, -52, -30)): L.dibuja(cono(*polar(x, y - 12, a, 38), a - 7 * k.col, 60 - 7 * abs(i - 3), 12), CRE, contacto=.35)
    for d in (-1, 1): L.dibuja(poligono(suave([(x + d * 40, y - 10), (x + d * 92, y - 24 + 6 * k.col), (x + d * 80, y + 2), (x + d * 96, y + 18 + 5 * k.col), (x + d * 74, y + 28), (x + d * 44, y + 34)]), 14, 1), LAGO, contacto=.35)
    h = L.pieza(funde(.35, elipse(x, y - 12, 56, 46), elipse(x, y + 18, 46, 36)), LAG); escamas(h, x - 60, y - 60, x + 60, y - 28, 12, .4)
    for d in (-1, 1): h.C *= (1 - .7 * ss(1.4, .5, np.hypot((h.X - x - d * 31) / 22, (h.Y - y + 22) / 16)))[..., None]; relieve(h, elipse(x + d * 32, y - 38, 25, 10, d * -20), 1.3)
    return h
def _pecho_lag(b, k):
    escamas(b, 170, 262, 342, 400, 14, .38); poli(b, suave([(226, 280), (286, 280), (292, 330), (284, 410), (228, 410), (220, 330)]), VIE['med'], .92); [surco(b, [(222, 296 + i * 16), (256, 301 + i * 16), (290, 296 + i * 16)], 2.4, .6) for i in range(8)]
    [linea(b, [(292 + i * 9, 284), (276 + i * 9, 320)], 2, (120, 34, 30), .85) for i in range(3)]
def _arnes_lag(L, k):
    L.dibuja(cadena([(198, 276), (250, 316), (306, 352)], 9, 9), T_(80, 48, 32), contacto=.4); L.dibuja(elipse(254, 318, 22, 20), BRONCE, contacto=.4); gema(L, 254, 318, 12, AMB, pulso(k))
    L.dibuja(capsula(206, 370, 306, 370, 11), T_(80, 48, 32), contacto=.4); [L.dibuja(poligono([(256 + q * 24 - 12, 372), (256 + q * 24 + 12, 372), (256 + q * 26 + 10, 404), (256 + q * 26 - 3 * k.col, 418), (256 + q * 26 - 10, 404)], 7, 2), BRONCE, contacto=.4) for q in (-2, 2, -1, 1, 0)]
def _hombros_lag(L, k):
    for d, x, y in lados(k):
        for a, l in ((-104, 40), (-66, 54), (-30, 44)): q = a if d > 0 else 180 - a; L.dibuja(cono(*polar(x, y, q, 22), q, l, 13), CRE, contacto=.35)
        for i in range(3): r = 40 - i * 7; L.dibuja(poligono(suave([(x - d * r * .9, y + 10 - i * 13), (x - d * r * .5, y - 10 - i * 12), (x + d * r * .5, y - 10 - i * 12), (x + d * r, y + 10 - i * 13), (x, y + 18 - i * 13)]), 11, 1), BRONCE if i % 2 else osc(BRONCE, .7), contacto=.5)
    bandas(L, k, BRONCE, 394, 18, 6); rodillas(L, k, BRONCE, CRE)
alta('lizardman', 'Lizardman', piel=LAG, ropa=LAG, cuerpo='bruto', pantalon=LAGO, zapato=None, garras=HUE_S, w=54, grueso=1.12, cab=.76, aura=AMB, puas=CRE, dedos=1.9, orejas=False, sep=37, ojo_y=-22, e=.92, sin_boca=True, ataque='zarpa', cabeza=_cab_lag, cara=lambda L, k: fauces(L, k, LAG, VIE, 45), atras=_cola_lag, pecho=_pecho_lag, medio=_arnes_lag, sobre=_hombros_lag, adorno=30, estela=(255, 214, 150), chispas=M(120, 30, 26))

# ---------------------------------------------------------------- Tantun: titan de madera viva con garrote
CORT, CORTO, ALB = dict(M(182, 116, 62), brillo=.10), dict(M(112, 70, 42), brillo=.08), M(214, 160, 94); SAV = (255, 150, 30); HOJ = M(92, 140, 48)
def corteza(c, x0, x1, n, a=.6, s=0.):
    """Vetas hondas de corteza, onduladas."""
    for i in range(n):
        o = x0 + (x1 - x0) * i / (n - 1) + 5 * np.sin(c.Y / 23 + i * 2.1 + s) + 2.4 * np.sin(c.Y / 8 + i); m = np.abs(c.X - o); g = 1.6 + 1.6 * np.sin(c.Y / 31 + i * 1.7) ** 2
        c.mezcla((38, 20, 12), ss(g + 1.4, g * .4, m) * a); c.mezcla((226, 168, 104), ss(1.6, .3, np.abs(c.X - o - g - 1.4)) * a * .32)
def _cab_tronco(L, k):
    x, y = k.hx, k.hy
    for d, a, l in ((-1, -132, 74), (1, -46, 82), (-1, -112, 58), (1, -72, 50)):
        b = polar(x + d * 26, y - 62, a, 8); p1 = polar(*b, a, l * .55); p2 = polar(*p1, a + d * 20 - 5 * k.col, l * .5); L.dibuja(funde(.2, cadena([b, p1, p2], 12, 3, .3), capsula(*p1, *polar(*p1, a - d * 34, l * .36), 6, 2)), CORTO, contacto=.3)
        for q in (-30, 10, 46): L.dibuja(poligono(suave([p2, polar(*p2, a + q - 16, 11), polar(*p2, a + q - 8 * k.col, 23), polar(*p2, a + q + 16, 11)], 3), 6, .5), HOJ, contacto=.25)
    h = L.pieza(poligono([(x - 58, y - 66), (x + 58, y - 70), (x + 60, y - 10), (x + 54, y + 40), (x + 28, y + 62), (x - 28, y + 62), (x - 54, y + 40), (x - 61, y - 10)], 34, 7), CORT); corteza(h, x - 56, x + 56, 9, .55)
    for d in (-1, 1): h.C *= (1 - .88 * ss(1.35, .6, np.hypot((h.X - x - d * 28) / 26, (h.Y - y + 2) / 19)))[..., None]; relieve(h, elipse(x + d * 32, y + 26, 18, 10, d * -26), 1.1)
    return h
def _cara_tronco(L, k):
    x, y = k.hx, k.hy; c = L.pieza(elipse(x + 1, y - 68, 60, 14), ALB, contacto=.35, volumen=.35)   # corte del tronco, con anillos
    if c: u = np.hypot((c.X - x + 6) / 60, (c.Y - y + 68) / 14); [c.mezcla((120, 74, 36), ss(.05, .015, np.abs(u - q)) * .8) for q in (.18, .40, .62, .84)]; linea(c, [(x - 6, y - 68), (x + 34, y - 73)], 1.4, (90, 50, 26), .8); L.pon(c)
    for d in (-1, 1): L.dibuja(poligono(suave([(x + d * 3, y - 5), (x + d * 16, y - 22), (x + d * 60, y - 44), (x + d * 68, y - 30), (x + d * 34, y - 12), (x + d * 8, y + 5)]), 10, 1), CORTO, contacto=.5)
    L.dibuja(funde(.2, capsula(x, y - 4, x + 5, y + 18, 8, 10), capsula(x + 5, y + 14, x + 26, y + 20, 7, 3)), CORT, contacto=.4)
    ab = max(k.p['boca'], .14); c = L.pieza(poligono([(x - 38, y + 33), (x - 14, y + 29), (x + 14, y + 29), (x + 38, y + 33), (x + 30, y + 48 + 16 * ab), (x, y + 53 + 20 * ab), (x - 30, y + 48 + 16 * ab)], 8, 1), dict(M(36, 14, 8), brillo=0), contacto=0, volumen=-.5)
    if c: brilla(c, x, y + 44 + 10 * ab, 24, SAV, .5 + .6 * ab); L.pon(c)
    for i, q in enumerate((-30, -18, -6, 6, 18, 30)): L.dibuja(cono(x + q, y + 30 + abs(q) * .08, 90 + q * .3, (17, 12, 15, 11, 14, 17)[i], 6), ALB, contacto=.15); i % 2 and L.dibuja(cono(x + q * .8 - 6, y + 51 + 17 * ab, -90, 12, 5), ALB, contacto=.15)
def _pecho_tronco(b, k):
    corteza(b, 170, 342, 13, .5, 1.); x, y = 256, k.ty + 16; u = np.hypot((b.X - x) / 21, (b.Y - y) / 34)
    b.mezcla((52, 28, 16), ss(1.5, 1.1, u) * .9); b.mezcla((20, 8, 4), ss(1.05, .9, u)); brilla(b, x, y, 26, SAV, .8 * pulso(k))
    for q in ([(238, 296), (222, 282), (226, 266)], [(276, 300), (294, 288), (288, 270)], [(240, 372), (226, 386), (232, 404)], [(274, 374), (290, 384), (284, 404)]): vena(b, q, SAV, (k.anim, k.t), 2.2)
    for a, c_, r in ((206, 334, 9), (310, 350, 8)): v = np.hypot((b.X - a) / r, (b.Y - c_) / r / 1.3); b.mezcla((46, 24, 14), ss(1.2, .8, v) * .85); b.mezcla((150, 96, 54), ss(.2, .06, np.abs(v - .55)) * .8)
def _raices(L, k):
    gema(L, 256, k.ty + 16, 13, SAV, pulso(k), None, lambda r: elipse(256, k.ty + 16, r, r * 1.5))
    for d in (-1, 1): L.dibuja(cadena([(256 + d * 60, 276), (256 + d * 26, 298), (256 + d * 34, 330), (256 + d * 14, 366), (256 + d * 40, 396)], 9, 5, .3), CORTO, contacto=.45); [L.dibuja(poligono(suave([(a, b), (a + d * 8, b - 9), (a + d * 20, b - 6), (a + d * 10, b + 5)], 3), 6, .5), HOJ, contacto=.25) for a, b in ((256 + d * 34, 326), (256 + d * 48, 284))]
    L.dibuja(cadena([(204, 374), (256, 384), (308, 374)], 9, 9), T_(120, 84, 48), contacto=.4); [L.dibuja(capsula(228 + i * 28, 372, 224 + i * 28, 396, 2.5), T_(60, 38, 24), contacto=.2) for i in range(3)]
def _hombros_tronco(L, k):
    for d, x, y in lados(k):
        for a, l, r in ((-112, 34, 10), (-80, 56, 13), (-44, 44, 11), (-12, 26, 9)): q = a if d > 0 else 180 - a; p = polar(x, y, q, 22 + l * .6); L.dibuja(cadena([polar(x, y, q, 18), p, polar(*p, q + d * 22, l * .5)], r, 2.5, .3), CORTO, contacto=.35)
        c = L.pieza(poligono([(x - d * 40, y - 8), (x - d * 20, y - 32), (x + d * 16, y - 34), (x + d * 42, y - 10), (x + d * 34, y + 10), (x + d * 22, y + 2), (x + d * 10, y + 18), (x - d * 6, y + 4), (x - d * 22, y + 15)], 14, 2), CORT, contacto=.5)
        if c: corteza(c, x - 40, x + 40, 6, .6); L.pon(c)
        L.dibuja(elipse(x - d * 6, y - 27, 25, 8, d * 6), M(84, 118, 46), contacto=.25); [L.dibuja(funde(.2, capsula(x + d * a, y - 32, x + d * a, y - 42, 3.4), elipse(x + d * a, y - 43, r, r * .6)), M(206, 84, 44), contacto=.2) for a, r in ((-16, 8), (0, 6))]
    for d in (-1, 1):   # raices en los pies
        x = 256 + d * (k.w * .80 + 13); [L.dibuja(cadena([(x + q * 6, 400), (x + q * 17, 416), (x + q * 31, 427)], 8, 2.5, .3), CORTO, contacto=.3) for q in (-1, 1, .2)]
def _garrote(L, P, k):
    L.dibuja(capsula(*P(-30), *P(30), 7.5, 9), CORTO); [L.dibuja(capsula(*P(a, -8), *P(a + 5, 8), 3.2), T_(150, 110, 70), contacto=.25) for a in (-16, -4, 8)]
    for a, b, l in ((56, 1, 26), (56, -1, 26), (82, 1, 32), (82, -1, 32), (106, 1, 28), (106, -1, 28)): p = P(a, b * 14); q = P(a + 12, b * (14 + l)); L.dibuja(cono(*p, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), l + 4, 9), HUE_S, contacto=.3)
    c = L.pieza(funde(.3, capsula(*P(26), *P(70), 11, 21), capsula(*P(70), *P(112), 22, 27)), CORT)
    if c: vena(c, [P(34, 0), P(50, 6), P(64, -5), P(80, 7), P(96, -6), P(118, 4)], SAV, (k.anim, k.t), 2.4); [surco(c, [P(40, q), P(76, q * 1.7), P(120, q * 1.5)], 2, .7) for q in (-8, 8)]; L.pon(c)
    L.dibuja(cono(*P(122), math.degrees(math.atan2(P(1)[1] - P(0)[1], P(1)[0] - P(0)[0])), 34, 11), HUE_S, contacto=.3); [L.dibuja(capsula(*P(a, -r), *P(a, r), 4.5), HIERRO, contacto=.35) for a, r in ((44, 15), (94, 25))]
alta('tantun', 'Tantun', cuerpo='bruto', piel=CORT, ropa=CORT, pantalon=CORTO, zapato=CORTO, w=56, grueso=1.14, cab=.78, aura=SAV, luz=SAV, puas=CORTO, orejas=False, sep=33, e=.92, sin_boca=True, cabeza=_cab_tronco, cara=_cara_tronco, pecho=_pecho_tronco, medio=_raices, sobre=_hombros_tronco, arma=_garrote, guante=muneq(CORTO, T_(150, 110, 70)), adorno=34, estela=(255, 214, 140), chispas=ALB)

# ---------------------------------------------------------------- Golem: fortaleza runica que camina
ROCA, ROCAO, LIQ = material((168, 166, 170), 'piedra'), material((112, 110, 120), 'piedra'), T_(110, 160, 62); RUN = (255, 182, 44)
def losa(L, pts, m=None, r=14, runa=None, k=None, con=.5):
    """Bloque tallado, con arista desportillada y runa opcional."""
    c = L.pieza(poligono(pts, r, 3), m or ROCA, contacto=con)
    if not c: return
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; x, y, a, b = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)
    surco(c, [(x - a * .34, y - b * .5), (x - a * .20, y - b * .12), (x - a * .32, y + b * .14)], 2, .7); surco(c, [(x + a * .5, y + b * .10), (x + a * .24, y + b * .24), (x + a * .28, y + b * .5)], 1.8, .6)
    if runa: vena(c, [(x + p * a, y + q * b) for p, q in runa], RUN, (k.anim, k.t), 2.2)
    L.pon(c)
def _cab_fortaleza(L, k):
    x, y = k.hx, k.hy
    for d in (-1, 1): losa(L, [(x + d * 40, y - 30), (x + d * 74, y - 78), (x + d * 92, y - 118), (x + d * 86, y - 60), (x + d * 66, y - 6)], ROCAO, 15)
    losa(L, [(x - 44, y + 24), (x + 44, y + 24), (x + 38, y + 50 + 12 * k.p['boca']), (x + 18, y + 64 + 14 * k.p['boca']), (x - 18, y + 64 + 14 * k.p['boca']), (x - 38, y + 50 + 12 * k.p['boca'])], ROCAO, 14)
    h = L.pieza(poligono([(x - 58, y - 40), (x - 40, y - 64), (x + 40, y - 64), (x + 58, y - 40), (x + 58, y + 14), (x + 40, y + 34), (x + 12, y + 28), (x, y + 36), (x - 12, y + 28), (x - 40, y + 34), (x - 58, y + 14)], 20, 3), ROCA)
    poli(h, [(x - 54, y - 20), (x - 10, y - 5), (x + 10, y - 5), (x + 54, y - 20), (x + 48, y + 11), (x + 14, y + 13), (x, y + 3), (x - 14, y + 13), (x - 48, y + 11)], (10, 8, 12), .95)
    [surco(h, [(x + q * 13, y + 18), (x + q * 12, y + 34)], 2.6, .8) for q in (-2, -1, 1, 2)]; surco(h, [(x + 30, y - 64), (x + 22, y - 44), (x + 34, y - 30)], 2.2, .8); return h
def _frente_fortaleza(L, k):
    x, y = k.hx, k.hy; losa(L, [(x - 66, y - 34), (x - 58, y - 48), (x, y - 36), (x + 58, y - 48), (x + 66, y - 34), (x + 14, y - 10), (x, y - 4), (x - 14, y - 10)], ROCA, 11); losa(L, [(x - 13, y - 40), (x - 9, y - 78), (x, y - 102), (x + 9, y - 78), (x + 13, y - 40), (x, y - 28)], ROCAO, 11); gema(L, x, y - 50, 8, RUN, pulso(k))
    L.dibuja(elipse(x - 34, y - 50, 21, 7, 14), LIQ, contacto=.25)
def _pecho_fortaleza(b, k):
    for q in ([(196, 296), (222, 304), (214, 336), (236, 352), (228, 392)], [(314, 292), (290, 306), (300, 338), (278, 354), (288, 396)], [(236, 352), (256, 362), (278, 354)]): vena(b, q, RUN, (k.anim, k.t), 2.6)
def _coraza_fortaleza(L, k):
    f = pulso(k)
    for d in (-1, 1):
        losa(L, [(256 + d * a, y) for a, y in ((8, 270), (62, 262), (76, 286), (66, 316), (30, 326), (12, 312))], None, 15); losa(L, [(256 + d * a, y) for a, y in ((28, 332), (56, 324), (54, 350), (30, 356))], ROCAO, 10); losa(L, [(256 + d * a, y) for a, y in ((24, 360), (50, 354), (48, 380), (22, 384))], ROCAO, 10)
    losa(L, [(214, 268), (298, 268), (308, 282), (262, 356), (250, 356), (204, 282)], ROCAO, 15); T = lambda e: [(256 - 32 * e, 298 - 17 * e), (256 + 32 * e, 298 - 17 * e), (256, 298 + 38 * e)]
    c = L.pieza(poligono(T(1.), 9, 1), M(*RUN, 'gel'), contacto=.4)
    if c: c.C += (f32((255, 236, 160)) - c.C) * min(1, .45 + .4 * f); L.pon(c)
    L.dibuja(poligono(T(.62), 7, 1), ROCAO, contacto=.3); c = L.pieza(capsula(256, 292, 256, 318, 4, 2.5), M(*RUN, 'gel'), contacto=0)
    if c: c.C += (f32((255, 240, 180)) - c.C) * min(1, .5 + .4 * f); L.pon(c)
    losa(L, [(202, 384), (310, 384), (304, 408), (274, 412), (256, 428), (238, 412), (208, 408)], ROCA, 12); L.dibuja(elipse(214, 268, 25, 8, -8), LIQ, contacto=.25); L.dibuja(elipse(298, 384, 20, 6, 6), LIQ, contacto=.25)
def _torres(L, k):
    for d, x, y in lados(k):
        Q = lambda *v: [(x + d * a, y + b) for a, b in v]
        for a, b, l in ((-16, -28, 34), (6, -32, 48), (28, -22, 36)): losa(L, Q((a - 10, b + 14), (a - 7, b - l * .6), (a + 2, b - l), (a + 9, b - l * .55), (a + 12, b + 14)), ROCAO, 9)
        losa(L, Q((-46, -10), (-26, -36), (20, -38), (48, -12), (46, 18), (18, 28), (-28, 22)), ROCA, 18, ((-.14, -.14), (.02, .02), (-.06, .16), (.14, .06), (.20, .24)), k); L.dibuja(elipse(x - d * 10, y - 34, 26, 8, d * 6), LIQ, contacto=.25)
        rx, px_ = 256 + d * (k.w * .74 + 13), 256 + d * (k.w * .80 + 13); losa(L, [(rx - 21, 336), (rx, 324), (rx + 21, 336), (rx + 17, 362), (rx - 17, 362)], ROCA, 11); losa(L, [(px_ - 25, 384), (px_ + 25, 384), (px_ + 34 + d * 5, 428), (px_ - 34 + d * 5, 428)], ROCAO, 13)
def _maza_roca(L, x, y, a, mat, r):
    P = lambda l, d: polar(*polar(x, y, a, l * r), a + 90, d * r); k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1])
    losa(L, [P(-1.7, -.95), P(-1.7, .95), P(-.6, 1.25), P(-.6, -1.25)], ROCAO, r * .5); losa(L, [P(-.7, -1.2), P(-.7, 1.2), P(.7, 1.4), P(1.1, .7), P(1.1, -.7), P(.7, -1.4)], ROCA, r * .7, ((-.2, -.2), (0, .05), (.2, -.2)), k)
    for d in (-.96, -.32, .32, .96): losa(L, [P(.55, d - .30), P(.55, d + .30), P(1.32, d + .26), P(1.32, d - .26)], ROCAO, r * .3, con=.4)
def _orbitan(L, k):
    if k.anim == 'death': return
    L.local()
    for i in range(6): a = TAU * (fase(k) * (k.anim == 'idle') + i / 6); x, y, r = 256 + 178 * math.cos(a), 196 + 34 * math.sin(a) + 30 * math.sin(i * 2.3), 7 + 4 * (i % 3); L.dibuja(poligono([polar(x, y, i * 40 + q * 60, r * (1 if q % 2 else .8)) for q in range(6)], r * .7, 1), ROCAO, contacto=0)
alta('golem', 'Golem', cuerpo='bruto', piel=ROCA, ropa=ROCA, pantalon=ROCAO, zapato=ROCAO, w=62, grueso=1.24, cab=.72, aura=RUN, luz=RUN, puas=False, orejas=False, sep=30, e=.95, ojo_y=1, sin_boca=True, ataque='aplasta', cabeza=_cab_fortaleza, cara=_frente_fortaleza, pecho=_pecho_fortaleza, medio=_coraza_fortaleza, sobre=_torres, guante=_maza_roca, atras=_orbitan, adorno=44, chispas=ROCAO)

# ---------------------------------------------------------------- Reaper: la muerte con armadura de huesos
MANTO, MANTOO, OSA, ALMA = T_(44, 50, 78), T_(22, 24, 42), M(212, 200, 164, 'hueso'), (70, 255, 196)
def _alma(L, x, y, r, s=0.):
    """Fuego fatuo con cara."""
    c = L.pieza(funde(.35, elipse(x, y, r, r * 1.05), cadena([(x, y - r * .4), (x + r * .5 * math.sin(s), y - r * 1.5), (x - r * .4 * math.sin(s), y - r * 2.5)], r * .72, 1.)), M(90, 255, 206, 'gel'), contacto=0)
    if c: u = c01(np.hypot(c.X - x, c.Y - y)[..., None] / r / 2.2); c.C[:] = f32((226, 255, 244)) * (1 - u) + f32((40, 206, 160)) * u; [mancha(c, x + d * r * .36, y - r * .05, r * .2, r * .3, (8, 40, 40), .95) for d in (-1, 1)]; mancha(c, x, y + r * .5, r * .18, r * .28, (8, 40, 40), .9); L.pon(c, .88)
def _capa_muerte(L, k):
    for j, (m, w, y1) in enumerate(((MANTOO, 128, 412), (MANTO, 108, 392))):
        n = 11; q = [(256 + (i - (n - 1) / 2) * w * .2 * (1 + .1 * k.r * 0) - 20 * k.col + 5 * math.sin(TAU * fase(k) + i), y1 + (34 if i % 2 else -10) + 7 * math.sin(i * 2.3 + j)) for i in range(n)]; L.dibuja(poligono([(190 - j * -6, 262), (322 - j * 6, 262)] + q[::-1], 40, 3), m)
    for i in range(3): a = fase(k) + i / 3; _alma(L, 256 + (-138, 142, -96)[i] + 8 * math.sin(TAU * a), (250, 296, 366)[i] + 9 * math.cos(TAU * a), (11, 13, 9)[i], TAU * a)
def _corona_muerte(L, k):
    x, y = k.hx, k.hy
    for d in (-1, 1): cuerno(L, x + d * 46, y - 46, -40 if d > 0 else 220, 98, 15, OSA, -62 * d); cuerno(L, x + d * 30, y - 62, -66 if d > 0 else 246, 58, 10, OSA, -30 * d)
    L.dibuja(poligono(suave([(x - 62, y - 26), (x - 40, y - 56), (x, y - 68), (x + 40, y - 56), (x + 62, y - 26), (x + 40, y - 40), (x, y - 50), (x - 40, y - 40)]), 9, 1), HIERRO, contacto=.45); [L.dibuja(cono(x + q * 20, y - 58 + abs(q) * 6, -90 + q * 14, 34 - 6 * abs(q), 7), HIERRO, contacto=.3) for q in (-2, -1, 0, 1, 2)]; gema(L, x, y - 56, 7.5, ALMA, pulso(k), HIERRO)
def _pecho_muerte(b, k):
    mancha(b, 256, 322, 50, 66, (8, 8, 18), .95, .3); brilla(b, 256, 312, 34, ALMA, .75 * pulso(k))
def _costillas(L, k):
    _alma(L, 256, 312 + 3 * math.sin(TAU * fase(k)), 13, TAU * fase(k)); L.dibuja(cadena([(256, 274), (256, 300)], 8, 7), OSA, contacto=.4)
    for i in range(5):
        for d in (-1, 1): y = 278 + i * 17; w = (56, 58, 54, 46, 36)[i]; L.dibuja(cadena([(256 + d * 5, y), (256 + d * w * .6, y - 6), (256 + d * w, y + 6), (256 + d * w * .74, y + 19), (256 + d * w * .34, y + 21 - i)], 5.6, 3, .2), OSA, contacto=.4)
    [L.dibuja(elipse(256, 352 + i * 11, 9 - i * .6, 6), OSA, contacto=.4) for i in range(3)]
    L.dibuja(cadena([(204, 378), (256, 390), (308, 378)], 8, 8), HIERRO, contacto=.4); calavera(L, 256, 388, 16, OSA, ALMA)
    for d in (-1, 1):
        for i in range(5): L.dibuja(aro(256 + d * (26 + i * 7), 398 + i * 9 - i * i * .6, 5, 2, 6), HIERRO, contacto=.2)
        calavera(L, 256 + d * 58, 438 - 6 + 3 * k.col * d, 8, OSA)
def _hombros_muerte(L, k):
    for d, x, y in lados(k):
        for a, l in ((-112, 36), (-80, 58), (-46, 50), (-14, 32)): q = a if d > 0 else 180 - a; cuerno(L, *polar(x, y, q, 20), q, l, 9, OSA, 24 * d)
        calavera(L, x + d * 2, y - 8, 27, OSA, ALMA)
        L.dibuja(poligono([(x - d * 36, y + 10), (x + d * 34, y + 8), (x + d * 44, y + 40 + 4 * k.col), (x + d * 28, y + 28), (x + d * 16, y + 50 + 4 * k.col), (x, y + 30), (x - d * 14, y + 44), (x - d * 24, y + 24)], 9, 1), MANTOO, contacto=.4)
def _guadana(L, P, k):
    L.dibuja(cadena([P(-108), P(-40, 4), P(30, -3), P(98)], 6, 6), OSA); [L.dibuja(elipse(*P(a, b), 8.5, 8.5), OSA, contacto=.35) for a, b in ((-104, 0), (-40, 4), (30, -3))]
    c = L.pieza(poligono(suave([P(86, -14), P(108, -12), P(120, 22), P(110, 66), P(78, 106), P(34, 128), P(66, 92), P(84, 58), P(86, 30), P(80, 8)], 4), 10, .5), ACERO)
    if c: linea(c, [P(112, 8), P(112, 40), P(94, 80), P(62, 112)], 1.6, (240, 255, 250), .9); vena(c, [P(96, 4), P(100, 26), P(94, 50), P(82, 74), P(64, 96)], ALMA, (k.anim, k.t), 2.); L.pon(c)
    for a, l in ((-14, 26), (-22, 20)): L.dibuja(cono(*P(94, a), math.degrees(math.atan2(P(0, -1)[1] - P(0)[1], P(0, -1)[0] - P(0)[0])), l, 7), HIERRO, contacto=.3)
    calavera(L, *P(94, -2), 13, OSA, ALMA)
alta('reaper', 'Reaper', cuerpo='flota', piel=T_(24, 22, 34), ropa=MANTO, capucha=MANTO, manga=MANTOO, mano=OSA, garras=OSA, puas=OSA, w=52, grueso=1.1, cab=.80, luz=ALMA, aura=ALMA, sep=22, e=.70, dedos=1.6, sin_boca=True, pinta=_calavera, cara=_corona_muerte, atras=_capa_muerte, pecho=_pecho_muerte, medio=_costillas, sobre=_hombros_muerte, arma=_guadana, ang=-86, estela=ALMA, adorno=56, chispas=M(70, 255, 196, 'gel'))

# ---------------------------------------------------------------- Dragon: el senor de la pradera
DRA, DRAO, MEM, VID, CUE = M(178, 34, 36), M(92, 16, 28), T_(168, 36, 62), M(226, 160, 92), M(222, 206, 168, 'hueso'); FUEG = (255, 140, 24)
def _alas_dragon(L, k):
    L.local(); al = .5 * math.sin(TAU * fase(k)) * .5 + .25
    if k.anim == 'attack': al = kf(k.t, (0, .25), (.30, 1.5), (.58, -.9), (.84, .5), (1, .25))
    if k.anim == 'death': al = kf(k.t, (0, .25), (.2, 1.), (.9, -1.5))
    for d in (-1, 1): ala_murcielago(L, 256 + d * 40, k.hombros + 6, d, 1.55 * plegada(k.p, d), al, MEM, DRAO)
    p = curva(286, 346, 34, 196, -126 - 22 * k.col, 8); L.dibuja(cadena(p, 33, 6, .4), DRA)
    for i in range(1, 7): a = math.degrees(math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0])); r = 33 - 3.8 * i; L.dibuja(cono(*polar(*p[i], a + 90, r * .8), a + 70, 26 - 1.6 * i, 9), CUE, contacto=.3)
    a = math.degrees(math.atan2(p[-1][1] - p[-2][1], p[-1][0] - p[-2][0])); q = lambda l, d: polar(*polar(*p[-1], a, l), a + 90, d); L.dibuja(poligono([q(-6, 0), q(-2, 22), q(12, 12), q(44, 0), q(12, -12), q(-2, -22)], 9, 1), CUE)
def _cab_dragon(L, k):
    x, y = k.hx, k.hy
    for d in (-1, 1):
        cuerno(L, x + d * 38, y - 44, -52 if d > 0 else 232, 118, 19, CUE, -58 * d); cuerno(L, x + d * 54, y - 20, -14 if d > 0 else 194, 62, 13, CUE, -46 * d); cuerno(L, x + d * 54, y + 16, 14 if d > 0 else 166, 42, 10, CUE, -40 * d)
        L.dibuja(poligono(suave([(x + d * 44, y - 4), (x + d * 92, y - 4 + 5 * k.col), (x + d * 78, y + 12), (x + d * 88, y + 32 + 5 * k.col), (x + d * 66, y + 32), (x + d * 58, y + 48), (x + d * 40, y + 36)]), 13, 1), MEM, contacto=.35)
    for i, a in enumerate((-114, -90, -66)): L.dibuja(cono(*polar(x, y - 16, a, 38), a - 5 * k.col, (36, 50, 36)[i], 11), DRAO, contacto=.35)
    h = L.pieza(funde(.32, elipse(x, y - 14, 57, 46), elipse(x, y + 18, 48, 36), capsula(x, y - 54, x, y - 20, 14, 22)), DRA); escamas(h, x - 60, y - 62, x + 60, y - 26, 12, .4)
    for d in (-1, 1): h.C *= (1 - .78 * ss(1.4, .5, np.hypot((h.X - x - d * 30) / 23, (h.Y - y + 18) / 16)))[..., None]; relieve(h, elipse(x + d * 34, y + 6, 18, 9, d * -24), 1.1)
    return h
def _cara_dragon(L, k):
    x, y = k.hx, k.hy; fauces(L, k, DRA, DRAO, 46, FUEG)
    for d in (-1, 1): L.dibuja(poligono(suave([(x + d * 6, y - 20), (x + d * 20, y - 38), (x + d * 62, y - 60), (x + d * 64, y - 46), (x + d * 34, y - 33), (x + d * 10, y - 13)]), 9, 1), DRAO, contacto=.5)
    [L.dibuja(cono(x, y - 26 + i * 13, -90, 15 - i * 3, 6 - i), CUE, contacto=.3) for i in range(3)]
def _pecho_dragon(b, k):
    f = pulso(k); escamas(b, 164, 262, 348, 410, 15, .42); poli(b, suave([(222, 280), (290, 280), (296, 330), (286, 412), (226, 412), (216, 330)]), VID['med'], .95); [surco(b, [(218, 298 + i * 17), (256, 305 + i * 17), (294, 298 + i * 17)], 2.6, .7) for i in range(7)]
    brilla(b, 256, k.ty - 10, 44, FUEG, .75 * f); [vena(b, [(256 + d * 6, 290), (256 + d * 18, 312), (256 + d * 8, 332), (256 + d * 22, 354)], FUEG, (k.anim, k.t), 2.4) for d in (-1, 1)]
def _collar_dragon(L, k):
    for d in (-1, 1): L.dibuja(poligono(suave([(256 + d * 4, 268), (256 + d * 62, 258), (256 + d * 70, 276), (256 + d * 30, 296), (256 + d * 4, 298)]), 12, 1), DRAO, contacto=.45); [L.dibuja(cono(256 + d * (16 + i * 17), 286 - i * 7, 78 if d > 0 else 102, 22 - i * 2, 7), CUE, contacto=.35) for i in range(3)]
def _hombros_dragon(L, k):
    for d, x, y in lados(k):
        for a, l, r in ((-112, 40, 11), (-76, 66, 14), (-38, 50, 12)): q = a if d > 0 else 180 - a; cuerno(L, *polar(x, y, q, 22), q, l, r, CUE, 26 * d)
        for i in range(3): r = 42 - i * 8; L.dibuja(poligono(suave([(x - d * r * .9, y + 12 - i * 14), (x - d * r * .5, y - 10 - i * 12), (x + d * r * .5, y - 10 - i * 12), (x + d * r, y + 12 - i * 14), (x + d * r * .3, y + 26 - i * 14), (x - d * r * .4, y + 20 - i * 14)]), 11, 1), (DRAO, DRA, DRAO)[i], contacto=.5)
    rodillas(L, k, DRAO, CUE)
def _llamarada(L, k):
    L.local(); x, y = k.hx + 9 * k.g, k.cuello + (k.hy + 34 - 286) * .84; q = c01((k.t - .10) / .34)
    if k.anim != 'attack': return
    if k.t < .50 and q > 0:   # traga aire: las brasas entran a la boca
        for i in range(8): e = 1 - (q * 1.6 + i * .13) % 1; a = 200 + i * 47; p = polar(x, y, a, 12 + 74 * e); L.dibuja(elipse(*p, 2 + 4 * e, 2 + 4 * e), M(*FUEG, 'gel'), contacto=0)
    fuego(L, x, y, 90, 158, 78, kf(k.t, (.46, 0), (.60, 1), (.74, .92), (.90, 0)), k.t)
    if .5 < k.t < .95:
        for i in range(12): e = ((k.t - .5) * 2.6 + i * .37) % 1; p = polar(x, y, 90 + (i - 5.5) * 13, 60 + 150 * e); p[1] < SUELO and capa_luz(L, elipse(*p, 5 - 3 * e, 5 - 3 * e), (255, 240, 170), (255, 130, 20), *p, 5)
alta('dragon', 'Dragon', cuerpo='bruto', piel=DRA, ropa=DRA, pantalon=DRAO, zapato=None, garras=CUE, w=60, grueso=1.20, cab=.84, aura=FUEG, puas=CUE, dedos=2., orejas=False, sep=36, ojo_y=-13, e=1.12, luz=(255, 206, 60), sin_boca=True, ataque='aliento', muerde=True, cabeza=_cab_dragon, cara=_cara_dragon, atras=_alas_dragon, pecho=_pecho_dragon, medio=_collar_dragon, sobre=_hombros_dragon, frente=_llamarada, adorno=50, chispas=M(255, 140, 24, 'gel'), paletas=dict(evil=((12, 9, 18), (82, 54, 84), (255, 140, 60))))
CATALOGO['dragon'].PESO = 1800
