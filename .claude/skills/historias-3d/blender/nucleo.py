"""Base del motor: materiales procedurales, mallas y utilidades de Blender (bpy)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler

BRUMA = {'color': (.72, .82, .95), 'dist': 0}  # dist en metros; 0 = sin bruma


def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if 'cycles' not in bpy.context.preferences.addons:
        bpy.ops.preferences.addon_enable(module='cycles')
    MATS.clear()


def rgb(h):
    """'#rrggbb' (sRGB) -> lineal RGBA."""
    if not isinstance(h, str):
        return (*h[:3], 1)
    h = h.lstrip('#')
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return (*[f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)], 1)


MATS = {}


class N:
    """Atajo para armar nodos: n('ShaderNodeX', entrada=valor|socket, prop_=valor)."""
    def __init__(s, tree):
        s.t = tree

    def __call__(s, tipo, *pos, **kw):
        n = s.t.nodes.new(tipo if tipo.startswith('ShaderNode') else 'ShaderNode' + tipo)
        for k, v in list(kw.items()):
            if k.endswith('_'):
                setattr(n, k[:-1], v)
        for i, v in enumerate(pos):
            s.pon(n.inputs[i], v)
        for k, v in kw.items():
            if not k.endswith('_'):
                s.pon(n.inputs[k.replace('__', ' ')], v)
        return n

    def pon(s, sock, v):
        if v is None:
            return
        if hasattr(v, 'outputs'):
            v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket):
            s.t.links.new(v, sock)
        else:
            sock.default_value = v

    def math(s, op, a, b=None, c=None, clamp=False):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            s.pon(n.inputs[i], v)
        return n.outputs[0]

    def rampa(s, fac, paradas):
        n = s.t.nodes.new('ShaderNodeValToRGB'); s.pon(n.inputs[0], fac)
        e = n.color_ramp.elements
        while len(e) < len(paradas):
            e.new(.5)
        for q, (p, c) in zip(e, paradas):
            q.position = p; q.color = rgb(c) if isinstance(c, str) else (c, c, c, 1) if isinstance(c, (int, float)) else rgb(c)
        return n.outputs[0]

    def mezcla(s, fac, a, b, modo='MIX'):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = modo
        s.pon(n.inputs[0], fac); s.pon(n.inputs[6], a); s.pon(n.inputs[7], b)
        return n.outputs[2]

    def coord(s, cual='Object', escala=1):
        c = s.t.nodes.new('ShaderNodeTexCoord').outputs[cual]
        if escala == 1:
            return c
        return s('Mapping', Vector=c, Scale=(escala,) * 3 if isinstance(escala, (int, float)) else escala).outputs[0]

    def ruido(s, v, escala=5, detalle=4, rug=.55, salida=0, dist=0):
        return s('TexNoise', Vector=v, Scale=escala, Detail=detalle, Roughness=rug, Distortion=dist).outputs[salida]

    def bump(s, h, fuerza=.3, dist=.02, normal=None):
        return s('Bump', Height=h, Strength=fuerza, Distance=dist, Normal=normal).outputs[0]


def cerrar(n, shader):
    """Conecta la salida y agrega bruma con la distancia (perspectiva aérea)."""
    if BRUMA['dist']:
        z = n('CameraData').outputs['View Distance']
        f = n.math('SUBTRACT', 1, n.math('EXPONENT', n.math('DIVIDE', z, -BRUMA['dist'])))
        f = n.math('MULTIPLY', n.math('MULTIPLY', f, .92), n('LightPath').outputs['Is Camera Ray'])
        em = n('Emission', Color=(*BRUMA['color'], 1), Strength=BRUMA.get('fuerza', 1))
        shader = n('MixShader', f, shader, em)
    out = n('OutputMaterial'); n.pon(out.inputs[0], shader)


def material(nombre, hacer):
    if nombre in MATS:
        return MATS[nombre]
    m = bpy.data.materials.new(nombre); m.use_nodes = True; m.node_tree.nodes.clear()
    n = N(m.node_tree); cerrar(n, hacer(n)); MATS[nombre] = m
    return m


def pbr(n, color, rug=.6, normal=None, **k):
    return n('BsdfPrincipled', Base__Color=rgb(color) if isinstance(color, str) else color, Roughness=rug, Normal=normal, **k)


# ---------- materiales de personajes ----------
def plastico(c, rug=.35):
    return material(f'plast{c}{rug}', lambda n: pbr(n, c, rug, Coat__Weight=.25, Coat__Roughness=.2))


def piel(c):
    return material(f'piel{c}', lambda n: pbr(n, c, .42, Subsurface__Weight=.18, Subsurface__Radius=(.12, .04, .02), Subsurface__Scale=.25, Coat__Weight=.12, Coat__Roughness=.3))


def tela(c, tipo='tejido'):
    def f(n):
        v = n.coord('Object')
        g = n.ruido(v, 3.5, 3)
        col = n.mezcla(n.rampa(g, [(.35, 0.), (.7, 1.)]), tuple(x * .82 for x in rgb(c)[:3]) + (1,), rgb(c))
        if tipo == 'mezclilla':
            o = n('TexWave', Vector=v, Scale=26, Distortion=.6, wave_type_='BANDS', bands_direction_='DIAGONAL').outputs[1]
            col = n.mezcla(n.math('MULTIPLY', n.ruido(v, 90, 2), .5), col, tuple(min(1, x * 1.9 + .02) for x in rgb(c)[:3]) + (1,))
            nor = n.bump(o, .25, .012)
        elif tipo == 'punto':
            a = n('TexWave', Vector=v, Scale=9, Distortion=0, bands_direction_='Z').outputs[1]
            b = n('TexWave', Vector=v, Scale=9, Distortion=0, bands_direction_='X').outputs[1]
            nor = n.bump(n.math('MULTIPLY', a, b), .55, .03)
        elif tipo == 'cuero':
            nor = n.bump(n('TexVoronoi', Vector=v, Scale=32).outputs[0], .18, .01)
        else:
            nor = n.bump(n.ruido(v, 130, 2), .3, .012)
        return pbr(n, col, .38 if tipo == 'cuero' else .82, nor, Sheen__Weight=0 if tipo == 'cuero' else .22, Sheen__Roughness=.4)
    return material(f'tela{c}{tipo}', f)


def metal(c, rug=.22):
    return material(f'metal{c}{rug}', lambda n: pbr(n, c, rug, Metallic=1.))


def luz(c, f=6):
    return material(f'luz{c}{f}', lambda n: n('Emission', Color=rgb(c), Strength=f))


def vidrio(c='#9fd4ea', rug=.04):
    return material(f'vidrio{c}{rug}', lambda n: pbr(n, c, rug, Metallic=.55, Coat__Weight=1., Coat__Roughness=.02))


def cabello(c, c2=None):
    def f(n):
        uv = n.coord('UV')
        x = n('SeparateXYZ', uv)
        hebra = n.ruido(n('Mapping', Vector=uv, Scale=(26, 1.1, 1)).outputs[0], 1.6, 5, .6)
        base = tuple(v * .5 for v in rgb(c)[:3]) + (1,)
        claro = rgb(c2 or c)
        col = n.mezcla(n.rampa(x.outputs[1], [(0, 0.), (.55, .75), (1, 1.)]), base, claro)
        col = n.mezcla(n.math('MULTIPLY', n.rampa(hebra, [(.4, 1.), (.62, 0.)]), .5), col, tuple(v * .4 for v in rgb(c)[:3]) + (1,))
        return pbr(n, col, .3, n.bump(hebra, .45, .03), Anisotropic=.6, Coat__Weight=.35, Coat__Roughness=.18, Subsurface__Weight=.05)
    return material(f'pelo{c}{c2}', f)


# ---------- mallas ----------
def objeto(nombre, me, mat=None, padre=None, pos=(0, 0, 0), rot=(0, 0, 0), esc=None, suave=True, col=None):
    o = bpy.data.objects.new(nombre, me)
    (col or bpy.context.scene.collection).objects.link(o)
    if mat:
        if not len(me.materials):
            me.materials.append(mat)
    if suave and hasattr(me, 'polygons') and len(me.polygons):
        me.shade_smooth()
    o.location = pos; o.rotation_euler = rot
    if esc is not None:
        o.scale = (esc,) * 3 if isinstance(esc, (int, float)) else esc
    if padre:
        o.parent = padre
    return o


def vacio(nombre, padre=None, pos=(0, 0, 0), rot=(0, 0, 0), esc=1):
    o = bpy.data.objects.new(nombre, None); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = rot; o.scale = (esc,) * 3; o.parent = padre
    return o


CAJAS = {}


def malla_caja(x, y, z, r=.05, seg=4):
    k = (round(x, 4), round(y, 4), round(z, 4), round(r, 4), seg)
    me = CAJAS.get(k)
    try:
        if me and me.name:
            return me.copy()
    except ReferenceError:
        CAJAS.clear()
    me = bpy.data.meshes.new('caja'); b = bmesh.new()
    bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=(x, y, z), verts=b.verts)
    if r:
        bmesh.ops.bevel(b, geom=b.edges[:] + b.verts[:], offset=min(r, min(x, y, z) * .499), segments=seg, profile=.5, affect='EDGES')
    b.to_mesh(me); b.free(); CAJAS[k] = me
    return me.copy()


def caja(dim, mat, pos=(0, 0, 0), rot=(0, 0, 0), r=.05, padre=None, seg=3, nombre='caja', col=None):
    o = objeto(nombre, malla_caja(*dim, r, seg), mat, padre, pos, rot, suave=r > 0, col=col)
    return o


def cil(r1, r2, h, mat, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, seg=24, nombre='cil', bis=0., col=None):
    me = bpy.data.meshes.new(nombre); b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    if bis:
        bmesh.ops.bevel(b, geom=[e for e in b.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6], offset=bis, segments=3, affect='EDGES')
    b.to_mesh(me); b.free()
    o = objeto(nombre, me, mat, padre, pos, rot, col=col)
    if hasattr(me, 'set_sharp_from_angle'):
        me.set_sharp_from_angle(angle=.7)
    return o


def esfera(r, mat, pos=(0, 0, 0), esc=None, padre=None, seg=24, nombre='esf', rot=(0, 0, 0), col=None):
    me = bpy.data.meshes.new(nombre); b = bmesh.new()
    bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2 + 2, radius=r); b.to_mesh(me); b.free()
    return objeto(nombre, me, mat, padre, pos, rot, esc, col=col)


def toro(R, r, mat, pos=(0, 0, 0), rot=(0, 0, 0), padre=None, seg=36, esc=None):
    vs, fs, m = [], [], 14
    for i in range(seg):
        a = i / seg * math.tau
        for j in range(m):
            b = j / m * math.tau; q = R + r * math.cos(b)
            vs.append((q * math.cos(a), q * math.sin(a), r * math.sin(b)))
            fs.append((i * m + j, (i + 1) % seg * m + j, (i + 1) % seg * m + (j + 1) % m, i * m + (j + 1) % m))
    me = bpy.data.meshes.new('toro'); me.from_pydata(vs, [], fs)
    return objeto('toro', me, mat, padre, pos, rot, esc)


def poli(vs, fs, mat, padre=None, nombre='poli', suave=False, pos=(0, 0, 0), rot=(0, 0, 0), grosor=0, col=None):
    me = bpy.data.meshes.new(nombre); me.from_pydata(vs, [], fs); me.update()
    o = objeto(nombre, me, mat, padre, pos, rot, suave=suave, col=col)
    if grosor:
        s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = grosor; s.offset = 0
    return o


def tubos(lista, mat, nombre='tubos', padre=None, seg=7, col=None):
    """lista de caminos [(punto, radio), ...] -> una sola malla con UV (u alrededor, v a lo largo)."""
    vs, fs, uv = [], [], []
    for cam in lista:
        base = len(vs); n = len(cam); ref = Vector((.13, .21, .97))
        for i, (p, r) in enumerate(cam):
            a = Vector(cam[max(0, i - 1)][0]); b = Vector(cam[min(n - 1, i + 1)][0]); t = (b - a).normalized()
            if abs(t.dot(ref)) > .95: ref = Vector((.97, .1, .2))
            x = t.cross(ref).normalized(); y = t.cross(x)
            for j in range(seg):
                q = j / seg * math.tau; vs.append(tuple(Vector(p) + (x * math.cos(q) + y * math.sin(q)) * r))
        for i in range(n - 1):
            for j in range(seg):
                k = (j + 1) % seg
                fs.append((base + i * seg + j, base + i * seg + k, base + (i + 1) * seg + k, base + (i + 1) * seg + j))
                uv += [(j / seg, i / (n - 1)), ((j + 1) / seg, i / (n - 1)), ((j + 1) / seg, (i + 1) / (n - 1)), (j / seg, (i + 1) / (n - 1))]
    me = bpy.data.meshes.new(nombre); me.from_pydata(vs, [], fs)
    l = me.uv_layers.new(name='UV'); l.data.foreach_set('uv', [c for u in uv for c in u]); me.update()
    return objeto(nombre, me, mat, padre, col=col)


def regar(puntos, hijo, nombre='riego', padre=None):
    """Miles de copias baratas: puntos = [(pos, normal, giro, escala)]. El hijo apunta a +Z."""
    vs, fs = [], []
    for p, nor, giro, e in puntos:
        z = Vector(nor).normalized(); x = z.orthogonal().normalized(); y = z.cross(x)
        c, s = math.cos(giro), math.sin(giro); u = x * c + y * s; w = y * c - x * s; h = e / 2; p = Vector(p); b = len(vs)
        vs += [tuple(p - u * h - w * h), tuple(p + u * h - w * h), tuple(p + u * h + w * h), tuple(p - u * h + w * h)]
        fs.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new(nombre); me.from_pydata(vs, [], fs); me.update()
    o = objeto(nombre, me, padre=padre, suave=False)
    o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.instance_faces_scale = 1
    o.show_instancer_for_render = False; o.show_instancer_for_viewport = False
    hijo.parent = o
    return o


def unir(g, nombre='unido'):
    """Funde los hijos de un vacío en una sola malla (necesario para usarlo en regar)."""
    vs, fs, mi, mats = [], [], [], []
    for o in list(g.children):
        M = o.matrix_basis; b = len(vs); vs += [tuple(M @ v.co) for v in o.data.vertices]; m = o.data.materials[0]
        if m not in mats: mats.append(m)
        for p in o.data.polygons: fs.append(tuple(b + i for i in p.vertices)); mi.append(mats.index(m))
        bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(nombre); me.from_pydata(vs, [], fs)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', mi); me.update(); bpy.data.objects.remove(g); return objeto(nombre, me)
