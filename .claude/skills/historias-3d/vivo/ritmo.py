"""Busca los tramos lentos ANTES de dibujar: python ritmo.py carpeta   (necesita tomas.json y audio/habla.json)
Cuenta palabras nuevas por minuto en cada tramo de 15 s. Menos de 150 es un bache: sale con código 1 si hay dos seguidos."""
import json, sys
O = sys.argv[1]; H = json.load(open(O + '/audio/habla.json')); t = 0; P = []; ya = set(); C = []
for x in json.load(open(O + '/tomas.json')):
    C.append(t)
    for k, d in x['voces']:
        if k in ya: continue
        ya.add(k); w = H[k]['texto'].split(); P += [t + d + H[k]['dur'] * i / len(w) for i in range(len(w))]
    t += round(x['dur'] * 24) / 24
L = []
for a in range(0, int(t), 15):
    b = min(a + 15, t)
    if b - a < 6: break
    n = round(sum(a <= p < b for p in P) * 60 / (b - a)); L.append(n < 150); print(f"{a // 60}:{a % 60:02d}  {n:3d} palabras/min  {sum(a <= c < b for c in C):2d} tomas {'  <- BACHE' if n < 150 else ''}")
print(f'Total: {round(len(P) * 60 / t)} palabras/min'); sys.exit(any(a and b for a, b in zip(L, L[1:])))
