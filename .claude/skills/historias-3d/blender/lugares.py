"""Catálogo de lugares. crear(nombre, hora, **op) arma el mundo y devuelve dict(suelo=z, foco=(x,y), interior=bool).
Los actores van alrededor de (0,0) mirando a -Y; la cámara está en -Y. Para un lugar nuevo: escribe una función y agrégala a LUGARES."""
import os
from nucleo import *
from actores import letra, estrella
import mundos, escena
from mundos import m_muro, m_madera, m_loseta, m_ladrillo, m_vidrio_edificio, arbol, copiar


def m_liso(c, rug=.7):
    return material(f'liso{c}{rug}', lambda n: pbr(n, c, rug, n.bump(n.ruido(n.coord('Object'), 60, 4), .08, .004)))


# ---------- piezas de interior ----------
def cuarto(w=9, d=8, h=3.4, muro='#e9dcc4', zoc='#ffffff', piso='madera', color_piso='#a8703c', ventana='izq', hora='dia', techo='#f6f3ec', friso=None):
    """Cuarto abierto hacia la cámara: fondo en y=+d/2. Ventanas grandes con luz real y un exterior desenfocado."""
    escena.BRUMA['dist'] = 0; escena.cielo(hora); D = d / 2 + .5; m = m_liso(muro, .8); z = m_liso(zoc, .4)
    if piso == 'madera':
        def f(n):
            v = n.coord('Object'); b = n('TexBrick', Vector=v, Color1=(.75, .75, .75, 1), Color2=(1.15, 1.15, 1.15, 1), Mortar=(.15, .12, .1, 1), Scale=1., Mortar__Size=.004, Brick__Width=1.7, Row__Height=.15); ce = n.ruido(n('Mapping', Vector=v, Scale=(1.1, 14, 1)).outputs[0], 2, 7, .6, dist=.8)
            k = n.rampa(ce, [(.3, .62), (.7, 1.15)]); col = n.mezcla(1, n.mezcla(1, rgb(color_piso), b.outputs[0], 'MULTIPLY'), n('CombineColor', k, k, k), 'MULTIPLY'); return pbr(n, col, .32, n.bump(n.math('MULTIPLY', b.outputs[1], -1), .3, .004), Coat__Weight=.35, Coat__Roughness=.18)
        mp = material('duela' + color_piso, f)
    else:
        def f(n):
            v = n.coord('Object'); c = n('TexChecker', Vector=v, Color1=rgb(color_piso), Color2=rgb('#f1eee6'), Scale=1.6) if piso == 'damero' else None; b = n('TexBrick', Vector=v, Color1=(1, 1, 1, 1), Color2=(.93, .93, .93, 1), Mortar=(.45, .43, .4, 1), Scale=1., Mortar__Size=.006, Brick__Width=.625, Row__Height=.625, offset_=0.)
            return pbr(n, n.mezcla(1, c or rgb(color_piso), b.outputs[0], 'MULTIPLY'), .18, n.bump(n.math('MULTIPLY', b.outputs[1], -1), .25, .004), Coat__Weight=.5, Coat__Roughness=.08)
        mp = material(f'piso{piso}{color_piso}', f)
    poli([(-w / 2, -D - 6, 0), (w / 2, -D - 6, 0), (w / 2, D, 0), (-w / 2, D, 0)], [(0, 1, 2, 3)], mp, nombre='piso')
    def pared(largo, pos, rot, con):
        g = vacio('pared', pos=pos, rot=(0, 0, rot))
        if not con: caja((largo, .2, h), m, (0, .1, h / 2), r=0, padre=g)
        else:
            n = max(1, int(largo / 3)); vw, vh, zz = 1.75, 1.9, .95; P = largo / n
            caja((largo, .2, zz), m, (0, .1, zz / 2), r=0, padre=g); caja((largo, .2, h - zz - vh), m, (0, .1, zz + vh + (h - zz - vh) / 2), r=0, padre=g)
            for i in range(n + 1):
                a = -largo / 2 + i * P; x0 = a - (P - vw) / 2 if i else a; x1 = a + (P - vw) / 2 if i < n else a; caja((x1 - x0, .2, vh), m, ((x0 + x1) / 2, .1, zz + vh / 2), r=0, padre=g)
            for i in range(n):
                X = -largo / 2 + (i + .5) * P
                for dx in (-vw / 2, 0, vw / 2): caja((.09, .16, vh + .1), z, (X + dx, .06, zz + vh / 2), r=.015, padre=g)
                for dz in (0, vh * .62, vh): caja((vw + .1, .16, .09), z, (X, .06, zz + dz), r=.015, padre=g)
                caja((vw + .4, .34, .07), z, (X, -.06, zz - .06), r=.02, padre=g)
        caja((largo, .06, .2), z, (0, -.02, .1), r=.015, padre=g); caja((largo, .1, .12), z, (0, -.02, h - .06), r=.02, padre=g)
        if friso: caja((largo, .05, 1.1), friso, (0, -.01, .72), r=.01, padre=g); caja((largo, .09, .07), z, (0, -.03, 1.29), r=.02, padre=g)
        return g
    pared(w, (0, D, 0), 0, ventana == 'fondo'); pared(2 * D + 6, (-w / 2, -3, 0), math.pi / 2, ventana in ('izq', 'lados')); pared(2 * D + 6, (w / 2, -3, 0), -math.pi / 2, ventana == 'lados')
    caja((w, 2 * D, .15), m_liso(techo), (0, 0, h + .08), r=0)
    # exterior verde y luz
    ar = arbol((-w / 2 - 6, 1, -1), 7, 4, tam=.5) if ventana in ('izq', 'lados') else arbol((2, D + 7, -1), 7, 4, tam=.5) if ventana == 'fondo' else None
    poli([(-90, -90, -1), (90, -90, -1), (90, 90, -1), (-90, 90, -1)], [(0, 1, 2, 3)], m_muro('#5f8f35'))
    e, c = {'dia': (150, '#fff4e4'), 'atardecer': (110, '#ffc890'), 'noche': (75, '#ffdba8')}[hora]
    for y in (-2.4, 1.6):
        for x in (-w / 4, w / 4): escena.foco((x, y, h - .12), (x, y, 0), e * .55, c, 1.3); caja((1.3, .34, .05), luz(c, 3 if hora != 'noche' else 6), (x, y, h - .02), r=.02)
    escena.foco((-2.5, -5.5, 2.8), (0, 0, 1.2), e * .7, c, 2)
    return dict(suelo=0, interior=True, D=D, W=w, H=h)


def mesa(pos, dim=(1.4, .7, .75), c='#b07a44', giro=0, frente=False):
    g = vacio('mesa', pos=pos, rot=(0, 0, giro)); w, d, h = dim; m = m_madera(c); L = [caja((w, d, .06), m, (0, 0, h), r=.02, padre=g)]
    for x in (-1, 1):
        for y in (-1, 1): L.append(caja((.07, .07, h), m, (x * (w / 2 - .07), y * (d / 2 - .07), h / 2), r=.015, padre=g))
    if frente:
        for o in L: o['frente'] = 1
    return g


def silla(pos, giro=0, c='#2f6fb0'):
    g = vacio('silla', pos=pos, rot=(0, 0, giro)); p = plastico(c, .4); m = metal('#9aa2aa', .3); caja((.46, .44, .05), p, (0, 0, .46), r=.02, padre=g); caja((.44, .05, .36), p, (0, .21, .82), (-.12, 0, 0), .02, g)
    for x in (-.2, .2):
        for y in (-.18, .2): cil(.016, .016, .46 if y < 0 else .95, m, (x, y, .23 if y < 0 else .47), padre=g, seg=10)
    return g


def librero(pos, w=1.8, h=2.2, giro=0, sem=1, c='#7a4c28'):
    r = random.Random(sem); g = vacio('librero', pos=pos, rot=(0, 0, giro)); m = m_madera(c); caja((w, .04, h), m, (0, .17, h / 2), r=.005, padre=g); n = int(h / .42)
    for s in (-1, 1): caja((.05, .36, h), m, (s * w / 2, 0, h / 2), r=.01, padre=g)
    for i in range(n + 1):
        z = i * (h - .05) / n + .025; caja((w, .36, .04), m, (0, 0, z), r=.008, padre=g); x = -w / 2 + .06
        while i < n and x < w / 2 - .1:
            a = r.uniform(.03, .065); q = r.uniform(.22, .33)
            if r.random() < .9: caja((a, .22, q), plastico(r.choice(['#a8322c', '#2f5a8c', '#d8a030', '#3f7a4c', '#e8dcc0', '#5a3a7a', '#c8622c']), .6), (x + a / 2, -.02, z + .02 + q / 2), r=.006, padre=g, seg=1)
            x += a + .004 if r.random() < .93 else .15
    return g


def cuadro(pos, w=.9, h=.65, giro=0, c=('#4f8fc0', '#e8b060'), marco='#6a4526'):
    g = vacio('cuadro', pos=pos, rot=(0, 0, giro)); caja((w + .1, .05, h + .1), m_madera(marco), r=.015, padre=g); q = material(f'pint{c}', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object', 2.2), 1.6, 6, dist=1.5), [(.4, 0.), (.6, 1.)]), rgb(c[0]), rgb(c[1])), .5)); caja((w, .06, h), q, (0, -.01, 0), r=0, padre=g); return g


def planta(pos, h=1.3, sem=3):
    g = vacio('planta', pos=pos); cil(.2, .27, .42, m_muro('#c4683c'), (0, 0, .21), padre=g, bis=.03); r = random.Random(sem); hs = mundos.mata(24, h, .05, mundos.m_hoja('#1f5a1c', '#5a9a34'), sem, .5); hs.parent = g; hs.location = (0, 0, .35); return g


def lampara_pie(pos):
    g = vacio('lamp', pos=pos); m = metal('#c8a050', .3); cil(.16, .16, .03, m, (0, 0, .02), padre=g); cil(.014, .014, 1.5, m, (0, 0, .76), padre=g, seg=10); cil(.24, .15, .3, luz('#ffd9a0', 2.4), (0, 0, 1.58), padre=g, seg=32); return g


def reloj(pos): toro(.2, .025, plastico('#20242a'), pos, (1.571, 0, 0)); cil(.2, .2, .03, plastico('#fbfaf5', .5), pos, (1.571, 0, 0)); caja((.015, .02, .13), plastico('#111111'), Vector(pos) + Vector((0, -.03, .05)), r=0); caja((.1, .02, .015), plastico('#111111'), Vector(pos) + Vector((.04, -.03, 0)), r=0)


# ---------- interiores ----------
def salon(hora='dia', **k):
    R = cuarto(9.5, 7.5, 3.4, '#f0dfae', piso='madera', ventana='izq', hora=hora, friso=m_madera('#b98a55')); D = R['D']; y = D - .06
    caja((4.4, .06, 1.5), material('pizarron', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 1.3, 7, .7), [(.4, 0.), (.75, .5)]), rgb('#1c4a36'), rgb('#6f9a86')), .85)), (0, y, 1.95), r=.005); m = m_madera('#8a5630')
    for s in (-1, 1): caja((4.6, .1, .09), m, (0, y - .01, 1.95 + s * .78), r=.015); caja((.09, .1, 1.6), m, (s * 2.25, y - .01, 1.95), r=.015)
    letra(k.get('texto', '7 x 8 = 56'), material('gis', lambda n: pbr(n, '#f4f6f0', 1.)), None, (0, y - .045, 2.05), .5, prof=.001, fuente=os.path.expanduser('~/.cache/historias3d/fuentes/sub.ttf')); mesa((3.1, D - 1.4, 0), (1.5, .7, .78), '#9a6434'); reloj((3.4, y - .02, 2.75)); librero((-3.7, D - .28, 0), 1.5, 1.9)
    for x in (-3.2, -1.95, 1.95, 3.2):
        for q in (.9, -1.0): mesa((x, q, 0), (.8, .5, .72), '#d2a468'); silla((x, q + .5, 0), 0)
    for i, c in enumerate((('#e85a4a', '#ffd86a'), ('#4a9ae8', '#fff2c0'), ('#5ab85a', '#ffe08a'))): cuadro((R['W'] / 2 - .06, .5 - i * 1.3, 1.95), .7, .9, -1.571, c)
    return R


def sala(hora='dia', **k):
    R = cuarto(9, 7, 3.1, '#e8d2b4', piso='madera', color_piso='#8f5a30', ventana='izq', hora=hora); D = R['D']; g = vacio('sofa', pos=(0, D - .8, 0)); t = tela(k.get('sofa', '#2f7f86')); caja((2.7, .95, .42), t, (0, 0, .3), r=.1, padre=g); caja((2.7, .3, .85), t, (0, .36, .62), (-.12, 0, 0), .12, g)
    for s in (-1, 1): caja((.3, .98, .66), t, (s * 1.36, 0, .42), r=.12, padre=g); caja((1.14, .72, .2), t, (s * .59, -.06, .56), r=.08, padre=g); caja((.46, .16, .46), tela('#f2b03a' if s > 0 else '#e8684a'), (s * .95, .1, .86), (-.3, s * .2, 0), .07, g)
    caja((4.4, 2.7, .02), tela('#c8503c', 'punto'), (0, .3, .012), r=.005); caja((4.0, 2.3, .022), tela('#f0dcb4', 'punto'), (0, .3, .014), r=.005); librero((-3.2, D - .28, 0), 1.7, 2.3); lampara_pie((2.1, D - .6, 0)); planta((3.6, D - .7, 0), 1.5)
    cuadro((0, D - .06, 2.05), 1.5, .85); cuadro((3.0, D - .06, 2.0), .6, .75, 0, ('#d86a5a', '#f2e2b8')); return R


def recamara(hora='dia', **k):
    R = cuarto(7.5, 6.5, 3, '#9fc3d6', piso='madera', color_piso='#b98450', ventana='izq', hora=hora); D = R['D']; g = vacio('cama', pos=(1.9, D - 1.25, 0)); m = m_madera('#8a5630'); caja((1.6, .1, 1.15), m, (0, 1.1, .58), r=.03, padre=g); caja((1.6, 2.2, .3), m, (0, 0, .28), r=.03, padre=g); caja((1.5, 2.1, .26), tela('#ffffff'), (0, 0, .52), r=.1, padre=g); caja((1.6, 1.5, .24), tela('#e0572c'), (0, -.34, .6), r=.11, padre=g); caja((.95, .5, .2), tela('#fff8e8'), (0, .75, .74), (.2, 0, 0), .09, g)
    mesa((-1.9, D - .5, 0), (1.5, .6, .74)); silla((-1.9, D - 1.1, 0), math.pi); caja((.62, .04, .4), plastico('#15171c', .2), (-1.9, D - .4, 1.08), r=.02); caja((.56, .045, .34), luz('#6ab8ff', 1.6), (-1.9, D - .405, 1.08), r=.005); lampara_pie((.65, D - .4, 0)); cuadro((-.4, D - .06, 1.95), .7, .95, 0, ('#3a2f7a', '#ff9a3a')); cuadro((-2.6, D - .06, 1.95), .55, .75, 0, ('#e85a4a', '#ffd86a')); caja((3, 2, .02), tela('#3f6fb0', 'punto'), (-.4, 0, .012), r=.005); return R


def tribunal(hora='dia', **k):
    R = cuarto(11, 9, 4.6, '#e6d8bc', piso='loseta', color_piso='#d9cdb8', ventana='lados', hora=hora, friso=m_madera('#6e3f1f')); D = R['D']; m = m_madera('#6e3d1c'); m2 = m_madera('#8a5228'); caja((6.4, 2.2, .35), m, (0, D - 1.2, .17), r=.03); caja((3.8, .8, 1.5), m2, (0, D - 1.3, 1.05), r=.04); caja((4.1, 1.0, .12), m, (0, D - 1.3, 1.84), r=.03)
    for i in range(4): caja((.8, .06, .95), m, (-1.38 + i * .92, D - 1.72, 1.08), r=.03)
    caja((1.4, .16, 1.9), tela('#7a1a20', 'cuero'), (0, D - .5, 1.9), r=.08); estrella(vacio('e', pos=(0, D - .1, 3.5)), (0, 0, 0), .45, metal('#e8b83a'), .2)
    for s in (-1, 1):
        cil(.24, .28, 4.4, m_muro('#efe6d2', .4), (s * 4.0, D - .5, 2.2), seg=32); caja((.75, .75, .25), m_muro('#efe6d2', .4), (s * 4.0, D - .5, .12)); caja((.75, .75, .25), m_muro('#efe6d2', .4), (s * 4.0, D - .5, 4.4)); caja((.9, .05, 2.5), tela('#8c1c24' if s < 0 else '#1f4a8c'), (s * 2.7, D - .12, 2.7), r=.02); mesa((s * 2.9, .7, 0), (1.9, .8, .8), '#7a4622'); silla((s * 2.9, 1.4, 0), 0, '#5a1a1c')
        for q in range(3): caja((3.2, .5, .08), m2, (s * 2.9, -3.2 - q * 1.1, .46), r=.02)
    caja((.34, .14, .14), m, (.9, D - 1.45, 1.98), (0, 0, .4), .03); cil(.025, .025, .4, m, (1.0, D - 1.6, 1.98), (1.3, 0, .4)); return R


def comisaria(hora='dia', **k):
    R = cuarto(9.5, 7.5, 3.3, '#b9c8d4', piso='loseta', color_piso='#8d99a3', ventana='izq', hora=hora, friso=plastico('#2a4a7c', .6)); D = R['D']; g = vacio('celda', pos=(2.7, D - 1.1, 0)); m = metal('#6d757d', .35)
    for i in range(17): cil(.028, .028, 3.1, m, (-1.6 + i * .2, -.9, 1.6), padre=g, seg=12)
    for z in (.1, 1.5, 3.0): caja((3.4, .07, .07), m, (0, -.9, z), r=.01, padre=g)
    caja((2, .5, .08), m_madera('#8a6a44'), (0, .9, .5), r=.02, padre=g); caja((.08, 2.2, 3.2), m_muro('#8fa0ae'), (-1.72, .1, 1.6), r=0, padre=g); mesa((-1.8, 1.7, 0), (1.9, .8, .78), '#8a6238'); silla((-1.8, 2.5, 0), 0, '#22262e'); caja((.6, .05, .4), plastico('#15171c', .2), (-1.9, 1.8, 1.08), r=.02); letra('POLICÍA', plastico('#f2c230', .3), None, (-1.9, D - .08, 2.55), .42); estrella(vacio('e', pos=(-3.6, D - .1, 2.5)), (0, 0, 0), .32, metal('#f0b82a')); caja((1.5, .05, 1.0), m_madera('#b98a55'), (-1.9, D - .05, 1.65), r=.01); r = random.Random(4)
    for i in range(9): caja((.26, .02, .2), plastico(r.choice(['#ffffff', '#fff3b0', '#ffd0c0']), .8), (-2.45 + (i % 5) * .28, D - .09, 1.9 - (i // 5) * .4 + r.uniform(-.06, .06)), (0, r.uniform(-.15, .15), 0), 0)
    caja((.55, .5, 1.4), metal('#7d8a94', .45), (-4.1, D - .5, .7), r=.02); return R


def hospital(hora='dia', **k):
    R = cuarto(8.5, 7, 3.1, '#dcece8', piso='loseta', color_piso='#cfe0dc', ventana='izq', hora=hora, friso=plastico('#8cc8c0', .5)); D = R['D']; m = metal('#d0d6da', .25); g = vacio('cama', pos=(1.7, D - 1.35, 0)); caja((1.05, 2.1, .18), tela('#ffffff'), (0, 0, .72), r=.08, padre=g); caja((1.1, 1.3, .16), tela('#6fb6d8'), (0, -.4, .78), r=.07, padre=g); caja((.7, .42, .16), tela('#ffffff'), (0, .75, .88), (.3, 0, 0), .07, g); caja((1.05, 2.1, .06), m, (0, 0, .56), padre=g)
    for x in (-.5, .5):
        for y in (-1, 1): cil(.025, .025, .6, m, (x, y, .3), padre=g, seg=10); esfera(.06, plastico('#22262c'), (x, y, .06), padre=g, seg=12)
        caja((.04, 1.1, .3), m, (x * 1.1, 0, .98), r=.015, padre=g)
    caja((1.05, .05, .55), plastico('#eaf0f2'), (0, 1.08, .95), r=.03, padre=g); cil(.015, .015, 1.9, m, (.75, D - .7, .95), seg=10); caja((.18, .06, .3), plastico('#cfeaf8', .1), (.75, D - .75, 1.75), r=.03); caja((.55, .2, .42), plastico('#e6ebee'), (2.75, D - .3, 1.6), r=.03); caja((.46, .21, .32), luz('#0c3a24', .6), (2.75, D - .31, 1.61), r=.01); tubos([[(Vector((2.55 + i * .04, D - .43, 1.6 + (.1 if i == 4 else -.07 if i == 5 else 0))), .006) for i in range(11)]], luz('#40ff90', 7)); mesa((-2.2, D - .6, 0), (1.5, .6, .85), '#e8e4dc'); caja((.7, .05, .7), plastico('#ffffff'), (-2.2, D - .06, 2), r=.03); caja((.16, .07, .5), plastico('#1fa06a'), (-2.2, D - .07, 2), r=.01); caja((.5, .07, .16), plastico('#1fa06a'), (-2.2, D - .07, 2), r=.01); planta((-3.6, D - .6, 0), 1.2); return R


# ---------- exteriores ----------
def ciudad(hora='dia', **k): mundos.ciudad(hora, **k); return dict(suelo=0, centro=(0, -3.2))
def campo(hora='dia', **k): mundos.campo(hora, **k); return dict(suelo=.03)
def bosque(hora='dia', **k):
    alt = mundos.campo(hora, granja=False, bruma=.5, sem=4); r = random.Random(8); E = [arbol((-6, 7, alt(-6, 7)), 13, 21, ('#1c4a12', '#4f8a24'), 1.3, .5), arbol((6.5, 9, alt(6.5, 9)), 12, 22, ('#245a14', '#6a9a2a'), 1.3, .52)]
    for i in range(46): a = r.uniform(-1.2, 1.2); R = r.uniform(11, 42); x, y = math.sin(a) * R, math.cos(a) * R; abs(x - 2.2 * math.sin(y * .045)) > 4.2 and copiar(r.choice(E), (x, y, alt(x, y) - .1), r.uniform(0, 6), r.uniform(.8, 1.2))
    return dict(suelo=.03)


def playa(hora='dia', **k):
    escena.preparar_bruma(hora, 3); escena.cielo(hora, 2); r = random.Random(5); from mathutils import noise as nz; alt = lambda x, y: .1 * nz.noise((x * .3, y * .3, 0)) * min(1, abs(y) + .2) - max(0, y - 5) * .11 + max(0, abs(x) - 9) * .05; A = 160; vs = [((i / A - .5) * 120, -20 + j / A * 60, 0) for j in range(A + 1) for i in range(A + 1)]; vs = [(x, y, alt(x, y)) for x, y, _ in vs]
    def ar(n): g = n('NewGeometry').outputs['Position']; s = n('SeparateXYZ', g).outputs[2]; seca = n.mezcla(n.ruido(g, 1.5, 8, .7), rgb('#d8b57a'), rgb('#f3dcab')); hum = n.rampa(n.math('ADD', s, .5), [(.08, 1.), (.32, 0.)]); return pbr(n, n.mezcla(hum, seca, rgb('#8f6c42')), n.math('SUBTRACT', .95, n.math('MULTIPLY', hum, .6)), n.bump(n.math('ADD', n.ruido(g, 7, 6), n.ruido(g, 60, 3)), .5, .03))
    poli(vs, [(j * (A + 1) + i, j * (A + 1) + i + 1, (j + 1) * (A + 1) + i + 1, (j + 1) * (A + 1) + i) for j in range(A) for i in range(A)], material('arena', ar), suave=True)
    def mar(n):
        g = n('NewGeometry').outputs['Position']; y = n('SeparateXYZ', g).outputs[1]; t = n.math('DIVIDE', n.math('SUBTRACT', y, 8), 60); o = n('TexWave', Vector=g, Scale=.12, Distortion=4, Detail=4, bands_direction_='Y').outputs[1]; b = n.ruido(n('Mapping', Vector=g, Scale=(.5, 1.2, 1)).outputs[0], 1.4, 8, .6)
        esp = n.math('MULTIPLY', n.rampa(n.math('ADD', n.math('SUBTRACT', 1, n.math('DIVIDE', n.math('SUBTRACT', y, 8.4), 5)), n.math('MULTIPLY', n.math('SUBTRACT', n.ruido(g, 1.2, 8, .7), .5), 1.5)), [(.55, 0.), (.8, 1.)]), n.rampa(o, [(.3, .4), (.7, 1.)])); return pbr(n, n.mezcla(esp, n.rampa(t, [(0, '#2fc4bc'), (.2, '#0f8fb0'), (1, '#063a78')]), rgb('#ffffff')), n.math('ADD', .06, n.math('MULTIPLY', esp, .6)), n.bump(n.math('ADD', b, o), .35, .2))
    poli([(-900, 7, -.42), (900, 7, -.42), (900, 2500, -.42), (-900, 2500, -.42)], [(0, 1, 2, 3)], material('mar', mar)); tr = mundos.m_corteza('#8a6a48'); ho = mundos.m_hoja('#2c7a22', '#8cc03a')
    def palma(x, y, h, inc, s):
        q = random.Random(s); g = vacio('palma', pos=(x, y, alt(x, y) - .1)); P = [Vector((inc * (i / 9) ** 1.7, 0, h * i / 9)) for i in range(10)]; tubos([[(p, .17 - .008 * i) for i, p in enumerate(P)]], tr, padre=g, seg=14); vs, fs = [], []; T = P[-1]
        for f in range(17):
            a = f * 2.4; L = q.uniform(2.3, 3.1); up = q.uniform(.1, .9)
            for i in range(34):
                t = (i + 1) / 34; d = Vector((math.cos(a), math.sin(a), 0)); c = T + d * L * t + Vector((0, 0, L * (up * t - 1.05 * t * t))); n = Vector((-d.y, d.x, 0)); l = .62 * math.sin(.35 + t * 2.6)
                for w in (-1, 1): b = len(vs); e = c + n * w * l + d * .22 + Vector((0, 0, -.3 * l)); vs += [tuple(c - d * .035), tuple(c + d * .035), tuple(c.lerp(e, .55) + Vector((0, 0, .05)) + d * .03), tuple(e)]; fs.append((b, b + 1, b + 2, b + 3))
        poli(vs, fs, ho, g); [esfera(.13, m_muro('#5a3a1c'), T + Vector((math.cos(i * 2) * .2, math.sin(i * 2) * .2, -.2)), padre=g, seg=14) for i in range(4)]
    for i, (x, y, h, n) in enumerate(((-5.2, 3, 6.4, 1.6), (-8.5, 1, 7.2, 1.1), (6.6, 4, 6, -1.7), (10, 0, 7, -.9))): palma(x, y, h, n, i)
    g = vacio('sombrilla', pos=(3.6, 2.4, 0), rot=(0, .14, 0)); cil(.025, .025, 2.3, metal('#e8e8e8'), (0, 0, 1.15), padre=g, seg=12)
    for i in range(12): a, b = i * .5236, (i + 1) * .5236; poli([(0, 0, 2.45), (math.cos(a) * 1.35, math.sin(a) * 1.35, 1.95), (math.cos(b) * 1.35, math.sin(b) * 1.35, 1.95)], [(0, 1, 2)], tela('#e8382c' if i % 2 else '#fff6e6'), g)
    caja((.95, 2, .03), tela('#2a9ad0', 'punto'), (3.5, 1.2, .05), (0, 0, .2), .01); return dict(suelo=.03)


import fantasia
LUGARES = dict(castillo=fantasia.castillo, cueva=fantasia.cueva, ciudad=ciudad, campo=campo, bosque=bosque, playa=playa, salon=salon, sala=sala, recamara=recamara, tribunal=tribunal, comisaria=comisaria, hospital=hospital)


def crear(nombre, hora='dia', **k):
    if nombre not in LUGARES: raise ValueError(f'lugar "{nombre}" no existe; hay: ' + ', '.join(LUGARES) + '. Constrúyelo en lugares.py (ver references/lugares.md).')
    return LUGARES[nombre](hora, **k)
