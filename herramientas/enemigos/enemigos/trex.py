"""Tiranosaurio, nivel 7: bestia de guerra, de perfil y al acecho; embiste con la mandibula."""
from cuerpos import *
ACTUAL, NOMBRE = 'trex', 'T-Rex'; PALETAS = {}
PIEL, PIEL2, VIENTRE, GARRA, DIENTE = M(88, 116, 62), osc(M(88, 116, 62), .72), M(158, 152, 104), material((190, 176, 140), 'hueso'), material((232, 220, 180), 'hueso')
def pose_de(anim, t):
    p = pose(anim, t); p['lag'] *= .45
    if anim == 'death': p.update(giro=kf(t, (.42, 0), (.60, -9), (.98, 13), (1.10, 11)), est=p['est'] * kf(t, (.55, 1), (.98, .62), (1.06, .70), (1.16, .64)), alto_y=-10 * kf(t, (.6, 0), (1., 1)), golpe=kf(t, (.5, 0), (1., .7)))
    return p
HIE, HUE, LAVA, CUER = Me(84, 84, 98), M(214, 200, 162, 'hueso'), (255, 130, 26), T_(92, 54, 34)
def _pata(L, x, m, paso, e=1.):
    rx, ry = x + 34 + paso, 338; tx, ty = x - 14 + paso * .5, 384; fx, fy = x + 12 + paso, 418
    c = L.pieza(funde(.3, capsula(rx, ry, tx, ty, 30 * e, 18 * e), elipse((rx * 2 + tx) / 3 - 5, (ry * 2 + ty) / 3, 31 * e, 27 * e, -50), capsula(tx, ty, fx, fy - 2, 18 * e, 17 * e), capsula(fx - 4, fy, fx + 38, 422, 16 * e, 9)), m)
    if c: relieve(c, elipse((rx * 2 + tx) / 3 - 14, (ry * 2 + ty) / 3 - 2, 13 * e, 27 * e, 38), .9); relieve(c, elipse(rx, ry - 2, 17 * e, 14 * e), .8); escamas(c, fx - 20, 388, fx + 40, 430, 10, .3); L.pon(c)
    c = L.pieza(funde(.3, elipse(x, 290, 56 * e, 68 * e, -18), capsula(x + 6, 300, rx, ry, 46 * e, 30 * e)), m)
    if c: relieve(c, elipse(x + 16, 300, 25 * e, 54 * e, -26), .8); relieve(c, elipse(x - 22, 304, 18 * e, 46 * e, -22), .7); vena(c, [(x - 34, 318), (x - 20, 332), (x - 4, 328), (x + 12, 344)], LAVA, __import__('motor').MOMENTO, 2.); L.pon(c)
    for i in range(3): L.dibuja(cono(fx + 10 + i * 14, 423 - (i == 1) * 2, 14, 31, 8.5), GARRA, contacto=.25)
def dibuja(p, px, ss_):
    import motor
    anim, t = motor.MOMENTO; r, g, col = p['resp'], p['golpe'], p['cola']; L = Lienzo(p, 290., 150., px, ss_); ab = p['boca']
    av = 26 * max(g, 0) - 20 * max(-g, 0); X = 226 + av * .5; B = 246 - 2.5 * r + 8 * max(-g, 0); caida = plegada(p, -1)
    _pata(L, X + 46, PIEL2, 6 * g, .92)
    cola = [(X - 40, B + 14), (X - 96, B + 6 + 4 * col), (X - 144, B - 8 + 12 * col), (X - 178 * (.6 + .4 * caida), B - 34 + 20 * col)]
    c = L.pieza(funde(.5, cadena(cola, 46, 5, .5), elipse(X - 6, B + 14, 88, 66), elipse(X + 58, B - 4, 60, 56), capsula(X + 78, B - 20, X + 104 + av * .5, B - 72, 46, 35)), PIEL)
    if c:
        mancha(c, X + 74, B + 44, 74, 30, VIENTRE['med'], .55, .5); mancha(c, X - 2, B + 74, 70, 20, VIENTRE['med'], .4, .6)
        for i in range(11): q = i / 10; x0 = X + 104 - 270 * q; y0 = B - 82 + 66 * min(1, q * 2.4) + 14 * col * max(0, q - .5); poli(c, [(x0 - 10, y0 - 20), (x0 + 10, y0 - 20), (x0 - 6, y0 + 36 - 16 * q)], (34, 46, 24), .75)
        [vena(c, [(X - 120 + j * 74, B - 4 - j * 14), (X - 96 + j * 74, B + 10 - j * 14), (X - 82 + j * 74, B - 8 - j * 16), (X - 58 + j * 74, B + 6 - j * 18)], (255, 150, 40), (anim, t)) for j in range(3)]
        for i in range(4): surco(c, [(X + 34 + i * 13, B + 34 - i * 5), (X + 24 + i * 13, B + 6 - i * 7)], 2.2, .4)
        [linea(c, [(X + 14 + i * 12, B - 34), (X - 4 + i * 12, B + 8)], 1.8, (128, 40, 34), .85) for i in range(3)]; L.pon(c)
    f = pulso(NS(anim=anim, t=t))
    for i in range(11):   # placas del lomo, encendidas por la raiz
        q = i / 10; x0 = X + 98 - 232 * q; y0 = B - 92 + 66 * min(1, q * 1.75) + 13 * col * max(0, q - .5); l = 50 * (1 - .62 * abs(q - .28) - .30 * q); a = -110 - 26 * q; P = lambda u, v: polar(*polar(x0, y0, a, u), a + 90, v)
        c = L.pieza(poligono([P(-10, -13), P(l * .5, -11), P(l, 3), P(l * .45, 12), P(-10, 14)], 8, 1), HUE, contacto=.35)
        if c: w = ss(.55, .0, np.hypot(c.X - x0, c.Y - y0)[..., None] / l); c.C += (f32(LAVA) - c.C) * w * min(1, .35 + .5 * f); L.pon(c)
    # arnes de guerra: correas, silla de placas y cadenas
    L.dibuja(cadena([(X + 46, B - 62), (X + 62, B - 6), (X + 44, B + 52)], 10, 10), CUER, contacto=.45); L.dibuja(cadena([(X + 90, B - 66), (X + 112, B - 20), (X + 92, B + 40)], 9, 9), CUER, contacto=.45)
    for i in range(3): L.dibuja(poligono(suave([(X + 34 + i * 25, B - 44 + i * 4), (X + 54 + i * 25, B - 56 + i * 3), (X + 72 + i * 25, B - 40 + i * 5), (X + 68 + i * 24, B - 6 + i * 5), (X + 50 + i * 24, B + 8 + i * 5), (X + 34 + i * 24, B - 8 + i * 4)]), 13, 1), HIE, contacto=.5); L.dibuja(cono(X + 53 + i * 25, B - 28 + i * 4, -62 + i * 8, 34, 10), HUE, contacto=.4)
    calavera(L, X + 78, B + 24, 17, HUE, LAVA)
    _pata(L, X - 8, PIEL, -6 * g)
    L.dibuja(poligono(suave([(X - 36, 262), (X - 6, 250), (X + 28, 268), (X + 34, 304), (X + 8, 322), (X - 26, 304)]), 17, 1), HIE, contacto=.5); [L.dibuja(cono(X - 14 + i * 17, 270 + i * 13, -52 + i * 16, 32, 9), HUE, contacto=.4) for i in range(3)]
    ax, ay = X + 92, B + 30; bx, by = polar(ax, ay, 64 - 30 * g, 28); mx, my = polar(bx, by, 6 + 20 * g, 22); L.dibuja(funde(.25, cadena([(ax, ay), (bx, by), (mx, my)], 18, 10, .3), elipse((ax + bx) / 2, (ay + by) / 2, 19, 16, 60)), PIEL); [L.dibuja(cono(mx, my, a + 20 * g, 25, 6), GARRA, contacto=.2) for a in (24, 66)]
    # cabeza: H gira y coloca los puntos alrededor de la nuca
    ang = -6 + 3 * r * .6 - 24 * max(-g, 0) + 14 * max(g, 0) + 5 * col * .4; nx, ny = X + 104 + av, B - 92 + 12 * max(g, 0) - 6 * max(-g, 0); E = 1.18
    def H(x, y, a=0.): d = math.hypot(x, y) * E; return polar(nx, ny, math.degrees(math.atan2(y, x)) + ang + a, d)
    ja = 9 + 34 * min(ab, 1.1); J = lambda x, y: H(*(lambda q: (4 + q[0], 10 + q[1]))(polar(0, 0, math.degrees(math.atan2(y, x)) + ja, math.hypot(x, y))))
    L.dibuja(poligono(suave([H(6, 6), H(60, 8), H(104, 6), J(100, 2), J(58, 6), J(10, 10)]), 12), dict(M(92, 20, 28), brillo=.0), contacto=0, volumen=-.4)
    if ab > .2: L.dibuja(cadena([J(18, 2), J(54, -5), J(84, -3)], 9, 5), M(176, 66, 70), contacto=.2)
    for i in range(8): L.dibuja(cono(*J(30 + i * 10, 5), -90 + ang + ja + (i - 5) * 2, (15, 12, 17, 12, 16, 13, 18, 13)[i], 4.2), DIENTE, contacto=.1)
    m = L.pieza(poligono(suave([J(-20, -2), J(-6, 22), J(34, 29), J(80, 24), J(108, 12), J(108, 2), J(70, 9), J(28, 8)]), 15, 1.5), PIEL)
    if m: mancha(m, *J(50, 28), 60, 12, VIENTRE['med'], .5, .5); surco(m, [J(20, 18), J(60, 19), J(96, 11)], 1.6, .35); L.pon(m)
    for i in range(9): L.dibuja(cono(*H(30 + i * 9.6, 8), 90 + ang + (i - 4) * 1.5, (14, 21, 15, 24, 16, 22, 15, 19, 12)[i], 4.8), DIENTE, contacto=.1)
    c = L.pieza(poligono(suave([H(-40, 14), H(-36, -22), H(-12, -44), H(22, -48), H(40, -40), H(58, -30), H(92, -29), H(114, -20), H(122, -4), H(116, 9), H(84, 11), H(52, 15), H(20, 13), H(-8, 28)]), 26, 2), PIEL)
    if c:
        surco(c, [H(22, 6), H(56, 7), H(108, 1)], 1.8, .45); surco(c, [H(-4, 14), H(2, -4), H(-6, -20)], 2.6, .5); mancha(c, *H(106, -13), 5.5, 3.6, (8, 6, 8), .95, .3); mancha(c, *H(62, -12), 20, 8, (30, 38, 22), .55, .6)
        for i in range(3): poli(c, [H(-24 + i * 14, -50), H(-12 + i * 14, -50), H(-22 + i * 12, -14)], (34, 46, 24), .7)
        linea(c, [H(46, -36), H(58, -4)], 1.8, (150, 64, 54), .9); c.ojo(*H(26, -20), -1, p, .50, blanco=(255, 176, 30), iris=(190, 30, 10), rpup=13, borde=(40, 46, 20), tinta=(14, 14, 8)); L.pon(c)
    c = L.pieza(poligono(suave([H(-26, -34), H(-8, -52), H(22, -55), H(46, -46), H(74, -38), H(108, -30), H(112, -20), H(84, -24), H(58, -24), H(44, -33), H(16, -36), H(-8, -28)]), 11, 1), HIE, contacto=.5)
    if c: vena(c, [H(-6, -42), H(14, -46), H(36, -41), H(60, -32), H(88, -30)], LAVA, (anim, t), 2.); L.pon(c)
    cuerno(L, *H(104, -26), -58 + ang, 40, 11, HUE, -30); cuerno(L, *H(4, -48), -150 + ang, 66, 15, HUE, 46); cuerno(L, *H(-22, -28), -176 + ang, 46, 12, HUE, 34)
    L.dibuja(poligono(suave([J(-14, 12), J(16, 24), J(40, 31), J(36, 40), J(4, 34), J(-18, 22)]), 9, 1), HIE, contacto=.45); [L.dibuja(cono(*J(a, 31), 96 + ang + ja, 22, 7), HUE, contacto=.35) for a in (6, 24, 42)]
    for q, l in ((14, 17), (28, 20), (42, 15)): L.dibuja(cono(*H(q, -40 + max(0, q - 26) * .35), -78 + ang, l, 6.5), PIEL2, contacto=.3)
    if anim in ('damage', 'death'): L.particulas(gotas(t, .03, 7, 380, 5, 240, r0=8, abre_y=70, abre_x=80), M(140, 26, 26))
    L.ancla(H(-2, -44), (X + 20, B - 30), 34, 1.2); return L.imagen(), L.sombra()
