# python ver_gestos.py salida.png gesto:cara [gesto:cara...]  -> hoja de gestos de un personaje (QUIEN=vale)
import sys, os; from nucleo import *; limpiar(); from actores import *; import acciones; from escena import *
out, L = sys.argv[1], [a.split(':') for a in sys.argv[2:]]; cielo('dia'); bpy.context.scene['juego'] = 1; n = min(7, len(L)); poli([(-40, -20, 0), (40, -20, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)], plastico('#8fc8e8', .8))
for i, (g, *c) in enumerate(L):
    x, y = (i % n - (n - 1) / 2) * 1.75, (i // n) * 3.2; A = Actor(os.environ.get('QUIEN', 'santi'), None, (x, y, 0 if i < n else 2.3), 0, c[0] if c else 'neutral'); po, e = acciones.accion(g, .8, 3); A.pose(**po); A.raiz.location.x += e.get('dx', 0); A.raiz.rotation_euler = (-math.radians(e.get('tumbar', 0)), 0, e.get('giro', 0) + (.9 if g in ('caminar', 'correr') else 0))
    if i >= n: caja((1.7, 1.6, 2.3), plastico('#5a8fd0', .7), (x, y, 1.15))
camara((0, -15, 3.2), (0, 0, 2.05), 42, f=0); ajustes(1500, 620, 14); render(out)
