"""Vista de cerca: python grande.py salida.png enemigo ...  (reposo, carga y golpe a buen tamano)"""
import sys
from crear import *
T, C, G = 420, 4, .66
def uno(a): n, an, t, z = a; return cuadro((n, an, t, T, 1, '', z))
def medida(n): return ajuste((n, ''))
if __name__ == '__main__':
    ids = sys.argv[2:]
    with Pool(libres(230)) as p:
        Z = p.map(medida, ids, chunksize=1); print(dict(zip(ids, Z))); L = [(n, a, t, z) for n, z in zip(ids, Z) for a, t in (('idle', 0), ('attack', G))]; R = p.map(uno, L, chunksize=1)
    h = Image.new('RGB', (T * C, T * -(-len(L) // C)), (120, 175, 140))
    for i, (im, so) in enumerate(R): g = Image.fromarray(con_sombra(im, so), 'RGBA'); h.paste(g, (i % C * T, i // C * T), g)
    h.save(sys.argv[1])
