"""Recibir dano y morir de muchos enemigos: python mov.py salida.png enemigo ...  (6 cuadros por enemigo, 2 por fila)"""
import sys
from crear import *
T, C = 170, 12
M_ = (('attack', .3), ('attack', .5), ('damage', .13), ('death', .35), ('death', .8), ('death', 1.3))
def uno(a): n, an, t = a; return cuadro((n, an, t, T, 1, '', (.62, 40.)))
if __name__ == '__main__':
    L = [(n, a, t) for n in sys.argv[2:] for a, t in M_]
    with Pool(libres(230)) as p: R = p.map(uno, L, chunksize=1)
    h = Image.new('RGB', (T * C, T * -(-len(L) // C)), (120, 175, 140))
    for i, (im, so) in enumerate(R): g = Image.fromarray(con_sombra(im, so), 'RGBA'); h.paste(g, (i % C * T, i // C * T), g)
    h.save(sys.argv[1])
