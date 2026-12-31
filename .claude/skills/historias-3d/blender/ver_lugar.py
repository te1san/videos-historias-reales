# python ver_lugar.py lugar salida.png [hora] [ancho] [muestras]  -> foto de prueba con dos actores
import sys, time; from nucleo import *; limpiar(); from actores import *; import lugares; from escena import *
q, out = sys.argv[1:3]; hora = sys.argv[3] if len(sys.argv) > 3 else 'dia'; w = int(sys.argv[4]) if len(sys.argv) > 4 else 640; m = int(sys.argv[5]) if len(sys.argv) > 5 else 12
I = lugares.crear(q, hora); cx, cy = I.get('centro', (0, 0)); z = I['suelo']
a = Actor('santi', None, (cx - .6, cy, z), .1, 'feliz'); a.pose(brazoD=(20, 14, 0), codoD=50, brazoI=(14, -8, 0), codoI=20); b = Actor('taco', None, (cx + .65, cy - .2, z), -.15, 'serio'); b.pose(brazoD=(30, 0, 20), codoD=70)
camara((cx, cy - 5.2, 1.45), (cx, cy + .5, 1.4), 26, f=0); ajustes(w, round(w * 9 / 16), m); t = time.time(); render(out); print(q, 'render', round(time.time() - t, 1))
