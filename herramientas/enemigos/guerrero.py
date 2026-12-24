"""El guerrero del jugador por piezas: mismos ids de lib/utils/avatar_partes.dart, al nivel de los enemigos.

Cada pieza se ilumina una vez y se recolorea despues: el motor es lineal en el color, asi que
    pixel = fijo + suma(mapa[tinte] * color[tinte])
Se guarda `fijo`, la opacidad, la sombra que deja sobre lo de atras y un mapa por tinte.
python guerrero.py carpeta        genera las piezas y piezas.json
"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "enemigos"))
from armeria import *
from bestias import cristales, rayo_e
import motor
TINTES = ('piel', 'principal', 'secundario', 'cabello', 'ojos'); BASE = 100.; VAL = dict.fromkeys(TINTES, 0.)
PROP = {t: {k: v for k, v in material((90, 90, 90), t).items() if k not in ('osc', 'med', 'cla')} for t in ('piel', 'gel', 'tela', 'metal', 'hueso')}
def T(n, tipo='tela', q=1.): c = f32((1, 1, 1)) * VAL[n] * q; return dict(osc=c * .16 + f32((5, 6, 14)), med=c, cla=c * .66 + f32((255, 236, 200)) * .34 * min(1, .35 + .65 * q), **PROP[tipo])
def E(q=1.): return (VAL['ojos'] * q,) * 3
PIEL = lambda q=1.: T('piel', 'piel', q); PRI = lambda t='tela', q=1.: T('principal', t, q); SEC = lambda t='tela', q=1.: T('secundario', t, q); PEL = lambda q=1.: T('cabello', 'tela', q)

class Hoja(Lienzo):
    """Lienzo que ademas recuerda cuanto oscurece lo que quede detras de la pieza."""
    def __init__(s, px=720, ss_=2): super().__init__(None, 355., 100., px, ss_); s.sh = np.ones((s.M, s.M), np.float32)
    def pieza(s, forma, mat, contacto=.38, volumen=1.):
        c = super().pieza(forma, mat, contacto, volumen)
        if c is not None and contacto:
            F = forma.f(c.X, c.Y)[0]; gy, gx = np.gradient(F, s.h); D = F / np.maximum(np.hypot(gx, gy), 1e-4); s.sh[c.vent] *= 1 - contacto * np.exp(-(np.maximum(-D, 0) / 9) ** 2) * (D < 0)
        return c

W, GR = 60 * .94, 1.13 * 1.18; S = 60 * 1.74 + 12; HOM = 156; CUE = 172; CAB = .80; RA = tuple(v * GR for v in (29, 22, 19)); EB = 1.18
ANG = dict(der=(72, 42), izq=(180 - 54, 180 - 104)); ARMA_ANG = dict(espada=-62, hacha=-66, baculo=-74, arco=-20)
def nk(L): return NS(anim='idle', t=0., r=0., g=0., col=0., p=dict(POSE), w=W, S=S, hombros=HOM, cuello=CUE, hx=256, hy=222, rx=63, ry=64, ty=330, L=L)
def torso_(L): L.local(256, 272, 256, HOM, 1.16, 1.30)
def cabeza_(L): L.local(256, 286, 256, CUE, CAB, CAB * 1.06)
def brazo_pts(l): sx = 256 + (S if l == 'der' else -S); a, b = ANG[l]; c = polar(sx, HOM + 20, a, 72); return (sx, HOM + 20), c, polar(*c, b, 70)

# ---------------------------------------------------------------- piernas
RP = [1.]
def _piernas(L, m, zapato=None, r=1.):
    rr = min(1.16, GR * 1.05) * r * RP[0]
    for d in (-1, 1):
        hx_, rx_, px_ = 256 + d * W * .50, 256 + d * (W * .74 + 13), 256 + d * (W * .80 + 13); pierna(L, hx_, rx_, px_, d, rr, m)
        if zapato: L.dibuja(funde(.25, capsula(px_, 392, px_ + d * 2, 412, 16 * rr, 17 * rr), elipse(px_ + d * 14, 421, 29, 11)), zapato)
        else: pie(L, px_ + d * 3, 418, d, PIEL(), una=M(214, 170, 140), r=30)
    L.dibuja(funde(.3, elipse(256, 300, W * .95, 30), capsula(256 - 20, 306, 256 + 20, 306, 26)), m)
def p_pantalon(L, k): _piernas(L, SEC(), CUERO); [(L.dibuja(poligono(suave([(px - 19, 376), (px + 19, 376), (px + 17, 404), (px - 17, 404)]), 10, 2), CUERO, contacto=.4), [L.dibuja(capsula(px - 18, y, px + 18, y + 2, 4), BRONCE if y < 380 else osc(CUERO, .7), contacto=.35) for y in (378, 390, 401)], L.dibuja(poligono(suave([(rx - 15, 338), (rx, 328), (rx + 15, 338), (rx + 11, 358), (rx, 366), (rx - 11, 358)]), 8, 1), SEC('tela', .6), contacto=.45)) for d, rx, px in pies(k)]
def p_botas(L, k): _piernas(L, SEC('tela', .7), HIERRO); grebas(SEC('metal'), ORO, E())(L, k); [L.dibuja(poligono(suave([(256 + d * 14, 300), (256 + d * 52, 292), (256 + d * 66, 316), (256 + d * 50, 336), (256 + d * 24, 330)]), 11, 1), SEC('metal'), contacto=.4) for d in (-1, 1)]
def p_short(L, k):
    _piernas(L, PIEL()); rr = min(1.16, GR * 1.05)
    for d in (-1, 1): a, b = 256 + d * W * .50, 256 + d * (W * .72 + 12); L.dibuja(funde(.25, capsula(a, 292, b, 334, 36 * rr, 30 * rr)), SEC(), contacto=.4); L.dibuja(cadena([(b - 28, 340 + d * 3), (b, 346), (b + 28, 340 - d * 3)], 5, 5), PRI(), contacto=.35)
    L.dibuja(funde(.3, elipse(256, 300, W * .97, 31), capsula(236, 306, 276, 306, 27)), SEC(), contacto=0); [L.dibuja(capsula(px - 15, y, px + 15, y + 3, 4.4), M(226, 214, 190, 'tela'), contacto=.35) for d, rx, px in pies(k) for y in (376, 386, 396, 406)]
def p_falda(L, k): _piernas(L, PIEL(), CUERO); [([L.dibuja(capsula(px - 16, y, px + 16, y + 3 * s, 3.6), CUERO, contacto=.35) for y, s in ((372, 1), (384, -1), (396, 1))], L.dibuja(poligono(suave([(px - 14, 366), (px, 358), (px + 14, 366), (px + 11, 400), (px - 11, 400)]), 8, 1), BRONCE, contacto=.45)) for d, rx, px in pies(k)]
def cinto_de(o):
    def f(L, k):
        torso_(L)
        if o == 'falda': faldon(SEC('tela', .7), ORO, 8, 66, True, 380)(L, k); faldon(SEC(), ORO, 7, 56)(L, k); cinto(CUERO, ORO, E())(L, k)
        elif o == 'botas': faldon(SEC('metal'), ORO, 4, 40)(L, k); cinto(CUERO, ORO, E())(L, k)
        elif o == 'short': cinto(PRI(), ORO, E())(L, k)
        else: cinto(CUERO, BRONCE)(L, k); [L.dibuja(poligono(rect_(256 + d * 48, 398, 12, 14), 6, 3), CUERO, contacto=.45) for d in (-1, 1)]
        L.local()
    return f
# ---------------------------------------------------------------- torso
def _tronco(L, k, m, energia=True, trap=None, pinta=None):
    y0 = HOM; L.dibuja(funde(.4, capsula(256, y0 + 22, 256, y0 - 26, 38 * GR, 25 * GR), *[capsula(256 + d * 14, y0 - 12, 256 + d * S * .70, y0 + 10, 22 * GR, 17 * GR) for d in (-1, 1)]), trap or PIEL())
    b = L.pieza(funde(.32, *[elipse(256 + d * S * .44, y0 + 38, S * .62, 48) for d in (-1, 1)], capsula(256, y0 + 60, 256, y0 + 134, W * .98, W * .80)), m); musculos(b, y0, W, S, .85)
    if energia: [vena(b, [(256 + d * S * .62, y0 + 6), (256 + d * S * .42, y0 + 30), (256 + d * S * .30, y0 + 58), (256 + d * W * .50, y0 + 84), (256 + d * W * .40, y0 + 116)], E(), ('idle', 0), 1.4) for d in (-1, 1)]
    pinta and pinta(b); L.pon(b)
def t_descubierto(L, k): _tronco(L, k, PIEL()); torso_(L); [L.dibuja(elipse(256 + o * 15, 276 + 12 - abs(o) ** 1.6 * 4.4, 6.5, 6.5), (OSA, CUERO)[abs(o) % 2], contacto=.35) for o in range(-3, 4)]; L.dibuja(cono(256, 294, 90, 30, 9), OSA, contacto=.4); gema(L, 256, 294, 7, E(), 1., ORO); L.local()
def t_camiseta(L, k):
    def franja(b): [linea(b, [(256 + d * W * .98, HOM + 60), (256 + d * W * .74, HOM + 96), (256 + d * W * .80, HOM + 140)], 5, SEC()['med'], .95) for d in (-1, 1)]
    _tronco(L, k, PRI(), False, None, franja); torso_(L); L.dibuja(cadena([(212, 264), (232, 280), (256, 286), (280, 280), (300, 264)], 5, 5), SEC(), contacto=.4); L.dibuja(poligono(rombo(256, 312, 17, 20), 7, 1), SEC('metal'), contacto=.4); gema(L, 256, 312, 8, E(), 1.); L.local()
def t_chaleco(L, k): _tronco(L, k, PIEL()); torso_(L); coraza(PRI(), ORO, None, 'solapas')(L, k); [L.dibuja(poligono(suave([(256 + d * 58, 262), (256 + d * 82, 270), (256 + d * 74, 316), (256 + d * 58, 372), (256 + d * 36, 380), (256 + d * 50, 322)]), 12, 1), PRI(), contacto=.45) for d in (-1, 1)]; [L.dibuja(elipse(256 + d * (53 - i * 6), 326 + i * 18, 4.2, 4.2), ORO, contacto=.3) for d in (-1, 1) for i in range(3)]; L.local()
def t_armadura(L, k): _tronco(L, k, SEC('tela', .55), False, SEC('tela', .55)); torso_(L); coraza(PRI('metal'), ORO, E())(L, k); L.dibuja(cadena([(204, 262), (232, 276), (256, 281), (280, 276), (308, 262)], 8, 8), ORO, contacto=.45); L.local()
def t_tunica(L, k): _tronco(L, k, PRI(), False, PRI('tela', .8)); torso_(L); L.dibuja(poligono(suave([(224, 256), (288, 256), (276, 300), (256, 340), (236, 300)]), 8, 1), PIEL(), contacto=0); ropaje(PRI(), ORO, E())(L, k); L.local()
def espalda_tunica(L, k): torso_(L); capa(PRI('tela', .85), SEC(), 118, 400, 20)(L, k); L.local()
def espalda_armadura(L, k): torso_(L); capa(SEC(), SEC('tela', .5), 108, 384, 26)(L, k); L.local()
def h_armadura(L, k): hombreras(PRI('metal'), ORO, 'placa', E(), 1.06)(L, k); puas_h(ORO, ((-104, 34), (-70, 44)), 9)(L, k)
def h_tunica(L, k): hombreras(PRI(), SEC(), 'piel')(L, k); [gema(L, x, y - 8, 9, E(), 1., ORO) for d, x, y in lados(k)]
def h_chaleco(L, k): hombreras(CUERO, BRONCE, 'domo')(L, k)
def h_camiseta(L, k): [L.dibuja(cadena([(x - 38 * d, y - 20), (x + d * 4, y - 40), (x + d * 36, y - 14)], 7, 7), SEC(), contacto=.4) for d, x, y in lados(k)]
def h_descubierto(L, k): d, x, y = lados(k)[1]; L.dibuja(poligono(suave(esp(d, x, y, ((-42, -6), (-24, -34), (12, -37), (40, -12), (42, 14), (10, 6), (-26, 13)))), 16, 1), SEC('metal'), contacto=.45); [L.dibuja(cono(*polar(x, y, a, 24), a, l, 10), OSA, contacto=.35) for a, l in ((-104, 34), (-68, 44), (-32, 34))]
# ---------------------------------------------------------------- brazos y manos
def _brazo(l):
    d = 1 if l == 'der' else -1; (sx, sy), (cx, cy), (mx, my) = brazo_pts(l); u, v = ANG[l]; r = RA
    def alto(L, k):
        hx, hy = sx + (cx - sx) * .55, sy + (cy - sy) * .55; b = L.pieza(funde(.22, elipse(sx, sy, r[0] * 1.16, r[0] * 1.06), capsula(sx, sy, cx, cy, r[0] * .96, r[1] * .90), elipse(hx, hy, r[1] * 1.75, r[1] * 1.20, u)), PIEL()); relieve(b, elipse(*polar(sx, sy, u, r[0] * .30), r[0] * 1.28, r[0] * .92, u), 1.)
        for q, e in ((1, 1.), (-1, .8)): relieve(b, elipse(*polar(hx, hy, u + 90, q * r[1] * .52), r[1] * 1.45 * e, r[1] * .60 * e, u), 1.)
        vena(b, [polar(sx, sy, u + 60 * d, r[0] * .5), polar(*polar(sx, sy, u, 26), u + 90, 7 * d), polar(*polar(sx, sy, u, 44), u + 90, -5 * d), (cx, cy)], E(), ('idle', 0), 1.4); L.pon(b)
    def bajo(L, k):
        qx, qy = cx + (mx - cx) * .30, cy + (my - cy) * .30; b = L.pieza(funde(.22, capsula(cx, cy, mx, my, r[1] * .88, r[2] * .92), elipse(qx, qy, r[1] * 1.75, r[1] * 1.28, v)), PIEL())
        for q, e in ((1, 1.), (-1, .8)): relieve(b, elipse(*polar(qx, qy, v + 90, q * r[1] * .48), r[1] * 1.65 * e, r[1] * .50 * e, v), .9)
        vena(b, [(cx, cy), polar(*polar(cx, cy, v, 20), v + 90, 6 * d), polar(*polar(cx, cy, v, 38), v + 90, -5 * d), (mx, my)], E(), ('idle', 0), 1.4); L.pon(b)
    return alto, bajo
def _mano(l, o):
    d = 1 if l == 'der' else -1; x, y = brazo_pts(l)[2]
    def f(L, k):
        a = ANG[l][1]; P = lambda u, v: polar(*polar(x, y, a, u * 27), a + 90, v * 27)
        def cerrada(m): L.dibuja(funde(.18, elipse(x, y, 29, 28), *[elipse(*P(.72, q), 10.5, 10.5) for q in (-.72, -.24, .24, .72)]), m, contacto=.35); [L.dibuja(elipse(*P(.98, q), 7.2, 7.2), m, contacto=.35) for q in (-.72, -.24, .24, .72)]
        if o == 'guantes': brazal(SEC('metal'), ORO, E())(L, x, y, a, SEC('tela', .55), 27)
        elif o == 'punos': cerrada(PIEL())
        elif o == 'vendas': cerrada(PIEL()); [L.dibuja(capsula(*P(u, -w), *P(u + .14, w), 5), M(226, 214, 190, 'tela'), contacto=.4) for u, w in ((-1.7, .84), (-1.3, .9), (-.9, .96), (-.45, 1.02), (0, 1.04))]
        else: L.dibuja(poligono([P(-1.8, -.86), P(-1.8, .86), P(-.5, 1.1), P(-.5, -1.1)], 10, 2), SEC('metal')); cerrada(SEC('tela', .5)); L.dibuja(poligono([P(-.5, -.9), P(-.5, .9), P(.45, .95), P(.45, -.95)], 8, 2), SEC('metal'), contacto=.4); [L.dibuja(cono(*P(.5, q), a + q * 10, 50, 7), ACERO, contacto=.35) for q in (-.8, -.27, .27, .8)]
    return f
# ---------------------------------------------------------------- armas
def _arma(o):
    def f(L, k):
        izq = o == 'escudo'; x, y = brazo_pts('izq' if izq else 'der')[2]
        if izq:
            e = [(x - 58, y - 74), (x, y - 88), (x + 58, y - 74), (x + 60, y - 6), (x + 34, y + 50), (x, y + 80), (x - 34, y + 50), (x - 60, y - 6)]; L.dibuja(poligono(suave(e), 13, 5), ORO); L.dibuja(poligono(suave([(x + (a - x) * .84, y - 4 + (b - y + 4) * .84) for a, b in e]), 30, 2), PRI('metal'), contacto=.4)
            [L.dibuja(poligono([(x + a * .4 - b * .12, y - 6 + b * .5 + a * .12), (x + a, y - 6 + b), (x + a * .4 + b * .12, y - 6 + b * .5 - a * .12)], 6, 1), ORO, contacto=.35) for a, b in ((0, -62), (0, 66), (-42, 0), (42, 0))]; L.dibuja(elipse(x, y - 6, 23, 23), ORO, contacto=.45); gema(L, x, y - 6, 14, E(), 1.1, HIERRO); [L.dibuja(elipse(x + a, y + b, 4.4, 4.4), HIERRO, contacto=.3) for a, b in ((-46, -58), (46, -58), (-48, 4), (48, 4), (-24, 50), (24, 50))]; return
        ar = ARMA_ANG[o]; L.local(0, 0, x, y, EB); P = lambda l, d=0.: polar(*polar(0, 0, ar, l), ar + 90, d)
        if o == 'espada': espadon(ACERO, ORO, E(), 132, 17, SEC())(L, P, k)
        elif o == 'hacha': hacha(ACERO, SEC(), ORO, E())(L, P, k)
        elif o == 'baculo': baculo(lambda L, x, y, a, k: ([cuerno(L, *polar(x, y, a + 180, 14), a + s * 62, 46, 6.5, ORO, -s * 100) for s in (-1, 1)], gema(L, *polar(x, y, a, 8), 19, E(), 1.1)), SEC(), ORO, 80)(L, P, k)
        else:
            c = [P(-104, -30), P(-74, 6), P(-34, 20), P(0, 10), P(34, 20), P(74, 6), P(104, -30)]; L.dibuja(cadena(c[:4], 5, 9, .2), PRI('metal')); L.dibuja(cadena(c[3:], 9, 5, .2), PRI('metal'), contacto=.3); [L.dibuja(cono(*P(s * 60, 14), math.degrees(math.atan2(P(s, 1)[1] - P(0)[1], P(s, 1)[0] - P(0)[0])), 26, 7), ORO, contacto=.3) for s in (-1, 1)]; L.dibuja(capsula(*P(-16, 12), *P(16, 12), 10), CUERO, contacto=.4)
            capa_luz(L, cadena([P(-104, -30), P(104, -30)], 1.8, 1.8), (255, 255, 240), E(), *P(0, -30), 260, 1., .4); g = math.degrees(math.atan2(P(0, 1)[1] - P(0)[1], P(0, 1)[0] - P(0)[0])); L.dibuja(capsula(*P(0, -34), *P(0, 62), 3.6), CUERO, contacto=.2); L.dibuja(cono(*P(0, 60), g, 34, 11), ACERO, contacto=.2)
        L.local()
    return f
# ---------------------------------------------------------------- cabeza
def cara(ojos_='normales', boca_='neutra'):
    def f(L, k):
        cabeza_(L); m = PIEL(1.32); h = cab_titan(m, None, True)(L, k); x, y = k.hx, k.hy; p = dict(k.p); e, q, lz = dict(normales=(.80, 1., 0), rasgados=(.78, .62, 0), grandes=(.98, 1., 0), furiosos=(1., 1., 1), cerrados=(.80, .05, 0))[ojos_]; p['ojo'] = q; p['enojo'] = .35
        if lz: ojos(h, x, y - 4, 23, p, .95, None, E())
        else: ojos(h, x, y - 4, 24, p, e, None, None, tinta=(38, 22, 20), iris=E(1.5), pupila=(8, 6, 10))
        by = y + 40; t = (34, 14, 14)
        if boca_ == 'grunido': h.boca(x, by, {**p, 'boca': .05}, .95, ancho=25, tinta=(70, 30, 26))
        elif boca_ == 'abierta': h.boca(x, by, {**p, 'boca': .55}, .95, ancho=27, tinta=(70, 30, 26))
        else:
            pts = dict(neutra=[(-22, 1), (-11, 0), (0, 1), (11, 0), (22, 1)], sonrisa=[(-21, 1), (-10, 4), (2, 4), (14, -1), (26, -8)], seria=[(-23, 6), (-12, 1), (0, 0), (12, 1), (23, 6)])[boca_]; linea(h, [(x + a, by + b) for a, b in pts], 2.3, t); [surco(h, [(x - 10, by + 11), (x, by + 13), (x + 10, by + 11)], 1.8, .35)]; boca_ == 'sonrisa' and surco(h, [(x + 29, by - 14), (x + 33, by - 7), (x + 30, by + 1)], 1.8, .5)
        L.pon(h); nariz_(m)(L, k); L.local()
    return f
def ceja(o):
    def f(L, k): cabeza_(L); g = dict(rectas=(1., 0, 1.), pobladas=(1.35, 3, 1.), finas=(.8, -5, 1.))[o]; [L.dibuja(poligono(suave([(k.hx + d * 6, k.hy - 9), (k.hx + d * 16, k.hy - 14 - 6 * g[0]), (k.hx + d * 50, k.hy - 22 - 8 * g[0]), (k.hx + d * 54, k.hy - 22), (k.hx + d * 30, k.hy - 16 + g[1] * .6), (k.hx + d * 9, k.hy - 4 + g[1] * .6)]), 6, 1), PEL(), contacto=.35) for d in (-1, 1)]; L.local()
    return f
def vello(o):
    def f(L, k):
        cabeza_(L); x, y = k.hx, k.hy; big = lambda: [L.dibuja(cadena([(x + d * 1, y + 27), (x + d * 17, y + 28), (x + d * 33, y + 37)], 7.5, 2.6, .3), PEL(), contacto=.4) for d in (-1, 1)]
        if o == 'barba': [L.dibuja(cadena([(x + q * 13, y + 50 - abs(q) ** 1.7 * 5), (x + q * 13, y + 72 - abs(q) ** 1.7 * 6), (x + q * 8, y + 96 - abs(q) * 9)], 13, 2.5, .3), PEL(), contacto=.35) for q in (-4, 4, -3, 3, -2, 2, -1, 1, 0)]; big()
        elif o == 'candado': L.dibuja(poligono(suave([(x - 15, y + 50), (x + 15, y + 50), (x + 12, y + 68), (x, y + 80), (x - 12, y + 68)]), 9, 1), PEL(), contacto=.4); [L.dibuja(cadena([(x + d * 30, y + 34), (x + d * 29, y + 48), (x + d * 13, y + 57)], 4.6, 5), PEL(), contacto=.35) for d in (-1, 1)]; big()
        else: [L.dibuja(cadena([(x + d * 1, y + 28), (x + d * 18, y + 29), (x + d * 38, y + 38), (x + d * 50, y + 30)], 9, 2, .3), PEL(), contacto=.4) for d in (-1, 1)]
        L.local()
    return f
def _casq(L, k, m, dy=0, baja=0):
    x, y = k.hx, k.hy; c = L.pieza(poligono(suave([(x - 59, y + 2 + baja), (x - 65, y - 38), (x - 42, y - 74 + dy), (x, y - 85 + dy), (x + 42, y - 74 + dy), (x + 65, y - 38), (x + 59, y + 2 + baja), (x + 51, y - 22), (x + 30, y - 40), (x, y - 36), (x - 30, y - 40), (x - 51, y - 22)]), 20, 1), m, contacto=.4); [surco(c, [(x + a * .4, y - 82), (x + a, y - 44)], 2.2, .4) for a in (-44, -28, -12, 6, 22, 38)]; L.pon(c)
def pelo_frente(o):
    def f(L, k):
        cabeza_(L); x, y = k.hx, k.hy
        if o == 'rapado':
            c = L.pieza(poligono(suave([(x - 55, y - 8), (x - 56, y - 34), (x - 36, y - 58), (x, y - 65), (x + 36, y - 58), (x + 56, y - 34), (x + 55, y - 8), (x + 48, y - 28), (x + 26, y - 42), (x, y - 38), (x - 26, y - 42), (x - 48, y - 28)]), 40, 1), PEL(), contacto=0)
            c.A *= .82; [linea(c, [(x + d * 60, y - 26 - i * 9), (x + d * 34, y - 40 - i * 9)], 1.5, PIEL()['med'], .8) for d in (1,) for i in (0, 1)]; L.pon(c)
        elif o == 'corto': _casq(L, k, PEL()); [L.dibuja(cadena([(x + a, y - 62 + abs(a) * .35), (x + a * 1.12 + 5, y - 86 + abs(a) * .4), (x + a * 1.2 + 14, y - 104 + abs(a) * .62)], 14, 2, .3), PEL(), contacto=.35) for a in (-52, 52, -34, 36, -16, 20, 2)]; [L.dibuja(cadena([(x + a, y - 58), (x + a + 6, y - 42), (x + a + 14, y - 30)], 11, 2, .3), PEL(), contacto=.35) for a in (-36, -14, 10)]
        elif o == 'rizado': [L.dibuja(elipse(x + r * math.cos(math.radians(a)), y - 24 + r * .92 * math.sin(math.radians(a)), 17, 17), PEL(), contacto=.4) for r, n, i0 in ((64, 12, 0), (48, 10, 9), (30, 7, 0)) for a in [180 + i0 + (180 - 2 * i0) * i / (n - 1) for i in range(n)]]; [L.dibuja(elipse(x + a, y - 46 - abs(a) * -.1, 13, 12), PEL(), contacto=.4) for a in (-42, 42, -22, 22, 0)]
        elif o == 'largo': _casq(L, k, PEL(), -4, 10); [L.dibuja(cadena([(x + d * 8, y - 78), (x + d * 48, y - 52), (x + d * 64, y - 4), (x + d * 58, y + 44), (x + d * 66, y + 84)], 15, 3, .3), PEL(), contacto=.4) for d in (-1, 1)]
        elif o == 'cresta':
            c = L.pieza(poligono(suave([(x - 53, y - 12), (x - 54, y - 34), (x - 34, y - 57), (x, y - 63), (x + 34, y - 57), (x + 54, y - 34), (x + 53, y - 12), (x + 44, y - 36), (x, y - 46), (x - 44, y - 36)]), 40, 1), PEL(), contacto=0); c.A *= .5; L.pon(c); [L.dibuja(cadena([(x + a * .5, y - 52), (x + a, y - 86), (x + a * 1.7, y - 136 + abs(a) * 1.1)], 16, 2, .3), PEL(), contacto=.38) for a in (-26, 26, -14, 14, 0)]
        else: L.dibuja(elipse(x + 4, y - 96, 26, 23), PEL()); c = L.pieza(elipse(x + 4, y - 96, 26, 23), PEL(), contacto=0); [surco(c, [(x - 16 + i * 10, y - 114), (x - 8 + i * 9, y - 80)], 1.8, .5) for i in range(4)]; L.pon(c); _casq(L, k, PEL(), 4); L.dibuja(capsula(x - 13, y - 79, x + 19, y - 79, 6.5), ORO, contacto=.45)
        L.local()
    return f
def pelo_atras(o):
    def f(L, k):
        cabeza_(L); x, y = k.hx, k.hy
        if o == 'largo': [L.dibuja(cadena([(x + d * a, y - 40), (x + d * (a + 22), y + 34), (x + d * (a + 30), y + 92), (x + d * (a + 22 + 8 * (i % 2)), y + 142 - i * 10)], 24, 3, .3), PEL(.85), contacto=.35) for i, a in enumerate((8, 22, 36, 50)) for d in (-1, 1)]
        else: [L.dibuja(cadena([(x + 6, y - 60), (x + 44 + i * 10, y - 70 + i * 16), (x + 84 + i * 9, y - 18 + i * 24), (x + 92 + i * 4, y + 44 + i * 20)], 15, 2.4, .3), PEL(.85), contacto=.35) for i in range(3)]
        L.local()
    return f
def tocado(o):
    def f(L, k):
        cabeza_(L); x, y = k.hx, k.hy
        if o == 'corona': corona_(ORO, E(), 7, 54, -40, 58)(L, k)
        elif o == 'bandana': L.dibuja(cadena([(x - 60, y - 30), (x, y - 43), (x + 60, y - 30)], 12, 12), PRI(), contacto=.45); c = L.pieza(poligono(rombo(x, y - 42, 17, 12), 6, 1), ORO, contacto=.4); L.pon(c); gema(L, x, y - 42, 6, E(), 1.)
        elif o == 'casco':
            m = PRI('metal'); [L.dibuja(cadena([(x, y - 70), (x + a, y - 104), (x + a * 1.9, y - 134 + abs(a) * .7)], 14, 3, .3), SEC(), contacto=.35) for a in (-34, 34, -18, 18, 0)]
            c = L.pieza(poligono(suave([(x - 66, y - 12), (x - 66, y - 46), (x - 42, y - 78), (x, y - 88), (x + 42, y - 78), (x + 66, y - 46), (x + 66, y - 12), (x + 42, y - 26), (x, y - 32), (x - 42, y - 26)]), 26, 2), m, contacto=.45); L.pon(c)
            [L.dibuja(poligono(suave([(x + d * 47, y - 20), (x + d * 68, y - 16), (x + d * 66, y + 26), (x + d * 48, y + 58), (x + d * 34, y + 50), (x + d * 44, y + 16)]), 11, 1), m, contacto=.45) for d in (-1, 1)]; L.dibuja(cadena([(x - 64, y - 18), (x - 30, y - 30), (x, y - 34), (x + 30, y - 30), (x + 64, y - 18)], 6, 6), ORO, contacto=.45); L.dibuja(poligono([(x - 8, y - 84), (x + 8, y - 84), (x + 7, y - 8), (x, y + 8), (x - 7, y - 8)], 7, 1), ORO, contacto=.45); [cuerno(L, x + d * 56, y - 44, _a(d, -24), 70, 14, OSA, -58 * d) for d in (-1, 1)]; gema(L, x, y - 48, 9, E(), 1.1, ORO)
        else:
            m = PRI(); q = L.pieza(poligono(suave([(x - 62, y + 60), (x - 78, y + 6), (x - 70, y - 52), (x - 30, y - 92), (x + 6, y - 112), (x + 34, y - 90), (x + 70, y - 52), (x + 78, y + 6), (x + 62, y + 60), (x + 50, y + 50), (x + 58, y + 4), (x + 48, y - 36), (x, y - 52), (x - 48, y - 36), (x - 58, y + 4), (x - 50, y + 50)]), 20, 2), m, contacto=.6); L.pon(q); L.dibuja(cadena([(x - 50, y + 50), (x - 58, y + 4), (x - 48, y - 36), (x, y - 52), (x + 48, y - 36), (x + 58, y + 4), (x + 50, y + 50)], 4, 4), ORO, contacto=.35)
        L.local()
    return f
def capucha_atras(L, k): cabeza_(L); L.dibuja(funde(.35, elipse(k.hx, k.hy - 6, 74, 78), elipse(k.hx, k.hy + 56, 88, 34)), PRI('tela', .5)); L.local()
# ---------------------------------------------------------------- la guerrera
def _tronco_f(L, k, m, trap=None, pinta=None, energia=True):
    y0 = HOM; L.dibuja(funde(.4, capsula(256, y0 + 20, 256, y0 - 40, 24, 18), *[capsula(256 + d * 10, y0 + 4, 256 + d * S * .74, y0 + 12, 13, 15) for d in (-1, 1)]), trap or PIEL())
    b = L.pieza(funde(.30, *[elipse(256 + d * S * .40, y0 + 34, S * .60, 40) for d in (-1, 1)], capsula(256, y0 + 50, 256, y0 + 96, W * .92, W * .58), capsula(256, y0 + 96, 256, y0 + 124, W * .58, W * .96)), m)
    for d in (-1, 1):
        relieve(b, elipse(256 + d * S * .30, y0 + 50, S * .29, 29, d * 8), 1.15); relieve(b, elipse(256 + d * S * .56, y0 + 14, S * .30, 13, d * 14), .7)
        for i in range(3): relieve(b, elipse(256 + d * W * .19, y0 + 88 + i * 18, W * .17, 9), .62)
        for i in range(2): relieve(b, elipse(256 + d * W * (.52 - i * .02), y0 + 92 + i * 17, W * .12, 9, d * -28), .55)
    if energia: [vena(b, [(256 + d * S * .66, y0 + 4), (256 + d * S * .50, y0 + 20), (256 + d * S * .56, y0 + 40)], E(), ('idle', 0), 1.3) for d in (-1, 1)]; [vena(b, [(256 + d * W * .66, y0 + 84), (256 + d * W * .46, y0 + 102), (256 + d * W * .54, y0 + 124)], E(), ('idle', 0), 1.3) for d in (-1, 1)]
    pinta and pinta(b); L.pon(b)
def _top(L, m, borde):
    """Top de combate cruzado: cubre y sujeta."""
    [L.dibuja(cadena([(256 + d * 26, 330), (256 + d * 62, 276), (256 + d * 58, 252)], 9, 8), m, contacto=.35) for d in (-1, 1)]
    c = L.pieza(poligono(suave([(188, 282), (216, 276), (256, 288), (296, 276), (324, 282), (322, 316), (296, 334), (256, 338), (216, 334), (190, 316)]), 20, 1), m, contacto=.45); [relieve(c, elipse(256 + d * 33, 306, 32, 25, d * 8), .9) for d in (-1, 1)]; L.pon(c)
    L.dibuja(cadena([(192, 328), (222, 342), (256, 345), (290, 342), (320, 328)], 6, 6), borde, contacto=.4)
def tf_descubierto(L, k): _tronco_f(L, k, PIEL()); torso_(L); _top(L, PRI(), SEC()); gema(L, 256, 345, 9, E(), 1., ORO); L.local()
def tf_camiseta(L, k): _tronco_f(L, k, PRI(), PIEL(), lambda b: [linea(b, [(256 + d * W * .96, HOM + 40), (256 + d * W * .66, HOM + 92), (256 + d * W * .84, HOM + 144)], 5, SEC()['med'], .95) for d in (-1, 1)], False); torso_(L); L.dibuja(cadena([(212, 262), (232, 278), (256, 284), (280, 278), (300, 262)], 5, 5), SEC(), contacto=.4); L.dibuja(poligono(rombo(256, 352, 15, 17), 7, 1), SEC('metal'), contacto=.4); gema(L, 256, 352, 7, E(), 1.); L.local()
def tf_chaleco(L, k):
    _tronco_f(L, k, PIEL()); torso_(L); _top(L, SEC(), CUERO)
    for d in (-1, 1): L.dibuja(poligono(suave([(256 + d * 50, 254), (256 + d * 80, 264), (256 + d * 78, 306), (256 + d * 56, 350), (256 + d * 66, 398), (256 + d * 34, 402), (256 + d * 36, 346), (256 + d * 58, 306)]), 11, 1), PRI(), contacto=.45); L.dibuja(cadena([(256 + d * 51, 256), (256 + d * 59, 306), (256 + d * 37, 346), (256 + d * 35, 400)], 3, 3), ORO, contacto=.3); [L.dibuja(elipse(256 + d * (54 - i * 3), 346 + i * 18, 4.2, 4.2), ORO, contacto=.3) for i in range(3)]
    L.local()
def tf_armadura(L, k):
    _tronco_f(L, k, SEC('tela', .55), SEC('tela', .55), None, False); torso_(L); m = PRI('metal')
    for i in range(3): y = 340 + i * 17; w = (40, 35, 40)[i]; L.dibuja(poligono(suave([(256 - w, y - 5), (256, y + 1), (256 + w, y - 5), (256 + w - 2, y + 13), (256, y + 20), (256 - w + 2, y + 13)]), 8, 1), m, contacto=.4)
    c = L.pieza(poligono(suave([(190, 268), (226, 260), (256, 272), (286, 260), (322, 268), (326, 304), (302, 332), (256, 346), (210, 332), (186, 304)]), 22, 1), m, contacto=.45); [relieve(c, elipse(256 + d * 34, 300, 34, 27, d * 8), .9) for d in (-1, 1)]; surco(c, [(256, 276), (256, 342)], 2.6, .5); L.pon(c)
    [L.dibuja(cadena([(256 + d * 68, 302), (256 + d * 47, 331), (256 + d * 2, 346)], 4.4, 4.4), ORO, contacto=.35) for d in (-1, 1)]; L.dibuja(cadena([(196, 262), (228, 266), (256, 280), (284, 266), (316, 262)], 7, 7), ORO, contacto=.45); [L.dibuja(poligono([(256 + d * 8, 292), (256 + d * 46, 280), (256 + d * 38, 292), (256 + d * 52, 296), (256 + d * 10, 306)], 6, 1), ORO, contacto=.3) for d in (-1, 1)]; gema(L, 256, 298, 13, E(), 1., ORO); L.local()
def tf_tunica(L, k):
    _tronco_f(L, k, PRI(), PIEL(), None, False); torso_(L)
    for d in (-1, 1): L.dibuja(poligono(suave([(256 + d * 40, 254), (256 + d * 66, 260), (256 + d * 58, 306), (256 - d * 2, 350), (256 - d * 10, 330), (256 + d * 24, 298)]), 9, 1), PRI('tela', .85), contacto=.4); L.dibuja(cadena([(256 + d * 40, 256), (256 + d * 25, 298), (256 - d * 8, 332)], 3.4, 3.4), ORO, contacto=.35)
    L.dibuja(cadena([(206, 352), (256, 362), (306, 352)], 10, 10), SEC(), contacto=.45); [L.dibuja(poligono(suave([(256 + d * 6, 366), (256 + d * 30, 362), (256 + d * 26, 428), (256 + d * 8, 434)]), 8, 1), SEC(), contacto=.4) for d in (-1, 1)]; gema(L, 256, 360, 13, E(), 1., ORO); L.local()
def cab_guerrera(m):
    def f(L, k):
        x, y = k.hx, k.hy; [L.dibuja(elipse(x + d * 49, y + 6, 6, 12, d * 14), m) for d in (-1, 1)]; [gema(L, x + d * 51, y + 24, 5, E(), 1., ORO) for d in (-1, 1)]
        h = L.pieza(poligono(suave([(x, y - 65), (x + 32, y - 56), (x + 50, y - 30), (x + 51, y - 2), (x + 44, y + 24), (x + 27, y + 44), (x + 8, y + 56), (x - 8, y + 56), (x - 27, y + 44), (x - 44, y + 24), (x - 51, y - 2), (x - 50, y - 30), (x - 32, y - 56)]), 34, 2), m, volumen=.8)
        for d in (-1, 1): h.C *= (1 + .16 * ss(1.4, .3, np.hypot((h.X - x - d * 27) / 17, (h.Y - y - 21) / 11)))[..., None]; h.mezcla(m['med'] * f32((1.25, .62, .55)), .30 * ss(1.3, .2, np.hypot((h.X - x - d * 31) / 15, (h.Y - y - 22) / 9)))
        return h
    return f
def ojo_f(h, ex, ey, d, w, a, tilt, q, luz):
    """Ojo almendrado con iris redondo, delineado y pestanas."""
    t = f32((22, 9, 12)); u = np.clip((h.X - ex) / w * d, -1, 1); cur = np.sqrt(1 - u * u); eje = ey - tilt * u; sup = eje - a * q * cur ** .8 * (1 + .18 * u); inf = eje + a * .66 * q * cur ** .9; den = np.abs(h.X - ex) < w
    h.mezcla(h.C * .62, .6 * ss(1.25, .7, np.hypot((h.X - ex - d * 2) / (w * 1.15), (h.Y - ey + a * .7) / (a * 1.3))))      # sombra de parpado
    if q > .2:
        M = np.minimum(c01(h.Y - sup + .5), c01(inf - h.Y + .5)) * den; h.mezcla((238, 230, 226), M); h.mezcla((150, 132, 140), M * .55 * ss(a * .9, 0, h.Y - sup)); ri = a * .92; D = np.hypot(h.X - ex + d * .8, h.Y - ey + .6)
        if luz: h.mezcla(f32(E(1.)), M); h.mezcla((255, 250, 246), M * .75 * ss(ri * .9, ri * .1, D))
        else:
            h.mezcla(f32(E(.28)), M * c01(ri - D + .5)); h.mezcla(f32(E(1.05)), M * c01(ri * .84 - D + .5)); h.mezcla(f32(E(.45)), M * .7 * ss(ri * .5, -ri * .6, h.Y - ey) * c01(ri * .84 - D + .5)); h.mezcla((10, 6, 10), M * c01(ri * .42 - D + .5)); h.mezcla((255, 255, 255), h.disco(ex - 3.2, ey - 3.6, 2.5) * M)
    P_ = [(ex + d * w * v, ey - tilt * v - a * q * max(0, 1 - v * v) ** .4 * (1 + .18 * v)) for v in (-1, -.72, -.35, .05, .45, .8, 1)]
    linea(h, P_, 1.7, t); linea(h, P_[3:], 2.7, t); linea(h, [P_[-2], P_[-1], (ex + d * (w + 8), ey - tilt - 7)], 2.1, t); linea(h, [P_[4], (ex + d * (w * .72 + 5), ey - tilt - a * q - 6)], 1.2, t); linea(h, [P_[5], (ex + d * (w + 5), ey - tilt - a * q * .5 - 7)], 1.3, t)
    q > .2 and linea(h, [(ex + d * w * v, ey - tilt * v + a * .66 * q * max(0, 1 - v * v) ** .45) for v in (-.3, .2, .6, .92)], .9, t, .7)
def cara_f(ojos_='normales', boca_='neutra'):
    def f(L, k):
        cabeza_(L); m = PIEL(1.38); h = cab_guerrera(m)(L, k); x, y = k.hx, k.hy; p = dict(k.p); w, a, tl, q, lz = dict(normales=(15.5, 11.5, 2.5, 1., 0), rasgados=(17.5, 10, 4.5, .82, 0), grandes=(17, 14, 1.5, 1., 0), furiosos=(16.5, 11, 4.5, .9, 1), cerrados=(15.5, 11.5, 0, .05, 0))[ojos_]; t = (34, 12, 16)
        for d in (-1, 1): ojo_f(h, x + d * 23, y + 1, d, w, a, tl, q, lz)
        for d in (-1, 1): linea(h, [(x + d * 5.5, y + 20), (x + d * 3, y + 22)], 1.5, m['med'] * .35, .8)                       # nariz pequena
        h.C *= (1 + .20 * ss(1.2, .2, np.hypot((h.X - x) / 4, (h.Y - y - 11) / 11)))[..., None]; surco(h, [(x - 5, y + 23), (x, y + 24.5), (x + 5, y + 23)], 1.5, .35); by = y + 36
        if boca_ in ('grunido', 'abierta'):
            ab = 5 if boca_ == 'grunido' else 12; an = 14; lab = f32((206, 58, 74)); poli(h, suave([(x - an - 3, by), (x - 6, by - 6), (x, by - 4), (x + 6, by - 6), (x + an + 3, by), (x + 8, by + ab + 5), (x - 8, by + ab + 5)]), lab * .8, .95); poli(h, suave([(x - an, by), (x, by - 1.5), (x + an, by), (x + 7, by + ab), (x - 7, by + ab)]), (52, 10, 18), 1.); poli(h, [(x - an + 3, by - .5), (x + an - 3, by - .5), (x + an - 6, by + 3.4), (x - an + 6, by + 3.4)], (250, 246, 238), 1.)
            if ab < 8: poli(h, [(x - 8, by + ab), (x + 8, by + ab), (x + 9, by + 3), (x - 9, by + 3)], (238, 232, 224), 1.); linea(h, [(x - 11, by + 3.2), (x + 11, by + 3.2)], .8, t)
        else:
            c = dict(neutra=0, sonrisa=-3.5, seria=2)[boca_]; an = 14.5 + 2 * (c < 0); lab = f32((214, 62, 78)) * .72 + m['med'] * .28
            poli(h, suave([(x - an, by + c), (x - 6, by - 5.5), (x, by - 3.5), (x + 6, by - 5.5), (x + an, by + c), (x, by + 1.5)]), lab * .82, 1.); poli(h, suave([(x - an + 1, by + c + .6), (x, by + 1), (x + an - 1, by + c + .6), (x + 7, by + 8.5), (x - 7, by + 8.5)]), lab * 1.1, 1.); linea(h, [(x - an - 1, by + c), (x - 6, by + .6), (x, by + 1.4), (x + 6, by + .6), (x + an + 1, by + c)], 1.2, t); brilla(h, x + 3, by + 4.5, 3.6, (255, 225, 225), .4)
        L.pon(h); L.local()
    return f
def _fleco(L, x, y, q=1.):
    """Raya al lado y mechones que enmarcan la cara."""
    for i in range(3): L.dibuja(cadena([(x + 15 - i * 3, y - 74 + i * 4), (x - 16 - i * 3, y - 66 + i * 9), (x - 40 - i * 3, y - 42 + i * 8), (x - 54 + i * 3, y - 14 + i * 7)], 14, 4 - i, .3), PEL(1 + .10 * i), contacto=.35)
    for i in range(2): L.dibuja(cadena([(x + 15, y - 74 + i * 5), (x + 38 - i * 3, y - 60 + i * 9), (x + 53 - i * 2, y - 32 + i * 8), (x + 55 - i * 2, y + 2 + i * 6)], 13, 4 - i, .3), PEL(1 + .10 * i), contacto=.35)
def f_largo(L, k):
    cabeza_(L); x, y = k.hx, k.hy; _casq(L, k, PEL(), 0, 4)
    for d in (-1, 1):
        for i, (a, l) in enumerate(((60, 178), (52, 196), (66, 160))): L.dibuja(cadena([(x + d * 50, y - 44), (x + d * (a + 2), y - 2), (x + d * (a - 6), y + l * .28), (x + d * (a + 8), y + l * .54), (x + d * (a - 3), y + l * .80), (x + d * (a + 5), y + l)], 13 - i, 2, .3), PEL(1 + .08 * i), contacto=.35)
    _fleco(L, x, y); L.local()
def f_corto(L, k):
    cabeza_(L); x, y = k.hx, k.hy; _casq(L, k, PEL(), 0, 4); [L.dibuja(cadena([(x + d * 46, y - 50), (x + d * (62 - i * 4), y - 10), (x + d * (62 - i * 5), y + 26), (x + d * (46 - i * 6), y + 50 - i * 5)], 15, 3, .3), PEL(1 + .06 * i), contacto=.35) for d in (-1, 1) for i in range(3)]; _fleco(L, x, y); L.local()
def f_rizado(L, k):
    cabeza_(L); x, y = k.hx, k.hy; pelo_frente('rizado')(L, k); cabeza_(L)
    for i in range(6):
        for d in (-1, 1): L.dibuja(elipse(x + d * (68 + 7 * math.sin(i * 1.4)), y - 14 + i * 21, 18, 17), PEL(), contacto=.4); L.dibuja(elipse(x + d * (56 + 5 * math.cos(i * 1.7)), y + 4 + i * 21, 13, 13), PEL(1.08), contacto=.4) if i > 1 else None
    L.local()
def f_melena(L, k): cabeza_(L); x, y = k.hx, k.hy; L.dibuja(funde(.35, elipse(x, y - 10, 64, 66), capsula(x - 30, y + 60, x + 30, y + 60, 40)), PEL(.55)); L.local()
def peinado_f(o):
    def f(L, k):
        cabeza_(L); x, y = k.hx, k.hy; _casq(L, k, PEL(), 0, 4); _fleco(L, x, y)
        if o == 'coleta': L.dibuja(capsula(x - 15, y - 90, x + 15, y - 90, 9), ORO, contacto=.45); [L.dibuja(cadena([(x + d * 50, y - 30), (x + d * 58, y + 10), (x + d * 52, y + 44), (x + d * 57, y + 74)], 7, 1.6, .3), PEL(1.08), contacto=.35) for d in (-1, 1)]
        else: L.dibuja(cadena([(x - 48, y - 44), (x - 60, y - 6), (x - 58, y + 34)], 13, 12, .3), PEL(), contacto=.35); L.dibuja(cadena([(x + 50, y - 34), (x + 58, y + 8), (x + 52, y + 44)], 7, 1.6, .3), PEL(1.08), contacto=.35)
        L.local()
    return f
def trenza_frente(L, k):
    cabeza_(L); x, y = k.hx, k.hy
    for i, (a, b) in enumerate([(x - 56, y + 40), (x - 58, y + 64), (x - 58, y + 88), (x - 56, y + 111), (x - 53, y + 133), (x - 50, y + 153)]): r = 16.5 - i * 1.3; [L.dibuja(elipse(a + d * 6.5, b + 5 * (d > 0), r * .82, r * 1.15, d * -32), PEL(), contacto=.42) for d in (-1, 1)]
    L.dibuja(capsula(x - 58, y + 170, x - 40, y + 170, 6), ORO, contacto=.45); L.dibuja(cono(x - 49, y + 174, 90, 30, 9), PEL(), contacto=.4); L.local()
def ceja_f(o):
    def f(L, k): cabeza_(L); g = dict(rectas=(.8, 2), pobladas=(1.15, 4), finas=(.5, 6))[o]; [L.dibuja(poligono(suave([(k.hx + d * 8, k.hy - 17), (k.hx + d * 10, k.hy - 17 - 6 * g[0]), (k.hx + d * 31, k.hy - 22 - g[1] - 4 * g[0]), (k.hx + d * 46, k.hy - 17 - g[1] * .4), (k.hx + d * 30, k.hy - 21 - g[1] + 3 * g[0])]), 3, 1), PEL(), contacto=.2) for d in (-1, 1)]; L.local()
    return f
def peinado_atras_f(o):
    def f(L, k):
        cabeza_(L); x, y = k.hx, k.hy
        if o == 'coleta': [L.dibuja(cadena([(x + a * .3, y - 88), (x + 30 + a, y - 128 + abs(a) * .5), (x + 84 + a, y - 96 + a * .6), (x + 104 + a * .6, y - 20 + a), (x + 88 + a, y + 70 + a)], 22, 3, .3), PEL(.88), contacto=.35) for a in (-16, 14, 0)]
        else:
            L.dibuja(funde(.3, elipse(x, y - 6, 60, 62)), PEL(.7))
        L.local()
    return f
# ---------------------------------------------------------------- lo que solo tiene el Reflejo
def espejo_roto(L, k):
    """Halo de cristales de un espejo hecho anicos."""
    R = np.random.RandomState(11); V = M(150, 160, 186, 'gel')
    for i in range(18):
        a = -205 + 230 * i / 17; r = 118 + 26 * (i % 2) + R.uniform(-6, 12); x, y = polar(256, 176, a, r); l = 46 + 26 * (i % 3) * .7; p = [polar(*polar(x, y, a, q * l), a + 90, w) for q, w in ((-.5, -5), (-.1, -13 - 5 * (i % 2)), (.62, 0), (.05, 10), (-.42, 7))]; c = L.pieza(poligono(p, 6, .6), V, contacto=.2); linea(c, [p[0], p[2]], 1.4, (255, 250, 252), .8); brilla(c, *p[1], 18, E(), .7); L.pon(c); capa_luz(L, cadena([p[1], p[2], p[3]], 1.5, 1.5), (255, 240, 240), E(), *p[2], 60, .9, .4)
def grieta_cara(L, k):
    cabeza_(L); x, y = k.hx, k.hy
    for q in ([(30, -62), (22, -40), (34, -24), (26, -4), (40, 14), (30, 32), (38, 50)], [(34, -24), (52, -18)], [(40, 14), (54, 22)], [(26, -4), (10, 4)]): p = [(x + a, y + b) for a, b in q]; capa_luz(L, cadena(p, 4.5, 3), E(), E(), *p[0], 200, .5, 1.); capa_luz(L, cadena(p, 1.9, 1.2), (255, 245, 240), E(), *p[0], 220, 1., .4)
    L.local()
def grieta_pecho(L, k):
    torso_(L)
    for q in ([(6, 262), (-6, 284), (10, 302), (-4, 326), (8, 348), (-2, 372)], [(10, 302), (36, 296), (54, 306)], [(-4, 326), (-34, 334), (-50, 324)], [(-6, 284), (-34, 278), (-58, 290)]): p = [(256 + a, b) for a, b in q]; capa_luz(L, cadena(p, 6, 4), E(), E(), *p[0], 300, .5, 1.); capa_luz(L, cadena(p, 2.4, 1.4), (255, 245, 240), E(), *p[0], 260, 1., .4)
    L.local()

A = lambda *t: t
PIEZAS = {'espalda/tunica': (espalda_tunica, A('principal', 'secundario')), 'espalda/armadura': (espalda_armadura, A('secundario')), 'reflejo/espejo': (espejo_roto, A('ojos')), 'reflejo/cara': (grieta_cara, A('ojos')), 'reflejo/pecho': (grieta_pecho, A('ojos')), 'cabeza_atras/capucha': (capucha_atras, A('principal')),
    **{f'piernas/{o}': (f, A('piel', 'secundario', 'principal', 'ojos')) for o, f in dict(pantalon=p_pantalon, botas=p_botas, short=p_short, falda=p_falda).items()}, **{f'cinto/{o}': (cinto_de(o), A('secundario', 'principal', 'ojos')) for o in ('pantalon', 'botas', 'short', 'falda')},
    **{f'torso/{o}': (f, A('piel', 'principal', 'secundario', 'ojos')) for o, f in dict(armadura=t_armadura, chaleco=t_chaleco, camiseta=t_camiseta, tunica=t_tunica, descubierto=t_descubierto).items()}, **{f'hombros/{o}': (f, A('principal', 'secundario', 'ojos')) for o, f in dict(armadura=h_armadura, chaleco=h_chaleco, camiseta=h_camiseta, tunica=h_tunica, descubierto=h_descubierto).items()},
    **{f'{n}/{l}': (_brazo(l)[i], A('piel', 'ojos')) for l in ('der', 'izq') for i, n in enumerate(('brazo', 'antebrazo'))}, **{f'mano_{l}/{o}': (_mano(l, o), A('piel', 'secundario', 'ojos')) for l in ('der', 'izq') for o in ('guantes', 'punos', 'garras', 'vendas')},
    **{f'arma/{o}': (_arma(o), A('principal', 'secundario', 'ojos')) for o in ('espada', 'hacha', 'baculo', 'escudo', 'arco')}, 'cara/base': (cara(), A('piel', 'ojos')),
    **{f'ojos/{o}': (cara(o), A('piel', 'ojos')) for o in ('normales', 'rasgados', 'grandes', 'furiosos', 'cerrados')}, **{f'boca/{o}': (cara('normales', o), A('piel')) for o in ('neutra', 'sonrisa', 'seria', 'grunido', 'abierta')},
    **{f'cejas/{o}': (ceja(o), A('cabello')) for o in ('rectas', 'pobladas', 'finas')}, **{f'vello/{o}': (vello(o), A('cabello')) for o in ('barba', 'candado', 'bigote')}, **{f'cabello/{o}': (pelo_frente(o), A('cabello', 'piel')) for o in ('corto', 'rizado', 'largo', 'cresta', 'recogido', 'rapado')}, **{f'cabello_atras/{o}': (pelo_atras(o), A('cabello')) for o in ('largo', 'recogido')},
    **{f'cabeza/{o}': (tocado(o), A('principal', 'secundario', 'ojos')) for o in ('casco', 'corona', 'bandana', 'capucha')}}
def _cab(x, y): return 256 + (x - 256) * CAB, CUE + (y - 286) * CAB * 1.06
def _finas(f):
    def g(L, k):
        RP[0] = .84
        try: f(L, k)
        finally: RP[0] = 1.
    return g
PIEZAS.update({**{f'f_piernas/{o}': (_finas(f), A('piel', 'secundario', 'principal', 'ojos')) for o, f in dict(pantalon=p_pantalon, botas=p_botas, short=p_short, falda=p_falda).items()}, **{f'f_cabello/{o}': (f, A('cabello')) for o, f in dict(largo=f_largo, corto=f_corto, rizado=f_rizado).items()}, **{f'f_cabello_atras/{o}': (f_melena, A('cabello')) for o in ('corto', 'rizado')},
    'trenza/frente': (trenza_frente, A('cabello')), **{f'f_cejas/{o}': (ceja_f(o), A('cabello')) for o in ('rectas', 'pobladas', 'finas')}, **{f'f_torso/{o}': (f, A('piel', 'principal', 'secundario', 'ojos')) for o, f in dict(armadura=tf_armadura, chaleco=tf_chaleco, camiseta=tf_camiseta, tunica=tf_tunica, descubierto=tf_descubierto).items()}, 'f_cara/base': (cara_f(), A('piel', 'ojos')),
    **{f'f_ojos/{o}': (cara_f(o), A('piel', 'ojos')) for o in ('normales', 'rasgados', 'grandes', 'furiosos', 'cerrados')}, **{f'f_boca/{o}': (cara_f('normales', o), A('piel')) for o in ('neutra', 'sonrisa', 'seria', 'grunido', 'abierta')},
    **{f'cabello/{o}': (peinado_f(o), A('cabello')) for o in ('trenza', 'coleta')}, **{f'cabello_atras/{o}': (peinado_atras_f(o), A('cabello')) for o in ('trenza', 'coleta')}})
PARCHE = {'ojos': (*_cab(196, 180), *_cab(316, 238)), 'boca': (*_cab(214, 249), *_cab(300, 292))}   # zona de la cara que cambia

def genera(a):
    n, dest = a; f, tintes = PIEZAS[n]; motor.VARIANTE = ''; motor.AJUSTE = 512 / 720; motor.MOMENTO = ('idle', 0.); q = lambda z: z.reshape(720, 2, 720, 2, -1).mean((1, 3))
    def r(t=None): VAL.update({k: BASE if k == t else 0. for k in TINTES}); L = Hoja(); f(L, nk(L)); return q(L.rgb), q(L.a)[..., 0], q(L.sh)[..., 0]
    F, al, sh = r(); mapas = {}
    for t in tintes:
        d = (r(t)[0] - F).mean(2) / BASE
        if np.abs(d).max() > .02: mapas[t] = d
    u = np.maximum(al, 1e-3); F = np.clip(F / u[..., None], 0, 255); s = np.clip(1 - sh, 0, 1) * (1 - al); ve = (al > .004) | (s > .01)
    if n.split('/')[0].removeprefix('f_') in PARCHE: x0, y0, x1, y1 = (int(round(v + m)) for v, m in zip(PARCHE[n.split('/')[0].removeprefix('f_')], (104, 175.5) * 2))
    else: y, x = np.where(ve); x0, y0, x1, y1 = x.min(), y.min(), x.max() + 1, y.max() + 1
    c = (slice(y0, y1), slice(x0, x1)); g = lambda z: (np.clip(z[c], 0, 1) * 255).round().astype(np.uint8); z0 = np.zeros((y1 - y0, x1 - x0), np.uint8); vis = (al > .004)[c]
    can = [g(al), g(s)] + [g(m / u) * vis for m in mapas.values()]; can += [z0] * (-len(can) % 3); hoja = np.concatenate([F[c].round().astype(np.uint8) * vis[..., None]] + [np.dstack(can[i:i + 3]) for i in range(0, len(can), 3)], 0)
    p = dest / (n.replace('/', '_') + '.webp'); Image.fromarray(hoja).save(p, lossless=True, quality=70, method=5); return n, dict(x=int(x0) - 104, y=int(y0) - 175.5, w=int(x1 - x0), h=int(y1 - y0), mapas=list(mapas)), p.stat().st_size
if __name__ == '__main__':
    from crear import Pool, libres, Image

    dest = Path(sys.argv[1]); dest.mkdir(parents=True, exist_ok=True); solo = sys.argv[2:]; j = dest / 'piezas.json'; D = json.loads(j.read_text()) if solo and j.exists() else dict(piezas={})
    with Pool(5) as p: R = p.map(genera, [(n, dest) for n in PIEZAS if not solo or any(n.startswith(s) for s in solo)], chunksize=1)
    D['piezas'].update({n: d for n, d, _ in R}); D.update(codo={l: brazo_pts(l) for l in ('der', 'izq')}, ang=ANG, arma_ang=ARMA_ANG, cuello=(256, CUE), suelo=motor.SUELO, alto=355.); j.write_text(json.dumps(D)); print(len(R), 'piezas', sum(s for *_, s in R) // 1024, 'KB')
else: from PIL import Image
