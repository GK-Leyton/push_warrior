"""Ataque en 8 cuadros: python tira2.py salida.png enemigo ..."""
import sys
from crear import *
T = 250; Q = (.2, .367, .433, .5, .567, .6, .667, .767)
def med(n): return ajuste((n, ''))
def uno(a): n, t, z = a; return cuadro((n, 'attack', t, T, 1, '', z))
if __name__ == '__main__':
    ids = sys.argv[2:]
    with Pool(5) as p: Z = p.map(med, ids, chunksize=1); print(dict(zip(ids, Z))); R = p.map(uno, [(n, t, z) for n, z in zip(ids, Z) for t in Q], chunksize=1)
    h = Image.new('RGB', (T * len(Q), T * len(ids)), (120, 175, 140))
    for i, (im, so) in enumerate(R): g = Image.fromarray(con_sombra(im, so), 'RGBA'); h.paste(g, (i % 8 * T, i // 8 * T), g)
    h.save(sys.argv[1])
