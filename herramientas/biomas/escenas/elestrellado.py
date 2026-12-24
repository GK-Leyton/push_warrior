"""Santuario de la Estrella: plataforma rota en el vacio, aro de piedra y una estrella viva detras del enemigo."""
from motor3d import *

NOMBRE = 'Santuario de la Estrella'
ORO, VIO, AZU = lineal(255, 200, 96), lineal(150, 84, 255), lineal(90, 150, 255)
PIEDRA, LADO, CRIS, METAL = 1, 2, 3, 4
ESTRELLA = (0., 4.75, 9.)          # centro del aro y de la estrella
OBEL = [(-3.35, 2.9, 2.0, .42, .15), (3.4, 3.2, 1.75, .42, -.2), (-4.9, 6.4, 2.9, .55, .3), (5.0, 6.8, 3.2, .55, -.25)]   # x, z, medio alto, medio ancho, giro
CRISTALES = [(-4.15, 0, 1.7, 1.15, .2, (-.35, 1, -.1)), (-3.75, 0, 1.35, .7, .14, (.4, 1, -.3)), (-4.5, 0, 1.3, .6, .12, (-.7, 1, -.2)), (4.2, 0, 1.9, 1.25, .22, (.3, 1, -.15)), (3.8, 0, 1.45, .65, .13, (-.45, 1, -.2)), (4.65, 0, 1.6, .7, .13, (.75, 1, -.1))]


class Escena:
    def __init__(s, n=720, k=2):
        s.n = n; cam = s.cam = Camara((0, 2.3, -8.5), (0, 1.75, 0), .42, n * k); s.k = k
        s.fondo = s._hornea(s._islas(), cam, lejos=.62); s.centro = s._hornea(s._templo(), cam, principal=True)
        s.sueltas = [(s._hornea(w, cam), a, c, f) for w, a, c, f in s._flotantes()]
        s._cielo(); s._polvo()

    # ---------- geometria ----------
    def _templo(s):
        m = Mundo(); m.pon(disco((0, -.35, 2.6), 5.7, .35, .16, 3), PIEDRA); m.pon(disco((0, .06, 2.6), 3.05, .07, 0), PIEDRA)
        g = np.random.default_rng(8)
        for i in range(15):   # la piedra cuelga, desgarrada, bajo la plataforma
            a = i / 15 * TAU + g.uniform(-.1, .1); r = g.uniform(3.2, 5.); m.pon(roca((np.cos(a) * r, -2.3 - g.uniform(0, .5), 2.6 + np.sin(a) * r), g.uniform(.8, 1.3), 40 + i, 14, (1, g.uniform(1, 1.7), 1)), PIEDRA)
        m.pon(roca((0, -4.6, 2.8), 3.4, 77, 18, (1.2, .9, 1)), PIEDRA)
        for x, z, h, w, gi in OBEL:
            m.pon(caja((x, .16, z), (w * 1.6, .16, w * 1.6), .04, gi), PIEDRA); m.pon(caja((x, .42, z), (w * 1.28, .12, w * 1.28), .04, gi), METAL)
            m.pon(caja((x, h + .5, z), (w, h, w), .06, gi, .34), LADO); m.pon(cristal((x, 2 * h + .72, z), w * 1.5, w * .42), CRIS)
        m.pon(aro(ESTRELLA, 3.15, .34, .3, ((.62, .13), (2.15, .1), (4.71, .55))), LADO); m.pon(aro(ESTRELLA, 2.72, .06, .2, ((.62, .16), (4.71, .7))), METAL)
        for i in range(12):
            a = i * TAU / 12 + TAU / 24
            if min(abs((a - c + np.pi) % TAU - np.pi) for c in (.62, 2.15, 4.71)) > .3: m.pon(cristal((np.cos(a) * 3.5, ESTRELLA[1] + np.sin(a) * 3.5, 9), .5, .13, (np.cos(a), np.sin(a), 0), 4), METAL)
        for x, y, z, h, w, e in CRISTALES: m.pon(cristal((x, y, z), h, w, e), CRIS); m.pon(roca((x * 1.01, 0, z), w * 1.5, int(abs(x) * 100), 12), PIEDRA)
        for i, (x, z, t) in enumerate(((-2.7, 1.1, .2), (2.55, .9, .16), (-2.2, 5.4, .3), (2.5, 5.6, .26), (3.1, 1.3, .1), (-3.1, .7, .11), (4.6, 4.6, .4), (-4.5, 4.4, .36))): m.pon(roca((x, t * .4, z), t, 90 + i, 12), PIEDRA)
        return m

    def _islas(s):
        m = Mundo(); g = np.random.default_rng(21)
        for i, (x, y, z, t) in enumerate(((-9.5, -1.5, 22, 2.6), (10, -.6, 24, 3), (-5.5, -3.6, 27, 2.6), (6.2, -3.8, 21, 2.2), (-13.5, 5, 30, 1.9), (13, 7.2, 31, 1.7), (1.5, -5.4, 26, 2.8))):
            m.pon(roca((x, y - t * .6, z), t, 200 + i, 16, (1.25, 1.3, 1)), PIEDRA)
            for j in range(4): h = g.uniform(.5, 1.5) * t * .55; m.pon(caja((x + g.uniform(-.8, .8) * t, y + h * .6, z + g.uniform(-.4, .4) * t), (t * .1, h, t * .1), .05, g.uniform(0, 1), .4), LADO)
        return m

    def _flotantes(s):
        g = np.random.default_rng(5); r = []
        for k, lista in enumerate((((-3.1, 5.6, 7.5, .42), (-3.9, 6.6, 8.2, .24), (-2.5, 7.4, 8.8, .3)), ((3.5, 6.1, 7.4, .36), (2.75, 7.2, 8.6, .26), (4.5, 7.4, 8.8, .4)), ((-4.0, 3.5, 1.5, .2), (4.15, 3.95, 1.6, .24), (-3.4, 4.7, 2.4, .15), (3.55, 4.8, 2.5, .13)))):
            m = Mundo()
            for i, (x, y, z, t) in enumerate(lista): m.pon(roca((x, y, z), t, 300 + 10 * k + i, 14, (1, 1.25, 1)), LADO)
            r.append((m, (5., 6., 9.)[k], 1, k * .37))
        return r

    # ---------- materiales y luces ----------
    def _hornea(s, mundo, cam, lejos=0., principal=False):
        c = Capa(mundo, cam); p = c.p; roc = (c.m == PIEDRA) | (c.m == LADO); q = p * 1.3; g = fbm(q, 5)
        alb = mezcla(lineal(66, 54, 98), lineal(150, 132, 178), tramo(.28, .72, g)[:, None]) * mezcla(.75, 1.1, fbm(p * 7, 3))[:, None]; bri = np.where(roc, .16, 0.).astype(F); dur = 24
        emi = np.zeros((len(p), 3), F); marca = np.zeros(len(p), F)
        if principal:
            piso = (c.m == PIEDRA) & (p[:, 1] > -.02) & (c.N[:, 1] > .8) & (np.hypot(p[:, 0], p[:, 2] - 2.6) < 5.6)
            x, z = p[:, 0], p[:, 2] - 2.6; R = np.hypot(x, z); A = np.arctan2(x, z)
            an = np.floor(R / .82); par = 6 + an * 5; j1 = np.abs((R / .82) % 1 - .5) * 2; j2 = np.abs((A / TAU * par + .37 * an) % 1 - .5) * 2 * TAU * R / np.maximum(par, 1) / .82
            borde = TAU * R / np.maximum(par, 1) / .82; junta = np.maximum(tramo(.94, .99, j1), tramo(borde - .06, borde - .01, j2)) * (R > .8)
            tono_l = azar((an * 31).astype(int), np.floor(A / TAU * par + .37 * an + .5).astype(int), an.astype(int) * 0)
            alb = np.where(piso[:, None], alb * (mezcla(.72, 1.25, tono_l) * (1 - .75 * junta))[:, None], alb); bri = np.where(piso, .5 * (1 - junta) * mezcla(.5, 1.3, fbm(p * 3, 3)), bri)
            est = s._sello(x, z); gr = fbm(p * 5 + 3, 4); marca = np.where(piso, est * tramo(.22, .42, gr), 0)
            for ox, oz, h, w, gi in OBEL:   # surcos de energia que suben por los obeliscos
                sel = (c.m == LADO) & (np.hypot(x - ox, p[:, 2] - oz) < w * 1.6); co, si = np.cos(gi), np.sin(gi); lx = co * (x - ox) - si * (p[:, 2] - oz); y = p[:, 1] - .5
                zig = .13 * np.abs((y * 1.15) % 1 - .5) * 2 - .06; ln = np.minimum(np.abs(np.abs(lx) - .06 - np.abs(zig) * w * 2), np.abs((y * 1.15) % 1 - .5) * .9 + .0 * y)
                marca = np.where(sel & (np.abs(lx) < w * .62) & (y > .25) & (c.N[:, 2] < -.6), tramo(.035, .012, ln), marca)
            aroS = (c.m == LADO) & (p[:, 2] > 8.4) & (np.abs(x) < 4); ra = np.hypot(x, p[:, 1] - ESTRELLA[1]); aa = np.arctan2(p[:, 1] - ESTRELLA[1], x) / TAU * 36
            f = (aa % 1) - .5; ru = np.minimum(np.abs(f), np.abs(np.abs(ra - 3.15) - .1 - .06 * np.sin(np.floor(aa) * 2.4)) * 2 + (np.abs(f) > .27)); marca = np.where(aroS & (np.abs(ra - 3.15) < .2) & (c.N[:, 2] < -.6), tramo(.12, .05, ru), marca)
        met = c.m == METAL; alb = np.where(met[:, None], lineal(196, 142, 62) * mezcla(.35, 1., g)[:, None], alb); bri = np.where(met, 1.3, bri)
        cri = c.m == CRIS; alb = np.where(cri[:, None], lineal(120, 70, 220), alb); bri = np.where(cri, 1.8, bri)
        c.relieve(2.6, .5, roc); c.relieve(9., .16, roc | met)
        alb = alb * (1 - .92 * marca[:, None])
        fr = np.clip(1 + (c.N * c.d).sum(-1), 0, 1)
        S = v(*ESTRELLA) + v(0, .3, -.4); so = c.sombra(S, 14) if principal else 1.
        amb = alb * (lineal(98, 84, 170) * (.55 + .45 * c.N[:, 1:2]) + lineal(70, 44, 110) * .35) * c.ao[:, None] * .4
        relleno = c.luz(v(-7, 9, -9), lineal(168, 160, 255) * .8, alb, bri * .5, dur, envuelve=.15)
        estrella = c.luz(S, ORO * 2.7, alb, bri * 1.3, dur, 5.2, so, .12) + (fr ** 3 * c.ao * np.clip(.4 + .6 * c.N[:, 1], 0, 1))[:, None] * ORO * .5
        luces = [reduce(c.imagen(amb + relleno * (1 if not lejos else .6)), s.k), reduce(c.imagen(estrella * (1 if principal else 1.3)), s.k)]
        izq = der = None
        if principal:
            izq = c.luz(v(-4.0, .9, 1.0), VIO * 3.4, alb, bri, 18, 1.1, envuelve=.2); der = c.luz(v(4.05, 1., 1.1), VIO * 3.4, alb, bri, 18, 1.1, envuelve=.2)
            sello = c.luz(v(0, .5, 2.6), ORO * 1.3, alb, bri * .3, 12, 1.6, envuelve=.3)
            nuc = (.35 + 1.3 * (1 - fr) ** 2 + 1.2 * fr ** 4)[:, None] * mezcla(VIO, lineal(206, 130, 255), np.clip(p[:, 1:2] * .5, 0, .6)) * .34 * mezcla(.6, 1.35, fbm(p * 4, 3))[:, None]
            ci = np.where((cri & (p[:, 0] < 0))[:, None], nuc, 0); cd = np.where((cri & (p[:, 0] >= 0))[:, None], nuc, 0)
            luces += [reduce(c.imagen(izq + ci), s.k), reduce(c.imagen(der + cd), s.k), reduce(c.imagen(marca[:, None] * lineal(255, 168, 44) * 1.5 + sello), s.k)]
            s.altura = reduce(c.imagen(np.where(piso, 1., 0).astype(F)), s.k)[..., 0]
        a = reduce(c.imagen(np.ones(len(p), F)), s.k)
        if lejos:   # aire violeta entre la camara y lo lejano
            aire = lineal(92, 50, 150) * .55; luces[0] = luces[0] * (1 - lejos) + aire * lejos * a; luces[1] *= .8
        return a, luces

    @staticmethod
    def _sello(x, z):
        """Estrella de ocho puntas con aros, grabada en el centro."""
        R = np.hypot(x, z); A = np.arctan2(x, z); m = np.zeros(len(x), F)
        for r, w in ((2.86, .03), (2.62, .014), (1.0, .02)): m = np.maximum(m, tramo(w * 1.8, w * .7, np.abs(R - r)))
        for n, r, rin, w in ((8, 2.55, 1.02, .026), (4, 2.55, .62, .02)):
            k = np.pi / n; a = np.abs((A + k) % (2 * k) - k); px, pz = R * np.cos(a), R * np.sin(a); bx, bz = rin * np.cos(k), rin * np.sin(k); dx, dz = bx - r, bz; t = np.clip(((px - r) * dx + pz * dz) / (dx * dx + dz * dz), 0, 1); m = np.maximum(m, tramo(w * 1.8, w * .7, np.hypot(px - r - t * dx, pz - t * dz)))
        q = np.abs(((A / TAU * 48) % 1) - .5) * TAU * R / 48; return np.maximum(m, tramo(.03, .012, q) * (np.abs(R - 2.74) < .07))

    # ---------- cielo ----------
    def _cielo(s):
        n = s.n; e = (np.arange(n) + .5) / n; s.X, s.Y = np.meshgrid(e, e); s.ex, s.ey = s.cam.pantalla(ESTRELLA); X, Y = s.X, s.Y
        def campo(z, esc, o=6): return fbm(np.stack([X * esc, Y * esc, np.full_like(X, z)], -1).astype(F), o)
        w1, w2 = campo(1.3, 3.2, 4), campo(8.7, 3.2, 4); q = np.stack([X * 3.4 + w1 * 2.2, Y * 3.0 + w2 * 2.2, np.full_like(X, 4.)], -1).astype(F); s.neb = fbm(q, 6); s.neb2 = fbm(q * 1.7 + 31, 6); s.bruma = campo(12., 7., 5); s.hilo = 1 - np.abs(campo(20., 5., 5) - .5) * 2
        s.dx, s.dy = X - s.ex, Y - s.ey; s.r = np.hypot(s.dx, s.dy); s.a = np.arctan2(s.dy, s.dx)
        g = np.random.default_rng(2); N = 330; s.px, s.py = g.uniform(0, n, N), g.uniform(0, n * .72, N); s.pr = (g.power(.35, N) * 1.1 + .75) * n / 720; s.pf = g.uniform(0, 1, N); s.pc = g.integers(1, 4, N); s.pb = g.uniform(.25, 1, N) * (s.pr * 720 / n) ** 1.6
        s.pcol = np.where((g.uniform(size=N) < .3)[:, None], ORO, np.where((g.uniform(size=N) < .5)[:, None], lineal(196, 190, 255), lineal(255, 255, 255))).astype(F)

    def _polvo(s):
        g = np.random.default_rng(12); N = 85; s.qx = g.uniform(-4.6, 4.6, N); s.qz = g.uniform(-1.8, 6.5, N); s.qa = g.uniform(1.2, 4.2, N); s.qf = g.uniform(0, 1, N); s.qr = g.uniform(.9, 2.1, N); s.qv = g.integers(1, 3, N); s.qo = g.uniform(.08, .3, N); s.qc = np.where((g.uniform(size=N) < .62)[:, None], ORO, lineal(190, 130, 255)).astype(F)

    def cielo(s, u):
        d1 = fluye(s.neb, 46, -12, u); d2 = fluye(s.neb2, -34, 16, u); Y = s.Y[..., None]
        c = mezcla(lineal(9, 7, 32), lineal(40, 20, 78), np.clip(Y * 1.5, 0, 1)); c = c + tramo(.42, .8, d1)[..., None] * lineal(136, 48, 196) * .42 + (tramo(.5, .82, d2) * tramo(1, .2, s.Y))[..., None] * lineal(44, 92, 220) * .5
        c = c * mezcla(1.15, .35, tramo(.45, .75, fluye(s.neb2[::-1], 30, 10, u)))[..., None]
        im = c.astype(F); b = s.pb * (.35 + .65 * late(u, s.pc, s.pf) ** 2); puntos(im, s.px, s.py, s.pr, s.pcol, b * 1.1)
        for i in np.argsort(-s.pb)[:9]:   # las mayores destellan en cruz
            f = b[i] * .5; x, y = s.px[i], s.py[i]; L = 7 * s.n / 720 * (1 + late(u, s.pc[i], s.pf[i])); k = np.arange(-int(L * 2), int(L * 2) + 1)
            for ax in (0, 1): puntos(im, x + k * (1 - ax), y + k * ax, np.full(len(k), .7), np.broadcast_to(s.pcol[i], (len(k), 3)), f * np.exp(-(np.abs(k) / L) ** 1.1 * 2.2))
        for t0, x0, y0, dx, dy in ((.12, .08, .06, .36, .13), (.58, .97, .16, -.32, .15), (.8, .3, .02, .3, .08)):   # fugaces que nacen y mueren dentro del bucle
            k = (u - t0) / .11
            if 0 < k < 1: h = np.linspace(0, 1, 46); q = k - h * .34; puntos(im, (x0 + dx * q) * s.n, (y0 + dy * q) * s.n, 1.5 * (1 - h * .7) * s.n / 720, np.tile(lineal(255, 240, 214), (46, 1)), np.sin(np.pi * k) * (1 - h) ** 1.6 * 1.3 * (q > 0))
        # la estrella: nucleo, corona viva y rayos que giran un paso exacto por bucle
        r, a = s.r / .062, s.a; pul = 1 + .1 * np.sin(TAU * 2 * u) + .05 * np.sin(TAU * 5 * u + 1)
        co = sum(np.sin(a * k + TAU * w * u + f) / j for j, (k, w, f) in enumerate(((5, 1, 0), (9, -2, 1.3), (14, 2, 2.1), (23, -3, .4)), 1)); nuc = tramo(1.12 + .035 * co, .8 + .035 * co, r)
        def rayos(k, giro, dur): return np.abs(np.cos((a + giro) * k / 2)) ** dur
        ry = rayos(8, TAU / 8 * u, 26) * np.exp(-s.r * 4.6) * 1.5 + rayos(8, TAU / 16 - TAU / 8 * u, 60) * np.exp(-s.r * 6.5) + rayos(24, TAU / 24 * 2 * u, 9) * np.exp(-s.r * 11) * .8
        filo = rayos(4, np.pi / 4 * 2, 420) * np.exp(-s.r * 5.) * 1.7
        lla = np.exp(-np.maximum(r - 1, 0) * (1.55 - .3 * co)) * (r > .8)
        im += (nuc[..., None] * lineal(255, 238, 200) * 3.2 + (lla * 1.1)[..., None] * lineal(255, 176, 70) * 1.5 + ((ry + filo) * .5)[..., None] * lineal(255, 214, 140) + (np.exp(-s.r * 7.5) * .5)[..., None] * lineal(255, 132, 66) + (np.exp(-s.r * 3.6) * .16)[..., None] * lineal(200, 70, 220)) * pul
        return im

    def cuadro(s, u):
        c = s.cielo(u); n = s.n; Lz = .92 + .16 * late(u, 2) + .05 * np.sin(TAU * 5 * u + 1)
        a, l = s.fondo; c = c * (1 - a) + l[0] + l[1] * Lz
        ne = tramo(.38, .75, fluye(s.bruma, 90, 0, u)) * tramo(.4, .74, s.Y); c = mezcla(c, lineal(84, 42, 150) * .55, (ne * .55)[..., None])
        def flota(capa, amp, cic, f):
            a, l = capa; d = amp * n / 720 * np.sin(TAU * (cic * u + f)); im = np.concatenate([a, l[0] + l[1] * Lz], -1); i = int(np.floor(d)); t = d - i; return (np.roll(im, i, 0) * (1 - t) + np.roll(im, i + 1, 0) * t)
        for k in (0, 1): q = flota(*s.sueltas[k]); c = c * (1 - q[..., :1]) + q[..., 1:]
        a, l = s.centro; pi, pd, ps = .55 + .75 * late(u, 2, .1), .55 + .75 * late(u, 2, .6), .55 + .7 * late(u, 3, .25)
        c = c * (1 - a) + l[0] + l[1] * Lz + l[2] * pi + l[3] * pd + l[4] * ps
        q = flota(*s.sueltas[2]); c = c * (1 - q[..., :1]) + q[..., 1:]
        # rayos de luz que bajan de la estrella y neblina rasante
        hz = np.abs(np.sin(s.a * 7 + 1.2 * np.sin(s.a * 3 + TAU * u))) ** 3 * np.exp(-s.r * 3.2) * tramo(.05, .3, s.dy); c = c + (hz * .1 * Lz)[..., None] * ORO
        nb = tramo(.4, .8, fluye(s.bruma[:, ::-1], -110, 0, u)) * tramo(.6, .72, s.Y) * tramo(1.02, .84, s.Y) * (.35 + .65 * s.altura); c = c + (nb * .09)[..., None] * lineal(196, 150, 255)
        k = (s.qv * u + s.qf) % 1; x, y = s.cam.pantalla(np.stack([s.qx + s.qo * np.sin(TAU * (k * 1.5 + s.qf)), s.qa * k + .05, s.qz], -1)); esc = 9 / (s.qz + 8.5) * n / 720
        puntos(c, x * n, y * n, s.qr * esc, s.qc, np.sin(np.pi * k) ** .7 * (.6 + .4 * late(u, 6, s.qf)) * 1.25)
        c = resplandor(c, .62, ((4, .24), (13, .16), (38, .1))); v2 = 1 - .42 * tramo(.42, .82, np.hypot(s.X - .5, (s.Y - .5) * .95)); suelo = 1 - .38 * tramo(.76, 1, s.Y)
        return tono(c * (v2 * suelo)[..., None], .68)
