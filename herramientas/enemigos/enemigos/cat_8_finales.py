"""Jefes finales (niveles 269 y 270). Solo existen en version normal."""
from cuerpos import *
from cat_1_salvajes import _capa, _hombreras
from cat_4_engranajes import rect
from cat_5_grieta import _arco

PF = material((92, 82, 130), 'piedra')
def _fin(b, k):
    [mancha(b, 256 + x, y, 2.4, 2.4, (255, 226, 150)) for x, y in ((-50, 220), (46, 206), (-36, 340), (50, 330), (-54, 386), (30, 392), (58, 256))]; a = 3 + 2 * k.r + 26 * abs(k.g); brilla(b, 256, 300, 34 + a, (190, 140, 255), .4); b.mezcla((236, 214, 255), c01(a - np.abs(b.X - 256) + .5) * ss(180, 210, b.Y))
alta('elfinal', 'El Final', 'cosa', variantes=False, mat=T_(34, 24, 62), atras=lambda L, k: (L.dibuja(aro(256, 214, 104, 5), material((200, 140, 255), 'gel'), contacto=0), _arco(172, 94, PF)(L, k)), forma=lambda k: funde(.1, elipse(256, 236, 74, 58), poligono(rect(182, 232, 330, 420), 11, 3)), detalle=_fin, cara=(262, 38, .95), luz=(255, 236, 190), boca_dy=44, brazos=(92, 320), lb=1.1, garras=M(200, 140, 255), extrem=PF, mano=PF, piernas=None, w=100, alto=300., cima=120, frente=lambda L, k: flotan(L, k, lambda L, x, y, i: L.dibuja(poligono(rombo(x, y, 9, 14), 7), material((200, 140, 255), 'gel'), contacto=0), [(136, 230), (376, 224), (130, 320), (382, 330)]))
# Persistencia: una figura de barro que se rompe, se remienda con oro y al final brilla entera.
BARRO = [(150, 134, 126), (186, 130, 98), (122, 124, 146), (206, 136, 90), (196, 146, 120), (226, 160, 84), (246, 196, 92)]
def _fase(n):
    m = M(*BARRO[n - 1]) if n < 6 else Me(*BARRO[n - 1]); oro = n >= 4; col = (255, 214, 90) if oro else (70, 52, 56); w = (44, 48, 46, 54, 56, 64, 72)[n - 1]; gr = (1., 1.05, 1., 1.15, 1.2, 1.35, 1.5)[n - 1]
    G = [[(-24, -44), (-8, -20), (-22, 2), (-6, 26)], [(28, -36), (14, -10), (24, 14)], [(-34, 20), (-20, 36)], [(6, -46), (0, -30)]][:(4, 2, 4, 3, 4, 3, 2)[n - 1]]
    def pecho(b, k):
        for q in G: linea(b, [(256 + x, k.ty + y) for x, y in q], 2.6 if oro else 2.2, col)
        if n >= 3: brilla(b, 256, k.ty - 6, 20 + 5 * n, (255, 180, 80), .12 * n)
    def pinta(h, k):
        for q in ([(-46, -34), (-34, -14), (-44, 6)], [(40, 22), (28, 36)], [(18, -60), (24, -42)])[:3 if n in (1, 3, 5) else 2]: linea(h, [(k.hx + x, k.hy + y) for x, y in q], 2.6 if oro else 2.2, col)
    def medio(L, k):
        if n >= 2: L.dibuja(corazon(256, k.ty - 4, (0, 9, 11, 14, 16, 19, 23)[n - 1] + 1.5 * math.sin(TAU * fase(k, 2))), material((255, 140 + 14 * n, 70), 'gel'))
        L.dibuja(poligono(rect(256 - w * .9, k.ty + 40, 256 + w * .9, k.ty + 56), 7, 4), ORO if n >= 6 else T_(60, 150, 150)); L.dibuja(capsula(256 - w * .5, k.ty + 50, 256 - w * .6 - 8 * k.col, k.ty + 84, 8, 6), T_(60, 150, 150))
        if n >= 6: _hombreras(ORO, 20 + 2 * n)(L, k)
    def atras(L, k):
        if n >= 6: [L.dibuja(capsula(*polar(256, 270, a + 20 * fase(k), 122), *polar(256, 270, a + 20 * fase(k), 138 + 5 * k.r), 4), material((255, 224, 120), 'gel'), contacto=0) for a in range(0, 360, 20 if n == 7 else 40)]
        if n == 7: _capa(T_(60, 150, 150), a=1.3)(L, k)
    def gorro(L, k):
        for q in (-1, 0, 1): L.dibuja(poligono([(k.hx + q * 26 - 14, k.hy - 48 + abs(q) * 5), (k.hx + q * 32 - 5 * k.col, k.hy - 74 - (8 if q == 0 else 0) - 3 * n), (k.hx + q * 26 + 14, k.hy - 48 + abs(q) * 5)], 9, 2), m if n < 6 else ORO)
        g_banda(L, k, T_(60, 150, 150), 5)
    lam = lambda L, k: flotan(L, k, lambda L, x, y, i: L.dibuja(poligono(rombo(x, y, 7, 10), 5), m), [(150, 230), (364, 220), (144, 310), (372, 300)]) if n in (1, 3, 5) else None
    alta(f'persistencia_fase{n}', f'Persistencia, fase {n}', variantes=False, piel=m, ropa=m, cuerpo='bruto' if n >= 6 else 'normal', pantalon=osc(m, .85), zapato=osc(m, .75), w=w, grueso=gr, orejas=False, cejas=None, luz=(255, 236, 150) if n == 7 else None, tinta=(60, 36, 34), ojo=dict(iris=(60, 170, 160)), animo=(-1.2, -.2, -1.4, .3, -.6, .9, 1.2)[n - 1], pecho=pecho, pinta=pinta, medio=medio, atras=atras, gorro=gorro, frente=lam, chispas=m, adorno=26)
for _n in range(1, 8): _fase(_n)
