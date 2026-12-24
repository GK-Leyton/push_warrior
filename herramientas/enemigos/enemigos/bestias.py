"""El Bestiario: niveles 58 a 66."""
from armeria import *
from pradera import losa, corteza
def cristales(L, pts, m, k=None, luz=None):
    """pts: (x, y, angulo, largo, radio). Prismas afilados con arista clara."""
    for x, y, a, l, r in pts:
        P = lambda u, v: polar(*polar(x, y, a, u * l), a + 90, v * r); c = L.pieza(poligono([P(0, -.8), P(.62, -1), P(1, 0), P(.70, 1), P(0, .8)], r * .8, .5), m, contacto=.35)
        if c: linea(c, [P(0, -.1), P(.66, -.15), P(1, 0)], max(1.2, r * .12), (255, 255, 255), .6); luz and k and brilla(c, x, y, l * .6, luz, .4 * pulso(k)); L.pon(c)
# ---- Erizo: acorazado de puas
ERI, ERP, ERL = M(96, 84, 88), M(196, 186, 168, 'hueso'), (255, 90, 40)
def _er_lomo(L, k):
    for f, (n, r0, l) in enumerate(((17, 92, 84), (13, 66, 70), (9, 40, 58))):
        for i in range(n):
            a = -198 + 216 * i / (n - 1); x, y = polar(256, k.by + 6, a, r0); h = l * (1 + .10 * math.sin(i * 2.7) + .08 * max(-k.g, 0)); c = L.pieza(cono(x, y, a + 4 * math.sin(i), h, 11), HIERRO if (i + f) % 3 else ERP, contacto=.3)
            if c: q = np.hypot(c.X - x, c.Y - y)[..., None] / h; c.C += (f32(ERL) - c.C) * ss(.35, 0, q) * .55 * min(1, pulso(k)); L.pon(c)
fiera4('erizo', 'Erizo', ERI, M(186, 160, 134), cab_bestia(ERI, M(190, 160, 132), .92, orejas_(ERI, M(110, 70, 66), -34, 34, 17, 46, -30), ERL, (255, 130, 40), lambda L, k: [L.dibuja(cono(*polar(k.hx, k.hy - 4, a, 38), a, 56 + 8 * (i % 2), 10), ERP if i % 2 else HIERRO, contacto=.3) for i, a in enumerate(range(-190, 20, 14))]), ERL, 1.0, atras=_er_lomo, sobre=junta(hombreras(HIERRO, ERP, 'domo', ERL), puas_h(ERP, ((-120, 46), (-84, 62), (-46, 54), (-10, 40)), 12)), chispas=ERP)
# ---- Arana: viuda reina
ARA, ARR = M(50, 40, 66), (255, 40, 60)
def _ar_abd(L, k):
    c = L.pieza(funde(.3, elipse(256, 196 + 2 * k.r, 112, 96), elipse(256, 260, 70, 46)), ARA)
    if c:
        for i in range(5): surco(c, [(176 + i * 8, 140 + i * 20), (256, 128 + i * 21), (336 - i * 8, 140 + i * 20)], 2.4, .5)
        poli(c, [(232, 128), (280, 128), (256, 176), (280, 224), (232, 224), (256, 176)], ARR); brilla(c, 256, 176, 46, ARR, .55 * pulso(k)); L.pon(c)
    [L.dibuja(cono(256 + math.cos(math.radians(a)) * 104, 194 + math.sin(math.radians(a)) * 88, a, 36, 9), NEGR, contacto=.3) for a in range(-170, 0, 20)]
def _ar_cab(L, k):
    x, y = k.hx, k.hy; h = L.pieza(funde(.35, elipse(x, y - 10, 62, 50), elipse(x, y + 22, 46, 30)), ARA)
    for a, b, r in ((-17, -4, 12), (17, -4, 12), (-40, -14, 8.5), (40, -14, 8.5), (-26, -28, 6.5), (26, -28, 6.5), (-9, -34, 5), (9, -34, 5)): mancha(h, x + a, y + b, r + 4, r + 3, (8, 5, 12), 1.); mancha(h, x + a, y + b, r, r * .85, ARR, 1. if k.p['ojo'] > .3 else .25); mancha(h, x + a - r * .2, y + b - r * .2, r * .4, r * .35, (255, 220, 200), .95); brilla(h, x + a, y + b, r * 1.7, ARR, .35)
    return h
def _ar_quel(L, k):
    x, y = k.hx, k.hy; ab = 12 + 26 * k.p['boca']; [L.dibuja(poligono(suave([(x + d * 5, y - 14), (x + d * 16, y - 26), (x + d * 58, y - 44), (x + d * 58, y - 32), (x + d * 26, y - 16)]), 7, 1), osc(ARA, .6), contacto=.4) for d in (-1, 1)]
    for d in (-1, 1): L.dibuja(funde(.2, elipse(x + d * 19, y + 32, 19, 24, d * -14), capsula(x + d * 19, y + 32, x + d * (22 + ab * .4), y + 52, 15, 11)), ARA, contacto=.5); cuerno(L, x + d * (22 + ab * .4), y + 54, 96 - d * ab * .2, 44, 9, M(210, 50, 60), d * 60)
alta('arana', 'Araña', cuerpo='bruto', piel=ARA, ropa=ARA, sin_piernas=True, atras=lambda L, k: (L.local(), _ar_abd(L, k)), base=junta(b_patas(ARA, ARR, 4, NEGR, 1.42, 104), lambda L, k: L.dibuja(funde(.4, elipse(256, 318, 62, 50), elipse(256, 350, 38, 26)), ARA)), garras=NEGR, w=42, grueso=.86, cab=.98, aura=ARR, puas=NEGR, dedos=2.1, orejas=False, sin_ojos=True, sin_boca=True, luz=ARR, ataque='aplasta', cabeza=_ar_cab, cara=_ar_quel, medio=junta(coraza(NEGR, M(150, 30, 44), ARR)), sobre=junta(hombreras(NEGR, M(150, 30, 44), 'pico', ARR)), adorno=20, chispas=M(120, 255, 90, 'gel'))
# ---- Murcielago
MUR, MUM, MUL = M(126, 38, 50), T_(150, 34, 56), (255, 200, 60)
def _mu_cab(L, k): cab_bestia(MUR, M(158, 84, 82), .9, orejas_(MUR, M(70, 20, 34), -66, 108, 27, 36, -30), MUL, MUL, lambda L, k: [L.dibuja(cono(*polar(k.hx, k.hy + 4, a, 38), a, 44 + 8 * (i % 2), 15), osc(MUR, .6), contacto=.3) for i, a in enumerate(range(-200, 30, 19))])(L, k); return L.pieza(elipse(k.hx, k.hy - 20, 4, 4), MUR, contacto=0)
alta('murcielago', 'Murciélago', cuerpo='bruto', piel=MUR, ropa=MUR, pantalon=osc(MUR, .7), garras=OSA, w=52, grueso=1.08, cab=.80, aura=MUL, puas=OSA, dedos=2.1, orejas=False, sin_ojos=True, sin_boca=True, ataque='salto', cabeza=_mu_cab, atras=junta(alas(MUM, osc(MUR, .5), e=1.6), melena_h(osc(MUR, .7), 46, 15)), pecho=lambda b, k: mancha(b, 256, 330, 36, 66, (176, 92, 88), .6, .4), medio=junta(coraza(CUERO, HIERRO, MUL, 'correas'), cinto(CUERO, OSA, MUL, 'calavera'), faldon(CUERO, HIERRO, 5, 38)), sobre=junta(hombreras(HIERRO, OSA, 'pico'), grebas(HIERRO, OSA)), adorno=56, chispas=M(140, 26, 30))
# ---- Chaman
CHA, CHT, ESP = M(104, 132, 70), T_(92, 52, 128), (190, 90, 255)
def _ch_cab(L, k):
    x, y = k.hx, k.hy; [L.dibuja(poligono(suave([(x + d * 40, y - 20), (x + d * 116, y - 52 + 6 * k.col), (x + d * 92, y - 14), (x + d * 48, y + 16)]), 13, 1), CHA, contacto=.35) for d in (-1, 1)]; [hoja_(L, *polar(x, y - 20, a, 36), a - 5 * k.col, 74, (T_(200, 60, 60), CHT, T_(230, 170, 60))[i % 3]) for i, a in enumerate((-146, -34, -126, -54, -108, -72, -90))]; return cab_titan(CHA, ESP, False)(L, k)
def hoja_(L, x, y, a, l, m): L.dibuja(poligono(suave([polar(x, y, a + 90, 6), polar(*polar(x, y, a, l * .6), a + 90, 11), polar(x, y, a, l), polar(*polar(x, y, a, l * .6), a - 90, 11), polar(x, y, a - 90, 6)], 3), 9, .5), m, contacto=.35)
def _ch_mascara(L, k):
    x, y = k.hx, k.hy; nariz_(CHA)(L, k); L.dibuja(poligono(suave([(x - 44, y - 34), (x - 36, y - 66), (x, y - 76), (x + 36, y - 66), (x + 44, y - 34), (x + 22, y - 22), (x, y - 28), (x - 22, y - 22)]), 14, 1), OSA, contacto=.5); [L.dibuja(elipse(x + d * 17, y - 46, 9, 10), NEGR, contacto=0, volumen=-.4) for d in (-1, 1)]; gema(L, x, y - 62, 6, ESP, pulso(k)); cuernos_c(OSA, ((38, -54, -40, 60, 10, -50),))(L, k)
alta('chaman', 'Chamán', cuerpo='bruto', piel=CHA, ropa=CHA, pantalon=CHT, garras=OSA, w=54, grueso=1.12, cab=.78, aura=ESP, luz=ESP, puas=False, dedos=1.8, orejas=False, sep=26, e=.92, colmillos=True, boca=26, boca_dy=40, cabeza=_ch_cab, cara=_ch_mascara, pecho=grietas(RAYOS, ESP), atras=junta(capa(CHT, osc(CHT, .5), 116, 394, 28), orbita(lambda L, x, y, i, z: calavera(L, x, y, 11 + 2 * z, OSA, ESP), 4, 172, 32, 208)), medio=junta(coraza(OSA, OSA, ESP, 'costillas'), cinto(CUERO, OSA, ESP, 'calavera'), telas(CHT, ORO, 56)), sobre=junta(brotes(T_(200, 60, 60), 6, 48, 10), hombreras(OSA, joya=ESP, tipo='calavera'), grebas(CUERO, OSA)), arma=baculo(r_calavera(ESP, OSA, 23), T_(100, 70, 44), OSA), ang=-72, adorno=54, estela=ESP, chispas=M(190, 110, 255, 'gel'))
# ---- Cangrejo
CAN, CAP, CAL = M(188, 68, 44), M(236, 176, 120), (90, 240, 230)
def _tenaza(L, x, y, a, mat, r):
    P = lambda l, d: polar(*polar(x, y, a, l * r), a + 90, d * r); ab = .34 + .30 * (motor.MOMENTO[0] == 'attack' and .2 < motor.MOMENTO[1] < .56)
    L.dibuja(elipse(x, y, r * 1.5, r * 1.36), CAN, contacto=.45); [L.dibuja(poligono(suave([P(.2, s * .4), P(.9, s * 1.5), P(2., s * (1.35 + ab)), P(3.1, s * (.2 + ab)), P(2.1, s * (.5 + ab)), P(1.2, s * .3)]), r * .5, 1), CAN, contacto=.45) for s in (-1, 1)]; [L.dibuja(cono(*P(1.4 + i * .5, s * (.5 + ab * (.5 + i * .3))), a - s * 90, r * .42, r * .16), CAP, contacto=.2) for s in (-1, 1) for i in range(3)]; [L.dibuja(cono(*P(.1 + i * .7, s * 1.35), a + s * 70, r * .7, r * .24), CAP, contacto=.3) for s in (-1, 1) for i in range(2)]
def _ca_cap(L, k):
    c = L.pieza(poligono(suave([(130, 270), (160, 216), (222, 184), (290, 184), (352, 216), (382, 270), (340, 320), (172, 320)]), 34, 1), CAN)
    if c: [mancha(c, x, y, r, r * .8, (232, 130, 84), .8, .3) for x, y, r in ((196, 232, 12), (226, 212, 8), (318, 230, 13), (288, 210, 8), (256, 222, 10))]; L.pon(c)
    [L.dibuja(cono(256 + o * 27, 192 + o * o * 3.4, -90 + o * 13, 44 - 3 * abs(o), 12), CAP, contacto=.35) for o in range(-4, 5)]
def _ca_cab(L, k):
    x, y = k.hx, k.hy; [(L.dibuja(capsula(x + d * 24, y - 30, x + d * 36 - 4 * k.col, y - 78, 9, 8), CAN, contacto=.4), L.dibuja(elipse(x + d * 37 - 4 * k.col, y - 86, 19, 18), CAN, contacto=.4), gema(L, x + d * 37 - 4 * k.col, y - 84, 12, (255, 220, 60), 1.), L.dibuja(poligono([(x + d * 18, y - 90), (x + d * 58, y - 108), (x + d * 60, y - 96), (x + d * 24, y - 82)], 6, 1), osc(CAN, .6), contacto=.4)) for d in (-1, 1)]
    h = L.pieza(funde(.3, elipse(x, y, 66, 44), elipse(x, y + 22, 52, 28)), CAN); [relieve(h, elipse(x + d * 32, y - 10, 24, 16, d * 14), 1.) for d in (-1, 1)]; return h
def _ca_boca(L, k):
    x, y = k.hx, k.hy; ab = max(.2, k.p['boca']); c = L.pieza(elipse(x, y + 26, 34, 14 + 14 * ab), dict(M(50, 10, 16), brillo=0), contacto=.2, volumen=-.5); c and brilla(c, x, y + 26, 24, CAL, .6 * ab); L.pon(c); [L.dibuja(cono(x + q * 9, y + 14, 90, 15, 5), CAP, contacto=.2) for q in (-3, -2, -1, 0, 1, 2, 3)]; [cuerno(L, x + d * 36, y + 20, 80 + d * 10, 38, 10, CAP, d * 80) for d in (-1, 1)]
alta('cangrejo', 'Cangrejo', cuerpo='bruto', piel=CAN, ropa=CAN, sin_piernas=True, atras=lambda L, k: (L.local(), L.local(256, 256, 256, 262, .92), _ca_cap(L, k)), base=junta(b_patas(CAN, None, 3, CAP, 1.30, 40), lambda L, k: L.dibuja(funde(.4, elipse(256, 320, 74, 52), elipse(256, 352, 46, 26)), CAN)), mano=CAN, w=56, grueso=1.1, cab=.78, aura=CAL, puas=CAP, orejas=False, sin_ojos=True, sin_boca=True, ataque='aplasta', guante=_tenaza, cabeza=_ca_cab, cara=_ca_boca, medio=lambda L, k: ([L.dibuja(poligono(suave([(206 + i * 7, 282 + i * 24), (256, 290 + i * 24), (306 - i * 7, 282 + i * 24), (300 - i * 7, 304 + i * 24), (256, 312 + i * 24), (212 + i * 7, 304 + i * 24)]), 10, 1), CAP, contacto=.4) for i in range(4)], gema(L, 256, 296, 15, CAL, pulso(k), BRONCE)), sobre=junta(hombreras(CAN, CAP, 'roca', CAL)), adorno=44, chispas=CAP)
# ---- Duelista Espectral
DUE, DUV = Me(150, 170, 200), (110, 230, 255); DUT = T_(38, 84, 128)
alta('duelista', 'Duelista Espectral', cuerpo='bruto', piel=DUT, ropa=DUT, sin_piernas=True, base=b_humo(M(70, 150, 190), DUV), w=54, grueso=1.12, cab=.78, aura=DUV, luz=DUV, puas=False, orejas=False, sep=26, e=.95, sin_boca=True, cabeza=yelmo(DUE, ORO, 'pico', DUV, T_(210, 40, 60)), atras=capa(DUT, osc(DUT, .5), 112, 384, 28), medio=junta(coraza(DUE, ORO, DUV, 'peto'), cinto(DUT, ORO, DUV, 'rombo'), faldon(DUE, ORO, 5, 42)), sobre=junta(hombreras(DUE, ORO, 'pico', DUV)), guante=brazal(DUE, ORO, DUV), arma=espadon(M(170, 236, 255, 'gel'), ORO, DUV, 150, 9), adorno=54, estela=DUV, chispas=M(130, 230, 255, 'gel'))
# ---- Mimico
COF, HER, TES = T_(130, 84, 48), Me(120, 116, 126), (255, 200, 50)
def _mi_cofre(L, k):
    """El cofre entero: la tapa es la quijada de arriba."""
    x, y = k.hx, k.hy; ab = max(.22, k.p['boca']); t = -44 * ab
    L.dibuja(poligono([(x - 104, y + 10), (x + 104, y + 10), (x + 98, y - 60 + t), (x - 98, y - 60 + t)], 14, 1), dict(M(46, 10, 20), brillo=0), contacto=.2, volumen=-.3)
    c = L.pieza(poligono([(x - 108, y + 14), (x + 108, y + 14), (x + 98, y + 92), (x - 98, y + 92)], 22, 3), COF, contacto=.45)
    if c: [surco(c, [(x - 104, y + 14 + i * 26), (x + 104, y + 14 + i * 26)], 2.6, .7) for i in (1, 2)]; brilla(c, x, y + 14, 60, TES, .4 * pulso(k)); L.pon(c)
    L.dibuja(cadena([(x - 20, y + 4), (x - 8, y + 34), (x + 22, y + 52 + 14 * ab), (x + 40, y + 88 + 18 * ab)], 22, 9, .3), M(190, 44, 70), contacto=.4)
    [L.dibuja(elipse(x + a, y + 6 + b, 9, 6), ORO, contacto=.3) for a, b in ((-72, 0), (-58, -4), (-44, 2), (52, 0), (66, -4), (80, 1))]; [L.dibuja(cono(x + q * 21, y + 20, -90 + q * 3, 34 + 7 * (q % 2), 11), OSA, contacto=.3) for q in (-4, -3, -2, 2, 3, 4)]
    [L.dibuja(poligono(rect_(x + d * 70, y + 54, 11, 42), 7, 2), HER, contacto=.4) for d in (-1, 1)]
    h = L.pieza(poligono(suave([(x - 112, y - 30 + t), (x - 104, y - 74 + t), (x - 50, y - 108 + t), (x + 50, y - 108 + t), (x + 104, y - 74 + t), (x + 112, y - 30 + t), (x + 60, y - 24 + t), (x - 60, y - 24 + t)]), 26, 2), COF, contacto=.45)
    [surco(h, [(x - 100, y - 54 + t - i * 20), (x, y - 62 + t - i * 20), (x + 100, y - 54 + t - i * 20)], 2.6, .6) for i in (0, 1)]
    for d in (-1, 1): h.C *= (1 - .85 * ss(1.4, .6, np.hypot((h.X - x - d * 38) / 28, (h.Y - y + 60 - t) / 17)))[..., None]; ojo_luz(h, x + d * 38, y - 60 + t, d, k.p, TES, 13)
    L.pon(h); [L.dibuja(cono(x + q * 21, y - 30 + t, 90 - q * 3, 36 + 9 * (q % 2 == 0), 11), OSA, contacto=.3) for q in range(-4, 5)]
    for d in (-1, 1): L.dibuja(cadena([(x + d * 78, y - 28 + t), (x + d * 76, y - 74 + t), (x + d * 58, y - 104 + t)], 10, 9), HER, contacto=.4); L.dibuja(poligono(suave([(x + d * 10, y - 66 + t), (x + d * 24, y - 82 + t), (x + d * 72, y - 98 + t), (x + d * 72, y - 84 + t), (x + d * 34, y - 72 + t)]), 8, 1), HER, contacto=.45)
    L.dibuja(poligono(rect_(x, y - 44 + t, 15, 20), 7, 3), ORO, contacto=.45); L.dibuja(elipse(x, y - 48 + t, 5, 5), NEGR, contacto=0); L.dibuja(poligono([(x - 3, y - 47 + t), (x + 3, y - 47 + t), (x + 5, y - 34 + t), (x - 5, y - 34 + t)], 3, 1), NEGR, contacto=0); return L.pieza(elipse(x, y + 60, 4, 4), COF, contacto=0)
alta('mimico', 'Mímico', cuerpo='bruto', piel=osc(COF, .75), ropa=osc(COF, .75), pantalon=osc(COF, .6), garras=OSA, w=60, grueso=1.24, cab=1.02, aura=TES, puas=OSA, dedos=2., orejas=False, sin_ojos=True, sin_boca=True, muerde=True, ataque='aplasta', cabeza=_mi_cofre, medio=junta(cinto(CUERO, ORO, TES), faldon(HER, ORO, 5, 40)), sobre=junta(hombreras(HER, ORO, 'domo', TES), grebas(HER, ORO)), adorno=50, chispas=ORO)
# ---- Nucleo Igneo
IGN, IGO, MAG = material((92, 66, 60), 'piedra'), material((60, 44, 46), 'piedra'), (255, 110, 16)
def _flamas_c(n=7, l=1.): return lambda L, k: [capa_luz(L, cadena([(k.hx + o * 15, k.hy - 34 + abs(o) * 5), (k.hx + o * 19 + 5 * math.sin(TAU * (fase(k, 2) + o * .3)), k.hy - 70 + abs(o) * 6), (k.hx + o * 19 - 7 * math.sin(TAU * (fase(k, 2) + o * .3)) - 9 * k.col, k.hy - (112 - abs(o) * 13) * l - 8 * pulso(k))], 19, 3), (255, 244, 170), (240, 74, 10), k.hx + o * 15, k.hy - 34, 80, .96, .5) for o in sorted(np.arange(n) - (n - 1) / 2, key=lambda v: -abs(v))]
alta('nucleoigneo', 'Núcleo Ígneo', cuerpo='bruto', piel=IGN, ropa=IGN, pantalon=IGO, zapato=IGO, w=62, grueso=1.26, cab=.76, aura=MAG, luz=MAG, puas=IGO, orejas=False, sep=27, e=1.05, boca=28, boca_dy=38, cabeza=antes(cab_titan(IGN, MAG, False), _flamas_c()), cara=junta(cejas_(IGO), nariz_(IGN)), pecho=junta(grietas(RAYOS, MAG, 3.4), nucleo(256, 312, 60, MAG, 1.)), medio=junta(lambda L, k: gema(L, 256, 312, 27, MAG, pulso(k), IGO), lambda L, k: [L.dibuja(poligono([polar(256, 312, a - 9, 32), polar(256, 312, a, 54), polar(256, 312, a + 9, 32)], 8, 1), IGO, contacto=.4) for a in range(0, 360, 45)], cinto(IGO, IGN, MAG, 'rombo')), sobre=junta(lambda L, k: [capa_luz(L, cadena([(x + o * 14, y - 16), (x + o * 16 + 4 * math.sin(TAU * (fase(k, 2) + o * .3)), y - 40), (x + o * 15 - 7 * k.col, y - 66 + 7 * abs(o))], 13, 2), (255, 236, 150), (240, 74, 10), x + o * 14, y - 16, 52, .96, .5) for d, x, y in lados(k) for o in (-1.5, 1.5, -.5, .5)], hombreras(IGO, IGN, 'roca', MAG), grebas(IGO, IGN, MAG)), ataque='aplasta', adorno=50, chispas=M(255, 120, 20, 'gel'))
# ---- Hidra
HID, HIV, HIL = M(56, 124, 74), M(196, 200, 130), (190, 255, 60); HIC = M(214, 84, 44)
def _cab_hidra(L, x, y, e, ang, ab, k):
    """Cabeza de dragon de tres cuartos, mirando segun ang."""
    d = 1 if math.cos(math.radians(ang)) >= 0 else -1; H = lambda a, b: polar(*polar(x, y, ang, a * e), ang + 90 * d, b * e); g = lambda q: ang + q * d; ja = 12 + 30 * ab
    J = lambda a, b: (lambda c, s: H(a * c - b * s, a * s + b * c + 5))(math.cos(math.radians(ja)), math.sin(math.radians(ja)))
    [cuerno(L, *H(-14 + i * 8, -18), g(-150 + i * 14), 54 * e, 9 * e, OSA, -34 * d) for i in range(2)]; L.dibuja(poligono(suave([H(-16, 0), H(-48, -26), H(-36, -2), H(-52, 14), H(-30, 18), H(-10, 20)]), 9 * e, 1), HIC, contacto=.35)
    L.dibuja(poligono([H(0, 6), H(52, 4), J(50, 2), J(0, 8)], 8 * e, 1), dict(M(70, 12, 22), brillo=0), contacto=0, volumen=-.4); L.dibuja(poligono(suave([J(-8, 2), J(20, 4), J(54, 1), J(52, 11), J(20, 17), J(-8, 16)]), 9 * e, 1), osc(HID, .85), contacto=.35); [L.dibuja(cono(*J(16 + i * 11, 3), g(ja - 90), 11 * e, 3 * e), OSA, contacto=.1) for i in range(4)]; [L.dibuja(cono(*H(18 + i * 11, 6), g(90), (13 + 5 * (i % 2)) * e, 3.4 * e), OSA, contacto=.1) for i in range(4)]
    c = L.pieza(poligono(suave([H(-22, 12), H(-20, -16), H(-2, -26), H(20, -22), H(36, -12), H(60, -10), H(64, 2), H(54, 8), H(20, 9), H(-4, 18)]), 15 * e, 1), HID, contacto=.45)
    if c: ex, ey = H(12, -9); mancha(c, ex, ey, 13 * e, 9 * e, (8, 14, 10), .9, .4); mancha(c, ex, ey, 8 * e, 5 * e * max(.2, k.p['ojo']), HIL, 1.); mancha(c, ex, ey, 2 * e, 5 * e, (20, 10, 6), 1.); brilla(c, ex, ey, 12 * e, HIL, .4); linea(c, [H(0, -20), H(26, -11)], 3.4 * e, (18, 44, 26)); mancha(c, *H(56, -3), 3 * e, 2 * e, (8, 8, 8)); L.pon(c)
def _hi_cuellos(L, k):
    ab, g = k.p['boca'], k.g
    for i, (bx, hx, hy, r) in enumerate(((-58, -132, 150, 23), (58, 132, 150, 23), (-34, -78, 70, 24), (34, 78, 70, 24), (0, 0, 104, 30))):
        s = math.sin(TAU * fase(k) + i * 1.3); q = plegada(k.p, -1 if hx < 0 else 1) if hx else 1; f = max(0, g) * (1. if i in (1, 4) else .55); X = 256 + hx * q + 7 * s + (26 * f if hx > 0 else -14 * f if hx < 0 else 0) - 7 * k.col; Y = hy + 5 * s + 54 * f + 26 * max(0, -g) + (40 if i == 4 else 0); d = 1 if hx > 0 else -1
        c = L.pieza(cadena([(256 + bx, 296), (256 + bx * 1.7 + (hx * .35), 236), (256 + (bx + hx) * .62 - d * 10, 200 - (200 - Y) * .4), (X - d * 8, Y + 8)], r * 1.35, r * .72, .4), HID, contacto=.45)
        if c: escamas(c, 0, 0, 512, 512, 12, .32); vena(c, [(256 + bx, 290), (256 + bx * 1.7 + hx * .35, 236), (256 + (bx + hx) * .62 - d * 10, 200 - (200 - Y) * .4)], HIL, (k.anim, k.t), 2.); L.pon(c)
        if i < 4: _cab_hidra(L, X, Y, 1.0, (28 if d > 0 else 152) + 26 * f * d - 10 * s * d, ab, k)
def _dib_hidra(p, px, ss_):
    k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1], r=p['resp'], g=p['golpe'], col=p['cola'], p=p, w=70); L = Lienzo(p, 350., 150., px, ss_); k.L = L; ab = p['boca']; k.S, k.hombros, k.cuello = 74, 280, 200
    [L.dibuja(cadena(curva(256 + d * 60, 372, _a(d, 18), 190 * plegada(p, d), -d * (70 + 20 * k.col), 7), 28, 4, .4), HID) for d in (-1, 1)]
    for d in (-1, 1): c = L.pieza(funde(.3, elipse(256 + d * 72, 356, 50, 58, d * -14), capsula(256 + d * 82, 380, 256 + d * 92, 412, 28, 22)), HID); c and (relieve(c, elipse(256 + d * 76, 350, 34, 46, d * -14), .9), escamas(c, 0, 320, 512, 420, 13, .3)); L.pon(c); _zarpa(L, 256 + d * 94, 414, d, HID, OSA, 30)
    c = L.pieza(funde(.4, elipse(256, 344, 88, 74), elipse(256, 292, 76, 44)), HID)
    if c: escamas(c, 150, 270, 362, 420, 14, .34); poli(c, suave([(222, 300), (290, 300), (302, 360), (284, 416), (228, 416), (210, 360)]), HIV['med'], .92); [surco(c, [(214, 316 + i * 17), (256, 323 + i * 17), (298, 316 + i * 17)], 2.6, .65) for i in range(6)]; brilla(c, 256, 320, 44, HIL, .5 * pulso(k)); L.pon(c)
    _hi_cuellos(L, k); f = max(0, k.g); k.hx, k.hy = 256 + 3 * k.g, 150 + 58 * f + 26 * max(0, -k.g) - 3 * k.r; k.rx = k.ry = 60; L.local(256, 222, k.hx, k.hy, .92); a = k.hx, k.hy; k.hx, k.hy = 256, 222
    antes(lambda L, k: None, cuernos_c(OSA, ((36, -44, -56, 100, 17, -50), (54, -18, -14, 54, 12, -46))), lambda L, k: [L.dibuja(poligono(suave([(k.hx + d * 42, k.hy - 14), (k.hx + d * 98, k.hy - 46), (k.hx + d * 80, k.hy - 10), (k.hx + d * 102, k.hy + 8), (k.hx + d * 74, k.hy + 18), (k.hx + d * 82, k.hy + 44), (k.hx + d * 44, k.hy + 30)]), 13, 1), HIC, contacto=.35) for d in (-1, 1)])(L, k)
    h = cab_titan(HID, None, False, pinta=lambda h, k: escamas(h, k.hx - 60, k.hy - 66, k.hx + 60, k.hy - 24, 12, .4))(L, k); ojos(h, 256, 208, 30, p, 1.1, None, HIL, 10, tinta=HIL); L.pon(h); fauces(L, k, HID, HIV, 48, HIL); cejas_(osc(HID, .6), 1.25)(L, k); an = L.fijo(256, 160); L.local()
    if k.anim in ('damage', 'death'): L.particulas(gotas(k.t, .03, 8, 380, 5, 240, r0=8, abre_y=70, abre_x=80), M(150, 220, 50, 'gel'))
    L.ancla(an, (256, 280), 46, 1.2); return L.imagen(), L.sombra()
alta('hidra', 'Hidra', dibuja=_dib_hidra, pose_=pose_ataque(pose_suave, 'zarpa', True)); CATALOGO['hidra'].PESO = 1800
# ---- Golem de Escarcha
HIE_, HIO, GLA = M(150, 196, 226, 'gel'), material((86, 124, 170), 'piedra'), (150, 240, 255)
def _ge_cab(L, k):
    x, y = k.hx, k.hy; cristales(L, [(x + a, y - 34 + abs(a) * .3, -90 + a * .9, 78 - abs(a) * .5, 13) for a in (-48, 48, -30, 30, -14, 14, 0)], HIE_, k, GLA); h = L.pieza(poligono([(x - 56, y - 38), (x - 30, y - 60), (x + 30, y - 60), (x + 56, y - 38), (x + 54, y + 22), (x + 28, y + 58), (x - 28, y + 58), (x - 54, y + 22)], 20, 3), HIO); poli(h, [(x - 52, y - 20), (x - 8, y - 4), (x + 8, y - 4), (x + 52, y - 20), (x + 46, y + 10), (x, y + 14), (x - 46, y + 10)], (8, 14, 34), .95); return h
def _ge_barba(L, k): x, y = k.hx, k.hy; cristales(L, [(x + a, y + 26 + abs(a) * -.1, 90 - a * .5, 62 - abs(a) * .8, 10) for a in (-34, 34, -22, 22, -10, 10, 0)], HIE_); L.dibuja(poligono([(x - 60, y - 24), (x - 52, y - 40), (x, y - 26), (x + 52, y - 40), (x + 60, y - 24), (x, y - 4)], 9, 2), HIO, contacto=.45)
alta('golemescarcha', 'Gólem de Escarcha', cuerpo='bruto', piel=HIO, ropa=HIO, pantalon=HIO, zapato=HIO, w=62, grueso=1.26, cab=.76, aura=GLA, luz=GLA, puas=False, orejas=False, sep=28, e=.98, sin_boca=True, ataque='aplasta', cabeza=_ge_cab, cara=_ge_barba, pecho=grietas(RAYOS, GLA, 2.6), medio=junta(lambda L, k: [losa(L, [(256 + d * a, b) for a, b in ((8, 270), (64, 262), (76, 288), (58, 318), (14, 322))], HIO, 15) for d in (-1, 1)], lambda L, k: gema(L, 256, 304, 19, GLA, pulso(k), HIO, lambda r: poligono([polar(256, 304, 30 + i * 60, r) for i in range(6)], r * .7, 1)), lambda L, k: cristales(L, [(256 + a, 384, 90 - a * .3, 52 - abs(a) * .4, 11) for a in (-44, 44, -22, 22, 0)], HIE_, k, GLA)), sobre=junta(lambda L, k: [cristales(L, [(*polar(x, y, _a(d, a), 16), _a(d, a), l, 12) for a, l in ((-130, 40), (-20, 46), (-104, 62), (-48, 66), (-76, 84))], HIE_, k, GLA) for d, x, y in lados(k)], hombreras(HIO, HIE_, 'roca', GLA), grebas(HIO, HIE_, GLA)), guante=lambda L, x, y, a, m, r: (losa(L, [polar(*polar(x, y, a, u * r), a + 90, v * r) for u, v in ((-1.6, -.9), (-1.6, .9), (.4, 1.4), (1.1, .8), (1.1, -.8), (.4, -1.4))], HIO, r * .6), cristales(L, [(*polar(*polar(x, y, a, r * .8), a + 90, q * r * .55), a + q * 9, r * 1.15, r * .30) for q in (-1.5, -.5, .5, 1.5)], HIE_)), adorno=62, chispas=HIE_)
# ---- Corredor Relampago
COR, ELE = Me(38, 58, 110), (255, 236, 60); AMA = Me(240, 196, 50)
def rayo_e(L, pts, col, g=5, al=1.):
    """Descarga electrica con halo."""
    capa_luz(L, cadena(pts, g * 2.6, g * 1.6, .2), tuple(v * .8 for v in col), col, *pts[0], 400, .34 * al, 1.); capa_luz(L, cadena(pts, g, g * .5, .1), (255, 255, 240), col, *pts[0], 260, al, .4)
def _cr_rayos(L, k):
    L.local(); n = int(k.t * 15)
    for i in range(5): R = np.random.RandomState(i * 7 + n % 6); d = 1 if i % 2 else -1; x, y = 256 + d * 100, 150 + i * 52; rayo_e(L, [(x + d * j * 16, y + R.uniform(-17, 17)) for j in range(5)], ELE, 4)
    L.local(256, 272, 256, k.hombros, 1.16, 1.30)
alta('corredorrelampago', 'Corredor Relámpago', cuerpo='bruto', piel=COR, ropa=COR, pantalon=osc(COR, .75), zapato=AMA, w=54, grueso=1.14, cab=.76, aura=ELE, luz=ELE, puas=False, orejas=False, sep=26, e=1., sin_boca=True, ataque='puno', puno_r=30, angulos=(((52, 98), (98, -30), (100, 160)), ((52, 98), (36, 74), (30, 66))), puno_y=96, cabeza=yelmo(COR, AMA, 'pico', ELE), cara=lambda L, k: [L.dibuja(poligono([(k.hx + d * 50, k.hy + 6), (k.hx + d * 86, k.hy - 40), (k.hx + d * 76, k.hy - 44), (k.hx + d * 112, k.hy - 96), (k.hx + d * 62, k.hy - 52), (k.hx + d * 70, k.hy - 46), (k.hx + d * 46, k.hy - 20)], 8, 1), AMA, contacto=.35) for d in (-1, 1)], atras=_cr_rayos, pecho=grietas(RAYOS, ELE, 2.6), medio=junta(coraza(COR, AMA, None, 'peto'), lambda L, k: gema(L, 256, 308, 27, ELE, pulso(k), None, lambda r: poligono(rayo(256, 308, r / 24), 7, 1)), cinto(COR, AMA, ELE)), sobre=junta(hombreras(AMA, COR, 'pico', ELE), grebas(AMA, COR, ELE)), guante=brazal(AMA, COR, ELE), adorno=50, chispas=M(255, 236, 80, 'gel'))
# ---- Senor Niebla
NBL, NBO, NBE = M(150, 162, 186), T_(70, 78, 104), (200, 236, 255)
alta('senorniebla', 'Señor Niebla', cuerpo='bruto', piel=NBO, ropa=NBO, sin_piernas=True, base=b_humo(NBL, NBE, 7), garras=PLATA, mano=NBL, w=58, grueso=1.18, cab=.86, aura=NBE, luz=NBE, puas=False, dedos=2.2, orejas=False, sep=22, e=.95, sin_boca=True, capucha=NBO, atras=junta(capa(NBO, osc(NBO, .5), 124, 392, 32), orbita(lambda L, x, y, i, z: capa_luz(L, funde(.5, elipse(x, y, 30, 12), elipse(x + 20, y + 4, 24, 9), elipse(x - 20, y + 3, 22, 9)), (230, 238, 250), (150, 166, 196), x, y, 44, .5, .9), 6, 150, 60, 250)), cara=junta(corona_(PLATA, NBE, 7, 52, -48, 50)), medio=junta(_cad := lambda L, k: [L.dibuja(aro(256 + d * (62 - i * 11), 276 + i * 13 + (i * i) * .4, 8, 3, 9), PLATA, contacto=.3) for d in (-1, 1) for i in range(6)], lambda L, k: gema(L, 256, 352, 17, NBE, pulso(k), PLATA)), sobre=junta(brotes(NBL, 6, 50, 13), hombreras(PLATA, NBO, 'pico', NBE)), adorno=56, chispas=M(210, 230, 255, 'gel'))
# ---- Reina Colmena
AVI, MIE, QUI = M(214, 150, 36), (255, 190, 40), M(44, 34, 40)
def _rc_alas(L, k):
    L.local(); b = 7 * math.sin(k.t * TAU * 6) * (k.anim != 'death')
    for d in (-1, 1):
        for a, l, w in ((-40, 262, 50), (-8, 206, 40)):
            q = plegada(k.p, d); g = _a(d, a + b); x, y = 256 + d * 34, k.hombros + 16; c = L.pieza(poligono(suave([(x, y), polar(*polar(x, y, g, l * .5 * q), g + 90, w), polar(x, y, g, l * q), polar(*polar(x, y, g, l * .5 * q), g - 90, w)], 4), 16, 1), M(200, 224, 236, 'gel'), contacto=0)
            if c: [linea(c, [(x, y), polar(*polar(x, y, g, l * .55 * q), g + 90, o * w * .6), polar(x, y, g, l * .92 * q)], 1.8, (120, 90, 50), .8) for o in (-1, 0, 1)]; L.pon(c, .86)
    L.local(256, 272, 256, k.hombros, 1.16, 1.30)
def _rc_abdomen(L, k):
    c = L.pieza(funde(.3, elipse(256, 336, 58, 50), elipse(256 - 4 * k.col, 372, 46, 46), capsula(256 - 5 * k.col, 390, 256 - 8 * k.col, 414, 28, 9)), AVI)
    if c: [c.mezcla(QUI['med'], ss(9, 7, np.abs(c.Y - 318 - i * 27 + ((c.X - 256) / 24) ** 2 * 1.6))) for i in range(4)]; brilla(c, 256, 340, 46, MIE, .35 * pulso(k)); L.pon(c)
    L.dibuja(cono(256 - 8 * k.col, 410, 90, 24, 7), NEGR, contacto=.3)
def _rc_cab(L, k):
    x, y = k.hx, k.hy; [L.dibuja(cadena([(x + d * 16, y - 44), (x + d * 34, y - 92), (x + d * 66, y - 116 + 6 * k.col)], 6, 5), QUI, contacto=.3) or L.dibuja(elipse(x + d * 68, y - 117 + 6 * k.col, 10, 10), AVI, contacto=.3) for d in (-1, 1)]; h = L.pieza(funde(.3, elipse(x, y - 10, 60, 50), elipse(x, y + 26, 40, 34)), QUI)
    for d in (-1, 1): mancha(h, x + d * 35, y - 4, 22, 31, (150, 20, 20), 1., .08); brilla(h, x + d * 35, y - 6, 25, (255, 60, 30), .7); [h.mezcla((70, 6, 10), ss(1.6, .3, np.abs((h.X * (1 if j else .5) + h.Y * (0 if j else .87)) % 9 - 4.5)) * ss(1.05, .9, np.hypot((h.X - x - d * 35) / 22, (h.Y - y + 4) / 31)) * .5) for j in (0, 1)]; mancha(h, x + d * 30, y - 17, 6, 8, (255, 220, 190), .8, .4)
    return h
alta('reinacolmena', 'Reina Colmena', cuerpo='bruto', piel=QUI, ropa=QUI, sin_piernas=True, base=_rc_abdomen, garras=AVI, w=48, grueso=1.0, cab=.78, aura=MIE, puas=AVI, dedos=2.1, orejas=False, sin_ojos=True, sin_boca=True, ataque='zarpa', cabeza=_rc_cab, cara=junta(corona_(ORO, MIE, 7, 54, -42, 50), lambda L, k: [cuerno(L, k.hx + d * 20, k.hy + 38, 70 if d > 0 else 110, 42 + 6 * k.p['boca'], 10, AVI, d * (70 - 40 * k.p['boca'])) for d in (-1, 1)]), atras=_rc_alas, medio=junta(coraza(ORO, QUI, MIE), lambda L, k: [L.dibuja(poligono([polar(256 + o * 22, 372 + 10 * (o % 2), 30 + i * 60, 13) for i in range(6)], 7, 2), ORO, contacto=.35) for o in (-2, -1, 0, 1, 2)]), sobre=junta(hombreras(ORO, QUI, 'pico', MIE), puas_h(QUI, r=11, curvo=30)), adorno=66, chispas=M(255, 196, 50, 'gel'))
# ---- Titan
TIT, TID = M(190, 118, 80), (255, 110, 40)
def _ti_pesa(L, P, k):
    L.dibuja(capsula(*P(-96), *P(132), 7), PLATA); [L.dibuja(capsula(*P(a, -9), *P(a, 9), 4), HIERRO, contacto=.3) for a in (-20, 20)]
    for s, b in ((1, 78), (-1, -46)):
        for i, r in enumerate((44, 38, 30)): c = L.pieza(poligono([P(b + s * i * 16 - 7, -r), P(b + s * i * 16 + 7, -r), P(b + s * i * 16 + 7, r), P(b + s * i * 16 - 7, r)], 9, 3), HIERRO, contacto=.45); c and vena(c, [P(b + s * i * 16, -r * .7), P(b + s * i * 16 + 3, 0), P(b + s * i * 16, r * .7)], TID, (k.anim, k.t), 1.8); L.pon(c)
alta('titan', 'Titán', cuerpo='bruto', piel=TIT, ropa=TIT, pantalon=osc(TIT, .9), zapato=CUERO, w=68, grueso=1.36, cab=.68, aura=TID, puas=False, sep=25, e=.95, boca=27, boca_dy=38, colmillos=False, tinta=(60, 26, 20), luz=TID, cabeza=cab_titan(TIT, TID), cara=junta(nariz_(TIT), cejas_(T_(60, 36, 28)), barba_(T_(74, 42, 30), 44, 7), lambda L, k: g_banda(L, k, M(180, 30, 34), 4)), pecho=grietas(RAYOS, TID, 2.4), medio=junta(lambda L, k: [L.dibuja(cadena([(256 + d * 66, 262), (256 + d * 34, 330), (256 + d * 22, 372)], 7, 7), CUERO, contacto=.4) for d in (-1, 1)], cinto(M(150, 30, 34), ORO, TID), telas(M(170, 34, 38), ORO, 44, 28)), sobre=junta(hombreras(HIERRO, ORO, 'domo', TID), grebas(CUERO, ORO)), guante=brazal(CUERO, HIERRO, TID, 2), arma=_ti_pesa, adorno=24, estela=(255, 180, 110), chispas=T_(230, 220, 210))
# ---- Alfa de la Manada
ALF, ALC, ALL = M(78, 74, 88), M(150, 146, 152), (255, 180, 40)
fiera4('alfamanada', 'Alfa de la Manada', ALF, ALC, cab_bestia(ALF, ALC, 1.1, orejas_(ALF, M(70, 44, 52), -64, 70, 23), ALL, ALL, lambda L, k: [L.dibuja(cono(*polar(k.hx, k.hy + 6, a, 44), a - 5 * k.col, 60 + 14 * (i % 2), 19), ALF if i % 2 else ALC, contacto=.3) for i, a in enumerate(range(-208, 40, 15))], lambda h, k: [linea(h, [(k.hx - 44 + i * 9, k.hy - 40), (k.hx - 22 + i * 8, k.hy + 16)], 2.2, (180, 90, 84), .95) for i in range(3)]), ALL, 1.14, lomo=espinas(ALC, 9, 58), cola=lambda L, k: L.dibuja(cadena(curva(316, 296, -4, 200, -110 - 26 * k.col, 7), 30, 7, .4), ALF), sobre=junta(hombreras(ALF, osc(ALF, .8), 'piel'), puas_h(OSA, r=11), collar4(HIERRO, OSA, ALL)), chispas=M(150, 30, 34))
# ---- Titan de la Tormenta
TOT, RAY = M(64, 78, 118), (120, 210, 255); NUB = M(120, 130, 160)
def _tt_nubes(L, k):
    x, y = k.hx, k.hy; L.dibuja(funde(.45, *[elipse(x + a, y - 48 + b, r, r * .8) for a, b, r in ((-66, 8, 32), (-34, -16, 38), (4, -26, 44), (42, -14, 38), (70, 10, 30))]), NUB); n = int(k.t * 12) % 5; R = np.random.RandomState(n); [rayo_e(L, [(x + o * 52 + R.uniform(-9, 9) * j, y - 70 - j * 17) for j in range(4)], RAY, 3.4) for o in (-1, 1)]
alta('titantormenta', 'Titán de la Tormenta', cuerpo='bruto', piel=TOT, ropa=TOT, pantalon=osc(TOT, .7), zapato=PLATA, w=66, grueso=1.32, cab=.74, aura=RAY, luz=RAY, puas=False, orejas=False, sep=26, e=1., boca=27, boca_dy=38, cabeza=antes(cab_titan(TOT, RAY, False), _tt_nubes), cara=junta(nariz_(TOT), cejas_(NUB), barba_(NUB, 76, 9)), pecho=grietas(RAYOS, RAY, 3.), medio=junta(coraza(PLATA, ORO, None), lambda L, k: gema(L, 256, 300, 27, RAY, pulso(k), None, lambda r: poligono(rayo(256, 300, r / 24), 7, 1)), cinto(HIERRO, ORO, RAY), faldon(PLATA, ORO, 5, 46)), sobre=junta(lambda L, k: [L.dibuja(funde(.45, *[elipse(x + a, y - 20 + b, r, r * .8) for a, b, r in ((-24, 0, 20), (0, -12, 25), (24, 0, 20))]), NUB, contacto=.35) for d, x, y in lados(k)], hombreras(PLATA, ORO, 'placa', RAY), grebas(PLATA, ORO, RAY)), guante=brazal(PLATA, ORO, RAY), arma=mazo(PLATA, ORO, CUERO, RAY, 84, 1.), adorno=58, estela=RAY, chispas=M(150, 220, 255, 'gel')); CATALOGO['titantormenta'].PESO = 1800
