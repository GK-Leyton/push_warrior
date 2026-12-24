"""Tierras Salvajes y La Corrupcion (niveles 10 a 45)."""
from cuerpos import *

LAVA = (255, 140, 40)
def grietas_(b, L_, k, col=LAVA):
    a = .8 + .2 * math.sin(TAU * fase(k, 2))
    for q in L_: linea(b, q, 5, tuple(v * .5 for v in col), .8); linea(b, q, 2.8, col, a); linea(b, q, 1.2, (255, 240, 170), a)
# --- zombie
def _zp(b, k):
    ty = k.ty; poli(b, [(262, ty - 8), (284, ty - 18), (290, ty + 14), (268, ty + 24)], (112, 156, 88)); [linea(b, [(266, ty + y), (286, ty + y - 7)], 2.2, (236, 230, 206)) for y in (0, 9)]; mancha(b, 279, ty + 17, 7, 5, (150, 36, 40))
def _zc(h, k): linea(h, [(k.hx - 26, k.hy - 46), (k.hx + 22, k.hy - 50)], 2.2, (150, 40, 44)); [linea(h, [(k.hx - 20 + i * 12, k.hy - 55), (k.hx - 19 + i * 12, k.hy - 40)], 1.8, (90, 26, 30)) for i in range(4)]; mancha(h, k.hx + 48, k.hy + 20, 11, 8, (84, 122, 64), .7)
alta('zombie', 'Zombie', piel=M(132, 176, 98), ropa=T_(78, 76, 108), manga=M(132, 176, 98), pantalon=T_(58, 60, 92), garras=HUESO, zapato=T_(74, 60, 48), cejas=None, ojo=dict(blanco=(248, 240, 130), iris=(190, 60, 30), rpup=9), tinta=(32, 50, 22), pecho=_zp, pinta=_zc, animo=-.6, chispas=M(150, 50, 50),
     gorro=lambda L, k: [L.dibuja(cono(k.hx + q * 17, k.hy - 56 + abs(q) * 4, -90 + q * 16 - 8 * k.col, 22, 7), T_(44, 66, 44)) for q in (-2, -1, 0, 1, 2)])
# --- topo minero
TOPO = M(116, 92, 104)
def _topc(L, k): L.dibuja(funde(.5, elipse(k.hx, k.hy + 22, 36, 24)), M(232, 190, 176), contacto=.25); L.dibuja(elipse(k.hx, k.hy + 8, 19, 14), M(244, 120, 140)); [L.dibuja(capsula(k.hx + d * 34, k.hy + 18 + q * 8, k.hx + d * 74, k.hy + 12 + q * 13, 1.8, .8), T_(70, 54, 62), contacto=0) for d in (-1, 1) for q in (0, 1)]; [L.dibuja(poligono([(k.hx + d * 1, k.hy + 38), (k.hx + d * 12, k.hy + 38), (k.hx + d * 11, k.hy + 54), (k.hx + d * 1, k.hy + 54)], 4, 2), MARFIL, contacto=.15) for d in (-1, 1)]
def _topg(L, k): am = M(255, 196, 50); L.dibuja(elipse(k.hx, k.hy - 36, 84, 14), am, volumen=.5); L.dibuja(poligono([(k.hx + a, k.hy + b) for a, b in ((-62, -38), (-54, -72), (-22, -90), (22, -90), (54, -72), (62, -38))], 34, 5), am, contacto=.2); L.dibuja(elipse(k.hx, k.hy - 60, 17, 17), osc(ACERO, .7)); c = L.pieza(elipse(k.hx, k.hy - 60, 12, 12), material((255, 250, 200), 'gel'), contacto=0); brilla(c, k.hx, k.hy - 60, 14, (255, 240, 150), .5); L.pon(c)
alta('steve', 'Topo Minero', piel=TOPO, ropa=T_(214, 104, 62), manga=TOPO, pantalon=T_(186, 84, 50), zapato=T_(74, 60, 72), garras=HUESO, w=58, rx=74, cejas=None, sin_boca=True, e=.72, sep=34, tinta=(40, 26, 36), cara=_topc, gorro=_topg, arma=a_pico, adorno=18,
     pecho=lambda b, k: (poli(b, [(228, k.ty - 30), (284, k.ty - 30), (284, k.ty + 6), (228, k.ty + 6)], (240, 140, 88)), [mancha(b, 256 + d * 22, k.ty - 24, 5, 5, (255, 220, 110)) for d in (-1, 1)]))
# --- fantasma
def _fan(p, px, ss_):
    k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1]); L = Lienzo(p, 300., 92., px, ss_); r, g, col = p['resp'], p['golpe'], p['cola']; f = fase(k); m = dict(M(226, 236, 252), osc=f32((112, 128, 186)), rebote=.35); b = [(172 + i * 24 - 8 * col, (404 if i % 2 else 428) + 5 * math.sin(TAU * f + i)) for i in range(8)]
    for d in (-1, 1): a = -28 - 40 * r * .2 - (60 * -min(g, 0)) + 50 * max(g, 0); L.dibuja(capsula(256 + d * 72, 290, *polar(256 + d * 72, 290, a if d > 0 else 180 - a, 48), 24, 17), m)
    c = L.pieza(funde(.4, elipse(256, 218 - 4 * r, 84, 84), poligono([(172, 220), (340, 220), (350, 370)] + b[::-1] + [(164, 370)], 74, 4)), m); hy = 220 - 4 * r
    for d in (-1, 1):
        if p['apretado'] > .5 or p['muerto'] > .5 or p['enojo'] > .1 or p['ojo'] < .3: c.ojo(256 + d * 32, hy, d, p, 1., rx=22, ry=28, pupila=(20, 22, 40), iris=(90, 90, 160), tinta=(26, 28, 50))
        else: mancha(c, 256 + d * 32, hy, 17, 24, (26, 28, 50)); mancha(c, 256 + d * 32 - 5, hy - 9, 6, 7, (255, 255, 255))
        mancha(c, 256 + d * 56, hy + 30, 13, 8, (255, 170, 190), .55, .4)
    ab = p['boca']; mancha(c, 256, hy + 46 + 14 * ab, 14 + 12 * ab, 16 + 26 * ab, (26, 28, 50)); mancha(c, 256, hy + 58 + 30 * ab, 9 + 8 * ab, 6 + 9 * ab, (236, 110, 130)); L.pon(c); L.ancla((256, 132), (256, 290), 50, 1.); return L.imagen(), L.sombra()
alta('fantasma', 'Fantasma', dibuja=_fan, pose_=pose_flota)
# --- cuadrupedos de frente
def cuadrupedo(p, px, ss_, c):
    k = NS(anim=motor.MOMENTO[0], t=motor.MOMENTO[1], r=p['resp'], g=p['golpe'], col=p['cola'], p=p); L = Lienzo(p, 290., 92., px, ss_); r, g, col = k.r, k.g, k.col; k.hx, k.hy = 256 + 7 * g, 226 - 4 * r; k.rx, k.ry = c.rx or 80, c.ry or 68; hx, hy = k.hx, k.hy; by = 338 - 2 * r; m = c.piel; k.by = by
    if c.atras: c.atras(L, k)
    pts = curva(316, 356, -8, c.cola_l or 130, (c.cola_g or -120) - 26 * col, 7); L.dibuja(cadena(pts, *(c.cola_r or (17, 11))), m)
    if c.punta: L.dibuja(funde(.4, capsula(*pts[-2], *pts[-1], 12, 14)), c.punta)
    for d in (-1, 1): L.dibuja(capsula(256 + d * 62, 356, 256 + d * 66, 410, 23, 17), osc(m, .8)); L.dibuja(elipse(256 + d * 68, 418, 23, 13), c.pata or m)
    b = L.pieza(funde(.5, elipse(256, by, 84, 60), elipse(256, by - 34, 62, 44)), m)
    if c.pecho: mancha(b, 256, by + 4, 42, 52, c.pecho, 1., .1)
    if c.cuerpo: c.cuerpo(b, k)
    L.pon(b)
    for d in (-1, 1):
        s = (g if d > 0 else 0); al = 44 * max(-s, 0) + 10 * abs(s); x = 256 + d * 30; L.dibuja(capsula(x, 356, x + d * 3, 404 - al, 20, 17), m); L.dibuja(elipse(x + d * 4, 415 - al, 23, 14), c.pata or m)
        for q in (-1, 0, 1): L.dibuja(elipse(x + d * 4 + q * 11, 423 - al, 3.6, 4), c.una or HUESO, contacto=.1)
    if c.orejas: c.orejas(L, k)
    h = L.pieza(funde(.5, elipse(hx, hy - 6, k.rx, k.ry), elipse(hx, hy + 24, k.rx * .78, k.ry * .62)), m)
    if c.pinta: c.pinta(h, k)
    ojos(h, hx, hy - 8, c.sep or 36, p, .95, c.cejas, tinta=c.tinta, **(c.ojo or {})); L.pon(h)
    mz = L.pieza(funde(.5, elipse(hx, hy + 30, *(c.hocico or (36, 26)))), c.morro or m, contacto=.2); mz.boca(hx, hy + 34, {**p, 'sonrisa': p['sonrisa'] * .7}, .9, ancho=c.boca or 24, tinta=c.tinta); L.pon(mz)
    ab = p['boca'] 
    if ab > .3: h2 = L.pieza(elipse(hx, hy + 44 + 10 * ab, 27, 8 + 20 * ab), dict(M(112, 22, 40), brillo=0), contacto=0, volumen=-.2); mancha(h2, hx, hy + 54 + 18 * ab, 18, 5 + 9 * ab, (240, 108, 112)); L.pon(h2); [L.dibuja(cono(hx + d * 15, hy + 36, 90, 17, 5), MARFIL, contacto=.1) for d in (-1, 1)]
    elif c.colmillos: [L.dibuja(cono(hx + d * 16, hy + 40, 90, 14, 4.5), MARFIL, contacto=.1) for d in (-1, 1)]
    L.dibuja(funde(.3, elipse(hx, hy + 16, 13, 9), elipse(hx, hy + 20, 8, 8)), c.nariz or T_(40, 30, 34), contacto=.25)
    if c.frente: c.frente(L, k)
    L.ancla((hx, hy - k.ry - 8), (256, by - 26), 54, 1.); return L.imagen(), L.sombra()
def bestia(n, titulo, **c): conf = Conf(**c); alta(n, titulo, dibuja=lambda p, px, ss_: cuadrupedo(p, px, ss_, conf), pose_=pose)
def _picos(m, dentro, a=-68, l=62, r=24): return lambda L, k: [(L.dibuja(funde(.2, capsula(k.hx + d * 46, k.hy - 42, *polar(k.hx + d * 46, k.hy - 42, (a if d > 0 else 180 - a) - 10 * k.col, l), r, 5)), m), L.dibuja(capsula(k.hx + d * 48, k.hy - 44, *polar(k.hx + d * 48, k.hy - 44, (a if d > 0 else 180 - a) - 10 * k.col, l * .72), r * .5, 3), dentro, contacto=0, volumen=-.4)) for d in (-1, 1)]
SHI = M(228, 158, 84); CRE = (252, 232, 200)
bestia('hachi', 'Hachi', piel=SHI, punta=M(252, 236, 208), pecho=CRE, pata=M(250, 232, 204), orejas=_picos(SHI, M(250, 214, 190)), morro=M(252, 236, 208), tinta=(56, 32, 22), cola_g=-250, cola_l=150, cola_r=(19, 15), pinta=lambda h, k: [(mancha(h, k.hx + d * 42, k.hy + 24, 34, 30, CRE, 1., .3), mancha(h, k.hx + d * 27, k.hy - 42, 9, 6, CRE)) for d in (-1, 1)],
       frente=lambda L, k: (L.dibuja(capsula(214, k.by - 44, 298, k.by - 44, 9), T_(214, 58, 50)), L.dibuja(elipse(256, k.by - 32, 11, 11), ORO)) if False else None, cuerpo=lambda b, k: (linea(b, [(206, k.by - 40), (256, k.by - 26), (306, k.by - 40)], 9, (214, 58, 50)), mancha(b, 256, k.by - 14, 10, 10, (250, 204, 74))))
LOB = M(104, 98, 102)
bestia('alfamanada', 'Alfa de la Manada', piel=LOB, punta=M(70, 64, 70), pecho=(176, 170, 164), orejas=_picos(LOB, M(150, 110, 110), -64, 64), morro=M(150, 142, 138), tinta=(26, 20, 24), colmillos=True, cola_r=(24, 13), cola_l=140, sep=38, ojo=dict(blanco=(255, 206, 84), iris=(170, 90, 20), rpup=11, rx=24, ry=24),
       pinta=lambda h, k: (linea(h, [(k.hx + 26, k.hy - 48), (k.hx + 50, k.hy + 22)], 3, (206, 150, 144)), [mancha(h, k.hx + d * 66, k.hy + 22, 20, 30, (70, 64, 70), .8, .4) for d in (-1, 1)]), atras=lambda L, k: [L.dibuja(cono(k.hx + math.cos(math.radians(a)) * 62, k.hy + 10 + math.sin(math.radians(a)) * 56, a, 38, 18), M(70, 64, 70)) for a in range(-20, 201, 22)])
JAG = M(240, 168, 58)
def _roseta(b, pts):
    for x, y, q in pts: mancha(b, x, y, q * 1.6, q * 1.5, (196, 96, 26), .8); mancha(b, x, y, q * .75, q * .7, (112, 48, 20))
bestia('jaguarsolar', 'Jaguar Solar', piel=JAG, punta=M(96, 50, 26), pecho=(254, 236, 196), orejas=_picos(JAG, M(250, 130, 70), -56, 44, 26), morro=M(254, 236, 200), tinta=(66, 32, 14), colmillos=True, nariz=T_(120, 56, 40), cola_l=170, cola_g=-150, sep=38, ojo=dict(blanco=(255, 236, 120), iris=(196, 110, 20), rasgada=.45, rpup=14),
       pinta=lambda h, k: _roseta(h, [(k.hx - 58, k.hy - 26, 7), (k.hx + 58, k.hy - 26, 7), (k.hx, k.hy - 56, 7), (k.hx - 26, k.hy - 58, 5), (k.hx + 26, k.hy - 58, 5), (k.hx - 64, k.hy + 14, 6), (k.hx + 64, k.hy + 14, 6)]), cuerpo=lambda b, k: _roseta(b, [(190, k.by - 10, 8), (322, k.by - 10, 8), (200, k.by + 26, 8), (312, k.by + 26, 8)]),
       atras=lambda L, k: [L.dibuja(cono(*polar(k.hx, k.hy - 4, a + 90 * fase(k) * .5, 78), a + 45 * fase(k), 30, 15), material((255, 190, 60), 'gel'), contacto=0) for a in range(0, 360, 45)])
# --- hombre lobo
def _hoc(m, claro, nar=T_(30, 26, 30)): return lambda L, k: (L.dibuja(funde(.5, elipse(k.hx, k.hy + 22, 33, 22)), claro, contacto=.25), L.dibuja(elipse(k.hx, k.hy + 9, 13, 9), nar, contacto=.2), L.dibuja(elipse(k.hx, k.hy + 38 + 9 * k.p['boca'], 24, 4 + 15 * k.p['boca']), dict(M(112, 22, 40), brillo=0), contacto=0, volumen=-.2), [L.dibuja(cono(k.hx + d * 17, k.hy + 33, 90, 16, 5), MARFIL, contacto=.1) for d in (-1, 1)])
LO = M(82, 76, 84)
alta('vanhellsing', 'Van Hellsing', piel=LO, ropa=LO, cuerpo='bruto', w=68, garras=HUESO, zapato=None, grueso=1.35, orejas=False, sin_boca=True, cejas=None, ojo=dict(blanco=(255, 206, 60), iris=(170, 80, 10), rpup=10), tinta=(24, 18, 22), pecho=lambda b, k: [mancha(b, 256, k.ty - 6, 36, 54, (142, 132, 130), .9, .3)] + [linea(b, [(232 + i * 12, k.ty - 44), (238 + i * 12, k.ty - 26), (244 + i * 12, k.ty - 44)], 2, (54, 48, 56)) for i in range(4)], cara=_hoc(LO, M(126, 116, 118)),
     atras=lambda L, k: (L.dibuja(cadena(curva(300, 384, 10, 120, -90 - 24 * k.col, 6), 19, 9), LO), [L.dibuja(funde(.2, capsula(k.hx + d * 40, k.hy - 44, *polar(k.hx + d * 40, k.hy - 44, (-66 if d > 0 else -114) - 8 * k.col, 52), 20, 4)), LO) for d in (-1, 1)]))
# --- buzo de laton y caballero de piedra
def _hombreras(m, r=28): return lambda L, k: [L.dibuja(elipse(256 + d * (k.w * .92), k.ty - 34, r, r * .9), m) for d in (-1, 1)]
LATON, TRAJE = Me(214, 146, 82), T_(238, 122, 66)
def _escafandra(L, k):
    L.dibuja(capsula(k.hx - 46, k.hy + 62, k.hx + 46, k.hy + 62, 12), osc(LATON, .8)); L.dibuja(elipse(k.hx, k.hy, 78, 74), LATON); [L.dibuja(elipse(*polar(k.hx, k.hy + 2, a, 62), 5, 5), osc(LATON, .7), contacto=.15) for a in range(0, 360, 45)]
    c = L.pieza(elipse(k.hx, k.hy + 2, 55, 52), M(44, 116, 138, 'gel'), contacto=.3, volumen=.5); f = fase(k); [mancha(c, k.hx + x, k.hy + 44 - 90 * ((f + i * .37) % 1), 4 + i, 4 + i, (190, 244, 250), .6) for i, x in enumerate((-38, 4, 36))]; return c
alta('masterchief', 'Buzo de Bronce', piel=TRAJE, ropa=TRAJE, pantalon=TRAJE, zapato=osc(LATON, .7), mano=osc(LATON, .8), w=58, grueso=1.25, orejas=False, e=.74, sep=24, boca=20, boca_dy=28, cejas=None, cabeza=_escafandra, tinta=(8, 40, 52), ojo=dict(iris=(240, 140, 60)), adorno=10,
     pecho=lambda b, k: (linea(b, [(256, k.ty - 40), (256, k.ty + 44)], 3, (150, 66, 36), .8), linea(b, [(204, k.ty + 22), (308, k.ty + 22)], 8, (92, 60, 48))), medio=lambda L, k: (L.dibuja(elipse(256, k.ty + 22, 14, 12), LATON), L.dibuja(cadena(curva(k.hx + 52, k.hy - 48, -40, 150, 150, 8), 6, 6), T_(70, 74, 92))),
     arma=lambda L, P, k: (L.dibuja(capsula(*P(-70), *P(74), 6), MADERA), [L.dibuja(funde(.2, capsula(*P(70, 0), *P(82, q * 20), 5, 5), capsula(*P(82, q * 20), *P(112, q * 20), 5, 1.5)), ACERO) for q in (-1, 0, 1)]))
ROCA, VIO = material((112, 104, 128), 'piedra'), (196, 110, 255)
def _grv(b, L_, k):
    for q in L_: linea(b, q, 4.6, (70, 30, 110), .8); linea(b, q, 2.4, VIO); linea(b, q, 1, (250, 224, 255))
def _yelmo(L, k): 
    L.dibuja(poligono([(k.hx - 13, k.hy - 40), (k.hx - 20, k.hy - 86), (k.hx + 6 - 6 * k.col, k.hy - 112), (k.hx + 18, k.hy - 40)], 14, 3), material((150, 92, 220), 'gel')); c = L.pieza(poligono([(k.hx + a, k.hy + b) for a, b in ((-60, -40), (-24, -66), (30, -64), (64, -34), (66, 20), (34, 58), (-36, 58), (-68, 16))], 30, 5), ROCA)
    poli(c, [(k.hx - 50, k.hy - 20), (k.hx + 50, k.hy - 20), (k.hx + 42, k.hy + 10), (k.hx - 42, k.hy + 10)], (30, 20, 44)); _grv(c, [[(k.hx + 20, k.hy - 62), (k.hx + 28, k.hy - 42), (k.hx + 18, k.hy - 30)], [(k.hx - 48, k.hy + 18), (k.hx - 36, k.hy + 32)]], k); return c
alta('doom', 'Caballero Ruina', cuerpo='bruto', piel=ROCA, ropa=ROCA, pantalon=osc(ROCA, .8), zapato=osc(ROCA, .7), w=72, grueso=1.4, cabeza=_yelmo, luz=VIO, sin_boca=True, medio=_hombreras(ROCA, 32), pecho=lambda b, k: _grv(b, [[(222, k.ty - 40), (240, k.ty - 14), (228, k.ty + 12), (246, k.ty + 38)], [(296, k.ty - 30), (280, k.ty - 6), (292, k.ty + 16)]], k), adorno=40,
     arma=lambda L, P, k: (L.dibuja(capsula(*P(-24), *P(62), 7), osc(ROCA, .6)), [L.dibuja(cono(*P(80), a + 20, 36, 11), ROCA) for a in range(0, 360, 60)], L.dibuja(elipse(*P(80), 24, 24), ROCA), L.dibuja(elipse(*P(80), 9, 9), material(VIO, 'gel'), contacto=.2)), estela=(226, 180, 255))
# --- hoja de vida
def _hv(b, k):
    X, Y = b.X, b.Y; poli(b, [(178, 128), (334, 128), (334, 172), (178, 172)], (74, 134, 206)); linea(b, [(196, 146), (290, 146)], 4, (226, 238, 250)); [linea(b, [(196, y), (196 + l, y)], 3, (166, 168, 176)) for y, l in ((296, 116), (310, 96), (324, 120), (338, 84), (352, 108))]; linea(b, [(194, 282), (318, 282)], 2.6, (220, 74, 58))
alta('hojadevida', 'Hoja de Vida', 'cosa', mat=dict(T_(246, 242, 228), rebote=.1), forma=lambda k: poligono([(180, 122 - 3 * k.r), (322, 122 - 3 * k.r), (338, 140), (336, 384), (176, 384)], 12, 5), detalle=_hv, cara=(216, 34, 1.), boca_dy=42, extrem=T_(70, 76, 96), brazos=(76, 268), izq=None, arma=lambda L, P, k: (L.dibuja(capsula(*P(-18), *P(62), 8), M(250, 190, 60)), L.dibuja(poligono([P(66, -8), P(86, 0), P(66, 8)], 6, 1), M(240, 214, 170)), L.dibuja(capsula(*P(-24), *P(-18), 9), M(236, 110, 120))), w=78, cima=118)
# --- el estrellado, eduardo, admin
MOR = M(160, 104, 206)
alta('elestrellado', 'El Estrellado', piel=MOR, ropa=MOR, cuerpo='bruto', w=70, grueso=1.4, pantalon=T_(104, 60, 150), zapato=T_(72, 44, 110), pelo='corto', pelo_mat=T_(52, 40, 84), ojo=dict(iris=(220, 170, 40)), tinta=(40, 20, 62), pecho=lambda b, k: ([mancha(b, 256 + d * 26, k.ty - 28, 26, 19, (190, 140, 232), .8) for d in (-1, 1)], [linea(b, [(236, k.ty + y), (276, k.ty + y)], 1.8, (104, 58, 150), .8) for y in (8, 22)]), medio=lambda L, k: (_hombreras(osc(MOR, .7), 28)(L, k), L.dibuja(poligono(estrella(256, k.ty - 4, 22), 7), ORO)), gorro=lambda L, k: (g_banda(L, k, ORO), L.dibuja(poligono(estrella(k.hx, k.hy - 38, 19), 7), ORO)))
def _capa(m, dentro=None, a=1.5): return lambda L, k: L.dibuja(poligono([(256 - k.w * .8, k.ty - 56), (256 + k.w * .8, k.ty - 56), (256 + k.w * a - 14 * k.col, 350), (256 + k.w * a * 1.12 - 20 * k.col, 404), (256 + k.w * .7 - 16 * k.col, 388), (256 - 14 * k.col, 410), (256 - k.w * .7 - 16 * k.col, 388), (256 - k.w * a * 1.12 - 20 * k.col, 404), (256 - k.w * a - 14 * k.col, 350)], 40, 4), m)
def _camisa(cam=(244, 244, 242), corbata=None, solapa=None, boton=None):
    def f(b, k):
        ty = k.ty; poli(b, [(236, ty - 58), (276, ty - 58), (268, ty + 34), (244, ty + 34)], cam)
        if corbata: poli(b, [(250, ty - 48), (262, ty - 48), (267, ty + 8), (256, ty + 22), (245, ty + 8)], corbata)
        if solapa: poli(b, [(236, ty - 58), (246, ty - 20), (226, ty - 26), (222, ty - 50)], solapa); poli(b, [(276, ty - 58), (266, ty - 20), (286, ty - 26), (290, ty - 50)], solapa)
        if boton: [mancha(b, 256, ty + y, 3.6, 3.6, boton) for y in (-24, -4, 16)]
    return f
VAM = T_(140, 28, 52)
alta('eduardo', 'Eduardo', piel=M(224, 216, 236), ropa=T_(62, 56, 86), cuerpo='saco', w=48, ojo=dict(blanco=(255, 236, 236), iris=(230, 30, 50), pupila=(90, 8, 20)), pecho=_camisa((246, 242, 246), None, (38, 32, 56)), pelo=None, tinta=(40, 20, 40), animo=.9, atras=_capa(VAM, a=1.9), cara=lambda L, k: [L.dibuja(cono(k.hx + d * 13, k.hy + 36, 90, 14, 4), MARFIL, contacto=.1) for d in (-1, 1) if k.p['boca'] < .3],
     gorro=lambda L, k: L.dibuja(funde(.3, elipse(k.hx - 32, k.hy - 44, 46, 28, -20), elipse(k.hx + 32, k.hy - 44, 46, 28, 20), capsula(k.hx, k.hy - 54, k.hx, k.hy - 30, 16, 4)), NEGRO), medio=lambda L, k: (L.dibuja(poligono(rombo(256, k.ty - 40, 12, 14), 7), material((226, 40, 60), 'gel')), [L.dibuja(poligono([(256 + d * 30, k.ty - 40), (256 + d * 92, k.ty - 92), (256 + d * 66, k.ty - 30)], 12, 3), VAM) for d in (-1, 1)]), garras=HUESO)
alta('admin', 'Admin', ropa=T_(236, 240, 246), pantalon=T_(56, 66, 92), zapato=T_(36, 34, 42), pelo='corto', pelo_mat=T_(92, 60, 42), nariz=True, animo=-.2, cara=lambda L, k: lentes(L, k), pecho=_camisa((246, 248, 252), (54, 98, 178)), arma=lambda L, P, k: (L.dibuja(poligono([P(6, -34), P(52, -34), P(52, 34), P(6, 34)], 6, 3), T_(70, 76, 90)), (lambda c: c and (poli(c, [P(11, -28), P(47, -28), P(47, 28), P(11, 28)], (30, 50, 70)), [linea(c, [P(18 + q * 8, -20), P(18 + q * 8, -20 + l)], 1.8, (110, 240, 170)) for q, l in enumerate((24, 34, 14, 28))], L.pon(c)))(L.pieza(poligono([P(9, -31), P(49, -31), P(49, 31), P(9, 31)], 4, 1), T_(40, 60, 84), contacto=0))), medio=lambda L, k: L.dibuja(poligono([(272, k.ty - 6), (292, k.ty - 6), (292, k.ty + 18), (272, k.ty + 18)], 4, 2), T_(206, 226, 246), contacto=.2))
