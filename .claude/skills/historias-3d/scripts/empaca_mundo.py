"""Mete un mundo de Roblox al motor de videos: python empaca_mundo.py piezas.json ../assets/mundos/nombre.json.gz"""
import sys, json, gzip
P = json.load(open(sys.argv[1])); F = {'Block': 0, 'Cuna': 1, 'Cylinder': 2, 'Ball': 3}; r = lambda v, n: [round(x, n) for x in v]
Q = [[F[p['f']], p['m'], r(p['t'], 2), r(p['c'][:3], 2), r(p['c'][3:], 4), ''.join('%02x' % round(x * 255) for x in p['k']), round(p['a'], 2), p['g'], r(p['l'], 2) if p.get('l') else 0] for p in P]
with gzip.GzipFile(sys.argv[2], 'wb', mtime=0) as f: f.write(json.dumps(Q, separators=(',', ':')).encode())
print(len(Q), 'piezas')
