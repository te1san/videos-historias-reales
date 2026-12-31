# python escena_demo.py ciudad|campo salida.png [hora] [ancho muestras]
import sys, time; from nucleo import *; limpiar(); from actores import *; import mundos; from escena import *
q, out = sys.argv[1:3]; hora = sys.argv[3] if len(sys.argv) > 3 else 'dia'; w = int(sys.argv[4]) if len(sys.argv) > 4 else 960; m = int(sys.argv[5]) if len(sys.argv) > 5 else 24; t = time.time()
if q == 'ciudad':
    mundos.ciudad(hora)
    a = Actor('santi', 'policia', (-.55, -3.2, 0), .12, 'decidido'); a.pose(brazoD=(18, 24, 0), codoD=62, brazoI=(48, -14, 10), codoI=40, cabeza=(0, 0, 6)); b = Actor('taco', None, (.75, -3.5, 0), -.15, 'serio'); b.pose(brazoD=(30, 0, 20), codoD=70)
    camara((.1, -7.3, 1.15), (-.35, 0, 1.75), 25, (0, -3.2, 1.2), 5.6); foco((-4, -8, 4), (0, -3, 1), 120, '#fff0dc', 2)
else:
    mundos.campo(hora)
    a = Actor('santi', 'granjero', (-.75, 0, .03), .1, 'risa'); a.pose(brazoD=(155, 16, 0), codoD=18, brazoI=(12, -10, 0), codoI=20); b = Actor('vale', None, (.75, .1, .03), -.18, 'feliz'); b.pose(brazoD=(20, 8, 0), codoD=60, brazoI=(60, -30, 0), codoI=30)
    camara((-.5, -5.9, 1.2), (.3, 2, 1.45), 26, (0, 0, 1.2), 5.6); foco((-4, -5, 3.5), (0, 0, 1), 90, '#fff0dc', 2)
print('armar', round(time.time() - t, 1), len(bpy.data.objects)); ajustes(w, round(w * 9 / 16), m); t = time.time(); render(out); print('render', round(time.time() - t, 1))
