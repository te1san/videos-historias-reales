"""Corta las grabaciones largas de ElevenLabs en frases y les pone la hora de cada palabra.
python corta.py carpeta_episodio salida   (usa episodio/voces.json: {"id","voz","texto","corte":[archivo,desde,hasta,velocidad]}) -> salida/audio/NNN.mp3 y NNN.json; luego boca.py"""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
_a = sys.argv; sys.argv = ['', _a[1] + '/voces.json', _a[2]]
from voz_temporal import palabras
sys.argv = _a
E, O = sys.argv[1], sys.argv[2] + '/audio'; os.makedirs(O, exist_ok=True); SR = 24000
for i, t in enumerate(q for e in json.load(open(E + '/voces.json'))['escenas'] for q in e['tomas']):
    f, a, b, v = t['corte']; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{E}/voces/{f}.mp3', '-af', f'atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={v}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy()
    e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); s = np.where(e > min(.012, .07 * np.percentile(e, 98)))[0]; x = x[max(0, s[0] - 700):s[-1] + 1900]  # sin aire antes ni después
    x *= .5 / (np.percentile(np.abs(x), 99.5) + 1e-6); x = np.clip(x, -.98, .98); n = 360; x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-b:a', '160k', f'{O}/{i:03d}.mp3'], input=x.tobytes(), check=True)
    P, oi, r = palabras(t['texto'], x, SR); json.dump({'palabras': P, 'dur': len(x) / SR}, open(f'{O}/{i:03d}.json', 'w'), ensure_ascii=False); print(f"{'OK ' if r > .8 else '-> '}{i:2d} {t['id']:11s} {len(x)/SR:5.2f}s {r:.2f} {t['texto']} | {oi}")
