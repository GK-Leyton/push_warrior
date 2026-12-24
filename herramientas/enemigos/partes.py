"""Partes reutilizables para armar enemigos con el motor."""
from motor import *

HUESO, MARFIL = material((236, 226, 196), 'hueso'), material((250, 246, 228), 'hueso')

def miembro(L, x, y, a1, l1, a2, l2, r, mat, contacto=.38):
    """Brazo o pierna de dos tramos. r = (raiz, codo, punta). Devuelve la punta."""
    cx, cy = polar(x, y, a1, l1); mx, my = polar(cx, cy, a2, l2)
    L.dibuja(funde(.25, capsula(x, y, cx, cy, r[0], r[1]), capsula(cx, cy, mx, my, r[1], r[2])), mat, contacto=contacto); return mx, my
def cono(x, y, ang, largo, r):
    """Pua, garra, cuerno o diente recto."""
    a = polar(x, y, ang + 90, r); b = polar(x, y, ang - 90, r); return poligono([a, polar(x, y, ang, largo), b], r * .9, .6)
def garras(L, x, y, ang, n=3, largo=17, r=4.5, sep=9, mat=HUESO, abre=14):
    for i in range(n):
        q = i - (n - 1) / 2; L.dibuja(cono(*polar(x, y, ang + 90, q * sep), ang + q * abre, largo, r), mat, contacto=.2)
def puno(L, x, y, a, mat, r=17):
    L.dibuja(funde(.2, elipse(x, y, r, r * .94), *[elipse(*polar(*polar(x, y, a, r * .65), a + 90, d * r * .53), r * .38, r * .38) for d in (-1, 0, 1)]), mat, contacto=.25)
def pie(L, x, y, d, mat, una=HUESO, r=26):
    L.dibuja(funde(.25, elipse(x + d * r * .3, y, r, r * .5), *[elipse(x + d * r * .3 + q * r * .5, y + 4, r * .34, r * .32) for q in (-1, 0, 1)]), mat)
    for q in (-1, 0, 1): L.dibuja(elipse(x + d * r * .3 + q * r * .5, y + 7, r * .16, r * .15), una, contacto=.15)
def cadena(pts, r0, r1, k=.5):
    """Cola, tentaculo o cuello: capsulas fundidas que se afinan."""
    n = len(pts) - 1; r = lambda i: r0 + (r1 - r0) * i / n; return funde(k, *[capsula(*pts[i], *pts[i + 1], r(i), r(i + 1)) for i in range(n)])
def curva(x, y, ang, largo, giro, n=6):
    """Puntos de una curva que empieza en `ang` y va girando `giro` grados en total."""
    o = [(x, y)]
    for i in range(n): o.append(polar(*o[-1], ang + giro * i / (n - 1), largo / n))
    return o
def cuerno(L, x, y, ang, largo, r, mat=HUESO, giro=0., contacto=.3): L.dibuja(cadena(curva(x, y, ang, largo, giro, 5), r, 1.4, .3), mat, contacto=contacto)

def ala_plumas(L, x, y, d, e, aleteo, mat):
    """d = -1 izquierda, 1 derecha. aleteo de -1 (abajo) a 1 (arriba)."""
    al = -34 - 16 * aleteo; ang = lambda a: a if d > 0 else 180 - a
    hx, hy = polar(x, y, ang(al), 92 * e); px, py = polar(hx, hy, ang(al + 22), 84 * e)
    for fila, (n, lar, r) in enumerate([(9, 100, 13), (8, 68, 12), (6, 40, 11)]):
        for i in range(n):
            q = i / (n - 1); bx, by = (x + (hx - x) * q * 2, y + (hy - y) * q * 2) if q < .5 else (hx + (px - hx) * (q * 2 - 1), hy + (py - hy) * (q * 2 - 1))
            a = 100 - 66 * q - 12 * aleteo * q; largo = lar * e * (.55 + .55 * math.sin(math.pi * (.15 + .75 * q)))
            L.dibuja(capsula(bx, by, *polar(bx, by, ang(a), largo), r * e, r * .62 * e), mat, contacto=.15)
    L.dibuja(funde(.3, capsula(x, y, hx, hy, 12 * e, 14 * e), capsula(hx, hy, px, py, 14 * e, 8 * e)), mat, contacto=.22)
def ala_murcielago(L, x, y, d, e, aleteo, piel, hueso):
    al = -52 - 14 * aleteo; ang = lambda a: a if d > 0 else 180 - a
    m = polar(x, y, ang(al), 92 * e); P = [polar(*m, ang(a - 10 * aleteo), l * e) for a, l in ((-20, 92), (22, 104), (58, 104), (92, 92))]; C = [(x, y), m, P[0]]
    for a, b in zip(P, P[1:] + [(x + d * 6 * e, y + 34 * e)]):
        qx, qy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; C += [(qx + (m[0] - qx) * .20, qy + (m[1] - qy) * .20), b]
    L.dibuja(poligono(C, 12 * e, 1.5), piel, volumen=.6)
    for q in P: L.dibuja(capsula(*m, *q, 5 * e, 2 * e), hueso, contacto=.18)
    L.dibuja(capsula(x, y, *m, 10 * e, 7 * e), hueso, contacto=.2); L.dibuja(cono(*m, ang(-95), 18 * e, 5 * e), HUESO, contacto=.2)

def plegada(p, d):
    """Al caer, lo que queda del lado del suelo (d = -1) se recoge para no hundirse."""
    return 1 - .72 * abs(math.sin(math.radians(p['giro']))) if d < 0 else 1.
# ---------------------------------------------------------------- adornos de las variantes
PLUMA, AUREOLA = dict(material((244, 247, 255)), osc=f32((158, 172, 212)), brillo=.1), dict(material((255, 206, 72), 'metal'), rebote=.8)
CUERNO_EVIL, BRASA = material((58, 30, 40), 'hueso'), material((255, 128, 40), 'gel')
def anillo(cx, cy, rx, ry, g):
    def f(X, Y):
        k = np.hypot((X - cx) / rx, (Y - cy) / ry); w = g / rx; return 1 - ((k - 1) / w) ** 2 * np.where(np.abs(X - cx) < rx * .75, (ry / rx * 1.7) ** 2, 1), np.float32(g)
    return Forma((cx - rx - g * 2, cy - ry - g * 2, cx + rx + g * 2, cy + ry + g * 2), f)
def _fase(anim, t): return t / DURACION[anim]
def adornos_angel(atras, delante, q, anim, t):
    f = _fase(anim, t); p = atras.p; al = math.sin(TAU * f ); x, y = q['espalda']; e = q['ala']
    if anim == 'attack': al = kf(t, (0, 0), (.28, 1.6), (.56, -1.3), (.8, .4), (1, 0))
    if anim == 'damage': al = kf(t, (0, 0), (.1, 1.2), (.26, -.7), (.44, 0))
    if anim == 'death': al = kf(t, (0, 0), (.1, 1), (.4, -1), (.9, -1.9))
    for d in (-1, 1): ala_plumas(atras, x + d * 16, y, d, e * plegada(p, d), al, PLUMA)
    hx, hy = q['cabeza']; r = max(20, q['radio'] * .82); sube = 26 + 3 * math.sin(TAU * f) + (40 * kf(t, (.3, 0), (1.2, 1)) if anim == 'death' else 0)
    delante.dibuja(anillo(hx, hy - sube, r, r * .30, 7.), AUREOLA, contacto=0)
def adornos_evil(atras, delante, q, anim, t):
    hx, hy = q['cabeza']; r = q['radio']; f = _fase(anim, t)
    for d in (-1, 1): cuerno(atras, hx + d * r * .62, hy + r * .55, -58 if d > 0 else -122, r * 1.45, r * .27, CUERNO_EVIL, -52 * d)
    b = []
    for i in range(7):
        g = (f + i * .381) % 1; x = 256 + (i - 3) * 46 + 12 * math.sin(TAU * (g + i * .3)); b.append((x, SUELO - 20 - g * 300, 6.5 * math.sin(math.pi * g) * (1 + .4 * (i % 2)) * p_alfa(atras)))
    atras.particulas([z for z in b if z[2] > 1], BRASA)
def p_alfa(L): return L.p['alfa']
