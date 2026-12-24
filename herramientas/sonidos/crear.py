"""python crear.py -> salida/*.ogg con el tema y los efectos, y la revision tecnica de cada uno."""
import os, subprocess, wave
import numpy as np
import cosmico, efectos
from sinte import SR

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salida')


def guarda(nombre, x):
    w = f'{D}/{nombre}.wav'; q = np.clip(x * 32767 + np.random.default_rng(0).uniform(-.5, .5, x.shape), -32768, 32767).astype(np.int16)
    with wave.open(w, 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(q.tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-c:a', 'libvorbis', '-q:a', '5', f'{D}/{nombre}.ogg'], check=True)
    F = (np.abs(np.fft.rfft(x.mean(1))) ** 2); fr = np.fft.rfftfreq(len(x), 1 / SR); b = [F[(fr >= a) & (fr < c)].sum() / F.sum() for a, c in ((0, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 22050))]
    print(f"{nombre:20s} {len(x) / SR:6.2f} s pico {np.abs(x).max():.2f} rms {x.std():.3f} bandas " + ' '.join(f'{v:.3f}' for v in b), os.path.getsize(f'{D}/{nombre}.ogg') // 1024, 'KB')


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); m = cosmico.capas()
    for n, x in zip(('base', 'intensidad', 'climax'), m):
        guarda('cosmico_' + n, x); paso = np.abs(np.diff(x, axis=0)).max(); corte = np.abs(x[0] - x[-1]).max(); print(f'   costura {corte:.4f}, mayor paso interno {paso:.4f}'); assert corte <= paso
    print('suma de capas: pico', np.abs(m[0] + .9 * m[1] + .9 * m[2]).max().round(2))
    for n, x in efectos.efectos().items(): guarda('fx_' + n, x)
