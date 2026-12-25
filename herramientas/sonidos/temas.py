"""Un tema por familia de biomas. Dieciseis compases, tres capas: base, intensidad y climax.

`acordes`: 8 de dos compases. `tema`: una frase por acorde, (pulsos, nota); None es silencio."""
import re
from sinte import *

NOTAS = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
TIPOS = {'': (0, 4, 7), 'm': (0, 3, 7), '5': (0, 7), 'sus': (0, 5, 7), 'dim': (0, 3, 6), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'maj7': (0, 4, 7, 11)}


def acorde(nombre, desde=50):
    """Voces cerradas entre re3 y sol4, y la raiz para el bajo."""
    a, alt, tipo = re.match(r'([A-G])([b#]?)(.*)', nombre).groups(); r = (NOTAS[a] + {'b': -1, '#': 1, '': 0}[alt]) % 12; pcs = {(r + i) % 12 for i in TIPOS[tipo]}
    v = [n for n in range(desde, desde + 26) if n % 12 in pcs][:4 if len(pcs) < 4 else 5]; bajo = next(n for n in range(29, 41) if n % 12 == r); return v, bajo


GALOPE = (0, 1, 2, 1, 3, 1, 2, 1)
TEMAS = {
 'aventura': dict(bpm=116, acordes='D A Bm G D Em7 G A', fondo='cuerdas', arpegio='pulsada', solista='metales', vocal='a', ritmo='galope', bajo=(0, .75, 1.5, 2, 2.75, 3.5),
   tema=[[(3, 'D4'), (1, 'E4'), (2, 'F#4'), (2, 'A4')], [(3, 'A4'), (1, 'G4'), (4, 'E4')], [(3, 'F#4'), (1, 'E4'), (2, 'D4'), (2, 'B3')], [(2, 'D4'), (2, 'G4'), (4, 'F#4')], [(3, 'D4'), (1, 'E4'), (2, 'F#4'), (2, 'A4')], [(3, 'B4'), (1, 'A4'), (4, 'G4')], [(2, 'G4'), (2, 'F#4'), (2, 'E4'), (2, 'D4')], [(4, 'E4'), (4, 'C#4')]]),
 'bestia': dict(bpm=126, acordes='E5 E5 F Dm E5 G F E5', fondo='grave', arpegio='tambores', solista='metales', vocal='o', ritmo='tribal', guitarra=1., bajo=(0, .5, 1.5, 2, 3, 3.5), extra='rugidos',
   tema=[[(1.5, 'E3'), (1.5, 'E3'), (1, 'F3'), (4, 'E3')], [(1.5, 'E3'), (1.5, 'G3'), (1, 'F3'), (4, 'E3')], [(3, 'F3'), (1, 'G3'), (4, 'A3')], [(3, 'A3'), (1, 'G3'), (4, 'F3')], [(1.5, 'E4'), (1.5, 'E4'), (1, 'F4'), (4, 'E4')], [(3, 'D4'), (1, 'C4'), (4, 'B3')], [(3, 'C4'), (1, 'A3'), (4, 'F3')], [(2, 'G3'), (2, 'F3'), (4, 'E3')]]),
 'caceria': dict(bpm=132, acordes='Cm Ab Fm G Cm Eb Fm G', fondo='tremolo', arpegio='reloj', solista='cuerdas', vocal='o', ritmo='carrera', guitarra=.5, bajo=(0, .5, 1, 1.5, 2, 2.5, 3, 3.5),
   tema=[[(2, 'C4'), (2, 'G4'), (3, 'F4'), (1, 'Eb4')], [(4, 'C4'), (2, 'Eb4'), (2, 'Ab4')], [(3, 'G4'), (1, 'F4'), (2, 'Ab4'), (2, 'F4')], [(6, 'G4'), (2, 'B3')], [(2, 'C4'), (2, 'G4'), (3, 'F4'), (1, 'Eb4')], [(3, 'G4'), (1, 'Ab4'), (4, 'Bb4')], [(2, 'Ab4'), (2, 'G4'), (2, 'F4'), (2, 'C4')], [(4, 'D4'), (4, 'B3')]]),
 'caverna': dict(bpm=92, acordes='F#m D Bm C# F#m A D C#', fondo='coro', arpegio='campana', solista='coro', vocal='a', ritmo='pesado', guitarra=.6, bajo=(0, 1.5, 2, 3.5), extra='gotas',
   tema=[[(4, 'F#4'), (2, 'G#4'), (2, 'A4')], [(6, 'F#4'), (2, 'D4')], [(4, 'D4'), (2, 'C#4'), (2, 'B3')], [(8, 'C#4')], [(4, 'F#4'), (2, 'A4'), (2, 'B4')], [(4, 'C#5'), (4, 'A4')], [(3, 'B4'), (1, 'A4'), (4, 'F#4')], [(4, 'G#4'), (4, 'F4')]]),
 'fortaleza': dict(bpm=104, acordes='Gm Gm Eb F Gm Bb Cm D', fondo='cuerdas', arpegio='caja', solista='metales', vocal='a', ritmo='marcha', bajo=(0, 1, 2, 3, 3.5), extra='yunque',
   tema=[[(3, 'G3'), (.5, 'G3'), (.5, 'A3'), (4, 'Bb3')], [(3, 'D4'), (1, 'C4'), (2, 'Bb3'), (2, 'A3')], [(3, 'G3'), (1, 'Bb3'), (4, 'Eb4')], [(2, 'D4'), (2, 'C4'), (4, 'A3')], [(3, 'G4'), (.5, 'G4'), (.5, 'A4'), (4, 'Bb4')], [(3, 'A4'), (1, 'F4'), (4, 'D4')], [(2, 'Eb4'), (2, 'G4'), (4, 'C4')], [(4, 'D4'), (4, 'F#4')]]),
 'hielo': dict(bpm=96, acordes='Bm G D A Bm Em G F#', fondo='agudas', arpegio='campana', solista='coro', vocal='a', ritmo='lento', bajo=(0, 1.5, 2, 3.5), extra='viento',
   tema=[[(3, 'B4'), (1, 'C#5'), (4, 'D5')], [(3, 'D5'), (1, 'C#5'), (4, 'B4')], [(3, 'A4'), (1, 'B4'), (4, 'F#4')], [(8, 'E4')], [(3, 'B4'), (1, 'C#5'), (2, 'D5'), (2, 'F#5')], [(4, 'E5'), (4, 'B4')], [(3, 'D5'), (1, 'B4'), (4, 'G4')], [(4, 'A#4'), (4, 'F#4')]]),
 'naturaleza': dict(bpm=106, acordes='Am D Am G Am C D Em', fondo='cuerdas', arpegio='pulsada', solista='flauta', vocal='o', ritmo='tribal', bajo=(0, 1.5, 2.5, 3), extra='hojas',
   tema=[[(1.5, 'A4'), (.5, 'B4'), (1, 'C5'), (1, 'B4'), (4, 'A4')], [(1.5, 'F#4'), (.5, 'G4'), (2, 'A4'), (4, 'D4')], [(1.5, 'E4'), (.5, 'G4'), (2, 'A4'), (2, 'C5'), (2, 'A4')], [(4, 'B4'), (4, 'G4')], [(1.5, 'A4'), (.5, 'B4'), (1, 'C5'), (1, 'D5'), (4, 'E5')], [(2, 'E5'), (2, 'D5'), (4, 'C5')], [(1.5, 'D5'), (.5, 'C5'), (2, 'A4'), (4, 'F#4')], [(4, 'G4'), (4, 'E4')]]),
 'pradera': dict(bpm=118, acordes='G C G D Em C Am7 D', fondo='cuerdas', arpegio='pulsada', solista='flauta', vocal='a', ritmo='galope', bajo=(0, 1, 2, 3), extra='hojas',
   tema=[[(1, 'D4'), (1, 'G4'), (1, 'A4'), (1, 'B4'), (4, 'D5')], [(3, 'C5'), (1, 'B4'), (4, 'G4')], [(1, 'D4'), (1, 'G4'), (1, 'B4'), (1, 'A4'), (4, 'G4')], [(6, 'A4'), (2, 'F#4')], [(1, 'E4'), (1, 'G4'), (1, 'B4'), (1, 'D5'), (4, 'E5')], [(3, 'E5'), (1, 'D5'), (4, 'C5')], [(2, 'C5'), (2, 'B4'), (2, 'A4'), (2, 'G4')], [(4, 'F#4'), (4, 'A4')]]),
 'volcan': dict(bpm=122, acordes='C5 Db C5 Bbm Ab Db Bbm C', fondo='grave', arpegio='tambores', solista='metales', vocal='a', ritmo='pesado', guitarra=1.1, bajo=(0, .5, .75, 1.5, 2, 2.5, 2.75, 3.5), extra='yunque',
   tema=[[(3, 'C4'), (1, 'Db4'), (4, 'C4')], [(3, 'F4'), (1, 'Eb4'), (4, 'Db4')], [(3, 'C4'), (1, 'Eb4'), (4, 'G4')], [(2, 'F4'), (2, 'Eb4'), (4, 'Db4')], [(3, 'Eb4'), (1, 'F4'), (4, 'Ab4')], [(3, 'Ab4'), (1, 'F4'), (4, 'Db4')], [(2, 'Bb3'), (2, 'Db4'), (4, 'F4')], [(4, 'E4'), (4, 'G4')]]),
}
# (pulso, tono del parche, fuerza, lugar)
RITMOS = {
 'galope': ((0, 52, 1, .5), (.75, 68, .5, .3), (1, 68, .55, .65), (2, 52, .85, .5), (2.75, 74, .5, .7), (3, 66, .6, .35), (3.5, 60, .7, .6)),
 'tribal': ((0, 50, 1, .5), (.5, 74, .5, .25), (.75, 74, .45, .3), (1.5, 60, .8, .65), (2, 50, .75, .5), (2.5, 82, .5, .75), (3, 60, .8, .4), (3.25, 74, .45, .3), (3.5, 74, .55, .7)),
 'carrera': ((0, 54, 1, .5), (.5, 78, .4, .3), (1, 62, .75, .65), (1.5, 78, .4, .3), (2, 54, .9, .5), (2.5, 78, .45, .7), (3, 62, .75, .4), (3.25, 84, .4, .7), (3.5, 84, .5, .3)),
 'pesado': ((0, 44, 1.1, .5), (1, 80, .45, .65), (1.5, 52, .8, .4), (2, 44, .9, .5), (3, 80, .5, .35), (3.5, 52, .8, .6)),
 'marcha': ((0, 50, 1, .5), (1, 62, .7, .4), (2, 50, .9, .5), (3, 62, .7, .6), (3.5, 62, .5, .6)),
 'lento': ((0, 48, .9, .5), (1.5, 62, .5, .65), (2, 48, .6, .5), (3.5, 62, .5, .35))}


def capas(nombre):
    k = TEMAS[nombre]; P = 60 / k['bpm']; C = 4 * P; N = 16; ir = sala(3.4 if nombre in ('caverna', 'hielo') else 2.6); base, inten, cli = (Lienzo(N * C) for _ in range(3)); gu = k.get('guitarra', 0); ex = k.get('extra')
    for c in range(N):
        nom = k['acordes'].split()[c // 2]; notas, raiz = acorde(nom); t = c * C; f = hz(raiz); fg = f if f > 48 else f * 2
        if c % 2 == 0:
            D = 2 * C; fo = k['fondo']
            for i, n in enumerate(notas):
                if fo == 'cuerdas': base.pon(t, cuerdas(hz(n), D - .2, .16, 2200 + 350 * i, .5, .9), 1, .45)
                elif fo == 'agudas': base.pon(t, cuerdas(hz(n + 12), D - .2, .1, 5200, .9, 1.2), 1, .8); base.pon(t, coro(hz(n), D - .3, .07, 'o'), 1, .8)
                elif fo == 'coro': base.pon(t, coro(hz(n), D - .4, .2, 'o', .7), 1, .9)
                elif fo == 'grave': base.pon(t, cuerdas(hz(n - 12), D - .2, .17, 1100 + 250 * i, .3, .8), 1, .4)
                elif fo == 'tremolo':
                    x = cuerdas(hz(n), D - .2, .17, 2900, .3, .8); u = np.arange(len(x)) / SR; base.pon(t, x * (.55 + .45 * np.sin(TAU * 11 * u + i))[:, None], 1, .45)
            base.pon(t, cuerdas(fg, D - .1, .3, 850, .35, .8), 1, .25); base.pon(t, tambor(44, 2.1, .7, .35), .8, .5)
            if ex == 'yunque': inten.pon(t + 3 * P, yunque(.13, 430, .7), 1, .5); inten.pon(t + 7 * P, yunque(.16, 430, .3), 1, .5)
            if ex == 'rugidos': base.pon(t + 6 * P, trueno(2.4, .1), 1, .3)
            if ex == 'gotas':
                for _ in range(3): base.pon(t + az.uniform(0, D), gota(az.uniform(900, 2300), az.uniform(.05, .13), az.uniform(.1, .9)), 1, 2.2)
            for i, n in enumerate(notas[1:4]): cli.pon(t, coro(hz(n + 12 * (i == 2)), D - .3, .22, k['vocal'], .15), 1, .7)
        ar = k['arpegio']
        for i in range(8):
            n = notas[(0, 2, 1, 3, 2, 1, 3, 2)[(i + c) % 8] % len(notas)]; p = t + i * P / 2 + az.normal(0, .003)
            if ar == 'pulsada': base.pon(p, pulsada(hz(n + 12 * (i % 4 == 3)), 1.5, .17 * (1 if i % 4 == 0 else .7), .55, .3 + .4 * (i % 2)), 1, .4)
            elif ar == 'campana' and i % 2 == (c % 2): base.pon(p, campana(hz(n + 24), 3, .05 * (1 if i < 2 else .7), .2 + .08 * i), 1, 1.1)
            elif ar == 'reloj': base.pon(p, pulsada(hz(notas[0] - 12 if i % 2 == 0 else notas[-1]), .3, .16, .35, .4 + .2 * (i % 2)), 1, .25); base.pon(p, sacude(.045 if i % 2 else .07, .6), 1, .1)
            elif ar == 'tambores' and i in (0, 3, 6): base.pon(p, tambor(58 if i else 46, 1.1, .6 if i else .8, .5, .35 + .1 * i / 2), .75, .4)
            elif ar == 'caja' and i % 2 == 0: base.pon(p, caja(.12 if i else .17, .45), 1, .4); base.pon(p + P * .75, caja(.06, .45), 1, .4) if i in (2, 6) else None
        if ex == 'hojas':
            for i in range(8): base.pon(t + i * P / 2, sacude(.03 if i % 2 == 0 else .05, .35 + .3 * (i % 2)), 1, .15)
        # intensidad
        for i in range(16):
            n = notas[GALOPE[i % 8] % len(notas)]; ac = 1. if i % 4 == 0 else .72 if i % 4 == 2 else .5
            if nombre in ('hielo', 'caverna', 'fortaleza') and i % 2: continue
            for o, v in ((0, .2), (-12, .2)): inten.pon(t + i * P / 4 + az.normal(0, .002), staccato(hz(n + o), P / 4 * .8, v * ac), 1, .2)
            inten.pon(t + i * P / 4, sacude(.045 * ac, .35 + .3 * (i % 2)), 1, .1)
        for i in k['bajo']: inten.pon(t + i * P, bajo(fg, P * .45, .3), 1, .02)
        for p, to, v, pa in RITMOS[k['ritmo']]: inten.pon(t + p * P, tambor(to, 1, v, .7, pa), .55, .28)
        if k['ritmo'] == 'marcha':
            for i, v in ((0, .2), (1, .15), (1.5, .1), (2, .2), (2.75, .08), (3, .16), (3.25, .1), (3.5, .13), (3.75, .1)): inten.pon(t + i * P, caja(v), 1, .3)
        # climax
        for b in (1, 3): cli.pon(t + b * P, tambor(92, .7, .75, 1.5), .5, .6)
        if gu:
            for i in range(8): largo = i in ((0, 5) if k['ritmo'] != 'pesado' else (0, 3, 6)); cli.pon(t + i * P / 2, guitarra(fg if fg > 60 else fg * 2, P * (.95 if largo else .28), .14 * gu, not largo), 1, .06)
        if c % 4 == 3:
            for i in range(8): cli.pon(t + (2 + i / 4) * P, tambor((96, 88, 80, 72, 66, 60, 55, 50)[i], .8, .42 + .06 * i, .8, .2 + .08 * i), .5, .35)
            cli.pon(t + C - 1.6, platillo(3, .12, 1.6), 1, .4)
        elif c == 0: cli.pon(t, platillo(3, .11), 1, .4)
    if ex == 'viento': base.x += viento(N * C, 520, .012); inten.x += viento(N * C, 900, .006, 5)
    if nombre == 'volcan': base.x += viento(N * C, 60, .03, 4)
    for a, frase in enumerate(k['tema']):
        p = a * 8.
        for d, nota in frase:
            f = hz(nota); s = d * P * .93
            if k['solista'] == 'flauta': base.pon(p * P, flauta(f, s, .13, .42), 1, .6); cli.pon(p * P, metales(f, s, .26), 1, .4)
            elif k['solista'] == 'coro': cli.pon(p * P, coro(f, s, .34, 'a', .12, .5), 1, .7); cli.pon(p * P, metales(f / 2, s, .26), 1, .4)
            elif k['solista'] == 'cuerdas': cli.pon(p * P, cuerdas(f, s, .3, 5600, .06, .3), 1, .45); cli.pon(p * P, metales(f / 2, s, .26), 1, .4)
            else: cli.pon(p * P, metales(f, s, .3), 1, .4); cli.pon(p * P, metales(f / 2, s, .28), 1, .4)
            if a >= 4: cli.pon(p * P, cuerdas(f * 2, s, .13, 5200, .07, .3), 1, .5)
            p += d
        assert abs(p - a * 8 - 8) < 1e-6, (nombre, a)
    return termina(base, inten, cli, ir)


def termina(base, inten, cli, ir):
    """Mezcla, equilibrio para parlante de celular y volumenes parejos entre familias."""
    m = [para_celular(filtro(np.tile(l.mezcla(ir), (2, 1)), 'high', 36), g, p, ar)[l.n:] for l, g, p, ar in ((base, .55, 1.8, .4), (inten, .72, 2.4, .8), (cli, .45, 1.1, .4))]
    m = [x / x.std() * r for x, r in zip(m, (.105, .125, .135))]; k = min(1., 1.25 / np.abs(sum(m)).max()); return [limita(x * k, .92) for x in m]
