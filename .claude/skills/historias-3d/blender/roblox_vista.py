"""Vista previa aproximada de un mundo de Roblox (piezas.json de scripts/roblox.luau). No es la imagen de Studio: la luz cambia.
python roblox_vista.py piezas.json salida.png "x,y,z" "mira_x,y,z" lente [ancho alto muestras]   (coordenadas de Roblox, en studs)"""
import sys, json, math, bpy, numpy as np
from mathutils import Matrix, Vector
P = json.load(open(sys.argv[1])); pos, mira = ([float(v) for v in a.split(',')] for a in sys.argv[3:5]); lente = float(sys.argv[5]); W, H, MU = (list(map(int, sys.argv[6:9])) + [960, 540, 24])[:3] if len(sys.argv) > 8 else (960, 540, 24)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4; R2B = lambda v: (v[0], -v[2], v[1])
cubo = (np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
cuna = (np.array([(x, y, z) for x in (-.5, .5) for y, z in ((-.5, -.5), (-.5, .5), (.5, .5))]), [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)])
n = 24; cv = np.array([(x, .5 * math.cos(a), .5 * math.sin(a)) for x in (-.5, .5) for a in np.arange(n) * math.tau / n]); cil = (cv, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
bv = [(.5 * math.cos(u) * math.cos(v), .5 * math.sin(u), .5 * math.cos(u) * math.sin(v)) for u in np.linspace(-math.pi / 2, math.pi / 2, 9) for v in np.arange(14) * math.tau / 14]; bola = (np.array(bv), [(i * 14 + j, (i + 1) * 14 + j, (i + 1) * 14 + (j + 1) % 14, i * 14 + (j + 1) % 14) for i in range(8) for j in range(14)])
F = {'Block': cubo, 'Cuna': cuna, 'Cylinder': cil, 'Ball': bola}; G = {}
for p in P:
    if p['a'] >= 1: pass
    else:
        v, f = F[p['f']]; c = p['c']; q = (v * np.array(p['t'])) @ np.array(c[3:]).reshape(3, 3).T + np.array(c[:3]); q = np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1); g = G.setdefault((p['m'], tuple(round(x, 3) for x in p['k']), round(p['a'], 2), p.get('g') == 'Cielo'), [[], [], 0]); g[0].append(q); g[1] += [tuple(i + g[2] for i in k) for k in f]; g[2] += len(v)
    if p.get('l'):
        l = p['l']; d = bpy.data.lights.new('l', 'POINT'); d.color = [lin(x) for x in l[:3]]; d.energy = l[4] * l[3] ** 2 * 2.2; d.shadow_soft_size = 1.2; o = bpy.data.objects.new('l', d); o.location = R2B(p['c'][:3]); s.collection.objects.link(o)
for (m, k, tr, ci), (vs, fs, _) in G.items():
    me = bpy.data.meshes.new(m); me.from_pydata(np.concatenate(vs).tolist(), [], fs); me.polygons.foreach_set('use_smooth', [len(f) == 4 and False for f in fs]); ob = bpy.data.objects.new(m, me); s.collection.objects.link(ob); mt = bpy.data.materials.new(m); me.materials.append(mt); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; col = [lin(x) for x in k] + [1]; b.inputs['Base Color'].default_value = col
    r, me_ = {'Metal': (.28, .85), 'Marble': (.22, 0), 'Glass': (.08, 0), 'Slate': (.75, 0), 'Fabric': (.95, 0), 'Wood': (.6, 0)}.get(m, (.45, 0)); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me_
    if m == 'Neon': b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = .85 if ci else 1.5
    if ci: b.inputs['Base Color'].default_value = (0, 0, 0, 1); ob.visible_diffuse = ob.visible_shadow = False  # el cielo no tapa la luz
    if tr: b.inputs['Alpha'].default_value = 1 - tr
    if m in ('Marble', 'Slate'):
        t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = .25 if m == 'Marble' else .8; t.inputs['Detail'].default_value = 8; t.inputs['Distortion'].default_value = 2 if m == 'Marble' else 0; g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'], t.inputs['Vector']); x = nt.nodes.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = .5; x.inputs[1].default_value = col; h = nt.nodes.new('ShaderNodeValToRGB'); h.color_ramp.elements[0].position = .35; h.color_ramp.elements[0].color = (.45, .5, .75, 1); h.color_ramp.elements[1].position = .55; nt.links.new(t.outputs[0], h.inputs[0]); nt.links.new(h.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], b.inputs['Base Color'])
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (.3, .36, .8, 1); b.inputs[1].default_value = .9
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.location = R2B(pos); c.rotation_euler = (Vector(R2B(mira)) - Vector(R2B(pos))).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lente; c.data.clip_end = 2000
s.render.engine = 'CYCLES'; s.cycles.samples = MU; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.cycles.sample_clamp_indirect = 4; s.cycles.use_fast_gi = True; s.world.light_settings.ao_factor = .9; s.world.light_settings.distance = 20; s.cycles.ao_bounces_render = 1
s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = .1; s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100; s.render.filepath = sys.argv[2]; bpy.ops.render.render(write_still=True)
from PIL import Image, ImageFilter, ImageChops, ImageEnhance
im = Image.open(sys.argv[2]).convert('RGB'); br = im.point(lambda v: max(0, v - 190) * 3).filter(ImageFilter.GaussianBlur(W / 70)); im = ImageEnhance.Color(ImageChops.screen(im, br.point(lambda v: int(v * .45)))).enhance(1.12); im.save(sys.argv[2])
