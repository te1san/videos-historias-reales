"""Banda sonora de un episodio, toda sintetizada aquí (sin sonidos de nadie): música por secciones, efectos en cada acción y voces.
python sonido.py carpeta_salida sonido.json   (usa carpeta/tomas.json y carpeta/audio) -> carpeta/mezcla.wav y carpeta/voces.wav
sonido.json: {"musica":[[desde_toma,"estilo"],...], "efectos":[[toma,segundo,"efecto",volumen,{opciones}],...]}"""
import sys, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 48000; R = np.random.default_rng(7); PI2 = 2 * np.pi
t_ = lambda d: np.arange(int(d * SR)) / SR
ruido = lambda d: R.standard_normal(int(d * SR)).astype(np.float32)
def fil(x, f, tipo='low', o=2): return sosfilt(butter(o, np.clip(np.array(f) / (SR / 2), 1e-4, .99), tipo, output='sos'), x)
def env(d, a=.005, r=None, k=5): t = t_(d); e = np.minimum(1, t / a) * np.exp(-k * t / d); n = min(len(e), int(.01 * SR)); e[-n:] *= np.linspace(1, 0, n); return e
def bar(f0, f1, d, k=1.): t = t_(d); u = (t / d) ** k; return np.sin(PI2 * np.cumsum(f0 * (f1 / f0) ** u) / SR)
def sierra(f, d, v=3, des=.006): t = t_(d); return sum(2 * ((f * (1 + des * (i - (v - 1) / 2)) * t + i * .37) % 1) - 1 for i in range(v)) / v
def cuerpo(x, y, p=0.): n = max(len(x), len(y)); o = np.zeros(n); o[:len(x)] += x; o[int(p * SR):int(p * SR) + len(y)] += y[:n - int(p * SR)]; return o
def barrido(d, f0, f1, q=.5, pico=.6): # ruido que sube o baja de color: viento y pasadas de cámara
    x = ruido(d); n = len(x); o = np.zeros(n); w = 2048; v = np.hanning(w)
    for i in range(0, n - w, w // 2): u = i / n; f = f0 * (f1 / f0) ** u; X = np.fft.rfft(x[i:i + w] * v); fr = np.fft.rfftfreq(w, 1 / SR); X *= np.exp(-(np.log2(np.maximum(fr, 1) / f) / q) ** 2); o[i:i + w] += np.fft.irfft(X, w)
    t = np.linspace(0, 1, n); e = np.where(t < pico, (t / pico) ** 2, ((1 - t) / (1 - pico)) ** 1.5); return o * e / (np.abs(o).max() + 1e-9)
# ---------- efectos ----------
def zas(d=.45, agudo=1): return barrido(d, 300 * agudo, 2600 * agudo, .9, .55)
def golpe(d=.9): return .9 * bar(150, 38, d, .35) * env(d, .002, k=6) + .5 * fil(ruido(d), 900) * env(d, .001, k=26)
def impacto(d=1.6): return np.tanh(1.8 * golpe(d) + .9 * fil(ruido(d), [120, 3500], 'band') * env(d, .001, k=11) + .5 * bar(75, 26, d) * env(d, k=3))
def explosion(d=2.4): x = ruido(d); return np.tanh(2.2 * fil(x, 420) * env(d, .004, k=4) + .7 * fil(x, [700, 5200], 'band') * env(d, .002, k=12) + bar(95, 24, d) * env(d, k=3))
def paso(d=.16): return .7 * bar(170, 70, d) * env(d, .001, k=9) + .5 * fil(ruido(d), [900, 4200], 'band') * env(d, .001, k=18)
def metal(d=1.2, f=420): return sum(np.sin(PI2 * f * r * t_(d) + i) * env(d, .001, k=3 + 1.7 * i) / (1 + .5 * i) for i, r in enumerate((1, 1.51, 2.13, 2.76, 3.77, 5.1, 6.4))) * .4 + .4 * fil(ruido(d), 3000, 'high') * env(d, .001, k=30)
def campana(d=1.8, f=880): return sum(np.sin(PI2 * f * r * t_(d)) * env(d, .001, k=3 + 2 * i) * a for i, (r, a) in enumerate(((1, 1), (2.0, .5), (3.01, .32), (4.2, .18), (5.4, .1))))
def brillo(d=1.2, n=14, sube=1):
    o = np.zeros(int((d + .9) * SR)); es = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31]
    for i in range(n): k = i if sube else n - 1 - i; b = campana(.8, 1046 * 2 ** (es[k % 14] / 12)) * .4; p = int(d * i / n * SR); o[p:p + len(b)] += b
    return o
def oro(d=1.1): # algo vivo que se hace metal: crujidos cada vez más juntos y un brillo que sube
    o = brillo(d, 10) * .55; x = np.zeros(len(o)); p = 0.
    while p < d: q = metal(.14, 900 + 1400 * p / d + 500 * R.random()) * (.3 + .5 * p / d); i = int(p * SR); x[i:i + len(q)] += q[:len(x) - i]; p += .13 - .09 * p / d
    return o + x
def subida(d=1.6): t = t_(d); u = t / d; return (sierra(110, d) * 0 + .5 * np.sin(PI2 * np.cumsum(180 * 9 ** u) / SR) * u ** 2 + .8 * fil(ruido(d), 2200, 'high') * u ** 2.5)
def grave(d=2.): return np.tanh(1.6 * bar(62, 30, d, .8) * env(d, .01, k=2.5))
def rasguño(d=.35): t = t_(d); return fil(np.sin(PI2 * np.cumsum(500 + 1500 * np.abs(np.sin(PI2 * 3.2 * t))) / SR) * .5 + ruido(d) * .7, [500, 5000], 'band') * env(d, .002, k=2)
def truena(d=.5): return .9 * metal(d, 260) + .9 * fil(ruido(d), [300, 6000], 'band') * env(d, .0005, k=16) + .6 * golpe(d)
def trinquete(d=.7):
    o = np.zeros(int(d * SR) + 9000)
    for k in range(int(d * 15)): q = metal(.07, 700 + 20 * k) + .6 * paso(.07); i = int(k / 15 * SR); o[i:i + len(q)] += q * (.5 + .5 * k / (d * 15))
    return o
def puf(d=.5): return fil(ruido(d), [140, 1300], 'band') * env(d, .012, k=5) * 1.4
def latido(d=.9): return cuerpo(np.pad(bar(72, 42, .22) * env(.22, .004, k=4), (0, int((d - .22) * SR))), .75 * bar(66, 40, .22) * env(.22, .004, k=4), .26)
def burbuja(d=.3): return bar(180, 620, d) * env(d, .02, k=4)
def gigante(d=1.5): return np.tanh(2.4 * bar(58, 22, d, .5) * env(d, .004, k=4) + .8 * fil(ruido(d), 260) * env(d, .004, k=6))
def caja(d=2.6, f=1318): return campana(d, f) + .4 * campana(d, f * 2)
def boing(d=.55): t = t_(d); return np.sin(PI2 * np.cumsum(220 + 190 * np.exp(-4 * t) * np.sin(PI2 * 13 * t) + 120 * t) / SR) * env(d, .004, k=4)
def gente(d=2., susto=1, n=16): # coro de gritos: cada voz es una vocal con su propio tono
    o = np.zeros(int((d + .2) * SR))
    for i in range(n):
        L = d * (.35 + .5 * R.random()); t = t_(L); f = (340 if i % 2 else 210) * (1 + .5 * R.random()); g = f * (1 + .35 * susto * np.sin(np.pi * np.minimum(1, t / L * 1.3))) * (1 + .02 * np.sin(PI2 * (5 + 3 * R.random()) * t)); x = (np.cumsum(g) / SR % 1) * 2 - 1 + .25 * ruido(L)[:len(t)]
        y = sum(fil(x, [c * .88, c * 1.12], 'band', 1) * a for c, a in ((850 + 90 * (i % 3), 1), (1350, .7), (2900, .4))); e = np.minimum(1, t / .05) * np.minimum(1, (L - t) / .15); p = int(R.random() * (d - L) * SR); o[p:p + len(y)] += y * e * (.4 + .6 * R.random())
    return fftconvolve(o, ECO)[:len(o)] * .7 + o * .5
def motor(d, v=1.): # el carrusel desbocado: madera que retumba, engranes y traqueteo
    t = t_(d); x = ruido(d); g = fil(x, 130) * 2.2 + .5 * fil(x, [200, 900], 'band') * (.5 + .5 * np.sin(PI2 * 7.3 * v * t)) ** 2; r = np.zeros(len(t))
    for k in range(int(d * 11 * v)): q = (metal(.06, 300 + 130 * (k % 3)) + paso(.06)) * (.25 + .3 * R.random()); i = int((k + .3 * R.random()) / (11 * v) * SR); r[i:i + len(q)] += q[:max(0, len(r) - i)]
    return g + .6 * r
def lava(d): t = t_(d); x = ruido(d); o = 1.8 * fil(x, 160) * (1 + .4 * np.sin(PI2 * .7 * t)) + .25 * fil(x, [800, 3000], 'band') * np.clip(fil(ruido(d), 9) * 60, 0, 1); return o + sum_(d, lambda: burbuja(.18 + .2 * R.random()) * .35, 5)
def espacio(d): t = t_(d); x = ruido(d); return .5 * fil(x, [250, 900], 'band') * (.6 + .4 * np.sin(PI2 * .4 * t)) + .25 * np.sin(PI2 * 110 * t) * (.5 + .5 * np.sin(PI2 * .25 * t))
def viento(d): t = t_(d); return fil(ruido(d), [350, 1700], 'band') * (.6 + .4 * np.sin(PI2 * 1.3 * t))
def feria(d): return .5 * fil(ruido(d), [300, 2200], 'band') * (.5 + .3 * np.sin(PI2 * .9 * t_(d))) + .6 * gente(d, 0, int(6 * d))[:int(d * SR)]
def mar(d): t = t_(d); x = ruido(d); return 1.3 * fil(x, [90, 700], 'band') * (.65 + .35 * np.sin(PI2 * .33 * t)) + .35 * fil(x, [1500, 6000], 'band') * (.5 + .5 * np.sin(PI2 * .5 * t + 1)) ** 2
def splash(d=1.5): x = ruido(d); return np.tanh(1.6 * fil(x, [300, 5200], 'band') * env(d, .012, k=5) + .9 * fil(x, 240) * env(d, .01, k=7) + .4 * sum_(d, lambda: burbuja(.1 + .15 * R.random()), 14)[:len(x)] * env(d, .1, k=3))
def rugido(d=1.3): t = t_(d); f = 78 * (1 + .25 * np.sin(np.pi * t / d)); x = (np.cumsum(f * (1 + .03 * np.sin(PI2 * 27 * t))) / SR % 1) * 2 - 1; return np.tanh(2.5 * fil(x + .6 * ruido(d), [70, 1100], 'band')) * np.minimum(1, t / .08) * np.minimum(1, (d - t) / .3)
def chancla(d=.5): return .9 * fil(ruido(d), [1100, 6500], 'band') * env(d, .0006, k=20) + .6 * bar(420, 160, d) * env(d, .001, k=16)
def tension(d=2.): t = t_(d); return fil(sierra(73.4, d, 5, .01) + sierra(77.8, d, 5, .01), 900) * (t / d) ** 1.5
def toque(d=.5): return np.tanh(1.5 * (bar(330, 190, d, .3) * env(d, .001, k=14) + .6 * bar(820, 610, d, .3) * env(d, .0006, k=28) + .45 * fil(ruido(d), [700, 3600], 'band') * env(d, .0004, k=55))) # nudillo en madera
def cristal(d=.9): return .6 * golpe(d) + .5 * sum(np.sin(PI2 * f * t_(d)) * env(d, .001, k=5 + i) for i, f in enumerate((1180, 1770, 2630))) * .5 + .4 * fil(ruido(d), [900, 5000], 'band') * env(d, .001, k=24) # puño contra vidrio
def obturador(d=.4): x = np.zeros(int(d * SR)); a = fil(ruido(.05), [1500, 9000], 'band') * env(.05, .0004, k=9); b = metal(.12, 900) * .5 + bar(210, 90, .12) * env(.12, .001, k=8); [x.__setitem__(slice(i, i + len(q)), x[i:i + len(q)] + q[:len(x) - i] * g) for i, q, g in ((0, a, 1.), (200, b, .8), (int(.13 * SR), a, .8), (int(.135 * SR), b, .5))]; return x
def flashazo(d=1.5): t = t_(d); return np.tanh(1.4 * fil(ruido(d), [1800, 12000], 'band') * env(d, .002, k=9) + .25 * np.sin(PI2 * np.cumsum(6200 * np.exp(-1.5 * t)) / SR) * env(d, .01, k=3) + .8 * golpe(d))
def canto(d=2.6): t = t_(d); f = 150 + 120 * np.sin(np.pi * t / d) ** 2 - 40 * t / d; p = PI2 * np.cumsum(f * (1 + .01 * np.sin(PI2 * 5 * t))) / SR; return (np.sin(p) + .5 * np.sin(2.01 * p) + .25 * np.sin(3.02 * p)) * np.sin(np.pi * t / d) ** .7 # ballena
def impresora(d=.7): t = t_(d); return fil(sierra(96, d, 3, .02) * (.5 + .5 * np.sign(np.sin(PI2 * 11 * t))) + .5 * ruido(d) * (.5 + .5 * np.sign(np.sin(PI2 * 22 * t))), [180, 3200], 'band') * np.minimum(1, t / .02)
def cortina(d=.5): t = t_(d); x = barrido(d, 900, 3800, .8, .5); [x.__setitem__(slice(i, i + 1500), x[i:i + 1500] + (metal(1500 / SR, 1900 + 90 * (i % 7)) * .25)[:len(x[i:i + 1500])]) for i in range(0, int(d * SR) - 1500, 2300)]; return x
def quema(d=1.5): t = t_(d); x = .5 * fil(ruido(d), [2200, 9000], 'band') * np.minimum(1, t / .2); n = R.random(len(t)) > .9994; return x * .5 + fil(np.convolve(n * R.random(len(t)), np.exp(-np.arange(400) / 60), 'same'), 1200, 'high') * 2.2
def papel(d=.45): t = t_(d); return fil(ruido(d), [1400, 9000], 'band') * (.4 + .6 * np.abs(np.sin(PI2 * 9 * t))) * np.sin(np.pi * t / d)
def agua(d): t = t_(d); x = ruido(d); return 1.4 * fil(x, [60, 420], 'band') * (.7 + .3 * np.sin(PI2 * .5 * t)) + .1 * fil(x, [900, 2400], 'band') * np.abs(np.sin(PI2 * 1.7 * t)) ** 6
def sum_(d, f, por_s):
    o = np.zeros(int(d * SR))
    for _ in range(int(d * por_s)): q = f(); i = int(R.random() * max(1, len(o) - len(q))); o[i:i + len(q)] += q[:len(o) - i]
    return o
def _eco(d=1.1, k=5.5): n = int(d * SR); x = R.standard_normal(n) * np.exp(-k * np.arange(n) / n); x = fil(x, [180, 6500], 'band'); return x / np.sqrt((x ** 2).sum())
ECO, SALA = _eco(), _eco(.45, 6)
# ---------- música: un solo tema que cambia de cara según el mundo ----------
ES = [0, 2, 3, 5, 7, 8, 11]; n2f = lambda n: 440 * 2 ** ((n - 69) / 12)
TEMA = [(0, 7), (.5, 12), (1, 15), (1.5, 14), (2, 12), (2.5, 7), (3, 8), (3.5, 11), (4, 12), (4.5, 15), (5, 19), (5.5, 17), (6, 15), (6.5, 14), (7, 11), (7.5, 14)]; ACO = [(0, 0, 3, 7), (2, -4, 0, 3), (4, 5, 8, 12), (6, 7, 11, 14)]
def organillo(f, d): t = t_(d); v = 1 + .006 * np.sin(PI2 * 6 * t); p = PI2 * np.cumsum(f * v) / SR; return (np.sin(p) + .5 * np.sin(2 * p) + .28 * np.sin(3 * p) + .2 * np.sin(4 * p) + .08 * fil(ruido(d), 2500, 'high')) * np.minimum(1, t / .012) * np.minimum(1, (d - t) / .03).clip(0)
def metales(f, d): t = t_(d); x = sierra(f, d, 5, .008); c = np.minimum(1, t / .05); return np.tanh(1.5 * fil(x, 2400)) * c * np.exp(-1.6 * t / d)
def piano(f, d): t = t_(d); return sum(np.sin(PI2 * f * k * (1 + .0004 * k * k) * t) * np.exp(-(1.6 + .9 * k) * t) / k ** 1.3 for k in range(1, 8)) * np.minimum(1, t / .004)
def cuerdas(f, d): t = t_(d); return fil(sierra(f, d, 5, .01), 1800) * np.minimum(1, t / .35) * np.minimum(1, (d - t) / .3).clip(0)
BOMBO = bar(160, 44, .32, .4) * env(.32, .001, k=5); CAJA = .7 * fil(ruido(.2), [900, 7000], 'band') * env(.2, .001, k=7) + .6 * bar(240, 160, .2) * env(.2, .001, k=10); PLATO = fil(ruido(.06), 7500, 'high') * env(.06, .001, k=6); TOM = bar(130, 60, .4) * env(.4, .002, k=5)
def musica(estilo, d, t0=0):
    o = np.zeros((int((d + 3) * SR), 2))
    def pon(x, t, g=1., pan=0.):
        i = int(max(0, t) * SR); x = x[:max(0, len(o) - i)]; o[i:i + len(x), 0] += x * g * (1 - max(0, pan)); o[i:i + len(x), 1] += x * g * (1 + min(0, pan))
    bpm, tono = dict(huida=(156, 50), recuerdo=(108, 50), lava=(164, 48), galaxia=(150, 52), triste=(76, 50), poder=(150, 50), cuarto=(92, 62), mama=(84, 38), misterio=(104, 50), sueno=(96, 62), mar=(168, 50), epico=(160, 50), nada=(100, 50))[estilo]; b = 60 / bpm; co = 8 * b; c = 0
    while c * co < d and estilo != 'nada':
        T = c * co; q = lambda p: T + p * b; ok = lambda p: q(p) < d
        if estilo in ('huida', 'lava', 'galaxia', 'poder', 'mar', 'epico'):
            for p in range(8):
                if not ok(p): break
                pon(BOMBO, q(p), .95)
                if p % 2: pon(CAJA, q(p), .6)
                for h in (0, .5) if estilo != 'lava' else (0, .25, .5, .75): pon(PLATO, q(p + h), .28 if h % .5 == 0 else .16, .4)
            for p in np.arange(0, 8, .5):
                if ok(p): a = [x for x in ACO if x[0] <= p][-1]; r = tono - 12 + a[1] + (12 if p % 1 else 0); pon(np.tanh(2 * fil(sierra(n2f(r), b * .46, 3), 700 if estilo != 'lava' else 1100)) * env(b * .46, .004, k=2), q(p), .34)
            for a in ACO:
                if ok(a[0]):
                    for x in a[1:]: pon((metales if estilo in ('lava', 'poder', 'mar', 'epico') else cuerdas)(n2f(tono + 12 + x), b * 2), q(a[0]), .1 if estilo != 'poder' else .15, (x % 5 - 2) * .2)
                    if estilo in ('lava', 'poder', 'mar', 'epico'): pon(metales(n2f(tono - 12 + a[1]), b * .8), q(a[0] + 1.5), .3)
            for p, n in TEMA:
                if ok(p):
                    if estilo in ('huida', 'poder', 'epico'): pon(organillo(n2f(tono + 24 + n), b * .45), q(p), .13, .25 * (-1) ** int(p * 2))
                    elif estilo == 'galaxia': [pon(campana(.5, n2f(tono + 24 + n + 12 * e)), q(p + .25 * e), .1 - .03 * e, .6 * (-1) ** int(p * 2 + e)) for e in (0, 1)]
                    elif p % 1 == 0: pon(metales(n2f(tono + 12 + n), b * .9), q(p), .16)
        elif estilo == 'recuerdo':
            for p in range(8):
                if ok(p): a = [x for x in ACO if x[0] <= p][-1]; (pon(np.sin(PI2 * n2f(tono - 12 + a[1]) * t_(.3)) * env(.3, k=4), q(p), .4) if p % 2 == 0 else [pon(organillo(n2f(tono + 12 + x), .14), q(p), .08) for x in a[1:]])
            for p, n in TEMA: ok(p) and pon(organillo(n2f(tono + 24 + n), b * .4) * .5 + .5 * campana(b * .4, n2f(tono + 24 + n))[:int(b * .4 * SR)], q(p), .16)
        elif estilo == 'triste':
            for a in ACO:
                if ok(a[0]):
                    pon(piano(n2f(tono + a[1]), 2.4), q(a[0]), .4)
                    for x in a[1:]: pon(cuerdas(n2f(tono + 12 + x), b * 2.2), q(a[0]), .11, (x % 5 - 2) * .25)
            for p, n in TEMA[::2]: ok(p) and pon(piano(n2f(tono + 24 + n), 1.8), q(p), .3, .2)
        elif estilo == 'cuarto':
            for p, n in TEMA: ok(p) and pon(caja(1.6, n2f(tono + 12 + n)), q(p), .11, .3 * (-1) ** int(p * 2))
            for a in ACO: ok(a[0]) and pon(caja(2, n2f(tono + a[1])), q(a[0]), .12)
        elif estilo == 'misterio': # pulso grave, tic-tac y una caja de música torcida
            for p in np.arange(0, 8, .5):
                if ok(p): pon(np.tanh(2 * fil(sierra(n2f(tono - 12 + [x for x in ACO if x[0] <= p][-1][1]), b * .4, 3), 420)) * env(b * .4, .004, k=3), q(p), .36 if p % 1 == 0 else .2); pon(PLATO, q(p), .2 if p % 1 else .3, .5 * (-1) ** int(p))
            for p in (0, 2, 4, 6): ok(p) and pon(BOMBO, q(p), .8); ok(p + 1) and pon(TOM, q(p + 1), .3)
            for a in ACO: ok(a[0]) and [pon(cuerdas(n2f(tono + x), b * 2.1), q(a[0]), .12, (x % 5 - 2) * .25) for x in a[1:]]
            for p, n in TEMA: ok(p) and p % 1 == 0 and pon(caja(1.4, n2f(tono + 24 + n)), q(p), .1, .3 * (-1) ** int(p))
        elif estilo == 'sueno': # descubrimiento: cuerdas grandes y campanas que suben
            for a in ACO: ok(a[0]) and ([pon(cuerdas(n2f(tono - 12 + x + o_), b * 2.4), q(a[0]), .16 - .04 * (o_ > 0), (x % 5 - 2) * .25) for x in a[1:] for o_ in (0, 12)], pon(bar(n2f(tono - 24 + a[1]), n2f(tono - 24 + a[1]), b * 2) * env(b * 2, .02, k=1.5), q(a[0]), .5))
            for p, n in TEMA: ok(p) and pon(campana(.9, n2f(tono + 12 + n)), q(p), .11, .5 * (-1) ** int(p * 2))
        elif estilo == 'mama':
            for a in ACO:
                if ok(a[0]): [pon(metales(n2f(tono + a[1] + e), b * 1.7), q(a[0]), g) for e, g in ((0, .5), (12, .3), (-12, .4))]; pon(TOM, q(a[0]), .9); pon(TOM, q(a[0] + 1.5), .5)
            for p, n in TEMA[::2]: ok(p) and pon(caja(1.5, n2f(tono + 36 + n)), q(p), .09)
        c += 1
    o = o[:int((d + .12) * SR)]; n = int(.12 * SR); o[-n:] *= np.linspace(1, 0, n)[:, None]; m = int(.01 * SR); o[:m] *= np.linspace(0, 1, m)[:, None]; return o
def lee(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)

if __name__ == '__main__':
    O, G = sys.argv[1], json.load(open(sys.argv[2])); TO = json.load(open(O + '/tomas.json')); ini, t = {}, 0.
    for x in TO: n = round(x['dur'] * 24) / 24; ini[x['id']] = t; x['ini'] = t; t += n
    co = sys.argv[3] if len(sys.argv) > 3 else ''; G['musica'] = [x for x in G.get('musica_' + co, G['musica']) if x[0] in ini]; G['efectos'] = [x for x in G['efectos'] if x[0] in ini]
    N = int(t * SR); vo, mu, ef = np.zeros((N, 2)), np.zeros((N, 2)), np.zeros((N, 2)); gr = json.load(open(O + '/audio/habla.json'))
    def suma(B, x, t0, g=1., pan=0.):
        x = x if x.ndim == 2 else np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1); i = int(t0 * SR); j = max(0, -i); i = max(0, i); x = x[j:j + N - i]; B[i:i + len(x)] += x * g
    hecho = set()
    for x in TO:
        for k, d in x['voces']:
            if k in hecho: continue
            hecho.add(k); v = lee(f'{O}/audio/{k:03d}.mp3'); v = v / (np.sqrt(np.mean(v[np.abs(v) > .03] ** 2)) + 1e-9) * .16; v = np.tanh(1.5 * v) / 1.25 * G.get('voz', {}).get(str(k), 1); suma(vo, v, x['ini'] + d); suma(vo, fftconvolve(v, SALA)[:len(v) + SR // 3] * .05, x['ini'] + d)
            if gr[k]['grito'] > .5 or gr[k]['voz'] == 'mama': suma(vo, fftconvolve(v, ECO) * (.13 if gr[k]['voz'] != 'mama' else .3), x['ini'] + d)
            if gr[k]['voz'] == 'mama': g = fil(v, 260); suma(vo, g, x['ini'] + d, .9)
    L = [(ini[a], e) for a, e in G['musica']] + [(t, None)]
    for (a, e), (b, _) in zip(L, L[1:]): suma(mu, musica(e, b - a), a)
    for q in G['efectos']:
        tm, s, e, g, *op = q; op = dict(op[0]) if op else {}; pan, eco, rep, cada = op.pop('pan', 0), op.pop('eco', .12), op.pop('rep', 1), op.pop('cada', .2); dur = next(x['dur'] for x in TO if x['id'] == tm)
        if op.get('d') == 'todo': op['d'] = max(.2, dur - s)
        x = globals()[e](**op); x = np.nan_to_num(x); x = x / (np.abs(x).max() + 1e-9)
        if 'd' in op and e in ('motor', 'lava', 'espacio', 'viento', 'feria', 'mar'): n = min(len(x) // 2, int(.06 * SR)); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
        for r in range(rep): suma(ef, x, ini[tm] + s + r * cada, g * .5 * (1 if r % 2 == 0 else .8), pan)
        if eco: suma(ef, fftconvolve(x, ECO)[:len(x) + SR], ini[tm] + s, g * eco * .5)
    e = np.abs(vo).max(1); e = uniform_filter1d(maximum_filter1d(e, int(.09 * SR)), int(.07 * SR)); du = np.clip(e / .09, 0, 1)[:, None]; mu = mu / (np.sqrt(np.mean(mu[np.abs(mu).max(1) > 1e-4] ** 2)) + 1e-9) * .1
    y = vo * 1.25 + mu * (1 - .74 * du) + ef * (1 - .64 * du) * .8; y = np.tanh(y * 1.05)
    for a, n in ((y, 'mezcla'), (vo, 'voces')):
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9' if n == 'mezcla' else 'anull', '-ar', str(SR), f'{O}/{n}.wav'], stdin=subprocess.PIPE); p.communicate(a.astype(np.float32).tobytes())
    print(f'{t:.2f} s, {len(hecho)} voces, {len(G["efectos"])} efectos'); falta = set(range(len(gr))) - hecho; falta and print('VOCES SIN USAR', falta)
