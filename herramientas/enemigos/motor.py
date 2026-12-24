"""Motor de dibujo de los enemigos de Push Warrior. Ver ESTANDAR.md.

Coordenadas logicas: lienzo de 512 x 512, suelo en y = 432, centro en x = 256.
"""
import math
import numpy as np

N, SUELO, FPS = 512, 432., 30
TAU = 2 * math.pi
DURACION = dict(idle=2.0, attack=1.0, damage=.6, death=1.7)
IMPACTO = .58            # segundo en que el ataque golpea
TINTA = (9, 44, 36)
COLOR_SOMBRA = (8, 40, 30)

f32 = lambda c: np.array(c, np.float32)
c01 = lambda x: np.clip(x, 0, 1)
def ss(a, b, x):
    t = c01((x - a) / (b - a)); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- movimiento
def kf(t, *pts):
    """Claves (tiempo, valor) con arranque y frenado suaves."""
    if t <= pts[0][0]: return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t <= b:
            u = (t - a) / (b - a); return va + (vb - va) * u * u * (3 - 2 * u)
    return pts[-1][1]
def resorte(t, t0, amp, frec, freno):
    return 0. if t < t0 else amp * math.exp(-freno * (t - t0)) * math.sin(TAU * frec * (t - t0))
def polar(x, y, ang, largo):
    """Punto a `largo` en la direccion `ang` (grados; 0 = derecha, 90 = abajo)."""
    a = math.radians(ang); return x + math.cos(a) * largo, y + math.sin(a) * largo
def gotas(t, t0, n, vel, semilla, y0, cx=256., g=1500., r0=13., abre_y=0., abre_x=105.):
    """Particulas que saltan en abanico: lista de (x, y, radio)."""
    if t < t0: return ()
    r = np.random.RandomState(semilla); s = t - t0; o = []
    for i in range(n):
        a = math.pi * (.10 + .80 * (i + .5) / n) + r.uniform(-.1, .1); v = vel * r.uniform(.7, 1.15)
        x = cx + math.cos(a) * (abre_x + v * s); y = y0 - math.sin(a) * (abre_y + v * s) + .5 * g * s * s
        rr = r0 * r.uniform(.55, 1.1) * (1 - s / .62)
        rr *= c01((min(x, N - x) - 10) / 40)   # se apagan antes de tocar el borde
        if y > SUELO - 4: rr *= max(0, 1 - (y - SUELO + 4) / 40); y = SUELO - 4
        if rr > 1: o.append((x, y, rr))
    return tuple(o)

POSE = dict(cx=256., est=1., esc=1., lag=0., alto_y=0., giro=0., resp=0., ojo=1., enojo=0., apretado=0., muerto=0.,
            mirax=0., miray=0., pup=1., boca=0., sonrisa=1., bw=1., destello=0., alfa=1., cara=1., golpe=0., cola=0.)
def pose(anim, t):
    """Actuacion estandar de un enemigo con cuerpo. Quien dibuja decide que hacer con cada valor.

    golpe: -1 brazo cargado atras, +1 golpe completo.  cola: retraso de orejas, cola, capa...
    """
    if anim == 'idle':
        f = t / DURACION['idle']; a = math.sin(TAU * f); parp = math.exp(-((f - .62) / .022) ** 2)
        p = dict(est=1 + .022 * a, resp=a, lag=5 * math.sin(TAU * f - .9), cola=math.sin(TAU * f - 1.7), ojo=1 - .93 * parp, mirax=.35 * a)
    elif anim == 'attack':
        p = dict(est=kf(t, (0, 1), (.24, .86), (.32, .87), (.44, 1.09), (.58, .92), (.72, 1.03), (.86, .99), (1, 1)),
                 lag=kf(t, (0, 0), (.26, -34), (.33, -34), (.56, 40), (.66, 34), (.84, -6), (1, 0)), alto_y=kf(t, (.32, 0), (.45, 30), (.57, 0)),
                 esc=kf(t, (.30, 1), (.52, 1.17), (.66, 1.17), (.88, 1)), golpe=kf(t, (0, 0), (.26, -1), (.42, -1), (.58, 1), (.70, 1), (.92, 0)),
                 cola=kf(t, (0, 0), (.25, 1), (.48, -2.2), (.62, 1.6), (.78, -.6), (1, 0)), enojo=kf(t, (.03, 0), (.18, 1), (.76, 1), (.94, 0)),
                 boca=kf(t, (.12, 0), (.26, .15), (.44, 1.1), (.62, 1.15), (.78, .25), (.9, 0)), bw=kf(t, (.24, 1), (.44, 1.45), (.62, 1.45), (.88, 1)),
                 sonrisa=kf(t, (0, 1), (.2, -.4), (.4, .3), (.9, 1)), pup=kf(t, (0, 1), (.2, .8), (.75, .8), (.95, 1)))
    elif anim == 'damage':
        p = dict(est=1 + kf(t, (0, 0), (.07, -.13), (.17, .06), (.30, -.03), (.6, 0)), cx=256 + kf(t, (0, 0), (.07, 26), (.2, 9), (.36, -4), (.6, 0)),
                 lag=kf(t, (0, 0), (.07, 48), (.19, -24), (.32, 11), (.45, -4), (.6, 0)), cola=kf(t, (0, 0), (.08, -2.4), (.2, 2), (.34, -1), (.47, .4), (.6, 0)),
                 apretado=1. if .02 < t < .36 else 0., ojo=kf(t, (.36, .2), (.46, 1)) if t >= .36 else 1., boca=kf(t, (0, 0), (.06, .55), (.3, .4), (.46, 0)),
                 sonrisa=kf(t, (0, 1), (.05, -1), (.38, -.6), (.58, 1)), bw=kf(t, (0, 1), (.06, .8), (.5, 1)), destello=kf(t, (0, .1), (.035, .62), (.13, 0)))
    else:
        p = dict(est=1 + kf(t, (0, 0), (.08, -.14), (.24, .06), (.42, 0), (.60, -.08), (.98, 0), (1.05, -.08), (1.18, 0)),
                 lag=kf(t, (0, 0), (.08, 40), (.26, -20), (.45, 12), (.62, 0)), cola=kf(t, (0, 0), (.1, -2.4), (.3, 1.8), (.6, -1.4), (.98, -2), (1.1, 1), (1.3, 0)),
                 giro=kf(t, (.42, 0), (.60, 8), (.80, -26), (.98, -86), (1.06, -80), (1.14, -86)), apretado=1. if .02 < t < .24 else 0., muerto=1. if t >= .24 else 0.,
                 boca=kf(t, (0, 0), (.08, .5), (.24, .35), (.95, .5), (1.2, .2)), sonrisa=-1. if t > .03 else 1., destello=kf(t, (0, .1), (.04, .6), (.15, 0)),
                 alfa=1 - kf(t, (1.30, 0), (1.66, 1)))
    return {**POSE, **p}

# ---------------------------------------------------------------- materiales
def material(base, tipo='piel'):
    """Tres tonos de la casa a partir de un color: sombra fria, medio y luz calida."""
    b = f32(base); osc = b * .34 + f32((0, 12, 22)); cla = b + (f32((255, 250, 190)) - b) * .52
    q = dict(piel=dict(brillo=.30, dureza=26, rebote=.55, borde=.40), gel=dict(brillo=.55, dureza=70, rebote=.78, borde=.55),
             tela=dict(brillo=.04, dureza=8, rebote=.28, borde=.16), metal=dict(brillo=.95, dureza=34, rebote=.60, borde=.60),
             hueso=dict(brillo=.35, dureza=30, rebote=.40, borde=.25), piedra=dict(brillo=.10, dureza=10, rebote=.35, borde=.22))[tipo]
    return dict(osc=osc, med=b, cla=cla, **q)

# ---------------------------------------------------------------- formas
class Forma:
    """f(X, Y) -> (campo, profundidad). Campo: 1 en el centro, 0 en el borde, negativo fuera."""
    def __init__(s, caja, f): s.caja, s.f = caja, f
def elipse(cx, cy, rx, ry, ang=0., pot=2.):
    a = math.radians(ang); c, z = math.cos(a), math.sin(a); r = max(rx, ry)
    def f(X, Y):
        x, y = X - cx, Y - cy; u, v = np.abs(x * c + y * z) / rx, np.abs(y * c - x * z) / ry
        return 1 - u ** pot - v ** pot, np.float32(min(rx, ry))
    return Forma((cx - r, cy - r, cx + r, cy + r), f)
def capsula(ax, ay, bx, by, r1, r2=None):
    r2 = r1 if r2 is None else r2; m = max(r1, r2)
    def f(X, Y):
        dx, dy = bx - ax, by - ay; q = c01(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-6)); r = r1 + (r2 - r1) * q
        return 1 - ((X - ax - q * dx) ** 2 + (Y - ay - q * dy) ** 2) / (r * r), r
    return Forma((min(ax, bx) - m, min(ay, by) - m, max(ax, bx) + m, max(ay, by) + m), f)
def poligono(pts, bisel=10., redondeo=0.):
    """Contorno cerrado con canto biselado (hojas, cuernos, telas, placas)."""
    P = np.array(pts, float); Q = np.roll(P, -1, 0); x0, y0 = P.min(0) - redondeo; x1, y1 = P.max(0) + redondeo
    def f(X, Y):
        d = np.full(X.shape, 1e9, np.float32); s = np.ones(X.shape, np.float32)
        for (ax, ay), (bx, by) in zip(P, Q):
            ex, ey = bx - ax, by - ay; wx, wy = X - ax, Y - ay; q = c01((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-9))
            d = np.minimum(d, (wx - ex * q) ** 2 + (wy - ey * q) ** 2)
            c1, c2, c3 = Y >= ay, Y < by, ex * wy > ey * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        d = -s * np.sqrt(d) + redondeo; u = d / bisel
        return np.where(u > 0, 1 - (1 - np.minimum(u, 1)) ** 2, 2 * u), np.float32(bisel)
    return Forma((x0, y0, x1, y1), f)
def funde(k, *formas):
    """Une formas como si fueran plastilina."""
    c = [f.caja for f in formas]; caja = (min(b[0] for b in c), min(b[1] for b in c), max(b[2] for b in c), max(b[3] for b in c))
    def f(X, Y):
        F, p = formas[0].f(X, Y)
        for g in formas[1:]:
            G, q = g.f(X, Y); F, p = mezcla_campos(F, p, G, q, k)
        return F, p
    return Forma(caja, f)
def mezcla_campos(F, p, G, q, k):
    w = c01(.5 + .5 * (F - G) / k); return F * w + G * (1 - w) + k * w * (1 - w), p * w + q * (1 - w)

# ---------------------------------------------------------------- pintura
class Capa:
    """Una pieza ya iluminada, sobre la que se dibujan cara, manchas y brillos."""
    def __init__(s, X, Y, C, A, vent, h): s.X, s.Y, s.C, s.A, s.vent, s.h = X, Y, C, A, vent, h
    def zona(s, x, y, r):
        """La misma capa recortada alrededor de un punto: los detalles pequenos salen mucho mas rapido."""
        k = (np.abs(s.X - x) < r) & (np.abs(s.Y - y) < r); i, j = np.flatnonzero(k.any(1)), np.flatnonzero(k.any(0))
        v = (slice(i[0], i[-1] + 1), slice(j[0], j[-1] + 1)) if len(i) else (slice(0, 1), slice(0, 1))
        return Capa(s.X[v], s.Y[v], s.C[v], s.A[v], None, s.h)
    def mezcla(s, color, m):
        s.C += (f32(color) - s.C) * (m * s.A)[..., None]; return s
    def suma(s, color, m):
        s.C += f32(color) * (m * s.A)[..., None]; return s
    def disco(s, x, y, r, suave=1.): return c01((r - np.hypot(s.X - x, s.Y - y)) / suave + .5)
    def segmento(s, ax, ay, bx, by, w):
        X, Y = s.X, s.Y; q = c01(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2 + 1e-6))
        return c01(w - np.hypot(X - ax - q * (bx - ax), Y - ay - q * (by - ay)) + .5)
    def ojo(s, ex, ey, lado, p, e=1., rx=27., ry=32., borde=(10, 66, 48), blanco=(255, 255, 253), pupila=(12, 34, 34), iris=(38, 120, 92), rpup=14.5, tinta=TINTA):
        """Ojo de la casa: parpadea, se enoja, se aprieta y queda en X segun la pose."""
        s = s.zona(ex, ey, max(rx, ry) * e * 1.75 + 6); X, Y, ca = s.X, s.Y, p['cara']; rx, ry0 = rx * e, ry * e; ry = ry0 * p['ojo']; seg = s.segmento
        if p['apretado'] > .5:
            w, a = 4.2 * e, 19 * e
            return s.mezcla(tinta, np.maximum(seg(ex + lado * a, ey - a * .75, ex - lado * a * .7, ey, w), seg(ex - lado * a * .7, ey, ex + lado * a, ey + a * .75, w)) * ca)
        if p['muerto'] > .5:
            w, a = 4. * e, 15 * e
            return s.mezcla(tinta, np.maximum(seg(ex - a, ey - a, ex + a, ey + a, w), seg(ex - a, ey + a, ex + a, ey - a, w)) * ca)
        if ry < 6 * e:
            return s.mezcla(tinta, np.maximum(seg(ex - rx * .8, ey, ex, ey + 6 * e, 3.6 * e), seg(ex, ey + 6 * e, ex + rx * .8, ey, 3.6 * e)) * ca)
        en = p['enojo']; q = np.hypot((X - ex) / rx, (Y - ey) / ry); M = c01((1 - q) * min(rx, ry) + .5)
        linea = lambda x: ey - ry * (1.2 - 1.0 * en) + (x - ex) * -lado * .55 * en
        abierto = c01(Y - linea(X) + .5); M = M * abierto * ca
        s.mezcla(borde, c01((1.13 - q) * min(rx, ry) + .5) * abierto * ca * .8)
        so = c01((Y - ey + ry) / (ry * 1.1))[..., None]; bl = f32(blanco); col = bl * f32((.737, .839, .822)) * (1 - so) + bl * so
        s.C += (col - s.C) * (M * s.A)[..., None]
        px, py = ex + (p['mirax'] * 9 - lado * 3) * e, ey + (3 + p['miray'] * 9) * e; rp = rpup * e * p['pup']
        P = np.hypot((X - px) / rp, (Y - py) / (rp * 1.14)); s.mezcla(pupila, c01((1 - P) * rp + .5) * M)
        s.mezcla(iris, c01((.8 - np.hypot((X - px) / rp, (Y - py - rp * .35) / rp)) * rp) * c01((1 - P) * rp) * M * .55)
        s.mezcla((255, 255, 255), s.disco(px - 5 * e, py - 6 * e, 5.2 * e) * M); s.mezcla((255, 255, 255), s.disco(px + 5 * e, py + 5 * e, 2.4 * e) * M * .8)
        if en > .05:
            xa, xb = ex - lado * rx, ex + lado * rx * 1.05
            s.mezcla(tinta, seg(xa, linea(xa), xb, linea(xb), 4.4 * e) * ca * c01(en * 2))
        return s
    def boca(s, bx, by, p, e=1., ancho=25., tinta=TINTA, lengua=(240, 108, 112), dentro=(70, 14, 34), diente=(250, 255, 244)):
        s = s.zona(bx, by, max(ancho * e * p['bw'], 75 * e * max(p['boca'], .3) * max(1, ancho / 25)) + 14); X, Y, ca = s.X, s.Y, p['cara']; bw = ancho * e * p['bw']; q = np.clip((X - bx) / bw, -1, 1); den = np.abs(X - bx) < bw
        cur = 1 - q * q; ab = p['boca'] * 46 * e * min(1.2, ancho / 25)
        sup = by + p['sonrisa'] * 9 * e * cur - ab * .30 * cur ** .5; inf = sup + (3.2 * e + ab) * cur ** .5
        M = np.minimum(c01(Y - sup + .5), c01(inf - Y + .5)) * den
        s.mezcla(tinta, np.minimum(c01(Y - sup + 3.5 * e), c01(inf - Y + 3. * e)) * den * ca)
        if p['boca'] > .12:
            s.mezcla(dentro, M * ca)
            s.mezcla(lengua, c01((1 - np.hypot((X - bx) / (bw * .66), (Y - inf - 1 * e) / (ab * .48 + 1))) * 12) * M * ca)
            for lado in (-1, 1):
                f = (Y - sup) / (13 * e * min(1, p['boca'] * 1.6)); s.mezcla(diente, c01((1 - f) * 6.5 * e - np.abs(X - bx - lado * bw * .46) + .5) * M * ca)
        return s

class Lienzo:
    """Acumula piezas de atras hacia delante y aplica la deformacion de la pose a todas."""
    def __init__(s, p=None, alto=300., medio=74., px=N, ss_=2):
        """alto y medio (medio ancho) del cuerpo: con ellos se dobla, cae sin hundirse y se calcula la sombra."""
        s.p = {**POSE, **(p or {})}; s.alto, s.medio, s.px, s.ss = alto, medio, px, ss_; s.M = px * ss_; s.h = N / s.M
        s.rgb = np.zeros((s.M, s.M, 3), np.float32); s.a = np.zeros((s.M, s.M), np.float32)
    def rejilla(s, x0, y0, x1, y1):
        i = [max(0, min(s.M, int(math.floor(v / s.h)))) for v in (x0, y0)]; j = [max(0, min(s.M, int(math.ceil(v / s.h)) + 1)) for v in (x1, y1)]
        w = (slice(i[1], j[1]), slice(i[0], j[0]))
        return w, *np.meshgrid((np.arange(i[0], j[0], dtype=np.float32) + .5) * s.h, (np.arange(i[1], j[1], dtype=np.float32) + .5) * s.h)
    # --- pose: del dibujo al lienzo (va) y al reves (vuelve)
    def va(s, x, y):
        p = s.p; e = p['esc']; t = (SUELO - y) / s.alto
        x = (x - 256) * e / math.sqrt(p['est']) + p['lag'] * max(t, 0) ** 1.6; y = -(SUELO - y) * e * p['est']
        g = math.radians(p['giro']); c, z = math.cos(g), math.sin(g); k = abs(math.sin(g))
        x, y = x * c - y * z, x * z + y * c
        return x + p['cx'] - k * s.alto * .5 * math.copysign(1, p['giro']), y + SUELO - p['alto_y'] - k * s.medio
    def vuelve(s, X, Y):
        p = s.p; g = math.radians(p['giro']); c, z = math.cos(g), math.sin(g); k = abs(math.sin(g)); e = p['esc']
        X = X - p['cx'] + k * s.alto * .5 * math.copysign(1, p['giro']); Y = Y - SUELO + p['alto_y'] + k * s.medio
        X, Y = X * c + Y * z, -X * z + Y * c; y = Y / (e * p['est']); t = -y / s.alto
        return (X - p['lag'] * np.maximum(t, 0) ** 1.6) * math.sqrt(p['est']) / e + 256, y + SUELO
    def pieza(s, forma, mat, contacto=.38, volumen=1.):
        """Ilumina una forma y devuelve su Capa, sin ponerla todavia en el lienzo."""
        x0, y0, x1, y1 = forma.caja; xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        q = [s.va(x, y) for x in (x0, xm, x1) for y in (y0, ym, y1)]; m = 16
        w, X, Y = s.rejilla(min(a for a, _ in q) - m, min(b for _, b in q) - m, max(a for a, _ in q) + m, max(b for _, b in q) + m)
        if X.shape[0] < 3 or X.shape[1] < 3: return None
        x, y = s.vuelve(X, Y); F, prof = forma.f(x, y); gy, gx = np.gradient(F, s.h); D = F / np.maximum(np.hypot(gx, gy), 1e-4)
        A = c01(D * 1.1 + .5)
        if contacto:   # oscurece lo que queda justo detras: separa las piezas sin contornos
            s.rgb[w] *= (1 - contacto * np.exp(-(np.maximum(-D, 0) / 9) ** 2))[..., None]
        H = np.sqrt(np.clip(F, 0, None) + 1e-3) * prof * volumen; hy, hx = np.gradient(H, s.h); inv = 1 / np.sqrt(hx * hx + hy * hy + 1)
        nx, ny, nz = -hx * inv, -hy * inv, inv
        k = c01(.16 + .74 * c01(nx * -.42 + ny * -.66 + nz * .62))[..., None]; C = mat['osc'] * (1 - k) + mat['med'] * k
        sub = c01(nx * .45 + ny * .72 + .30) * (1 - nz * .35); C += (mat['cla'] - C) * (ss(.25, 1.1, sub) * mat['rebote'])[..., None]
        alto = c01(nx * -.45 + ny * -.70 + nz * .55); C += (mat['cla'] - C) * (alto ** 5 * .42)[..., None]
        C += (mat['cla'] - C) * ((1 - nz) ** 3 * mat['borde'])[..., None]
        C += (255 - C) * (c01(nx * -.36 + ny * -.55 + nz * .75) ** mat['dureza'] * mat['brillo'])[..., None]
        return Capa(x, y, C, A, w, s.h)
    def pon(s, capa, opacidad=1.):
        if capa is None: return
        a = capa.A * opacidad; w = capa.vent; s.rgb[w] = s.rgb[w] * (1 - a)[..., None] + np.clip(capa.C, 0, 255) * a[..., None]; s.a[w] = s.a[w] * (1 - a) + a
    def dibuja(s, forma, mat, **k): s.pon(s.pieza(forma, mat, **k))
    def particulas(s, lista, mat):
        """En coordenadas de lienzo: no se deforman con la pose."""
        p, s.p = s.p, dict(POSE)
        for x, y, r in lista: s.dibuja(elipse(x, y, r, r), mat, contacto=0)
        s.p = p
    def estela(s, cx, cy, r0, r1, a0, a1, color, fuerza):
        """Arco de velocidad de un arma, de a0 (cola) a a1 (filo), en grados."""
        if fuerza <= .01 or abs(a1 - a0) < 2: return
        q = s.va(cx, cy); R = r1 * s.p['esc'] * 1.3; w, X, Y = s.rejilla(q[0] - R, q[1] - R, q[0] + R, q[1] + R); x, y = s.vuelve(X, Y)
        r = np.hypot(x - cx, y - cy); an = np.degrees(np.arctan2(y - cy, x - cx)); u = ((an - a0) * np.sign(a1 - a0)) % 360 / abs(a1 - a0)
        m = (r - r0) / (r1 - r0); a = np.where(u <= 1, u ** 1.6, 0) * ss(0, .75, m) * ss(1, .93, m) * fuerza
        s.rgb[w] = s.rgb[w] * (1 - a)[..., None] + f32(color) * a[..., None]; s.a[w] = s.a[w] * (1 - a) + a
    def imagen(s):
        """RGBA uint8 sin sombra, con destello y desvanecido aplicados."""
        rgb, a = s.rgb, s.a[..., None]
        if s.p['destello'] > 0: rgb = rgb + (f32((255, 250, 225)) * a - rgb) * s.p['destello']
        q = lambda z: z.reshape(s.px, s.ss, s.px, s.ss, -1).mean((1, 3)); a, rgb = q(a), q(rgb)
        return np.dstack([np.clip(rgb / np.maximum(a, 1e-4), 0, 255), a * 255 * s.p['alfa']]).round().astype(np.uint8)
    def sombra(s): return sombra(s.p['cx'], s.medio * s.p['esc'] * (1 + .9 * abs(math.sin(math.radians(s.p['giro'])))), s.p['alto_y'], s.p['alfa'])

def sombra(cx, medio_ancho, altura=0., alfa=1.):
    """Lo que la app necesita para dibujarla: cx, radio x, radio y (fraccion de 512) y opacidad."""
    lej = 1 / (1 + altura / 130); return [round(v, 4) for v in (cx / N, (medio_ancho * 1.02 * lej + 8) / 1.265 / N, (17 * lej + 3) / N, .46 * lej * alfa)]
def con_sombra(img, so, fondo=None):
    """Compone la sombra igual que la app; solo para portadas y vistas previas."""
    M = img.shape[0]; g = (np.arange(M) + .5) / M; X, Y = np.meshgrid(g, g); cx, rx, ry, al = so
    s = np.exp(-(((X - cx) / rx) ** 2 + ((Y - SUELO / N) / ry) ** 2) ** 1.3) * al; a = img[..., 3] / 255.
    t = a + s * (1 - a); rgb = img[..., :3] * a[..., None] + f32(COLOR_SOMBRA) * (s * (1 - a))[..., None]
    return np.dstack([rgb / np.maximum(t, 1e-4)[..., None], t * 255]).round().clip(0, 255).astype(np.uint8)
