"""python crear.py escena salida.webp [--lado 720] [--fps 24] [--seg 6] [--calidad 72] | --foto u salida.png"""
import argparse, importlib, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'escenas'))

if __name__ == '__main__':
    q = argparse.ArgumentParser(); q.add_argument('escena'); q.add_argument('salida'); q.add_argument('--lado', type=int, default=720); q.add_argument('--fps', type=int, default=24); q.add_argument('--seg', type=float, default=6); q.add_argument('--calidad', type=int, default=72); q.add_argument('--foto', type=float); q.add_argument('--muestras', type=int, default=2); o = q.parse_args()
    e = importlib.import_module(o.escena).Escena(o.lado, o.muestras); f = lambda u: Image.fromarray((e.cuadro(u) * 255 + .5).astype(np.uint8))
    if o.foto is not None: f(o.foto).save(o.salida); sys.exit()
    n = round(o.fps * o.seg); c = [f(i / n) for i in range(n)]
    # El corte del bucle no puede notarse mas que el paso normal entre cuadros.
    a = [np.asarray(x, float) for x in c]; paso = [abs(a[i + 1] - a[i]).mean() for i in range(n - 1)]; corte = abs(a[0] - a[-1]).mean(); print(f'paso medio {np.mean(paso):.2f}, maximo {max(paso):.2f}, corte {corte:.2f}'); assert corte <= max(paso) * 1.05, 'se nota el corte'
    t = [round((i + 1) * 1000 / o.fps) - round(i * 1000 / o.fps) for i in range(n)]
    c[0].save(o.salida, save_all=True, append_images=c[1:], duration=t, loop=0, quality=o.calidad, method=4); print(n, 'cuadros', os.path.getsize(o.salida) // 1024, 'KB')
