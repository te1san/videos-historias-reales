"""Voces temporales gratis (Kokoro, Apache 2.0) mientras no haya clave de ElevenLabs. Mismo formato que voces.py.
  ~/.cache/historias3d/voz/venv/bin/python voz_temporal.py episodio.json carpeta
Instalar (una vez por sesión nueva): python3 -m venv ~/.cache/historias3d/voz/venv && ~/.cache/historias3d/voz/venv/bin/pip install 'sherpa-onnx<2' numpy soundfile pyworld
De https://github.com/k2-fsa/sherpa-onnx/releases/tag/tts-models baja kokoro-multi-lang-v1_0.tar.bz2 a ~/.cache/historias3d/voz/kokoro; de la etiqueta asr-models, el modelo NeMo transducer que entiende español a ~/.cache/historias3d/voz/oido (mide cada palabra)."""
import sys, os, json, hashlib, subprocess, re, difflib, wave
import numpy as np, sherpa_onnx as so
C = os.path.expanduser('~/.cache/historias3d/voz/'); EP = json.load(open(sys.argv[1])); OUT = sys.argv[2] + '/audio'; os.makedirs(OUT, exist_ok=True); SR = 24000; VER = 2
# voz: (motor, número, velocidad, tono en semitonos)
V = {'santi': ('kokoro', 29, 1.06, 2.2), 'vale': ('kokoro', 28, 1.08, 1.6), 'taco': ('kokoro', 53, 1.02, -1.5), 'bruno': ('kokoro', 29, 1.0, -1.8), 'chelo': ('kokoro', 28, .95, -3), 'cuadros': ('kokoro', 53, 1.0, -3), 'mama': ('kokoro', 28, .9, -4.5)}
_m = {}


def motor(n):
    if n not in _m:
        d = C + n + '/'; c = so.OfflineTtsModelConfig(num_threads=int(os.environ.get("HILOS", 4)))
        if n == 'kokoro': c.kokoro = so.OfflineTtsKokoroModelConfig(model=d + 'model.onnx', voices=d + 'voices.bin', tokens=d + 'tokens.txt', data_dir=d + 'espeak-ng-data', lang='es')
        else: c.vits = so.OfflineTtsVitsModelConfig(model=d + next(f for f in os.listdir(d) if f.endswith('.onnx')), tokens=d + 'tokens.txt', data_dir=d + 'espeak-ng-data')
        _m[n] = so.OfflineTts(so.OfflineTtsConfig(model=c))
    return _m[n]


def oido():
    if 'oido' not in _m: d = C + 'oido/'; f = lambda k: next((d + x for x in sorted(os.listdir(d)) if k in x and x.endswith('.onnx')), None); _m['oido'] = so.OfflineRecognizer.from_transducer(encoder=f('encoder'), decoder=f('decoder'), joiner=f('joiner'), tokens=d + 'tokens.txt', num_threads=int(os.environ.get("HILOS", 4)), model_type='nemo_transducer')
    return _m['oido']


limpia = lambda s: re.sub(r'[^a-z0-9]', '', s.lower().translate(str.maketrans('áéíóúüñ', 'aeiouun')))


def palabras(texto, x, sr):
    """Hora de cada palabra: oye el audio y la empareja con el texto; lo que no oyó bien se reparte."""
    r = oido(); s = r.create_stream(); s.accept_waveform(sr, x); r.decode_stream(s); R = s.result; oi, th = '', []
    for tk, tm in zip(R.tokens, R.timestamps):
        for ch in limpia(tk): oi += ch; th.append(tm)
    W = texto.split(); real = ''.join(limpia(w) for w in W); e = np.abs(x) > .02; a, b = np.argmax(e) / sr, (len(x) - np.argmax(e[::-1])) / sr; px, py = [-.5], [a]
    for q in difflib.SequenceMatcher(None, real, oi, False).get_matching_blocks():
        for k in range(q.size):
            if th[q.b + k] >= py[-1]: px.append(q.a + k); py.append(th[q.b + k])
    px.append(len(real)); py.append(max(b, py[-1])); P, k = [], 0
    for w in W: n = len(limpia(w)); P.append([w, float(np.interp(k, px, py)), 0]); k += n
    for i, p in enumerate(P): p[1] = round(max(0, p[1] - .04), 3); 
    for i, p in enumerate(P): p[2] = round(P[i + 1][1] if i + 1 < len(P) else b, 3)
    return P, R.text, difflib.SequenceMatcher(None, real, oi, False).ratio()


def actua(x, sr, viva=1.6, grito=0., sube=0.):
    """Le da emoción a una voz plana: exagera las subidas y bajadas del tono, acentúa las sílabas fuertes y, con grito, tensa y empuja la voz."""
    import pyworld as pw
    x = x.astype(np.float64); f, t = pw.harvest(x, sr, f0_floor=70, f0_ceil=520); sp = pw.cheaptrick(x, f, t, sr); ap = pw.d4c(x, f, t, sr); v = f > 0
    if v.sum() < 5: return x.astype(np.float32)
    med = np.exp(np.log(f[v]).mean()); e = np.sqrt(sp.mean(1)); e = np.convolve(e, np.hanning(25) / np.hanning(25).sum(), 'same'); e = e / (np.percentile(e, 92) + 1e-9); n = len(f); k = np.arange(n) / 200.
    g = np.where(v, med * (np.maximum(f, 1) / med) ** viva, 0); ac = np.clip(e - .55, 0, .6) * (1.5 + 4 * grito) + sube + grito * 1.2 * np.sin(np.pi * np.arange(n) / n) ; g = g * 2 ** (ac / 12) * (1 + .012 * grito * np.sin(2 * np.pi * 6.5 * k)); g = np.where(v, np.clip(g, 75, 640), 0)
    b = sp.shape[1]; fr = np.linspace(0, sr / 2, b); al = 1 + .05 * grito; sp2 = np.array([np.interp(fr / al, fr, q) for q in sp]); sp2 *= (1 + 2.2 * grito * np.exp(-((fr - 2700) / 1300) ** 2))[None] ** 2
    y = pw.synthesize(g, sp2.copy(order='C'), np.clip(ap * (1 + .25 * grito), 0, 1).copy(order='C'), sr); y = y / (np.abs(y).max() + 1e-9); y = np.tanh(y * (1.3 + 1.6 * grito)); return (y / np.abs(y).max() * .85).astype(np.float32)


if __name__ == '__main__':
    for i, t in enumerate(q for e in EP['escenas'] for q in e['tomas']):
        if not t.get('texto') or i % int(os.environ.get('PARTES', 1)) != int(os.environ.get('PARTE', 0)): continue
        m, sid, vel, st = V[t.get('voz', 'santi')]; vel *= t.get('vel', 1); h = hashlib.sha1(json.dumps([VER, t['texto'], m, sid, vel, st, t.get('pausa')] + [t[c] for c in ('viva', 'grito', 'sube') if c in t]).encode()).hexdigest(); f = f'{OUT}/{i:03d}'
        if os.path.exists(f + '.json') and json.load(open(f + '.json')).get('h') == h: continue
        k = 2 ** (st / 12); g = motor(m).generate(t['texto'], sid=sid, speed=vel / k); x = np.array(g.samples, np.float32); q = np.flatnonzero(np.abs(x) > .012); x = x[max(0, q[0] - 600):q[-1] + 1200] * (.8 / np.abs(x).max())
        if 'viva' in t: x = actua(x, int(g.sample_rate), t['viva'], t.get('grito', 0), t.get('sube', 0))
        w = wave.open(f + '-o.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(int(g.sample_rate * k)); w.writeframes((x * 32000).astype(np.int16).tobytes()); w.close()  # más agudo o grave sin cambiar lo que dura
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f + '-o.wav', '-af', 'acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,equalizer=f=3200:t=q:w=1:g=3,highpass=f=80', '-ar', '44100', '-b:a', '160k', f + '.mp3'], check=True); os.remove(f + '-o.wav')
        y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f + '.mp3', '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
        P, oi, ig = palabras(t['texto'], y, 16000); json.dump(dict(h=h, palabras=P, dur=round(max(len(y) / 16000, t.get('dur', 0)) + t.get('pausa', .06), 3)), open(f + '.json', 'w'), ensure_ascii=False); print(f'{i:2d} {t.get("voz"):7s} {len(y) / 16000:4.1f}s {ig:.2f} {t["texto"]} | {oi}', flush=True)
