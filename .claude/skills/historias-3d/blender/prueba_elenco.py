import sys, time; from nucleo import *; limpiar(); from actores import *; from escena import *
# python prueba_elenco.py salida.png trajeSanti,trajeVale,... [quienes]
tr = (sys.argv[2] if len(sys.argv) > 2 else '').split(','); q = (sys.argv[3] if len(sys.argv) > 3 else 'chelo,santi,vale,taco,bruno,cuadros').split(',')
cielo('dia'); poli([(-50, -50, 0), (50, -50, 0), (50, 50, 0), (-50, 50, 0)], [(0, 1, 2, 3)], plastico('#e9a95a', .8))
E_ = dict(santi='feliz', vale='feliz', taco='serio', bruno='orgullo', chelo='neutral', cuadros='enojo'); n = len(q); as_ = []
for i, k in enumerate(q):
    t = tr[i] if i < len(tr) and tr[i] else None; a = Actor(k, t, ((i - (n - 1) / 2) * 1.35, 0, 0), expr=E_[k]); a.pose(brazoD=(10, 6, 0), brazoI=(14, -8, 0), codoD=12, codoI=20)
    if k == 'santi': a.pose(brazoD=(150, 18, 0), codoD=20)
    if k == 'bruno': a.pose(brazoD=(38, 0, 34), codoD=(95, 0, 0), brazoI=(38, 0, -34), codoI=(95, 0, 0))
an = max(3.2, n * 1.35 + .6); camara((0, -an * 1.75, 1.5), (0, 0, 1.02), 60, f=0); foco((3, -5, 4), (0, 0, 1), 160); ajustes(1500, 760 if n > 3 else 900, 40)
t = time.time(); render(sys.argv[1]); print('render', time.time() - t)
