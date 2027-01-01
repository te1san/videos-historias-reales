"""Convierte un episodio.json en video.
  python pelicula.py episodio.json carpeta [--solo=2,3] [--borrador] [--foto] [--calidad=rapida|pro|cine]
Dibuja las tomas (retoma donde quedó). pro = lo normal: 1080p nítido; cine = lo más fino, mucho más lento; rapida = para apurarse.
Cada toma: 1) fondo realista en alta calidad, una vez; 2) actores animados con sombra; 3) composición con movimiento de cámara y subtítulos."""
import sys, os, json, hashlib, subprocess, time, math, re
A = [a for a in sys.argv[1:] if not a.startswith('--')]; EP = json.load(open(A[0])); OUT = os.path.abspath(A[1]); BOR = '--borrador' in sys.argv; FOTO = '--foto' in sys.argv
SOLO = next((set(map(int, a.split('=')[1].split(','))) for a in sys.argv if a.startswith('--solo=')), None)
from nucleo import *; import actores, lugares, escena, acciones, objetos, look; from actores import Actor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
if not FOTO:
    import revisar
    if revisar.informe(EP, OUT)[0]: sys.exit('Corrige los errores (o mira solo fotos con --foto).')
VERT = EP.get('formato') == '9:16'; W, H = ((1080, 1920) if VERT else (1920, 1080))
CAL = next((a.split('=')[1] for a in sys.argv if a.startswith('--calidad=')), EP.get('calidad', 'pro')); MF, PA, MA = {'rapida': (16, 50, 6), 'pro': (28, 67, 10), 'cine': (56, 100, 16)}[CAL]  # muestras del fondo, tamaño y muestras de los actores
if BOR: W, H = W // 3, H // 3
FPS, DIB = 24, 6 if BOR else 12; TMP = OUT + '/tomas'; os.makedirs(TMP, exist_ok=True); F = os.path.expanduser('~/.cache/historias3d/fuentes/sub.ttf')
if not os.path.exists(F): F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
VER = 11; RELOJ = [0]; TOPE = int(os.environ.get('TOPE', 0))  # TOPE=6: solo los primeros dibujos, para medir


def tiempos(T, i):
    """Palabras con su tiempo: del audio real si existe; si no, estimadas a ~185 palabras/min."""
    f = f'{OUT}/audio/{i:03d}.json'
    if os.path.exists(f): d = json.load(open(f)); return d['palabras'], d['dur']
    t, P = .1, []
    for w in T.get('texto', '').split(): q = .14 + .034 * len(re.sub(r'\W', '', w)); P.append([w, t, t + q]); t += q + (.2 if w[-1] in '.!?…' else .1 if w[-1] in ',;:' else .02)
    return P, max(t + .15, T.get('dur', 0), 1.0)


def camara(T, I, acs):
    c = T.get('camara', 'medio'); q = T.get('enfoca'); foc = [a for a in acs if a.p['id'] == q] or acs
    P = [Vector((0, 0, 0)) + a.raiz.location for a in foc] if not T.get('camFija') else [Vector((I.get('centro', (0, 0))[0], a.raiz.location.y, a.raiz.location.z)) for a in foc]; x = sum(p.x for p in P) / len(P); y = sum(p.y for p in P) / len(P); z0 = I['suelo'] + min(a.d.get('z', 0) for a in foc) * (T.get('camara') in ('cerca', 'medio')); ab = max(p.x for p in P) - min(p.x for p in P)
    alto = max(a.raiz.scale.x * (3.2 if a.p.get('especie') else 5.5) for a in foc); f = 1.0 if not VERT else .95
    if isinstance(c, dict): return escena.camara(c['pos'], c['mira'], c.get('lente', 28), tuple(P[0]), c.get('f', 8), c.get('rollo', 0))
    k = {'general': (2.3, .62, 24), 'medio': (1.0, .7, 38), 'cerca': (.62, .8, 50), 'bajo': (1.45, .62, 22), 'alto': (2.0, .5, 26), 'lado': (1.3, .65, 32)}[c]
    alt_v = alto * k[0]; an = (ab + 1.25) * (1.0 if c != 'general' else 1.35); sen = 36; Lh = k[2]
    d = max(alt_v * Lh / (sen * (9 / 16) if not VERT else sen) , an * Lh / (sen if not VERT else sen * 9 / 16)) * f; m = z0 + alto * (k[1] - (.13 if c == 'medio' and min(a.raiz.scale.x * (3.2 if a.p.get('especie') else 5.5) for a in foc) < alto * .7 else 0))
    if I.get('interior'): d = min(d, 6.8)
    p = {'bajo': (x + .35, y - d, z0 + .4), 'alto': (x, y - d * .85, z0 + alto + d * .42), 'lado': (x + d * .62, y - d * .78, m)}.get(c, (x + T.get('camX', 0), y - d, m + .05 * d)); return escena.camara(p, (x, y, m + (.12 * alto if c == 'bajo' else 0)), Lh, (x, y - .2, m), T.get('f', {'cerca': 2.2, 'medio': 3.2}.get(c, 5.6)))


def encuadre(acs, objs=()):
    """Limita el dibujo a la zona donde están los actores y su sombra: mucho más rápido."""
    from bpy_extras.object_utils import world_to_camera_view as pr
    s = bpy.context.scene; bpy.context.view_layer.update(); P = []
    for a in acs:
        k = a.raiz.scale.x; b = a.raiz.location; r = 3.1 * k
        for dx in (-r, r):
            for dy in (-r, r):
                for z in (0, 8.2 * k): P.append(pr(s, s.camera, b + Vector((dx, dy, z))))
        P += [pr(s, s.camera, b + Vector((dx, dy, 0))) for dx in (-2.6, 2.6) for dy in (-2.4, 2.6)]  # sombras y reflejos en el piso
    for g in objs: P += [pr(s, s.camera, o.matrix_world @ Vector(c)) for o in g.children_recursive if o.type == 'MESH' for c in o.bound_box]
    P = [p for p in P if p.z > .05]; c = lambda v: min(1, max(0, v)); R = s.render; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = c(min(p.x for p in P)), c(max(p.x for p in P)), c(min(p.y for p in P)), c(max(p.y for p in P))


def caras_visibles(T, i, acs):
    """Anota en avisos.txt las caras cortadas o tapadas por el subtítulo, antes de dibujar."""
    from bpy_extras.object_utils import world_to_camera_view as pr
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100; bpy.context.view_layer.update(); z = max(T.get('zoom', [1, 1.07])); R = []
    for a in acs:
        k = a.raiz.scale.x; alto = k * (3.2 if a.p.get('especie') else 5.5); b = a.raiz.location; P = [pr(s, s.camera, b + Vector((dx * k, 0, alto * h))) for dx in (-.75, .75) for h in (.74, .98)]; x = [(p.x - .5) * z + .5 for p in P]; y = [(p.y - .5) * z + .5 for p in P]; q = a.p['id']
        if min(p.z for p in P) <= 0 or max(x) < 0 or min(x) > 1: R.append(f'{q} queda fuera de cuadro')
        elif min(x) < -.02 or max(x) > 1.02 or max(y) > 1.06: R.append(f'la cara de {q} sale cortada')
        elif T.get('texto') and min(y) < (.3 if VERT else .15) < max(y): R.append(f'el subtítulo tapa la cara de {q}')
    for r in R: print(f'AVISO toma {i}: {r}', flush=True); open(OUT + '/avisos.txt', 'a').write(f'toma {i}: {r}\n')


def suave(capa):
    """Desvanece la orilla del recuadro dibujado para que ninguna sombra termine en línea recta."""
    import numpy as np
    R = bpy.context.scene.render; w, h = capa.size; al = np.asarray(capa.getchannel('A'), np.float32); X = np.arange(w) / w; Y = 1 - np.arange(h) / h; g = .06; r = lambda v, a, b: np.clip((v - a) / g if a > .001 else 1 + 0 * v, 0, 1) * np.clip((b - v) / g if b < .999 else 1 + 0 * v, 0, 1)
    m = r(Y, R.border_min_y, R.border_max_y)[:, None] * r(X, R.border_min_x, R.border_max_x)[None]; m = m * m * (3 - 2 * m); capa.putalpha(Image.fromarray((al * m).astype('uint8'))); return capa


def plan(lst, t):  # [[0,'a'],[1.2,'b']] o 'a'
    if isinstance(lst, str) or lst is None: return lst, 0
    q = [x for x in lst if x[0] <= t] or lst[:1]; return q[-1][1], q[-1][0]


def rotulo(im, txt, edad):
    e = min(1, edad / .1); k = 1.0 + .16 * math.sin(math.pi * min(1, edad / .16)) if e >= 1 else .7 + .3 * e; tam = int((.088 if not VERT else .092) * (H if not VERT else W) * k); f = ImageFont.truetype(F, tam); d = ImageDraw.Draw(im); b = d.textbbox((0, 0), txt, font=f)
    if b[2] > W * .9: f = ImageFont.truetype(F, int(tam * W * .9 / b[2]))
    d.text((W / 2, H * (.85 if not VERT else .7)), txt, font=f, anchor='mm', fill='white', stroke_width=max(2, tam // 9), stroke_fill='#0b0a12')


FT = os.path.expanduser('~/.cache/historias3d/fuentes/titulo.ttf'); FT = FT if os.path.exists(FT) else F


def marcador(im, c, u):
    """Contador fijo de los retos: {"titulo": "DÍA 12", "de": 110000, "a": 120000, "antes": "$", "despues": "", "color": "#ffd23f"}. u = avance de la toma (0 a 1)."""
    m = min(W, H); d = ImageDraw.Draw(im); x, y = int(m * .045), int(m * (.045 if not VERT else .2)); L = []
    if c.get('titulo'): L.append((c['titulo'], .062, 'white'))
    if 'a' in c: q = 1 - (1 - min(1, u / .55)) ** 3; n = c.get('de', c['a']); L.append((f"{c.get('antes', '')}{round(n + (c['a'] - n) * q):,}{c.get('despues', '')}", .1, c.get('color', '#ffd23f')))
    for t, k, col in L:
        f = ImageFont.truetype(FT, int(m * k)); g = max(2, int(m * k / 8)); d.text((x + g, y + g), t, font=f, anchor='lt', fill=col, stroke_width=g, stroke_fill='#0b0a12'); y += int(m * k * 1.12)


def cartel(im, txt, edad):
    """Letrero grande arriba para comparar: "$1 VS $1,000,000". Entra con un rebote."""
    e = min(1, edad / .22); k = e * (1 + .18 * math.sin(math.pi * e)); tam = max(8, int(min(W, H) * .15 * k)); f = ImageFont.truetype(FT, tam); d = ImageDraw.Draw(im); b = d.textbbox((0, 0), txt, font=f)
    if b[2] > W * .88: tam = int(tam * W * .88 / b[2]); f = ImageFont.truetype(FT, tam)
    d.text((W / 2, H * (.15 if not VERT else .215)), txt, font=f, anchor='mm', fill='#ffd23f', stroke_width=max(2, tam // 9), stroke_fill='#0b0a12')


_ag = {}


def arbol_bvh(obs):
    """Una sola malla de búsqueda con muchos objetos (las hojas repetidas se saltan: son miles)."""
    import numpy as np; from mathutils.bvhtree import BVHTree
    V, F, b = [], [], 0
    for o in obs:
        me = o.data; n = len(me.vertices)
        if not n or not len(me.polygons): continue
        q = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', q); M = np.array(o.matrix_world); V += (q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]).tolist(); F += [[b + k for k in p.vertices] for p in me.polygons]; b += n
    return BVHTree.FromPolygons(V, F) if F else None


def agua_viva(im, mundo, I):
    """Busca qué parte de la imagen es agua para que se mueva en el video. Devuelve None si no hay."""
    import numpy as np
    sub = bool(I.get('submarino')); ag = [o for o in mundo if o.name.startswith('agua') and o.type == 'MESH']
    if not sub and not ag: return None
    if _ag.get('de') is not I: bpy.context.view_layer.update(); _ag.update(de=I, agua=arbol_bvh(ag), resto=arbol_bvh([o for o in mundo if o.type == 'MESH' and o not in ag and o.instance_type == 'NONE' and not (o.parent and o.parent.instance_type == 'FACES')]))
    c = bpy.context.scene.camera; nx, ny = 200, round(200 * H / W); M = c.matrix_world; k = c.data.sensor_width / c.data.lens * (W / H if VERT else 1); o = M.translation; R3 = M.to_3x3(); P = np.zeros((ny, nx, 3)); D = np.full((ny, nx), 900.); A = np.zeros((ny, nx))
    for j in range(ny):
        for i in range(nx):
            d = (R3 @ Vector((((i + .5) / nx - .5) * k, (.5 - (j + .5) / ny) * k * H / W, -1))).normalized(); p = None
            if sub: p, _, _, q = _ag['resto'].ray_cast(o, d); A[j, i] = 1
            else:
                p, _, _, q = _ag['agua'].ray_cast(o, d)
                if p: z = _ag['resto'].ray_cast(o, d, q)[0] if _ag['resto'] else None; A[j, i] = z is None
            if p: P[j, i] = p; D[j, i] = q
    if A.mean() < .003: return None
    return look.Agua(im, P, D, A, W / k, sub)


def toma(T, i, esc, I, mundo):
    P, dur = tiempos(T, i); cl = hashlib.sha1(json.dumps([VER, CAL, T, esc.get('lugar'), esc.get('hora'), esc.get('op'), esc.get('objetos'), look.tono(esc), EP.get('contorno'), P, dur, W, H, DIB, FOTO], sort_keys=True).encode()).hexdigest()[:12]; fin = f'{TMP}/{i:03d}-{cl}.' + ('jpg' if FOTO else 'mp4')
    if os.path.exists(fin): return print('lista', i)
    RELOJ[0] = 0; t0 = time.time(); cx, cy = I.get('centro', (0, 0)); acs = []
    n = len(T['actores'])
    for j, a in enumerate(T['actores']):
        x = a.get('x', (j - (n - 1) / 2) * 1.35); A_ = Actor(a['quien'], a.get('traje', EP.get('trajes', {}).get(a['quien'])), (cx + x, cy + a.get('y', 0), I['suelo'] + a.get('z', 0)), math.radians(a.get('giro', -x * 9)), plan(a.get('expr', 'neutral'), 0)[0]); A_.d = a; A_.ini = A_.raiz.location.copy(); A_.g0 = A_.raiz.rotation_euler.z; acs.append(A_)
    objs = []
    for d in T.get('objetos', []):  # objetos que se mueven dentro de la toma (un auto que pasa)
        d = dict(d); h, en, br = d.pop('hacia', None), d.pop('en', dur), d.pop('brinca', 0); d.setdefault('giro', math.degrees(math.atan2(h[1], h[0])) if h else 0); g = objetos.crear(d, (cx, cy, I['suelo'])); objs.append((g, g.location.copy(), h, en, [q for q in g.children if q.name.startswith('rueda')], br))
    todos = set(bpy.context.scene.objects) - mundo; camara(T, I, acs); caras_visibles(T, i, acs)
    if I.get('interior') is None: q = acs[0].ini; fo = escena.foco((q.x - 3, q.y - 4.5, q.z + 3.4), (q.x, q.y, q.z + 1.1), 110 if esc.get('hora') != 'noche' else 330, '#fff1de', 2); todos.add(fo)
    # luz de contorno: solo toca a los personajes
    s = bpy.context.scene; col = bpy.data.collections.new('act'); [col.objects.link(o) for o in todos if o.type == 'MESH']
    hr = esc.get('hora', 'dia')
    for sx, e, c in ((1, 420, {'dia': '#fff0d0', 'atardecer': '#ff9a4a', 'noche': '#7fa8ff'}[hr]), (-1, 200, {'dia': '#bfe0ff', 'atardecer': '#b06aff', 'noche': '#ff9a5a'}[hr])):
        for A_ in acs: q = A_.ini; fo = escena.foco((q.x + sx * 2.3, q.y + 2.6, q.z + 3), (q.x, q.y, q.z + 1.2), e * (.45 if I.get('interior') else 1) / len(acs) ** .5, c, .9); fo.light_linking.receiver_collection = col; todos.add(fo)
    sol = [o for o in mundo if o.name.startswith('sol')]
    cam = s.camera; cf = hashlib.sha1(json.dumps([VER, CAL, esc.get('lugar'), hr, esc.get('op'), esc.get('objetos'), [round(v, 3) for q in cam.matrix_world for v in q], cam.data.lens, cam.data.dof.aperture_fstop, round(cam.data.dof.focus_distance, 2), W, H], sort_keys=True).encode()).hexdigest()[:12]; fondo = f'{TMP}/fondo-{cf}.png'  # misma cámara y lugar = mismo fondo, no se repite
    for o in todos: o.hide_render = True
    s.render.film_transparent = False; escena.ajustes(W, H, 8 if BOR else MF); s.render.use_border = False; s.cycles.denoising_quality = 'HIGH'; os.path.exists(fondo) or (escena.render(fondo + f'.{os.getpid()}.png'), os.replace(fondo + f'.{os.getpid()}.png', fondo)); tf = time.time() - t0; bg = Image.open(fondo).convert('RGB'); viva = None if FOTO else agua_viva(bg, mundo, I)
    for o in todos: o.hide_render = False
    esconde = []; LC = bpy.context.view_layer.layer_collection.children.get('mundo')
    if LC: LC.exclude = True
    for o in mundo:
        if o.get('frente'): o.is_holdout = True
        elif o.type not in ('LIGHT', 'CAMERA', 'EMPTY') or o in sol and I.get('interior'): esconde.append((o, o.hide_render)); o.hide_render = True
    w0 = s.world
    if I.get('interior'): w = bpy.data.worlds.new('amb'); w.use_nodes = True; bgn = w.node_tree.nodes.get('Background'); bgn.inputs[0].default_value, bgn.inputs[1].default_value = I.get('amb', ((.95, .9, .84, 1), .42)); s.world = w
    r = 14; pl = poli([(cx - r, cy - r, I['suelo'] + .004), (cx + r, cy - r, I['suelo'] + .004), (cx + r, cy + r, I['suelo'] + .004), (cx - r, cy + r, I['suelo'] + .004)], [(0, 1, 2, 3)], plastico('#888888')); pl.is_shadow_catcher = True
    s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; escena.ajustes(W, H, 4 if BOR else max(24, MA) if FOTO else MA, 2); s.cycles.adaptive_threshold = .08; s.cycles.denoising_quality = 'HIGH' if FOTO or CAL != 'rapida' else 'FAST'; s.render.resolution_percentage = 100 if FOTO or BOR else PA; s.render.use_border = True; to = look.tono(esc); co = T.get('contorno', esc.get('contorno', EP.get('contorno', .35)))
    N = 1 if FOTO else max(1, math.ceil(dur * DIB)); N = min(N, TOPE) if TOPE else N; z0, z1 = T.get('zoom', [1.0, 1.07]); hab = T.get('voz', 'santi'); fr = None
    if not FOTO: ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', fin + '.p.mp4'], stdin=subprocess.PIPE)
    tot = round(dur * FPS)
    for k in range(N):
        t = k / DIB if not FOTO else dur * .5
        for j, A_ in enumerate(acs):
            d = A_.d; ac, ta = plan(d.get('accion', 'hablar' if A_.p['id'] == hab and T.get('texto') else 'quieto'), t); po, ex = acciones.accion(ac, t - ta + (T.get('previo', .1) if not ta else 0), dur, j * .37)  # entra al corte con el gesto ya empezado
            A_.pose(**po)
            v = Vector((0, 0, 0)); h = d.get('hacia')
            if h: u = min(1, t / d.get('en', dur)); v = Vector((h[0], h[1], 0)) * u
            A_.raiz.location = A_.ini + v + Vector((ex.get('dx', 0), 0, 0)); g = A_.g0 + ex.get('giro', 0)
            if h and ac in ('caminar', 'correr'): g = math.atan2(h[0], -h[1]); g = max(-1.0, min(1.0, g)) if abs(g) < 2.2 and not d.get('perfil') else g  # de lado se ve media cara, nunca el puro perfil
            A_.raiz.rotation_euler = (math.radians(-ex.get('tumbar', 0)), 0, g)
            hb = 0
            if A_.p['id'] == hab and not d.get('callado'):
                for w, a, b in P:
                    if a <= t < b: hb = .35 + .65 * abs(math.sin((t - a) * 17 + len(w)))
            tb = (t + 1.1 + i * .37 + j * 1.3) % 3.1 if t > .2 else 1;  # nunca empieza un corte parpadeando
            A_.cara(plan(d.get('expr', 'neutral'), t)[0], hb, 1 if tb < .1 else 0)
        for g, p0, h, en, ru, br in objs:
            if h: u = min(1, t / en); g.location = p0 + Vector((h[0], h[1], br * abs(math.sin(t * 9)) if u < 1 else 0)) * 1 - Vector((h[0], h[1], 0)) * (1 - u); g.rotation_euler.y = (br > 0 and u < 1) * .16 * math.sin(t * 18); [setattr(q, 'rotation_euler', (0, math.hypot(h[0], h[1]) * u / max(.1, q.location.z), 0)) for q in ru]
        encuadre(acs, [q[0] for q in objs]); f = f'{TMP}/{i:03d}-{cl}-a.png'; _t = time.time(); escena.render(f); RELOJ[0] += time.time() - _t; capa = Image.open(f).convert('RGBA'); capa = capa if capa.size == (W, H) else capa.resize((W, H), Image.LANCZOS); capa = suave(capa); fr = look.pegar(viva.cuadro(t) if viva else bg, capa, esc.get('brillo', look.BRILLO[hr]), co); fr = look.acabado(fr, to, .35 if bpy.context.scene.get('juego') else 1)  # una vez por dibujo
        for q in range(FPS // DIB if not FOTO else 1):
            nf = k * (FPS // DIB) + q; tt = nf / FPS if not FOTO else t
            if nf >= tot and not FOTO: break
            z = z0 + (z1 - z0) * (tt / dur); pn = T.get('paneo'); z = max(z, 1.16) if pn else z; cw, ch = W / z, H / z; sx = T.get('temblor', 0) * W * .006 * math.sin(tt * 61); x0 = (W - cw) / 2 * (1 + (pn[0] + (pn[1] - pn[0]) * acciones.facil(tt / dur) if pn else 0)) + sx; y0 = (H - ch) * .42; x0 = max(0, min(W - cw, x0)); im = fr.resize((W, H), Image.LANCZOS, (x0, y0, x0 + cw, y0 + ch)) if z != 1 or sx else fr.copy()
            if T.get('contador'): marcador(im, T['contador'], tt / dur if not FOTO else 1)
            if T.get('cartel'): cartel(im, T['cartel'], tt)
            w = next((p for p in reversed(P) if p[1] <= tt), None)
            if w and tt < w[2] + .25: rotulo(im, w[0].strip('¡!¿?.,;:…"“”') if not EP.get('puntuacion') else w[0], tt - w[1])
            if FOTO: im.save(fin, quality=93)
            else: ff.stdin.write(im.tobytes())
    if not FOTO: ff.stdin.close(); ff.wait(); os.replace(fin + '.p.mp4', fin)
    s.world = w0; s.render.use_border = False
    if LC: LC.exclude = False
    os.path.exists(f) and os.remove(f)
    for o, v in esconde: o.hide_render = v
    for o in mundo: o.is_holdout = False
    for o in list(todos) + [pl]:
        try: bpy.data.objects.remove(o, do_unlink=True)
        except ReferenceError: pass
    s.render.film_transparent = False; print(f'toma {i}: fondo {tf:.0f}s, {N} dibujos en {time.time() - t0 - tf:.0f}s (Blender {RELOJ[0]:.0f}s)', flush=True)


i = 0
for esc in EP['escenas']:
    idx = list(range(i, i + len(esc['tomas']))); i += len(esc['tomas'])
    if SOLO and not SOLO & set(idx): continue
    limpiar(); actores.CAJAS.clear() if hasattr(actores, 'CAJAS') else None; I = lugares.crear(esc['lugar'], esc.get('hora', 'dia'), **esc.get('op', {}), objetos=esc.get('objetos', [])); mundo = set(bpy.context.scene.objects)
    CM = bpy.data.collections.new('mundo'); raizc = bpy.context.scene.collection; raizc.children.link(CM)  # la ciudad va aparte: al dibujar a los actores ni se carga
    for o in mundo:
        if o.type not in ('LIGHT', 'CAMERA') and not o.get('frente') and o.name in raizc.objects: CM.objects.link(o); raizc.objects.unlink(o)
    for j, T in zip(idx, esc['tomas']):
        if 'rebobina' in T: continue  # la arma montar.py con las tomas ya dibujadas
        if not SOLO or j in SOLO: toma(T, j, esc, I, mundo)
