"""Crea las animaciones de un enemigo.

  python crear.py goblin --borrador   hoja de cuadros clave, en segundos
  python crear.py goblin              version final, controles de calidad y comparacion
"""
import argparse, base64, hashlib, importlib, io, json, pathlib, sys, time, urllib.request
from multiprocessing import Pool
AQUI = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI), str(AQUI / 'enemigos')]
import numpy as np
from PIL import Image, ImageSequence
from motor import N, FPS, SUELO, DURACION, COLOR_SOMBRA, con_sombra

ACCIONES = ('idle', 'attack', 'damage', 'death'); PESO_MAX = 1200   # KB, las cuatro juntas
REPO = 'https://raw.githubusercontent.com/GK-Leyton/push_warrior_assets/main/monstruos/'
WEBP = dict(quality=60, alpha_quality=40, method=6)
TIEMPOS = dict(idle=(0, .5, 1.24, 1.6), attack=(.12, .28, .46, .52, .58, .72), damage=(.07, .18, .30, .46), death=(.10, .40, .80, .92, 1.10, 1.45))

def cuadro(a):
    nombre, anim, t, px, ss = a; m = importlib.import_module(nombre); return m.dibuja(m.pose_de(anim, t), px, ss)
def pega(lienzo, img, so, x, y):
    f = Image.fromarray(con_sombra(img, so), 'RGBA'); lienzo.paste(f, (x, y), f)
def borrador(pool, nombre, sal):
    L = [(a, t) for a in ACCIONES for t in TIEMPOS[a]]; r = pool.map(cuadro, [(nombre, a, t, 320, 1) for a, t in L]); h = Image.new('RGB', (1920, 1280), (120, 175, 140)); y = -1; x = 0
    x = y = 0; filas = []
    for i, (img, so) in enumerate(r): pega(h, img, so, i % 6 * 320, i // 6 * 320)
    h.save(sal / 'borrador.png'); print('hoja:', sal / 'borrador.png')

def guarda(fr, ruta, bucle=0, **k):
    ms = [round((i + 1) * 1000 / FPS) - round(i * 1000 / FPS) for i in range(len(fr))]; im = [Image.fromarray(f, 'RGBA') for f in fr]
    im[0].save(ruta, 'WEBP', save_all=True, append_images=im[1:], duration=ms, loop=bucle, minimize_size=False, **{**WEBP, **k})
def dif(a, b):
    p = lambda f: f[..., :3] * (f[..., 3:] / 255.); return float(np.abs(p(a.astype(float)) - p(b.astype(float))).mean())
def controles(F, pesos):
    """Lo que todo enemigo debe cumplir. Devuelve la lista de fallos."""
    m = []; paso = max(dif(a, b) for a, b in zip(F['idle'], F['idle'][1:]))
    if dif(F['idle'][-1], F['idle'][0]) > paso * 1.5 + .05: m.append('idle da un salto al repetirse')
    for a in ('attack', 'damage'):
        if dif(F[a][-1], F['idle'][0]) > paso * 2 + .4: m.append(f'{a} no termina en la postura de idle ({dif(F[a][-1], F["idle"][0]):.2f})')
    if F['death'][-1][..., 3].max() > 8: m.append('death no termina desvanecido')
    for a, fr in F.items():
        for i, f in enumerate(fr):
            al = f[..., 3]
            if max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max()) > 24: m.append(f'{a} se sale del lienzo en {i / FPS:.2f} s'); break
    a = F['idle'][0][..., 3] > 128; y, x = np.where(a); alto = (y.max() - y.min()) / N
    if not .40 <= alto <= .80: m.append(f'altura en reposo {alto:.0%}, debe estar entre 40% y 80%')
    if sum(pesos.values()) > PESO_MAX * 1024: m.append(f'pesa {sum(pesos.values()) // 1024} KB, el tope es {PESO_MAX}')
    return m

def actuales(m, sal):
    d = sal.parent / 'actual'; d.mkdir(exist_ok=True); o = {}
    for a in ACCIONES:
        f = d / f'{a}.gif'
        try:
            if not f.exists(): f.write_bytes(urllib.request.urlopen(f'{REPO}{m.ACTUAL}/animaciones/{a}.gif', timeout=20).read())
            o[a] = (f.read_bytes(), sum(q.info.get('duration', 0) for q in ImageSequence.Iterator(Image.open(f))))
        except Exception as e: f.unlink(missing_ok=True); print('sin GIF actual de', a, e)
    return o
def pagina(nombre, sal, vista, act, pesos):
    u = lambda b, t: f'data:image/{t};base64,' + base64.b64encode(b).decode()
    A = {a: dict(v=u(act[a][0], 'gif') if a in act else '', dv=act[a][1] if a in act else 0, n=u(vista[a], 'webp'), dn=round(DURACION[a] * 1000)) for a in ACCIONES}
    h = (AQUI / 'comparacion.html').read_text(encoding='utf8').replace('__NOMBRE__', nombre.replace('_', ' ').capitalize()).replace('__PESO__', str(sum(pesos.values()) // 1024)).replace('__A__', json.dumps(A))
    (sal.parent / 'comparacion.html').write_text(h, encoding='utf8')

def main():
    q = argparse.ArgumentParser(); q.add_argument('enemigo'); q.add_argument('--borrador', action='store_true'); q.add_argument('--procesos', type=int, default=4); o = q.parse_args()
    t0 = time.time(); m = importlib.import_module(o.enemigo); sal = AQUI / 'salida' / o.enemigo / 'repo' / 'animaciones'; sal.mkdir(parents=True, exist_ok=True); raiz = sal.parent.parent
    with Pool(o.procesos) as pool:
        if o.borrador: borrador(pool, o.enemigo, raiz); print(f'{time.time() - t0:.0f} s'); return
        F, S, vista, pesos = {}, {}, {}, {}
        for a in ACCIONES:
            r = pool.map(cuadro, [(o.enemigo, a, i / FPS, N, 2) for i in range(round(DURACION[a] * FPS))], chunksize=2); F[a] = [x[0] for x in r]; S[a] = [x[1] for x in r]
            guarda(F[a], sal / f'{a}.webp', alpha_quality=75 if a in ('death', *getattr(m, 'ALFA_FINA', ())) else 40); pesos[a] = (sal / f'{a}.webp').stat().st_size; print(f'{a}: {len(r)} cuadros, {pesos[a] // 1024} KB, {time.time() - t0:.0f} s', flush=True)
            b = io.BytesIO(); guarda([con_sombra(f, s) for f, s in zip(F[a], S[a])], b, quality=75, alpha_quality=80, method=4); vista[a] = b.getvalue()
    rev = hashlib.sha256(b''.join((sal / f'{a}.webp').read_bytes() for a in ACCIONES)).hexdigest()[:10]
    ficha = dict(version=1, revision=rev, fps=FPS, suelo=SUELO / N, color_sombra='%02x%02x%02x' % COLOR_SOMBRA, animaciones={a: dict(cuadros=len(F[a]), bucle=a == 'idle', sombra=S[a]) for a in ACCIONES})
    (sal / 'ficha.json').write_text(json.dumps(ficha, separators=(',', ':')), encoding='utf8')
    Image.fromarray(con_sombra(F['idle'][0], S['idle'][0]), 'RGBA').save(sal.parent / 'portada.png', optimize=True)
    h = Image.new('RGB', (2048, 1024), (120, 175, 140))
    for y, a in enumerate(ACCIONES):
        for x in range(8):
            i = x * len(F[a]) // 8; f = Image.fromarray(con_sombra(F[a][i], S[a][i]), 'RGBA').resize((256, 256), Image.LANCZOS); h.paste(f, (x * 256, y * 256), f)
    h.save(raiz / 'hoja.png'); pagina(o.enemigo, sal.parent, vista, actuales(m, sal.parent), pesos)
    fallos = controles(F, pesos); print(f'total {sum(pesos.values()) // 1024} KB en {time.time() - t0:.0f} s'); [print('FALLA:', f) for f in fallos]
    if fallos: sys.exit(1)
    print('controles: todo bien')
if __name__ == '__main__': main()
