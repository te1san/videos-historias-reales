"""Una sola foto terminada en 1080p (sin video): python foto.py foto.json salida.jpg [--prueba]
{lugar, hora, op, tono, camara:{pos,mira,lente}, actores:[{quien,traje,expr,accion,t,pose,x,y,giro}], objetos:[{tipo,x,y,z,giro,esc,...}]}"""
import sys, json, math, time, os
A = [a for a in sys.argv[1:] if a[:2] != '--']; F = json.load(open(A[0])); PR = '--prueba' in sys.argv; t0 = time.time()
from nucleo import *; import lugares, objetos, escena, acciones, look
from actores import Actor
from PIL import Image, ImageFilter, ImageChops
W, H = (960, 540) if PR else (1920, 1080); limpiar(); I = lugares.crear(F['lugar'], F.get('hora', 'dia'), **F.get('op', {})); cx, cy = I.get('centro', (0, 0)); z = I['suelo']; C = F.get('camara', {})
pos = Vector(C.get('pos', (0, -6, 1.7))) + Vector((cx, cy, z)); mira = Vector(C.get('mira', (0, 6, 2.6))) + Vector((cx, cy, z))
for d in F.get('objetos', []): objetos.crear(d, (cx, cy, z))
for a in F.get('actores', []):
    X = Actor(a['quien'], a.get('traje'), (cx + a.get('x', 0), cy + a.get('y', 0), z), math.radians(a.get('giro', 0)), a.get('expr', 'feliz')); p, _ = acciones.accion(a.get('accion', 'quieto'), a.get('t', 1.0), 3, .2); p.update({k: tuple(v) if isinstance(v, list) else v for k, v in a.get('pose', {}).items()}); X.pose(**p)
escena.camara(tuple(pos), tuple(mira), C.get('lente', 26), f=0); l = {'dia': (90, '#fff2e0'), 'atardecer': (170, '#fff0e2'), 'noche': (260, '#ffe0d0')}[F.get('hora', 'dia')]; k = F.get('luz', 1)
escena.foco((cx - 2.6, cy - 4.2, z + 3.6), (cx, cy, z + 1.3), l[0] * k, l[1], 1.6); escena.foco((cx + 3.2, cy + 2.6, z + 3.4), (cx, cy, z + 1.6), l[0] * 1.5 * k, F.get('contra', '#ff8ac8'), 1.0); escena.foco((cx - 3.4, cy + 2.2, z + 3.2), (cx, cy, z + 1.6), l[0] * 1.1 * k, '#8ab8ff', 1.0)
escena.ajustes(W, H, 14 if PR else 32, 4, F.get('expo', .2)); f = os.path.splitext(os.path.abspath(A[1]))[0] + '_base.png'; escena.render(f); im = Image.open(f).convert('RGB'); os.remove(f)
b = im.resize((W // 4, H // 4), Image.BILINEAR).point(lambda v: max(0, v - 196) * 3).filter(ImageFilter.GaussianBlur(W / 110)).resize((W, H), Image.BICUBIC); im = ImageChops.screen(im, b.point(lambda v: int(v * .32))); look.acabado(im, F.get('tono', 'alegre'), .35 if bpy.context.scene.get('juego') else 1).save(A[1], quality=95); print(A[1], im.size, round(time.time() - t0))
