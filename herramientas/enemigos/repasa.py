"""Vuelve a generar lo que no paso los controles: python repasa.py registro1 registro2 ..."""
import sys, re, collections
from crear import *
def par(i): b, _, v = i.rpartition('_'); return (b, v) if v in ('angel', 'evil') else (i, '')
if __name__ == '__main__':
    ult = {}
    for f in sys.argv[1:]:
        for l in open(f, encoding='utf8', errors='replace'):
            m = re.match(r'(\w+): \d+ KB, .* s, (bien|FALLA)', l)
            if m: ult[m[1]] = m[2]
    mal = [par(i) for i, r in ult.items() if r == 'FALLA']; print(len(ult), 'versiones,', len(mal), 'por repetir', flush=True)
    with Pool(6) as p: r = [f for x in p.imap_unordered(final, mal) for f in x]
    print('quedan con fallo:', r or 'ninguno'); sys.exit(bool(r))
