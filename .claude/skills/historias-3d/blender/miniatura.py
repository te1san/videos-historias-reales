"""Miniaturas con el estilo del banner del canal, sin gastar créditos de nadie.
  python miniatura.py miniatura.json salida.jpg [--rapido]       (guarda también salida-chica.jpg: así se ve en el celular)
Campos (x, y y alto van de 0 a 1 respecto a la imagen):
  lugar, hora, op | "fondo": "banner" o una imagen | "base": imagen ya terminada (solo se le pone el texto)
  actores: [{quien, traje, expr, accion, t, pose, plano: cara|busto|cuerpo, x, y, alto, giro, inclina, atras, oro: .5 (medio cuerpo de oro), oroLado: der|izq}]
  texto: [{t, x, y, tam, giro, color: oro|blanco|cian|rojo|verde}]     etiquetas: [{t, x, y, giro, flecha: [x, y]}]
  efectos: [rayos, chispas, viento, relampago, {"portal": [x, y, tam]}, {"aro": [x, y, tam]}, {"susto": [x, y]},
            velocidad, llamas, billetes, {"explosion": [x, y, tam]}, {"salpicon": [x, y, tam]}]     acento: color del brillo
  objetos: [{tipo, x, y, alto, giro, atras, brillo, ...}]  autos, barcos y cosas de objetos.py en grande (giro 0 = de tres cuartos)"""
import sys, os, json, math, random, tempfile
A = [a for a in sys.argv[1:] if a[:2] != '--']; M = json.load(open(A[0])); OUT = os.path.abspath(A[1]); RAP = '--rapido' in sys.argv
import numpy as np, resvg_py, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
W, H = M.get('tam_px', [1280, 720]); TMP = tempfile.mkdtemp(); AQUI = os.path.dirname(os.path.abspath(__file__)); ACE = M.get('acento', '#ffb02e'); FT = os.path.expanduser('~/.cache/historias3d/fuentes/titulo.ttf'); rnd = random.Random(M.get('semilla', 7))
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def buscar(f): return next((p for p in (f, os.path.join(os.path.dirname(os.path.abspath(A[0])), f)) if os.path.exists(p)), f)
def llenar(im): k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x, y = (im.width - W) // 2, (im.height - H) // 2; return im.crop((x, y, x + W, y + H))
def svg(c, w=W, h=H): return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{c}</svg>')))).convert('RGBA')
def sumar(im, capa, brillo=0):
    """Suma luz (pantalla) y, si se pide, un resplandor alrededor."""
    n = Image.new('RGB', (W, H)); n.paste(capa, (0, 0), capa)
    if brillo: im = ImageChops.screen(im, ImageEnhance.Brightness(n.filter(ImageFilter.GaussianBlur(brillo))).enhance(1.5))
    return ImageChops.screen(im, n)


# ---------- dibujo 3D ----------
def fondo3d():
    from nucleo import limpiar, bpy; import lugares, escena
    limpiar(); I = lugares.crear(M['lugar'], M.get('hora', 'atardecer'), **M.get('op', {})); cx, cy = I.get('centro', (0, 0)); z = I['suelo']; c = M.get('camara', {})
    escena.camara(c.get('pos', (cx, cy - (3.6 if I.get('interior') else 5.5), z + 1.0)), c.get('mira', (cx, cy + 3, z + 1.75)), c.get('lente', 22), f=0); s = 8 if RAP else 14; escena.ajustes(W, H, s, 3); bpy.context.scene.render.resolution_percentage = 50 if RAP else 75; escena.render(TMP + '/f.png'); return Image.open(TMP + '/f.png').convert('RGB').resize((W, H), Image.LANCZOS)


def actor3d(a, n):
    from nucleo import limpiar, bpy, Vector; import escena, acciones; from actores import Actor
    limpiar(); esc = escena; w = bpy.data.worlds.new('amb'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.8, .72, 1, 1); b.inputs[1].default_value = .5
    X = Actor(a['quien'], a.get('traje'), (0, 0, 0), math.radians(a.get('giro', 0)), a.get('expr', 'feliz')); p, _ = acciones.accion(a.get('accion', 'quieto'), a.get('t', 1.0), 3, .2); p.update({k: tuple(v) if isinstance(v, list) else v for k, v in a.get('pose', {}).items()}); X.pose(**p); bpy.context.view_layer.update()
    c = X.cab.matrix_world.translation; u = 1.5 * X.cab.matrix_world.to_scale().x; pl = a.get('plano', 'busto'); al, cz = {'cara': (2.5 * u, c.z - .05 * u), 'busto': (3.2 * u, c.z - .5 * u), 'cuerpo': (c.z + 1.9 * u, (c.z + 1.3 * u) / 2)}[pl]
    if X.p.get('especie') and pl == 'busto': al, cz = 2.5 * u, c.z + .12 * u  # Taco es bajito: si no, se le ven los pies
    if any(q['tipo'] == 'corona' for q in X.ropa.get('accesorios', [])): al += .95 * u; cz += .47 * u  # que quepa la corona
    L = 34; d = al * L / 36; esc.camara((c.x * .5, -d - .25, cz - .16 * al), (c.x * .5, 0, cz), L, f=0, rollo=a.get('inclina', 0)); F = lambda q, e, col, t: esc.foco(q, (c.x, 0, c.z - .2), e, col, t)
    F((-1.6, -2.6, c.z + 1.1), 58, '#ffe9d0', 1.1); F((2.2, -2.0, c.z - .2), 17, '#c79bff', 1.6); F((-1.7, 1.5, c.z + .9), 190, '#ff9a3c', .7); F((1.7, 1.5, c.z + .7), 230, M.get('contra', '#d65cff'), .7); F((0, -1.6, .15), 14, ACE, 1.2)
    q = 420 if RAP else 1000; esc.ajustes(q, q, 10 if RAP else 44, 4, .3); s = bpy.context.scene; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; f = f'{TMP}/a{n}.png'; esc.render(f); im = Image.open(f).convert('RGBA'); return mitad_oro(im, a, f, esc) if a.get('oro') else im


def mitad_oro(im, a, f, esc):
    """Parte al personaje: un lado normal y el otro de oro macizo, con el corte encendido. oro: de 0 a 1, dónde cae el corte; oroLado: der|izq."""
    from nucleo import bpy, N, rgb
    w = bpy.context.scene.world.node_tree; w.nodes.clear(); q = N(w); z = q('SeparateXYZ', q('TexCoord').outputs['Generated']); k = q.math('ADD', q.math('MULTIPLY', z.outputs[2], .5), .5); q.pon(q('OutputWorld').inputs[0], q('Background', Color=q.rampa(k, [(.2, '#3a1a08'), (.46, '#ffb84a'), (.56, '#fffbe0'), (.66, '#8a4a1a'), (.9, '#fff0c8')]), Strength=1.0))
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for b in [x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED']:
            t = m.node_tree; c = b.inputs['Base Color']; r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = .0, rgb('#6a3000'); e[1].position, e[1].color = .55, rgb('#ffd24a'); x = e.new(.12); x.color = rgb('#f7a512'); g = t.nodes.new('ShaderNodeRGBToBW')
            if c.is_linked: t.links.new(c.links[0].from_socket, g.inputs[0])
            else: g.inputs[0].default_value = c.default_value
            t.links.new(g.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], c); b.inputs['Subsurface Weight'].default_value = 0
            for l in [l for l in t.links if l.to_node == b and l.to_socket.name in ('Metallic', 'Roughness', 'Subsurface Weight')]: t.links.remove(l)
            b.inputs['Metallic'].default_value = .96; b.inputs['Roughness'].default_value = .16; b.inputs['Coat Weight'].default_value = .6
    f2 = f[:-4] + 'o.png'; esc.render(f2); o = Image.open(f2).convert('RGBA'); n = im.width; s = -1 if a.get('oroLado') == 'izq' else 1; r = random.Random(4); P = []; y = -10; i = 0
    while y < n + 60: P.append((n * a['oro'] + (1 if i % 2 else -1) * n * r.uniform(.012, .034) + (y / n - .4) * n * a.get('oroSesgo', -.06), y)); y += n * r.uniform(.035, .07); i += 1
    m = Image.new('L', (n, n)); ImageDraw.Draw(m).polygon(P + ([(n + 9, n + 60), (n + 9, -10)] if s > 0 else [(-9, n + 60), (-9, -10)]), fill=255); al = im.getchannel('A'); im = Image.composite(o, im, m)
    l = Image.new('L', (n, n)); ImageDraw.Draw(l).line(P, fill=255, width=max(3, n // 130), joint='curve'); base = im.convert('RGB')
    for rad, col, k in ((n / 28, '#ff9a1a', 2.6), (n / 90, '#ffd84a', 2), (1, '#fffbe0', 1)): base = Image.composite(ImageChops.screen(base, Image.new('RGB', (n, n), hx(col))), base, l.filter(ImageFilter.GaussianBlur(rad)).point(lambda v, k=k: min(255, int(v * k))))
    base = base.convert('RGBA'); base.putalpha(al); return base


def objeto3d(a, n):
    """Un auto, cofre, ovni... con luz de estudio y contorno de color, recortado para la miniatura."""
    from nucleo import limpiar, bpy, Vector; import escena, objetos
    limpiar(); w = bpy.data.worlds.new('amb'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); from nucleo import N, rgb; q = N(nt); z = q('SeparateXYZ', q('TexCoord').outputs['Generated']).outputs[2]; q.pon(q('OutputWorld').inputs[0], q('Background', Color=q.rampa(q.math('ADD', q.math('MULTIPLY', z, .5), .5), [(.3, '#3a1f5c'), (.5, '#ff9a5a'), (.6, '#c98aff'), (.9, '#ffffff')]), Strength=.75))
    d = {k: v for k, v in a.items() if k not in ('x', 'y', 'alto', 'atras', 'brillo', 'inclina')}; tres = {'auto': -58, 'lancha': -50, 'velero': -50, 'delfin': -20}.get(a['tipo'], 18); d.update(x=0, y=0, z=0, giro=tres + a.get('giro', 0)); d.setdefault('rayo', False) if a['tipo'] == 'ovni' else None; g = objetos.crear(d); bpy.context.view_layer.update()
    B = [o.matrix_world @ Vector(c) for o in g.children_recursive if o.type in ('MESH', 'FONT') for c in o.bound_box]; lo, hi = (Vector([f(p[i] for p in B) for i in range(3)]) for f in (min, max)); c = (lo + hi) / 2; t = max(hi.x - lo.x, hi.z - lo.z, .1) * 1.16; L = 42; e = t * L / 36
    escena.camara((c.x, lo.y - e * 1.05, c.z + t * .16), tuple(c), L, f=0, rollo=a.get('inclina', 0)); F = lambda p, en, col, ta: escena.foco((c.x + p[0] * t, c.y + p[1] * t, c.z + p[2] * t), c, en * t * t, col, ta * t); F((-.9, -1.3, .9), 34, '#fff0dc', .8); F((1.2, -.9, .3), 12, '#c79bff', .9); F((-.9, 1.0, .7), 60, '#ff9a3c', .5); F((.9, 1.0, .6), 60, M.get('contra', '#d65cff'), .5); F((0, 0, 1.4), 24, '#ffffff', 1)
    r_ = 420 if RAP else 1100; escena.ajustes(r_, r_, 10 if RAP else 48, 5, .3); s = bpy.context.scene; s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; f = f'{TMP}/o{n}.png'; escena.render(f); return Image.open(f).convert('RGBA')


def poner(im, a, cap):
    t = round(a.get('alto', 1) * H); cap = cap.resize((t, t), Image.LANCZOS); x, y = round(a.get('x', .5) * W - t / 2), round(a.get('y', 1.0) * H - t); al = Image.new('L', (W, H)); al.paste(cap.getchannel('A'), (x, y)); cap2 = Image.new('RGBA', (W, H)); cap2.paste(cap, (x, y))
    # resplandor de contorno, como en el banner
    g = al.filter(ImageFilter.MaxFilter(7)); luzc = Image.new('RGB', (W, H), hx(a.get('brillo', ACE)))
    for r, k in ((30, .75), (9, .95)): im = Image.composite(ImageChops.screen(im, luzc), im, g.filter(ImageFilter.GaussianBlur(r)).point(lambda v, k=k: int(v * k)))
    borde = ImageChops.subtract(al.filter(ImageFilter.MaxFilter(5)), al).filter(ImageFilter.GaussianBlur(.8)); im.paste(Image.new('RGB', (W, H), tuple(min(255, v + 90) for v in hx(a.get('brillo', ACE)))), (0, 0), borde)
    gm = M.get('gama', 1.3); rgb_ = cap2.convert('RGB').point([round(255 * (v / 255) ** gm) for v in range(256)] * 3); rgb_ = ImageEnhance.Color(rgb_).enhance(1.25); rgb_ = ImageEnhance.Contrast(rgb_).enhance(1.06); im.paste(rgb_, (0, 0), al); return im


# ---------- efectos ----------
def efectos(im, delante):
    for e in M.get('efectos', []):
        n, v = (e, None) if isinstance(e, str) else next(iter(e.items()))
        if delante != (n in ('chispas', 'aro', 'susto', 'llamas', 'billetes', 'salpicon')): continue
        if n == 'rayos':
            cx, cy = M.get('centro', [.5, .45]); cx *= W; cy *= H; c = ''
            for i in range(26): a = i / 26 * math.tau + rnd.uniform(-.05, .05); q = rnd.uniform(.025, .07); c += f'<path d="M{cx} {cy} L{cx + 1500 * math.cos(a - q)} {cy + 1500 * math.sin(a - q)} L{cx + 1500 * math.cos(a + q)} {cy + 1500 * math.sin(a + q)}Z" fill="{ACE}" opacity="{rnd.uniform(.1, .3):.2f}"/>'
            im = sumar(im, svg(c).filter(ImageFilter.GaussianBlur(7)))
        elif n == 'viento':
            c = ''.join(f'<path d="M{(x := rnd.uniform(-200, W))} {(y := rnd.uniform(0, H))} l{rnd.uniform(200, 520)} {rnd.uniform(-60, -20)}" stroke="#fff" stroke-width="{rnd.uniform(1.5, 5):.1f}" opacity="{rnd.uniform(.1, .4):.2f}" stroke-linecap="round"/>' for _ in range(34)); im = sumar(im, svg(c).filter(ImageFilter.GaussianBlur(1.2)))
        elif n == 'chispas':
            c = ''
            for _ in range(95):
                x, y, r = rnd.uniform(0, W), H * rnd.random() ** .7, rnd.choice((1.2, 1.8, 2.4, 3.4)); c += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r}" ry="{r * rnd.uniform(1, 2.6):.1f}" transform="rotate({rnd.uniform(-50, 50):.0f} {x:.0f} {y:.0f})" fill="{rnd.choice((ACE, "#fff2b8", "#ff8a3c"))}" opacity="{rnd.uniform(.5, 1):.2f}"/>'
            for _ in range(7): x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(9, 20); q = r * .12; c += f'<path d="M{x} {y - r} L{x + q} {y - q} L{x + r} {y} L{x + q} {y + q} L{x} {y + r} L{x - q} {y + q} L{x - r} {y} L{x - q} {y - q}Z" fill="#fff8dc"/>'
            im = sumar(im, svg(c), 6)
        elif n in ('portal', 'aro'):
            x, y, t = v[0] * W, v[1] * H, v[2] * H / 2; k = .36 if n == 'aro' else 1; c = f'<g transform="translate({x} {y}) rotate({-14 if n == "aro" else 0}) scale(1 {k})" fill="none" stroke="{ACE}">'
            for r, w in ((1, 9), (.93, 3), (.76, 3), (.7, 7), (.42, 3)): c += f'<circle r="{t * r}" stroke-width="{w}"/>'
            for i in range(60): a = i / 60 * math.tau; r0 = .79 if i % 5 else .74; c += f'<path d="M{t * r0 * math.cos(a)} {t * r0 * math.sin(a)} L{t * .9 * math.cos(a)} {t * .9 * math.sin(a)}" stroke-width="{7 if i % 5 == 0 else 2.5}"/>'
            for i in range(3): c += f'<path d="M0 {-t * .7} L{t * .606} {t * .35} L{-t * .606} {t * .35}Z" stroke-width="2.5" transform="rotate({i * 40})"/>'
            c += '</g>'
            if n == 'portal': im = sumar(im, svg(f'<defs><radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".25" stop-color="#ffd9f4" stop-opacity=".6"/><stop offset="1" stop-color="{ACE}" stop-opacity="0"/></radialGradient></defs><circle cx="{x}" cy="{y}" r="{t * 1.1}" fill="url(#g)"/>'))
            im = sumar(im, svg(c), 12)
        elif n == 'relampago':
            c = ''
            for x in (rnd.uniform(0, .18) * W, rnd.uniform(.82, 1) * W):
                y, P = -10, [(x, -10)]
                while y < H * .6: y += rnd.uniform(22, 60); x += rnd.uniform(-46, 46); P.append((x, y))
                q = 'M' + ' L'.join(f'{a:.0f} {b:.0f}' for a, b in P); c += f'<path d="{q}" fill="none" stroke="#e9b8ff" stroke-width="9" stroke-linejoin="round"/><path d="{q}" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>'
            im = sumar(im, svg(c), 14)
        elif n == 'susto':
            x, y = v[0] * W, v[1] * H; c = ''.join(f'<path d="M0 -58 L13 -122 L-13 -122Z" transform="translate({x} {y}) rotate({r})" fill="#ff2b2b" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>' for r in (-34, 0, 34)); q = svg(c); im.paste(q, (0, 0), q)
        elif n == 'velocidad':  # líneas que salen del centro: todo va rapidísimo
            cx, cy = (q * k for q, k in zip(M.get('centro', [.5, .5]), (W, H))); c = ''
            for _ in range(120): a, r0, l, w = rnd.uniform(0, math.tau), rnd.uniform(330, 560), rnd.uniform(200, 620), rnd.uniform(.004, .013); c += f'<path d="M{cx + r0 * math.cos(a):.0f} {cy + r0 * math.sin(a):.0f} L{cx + (r0 + l) * math.cos(a - w):.0f} {cy + (r0 + l) * math.sin(a - w):.0f} L{cx + (r0 + l) * math.cos(a + w):.0f} {cy + (r0 + l) * math.sin(a + w):.0f}Z" fill="{rnd.choice(("#fff", ACE))}" opacity="{rnd.uniform(.25, .8):.2f}"/>'
            im = sumar(im, svg(c), 5)
        elif n == 'explosion':  # bola de luz, humo de color, rayos y pedazos volando
            x, y, t = v[0] * W, v[1] * H, v[2] * H / 2; hu = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(hu)
            for r0, col in ((1.0, '#4a1a5e'), (.85, '#a8262a'), (.68, '#ff6a14'), (.48, '#ffc22e'), (.28, '#fff6cc')):
                for i in range(20): a = i / 20 * math.tau + rnd.uniform(-.1, .1); q = t * r0 * rnd.uniform(.72, 1); k = t * r0 * rnd.uniform(.2, .34); d.ellipse((x + q * math.cos(a) - k, y + q * math.sin(a) - k, x + q * math.cos(a) + k, y + q * math.sin(a) + k), fill=hx(col) + (255,))
                d.ellipse((x - t * r0 * .85, y - t * r0 * .85, x + t * r0 * .85, y + t * r0 * .85), fill=hx(col) + (255,)); hu = hu.filter(ImageFilter.GaussianBlur(4)); d = ImageDraw.Draw(hu)
            im.paste(hu, (0, 0), hu); c = ''
            for i in range(30): a = rnd.uniform(0, math.tau); w = rnd.uniform(.012, .035); l = t * rnd.uniform(1.2, 2.2); c += f'<path d="M{x} {y} L{x + l * math.cos(a - w)} {y + l * math.sin(a - w)} L{x + l * math.cos(a + w)} {y + l * math.sin(a + w)}Z" fill="#ffd98a" opacity="{rnd.uniform(.2, .55):.2f}"/>'
            im = sumar(im, svg(c).filter(ImageFilter.GaussianBlur(2)), 16); c = ''
            for i in range(34): a = rnd.uniform(0, math.tau); q = t * rnd.uniform(.9, 1.9); k = rnd.uniform(4, 17); c += f'<path d="M{-k} {-k * .6} L{k * .8} {-k} L{k} {k * .7} L{-k * .5} {k}Z" transform="translate({x + q * math.cos(a)} {y + q * math.sin(a)}) rotate({rnd.uniform(0, 360)})" fill="#2a1430" stroke="#ff8a2a" stroke-width="2"/>'
            q = svg(c); im.paste(q, (0, 0), q)
        elif n == 'llamas':
            for col, h, o in (('#ff3a10', .34, .8), ('#ff8a14', .25, .9), ('#ffd84a', .15, .95)):
                x, p = -40, f'M-40 {H + 20}'
                while x < W + 40: w = rnd.uniform(46, 96); k = H * h * rnd.uniform(.45, 1.1); p += f' C{x + w * .1} {H - k * .4} {x + w * .7} {H - k * .5} {x + w * .55 + rnd.uniform(-16, 16)} {H - k} C{x + w * .95} {H - k * .6} {x + w * .8} {H - k * .25} {x + w} {H - k * .12}'; x += w
                im = sumar(im, svg(f'<path d="{p} L{W + 40} {H + 20}Z" fill="{col}" opacity="{o}"/>').filter(ImageFilter.GaussianBlur(3)), 14)
        elif n == 'billetes':
            c = ''
            for i in range(26): x, y, k = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(.5, 1.5); c += f'<g transform="translate({x:.0f} {y:.0f}) rotate({rnd.uniform(0, 360):.0f}) skewX({rnd.uniform(-28, 28):.0f}) scale({k:.2f} {k * rnd.uniform(.5, 1):.2f})"><rect x="-42" y="-20" width="84" height="40" rx="4" fill="#3fbf6a" stroke="#0e5a2c" stroke-width="3"/><rect x="-35" y="-14" width="70" height="28" fill="none" stroke="#d8ffe2" stroke-width="2"/><circle r="10" fill="#d8ffe2"/><circle r="5.5" fill="#249a4c"/></g>'
            q = svg(c); im.paste(q, (0, 0), q)
        elif n == 'salpicon':  # corona de agua
            x, y, t = v[0] * W, v[1] * H, v[2] * H / 2; c = '<defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#7fe9ff"/><stop offset="1" stop-color="#1597e0" stop-opacity=".75"/></linearGradient></defs>'
            for i in range(17): a = (i / 16 - .5) * 2.5; l = t * rnd.uniform(.6, 1.15); w = t * .1; bx = x + math.sin(a) * t * .45; ex, ey = x + math.sin(a) * (t * .45 + l * .7), y - math.cos(a) * l; c += f'<path d="M{bx - w} {y + 12} Q{(bx + ex) / 2 - w * .6} {(y + ey) / 2} {ex} {ey} Q{(bx + ex) / 2 + w * .8} {(y + ey) / 2} {bx + w} {y + 12}Z" fill="url(#a)" opacity=".9"/><circle cx="{ex + rnd.uniform(-9, 9)}" cy="{ey - rnd.uniform(8, 34)}" r="{rnd.uniform(4, 12)}" fill="#d8f8ff"/>'
            for i in range(40): a = rnd.uniform(-1.5, 1.5); l = t * rnd.uniform(.4, 1.5); c += f'<circle cx="{x + math.sin(a) * l}" cy="{y - math.cos(a) * l}" r="{rnd.uniform(1.5, 7)}" fill="#e6fbff" opacity="{rnd.uniform(.6, 1):.2f}"/>'
            q = svg(c); im.paste(q, (0, 0), q)
        else: sys.exit('efecto desconocido: ' + n)
    return im


# ---------- letras ----------
COL = {'oro': ('#fff6a8', '#ffcf1f', '#f58a00'), 'blanco': ('#ffffff', '#ffffff', '#cfd9f2'), 'cian': ('#d8fbff', '#2fd6ff', '#0a86e8'), 'rojo': ('#ffb09a', '#ff3a2e', '#b80f1c'), 'verde': ('#eaffb0', '#7be02a', '#2f9a16'), 'morado': ('#f0d0ff', '#b44dff', '#6a16c8'), 'rosa': ('#ffe0f0', '#ff5fb0', '#d0177a')}


def letras(im, t):
    f = ImageFont.truetype(FT, round(t.get('tam', .2) * H)); s = f.size; L = t['t'].split('\n'); d = ImageDraw.Draw(im); an = max(d.textlength(q, font=f) for q in L); mx = W * t.get('ancho', .94)
    if an > mx: f = ImageFont.truetype(FT, int(s * mx / an)); s = f.size; an = mx
    m = s; w, h = int(an + 2 * m), int(len(L) * s * .98 + 2 * m); masc = lambda st: (lambda c: ([ImageDraw.Draw(c).text((w / 2, m + (i + .5) * s * .98), q, font=f, anchor='mm', fill=255, stroke_width=st) for i, q in enumerate(L)], c)[1])(Image.new('L', (w, h)))
    c = Image.new('RGBA', (w, h)); g = max(3, s // 11); p = max(3, s // 12); solo = lambda col, k: (lambda z: (z.putalpha(k), z)[1])(Image.new('RGBA', (w, h), col)); mb = masc(g + max(2, s // 28)); mg = masc(g)
    c.alpha_composite(solo('#0a0414', mb.filter(ImageFilter.GaussianBlur(s / 14)).point(lambda v: int(v * .75))), (0, p + 4))
    for k in range(p, 0, -1): z = solo('#1b0b34', mb); c.alpha_composite(z.crop((0, 0, w, h - k)), (0, k))
    c.alpha_composite(solo('#0d0618', mb)); c.alpha_composite(solo('#4a1f86', mg)) if t.get('color', 'oro') != 'blanco' else None
    a, b, z = (np.array(hx(q), np.float32) for q in COL[t.get('color', 'oro')]); v = (np.arange(h) - m) / (s * .98); y = np.where(v < 0, 0, np.where(v >= len(L), 1, v % 1))[:, None]; gr = np.where(y < .5, a + (b - a) * (y / .5), b + (z - b) * ((y - .5) / .5)); G = Image.fromarray(np.repeat(gr[:, None], w, 1).astype('uint8')).convert('RGBA'); mt = masc(0); G.putalpha(mt); c.alpha_composite(G)
    br = ImageChops.subtract(mt, ImageChops.offset(mt, 0, max(2, s // 40))); c.alpha_composite(solo('#ffffff', br.point(lambda v: int(v * .8)))); c = c.rotate(t.get('giro', 3), Image.BICUBIC, expand=True); c = c.crop(c.getbbox()); q = 14; x, y = round(t.get('x', .5) * W - c.width / 2), round(t.get('y', .16) * H - c.height / 2); x, y = max(q, min(W - q - c.width, x)), max(q, min(H - q - c.height, y)); z = Image.new('RGBA', (W, H)); z.paste(c, (x, y)); im.paste(z, (0, 0), z); return im


def flecha(im, a, b):
    x0, y0, x1, y1 = a[0] * W, a[1] * H, b[0] * W, b[1] * H; mx, my = (x0 + x1) / 2 - (y1 - y0) * .3, (y0 + y1) / 2 + (x1 - x0) * .3; an = math.degrees(math.atan2(y1 - my, x1 - mx)); q = f'<path d="M{x0} {y0} Q{mx} {my} {x1} {y1}" fill="none"/><path d="M26 0 L-14 -24 L-14 24Z" transform="translate({x1} {y1}) rotate({an})"/>'
    z = svg(f'<g stroke="#120820" stroke-width="26" fill="#120820" stroke-linejoin="round" stroke-linecap="round">{q}</g><g stroke="#ffd61f" stroke-width="12" fill="#ffd61f" stroke-linejoin="round" stroke-linecap="round">{q}</g>'); im.paste(z, (0, 0), z); return im


def acabado(im):
    a = np.asarray(im, np.float32) / 255; b = im.resize((W // 4, H // 4)).point(lambda v: max(0, v - 178) * 3).filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BICUBIC); a = 1 - (1 - a) * (1 - np.asarray(b, np.float32) / 255 * .22)
    a = a + .14 * (a * a * (3 - 2 * a) - a); y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; a *= (1 - .2 * np.clip((x * x + y * y) / 2, 0, 1) ** 1.6)[..., None]; return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))


if M.get('base'): im = llenar(Image.open(buscar(M['base'])).convert('RGB'))
else:
    if M.get('fondo') == 'banner':  # cielo, castillo y piso del banner del canal
        b = Image.open(buscar(M.get('banner', AQUI + '/../../../../canal-3d/marca/banner-youtube-2560x1440.jpg'))).convert('RGB'); k = b.width / 2560; im = llenar(b.crop(tuple(int(v * k) for v in (840, 0, 1720, 495))))
    elif M.get('fondo'): im = llenar(Image.open(buscar(M['fondo'])).convert('RGB'))
    else: im = fondo3d()
    im = ImageEnhance.Color(im.filter(ImageFilter.GaussianBlur(M.get('desenfoque', 2.2)))).enhance(1.25); im = Image.blend(im, ImageChops.screen(im, Image.new('RGB', (W, H), hx(M.get('tinte', '#5a2a90')))), M.get('tinteF', .22)); fo = M.get('oscuro', 1.25); im = im.point([round(255 * (v / 255) ** fo) for v in range(256)] * 3); im = efectos(im, False)
    for n, a in enumerate(sorted(M.get('objetos', []) + M.get('actores', []), key=lambda q: not q.get('atras'))): im = poner(im, a, objeto3d(a, n) if 'tipo' in a else actor3d(a, n))
    im = acabado(efectos(im, True)).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
for t in M.get('texto', []): im = letras(im, t)
def precio(im, t):
    """Etiqueta de precio colgada: {t: '$1', x, y, tam (ancho de la imagen), giro}"""
    w = int(W * t.get('tam', .3) * 2); h = int(w * .62); m = w // 8; c = Image.new('RGBA', (w + 2 * m, h + 2 * m)); d = ImageDraw.Draw(c); q = h * .32
    P = [(m, m + h / 2), (m + q, m), (m + w, m), (m + w, m + h), (m + q, m + h)]; d.polygon(P, fill='#ffd81f'); d.line(P + [P[0], P[1]], fill='#2a0c4e', width=w // 26, joint='curve'); r = h * .09; d.ellipse((m + q - r, m + h / 2 - r, m + q + r, m + h / 2 + r), fill='#fff', outline='#2a0c4e', width=w // 60)
    f = ImageFont.truetype(FT, int(h * .78)); d.text((m + w * .6, m + h * .5), t['t'], font=f, fill='#e0203a', anchor='mm', stroke_width=w // 70, stroke_fill='#fff'); c = c.resize((c.width // 2, c.height // 2), Image.LANCZOS).rotate(t.get('giro', 0), Image.BICUBIC, True)
    s = Image.new('RGBA', im.size); p = (int(W * t['x'] - c.width / 2), int(H * t['y'] - c.height / 2)); s.paste(Image.new('RGBA', c.size, (20, 5, 40, 150)), (p[0] + 10, p[1] + 16), c.getchannel('A')); im = Image.alpha_composite(im.convert('RGBA'), s.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(c, (max(0, p[0]), max(0, p[1]))); return im.convert('RGB')
for t in M.get('precios', []): im = precio(im, t)
for t in M.get('etiquetas', []):
    if t.get('flecha'): im = flecha(im, (t['x'], t['y'] + .05), t['flecha'])
    im = letras(im, {'tam': .085, 'giro': 5, 'color': 'oro', **t})
q = 95
while True:  # YouTube pide menos de 2 MB
    im.save(OUT, quality=q)
    if os.path.getsize(OUT) < 1.9e6 or q < 60: break
    q -= 5
im.resize((168, 94) if W > H else (135, 240), Image.LANCZOS).save(os.path.splitext(OUT)[0] + '-chica.jpg', quality=92); print('miniatura:', OUT, os.path.getsize(OUT) // 1024, 'KB', flush=True); os._exit(0)
