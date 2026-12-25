"""Orquesta sintetizada en estereo para Push Warrior. Todo se suma en un lienzo circular: la cola del final
suena sobre el principio y el bucle no tiene corte."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
TAU = 2 * np.pi
az = np.random.default_rng(7)


def hz(n):
    """'D3', 'Bb2' o numero MIDI a frecuencia."""
    if isinstance(n, str):
        k = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[n[0]] + n.count('b') * -1 + n.count('#'); n = k + 12 * (int(n[-1]) + 1)
    return 440 * 2 ** ((n - 69) / 12)


def filtro(x, tipo, f, orden=2): return sosfilt(butter(orden, np.clip(f, 20, SR * .47), tipo, fs=SR, output='sos'), x, axis=0)
def tiempo(d): return np.arange(int(d * SR)) / SR
def adsr(d, a, r, sost=1., dec=.15):
    t = tiempo(d + r); e = np.minimum(t / a, 1) * (sost + (1 - sost) * np.exp(-np.maximum(t - a, 0) / dec)); return e * np.where(t > d, np.exp(-(t - d) / (r / 5)), 1)


def sierra(f, n, fase=None):
    """Diente de sierra sin aliasing (polyBLEP); `f` puede variar en el tiempo."""
    dt = np.broadcast_to(np.asarray(f, float) / SR, (n,)); p = (np.cumsum(dt) + (az.uniform() if fase is None else fase)) % 1; y = 2 * p - 1
    a = p < dt; x = p[a] / dt[a]; y[a] -= x + x - x * x - 1; b = p > 1 - dt; x = (p[b] - 1) / dt[b]; y[b] -= x * x + x + x + 1; return y


def seccion(f, n, voces=7, des=.0045, vib=.0035, retardo=.25):
    """Varios musicos tocando lo mismo: cada uno con su afinacion, su vibrato y su lugar."""
    t = np.arange(n) / SR; o = np.zeros((n, 2))
    for i in range(voces):
        d = 1 + des * (2 * i / max(voces - 1, 1) - 1) + az.normal(0, .0008); v = 1 + vib * np.minimum(t / retardo, 1) * np.sin(TAU * az.uniform(4.6, 6.2) * t + az.uniform(0, TAU)); s = sierra(f * d * v, n); p = .5 + .42 * (2 * i / max(voces - 1, 1) - 1) * (-1) ** i
        o += s[:, None] * [np.cos(p * np.pi / 2), np.sin(p * np.pi / 2)]
    return o / np.sqrt(voces)


def cuerdas(f, d, fuerza=1., brillo=3200, a=.35, r=.7):
    e = adsr(d, a, r); x = seccion(f, len(e), 9); x = filtro(filtro(x, 'low', brillo), 'high', max(f * .7, 60)); x += filtro(az.normal(size=x.shape), 'band', [2500, 6000]) * .012; return x * e[:, None] * fuerza


def staccato(f, d, fuerza=1.):
    e = adsr(d, .008, .16, .25, .06); x = seccion(f, len(e), 6, .005, 0); y = filtro(x, 'low', 4800) * np.exp(-np.arange(len(e)) / SR / .07)[:, None] + filtro(x, 'low', 1500) * .8
    y[:, :] += filtro(az.normal(size=x.shape), 'band', [1800, 7000]) * (np.exp(-np.arange(len(e)) / SR / .015) * .25)[:, None]; return filtro(y, 'high', 90) * e[:, None] * fuerza


def coro(f, d, fuerza=1., vocal='a', a=.5, r=.9):
    e = adsr(d, a, r); n = len(e); x = seccion(f, n, 10, .009, .007, .4) + filtro(az.normal(size=(n, 2)), 'band', [400, 5000]) * .09; F = {'a': ((700, 110, 1), (1150, 130, .6), (2700, 220, .22), (3500, 300, .12)), 'o': ((430, 90, 1), (800, 110, .5), (2500, 220, .1), (3300, 300, .06))}[vocal]
    return sum(filtro(x, 'band', [c - w, c + w]) * g for c, w, g in F) * e[:, None] * fuerza * 2.4 + filtro(x, 'low', max(f * 1.3, 180)) * e[:, None] * .25 * fuerza


def metales(f, d, fuerza=1., a=.05, r=.22):
    """Trompas y trombones: mas brillo cuanto mas soplan."""
    e = adsr(d, a, r, .78, .25); n = len(e); t = np.arange(n) / SR; x = seccion(f * (1 - .02 * np.exp(-t / .03)), n, 5, .003, .003, .35); b = (e / e.max()) ** 1.6 * fuerza ** .5
    y = filtro(x, 'low', 700) * .9 + filtro(x, 'low', 2100) * b[:, None] * .7 + filtro(x, 'band', [1200, 5200]) * (b ** 2)[:, None] * .5; return np.tanh(y * 1.3) * e[:, None] * fuerza


def guitarra(f, d, fuerza=1., tapada=False):
    """Quinta distorsionada, doblada a cada lado."""
    e = adsr(d, .003, .08, .0 if tapada else .7, .09 if tapada else .8); n = len(e); o = np.zeros((n, 2))
    for c in (0, 1): x = sum(sierra(f * k * (1 + az.normal(0, .0015)), n) * g for k, g in ((1, 1), (1.4983, .8), (2, .55))); x = np.tanh(filtro(x, 'high', 110) * e * 7) * .7 + np.tanh(x * e * 2) * .3; o[:, c] = filtro(filtro(x, 'low', 4300, 4), 'high', 75)
    return o * np.minimum(e * 3, 1)[:, None] * fuerza


def bajo(f, d, fuerza=1.):
    e = adsr(d, .006, .1, .7, .2); n = len(e); t = np.arange(n) / SR; x = np.sin(TAU * f * t) * .9 + filtro(np.tanh(sierra(f, n) * 2.2), 'low', 650) * .55; return np.repeat((np.tanh(x * 1.3) * e * fuerza)[:, None], 2, 1)


def tambor(tono=52, d=1.3, fuerza=1., golpe=.5, pan=.5):
    """Taiko: la membrana cae de tono, el cuerpo resuena y la baqueta chasquea."""
    t = tiempo(d); tono *= az.normal(1, .012); f = tono * (1 + 1.5 * np.exp(-t / .022) + .22 * np.exp(-t / .12)); x = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t / (d * .24)); x += .4 * np.sin(TAU * np.cumsum(f * 1.593) / SR) * np.exp(-t / (d * .09)) + .22 * np.sin(TAU * np.cumsum(f * 2.14) / SR) * np.exp(-t / .07)
    r = az.normal(size=len(t)); x += filtro(r, 'band', [140, 900]) * np.exp(-t / .05) * 1.3 * golpe + filtro(r, 'band', [1500, 6500]) * np.exp(-t / .009) * 1.5 * golpe; x = np.tanh(x * (1.1 + fuerza)) * fuerza; return x[:, None] * [np.cos(pan * np.pi / 2) * 1.41, np.sin(pan * np.pi / 2) * 1.41]


def platillo(d=2.6, fuerza=1., sube=0.):
    t = tiempo(d + sube); o = np.zeros((len(t), 2)); e = np.where(t < sube, (t / max(sube, 1e-9)) ** 2.6, np.exp(-np.maximum(t - sube, 0) / (d * .28)))
    for c in (0, 1): m = sum(np.sign(np.sin(TAU * f * az.normal(1, .004) * t + az.uniform(0, 6))) for f in (3211, 4178, 5423, 6311, 7207, 8431)) / 6; o[:, c] = filtro(m * .5 + az.normal(size=len(t)) * .5, 'high', 4800) * e
    return o * fuerza


def sacude(fuerza=1., pan=.6):
    t = tiempo(.09); x = filtro(az.normal(size=len(t)), 'band', [6000, 13000]) * np.sin(np.pi * np.minimum(t / .06, 1)) ** 2; return x[:, None] * [1 - pan, pan] * fuerza * 2


def campana(f, d=3.5, fuerza=1., pan=.5):
    t = tiempo(d); x = sum(g * np.sin(TAU * f * k * t + az.uniform(0, 6)) * np.exp(-t / (d * s)) for k, g, s in ((1, 1, .3), (2.004, .55, .22), (2.997, .3, .14), (4.21, .22, .09), (5.43, .14, .06), (6.8, .08, .04))); x *= np.minimum(t / .002, 1); return x[:, None] * [np.cos(pan * np.pi / 2) * 1.3, np.sin(pan * np.pi / 2) * 1.3] * fuerza


def sala(d=2.8, brillo=5200, seed=3):
    """Respuesta de un salon grande: primeros rebotes y cola que se apaga antes en los agudos."""
    g = np.random.default_rng(seed); t = tiempo(d); r = g.normal(size=(len(t), 2)); o = sum(filtro(r, 'band', b) * np.exp(-t / (d * k))[:, None] for b, k in (([90, 500], .2), ([500, 2000], .17), ([2000, brillo], .1))); o *= np.minimum(t / .03, 1)[:, None]
    for _ in range(14): i = int(g.uniform(.008, .075) * SR); o[i, g.integers(0, 2)] += g.choice([-1, 1]) * g.uniform(3, 7)
    return o / np.sqrt((o ** 2).sum(0))


class Lienzo:
    """Pista circular con su propio envio a la sala."""
    def __init__(s, seg): s.n = int(round(seg * SR)); s.x = np.zeros((s.n, 2)); s.e = np.zeros((s.n, 2))
    def pon(s, seg, y, vol=1., eco=.25):
        i = int(round(seg * SR)); k = np.arange(i, i + len(y)) % s.n; np.add.at(s.x, k, y * vol); np.add.at(s.e, k, y * vol * eco); return s
    def mezcla(s, ir):
        h = np.zeros((s.n, 2)); np.add.at(h, np.arange(len(ir)) % s.n, ir); return s.x + np.stack([np.fft.irfft(np.fft.rfft(s.e[:, c]) * np.fft.rfft(h[:, c]), s.n) for c in (0, 1)], -1)


def con_sala(x, ir, eco): return np.pad(x, ((0, len(ir) - 1), (0, 0))) + np.stack([fftconvolve(x[:, c], ir[:, c]) for c in (0, 1)], -1) * eco
def limita(x, techo=.95): return np.tanh(x / techo) * techo


def para_celular(x, grave=.5, presencia=.9, armonicos=.5):
    """Un parlante pequeno no da graves: se bajan y se les anaden armonicos, que el oido completa como si los oyera."""
    b = filtro(x, 'low', 140); r = np.sqrt((b ** 2).mean()) + 1e-9; h = filtro(np.tanh(b / r * 1.4) * r, 'band', [170, 1100]); return x - b * grave + h * armonicos * 2.2 + filtro(x, 'high', 1500) * presencia


# ---------- mas timbres ----------
def pulsada(f, d=1.6, fuerza=1., brillo=.5, pan=.5):
    """Cuerda pulsada (arpa, laud): parciales que se apagan mas rapido cuanto mas agudos."""
    t = tiempo(d); x = sum(np.sin(TAU * f * k * np.sqrt(1 + 2e-4 * k * k) * t + az.uniform(0, 6)) * brillo ** (k - 1) / k ** .4 * np.exp(-t * (1.6 + .9 * k)) for k in range(1, 9) if f * k < 15000)
    x += filtro(az.normal(size=len(t)), 'band', [1200, 6000]) * np.exp(-t / .006) * .25; x *= np.minimum(t / .0015, 1); return x[:, None] * [np.cos(pan * np.pi / 2) * 1.4, np.sin(pan * np.pi / 2) * 1.4] * fuerza


def flauta(f, d, fuerza=1., pan=.5):
    e = adsr(d, .06, .18, .85, .2); n = len(e); t = np.arange(n) / SR; vib = np.minimum(t / .4, 1) * np.sin(TAU * 5.1 * t); p = TAU * np.cumsum(f * (1 + .005 * vib - .015 * np.exp(-t / .02))) / SR
    x = np.sin(p) + .32 * np.sin(2 * p + .4) + .12 * np.sin(3 * p) + .04 * np.sin(4 * p); x = x * (1 + .12 * vib) + filtro(az.normal(size=n), 'band', [f * .9, min(f * 4, 12000)]) * .16 * (1 + 2 * np.exp(-t / .03)); return (x * e)[:, None] * [np.cos(pan * np.pi / 2) * 1.4, np.sin(pan * np.pi / 2) * 1.4] * fuerza


def yunque(fuerza=1., tono=520, pan=.5):
    t = tiempo(1.4); x = sum(g * np.sin(TAU * tono * k * t + az.uniform(0, 6)) * np.exp(-t / s) for k, g, s in ((1, .7, .3), (2.76, 1, .22), (4.07, .6, .16), (5.4, .7, .13), (8.9, .4, .06))) + filtro(az.normal(size=len(t)), 'high', 3000) * np.exp(-t / .008) * 1.5; return x[:, None] * [np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)] * fuerza


def caja(fuerza=1., pan=.5):
    """Redoblante de marcha."""
    t = tiempo(.32); r = az.normal(size=len(t)); x = np.sin(TAU * 190 * t) * np.exp(-t / .04) + filtro(r, 'band', [900, 8000]) * np.exp(-t / .075) * 1.1; return np.tanh(x * 1.4)[:, None] * [np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)] * fuerza


def viento(seg, f0=420, fuerza=1., ciclos=3):
    """Rafagas; `ciclos` enteros por bucle para que no haya corte."""
    n = int(round(seg * SR)); u = np.arange(n) / n; o = np.zeros((n, 2))
    for c in (0, 1):
        F_ = np.fft.rfft(az.normal(size=n)); q = np.fft.rfftfreq(n, 1 / SR)
        for k, m in enumerate((.6, 1, 1.7)): o[:, c] += np.fft.irfft(F_ * np.exp(-((np.log(np.maximum(q, 1)) - np.log(f0 * m)) / .22) ** 2), n) * (.35 + .65 * (.5 + .5 * np.sin(TAU * ((ciclos + k) * u + k * .31 + .12 * c))) ** 2)
    return o / o.std() * fuerza


def gota(f=1500, fuerza=1., pan=.5):
    t = tiempo(.35); x = np.sin(TAU * np.cumsum(f * (1 + .5 * np.minimum(t / .05, 1))) / SR) * np.exp(-t / .035); return x[:, None] * [np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)] * fuerza


def trueno(d=3., fuerza=1.):
    t = tiempo(d); r = np.stack([filtro(az.normal(size=len(t)), 'low', 130) for _ in (0, 1)], -1); return r / r.std() * (np.minimum(t / .3, 1) * np.exp(-t / (d * .3)))[:, None] * fuerza
