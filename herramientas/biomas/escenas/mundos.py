"""Los escenarios de cada bioma. El enemigo pisa la arena de losas del centro; a los lados y detras vive el paisaje."""
from paisaje import *

GRIS = dict(a=(88, 84, 86), b=(168, 160, 152)); BRASAS = dict(n=70, tipo='sube', colores=((255, 150, 50), (255, 210, 110), (255, 90, 30)), alto=(2, 5), brillo=1.4)
LUCIERNAGAS = dict(n=55, tipo='flota', colores=((210, 255, 120), (255, 240, 130)), alto=(.9, 4.4), tam=(1., 2.), brillo=1.5)


def arena(m, r=3.05, h=.09, muesca=.05): m.pon(disco((0, .0, Z0), r, h, muesca, 5), PISO)


def llano(borde=3.3, hondo=0., sube=.35, esc=.35):
    """Suelo llano en la arena que se ondula al alejarse; `hondo` lo baja alrededor para dejar sitio al agua."""
    def h(x, z):
        R = np.hypot(x, z - Z0); w = np.clip((R - borde) / 2.5, 0, 1); o = np.sin(x * esc * 1.7 + 1) * np.cos(z * esc * 1.3) + .5 * np.sin(x * esc * 3.1 + z * esc * 2.3); return -.02 + w * (sube * o - hondo) + np.clip(np.abs(x) - 4.5, 0, 6) * .12 * (hondo == 0)
    return h


def piedras(m, n, semilla, mat=ROCA, r=(3.4, 7), t=(.12, .5), estira=(1, .8, 1), y=0.):
    g = np.random.default_rng(semilla)
    for i in range(n): a = g.uniform(0, TAU); q = g.uniform(*r); s_ = g.uniform(*t); z = Z0 + np.cos(a) * q; m.pon(roca((np.sin(a) * q * 1.1, y + s_ * .25, z), s_ if z > 0 else min(s_, .22), semilla * 100 + i, 13, estira), mat)


def montes(m, lista, mat=ROCA, semilla=500, estira=(1.25, 1.3, 1)):
    for i, (x, y, z, t) in enumerate(lista): m.pon(roca((x, y, z), t, semilla + i, 60, estira), mat)


def matas(m, n, semilla, mat=HOJA, r=(3.3, 6.5), h=(.18, .5), x0=0.):
    """Matojos de hojas puntiagudas."""
    g = np.random.default_rng(semilla)
    for i in range(n):
        a = g.uniform(0, TAU); q = g.uniform(*r); x, z = np.sin(a) * q * 1.1, Z0 + np.cos(a) * q; k = g.uniform(*h)
        if z < -.5 or abs(x) < x0: continue
        m.pon(grupo([capsula((x, -.05, z), (x + np.cos(b) * k * .7, k * g.uniform(.6, 1.1), z + np.sin(b) * k * .5), k * .09, .008) for b in np.linspace(0, TAU, 7)[:-1] + g.uniform(0, 1)]), mat)


def flores(m, n, semilla, r=(3.3, 6.2)):
    g = np.random.default_rng(semilla)
    for i in range(n): a = g.uniform(-2.4, 2.4); q = g.uniform(*r); x, z = np.sin(a) * q * 1.1, Z0 + np.cos(a) * q; k = g.uniform(.2, .4); m.pon(capsula((x, 0, z), (x, k, z), .012), HOJA); m.pon(elipse((x, k, z), (.075, .045, .075)), EXTRA if i % 2 else EXTRA2)


class Pradera(Paisaje):
    CIELO = ((48, 122, 210), (120, 184, 236), (226, 236, 226)); NUBES = dict(luz=(255, 250, 238), sombra=(150, 176, 210), cubre=.46, viento=36)
    ASTRO = dict(x=.63, y=.12, r=.045, color=(255, 226, 150), tipo='sol', rayos=.7, halo=.8); SOL = ((5, 9, 10), (255, 226, 160), 2.7); RELLENO = ((-7, 9, -9), (200, 220, 255), .7); AMBIENTE = ((150, 190, 240), (110, 130, 70), .62)
    AIRE = ((186, 212, 232), .012, .016); SELLO = (6, (255, 208, 96), 1.); EXPO = .74; AVES = 4
    MAT = {PISO: dict(a=(120, 116, 100), b=(196, 188, 160), cima=((104, 146, 60), .985)), PIEDRA: dict(a=(116, 112, 100), b=(190, 182, 158), cima=((92, 142, 50), .55)), ROCA: dict(a=(110, 108, 100), b=(172, 166, 150), cima=((96, 146, 50), .5)), TIERRA: dict(a=(64, 122, 34), b=(128, 176, 58), rel=.7), MADERA: dict(a=(84, 58, 38), b=(136, 100, 66), veta=(56, 38, 24), cima=((90, 134, 50), .8)), HOJA: dict(a=(48, 112, 30), b=(140, 190, 64), rel=1.3), EXTRA: dict(a=(250, 240, 230), b=(255, 255, 250), rel=0), EXTRA2: dict(a=(240, 170, 60), b=(255, 214, 90), rel=0)}
    PARTICULAS = (dict(n=26, tipo='cae', hoja=1, colores=((255, 226, 236), (255, 250, 240), (255, 214, 120)), alto=(4, 6), tam=(2.4, 3.8), deriva=1.6), dict(n=30, tipo='flota', colores=((255, 240, 180),), alto=(1, 4), tam=(.8, 1.4), brillo=.8)); RAYOS = ((255, 236, 180), .16, .63, .12)
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m); piedras(m, 16, 3)
        for x, z, h, w, gi in ((-3.5, 3.2, 1.75, .42, .2), (3.55, 3.4, 2.05, .44, -.15), (-4.5, 6.6, 2.5, .55, .35), (4.6, 7., 2.3, .55, -.3)): m.pon(roca((x, h * .9, z), w * 1.35, int(h * 100), 16, (1, h / w * .78, .8)), PIEDRA)
        m.pon(grupo([roca((-1.75, 1.7, 9), .62, 31, 16, (1, 3.4, .9)), roca((1.75, 1.7, 9), .62, 32, 16, (1, 3.4, .9)), roca((0, 3.75, 9), .62, 33, 16, (4.2, .85, .95))]), PIEDRA)
        for x, z, a, k in ((-5.3, 4.6, 3.3, 1), (6., 6.6, 4.2, 2)): t, c = tronco((x, 0, z), a, .3, k); m.pon(t, MADERA); m.pon(follaje(c, a * .3, k), HOJA)
        matas(m, 34, 4); flores(m, 34, 6)
    def lejos(s, m):
        for x, z, t in ((-14, 34, 9), (13, 38, 10), (-2, 46, 9), (24, 50, 12), (-28, 52, 13)): m.pon(elipse((x, -2.6, z), (t * 1.5, t * .6, t)), TIERRA)
        montes(m, ((-20, 3, 78, 11), (4, 2, 88, 13), (26, 4, 84, 13)), ROCA)


class PraderaEsmeralda(Pradera):
    CIELO = ((6, 20, 38), (12, 60, 68), (70, 150, 116)); NUBES = dict(luz=(60, 140, 120), sombra=(10, 40, 46), cubre=.36, viento=34); ESTRELLAS = 260; AVES = 0
    ASTRO = dict(x=.38, y=.15, r=.07, color=(214, 255, 226), tipo='luna', halo=.7); SOL = ((-3, 8, 12), (190, 255, 224), 1.9); RELLENO = ((7, 8, -9), (150, 180, 255), .9); AMBIENTE = ((60, 120, 140), (30, 60, 70), .7); AIRE = ((40, 110, 96), .014, .022); SELLO = (6, (90, 255, 170), 1.3); EXPO = .82; BRUMA = ((90, 210, 160), .4, .1)
    LUCES = (((-3.6, .7, 1.4), (60, 255, 160), 3., 1.2, 1), ((3.7, .7, 1.6), (60, 255, 160), 3., 1.2, 2)); PARTICULAS = (dict(LUCIERNAGAS, n=75, colores=((150, 255, 170), (230, 255, 150))),); RAYOS = ((150, 255, 210), .12, .38, .15)
    MAT = {PISO: dict(a=(70, 92, 88), b=(130, 160, 146), cima=((44, 104, 66), .985)), PIEDRA: dict(a=(66, 86, 84), b=(124, 150, 138), cima=((40, 104, 62), .5), grieta=((80, 255, 170), 1, 1.1, .02)), ROCA: dict(a=(60, 78, 78), b=(112, 136, 126), cima=((40, 98, 60), .5)), TIERRA: dict(a=(20, 70, 44), b=(52, 124, 72), rel=.7), MADERA: dict(a=(48, 40, 36), b=(88, 74, 60), veta=(30, 26, 24)), HOJA: dict(a=(12, 60, 40), b=(40, 126, 78), rel=1.3), CRISTAL: dict(a=(30, 180, 110), b=(60, 230, 150), bri=1.6, emi=((70, 255, 160), 1, .55), rel=0)}
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m); piedras(m, 14, 3)
        for i, (x, z, a, r) in enumerate(((-3.9, 4.2, 5.2, 1.15), (4.1, 4.6, 5.8, 1.25), (-5.6, 7, 7.4, 1.6), (5.9, 7.6, 7., 1.6), (-3.1, 10.5, 6.2, 1.4), (3.4, 11, 6.8, 1.5))): m.pon(capsula((x, 0, z), (x, a * .5, z), .16, .08), MADERA); m.pon(pino((x, 0, z), a, r, i), HOJA)
        for i, (x, z, a) in enumerate(((-3.55, 1.5, 1.), (-3.9, 1.9, .6), (3.65, 1.7, 1.1), (4.05, 2, .6), (-3.2, 1.25, .5), (3.25, 1.3, .5))): m.pon(cristal((x, 0, z), a, a * .19, (.2 * (-1) ** i, 1, -.1)), CRISTAL)
        matas(m, 30, 4)
    def lejos(s, m):
        g = np.random.default_rng(3)
        for i in range(26): z = g.uniform(17, 40); m.pon(pino((g.uniform(-.48, .48) * (z + 9), -1, z), g.uniform(6, 9.5), g.uniform(1.3, 2.1), i), HOJA)
        montes(m, ((-20, 3, 78, 12), (12, 2, 88, 14)), ROCA)


class Selva(Paisaje):
    CIELO = ((60, 120, 70), (120, 180, 96), (222, 240, 160)); SOL = ((-2, 9, 11), (240, 255, 170), 2.5); RELLENO = ((7, 8, -9), (150, 210, 200), .6); AMBIENTE = ((90, 160, 110), (60, 80, 30), .55); AIRE = ((130, 180, 100), .02, .03); SELLO = (4, (255, 214, 90), 1.1); EXPO = .8; BRUMA = ((190, 230, 140), .4, .07)
    RAYOS = ((236, 255, 160), .62, .42, -.12); PARTICULAS = (dict(LUCIERNAGAS), dict(n=16, tipo='cae', hoja=1, colores=((110, 170, 50), (190, 190, 60)), alto=(4, 6), tam=(2.6, 4), deriva=.8)); LUCES = (((-3.7, 1.7, 3), (255, 170, 60), 2.4, 1.6, 3), ((3.7, 1.7, 3), (255, 170, 60), 2.4, 1.6, 3))
    MAT = {PISO: dict(a=(96, 104, 78), b=(160, 160, 120), cima=((74, 116, 42), .985)), PIEDRA: dict(a=(92, 98, 74), b=(164, 160, 120), cima=((60, 118, 40), .5)), ROCA: dict(a=(76, 84, 66), b=(130, 132, 100), cima=((56, 112, 38), .4)), TIERRA: dict(a=(46, 70, 26), b=(92, 116, 44), rel=.8), MADERA: dict(a=(66, 52, 34), b=(112, 92, 58), veta=(44, 34, 22), cima=((66, 122, 40), .5)), HOJA: dict(a=(20, 84, 30), b=(94, 168, 50), rel=1.3), METAL: dict(a=(120, 80, 30), b=(210, 160, 70), bri=1.)}
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m); piedras(m, 14, 3)
        for i, (x, z, a, g) in enumerate(((-5., 4.4, 9, .75), (5.2, 5, 9, .8), (-3.7, 9.4, 9, .6), (4.4, 10, 9, .6))): t, c = tronco((x, 0, z), a, g, 10 + i, 4, 7, .12); m.pon(t, MADERA); m.pon(follaje(c, 1.7, i), HOJA)
        for k in range(6): m.pon(caja((0, .3 + .62 * k, 13.5 + .5 * k), (4.6 - .72 * k, .32, 3 - .4 * k), .05), PIEDRA)   # templo escalonado
        m.pon(caja((0, 4.7, 16.2), (1.1, .9, .9), .05), PIEDRA); m.pon(caja((0, 1.9, 12.2), (.75, 1.9, 1.1), .03), PIEDRA)
        for x in (-3.7, 3.7): a, _ = antorcha(x, 3., 1.35); m.pon(a, METAL)
        g = np.random.default_rng(4)
        for i in range(12): x = g.uniform(-5, 5); z = g.uniform(3.5, 8); b = 5.6 + g.uniform(0, 1); l = g.uniform(1.2, 3); m.pon(grupo([capsula((x, b, z), (x + .12, b - l / 2, z), .035), capsula((x + .12, b - l / 2, z), (x, b - l, z), .035), *[elipse((x + .1 * (-1) ** j, b - l * j / 7, z), (.13, .05, .09)) for j in range(1, 8)]]), HOJA)
        matas(m, 46, 5, h=(.3, .95))
    FUEGOS = (((-3.7, 1.7, 3), .75, (255, 120, 30)), ((3.7, 1.7, 3), .75, (255, 120, 30)))
    def lejos(s, m):
        g = np.random.default_rng(3)
        for i in range(12): z = g.uniform(20, 34); x = g.uniform(-.45, .45) * (z + 9); m.pon(capsula((x, -1, z), (x + g.uniform(-1, 1), 14, z), g.uniform(.4, .8)), MADERA); m.pon(esfera((x, g.uniform(8, 13), z), g.uniform(2.5, 4), 1.2, .7), HOJA)


class BosqueEncantado(Selva):
    CIELO = ((20, 60, 60), (60, 140, 110), (220, 250, 180)); SOL = ((0, 7, 13), (220, 255, 190), 2.4); AMBIENTE = ((60, 130, 130), (40, 60, 60), .6); AIRE = ((100, 180, 140), .018, .03); SELLO = (8, (110, 240, 255), 1.4); BRUMA = ((150, 240, 200), .45, .08); FUEGOS = (); EXPO = .8
    LUCES = (((-3.5, .8, 1.7), (60, 200, 255), 3., 1.3, 1), ((3.6, .8, 1.9), (170, 110, 255), 3., 1.3, 2)); PARTICULAS = (dict(LUCIERNAGAS, n=80, colores=((200, 255, 160), (140, 240, 255), (255, 240, 160))),); RAYOS = ((220, 255, 190), .6, .5, -.12); LIQUIDO = dict(tipo='agua', color=(16, 84, 92), brillo=(190, 255, 236), ancho=.2)
    MAT = {**Selva.MAT, MADERA: dict(a=(70, 54, 46), b=(124, 100, 76), veta=(46, 34, 30), cima=((60, 140, 70), .45)), HOJA: dict(a=(20, 96, 60), b=(110, 190, 80), rel=1.3), EXTRA: dict(a=(40, 120, 220), b=(90, 200, 255), emi=((70, 200, 255), 1, .5), bri=.6), EXTRA2: dict(a=(130, 80, 220), b=(200, 140, 255), emi=((180, 110, 255), 2, .5), bri=.6), HUESO: dict(a=(190, 200, 180), b=(236, 240, 220)), LIQ: dict(a=(20, 90, 90), b=(20, 90, 90), rel=0)}
    def escena(s, m):
        m.pon(terreno(llano(3.2, .55)), TIERRA); m.pon(plano(-.3), LIQ); arena(m); piedras(m, 18, 3, y=-.2)
        for i, (x, z, a, g) in enumerate(((-4.9, 4.2, 9, .85), (5.1, 4.8, 9, .9), (-3.9, 9.6, 9, .7), (4.3, 10.2, 9, .7))): t, c = tronco((x, -.3, z), a, g, 10 + i, 4, 7, .16); m.pon(t, MADERA); m.pon(follaje(c, 1.8, i), HOJA)
        m.pon(aro((0, 3.1, 10.5), 2.75, .38, .4, ((-1.57, .5),)), MADERA); m.pon(aro((.1, 3.15, 10.4), 3.1, .14, .3, ((-1.57, .55),)), MADERA); g = np.random.default_rng(2)
        for i in range(16): a = i / 16 * 4.6 - .73; m.pon(esfera((np.cos(a) * 3.1, 3.1 + np.sin(a) * 3.1, 10.3), g.uniform(.3, .55), .25, 5), HOJA)
        for i, (x, z, h, r) in enumerate(((-3.5, 1.5, .9, .45), (-3.95, 1.9, .55, .3), (-3.2, 1.2, .35, .2), (3.55, 1.7, 1.05, .5), (4., 2.1, .6, .32), (3.25, 1.3, .4, .22), (-4.2, 5.8, 1.4, .6), (4.2, 6.2, 1.2, .55))): t, c = hongo(x, z, h, r, -.1); m.pon(t, HUESO); m.pon(c, EXTRA if x < 0 else EXTRA2)
        matas(m, 36, 5, h=(.25, .7))


class Pantano(Paisaje):
    CIELO = ((16, 26, 24), (44, 66, 46), (130, 150, 80)); NUBES = dict(luz=(110, 130, 76), sombra=(24, 34, 28), cubre=.5, viento=30); ASTRO = dict(x=.6, y=.17, r=.06, color=(220, 236, 150), tipo='luna', halo=.8); SOL = ((3, 8, 12), (220, 236, 160), 1.7); RELLENO = ((-7, 8, -9), (150, 170, 220), .9); AMBIENTE = ((80, 100, 96), (50, 52, 36), .7); AIRE = ((84, 104, 58), .024, .032)
    BRUMA = ((150, 180, 90), .6, .12); LIQUIDO = dict(tipo='agua', color=(26, 36, 16), brillo=(170, 200, 90), ancho=.1); SELLO = (5, (170, 255, 90), 1.2); EXPO = .92; LUCES = (((-3.6, .8, 1.6), (140, 255, 80), 2.6, 1.3, 1), ((3.6, .8, 1.8), (140, 255, 80), 2.6, 1.3, 2)); PARTICULAS = (dict(LUCIERNAGAS, n=60), dict(n=26, tipo='sube', colores=((150, 220, 90),), alto=(.4, 1.6), tam=(1.4, 2.6), brillo=.5))
    MAT = {PISO: dict(a=(74, 76, 58), b=(128, 128, 94), cima=((66, 84, 34), .98)), ROCA: dict(a=(56, 58, 48), b=(100, 100, 76), cima=((64, 88, 34), .5)), TIERRA: dict(a=(44, 42, 24), b=(80, 78, 42), rel=1.3), MADERA: dict(a=(44, 38, 30), b=(92, 82, 62), veta=(26, 22, 18), cima=((78, 98, 40), .62)), HOJA: dict(a=(60, 84, 28), b=(120, 140, 56), rel=.6), EXTRA: dict(a=(110, 180, 60), b=(180, 240, 100), emi=((150, 255, 80), 1, .4)), HUESO: dict(a=(150, 146, 116), b=(204, 198, 164)), LIQ: dict(a=(20, 30, 10), b=(20, 30, 10), rel=0)}
    def escena(s, m):
        m.pon(terreno(llano(3.2, .5)), TIERRA); m.pon(plano(-.28), LIQ); arena(m, muesca=.2); piedras(m, 14, 3, y=-.2)
        for i, (x, z, a, g) in enumerate(((-4.1, 4., 5.2, .42), (4.3, 4.6, 5.8, .46), (-5.2, 8.2, 6.5, .5), (4.4, 9.6, 6.4, .5), (-1.8, 12.5, 5.5, .4))): m.pon(tronco((x, -.3, z), a, g, 30 + i, 7, 8, .34, copa=False)[0], MADERA)
        for i, (x, z, h, r) in enumerate(((-3.5, 1.4, .6, .34), (-3.8, 1.8, .4, .24), (3.5, 1.5, .7, .38), (3.95, 1.9, .4, .24), (3.2, 1.2, .25, .16))): t, c = hongo(x, z, h, r, -.1); m.pon(t, HUESO); m.pon(c, EXTRA)
        matas(m, 40, 5, h=(.35, 1.)); 
    def lejos(s, m):
        for i in range(9): m.pon(tronco(((i - 4) * 5.5 + (i % 3), -1, 20 + 5 * (i % 4)), 9 + i % 3, .5, 60 + i, 6, 3, .3, copa=False)[0], MADERA)


SEM = 660   # rocas del fondo de la cueva


class Cueva(Paisaje):
    CIELO = ((10, 18, 26), (20, 34, 48), (40, 66, 88)); SOL = ((0, 10, 9), (170, 226, 255), 2.); RELLENO = ((-7, 8, -9), (130, 150, 200), .5); AMBIENTE = ((50, 76, 110), (40, 40, 60), .6); AIRE = ((34, 64, 92), .02, .03); BRUMA = ((90, 150, 190), .4, .08); SELLO = (6, (90, 220, 255), 1.4); EXPO = .92; RAYOS = ((170, 230, 255), .5, .5, -.1)
    LUCES = (((-3.7, 1.1, 1.6), (60, 200, 255), 3.6, 1.3, 1), ((3.8, 1.1, 1.8), (190, 90, 255), 3.6, 1.3, 2), ((-2.7, 2, 8.4), (60, 200, 255), 4, 2., 1), ((2.8, 2, 8.6), (190, 90, 255), 4, 2., 2)); PARTICULAS = (dict(LUCIERNAGAS, n=55, colores=((130, 230, 255), (210, 150, 255))),); LIQUIDO = dict(tipo='agua', color=(8, 34, 50), brillo=(130, 220, 255), ancho=.2)
    MAT = {PISO: dict(a=(66, 74, 86), b=(124, 134, 146)), ROCA: dict(a=(50, 58, 72), b=(116, 122, 134), rel=.8, bri=.3), TIERRA: dict(a=(44, 50, 62), b=(90, 98, 110), rel=1.3), CRISTAL: dict(a=(40, 170, 220), b=(90, 220, 255), bri=1.7, emi=((70, 210, 255), 1, .5), rel=0), EXTRA: dict(a=(140, 70, 220), b=(200, 120, 255), bri=1.7, emi=((190, 100, 255), 2, .5), rel=0), LIQ: dict(a=(8, 30, 40), b=(8, 30, 40), rel=0)}
    def escena(s, m):
        m.pon(terreno(llano(3.2, .5)), TIERRA); m.pon(plano(-.3), LIQ); arena(m, muesca=.14); piedras(m, 14, 3, y=-.15); g = np.random.default_rng(1)
        for i in range(26):   # estalactitas y estalagmitas
            x = g.uniform(-6, 6); z = g.uniform(4, 13); a = g.uniform(.8, 2.6)
            if abs(x) > 1.2 or z > 9: f = cono((x, 0, z), a, a * .16, .02, .05); m.pon(acota(lambda p, f=f: f(p * (1, -1, 1) + v(0, 7.4, 0)), (x, 7.4 - a / 2, z), a), ROCA)
        for i, (x, z, a, r) in enumerate(((-3.6, 3.4, 2.2, .5), (-4.6, 4.8, 3.6, .7), (3.7, 3.8, 2.6, .55), (4.8, 5.4, 3.9, .75), (-3., 9., 1.8, .4), (3.4, 9.4, 2.2, .5))): m.pon(cono((x, -.3, z), a, r, .06, .1), ROCA)
        for s_, mt in ((-1, CRISTAL), (1, EXTRA)):
            for i, (x, z, a, dx) in enumerate(((3.65, 1.7, 1.25, .25), (3.3, 1.35, .7, -.4), (4.05, 1.4, .75, .7), (2.7, 8.6, 1.9, .3), (2.2, 8.3, 1.1, -.4), (3.3, 8.2, 1.2, .7))): m.pon(cristal((s_ * x, -.1, z), a, a * .18, (s_ * dx, 1, -.12)), mt)
        for x in (-1, 1): m.pon(roca((x * 7.6, 3, 6), 3., 70 + x, 24, (1, 1.9, 2.2)), ROCA)
        m.pon(roca((0, 9.4, 7), 3.4, 72, 24, (3, .85, 1.6)), ROCA)
    def lejos(s, m):
        for i, (x, y, z, t) in enumerate(((-9, 2, 22, 5), (9, 2, 23, 5), (-4.5, 12, 24, 5), (5, 12.4, 24, 5), (-3, -3, 26, 4), (4, -3, 27, 4))): m.pon(roca((x, y, z), t, SEM + i, 60, (1, 1.6, 1)), ROCA)


class Desierto(Paisaje):
    CIELO = ((70, 130, 196), (180, 196, 200), (255, 226, 170)); ASTRO = dict(x=.36, y=.14, r=.05, color=(255, 222, 140), tipo='sol', rayos=.8); SOL = ((-4, 8, 10), (255, 214, 140), 2.9); RELLENO = ((7, 8, -9), (200, 210, 255), .6); AMBIENTE = ((160, 170, 200), (200, 150, 90), .6); AIRE = ((250, 214, 160), .012, .017); BRUMA = ((255, 220, 160), .35, .07); SELLO = (8, (80, 220, 230), 1.2); EXPO = .68; AVES = 3
    PARTICULAS = (dict(n=70, tipo='flota', colores=((255, 226, 170),), alto=(.9, 4), tam=(.7, 1.5), brillo=.7, vaiven=4),); LUCES = ()
    MAT = {PISO: dict(a=(164, 120, 76), b=(232, 190, 130)), PIEDRA: dict(a=(168, 118, 72), b=(238, 192, 128), cima=((240, 204, 146), .86)), ROCA: dict(a=(150, 90, 56), b=(214, 146, 92)), TIERRA: dict(a=(214, 160, 96), b=(246, 206, 142), rel=.35), HOJA: dict(a=(52, 100, 46), b=(112, 156, 76), rel=.6), HUESO: dict(a=(220, 208, 180), b=(250, 244, 226)), METAL: dict(a=(170, 110, 40), b=(250, 190, 90), bri=1.2)}
    def escena(s, m):
        m.pon(terreno(llano(sube=.28, esc=.5)), TIERRA); arena(m, muesca=.14); piedras(m, 12, 3)
        for x, z, h, r, ro in ((-3.5, 3.1, 3.6, .33, None), (3.6, 3.3, 2.5, .33, -.7), (-4.4, 6.4, 3., .38, .6), (4.6, 6.7, 4.7, .38, None)): m.pon(columna((x, -.05, z), h, r, ro), PIEDRA)
        m.pon(caja((-1.9, 2., 10), (.75, 2., .7), .05, 0, .12), PIEDRA); m.pon(caja((1.9, 2., 10), (.75, 2., .7), .05, 0, .12), PIEDRA); m.pon(caja((0, 4.35, 10), (2.75, .45, .8), .05), PIEDRA); m.pon(caja((0, 4.95, 10), (3., .16, .95), .03), METAL)
        m.pon(aro((0, 4.35, 9.15), .42, .07, .08), METAL); m.pon(cactus(-5.3, 4., 2.1), HOJA); m.pon(cactus(5.5, 4.4, 1.7), HOJA); m.pon(cactus(4.3, 1.9, .7), HOJA)
        m.pon(elipse((-3.7, .13, 1.4), (.22, .18, .26)), HUESO); m.pon(capsula((-3.8, .2, 1.4), (-4.25, .42, 1.2), .05, .015), HUESO); m.pon(capsula((-3.6, .2, 1.4), (-3.2, .42, 1.15), .05, .015), HUESO); matas(m, 10, 5)
    def lejos(s, m):
        for x, z, t in ((-16, 34, 9), (14, 40, 11), (-2, 52, 12)): m.pon(elipse((x, -2.4, z), (t * 1.7, t * .5, t)), TIERRA)
        for x, z, t in ((-11, 62, 9), (3, 74, 13), (17, 66, 8)): m.pon(cono((x, 0, z), t, t * .95, 0, 0, 4), PIEDRA)


class Atardecer(Paisaje):
    CIELO = ((50, 30, 96), (190, 70, 110), (255, 176, 90)); NUBES = dict(luz=(255, 170, 110), sombra=(96, 44, 110), cubre=.5, viento=30); ASTRO = dict(x=.5, y=.29, r=.085, color=(255, 190, 90), tipo='sol', rayos=.7, halo=1.1); SOL = ((0, 4, 14), (255, 176, 110), 2.4); RELLENO = ((-7, 8, -9), (150, 130, 240), 1.); AMBIENTE = ((130, 90, 180), (110, 60, 90), .75); AIRE = ((236, 130, 100), .012, .015); BRUMA = ((255, 170, 120), .4, .06); SELLO = (8, (255, 190, 90), 1.2); EXPO = .76; AVES = 6
    PARTICULAS = (dict(n=34, tipo='cae', hoja=1, colores=((255, 130, 90), (255, 190, 100), (230, 90, 110)), alto=(4, 6), tam=(2.4, 4), deriva=1.8), dict(n=36, tipo='flota', colores=((255, 210, 140),), alto=(1, 4), tam=(.8, 1.6), brillo=.9)); RAYOS = ((255, 190, 120), .2, .5, .31)
    MAT = {PISO: dict(a=(110, 80, 92), b=(184, 144, 134)), PIEDRA: dict(a=(108, 74, 88), b=(180, 134, 126), cima=((170, 110, 70), .7)), ROCA: dict(a=(84, 54, 78), b=(150, 98, 104), cima=((160, 100, 66), .6)), TIERRA: dict(a=(110, 66, 50), b=(178, 116, 70), rel=.7), MADERA: dict(a=(66, 44, 46), b=(112, 80, 72), veta=(44, 28, 32)), HOJA: dict(a=(190, 54, 74), b=(250, 150, 110), rel=1.3), METAL: dict(a=(150, 90, 40), b=(240, 170, 80), bri=1.1), EXTRA: dict(a=(255, 200, 120), b=(255, 230, 160), emi=((255, 170, 70), 3, 1.), rel=0)}
    LUCES = (((-3.55, 1.3, 1.9), (255, 150, 60), 2.2, 1.2, 3), ((3.6, 1.3, 2.), (255, 150, 60), 2.2, 1.2, 3))
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m); piedras(m, 14, 3)
        for x in (-2.35, 2.35): m.pon(cilindro((x, 0, 9), .27, 4.9), EXTRA2); m.pon(cilindro((x, 0, 9), .42, .4), PIEDRA)   # portal ceremonial
        m.pon(caja((0, 4., 9), (2.9, .17, .17), .04), EXTRA2); m.pon(grupo([capsula((a, 5. + .5 * (abs(a) / 3.5) ** 2, 9), (a + .72, 5. + .5 * (abs(a + .72) / 3.5) ** 2, 9), .25) for a in np.arange(-3.6, 3.5, .72)]), EXTRA2)
        for x, z in ((-3.6, 2.), (3.65, 2.1), (-3.5, 6), (3.6, 6.2)): m.pon(grupo([cilindro((x, 0, z), .2, .16), cilindro((x, .1, z), .09, .9), caja((x, 1.02, z), (.24, .05, .24), .02), cono((x, 1.52, z), .3, .42, .04, 0, 4)]), PIEDRA); m.pon(caja((x, 1.29, z), (.16, .2, .16), .05), EXTRA)
        for x, z, a, k in ((-5.2, 4.8, 3.9, 1), (5.5, 5.4, 4.4, 5)): t, c = tronco((x, 0, z), a, .3, k, tuerce=.4); m.pon(t, MADERA); m.pon(follaje(c, a * .27, k), HOJA)
        matas(m, 26, 5)
    def __init__(s, *a): s.MAT = {**s.MAT, EXTRA2: dict(a=(150, 40, 40), b=(214, 70, 56), bri=.4, veta=(96, 24, 30), rel=.25)}; super().__init__(*a)
    def lejos(s, m): montes(m, ((-15, -1, 40, 8), (15, -1, 44, 9), (-30, 1, 66, 14), (31, 2, 68, 15), (-13, -5, 62, 10), (14, -6, 60, 10)), ROCA)


class Nieve(Paisaje):
    CIELO = ((14, 34, 84), (54, 110, 170), (190, 214, 236)); ESTRELLAS = 200; ASTRO = dict(x=.66, y=.12, r=.045, color=(236, 246, 255), tipo='luna', halo=.7); SOL = ((4, 8, 11), (206, 230, 255), 2.2); RELLENO = ((-7, 8, -9), (150, 190, 255), .7); AMBIENTE = ((110, 160, 220), (110, 130, 170), .7); AIRE = ((150, 186, 220), .012, .016); BRUMA = ((200, 226, 250), .4, .08); SELLO = (6, (110, 226, 255), 1.5); EXPO = .74
    LUCES = (((-3.7, .9, 1.6), (90, 210, 255), 2.6, 1.2, 1), ((3.8, .9, 1.7), (90, 210, 255), 2.6, 1.2, 2)); PARTICULAS = (dict(n=230, tipo='cae', colores=((255, 255, 255), (220, 238, 255)), alto=(5, 7), tam=(.9, 2.3), z=(-5, 8), brillo=.95, deriva=1.2, vueltas=(1, 4)),)
    MAT = {PISO: dict(a=(108, 126, 150), b=(178, 196, 214), cima=((226, 238, 250), .99), bri=.4), PIEDRA: dict(a=(84, 104, 134), b=(150, 172, 198), cima=((236, 244, 252), .5), grieta=((100, 220, 255), 1, 1.1, .018)), ROCA: dict(a=(74, 90, 118), b=(134, 152, 180), cima=((236, 244, 252), .42)), TIERRA: dict(a=(206, 224, 242), b=(244, 250, 255), rel=.4, bri=.2), MADERA: dict(a=(62, 50, 48), b=(100, 84, 76)), HOJA: dict(a=(24, 66, 70), b=(56, 112, 104), cima=((236, 244, 252), .36), rel=.8), CRISTAL: dict(a=(120, 200, 240), b=(200, 240, 255), bri=1.8, emi=((110, 216, 255), 1, .35), rel=0)}
    def cielo_extra(s, c, u):
        for i, (col, y0, w, k) in enumerate((((70, 255, 180), .16, .1, 1), ((90, 180, 255), .23, .08, -1), ((190, 110, 255), .11, .07, 1))): X = s.X; yc = y0 + .035 * np.sin(TAU * (X * 1.3 + i * .3 + k * u)) + .02 * np.sin(TAU * (X * 2.7 - i * .2 - k * u)); d = yc - s.Y; c = c + (np.where(d > 0, np.exp(-d / w), np.exp(d / .012)) * (.35 + .65 * teja(T1, X * .9 + i * .3 + .03 * np.sin(TAU * u), .2 + .03 * np.cos(TAU * u))) * .55)[..., None] * lineal(*col)
        return c
    def escena(s, m):
        m.pon(terreno(llano(sube=.25)), TIERRA); arena(m, muesca=.1); piedras(m, 14, 3)
        for x, z, h, w, gi in ((-3.5, 3.2, 1.9, .42, .15), (3.55, 3.3, 2.2, .42, -.2)): m.pon(caja((x, h, z), (w, h, w), .06, gi, .34), PIEDRA)
        for i, (x, z, a, r) in enumerate(((-4.9, 5, 4.8, 1.2), (5.1, 5.4, 5.2, 1.3), (-3.6, 10, 5, 1.3), (3.9, 10.6, 5.6, 1.4), (-6.8, 8, 6.4, 1.6), (7, 8.5, 6.6, 1.7))): m.pon(capsula((x, 0, z), (x, a * .5, z), .16, .08), MADERA); m.pon(pino((x, 0, z), a, r, i), HOJA)
        for i, (x, z, a) in enumerate(((-3.65, 1.6, 1.25), (-3.3, 1.3, .7), (-4.1, 1.5, .7), (3.75, 1.7, 1.35), (3.4, 1.35, .7), (4.2, 1.6, .75), (-1.7, 9.6, 2.4), (1.7, 9.8, 2.7), (-2.4, 9.2, 1.5), (2.5, 9.3, 1.5), (0, 10.4, 3.5))): m.pon(cristal((x, 0, z), a, a * .17, ((.3, -.3, .5)[i % 3] * (1 if x > 0 else -1) * (i != 10), 1, -.1)), CRISTAL)
    def lejos(s, m): montes(m, ((-13, 1, 40, 8), (13, 1, 44, 9), (-28, 4, 66, 15), (28, 4, 70, 16), (0, 3, 80, 14)), ROCA)


class Oceano(Paisaje):
    """Templo hundido."""
    CIELO = ((60, 190, 214), (20, 112, 168), (8, 62, 112)); SOL = ((0, 11, 8), (170, 244, 255), 2.); RELLENO = ((-7, 8, -9), (90, 170, 230), .6); AMBIENTE = ((40, 130, 180), (30, 80, 110), .7); AIRE = ((10, 84, 134), .045, .05); BRUMA = ((60, 170, 210), .35, .04); SELLO = (8, (90, 255, 230), 1.4); EXPO = .86; RAYOS = ((180, 246, 255), .75, .5, -.25); CAUSTICA = ((190, 250, 255), .5)
    LUCES = (((-3.6, .8, 1.6), (255, 110, 160), 2.4, 1.2, 1), ((3.7, .8, 1.7), (90, 255, 220), 2.4, 1.2, 2)); PARTICULAS = (dict(n=60, tipo='sube', colores=((200, 246, 255),), alto=(3, 7), tam=(1., 2.8), brillo=.9), dict(n=40, tipo='flota', colores=((150, 230, 240),), alto=(1, 4.5), tam=(.7, 1.3), brillo=.6))
    MAT = {PISO: dict(a=(90, 130, 136), b=(170, 206, 200)), PIEDRA: dict(a=(100, 140, 142), b=(186, 214, 204), cima=((90, 150, 110), .7)), ROCA: dict(a=(60, 90, 104), b=(116, 146, 150), cima=((80, 130, 96), .5)), TIERRA: dict(a=(150, 160, 130), b=(214, 212, 172), rel=.5), HOJA: dict(a=(20, 110, 70), b=(90, 180, 90), rel=.4), EXTRA: dict(a=(220, 70, 110), b=(255, 150, 150), emi=((255, 100, 150), 1, .18), rel=.8), EXTRA2: dict(a=(40, 170, 160), b=(120, 240, 210), emi=((90, 255, 220), 2, .18), rel=.8), METAL: dict(a=(130, 110, 50), b=(230, 200, 100), bri=1.3)}
    def escena(s, m):
        m.pon(terreno(llano(sube=.3, esc=.45)), TIERRA); arena(m, muesca=.1); piedras(m, 18, 3)
        for x, z, h, r, ro in ((-3.5, 3.1, 4.4, .36, None), (3.6, 3.3, 2.6, .36, -.6), (-3.4, 7.6, 3., .38, .7), (3.6, 7.8, 5., .38, None)): m.pon(columna((x, -.05, z), h, r, ro), PIEDRA)
        m.pon(aro((0, 3.2, 11), 3., .36, .4, ((-1.57, .4), (.9, .12))), PIEDRA); m.pon(aro((0, 3.2, 10.8), 2.55, .07, .3, ((-1.57, .5),)), METAL); m.pon(columna((-5.4, .2, 5.4), 3.4, .36, .5, .4), PIEDRA)
        g = np.random.default_rng(3)
        for i in range(12):   # corales
            sg = (-1, 1)[i % 2]; x, z = sg * g.uniform(3.4, 4.7), g.uniform(1.2, 4.5); a = g.uniform(.35, .85); m.pon(grupo([capsula((x, 0, z), (x + np.cos(b) * a * .5, a * g.uniform(.7, 1.1), z + np.sin(b) * a * .4), a * .11, a * .06) for b in np.linspace(0, TAU, 6)[:-1] + g.uniform(0, 2)]), EXTRA if sg < 0 else EXTRA2)
        for i in range(16):   # algas
            x, z = g.choice((-1, 1)) * g.uniform(3.4, 6), g.uniform(2, 9); a = g.uniform(1, 2.8); q = [(x + .12 * np.sin(j * 1.4 + i), a * j / 5, z) for j in range(6)]; m.pon(grupo([capsula(q[j], q[j + 1], .06 * (1 - j * .12), .05 * (1 - j * .14)) for j in range(5)]), HOJA)
    def lejos(s, m):
        for i, x in enumerate((-9, -4.5, 5, 10)): m.pon(columna((x, -1, 20 + 2 * (i % 2)), 7 - i % 2 * 2, .7, None if i % 2 else .4), PIEDRA)
        montes(m, ((-15, -1, 34, 8), (15, -1, 36, 8), (0, -3, 40, 7)), ROCA)


class Volcan(Paisaje):
    CIELO = ((16, 10, 20), (60, 20, 26), (190, 70, 30)); NUBES = dict(luz=(190, 70, 34), sombra=(22, 14, 22), cubre=.56, viento=44); SOL = ((0, 5, 14), (255, 140, 70), 2.4); RELLENO = ((-7, 8, -9), (150, 140, 230), .95); AMBIENTE = ((90, 60, 90), (140, 56, 30), .65); AIRE = ((150, 50, 24), .014, .014); BRUMA = ((255, 110, 40), .35, .07); SELLO = (6, (255, 140, 40), 1.8); EXPO = .82; LIQUIDO = dict(tipo='lava', color=(255, 96, 14), brillo=(255, 214, 90))
    LUCES = (((-3.9, .3, 1.8), (255, 100, 20), 4., 1.4, 1), ((4., .3, 1.9), (255, 100, 20), 4., 1.4, 2), ((0, .2, 7.), (255, 110, 30), 3.5, 2., 1)); PARTICULAS = (dict(BRASAS, n=110), dict(n=40, tipo='cae', colores=((150, 110, 100),), alto=(4, 6), tam=(.9, 1.6), brillo=.5))
    MAT = {PISO: dict(a=(56, 48, 50), b=(112, 98, 94)), PIEDRA: dict(a=(44, 38, 42), b=(92, 80, 80), grieta=((255, 110, 20), 1, .9, .03), fu=2.4), ROCA: dict(a=(40, 32, 36), b=(88, 72, 72), grieta=((255, 100, 20), 2, .8, .022), fu=2.2), TIERRA: dict(a=(40, 32, 34), b=(80, 66, 64), rel=.9, grieta=((255, 110, 20), 1, 1.2, .025), fu=2.), LIQ: dict(a=(60, 20, 10), b=(60, 20, 10), rel=0), METAL: dict(a=(255, 130, 30), b=(255, 200, 90), emi=((255, 110, 20), 3, 1.1), rel=.6), EXTRA: dict(a=(30, 24, 32), b=(74, 60, 66), rel=1.2)}
    def basaltos(s, m, lado, semilla):
        g = np.random.default_rng(semilla)
        for i in range(11): x = lado * (3.5 + g.uniform(0, 2.4)); z = 2.6 + i * .42 + g.uniform(-.2, .2); h = g.uniform(1.2, 3.6) * (.6 + abs(x) * .12); m.pon(cono((x, -.5, z), h, .42, .36, 0, 6), PIEDRA)
    def escena(s, m):
        m.pon(terreno(llano(3.15, .75, .25)), TIERRA); m.pon(plano(-.42), LIQ); arena(m, muesca=.16); piedras(m, 14, 3, y=-.3); s.basaltos(m, -1, 1); s.basaltos(m, 1, 2)
        for x, z, h in ((-2.6, 10, 2.6), (2.7, 10.4, 3.), (-4.4, 11.5, 4), (4.8, 12, 4.4)): m.pon(roca((x, h * .3, z), .75, int(h * 90), 16, (1, h * .75, 1)), ROCA)
    def lejos(s, m):
        m.pon(cono((0, -2, 46), 17, 20, 3.2, 1.1), EXTRA); m.pon(elipse((0, 15., 46), (3.3, .8, 3.3)), METAL)
        for x0, k in ((-.6, 1), (1.4, 2), (.2, 3)): q = [(x0 + .9 * np.sin(j * 1.1 + k) * j * .35 + (x0 * j * .55), 15 - 2.6 * j, 46 - 3.2 - 2.72 * j) for j in range(6)]; m.pon(grupo([capsula(q[j], q[j + 1], .16 + .06 * j) for j in range(5)]), METAL)
        montes(m, ((-17, -2, 34, 7), (17, -2, 36, 7)), ROCA)
    def cielo_extra(s, c, u):   # penacho encendido sobre el crater
        d = np.abs(s.X - .5 - .03 * np.sin(s.Y * 14 + TAU * u)) / (.05 + (.17 - s.Y).clip(0) * .9 + .02); w = tramo(1.25, .2, d + (teja(T1, s.X * .8, s.Y * .8 + u) - .5) * 1.1) * (s.Y < .22); f = tramo(-.12, .2, s.Y)[..., None]; return c * (1 - (w * .8)[..., None]) + w[..., None] * mezcla(lineal(60, 30, 32), lineal(255, 120, 40) * 1.6, f)


class Infierno(Volcan):
    """Salon infernal con un portal de fuego."""
    PORTAL = ((90, 6, 6), (255, 110, 24), (255, 230, 150))
    CIELO = ((20, 4, 8), (80, 12, 12), (200, 50, 20)); NUBES = dict(luz=(230, 60, 26), sombra=(26, 6, 10), cubre=.62, viento=50); SOL = ((0, 3.4, 9), (255, 100, 40), 3.4); SELLO = (5, (255, 60, 24), 2.); PARTICULAS = (dict(BRASAS, n=130),); FUEGOS = (((-3.55, 2.2, 3.), 1., (255, 90, 20)), ((3.6, 2.2, 3.1), 1., (255, 90, 20)))
    LUCES = Volcan.LUCES + (((-3.55, 2.4, 2.8), (255, 120, 40), 2.6, 1.5, 3), ((3.6, 2.4, 2.9), (255, 120, 40), 2.6, 1.5, 3))
    MAT = {**Volcan.MAT, HUESO: dict(a=(150, 120, 100), b=(220, 190, 160)), EXTRA: dict(a=(255, 90, 30), b=(255, 160, 60), emi=((255, 80, 20), 3, 1.1), rel=0)}
    def escena(s, m):
        m.pon(terreno(llano(3.15, .75, .25)), TIERRA); m.pon(plano(-.42), LIQ); arena(m, muesca=.16); piedras(m, 14, 3, y=-.3); g = np.random.default_rng(7)
        for sg in (-1, 1):   # colmillos de roca curvados hacia la arena
            for i, (x, z, h) in enumerate(((4.5, 3.2, 4.4), (4.2, 5.6, 5.2), (3.9, 8.2, 5.8), (5.6, 4.6, 5.4))): q = [(sg * (x - .9 * (j / 5) ** 2.2 * 1.4), h * j / 5 - .4, z) for j in range(6)]; m.pon(grupo([capsula(q[j], q[j + 1], .5 * (1 - j * .17), .5 * (1 - (j + 1) * .19)) for j in range(5)]), PIEDRA)
            m.pon(antorcha(sg * 3.57, 3.05, 1.85)[0], PIEDRA); m.pon(elipse((sg * 3.5, .15, 1.5), (.2, .2, .22)), HUESO); m.pon(elipse((sg * 3.85, .13, 1.75), (.18, .18, .2)), HUESO)
        m.pon(aro((0, 3.1, 10), 2.75, .42, .45, ()), PIEDRA)
        for i in range(14): a = i * TAU / 14; m.pon(cristal((np.cos(a) * 3.1, 3.1 + np.sin(a) * 3.1, 10), .8, .17, (np.cos(a), np.sin(a), 0), 5), PIEDRA)
    def lejos(s, m):
        g = np.random.default_rng(3)
        for i in range(12): x = (i - 5.5) * 4.4; x += np.sign(x) * 5; h = g.uniform(5, 13); m.pon(cono((x, -2, 30 + g.uniform(-4, 8)), h, h * .2, .05, .3), ROCA)
    def cielo_extra(s, c, u): return c
    def cielo(s, u):   # remolino de fuego dentro del aro
        c = super().cielo(u); x, y = s.cam.pantalla((0, 3.1, 10)); R = 2.4 / 18.5 / .84; dx, dy = s.X - x, s.Y - y; r = np.hypot(dx, dy) / R; a = np.arctan2(dy, dx) / TAU; q = teja(T1, a * 2 + r * .7 - u, r * .35 + u) * .6 + teja(T2, a * 3 - u, r * .6 + u) * .4; w = tramo(1.08, .98, r)[..., None]; f = np.clip(q * 1.5 - .25 + (1 - r) * .55, 0, 1.4)[..., None]; s.portal = (x, y, R); return c * (1 - w) + w * (mezcla(lineal(*s.PORTAL[0]), lineal(*s.PORTAL[1]) * 1.7, tramo(.2, .75, f)) + lineal(*s.PORTAL[2]) * tramo(.8, 1.35, f) * 2.4)


class CastilloRojo(Paisaje):
    CIELO = ((14, 10, 30), (50, 22, 56), (130, 40, 60)); ESTRELLAS = 220; NUBES = dict(luz=(150, 50, 70), sombra=(22, 14, 34), cubre=.44, viento=40); ASTRO = dict(x=.5, y=.17, r=.13, color=(255, 84, 60), tipo='luna', halo=.8, fuerza=1.3); SOL = ((0, 8, 13), (255, 120, 100), 1.7); RELLENO = ((-7, 8, -9), (150, 160, 255), 1.1); AMBIENTE = ((80, 76, 150), (60, 34, 60), .8); AIRE = ((74, 38, 74), .014, .016); BRUMA = ((160, 80, 130), .45, .05); SELLO = (4, (255, 60, 70), 1.7); EXPO = .86; AVES = 11
    FUEGOS = (((-3.55, 1.94, 2.6), .8, (255, 110, 40)), ((3.6, 1.94, 2.7), .8, (255, 110, 40)), ((-3.3, 1.94, 7.4), .8, (255, 110, 40)), ((3.4, 1.94, 7.6), .8, (255, 110, 40))); LUCES = (((-3.55, 2.1, 2.4), (255, 140, 60), 3., 1.6, 3), ((3.6, 2.1, 2.5), (255, 140, 60), 3., 1.6, 3), ((-3.3, 2.1, 7.2), (255, 140, 60), 2.4, 1.5, 3), ((3.4, 2.1, 7.4), (255, 140, 60), 2.4, 1.5, 3)); PARTICULAS = (dict(BRASAS, n=40),)
    MAT = {PISO: dict(a=(70, 62, 82), b=(134, 122, 140)), PIEDRA: dict(a=(66, 58, 80), b=(130, 116, 136)), ROCA: dict(a=(50, 42, 60), b=(98, 84, 104)), TIERRA: dict(a=(48, 46, 58), b=(92, 88, 100), rel=.8), MADERA: dict(a=(36, 28, 34), b=(72, 58, 62), veta=(22, 16, 22)), METAL: dict(a=(60, 50, 56), b=(140, 110, 100), bri=1.), EXTRA: dict(a=(60, 30, 50), b=(110, 50, 70)), LUZ: dict(a=(255, 190, 90), b=(255, 220, 130), emi=((255, 160, 60), 3, 1.4), rel=0), EXTRA2: dict(a=(120, 14, 28), b=(180, 34, 44), rel=.3)}
    def escena(s, m):
        m.pon(terreno(llano(sube=.2)), TIERRA); arena(m); piedras(m, 12, 3)
        for sg in (-1, 1):
            for x, z in ((3.57, 2.65), (3.35, 7.5)): m.pon(antorcha(sg * x, z, 1.6)[0], METAL)
            for x, z, h in ((4.5, 3.9, 5.2), (4.3, 7., 5.2)):   # pilares goticos con estandarte
                m.pon(caja((sg * x, .3, z), (.62, .3, .62), .04), PIEDRA); m.pon(grupo([cilindro((sg * (x + dx), .5, z + dz), .2, h) for dx, dz in ((-.2, -.2), (.2, -.2), (-.2, .2), (.2, .2))]), PIEDRA); m.pon(caja((sg * x, h + .5, z), (.56, .16, .56), .04), PIEDRA); m.pon(cono((sg * x, h + .6, z), 1.6, .5, 0, 0, 4), PIEDRA); m.pon(caja((sg * x, 3.7, z - .48), (.3, 1.15, .02), .01), EXTRA2)
            for i in range(7): z = 8.5; x = sg * (1.9 + i * .3); m.pon(cristal((x, .4, z), 1.5, .04, lados=4), METAL)
            m.pon(caja((sg * 2.8, 1.2, 8.5), (1.1, .035, .035), .01), METAL)
    def lejos(s, m):
        a, t, w = castillo(0, -.4, 34, 1.55); m.pon(a, PIEDRA); m.pon(t, EXTRA); m.pon(w, LUZ); montes(m, ((-14, -3, 36, 6), (14, -3, 37, 6), (0, -5.6, 33, 6), (-28, -1, 60, 11), (28, -1, 62, 11)), ROCA)


class NocheCazador(CastilloRojo):
    CIELO = ((10, 18, 44), (26, 54, 96), (110, 150, 190)); ESTRELLAS = 280; NUBES = dict(luz=(130, 160, 200), sombra=(18, 30, 56), cubre=.42, viento=40); ASTRO = dict(x=.5, y=.2, r=.165, color=(224, 236, 255), tipo='luna', halo=.8, fuerza=1.1); SOL = ((0, 8, 13), (190, 214, 255), 2.4); AMBIENTE = ((70, 100, 160), (40, 50, 80), .65); AIRE = ((70, 104, 150), .016, .018); BRUMA = ((150, 184, 226), .5, .09); SELLO = (4, (255, 214, 130), 1.5); EXPO = .84; AVES = 9; RAYOS = ((190, 214, 255), .16, .5, .2)
    FUEGOS = (); LUCES = (((-3.5, 1.5, 2.3), (255, 170, 80), 3., 1.4, 3), ((3.55, 1.5, 2.4), (255, 170, 80), 3., 1.4, 3)); PARTICULAS = (dict(n=40, tipo='flota', colores=((200, 220, 255),), alto=(1, 4), tam=(.8, 1.6), brillo=.6),)
    MAT = {**CastilloRojo.MAT, PISO: dict(a=(76, 84, 100), b=(140, 150, 164)), PIEDRA: dict(a=(74, 82, 98), b=(146, 154, 168), cima=((60, 90, 74), .8)), TIERRA: dict(a=(34, 48, 50), b=(70, 90, 84), rel=.8), HOJA: dict(a=(12, 30, 40), b=(34, 66, 74), rel=1.3), ROCA: dict(a=(50, 58, 74), b=(100, 110, 128)), MADERA: dict(a=(40, 36, 40), b=(80, 72, 72), veta=(24, 20, 24))}
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m); piedras(m, 12, 3)
        for sg in (-1, 1):
            x, z = sg * 3.55, 2.6; m.pon(grupo([cilindro((x, 0, z), .16, .2), cilindro((x, 0, z), .05, 2.05), capsula((x, 2.05, z), (x - sg * .02, 2.05, z - .3), .03), caja((x, 1.86, z - .3), (.17, .03, .17), .01), cono((x, 1.86, z - .3), .2, .24, .03, 0, 4), caja((x, 1.36, z - .3), (.17, .03, .17), .01)]), METAL); m.pon(caja((x, 1.6, z - .3), (.11, .2, .11), .04), LUZ)
            for i in range(7): m.pon(cristal((sg * (2.2 + i * .42), .4, 7.4 - i * .16), 1.45, .035, lados=4), METAL)
            m.pon(capsula((sg * 2.1, 1.15, 7.4), (sg * 4.9, 1.15, 6.4), .035), METAL)
            for k, (x, z, a, r) in enumerate(((4.7, 4.6, 6.4, 1.3), (6.2, 7, 7.6, 1.7), (4.1, 11, 7, 1.6))): m.pon(capsula((sg * x, 0, z), (sg * x, a * .5, z), .16, .08), MADERA); m.pon(pino((sg * x, 0, z), a, r, k + (sg > 0) * 9), HOJA)
        m.pon(lapida(-4.1, 2., .7, .28, .3), PIEDRA); m.pon(cruz(4.15, 2.1, 1.25, .08, 0, -.25), PIEDRA); m.pon(cruz(-3.1, 6., 1.7, .1, 0, .15), PIEDRA); m.pon(lapida(3.1, 5.8, .9, .36, -.2), PIEDRA)
    def lejos(s, m):
        g = np.random.default_rng(3)
        for i in range(24): z = g.uniform(17, 36); x = g.uniform(-.48, .48) * (z + 9); m.pon(pino((x, -1, z), g.uniform(4, 6.4) + abs(x) * .16, g.uniform(1.2, 1.9), i), HOJA)
        montes(m, ((-26, 0, 60, 12), (26, 0, 62, 12)), ROCA)


class Camposanto(Paisaje):
    CIELO = ((8, 18, 24), (20, 52, 60), (70, 130, 120)); ESTRELLAS = 120; NUBES = dict(luz=(80, 140, 136), sombra=(12, 26, 32), cubre=.52, viento=38); SOL = ((0, 4, 10), (130, 255, 226), 1.9); RELLENO = ((-7, 8, -9), (170, 170, 230), 1.05); AMBIENTE = ((70, 90, 120), (50, 54, 60), .8); AIRE = ((40, 90, 90), .018, .022); BRUMA = ((120, 220, 200), .55, .12); SELLO = (6, (80, 255, 210), 1.7); EXPO = .88; AVES = 5
    LUCES = (((-3.6, .7, 1.8), (60, 255, 200), 2.6, 1.2, 1), ((3.65, .7, 1.9), (60, 255, 200), 2.6, 1.2, 2)); FUEGOS = (((-3.55, 1.54, 2.7), .8, (40, 255, 190)), ((3.6, 1.54, 2.8), .8, (40, 255, 190))); PARTICULAS = (dict(n=60, tipo='sube', colores=((130, 255, 220), (190, 255, 240)), alto=(2, 4.6), tam=(1, 2.4), brillo=1.1),)
    MAT = {PISO: dict(a=(66, 78, 82), b=(130, 142, 140)), PIEDRA: dict(a=(68, 80, 84), b=(138, 150, 146), cima=((60, 90, 66), .8)), ROCA: dict(a=(50, 60, 66), b=(98, 110, 112)), TIERRA: dict(a=(34, 42, 38), b=(70, 80, 66), rel=1.3), MADERA: dict(a=(36, 34, 36), b=(76, 72, 70), veta=(22, 20, 22)), HUESO: dict(a=(150, 152, 136), b=(214, 212, 190)), METAL: dict(a=(50, 60, 62), b=(120, 134, 130), bri=1.)}
    CEMENTERIO = 1
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m, muesca=.12); piedras(m, 10, 3); g = np.random.default_rng(5)
        for i, (x, z, h, w) in enumerate(((-3.9, 1.8, .8, .32), (4., 1.9, .9, .34), (-4.6, 3.6, 1., .4), (4.7, 3.8, 1.1, .4), (-3.4, 5.4, 1., .4), (3.5, 5.6, .95, .38), (-5, 6.6, 1.2, .44), (5.2, 6.8, 1.1, .42), (-2.4, 8., 1.05, .4), (2.6, 8.2, 1.1, .4))): m.pon(lapida(x, z, h, w, g.uniform(-.3, .3), 0, g.uniform(-.18, .18)), PIEDRA)
        for x, z, h in ((-4.2, 5., 1.9), (4.4, 5.4, 1.7), (-3.2, 9.6, 2.2), (3.5, 9.8, 2.)): m.pon(cruz(x, z, h, .11, 0, g.uniform(-.3, .3)), PIEDRA)
        for sg in (-1, 1): m.pon(antorcha(sg * 3.57, 2.75, 1.2)[0], METAL); m.pon(tronco((sg * 5.4, 0, 5 + .4 * sg), 5.4, .36, 40 + sg, 7, 6, .34, copa=False)[0], MADERA)
        s.monumento(m)
    def monumento(s, m):   # cripta con la puerta abierta al otro lado
        for x in (-1.7, 1.7): m.pon(columna((x, .3, 10), 3.4, .32), PIEDRA)
        m.pon(caja((0, .15, 10.6), (2.8, .16, 1.4), .04), PIEDRA); m.pon(caja((0, 4., 10.4), (2.5, .26, .8), .04), PIEDRA); q = v(0, 4.25, 10.4)
        m.pon(acota(lambda p: np.maximum((np.abs(p[:, 0]) * .5 + (p[:, 1] - 4.25)) * .89 - 1.12, np.maximum(4.25 - p[:, 1], np.abs(p[:, 2] - 10.4) - .75)), q, 2.8), PIEDRA)
    def lejos(s, m):
        montes(m, ((-15, -2, 34, 7), (15, -2, 36, 7), (-26, 0, 60, 12), (26, 0, 62, 12)), ROCA)
        for i in range(8): m.pon(tronco(((i - 3.5) * 5.4, -1, 22 + 4 * (i % 3)), 7.5, .4, 70 + i, 6, 3, .32, copa=False)[0], MADERA)
    def cielo(s, u):   # luz de almas en la puerta
        c = super().cielo(u); x, y = s.cam.pantalla((0, 2.2, 10.4)); dx, dy = (s.X - x) / .085, (s.Y - y) / .125; r = np.hypot(dx, dy); q = teja(T1, s.X * 1.4, s.Y * 1.1 + u) * .6 + teja(T2, s.X * 2.2, s.Y * 1.7 + 2 * u) * .4; return c + (np.exp(-r ** 2 * .9) * (.5 + 1.6 * q))[..., None] * lineal(*s.SOL[1]) * 1.5


class Zombis(Camposanto):
    CIELO = ((16, 20, 16), (50, 60, 30), (150, 160, 70)); NUBES = dict(luz=(150, 160, 80), sombra=(26, 30, 22), cubre=.55, viento=38); ASTRO = dict(x=.6, y=.16, r=.09, color=(214, 236, 110), tipo='luna', halo=.9); SOL = ((3, 8, 12), (226, 236, 140), 1.8); RELLENO = ((-7, 8, -9), (190, 170, 220), 1.); AMBIENTE = ((96, 100, 96), (64, 56, 44), .8); AIRE = ((96, 104, 46), .018, .02); BRUMA = ((170, 200, 80), .55, .11); SELLO = (5, (190, 255, 60), 1.5); AVES = 7
    LUCES = (((-3.6, .5, 1.8), (170, 255, 50), 2.8, 1.2, 1), ((3.65, .5, 1.9), (170, 255, 50), 2.8, 1.2, 2)); FUEGOS = (((-3.55, .95, 2.6), .95, (255, 130, 30)), ((3.6, .95, 2.7), .95, (255, 130, 30))); PARTICULAS = (dict(n=50, tipo='sube', colores=((200, 255, 90), (255, 170, 60)), alto=(1.4, 4), tam=(1, 2.2), brillo=1.),)
    MAT = {**Camposanto.MAT, PISO: dict(a=(80, 80, 66), b=(144, 142, 116)), PIEDRA: dict(a=(82, 82, 68), b=(150, 146, 120), cima=((86, 100, 44), .8)), TIERRA: dict(a=(46, 42, 28), b=(88, 82, 48), rel=1.3), EXTRA: dict(a=(110, 60, 36), b=(170, 96, 50), veta=(60, 36, 26), rel=.8), EXTRA2: dict(a=(110, 140, 80), b=(160, 184, 110))}
    def escena(s, m):
        super().escena(m)
        for x, z in ((-3.57, 2.65), (3.62, 2.75)): m.pon(cilindro((x, 0, z), .3, .85), EXTRA); m.pon(cilindro((x, .4, z), .32, .06), METAL)
        g = np.random.default_rng(3)
        for i, (x, z) in enumerate(((-3.3, 1.4), (3.4, 1.5), (-4.4, 2.7), (4.5, 2.9), (-2.9, 6.6), (3., 6.8))):   # manos que salen de la tierra
            h = .5 + .12 * (i % 2); q = (x, h, z); m.pon(grupo([capsula((x + .05, -.1, z), q, .07, .06), *[capsula(q, (x + .055 * (j - 1.5) * 1.6, h + .2 - .02 * abs(j - 1.5), z - .05), .025, .018) for j in range(4)], capsula(q, (x + .13, h + .06, z), .025, .018)]), EXTRA2)
    def monumento(s, m):   # ciudad caida
        pass
    def lejos(s, m):
        g = np.random.default_rng(8)
        for i in range(11): x = (i - 5) * 4.1 + g.uniform(-1, 1); z = 24 + g.uniform(0, 12); h = g.uniform(4, 9) * (.7 + .05 * abs(x)); w = g.uniform(1.2, 1.9); m.pon(corta(caja((x, h - 1, z), (w, h, w), .05, g.uniform(-.2, .2)), (g.uniform(-.6, .6), 1, 0), h * 1.5), PIEDRA)
    def cielo(s, u): return Paisaje.cielo(s, u)


class Titanes(Paisaje):
    """Ruinas de los golems."""
    CIELO = ((70, 62, 80), (190, 130, 90), (255, 206, 130)); NUBES = dict(luz=(255, 204, 140), sombra=(130, 90, 84), cubre=.5, viento=34); ASTRO = dict(x=.62, y=.17, r=.075, color=(255, 214, 140), tipo='sol', rayos=.5); SOL = ((4, 7, 12), (255, 200, 120), 2.7); RELLENO = ((-7, 8, -9), (170, 170, 220), .65); AMBIENTE = ((150, 120, 120), (130, 90, 50), .6); AIRE = ((226, 170, 110), .014, .016); BRUMA = ((255, 210, 140), .4, .07); SELLO = (6, (255, 140, 40), 1.7); EXPO = .76
    LUCES = (((-3.6, 1.6, 2.2), (255, 130, 40), 2.4, 1.5, 1), ((3.6, 1.6, 2.3), (255, 130, 40), 2.4, 1.5, 2)); PARTICULAS = (dict(n=60, tipo='flota', colores=((255, 220, 150),), alto=(1, 4.4), tam=(.8, 1.7), brillo=.8), dict(BRASAS, n=26))
    MAT = {PISO: dict(a=(110, 90, 70), b=(186, 158, 122)), PIEDRA: dict(a=(108, 88, 70), b=(186, 156, 120), grieta=((255, 140, 40), 1, .75, .024), fu=2., cima=((120, 118, 60), .8)), ROCA: dict(a=(96, 78, 64), b=(166, 138, 108), cima=((116, 112, 56), .7)), TIERRA: dict(a=(104, 80, 50), b=(168, 134, 82), rel=.8), LUZ: dict(a=(255, 170, 60), b=(255, 210, 110), emi=((255, 140, 40), 2, 1.5), rel=0), HOJA: dict(a=(90, 96, 40), b=(150, 146, 66), rel=.7)}
    @staticmethod
    def coloso(x, z, e, giro): # cabeza de piedra semienterrada
        s_, c_ = np.sin(giro), np.cos(giro); P = lambda a, b, d: (x + (a * c_ + d * s_) * e, b * e, z + (d * c_ - a * s_) * e)
        return grupo([caja(P(0, 1.1, 0), (.95 * e, 1.25 * e, .8 * e), .22 * e, -giro), caja(P(0, 1.72, -.72), (1. * e, .2 * e, .26 * e), .09 * e, -giro), caja(P(0, 1.12, -.86), (.2 * e, .5 * e, .24 * e), .08 * e, -giro), caja(P(0, .35, -.76), (.72 * e, .2 * e, .2 * e), .08 * e, -giro)]), grupo([caja(P(q, 1.38, -.8), (.21 * e, .075 * e, .05 * e), .02, -giro) for q in (-.5, .5)])
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m, muesca=.12); piedras(m, 18, 3)
        for x, z, e, g in ((-4.35, 4.2, 1.35, -.45), (4.45, 4.5, 1.5, .45), (0, 13, 2.5, 0)): a, b = s.coloso(x, z, e, g); m.pon(a, PIEDRA); m.pon(b, LUZ)
        for x, z, h, w in ((-3.6, 7.8, 2.6, .6), (3.7, 8.2, 2.9, .62), (-3.55, 2., .55, .32), (3.6, 2.1, .7, .34)): m.pon(corta(caja((x, h, z), (w, h, w), .06, .2, .1), (.35 if x < 0 else -.35, 1, 0), h * 1.75), PIEDRA)
        matas(m, 26, 5)
    def lejos(s, m):
        for x, z, h, w in ((-10, 26, 5, 1.6), (-5.6, 30, 3.6, 1.4), (6, 28, 4.4, 1.5), (11, 27, 6, 1.8)): m.pon(corta(caja((x, h - 1, z), (w, h, w), .1, .2, .08), (.4, 1, 0), h * 1.6 + .4 * x), ROCA)
        montes(m, ((-24, 0, 56, 12), (24, 1, 60, 13), (2, -2, 70, 11)), ROCA)


class Prehistoria(Paisaje):
    CIELO = ((60, 34, 60), (196, 84, 50), (255, 176, 84)); NUBES = dict(luz=(255, 160, 90), sombra=(100, 46, 56), cubre=.52, viento=40); ASTRO = dict(x=.33, y=.2, r=.075, color=(255, 200, 100), tipo='sol', rayos=.6); SOL = ((-4, 6, 12), (255, 170, 90), 2.8); RELLENO = ((7, 8, -9), (170, 150, 210), .6); AMBIENTE = ((150, 90, 90), (130, 70, 30), .6); AIRE = ((226, 116, 66), .014, .013); BRUMA = ((255, 170, 100), .25, .04); SELLO = (3, (255, 130, 40), 1.6); EXPO = .8; AVES = 5
    PARTICULAS = (dict(BRASAS, n=60), dict(n=24, tipo='cae', colores=((150, 130, 120),), alto=(4, 6), tam=(.9, 1.7), brillo=.5))
    MAT = {PISO: dict(a=(104, 80, 64), b=(176, 140, 106)), ROCA: dict(a=(86, 58, 48), b=(150, 104, 78), cima=((92, 110, 44), .72)), TIERRA: dict(a=(92, 66, 38), b=(152, 112, 60), rel=1.3), HUESO: dict(a=(188, 168, 130), b=(246, 232, 200), rel=.4), MADERA: dict(a=(84, 58, 38), b=(136, 98, 62), veta=(54, 36, 24)), HOJA: dict(a=(48, 88, 30), b=(116, 150, 52), rel=.5), METAL: dict(a=(255, 170, 50), b=(255, 220, 110), emi=((255, 130, 30), 3, 1.6), rel=0)}
    @staticmethod
    def palma(x, z, h, k):
        g = np.random.default_rng(k); q = [(x + .5 * np.sin(j * .4) * (-1) ** k, h * j / 6, z) for j in range(7)]; t = grupo([capsula(q[j], q[j + 1], .2 - .014 * j, .17 - .014 * j) for j in range(6)]); c = v(*q[-1]); f = []
        for i in range(11):
            a = i * TAU / 11 + g.uniform(-.15, .15); L = h * .42; p = [c + v(np.cos(a) * L * u, L * (.42 * np.sin(u * 2.4) - .42 * u * u), np.sin(a) * L * u) for u in np.linspace(0, 1, 5)]; f += [capsula(p[j], p[j + 1], .1 - .015 * j, .085 - .018 * j) for j in range(4)]
            lat = v(-np.sin(a), -.75, np.cos(a))
            for j in range(1, 5): f += [capsula(p[j], p[j] + (lat * (1, 1, 1) if w else lat * (-1, 1, -1)) * L * .2 + v(np.cos(a), 0, np.sin(a)) * L * .1, .035, .008) for w in (0, 1)]
        return t, grupo(f)
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m, muesca=.18); piedras(m, 16, 3)
        for c in costillas(5.4, 3.6, 5.2, 4, 1.35, .17): m.pon(c, HUESO)
        m.pon(grupo([elipse((0, 5.0 - .06 * x, 5 + x), (.3, .24, .17)) for x in np.arange(0, 5.4, .42)]), HUESO)
        for x, z, h, k in ((-4.9, 3.6, 4.4, 1), (5.1, 4., 4.8, 2), (-6.4, 7.6, 5.6, 3), (6.6, 8, 5.8, 4)): a, b = s.palma(x, z, h, k); m.pon(a, MADERA); m.pon(b, HOJA)
        for x, z in ((-3.75, 1.8), (3.85, 1.9)):   # nido
            m.pon(grupo([capsula((x + .42 * np.cos(a), .06, z + .36 * np.sin(a)), (x + .42 * np.cos(a + 1.1), .1, z + .36 * np.sin(a + 1.1)), .055) for a in np.linspace(0, TAU, 9)[:-1]]), MADERA); [m.pon(elipse((x + dx, .2, z + dz), (.14, .2, .14)), HUESO) for dx, dz in ((-.12, 0), (.14, .06), (0, -.16))]
        matas(m, 40, 5, h=(.3, .9))
    def lejos(s, m): m.pon(cono((13, -2, 46), 15, 15, 2.4, .7), ROCA); m.pon(elipse((13, 13, 46), (2.5, .6, 2.5)), METAL); m.pon(grupo([capsula((13 + .5 * np.sin(j) + .3 * j, 13 - 2.3 * j, 46 - 2.3 - 1.95 * j), (13 + .5 * np.sin(j + 1) + .3 * (j + 1), 10.7 - 2.3 * j, 41.75 - 1.95 * j), .3 + .05 * j) for j in range(5)]), METAL); montes(m, ((-17, -2, 40, 8), (-30, 0, 62, 13), (0, -5, 56, 9)), ROCA)


class Espacio(Paisaje):
    CIELO = ((6, 6, 20), (16, 14, 50), (34, 22, 78)); HORIZONTE = .9; ESTRELLAS = 520; ASTRO = dict(x=.66, y=.2, r=.13, color=(255, 170, 100), tipo='planeta', halo=.35); SOL = ((-5, 7, 11), (190, 210, 255), 2.4); RELLENO = ((7, 8, -9), (160, 140, 230), .7); AMBIENTE = ((80, 90, 160), (60, 40, 90), .55); AIRE = ((30, 24, 70), .004, .01); SELLO = (8, (90, 210, 255), 1.7); EXPO = .84
    LUCES = (((-3.7, 1., 1.7), (80, 200, 255), 3., 1.3, 1), ((3.8, 1., 1.8), (220, 100, 255), 3., 1.3, 2)); PARTICULAS = (dict(LUCIERNAGAS, n=50, colores=((150, 220, 255), (220, 170, 255))),)
    MAT = {PISO: dict(a=(76, 80, 104), b=(150, 154, 180)), ROCA: dict(a=(62, 60, 84), b=(132, 126, 150), rel=.8, grieta=((90, 190, 255), 1, .7, .016), fu=1.6), CRISTAL: dict(a=(60, 170, 240), b=(130, 220, 255), bri=1.8, emi=((90, 200, 255), 1, .5), rel=0), EXTRA: dict(a=(170, 80, 230), b=(230, 140, 255), bri=1.8, emi=((220, 100, 255), 2, .5), rel=0), METAL: dict(a=(110, 120, 150), b=(210, 220, 240), bri=1.4, rel=.1)}
    def __init__(s, *a): super().__init__(*a)
    def _cielo(s):
        super()._cielo(); X, Y = s.X, s.Y; a = fbm(np.stack([X * 3, Y * 3, np.full_like(X, 1.)], -1), 4); s.ne1 = fbm(np.stack([X * 3.4 + a * 2.4, Y * 3 - a * 2, np.full_like(X, 4.)], -1), 6); s.ne2 = fbm(np.stack([X * 5 - a * 2, Y * 4 + a * 2, np.full_like(X, 9.)], -1), 6)
    def cielo_extra(s, c, u): d1, d2 = fluye(s.ne1, 40, -14, u), fluye(s.ne2, -32, 14, u); return c + tramo(.45, .8, d1)[..., None] * lineal(70, 90, 240) * .7 + tramo(.5, .82, d2)[..., None] * lineal(220, 60, 180) * .6 + (tramo(.62, .85, d1 * .5 + d2 * .5))[..., None] * lineal(255, 200, 160) * .7
    def cielo(s, u):
        c = super().cielo(u); k = s.ASTRO; t = -.42; x = s.dx * np.cos(t) - s.dy * np.sin(t); y = (s.dx * np.sin(t) + s.dy * np.cos(t)) / .24; r = np.hypot(x, y) / k['r']; an = tramo(1.35, 1.42, r) * tramo(2.3, 2.2, r) * (.35 + .65 * np.abs(np.sin(r * 26 + 2 * np.sin(r * 9)))); an = an * np.where((y < 0) & (s.r < k['r']), 0, 1); w = (an * .85)[..., None]; return (c * (1 - w) + lineal(255, 214, 170) * w * .9).astype(F)
    def escena(s, m):
        m.pon(disco((0, -.32, Z0), 5.4, .3, .3, 3), ROCA); arena(m); g = np.random.default_rng(8)
        for i in range(15): a = i / 15 * TAU + g.uniform(-.1, .1); r = g.uniform(3., 4.9); m.pon(roca((np.cos(a) * r, -2.2 - g.uniform(0, .5), Z0 + np.sin(a) * r), g.uniform(.8, 1.3), 40 + i, 14, (1, g.uniform(1, 1.7), 1)), ROCA)
        m.pon(roca((0, -4.6, 2.8), 3.4, 77, 18, (1.2, .9, 1)), ROCA)
        for sg, mt in ((-1, CRISTAL), (1, EXTRA)):
            for x, z, a, dx in ((3.75, 1.7, 1.5, .3), (3.35, 1.4, .8, -.35), (4.2, 1.5, .9, .7), (3.9, 5.2, 2.6, .25), (3.4, 5., 1.4, -.35), (4.5, 5.1, 1.5, .6)): m.pon(cristal((sg * x, -.1, z), a, a * .17, (sg * dx, 1, -.1)), mt)
        for x, z, h in ((-2.5, 7, 4.2), (2.5, 7, 4.2)): m.pon(roca((x * 1.1, h * .42, z), .7, int(x * 10 + 90), 18, (1, h * .82, .9)), ROCA)
    def flotan(s):
        g = np.random.default_rng(5); r = []
        for k, L in enumerate((((-3.1, 5.4, 7.5, .5), (-4.3, 6.4, 8.2, .32), (-1.8, 6.6, 8.8, .26)), ((3.7, 4.6, 7.4, .46), (4.9, 5.6, 8.6, .3)), ((-4., 3.7, 1.5, .24), (4.1, 3.9, 1.6, .26), (-3.4, 4.7, 2.4, .15)))): r.append(([(roca((x, y, z), t, 300 + 10 * k + i, 15, (1, 1.2, 1)), ROCA) for i, (x, y, z, t) in enumerate(L)], (5., 6., 9.)[k], 1, k * .37))
        return r


class MundoAnillo(Espacio):
    """Base futurista en la cara interior de un anillo colosal."""
    ANILLO = (255, 255, 255)
    CIELO = ((6, 10, 26), (16, 40, 80), (70, 130, 170)); HORIZONTE = .43; ESTRELLAS = 420; ASTRO = dict(x=.24, y=.13, r=.085, color=(130, 200, 240), tipo='planeta', halo=.4); SOL = ((3, 8, 12), (180, 220, 255), 2.3); AMBIENTE = ((70, 110, 160), (40, 60, 90), .6); AIRE = ((40, 86, 120), .012, .018); BRUMA = ((90, 170, 210), .35, .06); SELLO = (6, (70, 220, 255), 1.8); EXPO = .86; NUBES = None
    LUCES = (((-3.6, 1.7, 2.2), (70, 210, 255), 2.6, 1.6, 1), ((3.6, 1.7, 2.3), (70, 210, 255), 2.6, 1.6, 2)); PARTICULAS = (dict(LUCIERNAGAS, n=36, colores=((130, 226, 255),)),)
    MAT = {PISO: dict(a=(90, 104, 118), b=(140, 156, 170), bri=.8, rel=.08), PIEDRA: dict(a=(82, 96, 112), b=(134, 150, 166), bri=.9, rel=.08), METAL: dict(a=(50, 60, 74), b=(90, 104, 120), bri=1.2, rel=.06), ROCA: dict(a=(50, 62, 74), b=(104, 118, 126), cima=((56, 84, 72), .6)), TIERRA: dict(a=(46, 64, 62), b=(86, 108, 96), rel=.7), LUZ: dict(a=(110, 220, 255), b=(170, 240, 255), emi=((70, 210, 255), 1, 1.5), rel=0)}
    def cielo_extra(s, c, u):
        X, Y = s.X - .5, s.Y; yc = .055 + 1.35 * X ** 2; w = .017 + .07 * np.abs(X) ** 1.2; d = (Y - yc) / w; m = tramo(1.04, .98, np.abs(d)) * tramo(.44, .36, Y); q = fbm(np.stack([X * 26, d * 1.6, np.full_like(X, 2.)], -1).astype(F), 5); t = mezcla(lineal(40, 90, 120), lineal(196, 220, 210), tramo(.3, .75, q)[..., None]) * (.55 + .5 * (d + 1) / 2)[..., None]; bo = tramo(.8, .95, np.abs(d))[..., None]; return c * (1 - m[..., None]) + lineal(*s.ANILLO) * (mezcla(t, lineal(214, 236, 250), bo) * mezcla(1., .55, tramo(.1, .4, Y))[..., None]) * m[..., None]
    def cielo(s, u): return Paisaje.cielo(s, u)
    def flotan(s): return []
    def escena(s, m):
        m.pon(terreno(llano()), TIERRA); arena(m, muesca=0); m.pon(aro((0, 0, 0), .01, .01, .01), LUZ); piedras(m, 10, 3)
        for sg in (-1, 1):
            for x, z, h in ((3.7, 3., 3.6), (4.2, 6.8, 5.)):   # pilones inclinados con linea de luz
                f = caja((0, h / 2, 0), (.42, h / 2, .55), .06, 0, .3); k = sg * .22; X = sg * x
                m.pon(acota(lambda p, f=f, X=X, z=z, k=k: f(np.stack([p[:, 0] - X + p[:, 1] * k, p[:, 1], p[:, 2] - z], -1)) * .85, (X - k * h / 2, h / 2, z), h * .75), PIEDRA); q = caja((0, h / 2, -.5), (.06, h * .36, .08), .02); m.pon(acota(lambda p, f=q, X=X, z=z, k=k: f(np.stack([p[:, 0] - X + p[:, 1] * k, p[:, 1], p[:, 2] - z], -1)) * .85, (X - k * h / 2, h / 2, z), h * .75), LUZ); m.pon(caja((X, .18, z), (.7, .2, .85), .08), METAL)
        for k, (w, h, y) in enumerate(((3.6, .5, .5), (2.7, .7, 1.6), (1.7, .8, 3.))): m.pon(caja((0, y, 13), (w, h, 1.6), .1, 0, .22), PIEDRA if k % 2 else METAL); m.pon(caja((0, y + h * .5, 11.5), (w * .72, .05, .12), .01), LUZ)
        m.pon(caja((0, 5.4, 13), (.16, 1.9, .16), .02, 0, .7), METAL); m.pon(esfera((0, 7.4, 13), .22), LUZ)
    def lejos(s, m): montes(m, ((-14, -1, 40, 7), (15, -1, 44, 8), (-30, 0, 66, 12), (30, 1, 68, 13), (3, -4, 60, 8)), ROCA)


class Bloques(Paisaje):
    """Mundo hecho de cubos."""
    CIELO = ((70, 150, 236), (130, 194, 246), (216, 236, 250)); ASTRO = dict(x=.68, y=.13, r=.05, color=(255, 236, 140), tipo='cuadrado', halo=.7); SOL = ((5, 9, 9), (255, 236, 190), 2.6); RELLENO = ((-7, 9, -9), (200, 220, 255), .8); AMBIENTE = ((150, 190, 240), (120, 120, 90), .62); AIRE = ((190, 220, 244), .01, .016); SELLO = (4, (120, 240, 255), 1.4); EXPO = .74
    PARTICULAS = (dict(n=34, tipo='flota', colores=((255, 246, 200),), alto=(1, 4), tam=(.9, 1.5), brillo=.7),); FUEGOS = (((-3.75, 1.62, 2.5), .5, (255, 150, 40)), ((3.75, 1.62, 2.5), .5, (255, 150, 40))); LUCES = (((-3.75, 1.8, 2.3), (255, 170, 70), 1.6, 1.3, 3), ((3.75, 1.8, 2.3), (255, 170, 70), 1.6, 1.3, 3))
    MAT = {PISO: dict(a=(110, 112, 116), b=(168, 168, 172)), PIEDRA: dict(a=(104, 106, 112), b=(164, 164, 170), rel=.3), TIERRA: dict(a=(112, 78, 50), b=(158, 114, 74), cima=((104, 172, 62), .5), rel=.25), MADERA: dict(a=(100, 74, 46), b=(146, 112, 70), veta=(70, 50, 32), rel=.2), HOJA: dict(a=(48, 122, 44), b=(104, 178, 70), rel=.5), CRISTAL: dict(a=(80, 220, 230), b=(170, 255, 250), bri=1.8, emi=((90, 236, 255), 1, .45), rel=0), EXTRA: dict(a=(255, 255, 255), b=(240, 246, 255), rel=0), EXTRA2: dict(a=(40, 150, 200), b=(140, 240, 255), emi=((90, 220, 255), 1, .8), rel=.6)}
    @staticmethod
    def cubos(L, t=.5): return grupo([caja(c, (t * .985,) * 3, .035) for c in L])
    def escena(s, m):
        g = np.random.default_rng(6); arena(m, muesca=0); m.pon(caja((0, -.56, 5), (14, .5, 14), .02), TIERRA); T = {}
        for x in range(-9, 10):
            for z in range(-1, 14):
                R = np.hypot(x, z - Z0)
                if R > 3.7 and abs(x) > 2: h = int(max(0, (abs(x) - 3.2) * .55 + .9 * np.sin(x * .9 + 1) * np.cos(z * .6) + (z > 9) * 1.2 - (z < 2) * .9)); T[x, z] = h
        for (x, z), h in T.items():
            if h > 0: m.pon(caja((x, h / 2 - .06, z), (.497, h / 2, .497), .035), TIERRA)
        for sg, x, z, a in ((-1, -5, 4, 3), (1, 5, 5, 4), (-1, -4, 9, 4), (1, 6, 9, 4)):
            b = T.get((x, z), 0); m.pon(s.cubos([(x, b + .45 + i, z) for i in range(a)]), MADERA); m.pon(s.cubos([(x + i, b + a + j - .55, z + k) for i in (-1, 0, 1) for j in (0, 1, 2) for k in (-1, 0, 1) if abs(i) + abs(k) + (j == 2) < 3 and not (i == k == 0 and j == 0)] + [(x + i, b + a - .55, z + k) for i, k in ((-2, 0), (2, 0), (0, -2), (0, 2))]), HOJA)
        for sg in (-1, 1): m.pon(caja((sg * 3.75, .5, 2.5), (.38, .5, .38), .03), PIEDRA); m.pon(caja((sg * 3.75, 1.3, 2.5), (.07, .3, .07), .01), MADERA); m.pon(caja((sg * 3.2, .22, 1.), (.22, .22, .22), .02, .5), CRISTAL)
        m.pon(grupo([caja((x, y + .45, 10), (.495, .495, .495), .035) for y in range(6) for x in (-2, -1, 0, 1, 2) if abs(x) == 2 or y in (5,)] + [caja((x, 6.4, 10), (.4, .3, .4), .03) for x in (-2, 2)]), PIEDRA); m.pon(caja((0, 2.7, 10.1), (1.45, 2.2, .06), .01), EXTRA2)
    def lejos(s, m):
        g = np.random.default_rng(3)
        for i in range(26): x = (i - 12.5) * 2.4; z = 26 + g.integers(0, 4) * 2.4; h = g.integers(1, 4) * 1.2 + abs(x) * .12; m.pon(caja((x, h - 2, z), (1.2, h, 1.2), .05), TIERRA)
    def flotan(s): return [([(grupo([caja((x + i, y + (i % 2 == 0) * .35 * j, 26), (.98, .36, .98), .03) for i in range(-2, 3) for j in (0, 1)]), EXTRA) for x, y in L], 3.5, 1, f) for L, f in ((((-7, 12), (3.5, 14)), 0.), (((-1.5, 9.8), (9.6, 10.6)), .4))]


MUNDOS = dict(atardecer=Atardecer, cueva=Cueva, desierto=Desierto, doom=Infierno, eduardo=CastilloRojo, espacio=Espacio, golem=Titanes, masterchief=MundoAnillo, nieve=Nieve, oceano=Oceano, pantano=Pantano, pradera=Pradera, pradera_esmeralda=PraderaEsmeralda, reaper=Camposanto, selva=Selva, steve=Bloques, trex=Prehistoria, vanhellsing=NocheCazador, volcan=Volcan, zombie=Zombis); MUNDOS['c0a0c575-defa-46d9-aca2-3b2955d8d4c3'] = BosqueEncantado
PLUMAS = dict(n=26, tipo='cae', hoja=1, colores=((255, 255, 255), (240, 240, 250)), alto=(4, 6), tam=(2.6, 4.2), deriva=.8); CHISPAS = dict(n=60, tipo='sube', colores=((255, 220, 120), (255, 246, 200)), alto=(2, 5), brillo=1.2)


def _hacia(c, d, k): return tuple(int(round(x + (y - x) * k)) for x, y in zip(c, d))


def variante(c, var):
    """Version celestial o demoniaca: mismo lugar, otra luz y otros materiales."""
    ang = var == 'angel'; A = {}; brillo = (255, 206, 96) if ang else (255, 52, 24); MAT = {}
    for k, d in c.MAT.items():
        d = dict(d)
        if 'emi' in d: _, gr, fu = d['emi']; q = _hacia(d['b'], (255, 236, 180) if ang else (255, 70, 30), .8); d.update(a=_hacia(q, (0, 0, 0), .25), b=q, emi=(brillo if ang else (255, 44, 20), gr, fu))
        elif k == METAL: d.update(a=(176, 124, 44) if ang else (40, 34, 40), b=(255, 216, 120) if ang else (110, 92, 96), bri=1.4)
        elif k == HOJA: d.update(a=_hacia(d['a'], (226, 170, 90) if ang else (70, 8, 20), .7), b=_hacia(d['b'], (255, 246, 214) if ang else (176, 26, 34), .7))
        elif k == MADERA: d.update(a=_hacia(d['a'], (150, 132, 122) if ang else (24, 18, 24), .75), b=_hacia(d['b'], (232, 218, 200) if ang else (66, 54, 60), .75)); d.pop('veta', 0)
        elif k in (EXTRA, EXTRA2, LUZ): d.update(a=_hacia(d['a'], (240, 220, 190) if ang else (90, 12, 18), .6), b=_hacia(d['b'], (255, 250, 236) if ang else (170, 34, 30), .6))
        else:
            d.update(a=_hacia(d['a'], (128, 126, 150) if ang else (28, 24, 32), .8), b=_hacia(d['b'], (240, 232, 220) if ang else (92, 82, 92), .8)); d['bri'] = max(d.get('bri', .1), .3)
            if k in (PIEDRA, ROCA, TIERRA, PISO) and (k == PIEDRA or 'grieta' in d or (not ang and k != PISO)): g = d.get('grieta', (0, 1, .8, .017)); d['grieta'] = (brillo, *g[1:]); d['fu'] = 1.5 if ang else 2.2
        if 'cima' in d: d['cima'] = ((246, 226, 168) if ang else (60, 14, 18), d['cima'][1])
        MAT[k] = d
    nub = dict(c.NUBES or dict(cubre=.44, viento=36)); es = c.ASTRO; tinte = c.CIELO[1]
    if ang:
        A = dict(CIELO=((36, 104, 196), _hacia((112, 176, 232), tinte, .14), (255, 226, 176)), ESTRELLAS=0, SOL=(c.SOL[0], (255, 214, 146), 2.5), RELLENO=(c.RELLENO[0], (160, 196, 255), .6), AMBIENTE=((120, 164, 240), (210, 160, 100), .5), AIRE=((190, 212, 240), .007, .01), BRUMA=((255, 240, 214), .25, .03), SELLO=(8, (255, 196, 70), 1.7), EXPO=.6, VINETA=.3, AVES=0, PARTICULAS=(PLUMAS, CHISPAS), RAYOS=((255, 226, 160), .26, .5, -.12)); nub.update(luz=(255, 248, 232), sombra=(150, 172, 220), cubre=.43, alfa=.85); fl = (255, 190, 90); lq = dict(color=(255, 196, 80), brillo=(255, 250, 220))
    else:
        A = dict(CIELO=((6, 4, 12), (26, 9, 20), (140, 26, 22)), ESTRELLAS=0, SOL=(c.SOL[0], (255, 84, 54), 2.1), RELLENO=(c.RELLENO[0], (130, 140, 230), 1.15), AMBIENTE=((64, 62, 116), (80, 26, 30), .8), AIRE=((58, 16, 24), .014, .013), BRUMA=((130, 30, 34), .4, .04), SELLO=(5, (255, 44, 20), 2.1), EXPO=.92, VINETA=.46, PARTICULAS=(dict(BRASAS, n=120),), RAYOS=None); nub.update(luz=(120, 26, 26), sombra=(10, 7, 14), cubre=.42, alfa=.8); fl = (255, 50, 20); lq = dict(color=(255, 60, 12), brillo=(255, 170, 60))
    A.update(MAT=MAT, NUBES=nub, LUCES=tuple((p, brillo, f * (.7 if ang else 1.1), al, g) for p, _, f, al, g in c.LUCES), FUEGOS=tuple((p, h, fl) for p, h, _ in c.FUEGOS), PORTAL=((190, 120, 30), (255, 206, 110), (255, 255, 240)) if ang else ((60, 2, 6), (255, 50, 14), (255, 190, 90)), ANILLO=(255, 240, 206) if ang else (255, 96, 76))
    if es: A['ASTRO'] = dict(es, color=(255, 232, 180) if ang else (255, 62, 40), rayos=es.get('rayos', .5) if ang else es.get('rayos', 0))
    if c.LIQUIDO: A['LIQUIDO'] = dict(c.LIQUIDO, **lq)
    return type(c.__name__ + var, (c,), A)


def crea(nombre, n, k):
    """`nombre` puede terminar en _angel o _evil."""
    base, _, var = nombre.rpartition('_') if nombre.endswith(('_angel', '_evil')) else (nombre, '', '')
    if base == 'elestrellado': motor3d.VARIANTE = var; import elestrellado; return elestrellado.Escena(n, k)
    c = MUNDOS[base]; return (variante(c, var) if var else c)(n, k)


import motor3d
