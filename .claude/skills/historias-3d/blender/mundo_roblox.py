"""Usa dentro de los videos un mundo hecho para Roblox (assets/mundos/*.json.gz, ver references/roblox.md). Así el mundo del video y el de Studio son el mismo."""
import json, gzip, os, numpy as np
from nucleo import *
import escena
K = .335  # un stud en metros: el mismo tamaño de los personajes
_c = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); _n = 24; _a = np.arange(_n) * math.tau / _n
_b = np.array([(.5 * math.cos(u) * math.cos(v), .5 * math.sin(u), .5 * math.cos(u) * math.sin(v)) for u in np.linspace(-math.pi / 2, math.pi / 2, 13) for v in np.arange(20) * math.tau / 20])
FORMA = [(_c, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]),
    (np.array([(x, y, z) for x in (-.5, .5) for y, z in ((-.5, -.5), (-.5, .5), (.5, .5))]), [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]),
    (np.array([(x, .5 * math.cos(a), .5 * math.sin(a)) for x in (-.5, .5) for a in _a]), [tuple(range(_n))[::-1], tuple(range(_n, 2 * _n))] + [(i, (i + 1) % _n, _n + (i + 1) % _n, _n + i) for i in range(_n)]),
    (_b, [(i * 20 + j, (i + 1) * 20 + j, (i + 1) * 20 + (j + 1) % 20, i * 20 + (j + 1) % 20) for i in range(12) for j in range(20)])]


def mundo(nombre, centro=(0, 0), ambiente='#6a4ab8', fuerza=.9, luces=1.):
    """centro = (x, z) en studs donde quedan los actores; la cámara mira hacia -Z de Roblox."""
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'mundos', nombre + '.json.gz'); s = bpy.context.scene; s['juego'] = 1; BRUMA['dist'] = 0; G = {}; suave = set()
    for f, m, t, p, rot, color, a, g, l in json.load(gzip.open(ruta)):
        q0 = np.array(p) - (centro[0], 0, centro[1])
        if l: d = bpy.data.lights.new('l', 'POINT'); d.color = rgb('#%02x%02x%02x' % tuple(round(x * 255) for x in l[:3]))[:3]; d.energy = l[4] * l[3] ** 2 * 2.2 * K * K * luces; d.shadow_soft_size = .4; o = bpy.data.objects.new('l', d); o.location = (q0[0] * K, -q0[2] * K, q0[1] * K); s.collection.objects.link(o)
        if a >= 1: continue
        v, c = FORMA[f]; q = ((v * np.array(t)) @ np.array(rot).reshape(3, 3).T + q0) * K; q = np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1); e = G.setdefault((m, color, a, g == 'Cielo', f > 1), [[], [], 0]); e[0].append(q); e[1] += [tuple(i + e[2] for i in k) for k in c]; e[2] += len(v)
    for (m, color, a, ci, re), (vs, fs, _) in G.items():
        def f(n, m=m, color='#' + color, a=a, ci=ci):
            if ci: return n('Emission', Color=rgb(color), Strength=.85)
            co, rug = rgb(color), {'Metal': .28, 'Marble': .2, 'Glass': .08, 'Slate': .75, 'Fabric': .95, 'Wood': .6, 'Grass': .9}.get(m, .42); x = dict(Alpha=1 - a) if a else {}
            if m == 'Neon': return pbr(n, co, .4, None, Emission__Color=co, Emission__Strength=1.5, **x)
            if m == 'Metal': return pbr(n, co, rug, None, Metallic=.8, **x)
            if m in ('Marble', 'Slate', 'Grass', 'Wood'): ru = n.ruido(n('NewGeometry').outputs['Position'], {'Marble': .7, 'Grass': 5}.get(m, 2.4), 6, .6, dist=1.5 if m == 'Marble' else 0); co = n.mezcla(n.rampa(ru, [(.35, .28), (.62, 0.)]), co, n.mezcla(1., co, rgb('#8a7ab8'), 'MULTIPLY'))
            return pbr(n, co, rug, None, Coat__Weight=.3 if m in ('Marble', 'SmoothPlastic') else 0., Coat__Roughness=.12, **x)
        me = bpy.data.meshes.new(m); me.from_pydata(np.concatenate(vs).tolist(), [], fs); o = bpy.data.objects.new('mundo', me); s.collection.objects.link(o); me.materials.append(material(f'rbx{m}{color}{a}{ci}', f))
        if re: me.polygons.foreach_set('use_smooth', [len(c) == 4 for c in fs])
        if ci: o.visible_diffuse = o.visible_shadow = False  # el cielo pintado no tapa la luz
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N(w.node_tree); n.pon(n('OutputWorld').inputs[0], n('Background', Color=rgb(ambiente), Strength=fuerza))


def santilandia(hora='noche', zona='avenida', **k):
    """Parque de diversiones propio, siempre de noche. zona: entrada, avenida, carrusel o rueda."""
    mundo('santilandia', {'entrada': (0, 128), 'avenida': (0, 62), 'carrusel': (0, 26), 'rueda': (0, -58)}[zona]); return dict(suelo=.01)
