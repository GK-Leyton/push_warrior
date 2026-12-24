"""Bestiario (niveles 58 a 66)."""
from cuerpos import *
from cat_1_salvajes import _capa, _hombreras, grietas_ as grietas

GRIS = M(150, 156, 176)
alta('erizo', 'Erizo', 'cosa', mat=GRIS, forma=lambda k: elipse(256, 322 - 2 * k.r, 88, 84), cara=(316, 27, .86), boca_dy=44, boca=18, piernas=34, brazos=(66, 344), extrem=T_(126, 92, 78), zapato=T_(112, 78, 66), garras=None, mano=T_(126, 92, 78), lb=.55, cejas=None, w=92, alto=220., cima=228, tinta=(44, 34, 44),
     detalle=lambda b, k: mancha(b, 256, 330, 58, 54, (244, 216, 184), 1., .08), frente=lambda L, k: L.dibuja(elipse(k.hx, k.hy + 24, 12, 9), T_(48, 40, 52)),
     atras=lambda L, k: [L.dibuja(cono(*polar(256, 322, a, 66), a + 5 * k.col, (62 + 26 * abs(k.g)) * (1 if i % 2 else .78), 13), material((206, 214, 230), 'metal') if i % 2 else osc(GRIS, .8)) for i, a in enumerate(range(-204, 25, 12))])
def aranas(m, m2, marca): 
    def atras(L, k):
        L.dibuja(elipse(256, 342, 82, 70), m)
        for d in (-1, 1):
            for i in range(4):
                a = -62 + i * 30 + 5 * math.sin(TAU * (fase(k, 2 if k.anim == 'idle' else 1) + i * .25)) * d + (34 * k.g if d > 0 and i == 0 else 0) - (24 * k.g if d < 0 and i == 0 else 0); q = lambda v: v if d > 0 else 180 - v
                x, y = polar(256 + d * 42, 310 + i * 14, q(a), 72); L.dibuja(funde(.3, capsula(256 + d * 42, 310 + i * 14, x, y, 9, 8), capsula(x, y, min(max(x + d * 24, 120), 392), 428 - i * 3 - (60 * abs(k.g) if i == 0 else 0), 8, 3)), m2)
    return atras
A1, A2 = M(98, 74, 134), M(66, 52, 92)
def ojitos(b, k, pts, col=(255, 220, 90)): [(mancha(b, k.hx + d * x, k.hy + y, 6.5, 6.5, col), mancha(b, k.hx + d * x, k.hy + y, 3, 3, (30, 16, 30))) for x, y in pts for d in (-1, 1)]
alta('arana', 'Araña', 'cosa', mat=A1, forma=lambda k: elipse(256, 276 - 4 * k.r, 66, 58), cara=(276, 28, .86), boca_dy=30, boca=18, brazos=None, piernas=None, cejas=None, w=100, alto=230., cima=218, ojo=dict(blanco=(255, 232, 130), iris=(200, 60, 40)), tinta=(26, 14, 36), detalle=lambda b, k: ojitos(b, k, [(13, -38), (36, -34)]), atras=aranas(A1, A2, 0),
     frente=lambda L, k: ([L.dibuja(poligono(rombo(256, 372 + i * 26, 15 - 3 * i, 17 - 3 * i), 9), material((240, 78, 46), 'gel'), contacto=.2) for i in (0, 1)], [L.dibuja(cono(k.hx + d * 17, k.hy + 44, 90 - d * 8, 24, 7), MARFIL, contacto=.25) for d in (-1, 1)]))
RJ = M(186, 48, 62)
alta('murcielago', 'Murciélago', 'cosa', pose_=pose_flota, mat=RJ, forma=lambda k: funde(.5, elipse(256, 292 - 4 * k.r, 64, 60), elipse(256, 340, 44, 44)), cara=(284, 27, .86), boca_dy=36, brazos=None, piernas=None, cejas=None, w=80, alto=230., cima=216, tinta=(50, 8, 20), ojo=dict(blanco=(255, 226, 150), iris=(200, 40, 40)),
     detalle=lambda b, k: mancha(b, 256, 354, 26, 30, (232, 116, 112), .9, .2),
     atras=lambda L, k: ([ala_murcielago(L, 256 + d * 40, 306, d, .86, 1.6 * math.sin(TAU * fase(k, 2)) - 1.5 * k.g, M(134, 28, 52), RJ) for d in (-1, 1)], [(L.dibuja(funde(.2, capsula(256 + d * 36, 250, *polar(256 + d * 36, 250, (-66 if d > 0 else -114) - 6 * k.col, 62), 22, 4)), RJ), L.dibuja(capsula(256 + d * 38, 246, *polar(256 + d * 38, 246, (-66 if d > 0 else -114) - 6 * k.col, 42), 11, 3), M(240, 140, 130), contacto=0)) for d in (-1, 1)], [L.dibuja(capsula(256 + d * 18, 376, 256 + d * 22 - 5 * k.col, 404, 7, 5), M(120, 30, 44)) for d in (-1, 1)]),
     frente=lambda L, k: [L.dibuja(cono(k.hx + d * 12, k.hy + 38, 90, 18, 5), MARFIL, contacto=.15) for d in (-1, 1) if k.p['boca'] < .3])
CHA = M(126, 178, 86)
alta('chaman', 'Chamán', cuerpo='tunica', piel=CHA, ropa=T_(116, 62, 158), w=52, orejas=False, cejas=(44, 60, 26), nariz=True, tinta=(30, 44, 16), ojo=dict(blanco=(255, 240, 150), iris=(160, 110, 20)), arma=a_baston((90, 240, 210)), ang=-80, estela=(150, 255, 230), adorno=22,
     pecho=lambda b, k: (linea(b, [(192, 404), (320, 404)], 5, (236, 186, 74)), [mancha(b, 212 + i * 30, 384, 6, 6, (170, 120, 210)) for i in range(4)]), medio=lambda L, k: ([L.dibuja(cono(256 + q * 18, k.ty - 38 + 9 - abs(q) * 5, 90, 24, 6), MARFIL) for q in (-2, -1, 0, 1, 2)]),
     atras=lambda L, k: [L.dibuja(funde(.2, capsula(k.hx + d * 54, k.hy, *polar(k.hx + d * 54, k.hy, (-14 if d > 0 else 194) - 8 * k.col, 74), 20, 3)), CHA) for d in (-1, 1)], gorro=lambda L, k: g_plumas(L, k, [T_(232, 84, 70), T_(250, 190, 70), T_(80, 190, 170), T_(250, 190, 70), T_(232, 84, 70)], T_(96, 60, 44), 56))
CAN = M(230, 98, 58)
def _pinzas(L, k):
    for d in (-1, 1):
        ab = 16 + 18 * abs(k.g) + 4 * k.r; a = (-58 + 40 * max(k.g, 0) - 26 * max(-k.g, 0)); q = lambda v: v if d > 0 else 180 - v
        x, y = polar(256 + d * 82, 330, q(a), 62); L.dibuja(capsula(256 + d * 76, 336, x, y, 13, 11), osc(CAN, .8)); 
        for z, l in ((-1, 50), (1, 44)): L.dibuja(cadena(curva(*polar(x, y, q(a), 10), q(a + z * ab * 1.4), l, -z * 46 * d, 5), 18, 4), CAN)
alta('cangrejo', 'Cangrejo', 'cosa', mat=CAN, forma=lambda k: funde(.4, elipse(256, 346 - 2 * k.r, 98, 56), elipse(256, 366, 84, 40)), sin_cara=True, sin_boca=True, brazos=None, piernas=None, w=104, alto=210., cima=232, detalle=lambda b, k: ([mancha(b, x, y, r, r * .8, (250, 152, 96), .8) for x, y, r in ((200, 326, 13), (222, 310, 8), (316, 322, 12), (298, 308, 7))], b.boca(256, 368, k.p, 1., ancho=28, tinta=(80, 20, 20))),
     atras=lambda L, k: ([L.dibuja(funde(.3, capsula(256 + d * 60, 376, 256 + d * (98 + i * 12), 380 + i * 6, 9, 8), capsula(256 + d * (98 + i * 12), 380 + i * 6, 256 + d * (112 + i * 7), 426, 8, 3)), osc(CAN, .75)) for d in (-1, 1) for i in (2, 1, 0)], _pinzas(L, k)),
     frente=lambda L, k: [(L.dibuja(capsula(256 + d * 32, 306, 256 + d * 34 + 5 * k.col, 266 - 3 * k.r, 9, 8), CAN), (lambda c: (c.ojo(256 + d * 34 + 5 * k.col, 252 - 3 * k.r, d, k.p, .82, tinta=(80, 20, 20)), L.pon(c)))(L.pieza(elipse(256 + d * 34 + 5 * k.col, 252 - 3 * k.r, 29, 29), CAN))) for d in (-1, 1)])
PLA = Me(176, 192, 216)
alta('duelista', 'Duelista Espectral', cuerpo='flota', piel=PLA, ropa=dict(M(126, 176, 204, 'gel')), manga=PLA, mano=PLA, w=48, luz=(150, 240, 255), sin_boca=True, cabeza=lambda L, k: g_casco(L, k, PLA, penacho=T_(226, 70, 90)), medio=_hombreras(PLA, 25), pecho=lambda b, k: (poli(b, [(222, k.ty - 56), (290, k.ty - 56), (284, k.ty + 6), (256, k.ty + 30), (228, k.ty + 6)], (196, 210, 230)), linea(b, [(256, k.ty - 50), (256, k.ty + 26)], 2.4, (110, 130, 166))), arma=a_espada(largo=112, w=7), estela=(180, 240, 255), adorno=8)
def _mimico(p, px, ss_):
    k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1], r=p['resp'], g=p['golpe'], col=p['cola'], p=p); L = Lienzo(p, 260., 104., px, ss_); ab = 16 + 3 * k.r + 58 * p['boca']; MD, HI = T_(158, 100, 58), Me(214, 166, 72); y = 316 - ab; hx = 256
    for d in (-1, 1): L.dibuja(elipse(256 + d * 64, 418, 30, 14), osc(MD, .6))
    c = L.pieza(poligono([(162, y - 4), (350, y - 4), (344, 344), (168, 344)], 14, 4), dict(M(88, 18, 40), brillo=0), volumen=-.2); mancha(c, 256, 330 - ab * .1, 62, 18 + ab * .25, (240, 104, 118)); L.pon(c)
    L.dibuja(cadena([(262, 330), (278 + 5 * k.col, 340), (290 + 9 * k.col, 366), (286 + 14 * k.col, 392)], 21, 13), M(240, 104, 118))
    for i in range(7): L.dibuja(cono(178 + i * 26, 330, -90, 24, 9), MARFIL, contacto=.2)
    b = L.pieza(poligono([(160, 326), (352, 326), (342, 418), (170, 418)], 16, 6), MD); [linea(b, [(166, v), (346, v)], 1.8, (96, 56, 34), .8) for v in (350, 378)]; L.pon(b); [L.dibuja(poligono([(256 + d * 74 - 9, 324), (256 + d * 74 + 9, 324), (256 + d * 70 + 9, 420), (256 + d * 70 - 9, 420)], 6, 2), HI, contacto=.15) for d in (-1, 1)]
    if k.p['boca'] < 2: L.dibuja(cadena([(262, 332), (280 + 5 * k.col, 346), (290 + 9 * k.col, 372), (286 + 14 * k.col, 394)], 17, 12), M(240, 104, 118))
    for i in range(6): L.dibuja(cono(190 + i * 26, y - 4, 90, 24, 9), MARFIL, contacto=.2)
    t = L.pieza(poligono([(156, y), (160, y - 50), (186, y - 84), (326, y - 84), (352, y - 50), (356, y)], 30, 6), MD); linea(t, [(160, y - 40), (352, y - 40)], 1.8, (96, 56, 34), .7); ojos(t, 256, y - 44, 44, p, .92, tinta=(50, 26, 18), blanco=(255, 236, 130), iris=(200, 90, 30)); L.pon(t); L.dibuja(poligono([(152, y - 8), (360, y - 8), (360, y + 6), (152, y + 6)], 7, 3), HI, contacto=.2)
    c = L.pieza(poligono([(242, y - 26), (270, y - 26), (268, y + 12), (256, y + 20), (244, y + 12)], 7, 3), HI); mancha(c, 256, y - 8, 5, 5, (50, 30, 20)); linea(c, [(256, y - 6), (256, y + 6)], 2.4, (50, 30, 20)); L.pon(c); L.ancla((256, y - 92), (256, 330), 60, 1.); return L.imagen(), L.sombra()
alta('mimico', 'Mímico', dibuja=_mimico, pose_=pose_cosa)
BAS = material((92, 72, 72), 'piedra')
alta('nucleoigneo', 'Núcleo Ígneo', cuerpo='bruto', piel=BAS, ropa=BAS, pantalon=BAS, zapato=osc(BAS, .8), w=72, grueso=1.45, luz=(255, 190, 60), orejas=False, medio=lambda L, k: (_hombreras(BAS, 33)(L, k), L.dibuja(elipse(256, k.ty - 8, 19 + 2 * k.r, 19 + 2 * k.r), material((255, 180, 60), 'gel'))), gorro=lambda L, k: [llama(L, k.hx + q * 26, k.hy - 58 + abs(q) * 8, 17 - abs(q) * 2, k.t + q * .3) for q in (-2, 2, -1, 1, 0)], pinta=lambda h, k: grietas(h, [[(k.hx - 54, k.hy - 28), (k.hx - 40, k.hy + 24), (k.hx - 50, k.hy + 34)], [(k.hx + 50, k.hy + 6), (k.hx + 38, k.hy + 30)]], k), pecho=lambda b, k: grietas(b, [[(256, k.ty - 8), (222, k.ty - 38)], [(256, k.ty - 8), (294, k.ty - 34)], [(256, k.ty - 8), (226, k.ty + 30)], [(256, k.ty - 8), (290, k.ty + 34)]], k), adorno=34, chispas=material((255, 140, 40), 'gel'))
HID = M(74, 164, 104)
def _hidra(p, px, ss_):
    k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1], r=p['resp'], g=p['golpe'], col=p['cola'], p=p); L = Lienzo(p, 300., 92., px, ss_); q = plegada(p, -1)
    L.dibuja(cadena(curva(320, 396, -6, 110, -120 - 26 * k.col, 6), 19, 4), HID)
    for d in (-1, 1): L.dibuja(elipse(256 + d * 54, 416, 34, 16), osc(HID, .75))
    b = L.pieza(elipse(256, 366, 84, 60), HID); mancha(b, 256, 378, 50, 44, (206, 236, 146), 1., .12); [linea(b, [(214, y), (298, y)], 1.8, (140, 186, 100), .7) for y in (364, 382, 400)]; L.pon(b)
    def cab(x, y, d, e, f):
        ab = p['boca']; z = p if d == 0 else {**p, 'mirax': p['mirax'] + d * .5}
        for i in range(3): L.dibuja(cono(x + (i - 1) * 17 * e, y - 36 * e, -90 + (i - 1) * 20 - 7 * k.col, 32 * e, 9 * e), M(250, 158, 74))
        L.dibuja(elipse(x, y + (24 + 16 * ab) * e, 34 * e, (14 + 5 * ab) * e), HID); c = L.pieza(elipse(x, y + (18 + 12 * ab) * e, 31 * e, (6 + 15 * ab) * e), dict(M(104, 18, 40), brillo=0), contacto=0, volumen=-.2); mancha(c, x, y + (28 + 18 * ab) * e, 17 * e, (3 + 7 * ab) * e, (240, 108, 120)); L.pon(c)
        c = L.pieza(funde(.5, elipse(x, y - 8 * e, 47 * e, 38 * e), elipse(x, y + 10 * e, 40 * e, 20 * e)), HID); ojos(c, x, y - 11 * e, 22 * e, z, .66 * e, blanco=(255, 236, 120), iris=(200, 90, 20), rasgada=.45, rpup=15, tinta=(12, 54, 34)); L.pon(c); [L.dibuja(cono(x + s * 16 * e, y + 24 * e, 90, 13 * e, 4.5 * e), MARFIL, contacto=.1) for s in (-1, 1)]
    for d, e, x, y in ((-1, .84, 176, 236), (1, .84, 336, 236), (0, 1.02, 256, 204)):
        w = 7 * math.sin(TAU * (fase(k) + d * .33)); 
        if d < 0: x, y = 256 + (x - 256) * (.4 + .6 * q), y
        x, y = x + w * .8 + 8 * k.g, y - 4 * k.r + w * .5; L.dibuja(cadena([(256 + d * 28, 344), (256 + d * 46, 306), (x - d * 6, y + 40), (x, y + 6)], 25 * e, 17 * e), HID); cab(x, y, d, e, w)
    L.ancla((256, 164), (256, 320), 46, 1.); return L.imagen(), L.sombra()
alta('hidra', 'Hidra', dibuja=_hidra, pose_=pose)
HIE = dict(M(150, 208, 240, 'gel'), rebote=.5)
alta('golemescarcha', 'Gólem de Escarcha', cuerpo='bruto', piel=HIE, ropa=HIE, pantalon=osc(HIE, .85), zapato=osc(HIE, .8), w=72, grueso=1.5, luz=(236, 252, 255), orejas=False, medio=lambda L, k: ([L.dibuja(cono(256 + d * 62 + q * 14, k.ty - 40, -90 + d * 20 + q * 22, 44, 12), HIE) for d in (-1, 1) for q in (-1, 1, 0)], L.dibuja(poligono(rombo(256, k.ty - 8, 16, 22), 9), material((226, 250, 255), 'gel'))), gorro=lambda L, k: [L.dibuja(cono(k.hx + q * 22, k.hy - 48 + abs(q) * 6, -90 + q * 14, 60 - abs(q) * 12, 14), HIE) for q in (-2, 2, -1, 1, 0)], pecho=lambda b, k: [linea(b, z, 2, (240, 252, 255), .8) for z in ([(214, k.ty - 30), (232, k.ty - 4), (220, k.ty + 20)], [(300, k.ty - 24), (284, k.ty + 10)])], adorno=30, chispas=HIE)
EL = M(255, 222, 92, 'gel')
alta('corredorrelampago', 'Corredor Relámpago', piel=M(250, 214, 120), ropa=T_(48, 66, 130), manga=T_(48, 66, 130), pantalon=T_(36, 48, 100), zapato=M(255, 206, 60), w=46, ojo=dict(iris=(60, 120, 230)), orejas=False, pecho=lambda b, k: [linea(b, [(208, k.ty + y + 8), (256, k.ty + y - 6), (304, k.ty + y + 8)], 5, c) for y, c in ((-14, (255, 214, 80)), (6, (110, 220, 240)))],
     atras=lambda L, k: [L.dibuja(capsula(150 - i * 4 + 20 * ((fase(k, 2) + i * .3) % 1), 270 + i * 42, 196 + 10 * ((fase(k, 2) + i * .3) % 1), 270 + i * 42, 3, 5), EL, contacto=0) for i in range(3)], gorro=lambda L, k: ([L.dibuja(poligono([(k.hx + q * 20 - 13, k.hy - 40), (k.hx + q * 25 - 14 - 6 * k.col, k.hy - 74), (k.hx + q * 25 - 2, k.hy - 70), (k.hx + q * 36 - 10 * k.col, k.hy - 108 + abs(q) * 14), (k.hx + q * 26 + 14, k.hy - 62), (k.hx + q * 20 + 13, k.hy - 40)], 8, 1), EL) for q in (-2, 2, -1, 1, 0)], g_banda(L, k, T_(226, 74, 74))), cara=lambda L, k: L.dibuja(cadena([(k.hx - 40, k.hy + 62), (k.hx - 82 - 8 * k.col, k.hy + 58), (k.hx - 122 - 14 * k.col, k.hy + 70 + 8 * k.col)], 12, 5), T_(226, 74, 74)), adorno=26)
NIE = dict(M(186, 192, 214), brillo=.05, rebote=.6)
alta('senorniebla', 'Señor Niebla', cuerpo='flota', piel=T_(52, 54, 76), ropa=NIE, manga=NIE, mano=NIE, capucha=NIE, luz=(236, 244, 255), w=58, pecho=lambda b, k: [linea(b, [polar(256 + 4 * k.col, k.ty + y, a + 360 * fase(k) * s, 5 + a / 30) for a in range(0, 660, 40)], 2.4, (238, 242, 252), .7) for y, s in ((-4, 1), (52, -1))], frente=lambda L, k: [L.dibuja(elipse(256 + 104 * math.cos(TAU * (fase(k) + i / 6)), 408 + 10 * math.sin(TAU * (fase(k) + i / 6)), 36, 15), NIE, contacto=.1, volumen=.6) for i in range(6)], garras=NIE, adorno=30)
ABE = M(250, 194, 60)
alta('reinacolmena', 'Reina Colmena', 'cosa', pose_=pose_flota, mat=ABE, forma=lambda k: elipse(256, 256 - 4 * k.r, 68, 62), cara=(252, 28, .88), boca_dy=34, brazos=(48, 322), lb=.7, piernas=None, extrem=T_(66, 48, 48), mano=T_(66, 48, 48), cejas=None, w=80, alto=290., cima=168, tinta=(60, 30, 20), ojo=dict(iris=(200, 40, 40)),
     atras=lambda L, k: ([L.dibuja(elipse(256 + d * 82, 270 + s * 30, 58, 23, d * (-28 + s * 40 + 16 * math.sin(TAU * fase(k, 6)))), dict(M(206, 234, 246, 'gel')), contacto=.1, volumen=.5) for d in (-1, 1) for s in (1, 0)], L.dibuja(cono(256 - 8 * k.col, 404, 90, 28, 9), NEGRO), (lambda b: ([linea(b, [(190, y), (256, y + 9), (322, y)], 8, (66, 46, 46)) for y in (336, 362, 388)], L.pon(b)))(L.pieza(funde(.4, elipse(256, 350, 52, 50), elipse(256 - 5 * k.col, 384, 34, 34)), ABE)), [L.dibuja(elipse(256 + q * 17, 308, 17, 13), T_(255, 236, 190)) for q in (-2, 2, -1, 1, 0)]),
     frente=lambda L, k: ([(L.dibuja(cadena(curva(k.hx + d * 34, k.hy - 48, -90 + d * 20 - 8 * k.col, 50, d * 50, 4), 5, 4), NEGRO), L.dibuja(elipse(*curva(k.hx + d * 34, k.hy - 48, -90 + d * 20 - 8 * k.col, 50, d * 50, 4)[-1], 9, 9), ABE)) for d in (-1, 1)], g_corona(L, k, e=.7, dy=-12)), arma=a_baston((255, 170, 40), ORO, 50, 12), estela=(255, 236, 150))
def a_barra(L, P, k):
    x, y = P(0); L.dibuja(capsula(x - 92, y - 4, x + 92, y - 4, 5.5), ACERO); [L.dibuja(poligono([(x + d * q - 7, y - 4 - h), (x + d * q + 7, y - 4 - h), (x + d * q + 7, y - 4 + h), (x + d * q - 7, y - 4 + h)], 6, 4), T_(64, 66, 84)) for d in (-1, 1) for q, h in ((62, 25), (78, 34))]
alta('titan', 'Titán', cuerpo='bruto', ropa=CARNE, pantalon=T_(196, 48, 58), zapato=T_(60, 54, 70), w=74, grueso=1.5, cejas=(70, 40, 30), nariz=True, pecho=lambda b, k: (linea(b, [(256, k.ty - 40), (256, k.ty + 40)], 2, (180, 112, 84), .8), [linea(b, [(256 - d * 4, k.ty - 12), (256 - d * 44, k.ty - 16)], 2, (180, 112, 84), .8) for d in (-1, 1)], [linea(b, [(236, k.ty + y), (276, k.ty + y)], 1.8, (180, 112, 84), .7) for y in (10, 24)]), medio=lambda L, k: L.dibuja(poligono([(200, k.ty + 38), (312, k.ty + 38), (306, k.ty + 58), (206, k.ty + 58)], 9, 4), T_(90, 56, 40)), gorro=lambda L, k: g_banda(L, k, T_(226, 74, 74), 6), izq=None, arma=a_barra, estela=None, boca=30)
NUB = dict(M(104, 114, 160), brillo=.1)
alta('titantormenta', 'Titán de la Tormenta', cuerpo='bruto', piel=NUB, ropa=NUB, pantalon=osc(NUB, .75), zapato=osc(NUB, .65), w=74, grueso=1.45, luz=(150, 230, 255), orejas=False, medio=lambda L, k: [L.dibuja(funde(.4, *[elipse(256 + d * (58 + q * 20), k.ty - 40 - (q == 0) * 12, 23, 20) for q in (-1, 0, 1)]), dict(M(176, 186, 220), brillo=.1)) for d in (-1, 1)], pecho=lambda b, k: (brilla(b, 256, k.ty, 40, (255, 220, 90), .3), poli(b, rayo(256, k.ty + 2, 1.2), (255, 226, 96))), gorro=lambda L, k: L.dibuja(funde(.4, *[elipse(k.hx + a, k.hy - b, r, r * .76) for a, b, r in ((-54, 38, 27), (-26, 62, 32), (14, 68, 35), (50, 44, 28))]), dict(M(190, 200, 232), brillo=.1)), cara=lambda L, k: barba(L, k, dict(M(176, 186, 220), brillo=.1), 40, 50), sin_boca=True, arma=lambda L, P, k: L.dibuja(poligono([P(-34, -8), P(28, -16), P(20, 2), P(92, 0), P(12, 26), P(20, 8), P(-34, 10)], 8, 1), EL), estela=(200, 236, 255), adorno=26)
