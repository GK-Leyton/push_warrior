"""python prueba.py bioma.webp enemigo salida.html: el bioma con el enemigo encima, con las medidas del combate."""
import base64, json, os, sys
B = os.path.dirname(os.path.abspath(__file__)); u = lambda p, t='image/webp': f'data:{t};base64,' + base64.b64encode(open(p, 'rb').read()).decode()
if __name__ == '__main__':
    bio, en, sal = sys.argv[1:4]; viejo = sys.argv[4] if len(sys.argv) > 4 else ''; c = f'{B}/../enemigos/salida/{en}/repo/animaciones/'; f = json.load(open(c + 'ficha.json', encoding='utf8'))
    x, rx, ry, a = f['animaciones']['idle']['sombra'][0]; nombre = sys.argv[5] if len(sys.argv) > 5 else en
    tel = lambda t, src: f'''<figure><div class=t><img class=b src="{src}"><i></i><div class=e><s></s><img src="{u(c + 'idle.webp')}"></div><p>{nombre}</p><div class=v><b></b></div></div><figcaption>{t}</figcaption></figure>'''
    open(sal, 'w', encoding='utf8').write(f'''<!doctype html><html lang=es><meta charset=utf8><meta name=viewport content="width=device-width"><title>Bioma de muestra</title><style>
body{{margin:0;background:#120e1c;color:#eee;font:16px system-ui;text-align:center;padding:20px}}h1{{font-size:22px}}main{{display:flex;flex-wrap:wrap;gap:24px;justify-content:center}}figure{{margin:0}}figcaption{{padding:10px;color:#b9b0cc}}
.t{{position:relative;width:min(392px,92vw);aspect-ratio:392/387;overflow:hidden;border-radius:14px}}.b{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}.t>i{{position:absolute;inset:0;background:linear-gradient(#0008,#0000)}}
.e{{position:absolute;left:22%;top:21.5%;width:56%;aspect-ratio:1}}.e img{{position:absolute;inset:0;width:100%}}.e s{{position:absolute;left:{(x - rx) * 100}%;top:{(f['suelo'] - ry) * 100}%;width:{rx * 200}%;height:{ry * 200}%;border-radius:50%;background:radial-gradient(#000a,#0000 70%)}}
.t p{{position:absolute;bottom:9%;width:100%;margin:0;font-weight:600;font-size:14px}}.v{{position:absolute;left:5%;right:5%;bottom:4%;height:12px;border-radius:8px;background:#0008}}.v b{{display:block;width:72%;height:100%;border-radius:8px;background:#e5544b}}.solo{{width:min(720px,94vw);border-radius:14px}}</style>
<h1>{nombre}: su bioma</h1><main>{tel('Antes', u(viejo, 'image/gif')) if viejo else ''}{tel('Nuevo', u(bio))}</main><h1>El escenario solo</h1><img class=solo src="{u(bio)}"></html>''')
