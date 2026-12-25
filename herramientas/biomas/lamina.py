"""python lamina.py salida.png [--lado 360] nombre ... : vista rapida de varias escenas."""
import os, sys, traceback
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'escenas'))
import numpy as np
from PIL import Image, ImageDraw


def una(a):
    n, L = a
    try:
        import time, mundos; t = time.time(); e = mundos.crea(n, L, 1); t1 = time.time() - t; im = e.cuadro(.3); d = np.abs(e.cuadro(0) - e.cuadro(1.)).max(); return n, Image.fromarray((im * 255).astype(np.uint8)), f'{t1:.0f}s bucle {d:.4f}'
    except Exception: return n, None, traceback.format_exc()[-700:]


if __name__ == '__main__':
    sal, *N = sys.argv[1:]; L = 360
    if N[0] == '--lado': L = int(N[1]); N = N[2:]
    with ProcessPoolExecutor(6, max_tasks_per_child=1) as p: R = list(p.map(una, [(n, L) for n in N]))
    c = min(4, len(R)); im = Image.new('RGB', (c * L, -(-len(R) // c) * L)); d = ImageDraw.Draw(im)
    for i, (n, q, t) in enumerate(R):
        print(n, t)
        if q: im.paste(q, (i % c * L, i // c * L)); d.text((i % c * L + 5, i // c * L + 4), n[:20], fill='white')
    im.save(sal)
