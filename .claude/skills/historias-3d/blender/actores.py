"""Los personajes fijos del canal y su ropero. Unidades internas: el muñeco mide ~5.4; se escala a metros.
Mira hacia -Y. Uso: a = Actor('santi', traje='policia'); a.cara('feliz', habla=.5); a.pose(brazoD=(..))"""
import json, os
from nucleo import *
import caras
AQUI = os.path.dirname(os.path.abspath(__file__))
ELENCO = json.load(open(AQUI + '/../assets/elenco.json')); TRAJES = json.load(open(AQUI + '/../assets/trajes.json'))
ESC = .335  # 5.4 -> 1.8 m
HX, HY, HZ = .74, .68, .68  # media cabeza


def cabeza_mat(p, img):
    def f(n):
        v = n.coord('Object')
        x = n('SeparateXYZ', v); u = n('CombineXYZ', n.math('ADD', n.math('DIVIDE', x.outputs[0], 1.5), .5), n.math('ADD', n.math('DIVIDE', x.outputs[2], 1.5), p.get('caraY', .56)), 0)
        t = n('TexImage', Vector=u, extension_='CLIP', image_=img, interpolation_='Cubic')
        no = n('SeparateXYZ', n('NewGeometry').outputs['Normal'])  # máscara por posición, no por normal
        a = n.math('MULTIPLY', t.outputs[1], n.math('LESS_THAN', x.outputs[1], 0))
        c = n.mezcla(a, rgb(p['piel']), t.outputs[0])
        return pbr(n, c, .4, Subsurface__Weight=n.math('MULTIPLY', n.math('SUBTRACT', 1, a), .16), Subsurface__Radius=(.12, .04, .02), Subsurface__Scale=.25, Coat__Weight=.15, Coat__Roughness=.25)
    return material('cabeza' + p['id'] + str(id(img)), f)


def sup(az, el, off=0., n=4.2, hx=HX, hy=HY, hz=HZ):
    """Punto sobre la cabeza (superelipsoide) mirando a azimut az (0=frente, + = su izquierda) y elevación el."""
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    k = (abs(d.x / hx) ** n + abs(d.y / hy) ** n + abs(d.z / hz) ** n) ** (-1 / n)
    return d * k + d * off


def mechones(lista, mat, padre, nombre='pelo'):
    """lista: (puntos, ancho, grosor). Mechón plano, grueso al centro y en punta, con quilla y UV a lo largo."""
    vs, fs, uv = [], [], []; S = 10; K = 12
    for pts, w, g in lista:
        P = [Vector(q) for q in pts]
        def bez(t):
            q = P[:]
            while len(q) > 1: q = [q[i].lerp(q[i + 1], t) for i in range(len(q) - 1)]
            return q[0]
        b = len(vs); us = random.random() * 9
        for i in range(K + 1):
            t = i / K; c = bez(t); d = (bez(min(1, t + .03)) - bez(max(0, t - .03))).normalized()
            fuera = Vector((c.x, c.y, c.z + .15)); fuera = (fuera - d * fuera.dot(d))
            fuera = fuera.normalized() if fuera.length > .01 else Vector((0, -1, 0)); lado = d.cross(fuera)
            r = (min(1, (t + .22) / .5) ** .7) * (1 - t ** 2.6) ** .85 + .012
            for j in range(S):
                a = j / S * math.tau; ca, sa = math.cos(a), math.sin(a)
                vs.append(tuple(c + lado * ca * w * r + fuera * (sa * g * r * (1.15 if sa > 0 else .5) - abs(ca) ** 2 * g * .5 * r)))
        for i in range(K):
            for j in range(S):
                k = (j + 1) % S; fs.append((b + i * S + j, b + i * S + k, b + (i + 1) * S + k, b + (i + 1) * S + j))
                uv += [(us + j / S, i / K), (us + (j + 1) / S, i / K), (us + (j + 1) / S, (i + 1) / K), (us + j / S, (i + 1) / K)]
        fs.append(tuple(b + K * S + j for j in range(S))); uv += [(us, 1)] * S
    me = bpy.data.meshes.new(nombre); me.from_pydata(vs, [], fs); l = me.uv_layers.new(name='UV'); l.data.foreach_set('uv', [c for u in uv for c in u]); me.update()
    o = objeto(nombre, me, mat, padre); s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; s.render_levels = 1
    return o


def pelo(p, cab, gorro):
    h = p.get('pelo') or {'estilo': 'calvo'}; e = h['estilo']
    if e == 'calvo': return
    r = random.Random(p['id']); U = r.uniform; m = cabello(h['color'], h.get('color2')); L = []; R = math.radians
    casco = lambda off, corte: [sup(a, el, off) for a, el in corte]
    # casquete base para que no se vea piel entre mechones
    vs, fs = [], []; A = 40; E = 14
    lim = lambda a: h.get('frente', .42) if abs(a) < 1.0 else (-.12 if abs(a) < 1.9 else h.get('nuca', -.55))
    for i in range(E + 1):
        for j in range(A):
            a = (j / A) * math.tau - math.pi; l = lim(a); vs.append(tuple(sup(a, R(89) + (l - R(89)) * i / E, .035)))
    for i in range(E):
        for j in range(A): k = (j + 1) % A; fs.append((i * A + j, i * A + k, (i + 1) * A + k, (i + 1) * A + j))
    fs.append(tuple(range(A))[::-1]); poli(vs, fs, m, cab, 'casquete', True)

    def capa(n, el0, fin, off, w, g, punta, lev=.0, az=(-math.pi, math.pi), giro=.25):
        for i in range(n):
            a = az[0] + (az[1] - az[0]) * (i + .5 + U(-.3, .3)) / n; f = fin(a) + U(-.08, .08); d = U(-giro, giro)
            e0 = R(el0) + U(-.1, .1); q = lambda t: a + d * t; el = lambda t: e0 + (f - e0) * t
            P = [sup(q(0), el(0), off - .02), sup(q(.3), el(.3), off + lev), sup(q(.65), el(.65), off + lev * 1.1), sup(q(1), el(1), off + punta * U(.6, 1.3))]
            if punta > .12: P[3].z += punta * .25
            L.append((P, w * U(.85, 1.2), g))
    k = .45 if gorro else 1
    if e == 'picos':
        fl = lambda a: .12 + .07 * math.cos(a * 4.3 + .6) if abs(a) < .95 else (-.34 if abs(a) < 1.7 else -.74)
        capa(24, 40, fl, .05, .22, .11, .22 * k, .05, giro=.3); capa(17, 60, lambda a: fl(a) + .2, .1, .27, .14, .34 * k, .08, giro=.45)
        if not gorro:  # volumen despeinado: capas que nacen en la coronilla y abren hacia afuera
            capa(14, 76, lambda a: .42, .17, .29, .16, .4, .15, giro=.6); capa(10, 84, lambda a: .72, .27, .3, .17, .36, .2, giro=.7)
            for i in range(9):
                a = i / 9 * math.tau + U(-.25, .25); q = .16 + .2 * (i % 3) / 2; b = Vector((math.sin(a) * q, .06 + math.cos(a) * q, HZ + .1)); d = Vector((math.sin(a) * .34 + .16, math.cos(a) * .26 - .1, .34 * U(.8, 1.25)))
                L.append(([b + Vector((0, 0, -.12)), b + Vector((d.x * .1, d.y * .1, .24)), b + Vector((d.x * .55, d.y * .55, .36)), b + d], .25, .15))
    elif e == 'bob':
        fl = lambda a: .12 if abs(a) < .8 else (-.35 if abs(a) < .98 else -.92)
        def larga(n, w, off, corte):
            for i in range(n):
                a = -math.pi + math.tau * (i + .5) / n
                if abs(a) < .7: continue
                b = sup(a, .25, off + .06 * (abs(a) < 1.5)); off_ = off * (.3 if gorro else 1); t = U(-.05, .05)
                L.append(([sup(a, R(80), off_ * .6), sup(a, R(48), off_ + (.0 if gorro else .1)), b + Vector((0, 0, -.5)) + Vector((b.x, b.y, 0)) * .14, Vector((b.x * .88 + t, b.y * .88, corte + U(-.05, .05)))], w, .11))
        larga(34, .2, .07, -.98); larga(26, .21, .12, -.9)
        capa(9, 74, lambda a: .17, .07, .2, .1, .05, .05, (-.82, .82), .1); 
        if not gorro: capa(7, 80, lambda a: .26, .12, .2, .1, .05, .06, (-.7, .7), .16); capa(20, 84, lambda a: .45, .13, .22, .11, .02, .03)
    elif e == 'copete':
        capa(34, 44, lambda a: -.28 if abs(((a + math.pi) % math.tau) - math.pi) < 1.9 else -.7, .05, .17, .1, .06, .03, (.98, math.tau - .98), .1); capa(24, 60, lambda a: .2, .09, .17, .1, .08, .03, (1.0, math.tau - 1.0), .15)
        for f in range(6):
            for i in range(11):
                x = (i - 5) / 5 + U(-.07, .07); X = x * .6; y0 = -.6 + f * .17; H = (.6 - f * .06) * (1 - .35 * x * x) * (.25 if gorro else 1) * U(.9, 1.12); q = U(-.1, .1) + .12
                L.append(([(X, y0 + .05, HZ - .2 + f * .04), (X * 1.15, y0 - .3 + f * .05, HZ + H * .7), (X * 1.1 + q, y0 + .0, HZ + H * 1.3), (X * .9 + q * 1.8, y0 + .7, HZ + H * U(.45, .75))], U(.1, .15), .11))
    elif e == 'chongo':
        for i in range(30):
            a = -math.pi + math.tau * i / 30; el = .5 if abs(a) < 1 else (.1 if abs(a) < 1.9 else -.5)
            L.append(([sup(a, el, .02), sup(a, (el + R(70)) / 2, .1), sup(a, R(66), .12), (0, .12, HZ + .12)], .15, .08))
        if not gorro:
            for i in range(12):
                a = i / 12 * math.tau; c = Vector((0, .12, HZ + .34)); q = lambda t, R_: c + Vector((math.cos(a + t) * R_, math.sin(a + t) * R_ * .95, 0))
                L.append(([q(0, .1) + Vector((0, 0, -.22)), q(.5, .52) + Vector((0, 0, -.1)), q(1.1, .46) + Vector((0, 0, .3)), q(1.8, .04) + Vector((0, 0, .3))], .14, .1))
            toro(.24, .05, plastico(h.get('liga', '#ff4f8b')), (0, .12, HZ + .14), padre=cab)
    elif e == 'corto':
        capa(30, 34, lambda a: .36 if abs(a) < 1 else -.45, .04, .17, .08, .06, .02); capa(22, 70, lambda a: .6, .08, .19, .1, .1, .05)
    elif e == 'largo':
        capa(9, 74, lambda a: .2, .07, .2, .1, .05, .05, (-.82, .82), .2)
        for i in range(34):
            a = -math.pi + math.tau * (i + .5) / 34
            if abs(a) < .9: continue
            b = sup(a, .2, .1); L.append(([sup(a, R(82), .08), sup(a, R(40), .16), b + Vector((0, .04, -1.0)), Vector((b.x * .95 + U(-.08, .08), b.y * .9 + .08, -2.1 + U(-.15, .15)))], .19, .11))
        capa(20, 84, lambda a: .45, .13, .22, .11, .02, .03)
    if L: mechones(L, m, cab)


def sombrero(t, cab, R):
    c, c2 = R.get('sombreroColor', '#1d2b52'), R.get('sombreroColor2', '#f2c230'); z = .5
    if t == 'policia':
        g = vacio('gorra', cab, (0, .02, z + .02), (-.06, 0, 0), 1.07); m = tela(c)
        cil(.86, .9, .26, m, (0, 0, .08), padre=g, seg=48); cil(.93, 1.16, .26, m, (0, -.02, .33), padre=g, seg=48, bis=.05); cil(1.16, .5, .12, m, (0, -.02, .5), padre=g, seg=48)
        cil(.885, .915, .13, plastico('#0c0d14', .2), (0, 0, .04), padre=g, seg=48); cil(.9, .92, .035, metal(c2), (0, 0, .13), padre=g, seg=48)
        vs, fs = [], []
        for i in range(25):
            a = -1.05 + 2.1 * i / 24; q = math.cos(a / 1.05 * 1.57) ** .6 if abs(a) < 1.05 else 0
            vs += [(math.sin(a) * .87, -math.cos(a) * .87, .0), (math.sin(a) * (.89 + .42 * q), -math.cos(a) * (.89 + .42 * q), -.13 * q)]
        fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(24)]; poli(vs, fs, plastico('#0a0b10', .12), g, 'visera', True, grosor=.045)
        estrella(g, (0, -1.13, .3), .2, metal(c2), .3)
    elif t == 'vaquero':
        g = vacio('sombrero', cab, (0, .02, z + .04), (-.07, 0, 0), 1.08); m = tela(c, 'cuero' if R.get('sombreroTipo') == 'cuero' else 'punto')
        cil(.84, .7, .56, m, (0, 0, .28), padre=g, seg=40, bis=.1); cil(.86, .85, .13, tela(c2), (0, 0, .1), padre=g, seg=40)
        vs, fs = [], []; A = 48
        for q in range(5):
            for i in range(A):
                a = i / A * math.tau; r = .8 + q * .16; vs.append((math.sin(a) * r * 1.02, -math.cos(a) * r, .02 + (q / 4) ** 2 * .3 * abs(math.sin(a)) ** 3 - (q / 4) * .06))
        fs = [(q * A + i, q * A + (i + 1) % A, (q + 1) * A + (i + 1) % A, (q + 1) * A + i) for q in range(4) for i in range(A)]; poli(vs, fs, m, g, 'ala', True, grosor=.05)
    elif t in ('bombero', 'casco'):
        g = vacio('casco', cab, (0, .02, z - .06), (-.05, 0, 0)); m = plastico(c, .2)
        o = esfera(.93, m, (0, 0, .1), (1, 1.05, .78), g, 40); cil(1.0, 1.12, .06, m, (0, .05, .1), padre=g, seg=48, bis=.02)
        for i in range(-2, 3): toro(.8, .035, plastico(c2, .3), (i * .2, 0, .12), (1.571, 0, 1.571), g, esc=(1, .86, 1))
        if t == 'bombero': caja((.44, .06, .5), metal(c2), (0, -1.0, .45), (.25, 0, 0), .05, g)
    elif t == 'chef':
        g = vacio('gorro', cab, (0, .02, z), (-.05, 0, 0)); m = tela('#ffffff'); cil(.86, .88, .4, m, (0, 0, .16), padre=g, seg=40)
        for i in range(7): esfera(.42, m, (math.sin(i * .9) * .5, math.cos(i * .9) * .5, .62), padre=g)
        esfera(.6, m, (0, 0, .75), padre=g)
    elif t == 'gorra':
        g = vacio('gorra', cab, (0, .02, z), (-.05, 0, 0)); m = tela(c); esfera(.9, m, (0, 0, 0), (1, 1.02, .68), g, 40); esfera(.08, m, (0, 0, .62), padre=g); caja((1.1, .8, .06), tela(c2), (0, -1.0, .02), (.12, 0, 0), .03, g)


def estrella(g, pos, r, m, prof=.3, puntas=5, rot=(0, 0, 0)):
    vs = [(0, -r * prof, 0)] + [(math.sin(i * math.pi / puntas) * (r if i % 2 == 0 else r * .48), 0, math.cos(i * math.pi / puntas) * (r if i % 2 == 0 else r * .48)) for i in range(puntas * 2)] + [(0, r * .1, 0)]
    n = puntas * 2; fs = [(0, i + 1, (i + 1) % n + 1) for i in range(n)] + [(n + 1, (i + 1) % n + 1, i + 1) for i in range(n)]
    return poli(vs, fs, m, g, 'estrella', pos=pos, rot=rot)


def letra(txt, m, padre, pos, tam=.6, rot=(1.5708, 0, 0), prof=.03, fuente=None):
    c = bpy.data.curves.new('txt', 'FONT'); c.body = txt; c.size = tam; c.extrude = prof; c.bevel_depth = .008; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    f = fuente or os.path.expanduser('~/.cache/historias3d/fuentes/titulo.ttf')
    if os.path.exists(f): c.font = bpy.data.fonts.load(f, check_existing=True)
    c.materials.append(m); o = bpy.data.objects.new('txt', c); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.location = pos; o.rotation_euler = rot
    return o


def detalle(d, T, R, F=-.5):
    """Detalles de ropa al frente del torso (T: origen al centro del pecho, 2x1x2)."""
    k = d[0]; c = d[1] if len(d) > 1 else '#ffffff'; c2 = d[2] if len(d) > 2 else c; B = lambda dim, m, p, rot=(0, 0, 0), r=.03: caja(dim, m, p, rot, r, T)
    if k == 'cuello':
        for s in (-1, 1): B((.5, .1, .26), tela(c), (s * .24, F - .03, .87), (.25, s * .55, 0), .04)
        B((.98, .92, .16), tela(c), (0, .02, 1.0), r=.07)
    elif k == 'botones':
        for i in range(4): cil(.045, .045, .04, plastico(c, .2), (0, F - .02, .55 - i * .42), (1.571, 0, 0), T, 16)
    elif k == 'tapeta': B((.17, .05, 1.8), tela(c), (0, F - .005, 0))
    elif k == 'corbata':
        poli([(-.1, 0, .8), (.1, 0, .8), (.2, 0, -.35), (0, 0, -.6), (-.2, 0, -.35)], [(0, 1, 2, 3, 4)], tela(c), T, grosor=.06, pos=(0, F - .05, 0)); B((.24, .13, .2), tela(c), (0, F - .07, .82), r=.05)
    elif k == 'cinturon':
        caja((2.07, 1.07, .24), tela(c, 'cuero'), (0, 0, -.9), r=.05, padre=T); B((.4, .08, .3), metal(c2), (0, F - .07, -.9)); B((.24, .1, .16), tela(c, 'cuero'), (0, F - .08, -.9))
    elif k == 'bolsas':
        for s in (-1, 1): B((.5, .07, .46), tela(c), (s * .52, F - .01, .28)); B((.54, .09, .14), tela(c), (s * .52, F - .03, .47)); esfera(.035, metal(c2), (s * .52, F - .09, .45), padre=T, seg=12)
    elif k == 'placa': estrella(T, (.52, F - .1, .36), .24, metal(c), .28, 5 if c2 == c else 6); cil(.13, .13, .05, metal(c), (.52, F - .11, .36), (1.571, 0, 0), T, 24, bis=.01)
    elif k == 'hombreras':
        for s in (-1, 1): B((.5, .3, .07), tela(c), (s * .72, 0, 1.0)); esfera(.05, metal(c2), (s * .56, 0, 1.05), padre=T, seg=12)
    elif k == 'cierre': B((.07, .05, 1.85), metal(c, .3), (0, F - .015, .02)); B((.07, .04, .18), metal(c), (0, F - .05, .6))
    elif k == 'abierta':  # playera visible en medio
        B((.72, .06, 1.96), tela(c), (0, F - .004, 0), r=.02)
        for s in (-1, 1): B((.1, .1, 1.9), tela(c2), (s * .4, F - .03, 0), r=.04)
    elif k == 'solapas':
        for s in (-1, 1): poli([(0, 0, .98), (s * .5, 0, .95), (s * .58, 0, .35), (s * .42, 0, .3), (s * .04, 0, -.32)], [(0, 1, 2, 3, 4)], tela(c), T, grosor=.07, pos=(s * .03, F - .05, 0))
    elif k == 'pechera': poli([(-.3, 0, .98), (.3, 0, .98), (.05, 0, -.3), (-.05, 0, -.3)], [(0, 1, 2, 3)], tela(c), T, grosor=.05, pos=(0, F - .01, 0))
    elif k == 'overol':
        m = tela(c, 'mezclilla'); B((1.3, .1, .98), m, (0, F - .02, .02), r=.05); caja((2.07, 1.07, .75), m, (0, 0, -.68), r=.1, padre=T); B((.62, .07, .46), m, (0, F - .08, .1))
        for s in (-1, 1):
            B((.23, .08, .95), m, (s * .5, F - .035, .66)); B((.23, 1.05, .08), m, (s * .5, 0, 1.01)); B((.23, .08, 1.8), m, (s * .45, .53, .1)); cil(.11, .11, .06, metal(c2), (s * .5, F - .11, .4), (1.571, 0, 0), T, 24, bis=.015)
    elif k == 'franja': caja((2.05, 1.05, d[3] if len(d) > 3 else .16), tela(c) if c2 == c else luz(c, .8), (0, 0, d[4] if len(d) > 4 else 0), r=.03, padre=T)
    elif k == 'letra': letra(d[2], tela(d[3]), T, (.5, F - .03, .34), .62, prof=.02); letra(d[2], tela(c), T, (.5, F - .055, .34), .55, prof=.03)
    elif k == 'capucha':
        toro(.56, .2, tela(c), (0, .08, 1.02), (.12, 0, 0), T, esc=(1.12, 1, .8)); esfera(.6, tela(c), (0, .55, .82), (1.1, .5, .75), T)
        for s in (-1, 1): tubos([[((s * .2, F - .14, .82), .03), ((s * .24, F - .1, .5), .03), ((s * .22, F - .07, .22), .035)]], tela('#fff6e0'), padre=T)
    elif k == 'audifonos':
        toro(.6, .075, plastico(c, .25), (0, .06, 1.12), (.25, 0, 0), T, esc=(1.1, 1, 1))
        for s in (-1, 1): cil(.29, .29, .2, plastico(c, .25), (s * .5, F - .16, .92), (1.35, 0, s * .35), T, 36, bis=.05); cil(.2, .2, .22, plastico('#3a2c12', .5), (s * .5, F - .18, .92), (1.35, 0, s * .35), T, 36, bis=.04)
    elif k == 'estetoscopio':
        P = lambda q: [(Vector(a), .035) for a in q]
        tubos([P([(s * .42, 0, 1.05), (s * .45, F - .08, .8), (s * .3, F - .1, .3), (0, F - .1, 0)]) for s in (-1, 1)] + [P([(0, F - .1, 0), (.12, F - .1, -.25), (.35, F - .1, -.3)])], plastico('#22252e'), padre=T); cil(.12, .12, .07, metal('#d8dde6'), (.4, F - .11, -.3), (1.571, 0, 0), T, 24, bis=.02)
    elif k == 'capa':
        vs, fs = [], []; A, H = 16, 12
        for i in range(H + 1):
            for j in range(A + 1): x = (j / A - .5) * 2; t = i / H; vs.append((x * (.95 + .5 * t), .58 + .5 * t + .09 * math.sin(j * 1.7) * t, 1.0 - 3.6 * t))
        fs = [(i * (A + 1) + j, i * (A + 1) + j + 1, (i + 1) * (A + 1) + j + 1, (i + 1) * (A + 1) + j) for i in range(H) for j in range(A)]; poli(vs, fs, tela(c), T, 'capa', True, grosor=.05)
    elif k == 'radio': B((.26, .16, .42), plastico('#14161c'), (-.55, F - .1, .72)); cil(.02, .02, .3, plastico('#14161c'), (-.62, F - .1, 1.02), padre=T, seg=10)
    elif k == 'flores':
        for x, z in ((-.74, .55), (.76, .18), (-.62, -.3), (.66, -.62), (-.8, .1), (.72, .72)):
            for i in range(5): esfera(.075, tela(c), (x + .1 * math.cos(i * 1.257), F - .03, z + .1 * math.sin(i * 1.257)), (1, .5, 1), T, seg=10)
            esfera(.055, tela(c2), (x, F - .06, z), (1, .6, 1), T, seg=10)
    elif k == 'cadena': toro(.42, .045, metal(c, .15), (0, F + .02, .72), (1.2, 0, 0), T, esc=(1, 1.1, 1))
    elif k == 'chaleco': caja((2.1, 1.1, 1.62), tela(c), (0, 0, -.1), r=.14, padre=T)
    elif k == 'texto': letra(d[2], plastico(c), T, (0, .57, .3), .42, rot=(1.5708, 0, math.pi)); letra(d[2], plastico(c), T, (0, F - .08, -.2), .3)
    else: raise ValueError('detalle de ropa desconocido: ' + k)


class Actor:
    def __init__(s, quien, traje=None, pos=(0, 0, 0), giro=0, expr='neutral', sin_gorro=False):
        p = s.p = {**ELENCO[quien], 'id': quien}; R = s.ropa = {**p['ropa'], **({} if not traje else TRAJES[traje])}
        if traje and traje not in TRAJES: raise ValueError(f'traje "{traje}" no existe; hay: ' + ', '.join(TRAJES))
        aj = p.get('especie') == 'ajolote'; gorro = None if sin_gorro else R.get('sombrero')
        s.raiz = vacio(quien, pos=pos, rot=(0, 0, giro), esc=ESC * p.get('escala', 1)); k = .56 if aj else 1
        s.cuerpo = vacio('cuerpo', s.raiz); s.cadera = vacio('cadera', s.cuerpo, (0, 0, 1.15 * k if aj else 2)); s.torso = vacio('torso', s.cadera); T = vacio('T', s.torso, (0, 0, k), esc=k)
        s.alto_hombro = 1.75 * k
        tm = lambda q, d='#888888': tela(*(q if isinstance(q, list) else [q or d]))
        caja((2, 1, 2), tm(R['torso']), (0, 0, 0), r=.13, padre=T, seg=5)
        for d in R.get('detalles', []): detalle(d, T, R)
        # brazos con codo
        s.brazo, s.codo, s.mano = {}, {}, {}
        for n, sg in (('D', -1), ('I', 1)):
            b = s.brazo[n] = vacio('brazo' + n, s.torso, (sg * 1.46 * k, 0, s.alto_hombro)); K = vacio('k', b, esc=k); mg = tm(R.get('manga', R['torso']))
            caja((.9, .92, 1.12), mg, (0, 0, -.3), r=.15, padre=K, seg=5)
            c = s.codo[n] = vacio('codo' + n, b, (0, 0, -.8 * k)); K = vacio('k', c, esc=k); ma = tm(R.get('antebrazo', R.get('manga', R['torso'])))
            caja((.88, .9, .98), ma, (0, 0, -.27), r=.15, padre=K, seg=5)
            if R.get('puno'): caja((.94, .96, .17), tela(R['puno']), (0, 0, -.69), r=.06, padre=K)
            mp = tela(R['guantes'], 'cuero') if R.get('guantes') else piel(p['piel']); caja((.76, .78, .5), mp, (0, 0, -.96), r=.17, padre=K, seg=5); caja((.24, .3, .36), mp, (-sg * .36, -.26, -.88), (.3, sg * .45, 0), .11, K, seg=4)
            s.mano[n] = vacio('mano' + n, c, (0, -.1 * k, -1.02 * k))
        # piernas
        s.pierna = {}; lp = 1.15 * k if aj else 2
        for n, sg in (('D', -1), ('I', 1)):
            b = s.pierna[n] = vacio('pierna' + n, s.cadera, (sg * .5 * k, 0, 0)); K = vacio('k', b, esc=(k)); H = lp / k
            caja((.97, .99, H - .3), tm(R['pantalon']), (0, 0, -(H - .3) / 2 + .05), r=.11, padre=K, seg=4)
            z = tela(R['zapato'], 'cuero'); caja((.98, 1.28, .42), z, (0, -.12, -H + .29), r=.15, padre=K, seg=4); caja((1.02, 1.34, .14), plastico(R.get('suela', '#222222'), .5), (0, -.12, -H + .07), r=.05, padre=K)
            if not R.get('bota'):
                for i in range(3): caja((.46, .06, .05), tela('#fdfdfd'), (0, -.5 - i * .1, -H + .53 - i * .035), (.5, 0, 0), .02, K)
            else: caja((1.03, 1.05, .62), z, (0, 0, -H + .72), r=.1, padre=K)
        # cabeza
        ec = p.get('cabezaE', 1.12); s.cuello = vacio('cuello', s.torso, (0, 0, 2 * k)); C = s.cab = vacio('cabeza', s.cuello, (0, -.02, HZ * ec * .97 + (.0 if aj else .03)), esc=ec)
        s.img = bpy.data.images.load(caras.cara(p, expr)); s._cara = None
        me = malla_caja(2 * HX * (1.16 if aj else 1), 2 * HY, 2 * HZ * (.88 if aj else 1), .44 if aj else .3, 8); objeto('cara', me, cabeza_mat(p, s.img), C)
        if aj: s._branquias(C, p)
        else:
            cil(.34, .38, .3, piel(p['piel']), (0, 0, -HZ - .05), padre=C)
            for sg in (-1, 1): esfera(.17, piel(p['piel']), (sg * (HX + .01), .06, -.06), (.55, .8, 1.15), C)
            pelo(p, C, gorro)
        for q in p.get('accesorios', []) + R.get('accesorios', []): s._acc(q, C, gorro)
        if gorro: sombrero(gorro, vacio('g', C, (0, 0, -.04 if aj else 0), esc=.98), R)

    def _branquias(s, C, p):
        c = p['branquias']; tallos, plumas = [], []
        for sg in (-1, 1):
            for i, (a, l) in enumerate(((.75, .66), (.15, .74), (-.45, .6))):
                b = Vector((sg * .78, .12, .28 - i * .27)); d = Vector((sg * math.cos(a), .15, math.sin(a))); P = [b + d * l * t + Vector((0, 0, .12 * t * t)) for t in (0, .25, .5, .75, 1)]
                tallos.append([(q, .085 * (1 - .55 * j / 4)) for j, q in enumerate(P)]); n = Vector((-d.z * sg, 0, d.x * sg)).normalized()
                for j in range(1, 17):
                    t = j / 16; o = b + d * l * t + Vector((0, 0, .12 * t * t)); L = .26 * math.sin(.5 + t * 2.3)
                    for w in (-1, 1): e = (n * w + d * .55).normalized(); plumas.append([(o, .042), (o + e * L * .5, .05), (o + e * L, .02)])
        tubos(tallos, piel(c), padre=C, seg=10); tubos(plumas, piel(c), padre=C, seg=7)

    def _acc(s, q, C, gorro):
        t, c = q['tipo'], q.get('color', '#ffffff')
        if t == 'goggles':
            z = .52 if not gorro else -9
            if gorro: return
            toro(.86, .06, tela('#3a2a22', 'cuero'), (0, .03, z), (-.1, 0, 0), C, esc=(1.02, 1, 1.6))
            for sg in (-1, 1): cil(.29, .31, .2, metal(c, .25), (sg * .33, -.93, z + .06), (1.35, 0, sg * .12), C, 40, bis=.04); esfera(.25, vidrio('#5fd0ff'), (sg * .33, -.99, z + .07), (1, .42, 1), C)
            caja((.16, .1, .1), metal(c, .25), (0, -.97, z + .06), padre=C)
        elif t == 'lentes':
            for sg in (-1, 1): toro(.235, .05, plastico(c, .15), (sg * .3, -HY - .07, .02), (1.571, 0, 0), C); cil(.22, .22, .02, vidrio(q.get('vidrio', '#3a1830'), .05), (sg * .3, -HY - .07, .02), (1.571, 0, 0), C, 40); caja((.05, .8, .06), plastico(c, .15), (sg * .73, -.35, .04), padre=C)
            caja((.16, .06, .06), plastico(c, .15), (0, -HY - .08, .06), padre=C)
        elif t == 'aros':  # lentes sin vidrio: dejan ver los ojos
            for sg in (-1, 1): toro(.27, .032, metal(c, .2), (sg * .3, -HY - .06, .02), (1.571, 0, 0), C); caja((.04, .8, .05), metal(c, .2), (sg * .74, -.35, .04), padre=C)
            caja((.1, .05, .05), metal(c, .2), (0, -HY - .07, .06), padre=C)
        elif t == 'tubos':
            for x in (-.5, 0, .5):
                for th in (38, 66, 94, 122, 150):
                    a = math.radians(th); v = Vector((x, -math.cos(a), math.sin(a))).normalized(); q = sup(math.atan2(v.x, -v.y), math.asin(v.z), .13)
                    cil(.17, .17, .44, plastico(c, .3), q, (0, 1.571, 0), C, 20, bis=.03)
                    for s_ in (-1, 1): cil(.11, .11, .46, cabello(s.p['pelo']['color2']), q, (0, 1.571, 0), C, 16, bis=.02)
        elif t == 'cuernos':
            for sg in (-1, 1): tubos([[(Vector((sg * (.5 + .34 * math.sin(i / 7 * 1.9)), -.34, HZ - .1 + .95 * i / 7)), .2 * (1 - i / 7.4)) for i in range(8)]], metal(c, .3), padre=C, seg=12)
        elif t == 'corona':  # corona alta de huesos dorados con gemas
            oro = metal(c, .16); cil(.8, .74, .34, oro, (0, .02, HZ + .34), (0, 0, 0), C, 40, bis=.04); toro(.8, .06, oro, (0, .02, HZ + .18), (0, 0, 0), C); toro(.78, .05, oro, (0, .02, HZ + .5), (0, 0, 0), C)
            for i in range(9):
                an = math.tau * i / 9 - math.pi / 2; x, y = .76 * math.cos(an), .02 + .76 * math.sin(an); h = .92 if not i else .66 if i % 2 else .46; g = ('#4affec', '#ff4fb0', '#8a5cff')[i % 3]
                cil(.13, .05, h, oro, (x * 1.04, y * 1.04, HZ + .5 + h / 2), (0, 0, 0), C, 12, bis=.02); esfera(.13 if i else .2, plastico(g, .12), (x * 1.08, y * 1.08, HZ + .58 + h), None, C); esfera(.09, plastico(g, .1), (x * 1.06, y * 1.06, HZ + .34), None, C)
        elif t == 'aretes':
            for sg in (-1, 1): toro(.12, .03, metal(c, .15), (sg * .82, .04, -.36), (0, 0, .4), C)

    def cara(s, expr='neutral', habla=0, parp=0):
        f = caras.cara(s.p, expr, habla, parp)
        if f != s._cara: s.img.filepath = f; s.img.reload(); s._cara = f

    def pose(s, **k):
        """brazoD/I=(x,y,z) en grados (x+ = levantar al frente), codoD/I=grados, piernaD/I=(x,y,z), cabeza=(x,y,z), torso=(x,y,z), alto=metros"""
        G = lambda v: tuple(math.radians(q) for q in v)
        for n, v in k.items():
            if n[:5] == 'brazo': s.brazo[n[5]].rotation_euler = Euler(G((-v[0], v[1], v[2])))
            elif n[:4] == 'codo': s.codo[n[4]].rotation_euler = Euler(G((-v, 0, 0) if not isinstance(v, (tuple, list)) else (-v[0], v[1], v[2])))
            elif n[:6] == 'pierna': s.pierna[n[6]].rotation_euler = Euler(G((-v[0], v[1], v[2])))
            elif n == 'cabeza': s.cuello.rotation_euler = Euler(G((-v[0], v[1], v[2])))
            elif n == 'torso': s.torso.rotation_euler = Euler(G((-v[0], v[1], v[2])))
            elif n == 'alto': s.cuerpo.location.z = v / ESC
            else: raise ValueError(n)
        return s
