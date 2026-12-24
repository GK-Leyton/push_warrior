"""Slime, nivel 1. Cuerpo de gelatina: lleva actuacion y volumen propios."""
import math
import numpy as np
from motor import *

ACTUAL = 'slime'
ANCHO, ALTO = 142., 238.
BASE = dict(ancho=1., onda=0., fase=0., tip=0., nucleo=1., burb=0., gotas=())

def dibuja(p, px, ss_):
    p = {**POSE, **BASE, **p}; L = Lienzo({**POSE, 'alfa': p['alfa'], 'destello': p['destello']}, px=px, ss_=ss_)
    h = ALTO * p['est'] * p['esc']; hw = min(ANCHO * p['ancho'] / math.sqrt(max(p['est'], .12)) * p['esc'], 206.); cx, base = p['cx'], SUELO - p['alto_y']
    G = p['gotas']; lx = hw * 1.15 + abs(p['lag']) + abs(p['tip']) + 24
    x0, x1 = min([cx - lx] + [g[0] - g[2] - 8 for g in G]), max([cx + lx] + [g[0] + g[2] + 8 for g in G]); y0 = min([base - h * 1.05 - 76 * p['esc']] + [g[1] - g[2] - 8 for g in G])
    w, X, Y = L.rejilla(x0, y0, x1, SUELO + 8)
    eje = lambda t: cx + p['lag'] * np.clip(t, 0, 1.3) ** 2
    T = (base - Y) / h; m = .30; u = np.abs(X - eje(T)) / (hw * (1 + p['onda'] * np.sin(T * 5.2 - p['fase'])))
    F = 1 - u ** 2.25 - np.where(T > m, ((T - m) / (1 - m)) ** 2, np.maximum((m - T) / m, 0) ** 3.2); prof = np.full_like(F, hw * .95)
    une = lambda F, prof, gx, gy, r, k: mezcla_campos(F, prof, 1 - ((X - gx) ** 2 + (Y - gy) ** 2) / (r * r), r, k)
    z = p['esc'] * c01((p['est'] - .30) / .45)
    if z > .05:   # copete que se queda atras al moverse
        tx, ty = float(eje(1.)), base - h
        for q, (al, r, k) in enumerate([(-10, 44, 1.1), (12, 27, 1.0), (31, 14, 1.0), (43, 6.5, .9)]):
            f = q / 3.; F, _ = une(F, prof, tx + (p['tip'] * f ** 1.3 + 9 * f * f) * z, ty - al * z, r * z, k)
        prof = np.where(T > .9, prof * (1 - .55 * ss(.92, 1.14, T)), prof)
    for gx, gy, r in G:
        if r > .8: F, prof = une(F, prof, gx, gy, r, .3)
    gy_, gx_ = np.gradient(F, L.h); A = c01(F / np.maximum(np.hypot(gx_, gy_), 1e-4) * 1.1 + .5)
    hy, hx = np.gradient(np.sqrt(np.clip(F, 0, None) + 1e-4) * prof, L.h); inv = 1 / np.sqrt(hx * hx + hy * hy + 1); nx, ny, nz = -hx * inv, -hy * inv, inv
    k = c01(.16 + .62 * c01(nx * -.42 + ny * -.66 + nz * .62)); sub = c01(nx * .45 + ny * .72 + .30) * (1 - nz * .35); fres = (1 - nz) ** 3
    C = f32((6, 74, 52)) * (1 - k)[..., None] + f32((36, 178, 92)) * k[..., None]; C += (f32((156, 250, 140)) - C) * (ss(.12, 1.05, sub) * .78)[..., None]
    C *= (1.10 - .22 * c01(T))[..., None]; C += (f32((190, 255, 214)) - C) * (fres * .55 * c01(.45 - ny * .3 + sub * .5))[..., None]
    c = Capa(X, Y, C.astype(np.float32), A, w, L.h); pos = lambda dx, t: (float(eje(np.float32(t))) + dx * hw, base - t * h)
    e = p['esc'] * min(1.12, max(.5, (hw / ANCHO / p['esc']) ** .5)); s = p['nucleo']
    x, y = pos(.16 + .03 * math.sin(p['burb'] * TAU), .25 + .018 * math.cos(p['burb'] * TAU)); d = np.hypot(X - x, Y - y)
    c.suma((255, 176, 60), np.exp(-(d / (50 * e)) ** 2) * .62 * s); v = c.zona(x, y, 40 * e); v.mezcla((255, 190, 74), v.disco(x, y, 17 * e) * (.25 + .75 * min(s, 1)))
    v.mezcla((255, 246, 196), np.exp(-((v.X - x + 5 * e) ** 2 + (v.Y - y + 5 * e) ** 2) / (8 * e) ** 2) * min(s, 1) * .95)
    for i, (bx, r) in enumerate([(-.52, 6.5), (-.20, 4.2), (.50, 5.2), (.62, 3.4), (-.66, 3.6), (.02, 3.2)]):
        f = (p['burb'] + i * .37) % 1.; x, y = pos(bx * (1 - .35 * f) + .02 * math.sin(TAU * (f * 2 + i)), .08 + .68 * f); a = math.sin(math.pi * f) * .75; r *= e
        v = c.zona(x, y, r + 5); v.mezcla((196, 255, 190), c01(1.6 - np.abs(np.hypot(v.X - x, v.Y - y) - r)) * a * .75); v.mezcla((240, 255, 236), v.disco(x - r * .35, y - r * .35, r * .34) * a)
    rz, rx, ry = 2 * nz * nz - 1, 2 * nz * nx, 2 * nz * ny
    c.mezcla((255, 255, 255), ss(.30, .37, -rx) * ss(.80, .72, -rx) * ss(.66, .73, -ry) * ss(.97, .92, -ry) * (T < .97) * .80)
    c.mezcla((255, 255, 255), c01(nx * -.36 + ny * -.55 + nz * .75) ** 70 * .55); c.mezcla((214, 255, 214), ss(.62, .8, nx * .55 + ny * .70) * ss(.10, .32, nz) * .40)
    if p['cara'] > .01:
        for lado in (-1, 1): c.ojo(*pos(lado * .335, .61), lado, p, e)
        c.boca(*pos(0, .425), p, e)
    L.pon(c); return L.imagen(), sombra(cx, hw, p['alto_y'], p['alfa'])

def pose_de(anim, t):
    if anim == 'idle':
        f = t / 2.0; a = math.sin(TAU * f)
        return dict(est=1 + .052 * a, onda=.020, fase=TAU * f, lag=11 * math.sin(TAU * f - .9), tip=17 * math.sin(TAU * f - 1.9),
                    ojo=1 - .93 * math.exp(-((f - .62) / .022) ** 2), mirax=.35 * a, burb=f, nucleo=1 + .18 * math.sin(2 * TAU * f))
    if anim == 'attack':
        k = c01(t / .1) * c01((1 - t) / .12); v = resorte(t, .60, 26, 3.2, 6)
        return dict(est=kf(t, (0, 1), (.24, .60), (.31, .62), (.42, 1.17), (.52, 1.08), (.60, .58), (.70, 1.13), (.80, .94), (.90, 1.02), (1., 1)),
                    alto_y=kf(t, (.31, 0), (.44, 40), (.50, 38), (.585, 0)), esc=kf(t, (.30, 1), (.47, 1.18), (.58, 1.24), (.82, 1)),
                    onda=.02 + abs(resorte(t, .58, .10, 2.5, 6)) * k, fase=t * 20 * k, lag=-9 * (1 - k) + v * k, tip=-16 * (1 - k) + k * kf(t, (0, 0), (.24, 10), (.40, -34), (.58, 30), (.72, -16), (.86, 6), (1, 0)),
                    enojo=kf(t, (.03, 0), (.18, 1), (.72, 1), (.92, 0)), boca=kf(t, (.10, 0), (.24, .12), (.40, 1.25), (.56, 1.35), (.72, .3), (.86, 0)),
                    bw=kf(t, (.24, 1), (.42, 1.75), (.58, 1.8), (.84, 1)), sonrisa=kf(t, (0, 1), (.2, -.5), (.4, .3), (.9, 1)), pup=kf(t, (0, 1), (.2, .8), (.75, .8), (.95, 1)),
                    nucleo=kf(t, (0, 1), (.25, 1.5), (.45, 2.1), (.8, 1)), burb=t, gotas=gotas(t, .585, 9, 520, 4, SUELO - 28))
    if anim == 'damage':
        k = c01(t / .05) * c01((.6 - t) / .12)
        return dict(est=1 + kf(t, (0, 0), (.07, -.26), (.17, .12), (.30, -.07), (.43, .03), (.6, 0)), cx=256 + kf(t, (0, 0), (.07, 30), (.2, 10), (.36, -5), (.6, 0)),
                    lag=-9 * (1 - k) + k * kf(t, (0, 0), (.07, 64), (.18, -40), (.30, 20), (.43, -8), (.6, 0)), tip=-16 * (1 - k) + k * kf(t, (0, 0), (.09, 54), (.21, -44), (.34, 22), (.47, -9), (.6, 0)),
                    onda=.02 + kf(t, (0, 0), (.08, .085), (.6, 0)), fase=t * 34 * k, apretado=1. if .02 < t < .36 else 0., ojo=kf(t, (.36, .2), (.46, 1)) if t >= .36 else 1.,
                    boca=kf(t, (0, 0), (.06, .55), (.3, .4), (.46, 0)), sonrisa=kf(t, (0, 1), (.05, -1), (.38, -.6), (.58, 1)), bw=kf(t, (0, 1), (.06, .8), (.5, 1)),
                    destello=kf(t, (0, .1), (.035, .62), (.13, 0)), nucleo=kf(t, (0, 1), (.06, 2.2), (.4, 1)), burb=t / .6, gotas=gotas(t, .03, 8, 430, 11, SUELO - 130, cx=270., r0=12, abre_y=110))
    k = c01(t / .05); der = dict(est=kf(t, (0, 1), (.10, .78), (.26, 1.12), (.44, 1.02), (.60, 1.10), (.78, .62), (1.0, .24), (1.25, .13), (1.7, .10)))
    return dict(**der, ancho=kf(t, (.6, 1), (1.25, .66), (1.7, .56)), cx=256 + (math.sin(t * 62) * 5 if .24 < t < .62 else 0),
                lag=-9 * (1 - k) + k * kf(t, (0, 0), (.1, 34), (.26, -22), (.45, 8), (.8, 0)), tip=-16 * (1 - k) + k * kf(t, (0, 0), (.1, 30), (.26, -26), (.5, 10), (.8, 0)),
                onda=.02 + kf(t, (.2, 0), (.6, .06), (.95, .05), (1.2, 0)), fase=t * 26, apretado=1. if .02 < t < .24 else 0., muerto=1. if t >= .24 else 0.,
                boca=kf(t, (0, 0), (.08, .5), (.24, .35), (.6, .5), (.8, 0)), sonrisa=-1. if t > .03 else 1., cara=1 - kf(t, (.72, 0), (.92, 1)), destello=kf(t, (0, .1), (.04, .6), (.15, 0)),
                nucleo=kf(t, (0, 1), (.2, 1.9), (.55, 2.3), (.82, .9), (1.15, 0)) * (1 - .2 * k + .2 * k * math.sin(t * 50)), burb=t * 1.1, alfa=1 - kf(t, (1.32, 0), (1.66, 1)),
                gotas=gotas(t, .66, 11, 470, 21, SUELO - 60, r0=15, abre_y=50) + gotas(t, .03, 5, 380, 8, SUELO - 110, r0=10, abre_y=110))
