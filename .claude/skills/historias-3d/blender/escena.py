"""Luz, cielo, cámara y render."""
import os
from nucleo import *
JUEGO_EXPO = -.25  # las ciudades de juego usan colores puros, sin el lavado de cine
HORAS = {  # elevación del sol, azimut, fuerza cielo, sol, color sol, exposición, bruma
    'dia': dict(el=46, az=-28, cielo=.16, sol=6.2, col='#fff1dc', nubes=.55, bruma=(.62, .76, .95), dist=900),
    'atardecer': dict(el=9, az=-52, cielo=.3, sol=5, col='#ffb066', nubes=.6, bruma=(1.0, .62, .42), dist=420),
    'noche': dict(el=30, az=40, cielo=0, sol=.35, col='#8fb0ff', nubes=.3, bruma=(.05, .08, .2), dist=500),
}


def preparar_bruma(hora, f=1):
    h = HORAS[hora]; BRUMA.update(color=h['bruma'], dist=h['dist'] * f, fuerza=.62 if hora != 'noche' else .5)


def cielo(hora='dia', giro=0):
    h = HORAS[hora]; w = bpy.data.worlds.new('cielo'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N(w.node_tree)
    d = n('TexCoord').outputs['Generated']; s = n('SeparateXYZ', d); z = n.math('MAXIMUM', s.outputs[2], .0)
    if hora == 'dia': c = n.rampa(z, [(0, '#cfe6fa'), (.12, '#93c8f5'), (.4, '#2f86ea'), (1, '#0f52bc')])
    elif hora == 'atardecer': c = n.rampa(z, [(0, '#ffb45e'), (.1, '#ff8f5a'), (.26, '#d8628c'), (.5, '#6a4aa8'), (1, '#2c2f78')])
    else: c = n.rampa(z, [(0, '#2a3a78'), (.3, '#101a48'), (1, '#050a22')])
    dz = n.math('ADD', z, .12); uv = n('CombineXYZ', n.math('DIVIDE', s.outputs[0], dz), n.math('DIVIDE', s.outputs[1], dz), giro)
    a = n.ruido(uv, .62, 9, .56, dist=.25); den = n.rampa(a, [(.5, 0.), (.64, 1.)])
    som = n.ruido(n('Mapping', Vector=uv, Location=(.12, .1, 0)).outputs[0], .62, 9, .56, dist=.25)
    luzn = {'dia': ('#ffffff', '#a9bcd4'), 'atardecer': ('#ffd9a8', '#b0607e'), 'noche': ('#33457c', '#141c42')}[hora]
    cn = n.mezcla(n.rampa(som, [(.5, 0.), (.72, 1.)]), rgb(luzn[0]), rgb(luzn[1]))
    f = n.math('MULTIPLY', n.math('MULTIPLY', den, n.rampa(z, [(.02, 0.), (.14, 1.)])), .95); c = n.mezcla(f, c, cn)
    if hora == 'noche':
        e = n('TexVoronoi', Vector=d, Scale=190); c = n.mezcla(n.math('MULTIPLY', n.math('LESS_THAN', e.outputs[0], .035), n.math('SUBTRACT', 1, f)), c, (3, 3, 3.4, 1))
    bg = n('Background', Color=c, Strength={'dia': 1.45, 'atardecer': 1.25, 'noche': 1.}[hora]); o = n('OutputWorld'); n.pon(o.inputs[0], bg)
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = h['sol']; l.color = rgb(h['col'])[:3]; l.angle = .012; ob = bpy.data.objects.new('sol', l); bpy.context.scene.collection.objects.link(ob)
    el, az = math.radians(h['el']), math.radians(h['az']); v = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); ob.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    return ob


def foco(pos, a, energia=60, color='#ffffff', tam=1.5):
    l = bpy.data.lights.new('foco', 'AREA'); l.energy = energia; l.color = rgb(color)[:3]; l.size = tam; o = bpy.data.objects.new('foco', l); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = (Vector(pos) - Vector(a)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False
    return o


def camara(pos, a, lente=35, foco_en=None, f=2.8, rollo=0):
    c = bpy.context.scene.camera
    if not c: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c
    c.location = pos; c.rotation_euler = (Vector(pos) - Vector(a)).to_track_quat('Z', 'Y').to_euler(); c.rotation_euler.rotate_axis('Z', math.radians(rollo)); c.data.lens = lente; c.data.clip_end = 5000
    c.data.dof.use_dof = bool(f); c.data.dof.focus_distance = (Vector(foco_en or a) - Vector(pos)).length; c.data.dof.aperture_fstop = f or 8
    return c


def ajustes(w=1280, h=720, muestras=48, rebotes=4, expo=.2, look='AgX - High Contrast'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; r = s.render; r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; c = s.cycles; c.samples = muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = rebotes; c.diffuse_bounces = min(3, rebotes); c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    r.use_persistent_data = True; h = int(os.environ.get('HILOS', 0)); r.threads_mode = 'FIXED' if h else 'AUTO'; r.threads = h or r.threads; juego = bool(s.get('juego')); s.view_settings.view_transform = 'Khronos PBR Neutral' if juego else 'AgX'; s.view_settings.look = 'None' if juego else look; s.view_settings.exposure = expo + JUEGO_EXPO if juego else expo; r.image_settings.file_format = 'PNG'


def render(ruta):
    bpy.context.scene.render.filepath = ruta; bpy.ops.render.render(write_still=True)
