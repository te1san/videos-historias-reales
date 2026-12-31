"""Une las tomas con voz, música y efectos: python montar.py episodio.json carpeta [--sin-musica] -> carpeta/video.mp4
Música y efectos se generan aquí (sin derechos de terceros). "musica" por escena: alegre | tension | misterio | triste | no. "fx" por toma: golpe | brillo | pop | whoosh."""
import sys, os, json, glob, subprocess, wave
import numpy as np
EP = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SR = 44100; T = [(e, t) for e in EP['escenas'] for t in e['tomas']]; V = []
for i in range(len(T)):
    q = sorted(glob.glob(f'{OUT}/tomas/{i:03d}-*.mp4'), key=os.path.getmtime)
    if not q: sys.exit(f'Falta dibujar la toma {i}')
    V.append(q[-1])
D = [float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout) for f in V]; INI = np.concatenate([[0], np.cumsum(D)]); tot = INI[-1]; mus = np.zeros(int(tot * SR) + SR * 3); fx = mus.copy(); voz = mus.copy(); r = np.random.default_rng(4)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def pon(b, t, s): a = int(t * SR); n = min(len(s), len(b) - a); b[a:a + n] += s[:n]
def nota(m, d, tipo='pluck', g=.2):
    t = np.arange(int(d * SR)) / SR; f = hz(m)
    if tipo == 'pluck': return g * np.exp(-t * 5) * (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + .15 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9))
    if tipo == 'bajo': return g * np.exp(-t * 3) * np.tanh(2 * np.sin(2 * np.pi * f * t))
    e = np.minimum(1, t / (d * .3)) * np.minimum(1, (d - t) / (d * .35)); return g * e * sum(np.sin(2 * np.pi * f * (1 + k * .003) * t + k) for k in (-1, 0, 1)) / 3
def ruido(d, g, hp=False): t = np.arange(int(d * SR)) / SR; n = r.normal(size=len(t)); n = np.diff(n, prepend=0) if hp else np.convolve(n, np.ones(40) / 40, 'same') * 4; return g * n * np.exp(-t * (5 / d))
ES = {'alegre': (112, [[60, 64, 67], [57, 60, 64], [65, 69, 72], [67, 71, 74]]), 'tension': (126, [[57, 60, 64], [57, 60, 64], [53, 57, 60], [52, 56, 59]]), 'misterio': (84, [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]), 'triste': (70, [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]])}
if '--sin-musica' not in sys.argv:
    k = 0
    for e in EP['escenas']:
        a, b = INI[k], INI[k + len(e['tomas'])]; k += len(e['tomas']); es = e.get('musica', 'alegre')
        if es == 'no': continue
        bpm, ac = ES[es]; p = 60 / bpm; t = a; n = 0; seg = np.zeros_like(mus)
        while t < b:
            c = ac[(n // 8) % 4]
            if n % 8 == 0: [pon(seg, t, nota(m, p * 4.2, 'pad', .05)) for m in c]; 
            if es != 'triste' and n % 2 == 0: pon(seg, t, nota(c[0] - 24, p, 'bajo', .11))
            if es in ('alegre', 'triste', 'misterio') and (n % 2 == 0 or es == 'alegre'): pon(seg, t, nota(c[[0, 2, 1, 2, 0, 1, 2, 1][n % 8]] + 12, .7, 'pluck', .07))
            if es in ('alegre', 'tension'):
                pon(seg, t, ruido(.05, .02, True))
                if n % 4 == 0: q = np.arange(int(.2 * SR)) / SR; pon(seg, t, .22 * np.sin(2 * np.pi * (48 * q + 16 * (1 - np.exp(-q * 30)) )) * np.exp(-q * 18))
                if n % 4 == 2: pon(seg, t, ruido(.13, .05, True))
            t += p / 2; n += 1
        A, B = int(a * SR), int(b * SR); f = int(.25 * SR); env = np.zeros_like(mus); env[A:B] = 1; env[A:A + f] = np.linspace(0, 1, f); env[max(A, B - f):B] = np.linspace(1, 0, B - max(A, B - f)); mus += seg * env
def efecto(n):
    if n == 'whoosh': t = np.arange(int(.35 * SR)) / SR; return .5 * np.convolve(r.normal(size=len(t)), np.ones(14) / 14, 'same') * np.sin(np.pi * t / .35) ** 2 * .5
    if n == 'pop': t = np.arange(int(.12 * SR)) / SR; return .3 * np.sin(2 * np.pi * (420 * t + 1800 * t * t)) * np.exp(-t * 28)
    if n == 'golpe': t = np.arange(int(1.1 * SR)) / SR; return .6 * np.sin(2 * np.pi * (44 * t + 9 * (1 - np.exp(-t * 14)))) * np.exp(-t * 4.5) + np.pad(ruido(.25, .14), (0, len(t) - int(.25 * SR)))
    if n == 'brillo': return sum(np.pad(nota(m, .8, 'pluck', .11), (int(j * .06 * SR), int((5 - j) * .06 * SR)))[:int(1.0 * SR)] for j, m in enumerate((84, 88, 91, 96, 100)))
    sys.exit('fx desconocido: ' + n)
k = 0
for e in EP['escenas']:
    if k: pon(fx, max(0, INI[k] - .16), efecto('whoosh'))
    k += len(e['tomas'])
for i, (e, t) in enumerate(T):
    if t.get('fx'): pon(fx, INI[i] + t.get('fx_t', 0), efecto(t['fx']))
    f = f'{OUT}/audio/{i:03d}.mp3'
    if os.path.exists(f): pon(voz, INI[i], np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16) / 32768)
hay = np.abs(voz).max() > 0; env = np.convolve(np.abs(voz), np.ones(6000) / 6000, 'same'); duck = 1 - .62 * np.clip(env / .05, 0, 1); m = voz * 1.0 + mus * duck * (.62 if hay else .9) + fx * .7; m = np.tanh(m[:int(tot * SR)] * 1.1); w = wave.open(OUT + '/mezcla.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32000).astype(np.int16).tobytes()); w.close()
open(OUT + '/lista.txt', 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in V)); vert = EP.get('formato') == '9:16'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', OUT + '/lista.txt', '-i', OUT + '/mezcla.wav', '-vf', f'scale={"1080:1920" if vert else "1920:1080"}:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT + '/video.mp4'], check=True); print(f'{OUT}/video.mp4  {tot:.1f}s', '' if hay else ' (SIN voces todavía)')
