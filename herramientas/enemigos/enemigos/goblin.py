"""Goblin, nivel 2. Ejemplo de enemigo con cuerpo: usa la actuacion estandar."""
import math

import numpy as np
from motor import *

ACTUAL = 'goblin'
ALFA_FINA = ('attack',)   # la estela es translucida
PIEL, OREJA = material((112, 184, 62)), material((214, 128, 108))
CUERO, OSCURO, FILO, ORO, UNA = material((132, 78, 44), 'tela'), material((84, 50, 34), 'tela'), material((176, 196, 208), 'metal'), material((232, 178, 66), 'metal'), material((240, 236, 200), 'hueso')
TINTA_G = (32, 48, 14)

def pose_de(anim, t):
    p = pose(anim, t); p['t'], p['anim'] = t, anim; return p

def brazo(L, hx, hy, a1, a2, mano=True):
    cx, cy = polar(hx, hy, a1, 40); mx, my = polar(cx, cy, a2, 38)
    L.dibuja(funde(.25, capsula(hx, hy, cx, cy, 15, 12), capsula(cx, cy, mx, my, 12, 13)), PIEL)
    if mano: puno(L, mx, my, a2)
    return mx, my
def puno(L, x, y, a):
    L.dibuja(funde(.2, elipse(x, y, 17, 16), *[elipse(*polar(*polar(x, y, a, 11), a + 90, d), 6.5, 6.5) for d in (-9, 0, 9)]), PIEL, contacto=.25)

def dibuja(p, px, ss_):
    L = Lienzo(p, 300., 74., px, ss_); caida = abs(math.sin(math.radians(p['giro']))); r, g, col = p['resp'], p['golpe'], p['cola']; ty = 330 - 2.5 * r; hy = 222 - 4 * r + 5 * max(-g, 0); hx = 256 + 5 * g
    # brazo de atras (izquierda en pantalla)
    brazo(L, 216, ty - 26, 118 + 26 * g + 3 * r, 74 + 34 * g + 4 * r)
    for d in (-1, 1):   # piernas y pies
        x = 256 + d * 26; L.dibuja(capsula(x, 372, x + d * 5, 414, 20, 15), PIEL)
        pie = L.pieza(funde(.25, elipse(x + d * 9, 420, 27, 13), *[elipse(x + d * 9 + q * 13, 424, 8.5, 8) for q in (-1, 0, 1)]), PIEL); L.pon(pie)
        for q in (-1, 0, 1): L.dibuja(elipse(x + d * 9 + q * 13, 427, 4, 3.6), UNA, contacto=.15)
    cuerpo = L.pieza(funde(.5, capsula(256, ty - 48, 256, ty - 10, 24, 40), elipse(256, ty + 4, 51, 50), elipse(256, ty + 28, 47, 34)), PIEL)   # torso
    cuerpo.mezcla((196, 222, 120), ss(1, .2, np.hypot((cuerpo.X - 256) / 34, (cuerpo.Y - ty - 6) / 40)) * .45)
    cuerpo.mezcla(TINTA_G, cuerpo.disco(256, ty + 20, 2.6, 2.) * .7); L.pon(cuerpo)
    L.dibuja(poligono([(212, 362), (300, 362), (306, 392), (290, 402 + 2 * col), (277, 390), (257, 408 + 3 * col), (238, 391), (222, 403 + 2 * col), (206, 392)], 9, 3), CUERO)
    L.dibuja(capsula(211, 361, 301, 361, 8.5), OSCURO, contacto=.3); L.dibuja(elipse(256, 361, 11, 10), ORO, contacto=.3)
    for d in (-1, 1):   # orejas: la punta se queda atras
        q = 1 - .62 * caida if d < 0 else 1.   # al caer, la de abajo se dobla contra el suelo
        bx, by = hx + d * 62, hy - 4; mx, my = bx + d * 46 * q, by - 26 + 5 * col; tx, ty_ = bx + d * 92 * q, by - 40 + 15 * col * (1 if d > 0 else .8) - 30 * (1 - q)
        L.dibuja(funde(.35, capsula(bx, by, mx, my, 25, 17), capsula(mx, my, tx, ty_, 17, 3)), PIEL)
        L.dibuja(funde(.35, capsula(bx + d * 8, by - 2, mx, my + 1, 12, 9), capsula(mx, my + 1, tx - d * 16, ty_ + 6, 9, 1.5)), OREJA, contacto=0, volumen=-.5)
    c = L.pieza(funde(.55, elipse(hx, hy - 8, 80, 66), elipse(hx, hy + 30, 58, 38)), PIEL)   # cabeza
    for d, x, y, q in [(-1, -48, -44, 5), (-1, -34, -54, 3.4), (1, 55, -34, 4.2), (1, 43, 34, 3.2)]: c.mezcla((70, 130, 44), c.disco(hx + x, hy + y, q, 2) * .55)
    for d in (-1, 1):
        c.ojo(hx + d * 33, hy - 6, d, p, .98, rx=25, ry=27, borde=(44, 84, 22), blanco=(255, 226, 92), pupila=(34, 22, 12), iris=(196, 92, 24), rpup=11.5, tinta=TINTA_G)
        if p['apretado'] < .5 and p['muerto'] < .5 and p['enojo'] < .06: c.mezcla(TINTA_G, c.segmento(hx + d * 13, hy - 36, hx + d * 54, hy - 43, 4.6))
    c.boca(hx, hy + 37, p, 1., ancho=31, tinta=TINTA_G)
    if p['boca'] < .3:   # colmillos de abajo
        for d in (-1, 1): c.mezcla((252, 250, 226), c01((c.Y - hy - 28) * .42 - np.abs(c.X - hx - d * 17) + .5) * (c.Y < hy + 43))
    L.pon(c); L.dibuja(funde(.5, elipse(hx, hy + 9, 11, 17), elipse(hx, hy + 19, 16, 11)), PIEL, contacto=.30)   # nariz
    # brazo del arma: cargado arriba (golpe -1) -> tajo hacia abajo (golpe +1)
    if g >= 0: a1, a2, ar = 62 - 14 * g, 66 + 14 * g, -58 + 118 * g
    else: a1, a2, ar = 62 + 88 * g, 66 + 156 * g, -58 - 50 * -g
    if p['anim'] == 'death': ar = -58 - 36 * c01((p['t'] - .5) / .4)
    cx, cy = polar(296, ty - 26, a1, 40); mx, my = polar(cx, cy, a2, 38)
    L.dibuja(funde(.25, capsula(296, ty - 26, cx, cy, 15, 12), capsula(cx, cy, mx, my, 12, 13)), PIEL)
    P = lambda l, d: polar(*polar(mx, my, ar, l), ar + 90, d)
    if p['anim'] == 'attack':   # estela: del hombro a la punta de la daga
        q = kf(p['t'], (.46, 0), (.54, 1), (.59, 1), (.70, 0)); px_, py_ = P(102, 0); dx, dy = px_ - 296, py_ - ty + 26; R, fin = min(math.hypot(dx, dy), 138), math.degrees(math.atan2(dy, dx))
        L.estela(296, ty - 26, R * .60, R, max(-80, fin - 95), fin, (236, 250, 255), q * .7)
    L.dibuja(capsula(*P(-20, 0), *P(16, 0), 6.5), OSCURO); L.dibuja(elipse(*P(-23, 0), 8, 8), ORO)
    hoja = L.pieza(poligono([P(20, -11), P(66, -13), P(104, 0), P(66, 12), P(20, 10)], 11, 1), FILO); hoja.mezcla((246, 252, 255), hoja.segmento(*P(26, -5), *P(84, -4), 1.6) * .8); L.pon(hoja)
    L.dibuja(capsula(*P(20, -17), *P(20, 17), 6), ORO, contacto=.3); puno(L, mx, my, ar + 90)
    if p['anim'] in ('damage', 'death'): L.particulas(gotas(p['t'], .03, 7, 380, 5, SUELO - 190, r0=8, abre_y=70, abre_x=80), material((255, 214, 92)))
    if p['anim'] == 'death': L.particulas(gotas(p['t'], .98, 9, 210, 9, SUELO - 8, g=300, r0=17, abre_x=130), material((196, 186, 160), 'tela'))
    return L.imagen(), L.sombra()
