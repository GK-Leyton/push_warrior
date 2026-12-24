"""Contacto rapido: python ver.py salida.png enemigo ...  (espera, carga, golpe, dano, caida, angel, evil)"""
import sys
from crear import *
from PIL import ImageDraw
V = [('idle', 0, ''), ('attack', .28, ''), ('attack', .56, ''), ('damage', .09, ''), ('death', 1.12, ''), ('idle', .5, 'angel'), ('idle', .5, 'evil')]
def uno(n):
    try: z = {v: ajuste((n, v)) for v in ('', 'angel', 'evil')}; return n, z, [cuadro((n, a, t, 220, 1, v, z[v])) for a, t, v in V]
    except Exception as e: import traceback; return n, traceback.format_exc()[-600:], None
if __name__ == '__main__':
    L = sys.argv[2:]; W = 170
    with Pool(libres()) as p: R = p.map(uno, L, chunksize=1)
    h = Image.new('RGB', (W * 7 + 10 + W * 7, W * ((len(L) + 1) // 2)), (120, 175, 140)); d = ImageDraw.Draw(h)
    for i, (n, z, f) in enumerate(R):
        x0, y0 = i % 2 * (W * 7 + 10), i // 2 * W
        if f is None: print('ERROR', n, z); continue
        for j, (a, so) in enumerate(f): g = Image.fromarray(con_sombra(a, so), 'RGBA').resize((W, W), Image.LANCZOS); h.paste(g, (x0 + j * W, y0), g)
        d.text((x0 + 3, y0 + 2), f"{n} {z['']} {z['angel']} {z['evil']}", fill='black')
    h.save(sys.argv[1])
