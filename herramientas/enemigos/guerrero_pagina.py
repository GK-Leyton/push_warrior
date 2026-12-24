"""python guerrero_pagina.py carpeta_piezas salida.html"""
import sys, json, base64
from pathlib import Path
d = Path(sys.argv[1]); J = json.loads((d / 'piezas.json').read_text()); I = {n: base64.b64encode((d / (n.replace('/', '_') + '.webp')).read_bytes()).decode() for n in J['piezas']}
Path(sys.argv[2]).write_text((Path(__file__).parent / 'guerrero_muestra.html').read_text(encoding='utf8').replace('__D__', json.dumps(J)).replace('__I__', json.dumps(I)), encoding='utf8')
