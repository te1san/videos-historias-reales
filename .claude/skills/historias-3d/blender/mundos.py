"""Mundos 3D realistas: ciudad(hora, ...) y campo(hora, ...). Metros reales; los actores miran a -Y y la cámara va en -Y."""
from nucleo import *
from actores import letra
import escena

# ---------- materiales de mundo ----------
def m_asfalto():
    def f(n):
        v = n.coord('Object'); g = n.ruido(v, 60, 5, .7); m = n.ruido(v, .35, 5); gr = n('TexVoronoi', Vector=n.ruido(v, .9, 4, salida=1), Scale=3.2, feature_='DISTANCE_TO_EDGE').outputs[0]
        c = n.mezcla(m, '#33353b' and rgb('#2c2e34'), rgb('#4a4c52')); c = n.mezcla(n.math('MULTIPLY', n.rampa(g, [(.5, 0.), (.75, 1.)]), .35), c, rgb('#8a8c90')); c = n.mezcla(n.rampa(gr, [(0, .75), (.012, 0.)]), c, rgb('#15161a'))
        ch = n.rampa(n.ruido(v, .22, 3), [(.56, 0.), (.64, 1.)])
        return pbr(n, n.mezcla(n.math('MULTIPLY', ch, .45), c, rgb('#17181c')), n.math('SUBTRACT', .85, n.math('MULTIPLY', ch, .55)), n.bump(g, .35, .01))
    return material('asfalto', f)


def m_ladrillo(c, c2, junta='#cfc4b4', e=1.):
    def f(n):
        g = n('NewGeometry'); s = n('SeparateXYZ', n.coord('Object')); no = n('SeparateXYZ', g.outputs['True Normal']); lado = n.math('GREATER_THAN', n.math('ABSOLUTE', no.outputs[0]), .5)
        u = n.math('ADD', n.math('MULTIPLY', s.outputs[0], n.math('SUBTRACT', 1, lado)), n.math('MULTIPLY', s.outputs[1], lado)); v = n('CombineXYZ', u, s.outputs[2], 0)
        b = n('TexBrick', Vector=v, Color1=rgb(c), Color2=rgb(c2), Mortar=rgb(junta), Scale=1., Mortar__Size=.012, Mortar__Smooth=.15, Brick__Width=.32 * e, Row__Height=.105 * e, Bias=-.1)
        m = n.ruido(n.coord('Object'), .5, 6, .6); suc = n.rampa(m, [(.35, .62), (.65, 1.06)]); col = n.mezcla(1, b.outputs[0], n('CombineColor', suc, suc, suc), 'MULTIPLY')
        return pbr(n, col, .85, n.bump(n.math('ADD', n.math('MULTIPLY', b.outputs[1], -1), n.math('MULTIPLY', n.ruido(n.coord('Object'), 40, 3), .3)), .6, .015))
    return material(f'lad{c}{c2}{e}', f)


def m_muro(c, rug=.85):
    def f(n):
        v = n.coord('Object'); m = n.ruido(v, .7, 7, .62); chor = n.ruido(n('Mapping', Vector=v, Scale=(2.4, 2.4, .16)).outputs[0], 1.3, 5)
        k = n.math('MULTIPLY', n.rampa(m, [(.3, .78), (.7, 1.05)]), n.rampa(chor, [(.35, .82), (.6, 1.)])); return pbr(n, n.mezcla(1, rgb(c), n('CombineColor', k, k, k), 'MULTIPLY'), rug, n.bump(n.ruido(v, 22, 5), .25, .012))
    return material('muro' + c, f)


def m_loseta():
    def f(n):
        v = n.coord('Object'); b = n('TexBrick', Vector=v, Color1=rgb('#b9b2a6'), Color2=rgb('#a49d92'), Mortar=rgb('#6d675f'), Scale=1., Mortar__Size=.014, Brick__Width=1.2, Row__Height=.8, offset_=0.); m = n.ruido(v, 1.1, 7, .65); k = n.rampa(m, [(.3, .72), (.7, 1.08)])
        return pbr(n, n.mezcla(1, b.outputs[0], n('CombineColor', k, k, k), 'MULTIPLY'), .78, n.bump(n.math('ADD', n.math('MULTIPLY', b.outputs[1], -1.5), n.math('MULTIPLY', n.ruido(v, 45, 4), .4)), .4, .012))
    return material('loseta', f)


def m_madera(c='#8a5a30', e=1., vieja=.3):
    def f(n):
        v = n('Mapping', Vector=n.coord('Object'), Scale=(9 * e, 9 * e, .7 * e)).outputs[0]; g = n.ruido(v, 1.6, 7, .62, dist=1.2); a = rgb(c); k = n.rampa(g, [(.3, .5), (.5, .95), (.7, 1.2)])
        return pbr(n, n.mezcla(1, a, n('CombineColor', k, k, k), 'MULTIPLY'), .72, n.bump(g, .5, .02))
    return material(f'madera{c}{e}', f)


def m_vidrio_edificio(noche=False, semilla=0):
    def f(n):
        r = n('ObjectInfo').outputs['Random']; v = n('Mapping', Vector=n.coord('Object'), Scale=(1, 1, 1)).outputs[0]; cort = n('SeparateXYZ', v)
        base = n.mezcla(r, rgb('#1b2a3a'), rgb('#33485c')); on = n.math('GREATER_THAN', r, .45 if noche else 2)
        s = pbr(n, base, .05, n.bump(n.ruido(v, 1.2, 2), .03, .02), Metallic=.0, Specular__IOR__Level=1., Coat__Weight=1., Coat__Roughness=.02)
        return n('MixShader', on, s, n('Emission', Color=n.mezcla(r, rgb('#ffb04a'), rgb('#ffe2a0')), Strength=n.math('MULTIPLY', r, 4))) if noche else s
    return material(f'vid{noche}', f)


def m_hoja(c1, c2):
    def f(n):
        r = n('ObjectInfo').outputs['Random']; g = n.ruido(n('NewGeometry').outputs['Position'], .8, 3); col = n.mezcla(n.math('MULTIPLY', n.math('ADD', r, g), .5), rgb(c1), rgb(c2))
        return n('MixShader', .38, pbr(n, col, .5, Specular__IOR__Level=.35), n('BsdfTranslucent', Color=n.mezcla(.5, col, rgb('#b8e020'))))
    return material(f'hoja{c1}{c2}', f)


def m_corteza(c='#5a4433'):
    def f(n):
        v = n('Mapping', Vector=n.coord('Object'), Scale=(6, 6, 1.4)).outputs[0]; g = n.ruido(v, 2.2, 8, .65); k = n.rampa(g, [(.35, .35), (.6, 1.2)]); return pbr(n, n.mezcla(1, rgb(c), n('CombineColor', k, k, k), 'MULTIPLY'), .92, n.bump(g, .9, .05))
    return material('corteza' + c, f)


# ---------- vegetación ----------
ARBOL_REAL = False  # el canal usa árboles de videojuego


def arbol(pos, alto=8, semilla=0, hojas=('#1f5210', '#5e9a22'), dens=1., copa=1., tam=.34, col=None):
    if not ARBOL_REAL:
        import ciudades; o = random.Random(semilla).choice; a, b = o((('#1f8a3a', '#a8e04a'), ('#148a5a', '#8af07a'), ('#2a9a34', '#c8ec5a'))) if hojas[0] in ('#1f5210', '#2a6014', '#2f6a16') else hojas; return ciudades.arbol_j(pos, alto * .8, a, b, semilla + 1)
    r = random.Random(semilla); ramas, puntas = [], []; U = r.uniform
    def crecer(p, d, l, rad, niv):
        cam = [(p.copy(), rad)]; q = p.copy()
        for i in range(4):
            d = (d + Vector((U(-.17, .17), U(-.17, .17), U(-.03, .12)))).normalized(); q = q + d * l / 4; cam.append((q.copy(), rad * (1 - .11 * (i + 1))))
            if niv >= 2: puntas.append(q.copy())
        ramas.append(cam)
        if niv < 4:
            for i in range(3 if niv < 2 else 2):
                a = U(0, math.tau); s = U(.55, .95) if niv else U(.5, .8); lado = Vector((math.cos(a + i * 2.1), math.sin(a + i * 2.1), 0)); crecer(q if i < 2 else cam[2][0], (d * math.cos(s) + lado * math.sin(s) * copa).normalized(), l * U(.66, .84), rad * .58, niv + 1)
    crecer(Vector((0, 0, 0)), Vector((U(-.06, .06), U(-.06, .06), 1)), alto * .32, alto * .032, 0)
    b = [[(Vector((math.cos(i * 1.25) * alto * .07, math.sin(i * 1.25) * alto * .07, -.05)), .02 * alto), (Vector((math.cos(i * 1.25), math.sin(i * 1.25), 0)) * alto * .018 + Vector((0, 0, alto * .05)), .016 * alto), (Vector((0, 0, alto * .12)), .012 * alto)] for i in range(5)]
    g = vacio('arbol', pos=pos, rot=(0, 0, U(0, 6))); tubos(ramas + b, m_corteza(), padre=g, seg=9)
    pts = []; n = max(2, int(13 * dens))
    for p in puntas:
        for _ in range(n):
            o = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8))) * alto * .05; q = p + o; pts.append((q, o.normalized() + Vector((U(-.5, .5), U(-.5, .5), .7)), U(0, 6.28), U(.6, 1.25) * tam * alto / 8))
    # racimo de 5 hojas dobladas
    vs, fs = [], []
    for k in range(5):
        a = k * 1.2566 + .3; c, s = math.cos(a), math.sin(a); w = .2; b0 = len(vs)
        for (x, y, z) in ((.05, 0, 0), (.38, w, .1), (.95, 0, -.08), (.38, -w, .1), (.42, 0, .02)): vs.append((x * c - y * s, x * s + y * c, z + .05 * (k % 2)))
        fs += [(b0, b0 + 4, b0 + 1), (b0 + 4, b0 + 2, b0 + 1), (b0, b0 + 3, b0 + 4), (b0 + 4, b0 + 3, b0 + 2)]
    regar(pts, poli(vs, fs, m_hoja(*hojas), nombre='hoja'), 'hojas', g)
    return g


def copiar(g, pos, giro=0, esc=1):
    """Duplica un grupo (comparte mallas: casi no gasta memoria)."""
    def dup(o, padre):
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = padre
        for h in o.children: dup(h, c)
        return c
    c = dup(g, g.parent); c.location = pos; c.rotation_euler = (0, 0, giro); c.scale = (esc,) * 3
    return c


def mata(hojas=9, alto=.32, ancho=.018, mat=None, sem=0, abre=.16):
    r = random.Random(sem); vs, fs = [], []
    for _ in range(hojas):
        a = r.uniform(0, 6.28); x, y = r.gauss(0, .06), r.gauss(0, .06); h = alto * r.uniform(.55, 1.1); dx, dy = math.cos(a) * abre * r.uniform(.4, 1.5), math.sin(a) * abre * r.uniform(.4, 1.5); px, py = -math.sin(a) * ancho, math.cos(a) * ancho; b = len(vs)
        for t in (0, .4, .75): vs += [(x + dx * t * t + px * (1 - t * .6), y + dy * t * t + py * (1 - t * .6), h * t), (x + dx * t * t - px * (1 - t * .6), y + dy * t * t - py * (1 - t * .6), h * t)]
        vs.append((x + dx, y + dy, h * .97)); fs += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 5, b + 4), (b + 4, b + 5, b + 6)]
    return poli(vs, fs, mat, nombre='mata')


# ---------- ciudad ----------
ESTILOS = [('lad', '#8e3b2a', '#a85238', '#e8dcc6'), ('muro', '#e6c78e', None, '#fff6e4'), ('lad', '#c79a6a', '#b98552', '#f2e8d6'), ('muro', '#c9685a', None, '#f7ead8'), ('lad', '#6e4038', '#80504a', '#d9cdbb'), ('muro', '#8fb0b8', None, '#f4f4ee'), ('muro', '#dfd3bd', None, '#ffffff')]
TIENDAS = [('PANADERÍA', '#b3282d', '#fff3d0'), ('CAFÉ LUNA', '#1f5a48', '#ffe9b8'), ('TORTAS DON MEMO', '#d9701c', '#fff6dc'), ('LIBRERÍA', '#2a3f78', '#ffe9b8'), ('FARMACIA', '#1d7a4c', '#ffffff'), ('BARBERÍA', '#7a1f3a', '#ffe9c8'), ('JUGOS', '#c98a12', '#ffffff')]


def edificio(x, y, w, pisos, est, tienda, noche, sem, prof=11, giro=0):
    r = random.Random(sem); t, c, c2, cm = ESTILOS[est % len(ESTILOS)]; g = vacio('edif', pos=(x, y, .15), rot=(0, 0, giro)); m = m_ladrillo(c, c2) if t == 'lad' else m_muro(c); mol = m_muro(cm); vid = m_vidrio_edificio(noche)
    PB, H = 4.0, 3.3; alto = PB + pisos * H + .7; nv = max(2, int(w / 2.5)); paso = w / nv; vw, vh = 1.25, 1.85; F = -prof / 2
    # fachada con huecos de verdad: pilares y antepechos
    caja((w, prof - .5, alto), m, (0, .25, alto / 2), r=0, padre=g)
    for f in range(pisos):
        z = PB + f * H
        caja((w, .5, .8), m, (0, F + .25, z + .4), r=0, padre=g); caja((w, .5, H - .8 - vh), m, (0, F + .25, z + .8 + vh + (H - .8 - vh) / 2), r=0, padre=g)
        for i in range(nv + 1):
            a = -w / 2 + i * paso; x0 = a - (paso - vw) / 2 if i else a; x1 = a + (paso - vw) / 2 if i < nv else a; caja((x1 - x0, .5, vh), m, ((x0 + x1) / 2, F + .25, z + .8 + vh / 2), r=0, padre=g)
        for i in range(nv):
            X = -w / 2 + (i + .5) * paso; Z = z + .8 + vh / 2; caja((vw, .04, vh), vid, (X, F + .4, Z), r=0, padre=g, nombre='vidrio')
            for dx in (-vw / 2 + .05, 0, vw / 2 - .05): caja((.08 if dx else .06, .1, vh), mol, (X + dx, F + .33, Z), r=.01, padre=g, seg=1)
            for dz in (-vh / 2 + .04, .1, vh / 2 - .04): caja((vw, .1, .07), mol, (X, F + .32, Z + dz), r=.01, padre=g, seg=1)
            caja((vw + .36, .34, .14), mol, (X, F - .06, z + .74), r=.025, padre=g, seg=2); caja((vw + .4, .2, .26), mol, (X, F - .03, z + .8 + vh + .14), r=.03, padre=g, seg=2)
            if not noche and r.random() < .55: caja((vw - .1, .02, vh * r.uniform(.25, .7)), tela('#efe6d2'), (X, F + .375, Z + vh / 2 - .3), r=0, padre=g)
            q = r.random()
            if q < .16: caja((.85, .55, .5), m_muro('#d6d8d6'), (X, F - .16, z + 1.05), r=.03, padre=g); cil(.18, .18, .03, plastico('#33363a'), (X - .12, F - .45, z + 1.05), (1.571, 0, 0), g, 20)
            elif q < .42:
                caja((vw, .3, .24), m_muro('#8a4a2c'), (X, F - .28, z + .92), r=.03, padre=g); regar([((X + r.uniform(-.55, .55), F - .28 + r.uniform(-.14, .14), z + 1.08 + r.uniform(0, .2)), (r.uniform(-.6, .6), -.7, .8), r.uniform(0, 6), r.uniform(.14, .26)) for _ in range(70)], poli([(-.5, -.3, 0), (.5, -.3, .1), (.5, .3, 0), (-.5, .3, .1)], [(0, 1, 2, 3)], m_hoja('#2a6a18', '#64a62c')), padre=g)
                for _ in range(9): esfera(.055, plastico(r.choice(['#e8305a', '#ff7a2a', '#ffd23f', '#f46ab0'])), (X + r.uniform(-.55, .55), F - .36 + r.uniform(-.1, .1), z + 1.2 + r.uniform(0, .1)), padre=g, seg=8)
    # cornisa con ménsulas, azotea
    caja((w + .7, .9, .35), mol, (0, F, alto - .1), r=.06, padre=g); caja((w + .4, .6, .3), mol, (0, F, alto - .42), r=.05, padre=g); caja((w + .2, .25, .22), mol, (0, F, PB - .05), r=.04, padre=g)
    for i in range(int(w / .7)): caja((.16, .4, .34), mol, (-w / 2 + .35 + i * .7, F - .12, alto - .72), r=.03, padre=g, seg=2)
    if r.random() < .5:
        X = r.uniform(-w / 4, w / 4); cil(1.1, 1.1, 2, m_madera('#7a4a2a'), (X, 1, alto + 2.3), padre=g, seg=28); cil(1.25, .05, .9, m_muro('#4a4f55'), (X, 1, alto + 3.75), padre=g, seg=28)
        for a in range(4): cil(.06, .06, 1.6, metal('#4a4f55', .5), (X + math.cos(a * 1.57 + .7) * .8, 1 + math.sin(a * 1.57 + .7) * .8, alto + .6), padre=g, seg=8)
    # tienda
    nom, tc, tc2 = TIENDAS[tienda % len(TIENDAS)]; mt = m_muro(tc, .5); caja((w - .1, .3, .9), mt, (0, F - .1, PB - .75), r=.03, padre=g); letra(nom, luz(tc2, 3) if noche else plastico(tc2, .3), g, (0, F - .28, PB - .74), min(.62, (w - 1) / len(nom) * 1.35), prof=.05)
    for sx in (-1, 1): caja((.5, .32, PB - .4), mt, (sx * (w / 2 - .25), F - .08, (PB - .4) / 2), r=.03, padre=g)
    pu = r.choice((-1, 1)); mv = m_vidrio_edificio(noche); caja((w - 1, .3, .6), mt, (0, F - .05, .3), r=.02, padre=g); caja((w - 1, .06, PB - 1.8), mv, (0, F - .02, 1.75), r=0, padre=g)
    for i in range(int(w / 1.9) + 1): caja((.09, .16, PB - 1.7), mt, (-w / 2 + .5 + i * (w - 1) / int(w / 1.9), F - .06, 1.72), r=.01, padre=g, seg=1)
    X = pu * w * .22; caja((1.25, .1, 2.6), mt, (X, F - .16, 1.3), r=.03, padre=g); caja((.85, .06, 1.7), mv, (X, F - .2, 1.55), r=.02, padre=g); cil(.025, .025, .5, metal('#e8c25a'), (X + .48, F - .27, 1.2), padre=g, seg=10)
    n = int(w / .42); W = (w - .3) / n
    for i in range(n):  # toldo rayado
        a = -w / 2 + .15 + (i + .5) * W; M = tela('#f6efe0' if i % 2 else tc); poli([(a - W / 2, F - .2, PB - 1.2), (a + W / 2, F - .2, PB - 1.2), (a + W / 2, F - 1.6, PB - 1.85), (a - W / 2, F - 1.6, PB - 1.85), (a + W / 2, F - 1.62, PB - 2.12), (a, F - 1.62, PB - 2.2), (a - W / 2, F - 1.62, PB - 2.12)], [(0, 1, 2, 3), (3, 2, 4, 5, 6)], M, g, grosor=.02)
    return g


def farola(x, y, noche, giro=0):
    g = vacio('farola', pos=(x, y, .15), rot=(0, 0, giro)); m = metal('#20252b', .45); cil(.16, .13, .7, m, (0, 0, .35), padre=g, bis=.03); cil(.06, .045, 4.6, m, (0, 0, 2.8), padre=g, seg=14); tubos([[(Vector((0, 0, 4.9)), .035), (Vector((0, -.3, 5.25)), .035), (Vector((0, -.7, 5.3)), .035), (Vector((0, -.95, 5.15)), .03)]], m, padre=g)
    cil(.1, .27, .18, m, (0, -.95, 5.05), (math.pi, 0, 0), g); esfera(.17, luz('#ffd9a0', 30 if noche else 1.5), (0, -.95, 4.93), (1, 1, .8), g)
    if noche: l = bpy.data.lights.new('f', 'POINT'); l.energy = 260; l.color = (1, .72, .4); l.shadow_soft_size = .2; o = bpy.data.objects.new('f', l); bpy.context.scene.collection.objects.link(o); o.parent = g; o.location = (0, -.95, 4.7)
    return g


def coche(x, y, c, giro=0, patrulla=False, noche=False, modelo=None):
    """Auto estacionado en la ciudad; el modelo sale de objetos.py (carrocería curva)."""
    import objetos
    return objetos.auto((x, y, 0), giro, modelo or ('sedan' if patrulla else ('deportivo', 'camioneta', 'clasico', 'sedan')[int(abs(x) * 2 + abs(y)) % 4]), c, None, noche, patrulla)


def coche_simple(x, y, c, giro=0, patrulla=False, noche=False):
    g = vacio('coche', pos=(x, y, 0), rot=(0, 0, giro)); P = lambda q: material('pint' + q, lambda n: pbr(n, q, .28, Metallic=.25, Coat__Weight=1., Coat__Roughness=.03)); m = P('#f4f6fa' if patrulla else c); vid = m_vidrio_edificio(); ne = plastico('#0d0e11', .5); cr = metal('#d5dae0', .15)
    # perfil lateral extruido (largo en X)
    def ext(pts, w, mat, b=.09, z=0):
        n = len(pts); vs = [(a, -w / 2, q) for a, q in pts] + [(a, w / 2, q) for a, q in pts]; o = poli(vs, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat, g, suave=True)
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        k = o.modifiers.new('b', 'BEVEL'); k.width = b; k.segments = 4; k.limit_method = 'ANGLE'; k.angle_limit = .3; k.harden_normals = False; return o
    ext([(-2.2, .32), (-2.25, .75), (-2.1, .98), (-1.35, 1.04), (1.0, 1.02), (2.0, .9), (2.2, .72), (2.2, .32)], 1.8, m, .1); ext([(-1.75, 1.0), (-1.25, 1.52), (.15, 1.55), (1.05, 1.0)], 1.56, vid, .06); ext([(-1.3, 1.5), (-1.1, 1.6), (.02, 1.62), (.2, 1.52)], 1.5, m, .04)
    for a in (-.62,): caja((.1, 1.6, .55), m, (a, 0, 1.28), (0, 0, 0), .02, g)
    if patrulla: caja((1.9, 1.83, .42), P('#17306e'), (-.15, 0, .68), r=.03, padre=g); [letra('POLICÍA', plastico('#ffffff'), g, (-.15, s * .93, .7), .32, rot=(1.571, 0, 0 if s < 0 else math.pi), prof=.01) for s in (-1, 1)]; caja((.3, 1.1, .1), ne, (-.5, 0, 1.68), padre=g); caja((.26, .5, .15), luz('#ff2020', 7), (-.5, -.3, 1.74), r=.05, padre=g); caja((.26, .5, .15), luz('#2050ff', 9), (-.5, .3, 1.74), r=.05, padre=g)
    for a in (-1.35, 1.35):
        for s in (-1, 1):
            cil(.37, .37, .26, ne, (a, s * .82, .37), (1.571, 0, 0), g, 40, bis=.05); cil(.23, .23, .28, cr, (a, s * .82, .37), (1.571, 0, 0), g, 32, bis=.02); cil(.43, .43, .1, ne, (a, s * .84, .39), (1.571, 0, 0), g, 40)
            for i in range(5): caja((.05, .3, .17), ne, (a + math.sin(i * 1.257) * .13, s * .82, .37 + math.cos(i * 1.257) * .13), (0, i * 1.257, 0), .01, g)
    for s in (-1, 1): esfera(.15, luz('#fff4d8', 6 if noche else 2.2), (2.1, s * .62, .74), (.5, 1.3, .7), g); caja((.1, .4, .14), luz('#ff1a1a', 2), (-2.2, s * .62, .8), r=.03, padre=g); caja((.18, .22, .14), m, (.75, s * .98, 1.05), r=.04, padre=g); caja((.24, .04, .04), cr, (-.2, s * .92, .88), r=.01, padre=g)
    caja((.08, 1.0, .2), ne, (2.19, 0, .56), padre=g); caja((.06, .5, .13), plastico('#f5f5ee'), (2.24, 0, .4), r=.01, padre=g); caja((4.4, 1.7, .16), ne, (0, 0, .3), padre=g)
    return g


def ciudad(hora='dia', sem=3, patrulla=True, bruma=1.):
    """Calle a lo largo de X. Banqueta cercana y=-6..-3 (actores ~ y=-4.5 a -1 sobre la calle), edificios al fondo en y>7."""
    r = random.Random(sem); noche = hora == 'noche'; escena.preparar_bruma(hora, bruma); escena.cielo(hora, sem)
    S = 160; ban = m_loseta(); asf = m_asfalto(); bor = m_muro('#b8b4ac'); pin = material('pintura', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 5, 7, .7), [(.42, 0.), (.56, 1.)]), rgb('#77787a'), rgb('#f2efe4')), .7))
    poli([(-S, -60, 0), (S, -60, 0), (S, 300, 0), (-S, 300, 0)], [(0, 1, 2, 3)], asf)
    CX = 5.5  # la calle del fondo entra hacia +Y entre x=-CX y CX (cruce)
    for sx in (-1, 1): caja((S, 60, .15), ban, (sx * (CX + S / 2), 4.2 + 30, .075), r=0); caja((S, .22, .19), bor, (sx * (CX + S / 2), 4.2, .095), r=.03); caja((.22, 60, .19), bor, (sx * CX, 34.2, .095), r=.03)
    caja((2 * S, 8, .15), ban, (0, -11, .075), r=0); caja((2 * S, .22, .19), bor, (0, -7, .095), r=.03)
    raya = lambda x, y, w, h: poli([(x - w / 2, y - h / 2, .006), (x + w / 2, y - h / 2, .006), (x + w / 2, y + h / 2, .006), (x - w / 2, y + h / 2, .006)], [(0, 1, 2, 3)], pin)
    for i in range(26): raya(-75 + i * 6, -1.4, 2.6, .14) if abs(-75 + i * 6) > 8 else None
    for i in range(18): raya(0, 9 + i * 5, .14, 2.4)
    for i in range(9): raya(-4.5 + i * 1.12, 5.6, .6, 2.5); raya(-7.6, -6.2 + i * 1.12, 2.5, .6); raya(7.6, -6.2 + i * 1.12, 2.5, .6)
    # manzanas a los lados de la calle del fondo y sobre la avenida
    k = 0
    for sx in (-1, 1):
        x = CX + 3.4
        for i in range(5): w = r.choice((8, 9.5, 11)); edificio(sx * (x + w / 2), 7.6 + 5.5, w, r.randint(2, 5), sem + k, k + sem, noche, sem * 31 + k); x += w + .02; k += 1
        y = 19.5
        for i in range(6): w = r.choice((8, 9.5, 11)); edificio(sx * (CX + 3.4 + 5.5), y + w / 2, w, r.randint(3, 7), sem + k * 2 + 1, k + 2, noche, sem * 17 + k, giro=math.pi / 2 if sx < 0 else -math.pi / 2); y += w + .02; k += 1
    # torres lejanas
    def torre(x, y, w, h, i):
        def f(n):
            s = n('SeparateXYZ', n.coord('Object')); u = n.math('ADD', s.outputs[0], s.outputs[1]); a = n.math('GREATER_THAN', n.math('FRACT', n.math('DIVIDE', u, 2.4)), .22); b = n.math('GREATER_THAN', n.math('FRACT', n.math('DIVIDE', s.outputs[2], 3.4)), .3); v = n.math('MULTIPLY', a, b)
            cel = n('TexWhiteNoise', Vector=n('CombineXYZ', n.math('FLOOR', n.math('DIVIDE', u, 2.4)), n.math('FLOOR', n.math('DIVIDE', s.outputs[2], 3.4)), i)).outputs[0]
            p = pbr(n, n.mezcla(v, rgb(['#b9b4aa', '#7f93a6', '#a88f7c', '#5e7488'][i % 4]), n.mezcla(cel, rgb('#1d3348'), rgb('#4a708f'))), n.math('SUBTRACT', .7, n.math('MULTIPLY', v, .6)), Metallic=n.math('MULTIPLY', v, .4))
            return n('MixShader', n.math('MULTIPLY', v, n.math('GREATER_THAN', cel, .55)), p, n('Emission', Color=rgb('#ffc870'), Strength=2.2)) if noche else p
        m = material(f'torre{i % 4}{noche}', f); caja((w, w, h), m, (x, y, h / 2), r=0); caja((w * .7, w * .7, h * .12), m, (x, y, h * 1.05), r=0)
        if i % 3 == 0: cil(.4, .1, h * .22, metal('#8a929a', .4), (x, y, h * 1.2), seg=8)
    for i in range(34): torre(r.uniform(-170, 170), r.uniform(120, 280), r.uniform(16, 30), r.uniform(40, 125), i)
    # mobiliario urbano
    A = arbol((-9.2, 5.9, .15), 7, 5, tam=.4); B = arbol((9.6, 5.9, .15), 6.4, 9, hojas=('#2a6014', '#7aa82a'), tam=.4); hu = m_muro('#5c4632')
    for i, (x, y) in enumerate([(-17, 5.9), (-25, 5.9), (17.5, 5.9), (26, 5.9), (-7.1, 24), (7.1, 27), (-7.1, 38), (7.1, 42), (-7.1, 54), (7.1, 58)]): copiar(A if i % 2 else B, (x, y, .15), i * 1.3, r.uniform(.8, 1.05))
    for x, y in ((-9.2, 5.9), (9.6, 5.9), (-17, 5.9), (17.5, 5.9)): caja((1.3, 1.3, .05), hu, (x, y, .17), r=.01); toro(.72, .04, metal('#2b3036', .5), (x, y, .2), seg=24)
    for x, y, a in ((-13.2, 4.9, 0), (13.4, 4.9, 0), (-21, 4.9, 0), (21.5, 4.9, 0), (-6.1, 17, 1.571), (6.1, 20, -1.571), (-6.1, 33, 1.571), (6.1, 36, -1.571)): farola(x, y, noche, a)
    for sx in (-1, 1):  # semáforos
        g = vacio('sem', pos=(sx * 6.3, 4.8, .15)); m = metal('#262b30', .5); cil(.09, .07, 5.4, m, (0, 0, 2.7), padre=g, seg=14); caja((.36, .3, 1.05), plastico('#e0a818', .4), (0, -.12, 3.6), r=.05, padre=g)
        for j, (q, on) in enumerate((('#ff2a1a', 1), ('#ffb000', 0), ('#18e060', 0))): esfera(.11, luz(q, 9) if on else plastico('#2a2620', .2), (0, -.27, 3.92 - j * .32), (1, .4, 1), g); cil(.14, .14, .16, plastico('#1a1a1a'), (0, -.32, 3.99 - j * .32), (1.571, 0, 0), g, 20) if 0 else None
    g = vacio('hid', pos=(-7.7, 4.8, .15)); m = plastico('#d3221c', .3); cil(.16, .14, .6, m, (0, 0, .3), padre=g, bis=.02); esfera(.16, m, (0, 0, .62), padre=g); cil(.07, .07, .46, m, (0, 0, .42), (0, 1.571, 0), g); cil(.2, .2, .06, m, (0, 0, .03), padre=g)
    for x in (12, -15.2):  # bancas
        g = vacio('banca', pos=(x, 6.6, .15)); w = m_madera('#a3683a')
        for i in range(4): caja((1.8, .1, .045), w, (0, -.2 + i * .13, .46), r=.01, padre=g); caja((1.8, .04, .1), w, (0, .27 + i * .02, .6 + i * .13), r=.01, padre=g)
        for s in (-.75, .75): caja((.06, .5, .46), metal('#2b3036', .5), (s, 0, .23), padre=g); caja((.06, .06, .6), metal('#2b3036', .5), (s, .32, .75), padre=g)
    cil(.3, .26, .85, m_muro('#2f5a3e'), (7.9, 4.9, .58), bis=.03); cil(.33, .33, .07, metal('#3a4046', .5), (7.9, 4.9, 1.03))
    coche(9.5, 2.9, '#ff1f2e', 0, noche=noche); coche(-22, 2.9, '#00b7ff', 0, noche=noche); coche(21, 2.9, '#ffb400', math.pi, noche=noche); coche(-3, 27, '#2a5fa8', -1.571, noche=noche); coche(3, 42, '#7a2bff', 1.571, noche=noche); coche(-3, 60, '#b8322a', -1.571, noche=noche)
    if patrulla: coche(-5.6, 1.9, '#fff', -.32, True, noche)


# ---------- campo ----------
def campo(hora='dia', sem=1, granja=True, bruma=2.6, pasto=60000):
    """Camino de tierra hacia +Y, pasto real, árboles, granja, montañas. Actores alrededor de y=0."""
    r = random.Random(sem); escena.preparar_bruma(hora, bruma); escena.cielo(hora, sem); from mathutils import noise
    cx = lambda y: 2.2 * math.sin(y * .045) * min(1, max(0, (y + 4) / 14)) - .0
    def alt(x, y):
        d = abs(x - cx(y)); q = min(1, max(0, (d - 2.2) / 5)); R = math.hypot(x, y - 5)
        return (.35 * noise.noise((x * .09, y * .09, sem)) + .1 * noise.noise((x * .4, y * .4, 3))) * q + max(0, R - 38) ** 1.25 * .055 * (.55 + noise.noise((x * .013, y * .013, sem + 7))) + .05 * max(0, .25 - abs(d - 1.0))
    N_ = 230; L = 330; vs = []; pos = lambda i: (abs(i / N_ * 2 - 1) ** 2.2) * (1 if i > N_ / 2 else -1) * L
    for j in range(N_ + 1):
        for i in range(N_ + 1): x, y = pos(i), pos(j) + 6; vs.append((x, y, alt(x, y)))
    fs = [(j * (N_ + 1) + i, j * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i + 1, (j + 1) * (N_ + 1) + i) for j in range(N_) for i in range(N_)]
    def suelo(n):
        g = n('NewGeometry').outputs['Position']; s = n('SeparateXYZ', g); y = s.outputs[1]; am = n.math('MINIMUM', 1, n.math('MAXIMUM', 0, n.math('DIVIDE', n.math('ADD', y, 4), 14))); c = n.math('MULTIPLY', n.math('MULTIPLY', n.math('SINE', n.math('MULTIPLY', y, .045)), 2.2), am)
        d = n.math('ADD', n.math('ABSOLUTE', n.math('SUBTRACT', s.outputs[0], c)), n.math('MULTIPLY', n.math('SUBTRACT', n.ruido(g, 1.1, 5), .5), 1.6)); cam = n.rampa(n.math('DIVIDE', d, 4), [(.4, 1.), (.56, 0.)])
        a = n.ruido(g, .08, 5); b = n.ruido(g, 3.5, 7, .7); pas = n.mezcla(a, n.mezcla(b, rgb('#2f5a12'), rgb('#4f8420')), n.mezcla(b, rgb('#6d8c26'), rgb('#96a83a'))); tie = n.mezcla(n.ruido(g, 2.2, 9, .72), rgb('#6b472a'), rgb('#c09a68')); tie = n.mezcla(n.rampa(n('TexVoronoi', Vector=g, Scale=13).outputs[0], [(.12, .55), (.2, 0.)]), tie, rgb('#d8c6a6'))
        return pbr(n, n.mezcla(cam, pas, tie), .93, n.bump(n.math('ADD', b, n.ruido(g, 26, 5)), .6, .05))
    poli(vs, fs, material('suelo' + str(sem), suelo), nombre='terreno', suave=True)
    # pasto y flores: denso cerca, ralo lejos
    tipos = [(m_hoja('#2f6410', '#6fae26'), .26), (m_hoja('#477a16', '#9cc23c'), .34), (m_hoja('#6d8a24', '#c8c65a'), .42)]; P = [[], [], []]; fl = [[] for _ in range(4)]
    for i in range(pasto):
        q = r.random() ** 1.7; R = 1 + q * 62; a = r.uniform(0, math.tau); x, y = math.sin(a) * R, math.cos(a) * R + 2; d = abs(x - cx(y)) + .7 * noise.noise((x * 1.1, y * 1.1, 0))
        if d < 1.75 or y < -16: continue
        z = alt(x, y); t = 0 if r.random() < .55 else (1 if r.random() < .7 else 2); P[t].append(((x, y, z - .02), (r.uniform(-.2, .2), r.uniform(-.2, .2), 1), r.uniform(0, 6.28), r.uniform(.7, 1.35) * (1 + R * .018) * (.6 if d < 2.6 else 1)))
        if r.random() < .05 * (1 + 2.5 * max(0, noise.noise((x * .16, y * .16, 9)))) and R < 45: fl[r.randrange(4)].append(((x, y, z), (r.uniform(-.2, .2), r.uniform(-.2, .2), 1), r.uniform(0, 6), r.uniform(.8, 1.3)))
    for i, (m, h) in enumerate(tipos): regar(P[i], mata(13, h, .011, m, i), 'pasto')
    for i, (c, ce) in enumerate((('#ffffff', '#ffc21a'), ('#ffd21f', '#b86a10'), ('#e8408a', '#ffe08a'), ('#7a5cf0', '#ffe08a'))):
        g = vacio('flor'); tubos([[(Vector((0, 0, 0)), .008), (Vector((.02, 0, .2)), .007), (Vector((0, 0, .4)), .006)]], m_hoja('#2f6410', '#6fae26'), padre=g, seg=5); vs, fs = [], []
        for k in range(9): a = k / 9 * math.tau; b = len(vs); C, S = math.cos(a), math.sin(a); vs += [(C * .012 - S * w, S * .012 + C * w, .4) for w in (-.008, .008)] + [(C * .065 - S * w, S * .065 + C * w, .415) for w in (.02, -.02)]; fs.append((b, b + 1, b + 2, b + 3))
        poli(vs, fs, plastico(c, .6), g); esfera(.02, plastico(ce, .7), (0, 0, .405), (1, 1, .6), g, 10); regar(fl[i], unir(g, 'flor'), 'flores')
    # cerca de madera
    w = m_madera('#8d7256', .8); y = -8
    for sx in (-1, 1):
        ant = None
        for i in range(24):
            y = -7 + i * 2.6; x = cx(y) + sx * 3.6; z = alt(x, y); caja((.15, .15, 1.45), w, (x, y, z + .55), (r.uniform(-.05, .05), r.uniform(-.05, .05), r.uniform(-.2, .2)), .025, seg=1)
            if ant:
                for h in (.45, .95): a = Vector((ant[0], ant[1], ant[2] + h)); b = Vector((x, y, z + h + r.uniform(-.04, .04))); o = caja((.05, .13, (b - a).length + .2), w, (a + b) / 2, r=.015, seg=1); o.rotation_euler = (b - a).to_track_quat('Z', 'X').to_euler()
            ant = (x, y, z)
    # árboles
    esp = [arbol((-9.5, 10, alt(-9.5, 10)), 9.5, 2, dens=1.25, tam=.36), arbol((12, 17, alt(12, 17)), 8, 6, ('#2c5c12', '#86ac2c'), tam=.4), arbol((-19, 25, alt(-19, 25)), 11, 12, ('#1c4a12', '#4a8a24'), dens=1.2, tam=.34)]
    for i in range(130):
        a = r.uniform(-1.45, 1.45); R = r.uniform(42, 150); x, y = math.sin(a) * R, math.cos(a) * R
        if abs(x - cx(y)) > 7 and not (granja and 8 < x < 40 and y < 62): copiar(r.choice(esp), (x, y, alt(x, y) - .1), r.uniform(0, 6), r.uniform(.7, 1.25))
    # rocas
    from mathutils import noise as nz
    for i in range(26):
        y = r.uniform(-4, 40); x = cx(y) + r.choice((-1, 1)) * r.uniform(2.3, 9); o = esfera(r.uniform(.12, .42), m_muro('#8d8a82'), (x, y, alt(x, y)), (1.2, 1, .7), seg=20, rot=(0, 0, r.uniform(0, 6)))
        for v in o.data.vertices: v.co *= 1 + .5 * nz.noise(v.co * 3.2 + Vector((i, 0, 0)))
    if granja: _granja((19, 34, alt(19, 34)), alt, r)
    # montañas
    for k, (R, H, c) in enumerate(((620, 150, '#4f6a4a'), (900, 300, '#5d6a80'), (1300, 480, '#7484a0'))):
        vs, fs = [], []; A, B = 190, 26
        for j in range(B + 1):
            for i in range(A + 1):
                a = -1.7 + 3.4 * i / A; t = j / B; rr = R + t * R * .55; x, y = math.sin(a) * rr, math.cos(a) * rr; q = nz.ridged_multi_fractal(Vector((x, y, k * 900)) / (R * .42), .95, 2.1, 7, 1., 2.) ; vs.append((x, y, -8 + H * min(1, t * 1.5) ** 1.1 * (.25 + .42 * q)))
        fs = [(j * (A + 1) + i, j * (A + 1) + i + 1, (j + 1) * (A + 1) + i + 1, (j + 1) * (A + 1) + i) for j in range(B) for i in range(A)]
        def f(n, c=c, H=H, k=k):
            p = n('NewGeometry'); s = n('SeparateXYZ', p.outputs['Position']); no = n('SeparateXYZ', p.outputs['Normal']); q = n.ruido(p.outputs['Position'], .012, 8, .68); col = n.mezcla(q, rgb(c), rgb('#8a8272'))
            if k: col = n.mezcla(n.math('MULTIPLY', n.rampa(n.math('ADD', n.math('DIVIDE', s.outputs[2], H * 1.1), n.math('MULTIPLY', n.math('SUBTRACT', q, .5), .5)), [(.42, 0.), (.52, 1.)]), n.rampa(no.outputs[2], [(.35, .3), (.6, 1.)])), col, rgb('#f4f7ff'))
            return pbr(n, col, .95, n.bump(q, .7, 6))
        poli(vs, fs, material(f'mont{k}', f), nombre='montana', suave=True)
    return alt


def _granja(p, alt, r):
    g = vacio('granero', pos=p, rot=(0, 0, -.42)); ro = m_madera('#a3241a', .7); bl = m_madera('#f0ebe0', .7); te = material('techo', lambda n: pbr(n, n.mezcla(n.ruido(n.coord('Object'), 1.2, 6), rgb('#4d5157'), rgb('#7d8288')), .45, n.bump(n('TexWave', Vector=n.coord('Object'), Scale=1.6, bands_direction_='Y').outputs[1], .6, .05), Metallic=.6)); W, D, H = 9, 13, 5
    perf = [(-W / 2, 0), (W / 2, 0), (W / 2, H), (W * .3, H + 2.5), (0, H + 3.7), (-W * .3, H + 2.5), (-W / 2, H)]; n = 7
    poli([(x, -D / 2 + .1, z) for x, z in perf] + [(x, D / 2, z) for x, z in perf], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], ro, g)
    alto = lambda x: H + 2.5 * (W / 2 - abs(x)) / (W * .2) if abs(x) > W * .3 else H + 2.5 + 1.2 * (W * .3 - abs(x)) / (W * .3)
    for i in range(30): x = -W / 2 + .15 + i * .3; h = alto(x) - .1; caja((.27, .08, h), ro, (x, -D / 2 + .05, h / 2), r=.012, padre=g, seg=1)
    for i in range(43):
        for sx in (-1, 1): caja((.08, .27, H), ro, (sx * W / 2, -D / 2 + .15 + i * .3, H / 2), r=.012, padre=g, seg=1)
    for a, b in ((2, 3), (3, 4), (4, 5), (5, 6)):
        A, B = Vector((perf[a][0], 0, perf[a][1])), Vector((perf[b][0], 0, perf[b][1])); d = (B - A).normalized(); q = -.45 if a == 2 else 0; q2 = .45 if b == 6 else 0; A += d * q; B += d * q2; up = Vector((0, 0, .1)); y0, y1 = -D / 2 - .5, D / 2 + .5
        poli([tuple(A + up + Vector((0, y0, 0))), tuple(B + up + Vector((0, y0, 0))), tuple(B + up + Vector((0, y1, 0))), tuple(A + up + Vector((0, y1, 0)))], [(0, 1, 2, 3)], te, g, grosor=.14); o = caja((.12, .3, (B - A).length), bl, (A + B) / 2 + Vector((0, y0, .02)), r=.02, padre=g, seg=1); o.rotation_euler = (B - A).to_track_quat('Z', 'Y').to_euler()
    F = -D / 2 - .05
    for sx in (-1, 1):
        caja((1.9, .12, 3.6), ro, (sx * .97, F, 1.8), r=.02, padre=g)
        for dx in (-.88, .88): caja((.16, .08, 3.6), bl, (sx * .97 + dx, F - .08, 1.8), r=.015, padre=g, seg=1)
        for z in (.1, 1.8, 3.5): caja((1.9, .08, .16), bl, (sx * .97, F - .08, z), r=.015, padre=g, seg=1)
        for z in (.95, 2.65):
            for s in (-1, 1): caja((.14, .07, 2.3), bl, (sx * .97, F - .07, z), (0, s * .8, 0), .015, g, 1)
        caja((.16, .1, H), bl, (sx * (W / 2 - .05), F, H / 2), r=.015, padre=g, seg=1)
    caja((1.7, .12, 1.5), plastico('#1c1512', .9), (0, F, 6.2), padre=g)
    for s in (-1, 1): caja((.16, .1, 1.8), bl, (s * .92, F - .06, 6.2), r=.015, padre=g, seg=1); caja((2, .1, .16), bl, (0, F - .06, 6.2 + s * .84), r=.015, padre=g, seg=1)
    si = vacio('silo', g, (-7.3, 2, 0)); cil(1.9, 1.9, 9, te, (0, 0, 4.5), padre=si, seg=48); esfera(1.92, metal('#c9ced3', .35), (0, 0, 9), (1, 1, .6), si, 40)
    for i in range(9): toro(1.92, .035, metal('#9aa0a6', .4), (0, 0, .6 + i), padre=si)
    # molino de viento
    x, y = -13.5, 38; mo = vacio('molino', pos=(x, y, alt(x, y))); m = metal('#a9b0b6', .4)
    for i in range(4): a = i * 1.571 + .785; tubos([[(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 0)), .06), (Vector((math.cos(a) * .2, math.sin(a) * .2, 10)), .04)]], m, padre=mo); 
    for k in range(6):
        z = 1 + k * 1.6; q = 1.5 - 1.3 * z / 10
        for i in range(4): a = i * 1.571 + .785; P = [Vector((math.cos(b) * q, math.sin(b) * q, z)) for b in (a, a + 1.571)]; tubos([[(P[0], .025), (P[1], .025)]], m, padre=mo, seg=5)
    ru = vacio('rueda', mo, (0, -.5, 10.3), (1.571, 0, 0)); esfera(.2, m, padre=ru)
    for i in range(16): caja((.36, 1.35, .03), m, (math.cos(i * .3927 + 1.571) * 1.15, math.sin(i * .3927 + 1.571) * 1.15, 0), (.0, .45, i * .3927), .01, ru, 1)
    toro(1.3, .03, m, padre=ru); caja((.04, 1.8, .9), plastico('#b3281f'), (0, 1.2, 10.3), padre=mo)
    # pacas
    pa = material('paja', lambda n: pbr(n, n.mezcla(n.ruido(n.coord('Object'), 28, 6, .75, dist=2), rgb('#8a6420'), rgb('#f0cc6a')), .95, n.bump(n.ruido(n.coord('Object'), 40, 5, .8, dist=2), 1., .04)))
    for x, y, a in ((9.5, 14, .5), (13, 22, 1.3), (-8, 22, .2), (7.6, 24, 2.2), (24, 21, .9)): cil(.75, .75, 1.25, pa, (x, y, alt(x, y) + .7), (1.571, 0, a), seg=40, bis=.08)
    for q in ((0, 0, 0), (1.15, 0, 0), (.55, .05, .5)): caja((1.1, .55, .5), pa, (6.0 + q[0], 7.5 + q[1], alt(6.4, 7.5) + .22 + q[2]), (0, 0, .15), .05)
