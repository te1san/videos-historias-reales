"""Mar realista: olas simuladas, espuma, islas, mar abierto, arrecife y carretera costera. Todo objeto de agua se llama 'agua...' para que el video la haga moverse."""
from nucleo import *
from mathutils import noise as nz
import escena, mundos, objetos, fantasia
V3 = Vector


def m_agua(orilla=None, claro='#1fe8d0', medio='#00a8d8', hondo='#0648b8', nombre='agua'):
    """Agua turquesa con brillo de cielo, crestas claras y espuma. orilla = (y donde toca la arena)."""
    def f(n):
        g = n('NewGeometry').outputs['Position']; s = n('SeparateXYZ', g); z = s.outputs[2]; esp = n('Attribute', attribute_name_='espuma').outputs['Fac']; r1 = n.ruido(g, 1.1, 8, .72); r2 = n.ruido(n('Mapping', Vector=g, Scale=(1, 1.7, 1)).outputs[0], 3.2, 8, .6)
        d = n.math('DIVIDE', n.math('SUBTRACT', s.outputs[1], orilla if orilla is not None else -8), 70 if orilla is not None else 160); col = n.rampa(d, [(0, claro), (.16, medio), (.75, hondo), (1, hondo)]); col = n.mezcla(n.math('MULTIPLY', n.rampa(r1, [(.42, 0.), (.7, 1.)]), .3), col, rgb(claro))
        cr = n.rampa(n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', z, n('ObjectInfo').outputs['Location'] and n('SeparateXYZ', n('ObjectInfo').outputs['Location']).outputs[2]), .8), .5), [(.55, 0.), (.95, .6)]); col = n.mezcla(cr, col, rgb('#6ff5e4'))
        e = n.math('MULTIPLY', n.rampa(esp, [(.05, 0.), (.5, 1.)]), n.rampa(r2, [(.36, 0.), (.6, 1.)]))
        if orilla is not None:
            o = n.math('SUBTRACT', s.outputs[1], n.math('ADD', orilla, n.math('MULTIPLY', n.math('SUBTRACT', n.ruido(g, .35, 3), .5), 2.2))); enc = n.math('MULTIPLY', n.rampa(n.math('DIVIDE', o, 5), [(0, 1.), (.12, .9), (.3, .15), (.36, .75), (.42, .1), (.7, .45), (.76, 0.)]), n.rampa(r2, [(.3, .25), (.6, 1.)])); e = n.math('MAXIMUM', e, enc)
        return pbr(n, n.mezcla(e, col, rgb('#ffffff')), n.math('ADD', .045, n.math('MULTIPLY', e, .6)), n.bump(n.math('ADD', n.math('MULTIPLY', n.ruido(g, 2.2, 8, .6), .7), n.math('MULTIPLY', n.ruido(g, 11, 4), .15)), .3, .12), Specular__IOR__Level=.38, Emission__Color=rgb(medio), Emission__Strength=.1)
    return material(f'{nombre}{orilla}{claro}{hondo}', f)


def oceano(centro, z, mat, lado=60, rep=(3, 3), ola=1., viento=9, sem=3, res=12, calma=None):
    """Olas de verdad (simulador de océano). lado = metros de cada pieza. calma = (y0, y1): la ola crece de cero a completa."""
    me = bpy.data.meshes.new('agua'); me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)]); o = objeto('agua', me, mat); m = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x, m.repeat_y = rep; m.spatial_size = lado; m.size = 1; m.resolution = m.viewport_resolution = res; m.wind_velocity = viento; m.wave_scale = ola; m.choppiness = 1.15; m.wave_scale_min = .02; m.wave_alignment = .35; m.wave_direction = -1.2; m.random_seed = sem; m.time = 4.2; m.use_foam = True; m.foam_layer_name = 'espuma'; m.foam_coverage = .12; m.use_normals = False
    bpy.context.view_layer.update(); q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); o.modifiers.clear(); o.data = q
    if not q.materials: q.materials.append(mat)
    P = [v.co for v in q.vertices]; mx, my = sum(min(p[i] for p in P) + max(p[i] for p in P) for i in (0,)) / 2, sum(min(p[i] for p in P) + max(p[i] for p in P) for i in (1,)) / 2
    for v in q.vertices:
        v.co.x -= mx; v.co.y -= my
        if calma: k = min(1, max(0, (v.co.y + centro[1] - calma[0]) / (calma[1] - calma[0]))); v.co.z *= .06 + .94 * k * k
    q.update(); q.shade_smooth(); o.location = (centro[0], centro[1], z); return o


def lejos(z, mat, y0, hueco=None):
    """Mar plano hasta el horizonte, un poco más bajo que las olas."""
    return poli([(-2600, y0, z), (2600, y0, z), (2600, 4200, z), (-2600, 4200, z)], [(0, 1, 2, 3)], mat, nombre='agua_lejos')


def isla(x, y, r=22, h=9, sem=1, z=0, palmas=9):
    """Isla tropical con playa clara, cerro verde y palmeras."""
    q = random.Random(sem); A, B = 72, 26; alt = lambda a, t: h * max(0, 1 - t * 1.25) ** 1.4 * (.75 + .5 * nz.noise((math.cos(a) * 1.6 + sem, math.sin(a) * 1.6, t * 2.2))) + (1.1 - 2.6 * max(0, t - .72) / .28 if t > .72 else 1.1) + .8 * nz.noise((math.cos(a) * 5 * t, math.sin(a) * 5 * t, sem)) * max(0, .8 - t); R_ = lambda a: r * (1 + .28 * nz.noise((math.cos(a) * 1.3, math.sin(a) * 1.3, sem * 3)))
    vs = [(R_(a) * t * math.cos(a), R_(a) * t * math.sin(a) * .7, alt(a, t)) for i in range(B + 1) for j in range(A) for t, a in ((i / B, j / A * math.tau),)]; fs = [(i * A + j, i * A + (j + 1) % A, (i + 1) * A + (j + 1) % A, (i + 1) * A + j) for i in range(B) for j in range(A)]
    def f(n): g = n('NewGeometry'); s = n('SeparateXYZ', n.coord('Object')).outputs[2]; k = n.rampa(n.math('ADD', n.math('DIVIDE', s, 5), n.math('MULTIPLY', n.math('SUBTRACT', n.ruido(g.outputs['Position'], .5, 6), .5), .25)), [(.24, 0.), (.33, 1.)]); ver = n.mezcla(n.ruido(g.outputs['Position'], .8, 9, .7), rgb('#1f6a1c'), rgb('#7fc53a')); return pbr(n, n.mezcla(k, rgb('#f6e3b4'), ver), .9, n.bump(n.ruido(g.outputs['Position'], 1.6, 9, .7), .8, .5))
    poli(vs, fs, material('isla', f), None, 'isla', True, (x, y, z))
    for i in range(palmas): a = q.uniform(3.4, 6.0); t = q.uniform(.62, .78); palma((x + R_(a) * t * math.cos(a), y + R_(a) * t * math.sin(a) * .7, z + alt(a, t) - .2), q.uniform(5, 8), q.uniform(-2, 2), i + sem, hojas=11, paso=16)


def palma(pos, h=6.5, inc=1.2, sem=0, hojas=18, paso=34, cocos=True):
    q = random.Random(sem); g = vacio('palma', pos=pos); P = [V3((inc * (i / 11) ** 1.7, 0, h * i / 11)) for i in range(12)]; tubos([[(p, (.21 if i == 0 else .17) - .008 * i + (.012 if i % 2 else 0)) for i, p in enumerate(P)]], mundos.m_corteza('#9a7850'), padre=g, seg=14); vs, fs = [], []; T = P[-1]
    for f in range(hojas):
        a = f * 2.4; L = q.uniform(2.4, 3.3); up = q.uniform(.1, .95); D = V3((math.cos(a), math.sin(a), 0)); N_ = V3((-D.y, D.x, 0))
        for i in range(paso):
            t = (i + 1) / paso; c = T + D * L * t + V3((0, 0, L * (up * t - 1.05 * t * t))); l = .66 * math.sin(.35 + t * 2.6)
            for w in (-1, 1): b = len(vs); e = c + N_ * w * l + D * .22 + V3((0, 0, -.32 * l)); k = .035 * 34 / paso; vs += [tuple(c - D * k), tuple(c + D * k), tuple(c.lerp(e, .55) + V3((0, 0, .05)) + D * .03), tuple(e)]; fs.append((b, b + 1, b + 2, b + 3))
    poli(vs, fs, mundos.m_hoja('#23801f', '#a5d83a'), g)
    if cocos: [esfera(.13, mundos.m_muro('#5a3a1c'), T + V3((math.cos(i * 2) * .2, math.sin(i * 2) * .2, -.2)), padre=g, seg=14) for i in range(4)]
    return g


def gaviotas(n=9, sem=2, zona=(-26, 26, 25, 70, 9, 22)):
    q = random.Random(sem); b, p = plastico('#ffffff', .5), plastico('#3a3f48', .5)
    for _ in range(n):
        g = vacio('gaviota', None, (q.uniform(*zona[:2]), q.uniform(*zona[2:4]), q.uniform(*zona[4:])), (0, q.uniform(-.3, .3), q.uniform(0, 6.28)), q.uniform(1, 1.5)); esfera(.14, b, (0, 0, 0), (2.1, .8, .75), g, 16); f = q.uniform(.12, .5)
        for s in (-1, 1): poli([(.14, 0, .03), (-.14, 0, .03), (-.1, s * .5, f), (.12, s * .5, f)], [(0, 1, 2, 3)], b, g, grosor=.02); poli([(.12, s * .5, f), (-.1, s * .5, f), (-.22, s * 1.05, f * .7)], [(0, 1, 2)], p, g, grosor=.015)


def cielo_alegre(hora, giro=1, bruma=3.4):
    """Cielo pintado de videojuego para mar, playa y carretera: el cielo de foto dejaba el agua pálida."""
    import ciudades as cd
    cap, nub, sol, astro, br = {'dia': (['#e8fbff', '#7ad8ff', '#2f9dff', '#1f62f0', '#2a48d8'], ('#ffffff', '#a8d0ff'), (40, -35, 5.0, '#fff2d8'), None, '#7ad0ff'),
        'atardecer': (['#ffe27a', '#ff9a5a', '#ff6a9a', '#9a5aea', '#4038c8'], ('#ffe0a0', '#d8508a'), (30, -42, 4.6, '#ffe0c0'), (14, 9, 4.5, '#fff0a0'), '#ff9aa0'),
        'noche': (['#7a6af0', '#3a3ac8', '#1f2090', '#0c0c48'], ('#5a5ad0', '#22206a'), (40, -30, 1.6, '#b8c0ff'), (16, 22, 5, '#fff4d0'), '#3a3ab0')}[hora]
    cd.aire(br, 700, .5); cd.cielo_juego(cap, nub, sol, 1.1, .45, hora == 'noche', astro)


# ---------- lugares ----------
def mar(hora='dia', barco='yate', delfines=True, **k):
    """Mar abierto: los actores van en la cubierta de un yate, con isla, veleros y delfines."""
    cielo_alegre(hora); W = m_agua(); oceano((0, 48, 0), -1.7, W, 60, (3, 2), 1.0, 8.5); lejos(-2.5, W, 104); [poli([(s * 86, -14, -2.4), (s * 900, -14, -2.4), (s * 900, 110, -2.4), (s * 86, 110, -2.4)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], W, nombre='agua_lado') for s in (-1, 1)]
    bl = plastico('#ffffff', .14); cr = metal('#e8edf2', .1); te = mundos.m_madera('#c48a4e'); az = plastico('#0e3f8f', .2)
    for i in range(38): caja((7.4, .15, .05), te, (0, -7.4 + i * .27, -.025), r=.008); 
    poli([(-3.7, -7.6, -.06), (3.7, -7.6, -.06), (3.7, 2.8, -.06), (-3.7, 2.8, -.06)], [(0, 1, 2, 3)], plastico('#2a1c12', .8))
    caja((7.9, .3, .55), bl, (0, 2.95, .02), r=.12); [caja((.3, 10.8, .55), bl, (s * 3.85, -2.4, .02), r=.12) for s in (-1, 1)]; caja((8.2, 11.2, 1.6), bl, (0, -2.4, -1.05), r=.3); caja((8.24, 11.24, .16), az, (0, -2.4, -.55), r=.05)
    for z in (.62, .95): tubos([[(V3((-3.85, -7, z)), .022), (V3((-3.85, 2.6, z)), .022), (V3((-3.55, 2.95, z)), .022), (V3((3.55, 2.95, z)), .022), (V3((3.85, 2.6, z)), .022), (V3((3.85, -7, z)), .022)]], cr, 'baranda')
    for x in (-3.5, -1.75, 0, 1.75, 3.5): cil(.022, .022, .75, cr, (x, 2.95, .58), seg=12)
    for y in (-5, -3, -1, 1): [cil(.022, .022, .75, cr, (s * 3.85, y, .58), seg=12) for s in (-1, 1)]
    for s, c in ((-1, '#ff4a2e'), (1, '#ffb400')): toro(.33, .095, plastico(c, .3), (s * 2.6, 2.86, .5), (1.571, 0, 0)); [toro(.33, .1, plastico('#ffffff', .3), (s * 2.6, 2.86, .5), (1.571, 0, 0), seg=36, esc=1.0) if 0 else caja((.13, .21, .23), plastico('#ffffff', .3), (s * 2.6 + math.cos(a) * .33, 2.86, .5 + math.sin(a) * .33), (0, -a + 1.571, 0), .03) for a in (0, 1.571, 3.142, 4.712)]
    for s in (-1, 1): caja((1.0, 2.2, .3), bl, (s * 3.05, -.6, .15), r=.08); caja((.95, 2.1, .16), tela('#1f8fe0' if s < 0 else '#ff6a3a', 'punto'), (s * 3.05, -.6, .38), r=.07)
    isla(-34, 92, 24, 11, 2, -2.3); isla(46, 150, 40, 20, 5, -2.3, 12); objetos.velero((22, 46, -1.6), 2.6, '#ff4a2e'); objetos.velero((-13, 74, -1.6), .5, '#ffc400'); gaviotas()
    if delfines: objetos.delfin((-6.5, 14, -.9), .2, 1.25); objetos.delfin((-3.4, 17, -1.6), .35, 1.1); objetos.delfin((8.4, 19, -1.1), math.pi - .3, 1.2)
    return dict(suelo=0)


def arrecife(hora='dia', **k):
    """Bajo el agua: arrecife de colores, peces, burbujas y rayos de sol."""
    noche = hora == 'noche'; BRUMA.update(color=rgb('#0a2f6a' if noche else '#1583d8')[:3], dist=34, fuerza=.7 if noche else .85); q = random.Random(11); s = bpy.context.scene; s['juego'] = 1
    w = bpy.data.worlds.new('agua'); s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N(w.node_tree); z = n('SeparateXYZ', n('TexCoord').outputs['Generated']).outputs[2]; n.pon(n('OutputWorld').inputs[0], n('Background', Color=n.rampa(n.math('ADD', n.math('MULTIPLY', z, .5), .5), [(.4, '#063a86'), (.52, '#1583d8'), (.75, '#35c8f0'), (1, '#b8f6ff')] if not noche else [(.4, '#030c2c'), (.55, '#0a2f6a'), (1, '#2a6fc0')]), Strength=1.1))
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = 1.2 if noche else 2.6; l.color = rgb('#e8fbff')[:3]; l.angle = .05; o = bpy.data.objects.new('sol', l); s.collection.objects.link(o); o.rotation_euler = (.5, -.3, 0)
    alt = lambda x, y: .16 * nz.noise((x * .28, y * .28, 1)) + .05 * math.sin(y * 2.2 + 1.5 * nz.noise((x * .3, y * .3, 4))) * min(1, abs(y) * .3) + max(0, y - 7) * .13 + max(0, abs(x) - 6) * .1
    def arena(n):
        g = n('NewGeometry').outputs['Position']; d = n('Mapping', Vector=g, Scale=(.9, .9, 0)).outputs[0]; d = n('VectorMath', d, n.math('MULTIPLY', n.ruido(g, .8, 3), 1.4), operation_='ADD').outputs[0]; ca = n.rampa(n('TexVoronoi', Vector=d, Scale=1.3, feature_='DISTANCE_TO_EDGE').outputs[0], [(0, 1.), (.05, .5), (.16, 0.)]); base = n.mezcla(n.ruido(g, 2, 8, .7), rgb('#c9a05c'), rgb('#f0cf8a'))
        return n('AddShader', pbr(n, base, .9, n.bump(n.math('ADD', n.ruido(g, 6, 6), n.ruido(g, 50, 3)), .5, .03)), n('Emission', Color=rgb('#bff8ff'), Strength=n.math('MULTIPLY', ca, .12 if noche else .3)))
    A = 150; vs = [((i / A - .5) * 90, -12 + j / A * 62) for j in range(A + 1) for i in range(A + 1)]; poli([(x, y, alt(x, y)) for x, y in vs], [(j * (A + 1) + i, j * (A + 1) + i + 1, (j + 1) * (A + 1) + i + 1, (j + 1) * (A + 1) + i) for j in range(A) for i in range(A)], material('arena_mar', arena), suave=True)
    co = lambda c, c2: material(f'coral{c}', lambda n: pbr(n, n.mezcla(n.ruido(n.coord('Object'), 5, 5), rgb(c), rgb(c2)), .55, n.bump(n('TexVoronoi', Vector=n.coord('Object'), Scale=26).outputs[0], .6, .03), Subsurface__Weight=.15, Subsurface__Radius=(.1, .05, .05), Emission__Color=rgb(c), Emission__Strength=.5 if noche else .06)); C = [co(*c) for c in (('#ff3f7a', '#ff9ac0'), ('#ff7a1a', '#ffc14a'), ('#a23cff', '#e09aff'), ('#ffd21f', '#fff29a'), ('#19d3b0', '#9affdf'), ('#ff4a3a', '#ffa07a'))]
    def rama(m, h):
        L = []
        def cr(p, d, r, k):
            P = [(p, r)]
            for i in range(3): p = p + d * h * .13 * (.75 ** k + .3); d = (d + V3((q.uniform(-.3, .3), q.uniform(-.3, .3), .12))).normalized(); P.append((p, r * (1 - .1 * i)))
            L.append(P)
            if k < 3:
                for _ in range(3 if k < 2 else 2): cr(p, (d + V3((q.uniform(-.9, .9), q.uniform(-.9, .9), q.uniform(.1, .5)))).normalized(), r * .72, k + 1)
        g = vacio('coral'); [cr(V3((0, 0, -.05)), V3((math.cos(a) * .5, math.sin(a) * .5, 1)).normalized(), .075 * h, 0) for a in (0, 2.1, 4.2)]; tubos(L, m, 'coral', g, 7); return g
    def cerebro(m, r): g = vacio('coral'); esfera(r, m, (0, 0, r * .35), (1, 1, .75), g, 40); return g
    def tubo(m, h):
        g = vacio('coral')
        for i in range(8): a = i * 2.4; d = .09 * i ** .7; H = h * q.uniform(.5, 1); fantasia.torno([(.05, 0), (.07, H * .5), (.11, H), (.085, H), (.05, H * .75)], m, g, (math.cos(a) * d, math.sin(a) * d, 0), 18)
        return g
    def abanico(m, h):
        g = vacio('coral'); L = []
        for i in range(17): a = (i / 16 - .5) * 2.3; P = [(V3((math.sin(a) * h * t * (1 + .06 * math.sin(t * 9 + i)), .05 * math.sin(t * 5 + i), .1 + math.cos(a) * h * t)), .026 * (1.25 - t)) for t in [j / 9 for j in range(10)]]; L.append(P)
        for k in range(3, 10): L.append([(V3((math.sin(a) * h * k / 10, .03, .1 + math.cos(a) * h * k / 10)), .012) for a in [(j / 30 - .5) * 2.3 for j in range(31)]])
        tubos(L, m, 'abanico', g, 6); return g
    F = [lambda m: rama(m, q.uniform(.9, 1.5)), lambda m: cerebro(m, q.uniform(.35, .7)), lambda m: tubo(m, q.uniform(.6, 1.2)), lambda m: abanico(m, q.uniform(.9, 1.5))]; E = [F[i % 4](C[(i * 5 + i // 4) % 6]) for i in range(12)]; usados = set(); pie = material('roca_mar', lambda n: pbr(n, n.mezcla(n.ruido(n.coord('Object'), 3, 8, .7), rgb('#3d4a6a'), rgb('#8a7fa0')), .9, n.bump(n.ruido(n.coord('Object'), 4, 9, .7), 1, .15)))
    for i in range(84):
        x, y = q.uniform(-15, 15), q.uniform(1.8, 20)
        if abs(x) < 2.6 + max(0, 4 - y) * .4 and y < 7: continue
        e = E[i % 12]; p = (x, y, alt(x, y) - .04); esc = q.uniform(.8, 1.35) * (1 + max(0, y - 8) * .05)
        if i % 12 in usados: mundos.copiar(e, p, q.uniform(0, 6), esc)
        else: e.location = p; e.scale = (esc,) * 3; usados.add(i % 12)
    for i, e in enumerate(E): i in usados or setattr(e, 'location', (-7 - i * .5, 5 + i, alt(-7 - i * .5, 5 + i)))
    for i in range(15): x, y = q.choice((-1, 1)) * q.uniform(4.5, 17), q.uniform(5, 26); r = q.uniform(.9, 2.6); o = esfera(r, pie, (x, y, alt(x, y)), (1.2, 1, .8), seg=28); [setattr(v, 'co', v.co * (1 + .28 * nz.noise(v.co * (1.3 / r) + V3((i * 7, 0, 0))))) for v in o.data.vertices]
    def pez(c, c2):
        g = vacio('pez'); a = plastico(c, .22); b = plastico(c2, .25); esfera(.2, a, (0, 0, 0), (1.35, .42, .85), g, 24); esfera(.202, b, (.02, 0, 0), (.34, .44, .87), g, 24); poli([(-.22, 0, 0), (-.46, 0, .19), (-.4, 0, 0), (-.46, 0, -.19)], [(0, 1, 2, 3)], b, g, grosor=.012); poli([(.1, 0, .14), (-.16, 0, .13), (-.2, 0, .27), (-.02, 0, .27)], [(0, 1, 2, 3)], b, g, grosor=.012); [(esfera(.036, plastico('#ffffff', .1), (.17, s * .062, .04), padre=g, seg=12), esfera(.02, plastico('#050505', .05), (.185, s * .09, .045), padre=g, seg=10)) for s in (-1, 1)]; return g
    for i, (c, c2) in enumerate((('#ff7a12', '#ffffff'), ('#ffe11f', '#1a4fd8'), ('#2f7dff', '#ffd21f'), ('#ff3f9a', '#ffe0f0'), ('#8a3cff', '#5affd8'))):
        b = pez(c, c2); cx, cy, cz, s = q.uniform(-7, 7), q.uniform(4, 11), q.uniform(1.6, 4), q.choice((0, math.pi)); b.location = (cx, cy, cz); b.rotation_euler = (0, 0, s)
        for _ in range(11): mundos.copiar(b, (cx + q.gauss(0, 1.5), cy + q.gauss(0, 1.1), max(.9, cz + q.gauss(0, .55))), s + q.uniform(-.3, .3), q.uniform(.7, 1.3))
    rm = material('rayo_mar', lambda n: n('MixShader', n.math('MULTIPLY', n.math('MULTIPLY', n.rampa(n('SeparateXYZ', n.coord('Generated')).outputs[2], [(0, 0.), (1, 1.)]), n.math('SUBTRACT', 1, n('LayerWeight', .4).outputs[1])), .1 if noche else .22), n('BsdfTransparent'), n('Emission', Color=rgb('#dcfbff'), Strength=1.6)))
    for i in range(7): o = cil(q.uniform(.5, 1.1), .25, 15, rm, (-11 + i * 3.6, q.uniform(8, 15), 6.5), (0, .3, 0), seg=28); o.visible_shadow = False
    bu = material('burbuja', lambda n: n('MixShader', n.math('ADD', n.math('MULTIPLY', n('LayerWeight', .3).outputs[1], .8), .06), n('BsdfTransparent'), pbr(n, '#ffffff', .02, Coat__Weight=1.)))
    for cx, cy in ((-3.6, 3), (3.8, 4), (.8, 8)): [esfera(q.uniform(.025, .1), bu, (cx + q.gauss(0, .16), cy + q.gauss(0, .16), .4 + i * .19), seg=14) for i in range(20)]
    return dict(suelo=.02, submarino=True)


def carretera(hora='dia', autos=True, **k):
    """Carretera costera: curva junto al mar, cerros verdes, palmeras y autos de colores."""
    cielo_alegre(hora, 3); q = random.Random(6); eje = lambda y: -.012 * max(0, y - 4) ** 2 * .35; W = m_agua(); noche = hora == 'noche'
    costa = lambda y: eje(y) + 6.6 + 1.2 * nz.noise((y * .12, 0, 3)); alt = lambda x, y: (lambda d: -.02 if abs(d) < 4.6 else (-(min(7, (d - 4.6) * 1.5) + .4 * nz.noise((x * .5, y * .5, 0))) if d > 0 else min(16, (-d - 4.6) ** 1.25 * .42) * (1 + .5 * nz.noise((x * .07, y * .07, 2)))))(x - eje(y))
    A, B = 130, 150; vs = [(x, y, alt(x, y)) for j in range(B + 1) for i in range(A + 1) for y in (-16 + 126 * (j / B) ** 1.3,) for x in (eje(y) - 62 + 78 * i / A,)]
    def tierra(n): g = n('NewGeometry'); p = g.outputs['Position']; nz_ = n('SeparateXYZ', g.outputs['Normal']).outputs[2]; pa = n.mezcla(n.ruido(p, .7, 9, .7), rgb('#2f7d1f'), rgb('#a6cf45')); return pbr(n, n.mezcla(n.rampa(nz_, [(.55, 1.), (.75, 0.)]), pa, n.mezcla(n.ruido(p, 1.2, 9, .7), rgb('#8a5f3e'), rgb('#d9ac78'))), .92, n.bump(n.ruido(p, 2.2, 9, .7), .9, .3))
    poli(vs, [(j * (A + 1) + i, j * (A + 1) + i + 1, (j + 1) * (A + 1) + i + 1, (j + 1) * (A + 1) + i) for j in range(B) for i in range(A)], material('tierra_costa', tierra), suave=True)
    Y = [-16 + i * 1.5 for i in range(84)]; cinta = lambda a, b, z, m, s=slice(None): (lambda ys: poli([(eje(y) + d, y, z) for y in ys for d in (a, b)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ys) - 1)], m))(Y[s]); bl, am = plastico('#f7f5ea', .6), plastico('#ffc21a', .6)
    cinta(-4.1, 4.1, .012, mundos.m_asfalto()); cinta(-3.85, -3.7, .02, bl); cinta(3.7, 3.85, .02, bl); [cinta(-.08, .08, .02, am, slice(i, i + 3)) for i in range(0, 82, 5)]
    gr = metal('#dfe5ea', .28); tubos([[(V3((eje(y) + 4.35, y, z)), .05) for y in Y] for z in (.55, .72)], gr, 'defensa'); [caja((.1, .1, .75), gr, (eje(y) + 4.42, y, .36), r=.01) for y in Y[::2]]
    oceano((60, 48, 0), -5.2, W, 60, (2, 3), .9, 8); lejos(-6, W, 130); poli([(118, -40, -6), (2600, -40, -6), (2600, 132, -6), (118, 132, -6)], [(0, 1, 2, 3)], W, nombre='agua_lado'); isla(62, 118, 20, 10, 4, -5.8, 8); objetos.velero((38, 62, -5.1), 2.2, '#ff4a2e'); gaviotas(7, 4, (6, 40, 25, 60, 7, 16))
    for i, y in enumerate((5, 12, 20, 29, 39, 50)): x = eje(y) - 6.1; palma((x, y, alt(x, y) - .2), q.uniform(6, 8), q.uniform(.4, 1.8), i, 15, 26)
    E = [mundos.arbol((-13, 14, alt(-13, 14) - .2), 6, 31, ('#1f6a18', '#8fcf3a'), 1.1, 1), mundos.arbol((-17, 9, alt(-17, 9) - .2), 5, 32, ('#2a7a1a', '#b0dc48'), 1.1, 1.1)]
    for i in range(34): y = q.uniform(6, 80); x = eje(y) - q.uniform(11, 46); mundos.copiar(q.choice(E), (x, y, alt(x, y) - .2), q.uniform(0, 6), q.uniform(.7, 1.25))
    if autos: objetos.auto((2.35, 4.4, .02), -1.571 - .28, 'deportivo', '#ff1f2e', '#ffffff', noche); objetos.auto((eje(26) - 1.9, 26, .02), 1.571 + .2, 'clasico', '#00b7ff', None, noche); objetos.auto((eje(44) + 1.9, 44, .02), -1.571 + .5, 'camioneta', '#ffb400', None, noche)
    return dict(suelo=.02, centro=(-.6, 0))
