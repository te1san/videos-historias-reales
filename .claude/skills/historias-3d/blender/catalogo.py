# python catalogo.py salida_dir parte/total [grupo o nombres,separados] [tam] -> una foto por cosa, para revisar la biblioteca
import sys, time, os; from nucleo import *; import objetos, escena; from cosas import CATALOGO
import hogar, naturaleza
out, parte, sel = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ''; T = int(sys.argv[4]) if len(sys.argv) > 4 else 300; k, n = map(int, parte.split('/')); S = set(filter(None, sel.split(',')))
L = [b for b in dict.fromkeys(b for _, _, b in CATALOGO.values()) if not S or b in S or CATALOGO[b][1] in S]; os.makedirs(out, exist_ok=True)
for q in L[k::n]:
    t = time.time(); limpiar(); g = CATALOGO[q][0](giro=0.); s = bpy.context.scene; bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in s.objects if o.type == 'MESH' for c in o.bound_box]
    a, b = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]; c = (a + b) / 2; R = max((b - a).length / 2, .02); d = b - a; d_ = Vector((.62, -1, .42)).normalized()
    caja((R * 60, R * 60, R * .02), plastico('#cfd6dc', .5), (c.x, c.y, a.z - R * .011), r=0, padre=None)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .75, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.6; l.angle = .06; l.color = (1, .92, .8); o = bpy.data.objects.new('s', l); o.rotation_euler = (.75, .25, -.6); s.collection.objects.link(o)
    cd = bpy.data.cameras.new('c'); cd.lens = 60; cd.clip_start = R * .01; cd.clip_end = R * 100; o = bpy.data.objects.new('c', cd); o.location = c + d_ * R * 3.55; o.rotation_euler = (-d_).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o); s.camera = o
    escena.ajustes(T, T, 20); s.render.threads_mode = 'FIXED'; s.render.threads = 2; escena.render(f'{out}/{q}.png'); print(q, [round(x, 2) for x in d], 'piso', round(a.z, 2), round(time.time() - t, 1), flush=True)
