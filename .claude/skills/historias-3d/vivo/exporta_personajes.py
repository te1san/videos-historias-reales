"""Saca a los personajes del canal para el motor de movimiento (GLB con esqueleto de vacíos, rodillas incluidas).
  PY exporta_personajes.py carpeta [santi vale taco:traje ...]   ("quien:traje" para vestirlo)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
import bpy, nucleo; nucleo.limpiar()
import actores as A
from nucleo import *
bpy.ops.preferences.addon_enable(module='io_scene_gltf2')


def m(nombre, c, rug, met=0., e=0.):
    def f(n): return n('BsdfPrincipled', Base__Color=rgb(c), Roughness=rug, Metallic=met, Emission__Color=rgb(c), Emission__Strength=e)
    return nucleo.material(nombre, f)


A.tela = lambda c, tipo='tejido': m(f'tela{c}{tipo}', c, .45 if tipo == 'cuero' else .8)
A.piel = lambda c: m(f'piel{c}', c, .45)
A.plastico = lambda c, rug=.35: m(f'plast{c}{rug}', c, rug)
A.metal = lambda c, rug=.22: m(f'metal{c}{rug}', c, max(.25, rug), .75)
A.vidrio = lambda c='#9fd4ea', rug=.04: m(f'vidrio{c}', c, .08, .3)
A.luz = lambda c, f=6: m(f'luz{c}', c, .5, 0, 2.)
A.cabello = lambda c, c2=None: m(f'pelo{c}{c2 or c}', c, .38)
A.cabeza_mat = lambda p, img: m(f"cabeza{p['piel']}", p['piel'], .42)  # el color va en el nombre: si no, todos heredan la piel del primero
A.ELENCO['mama'] = {**json.loads(json.dumps(A.ELENCO['taco'])), 'piel': '#c79bff', 'branquias': '#7a22e0', 'ojos': '#c8287a', 'ojos2': '#3a0a3a', 'cejas': '#4a1478', 'pestanas': True, 'rubor': 2.2, 'accesorios': [{'tipo': 'aretes', 'color': '#ffc83a'}],
    'ropa': {'torso': '#e0338a', 'pantalon': '#a81f6a', 'zapato': '#ffc83a', 'suela': '#e0338a', 'puno': '#ffc83a', 'detalles': [['cuello', '#fff1fa'], ['cadena', '#ffc83a']]}}


def rodillas(a):
    """Parte cada pierna en muslo y pantorrilla para poder correr, hincarse y patear."""
    for n in 'DI':
        b = a.pierna[n]; K = b.children[0]; k = K.scale[0]; hijos = list(K.children); pant = hijos[0]; h = pant.dimensions; mat = pant.data.materials[0]; alto = h.z; z0 = pant.location.z + alto / 2; corte = z0 - alto * .5 - .04
        rod = vacio('rodilla' + n, b, (0, 0, corte * k)); K2 = vacio('k', rod, esc=k)
        for o in hijos[1:]: o.location.z -= corte; o.parent = K2
        bpy.data.objects.remove(pant); L = z0 - corte
        caja((.97, .99, L + .2), mat, (0, 0, z0 - (L + .2) / 2), r=.13, padre=K, seg=4); q = alto - L
        caja((.93, .95, q + .2), mat, (0, .01, .2 - (q + .2) / 2), r=.13, padre=K2, seg=4)


out = sys.argv[1]; os.makedirs(out, exist_ok=True); D = {}
for w in sys.argv[2:] or ['santi', 'vale', 'taco', 'bruno', 'mama']:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    q, _, tr = w.partition(':'); a = A.Actor(q, tr or None); rodillas(a)
    for o in bpy.data.objects:
        for s in list(o.modifiers):
            if s.type == 'SUBSURF': o.modifiers.remove(s)
    f = f'{out}/{w.replace(":", "-")}.glb'; bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_apply=True, export_yup=True, export_animations=False, export_lights=False, export_cameras=False, export_image_format='NONE')
    p = a.p; D[w] = {k: p[k] for k in p if k not in ('ropa', 'pelo', 'accesorios')}; D[w]['alto'] = 0
    print(w, sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), os.path.getsize(f) // 1024, 'KB', flush=True)
json.dump(D, open(f'{out}/personajes.json', 'w'), ensure_ascii=False)
