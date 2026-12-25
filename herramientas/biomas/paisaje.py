"""Paisaje configurable: cielo, lejania, escenario con luces horneadas, liquidos, fuego, particulas y brumas. Todo en bucle exacto."""
from formas import *

PISO, PIEDRA, ROCA, MADERA, HOJA, CRISTAL, METAL, LIQ, TIERRA, HUESO, LUZ, EXTRA, EXTRA2 = range(1, 14)
Z0 = 2.6   # el enemigo pisa aqui


def losetas(n, exp, semilla):
    """Ruido que se repite en los dos ejes: moverlo un periodo entero devuelve la misma imagen."""
    g = np.random.default_rng(semilla); q = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.rfftfreq(n), indexing='ij')); q[0, 0] = 1; e = np.where((q > 2.5 / n) & (q < .25), q ** -exp, 0); x = np.fft.irfft2(e * np.exp(1j * g.uniform(0, TAU, q.shape)), (n, n)); o = np.argsort(np.argsort(x.ravel())).reshape(n, n) / (n * n - 1); return o.astype(F)


T1, T2 = losetas(256, 1.7, 1), losetas(256, 1.7, 2)
def teja(t, x, y): x, y = np.broadcast_arrays(x, y); return map_coordinates(t, [y * 256 % 256, x * 256 % 256], order=1, mode='grid-wrap', prefilter=False)


class Paisaje:
    # ---- lo que cada escena cambia ----
    CIELO = ((20, 30, 80), (80, 110, 180), (200, 200, 220)); HORIZONTE = .43
    NUBES = None        # dict(luz, sombra, cubre, alto)
    ESTRELLAS = 0; ASTRO = None   # dict(x, y, r, color, tipo, rayos, halo)
    SOL = ((0, 7, 13), (255, 220, 170), 2.2)   # luz principal, desde el fondo
    RELLENO = ((-7, 9, -9), (190, 200, 255), .75); AMBIENTE = ((110, 120, 170), (80, 70, 60), .42)
    LUCES = ()          # (pos, color, fuerza, alcance, grupo 1|2|3)
    AIRE = ((150, 170, 210), .012, .03)        # color, densidad cerca, densidad lejos
    BRUMA = None        # (color, fuerza media, fuerza rasante)
    MAT = {}; SELLO = None   # (puntas, color, fuerza)
    LIQUIDO = None      # dict(tipo, color, brillo)
    FUEGOS = (); PARTICULAS = (); RAYOS = None; AVES = 0; CAUSTICA = None
    EXPO = .8; VINETA = .4; NITIDO = 0

    def escena(s, m): pass
    def lejos(s, m): pass
    def flotan(s): return []
    def cielo_extra(s, c, u): return c

    def __init__(s, n=720, k=2):
        s.n, s.k = n, k; s.cam = Camara((0, 2.3, -8.5), (0, 1.75, 0), .42, n * k); e = (np.arange(n) + .5) / n; s.X, s.Y = np.meshgrid(e.astype(F), e.astype(F))
        m = Mundo(); s.lejos(m); s.capa_l = s._hornea(m, True) if m.piezas else None
        m = Mundo(); s.escena(m); s.capa_c = s._hornea(m, False, True); s.sueltas = []
        for lista, amp, cic, f in s.flotan(): m = Mundo(); [m.pon(*q) for q in lista]; s.sueltas.append((s._hornea(m, False), amp, cic, f))
        s._cielo(); s._particulas()

    # ---------- materiales ----------
    def _hornea(s, mundo, lejos, principal=False):
        c = Capa(mundo, s.cam, 130 if lejos else 45); p = c.p; n = len(p); alb = np.zeros((n, 3), F); bri = np.zeros(n, F); emi = [np.zeros((n, 3), F) for _ in range(4)]; e = 9. if lejos else 1.; g = fbm(p * 1.3 / e, 5); g2 = fbm(p * 6 / e, 4); NG = c.N.copy()
        for k, d in s.MAT.items():
            q = np.flatnonzero(c.m == k)
            if not len(q): continue
            t = tramo(.28, .72, g[q])[:, None]; a = mezcla(lineal(*d['a']), lineal(*d['b']), t) * mezcla(.72, 1.18, g2[q])[:, None]
            if 'veta' in d: a = mezcla(a, lineal(*d['veta']), (tramo(.05, .0, np.abs(fbm(p[q] * (1.1, 5., 1.1) / e, 4) - .5)) * .7)[:, None])
            if 'cima' in d: col, um = d['cima']; w = tramo(um - .12, um + .12, NG[q, 1] + (g2[q] - .5) * .7)[:, None]; a = mezcla(a, lineal(*col) * mezcla(.78, 1.12, g[q])[:, None], w)
            if k == PISO:
                x, z = p[q, 0], p[q, 2] - Z0; j, tl = s._losas(x, z); pl = NG[q, 1] > .8; a = np.where(pl[:, None], a * (mezcla(.74, 1.22, tl) * (1 - .72 * j))[:, None], a); bri[q] = np.where(pl, d.get('bri', .2) * (1 - j), .1)
                if s.SELLO: pu, col, fu = s.SELLO; w = np.where(pl, s._sello(x, z, pu) * tramo(.2, .42, g2[q]), 0); emi[2][q] += w[:, None] * lineal(*col) * fu; a = a * (1 - .85 * w[:, None])
            else: bri[q] = d.get('bri', .08)
            if 'grieta' in d:
                col, gr, es, an = d['grieta']; r = np.abs(fbm(p[q] * es / e + 5, 4) - .5); w = tramo(an, an * .25, r) * tramo(.35, .6, fbm(p[q] * es * .37 / e + 40, 3)); emi[gr][q] += w[:, None] * lineal(*col) * d.get('fu', 1.6); a = a * (1 - .9 * w[:, None])
            if 'emi' in d: col, gr, fu = d['emi']; fr = np.clip(1 + (c.N[q] * c.d[q]).sum(-1), 0, 1); emi[gr][q] += ((.35 + 1.2 * (1 - fr) ** 2 + 1.1 * fr ** 4) * mezcla(.6, 1.35, g2[q]))[:, None] * lineal(*col) * fu
            alb[q] = a; r = d.get('rel', .5)
            if r: sel = np.zeros(n, bool); sel[q] = True; c.relieve(2.6 / e, r, sel); c.relieve(9. / e, r * .35, sel)
        S = v(*s.SOL[0]); so = c.sombra(S, 16) if principal else np.ones(n, F); L = lineal(*s.SOL[1]) * s.SOL[2]; fr = np.clip(1 + (c.N * c.d).sum(-1), 0, 1)
        Ls = s.p_sol(p, S) if lejos else S
        sol = c.luz(Ls, L, alb, bri * 1.3, 24, 0, so, .15) + (fr ** 3 * c.ao * np.clip(.4 + .6 * c.N[:, 1], 0, 1) * (.3 + .7 * so))[:, None] * L * .16
        ar, ab, fa = s.AMBIENTE; est = alb * (lineal(*ar) * (.55 + .45 * c.N[:, 1:2]) + lineal(*ab) * (.35 - .3 * c.N[:, 1:2])) * c.ao[:, None] * fa * 1.6
        P, col, fu = s.RELLENO; est = est + c.luz(v(*P), lineal(*col) * fu, alb, bri * .5, 24, envuelve=.2)
        if not lejos:
            for P, col, fu, al, gr in s.LUCES: emi[gr] += c.luz(v(*P), lineal(*col) * fu, alb, bri, 18, al, envuelve=.25)
        col, dc, dl = s.AIRE; tr = np.exp(-np.maximum(c.t - (12 if lejos else 9), 0) * (dl if lejos else dc))[:, None]; est = est * tr + lineal(*col) * (1 - tr) * .8; capas = [est + emi[0] * tr, sol * tr] + [e_ * tr for e_ in emi[1:]]
        a = reduce(c.imagen(np.ones(n, F)), s.k); im = [reduce(c.imagen(x), s.k) for x in capas]
        if principal:
            li = reduce(c.imagen((c.m == LIQ).astype(F)), s.k)[..., 0]; w = np.maximum(a, 1e-3); s.mundoP = reduce(c.imagen(p), s.k) / w; s.liq = li; s.plano = reduce(c.imagen(np.clip(NG[:, 1], 0, 1) * (p[:, 1] < 1.2)), s.k)[..., 0]
        return a, [x if x.any() else None for x in im]

    @staticmethod
    def p_sol(p, S): return S * 8

    @staticmethod
    def _losas(x, z):
        R = np.hypot(x, z); A = np.arctan2(x, z); an = np.floor(R / .82); par = 6 + an * 5; j1 = np.abs((R / .82) % 1 - .5) * 2; m = TAU * R / np.maximum(par, 1) / .82; j2 = np.abs((A / TAU * par + .37 * an) % 1 - .5) * 2 * m
        return np.maximum(tramo(.94, .99, j1), tramo(m - .06, m - .01, j2)) * (R > .8), azar((an * 31).astype(int), np.floor(A / TAU * par + .37 * an + .5).astype(int), an.astype(int) * 0)

    @staticmethod
    def _sello(x, z, pu):
        R = np.hypot(x, z); A = np.arctan2(x, z); m = np.zeros(len(x), F)
        for r, w in ((2.86, .03), (2.62, .014), (1.0, .02)): m = np.maximum(m, tramo(w * 1.8, w * .7, np.abs(R - r)))
        for n, r, rin, w in ((pu, 2.55, 1.02 if pu > 4 else .8, .026),):
            k = np.pi / n; a = np.abs((A + k) % (2 * k) - k); px, pz = R * np.cos(a), R * np.sin(a); bx, bz = rin * np.cos(k), rin * np.sin(k); dx, dz = bx - r, bz; t = np.clip(((px - r) * dx + pz * dz) / (dx * dx + dz * dz), 0, 1); m = np.maximum(m, tramo(w * 1.8, w * .7, np.hypot(px - r - t * dx, pz - t * dz)))
        return np.maximum(m, tramo(.03, .012, np.abs(((A / TAU * 48) % 1) - .5) * TAU * R / 48) * (np.abs(R - 2.74) < .07))

    # ---------- cielo ----------
    def _cielo(s):
        X, Y, n = s.X, s.Y, s.n; h = s.HORIZONTE; a, b, c = (lineal(*q) for q in s.CIELO); y = np.clip(Y / h, 0, 1)[..., None]; s.base = np.where(y < .55, mezcla(a, b, tramo(0, .55, y)), mezcla(b, c, tramo(.55, 1, y))).astype(F)
        s.br = fbm(np.stack([X * 7, Y * 9, np.full_like(X, 12.)], -1), 5)
        if s.NUBES:
            k = s.NUBES; d = np.maximum(h + .1 - Y, .02); es = k.get('esc', 1.); q = np.stack([(X - .5) / d * .62 * es, 1 / d * .3 * es, np.full_like(X, 3.)], -1).astype(F); s.nub = fbm(q, 6); s.nub2 = fbm(q * 1.9 + 9, 5); s.nubf = tramo(.09, .24, d)
        g = np.random.default_rng(2); N = s.ESTRELLAS
        if N: s.px, s.py = g.uniform(0, n, N), g.uniform(0, n * .5, N); s.pr = (g.power(.35, N) * 1.1 + .75) * n / 720; s.pf = g.uniform(0, 1, N); s.pc = g.integers(1, 4, N); s.pb = g.uniform(.25, 1, N) * (s.pr * 720 / n) ** 1.6; s.pcol = np.where((g.uniform(size=N) < .6)[:, None], lineal(255, 255, 255), lineal(196, 200, 255)).astype(F)
        if s.ASTRO:
            k = s.ASTRO; s.dx, s.dy = X - k['x'], Y - k['y']; s.r = np.hypot(s.dx, s.dy); s.ang = np.arctan2(s.dy, s.dx); R = k['r']; q = np.stack([s.dx / R, s.dy / R], -1)
            if k['tipo'] in ('luna', 'planeta'):
                z = np.sqrt(np.clip(1 - (q ** 2).sum(-1), 0, 1)); P = np.stack([q[..., 0], q[..., 1], z], -1).astype(F); f = fbm(P * 2.1 + 3, 5); s.cara = np.clip(1.25 - 1.6 * tramo(.42, .68, f) * .55, 0, 2) * (.82 + .3 * fbm(P * 9, 3)) * (.45 + .55 * z ** .5)
                if k['tipo'] == 'planeta': f2 = fbm(np.stack([P[..., 0] * .5, P[..., 1] * 5 + f, P[..., 2] * .5], -1).astype(F), 5); s.cara = (.35 + 1.2 * f2) * np.clip((P @ norma(v(-.5, -.6, .6))) * 1.25 + .1, 0, 1)

    def cielo(s, u):
        c = s.base.copy(); n = s.n
        if s.ESTRELLAS: puntos(c, s.px, s.py, s.pr, s.pcol, s.pb * (.35 + .65 * late(u, s.pc, s.pf) ** 2))
        c = s.cielo_extra(c, u)
        if s.ASTRO:
            k = s.ASTRO; col = lineal(*k['color']); R = k['r']; r = s.r; fu = k.get('fuerza', 1.); pul = 1 + .05 * np.sin(TAU * 2 * u) + .025 * np.sin(TAU * 5 * u + 1); ha = k.get('halo', 1.)
            if k['tipo'] == 'cuadrado': r = np.maximum(np.abs(s.dx), np.abs(s.dy))
            c = c + ((np.exp(-np.maximum(r - R, 0) * 9) * .42 + np.exp(-np.maximum(r - R, 0) * 3.4) * .17) * ha * pul)[..., None] * col
            if k.get('rayos'): ry = np.abs(np.cos((s.ang + TAU / 12 * u) * 6)) ** 14 * np.exp(-s.r * 4.5) + np.abs(np.cos((s.ang - TAU / 18 * u) * 9)) ** 24 * np.exp(-s.r * 6); c = c + (ry * .5 * k['rayos'] * pul)[..., None] * col
            m = tramo(R + .0016, R - .0016, r)[..., None]; cuerpo = (s.cara[..., None] * col * 1.25 if k['tipo'] in ('luna', 'planeta') else mezcla(col, lineal(255, 250, 235), .55) * 2.6) * fu; c = c * (1 - m) + cuerpo * m
        if s.NUBES:
            k = s.NUBES; vx = k.get('viento', 40); e = n / 720; d = fluye(s.nub, vx * e, 0, u, 0); d2 = fluye(s.nub2, vx * 1.4 * e, 0, u, 0); q = d * .72 + d2 * .28; co = 1 - k['cubre']; a = (tramo(co - .02, co + .16, q) * s.nubf * k.get('alfa', .95))[..., None]; gr = tramo(co + .02, co + .3, q)[..., None]
            lz = lineal(*k['luz']); 
            if s.ASTRO: lz = lz * (1 + (np.exp(-s.r * 4) * 1.1)[..., None])
            c = c * (1 - a) + mezcla(lz, lineal(*k['sombra']), gr) * a
        return c.astype(F)

    # ---------- particulas ----------
    def _particulas(s):
        s.pt = []
        for j, k in enumerate(s.PARTICULAS):
            g = np.random.default_rng(60 + j); N = k['n']; z = g.uniform(*k.get('z', (-2.5, 7)), N); cs = np.stack([lineal(*c) for c in k['colores']]); s.pt.append(dict(k, X=g.uniform(-1, 1, N) * (z + 8.5) * .46, Z=z, A=g.uniform(*k.get('alto', (1.2, 4.2)), N), F=g.uniform(0, 1, N), R=g.uniform(*k.get('tam', (.9, 2.1)), N), V=g.integers(*k.get('vueltas', (1, 3)), N), O=g.uniform(.08, .35, N) * k.get('vaiven', 1), C=cs[g.integers(0, len(cs), N)], G=g.uniform(0, TAU, N)))

    def _pinta(s, c, u):
        n = s.n
        for k in s.pt:
            q = (k['V'] * u + k['F']) % 1; tipo = k['tipo']; al = {'sube': k['A'] * q + .05, 'cae': k['A'] * (1 - q) - .15, 'flota': k['A'] + .3 * np.sin(TAU * (k['V'] * u + k['F'])) - .8}[tipo]; dx = k.get('deriva', 0) * (q - .5)
            x, y = s.cam.pantalla(np.stack([k['X'] + dx + k['O'] * np.sin(TAU * (q * (1 if tipo == 'flota' else 2) + k['F'])), al, k['Z']], -1)); esc = 9 / (k['Z'] + 8.5) * n / 720; vis = np.sin(np.pi * q) ** .6 if tipo != 'flota' else .25 + .75 * late(u, k['V'] + 1, k['F'] * 3) ** 2
            if k.get('hoja'): manchas(c, x * n, y * n, k['R'] * esc, k['G'] + TAU * k['V'] * u, np.abs(np.cos(k['G'] + TAU * 2 * u * k['V'])) * .75 + .25, k['C'], vis * k.get('brillo', 1))
            else: puntos(c, x * n, y * n, k['R'] * esc, k['C'], vis * k.get('brillo', 1.2) * (.7 + .3 * late(u, 5, k['F'])))

    def _llama(s, c, P, alto, u, f, col):
        x, y = s.cam.pantalla(v(*P)); n = s.n; H = alto / (P[2] + 8.5) / s.cam.campo / 2 * n; W = H * .42; x0, x1, y0, y1 = int(max(x * n - W * 1.5, 0)), int(min(x * n + W * 1.5, n)), int(max(y * n - H * 1.25, 0)), int(min(y * n + H * .12, n))
        if x1 <= x0 or y1 <= y0: return
        Y, X = np.mgrid[y0:y1, x0:x1].astype(F); w = (y * n - Y) / H; X = (X - x * n) / W; X = X + (teja(T1, f, w * .22 - 1 * u) - .5) * 1.1 * np.clip(w, 0, 1); ru = teja(T2, X * .13 + f, w * .3 - 2 * u); an = np.clip(1.05 - w, 0, 1) ** .75 * tramo(-.1, .16, w) * .78; q = np.clip(1 - np.abs(X) / np.maximum(an, .02), 0, 1) * tramo(1.15, .4, w + (ru - .5) * .9); i = q[..., None]
        c[y0:y1, x0:x1] += (mezcla(lineal(*col), lineal(255, 240, 190), tramo(.35, .95, i)) * tramo(0, .5, i) * 2.1).astype(F)

    def _liquido(s, c, u, sol):
        k = s.LIQUIDO; m = s.liq[..., None]; x, y, z = (s.mundoP[..., i] for i in range(3)); a = TAU * u; e = k.get('esc', .11); w1 = teja(T1, x * e + .035 * np.cos(a), z * e + .035 * np.sin(a)); w2 = teja(T2, x * e * 2.3 - .05 * np.sin(a), z * e * 2.3 + .05 * np.cos(a)); q = w1 * .62 + w2 * .38; col = lineal(*k['color']); lz = lineal(*k['brillo'])
        if k['tipo'] == 'lava':
            cor = tramo(.44, .58, q)[..., None]; bor = tramo(.17, .02, np.abs(q - .47))[..., None]; r = mezcla(mezcla(lz, col, tramo(.2, .46, q)[..., None]) * (1.5 + .3 * np.sin(TAU * 2 * u)), lineal(34, 16, 14) * .5, cor) + bor * col * .9
        else:
            on = tramo(.05, .0, np.abs(q - .5)); ref = np.exp(-(((s.X - (s.ASTRO or {'x': .5})['x']) / k.get('ancho', .11)) ** 2)); r = mezcla(col, lz, (.1 + .35 * tramo(.6, .44, s.Y))[..., None]) + ((on * .2 + tramo(.62, .85, q) * .4) * (.12 + ref * 1.6))[..., None] * lz
        tr = np.exp(-np.maximum(z - .5, 0) * s.AIRE[1])[..., None]; return c * (1 - m) + (r * tr + lineal(*s.AIRE[0]) * (1 - tr) * .8) * m

    def cuadro(s, u):
        n = s.n; c = s.cielo(u); Lz = 1 + .07 * (late(u, 2) - .5) + .03 * np.sin(TAU * 5 * u + 1); pul = (0, .55 + .75 * late(u, 2, .1), .55 + .75 * late(u, 2, .6), .8 + .16 * np.sin(TAU * 7 * u) + .1 * np.sin(TAU * 11 * u + 1) + .1 * np.sin(TAU * 4 * u + 2))
        def suma(capa): a, l = capa; return a, sum(x * w for x, w in zip(l, (1, Lz, *pul[1:])) if x is not None)
        def pon(c, a, im): return c * (1 - a) + im
        if s.capa_l: c = pon(c, *suma(s.capa_l))
        if s.AVES: s._aves(c, u)
        if s.BRUMA: col, fm, fr = s.BRUMA; w = tramo(.36, .74, fluye(s.br, 90 * n / 720, 0, u)) * tramo(s.HORIZONTE - .1, s.HORIZONTE + .06, s.Y) * tramo(.8, .55, s.Y); c = mezcla(c, lineal(*col), (w * fm)[..., None])
        def flota(capa, amp, cic, f): a, im = suma(capa); d = amp * n / 720 * np.sin(TAU * (cic * u + f)); q = np.concatenate([a, im], -1); i = int(np.floor(d)); t = d - i; return np.roll(q, i, 0) * (1 - t) + np.roll(q, i + 1, 0) * t
        for q in s.sueltas: q = flota(*q); c = pon(c, q[..., :1], q[..., 1:])
        a, im = suma(s.capa_c)
        if s.CAUSTICA:
            x, y, z = (s.mundoP[..., i] for i in range(3)); A = TAU * u; q1 = teja(T1, x * .13 + y * .05 + .04 * np.cos(A), z * .13 + .04 * np.sin(A)); q2 = teja(T2, x * .17 - .05 * np.sin(A), z * .17 + y * .05 + .05 * np.cos(A)); w = tramo(.08, .0, np.abs(q1 - q2)) * (.25 + .75 * s.plano) * a[..., 0]; im = im + w[..., None] * lineal(*s.CAUSTICA[0]) * s.CAUSTICA[1]
        c = pon(c, a, im)
        if s.LIQUIDO: c = s._liquido(c, u, Lz)
        for i, (P, al, col) in enumerate(s.FUEGOS): s._llama(c, P, al, u, i * .37, col)
        if s.RAYOS:
            col, fu, ox, oy = s.RAYOS; an = np.arctan2(s.X - ox, s.Y - oy); w = teja(T1, an / TAU * 3 + .012 * np.sin(TAU * u), .3 + .02 * np.cos(TAU * u)) * teja(T2, an / TAU * 6 - .015 * np.sin(TAU * u), .7); w = tramo(.1, .8, w) * .62 * tramo(1.0, .1, s.Y) * tramo(.0, .12, np.hypot(s.X - ox, s.Y - oy)); c = c + (w * fu * Lz)[..., None] * lineal(*col)
        if s.BRUMA: w = tramo(.4, .8, fluye(s.br[:, ::-1], -110 * n / 720, 0, u)) * tramo(.55, .72, s.Y) * tramo(1.04, .84, s.Y) * (.4 + .6 * s.plano); c = c + (w * fr)[..., None] * lineal(*col)
        s._pinta(c, u); c = resplandor(c.astype(F), .7, ((4, .22), (13, .14), (38, .09))); v2 = 1 - s.VINETA * tramo(.42, .82, np.hypot(s.X - .5, (s.Y - .5) * .95)); suelo = 1 - .38 * tramo(.76, 1, s.Y); return tono(c * (v2 * suelo)[..., None], s.EXPO)

    def _aves(s, c, u):
        n = s.n; g = np.random.default_rng(4)
        for i in range(s.AVES):
            f, y0, t, d = g.uniform(), g.uniform(.05, .27), g.uniform(5, 11) * n / 720, g.choice((-1, 1)); k = (u + f) % 1; x = (-.1 + 1.2 * k if d > 0 else 1.1 - 1.2 * k) * n; y = (y0 + .02 * np.sin(TAU * (2 * u + f))) * n; al = np.sin(TAU * (9 * u + f)) * .75 + .15; R = int(t * 2.4) + 2; X0, Y0 = int(x) - R, int(y) - R
            if X0 < 0 or Y0 < 0 or X0 + 2 * R >= n or Y0 + 2 * R >= n: continue
            Y, X = np.mgrid[Y0:Y0 + 2 * R, X0:X0 + 2 * R].astype(F); m = np.zeros(X.shape, F)
            for q in (-1, 1):
                p0, p1, p2 = np.array((x, y)), np.array((x + q * t, y - al * t * .8)), np.array((x + q * t * 1.9, y - al * t * .25))
                for a, b, w in ((p0, p1, .3), (p1, p2, .2)): e = b - a; h = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e), 0, 1); m = np.maximum(m, tramo(t * w + .7, t * w - .7, np.hypot(X - a[0] - h * e[0], Y - a[1] - h * e[1])))
            z = c[Y0:Y0 + 2 * R, X0:X0 + 2 * R]; z[:] = mezcla(z, lineal(14, 10, 18), (m * .9)[..., None])


def manchas(im, x, y, r, ang, chato, color, alfa):
    """Hojas, petalos y plumas: ovalos opacos que giran."""
    n = im.shape[0]
    for a, b, q, g, e, c, f in zip(x, y, r, ang, chato, color, np.broadcast_to(alfa, len(x))):
        R = int(q * 1.6) + 2; i, j = int(a), int(b); x0, x1, y0, y1 = max(i - R, 0), min(i + R + 1, n), max(j - R, 0), min(j + R + 1, n)
        if x0 >= x1 or y0 >= y1: continue
        X = np.arange(x0, x1)[None] - a; Y = np.arange(y0, y1)[:, None] - b; co, si = np.cos(g), np.sin(g); d = np.hypot((X * co + Y * si) / q, (Y * co - X * si) / (q * .5 * e + .35)); w = (tramo(1.25, .75, d) * f)[..., None]; z = im[y0:y1, x0:x1]; z[:] = z * (1 - w) + c * w
