"""Base de la biblioteca: todo está modelado aquí desde cero (sin modelos ni texturas de otros).
Cada cosa se registra con @cosa y se arma en el origen: base en z=0, frente hacia -Y, medidas reales en metros."""
from nucleo import *
from mathutils import noise as nz
import mundos, fantasia
V3 = Vector; CATALOGO = {}


def cosa(*nombres, grupo='otros'):
    def d(f):
        def hacer(pos=(0, 0, 0), giro=0, esc=1, padre=None, **k):
            g = vacio(nombres[0], padre, pos, (0, 0, giro), esc); f(P(g), **k); return g
        for n in nombres: CATALOGO[n] = (hacer, grupo, nombres[0])
        return f
    return d


class P:
    """Piezas pegadas a un mismo objeto."""
    def __init__(s, g): s.g = g
    def c(s, d, m, p=(0, 0, 0), rot=(0, 0, 0), r=.015): return caja(d, m, p, rot, r, s.g)
    def y(s, r1, r2, h, m, p=(0, 0, 0), rot=(0, 0, 0), seg=32, bis=0.): return cil(r1, r2, h, m, p, rot, s.g, seg, bis=bis)
    def e(s, r, m, p=(0, 0, 0), esc=None, seg=28, rot=(0, 0, 0)): return esfera(r, m, p, esc, s.g, seg, rot=rot)
    def t(s, R, r, m, p=(0, 0, 0), rot=(0, 0, 0), seg=40, esc=None): return toro(R, r, m, p, rot, s.g, seg, esc)
    def k(s, perfil, m, p=(0, 0, 0), seg=64, rot=(0, 0, 0)): return fantasia.torno(curvar(perfil), m, s.g, p, seg, rot=rot)
    def tubo(s, pts, r, m, seg=12): return tubos([[(V3(p), r if isinstance(r, (int, float)) else r[i]) for i, p in enumerate(pts)]], m, padre=s.g, seg=seg)
    def pl(s, vs, fs, m, grosor=0, suave=False, p=(0, 0, 0), rot=(0, 0, 0)): return poli(vs, fs, m, s.g, suave=suave, pos=p, rot=rot, grosor=grosor)
    def b(s, d, m, p=(0, 0, 0), rot=(0, 0, 0), n=.42, seg=28):
        """Bloque blando (cojines, colchones, masa): caja inflada de orillas redondas."""
        f = lambda v, e: math.copysign(abs(v) ** e, v); vs, fs = [], []; B = seg // 2
        for i in range(B + 1):
            u = -math.pi / 2 + math.pi * i / B
            for j in range(seg): w = j / seg * math.tau; vs.append((d[0] / 2 * f(math.cos(u), n) * f(math.cos(w), n), d[1] / 2 * f(math.cos(u), n) * f(math.sin(w), n), d[2] / 2 * f(math.sin(u), n * 1.3)))
        for i in range(B):
            for j in range(seg): fs.append((i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))
        return poli(vs, fs, m, s.g, 'blando', True, p, rot)
    def sub(s, n, p=(0, 0, 0), giro=0, esc=1, **k): return CATALOGO[n][0](p, giro, esc, s.g, **k)
    def luz(s, p, e, c='#ffd9a0', tam=.12): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = rgb(c)[:3]; l.shadow_soft_size = tam; o = bpy.data.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.parent = s.g; o.location = p; return o
    def letra(s, t, m, p, tam, rot=(1.5708, 0, 0), prof=.004): return mundos.letra(t, m, s.g, p, tam, rot, prof)


def curvar(L, n=7):
    """Suaviza un perfil de torno sin perder las esquinas marcadas."""
    P_ = [V3((*q, 0)) for q in L]; g = [9] * len(P_); R_ = []
    for i in range(1, len(P_) - 1):
        a, b = P_[i] - P_[i - 1], P_[i + 1] - P_[i]; g[i] = a.angle(b) if a.length > 1e-6 and b.length > 1e-6 else 9
    T = [(P_[i + 1] - P_[i - 1]).normalized() if 0 < i < len(P_) - 1 and g[i] < 1.0 else None for i in range(len(P_))]
    for i in range(len(P_) - 1):
        a, b = P_[i], P_[i + 1]; l = (b - a).length; u = (T[i] or (b - a).normalized()) * l; v = (T[i + 1] or (b - a).normalized()) * l
        for j in range(n if T[i] or T[i + 1] else 1): t = j / n; q = a * (2 * t**3 - 3 * t**2 + 1) + u * (t**3 - 2 * t**2 + t) + b * (3 * t**2 - 2 * t**3) + v * (t**3 - t**2); R_.append((max(0, q.x), q.y))
    return R_ + [tuple(L[-1])]


# ---------- materiales ----------
def mad(c='#a8703c', e=1.):
    """Madera con la veta a lo largo en cada cara."""
    def f(n):
        s = n('SeparateXYZ', n.coord('Object')); w = n('SeparateXYZ', n.coord('Normal')); arriba = n.math('GREATER_THAN', n.math('ABSOLUTE', w.outputs[2]), .6); x, y, z = s.outputs
        a = n('CombineXYZ', n.math('MULTIPLY', x, .9), n.math('MULTIPLY', y, 13), 0.); b = n('CombineXYZ', n.math('MULTIPLY', z, .9), n.math('MULTIPLY', n.math('ADD', x, n.math('MULTIPLY', y, 1.3)), 13), 5.); v = n.mezcla(arriba, b.outputs[0], a.outputs[0])
        g = n.ruido(v, 1.7 * e, 7, .62, dist=.7); k = n.ruido(v, 9 * e, 3); t = n.math('ADD', n.math('MULTIPLY', g, .75), n.math('MULTIPLY', k, .25)); o = n.mezcla(.62, rgb(c), rgb('#1c0c04')); l = n.mezcla(.22, rgb(c), rgb('#fff0d0'))
        return pbr(n, n.mezcla(n.rampa(t, [(.34, 0.), (.62, 1.)]), o, n.mezcla(n.rampa(t, [(.5, 0.), (.7, 1.)]), rgb(c), l)), n.math('ADD', .27, n.math('MULTIPLY', k, .22)), n.bump(t, .22, .01), Coat__Weight=.25, Coat__Roughness=.2)
    return material(f'mad{c}{e}', f)


def tel(c, t='liso'):
    if t != 'liso': return tela(c, t)
    def f(n):  # tela fina de tapicería: trama pequeña y tono vivo
        v = n.coord('Object'); a = n.ruido(n('Mapping', Vector=v, Scale=(1, 1, 7)).outputs[0], 95, 3); b = n.ruido(n('Mapping', Vector=v, Scale=(7, 7, 1)).outputs[0], 95, 3); k = n.math('MULTIPLY', n.math('ADD', a, b), .5); m = n.ruido(v, 3.5, 4)
        q = n.mezcla(n.rampa(k, [(.4, 0.), (.6, 1.)]), n.mezcla(.28, rgb(c), (0, 0, 0, 1)), n.mezcla(.1, rgb(c), (1, 1, 1, 1))); return pbr(n, q, .85, n.bump(n.math('ADD', n.math('MULTIPLY', k, .25), m), .35, .02), Sheen__Weight=.35, Sheen__Roughness=.4)
    return material(f'tel{c}', f)
acero = lambda: material('acero_cep', lambda n: pbr(n, '#c4c8cc', n.math('ADD', .2, n.math('MULTIPLY', n.ruido(n('Mapping', Vector=n.coord('Object'), Scale=(1, 1, 90)).outputs[0], 6, 3), .22)), Metallic=1., Anisotropic=.6))
cromo = lambda: metal('#e6eaee', .07)
negro = lambda r=.3: plastico('#0e0f12', r)
blanco = lambda r=.25: plastico('#f8f8f6', r)
ceram = lambda c='#fbfaf6': material(f'ceram{c}', lambda n: pbr(n, c, .12, Coat__Weight=1., Coat__Roughness=.03, Subsurface__Weight=.06, Subsurface__Radius=(.05, .05, .05)))
marmol = lambda c='#f1eeea', v='#a9a3a0': fantasia.marmol(c, v)


def claro(c='#eaf6f8', a=.12):
    """Vidrio transparente de verdad: refleja en la orilla y deja ver lo de atrás."""
    return material(f'claro{c}{a}', lambda n: n('MixShader', n.math('ADD', n.math('MULTIPLY', n('Fresnel', 1.45).outputs[0], .85), a * .3), n('BsdfTransparent', tuple(1 - (1 - q) * a * 3 for q in rgb(c)[:3]) + (1,)), n('BsdfGlossy', (1, 1, 1, 1), .015)))


def liquido(c): return material(f'liq{c}', lambda n: pbr(n, c, .04, Coat__Weight=1., Subsurface__Weight=.3, Subsurface__Radius=(.05, .03, .02)))


def pantalla(tema='paisaje', f=1.6):
    """Imagen encendida para teles y monitores, dibujada con matemáticas (sin fotos de nadie)."""
    def h(n):
        s = n('SeparateXYZ', n.coord('Generated')); x, z = s.outputs[0], s.outputs[2]
        if tema == 'paisaje':
            c = n.rampa(z, [(0, '#1a0f3c'), (.3, '#ff7a3c'), (.5, '#ff4f8a'), (.75, '#5a2ea8'), (1, '#101a5a')]); d = n.math('SQRT', n.math('ADD', n.math('POWER', n.math('MULTIPLY', n.math('SUBTRACT', x, .62), 1.78), 2), n.math('POWER', n.math('SUBTRACT', z, .47), 2))); c = n.mezcla(n.math('LESS_THAN', d, .13), c, rgb('#fff0a8'))
            for i, (b, e, q) in enumerate(((.42, 3, '#7a2f7c'), (.3, 5, '#3c1a5c'), (.16, 8, '#140a2c'))): c = n.mezcla(n.math('LESS_THAN', z, n.math('ADD', b, n.math('MULTIPLY', n.math('SUBTRACT', n.ruido(n('CombineXYZ', x, i * 7.), e, 5), .5), .5))), c, rgb(q))
        elif tema == 'juego':
            c = n.mezcla(n.math('GREATER_THAN', z, .34), rgb('#3fae3a'), n.rampa(z, [(.3, '#aeeaff'), (1, '#2f8fff')])); q = n.math('LESS_THAN', n.math('FRACT', n.math('MULTIPLY', x, 5.3)), .42); w = n('TexWhiteNoise', Vector=n('CombineXYZ', n.math('FLOOR', n.math('MULTIPLY', x, 5.3)), 3.)).outputs[0]; c = n.mezcla(n.math('MULTIPLY', q, n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', z, n.math('ADD', .45, n.math('MULTIPLY', w, .35)))), .05)), c, rgb('#ffb400'))
        else: c = n.mezcla(n.math('MULTIPLY', n.math('GREATER_THAN', n.math('FRACT', n.math('MULTIPLY', z, 13)), .5), n.math('LESS_THAN', x, n.math('ADD', .3, n.math('MULTIPLY', n('TexWhiteNoise', Vector=n('CombineXYZ', n.math('FLOOR', n.math('MULTIPLY', z, 13)), 1.)).outputs[0], .6)))), rgb('#111a30'), rgb('#4fd0ff'))
        return n('MixShader', n.math('MULTIPLY', n('Fresnel', 1.4).outputs[0], .5), n('Emission', c, f), n('BsdfGlossy', (1, 1, 1, 1), .04))
    return material(f'pantalla{tema}{f}', h)


# ---------- formas orgánicas ----------
def fundir(piezas, vox=.02, liso=8, corr=None):
    """Junta bolas y huesos en un solo cuerpo de piel continua. piezas: ('o', centro, (rx,ry,rz), rot) o ('h', [(p, r)...])."""
    vs, fs = [], []
    for q in piezas:
        if q[0] == 'o':
            E = Euler(q[3] if len(q) > 3 else (0, 0, 0)).to_matrix(); A, B = 20, 12; b = len(vs)
            for i in range(B + 1):
                u = -math.pi / 2 + math.pi * i / B
                for j in range(A): w = j / A * math.tau; vs.append(tuple(V3(q[1]) + E @ V3((q[2][0] * math.cos(u) * math.cos(w), q[2][1] * math.cos(u) * math.sin(w), q[2][2] * math.sin(u)))))
            for i in range(B):
                for j in range(A): fs.append((b + i * A + j, b + i * A + (j + 1) % A, b + (i + 1) * A + (j + 1) % A, b + (i + 1) * A + j))
        else:
            L = [(V3(p), r) for p, r in q[1]]
            for (a, ra), (c, rc) in zip(L, L[1:]):
                m = max(2, int((c - a).length / max(.004, min(ra, rc) * .45)))
                for i in range(m + 1): t = i / m; r = ra + (rc - ra) * t; pz = fundir_bola(a.lerp(c, t), r); b = len(vs); vs += pz[0]; fs += [tuple(b + k for k in f) for f in pz[1]]
    me = bpy.data.meshes.new('cuerpo'); me.from_pydata(vs, [], fs); o = objeto('cuerpo', me); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = liso
    bpy.context.view_layer.update(); q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = q; q.shade_smooth(); return o


_b = {}


def fundir_bola(c, r, A=10, B=6):
    if 'x' not in _b:
        v = [V3((math.cos(-math.pi / 2 + math.pi * i / B) * math.cos(j / A * math.tau), math.cos(-math.pi / 2 + math.pi * i / B) * math.sin(j / A * math.tau), math.sin(-math.pi / 2 + math.pi * i / B))) for i in range(B + 1) for j in range(A)]; _b['x'] = (v, [(i * A + j, i * A + (j + 1) % A, (i + 1) * A + (j + 1) % A, (i + 1) * A + j) for i in range(B) for j in range(A)])
    v, f = _b['x']; return [tuple(c + q * r) for q in v], f


def pintar(o, f):
    """Color por punto: f(posición) -> '#rrggbb' o rgb lineal."""
    me = o.data; a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); M = o.matrix_basis; C = {}
    d = []
    for v in me.vertices: q = f(v.co); d += list(C.setdefault(q, rgb(q)) if isinstance(q, str) else (*q[:3], 1))
    a.data.foreach_set('color', d); return o


def m_piel_animal(tipo='pelo', brillo=.6):
    def f(n):
        if JUEGO and tipo == 'pelo': return pbr(n, n('Attribute', attribute_name_='col').outputs['Color'], .5, Coat__Weight=.15, Subsurface__Weight=.08, Subsurface__Radius=(.05, .02, .01))
        c = n('Attribute', attribute_name_='col').outputs['Color']; v = n.coord('Object'); r = n.ruido(v, 9, 6, .6); c = n.mezcla(n.math('MULTIPLY', n.rampa(r, [(.35, 0.), (.7, 1.)]), .3), c, n.mezcla(1., c, rgb('#8f8578'), 'MULTIPLY'))
        if tipo == 'escama': b = n('TexVoronoi', Vector=v, Scale=38).outputs[0]; return pbr(n, n.mezcla(n.math('MULTIPLY', b, .5), c, (0, 0, 0, 1)), .48, n.bump(b, -.8, .02), Coat__Weight=.2)
        return pbr(n, c, brillo, n.bump(n.ruido(v, 70, 4), .5, .01), Sheen__Weight=.35, Sheen__Roughness=.35, Subsurface__Weight=.06, Subsurface__Radius=(.05, .02, .01))
    return material(f'animal{tipo}{brillo}', f)


JUEGO = True  # estilo del canal: formas limpias. False = pelo mechón por mechón y ojos naturales


def pelaje(o, n=30000, largo=.035, grueso=.0011, caida=.6, cara=None, libre=(), semilla=1):
    """Pelo de verdad, mechón por mechón, peinado hacia atrás y del color de la piel.
    cara=(punto, radio): ahí el pelo es cortito. libre=[(punto, radio)]: ahí no hay pelo (ojos, nariz)."""
    if JUEGO: return
    import numpy as np
    me = o.data; me.calc_loop_triangles(); q = np.random.default_rng(semilla); nv = len(me.vertices); P_ = np.empty(nv * 3); me.vertices.foreach_get('co', P_); P_ = P_.reshape(-1, 3); W = np.empty(nv * 3); me.vertices.foreach_get('normal', W); W = W.reshape(-1, 3); C = np.empty(nv * 4); me.color_attributes['col'].data.foreach_get('color', C); C = C.reshape(-1, 4)
    T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); a, b, c = (P_[T[:, k]] for k in range(3)); A = np.linalg.norm(np.cross(b - a, c - a), axis=1); t = q.choice(len(T), n, p=A / A.sum()); u = np.sqrt(q.random((n, 1))); v = q.random((n, 1)); B = (1 - u, u * (1 - v), u * v)
    m = lambda X: sum(B[k] * X[T[t, k]] for k in range(3)); p, w, col = m(P_), m(W), m(C); w /= np.linalg.norm(w, axis=1, keepdims=True); g = np.array([0, 1., -.55]) + q.normal(0, .22, (n, 3)); g -= w * (g * w).sum(1, keepdims=True); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
    L = largo * q.uniform(.65, 1.15, (n, 1))
    if cara: d = np.linalg.norm(p - np.array(cara[0]), axis=1, keepdims=True); L *= np.clip(.28 + .72 * (d / cara[1] - .55) / .6, .28, 1)
    ok = np.ones(n, bool)
    for z, r in libre: ok &= np.linalg.norm(p - np.array(z), axis=1) > r
    p, w, g, L, col = (x[ok] for x in (p, w, g, L, col)); n = len(p); S_ = np.stack([p - w * .001, p + L * (w * .3 + g * .22), p + L * (w * .42 + g * .6), p + L * (w * (.42 - caida * .3) + g * 1.0)], 1).astype(np.float32); col[:, :3] *= q.uniform(.78, 1.18, (n, 1))
    h = bpy.data.hair_curves.new('pelaje'); h.add_curves([4] * n); h.points.foreach_set('position', S_.ravel()); (h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT')).data.foreach_set('value', np.tile(np.array([1, .95, .7, .12], np.float32) * grueso, n)); h.attributes.new('col', 'FLOAT_COLOR', 'CURVE').data.foreach_set('color', col.astype(np.float32).ravel())
    h.materials.append(material('pelaje', lambda n: pbr(n, n('Attribute', attribute_name_='col').outputs['Color'], .5, Sheen__Weight=.3, Subsurface__Weight=.1, Subsurface__Radius=(.02, .01, .005)))); x = bpy.data.objects.new('pelaje', h); bpy.context.scene.collection.objects.link(x); x.parent = o; return x


def ojo(q, p, r, d, iris='#5a3413', parpado=None):
    """Ojo de juego: óvalo negro brillante con dos destellos. d = hacia dónde mira."""
    d = V3(d).normalized(); p = V3(p); n = plastico('#120c14', .06)
    if JUEGO: l = V3((0, 0, 1)); a = d.cross(l).normalized(); q.e(r * 1.25, n, p - d * r * .55, (1, 1, 1.18), 24); [q.e(r * k, luz('#ffffff', 2.5), p + d * r * w + l * r * u + a * r * v, seg=12) for k, w, u, v in ((.34, .5, .62, .42), (.18, .62, .12, -.4))]; return
    q.e(r, plastico('#f6efe6', .08), p, seg=20); q.e(r * .82, plastico(iris, .05), p + d * r * .3, seg=20); q.e(r * .55, n, p + d * r * .62, seg=16); q.e(r * .16, luz('#ffffff', 2), p + d * r * 1.02 + V3((0, 0, r * .4)), seg=10)


def muro(c, rug=.8):
    """Pared lisa pintada, con grano fino y apenas variación."""
    return material(f'pared{c}', lambda n: pbr(n, n.mezcla(n.math('MULTIPLY', n.rampa(n.ruido(n.coord('Object'), .5, 5), [(.35, 0.), (.7, 1.)]), .12), rgb(c), n.mezcla(1., rgb(c), rgb('#b8a898'), 'MULTIPLY')), rug, n.bump(n.ruido(n.coord('Object'), 45, 4), .18, .006)))
