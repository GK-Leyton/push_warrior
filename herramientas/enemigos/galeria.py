"""Galeria de un vistazo: python galeria.py salida.html  (todos los enemigos en reposo, por capitulo)"""
import sys, re, io, base64, json
from crear import *
CAPS = (('Tierras Salvajes', 'salvajes'), ('Tierras del Mito', 'mitos'), ('El Bestiario', 'bestias'), ('Engranajes del Tiempo', 'engranes'), ('La Grieta', 'grieta'), ('Senderos de la Patria', 'patria'), ('Bogotá', 'ciudad'), ('El Final', 'finales'))
def uno(a):
    n, m = a, carga(a); im, so = cuadro((n, 'idle', 0, 380, 1, '', (.62, 40.))); im = Image.fromarray(im, 'RGBA'); b = im.getbbox(); im = im.crop(b); s = io.BytesIO(); im.save(s, 'WEBP', quality=84); return m.NOMBRE, base64.b64encode(s.getvalue()).decode()
if __name__ == '__main__':
    H = []; L = []
    for t, f in CAPS:
        ids = re.findall(r"^(?:alta|fiera4)\('(\w+)'", (AQUI / 'enemigos' / f'{f}.py').read_text(encoding='utf8'), re.M); ids += [f'persistencia_fase{i}' for i in range(1, 8)] * (f == 'finales'); L.append((t, ids))
    with Pool(3) as p: R = iter(p.map(uno, [i for _, ids in L for i in ids], chunksize=2))
    for t, ids in L: H.append(f'<h2>{t} <span>{len(ids)}</span></h2><div class="g">' + ''.join(f'<figure><img alt="{n}" src="data:image/webp;base64,{d}"><figcaption>{n}</figcaption></figure>' for n, d in (next(R) for _ in ids)) + '</div>')
    open(sys.argv[1], 'w', encoding='utf8').write('<!doctype html><html lang="es"><meta charset="utf8"><meta name="viewport" content="width=device-width"><title>Enemigos de Push Warrior</title><style>body{margin:0;padding:24px;background:#6fa587;font:15px system-ui;color:#10231a}h1{margin:0 0 4px}h2{margin:32px 0 12px}h2 span{font-weight:400;opacity:.7;font-size:15px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}figure{margin:0;background:#7ab493;border-radius:8px;padding:12px;display:flex;flex-direction:column;justify-content:flex-end;height:230px}img{max-width:100%;max-height:195px;object-fit:contain;margin:0 auto;display:block}figcaption{text-align:center;margin-top:8px;font-weight:600}</style><h1>Enemigos de Push Warrior</h1><p>Versión normal, en reposo.</p>' + ''.join(H)); print(sum(len(i) for _, i in L), 'enemigos')
