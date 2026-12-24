"""Crea las animaciones de un enemigo.

  python crear.py goblin --borrador               hoja de cuadros clave, en segundos
  python crear.py goblin                          normal, angel y evil, con controles y pagina
  python crear.py goblin trex --titulo "Tanda 1"   varios en una sola pagina
"""
import argparse, base64, hashlib, importlib, io, json, pathlib, sys, time, urllib.request
from multiprocessing import Pool
AQUI = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI), str(AQUI / 'enemigos')]
import numpy as np
from PIL import Image
import motor
from motor import N, FPS, SUELO, DURACION, COLOR_SOMBRA, con_sombra

ACCIONES = ('idle', 'attack', 'damage', 'death'); PESO_MAX = 1400   # KB, las cuatro juntas
REPO = 'https://raw.githubusercontent.com/GK-Leyton/push_warrior_assets/main/monstruos/'
WEBP = dict(quality=60, alpha_quality=40, method=6)
TIEMPOS = dict(idle=(0, .5, 1.24, 1.6), attack=(.12, .28, .46, .52, .58, .72), damage=(.07, .18, .30), death=(.10, .40, .80, .92, 1.10, 1.45))

NUEVOS = ('fieras', 'pradera', 'salvajes', 'mitos', 'bestias', 'engranes', 'grieta', 'patria', 'ciudad', 'finales')   # el ultimo que define un enemigo manda
LISTOS = []   # los modulos se leen una sola vez por proceso
def carga(nombre):
    """Un enemigo es un archivo de enemigos/ o una entrada de los catalogos (cat_*.py)."""
    if (AQUI / 'enemigos' / f'{nombre}.py').exists(): return importlib.import_module(nombre)
    import cuerpos
    if not LISTOS:
        for f in [f.stem for f in sorted((AQUI / 'enemigos').glob('cat_*.py'))] + [f for f in NUEVOS if (AQUI / 'enemigos' / f'{f}.py').exists()]: importlib.import_module(f)
        LISTOS.append(1)
    return cuerpos.CATALOGO[nombre]

def cuadro(a):
    nombre, anim, t, px, ss, var, *aj = a; m = carga(nombre); motor.AJUSTE, sube = aj[0] if aj else (1., 0.); motor.VARIANTE, motor.PALETA, motor.MOMENTO = var, getattr(m, 'PALETAS', {}).get(var), (anim, t); return m.dibuja({**m.pose_de(anim, t), 'sube': sube}, px, ss)
def ajuste(a):
    """Zoom con el que el enemigo cabe entero en todas sus animaciones."""
    nombre, var = a; z = .60; q = 9.; P = 96; base = motor.ZOOM[var] * z
    y = np.flatnonzero((cuadro((nombre, 'death', 1.2, P, 1, var, (z, 0.)))[0][..., 3] > 60).any(1)); sube = float(np.clip((y[-1] + 1 - (SUELO + 6 * base) * P / N) * N / P / base, 0, 64)) if len(y) else 0.
    for anim in ACCIONES:
        for i in range(0, round(DURACION[anim] * FPS), dict(idle=10, attack=1, damage=1, death=1)[anim]):
            al = cuadro((nombre, anim, i / FPS, P, 1, var, (z, sube)))[0][..., 3] > (14 if anim == 'death' else 22); y, x = np.where(al)
            if len(x):
                base = motor.ZOOM[var] * z; m = 256 - 14
                q = min(q, *(lado / max(d * N / P / base, 1) for lado, d in ((m, P / 2 - x.min()), (m, x.max() + 1 - P / 2), (SUELO - 14, SUELO * P / N - y.min()), (N - 5 - SUELO, y.max() + 1 - SUELO * P / N))))
    return round(float(min(1., max(.58, q * getattr(carga(nombre), 'HOLGURA', 1.) / motor.ZOOM[var]))), 3), round(sube, 1)
def pega(lienzo, img, so, x, y):
    f = Image.fromarray(con_sombra(img, so), 'RGBA'); lienzo.paste(f, (x, y), f)
def borrador(pool, nombre):
    """Hoja con los cuadros clave del normal y dos cuadros de cada variante."""
    z = dict(zip(('', 'angel', 'evil'), pool.map(ajuste, [(nombre, v) for v in ('', 'angel', 'evil')])))
    L = [(a, t, '') for a in ACCIONES for t in TIEMPOS[a]] + [(a, t, v) for v in ('angel', 'evil') for a, t in (('idle', 0), ('attack', .52), ('death', 1.1))]
    r = pool.map(cuadro, [(nombre, a, t, 256, 1, v, z[v]) for a, t, v in L], chunksize=1); h = Image.new('RGB', (2048, 1024), (120, 175, 140))
    for i, (img, so) in enumerate(r): pega(h, img, so, i % 8 * 256, i // 8 * 256)
    (AQUI / 'salida').mkdir(exist_ok=True); h.save(AQUI / 'salida' / f'borrador_{nombre}.png'); print('borrador', nombre, flush=True)

def guarda(fr, ruta, bucle=0, **k):
    ms = [round((i + 1) * 1000 / FPS) - round(i * 1000 / FPS) for i in range(len(fr))]; im = [Image.fromarray(f, 'RGBA') for f in fr]
    im[0].save(ruta, 'WEBP', save_all=True, append_images=im[1:], duration=ms, loop=bucle, minimize_size=False, **{**WEBP, **k})
def dif(a, b):
    p = lambda f: f[..., :3] * (f[..., 3:] / 255.); return float(np.abs(p(a.astype(float)) - p(b.astype(float))).mean())
def controles(F, pesos, tope=PESO_MAX):
    """Lo que todo enemigo debe cumplir. Devuelve la lista de fallos."""
    m = []; paso = max(dif(a, b) for a, b in zip(F['idle'], F['idle'][1:]))
    if dif(F['idle'][-1], F['idle'][0]) > paso * 1.5 + .05: m.append('idle da un salto al repetirse')
    for a in ('attack', 'damage'):
        if dif(F[a][-1], F['idle'][0]) > paso * 2.5 + .4: m.append(f'{a} no termina en la postura de idle ({dif(F[a][-1], F["idle"][0]):.2f})')
    if F['death'][-1][..., 3].max() > 8: m.append('death no termina desvanecido')
    for a, fr in F.items():
        for i, f in enumerate(fr):
            al = f[..., 3]
            if max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max()) > 24: m.append(f'{a} se sale del lienzo en {i / FPS:.2f} s'); break
    a = F['idle'][0][..., 3] > 128; y, x = np.where(a); alto = (y.max() - y.min()) / N
    if not .33 <= alto <= .82: m.append(f'altura en reposo {alto:.0%}, debe estar entre 33% y 82%')
    if sum(pesos.values()) > tope * 1024: m.append(f'pesa {sum(pesos.values()) // 1024} KB, el tope es {tope}')
    return m

def final(a):
    """Genera una version completa (normal, angel o evil) y devuelve sus fallos."""
    nombre, var = a; t0 = time.time(); z = ajuste(a); m = carga(nombre); motor.VARIANTE = var; idd = nombre + (f'_{var}' if var else ''); raiz = AQUI / 'salida' / idd; sal = raiz / 'repo' / 'animaciones'; sal.mkdir(parents=True, exist_ok=True)
    F, S, pesos = {}, {}, {}; tope = getattr(m, 'PESO', PESO_MAX)   # los jefes traen un tope mayor
    fina = ('death', *getattr(m, 'ALFA_FINA', ()))
    for a in ACCIONES:
        r = [cuadro((nombre, a, i / FPS, N, 1, var, z)) for i in range(round(DURACION[a] * FPS))]; F[a] = [x[0] for x in r]; S[a] = [x[1] for x in r]
        v = [np.asarray(Image.fromarray(con_sombra(f, s), 'RGBA').resize((256, 256), Image.LANCZOS)) for f, s in zip(F[a], S[a])]; guarda(v, raiz / f'vista_{a}.webp', quality=62, alpha_quality=60, method=4)
    for q, al in ((60, 40), (54, 30), (46, 22), (38, 16), (32, 12)):   # baja la calidad solo si no cabe en el tope
        for a in ACCIONES: guarda(F[a], sal / f'{a}.webp', quality=q, alpha_quality=max(al, 75 if a in fina and q > 54 else 50 if a in fina else 0)); pesos[a] = (sal / f'{a}.webp').stat().st_size
        if sum(pesos.values()) <= tope * 1024: break
    rev = hashlib.sha256(b''.join((sal / f'{a}.webp').read_bytes() for a in ACCIONES)).hexdigest()[:10]
    ficha = dict(version=1, revision=rev, fps=FPS, suelo=SUELO / N, color_sombra='%02x%02x%02x' % COLOR_SOMBRA, animaciones={a: dict(cuadros=len(F[a]), bucle=a == 'idle', sombra=S[a]) for a in ACCIONES})
    (sal / 'ficha.json').write_text(json.dumps(ficha, separators=(',', ':')), encoding='utf8')
    Image.fromarray(con_sombra(F['idle'][0], S['idle'][0]), 'RGBA').save(sal.parent / 'portada.png', optimize=True)
    fallos = controles(F, pesos, tope); print(f'{idd}: {sum(pesos.values()) // 1024} KB, zoom {z}, {time.time() - t0:.0f} s,', 'bien' if not fallos else 'FALLA: ' + '; '.join(fallos), flush=True); return [f'{idd}: {f}' for f in fallos]

def pagina(nombres, variantes, titulo, ruta):
    """Una sola pagina con toda la tanda, lista para aprobar."""
    u = lambda f: 'data:image/webp;base64,' + base64.b64encode(f.read_bytes()).decode(); D = []
    for n in nombres:
        m = carga(n)
        try: act = 'data:image/gif;base64,' + base64.b64encode(actual(m.ACTUAL)).decode()
        except Exception as e: act = ''; print('sin GIF actual de', n, e)
        D.append(dict(nombre=getattr(m, 'NOMBRE', n.capitalize()), actual=act, versiones=[{a: u(AQUI / 'salida' / (n + (f'_{v}' if v else '')) / f'vista_{a}.webp') for a in ACCIONES} for v in variantes if (AQUI / 'salida' / (n + (f'_{v}' if v else ''))).exists()]))
    h = (AQUI / 'comparacion.html').read_text(encoding='utf8').replace('__TITULO__', titulo).replace('__D__', json.dumps(D, ensure_ascii=False)).replace('__T__', json.dumps({a: round(DURACION[a] * 1000) for a in ACCIONES}))
    ruta.write_text(h, encoding='utf8'); print('pagina', ruta, ruta.stat().st_size // 1024, 'KB')
def actual(carpeta):
    f = AQUI / 'salida' / 'actuales' / f'{carpeta}.gif'; f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists(): f.write_bytes(urllib.request.urlopen(f'{REPO}{carpeta}/animaciones/idle.gif', timeout=20).read())
    return f.read_bytes()

def libres(mb_proceso=480):
    """Cuantos procesos caben sin ahogar el equipo: deja dos nucleos y 1,4 GB libres."""
    import os, subprocess
    try: mb = int(subprocess.run(['powershell', '-NoProfile', '-Command', '(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory'], capture_output=True, text=True, timeout=30).stdout) // 1024
    except Exception: mb = 6000
    return max(1, min((os.cpu_count() or 4) - 2, (mb - 1400) // mb_proceso))

def main():
    q = argparse.ArgumentParser(); q.add_argument('enemigos', nargs='+'); q.add_argument('--borrador', action='store_true'); q.add_argument('--procesos', type=int, default=0)
    q.add_argument('--versiones', default='normal,angel,evil'); q.add_argument('--titulo', default=''); q.add_argument('--solo-pagina', action='store_true'); o = q.parse_args()
    vs = ['' if v == 'normal' else v for v in o.versiones.split(',')]; mal = []
    if not o.solo_pagina:
        with Pool(o.procesos or libres()) as pool:
            if o.borrador: [borrador(pool, e) for e in o.enemigos]
            else: mal = [f for r in pool.imap_unordered(final, [(e, v) for e in o.enemigos for v in vs if not (v and getattr(carga(e), 'SIN_VARIANTES', False))]) for f in r]
    if not o.borrador: pagina(o.enemigos, vs, o.titulo or ', '.join(o.enemigos), AQUI / 'salida' / f'{o.titulo or o.enemigos[0]}.html'.lower().replace(' ', '_'))
    if mal: sys.exit(1)
if __name__ == '__main__': main()
