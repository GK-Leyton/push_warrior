"""Un ataque cuadro a cuadro: python tira.py salida.png enemigo[:anim] ..."""
import sys
from crear import *
def uno(a): n, an, t, z = a; return cuadro((n, an, t, 210, 1, '', z))
if __name__ == '__main__':
    q = [(x.split(':') + ['attack'])[:2] for x in sys.argv[2:]]
    with Pool(libres()) as p:
        Z = p.map(ajuste, [(n, '') for n, _ in q]); L = [(n, a, DURACION[a] * i / 10 + .02, z) for (n, a), z in zip(q, Z) for i in range(10)]; R = p.map(uno, L)
    h = Image.new('RGB', (2100, 210 * len(q)), (120, 175, 140))
    for i, (im, so) in enumerate(R): g = Image.fromarray(con_sombra(im, so), 'RGBA'); h.paste(g, (i % 10 * 210, i // 10 * 210), g)
    h.save(sys.argv[1])
