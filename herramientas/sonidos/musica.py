"""python musica.py [familia ...] -> salida/<familia>_<capa>.wav listos para el repo.

Van en MP3 con ese nombre: asi pesan la decima parte sin cambiar las direcciones guardadas en Firestore,
y su cabecera dice cuantas muestras sobran, con lo que el bucle sigue siendo exacto."""
import os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salida'); CAPAS = ('base', 'intensidad', 'climax')


def una(f):
    import cosmico, temas
    from sinte import SR
    m = cosmico.capas() if f == 'cosmico' else temas.capas(f); r = []
    for c, x in zip(CAPAS, m):
        paso = np.abs(np.diff(x, axis=0)).max(); corte = np.abs(x[0] - x[-1]).max(); assert corte <= paso, (f, c, 'se nota el corte')
        q = np.clip(x * 32767, -32768, 32767).astype(np.int16); s = f'{D}/{f}_{c}.wav'
        p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', '-f', 'mp3', s], input=q.tobytes(), check=True)
        v = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', s, '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).reshape(-1, 2) / 32768
        assert len(v) == len(x), (f, c, len(v), len(x)); err = np.sqrt(((v - x) ** 2).mean()) / x.std(); r.append(f'{c} pico {np.abs(x).max():.2f} rms {x.std():.3f} corte {np.abs(v[0] - v[-1]).max():.3f}/{paso:.3f} error {err:.2f} {os.path.getsize(s) // 1024}KB')
    t = np.abs(m[0] + .9 * m[1] + .9 * m[2]).max(); F = np.abs(np.fft.rfft(sum(m).mean(1))) ** 2; q = np.fft.rfftfreq(len(m[0]), 1 / SR); b = [F[(q >= a) & (q < z)].sum() / F.sum() for a, z in ((0, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 22050))]
    return f'{f}: {len(m[0]) / SR:.2f} s, suma {t:.2f}, bandas ' + ' '.join(f'{x:.2f}' for x in b) + '\n   ' + '\n   '.join(r)


if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); import temas; L = sys.argv[1:] or ['cosmico', *temas.TEMAS]
    with Pool(min(len(L), 6)) as p:
        for x in p.imap(una, L): print(x, flush=True)
