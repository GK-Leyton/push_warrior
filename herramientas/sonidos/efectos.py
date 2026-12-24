"""Efectos del combate. Cada uno devuelve estereo; se guardan normalizados."""
from sinte import *

IR = sala(1.6, 6500, 9)


def _silba(d, f0, f1, ancho=.5):
    """Aire que corta: ruido con una banda que se mueve."""
    t = tiempo(d); r = az.normal(size=len(t)); o = np.zeros(len(t)); fs = np.geomspace(min(f0, f1), max(f0, f1), 9); k = np.log(f0 * (f1 / f0) ** (t / d))
    for f in fs: o += filtro(r, 'band', [f * (1 - ancho / 2), f * (1 + ancho / 2)]) * np.exp(-((k - np.log(f)) / .28) ** 2)
    return o * np.sin(np.pi * t / d) ** 1.3


def _impacto(peso=1., tono=62, d=.75):
    t = tiempo(d); x = tambor(tono, d, .95, 1.4)[:, 0]; r = az.normal(size=len(t)); x += filtro(r, 'low', 420) * np.exp(-t / .09) * 2.2 * peso + filtro(r, 'band', [700, 3200]) * np.exp(-t / .028) * 1.4 + np.sin(TAU * np.cumsum(38 + 60 * np.exp(-t / .05)) / SR) * np.exp(-t / .22) * peso; return np.tanh(x * 1.5)


def _garganta(d, f0, f1, aspero=1., formas=((420, 1), (900, .7), (1700, .4), (2900, .2))):
    """Rugido: cuerdas vocales enormes e irregulares pasando por una garganta."""
    t = tiempo(d); n = len(t); f = f0 * (f1 / f0) ** (t / d) * (1 + .05 * filtro(az.normal(size=n), 'low', 14) * 12); p = np.cumsum(f) / SR; s = sierra(f, n) + .8 * sierra(f / 2, n) + .5 * sierra(f * 1.007, n); m = 1 + aspero * .6 * np.sin(TAU * p / 3) + aspero * filtro(az.normal(size=n), 'low', 60) * 5
    s = np.tanh((s * m + az.normal(size=n) * .9 * aspero) * 1.4); y = sum(filtro(s, 'band', [c * .72, c * 1.32]) * g for c, g in formas) + filtro(s, 'low', 240) * .9; return np.tanh(y * 2) * np.minimum(t / .06, 1) * np.minimum((d - t) / (d * .45), 1) ** 1.2


def junta(*xs):
    n = max(int(a * SR) + len(x) for a, x, _ in xs); o = np.zeros(n)
    for a, x, g in xs: i = int(a * SR); o[i:i + len(x)] += x * g
    return np.repeat(o[:, None], 2, 1)


def vidrio(d=.9):
    t = tiempo(d); return sum(np.sin(TAU * az.uniform(2200, 8200) * t) * np.exp(-np.maximum(t - q, 0) / az.uniform(.03, .16)) * (t > q) * az.uniform(.3, 1) for q in az.exponential(.07, 26)) / 6


def efectos():
    def ac(ns, d, f, v=1.): return sum(metales(hz(n), d, f * v) for n in ns)
    def fila(*p):   # (segundo, sonido estereo)
        o = np.zeros((max(int(a * SR) + len(x) for a, x in p), 2))
        for a, x in p: i = int(a * SR); o[i:i + len(x)] += x
        return o
    e = {
        'golpe': (junta((0, _silba(.16, 700, 3200), .5), (.1, _impacto(), 1)), .22),
        'golpe_perfecto': (junta((0, _silba(.2, 600, 5200), .7), (.13, _impacto(1.5, 50, 1.1), 1.1), (.13, vidrio(), .5)), .4),
        'fallo': (junta((0, _silba(.32, 2600, 380), 1.), (.2, _impacto(.4, 90, .25), .22)), .15),
        'enemigo_ataca': (junta((0, _garganta(.55, 95, 70, 1.), .8), (.22, _silba(.3, 300, 1900, .8), 1.1), (.46, _impacto(1.4, 46, 1.), 1.15)), .35),
        'te_golpean': (junta((0, _impacto(1.2, 74, .6), 1.), (.02, vidrio(.5), .25), (.02, filtro(az.normal(size=int(.35 * SR)), 'band', [900, 2600]) * np.exp(-tiempo(.35) / .06), 1.)), .2),
        'rugido': (junta((0, _garganta(1.9, 105, 58, 1.3), 1.), (0, _garganta(1.9, 62, 36, 1.6, ((260, 1), (620, .6), (1300, .3))), .8)), .55),
        'enemigo_cae': (junta((0, _garganta(1.5, 100, 34, 1.2), .9), (.95, _impacto(2., 40, 1.4), 1.3), (1.12, _impacto(.8, 58, .6), .5), (1., filtro(az.normal(size=int(1.2 * SR)), 'low', 700) * np.exp(-tiempo(1.2) / .3), 1.2)), .5),
        'victoria': (fila((0, ac(('D3', 'A3', 'D4'), .22, .3)), (.27, ac(('D3', 'A3', 'D4'), .1, .3)), (.4, ac(('F3', 'C4', 'F4'), .25, .33)), (.7, ac(('G3', 'D4', 'G4'), .25, .36)), (1., ac(('D3', 'A3', 'D4', 'F#4', 'A4'), 1.7, .36)), (1., sum(coro(hz(n), 1.7, .3, 'a', .1) for n in ('D4', 'F#4', 'A4'))), *((a, tambor(56, 1.2, .8, 1.)) for a in (0, .4, .7, 1.)), (1., platillo(2.6, .3))), .5),
        'derrota': (fila((0, ac(('D3', 'F3', 'A3'), .5, .3)), (.55, ac(('C3', 'Eb3', 'G3'), .5, .28)), (1.1, ac(('Bb2', 'D3', 'F3'), .6, .26)), (1.75, ac(('A2', 'C#3', 'E3'), 1.6, .24)), (1.75, sum(coro(hz(n), 1.7, .25, 'o', .3) for n in ('A3', 'C#4', 'E4'))), (0, tambor(44, 2, .8, .4)), (1.75, tambor(40, 2.4, .9, .4))), .6)}
    r = {}
    for k, (x, eco) in e.items():
        y = con_sala(x, IR, eco); y = para_celular(filtro(y, 'high', 34), .6, 1.6, .7); y = limita(y / np.abs(y).max() * 1.5, .92); fin = np.flatnonzero(np.abs(y).max(1) > .004)[-1] + 1; y = y[:fin]; y[-2000:] *= np.linspace(1, 0, 2000)[:, None]; r[k] = y
    # el perfecto lleva ademas una campana limpia
    c = con_sala(campana(hz('A5'), 1.8, .16, .4) + campana(hz('D6'), 1.8, .16, .6), IR, .5); i = int(.14 * SR); y = r['golpe_perfecto']; n = max(len(y), i + len(c)); o = np.zeros((n, 2)); o[:len(y)] += y; o[i:i + len(c)] += c; r['golpe_perfecto'] = limita(o, .92)
    return r
