"""Saca de cada voz la apertura de la boca por cuadro y las palabras con su hora: python boca.py carpeta voces.json -> carpeta/audio/habla.json"""
import sys, json, subprocess, numpy as np
O = sys.argv[1] + '/audio'; L = [t for e in json.load(open(sys.argv[2]))['escenas'] for t in e['tomas']]; R = []
for i, t in enumerate(L):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{O}/{i:03d}.mp3', '-f', 's16le', '-ac', '1', '-ar', '24000', '-'], capture_output=True).stdout, np.int16) / 32768; n = len(x) // 1000 + 1; e = np.array([np.sqrt(np.mean(x[k * 1000:(k + 1) * 1000] ** 2)) if len(x[k * 1000:(k + 1) * 1000]) else 0 for k in range(n)]); e = np.clip(e / (np.percentile(e, 93) + 1e-6), 0, 1.15) ** .8; e[e < .16] = 0
    d = json.load(open(f'{O}/{i:03d}.json')); R.append(dict(id=t.get('id'), voz=t['voz'], texto=t['texto'], dur=round(len(x) / 24000, 3), boca=[round(float(v), 2) for v in e], palabras=d['palabras'], grito=t.get('grito', 0)))
json.dump(R, open(O + '/habla.json', 'w'), ensure_ascii=False); print(len(R), 'voces', round(sum(r['dur'] for r in R), 1), 's')
