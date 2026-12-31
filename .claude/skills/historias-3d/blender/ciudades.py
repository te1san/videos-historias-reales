"""Ciudades y mundos de videojuego: formas limpias, colores vivos, cielos pintados y luces que brillan. Todo propio.
Los actores van en (0,0) sobre la calle, que avanza hacia +Y hasta el lugar principal del fondo."""
from cosas import *
import naturaleza, hogar, escena, mundos
oro_ = naturaleza.oro_


# ---------- materiales de juego ----------
def liso(c, r=.42, brillo=.25):
    """Plástico pintado limpio, con un degradado suave de abajo (más oscuro) a arriba."""
    return material(f'liso{c}{r}', lambda n: pbr(n, n.mezcla(n.rampa(n('SeparateXYZ', n.coord('Generated')).outputs[2], [(0, .32), (.75, 0.)]), rgb(c), n.mezcla(1., rgb(c), rgb('#8a6ab0'), 'MULTIPLY')), r, Coat__Weight=brillo, Coat__Roughness=.15))


def piedra_j(c, c2, e=1., junta=.05):
    """Bloques de piedra grandes y limpios."""
    def f(n):
        s = n('SeparateXYZ', n.coord('Object')); v = n('CombineXYZ', n.math('ADD', s.outputs[0], s.outputs[1]), s.outputs[2], 0.); b = n('TexBrick', Vector=v, Scale=1.1 / e, Color1=rgb(c), Color2=rgb(c2), Mortar=n.mezcla(.55, rgb(c), (0, 0, 0, 1)), Mortar__Size=junta * .5, Mortar__Smooth=.3, Bias=0., Brick__Width=1., Row__Height=.5)
        return pbr(n, b.outputs[0], .6, n.bump(b.outputs[1], -.6, .05))
    return material(f'pj{c}{c2}{e}', f)


def suelo_losas(c, c2, e=1., brillo=.35):
    def f(n):
        b = n('TexBrick', Vector=n.coord('Object'), Scale=.6 / e, Color1=rgb(c), Color2=rgb(c2), Mortar=n.mezcla(.5, rgb(c), (0, 0, 0, 1)), Mortar__Size=.018, Mortar__Smooth=.2, Brick__Width=1., Row__Height=1.); k = n.ruido(n.coord('Object'), .8, 4)
        return pbr(n, n.mezcla(n.math('MULTIPLY', k, .25), b.outputs[0], rgb(c2)), n.math('ADD', brillo, n.math('MULTIPLY', k, .2)), n.bump(b.outputs[1], -.5, .03))
    return material(f'losa{c}{c2}{e}', f)


def cielo_juego(capas, nubes=('#ffffff', '#b8c8ff'), sol=(35, -30, 5, '#fff0d8'), f=1.2, cuanto=.5, estrellas=0, astro=None):
    """Cielo pintado. capas = colores del horizonte al cenit; astro = (azimut, altura, tamaño, color) para luna o sol grande."""
    w = bpy.data.worlds.new('cielo'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N(w.node_tree); d = n('TexCoord').outputs['Generated']; s = n('SeparateXYZ', d); z = n.math('MAXIMUM', s.outputs[2], 0.)
    c = n.rampa(z, [((i / (len(capas) - 1)) ** 1.6 * .8, q) for i, q in enumerate(capas)])
    if estrellas: e = n('TexVoronoi', Vector=d, Scale=120); c = n.mezcla(n.math('MULTIPLY', n.math('LESS_THAN', e.outputs[0], .05), n.rampa(z, [(.08, 0.), (.3, 1.)])), c, (2.5, 2.3, 3, 1))
    if astro:
        a, h, t, q = astro; a, h = math.radians(a), math.radians(h); v = Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h))); k = n('VectorMath', n('VectorMath', d, operation_='NORMALIZE').outputs[0], tuple(v), operation_='DOT_PRODUCT').outputs[1]; r = math.cos(math.radians(t))
        c = n.mezcla(n.math('POWER', n.rampa(k, [(math.cos(math.radians(t * 6)), 0.), (r, 1.)]), 2.2), c, n.mezcla(.72, c, rgb(q))); c = n.mezcla(n.math('GREATER_THAN', k, r), c, tuple(x * 1.5 for x in rgb(q)[:3]) + (1,))
    if cuanto:  # nubes esponjosas de bordes marcados
        dz = n.math('ADD', z, .16); uv = n('CombineXYZ', n.math('DIVIDE', s.outputs[0], dz), n.math('DIVIDE', s.outputs[1], dz), 3.); a = n.ruido(uv, .75, 5, .52, dist=.35); b = n.ruido(n('Mapping', Vector=uv, Location=(.1, .16, 0)).outputs[0], .75, 5, .52, dist=.35); l = .62 - cuanto * .2
        c = n.mezcla(n.math('MULTIPLY', n.rampa(a, [(l, 0.), (l + .05, 1.)]), n.rampa(z, [(.02, 0.), (.1, .95)])), c, n.mezcla(n.rampa(b, [(l - .02, 0.), (l + .13, 1.)]), rgb(nubes[0]), rgb(nubes[1])))
    n.pon(n('OutputWorld').inputs[0], n('Background', Color=c, Strength=f))
    el, az, e, q = sol; l = bpy.data.lights.new('sol', 'SUN'); l.energy = e; l.color = rgb(q)[:3]; l.angle = .03; o = bpy.data.objects.new('sol', l); bpy.context.scene.collection.objects.link(o); el, az = math.radians(el), math.radians(az); o.rotation_euler = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler(); return o


def aire(c, dist, f=.6): bpy.context.scene['juego'] = 1; BRUMA.update(color=rgb(c)[:3], dist=dist, fuerza=f)
def suelo(m, R_=400, z=0): poli([(-R_, -60, z), (R_, -60, z), (R_, R_, z), (-R_, R_, z)], [(0, 1, 2, 3)], m)


# ---------- naturaleza de juego ----------
def copa(p, bolas, c, c2, sem=1):
    """Follaje de juego: bolas mullidas con racimos de hojas y degradado de sombra a luz."""
    q = random.Random(sem); L = []; zs = [b[2] for b in bolas]; z0, z1 = min(zs) - bolas[0][3], max(zs) + bolas[0][3]
    for x, y, z, r in bolas:
        L.append(('o', (x, y, z), (r * .9,) * 3))
        for i in range(34): u = q.uniform(-.75, 1); a = i * 2.4; k = math.sqrt(1 - u * u); L.append(('o', (x + r * k * math.cos(a) * .88, y + r * k * math.sin(a) * .88, z + r * u * .88), (r * q.uniform(.2, .32),) * 3))
    o = fundir(L, bolas[0][3] * .055, 1); o.data.materials.append(material(f'copa{c}{c2}', lambda n: pbr(n, n.mezcla(n.rampa(n.math('ADD', n('SeparateXYZ', n.coord('Generated')).outputs[2], n.math('MULTIPLY', n('SeparateXYZ', n.coord('Normal')).outputs[2], .3)), [(.15, 0.), (.95, 1.)]), rgb(c), rgb(c2)), .6, n.bump(n('TexVoronoi', Vector=n.coord('Object'), Scale=9).outputs[0], -.35, .05), Subsurface__Weight=.15, Subsurface__Radius=(.05, .08, .03)))); o.parent = p.g; return o


def arbol_j(pos, alto=6, c='#1f8a3a', c2='#a8e04a', sem=1, tronco='#7a4a2a'):
    g = vacio('arbol', pos=pos, rot=(0, 0, sem)); p = P(g); q = random.Random(sem); h = alto * .5; r = alto * .24; m = liso(tronco, .7, 0); p.tubo([(0, 0, 0), (.08, .02, h * .4), (0, 0, h), (.05, 0, h * 1.25)], [alto * .062, alto * .04, alto * .034, alto * .02], m, 10); [p.tubo([(math.cos(a) * alto * .1, math.sin(a) * alto * .1, 0), (0, 0, alto * .1)], [alto * .012, alto * .04], m, 8) for a in (0, 1.3, 2.6, 3.9, 5.2)]
    copa(p, [(0, 0, h * 1.38, r)] + [(math.cos(a) * r * .85, math.sin(a) * r * .85, h * 1.16 + q.uniform(-.1, .2) * r, r * q.uniform(.62, .78)) for a in [i * 1.257 for i in range(5)]] + [(q.uniform(-.2, .2) * r, 0, h * 1.38 + r * .75, r * .62)], c, c2, sem); return g


def pino_j(pos, alto=6, nieve=False, c='#12603f', c2='#4fc46a'):
    g = vacio('pino', pos=pos); p = P(g); p.y(alto * .045, alto * .035, alto * .25, liso('#6a4228', .7, 0), (0, 0, alto * .12)); A = 60; w = liso('#f6fbff', .5); m = liso(c2, .55, 0); mb = liso(c, .6, 0)
    for k in range(5):
        z = alto * (.17 + k * .155); R1 = alto * .27 * (1 - k * .17); h = alto * .25; f = lambda i, e: 1 + e * (.16 * abs(math.sin(i / A * math.pi * 9)) - .1); V = [(math.cos(i / A * 6.283) * R1 * t * f(i, e), math.sin(i / A * 6.283) * R1 * t * f(i, e), z + h * (1 - t) ** .85 - e * alto * .02 * abs(math.sin(i / A * math.pi * 9))) for t, e in ((.02, 0), (.3, .2), (.62, .5), (1, 1), (.86, .8)) for i in range(A)]
        F = [(a * A + i, a * A + (i + 1) % A, (a + 1) * A + (i + 1) % A, (a + 1) * A + i) for a in range(4) for i in range(A)]; p.pl(V, F, m if k % 2 else mb, 0, True)
        if nieve: V2 = [(x * .84, y * .84, q + alto * .018) for x, y, q in V[:3 * A]] + [(math.cos(i / A * 6.283) * R1 * .8 * f(i, 1.6), math.sin(i / A * 6.283) * R1 * .8 * f(i, 1.6), z + h * .2) for i in range(A)]; p.pl(V2, [q for q in F if max(q) < 4 * A], w, 0, True)
    return g


def nube(pos, t=3, sem=1, c='#ffffff', c2='#c4d4ff'):
    q = random.Random(sem); g = vacio('nube', pos=pos); L = [('o', (math.cos(i * 2.4) * t * q.uniform(.1, 1), math.sin(i * 2.4) * t * q.uniform(.1, .6), q.uniform(-.05, .32) * t), (t * q.uniform(.28, .48),) * 3) for i in range(16)]; o = fundir(L, t * .045, 6); o.data.materials.append(material(f'nube{c}{c2}', lambda n: pbr(n, n.mezcla(n.rampa(n('SeparateXYZ', n.coord('Generated')).outputs[2], [(.1, 0.), (.7, 1.)]), rgb(c2), rgb(c)), .9, Subsurface__Weight=.5, Subsurface__Radius=(.5, .5, .5), Emission__Color=rgb(c), Emission__Strength=.12))); o.parent = g; return g


def peñasco(pos, r=2, alto=3, c='#5a3f7a', c2='#8a5fae', sem=1, giro=0):
    """Roca tallada en facetas, como en los juegos."""
    me = bpy.data.meshes.new('r'); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1)
    for v in b.verts: k = nz.noise(v.co * 1.4 + V3((sem * 7.1, 0, 0))) * .55 + nz.cell(v.co * 1.8 + V3((sem * 3.7, 0, 0))) * .22; v.co = V3((v.co.x * r, v.co.y * r, v.co.z * alto)) * (1 + k)
    b.to_mesh(me); b.free(); o = objeto('roca', me, material(f'pen{c}{c2}', lambda n: pbr(n, n.mezcla(n.rampa(n('SeparateXYZ', n('NewGeometry').outputs['Normal']).outputs[2], [(.1, 0.), (.75, 1.)]), rgb(c), rgb(c2)), .7, n.bump(n.ruido(n.coord('Object'), 2.2, 4), .3, .1)))); o.location = pos; o.rotation_euler = (0, 0, giro); return o


# ---------- piezas de construcción ----------
def vent(p, x, z, y, w=.8, h=1.2, m=None, marco=None, arco=True):
    """Ventana con luz y marco; arco redondo opcional."""
    m = m or luz('#ffc45a', 4); marco = marco or liso('#fff4dc'); k = 10 if arco else 1
    pts = lambda e: [(-w / 2 - e, -e), (w / 2 + e, -e)] + ([(math.cos(i / k * math.pi) * (w / 2 + e), h - w / 2 + math.sin(i / k * math.pi) * (w / 2 + e)) for i in range(k + 1)] if arco else [(w / 2 + e, h + e), (-w / 2 - e, h + e)])
    for e, mm, d, g in ((.12, marco, 0, .16), (0, m, -.09, .02)): q = pts(e); p.pl([(x + a, y + d, z + b) for a, b in q], [tuple(range(len(q)))], mm, g)
    p.c((.05, .05, h - .05), marco, (x, y - .11, z + h / 2), r=.01); p.c((w, .05, .05), marco, (x, y - .11, z + h * .45), r=.01)


def torre_j(p, x, y, r, h, m, techo, z=0, alm=True, cono=True, bandera='#ff2f5a', ventm=None, seg=40):
    M = liso(techo, .35); p.k([(0, 0), (r * 1.14, 0), (r * 1.12, .35), (r, .7), (r, h - r * .55), (r * 1.28, h), (r * 1.28, h + r * .3), (0, h + r * .3)], m, (x, y, z), seg)
    if alm: [p.c((r * .34, r * .24, r * .4), m, (x + math.cos(a) * r * 1.17, y + math.sin(a) * r * 1.17, z + h + r * .45), (0, 0, a + 1.571), .03) for a in [i / 10 * math.tau for i in range(10)]]
    if cono: H = r * 3.1; p.k([(r * 1.22, 0), (r * .98, H * .12), (r * .52, H * .48), (r * .2, H * .8), (0, H)], M, (x, y, z + h + r * (.55 if alm else .3)), seg); T = z + h + r * .5 + H; p.tubo([(x, y, T - .1), (x, y, T + r * .9)], .04, oro_()); p.e(.1 * max(1, r * .7), oro_(), (x, y, T)); bandera and p.pl([(x, y, T + r * .9), (x + r * .55, y - .05, T + r * .82), (x + r * 1.1, y + .05, T + r * .7), (x + r * .5, y, T + r * .52), (x, y, T + r * .4)], [(0, 1, 2, 3, 4)], liso(bandera), .02)
    for i in range(max(1, int(h // 3.6))): vent(p, x, z + 1.6 + i * 3.2, y - r * 1.0, r * .5, r * .95, ventm)


def techo_curvo(p, w, d, z, h, m, orilla, e=.7):
    """Techo oriental de puntas levantadas."""
    K = 12; vs = []
    for t in [i / K for i in range(K + 1)]:
        a, b = (w / 2 + e) * (1 - t) + w * .12 * t, (d / 2 + e) * (1 - t) + .02 * t; zz = z + h * t ** 1.7
        for s in range(4 * K): f = s / K; i = int(f); u = (f - i) * 2 - 1; x, y = [(u * a, -b), (a, u * b), (-u * a, b), (-a, -u * b)][i]; vs.append((x, y, zz + (1 - t) ** 3 * abs(u) ** 4 * h * .42))
    S = 4 * K; p.pl(vs, [(a * S + i, a * S + (i + 1) % S, (a + 1) * S + (i + 1) % S, (a + 1) * S + i) for a in range(K) for i in range(S)] + [tuple(K * S + i for i in range(S))], m, .12, True); p.tubo([vs[i] for i in range(S)] + [vs[0]], .07, orilla, 8); p.tubo([(-w * .16, 0, z + h + .06), (w * .16, 0, z + h + .06)], .12, orilla)


def farolillo(p, pos, r=.22, c='#ff8a3a', e=5): x, y, z = pos; p.k([(r * .45, -r * .95), (r * .92, -r * .55), (r, 0), (r * .92, r * .55), (r * .45, r * .95)], material(f'farolillo{c}{e}', lambda n: n('AddShader', pbr(n, c, .6), n('Emission', n.mezcla(n.rampa(n('SeparateXYZ', n.coord('Generated')).outputs[2], [(.1, 0.), (.45, 1.), (.9, .2)]), rgb(c), rgb('#fff0b0')), e))), (x, y, z), 20); [p.y(r * .47, r * .47, r * .12, liso('#2a1420'), (x, y, z + s * r), seg=16) for s in (-1, 1)]


def cuerda(a, b, n, f, cae=.5):
    a, b = V3(a), V3(b); g = vacio('cuerda'); p = P(g); L = [a.lerp(b, t) - V3((0, 0, cae * 4 * t * (1 - t))) for t in [i / 24 for i in range(25)]]; p.tubo(L, .012, liso('#3a2030'), 5); [f(p, L[int((i + .5) / n * 24)], i) for i in range(n)]


def poner_calle(vars_, x, y0, y1, giro=True, hueco=.3, sem=1):
    """Repite edificios a los dos lados de la calle. vars_ = [(grupo, ancho)] armados con el frente hacia -Y."""
    q = random.Random(sem); usados = set()
    for s in (-1, 1):
        y, k = y0, q.randrange(len(vars_))
        while y < y1:
            g, w = vars_[k % len(vars_)]; pos = (s * x, y + w / 2, 0); a = s * -math.pi / 2
            if id(g) in usados: mundos.copiar(g, pos, a)
            else: g.location = pos; g.rotation_euler.z = a; usados.add(id(g))
            y += w + hueco; k += 1


# ---------- 1. gran ciudad ----------
def rascacielos_j(w, d, pisos, c, v='#2f9fff', luzc=None, forma=0, letrero=None, noche=False):
    g = vacio('torre'); p = P(g); H = 3.2; h = pisos * H; m = liso(c); W_ = liso('#ffffff'); vid = material(f'vidj{v}{noche}', lambda n: pbr(n, n.mezcla(n.rampa(n('SeparateXYZ', n.coord('Generated')).outputs[2], [(0, 0.), (1, 1.)]), n.mezcla(.45, rgb(v), (0, 0, .05, 1)), n.mezcla(.35, rgb(v), (1, 1, 1, 1))), .08, Coat__Weight=1., Emission__Color=rgb('#ffcf6a' if noche else v), Emission__Strength=.9 if noche else .06)); f = -d / 2
    p.b((w, d, h), vid, (0, 0, h / 2 + 3.6), n=.1, seg=36); [p.b((w + .24, d + .24, .8), m, (0, 0, 3.6 + i * H + .4), n=.1, seg=36) for i in range(pisos + 1)]
    if forma == 0: [p.c((.5, .4, h + 1), m, (x, f - .02, h / 2 + 3.6), r=.12) for x in [-w / 2 + .5 + i * (w - 1) / max(2, int(w / 2.6)) for i in range(max(2, int(w / 2.6)) + 1)]]
    elif forma == 1: [(p.b((w * .72, 1.5, .22), W_, (0, f - .6, 3.7 + i * H), n=.3), p.c((w * .7, .05, .8), claro('#c8f0ff', .2), (0, f - 1.3, 4.2 + i * H), r=.02), p.c((w * .72, .07, .06), W_, (0, f - 1.3, 4.62 + i * H))) for i in range(1, pisos)]; [p.sub('maceta', (s * w * .28, f - .8, 3.82 + i * H), i, .8, color=c) for i in range(1, min(4, pisos)) for s in (-1, 1)]
    p.b((w + .5, d + .5, 3.6), m, (0, 0, 1.8), n=.12, seg=36); p.c((w * .8, .1, 2.4), luz('#ffd98a', 2.2) if noche else plastico('#3a5a7a', .06), (0, f - .3, 1.5), r=.1); [p.c((.12, .16, 2.5), W_, (x, f - .33, 1.5), r=.03) for x in [-w * .4 + i * w * .2 for i in range(5)]]; p.b((w + .9, 1.3, .3), liso(luzc or v), (0, f - .65, 3.15), n=.35)
    p.b((w * .6, d * .6, 1.6), W_, (0, 0, h + 5), n=.14); luzc and p.b((w + .4, d + .4, .16), luz(luzc, 9), (0, 0, h + 4.6), n=.1, seg=36)
    if letrero: p.b((w * .9, .35, 1.5), liso('#1a1440'), (0, f - .55, 5.3), n=.2); p.letra(' '.join(letrero), luz(luzc or '#ffd23f', 7), (0, f - .78, 4.98), min(1.0, w * 1.05 / len(letrero)), prof=.02); p.b((w * .94, .25, 1.62), luz(luzc or '#ffd23f', 5), (0, f - .46, 5.3), n=.2)
    return g


def metropoli(hora='atardecer', **k):
    n = hora == 'noche'; cap = {'dia': ['#d8f4ff', '#6fd0ff', '#2f9bff', '#1f5ff0'], 'atardecer': ['#ffd45a', '#ff8a4a', '#ff4f8a', '#8a3fd0', '#3a2a9a'], 'noche': ['#ff4fa0', '#7a2fc0', '#2a1a7a', '#0f0a3a']}[hora]; aire(cap[1 if not n else 1], 260 if hora == 'dia' else 200, .55)
    cielo_juego(cap, {'dia': ('#ffffff', '#a8c8ff'), 'atardecer': ('#ffe0a0', '#d04f9a'), 'noche': ('#8a4fd0', '#3a1f80')}[hora], {'dia': (48, -35, 5.5, '#fff2dc'), 'atardecer': (24, -48, 5, '#ffc890'), 'noche': (40, -30, 1.2, '#a8a0ff')}[hora], 1.15, .5, n, (12, 16, 5, '#fff0b0') if hora == 'atardecer' else (16, 30, 4, '#fff6d8') if n else None)
    suelo(liso('#4a4f6a', .5, .3)); a = suelo_losas('#c9cde0', '#b4b9d4', .7); W_ = liso('#ffffff', .4)
    for s in (-1, 1): caja((9, 160, .2), a, (s * 10.4, 64, .1), r=.05); caja((.3, 160, .26), W_, (s * 5.8, 64, .13), r=.06); caja((.12, 160, .012), liso('#ffd23f'), (s * 5.2, 64, .006), r=0)
    [caja((.22, 2.6, .012), W_, (0, 8 + i * 5.4, .006), r=0) for i in range(26)]; [caja((.75, 3.0, .012), W_, (-4.6 + i * 1.32, 4.4, .006), r=0) for i in range(8)]
    V_ = [(rascacielos_j(9, 9, 6, '#ff7a4a', '#2f9fff', '#ffd23f', 0, 'PIZZA', n), 9), (rascacielos_j(8, 9, 9, '#f6f2ff', '#4a7aff', '#ff4fa0', 1, 'JUEGOS', n), 8), (rascacielos_j(9, 9, 7, '#38c4b8', '#2f7fff', '#7affd0', 0, 'CAFÉ', n), 9), (rascacielos_j(7.4, 9, 11, '#7a5ae0', '#4fb8ff', '#ffb43f', 1, 'CINE', n), 7.4), (rascacielos_j(9, 9, 5, '#ffc23a', '#3f8fff', '#ff5a3a', 0, 'TACOS', n), 9)]; poner_calle(V_, 14.6, 5.5, 74, sem=3)
    L = [rascacielos_j(14, 14, 24, '#f4f0ff', '#3f9fff', '#ff4fa0', 0, None, n), rascacielos_j(12, 12, 32, '#5a6af0', '#5fc8ff', '#7affd0', 1, None, n), rascacielos_j(16, 14, 18, '#ff9a5a', '#4a8aff', '#ffd23f', 0, None, n)]
    for i, (g, x, y) in enumerate(((L[0], -19, 94), (L[1], 0, 122), (L[2], 21, 96))): g.location = (x, y, 0)
    q = random.Random(4); [mundos.copiar(L[i % 3], (s * q.uniform(30, 100), q.uniform(60, 190), -6), i * .4, q.uniform(.8, 1.3)) for i in range(9) for s in (-1, 1)]
    A = [arbol_j((-7.2, 8, .2), 4.4, sem=1), arbol_j((7.2, 13, .2), 4.7, '#148a5a', '#8af07a', 2)]; [mundos.copiar(A[i % 2], (s * 7.2, 8 + i * 9.5 + (s > 0) * 5, .2), i * 1.7, 1) for s in (-1, 1) for i in range(1, 7)]
    f = vacio('far', pos=(-6.6, 3.2, .2)); p = P(f); mf = liso('#2a2f5a'); p.tubo([(0, 0, 0), (0, 0, 3.7), (.3, 0, 4.2), (.95, 0, 4.25)], [.1, .06, .055, .05], mf); p.b((.7, .34, .18), mf, (1.1, 0, 4.24), n=.4); p.b((.58, .26, .1), luz('#fff0b0', 14 if n else 6), (1.1, 0, 4.13), n=.4); [mundos.copiar(f, (s * 6.6, 3.2 + i * 11, .2), 0 if s < 0 else math.pi) for s in (-1, 1) for i in range(6) if i or s > 0]
    import objetos; [objetos.auto((x, y, 0), g, m, c, noche=n) for x, y, g, m, c in ((-3.2, 13, math.pi / 2, 'deportivo', '#ff1f3a'), (3.0, 20, -math.pi / 2, 'clasico', '#ffc81f'), (-3.1, 33, math.pi / 2, 'sedan', '#2f9fff'))]
    return dict(suelo=0, centro=(0, 0))


# ---------- 2. reino ----------
def casa_reino(w=5, h=5.4, c='#fff0d2', techo='#ff5a4a', sem=1, nieve=False, piso2=True):
    q = random.Random(sem); g = vacio('casita'); p = P(g); d = 5.2; f = -d / 2; m = liso(c, .7, 0); b = liso('#7a4426', .6, 0); s1 = piedra_j('#a8a0c0', '#8f86ac', .8); lz = luz('#ffc45a', 4.5); p.c((w, d, h), m, (0, 0, h / 2), r=.08); p.c((w + .2, d + .2, 1.0), s1, (0, 0, .5), r=.08); H = w * .78; M = liso(techo, .5)
    if piso2: p.c((w + .5, d + .5, h * .48), m, (0, 0, h * .76), r=.08); f -= .25
    y = f - .03; [p.c((.24, .14, h * .5), b, (x, y, h * .76), r=.04) for x in (-w / 2 - .1, -w / 6, w / 6, w / 2 + .1)]; [p.c((w + .55, .16, .24), b, (0, y, z), r=.04) for z in (h * .53, h - .05)]; [p.c((.2, .12, h * .5), b, (s * w * .33, y, h * .76), (0, s * .55, 0), .04) for s in (-1, 1)]
    for s in (-1, 1):  # techo empinado de tejas de juego
        F, C = 7, 9; L = math.hypot(w / 2 + .75, H * (1 + 1.5 / w)); an = math.atan2(H, w / 2); a = V3((s * math.cos(an), 0, -math.sin(an))); nn = V3((s * math.sin(an), 0, math.cos(an))); D = d + 1.5
        for i in range(F): c0 = V3((0, 0, h + H)) + a * (L * (i + .5) / F) + nn * .1; p.c((L / F * 1.16, D, .13), M if i % 2 else liso(techo, .42), c0, (0, s * an if s > 0 else -an + 0, 0), .05)
    p.pl([(-w / 2 - .2, f + .04, h), (w / 2 + .2, f + .04, h), (0, f + .04, h + H * .96)], [(0, 1, 2)], m, .06); p.pl([(-w / 2, d / 2, h), (w / 2, d / 2, h), (0, d / 2, h + H * .96)], [(0, 1, 2)], m, .06); p.tubo([(0, -d / 2 - .85, h + H + .16), (0, d / 2 + .8, h + H + .16)], .17, b, 10)
    vent(p, 0, h + H * .22, f - .02, .8, 1.2, lz); [vent(p, s * w * .24, h * .6, y - .06, .85, 1.25, lz) for s in (-1, 1)]; y0 = -d / 2 - .1; [vent(p, w * .27, 1.35, y0 - .02, 1.1, 1.2, lz), p.c((1.25, .2, 2.1), b, (-w * .22, y0, 1.05), r=.08), p.c((1.0, .24, 1.9), liso(('#2f8fe0', '#ff7a2f', '#3fae5a')[sem % 3]), (-w * .22, y0 - .03, .97), r=.1), p.e(.07, oro_(), (-w * .22 + .35, y0 - .18, 1.0))]; p.c((1.3, .4, .28), b, (w * .27, y0 - .25, 1.12), r=.05); [p.sub('flor', (w * .27 - .5 + i * .2, y0 - .25, 1.22), i, 1.4, color=('#ff4f9a', '#ffd23f', '#ff7a3a')[i % 3], tallo=.1) for i in range(6)]
    p.c((.8, .8, 2), s1, (w * .28, .8, h + H * .85), r=.06); return g


def reino(hora='dia', **k):
    n = hora == 'noche'; cap = {'dia': ['#fff4d8', '#a8ecff', '#4fb4ff', '#2f6ff5'], 'atardecer': ['#ffe07a', '#ff9a5a', '#ff5f9a', '#7a4fe0', '#3a3ac0'], 'noche': ['#7a5aff', '#3a2fae', '#1a1660', '#0a0830']}[hora]; aire(cap[1], 230, .55)
    cielo_juego(cap, {'dia': ('#ffffff', '#b0c4ff'), 'atardecer': ('#fff0b8', '#e0609a'), 'noche': ('#6a5ad0', '#2a2070')}[hora], (44, -38, 5.4, '#fff0d4') if hora == 'dia' else (22, -45, 5, '#ffc890') if not n else (40, -30, 1.3, '#b0b0ff'), 1.15, .55, n, None if hora == 'dia' else (-14, 26, 4.5, '#fff0b8'))
    suelo(liso('#5fc84a', .8, 0)); caja((10, 90, .1), suelo_losas('#e8cfa0', '#d4b484', .55, .6), (0, 38, .0), r=.04); [caja((.5, 90, .24), piedra_j('#c8c0dc', '#b0a6cc'), (s * 5.1, 38, .05), r=.1) for s in (-1, 1)]
    V_ = [(casa_reino(5, 5.4, '#fff0d2', '#ff5a4a', 1), 5.6), (casa_reino(4.6, 6, '#ffe0c8', '#3f7af0', 2), 5.2), (casa_reino(5.4, 5, '#f4f0ff', '#8a4fe0', 3), 6), (casa_reino(4.8, 5.8, '#fff4dc', '#ff9a2f', 4), 5.4), (casa_reino(5, 5.2, '#e8fff0', '#1fae9a', 5), 5.6)]; poner_calle(V_, 9.4, 3.5, 46, hueco=.5, sem=2)
    p = P(vacio('castillo', pos=(0, 62, 3))); m = piedra_j('#f2ecff', '#ddd2f6', 2.2); T = '#4a5af0'; peñasco((0, 68, -1), 34, 6, '#6a9a4a', '#7ad05a', 4)
    p.c((26, 12, 11), m, (0, 6, 5.5), r=.1); p.c((14, 10, 20), m, (0, 9, 10), r=.1); [p.c((1.1, .8, 1.1), m, (-12.4 + i * 1.9, .2, 11.5), r=.08) for i in range(14)]; [torre_j(p, x, y, r, h, m, c) for x, y, r, h, c in ((-13, 0, 2.6, 14, T), (13, 0, 2.6, 14, T), (-7, 4, 2.2, 21, '#ff5a8a'), (7, 4, 2.2, 21, '#ff5a8a'), (0, 9, 3.4, 30, T), (-20, 5, 2, 9, '#ff5a8a'), (20, 5, 2, 9, '#ff5a8a'))]
    vent(p, 0, 0, -.1, 5, 7.4, liso('#5a3018'), piedra_j('#c8b8ea', '#b4a2dc')); [p.c((.14, .2, 6), oro_(), (x, -.25, 3), r=.04) for x in (-1.5, 1.5)]; vent(p, 0, 12, 3.9, 3, 4.6, luz('#7ad8ff', 3)); [p.pl([(x - .8, -.35, 9.5), (x + .8, -.35, 9.5), (x + .8, -.4, 4.4), (x, -.4, 3.6), (x - .8, -.4, 4.4)], [(0, 1, 2, 3, 4)], liso('#ff2f5a'), .04) for x in (-7, 7)]
    A = [arbol_j((-6.4, 6, 0), 4.2, sem=4), arbol_j((6.6, 9, 0), 4.4, '#ff6fa8', '#ffd0e4', 5)]; [mundos.copiar(A[i % 2], (s * 6.5, 6 + i * 11 + (s > 0) * 5, 0), i, .95) for s in (-1, 1) for i in range(1, 4)]
    [cuerda((-7, 9 + i * 7, 6.4), (7, 11 + i * 7, 6.4), 13, lambda p, c, j: p.pl([(c.x - .28, c.y, c.z), (c.x + .28, c.y, c.z), (c.x, c.y - .06, c.z - .62)], [(0, 1, 2)], liso(('#ff3f5a', '#ffd23f', '#3fae5a', '#3f8fff', '#c05aff')[j % 5]), .015), 1.0) for i in range(4)]; q = random.Random(5); [peñasco((s * q.uniform(45, 120), q.uniform(90, 200), -4), q.uniform(16, 34), q.uniform(16, 44), '#4a7ac0', '#a0d0ff', i) for i in range(6) for s in (-1, 1)]
    return dict(suelo=.05, centro=(0, 0))


# ---------- 3. festival de faroles ----------
def puesto(c='#ff3f5a', c2='#fff0dc', cosa_='fresa', w=3.2):
    g = vacio('puesto'); p = P(g); b = liso('#8a3a24', .5); p.c((w, 1.3, 1.0), b, (0, 0, .5), r=.06); p.c((w + .3, 1.6, .12), liso('#c8703a'), (0, 0, 1.06), r=.05); [p.c((.14, .14, 3.0), b, (s * w * .48, y, 1.5), r=.03) for s in (-1, 1) for y in (-.65, .65)]; n = 8
    for i in range(n): x = -w / 2 - .3 + i * (w + .6) / n; d = (w + .6) / n; p.pl([(x, .9, 3.5), (x + d, .9, 3.5), (x + d, -1.3, 2.75), (x, -1.3, 2.75), (x, -1.33, 2.5), (x + d / 2, -1.35, 2.36), (x + d, -1.33, 2.5)], [(0, 1, 2, 3), (3, 2, 6, 5, 4)], liso((c, c2)[i % 2], .6, 0), .04)
    [p.sub(cosa_, (-w * .4 + i * w * .114, -.35 + j * .33, 1.12), i, 5 if cosa_ == 'fresa' else 2.6) for i in range(8) for j in range(3)]; [farolillo(p, (s * w * .4, -1.0, 2.2), .22, '#ffb03a', 6) for s in (-1, 1)]; p.luz((0, -.2, 2.3), 55, '#ffb060', .3); return g


def casa_oriental(w=6, pisos=2, c='#a8243a', techo='#2a3a7a', sem=1):
    g = vacio('casaor'); p = P(g); d = 6; R_ = liso(c); m = liso('#ffe8c8', .7, 0); M = liso(techo, .4); o = oro_()
    for k in range(pisos):
        s = 1 - k * .2; z = .5 + k * 4.4; W_, D = w * s, d * s; p.c((W_ - .4, D - .4, 3.2), m, (0, 0, z + 1.6), r=.04); [p.y(.17, .17, 3.3, R_, (x, -D / 2, z + 1.6), seg=18) for x in [-W_ / 2 + i * W_ / 4 for i in range(5)]]; p.c((W_ + .3, .22, .3), R_, (0, -D / 2, z + 3.1), r=.04); p.c((W_ + .3, .2, .5), R_, (0, -D / 2, z + .25), r=.04)
        for i in range(4): x = -W_ / 2 + (i + .5) * W_ / 4; p.c((W_ / 4 - .5, .06, 2.2), luz('#ffb84a', 3.2), (x, -D / 2 + .16, z + 1.65), r=0); [p.c((.05, .08, 2.2), R_, (x + e * (W_ / 4 - .5) / 3.2, -D / 2 + .1, z + 1.65), r=0) for e in (-1, 0, 1)]; [p.c((W_ / 4 - .5, .08, .05), R_, (x, -D / 2 + .1, z + 1.0 + e * .65), r=0) for e in range(3)]
        techo_curvo(p, W_ + .6, D + .6, z + 3.4, 1.7 if k < pisos - 1 else 2.6, M, o); [farolillo(p, (e * (W_ / 2 + .5), -D / 2 - .7, z + 2.6), .3, '#ff5a2f', 6) for e in (-1, 1)]
    p.c((w + 1, d + 1, .5), liso('#8a7aa8', .7), (0, 0, .25), r=.06); return g


def festival(hora='noche', **k):
    aire('#5a2a9a', 170, .6); cielo_juego(['#ff7ab0', '#a03fc8', '#3f22a0', '#17125a', '#0a0a34'], ('#7a4ad0', '#2f1f84'), (42, -30, 1.5, '#b8b0ff'), 1.1, .42, 1, (13, 24, 5.5, '#fff0c0')); suelo(suelo_losas('#4a4384', '#3c366e', .8, .3)); caja((8, 90, .08), suelo_losas('#7a6ac0', '#6a5ab0', .6, .22), (0, 38, 0), r=.03)
    V_ = [(casa_oriental(6.4, 2, '#d0263a', '#2f3f9a', 1), 8.6), (casa_oriental(5.6, 3, '#e0403a', '#1f7a7a', 2), 7.8), (casa_oriental(6.4, 1, '#c82a5a', '#5a2f9a', 3), 8.6)]; poner_calle(V_, 12.5, 6, 52, sem=5)
    Q = [(puesto('#ff3f5a', '#fff0dc', 'fresa'), 4.2), (puesto('#2f9fff', '#fff0dc', 'dona'), 4.2), (puesto('#ffb52f', '#fff0dc', 'manzana'), 4.2)]; poner_calle(Q, 6.0, 4.2, 40, hueco=2.6, sem=6)
    p = P(vacio('pagoda', pos=(0, 66, 0))); o = oro_(); p.c((20, 20, 2), piedra_j('#8a7ac8', '#7868b8', 2), (0, 0, 1), r=.1)
    for i in range(5): w = 14 - i * 2.1; z = 2 + i * 5.2; p.c((w * .8, w * .8, 3.6), luz('#ffab3f', 1.6), (0, 0, z + 1.8), r=0); [p.y(.3, .3, 3.7, liso('#e0263a'), (-w * .42 + j * w * .84 / 6, -w * .42, z + 1.85), seg=16) for j in range(7)]; p.c((w * .9, .3, .5), liso('#e0263a'), (0, -w * .43, z + .4)); techo_curvo(p, w, w, z + 3.6, 2.2 if i < 4 else 4.5, liso('#2a4ab0', .4), o, 1.3)
    p.k([(.5, 0), (.25, 1), (.5, 1.4), (.2, 1.9), (.34, 2.4), (0, 4)], o, (0, 0, 31.5)); t = P(vacio('torii', pos=(0, 22, 0))); r = liso('#ff2f3a', .3); [t.y(.42, .36, 8, r, (s * 4.2, 0, 4)) for s in (-1, 1)]; [t.y(.5, .5, .8, liso('#1a1430'), (s * 4.2, 0, .4)) for s in (-1, 1)]; t.c((11, .5, .6), r, (0, 0, 6.4), r=.05); t.tubo([(x, 0, 8.2 + (x / 6.4) ** 4 * .9) for x in [-6.4 + i * .8 for i in range(17)]], .42, r, 14); t.tubo([(x, 0, 8.7 + (x / 6.7) ** 4 * .95) for x in [-6.7 + i * .8375 for i in range(17)]], .26, liso('#1a1430'), 12); t.c((1.3, .4, 1.5), o, (0, -.1, 7.2), r=.05)
    [cuerda((-5.6, 5 + i * 5, 5.4), (5.6, 6.5 + i * 5, 5.4), 9, lambda p, c, j: farolillo(p, (c.x, c.y, c.z - .32), .27, ('#ff4f3a', '#ffa62f', '#ff4f9a')[j % 3], 6), .9) for i in range(7)]; g = vacio('fl', pos=(0, 40, 24)); farolillo(P(g), (0, 0, 0), .55, '#ffa03a', 9); q = random.Random(8)
    for i in range(210): y = q.uniform(14, 150); mundos.copiar(g, (q.uniform(-.75, .75) * (y + 8), y, q.uniform(6, 14) + y * q.uniform(.05, .5)), q.random() * 6, q.uniform(.55, 1.1))
    [bpy.context.scene.collection.objects.link(z) for z in [bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')) for _ in range(5)]]; E = [o_ for o_ in bpy.context.scene.objects if o_.type == 'LIGHT' and o_.name.startswith('l') and o_.parent is None]
    for i, o_ in enumerate(E[-5:]): o_.data.energy = 420; o_.data.color = rgb('#ff9a4a')[:3]; o_.data.shadow_soft_size = .8; o_.location = ((-1) ** i * 2.4, 1 + i * 8, 4.6)
    C = [arbol_j((-8.6, 3.4, 0), 5.2, '#d03a80', '#ffa8d4', 3, '#4a2a3a')]; [mundos.copiar(C[0], (x, y, 0), y, z) for x, y, z in ((9, 13, 1), (-9, 24, 1.1), (9, 35, 1), (-9, 45, 1.1))]; [peñasco((s * q.uniform(40, 110), q.uniform(100, 180), -5), q.uniform(18, 34), q.uniform(24, 60), '#3a1f7a', '#7a3fc0', i) for i in range(6) for s in (-1, 1)]
    return dict(suelo=.04, centro=(0, 0))


# ---------- 4. ciudad del cielo ----------
def columna_j(p, x, y, h, r=.5, z=0): w = marmol('#ffffff', '#d8dcf4'); o = oro_(); p.c((r * 2.8, r * 2.8, .35), w, (x, y, z + .17), r=.05); p.k([(r * 1.25, .35), (r * 1.3, .5), (r * 1.05, .7), (r, .9), (r * .88, h - 1), (r, h - .8), (r * 1.3, h - .5), (0, h - .5)], w, (x, y, z), 32); [p.t(r * 1.12, .07, o, (x, y, z + q)) for q in (.72, h - .85)]; p.c((r * 3, r * 3, .5), w, (x, y, z + h - .25), r=.06)


def templo(w=9, h=6, n=4):
    g = vacio('templo'); p = P(g); m = marmol('#ffffff', '#d4daf6'); o = oro_(); [p.c((w + 2 - i * .5, 8 - i * .5, .3), m, (0, 0, .15 + i * .3), r=.04) for i in range(3)]; [columna_j(p, -w / 2 + .6 + i * (w - 1.2) / (n - 1), -2.8, h, .42, .9) for i in range(n)]; p.c((w - 1, 5, h - .4), liso('#cfe4ff', .5), (0, .6, .9 + h / 2)); vent(p, 0, .9, -2.0, 2.2, 3.8, luz('#ffe08a', 3), o); p.c((w + .6, 6.8, .9), m, (0, 0, h + 1.35), r=.06); p.c((w + .8, 7, .16), o, (0, 0, h + 1.86), r=.03); p.pl([(-w / 2 - .5, -3.4, h + 1.9), (w / 2 + .5, -3.4, h + 1.9), (0, -3.4, h + 4.4)], [(0, 1, 2)], m, .5); p.tubo([(-w / 2 - .6, -3.75, h + 1.95), (0, -3.75, h + 4.55), (w / 2 + .6, -3.75, h + 1.95)], .13, o); p.e(.6, o, (0, -3.7, h + 2.9), (1, .3, 1)); [p.pl([(s * (w / 2 + .5), -3.4, h + 1.9), (0, -3.4, h + 4.4), (0, 3.4, h + 4.4), (s * (w / 2 + .5), 3.4, h + 1.9)], [(0, 1, 2, 3)], liso('#5aa8ff', .4), .15) for s in (-1, 1)]; return g


def cielo(hora='dia', **k):
    cap = {'dia': ['#fff6e0', '#c8f0ff', '#7ac8ff', '#4a8aff', '#5a5af0'], 'atardecer': ['#fff0a8', '#ffb87a', '#ff8ab0', '#b07aff', '#5a5ae0'], 'noche': ['#c08aff', '#6a4ae0', '#2f2aa0', '#14125a']}[hora]; n = hora == 'noche'; aire(cap[0 if not n else 1], 190, .6); cielo_juego(cap, ('#ffffff', '#d0c8ff') if not n else ('#a08aff', '#4a3ab0'), (46, -36, 5.2, '#fff0d0') if not n else (45, -30, 1.8, '#c8c0ff'), 1.25, .6, n, (0, 20, 6, '#fff6c0'))
    m = suelo_losas('#ffffff', '#e8ecff', 1.1, .12); o = oro_(); poli([(-400, -80, -7), (400, -80, -7), (400, 400, -7), (-400, 400, -7)], [(0, 1, 2, 3)], liso('#ffffff' if not n else '#8a7ae0', .9, 0)); caja((11, 74, 1.2), m, (0, 28, -.6), r=.15); caja((4, 74, .03), liso('#3f6af0', .7, 0), (0, 28, .012), r=0); [caja((.22, 74, .035), o, (s * 2.1, 28, .014), r=0) for s in (-1, 1)]; [caja((.5, 74, .4), marmol('#ffffff', '#d4daf6'), (s * 5.4, 28, .1), r=.08) for s in (-1, 1)]
    c = vacio('col', pos=(-4.9, 5, .1)); columna_j(P(c), 0, 0, 6.2, .42); q = P(c); q.e(.55, luz('#ffe08a', 5), (0, 0, 6.75)); q.t(.7, .06, o, (0, 0, 6.75), (.4, 0, 0)); [mundos.copiar(c, (s * 4.9, 5 + i * 6.5, .1), 0) for s in (-1, 1) for i in range(9) if i or s > 0]
    T_ = templo(); T_.location = (-14, 20, -1); T_.rotation_euler.z = math.pi / 2; [mundos.copiar(T_, (s * 15, y, z), s * -math.pi / 2, e) for s, y, z, e in ((1, 14, -2, 1), (-1, 40, 0, 1.2), (1, 34, 1, 1.25), (1, 58, 3, 1.4), (-1, 62, 4, 1.4))]
    p = P(vacio('palacio', pos=(0, 74, 0))); w = marmol('#ffffff', '#d8dcf8'); p.c((26, 14, 13), w, (0, 4, 6.5), r=.1); [columna_j(p, -11 + i * 2.75, -4.4, 12, .8) for i in range(9)]; p.c((28, 17, 1.6), w, (0, 3.5, 12.9), r=.1); p.c((28.4, 17.4, .3), o, (0, 3.5, 13.8), r=.05); vent(p, 0, 0, -3.4, 5, 9, luz('#fff0b0', 6), o); p.k([(8, 0), (8.2, .5), (7.8, 1.2), (7.2, 5), (5, 8.6), (2, 10.4), (.5, 10.9), (.5, 12), (0, 14)], liso('#4a9aff', .25), (0, 4, 13.9), 56); p.t(8.1, .3, o, (0, 4, 14.4)); [torre_j(p, x, 2, 2, h, w, '#ffc83f', alm=False, ventm=luz('#8ae0ff', 4), bandera='#ffffff') for x, h in ((-15, 18), (15, 18), (-21, 11), (21, 11))]
    N_ = [nube((-9, 6, -2.2), 4, i, '#ffffff', '#c4d0ff') for i in (1, 2, 3)]; q = random.Random(2); N_[1].location = (10, 9, -2.4); N_[2].location = (-13, 30, -3); [mundos.copiar(N_[i % 3], (s * q.uniform(9, 14) if i < 7 else s * q.uniform(24, 120), i * 9 if i < 7 else q.uniform(30, 190), q.uniform(-3.6, -2) if i < 7 else q.uniform(-7, 26)), q.random() * 6, q.uniform(.8, 1.3) if i < 7 else q.uniform(1.5, 3.6)) for i in range(24) for s in (-1, 1)]
    F = vacio('maceton', pos=(-3.9, 3.4, 0)); f = P(F); f.k([(0, 0), (.4, 0), (.5, .1), (.32, .3), (.6, .8), (.66, .95), (.5, .95), (0, .85)], w); copa(f, [(0, 0, 1.25, .55)], '#3fae5a', '#a8f08a', 3); r = random.Random(4); [f.sub('flor', (math.cos(a) * math.sqrt(1 - u * u) * .56, math.sin(a) * math.sqrt(1 - u * u) * .56, 1.25 + u * .56), a, 1.5, color=('#ffffff', '#ff9ac8', '#ffe07a')[i % 3], tallo=0) for i in range(34) for a, u in [(i * 2.4, r.uniform(-.1, .95))]]; [mundos.copiar(F, (s * 3.9, 3.4 + i * 6.5, 0), i) for s in (-1, 1) for i in range(7) if i or s > 0]
    return dict(suelo=.03, centro=(0, 0))


# ---------- 5. inframundo ----------
def inframundo(hora='noche', **k):
    aire('#ff5a3a', 150, .6); cielo_juego(['#ffd03a', '#ff7a2a', '#ff3a4a', '#8a1f7a', '#2a1050'], ('#ff9a3a', '#6a1f6a'), (26, -40, 3.6, '#ffb088'), 1.1, .8, 0, None); lava = material('lava', lambda n: n('Emission', n.rampa(n.ruido(n.coord('Object'), .35, 6, .6, dist=1.2), [(.3, '#ff2a0a'), (.5, '#ff8a1a'), (.68, '#ffe05a')]), 2.6)); suelo(lava, 400, -1.6)
    o = oro_(); m = piedra_j('#4a2f6a', '#3c2558', 1.6); caja((10.5, 78, 1.4), suelo_losas('#6a4a8a', '#583c78', 1.1, .3), (0, 30, -.7), r=.15); [caja((.7, 78, .5), m, (s * 5.3, 30, .15), r=.1) for s in (-1, 1)]; c = vacio('pilar', pos=(-5.3, 5, .3)); p = P(c); p.c((1.3, 1.3, 2.6), m, (0, 0, 1.3), r=.1); p.c((1.6, 1.6, .3), m, (0, 0, 2.7), r=.08); p.k([(.3, 0), (.75, .35), (.8, .5), (.6, .5), (0, .3)], o, (0, 0, 2.85)); L = luz('#ff8a1f', 10); [p.k([(0, 0), (r, .25 * h), (r * .7, .55 * h), (0, h)], q, (x, y, 3.2), 14) for x, y, r, h, q in ((0, 0, .42, 1.5, L), (.24, .1, .26, 1.0, L), (-.24, -.05, .28, 1.1, L), (0, -.1, .22, .9, luz('#ffe88a', 16)))]; p.luz((0, 0, 3.9), 130, '#ff8a3a', .4); [mundos.copiar(c, (s * 5.3, 5 + i * 8, .3), 0) for s in (-1, 1) for i in range(8) if i or s > 0]
    p = P(vacio('fortaleza', pos=(0, 72, 0))); lz = luz('#ffb02a', 7); p.c((24, 12, 13), m, (0, 5, 6.5), r=.1); [torre_j(p, x, y, r, h, m, '#e0243a', bandera='#ffb52f', ventm=lz) for x, y, r, h in ((-13, 0, 3, 17), (13, 0, 3, 17), (-6.5, 3, 2.3, 26), (6.5, 3, 2.3, 26), (0, 8, 3.8, 36))]; vent(p, 0, 0, -1.1, 6, 9, lz, liso('#2a1440')); [p.tubo([(s * 3.6, -1.6, 9.5), (s * 6, -1.8, 12), (s * 6.4, -2, 15.5), (s * 4.8, -2.2, 18)], [.9, .75, .5, .06], liso('#fff0d0', .3), 18) for s in (-1, 1)]
    q = random.Random(3); [peñasco((s * q.uniform(11, 17), 2 + i * 9, -2), q.uniform(3, 4.6), q.uniform(5, 11), '#3a2360', '#7a4aa8', i + (s > 0) * 9) for i in range(7) for s in (-1, 1)]; [peñasco((s * q.uniform(34, 110), q.uniform(70, 180), -5), q.uniform(14, 30), q.uniform(26, 70), '#40205e', '#a04a90', i + 20) for i in range(7) for s in (-1, 1)]; l = luz('#ffb04a', 14); g = esfera(.05, l, (0, 6, 3), seg=8); [mundos.copiar(g, (q.uniform(-14, 14), q.uniform(2, 50), q.uniform(.5, 14)), 0, q.uniform(.5, 1.6)) for _ in range(150)]
    return dict(suelo=0, centro=(0, 0))


# ---------- 6. pueblo mexicano ----------
def fachada(w=5.4, h=4.6, c='#ff5a8a', c2='#ffffff', pc='#2f7fd0', sem=1, dos=False, letrero=None):
    g = vacio('fachada'); p = P(g); d = 6; f = -d / 2; H = h * (1.75 if dos else 1); m = liso(c, .75, 0); w2 = liso(c2, .6, 0); mm = liso(pc, .5); p.c((w, d, H), m, (0, 0, H / 2), r=.06); p.c((w + .1, d + .1, .9), liso(pc, .7, 0), (0, 0, .45), r=.05); p.c((w + .5, d + .3, .35), w2, (0, 0, H), r=.08); p.c((w + .3, d + .2, .2), w2, (0, 0, H - .5), r=.06); n = 5; [p.k([(0, 0), (.16, 0), (.2, .16), (.1, .3), (.17, .45), (0, .62)], w2, (-w / 2 + .3 + i * (w - .6) / (n - 1), f + .1, H + .15), 16) for i in range(n)]
    x = -w * .24; vent(p, x, 0, f - .02, 1.35, 2.6, mm, w2); p.e(.06, oro_(), (x + .4, f - .2, 1.2)); [vent(p, a, z, f - .02, 1.1, 1.6, luz('#ffd27a', 2), w2) for a, z in ([(w * .24, 1.2)] + ([(-w * .24, h + .5), (w * .24, h + .5)] if dos else []))]
    if dos: p.b((w * .92, 1.0, .18), w2, (0, f - .5, h + .3), n=.2); [p.tubo([(-w * .45 + i * w * .9 / 16, f - .95, h + .35), (-w * .45 + i * w * .9 / 16, f - .95, h + 1.15)], .025, liso('#2a2040'), 6) for i in range(17)]; p.c((w * .92, .07, .07), liso('#2a2040'), (0, f - .95, h + 1.17)); [p.sub('flor', (-w * .4 + i * .3, f - .98, h + 1.2), i, 1.7, color=('#ff3f7a', '#ff8a2f', '#ffd23f')[i % 3], tallo=0) for i in range(int(w * .8 / .3))]
    r = random.Random(sem); [p.sub('maceta', (a, f - .55, 0), i, 1.0, color=('#e0683a', '#2f8fd0')[i % 2]) for i, a in enumerate((w * .42, w * .08))]; p.sub('farol', (w * .02, f - .1, 2.9))
    if letrero: p.b((w * .62, .16, .7), w2, (w * .1, f - .12, H - 1.05 if not dos else h - .35), n=.25); p.letra(' '.join(letrero), mm, (w * .1, f - .22, (H - 1.05 if not dos else h - .35) - .15), min(.46, w * .8 / len(letrero)), prof=.012)
    return g


def pueblo(hora='dia', **k):
    n = hora == 'noche'; cap = {'dia': ['#fff0c8', '#8ae4ff', '#3fa8ff', '#2a62f0'], 'atardecer': ['#ffd86a', '#ff9a6a', '#ff6fa0', '#8a62e8', '#3f4ad0'], 'noche': ['#ff6ab0', '#6a35c0', '#26207a', '#0c0a38']}[hora]; aire(cap[1] if hora == 'dia' else '#ff9ab0' if not n else cap[1], 300, .42); cielo_juego(cap, ('#ffffff', '#b0c0ff') if hora == 'dia' else ('#ffe0a0', '#d8508a') if not n else ('#7a4ad0', '#30207a'), (46, -36, 5.4, '#fff0d4') if hora == 'dia' else (32, -46, 4.4, '#fff0dc') if not n else (40, -30, 1.4, '#b0b0ff'), 1.15, .5, n, None if hora == 'dia' else (-17, 21, 4.2, '#ffe9a0'))
    suelo(suelo_losas('#e0bc8a', '#d0a874', .5, .6)); caja((8, 90, .06), suelo_losas('#c89a78', '#b8866a', .4, .5), (0, 38, 0), r=.02); V_ = [(fachada(5.6, 4.4, '#ff5a8a', '#ffffff', '#2f7fd0', 1, True, 'PANADERÍA'), 5.6), (fachada(5, 4.8, '#ffc22a', '#ffffff', '#e0483a', 2, False, 'TORTAS'), 5), (fachada(5.4, 4.2, '#2fb8c8', '#fff6e0', '#ff7a2f', 3, True), 5.4), (fachada(5.2, 5, '#ff7a3a', '#ffffff', '#1f8a6a', 4, False, 'DULCES'), 5.2), (fachada(5, 4.4, '#8a5ae0', '#ffffff', '#ffb52f', 5, True, 'FLORES'), 5)]; poner_calle(V_, 9.2, 3, 44, hueco=.08, sem=1)
    p = P(vacio('iglesia', pos=(0, 58, 0))); w = liso('#fff2d8', .7, 0); a = liso('#ffb52f', .5); p.c((13, 12, 12), w, (0, 5, 6), r=.1); [(p.c((4.2, 4.2, 15), w, (s * 6.8, 0, 7.5), r=.1), p.c((4.8, 4.8, .5), a, (s * 6.8, 0, 11.2), r=.08), vent(p, s * 6.8, 11.8, -2.14, 1.6, 2.6, plastico('#2a2050', .3), a), p.k([(.05, 1), (.35, .85), (.45, .3), (.65, 0)], oro_(), (s * 6.8, -2.3, 12.6), 24), p.c((4.8, 4.8, .5), a, (s * 6.8, 0, 15.1), r=.08), p.k([(2.1, 0), (2.15, .4), (1.8, 1.8), (.9, 2.9), (.3, 3.2), (.3, 3.9), (0, 4.3)], liso('#2f9fd8', .3), (s * 6.8, 0, 15.3), 36)) for s in (-1, 1)]; vent(p, 0, 0, -1.1, 3.2, 5.6, liso('#8a3f24'), a); p.t(1.4, .22, a, (0, -1.1, 9), (1.571, 0, 0)); p.y(1.35, 1.35, .1, luz('#ff6fb0', 3), (0, -1.1, 9), (1.571, 0, 0)); p.k([(4.4, 0), (4.5, .5), (3.9, 3.4), (2.2, 5.4), (.6, 6), (.6, 7), (0, 7.8)], liso('#2f9fd8', .3), (0, 6, 12), 48)
    f = P(vacio('fuente', pos=(0, 26, 0))); s1 = piedra_j('#f0dcc0', '#dcc4a4', .8); f.k([(0, 0), (3.2, 0), (3.3, .3), (3.0, .5), (3.0, 1.0), (3.3, 1.2), (2.8, 1.2), (2.7, .5), (0, .5)], s1); ag = material('agj', lambda n: pbr(n, '#3fd4ff', .05, n.bump(n.ruido(n.coord('Object'), 5, 3), .3, .05), Coat__Weight=1., Emission__Color=rgb('#2fb8ff'), Emission__Strength=.25)); f.y(2.75, 2.75, .05, ag, (0, 0, 1.0), seg=48); f.k([(.6, .5), (.35, 1.2), (.4, 2.2), (1.6, 2.7), (1.7, 2.9), (1.3, 2.85), (.3, 2.7), (.25, 3.6), (.8, 3.9), (.7, 4), (0, 3.9)], s1); [f.tubo([(math.cos(q) * (.2 + 1.9 * t), math.sin(q) * (.2 + 1.9 * t), 4.0 + 3.2 * t - 6.1 * t * t) for t in [i / 14 for i in range(15)]], [.045 + .05 * i / 14 for i in range(15)], ag, 10) for q in [i / 10 * math.tau for i in range(10)]]
    for q in f.g.children: q['frente'] = 1  # tapa a quien se cae dentro
    def papel(p, c, j): q = ('#ff3f8a', '#2fb8e8', '#ffc22a', '#7a4fe0', '#ff7a2f', '#3fc06a')[j % 6]; w = .4; p.pl([(c.x - w, c.y, c.z), (c.x + w, c.y, c.z), (c.x + w, c.y - .05, c.z - .75)] + [(c.x + w - (i + 1) * w * 2 / 8, c.y - .05, c.z - (.95 if i % 2 == 0 else .75)) for i in range(8)], [tuple(range(11))], liso(q, .7, 0), .008); [p.y(.055, .055, .03, liso('#ffffff', .6, 0), (c.x + a, c.y - .04, c.z - b), (1.571, 0, 0), 12) for a, b in ((0, .3), (-.18, .45), (.18, .45), (0, .6))]
    [cuerda((-6, 6 + i * 7.5, 7.4), (6, 7 + i * 7.5, 7.4), 12, papel, .9) for i in range(4)]; A = arbol_j((-6.2, 34, 0), 4.8, '#c02f80', '#ff8ac8', 4); [mundos.copiar(A, (x, y, 0), y, 1) for x, y in ((5.8, 33), (-7, 46), (7, 47))]; q = random.Random(5); [peñasco((s * q.uniform(45, 120), q.uniform(90, 190), -5), q.uniform(20, 38), q.uniform(16, 40), '#3a5ac0', '#8ab8ff', i) for i in range(5) for s in (-1, 1)]
    return dict(suelo=.03, centro=(0, 0))


CIUDADES = dict(metropoli=metropoli, reino=reino, festival=festival, cielo=cielo, inframundo=inframundo, pueblo=pueblo)
