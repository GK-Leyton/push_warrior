"""Tierras Salvajes: niveles 10 a 31, al nivel de El Estrellado."""
from armeria import *
from fieras import _calavera
R_ = (120, 26, 22); SANG = M(120, 30, 26)
# ---- Zombie: campeon desenterrado
ZOM, HAR, PUS = M(108, 142, 84), T_(62, 62, 88), (190, 255, 70)
def _z_cara(h, k):
    x, y = k.hx, k.hy; poli(h, [(x + 20, y + 20), (x + 48, y + 12), (x + 42, y + 44), (x + 16, y + 46)], (76, 26, 28), .95); [poli(h, [(x + 20 + i * 6, y + 28), (x + 25 + i * 6, y + 28), (x + 25 + i * 6, y + 40), (x + 20 + i * 6, y + 40)], (222, 210, 170)) for i in range(4)]
    mancha(h, x - 30, y - 46, 21, 13, (150, 60, 74), .95, .2); [surco(h, [(x - 46 + i * 8, y - 48), (x - 40 + i * 8, y - 40), (x - 46 + i * 8, y - 36)], 1.8, .7) for i in range(4)]; surco(h, [(x - 40, y + 8), (x - 14, y + 26)], 2.2, .8); [linea(h, [(x - 38 + i * 8, y + 4 + i * 6), (x - 34 + i * 7, y + 16 + i * 5)], 1.4, (30, 20, 20), .9) for i in range(4)]
def _z_pecho(b, k):
    mancha(b, 288, 338, 25, 36, (40, 14, 18), 1., .15); [linea(b, [(268, 318 + i * 13), (290, 312 + i * 13), (308, 320 + i * 13)], 3.4, (222, 212, 176)) for i in range(4)]; brilla(b, 288, 338, 20, PUS, .5 * pulso(k)); [surco(b, [(206, 288 + i * 9), (240, 300 + i * 9)], 2, .6) for i in range(2)]
    grietas([[(214, 330), (226, 344), (218, 360)], [(236, 280), (228, 296), (240, 308)]], PUS, 2.)(b, k)
def _z_medio(L, k):
    for d in (-1, 1): L.dibuja(poligono([(256 + d * 72, 262), (256 + d * 34, 262), (256 + d * 44, 300), (256 + d * 32, 330), (256 + d * 46, 352), (256 + d * 38, 380), (256 + d * 64, 372), (256 + d * 74, 310)], 9, 2), HAR, contacto=.4)
    [L.dibuja(aro(212 + i * 12, 280 + i * 11, 7, 2.8, 8), HIERRO, contacto=.25) for i in range(8)]
def _z_lapida(L, P, k):
    L.dibuja(capsula(*P(-34), *P(74), 7), CUERO); c = L.pieza(poligono(suave([P(60, -36), P(60, 36), P(100, 38), P(124, 26), P(132, 0), P(124, -26), P(100, -38)]), 13, 2), material((140, 140, 146), 'piedra'))
    if c: linea(c, [P(78, 0), P(118, 0)], 4, (50, 50, 58)); linea(c, [P(104, -13), P(104, 13)], 4, (50, 50, 58)); surco(c, [P(62, 14), P(78, 22), P(90, 14)], 2.2, .8); mancha(c, *P(70, -26), 14, 7, (84, 116, 50), .9, .4); L.pon(c)
    [L.dibuja(cadena([P(62, -20), P(78, 0), P(62, 20)], 4, 4), HIERRO, contacto=.3) for _ in (0,)]
alta('zombie', 'Zombie', cuerpo='bruto', piel=ZOM, ropa=ZOM, pantalon=HAR, zapato=T_(66, 52, 44), garras=OSA, w=54, grueso=1.12, cab=.74, aura=PUS, puas=OSA, dedos=1.7, colmillos=True, sep=30, e=1., ojo=dict(blanco=(236, 226, 120), iris=(190, 50, 20), rpup=9), tinta=(26, 34, 18), boca=26, cabeza=cab_titan(ZOM, PUS, atras=melena_(T_(40, 48, 38), l=.55), pinta=_z_cara), cara=nariz_(ZOM), pecho=_z_pecho, medio=junta(_z_medio, cinto(CUERO, HIERRO), faldon(HAR, HIERRO, 5, 40)), sobre=junta(hombreras(HIERRO, BRONCE, 'roca'), puas_h(OSA)), arma=_z_lapida, adorno=30, estela=(200, 255, 140), chispas=SANG)
# ---- Topo Minero
TOP, CAS, CRI = M(104, 82, 92), Me(214, 160, 50), (70, 220, 255)
def _t_cab(L, k):
    x, y = k.hx, k.hy; [L.dibuja(elipse(x + d * 54, y - 12, 17, 19), TOP, contacto=.3) for d in (-1, 1)]; h = L.pieza(funde(.35, elipse(x, y - 10, 60, 50), elipse(x, y + 24, 48, 36)), TOP)
    for d in (-1, 1): h.C *= (1 - .7 * ss(1.4, .5, np.hypot((h.X - x - d * 27) / 22, (h.Y - y + 4) / 14)))[..., None]; [surco(h, [(x + d * (30 + i * 7), y + 12 + i * 5), (x + d * (44 + i * 5), y + 24 + i * 6)], 1.8, .4) for i in range(3)]
    return h
def _t_cara(L, k):
    x, y = k.hx, k.hy; ab = max(k.p['boca'], .15); L.dibuja(poligono(suave([(x - 26, y + 34), (x + 26, y + 34), (x + 20, y + 50 + 20 * ab), (x - 20, y + 50 + 20 * ab)]), 9, 1), M(60, 14, 22), contacto=.3, volumen=-.4)
    [L.dibuja(poligono([(x + d * 2, y + 32), (x + d * 15, y + 32), (x + d * 13, y + 56), (x + d * 3, y + 58)], 5, 1), OSA, contacto=.3) for d in (-1, 1)]; L.dibuja(funde(.35, capsula(x, y - 4, x, y + 18, 14, 22), elipse(x - 15, y + 26, 20, 14), elipse(x + 15, y + 26, 20, 14)), M(150, 122, 124), contacto=.45)
    for i in range(10): L.dibuja(cono(x, y + 12, i * 36, 21, 5), M(214, 84, 104), contacto=.2)
    L.dibuja(elipse(x, y + 12, 11, 10), M(236, 120, 134), contacto=.3); L.dibuja(poligono(suave([(x - 66, y - 24), (x - 56, y - 58), (x, y - 78), (x + 56, y - 58), (x + 66, y - 24), (x, y - 34)]), 20, 1), CAS, contacto=.5); L.dibuja(cadena([(x - 70, y - 23), (x, y - 33), (x + 70, y - 23)], 6, 6), osc(CAS, .7), contacto=.4); L.dibuja(elipse(x, y - 52, 19, 18), HIERRO, contacto=.4); gema(L, x, y - 52, 12, (255, 240, 170), 1.2)
def _t_pico(L, P, k):
    L.dibuja(capsula(*P(-40), *P(90), 7), CUERO); [L.dibuja(capsula(*P(a, -7), *P(a, 7), 3.4), HIERRO, contacto=.3) for a in (-30, -4, 60)]
    for s in (-1, 1): c = L.pieza(cadena([P(88, 0), P(90, s * 24), P(78, s * 48), P(54, s * 70)], 14, 2.5, .2), ACERO, contacto=.4); c and vena(c, [P(90, s * 8), P(86, s * 28), P(76, s * 46)], CRI, (k.anim, k.t), 1.8); L.pon(c)
    L.dibuja(poligono(rombo(*P(88), 17, 17), 9, 2), CAS, contacto=.4); gema(L, *P(88), 7, CRI, pulso(k))
alta('steve', 'Topo Minero', cuerpo='bruto', piel=TOP, ropa=TOP, pantalon=T_(70, 62, 58), zapato=CUERO, garras=OSA, mano=M(196, 140, 134), w=60, grueso=1.2, cab=.74, aura=CRI, puas=M(80, 200, 236, 'gel'), dedos=2., sep=27, e=.9, sin_boca=True, orejas=False, cabeza=_t_cab, cara=_t_cara, medio=junta(coraza(CUERO, HIERRO, CRI, 'correas'), cinto(CUERO, CAS, CRI), faldon(CUERO, CAS, 5, 40)), sobre=junta(brotes(M(70, 200, 240, 'gel'), 5, 50, 11), hombreras(CAS, HIERRO, 'domo'), grebas(HIERRO, CAS)), arma=_t_pico, adorno=36, estela=(170, 240, 255), chispas=M(90, 220, 255, 'gel'))
# ---- Fantasma: espectro encadenado
ECT, ECTO, FRIA = M(172, 198, 226), M(92, 116, 160), (130, 220, 255)
def _f_cab(L, k):
    x, y = k.hx, k.hy; melena_(ECT, None, .8, CAE)(L, k); h = L.pieza(funde(.35, elipse(x, y - 14, 60, 56), capsula(x, y + 20, x, y + 48, 38, 26)), ECT)
    for d in (-1, 1): poli(h, suave([(x + d * 7, y + 2), (x + d * 18, y - 16), (x + d * 46, y - 28), (x + d * 46, y + 6), (x + d * 26, y + 18)]), (8, 10, 24)); surco(h, [(x + d * 40, y + 12), (x + d * 32, y + 44)], 2.4, .6); surco(h, [(x + d * 14, y - 40), (x + d * 34, y - 46)], 2, .5)
    poli(h, [(x, y + 8), (x + 6, y + 20), (x - 6, y + 20)], (14, 16, 34)); return h
def _f_boca(L, k):
    x, y = k.hx, k.hy; ab = .35 + .65 * k.p['boca']; c = L.pieza(funde(.3, elipse(x, y + 38 + 14 * ab, 17 + 6 * ab, 12 + 26 * ab)), dict(M(12, 14, 34), brillo=0), contacto=.3, volumen=-.5)
    if c: brilla(c, x, y + 40 + 14 * ab, 22, FRIA, .5 + .5 * k.p['boca']); [poli(c, [(x + q * 6 - 3, y + 26), (x + q * 6 + 3, y + 26), (x + q * 6, y + 40)], (226, 240, 255)) for q in (-2, -1, 0, 1, 2)]; L.pon(c)
def _cadenas(m=HIERRO): return lambda L, k: [L.dibuja(aro(256 + d * (62 - i * 11), 276 + i * 13 + (i * i) * .4, 8, 3, 9), m, contacto=.3) for d in (-1, 1) for i in range(7)]
alta('fantasma', 'Fantasma', cuerpo='flota', piel=ECT, ropa=ECT, w=54, grueso=1.12, cab=.80, luz=FRIA, aura=FRIA, puas=False, garras=ECTO, dedos=2., sep=27, e=.95, sin_boca=True, orejas=False, cabeza=_f_cab, cara=_f_boca, atras=capa(ECTO, osc(ECTO, .5), 122, 396, 30, 11), pecho=nucleo(256, 316, 46, FRIA), medio=junta(_cadenas(), lambda L, k: (L.dibuja(elipse(256, 362, 22, 24), HIERRO, contacto=.4), calavera(L, 256, 358, 14, OSA, FRIA))), sobre=junta(brotes(ECT, 5, 48, 12), hombreras(HIERRO, PLATA, 'roca', FRIA)), adorno=26, chispas=M(150, 220, 255, 'gel'))
# ---- Hachi: guardian del templo
SHI, CRP, SOLA = M(206, 122, 52), M(236, 208, 160), (255, 150, 40)
_h_mel = lambda L, k: [L.dibuja(cono(*polar(k.hx, k.hy, a, 42), a - 4 * k.col, 46 + 8 * (i % 2), 17), SHI if i % 2 else CRP, contacto=.3) for i, a in enumerate(range(-200, 40, 20))]
def _h_pinta(h, k): [mancha(h, k.hx + d * 27, k.hy - 38, 10, 6, CRP['med'], 1.) or mancha(h, k.hx + d * 44, k.hy + 14, 20, 22, CRP['med'], .9, .4) for d in (-1, 1)]; poli(h, [(k.hx - 7, k.hy - 58), (k.hx + 7, k.hy - 58), (k.hx, k.hy - 26)], (190, 30, 30))
def _h_cola(L, k): [L.dibuja(cadena(curva(256 + d * 30, 250, _a(d, -30 - i * 28), 150 * plegada(k.p, d), d * (-46 - 16 * k.col), 6), 24, 5, .4), SHI if i % 2 else CRP) for d in (-1, 1) for i in range(3)]
fiera4('hachi', 'Hachi', SHI, CRP, cab_bestia(SHI, CRP, 1., orejas_(SHI, M(120, 60, 50), -62, 62, 24), SOLA, (255, 200, 60), _h_mel, _h_pinta), SOLA, 1.04, cola=_h_cola, lomo=espinas(Me(214, 160, 50), 5, 50, luz=SOLA), sobre=junta(hombreras(M(150, 34, 34), ORO, 'placa'), collar4(M(170, 34, 34), ORO, SOLA)), chispas=M(255, 170, 60, 'gel'))
# ---- Van Hellsing: licantropo cazador
PEL, PEL2 = M(66, 60, 68), M(128, 112, 104); LUN = (255, 196, 40)
_v_mel = lambda L, k: [L.dibuja(cono(*polar(k.hx, k.hy + 4, a, 40), a - 5 * k.col, 52 + 10 * (i % 2), 17), PEL if i % 2 else osc(PEL, .7), contacto=.3) for i, a in enumerate(range(-206, 40, 18))]
def _v_cab(L, k): cab_bestia(PEL, PEL2, 1.05, orejas_(PEL, M(70, 36, 40), -64, 78, 22), None, LUN, _v_mel, lambda h, k: [linea(h, [(k.hx + 34 + i * 7, k.hy - 40), (k.hx + 24 + i * 7, k.hy + 16)], 1.8, (150, 50, 44), .9) for i in range(2)])(L, k); return L.pieza(elipse(k.hx, k.hy - 20, 4, 4), PEL, contacto=0)
alta('vanhellsing', 'Van Hellsing', ataque='salto', cuerpo='bruto', piel=PEL, ropa=PEL, pantalon=osc(PEL, .8), w=60, garras=OSA, grueso=1.2, dedos=2.1, cab=.82, aura=LUN, puas=PEL, orejas=False, sin_ojos=True, sin_boca=True, cabeza=_v_cab, adorno=30, chispas=SANG, atras=junta(capa(M(110, 26, 32), T_(50, 14, 22), 108, 380, 30), melena_h(PEL, 50, 15)),
     pecho=lambda b, k: (mancha(b, 256, 330, 34, 66, PEL2['med'], .7, .4), [linea(b, [(276 + i * 11, 290), (262 + i * 11, 332)], 2, (150, 44, 40), .9) for i in range(3)]), medio=junta(coraza(CUERO, PLATA, None, 'correas'), lambda L, k: [L.dibuja(poligono(p, 5, 1), PLATA, contacto=.4) for p in (rect_(256, 318, 4.5, 15), rect_(256, 313, 11, 4.5))], cinto(CUERO, PLATA, LUN), lambda L, k: [L.dibuja(capsula(214 + i * 16, 390, 212 + i * 16, 408, 5), M(200, 40, 40, 'gel'), contacto=.3) for i in (0, 1, 4, 5)]), sobre=hombreras(PEL, osc(PEL, .8), 'piel'))
# ---- Buzo de Bronce
BUZ, LON, ABI = Me(186, 126, 62), T_(74, 92, 84), (90, 240, 220)
def _b_cab(L, k):
    x, y = k.hx, k.hy; [L.dibuja(cadena([(x + d * 50, y + 10), (x + d * 92, y - 14), (x + d * 88, y - 60), (x + d * 40, y - 72)], 10, 9), LON, contacto=.3) for d in (-1, 1)]
    h = L.pieza(funde(.3, elipse(x, y - 8, 66, 64), capsula(x - 40, y + 46, x + 40, y + 46, 18)), BUZ); [mancha(h, x + math.cos(a) * 51, y - 6 + math.sin(a) * 45, 4.4, 4.4, BUZ['osc'], .9) for a in np.arange(0, 6.2, .52)]; mancha(h, x, y - 4, 43, 35, (8, 20, 28), 1., .04); brilla(h, x, y + 6, 30, ABI, .45); return h
def _b_cara(L, k):
    x, y = k.hx, k.hy; L.dibuja(aro(x, y - 4, 43, 7, 35), osc(BUZ, .8), contacto=.45); [L.dibuja(capsula(x + q * 17, y - 36 + abs(q) * 4, x + q * 17, y + 28 - abs(q) * 4, 3.6), BUZ, contacto=.4) for q in (-1, 0, 1)]; [(L.dibuja(elipse(x + d * 64, y - 6, 13, 19), BUZ, contacto=.4), gema(L, x + d * 66, y - 6, 7, ABI, pulso(k))) for d in (-1, 1)]; L.dibuja(poligono([(x - 11, y - 62), (x - 7, y - 90), (x + 7, y - 90), (x + 11, y - 62)], 6, 2), BUZ, contacto=.4)
def _ancla(L, P, k):
    L.dibuja(capsula(*P(-30), *P(108), 7.5), HIERRO); [L.dibuja(aro(*P(-38 - i * 13), 7, 3), HIERRO, contacto=.3) for i in range(3)]; L.dibuja(capsula(*P(26, -30), *P(26, 30), 7), HIERRO, contacto=.4); c = L.pieza(cadena([P(74, -58), P(100, -44), P(118, 0), P(100, 44), P(74, 58)], 12, 12, .2), HIERRO, contacto=.4); c and vena(c, [P(88, -48), P(108, -24), P(116, 0), P(108, 24), P(88, 48)], ABI, (k.anim, k.t), 2); L.pon(c)
    u = math.degrees(math.atan2(P(-1)[1] - P(0)[1], P(-1)[0] - P(0)[0])); [L.dibuja(cono(*P(80, s * 56), u - s * 12, 34, 15), HIERRO, contacto=.35) for s in (-1, 1)]
alta('masterchief', 'Buzo de Bronce', cuerpo='bruto', piel=LON, ropa=LON, pantalon=osc(LON, .8), zapato=BUZ, mano=CUERO, w=62, grueso=1.24, cab=.78, aura=ABI, luz=ABI, puas=False, orejas=False, sep=21, e=.72, sin_boca=True, cabeza=_b_cab, cara=_b_cara, atras=b_tentaculos(M(60, 96, 104), (150, 200, 190), 4, 13), medio=junta(coraza(BUZ, osc(BUZ, .7), ABI), cinto(CUERO, BUZ, ABI, 'redondo'), faldon(HIERRO, BUZ, 5, 40, False)), sobre=junta(hombreras(BUZ, osc(BUZ, .7), 'domo', ABI), grebas(BUZ, osc(BUZ, .7), None, False)), guante=brazal(BUZ, osc(BUZ, .7), ABI), arma=_ancla, adorno=40, estela=ABI, chispas=M(120, 230, 230, 'gel'))
# ---- Hoja de Vida: contrato viviente
PAP, TIN, AZU = M(226, 218, 196), T_(34, 40, 66), (70, 150, 255)
def _hv_forma(L, k):
    c = L.pieza(poligono([(182, 250), (330, 246), (336, 330), (328, 412), (306, 398), (286, 418), (262, 400), (238, 420), (214, 400), (186, 414), (178, 330)], 16, 2), PAP, contacto=.4)
    if c: poli(c, [(180, 246), (334, 246), (334, 274), (180, 274)], (44, 90, 176)); [linea(c, [(204, 292 + i * 13), (308 - 26 * (i % 3), 292 + i * 13)], 3, (70, 74, 92), .85) for i in range(8)]; poli(c, [(192, 284), (224, 284), (224, 322), (192, 322)], (120, 130, 150)); mancha(c, 208, 298, 8, 8, (50, 54, 70)); mancha(c, 208, 318, 13, 9, (50, 54, 70)); surco(c, [(330, 296), (300, 310), (312, 330)], 2, .7); vena(c, [(236, 388), (262, 376), (288, 390)], AZU, (k.anim, k.t), 2.); L.pon(c)
    [L.dibuja(poligono([(256 + d * 74, 262), (256 + d * 104, 250), (256 + d * 112, 300), (256 + d * 98, 350), (256 + d * 72, 340)], 9, 1), osc(PAP, .85), contacto=.4) for d in (-1, 1)]
def _hv_cab(L, k):
    x, y = k.hx, k.hy; [L.dibuja(poligono([(x + d * 30, y - 40), (x + d * 78, y - 96), (x + d * 92, y - 40), (x + d * 64, y + 20)], 10, 1), osc(PAP, .8), contacto=.35) for d in (-1, 1)]
    h = L.pieza(poligono([(x - 54, y - 60), (x + 40, y - 66), (x + 58, y - 46), (x + 56, y + 24), (x + 26, y + 58), (x, y + 48), (x - 26, y + 58), (x - 56, y + 24)], 18, 2), PAP); poli(h, [(x - 54, y - 62), (x + 58, y - 66), (x + 58, y - 40), (x - 54, y - 38)], (44, 90, 176)); [linea(h, [(x - 34, y - 54 + i * 8), (x + 30 - i * 20, y - 55 + i * 8)], 2.2, (230, 236, 250)) for i in range(2)]
    for d in (-1, 1): poli(h, [(x + d * 6, y + 2), (x + d * 50, y - 22), (x + d * 44, y + 10), (x + d * 18, y + 14)], (14, 14, 26)); surco(h, [(x + d * 12, y - 30), (x + d * 48, y - 34)], 2.4, .5)
    ab = 14 * k.p['boca']; poli(h, [(x - 36, y + 24), (x + 36, y + 24), (x + 24, y + 38 + ab), (x - 24, y + 38 + ab)], (24, 14, 26)); [poli(h, [(x + q * 11 - 5, y + 24), (x + q * 11 + 5, y + 24), (x + q * 11, y + 37)], (246, 240, 224)) for q in range(-2, 3)]; return h
def _pluma(L, P, k):
    c = L.pieza(poligono([P(-20, -5), P(20, -13), P(80, -26), P(150, -4), P(96, 18), P(76, 10), P(60, 20), P(20, 12), P(-20, 5)], 10, .8), M(70, 86, 140)); c and (linea(c, [P(-18), P(140, -4)], 2.2, (220, 226, 240)), [surco(c, [P(30 + i * 20), P(48 + i * 20, -18)], 1.8, .5) for i in range(5)]); L.pon(c); L.dibuja(poligono([P(-20, -9), P(-20, 9), P(-62, 0)], 6, .6), ORO, contacto=.3); gema(L, *P(-20), 6, AZU, 1.)
alta('hojadevida', 'Hoja de Vida', cuerpo='bruto', piel=TIN, ropa=TIN, pantalon=TIN, zapato=NEGR, garras=PLATA, w=56, grueso=1.12, cab=.84, aura=AZU, luz=AZU, puas=PAP, dedos=1.7, orejas=False, sep=28, e=.85, sin_boca=True, cabeza=_hv_cab, medio=_hv_forma, sobre=junta(brotes(PAP, 5, 52, 14), hombreras(PLATA, HIERRO, 'domo', AZU), grebas(NEGR, PLATA)), arma=_pluma, adorno=36, estela=(130, 190, 255), chispas=PAP)
# ---- Caballero Ruina
RUI, RUB, FUE = Me(70, 104, 66), Me(158, 120, 60), (255, 90, 20)
alta('doom', 'Caballero Ruina', cuerpo='bruto', piel=RUI, ropa=RUI, pantalon=NEGR, zapato=RUI, mano=NEGR, w=64, grueso=1.28, cab=.80, aura=FUE, luz=FUE, puas=False, orejas=False, sep=25, e=.95, sin_boca=True, cabeza=yelmo(RUI, RUB, 'ranuras', FUE, None, OSA), cara=lambda L, k: calavera(L, k.hx, k.hy - 46, 15, OSA, FUE), atras=capa(T_(110, 28, 24), T_(50, 14, 14), 118, 392, 30), pecho=grietas(RAYOS, FUE), medio=junta(coraza(RUI, RUB, FUE), cinto(NEGR, OSA, FUE, 'calavera'), faldon(RUI, RUB, 5, 46)), sobre=junta(puas_h(OSA, r=14, curvo=20), hombreras(RUI, RUB, 'placa'), grebas(RUI, RUB, FUE)), guante=brazal(RUI, RUB, FUE, 3), arma=espadon(HIERRO, RUB, FUE, 138, 20), adorno=40, estela=(255, 160, 80), chispas=M(255, 120, 40, 'gel'))
# ---- Eduardo: senor vampiro
VAM, NOC, CAR = M(186, 180, 200), T_(40, 28, 48), (255, 30, 56); VIN = T_(150, 20, 40)
def _e_boca(L, k): x, y = k.hx, k.hy; ab = max(.12, k.p['boca']); c = L.pieza(poligono([(x - 27, y + 30), (x + 27, y + 30), (x + 18, y + 38 + 16 * ab), (x - 18, y + 38 + 16 * ab)], 7, 1), dict(M(60, 6, 16), brillo=0), contacto=0, volumen=-.4); L.pon(c); [L.dibuja(cono(x + q, y + 29, 90, l, 5), MARFIL, contacto=.15) for q, l in ((-18, 24), (-7, 9), (7, 9), (18, 24))]
def _e_cuello(L, k): [L.dibuja(poligono(suave([(256 + d * 20, 288), (256 + d * 40, 230), (256 + d * 104, 176), (256 + d * 100, 236), (256 + d * 76, 284)]), 14, 1), VIN) for d in (-1, 1)]
alta('eduardo', 'Eduardo', cuerpo='bruto', piel=VAM, ropa=NOC, pantalon=osc(NOC, .7), garras=NEGR, w=54, grueso=1.1, cab=.76, aura=CAR, luz=CAR, puas=False, dedos=2., sep=25, e=.95, sin_boca=True, cabeza=antes(cab_titan(VAM, None, atras=melena_(NOC, None, .8, ((-160, 80, 17), (-20, 80, 17), (-136, 96, 20), (-44, 96, 20), (-110, 100, 22), (-70, 100, 22), (-90, 104, 22))))), cara=junta(nariz_(VAM), cejas_(NOC), _e_boca, lambda L, k: L.dibuja(poligono([(k.hx - 46, k.hy - 48), (k.hx + 46, k.hy - 48), (k.hx, k.hy - 24)], 9, 1), NOC, contacto=.3)), atras=junta(alas(VIN, NOC, e=1.35), _e_cuello), medio=junta(coraza(VIN, ORO, None, 'solapas'), lambda L, k: gema(L, 256, 290, 13, CAR, pulso(k), ORO), cinto(NOC, ORO, CAR), telas(VIN, ORO, 54)), sobre=junta(hombreras(NOC, ORO, 'pico', CAR), grebas(NOC, ORO)), adorno=30, chispas=SANG)
# ---- Admin: arquitecto del sistema
ADM, COD, PIE = Me(44, 54, 82), (60, 255, 160), M(204, 160, 126)
def _ad_cara(L, k):
    x, y = k.hx, k.hy; nariz_(PIE)(L, k)
    for d in (-1, 1): L.dibuja(poligono(rect_(x + d * 27, y - 3, 23, 16), 8, 3), NEGR, contacto=.45); gema(L, x + d * 27, y - 3, 14, COD, .6 + .4 * pulso(k), None, lambda r, d=d: poligono(rect_(x + d * 27, y - 3, r * 1.25, r * .72), 6, 3))
    L.dibuja(capsula(x - 6, y - 5, x + 6, y - 5, 4), NEGR, contacto=.3); [L.dibuja(capsula(x + d * 49, y - 5, x + d * 62, y - 9, 4), NEGR, contacto=.3) for d in (-1, 1)]
def _pantallas(L, x, y, i, z): c = L.pieza(poligono(rect_(x, y, 23 + 3 * z, 16 + 2 * z), 4, 2), dict(M(10, 40, 40), brillo=.1), contacto=0, volumen=.3); c and ([linea(c, [(x - 17, y - 9 + j * 6), (x - 17 + (31, 20, 26, 12)[(i + j) % 4], y - 9 + j * 6)], 1.4, COD, .95) for j in range(4)], L.pon(c))
def _teclado(L, P, k):
    L.dibuja(capsula(*P(-34), *P(40), 7), NEGR); c = L.pieza(poligono([P(34, -30), P(34, 30), P(138, 30), P(138, -30)], 9, 2), ADM); c and ([poli(c, [P(42 + i * 15, -24 + j * 13), P(53 + i * 15, -24 + j * 13), P(53 + i * 15, -14 + j * 13), P(42 + i * 15, -14 + j * 13)], COD if (i * 3 + j * 5) % 7 == 0 else (150, 164, 190), .95) for i in range(6) for j in range(4)], L.pon(c))
alta('admin', 'Admin', cuerpo='bruto', piel=PIE, ropa=ADM, pantalon=NEGR, zapato=NEGR, w=56, grueso=1.14, cab=.74, aura=COD, puas=False, sin_ojos=True, boca_dy=38, boca=24, colmillos=False, tinta=(50, 24, 26), cabeza=cab_titan(PIE, COD, atras=melena_(T_(48, 34, 32), None, .55)), cara=_ad_cara, atras=orbita(_pantallas, 6, 176, 34, 170), pecho=grietas(RAYOS, COD, 1.8), medio=junta(coraza(ADM, PLATA, None, 'solapas'), lambda L, k: L.dibuja(poligono([(249, 270), (263, 270), (270, 350), (256, 372), (242, 350)], 7, 1), M(30, 90, 220), contacto=.4), lambda L, k: gema(L, 256, 282, 9, COD, pulso(k), PLATA), cinto(NEGR, PLATA, COD)), sobre=junta(hombreras(ADM, PLATA, 'placa', COD), grebas(NEGR, PLATA, COD)), guante=brazal(ADM, PLATA, COD), arma=_teclado, adorno=30, estela=COD, chispas=M(80, 255, 170, 'gel'))
