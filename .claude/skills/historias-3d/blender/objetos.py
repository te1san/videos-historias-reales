"""Carros, barcos y objetos llamativos. crear(tipo, pos, giro, **op) -> vacío padre. El frente de los vehículos apunta a +X."""
from nucleo import *
from mathutils.bvhtree import BVHTree
import mundos
R = math.radians
COLORES = ['#ff1f2e', '#ffb400', '#00b7ff', '#7a2bff', '#19c964', '#ff5a00', '#ff2f9a']


# ---------- materiales ----------
def pintura(c, raya=None):
    """Pintura de auto: base metálica con destellos, laca brillante y, si se pide, dos rayas a lo largo."""
    def f(n):
        v = n.coord('Object'); d = n('TexVoronoi', Vector=v, Scale=420).outputs[1]; b = n.mezcla(n.math('MULTIPLY', n('SeparateColor', d).outputs[0], .22), rgb(c), (1, 1, 1, 1)); lw = n('LayerWeight', .35).outputs[1]
        b = n.mezcla(n.math('MULTIPLY', lw, .55), b, tuple(x * .35 for x in rgb(c)[:3]) + (1,))
        if raya: y = n.math('ABSOLUTE', n('SeparateXYZ', v).outputs[1]); b = n.mezcla(n.math('MULTIPLY', n.math('GREATER_THAN', y, .1), n.math('LESS_THAN', y, .34)), b, rgb(raya))
        return pbr(n, b, .3, Metallic=.45, Coat__Weight=1., Coat__Roughness=.02)
    return material(f'pintura{c}{raya}', f)


def cristal(c='#0c1a26'): return material(f'cristal{c}', lambda n: pbr(n, c, .03, Metallic=.15, Coat__Weight=1., Coat__Roughness=.0, Specular__IOR__Level=.8))
def oro(): return metal('#ffc33a', .16)


# ---------- carrocería ----------
def malla_lisa(anillos, sub=2):
    """Une anillos cerrados de puntos y los redondea. Devuelve vértices y caras ya suavizados."""
    n = len(anillos[0]); vs = [tuple(p) for a in anillos for p in a]; fs = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(len(anillos) - 1) for j in range(n)]; fs += [tuple(range(n))[::-1], tuple((len(anillos) - 1) * n + j for j in range(n))]
    me = bpy.data.meshes.new('liso'); me.from_pydata(vs, [], fs); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return me


def aplicar(o, *cortes, sub=2):
    """Aplica suavizado y recortes (pasos de rueda) para dejar una malla final."""
    if sub: m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = sub
    for c in cortes: m = o.modifiers.new('c', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; me.shade_smooth()
    if hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=.6)
    for c in cortes: bpy.data.objects.remove(c)
    return o


# cuerpo: (x, medio ancho, piso, altura del cofre/cintura) · cabina: (x, medio ancho abajo, medio ancho arriba, techo)
MODELOS = {
    'deportivo': dict(cuerpo=[(-2.26, .8, .46, .84), (-2.18, .93, .3, .98), (-1.7, 1.02, .22, 1.02), (-1.2, 1.03, .18, .99), (-.5, .96, .16, .88), (.35, .94, .16, .84), (1.0, 1.0, .18, .9), (1.45, 1.01, .18, .88), (1.95, .93, .2, .72), (2.3, .76, .27, .5)],
                      cabina=[(-1.75, .62, .5, 1.0), (-1.2, .74, .54, 1.17), (-.6, .79, .57, 1.29), (-.48, .79, .57, 1.3), (.05, .79, .57, 1.3), (.45, .77, .54, 1.2), (1.05, .68, .5, .88)], techo=(-.95, .28), pilar=(-.6, -.48), ejes=(-1.36, 1.42), rueda=.37, aleron=True),
    'clasico': dict(cuerpo=[(-2.12, .55, .42, .74), (-1.98, .72, .34, .9), (-1.45, .84, .28, 1.02), (-.7, .84, .24, 1.0), (.2, .83, .24, .98), (.9, .82, .26, .98), (1.5, .74, .3, .92), (1.95, .6, .36, .78), (2.12, .42, .44, .66)],
                    cabina=[(-1.65, .52, .4, .98), (-1.15, .7, .52, 1.36), (-.45, .76, .58, 1.53), (-.33, .76, .58, 1.54), (.15, .76, .58, 1.53), (.55, .74, .54, 1.4), (.92, .68, .5, .98)], techo=(-1.25, .4), pilar=(-.45, -.33), ejes=(-1.32, 1.32), rueda=.35, redondo=True),
    'camioneta': dict(cuerpo=[(-2.35, .88, .5, 1.12), (-2.28, .98, .42, 1.2), (-1.6, 1.03, .38, 1.22), (-.6, 1.0, .36, 1.2), (.4, 1.0, .36, 1.18), (1.1, 1.03, .38, 1.17), (1.8, 1.0, .4, 1.13), (2.25, .92, .44, 1.02), (2.36, .82, .52, .88)],
                      cabina=[(-2.28, .82, .7, 1.2), (-2.12, .86, .73, 1.84), (-1.1, .88, .75, 1.92), (-.98, .88, .75, 1.92), (-.02, .88, .75, 1.92), (.1, .88, .75, 1.91), (.55, .86, .72, 1.82), (1.2, .8, .66, 1.18)], techo=(-2.2, .5), pilar=(-1.1, -.98, -.02, .1), ejes=(-1.42, 1.48), rueda=.45),
    'sedan': dict(cuerpo=[(-2.36, .78, .44, .92), (-2.26, .9, .34, 1.0), (-1.6, .95, .28, 1.02), (-.6, .93, .25, .98), (.4, .93, .25, .96), (1.2, .95, .27, .95), (1.85, .91, .29, .86), (2.3, .8, .34, .72), (2.4, .66, .42, .62)],
                  cabina=[(-1.75, .66, .5, 1.0), (-1.15, .77, .57, 1.36), (-.5, .8, .6, 1.45), (-.38, .8, .6, 1.46), (.2, .8, .6, 1.45), (.6, .78, .57, 1.34), (1.25, .7, .52, .97)], techo=(-1.05, .45), pilar=(-.5, -.38), ejes=(-1.4, 1.46), rueda=.36)}


def rueda(g, x, s, r, c, y):
    """Llanta con dibujo, rin de estrella, disco y freno de color. El vacío gira para rodar."""
    k = vacio('rueda', g, (x, s * y, r)); ne = material('hule', lambda n: pbr(n, '#0b0b0d', .72, n.bump(n('TexWave', Vector=n.coord('Object'), Scale=9, bands_direction_='DIAGONAL').outputs[1], .35, .01))); cr = metal('#dfe4ea', .12); os_ = plastico('#101114', .3)
    toro(r * .8, r * .2, ne, padre=k, rot=(1.571, 0, 0), seg=56, esc=(1, 1, 1.75)); cil(r * .8, r * .8, .2, os_, (0, 0, 0), (1.571, 0, 0), k, 48); toro(r * .67, .018, cr, (0, s * .125, 0), (1.571, 0, 0), k, 48); cil(r * .42, r * .42, .02, metal('#8b8f95', .35), (0, s * .103, 0), (1.571, 0, 0), k, 40)
    for i in range(5):
        a = i / 5 * math.tau
        for d in (-.13, .13): caja((.036, .035, r * .6), cr, (math.sin(a + d) * r * .36, s * .125, math.cos(a + d) * r * .36), (0, a + d * .6, 0), .01, k)
    cil(.055, .05, .05, cr, (0, s * .135, 0), (1.571, 0, 0), k, 24, bis=.01); caja((.07, .03, .16), plastico(c, .25), (r * .4, s * .112, 0), r=.02, padre=g).location = (x + r * .4, s * (y + .112), r); return k


def auto(pos=(0, 0, 0), giro=0, modelo='deportivo', color='#ff1f2e', raya=None, noche=False, patrulla=False, taxi=False, placa='SANTI 3D', padre=None, **_):
    """Auto con carrocería curva, vidrios, rines, faros y juntas de puertas pegadas a la lámina."""
    if modelo not in MODELOS: raise ValueError('modelo de auto: ' + ', '.join(MODELOS))
    M = MODELOS[modelo]; color = '#f4f6fa' if patrulla else '#ffc400' if taxi else color; g = vacio('auto', padre, pos, (0, 0, giro)); r = M['rueda']; P = pintura(color, raya); ne = plastico('#0c0d10', .42); cr = metal('#dfe4ea', .12); vid = cristal()
    def ring(x, w, b, h): q = [(0, b), (w * .8, b), (w * .97, b + .1), (w, b + (h - b) * .5), (w * .97, h - .12), (w * .86, h - .01), (w * .45, h + .03)]; return [(x, y, z) for y, z in q] + [(x, 0, h + .04)] + [(x, -y, z) for y, z in q[:0:-1]]
    c = objeto('carroceria', malla_lisa([ring(*q) for q in M['cuerpo']]), P, g); anc = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(M['cuerpo'], M['cuerpo'][1:]) if a[0] <= x <= b[0])
    # Los recortes se hacen en el origen y luego vuelven a su lugar
    c.parent = None; co = [cil(r * 1.13, r * 1.13, 3, ne, (x, 0, r * 1.02), (1.571, 0, 0), seg=48) for x in M['ejes']]; aplicar(c, *co); c.parent = g
    cint = lambda x: next(a[3] + (b[3] - a[3]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(M['cuerpo'], M['cuerpo'][1:]) if a[0] <= x <= b[0]) - .07
    def cab(x, wb, wt, h): z = cint(x); h = max(h, z + .03); q = [(wb, z - .06), (wb * .98, z + .02), (wb + (wt - wb) * .55, z + (h - z) * .55), (wt + .02, h - .06), (wt * .82, h)]; return [(x, 0, z - .06)] + [(x, y, k) for y, k in q] + [(x, 0, h + .02)] + [(x, -y, k) for y, k in q[::-1]]
    v = objeto('cabina', malla_lisa([cab(*q) for q in M['cabina']]), vid); v.data.materials.append(P); aplicar(v); v.parent = g
    if len(v.data.materials) < 2: v.data.materials.append(P)
    pil = [M['pilar'][i:i + 2] for i in range(0, len(M['pilar']), 2)]; t0, t1 = M['techo']
    for f in v.data.polygons:
        x, y, z = f.center
        f.material_index = 1 if (f.normal.z > .72 and t0 < x < t1) or any(a - .01 < x < b + .01 for a, b in pil) else 0
    dg = [BVHTree.FromPolygons([q.co[:] for q in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for o in (c, v)]
    def sobre(o, d):  # punto exacto de la lámina visto desde afuera
        h = [q for q in (t.ray_cast(Vector(o), Vector(d)) for t in dg) if q[0]]; return min(h, key=lambda q: q[3])[0] if h else None
    lado = lambda x, z, s, e=.004: (lambda q: q + Vector((0, s * e, 0)) if q else None)(sobre((x, s * 3, z), (0, -s, 0)))
    def junta(pts, s, w=.007, m=None): q = [p for p in (lado(x, z, s, 0) for x, z in pts) if p]; len(q) > 2 and tubos([[(p, w) for p in q]], m or ne, 'junta', g)
    L = lambda a, b, k=9: [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)]
    ps = [M['pilar'][0] - .04, M['cabina'][-2][0] + .2] if len(pil) == 1 else [M['ejes'][0] + r + .22, M['pilar'][2] + .06, M['cabina'][-2][0] + .3]
    for s in (-1, 1):
        zb = M['cuerpo'][4][2] + .14
        for x in ps: junta(L((x, zb), (x, cint(x) + .02)), s)
        junta(L((ps[0], zb), (ps[-1], zb), 14), s); junta(L((M['ejes'][0] + r * 1.4, r * .82), (M['ejes'][1] - r * 1.4, r * .82), 14), s, .022, cr if modelo in ('clasico', 'sedan') else ne)
        for x in ps[1:]: (p := lado(x - .24, cint(x - .24) - .1, s)) and caja((.2, .035, .035), cr, p, r=.014, padre=g)
        x = ps[-1] - .1; p = lado(x, cint(x) + .08, s)
        if p: caja((.05, .2, .03), ne, p + Vector((0, s * .06, 0)), r=.01, padre=g); esfera(.12, P, p + Vector((.02, s * .2, .04)), (.7, 1.15, .75), g); caja((.01, .19, .11), metal('#e8f2ff', .03), p + Vector((-.065, s * .2, .04)), r=.004, padre=g)
        for x in M['ejes']: rueda(g, x, s, r, '#ffb400' if color[1:3].lower() == 'ff' and color != '#ffb400' else '#ff2a2a', anc(x) - .12)
        zf = M['cuerpo'][-2][3] - .1; f = sobre((4, s * .58, zf), (-1, 0, 0)); a = sobre((-4, s * .6, M['cuerpo'][1][3] - .14), (1, 0, 0)); lf = luz('#fff6dd', 16 if noche else 5); lr = luz('#ff1414', 9 if noche else 3)
        if f:
            if M.get('redondo'): toro(.15, .028, cr, f + Vector((.0, 0, .02)), (0, 1.571, 0), g); esfera(.145, lf, f + Vector((-.03, 0, .02)), (.55, 1, 1), g)
            else: caja((.12, .36, .1), ne, f + Vector((-.02, 0, 0)), (0, 0, -s * .3), .035, g); caja((.03, .3, .026), lf, f + Vector((.045, 0, .022)), (0, 0, -s * .3), .01, g); [esfera(.036, lf, f + Vector((.03, s * q, -.02)), padre=g, seg=16) for q in (-.08, .02)]
        if a and M.get('redondo'): esfera(.085, lr, a, (.5, 1, 1.35), g)
    a = sobre((-4, 0, M['cuerpo'][1][3] - .14), (1, 0, 0)); f = sobre((4, 0, M['cuerpo'][-1][2] + .14), (-1, 0, 0)); w = M['cuerpo'][-1][1]
    if a and not M.get('redondo'): caja((.05, M['cuerpo'][0][1] * 1.75, .05), luz('#ff1414', 9 if noche else 3), a + Vector((.0, 0, 0)), r=.015, padre=g)
    if f:
        caja((.06, w * 1.25, .17), ne, f + Vector((-.005, 0, 0)), r=.02, padre=g); [caja((.03, w * 1.2, .012), cr, f + Vector((.028, 0, -.055 + i * .037)), r=.004, padre=g) for i in range(4)]
        if modelo in ('clasico', 'sedan'): cil(.045, .045, w * 2.3, cr, f + Vector((.06, 0, -.14)), (1.571, 0, 0), g, 20, bis=.01)
    for p, s in ((sobre((-4, 0, M['cuerpo'][1][2] + .28), (1, 0, 0)), -1),):
        if p: caja((.02, .5, .15), plastico('#fffbe8', .4), p + Vector((s * .012, 0, 0)), r=.006, padre=g); mundos.letra(placa, plastico('#20307a'), g, p + Vector((s * .028, 0, 0)), .105, rot=(1.571, 0, -1.571), prof=.003)
    for s in (-1, 1): cil(.045, .05, .16, cr, (M['cuerpo'][0][0] + .1, s * .42, M['cuerpo'][0][2] + .02), (0, 1.571, 0), g, 24)
    if M.get('aleron'): h = M['cuerpo'][1][3]; caja((.3, 1.7, .035), P, (-2.02, 0, h + .24), (0, -.12, 0), .015, g); [caja((.12, .03, .24), ne, (-1.98, s * .6, h + .11), (0, .2, 0), .01, g) for s in (-1, 1)]; [caja((.24, .02, .14), P, (-2.02, s * .85, h + .22), r=.008, padre=g) for s in (-1, 1)]; caja((.32, 1.5, .03), ne, (2.12, 0, .2), r=.012, padre=g)
    top = max(q[3] for q in M['cabina'])
    if modelo == 'camioneta': [tubos([[(Vector((x, s * .66, top + .06)), .022) for x in (-1.9, -1.2, -.5, .2)]], cr, 'riel', g) for s in (-1, 1)]
    if patrulla:
        x = sum(M['techo']) / 2; caja((.3, 1.1, .08), ne, (x, 0, top + .05), r=.03, padre=g); [caja((.26, .48, .14), luz(q, 9), (x, s * .3, top + .13), r=.05, padre=g) for s, q in ((-1, '#ff2020'), (1, '#2050ff'))]
        for s in (-1, 1): (p := lado(-.1, cint(-.1) - .3, s)) and mundos.letra('POLICÍA', plastico('#17306e'), g, p + Vector((0, s * .012, 0)), .3, rot=(1.571, 0, 0 if s < 0 else math.pi), prof=.004)
    if taxi: x = sum(M['techo']) / 2; caja((.2, .55, .17), luz('#fff2c0', 3), (x, 0, top + .1), r=.05, padre=g); [mundos.letra('TAXI', ne, g, (x + s * .105, 0, top + .1), .14, rot=(1.571, 0, s * 1.571), prof=.004) for s in (-1, 1)]
    return g


# ---------- agua ----------
def casco(L, w, h, mat, g, z=0, borda=.05):
    """Casco de barco: popa recta y proa afilada que sube."""
    A = []
    for i in range(12):
        t = i / 11; x = -L / 2 + L * t; k = (1 - max(0, (t - .35) / .65) ** 2.3) * w + .02; s = .35 * h * max(0, t - .4) ** 1.6; b = z + .55 * h * max(0, (t - .6) / .4) ** 2
        A.append([(x, 0, b), (x, k * .55, b + h * .18), (x, k * .9, b + h * .5), (x, k, z + h + s)] + [(x, k - borda, z + h + s), (x, 0, z + h + s - .02), (x, -k + borda, z + h + s)] + [(x, -k, z + h + s), (x, -k * .9, b + h * .5), (x, -k * .55, b + h * .18)])
    return aplicar(objeto('casco', malla_lisa(A), mat, g), sub=1)


def lancha(pos=(0, 0, 0), giro=0, color='#ff1f2e', **_):
    g = vacio('lancha', None, pos, (0, 0, giro)); bl = plastico('#fdfdfd', .16); cr = metal('#e4e8ee', .1); casco(6.2, 1.15, 1.0, bl, g, -.35); casco(6.26, 1.17, .3, pintura(color), g, .02)
    caja((2.4, 1.7, .05), mundos.m_madera('#b9814a'), (-1.4, 0, .74), r=.01, padre=g); caja((.9, 1.6, .5), bl, (-.1, 0, .95), r=.12, padre=g)
    vs = [(.3, -.85, 1.12), (.3, .85, 1.12), (-.15, .75, 1.65), (-.15, -.75, 1.65)]; poli(vs, [(0, 1, 2, 3)], cristal('#123a55'), g, grosor=.02); tubos([[(Vector(v), .02) for v in (vs[0], vs[3], vs[2], vs[1])]], cr, padre=g)
    for y in (-.45, .45): caja((.55, .6, .16), tela('#fff4e0', 'cuero'), (-1.1, y, .98), r=.07, padre=g); caja((.14, .6, .6), tela(color, 'cuero'), (-1.38, y, 1.25), (0, -.15, 0), .06, g)
    toro(.2, .02, plastico('#15161a'), (-.55, -.45, 1.3), (0, 1.1, 0), g); caja((.45, .5, .7), plastico('#15161a', .2), (-3.15, 0, .75), (0, .1, 0), .12, g); caja((.2, .14, .9), plastico('#15161a'), (-3.15, 0, .1), r=.05, padre=g)
    for s in (-1, 1): tubos([[(Vector((x, s * y, z)), .02) for x, y, z in ((.6, 1.0, 1.1), (1.4, .85, 1.35), (2.3, .5, 1.45), (2.9, .06, 1.5))]], cr, padre=g)
    return g


def velero(pos=(0, 0, 0), giro=0, color='#ff5a00', **_):
    g = vacio('velero', None, pos, (0, 0, giro)); casco(7, 1.05, 1.0, plastico('#ffffff', .2), g, -.35); caja((2.4, 1.1, .4), plastico('#ffffff', .2), (.1, 0, .85), r=.1, padre=g); cil(.07, .04, 8.4, metal('#e8ebf0', .2), (.6, 0, 4.9), padre=g, seg=14); cil(.04, .04, 3.4, metal('#e8ebf0', .2), (-1.05, 0, 1.45), (0, 1.571, 0), g, 12)
    for m, a, b, c, f in ((tela('#ffffff'), (.5, 1.6), (.5, 8.9), (-2.7, 1.55), .55), (tela(color), (.75, 8.2), (3.4, 1.25), (.75, 1.6), .5)):
        K = 14; vs, fs, ix = [], [], {}
        for i in range(K + 1):
            for j in range(K + 1 - i): u, v = i / K, j / K; w = 1 - u - v; ix[i, j] = len(vs); vs.append((a[0] * w + b[0] * u + c[0] * v, f * 27 * u * v * w * .8 + f * v * .3, a[1] * w + b[1] * u + c[1] * v))
        for i in range(K):
            for j in range(K - i): fs.append((ix[i, j], ix[i + 1, j], ix[i, j + 1])); i + j < K - 1 and fs.append((ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]))
        poli(vs, fs, m, g, 'vela', True, grosor=.01)
    return g


def delfin(pos=(0, 0, 0), giro=0, esc=1, color='#5f86a8', **_):
    """Delfín saltando en arco."""
    g = vacio('delfin', None, pos, (0, 0, giro), esc); m = material(f'delfin{color}', lambda n: pbr(n, n.mezcla(n.rampa(n('SeparateXYZ', n('NewGeometry').outputs['Normal']).outputs[2], [(.0, 1.), (.35, 0.)]), rgb(color), rgb('#e9f1f6')), .16, Coat__Weight=1., Coat__Roughness=.04)); C = lambda t: Vector((-1.25 + 2.5 * t, 0, .95 - 1.5 * (t - .55) ** 2 * 2)); rad = [.05, .1, .17, .24, .29, .31, .31, .29, .25, .2, .1, .07, .03]
    tubos([[(C(i / 12), q) for i, q in enumerate(rad)]], m, 'cuerpo', g, 20); ta = lambda p, f, pos, rot: poli(p, f, m, g, 'aleta', True, pos, rot, .05)
    ta([(0, 0, 0), (.42, 0, 0), (.02, 0, .4), (-.1, 0, .42)], [(0, 1, 2, 3)], C(.5) + Vector((-.15, 0, .27)), (0, 0, 0)); [ta([(0, 0, 0), (.25, 0, 0), (-.12, s * .5, -.18), (-.2, s * .48, -.18)], [(0, 1, 2, 3)], C(.68) + Vector((0, s * .22, -.12)), (0, 0, 0)) for s in (-1, 1)]; [ta([(0, 0, 0), (.16, 0, 0), (-.2, s * .42, -.05), (-.3, s * .4, -.05)], [(0, 1, 2, 3)], C(0), (0, .3, 0)) for s in (-1, 1)]
    for s in (-1, 1): esfera(.028, plastico('#08090c', .05), C(.83) + Vector((0, s * .2, .04)), padre=g, seg=14)
    return g


# ---------- objetos para sorprender ----------
def moneda(p, rot, g, r=.13): return cil(r, r, .03, oro(), p, rot, g, 26, bis=.008)


def dinero(pos=(0, 0, 0), giro=0, esc=1, **_):
    """Montaña de billetes amarrados y monedas."""
    g = vacio('dinero', None, pos, (0, 0, giro), esc); r = random.Random(3); ve = material('billete', lambda n: pbr(n, n.mezcla(n.math('GREATER_THAN', n.math('FRACT', n.math('MULTIPLY', n('SeparateXYZ', n.coord('Object')).outputs[2], 55)), .5), rgb('#3fae62'), rgb('#d9f5df')), .7)); ci = tela('#fff1b8')
    for k, (n, z) in enumerate(((5, 0), (4, 1), (3, 2), (2, 3), (1, 4))):
        for i in range(n):
            for j in range(max(1, n - 2)): p = Vector(((i - (n - 1) / 2) * .5, (j - (max(1, n - 2) - 1) / 2) * .28, .1 + z * .2)); a = r.uniform(-.12, .12); caja((.46, .22, .18), ve, p, (0, 0, a), .015, g); caja((.1, .226, .186), ci, p, (0, 0, a), .01, g)
    for i in range(60): a = r.uniform(0, 6.28); q = r.uniform(.9, 1.6); moneda((math.cos(a) * q, math.sin(a) * q * .7, .02 + r.random() * .05), (r.uniform(-.3, .3), r.uniform(-.3, .3), 0), g)
    return g


def cofre(pos=(0, 0, 0), giro=0, esc=1, color='#8a4a1e', **_):
    """Cofre abierto que brilla por dentro, lleno de oro y joyas."""
    g = vacio('cofre', None, pos, (0, 0, giro), esc); w = mundos.m_madera(color); o = oro(); r = random.Random(5)
    for d, p in (((1.5, .1, .7), (0, -.45, .35)), ((1.5, .1, .7), (0, .45, .35)), ((.1, 1, .7), (-.7, 0, .35)), ((.1, 1, .7), (.7, 0, .35)), ((1.5, 1, .08), (0, 0, .04))): caja(d, w, p, r=.02, padre=g)
    for x in (-.66, 0, .66): caja((.12, 1.04, .74), o, (x, 0, .37), r=.015, padre=g) if x else caja((.3, .06, .34), o, (0, -.51, .5), r=.03, padre=g)
    t = vacio('tapa', g, (0, .48, .72), (-1.15, 0, 0)); K = 12
    for i in range(K): a = (i + .5) / K * math.pi; caja((1.5, .3, .07), w, (0, -.48 + math.cos(a) * .5, math.sin(a) * .42), (-(a - math.pi / 2), 0, 0), .01, t)
    for x in (-.66, .66): [caja((.12, .3, .09), o, (x, -.48 + math.cos((i + .5) / K * math.pi) * .51, math.sin((i + .5) / K * math.pi) * .43), (-((i + .5) / K * math.pi - math.pi / 2), 0, 0), .01, t) for i in range(K)]
    esfera(.68, o, (0, 0, .52), (.95, .6, .42), g, 32); [moneda((r.uniform(-.55, .55), r.uniform(-.34, .34), .74 + r.random() * .1), (r.uniform(-.8, .8), r.uniform(-.8, .8), 0), g, .11) for _ in range(46)]
    for i, c in enumerate(('#ff2050', '#20c0ff', '#30e070', '#b040ff', '#ff2050')): me = esfera(.1, cristal(c), (-.45 + i * .22, r.uniform(-.25, .1), .84), padre=g, seg=6); me.data.shade_flat()
    l = bpy.data.lights.new('b', 'POINT'); l.energy = 60; l.color = (1, .7, .25); l.shadow_soft_size = .3; q = bpy.data.objects.new('b', l); bpy.context.scene.collection.objects.link(q); q.parent = g; q.location = (0, -.1, 1.25); return g


def trofeo(pos=(0, 0, 0), giro=0, esc=1, texto='1', **_):
    import fantasia
    g = vacio('trofeo', None, pos, (0, 0, giro), esc); o = oro(); caja((.75, .75, .3), fantasia.marmol('#2a1f4a', '#c9a0ff'), (0, 0, .15), r=.03, padre=g); fantasia.torno([(.3, .3), (.3, .36), (.1, .44), (.07, .62), (.12, .7), (.34, .86), (.46, 1.15), (.5, 1.5), (.46, 1.5), (.4, 1.16), (.02, .9)], o, g, seg=56)
    for s in (-1, 1): tubos([[(Vector((s * x, 0, z)), .035) for x, z in ((.47, 1.4), (.68, 1.42), (.76, 1.25), (.66, 1.05), (.42, .98))]], o, padre=g, seg=12)
    mundos.letra(texto, plastico('#fff3c0', .2), g, (0, -.47, 1.2), .4, prof=.03); return g


def ovni(pos=(0, 0, 3), giro=0, esc=1, color='#39ffb0', rayo=True, **_):
    import fantasia
    g = vacio('ovni', None, pos, (0, .06, giro), esc); m = metal('#c9d2e4', .14); fantasia.torno([(.05, -.3), (.7, -.26), (1.5, -.08), (1.95, .04), (1.5, .16), (.85, .32), (.05, .36)], m, g, seg=72); esfera(.8, cristal('#1f7f8f'), (0, 0, .3), (1, 1, .78), g, 40); toro(1.28, .05, luz(color, 7), (0, 0, -.13), padre=g, seg=64)
    for i in range(14): a = i / 14 * math.tau; esfera(.09, luz(('#ffd23f', '#ff4fa0', color)[i % 3], 9), (math.cos(a) * 1.72, math.sin(a) * 1.72, .08), padre=g, seg=14)
    if rayo:
        h = max(1, pos[2] / esc - .25); mr = material(f'rayo{color}', lambda n: n('MixShader', n.math('MULTIPLY', n.rampa(n.math('DIVIDE', n.math('ADD', n('SeparateXYZ', n.coord('Object')).outputs[2], h / 2), h), [(0, .06), (1, .45)]), n.math('SUBTRACT', 1, n('LayerWeight', .5).outputs[1])), n('BsdfTransparent'), n('Emission', Color=rgb(color), Strength=2.2))); q = cil(1.5, .6, h, mr, (0, 0, -.25 - h / 2), padre=g, seg=48); q.visible_shadow = False
    return g


def regalo(pos=(0, 0, 0), giro=0, esc=1, color='#7a2bff', color2='#ffd23f', **_):
    g = vacio('regalo', None, pos, (0, 0, giro), esc); a, b = plastico(color, .25), plastico(color2, .2); caja((1, 1, .85), a, (0, 0, .43), r=.03, padre=g); caja((1.1, 1.1, .2), a, (0, 0, .92), r=.03, padre=g)
    for d in ((.2, 1.13, 1.06), (1.13, .2, 1.06)): caja(d, b, (0, 0, .515), r=.015, padre=g)
    for i in range(6): t = i / 6 * math.tau; toro(.2, .06, b, (math.cos(t) * .2, math.sin(t) * .2, 1.18), (1.571, 0, t), g, 28, (1, .75, 1))
    esfera(.1, b, (0, 0, 1.16), padre=g); return g


TIPOS = dict(auto=auto, lancha=lancha, velero=velero, delfin=delfin, dinero=dinero, cofre=cofre, trofeo=trofeo, ovni=ovni, regalo=regalo)


def biblioteca():
    import cosas, hogar, naturaleza; [TIPOS.setdefault(n, f) for n, (f, _, _) in cosas.CATALOGO.items()]


def crear(d, base=(0, 0, 0)):
    """d viene del guion: {"tipo": "auto", "modelo": "deportivo", "color": "#ff1f2e", "x": 2, "y": 3, "z": 0, "giro": 20}"""
    d = dict(d); t = d.pop('tipo'); biblioteca()
    if t not in TIPOS: raise ValueError(f'objeto "{t}" no existe; hay: ' + ', '.join(TIPOS) + '. Constrúyelo en objetos.py.')
    return TIPOS[t](pos=(base[0] + d.pop('x', 0), base[1] + d.pop('y', 2.5), base[2] + d.pop('z', 3 if t == 'ovni' else 0)), giro=R(d.pop('giro', 0)), **d)
