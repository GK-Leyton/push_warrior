"""Tema del Santuario de la Estrella: re menor, 108 pulsos, 16 compases. Tres capas que se suman segun el combate."""
from sinte import *

BPM = 108; P = 60 / BPM; C = 4 * P; N = 16
ACORDES = [('D', 'D2', ('D3', 'A3', 'D4', 'F4')), ('Bb', 'Bb1', ('D3', 'Bb3', 'D4', 'F4')), ('Gm', 'G1', ('D3', 'Bb3', 'D4', 'G4')), ('A', 'A1', ('E3', 'A3', 'C#4', 'E4')), ('D', 'D2', ('D3', 'A3', 'D4', 'F4')), ('F', 'F1', ('C3', 'A3', 'C4', 'F4')), ('Eb', 'Eb2', ('Eb3', 'Bb3', 'Eb4', 'G4')), ('A', 'A1', ('E3', 'A3', 'C#4', 'E4'))]
TEMA = [(0, 3, 'D4'), (3, 1, 'F4'), (4, 3, 'E4'), (7, 1, 'D4'), (8, 2, 'Bb3'), (10, 2, 'D4'), (12, 4, 'A3'), (16, 3, 'D4'), (19, 1, 'F4'), (20, 2, 'A4'), (22, 2, 'G4'), (24, 2, 'G4'), (26, 1, 'F4'), (27, 1, 'Eb4'), (28, 4, 'E4')]


def capas():
    ir = sala(3.2); base, inten, cli = (Lienzo(N * C) for _ in range(3))
    for c in range(N):
        _, raiz, notas = ACORDES[c // 2]; t = c * C; f = hz(raiz)
        if c % 2 == 0:
            for i, n in enumerate(notas): base.pon(t, cuerdas(hz(n), 2 * C - .2, .15, 2300 + 300 * i, .7, 1.1), 1, .5); base.pon(t, coro(hz(n), 2 * C - .4, .12, 'o'), 1, .8)
            base.pon(t, cuerdas(f, 2 * C - .1, .3, 900, .4, .9), 1, .25); base.pon(t, tambor(44, 2.2, .75, .35), .85, .5)
            for i, n in enumerate(notas[1:]): cli.pon(t, coro(hz(n) * (2 if i == 2 else 1), 2 * C - .3, .24, 'a', .18), 1, .7)
        base.pon(t + 2.5 * P, tambor(58, 1.1, .35, .3, .35), .7, .5)
        for i, (p, k) in enumerate(((0, 0), (1.5, 3), (3, 2))): base.pon(t + p * P, campana(hz(notas[k]) * 4, 3, .05 * (1 if i == 0 else .7), .25 + .25 * i), 1, 1.1)
        # intensidad: cuerdas que galopan, bajo y tambores
        for i in range(16):
            n = notas[(0, 1, 2, 1, 3, 1, 2, 1)[i % 8]]; ac = 1. if i % 4 == 0 else .72 if i % 4 == 2 else .5; inten.pon(t + i * P / 4 + az.normal(0, .002), staccato(hz(n), P / 4 * .8, .2 * ac), 1, .22); inten.pon(t + i * P / 4 + az.normal(0, .002), staccato(hz(n) / 2, P / 4 * .8, .2 * ac), 1, .15); inten.pon(t + i * P / 4, sacude(.05 * ac, .35 + .3 * (i % 2)), 1, .1)
        for i in (0, .75, 1.5, 2, 2.75, 3.5): inten.pon(t + i * P, bajo(f if hz('D1') * 1.2 < f else f * 2, P * .5, .32), 1, .02)
        for p, to, v, pa in ((0, 50, 1, .5), (.75, 66, .5, .3), (1.5, 58, .72, .62), (2, 50, .85, .5), (2.75, 74, .5, .72), (3, 66, .6, .3), (3.5, 58, .72, .62)): inten.pon(t + p * P, tambor(to, 1, v, .7, pa), .55, .28)
        # climax: metales con el tema, guitarras y redobles
        g = f if f > 60 else f * 2
        for i in range(8): cli.pon(t + i * P / 2, guitarra(g, P * (.95 if i in (0, 5) else .3), .15, i not in (0, 5)), 1, .06)
        for b in (1, 3): cli.pon(t + b * P, tambor(92, .7, .8, 1.5), .5, .6)
        if c % 4 == 3:
            for i in range(8): cli.pon(t + (2 + i / 4) * P, tambor((96, 88, 80, 72, 66, 60, 55, 50)[i], .8, .45 + .06 * i, .8, .2 + .08 * i), .5, .35)
            cli.pon(t + C - 1.6, platillo(3, .13, 1.6), 1, .4)
        elif c % 4 == 0 and c == 0: cli.pon(t, platillo(3, .12), 1, .4)
    for p, d, n in [(a + r, d, n) for r in (0, 32) for a, d, n in TEMA]:
        for k, v in ((1, .3), (.5, .3)): cli.pon(p * P, metales(hz(n) * k, d * P * .93, v), 1, .4)
        if p >= 32: cli.pon(p * P, cuerdas(hz(n) * 2, d * P * .95, .15, 5200, .07, .3), 1, .5)
    m = [para_celular(filtro(np.tile(l.mezcla(ir), (2, 1)), 'high', 36), g, p, ar)[l.n:] for l, g, p, ar in ((base, .55, 1.8, .4), (inten, .72, 2.4, .8), (cli, .45, 1.1, .4))]   # el filtro ya viene "en marcha": sin salto en la costura
    def rms(x): return np.sqrt((x ** 2).mean())
    m = [x / rms(x) * r for x, r in zip(m, (.105, .125, .135))]; pico = np.abs(sum(m)).max(); k = min(1., 1.25 / pico); return [limita(x * k, .92) for x in m]
