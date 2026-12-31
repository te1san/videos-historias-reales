"""Une las tomas con voz, música y efectos: python montar.py episodio.json carpeta [--sin-musica] -> carpeta/video.mp4
Música y efectos se generan aquí (sin derechos de terceros). "musica" por escena: alegre | tension | misterio | triste | no. "fx" por toma: golpe | brillo | pop | whoosh | splash | gallina | risas (o una lista). Una toma con "rebobina" se crea aquí sola."""
import sys, os, json, glob, subprocess, wave
import numpy as np
EP = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SR = 44100; T = [(e, t) for e in EP['escenas'] for t in e['tomas']]; V = []
FT = os.path.expanduser('~/.cache/historias3d/fuentes/titulo.ttf')


def rebobina(i, t):
    """El tiempo regresa: las tomas anteriores al revés y rapidísimo, con un reloj dorado que gira hacia atrás y las veces que quedan."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops; import math
    prev = [j for j in range(i) if 'rebobina' not in T[j][1]][-t['rebobina']:]; W, H = (1080, 1920) if EP.get('formato') == '9:16' else (1920, 1080); L = []; w, h = W // 2, H // 2
    for j in prev: b = subprocess.run(['ffmpeg', '-v', 'error', '-i', V[j], '-vf', f'fps=6,scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; L += [b[k:k + w * h * 3] for k in range(0, len(b), w * h * 3)]
    n = round(t['dur'] * 24); f = f'{OUT}/tomas/{i:03d}-rebobina.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE); C = t.get('contador'); R = int(min(W, H) * .36)
    for k in range(n):
        u = k / max(1, n - 1); e = u * u * (3 - 2 * u); im = Image.frombytes('RGB', (w, h), L[max(0, round((1 - e) * (len(L) - 1)))]); g = int(10 * math.sin(math.pi * u)) + 2; r_, v_, a_ = im.split(); im = Image.merge('RGB', (ImageChops.offset(r_, g, 0), v_, ImageChops.offset(a_, -g, 0)))
        z = 1 + .16 * math.sin(math.pi * u); x, y = w * (1 - 1 / z) / 2, h * (1 - 1 / z) / 2; im = im.resize((W, H), Image.BICUBIC, (x, y, w - x, h - y)); im = Image.blend(im, ImageChops.multiply(im, Image.new('RGB', (W, H), '#a070ff')), .75 * math.sin(math.pi * min(1, u * 1.15 + .1)) ** .5 if u < .87 else .3)
        o = Image.new('RGB', (W, H)); d = ImageDraw.Draw(o); cx, cy = W // 2, int(H * .45); q = min(1, u / .15) * (1 - max(0, (u - .85) / .15)); rr = R * (.6 + .4 * q)
        if q > 0:
            c1, c2 = '#ffcf4a', '#ffefb0'; an = -u * 14
            for s, gr in ((1, 14), (.86, 5), (1.12, 4)): d.ellipse((cx - rr * s, cy - rr * s, cx + rr * s, cy + rr * s), outline=c1, width=max(1, int(gr * q)))
            for a in range(60): A = a / 60 * math.tau + an * .12; s0 = .9 if a % 5 else .78; d.line([(cx + math.cos(A) * rr * s0, cy + math.sin(A) * rr * s0), (cx + math.cos(A) * rr * .97, cy + math.sin(A) * rr * .97)], fill=c1 if a % 5 else c2, width=3 if a % 5 else 9)
            for lg, vel, gr in ((.7, 1, 16), (.46, .22, 22)): A = an * vel - 1.57; d.line([(cx - math.cos(A) * rr * .12, cy - math.sin(A) * rr * .12), (cx + math.cos(A) * rr * lg, cy + math.sin(A) * rr * lg)], fill=c2, width=gr)
            for a in range(26): A = a * 2.4 + u * 3; s0 = rr * (1.15 + .5 * ((a * .37 + u * 1.5) % 1)); z0 = 3 + a % 4; d.ellipse((cx + math.cos(A) * s0 - z0, cy + math.sin(A) * s0 - z0, cx + math.cos(A) * s0 + z0, cy + math.sin(A) * s0 + z0), fill=c2)
            gl = o.resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(W / 180)).resize((W, H), Image.BICUBIC); im = ImageChops.screen(ImageChops.screen(im, gl), o)
        if C and q > .3:
            d = ImageDraw.Draw(im); num = C['de'] if u < .55 else C['a']; b = 1 + .35 * math.exp(-max(0, u - .55) * 18) * (u >= .55); f1, f2 = ImageFont.truetype(FT, int(R * .95 * b)), ImageFont.truetype(FT, int(R * .23)); d.text((cx, cy), str(num), font=f1, anchor='mm', fill='white' if u < .55 else '#ffd23f', stroke_width=16, stroke_fill='#3a1466'); d.text((cx, cy - R * 1.36), C['titulo'], font=f2, anchor='mm', fill='white', stroke_width=9, stroke_fill='#3a1466')
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait(); return f


for i in range(len(T)):
    if 'rebobina' in T[i][1]: V.append(rebobina(i, T[i][1])); T[i][1].setdefault('fx', 'rebobina'); continue
    q = sorted([f for f in glob.glob(f'{OUT}/tomas/{i:03d}-*.mp4') if '.p.mp4' not in f], key=os.path.getmtime)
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
    if n == 'rebobina':
        t = np.arange(int(.95 * SR)) / SR; f = 300 + 1500 * (t / .95) ** 2; s = .16 * np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(2 * np.pi * 17 * t))) / SR)) * np.sin(np.pi * t / .95) ** .7; s = np.convolve(s, np.ones(9) / 9, 'same') + .22 * np.convolve(r.normal(size=len(t)), np.ones(10) / 10, 'same') * np.sin(np.pi * t / .95)
        for j in range(9): a = int((.95 - .95 * ((j + 1) / 9) ** .6) * SR); c = .35 * np.exp(-np.arange(900) / 130) * np.sin(np.arange(900) * .42); k_ = min(900, len(s) - a); s[a:a + k_] += c[:k_]
        return s * 1.1
    if n == 'splash': t = np.arange(int(1.0 * SR)) / SR; s = np.convolve(r.normal(size=len(t)), np.ones(5) / 5, 'same') * (np.exp(-t * 5) * .5 + .25 * np.exp(-((t - .28) / .12) ** 2)); return s + .35 * np.sin(2 * np.pi * (130 * t - 60 * t * t)) * np.exp(-t * 14)
    if n == 'gallina':
        s = np.zeros(int(1.0 * SR))
        for a, d, f0, f1 in ((0, .09, 520, 430), (.15, .08, 540, 440), (.29, .08, 540, 450), (.43, .42, 560, 900)): q = np.arange(int(d * SR)) / SR; f = f0 + (f1 - f0) * np.sin(np.pi * q / d) ; w = np.cumsum(f) / SR; x = sum(np.sin(2 * np.pi * w * h) * g for h, g in ((1, .4), (2, 1), (3, .7), (4, .35), (5, .2))) * np.sin(np.pi * q / d) ** .5 * (1 + .3 * np.sin(2 * np.pi * 45 * q)); a = int(a * SR); s[a:a + len(x)] += x * .13
        return s
    g = os.path.dirname(os.path.abspath(__file__)) + f'/../assets/sonidos/{n}.mp3'
    if os.path.exists(g): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', g, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16) / 32768 * .55
    sys.exit('fx desconocido: ' + n)
k = 0
for e in EP['escenas']:
    if k: pon(fx, max(0, INI[k] - .16), efecto('whoosh'))
    k += len(e['tomas'])
for i, (e, t) in enumerate(T):
    for q in ([t['fx']] if isinstance(t.get('fx'), str) else t.get('fx') or []): pon(fx, INI[i] + t.get('fx_t', 0), efecto(q))
    f = f'{OUT}/audio/{i:03d}.mp3'
    if os.path.exists(f): pon(voz, INI[i], np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.int16) / 32768)
hay = np.abs(voz).max() > 0; env = np.convolve(np.abs(voz), np.ones(6000) / 6000, 'same'); duck = 1 - .62 * np.clip(env / .05, 0, 1); m = voz * 1.0 + mus * duck * (.62 if hay else .9) + fx * .7; m = np.tanh(m[:int(tot * SR)] * 1.1); w = wave.open(OUT + '/mezcla.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32000).astype(np.int16).tobytes()); w.close()
open(OUT + '/lista.txt', 'w').write(''.join(f"file '{os.path.abspath(f)}'\n" for f in V)); vert = EP.get('formato') == '9:16'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', OUT + '/lista.txt', '-i', OUT + '/mezcla.wav', '-vf', f'scale={"1080:1920" if vert else "1920:1080"}:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-preset', os.environ.get('PRESET', 'medium'), '-pix_fmt', 'yuv420p', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT + '/video.mp4'], check=True); print(f'{OUT}/video.mp4  {tot:.1f}s', '' if hay else ' (SIN voces todavía)')
