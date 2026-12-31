"""Muebles, electrónica, cocina, baño y escuela."""
from cosas import *
H, EL, CO, BA, ES = 'muebles', 'electronica', 'cocina', 'bano', 'escuela'


@cosa('sofa', grupo=H)
def _(p, color='#3f6f8f', plazas=3, cojin='#ffb347', cojin2='#f3ead8'):
    w = plazas * .72; T = tel(color); m = mad('#5a3a22'); p.b((w + .42, .92, .3), T, (0, 0, .3), n=.2)
    for i in range(plazas): x = (i - (plazas - 1) / 2) * .72; p.b((.72, .74, .24), T, (x, -.08, .47), n=.3); p.b((.7, .26, .56), T, (x, .3, .73), (-.2, 0, 0), .34)
    for s in (-1, 1): p.b((.25, .95, .56), T, (s * (w / 2 + .1), 0, .42), n=.28); [p.y(.022, .032, .18, m, (s * (w / 2 + .05), y, .08), seg=14) for y in (-.36, .36)]
    for s, c in ((-1, cojin), (1, cojin2))[:min(2, plazas)]: p.b((.44, .17, .42), tel(c), (s * (w / 2 - .24), .02, .78), (-.3, s * .2, s * -.15), .55)


@cosa('sillon', grupo=H)
def _(p, color='#d9622b'): p.sub('sofa', color=color, plazas=1, cojin='#fff3dc', cojin2=color)


@cosa('silla', grupo=H)
def _(p, color='#b9793f', asiento='#e9dfcc'):
    m = mad(color)
    for sx in (-1, 1): p.tubo([(sx * .19, -.19, .45), (sx * .215, -.215, 0)], [.021, .014], m); p.tubo([(sx * .215, .25, 0), (sx * .19, .2, .45), (sx * .185, .24, .72), (sx * .17, .3, .92)], [.014, .021, .019, .016], m); p.tubo([(sx * .2, -.2, .2), (sx * .2, .21, .2)], .011, m)
    p.c((.44, .44, .035), m, (0, 0, .445), r=.015); p.b((.42, .42, .07), tel(asiento), (0, 0, .485), n=.3)
    for i in range(3): p.c((.36 - i * .01, .02, .065), m, (0, .235 + i * .025, .6 + i * .125), (-.2, 0, 0), .009)


@cosa('silla_oficina', 'silla_gamer', grupo=H)
def _(p, color='#17181c', acento='#ff2f4a'):
    T, A, n = tel(color, 'cuero'), tel(acento, 'cuero'), negro(.4)
    for i in range(5): a = i / 5 * math.tau; p.tubo([(0, 0, .1), (math.cos(a) * .3, math.sin(a) * .3, .075)], [.035, .02], n); p.e(.035, n, (math.cos(a) * .31, math.sin(a) * .31, .035), (1, .7, 1), 16)
    p.y(.028, .028, .32, cromo(), (0, 0, .26)); p.b((.54, .54, .14), T, (0, -.02, .48), n=.32); p.b((.5, .15, .86), T, (0, .27, .92), (-.14, 0, 0), .36)
    for s in (-1, 1): p.b((.09, .19, .78), A, (s * .22, .245, .93), (-.14, 0, s * .12), .4); p.b((.09, .5, .16), A, (s * .25, -.02, .51), n=.35); p.tubo([(s * .27, .08, .46), (s * .33, .06, .58), (s * .33, .02, .7)], .016, n); p.b((.075, .27, .035), n, (s * .33, -.03, .715), n=.3)
    p.b((.28, .1, .15), A, (0, .27, 1.24), (-.14, 0, 0), .5)


@cosa('banco', grupo=H)
def _(p, color='#d49a5a'): m = mad(color); p.y(.17, .165, .035, m, (0, 0, .73), bis=.008); [p.tubo([(s * .1, t * .1, .72), (s * .19, t * .19, 0)], [.018, .013], m) for s in (-1, 1) for t in (-1, 1)]; p.t(.2, .009, cromo(), (0, 0, .28), esc=(1, 1, 1))


@cosa('mesa', 'comedor', grupo=H)
def _(p, color='#a8703c', largo=1.8, ancho=.9):
    m = mad(color); p.c((largo, ancho, .045), m, (0, 0, .745), r=.015); p.c((largo - .3, ancho - .24, .07), m, (0, 0, .69), r=.01)
    for s in (-1, 1):
        for t in (-1, 1): p.tubo([(s * (largo / 2 - .16), t * (ancho / 2 - .13), .72), (s * (largo / 2 - .09), t * (ancho / 2 - .08), 0)], [.035, .02], m, 16)


@cosa('mesa_centro', grupo=H)
def _(p, color='#8a5a34'): m = mad(color); p.b((1.15, .62, .04), claro('#d8f0ee', .2), (0, 0, .4), n=.35); p.b((1.0, .5, .03), m, (0, 0, .16), n=.35); [p.tubo([(s * .44, t * .2, .385), (s * .5, t * .24, 0)], [.02, .014], m) for s in (-1, 1) for t in (-1, 1)]; p.sub('libro', (-.25, .03, .175), .3); p.sub('florero', (.25, .05, .42), esc=.7)


@cosa('escritorio', grupo=H)
def _(p, color='#c99a63'):
    m = mad(color); b = blanco(.35); p.c((1.4, .65, .035), m, (0, 0, .735)); p.c((.42, .56, .66), b, (.46, .02, .37), r=.01); [p.tubo([(-.64, y, .72), (-.64, y, 0)], .018, negro(.4)) for y in (-.27, .27)]
    for i in range(3): p.c((.39, .02, .195), b, (.46, -.27, .6 - i * .21), r=.008); p.c((.13, .015, .015), metal('#c9a25a', .25), (.46, -.29, .63 - i * .21), r=.005)


@cosa('cama', grupo=H)
def _(p, color='#3a6ea5', madera='#8a5a34', ancho=1.6):
    m = mad(madera); s = tel('#fbfaf6', 'liso'); c = tel(color); p.c((ancho + .1, 2.1, .26), m, (0, 0, .2), r=.03); p.b((ancho, 2.0, .28), s, (0, 0, .43), n=.16)
    p.b((ancho + .3, .2, 1.0), tel('#d9cdbb'), (0, 1.1, .65), n=.2); p.b((ancho + .14, 1.36, .24), c, (0, -.3, .5), n=.2); p.b((ancho + .15, .34, .27), s, (0, .4, .505), n=.25); vs, fs = [], []; N_ = 40
    for i in range(-1, 2, 2): p.b((ancho * .44, .42, .19), s, (i * ancho * .235, .72, .64), (.35, 0, i * .05), .5); p.b((.4, .16, .36), tel('#ffb347'), (i * ancho * .2, .48, .74), (-.45, 0, i * .12), .55)
    [p.y(.03, .02, .08, m, (x * ancho / 2 * .9, y, .04)) for x in (-1, 1) for y in (-.95, .95)]


@cosa('buro', 'mesa_noche', grupo=H)
def _(p, color='#8a5a34'): m = mad(color); p.c((.48, .4, .42), m, (0, 0, .33), r=.02); [(p.c((.44, .02, .18), m, (0, -.2, .43 - i * .2), r=.008), p.e(.016, metal('#d9b25a'), (0, -.222, .43 - i * .2), seg=14)) for i in range(2)]; [p.tubo([(s * .19, t * .15, .13), (s * .21, t * .17, 0)], [.018, .012], m) for s in (-1, 1) for t in (-1, 1)]


@cosa('closet', 'ropero', grupo=H)
def _(p, color='#f2efe9'): b = plastico(color, .4); p.c((1.8, .6, 2.2), b, (0, 0, 1.1)); [(p.c((.58, .025, 2.1), b, (x, -.305, 1.1), r=.01), p.c((.48, .012, 1.95), b, (x, -.32, 1.1), r=.006), p.c((.015, .03, .4), metal('#c9a25a', .25), (x + .23, -.345, 1.05), r=.006)) for x in (-.595, 0, .595)]


@cosa('librero', 'estante', grupo=H)
def _(p, color='#7a4c28', semilla=1):
    m = mad(color); q = random.Random(semilla); [p.c((.03, .32, 2.0), m, (s * .56, 0, 1.0), r=.006) for s in (-1, 1)]; p.c((1.14, .015, 2), m, (0, .155, 1), r=0); C = ['#c0392b', '#1f6fb0', '#e6a817', '#2e8b57', '#6b3fa0', '#f1ead8', '#d9622b', '#24324a']
    for i in range(6):
        z = .05 + i * .385; p.c((1.12, .32, .028), m, (0, 0, z), r=.006)
        if i == 5: break
        x = -.52
        while x < .42:
            if q.random() < .1: p.sub('florero', (x + .07, 0, z + .014), esc=.55, color=q.choice(C)); x += .16; continue
            w, h = q.uniform(.022, .05), q.uniform(.2, .3); p.c((w, q.uniform(.17, .22), h), tel(q.choice(C), 'cuero'), (x + w / 2, -.03, z + .014 + h / 2), (0, .12 if q.random() < .08 else 0, 0), .004); x += w + .003


@cosa('mueble_tv', grupo=H)
def _(p, color='#b07a44'): m = mad(color); b = blanco(.35); p.c((1.8, .4, .36), m, (0, 0, .32), r=.015); [p.c((.56, .02, .29), b, (x, -.205, .32), r=.008) for x in (-.58, .58)]; p.c((.54, .1, .28), negro(.6), (0, -.17, .32), r=.004); [p.tubo([(s * .78, t * .14, .15), (s * .82, t * .17, 0)], [.02, .013], m) for s in (-1, 1) for t in (-1, 1)]; p.sub('consola', (0, -.12, .18), esc=.8)


@cosa('tapete', 'alfombra', grupo=H)
def _(p, color='#efe6d6', color2='#d98a4a', ancho=2.4, largo=1.7):
    def f(n): s = n('SeparateXYZ', n.coord('Object')); a = n.math('ABSOLUTE', s.outputs[0]); b = n.math('ABSOLUTE', s.outputs[1]); z = n.math('FRACT', n.math('ADD', n.math('MULTIPLY', b, 3), n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('MULTIPLY', a, 3)), .5)))); k = n.math('LESS_THAN', z, .22); o = n.math('MAXIMUM', n.math('GREATER_THAN', a, ancho / 2 - .1), n.math('GREATER_THAN', b, largo / 2 - .1)); return pbr(n, n.mezcla(n.math('MAXIMUM', k, o), rgb(color), rgb(color2)), .95, n.bump(n.ruido(n.coord('Object'), 160, 3), .9, .02), Sheen__Weight=.4)
    p.c((ancho, largo, .025), material(f'tap{color}{color2}{ancho}', f), (0, 0, .013), r=.01)


@cosa('cortina', grupo=H)
def _(p, color='#f4efe4', ancho=1.0, alto=2.4): N_ = 80; vs = [(-ancho / 2 + ancho * i / N_, .045 * math.sin(i / N_ * 10 * math.tau) * (1 + .3 * math.sin(i)), z) for z in (0, alto) for i in range(N_ + 1)]; p.pl(vs, [(i, i + 1, N_ + 2 + i, N_ + 1 + i) for i in range(N_)], tel(color, 'liso'), .004, True); p.tubo([(-ancho / 2 - .1, 0, alto + .02), (ancho / 2 + .1, 0, alto + .02)], .014, metal('#c9a25a', .25)); [p.e(.03, metal('#c9a25a', .25), (s * (ancho / 2 + .1), 0, alto + .02), seg=16) for s in (-1, 1)]


@cosa('lampara_pie', grupo=H)
def _(p, color='#fff1d6', e=28): o = metal('#c9a25a', .22); p.y(.15, .14, .025, o, (0, 0, .013), bis=.006); p.tubo([(0, 0, 0), (0, 0, 1.45)], .011, o); p.k([(.2, 1.3), (.205, 1.3), (.14, 1.62), (.135, 1.62)], material(f'pant{color}', lambda n: n('AddShader', pbr(n, color, .9), n('Emission', rgb('#ffcf8a'), .9)))); p.e(.045, luz('#ffe2b0', 12), (0, 0, 1.44)); p.luz((0, 0, 1.46), e)


@cosa('lampara_mesa', grupo=H)
def _(p, color='#1f8f8a', e=12): p.k([(.0, 0), (.08, 0), (.09, .02), (.05, .05), (.1, .13), (.085, .22), (.03, .28), (.012, .3), (.012, .36)], ceram(color)); p.k([(.16, .32), (.163, .32), (.1, .52), (.097, .52)], material('pant2', lambda n: n('AddShader', pbr(n, '#fff6e4', .9), n('Emission', rgb('#ffcf8a'), .9)))); p.luz((0, 0, .42), e)


@cosa('lampara_techo', 'candil', grupo=H)
def _(p, color='#15161a', e=30): p.tubo([(0, 0, 0), (0, 0, -.7)], .004, negro()); p.k([(.02, -.68), (.05, -.7), (.17, -.8), (.24, -.95), (.236, -.95), (.16, -.8), (.03, -.71)], plastico(color, .25)); p.e(.055, luz('#ffe2b0', 14), (0, 0, -.88)); p.luz((0, 0, -.98), e)


@cosa('cuadro', grupo=H)
def _(p, ancho=.9, alto=.65, tema='paisaje'): p.c((ancho, .035, alto), mad('#6a4526'), (0, 0, 0), r=.01); p.c((ancho - .07, .012, alto - .07), blanco(.7), (0, -.016, 0), r=.002); p.c((ancho - .2, .006, alto - .2), pantalla(tema, .55), (0, -.024, 0), r=0)


@cosa('espejo', grupo=H)
def _(p, r=.42): p.t(r, .022, metal('#d9b25a', .2), rot=(1.571, 0, 0), seg=72); p.y(r, r, .012, metal('#f4f7f8', .01), rot=(1.571, 0, 0), seg=72)


@cosa('florero', grupo=H)
def _(p, color='#f1ead8', flores=('#ff5f8a', '#ffd23f', '#ff8a3c')):
    p.k([(0, 0), (.055, 0), (.08, .06), (.085, .12), (.05, .2), (.035, .24), (.045, .26), (.038, .258), (.028, .235)], ceram(color)); q = random.Random(4)
    for i in range(9): a, l = i * 2.4, q.uniform(.03, .13); b = V3((math.cos(a) * l, math.sin(a) * l, q.uniform(.36, .46))); p.tubo([(0, 0, .2), (b.x * .4, b.y * .4, .32), b], .003, plastico('#3c7a2c', .6), 6); p.sub('flor', b, a, .32, color=flores[i % len(flores)], tallo=0)


@cosa('reloj', 'reloj_pared', grupo=H)
def _(p, color='#15161a'): p.t(.17, .016, plastico(color, .2), rot=(1.571, 0, 0), seg=56); p.y(.17, .17, .02, blanco(.6), rot=(1.571, 0, 0), seg=56); [p.c((.007, .006, .028 if i % 3 else .04), negro(), (math.sin(i * .5236) * .14, -.012, math.cos(i * .5236) * .14), (0, i * .5236, 0), 0) for i in range(12)]; p.c((.011, .006, .09), negro(), (.025, -.015, .035), (0, .62, 0), .002); p.c((.008, .006, .13), negro(), (-.03, -.017, .05), (0, -.55, 0), .002); p.y(.01, .01, .012, plastico('#ff3b2e'), (0, -.02, 0), (1.571, 0, 0))


@cosa('chimenea', grupo=H)
def _(p, fuego=True): m = marmol(); ladr = mundos.m_ladrillo('#5a2f24', '#70402f'); [p.c((.24, .4, 1.1), m, (s * .62, 0, .55)) for s in (-1, 1)]; p.c((1.56, .46, .12), m, (0, -.02, 1.18), r=.02); p.c((1.2, .38, .22), m, (0, 0, 1.0)); p.c((1.0, .05, .9), ladr, (0, .18, .45), r=0); [p.y(.05, .05, .6, mundos.m_corteza('#3a2618'), (0, -.02 + i * .06, .08 + i * .05), (0, 1.571, .2 * (i - 1))) for i in range(3)]; fuego and fantasia.fuego((0, 0, .1), p.g, e=.7)


# ---------- electrónica ----------
@cosa('television', 'tv', 'tele', grupo=EL)
def _(p, ancho=1.45, tema='paisaje', pared=False):
    a = ancho * .5625; z = 0 if pared else a / 2 + .09; p.c((ancho + .02, .035, a + .02), negro(.2), (0, .01, z), r=.008); p.c((ancho, .004, a), pantalla(tema, 2.2), (0, -.0095, z), r=0); p.c((ancho * .6, .05, a * .5), negro(.5), (0, .04, z - .08), r=.02)
    if not pared: [(p.tubo([(s * ancho * .32, .0, .1), (s * ancho * .36, -.12, .008)], .009, acero()), p.tubo([(s * ancho * .32, .0, .1), (s * ancho * .36, .12, .008)], .009, acero())) for s in (-1, 1)]


@cosa('laptop', grupo=EL)
def _(p, tema='paisaje'): a = metal('#b9bdc4', .32); p.c((.33, .23, .014), a, (0, 0, .008), r=.006); [p.c((.017, .015, .004), negro(.45), (-.135 + c * .0207, .07 - r * .019, .016), r=.002) for r in range(5) for c in range(14)]; p.c((.1, .06, .001), metal('#a4a8b0', .25), (0, -.07, .0155), r=0); g = vacio('tapa', p.g, (0, .112, .014), (-.3, 0, 0)); caja((.33, .008, .225), a, (0, 0, .113), r=.004, padre=g); caja((.31, .003, .2), pantalla(tema, 2), (0, -.0045, .116), r=0, padre=g)


@cosa('computadora', 'pc', grupo=EL)
def _(p, color='#0f1014', luces='#a04bff'):
    p.c((.62, .02, .36), negro(.3), (0, .1, .34), r=.008); p.c((.6, .003, .34), pantalla('juego', 2), (0, .0885, .34), r=0); p.tubo([(0, .12, .3), (0, .14, .02)], .018, negro()); p.b((.26, .18, .02), negro(), (0, .12, .01), n=.3); p.c((.44, .14, .022), negro(.4), (-.02, -.14, .014), r=.008); [p.c((.022, .021, .012), luz('#5a35ff', .25) if (r + c) % 5 == 0 else plastico('#24262e', .4), (-.215 + c * .0262, -.088 - r * .026, .03), r=.004) for r in range(5) for c in range(16)]; p.b((.065, .11, .038), negro(.3), (.29, -.14, .018), n=.7)
    p.c((.22, .44, .46), plastico(color, .3), (.52, .05, .23), r=.012); p.c((.005, .38, .4), claro('#8a90a8', .3), (.408, .05, .23), r=0); [(p.t(.055, .007, luz(luces, 6), (.52, -.172, .11 + i * .13), (1.571, 0, 0)), p.y(.05, .05, .01, negro(), (.52, -.17, .11 + i * .13), (1.571, 0, 0))) for i in range(3)]


@cosa('celular', 'telefono', grupo=EL)
def _(p, color='#3a4a6a', tema='paisaje', parado=False): g = vacio('cel', p.g, (0, 0, .078) if parado else (0, 0, .005), (0, 0, 0) if parado else (-1.571, 0, 0)); caja((.074, .008, .156), metal(color, .25), r=.004, padre=g, seg=5); caja((.069, .001, .15), pantalla(tema, 2), (0, -.0044, 0), r=0, padre=g); caja((.028, .003, .03), metal(color, .2), (.016, .005, .05), r=.001, padre=g); [cil(.0055, .0055, .003, negro(.05), (.01 + (i % 2) * .013, .0075, .057 - (i // 2) * .013), (1.571, 0, 0), g, 18) for i in range(3)]


@cosa('tableta', 'tablet', grupo=EL)
def _(p, tema='juego'): p.c((.25, .17, .007), metal('#c9ccd2', .3), (0, 0, .005), r=.003); o = p.c((.235, .003, .155), pantalla(tema, 1.8), (0, 0, .009), (-1.571, 0, 0), 0)


@cosa('consola', 'videojuego', grupo=EL)
def _(p, luces='#3f8cff'): p.b((.34, .26, .075), blanco(.3), (0, 0, .045), n=.18); p.c((.345, .2, .012), negro(.15), (0, -.02, .045), r=.004); p.c((.2, .004, .004), luz(luces, 9), (0, -.128, .058), r=0); p.sub('control', (.3, -.05, 0), .4)


@cosa('control', 'mando', grupo=EL)
def _(p, color='#f4f4f6'):
    b = plastico(color, .3); n = negro(.4); p.b((.13, .075, .04), b, (0, 0, .03), n=.5); [p.b((.045, .1, .042), b, (s * .055, -.035, .024), (.25, 0, s * -.35), .75) for s in (-1, 1)]; [(p.y(.012, .012, .014, n, (s * .025, -.02, .054)), p.e(.012, n, (s * .025, -.02, .062), (1, 1, .4), 16)) for s in (-1, 1)]; [p.y(.006, .006, .006, plastico(c, .2), (.05 + dx, .012 + dy, .05)) for c, dx, dy in (('#ff4f5e', .013, 0), ('#3fbf6a', 0, .013), ('#3f8cff', 0, -.013), ('#ffc21a', -.013, 0))]; [p.c(d, n, (-.05, .012, .05), r=.002) for d in ((.03, .01, .008), (.01, .03, .008))]


@cosa('bocina', 'altavoz', grupo=EL)
def _(p, color='#17181c'): p.c((.3, .28, .62), mad('#2a1c14'), (0, 0, .31), r=.02); [(p.t(r, .012, acero(), (0, -.14, z), (1.571, 0, 0)), p.y(r, r * .35, .03, negro(.6), (0, -.135, z), (-1.571, 0, 0)), p.e(r * .32, negro(.25), (0, -.135, z), (1, .5, 1))) for r, z in ((.1, .2), (.055, .45))]


@cosa('audifonos', grupo=EL)
def _(p, color='#ff3f7a'): b = plastico(color, .25); p.tubo([(math.cos(a) * .085, 0, .1 + math.sin(a) * .1) for a in [i / 16 * math.pi for i in range(17)]], .008, b); [(p.y(.04, .04, .03, b, (s * .088, 0, .085), (0, 1.571, 0), bis=.008), p.t(.03, .013, tel('#17181c', 'cuero'), (s * .07, 0, .085), (0, 1.571, 0))) for s in (-1, 1)]


@cosa('camara', grupo=EL)
def _(p): n = negro(.5); p.c((.14, .065, .095), n, (0, 0, .05), r=.012); p.c((.05, .05, .03), n, (0, 0, .108), r=.01); p.y(.037, .037, .07, n, (0, -.06, .05), (1.571, 0, 0)); p.t(.034, .004, metal('#d9434a', .3), (0, -.085, .05), (1.571, 0, 0)); p.e(.03, vidrio('#3a2a7a', .02), (0, -.09, .05), (1, .35, 1)); p.y(.008, .008, .01, metal('#d0d3d8'), (.045, -.01, .1)); p.c((.05, .02, .08), tel('#17181c', 'cuero'), (-.05, -.03, .048), r=.008)


@cosa('ventilador', grupo=EL)
def _(p, color='#f4f4f2'): b = plastico(color, .3); p.y(.18, .16, .03, b, (0, 0, .015), bis=.008); p.tubo([(0, 0, 0), (0, 0, 1.0)], .016, b); p.y(.06, .06, .14, b, (0, .03, 1.1), (1.571, 0, 0), bis=.02); [p.t(.2 - i * .035, .0025, cromo(), (0, -.07 - i * .006, 1.1), (1.571, 0, 0)) for i in range(5)]; [p.c((.09, .006, .16), claro('#9fd8ff', .35), (math.sin(a) * .1, -.05, 1.1 + math.cos(a) * .1), (0, a, .35), .003) for a in (0, 2.094, 4.189)]; [p.tubo([(math.cos(a) * .2, -.07, 1.1 + math.sin(a) * .2), (0, -.1, 1.1)], .0018, cromo(), 5) for a in [i / 24 * math.tau for i in range(24)]]


# ---------- cocina ----------
@cosa('refrigerador', 'refri', grupo=CO)
def _(p): a = acero(); p.c((.9, .68, 1.8), plastico('#3a3d42', .4), (0, .02, .92), r=.02); [p.c((.442, .05, 1.1), a, (s * .224, -.345, 1.26), r=.015) for s in (-1, 1)]; p.c((.89, .05, .6), a, (0, -.345, .39), r=.015); [p.tubo([(s * .035, -.38, .82), (s * .035, -.41, .85), (s * .035, -.41, 1.65), (s * .035, -.38, 1.68)], .011, cromo()) for s in (-1, 1)]; p.tubo([(-.32, -.38, .63), (-.3, -.41, .63), (.3, -.41, .63), (.32, -.38, .63)], .011, cromo()); p.c((.17, .012, .3), negro(.1), (-.24, -.372, 1.3), r=.01)


@cosa('estufa', 'horno', grupo=CO)
def _(p):
    a = acero(); n = negro(.25); p.c((.76, .62, .9), a, (0, 0, .45), r=.012); p.c((.76, .6, .02), n, (0, 0, .91), r=.006); p.c((.62, .02, .42), n, (0, -.315, .42), r=.012); p.c((.5, .012, .28), claro('#4a3a30', .5), (0, -.327, .42), r=.01); p.tubo([(-.3, -.32, .68), (-.3, -.36, .68), (.3, -.36, .68), (.3, -.32, .68)], .012, cromo())
    for s in (-1, 1):
        for t in (-1, 1): p.y(.05, .05, .015, metal('#8a6a3a', .4), (s * .19, t * .14, .925)); [p.c((.2, .012, .014), n, (s * .19, t * .14, .945), (0, 0, k * .785), .003) for k in range(4)]
    [p.y(.022, .02, .03, cromo(), (-.28 + i * .14, -.325, .81), (1.571, 0, 0)) for i in range(5)]


@cosa('microondas', grupo=CO)
def _(p): p.c((.5, .36, .28), acero(), (0, 0, .145), r=.01); p.c((.36, .015, .24), negro(.12), (-.055, -.182, .145), r=.008); p.c((.09, .012, .24), negro(.35), (.19, -.182, .145), r=.005); p.c((.06, .004, .022), luz('#4fffb0', 3), (.19, -.19, .235), r=0); p.tubo([(.115, -.19, .05), (.115, -.215, .06), (.115, -.215, .23), (.115, -.19, .24)], .007, cromo()); [p.c((.018, .004, .014), blanco(.5), (.168 + (i % 3) * .022, -.19, .19 - (i // 3) * .026), r=.002) for i in range(12)]


@cosa('licuadora', grupo=CO)
def _(p, color='#e8202e'): p.k([(0, 0), (.09, 0), (.095, .02), (.08, .1), (.06, .13), (.055, .15)], plastico(color, .18)); p.k([(.052, .15), (.075, .36), (.072, .36), (.05, .155)], claro()); p.k([(.0, .16), (.05, .16), (.066, .29), (.0, .29)], liquido('#ff7aa8')); p.y(.076, .076, .03, negro(), (0, 0, .375), bis=.006); p.y(.018, .018, .012, cromo(), (0, -.092, .06), (1.571, 0, 0)); p.tubo([(.07, 0, .34), (.12, 0, .33), (.115, 0, .22), (.062, 0, .2)], .009, claro())


@cosa('cafetera', grupo=CO)
def _(p): n = negro(.25); p.c((.2, .26, .035), n, (0, 0, .018), r=.01); p.c((.2, .09, .32), n, (0, .085, .18), r=.015); p.c((.2, .25, .09), acero(), (0, 0, .33), r=.02); p.k([(0, .04), (.065, .04), (.075, .08), (.07, .15), (.05, .19), (.047, .19), (.066, .15), (.0, .045)], claro(), (0, -.04, 0)); p.k([(0, .046), (.064, .046), (.071, .08), (.069, .12), (0, .12)], liquido('#2a1206'), (0, -.04, 0)); p.tubo([(.065, -.06, .17), (.12, -.08, .16), (.115, -.08, .09), (.07, -.06, .08)], .008, n)


@cosa('tostador', grupo=CO)
def _(p, color='#35b0a8'): p.b((.3, .18, .19), plastico(color, .15), (0, 0, .11), n=.4); [(p.c((.22, .03, .01), negro(), (0, y, .2), r=0), p.b((.12, .018, .12), material('pan', lambda n: pbr(n, n.mezcla(n.ruido(n.coord('Object'), 14, 5), rgb('#e8b868'), rgb('#a8621f')), .9)), (0, y, .22), n=.4)) for y in (-.035, .035)]; p.c((.012, .03, .03), cromo(), (.155, 0, .13), r=.004)


@cosa('cocina', 'barra_cocina', grupo=CO)
def _(p, color='#f3f1ec', madera='#b07a44'):
    b = plastico(color, .35); m = marmol(); o = metal('#c9a25a', .22)
    for i in range(4): x = -1.35 + i * .6; p.c((.59, .56, .78), b, (x, .02, .49), r=.006); p.c((.56, .02, .72), b, (x, -.265, .49), r=.008); p.c((.012, .025, .16), o, (x + .22, -.285, .72), r=.004)
    p.c((2.42, .56, .1), negro(.6), (-.45, .06, .05), r=0); p.c((2.46, .62, .04), m, (-.45, 0, .9), r=.008); p.c((2.46, .015, .5), mundos.m_loseta(), (-.45, .3, 1.17), r=0); p.c((.5, .36, .02), acero(), (-1.0, -.02, .915), r=.01); p.c((.44, .3, .02), negro(.5), (-1.0, -.02, .917), r=.02); p.tubo([(-1.0, .2, .92), (-1.0, .2, 1.2), (-1.0, .14, 1.27), (-1.0, .05, 1.25), (-1.0, .03, 1.2)], .012, cromo())
    for i in range(4): x = -1.35 + i * .6; p.c((.59, .34, .62), mad(madera), (x, .14, 1.78), r=.006); p.c((.012, .02, .14), o, (x + .22, -.04, 1.57), r=.004)
    p.sub('estufa', (1.16, -.02, 0)); p.c((.76, .45, .14), acero(), (1.16, .06, 1.62), r=.01); p.c((.26, .26, .55), acero(), (1.16, .14, 1.95), r=.006); p.sub('cafetera', (.35, .02, .92)); p.sub('frutero', (-.25, -.02, .92))


@cosa('olla', grupo=CO)
def _(p, color='#e8402e'): p.k([(0, 0), (.13, 0), (.145, .02), (.145, .15), (.135, .15), (.13, .02), (0, .01)], plastico(color, .15)); p.k([(.148, .15), (.14, .165), (.05, .195), (0, .2)], plastico(color, .15)); p.e(.02, cromo(), (0, 0, .215)); [p.t(.03, .008, plastico(color, .15), (s * .155, 0, .12), esc=(1, 1.3, 1)) for s in (-1, 1)]


@cosa('sarten', grupo=CO)
def _(p): p.k([(0, 0), (.11, 0), (.14, .045), (.136, .045), (.106, .006), (0, .006)], negro(.35)); p.tubo([(.13, 0, .035), (.2, 0, .055), (.33, 0, .06)], [.01, .012, .011], negro(.4)); p.sub('huevo_frito', (0, 0, .008))


@cosa('plato', grupo=CO)
def _(p, color='#fbfaf6'): p.k([(0, .004), (.07, .004), (.08, .0), (.12, .018), (.135, .024), (.133, .027), (.08, .008), (0, .009)], ceram(color)); p.t(.128, .0015, metal('#d9b25a'), (0, 0, .0245), seg=64)


@cosa('taza', 'cafe', grupo=CO)
def _(p, color='#ff6a3a', liq='#3a1a08'): p.k([(0, 0), (.032, 0), (.04, .01), (.042, .09), (.039, .09), (.037, .012), (0, .01)], ceram(color)); p.y(.038, .038, .002, liquido(liq), (0, 0, .078)); p.t(.024, .006, ceram(color), (.05, 0, .047), (1.571, 0, 0), esc=(.9, 1.1, 1))


@cosa('vaso', grupo=CO)
def _(p, liq='#ff9a1f'): p.k([(0, 0), (.03, 0), (.037, .13), (.035, .13), (.028, .008), (0, .008)], claro()); p.k([(0, .009), (.028, .009), (.034, .1), (0, .1)], liquido(liq)); p.tubo([(.0, 0, .02), (.03, 0, .15), (.05, 0, .19)], .003, plastico('#ff3f5a'))


@cosa('cubiertos', grupo=CO)
def _(p): c = cromo(); [p.c((.012, .11, .003), c, (x, -.05, .003), r=.001) for x in (-.05, 0, .05)]; p.e(.022, c, (.05, .03, .004), (.8, 1.35, .22)); p.c((.017, .1, .002), c, (0, .05, .003), r=.001); p.c((.024, .03, .003), c, (-.05, .015, .003), r=.001); [p.c((.003, .045, .003), c, (-.0605 + i * .007, .05, .003), r=.001) for i in range(4)]


@cosa('lavadora', grupo=CO)
def _(p): b = blanco(.2); p.c((.6, .6, .85), b, (0, 0, .425), r=.015); p.t(.17, .025, cromo(), (0, -.305, .42), (1.571, 0, 0)); p.e(.16, claro('#7fa0c0', .4), (0, -.29, .42), (1, .35, 1)); p.y(.15, .15, .01, negro(.3), (0, -.298, .42), (1.571, 0, 0)); p.c((.56, .01, .1), plastico('#dfe3e8', .3), (0, -.302, .77), r=.004); p.y(.03, .028, .03, cromo(), (.1, -.315, .77), (1.571, 0, 0)); p.c((.12, .005, .035), luz('#4fd0ff', 1.5), (-.08, -.308, .77), r=0)


# ---------- baño ----------
@cosa('inodoro', 'excusado', grupo=BA)
def _(p): c = ceram(); p.b((.36, .3, .38), c, (0, .02, .18), n=.4); p.k([(0, .22), (.13, .22), (.2, .36), (.21, .4), (.17, .4), (.12, .26), (0, .25)], c, (0, -.12, 0)); p.t(.17, .028, blanco(.15), (0, -.12, .415), esc=(1, 1.2, .5)); p.b((.4, .035, .42), blanco(.15), (0, .125, .62), (-.12, 0, 0), .4); p.b((.42, .19, .36), c, (0, .25, .62), n=.2); p.b((.44, .21, .04), c, (0, .25, .81), n=.25); p.y(.02, .02, .012, cromo(), (0, .25, .835))


@cosa('lavabo', 'lavamanos', grupo=BA)
def _(p): p.c((.8, .48, .6), mad('#b07a44'), (0, .02, .5), r=.01); [p.c((.38, .02, .5), mad('#b07a44'), (s * .2, -.23, .5), r=.008) for s in (-1, 1)]; p.c((.84, .52, .035), marmol(), (0, 0, .82), r=.008); p.k([(0, .02), (.1, .015), (.19, .12), (.182, .12), (.1, .03), (0, .03)], ceram(), (0, -.03, .835)); p.tubo([(0, .19, .84), (0, .19, 1.08), (0, .15, 1.13), (0, .06, 1.12), (0, .05, 1.08)], .013, cromo()); p.sub('espejo', (0, .27, 1.6))


@cosa('tina', 'banera', grupo=BA)
def _(p, llena=True):
    c = ceram(); A = 56; f = lambda e, z, i: (.82 * e * math.copysign(abs(math.cos(i / A * math.tau)) ** .7, math.cos(i / A * math.tau)), .4 * e * math.copysign(abs(math.sin(i / A * math.tau)) ** .7, math.sin(i / A * math.tau)), z); L = [(.8, .03), (.86, .1), (.96, .4), (1.03, .57), (1.0, .6), (.95, .57), (.86, .35), (.75, .14), (.3, .12)]; p.pl([f(e, z, i) for e, z in L for i in range(A)], [(k * A + i, k * A + (i + 1) % A, (k + 1) * A + (i + 1) % A, (k + 1) * A + i) for k in range(len(L) - 1) for i in range(A)] + [tuple((len(L) - 1) * A + i for i in range(A))], c, suave=True)
    if llena: q = random.Random(2); p.pl([f(.9, .46, i) for i in range(A)], [tuple(range(A))], liquido('#8fe0f0')); [p.e(q.uniform(.03, .1), plastico('#ffffff', .25), (q.uniform(-.55, .55), q.uniform(-.22, .22), .47), seg=16) for _ in range(70)]
    p.sub('pato_hule', (.4, -.1, .52)); p.tubo([(-.9, 0, 0), (-.9, 0, .85), (-.82, 0, .92), (-.7, 0, .88)], .015, cromo())


@cosa('pato_hule', grupo=BA)
def _(p, color='#ffd21f'): b = plastico(color, .25); p.e(.05, b, (0, 0, .03), (1.25, .95, .8)); p.e(.034, b, (.035, 0, .085)); p.b((.03, .03, .012), plastico('#ff7a1a', .3), (.072, 0, .08), n=.7); [p.e(.005, negro(.05), (.06, s * .016, .095), seg=10) for s in (-1, 1)]; p.e(.02, b, (-.058, 0, .055), (1, .7, .6))


# ---------- escuela y oficina ----------
@cosa('pupitre', grupo=ES)
def _(p, color='#d49a5a'): m = mad(color); a = metal('#3a4048', .4); p.c((.62, .44, .03), m, (0, -.12, .73), r=.012); p.c((.56, .36, .11), a, (0, -.1, .65), r=.01); [p.tubo([(s * .27, -.28, .7), (s * .27, -.28, .02), (s * .27, .1, .02), (s * .27, .02, .68)], .014, a) for s in (-1, 1)]; p.sub('silla', (0, .5, 0), 0); p.sub('libro', (-.12, -.1, .746), .2); p.sub('lapiz', (.15, -.12, .75), .7)


@cosa('pizarron', 'pizarra', grupo=ES)
def _(p, texto='HOY: EXAMEN', ancho=2.6): p.c((ancho, .04, 1.2), mad('#a8703c'), r=.012); p.c((ancho - .1, .02, 1.1), material('pizarra', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 2.5, 8, .7), [(.4, 0.), (.75, .35)]), rgb('#1d4a38'), rgb('#7fa294')), .85)), (0, -.015, 0), r=0); p.c((ancho - .1, .09, .025), mad('#a8703c'), (0, -.05, -.59), r=.006); p.letra(texto, plastico('#f7f5ea', .9), (0, -.03, .1), .24, prof=.001); [p.y(.008, .008, .07, plastico(c, .8), (-.3 + i * .12, -.07, -.57), (0, 1.571, .2 * i), 12) for i, c in enumerate(('#ffffff', '#ffe066', '#ff8fa8'))]


@cosa('libro', grupo=ES)
def _(p, color='#1f6fb0', n=2):
    C = [color, '#d9622b', '#2e8b57', '#6b3fa0']
    for i in range(n): g = vacio('lib', p.g, (0, 0, i * .034), (0, 0, i * .35)); caja((.17, .24, .005), tel(C[i % 4], 'cuero'), (0, 0, .003), r=.002, padre=g); caja((.17, .24, .005), tel(C[i % 4], 'cuero'), (0, 0, .031), r=.002, padre=g); caja((.006, .24, .033), tel(C[i % 4], 'cuero'), (-.084, 0, .017), r=.003, padre=g); caja((.16, .23, .023), material('hojas', lambda n: pbr(n, n.mezcla(n.math('GREATER_THAN', n.math('FRACT', n.math('MULTIPLY', n('SeparateXYZ', n.coord('Object')).outputs[2], 600)), .5), rgb('#e9dfc6'), rgb('#fffaf0')), .9)), (.002, 0, .017), r=.001, padre=g)


@cosa('lapiz', grupo=ES)
def _(p, color='#ffb400'): g = vacio('l', p.g, (0, 0, .005), (0, 1.571, 0)); cil(.0045, .0045, .15, plastico(color, .3), padre=g, seg=6); cil(.0045, .0008, .02, mad('#e8c088'), (0, 0, .085), padre=g, seg=16); cil(.0047, .0047, .012, cromo(), (0, 0, -.08), padre=g, seg=16); cil(.0045, .0045, .012, plastico('#ff7a90', .7), (0, 0, -.091), padre=g, seg=16)


@cosa('mochila', grupo=ES)
def _(p, color='#1f7ad9', color2='#ffb400'): T = tel(color); p.b((.34, .2, .46), T, (0, 0, .24), n=.36); p.b((.28, .1, .22), tel(color2), (0, -.11, .15), n=.36); p.tubo([(-.13, -.165, .23), (0, -.172, .25), (.13, -.165, .23)], .004, negro()); p.tubo([(-.15, -.07, .36), (0, -.11, .43), (.15, -.07, .36)], .004, negro()); p.tubo([(-.04, .04, .45), (-.03, .04, .51), (.03, .04, .51), (.04, .04, .45)], .011, T); [p.tubo([(s * .09, .08, .43), (s * .11, .15, .35), (s * .11, .16, .2), (s * .1, .1, .07)], .02, T) for s in (-1, 1)]


@cosa('globo_terraqueo', grupo=ES)
def _(p): p.y(.1, .09, .02, mad('#6a4526'), (0, 0, .01), bis=.005); p.tubo([(0, 0, .02), (0, 0, .08)], .01, metal('#c9a25a')); p.e(.14, material('mundo', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 9, 7, .55), [(.5, 0.), (.52, 1.)]), rgb('#1f7fd0'), n.mezcla(n.ruido(n.coord('Object'), 22, 5), rgb('#4fa03a'), rgb('#d9b56a'))), .25, Coat__Weight=.6)), (0, 0, .25), seg=48); p.t(.155, .006, metal('#c9a25a'), (0, 0, .25), (1.571, .4, 0), seg=56)


@cosa('caja_carton', 'caja', grupo=ES)
def _(p): m = material('carton', lambda n: pbr(n, n.mezcla(n.ruido(n('Mapping', Vector=n.coord('Object'), Scale=(1, 1, 30)).outputs[0], 5, 4), rgb('#c89a62'), rgb('#ddb27c')), .92)); p.c((.5, .4, .36), m, (0, 0, .18), r=.004); p.c((.06, .404, .003), plastico('#e0c078', .25), (0, 0, .361), r=0); p.c((.06, .003, .1), plastico('#e0c078', .25), (0, -.2015, .31), r=0)
