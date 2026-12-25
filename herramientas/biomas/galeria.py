"""python galeria.py carpeta: pagina para ver los biomas en movimiento (copia los WebP al lado)."""
import os, shutil, sys
import todos
O = sys.argv[1]; TIT = {'c0a0c575-defa-46d9-aca2-3b2955d8d4c3': 'bosque encantado', 'elestrellado': 'el estrellado', 'pradera_esmeralda': 'pradera esmeralda', 'vanhellsing': 'van helsing'}
def tarjeta(n, t): shutil.copy(f'{todos.B}/salida/{n}.webp', O); return f'<figure><img loading="lazy" src="{n}.webp" alt="{t}"><figcaption>{t}</figcaption></figure>'
t = lambda n: TIT.get(n, n).capitalize()
h = '<h2>Mundos</h2><div class="g">' + ''.join(tarjeta(n, t(n)) for n in todos.SOLOS) + '</div><h2>Personajes: normal, angelical y malvado</h2><div class="g">' + ''.join(tarjeta(n + s, t(n) + e) for n in todos.CON_VERSIONES for s, e in (('', ''), ('_angel', ' angelical'), ('_evil', ' malvado'))) + '</div>'
open(f'{O}/index.html', 'w', encoding='utf8').write('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Biomas de Push Warrior</title><style>body{margin:0;padding:24px;background:#0d1016;color:#e9edf5;font:16px system-ui}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;max-width:1300px}figure{margin:0}img{width:100%;aspect-ratio:1;border-radius:12px;background:#1a1f2a}figcaption{padding:6px 2px;color:#aeb8ca}@media(max-width:600px){.g{gap:8px}figcaption{font-size:12px}}</style><h1>Biomas de Push Warrior</h1>' + h)
