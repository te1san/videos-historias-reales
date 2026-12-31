"""Lugares fantásticos. Receta: paleta dominante + acento, arquitectura grande, luz cálida contra ambiente frío, piso pulido, neblina."""
from nucleo import *
import escena
from mundos import m_muro
from mathutils import noise as nz
MV = Vector


def marmol(c='#e8e4ee', veta='#8a7fa8', rug=.18):
    def f(n):
        v = n.coord('Object'); a = n.ruido(v, 1.4, 9, .62, dist=1.6); k = n.rampa(n.math('ABSOLUTE', n.math('SUBTRACT', a, .5)), [(0, 1.), (.035, .25), (.12, 0.)]); return pbr(n, n.mezcla(k, rgb(c), rgb(veta)), rug, Coat__Weight=.5, Coat__Roughness=.06, Subsurface__Weight=.05)
    return material(f'marmol{c}{veta}', f)


def sillar(c='#3a3470', c2='#4c4590', e=1.):
    """Muro de bloques grandes de piedra con relieve."""
    def f(n):
        s = n('SeparateXYZ', n.coord('Object')); no = n('SeparateXYZ', n('NewGeometry').outputs['True Normal']); l = n.math('GREATER_THAN', n.math('ABSOLUTE', no.outputs[0]), .7); u = n.math('ADD', n.math('MULTIPLY', s.outputs[0], n.math('SUBTRACT', 1, l)), n.math('MULTIPLY', s.outputs[1], l)); v = n('CombineXYZ', u, s.outputs[2], 0)
        b = n('TexBrick', Vector=v, Color1=rgb(c), Color2=rgb(c2), Mortar=tuple(x * .25 for x in rgb(c)[:3]) + (1,), Scale=1., Mortar__Size=.022, Mortar__Smooth=.5, Brick__Width=1.25 * e, Row__Height=.58 * e); g = n.ruido(n.coord('Object'), 2.2, 9, .66); k = n.rampa(g, [(.3, .6), (.7, 1.25)])
        return pbr(n, n.mezcla(1, b.outputs[0], n('CombineColor', k, k, k), 'MULTIPLY'), .7, n.bump(n.math('ADD', n.math('MULTIPLY', b.outputs[1], -2.4), n.math('MULTIPLY', g, .9)), .75, .05))
    return material(f'sillar{c}{c2}', f)


def losa_pulida(c='#2c2660', c2='#3d3580', linea='#caa04a', e=1.4):
    def f(n):
        v = n.coord('Object'); s = n('SeparateXYZ', v); b = n('TexBrick', Vector=v, Color1=rgb(c), Color2=rgb(c2), Mortar=rgb(linea), Scale=1., Mortar__Size=.012, Brick__Width=e, Row__Height=e, offset_=0.); a = n.ruido(v, 1.2, 9, .62, dist=1.8); k = n.rampa(n.math('ABSOLUTE', n.math('SUBTRACT', a, .5)), [(0, .55), (.05, 0.)])
        return pbr(n, n.mezcla(k, b.outputs[0], rgb('#8f86d0')), .09, n.bump(n.math('MULTIPLY', b.outputs[1], -1), .2, .004), Metallic=n.math('MULTIPLY', b.outputs[1], .9), Coat__Weight=.8, Coat__Roughness=.04)
    return material(f'losa{c}{c2}', f)


def torno(perfil, mat, padre, pos=(0, 0, 0), seg=40, acanala=0, rot=(0, 0, 0)):
    """Pieza torneada: perfil=[(radio, z)...]. acanala = profundidad de estrías."""
    vs = []; [vs.append((r * (1 - acanala * (.5 + .5 * math.cos(j / seg * math.tau * 16))) * math.cos(j / seg * math.tau), r * (1 - acanala * (.5 + .5 * math.cos(j / seg * math.tau * 16))) * math.sin(j / seg * math.tau), z)) for r, z in perfil for j in range(seg)]
    fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(perfil) - 1) for j in range(seg)] + [tuple(range(seg))[::-1], tuple((len(perfil) - 1) * seg + j for j in range(seg))]
    o = poli(vs, fs, mat, padre, 'torno', True, pos, rot); o.data.set_sharp_from_angle(angle=.6); return o


def columna(pos, h=7, r=.5, m=None, oro=None):
    g = vacio('col', pos=pos); m = m or marmol(); oro = oro or metal('#e0a83a', .2); caja((r * 3, r * 3, .35), m, (0, 0, .17), r=.04, padre=g); torno([(r * 1.4, .35), (r * 1.45, .45), (r * 1.4, .56), (r * 1.15, .62), (r * 1.25, .74), (r * 1.05, .84)], oro, g); torno([(r, .84), (r * .97, h * .5), (r * .88, h - 1.0)], m, g, seg=96, acanala=.07)
    for z in (.95, h * .36, h - 1.05): torno([(r * 1.02, z - .06), (r * 1.1, z - .04), (r * 1.1, z + .04), (r * 1.02, z + .06)], oro, g)
    torno([(r * .9, h - 1), (r * 1.0, h - .85), (r * 1.55, h - .4)], m, g); caja((r * 3.3, r * 3.3, .4), m, (0, 0, h - .2), r=.05, padre=g)
    for a in range(8): torno([(.02, 0), (.1, .1), (.13, .28), (.05, .46), (.01, .52)], oro, g, (math.cos(a * .785) * r * 1.12, math.sin(a * .785) * r * 1.12, h - .92), 10)
    return g


def vela(pos, h=.3, padre=None, luzr=0):
    g = vacio('vela', padre, pos); torno([(.05, 0), (.052, h * .9), (.045, h)], material('cera', lambda n: pbr(n, '#fff0cf', .4, Subsurface__Weight=.4, Subsurface__Radius=(.1, .05, .02), Emission__Color=rgb('#ffb860'), Emission__Strength=.25)), g, seg=14); torno([(.004, 0), (.026, .035), (.02, .08), (.002, .15)], luz('#ffc060', 28), g, (0, 0, h + .02), 10)
    if luzr: punto(pos if not padre else (pos[0], pos[1], pos[2] + h + .15), luzr, '#ff9a40', padre)
    return g


def punto(pos, e, c, padre=None, tam=.12):
    l = bpy.data.lights.new('punto', 'POINT'); l.energy = e; l.color = rgb(c)[:3]; l.shadow_soft_size = tam; o = bpy.data.objects.new('punto', l); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.location = pos; o.visible_camera = False; return o


def fuego(pos, padre=None, c=('#ff7a1a', '#ffd86a'), e=1., sem=0):
    r = random.Random(sem); g = vacio('fuego', padre, pos)
    for i in range(16):
        a = r.uniform(0, 6.28); q = r.uniform(0, .2) * e; H = r.uniform(.35, .85) * e * (1.2 - q * 3 / e); L = [(MV((math.cos(a) * q, math.sin(a) * q, 0)), .09 * e), (MV((math.cos(a) * q * 1.25 + r.uniform(-.05, .05), math.sin(a) * q * 1.2, H * .35)), .08 * e), (MV((math.cos(a) * q * .6 + r.uniform(-.09, .09), math.sin(a) * q * .6, H * .72)), .038 * e), (MV((r.uniform(-.08, .08), r.uniform(-.06, .06), H)), .004)]; tubos([L], luz(c[i % 2], 7 if i % 2 else 5), padre=g, seg=9)
    punto((0, 0, .5 * e), 130 * e, c[0], g, .2); return g


def brasero(pos, e=1.):
    g = vacio('brasero', pos=pos); torno([(.3, 0), (.32, .06), (.1, .14), (.07, .5), (.12, .62), (.1, .7), (.42, .92), (.52, 1.1), (.47, 1.1), (.36, .96)], metal('#d9a03a', .25), g); fuego((0, 0, 1.0), g, e=e, sem=int(pos[0] * 7)); return g


def candelabro(pos, n=5):
    g = vacio('cand', pos=pos); o = metal('#e0a83a', .2); torno([(.24, 0), (.24, .04), (.07, .1), (.035, .3), (.055, .5), (.03, .7), (.03, 1.5)], o, g, seg=20)
    for i in range(n): x = (i - (n - 1) / 2) * .2; tubos([[(MV((0, 0, 1.05)), .02), (MV((x * .7, 0, 1.02)), .02), (MV((x, 0, 1.2)), .02), (MV((x, 0, 1.44)), .02)]], o, padre=g); vela((x, 0, 1.5 if x else 1.52), .2, g)
    punto((0, -.2, 1.9), 45, '#ff9a40', g); return g


def vitral(pos, w=1.7, h=4.6, colores=('#7a3cff', '#2fd0ff', '#ffc23a', '#ff4f9a'), giro=0, fuerza=1.5):
    """Ventana ojival con vidrio de colores encendido y marco dorado."""
    g = vacio('vitral', pos=pos, rot=(0, 0, giro)); P = []; hs = h - w * .9; A = 12
    P = [(-w / 2, 0), (w / 2, 0)] + [(w / 2 - w * (1 - math.cos(t)), hs + w * math.sin(t)) for t in [i / A * 1.047 for i in range(A + 1)]] + [(-w / 2 + w * (1 - math.cos(t)), hs + w * math.sin(t)) for t in [(A - 1 - i) / A * 1.047 for i in range(A)]]
    def f(n):
        v = n.coord('Object', 2.6); c = n('TexVoronoi', Vector=v, Scale=1.); e = n('TexVoronoi', Vector=v, Scale=1., feature_='DISTANCE_TO_EDGE').outputs[0]; q = n('SeparateColor', c.outputs[1]).outputs[0]; col = n.rampa(q, [(i / len(colores), k) for i, k in enumerate(colores)]); col.node.color_ramp.interpolation = 'CONSTANT'
        return n('MixShader', n.math('LESS_THAN', e, .05), n('Emission', Color=col, Strength=n.math('MULTIPLY', n.math('ADD', q, .35), fuerza)), pbr(n, '#1a1420', .4, Metallic=.8))
    poli([(x, 0, z) for x, z in P], [tuple(range(len(P)))], material(f'vitral{colores}{fuerza}', f), g); tubos([[(MV((x, -.06, z)), .07) for x, z in P + P[:2]]], metal('#d9a03a', .25), padre=g, seg=10); l = escena.foco((0, -.3, h * .55), (0, -4, 0), 60, colores[0], 1.6); l.parent = g; return g


def estandarte(pos, c='#5a1fa0', simbolo='S', w=1.2, h=3, giro=0):
    from actores import letra
    g = vacio('estan', pos=pos, rot=(0, 0, giro)); N_ = 14; vs = [(x * w / 2, .05 * math.sin(z * 9 + x) - .02, -z * h - (.35 * (1 - abs(x)) if z == 1 else 0)) for z in [i / N_ for i in range(N_ + 1)] for x in (-1, -.5, 0, .5, 1)]; fs = [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(N_) for j in range(4)]; poli(vs, fs, tela(c), g, suave=True, grosor=.03); o = metal('#e0a83a', .2); cil(.04, .04, w + .3, o, (0, 0, .02), (0, 1.571, 0), g)
    for s in (-1, 1): esfera(.08, o, (s * (w / 2 + .17), 0, .02), padre=g); caja((.06, .05, h * .98), o, (s * (w / 2 - .06), -.03, -h * .49), r=.01, padre=g)
    letra(simbolo, o, g, (0, -.09, -h * .45), w * .75, prof=.03); return g


def castillo(hora='noche', simbolo='S', **k):
    """Salón del Castillo del Reloj: portal de reloj gigante, columnas, vitrales, escalera, alfombra, velas y fuego."""
    escena.BRUMA.update(color=(.2, .13, .5), dist=46, fuerza=.75); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.16, .13, .42, 1); b.inputs[1].default_value = .75
    mu = sillar(); ma = marmol(); oro = metal('#e0a83a', .2); W, D, H = 13, 13, 10; poli([(-W, -12, 0), (W, -12, 0), (W, D, 0), (-W, D, 0)], [(0, 1, 2, 3)], losa_pulida(), nombre='piso'); caja((2 * W, .6, H), mu, (0, D + .3, H / 2), r=0)
    for s in (-1, 1): caja((.6, D + 12, H), mu, (s * 7.6, .5, H / 2), r=0)
    caja((2 * W, D + 12, .4), sillar('#28235a', '#332d6c'), (0, .5, H), r=0)
    for s in (-1, 1):
        for i, y in enumerate((-1.5, 3, 7.5)):
            columna((s * 4.6, y, 0), 8.6, .5); caja((.55, 4.6, .5), ma, (s * 4.6, y + 2.2, 8.5), r=.06); caja((3.2, .5, .45), ma, (s * 6.1, y, 8.5), r=.06)
            if i: vitral((s * 7.25, y - 2.2, 2), giro=-s * 1.571)
        estandarte((s * 4.55, 6.85, 6.2), '#5a1fa0' if s < 0 else '#0f7f86', simbolo, giro=0); brasero((s * 3.1, 5.2, 0)); candelabro((s * 3.4, 1.4, 0), 5)
        for q in range(7): r = random.Random(q * 3 + s); vela((s * r.uniform(5.2, 6.6), r.uniform(1, 6.5), 0), r.uniform(.12, .45), luzr=14 if q < 2 else 0)
    for i in range(6): torno([(4.6 - i * .42, 0), (4.6 - i * .42, .17), (4.54 - i * .42, .2)], ma, None, (0, 11.6, i * .2), 96); toro(4.58 - i * .42, .022, oro, (0, 11.6, i * .2 + .17), seg=90)
    al = tela('#8c1230', 'punto'); caja((2.1, 19.5, .025), al, (0, -2.4, .014), r=.008)
    for s in (-1, 1): caja((.12, 19.5, .03), tela('#e0a83a'), (s * .9, -2.4, .016), r=.005)
    # portal del reloj
    g = vacio('reloj', pos=(0, 12.4, 5.3)); R = 3.0; an = luz('#ffb52e', 5); vi = luz('#a060ff', 5)
    def disco(n):
        v = n('SeparateXYZ', n.coord('Object')); r = n.math('SQRT', n.math('ADD', n.math('POWER', v.outputs[0], 2), n.math('POWER', v.outputs[1], 2))); a = n.math('ARCTAN2', v.outputs[1], v.outputs[0]); q = n.ruido(n('CombineXYZ', n.math('MULTIPLY', r, 1.6), n.math('SINE', n.math('ADD', a, n.math('MULTIPLY', r, 1.8))), n.math('COSINE', n.math('ADD', a, n.math('MULTIPLY', r, 1.8)))), 2.4, 7, .6); t = n.math('DIVIDE', r, R)
        return n('Emission', Color=n.rampa(t, [(0, '#ffffff'), (.12, '#e6a0ff'), (.4, '#7a26f0'), (1, '#1c0a78')]), Strength=n.math('MULTIPLY', n.rampa(q, [(.3, .5), (.7, 1.7)]), n.math('ADD', .7, n.math('MULTIPLY', n.math('POWER', n.math('SUBTRACT', 1, t, clamp=True), 4), 7))))
    cil(R, R, .05, material('portal', disco), padre=g, rot=(1.571, 0, 0), seg=80)
    for q, gr, m in ((R + .1, .2, oro), (R + .42, .09, oro), (R * .8, .035, an), (R * .5, .03, vi)): toro(q, gr, m, (0, -.1, 0), (1.571, 0, 0), g, 96)
    for i in range(60): a = i / 60 * math.tau; caja((.035 if i % 5 else .09, .05, .14 if i % 5 else .42), an, (math.sin(a) * R * .9, -.12, math.cos(a) * R * .9), (0, a, 0), .01, g)
    from actores import letra
    for i, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')): a = i / 12 * math.tau; letra(t, an, g, (math.sin(a) * R * .66, -.14, math.cos(a) * R * .66), .42, (1.571, 0, 0), .02)
    for a, l, w_ in ((-.9, 1.5, .13), (.75, 2.1, .09)): caja((w_, .06, l), oro, (math.sin(a) * l / 2, -.2, math.cos(a) * l / 2), (0, a, 0), .03, g)
    esfera(.2, oro, (0, -.2, 0), padre=g); escena.foco((0, 11, 5.3), (0, 0, .5), 900, '#b47aff', 5)
    # candil, cristales flotantes y luz de actores
    c = vacio('candil', pos=(0, 5.5, 7.6)); toro(1.3, .06, oro, padre=c); toro(.7, .05, oro, (0, 0, .5), padre=c); cil(.03, .03, 2.4, oro, (0, 0, 1.4), padre=c); [vela((math.cos(i * .628) * 1.3, math.sin(i * .628) * 1.3, .04), .22, c) for i in range(10)]; punto((0, 0, -.2), 260, '#ffa040', c, .5); r = random.Random(7); cr = material('cristal', lambda n: pbr(n, '#6fe0ff', .05, Emission__Color=rgb('#3fc8ff'), Emission__Strength=.6, Coat__Weight=1.))
    for i in range(26): cil(.0, r.uniform(.04, .1), r.uniform(.15, .4), cr, (r.uniform(-6, 6), r.uniform(3, 11), r.uniform(2.2, 8)), (r.uniform(-.5, .5), r.uniform(-.5, .5), 0), seg=6)
    escena.foco((-3.2, -5, 3.6), (0, 0, 1.1), 330, '#ffd9b0', 2); escena.foco((3.5, -4, 2.6), (0, 0, 1.1), 150, '#9fb4ff', 2); return dict(suelo=.027, interior=True, amb=((.42, .36, .8, 1), .5))


def cueva(hora='noche', color='#2fd8ff', color2='#a050ff', **k):
    """Caverna con cristales luminosos, estalactitas, charco que refleja y antorchas."""
    escena.BRUMA.update(color=(.05, .16, .3), dist=34, fuerza=.8); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.06, .14, .3, 1); b.inputs[1].default_value = .6; r = random.Random(3)
    ro = material('roca', lambda n: (lambda g, h: pbr(n, n.mezcla(n.rampa(g, [(.3, 0.), (.7, 1.)]), rgb('#1f2c44'), rgb('#56688a')), .78, n.bump(n.math('ADD', g, n.math('MULTIPLY', h, .5)), .9, .12)))(n.ruido(n('NewGeometry').outputs['Position'], .9, 10, .66), n('TexVoronoi', Vector=n('NewGeometry').outputs['Position'], Scale=1.4, feature_='DISTANCE_TO_EDGE').outputs[0]))
    A, B = 150, 80; vs = []
    for j in range(B + 1):
        y = -10 + 32 * j / B
        for i in range(A + 1):
            a = -.25 + (math.pi + .5) * i / A; q = nz.noise((math.cos(a) * 2.2, y * .3, math.sin(a) * 2.2)) * 2.2 + nz.noise((math.cos(a) * 7, y * .9, math.sin(a) * 7)) * .7; R = 7.4 + q - max(0, y - 9) * .42; vs.append((math.cos(a) * R, y, math.sin(a) * R * .95))
    poli(vs, [(j * (A + 1) + i, j * (A + 1) + i + 1, (j + 1) * (A + 1) + i + 1, (j + 1) * (A + 1) + i) for j in range(B) for i in range(A)], ro, suave=True); M = 130; vs = [((i / M - .5) * 20, -10 + 32 * j / M) for j in range(M + 1) for i in range(M + 1)]; vs = [(x, y, (.5 * nz.noise((x * .5, y * .5, 5)) + .14 * nz.noise((x * 2, y * 2, 1))) * min(1, max(0, math.hypot(x, y) - 1.6) / 2)) for x, y in vs]
    poli(vs, [(j * (M + 1) + i, j * (M + 1) + i + 1, (j + 1) * (M + 1) + i + 1, (j + 1) * (M + 1) + i) for j in range(M) for i in range(M)], ro, suave=True); poli([(-12, -10, -.09), (12, -10, -.09), (12, 22, -.09), (-12, 22, -.09)], [(0, 1, 2, 3)], material('agua', lambda n: pbr(n, '#062a44', .03, n.bump(n.ruido(n.coord('Object'), 1.5, 3), .08, .05), Coat__Weight=1.)))
    for i in range(46): x, y = r.uniform(-6, 6), r.uniform(1, 18); h = r.uniform(.6, 2.6); torno([(r.uniform(.15, .4), 0), (.12, -h * .5), (.015, -h)], ro, None, (x, y, 6.6 - abs(x) * .35), 12)
    cr = [material('cris' + c, lambda n, c=c: pbr(n, c, .08, Emission__Color=rgb(c), Emission__Strength=.55, Coat__Weight=1., Subsurface__Weight=.3)) for c in (color, color2)]
    for i, (x, y) in enumerate(((-4.2, 3.5), (4.4, 4.5), (-3.2, 8), (3.4, 9.5), (-5, 0), (5.2, .5), (.4, 12.5))):
        m = cr[i % 2]
        for q in range(11): a = r.uniform(0, 6.28); l = r.uniform(.5, 1.9); d = MV((math.cos(a) * r.uniform(0, .7), math.sin(a) * r.uniform(0, .7), 1)).normalized(); w_ = l * r.uniform(.09, .14); o = torno([(w_ * .75, 0), (w_, l * .72), (.004, l)], m, None, (x + d.x * .3, y + d.y * .3, -.1), 6); o.data.shade_flat(); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        punto((x * .82, y - .6, 1.1), 150, (color, color2)[i % 2], tam=.4)
    escena.foco((-3, -5, 3.4), (0, 0, 1.1), 420, '#ffdcb8', 2); escena.foco((3.5, -3, 2.4), (0, 0, 1), 200, color, 2); escena.foco((0, 6, 5), (0, 14, 1), 900, color, 4); escena.foco((0, 15, 4), (0, 6, 1), 700, color2, 3)
    for x, y in ((-2.7, 2.6), (2.9, 3.2), (-1.8, 9), (2, 10.5)): brasero((x, y, -.05), .75);
    return dict(suelo=.0, interior=True, amb=((.2, .45, .8, 1), .5))
