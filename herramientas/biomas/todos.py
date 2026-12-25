"""python todos.py [procesos] [nombre ...]: genera en salida/ los biomas que falten, con prioridad baja."""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [B, os.path.join(B, 'escenas')]
CON_VERSIONES = 'pradera doom eduardo elestrellado golem masterchief reaper steve trex vanhellsing zombie'.split()[1:]
SOLOS = 'pradera pradera_esmeralda selva c0a0c575-defa-46d9-aca2-3b2955d8d4c3 pantano cueva desierto atardecer nieve oceano volcan espacio'.split()
NOMBRES = SOLOS + CON_VERSIONES + [f'{n}_{v}' for n in CON_VERSIONES for v in ('angel', 'evil')]


def uno(n):
    f = f'{B}/salida/{n}.webp'
    if os.path.exists(f): return
    t = time.time(); p = subprocess.run([sys.executable, 'crear.py', n, f'salida/{n}.tmp.webp'], cwd=B, capture_output=True, text=True, creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS, env={**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1'})
    if p.returncode == 0: os.replace(f'{B}/salida/{n}.tmp.webp', f)
    print(f'{n} {(time.time() - t) / 60:.1f} min', p.stdout.replace('\n', ' ') if p.returncode == 0 else 'FALLO ' + p.stderr[-500:], flush=True)


if __name__ == '__main__':
    os.makedirs(B + '/salida', exist_ok=True); a = sys.argv[1:]; k = int(a.pop(0)) if a and a[0].isdigit() else 5
    with ThreadPoolExecutor(k) as p: list(p.map(uno, a or NOMBRES))
    print('listos', sum(os.path.exists(f'{B}/salida/{n}.webp') for n in NOMBRES), 'de', len(NOMBRES))
