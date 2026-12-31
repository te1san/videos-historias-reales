"""Animales, plantas, comida, transporte, edificios y objetos varios."""
from cosas import *
A_, PL, FO, TR, ED, VA = 'animales', 'plantas', 'comida', 'transporte', 'edificios', 'varios'


# ---------- animales ----------
def cuadrupedo(p, c, c2=None, L=1.4, alto=.95, gr=.3, cuello=.45, sube=.8, cab=(.26, .13, .15), hocico=(.2, .085, .09), patas=.06, pel=.0, manchas=None, oreja=(.12, .05), cola=.5, tcola=.02, punta=None, iris='#4a2a10', casco='#2a211b', rizo=0, seed=1, nariz=None, vox=None):
    """Cuerpo de cuatro patas mirando hacia -Y. alto = lomo. Devuelve posición de la cabeza."""
    zc = alto - gr; f, b = -L / 2, L / 2; H = V3((0, f - cuello * math.cos(sube) - gr * .15, alto - gr * .4 + cuello * math.sin(sube))); g = patas
    q = [('o', (0, f + gr * .75, zc), (gr * .86, gr * 1.02, gr * 1.02)), ('o', (0, 0, zc - gr * .04), (gr * .95, L * .42, gr * .95)), ('o', (0, b - gr * .8, zc + gr * .06), (gr * .9, gr * 1.02, gr)),
         ('h', [((0, f + gr * .5, zc + gr * .25), gr * .72), (V3((0, f, zc + gr * .5)).lerp(H, .45), gr * .5), (H, cab[1] * .92)]), ('o', H, (cab[1], cab[0] * .72, cab[2]), (.25, 0, 0)), ('h', [(H, cab[1] * .85), (H + V3((0, -cab[0] * .75, -cab[2] * .45)), hocico[1] * 1.05), (H + V3((0, -cab[0] * .75 - hocico[0], -cab[2] * .45 - hocico[0] * .32)), hocico[2] * .9)])]
    for s in (-1, 1):
        x = s * gr * .58; q += [('h', [((x, f + gr * .55, zc - gr * .1), gr * .46), ((x, f + gr * .5, zc * .62), g * 1.5), ((x, f + gr * .5, zc * .36), g * 1.02), ((x, f + gr * .47, .09), g * .85), ((x, f + gr * .4, .03), g * 1.12)]), ('h', [((x, b - gr * .75, zc), gr * .58), ((x, b - gr * .7, zc * .62), g * 1.9), ((x, b - gr * .28, zc * .4), g * 1.08), ((x, b - gr * .42, .09), g * .85), ((x, b - gr * .5, .03), g * 1.12)])]
    if cola: q.append(('h', [((0, b, zc + gr * .55), tcola * 1.6), ((0, b + cola * .3, zc + gr * .35), tcola), ((0, b + cola * .4, zc - cola * .5), tcola * .9)]))
    o = fundir(q, vox or max(.009, gr * .055), 5); c2 = c2 or c
    def col(v):
        if v.z < .05: return casco
        if (v - (H + V3((0, -cab[0] * .75 - hocico[0], -cab[2] * .45 - hocico[0] * .32)))).length < hocico[2] * 1.15: return nariz or c2
        if manchas and nz.noise(v * (1.7 / gr) * .42 + V3((seed * 3.1, seed, 0))) > .06: return manchas
        return c2 if v.z < zc - gr * .72 and abs(v.x) < gr * .6 and v.z > zc - gr * 1.3 else c
    pintar(o, col); o.data.materials.append(m_piel_animal('pelo')); o.parent = p.g
    if pel: N1 = H + V3((0, -cab[0] * .75 - hocico[0], -cab[2] * .45 - hocico[0] * .32)); pelaje(o, 60000, pel, max(.0006, pel * .028), cara=(H + V3((0, -cab[0] * .6, 0)), cab[0] * 1.5), libre=[(H + V3((s * cab[1] * .82, -cab[0] * .36, cab[2] * .3)), cab[1] * .3) for s in (-1, 1)] + [(N1, hocico[2] * .75)], semilla=seed)
    for s in (-1, 1):
        ojo(p, H + V3((s * cab[1] * .82, -cab[0] * .36, cab[2] * .3)), cab[1] * .2, (s * .75, -.7, .05), iris)
        if oreja: h = fundir([('o', (0, 0, oreja[0] / 2), (oreja[1], oreja[1] * .35, oreja[0] / 1.7))], oreja[1] * .16, 2); pintar(h, lambda v: '#d9a090' if v.y < -oreja[1] * .1 and abs(v.x) < oreja[1] * .6 else c); h.data.materials.append(m_piel_animal('pelo')); h.parent = p.g; h.location = H + V3((s * cab[1] * .72, cab[0] * .2, cab[2] * .62)); h.rotation_euler = (.1, s * .75, s * -.35)
        N0 = H + V3((s * hocico[1] * .45, -cab[0] * .75 - hocico[0] - hocico[2] * .72, -cab[2] * .45 - hocico[0] * .25)); p.e(hocico[2] * .16, negro(.3), N0, (1, .6, 1), 12)
    if punta: p.e(.055, m_punta(punta), (0, b + cola * .4, zc - cola * .55), (.7, .7, 1.5), 14)
    return H


def m_punta(c): return material(f'punta{c}', lambda n: pbr(n, c, .8, n.bump(n.ruido(n.coord('Object'), 60, 3), 1, .02)))


@cosa('vaca', grupo=A_)
def _(p, color='#f6f1e8', manchas='#1d1815'):
    H = cuadrupedo(p, color, '#e9b9a8', 1.75, 1.42, .4, .42, .35, (.34, .15, .17), (.2, .12, .125), .065, manchas=manchas, oreja=(.2, .07), cola=.75, tcola=.022, punta=manchas, nariz='#e8a898', seed=3); [p.tubo([H + V3((s * .09, .06, .14)), H + V3((s * .2, .05, .21)), H + V3((s * .22, .0, .31))], [.03, .022, .004], plastico('#e8dcc0', .35)) for s in (-1, 1)]; p.e(.17, plastico('#f0b0a4', .5), (0, .45, .66), (1, 1.1, .7)); [p.y(.02, .014, .06, plastico('#f0b0a4', .5), (x, .45 + y, .53)) for x in (-.07, .07) for y in (-.07, .07)]
    k = H + V3((0, .26, -.22)); p.t(.21, .02, tel('#c0392b', 'cuero'), k, (1.0, 0, 0)); p.k([(.02, .1), (.05, .09), (.06, .02), (.07, 0)], oro_(), k + V3((0, -.2, -.24)), 24)


def oro_(): return metal('#ffc33a', .16)


@cosa('caballo', grupo=A_)
def _(p, color='#8a4a22', crin='#1a100a'):
    H = cuadrupedo(p, color, color, 1.7, 1.58, .36, .85, .95, (.3, .11, .15), (.27, .075, .09), .052, oreja=(.15, .04), cola=0, nariz='#3a221a'); q = random.Random(2); S = []
    for i in range(300): t = q.random(); a = V3((0, -.62, 1.5)).lerp(H + V3((0, .1, .15)), t) + V3((q.uniform(-.02, .02), .13 - t * .06, .1)); s = q.choice((-1, 1, 1)); S.append([(a, .006), (a + V3((s * .1, .06, .02)), .006), (a + V3((s * .16, .06, -.16)), .005), (a + V3((s * .17, .04, -.3 - q.random() * .1)), .001)])
    for i in range(320): a = V3((q.uniform(-.03, .03), .84, 1.42)); w = q.uniform(-.1, .1); S.append([(a, .007), (a + V3((w * .4, .12, .02)), .007), (a + V3((w, .2, -.4)), .006), (a + V3((w * 1.3, .17 + q.uniform(-.05, .08), -.85 - q.random() * .2)), .001)])
    tubos(S, material(f'crin{crin}', lambda n: pbr(n, crin, .35, Sheen__Weight=.4)), padre=p.g, seg=5)


@cosa('perro', grupo=A_)
def _(p, color='#d99a4a', pecho='#fbf1e0'):
    H = cuadrupedo(p, color, pecho, .62, .56, .15, .2, 1.0, (.17, .1, .105), (.1, .052, .056), .036, pel=.03, oreja=None, cola=0, nariz='#15100e', casco=pecho); m = m_piel_animal('pelo')
    for s in (-1, 1): o = fundir([('o', (0, 0, -.06), (.045, .018, .09))], .008, 2); pintar(o, lambda v: '#a8662a'); o.data.materials.append(m); o.parent = p.g; o.location = H + V3((s * .095, .03, .06)); o.rotation_euler = (0, s * -.3, 0); pelaje(o, 5000, .02, .0007)
    o = fundir([('h', [((0, .27, .5), .035), ((0, .38, .62), .035), ((0, .37, .76), .022)])], .01, 3); pintar(o, lambda v: pecho if v.z > .7 else color); o.data.materials.append(m); o.parent = p.g; pelaje(o, 9000, .045, .0009); p.e(.024, negro(.12), H + V3((0, -.275, -.045)), (1.15, .8, .85)); p.b((.045, .07, .014), plastico('#ff6f86', .25), H + V3((0, -.235, -.115)), (.7, 0, 0), .7); p.t(.105, .012, tel('#e8202e', 'cuero'), H + V3((0, .085, -.14)), (.65, 0, 0)); p.y(.022, .022, .005, oro_(), H + V3((0, -.035, -.235)), (1.2, 0, 0))


@cosa('gato', grupo=A_)
def _(p, color='#e08a3a', pecho='#fff6ea'):
    H = cuadrupedo(p, color, pecho, .44, .33, .085, .1, .95, (.1, .072, .068), (.028, .034, .034), .02, pel=.018, oreja=None, cola=0, iris='#7fc23a', nariz=pecho, casco=pecho, manchas='#b85f1e', seed=5); m = m_piel_animal('pelo')
    for s in (-1, 1): p.pl([(-.035, 0, 0), (.035, 0, 0), (0, .02, 0), (0, .004, .07)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], tel(color), p=H + V3((s * .042, .01, .05)), rot=(0, s * .25, 0)); p.pl([(-.022, 0, 0), (.022, 0, 0), (0, .001, .048)], [(0, 1, 2)], tel('#ffb0a8', 'liso'), p=H + V3((s * .042, .006, .053)), rot=(0, s * .25, 0)); tubos([[(H + V3((s * .02, -.1, -.022)), .0007), (H + V3((s * .1, -.09, -.02 + k * .012)), .0002)] for k in range(-1, 3)], plastico('#ffffff', .3), padre=p.g, seg=4)
    o = fundir([('h', [((0, .2, .28), .018), ((0, .32, .34), .018), ((.03, .36, .48), .017), ((.09, .34, .56), .012)])], .006, 3); pintar(o, lambda v: '#b85f1e' if math.sin(v.z * 90) > .3 else color); o.data.materials.append(m); o.parent = p.g; pelaje(o, 12000, .02, .0006); p.e(.009, plastico('#ff8f98', .25), H + V3((0, -.128, -.018)), (1.2, .7, .8))


@cosa('cerdo', 'cochino', grupo=A_)
def _(p, color='#f2a8a0'): H = cuadrupedo(p, color, '#f7beb4', 1.0, .72, .28, .12, .3, (.24, .15, .16), (.07, .075, .078), .05, oreja=(.15, .07), cola=0, nariz='#f08f8a', iris='#3a2418'); p.tubo([(.02 * math.sin(i * .9) , .5 + i * .007, .52 + .025 * math.cos(i * .9)) for i in range(16)], .009, plastico(color, .5)); p.y(.078, .082, .04, plastico('#f08f8a', .4), H + V3((0, -.285, -.105)), (1.571 - .3, 0, 0), bis=.012); [p.e(.017, plastico('#8a3a3a', .4), H + V3((s * .03, -.306, -.1)), (.7, .4, 1.1), 12) for s in (-1, 1)]


@cosa('oveja', 'borrego', grupo=A_)
def _(p, color='#fbf6ea'):
    cuadrupedo(p, '#3a302b', '#3a302b', .8, .72, .2, .18, .6, (.16, .075, .09), (.09, .045, .05), .032, oreja=(.12, .035), cola=0, nariz='#241c18', iris='#c99a2a'); q = random.Random(3); L = [('o', (0, .02, .6), (.27, .46, .26)), ('o', (0, -.36, .74), (.17, .16, .17)), ('o', (0, .5, .62), (.08, .09, .1))]
    for i in range(170): u, w = q.uniform(-1, 1), q.random() * math.tau; r = math.sqrt(1 - u * u); L.append(('o', (.27 * r * math.cos(w), .02 + .46 * r * math.sin(w), .6 + .25 * u), (.062,) * 3))
    o = fundir(L, .017, 2); pintar(o, lambda v: color); o.data.materials.append(material('lana', lambda n: pbr(n, color, .95, n.bump(n.ruido(n.coord('Object'), 55, 5, .7), 1, .05), Sheen__Weight=.6))); o.parent = p.g


def ave(p, c, alto=.42, pecho=None, cola=None, cresta='#e01f1f', pico='#f2a21f', cuello=.12, patas='#f0a030', gordo=1., ojoc='#e0781f', larga=0, ala=None):
    e = alto / .42; H = V3((0, -.125 * e, (.345 + cuello) * e)); q = [('o', (0, .01 * e, .235 * e), (.112 * e * gordo, .165 * e, .112 * e * gordo), (-.18, 0, 0)), ('o', (0, -.075 * e, .235 * e), (.092 * e * gordo, .095 * e, .1 * e)), ('h', [((0, -.09 * e, .29 * e), .072 * e), ((0, -.115 * e, .29 * e + cuello * .5 * e), .05 * e), (H, .043 * e)]), ('h', [((0, .12 * e, .27 * e), .066 * e), ((0, .21 * e, .36 * e), .03 * e)])] + [('h', [((s * .05 * e, .02 * e, .17 * e), .045 * e), ((s * .05 * e, .01 * e, .1 * e), .02 * e)]) for s in (-1, 1)]
    o = fundir(q, .0075 * e, 5); pecho = pecho or c; pintar(o, lambda v: pecho if v.y < -.06 * e or v.z < .16 * e else c); o.data.materials.append(m_piel_animal('pelo', .55)); o.parent = p.g; r = random.Random(4); P = {}
    def pluma(a, d, n, l, w, col):
        d, n = V3(d).normalized(), V3(n).normalized(); s = d.cross(n).normalized(); vs, fs = P.setdefault(col, ([], [])); b = len(vs); a = V3(a)
        for t, k, u in ((0, .35, 0), (.3, .95, .05), (.65, 1., .07), (.9, .6, .03), (1, .05, -.02)): m = a + d * l * t + n * l * u; vs += [tuple(m - s * w * k), tuple(m + n * w * .22 * k), tuple(m + s * w * k)]
        for i in range(4): j = b + i * 3; fs += [(j, j + 1, j + 4, j + 3), (j + 1, j + 2, j + 5, j + 4)]
    o.data.calc_loop_triangles()
    for v in [] if JUEGO else r.sample(list(o.data.vertices), min(len(o.data.vertices), 2600)):
        if v.co.z < .14 * e or (v.co - H).length < .038 * e: continue
        n = v.normal; d = V3((0, 1, -.35)) - n * n.dot(V3((0, 1, -.35))); d.length > .2 and pluma(v.co + n * .0015, d + n * .12, n, r.uniform(.026, .04) * e, .0095 * e, pecho if v.co.y < -.06 * e else r.choice((c, c, ala or c)))
    for s in (-1, 1):
        for f, (k, l0) in enumerate(((7, .15), (7, .11), (6, .075))):
            for i in range(k): t = i / (k - 1); pluma((s * (.105 + f * .005) * e * gordo, (-.07 + f * .012 + t * .05) * e, (.215 + t * .075) * e), (s * .12, 1, -.28 + t * .3), (s, 0, .25), l0 * e * (.8 + .4 * t), .017 * e, ala or c)
    cc = cola or c
    for i in range(18 if not larga else 26): t = i / 17 * 2 - 1 if not larga else r.uniform(-1, 1); pluma((t * .03 * e, .17 * e, .32 * e), (t * .45, .75 if not larga else .8, .8 - abs(t) * .3), (0, -.7, .6), (.14 + larga * r.random()) * e, .02 * e, cc)
    for col, (vs, fs) in P.items(): poli(vs, fs, material(f'pluma{col}', lambda n, col=col: pbr(n, n.mezcla(n('ObjectInfo').outputs['Random'] if 0 else n.rampa(n.ruido(n.coord('Object'), 30, 3), [(.35, 0.), (.7, .4)]), rgb(col), n.mezcla(1., rgb(col), rgb('#9a7a60'), 'MULTIPLY')), .5, n.bump(n.ruido(n.coord('Object'), 260, 2), .4, .004), Sheen__Weight=.4)), p.g, 'plumas', True)
    pk = plastico(pico, .3); p.y(.015 * e, .001, .042 * e, pk, H + V3((0, -.056 * e, -.004 * e)), (1.75, 0, 0), 14); [ojo(p, H + V3((s * .034 * e, -.017 * e, .01 * e)), .0105 * e, (s, -.6, .05), ojoc) for s in (-1, 1)]
    if cresta: cr = plastico(cresta, .35); z = 1.35 + (larga > 0) * .5; [p.e(.016 * e * z * k, cr, H + V3((0, (-.03 + i * .017) * e, (.042 + .008 * z * k) * e)), (.35, .75, 1.35), 14) for i, k in enumerate((.7, 1, 1.15, 1, .75))]; [p.e(.013 * e * z, cr, H + V3((s * .012 * e, -.043 * e, -.036 * e)), (.45, .8, 1.5), 14) for s in (-1, 1)]
    for s in (-1, 1): p.tubo([(s * .05 * e, .01 * e, .11 * e), (s * .052 * e, .012 * e, .012 * e)], .0068 * e, plastico(patas, .45), 10); [p.tubo([(s * .052 * e, .012 * e, .014 * e), (s * .052 * e + math.sin(a) * .03 * e, .012 * e - math.cos(a) * .03 * e, .012 * e), (s * .052 * e + math.sin(a) * .055 * e, .012 * e - math.cos(a) * .055 * e, .003 * e)], [.0065 * e, .0055 * e, .0018 * e], plastico(patas, .45), 8) for a in (-.6, 0, .6, 3.14)]


@cosa('gallina', grupo=A_)
def _(p, color='#fffaf0', cola='#ffd9a0', enojada=True):
    """Gallina de bloques, propia del canal: blanca, cresta roja y cejas de villana."""
    b, w, ro, na, ne = (plastico(c, .42) for c in (color, '#ffffff', '#ff2436', '#ffa51f', '#17120f')); q = plastico(cola, .45)
    p.c((.24, .3, .19), b, (0, .02, .2), r=.055); p.c((.19, .16, .24), b, (0, -.1, .31), r=.05)  # cuerpo y cabeza
    for s in (-1, 1):
        p.c((.035, .2, .12), q, (s * .13, .03, .215), (-.15, 0, s * .06), r=.017); p.c((.03, .12, .07), b, (s * .142, .06, .19), (-.15, 0, s * .06), r=.014)
        p.c((.062, .012, .07), w, (s * .048, -.182, .345), r=.006); p.c((.03, .012, .042), ne, (s * .042, -.189, .34), r=.005); p.c((.01, .008, .012), w, (s * .042 - .007, -.196, .352), r=.002)
        if enojada: p.c((.078, .016, .02), ne, (s * .05, -.192, .39), (0, -s * .42, 0), r=.006)
        p.c((.028, .028, .11), na, (s * .055, .02, .07), r=.008); p.c((.075, .1, .022), na, (s * .055, -.005, .011), r=.009)
        p.c((.034, .02, .06), ro, (s * .02, -.187, .248), (0, 0, 0), r=.009)
    p.c((.075, .075, .035), na, (0, -.212, .3), (.12, 0, 0), r=.011); p.c((.06, .05, .02), plastico('#e07f10', .45), (0, -.2, .277), (-.12, 0, 0), r=.008)
    for i, (y, h) in enumerate(((-.155, .05), (-.11, .075), (-.062, .055))): p.c((.036, .046, h), ro, (0, y, .43 + h / 2 - .012), r=.014)
    for i, a in enumerate((-.9, -.55, -.2)): p.c((.07 - i * .008, .045, .17), q if i % 2 else b, (0, .17 + (2 - i) * .012, .27 + i * .028), (a, 0, 0), r=.018)
@cosa('gallo', grupo=A_)
def _(p): ave(p, '#b5341a', .55, '#f0a030', '#12403a', cuello=.17, larga=.22, ala='#6a1f12')
@cosa('pato', grupo=A_)
def _(p, color='#fbfaf6'): ave(p, color, .38, color, color, cresta=None, pico='#ff9a1f', cuello=.12, patas='#ff8a1f', ojoc='#1a1410')
@cosa('pollito', grupo=A_)
def _(p):
    o = fundir([('o', (0, .008, .05), (.036, .042, .034)), ('o', (0, -.022, .088), (.026, .026, .025)), ('h', [((0, .04, .055), .014), ((0, .058, .066), .006)])] + [('o', (s * .034, .01, .05), (.01, .026, .018), (.3, 0, 0)) for s in (-1, 1)], .003, 4); pintar(o, lambda v: '#ffe46a' if v.y < -.02 else '#ffcf2a'); o.data.materials.append(m_piel_animal()); o.parent = p.g; E_ = [(s * .02, -.041, .093) for s in (-1, 1)]; pelaje(o, 26000, .009, .0003, libre=[(e, .006) for e in E_] + [((0, -.05, .085), .007)]); [p.e(.0042, negro(.04), e, seg=14) for e in E_]; p.y(.005, .0006, .013, plastico('#ff9a2f', .3), (0, -.051, .084), (1.75, 0, 0), 10); [(p.tubo([(s * .014, .005, .024), (s * .015, .003, .003)], .002, plastico('#ff9a2f', .4), 8), [p.tubo([(s * .015, .003, .003), (s * .015 + math.sin(a) * .013, .003 - math.cos(a) * .013, .0015)], [.0019, .0007], plastico('#ff9a2f', .4), 6) for a in (-.6, 0, .6)]) for s in (-1, 1)]
@cosa('pajaro', 'loro', grupo=A_)
def _(p, color='#1f9f3a'): ave(p, color, .24, '#ffd23f', '#e8202e', cresta=None, pico='#2a2420', cuello=.03, ala='#1f6fd9', larga=.12)


@cosa('conejo', grupo=A_)
def _(p, color='#d9c4a8', pecho='#fbf6ee'):
    o = fundir([('o', (0, .05, .11), (.085, .13, .1)), ('o', (0, -.06, .12), (.065, .07, .08)), ('o', (0, -.13, .2), (.052, .066, .055)), ('o', (0, .19, .1), (.035, .035, .035))] + [z for s in (-1, 1) for z in (('o', (s * .06, .08, .06), (.04, .08, .06)), ('o', (s * .055, .02, .018), (.024, .075, .018)), ('h', [((s * .035, -.09, .09), .025), ((s * .035, -.11, .015), .016)]), ('h', [((s * .022, -.11, .24), .014), ((s * .035, -.085, .32), .021), ((s * .04, -.07, .38), .008)]))], .0065, 4); pintar(o, lambda v: pecho if (v.y > .17 or v.z < .03 or (v.y < -.17 and v.z < .19)) else '#f0a8a0' if v.z > .27 and v.y < -.1 else color); o.data.materials.append(m_piel_animal()); o.parent = p.g; pelaje(o, 45000, .013, .00045, cara=((0, -.15, .2), .09), libre=[((s * .044, -.155, .213), .016) for s in (-1, 1)] + [((0, -.197, .2), .012)]); [ojo(p, (s * .044, -.155, .213), .011, (s, -.5, .1), '#2a1408') for s in (-1, 1)]; p.e(.007, plastico('#f08f98', .3), (0, -.197, .2), (1.2, .6, .8), 12)


@cosa('leon', grupo=A_)
def _(p):
    c = '#d49a4a'; H = cuadrupedo(p, c, '#f0d4a0', 1.5, 1.05, .28, .32, .75, (.26, .16, .17), (.13, .09, .092), .075, pel=.016, oreja=(.09, .055), cola=.8, tcola=.025, punta='#3a1f0e', iris='#e0a020', casco='#c98f42', nariz='#4a2a20'); r = random.Random(5); S = {}
    for i in range(5200): a, d = r.random() * math.tau, r.random(); n = V3((math.cos(a), 0, math.sin(a) * 1.05)); b = H + V3((0, .02 + d * .32, -.02 - d * .1)) + n * (.15 + d * .06); l = r.uniform(.16, .28); S.setdefault(r.choice(('#6a3414', '#8a4a1c', '#3f1d0c')), []).append([(b, .0035), (b + n * l * .5 + V3((0, -.03 + d * .1, 0)), .0032), (b + n * l * .8 + V3((r.uniform(-.03, .03), .03 + d * .12, -l * .55)), .0007)])
    for c_, s in S.items(): tubos(s, material(f'mel{c_}', lambda n, c_=c_: pbr(n, c_, .45, Sheen__Weight=.4)), padre=p.g, seg=4)


@cosa('elefante', grupo=A_)
def _(p, color='#8d8a8c'):
    q = [('o', (0, .2, 1.85), (.82, 1.25, .85)), ('o', (0, -1.25, 2.25), (.5, .5, .58)), ('h', [((0, -.7, 2.1), .6), ((0, -1.2, 2.2), .45)]), ('h', [((0, -1.55, 2.1), .3), ((0, -1.85, 1.65), .22), ((0, -1.92, 1.1), .16), ((0, -1.95, .6), .12), ((0, -2.15, .35), .1)])] + [('h', [((s * .45, y, 1.5), .4), ((s * .47, y, .8), .27), ((s * .47, y, .12), .27)]) for s in (-1, 1) for y in (-.6, 1.0)] + [('h', [((0, 1.4, 2.1), .05), ((0, 1.6, 1.6), .04), ((0, 1.62, 1.1), .05)])]
    o = fundir(q, .045, 5); pintar(o, lambda v: color); m = material('elef', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 5, 6), [(.35, 0.), (.7, 1.)]), rgb('#6f6a6a'), rgb('#a09a98')), .8, n.bump(n('TexVoronoi', Vector=n.coord('Object'), Scale=17, feature_='DISTANCE_TO_EDGE').outputs[0], .7, .03))); o.data.materials.append(m); o.parent = p.g
    for s in (-1, 1): e = fundir([('o', (s * .45, 0, 0), (.5, .05, .62)), ('o', (s * .45, .02, -.35), (.33, .04, .4))], .03, 3); e.data.materials.append(m); pintar(e, lambda v: color); e.parent = p.g; e.location = (s * .4, -1.15, 2.3); e.rotation_euler = (0, 0, s * .5); p.tubo([(s * .24, -1.6, 1.85), (s * .3, -1.95, 1.5), (s * .28, -2.3, 1.6)], [.075, .06, .012], plastico('#f6eeda', .25), 18); ojo(p, (s * .4, -1.6, 2.35), .05, (s, -.6, 0), '#6a4018')


@cosa('dinosaurio', 'trex', grupo=A_)
def _(p, color='#4f8a3a', panza='#d9cf98'):
    q = [('o', (0, .2, 2.3), (.55, 1.0, .68), (.25, 0, 0)), ('h', [((0, -.3, 2.5), .5), ((0, -.9, 3.0), .32), ((0, -1.2, 3.35), .3)]), ('o', (0, -1.45, 3.45), (.29, .42, .27)), ('o', (0, -1.9, 3.38), (.21, .4, .15)), ('h', [((0, -1.35, 3.18), .17), ((0, -2.05, 2.93), .13)]), ('h', [((0, .8, 2.2), .5), ((0, 1.8, 2.05), .3), ((0, 2.8, 2.2), .15), ((0, 3.7, 2.6), .04)])]
    for s in (-1, 1): q += [('h', [((s * .4, .35, 2.1), .5), ((s * .48, -.1, 1.35), .28), ((s * .48, .45, .75), .15), ((s * .48, .25, .15), .15)]), ('h', [((s * .4, -.5, 2.25), .13), ((s * .5, -.75, 1.95), .08), ((s * .47, -1.0, 2.05), .055)])] + [('h', [((s * .48, .2, .1), .12), ((s * .48 + a * .22, -.28, .07), .07)]) for a in (-1, 0, 1)] + [('o', (s * .16, -1.5, 3.68), (.08, .16, .07))]
    o = fundir(q, .035, 4); pintar(o, lambda v: panza if (v.y < .9 and nz.noise(v) * .15 + v.z < 2.02 + max(0, -v.y - .1) * .62 and v.z > 1.55 and abs(v.x) < .36) else '#2f5a26' if math.sin(v.y * 5 + nz.noise(v * 1.5) * 2) > .45 and v.z > 2.2 else color); o.data.materials.append(m_piel_animal('escama')); o.parent = p.g; w = plastico('#fbf6e2', .2)
    for s in (-1, 1): ojo(p, (s * .235, -1.62, 3.56), .06, (s, -.5, .05), '#ffb400'); [(p.y(.028, .002, .12, w, (s * (.17 - i * .008), -1.62 - i * .085, 3.2), (3.14, 0, 0), 10), p.y(.022, .002, .09, w, (s * (.11 - i * .004), -1.65 - i * .06, 3.1 - i * .02), seg=10)) for i in range(7)]; [p.y(.045, .004, .16, negro(.3), (s * .48 + a * .24, -.38, .06), (1.8, 0, 0), 12) for a in (-1, 0, 1)]


@cosa('pez', grupo=A_)
def _(p, color='#ff7a1a', raya='#ffffff'): o = fundir([('o', (0, 0, .12), (.035, .11, .06)), ('h', [((0, .08, .12), .03), ((0, .13, .12), .015)])], .005, 4); pintar(o, lambda v: raya if abs(v.y + .045) < .012 or abs(v.y - .03) < .014 else color); o.data.materials.append(m_piel_animal('escama')); o.parent = p.g; f = plastico(color, .3); p.pl([(0, .12, .12), (0, .2, .18), (0, .185, .12), (0, .2, .06)], [(0, 1, 2), (0, 2, 3)], f, .003); p.pl([(0, -.05, .175), (0, .0, .215), (0, .07, .19), (0, .07, .15)], [(0, 1, 2, 3)], f, .003); [ojo(p, (s * .026, -.075, .13), .01, (s, -.3, 0), '#1a1a1a') for s in (-1, 1)]; [p.pl([(0, 0, 0), (s * .05, .05, -.02), (s * .03, .06, .01)], [(0, 1, 2)], f, .002, p=(s * .03, -.02, .11)) for s in (-1, 1)]


@cosa('mariposa', grupo=A_)
def _(p, color='#ff8a1a'):
    p.tubo([(0, -.02, 0), (0, .025, 0)], [.004, .002], negro()); [p.tubo([(0, -.022, .002), (s * .012, -.045, .02)], .0006, negro(), 5) for s in (-1, 1)]
    for s in (-1, 1): m = material(f'ala{color}', lambda n: pbr(n, n.mezcla(n.math('LESS_THAN', n('TexVoronoi', Vector=n.coord('Object'), Scale=75, feature_='DISTANCE_TO_EDGE').outputs[0], .09), rgb(color), (.01, .01, .01, 1)), .5, Emission__Color=rgb(color), Emission__Strength=.12)); g = vacio('ala', p.g, (0, 0, 0), (0, s * -.55, 0)); poli([(0, -.015, 0), (s * .035, -.05, 0), (s * .075, -.055, 0), (s * .07, -.015, 0), (s * .035, .003, 0)], [(0, 1, 2, 3, 4)], m, g); poli([(0, .0, 0), (s * .035, .003, 0), (s * .055, .025, 0), (s * .035, .055, 0), (s * .01, .03, 0)], [(0, 1, 2, 3, 4)], m, g)


# ---------- plantas ----------
@cosa('flor', grupo=PL)
def _(p, color='#ff4f8a', tallo=.4, centro='#ffc21a'):
    z = tallo; tallo and (p.tubo([(0, 0, 0), (.015, 0, z * .5), (0, 0, z)], .005, plastico('#3f8a2c', .5), 8), [p.pl([(0, 0, 0), (s * .05, .02, .05), (s * .12, 0, .07), (s * .05, -.02, .03)], [(0, 1, 2, 3)], plastico('#4a9a34', .5), .002, p=(0, 0, z * h)) for s, h in ((-1, .3), (1, .45))])
    m = material(f'petalo{color}', lambda n: pbr(n, color, .5, Subsurface__Weight=.4, Subsurface__Radius=(.04, .02, .02), Sheen__Weight=.3))
    for k, (n, l, u) in enumerate(((9, .085, .15), (7, .06, .7))):
        for i in range(n): a = i / n * math.tau + k * .4; d, s = V3((math.cos(a), math.sin(a), 0)), V3((-math.sin(a), math.cos(a), 0)); f = lambda t, w, h: tuple(d * l * t * math.cos(u) + s * w * l + V3((0, 0, z + l * (t * math.sin(u) + h)))); p.pl([f(.1, 0, 0), f(.5, -.27, .06), f(.5, 0, .0), f(.5, .27, .06), f(.85, -.25, .04), f(.85, 0, .02), f(.85, .25, .04), f(1.02, 0, -.03)], [(0, 1, 2), (0, 2, 3), (1, 4, 5, 2), (2, 5, 6, 3), (4, 7, 5), (5, 7, 6)], m, suave=True)
    p.e(.02, material('centro', lambda n: pbr(n, centro, .9, n.bump(n.ruido(n.coord('Object'), 200, 2), 1, .01))), (0, 0, z + .012), (1, 1, .7), 18)


@cosa('girasol', grupo=PL)
def _(p): p.tubo([(0, 0, 0), (.02, 0, .8), (0, -.03, 1.5)], .016, plastico('#4a8a2c', .6)); g = P(vacio('g', p.g, (0, -.05, 1.52), (1.25, 0, 0))); m = plastico('#ffc20a', .55); [g.pl([(math.cos(a) * .1, math.sin(a) * .1, k * .012), (math.cos(a - .12) * .19, math.sin(a - .12) * .19, .02), (math.cos(a) * (.28 - k * .02), math.sin(a) * (.28 - k * .02), .0), (math.cos(a + .12) * .19, math.sin(a + .12) * .19, .02)], [(0, 1, 2, 3)], m, .002) for k in (0, 1) for a in [(i + k * .5) / 22 * math.tau for i in range(22)]]; g.y(.125, .125, .03, material('semillas', lambda n: pbr(n, '#3a200e', .9, n.bump(n('TexVoronoi', Vector=n.coord('Object'), Scale=60).outputs[0], 1, .02)))); [p.pl([(0, 0, 0), (s * .12, .06, .08), (s * .28, 0, .02), (s * .12, -.06, .06)], [(0, 1, 2, 3)], plastico('#4a9a34', .6), .002, p=(0, 0, h)) for s, h in ((1, .5), (-1, .75), (1, 1.0))]


@cosa('maceta', 'planta', grupo=PL)
def _(p, color='#e8e2d6', alto=1.0):
    p.k([(0, 0), (.13, 0), (.19, .3), (.2, .32), (.18, .32), (.17, .28), (0, .27)], ceram(color)); p.y(.17, .17, .02, material('tierra', lambda n: pbr(n, '#3a2414', .95, n.bump(n.ruido(n.coord('Object'), 40, 5), 1, .02))), (0, 0, .28)); r = random.Random(7); vs, fs, S = [], [], []
    for i in range(17):
        a, l, u = i * 2.4, r.uniform(.45, .8) * alto, r.uniform(.45, 1.25); d = V3((math.cos(a), math.sin(a), 0)); s = V3((-math.sin(a), math.cos(a), 0)); T = V3((0, 0, .28)) + d * l * .5 * math.cos(u) + V3((0, 0, l * math.sin(u) * .85)); S.append([((0, 0, .27), .007), (V3((0, 0, .28)).lerp(T, .5) + V3((0, 0, .06)), .006), (T, .004)]); L = .34 * alto; b = len(vs)
        for j in range(11):
            t = j / 10; w = L * .36 * math.sin(math.pi * min(1, t * .93 + .06)) ** .75; m = T + d * L * t * .92 + V3((0, 0, L * (.28 * t - .75 * t * t))); vs += [tuple(m - s * w + V3((0, 0, w * .22))), tuple(m), tuple(m + s * w + V3((0, 0, w * .22)))]
        for j in range(10): q = b + j * 3; fs += [(q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4)]
    tubos(S, plastico('#4f8a3a', .5), padre=p.g, seg=8); p.pl(vs, fs, material('hojon', lambda n: pbr(n, n.mezcla(n.ruido(n.coord('Object'), 5, 4), rgb('#1f6a2c'), rgb('#4fa83e')), .28, Coat__Weight=.4, Subsurface__Weight=.15, Subsurface__Radius=(.02, .05, .01))), suave=True)


@cosa('cactus', grupo=PL)
def _(p, alto=1.6):
    m = material('cact', lambda n: pbr(n, n.mezcla(n.ruido(n.coord('Object'), 6, 4), rgb('#2f7a3a'), rgb('#5aa84a')), .6)); L = [([(0, 0, 0), (0, 0, alto * .9), (0, 0, alto)], .15), ([(.1, 0, alto * .42), (.38, 0, alto * .45), (.42, 0, alto * .55), (.42, 0, alto * .82)], .09), ([(-.1, 0, alto * .3), (-.33, 0, alto * .33), (-.37, 0, alto * .42), (-.37, 0, alto * .62)], .08)]; E = []
    for pts, r in L:
        o = fundir([('h', [(q, r) for q in pts])], .02, 3); me = o.data
        for v in me.vertices: a = math.atan2(v.co.y, v.co.x - (pts[-1][0] if abs(v.co.x) > .2 else 0)); k = .014 * math.cos(a * 11); v.co += v.normal * k
        me.materials.append(m); o.parent = p.g; [E.append([(v.co, .0014), (v.co + (v.normal + V3((random.uniform(-.6, .6), random.uniform(-.6, .6), random.uniform(-.3, .6)))) * .035, .0003)]) for v in random.Random(1).sample(list(me.vertices), min(420, len(me.vertices)))]
    tubos(E, plastico('#fff3cf', .4), padre=p.g, seg=3); p.sub('flor', (0, 0, alto + .12), esc=1.1, tallo=0)


@cosa('pino', grupo=PL)
def _(p, alto=6, nieve=False): import ciudades; ciudades.pino_j((0, 0, 0), alto, nieve).parent = p.g


@cosa('arbol', grupo=PL)
def _(p, alto=6, color='#1f8a3a', color2='#a8e04a'): import ciudades; ciudades.arbol_j((0, 0, 0), alto, color, color2).parent = p.g
@cosa('cerezo', grupo=PL)
def _(p, alto=5): import ciudades; ciudades.arbol_j((0, 0, 0), alto, '#ff6fa8', '#ffd0e4', 5).parent = p.g


@cosa('roca', 'piedra', grupo=PL)
def _(p, tam=.6, semilla=1, color='#8a8580'):
    me = bpy.data.meshes.new('r'); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=tam)
    for v in b.verts: d = v.co.normalized() * 1.; k = nz.fractal(d * 1.3 + V3((semilla * 5, 0, 0)), 1., 2., 6); c = nz.cell(d * 2.2 + V3((semilla, 0, 0))); v.co *= 1 + k * .3 + c * .03; v.co.z = max(v.co.z * .72, -tam * .25)
    b.to_mesh(me); b.free(); me.shade_smooth(); o = objeto('roca', me, material(f'roca{color}', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 4, 8, .65), [(.35, 0.), (.65, 1.)]), rgb(color), n.mezcla(n.ruido(n.coord('Object'), 1.6, 4), rgb('#5a544e'), rgb('#b8b0a4'))), .9, n.bump(n.ruido(n.coord('Object'), 14, 9, .7), .9, .06)))); o.parent = p.g; o.location.z = tam * .2


# ---------- comida ----------
def masa(c, c2, r=.5): return material(f'masa{c}{c2}', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 11, 6, .6), [(.35, 0.), (.7, 1.)]), rgb(c), rgb(c2)), r, n.bump(n.ruido(n.coord('Object'), 60, 5), .4, .006), Subsurface__Weight=.15, Subsurface__Radius=(.02, .01, .005)))


@cosa('hamburguesa', grupo=FO)
def _(p):
    b = masa('#d98a34', '#a8561a', .32); p.b((.12, .12, .035), b, (0, 0, .017), n=.5); r = random.Random(1); L = plastico('#5fb82f', .4); vs = [(math.cos(i / 90 * math.tau) * q * (1 + .05 * math.sin(i * 1.7)), math.sin(i / 90 * math.tau) * q * (1 + .05 * math.sin(i * 1.7)), .042 + (q > .05) * .006 * math.sin(i * 1.1)) for q in (.02, .05, .069) for i in range(90)]; p.pl(vs, [(k * 90 + i, k * 90 + (i + 1) % 90, (k + 1) * 90 + (i + 1) % 90, (k + 1) * 90 + i) for k in range(2) for i in range(90)], L, .001, True)
    p.b((.122, .122, .024), masa('#5a2c14', '#2f1408', .5), (0, 0, .058), n=.55); q = plastico('#ffb81f', .3); p.c((.113, .113, .004), q, (0, 0, .073), (0, 0, .4), .001); [p.pl([(-.03, 0, 0), (.03, 0, 0), (0, -.004, -.026)], [(0, 1, 2)], q, .003, p=(math.cos(a) * .067, math.sin(a) * .067, .073), rot=(0, 0, a + 1.571)) for a in (.4 - .785, .4 + .785, .4 + 2.356)]
    [p.y(.026, .026, .008, plastico('#e8301f', .2), (math.cos(a) * .033, math.sin(a) * .033, .08)) for a in (0, 2.1, 4.2)]; p.k([(.0605, .087), (.064, .096), (.058, .118), (.04, .134), (.018, .141), (0, .1425)], b); [p.e(.0022, plastico('#fff0cc', .5), (math.cos(a) * d * .05, math.sin(a) * d * .05, .1415 - d ** 3 * .021), (1, 1.7, .7), 8, (0, 0, a)) for a, d in [(r.random() * 6.28, math.sqrt(r.random())) for _ in range(75)]]


@cosa('torta', grupo=FO)
def _(p):
    """Torta mexicana: bolillo con jamón, queso, jitomate y lechuga. Con ella cobra Taco."""
    b = masa('#e09a44', '#b0641f', .35); p.e(1, b, (0, 0, .03), (.17, .1, .036)); r = random.Random(2)
    p.pl([(math.cos(a) * (.178 + .012 * math.sin(a * 9)), math.sin(a) * (.108 + .01 * math.sin(a * 11)), .052 + .008 * math.sin(a * 7)) for a in [i / 80 * math.tau for i in range(80)]], [tuple(range(80))], plastico('#5fc82f', .4), .006)
    p.b((.31, .19, .012), plastico('#ff9a9a', .35), (0, 0, .064), n=.6); p.b((.3, .2, .008), plastico('#ffc81f', .3), (.01, 0, .074), (0, 0, .12), n=.3); [p.y(.045, .045, .01, plastico('#f0301f', .2), (x, y, .083)) for x, y in ((-.1, -.05), (0, -.065), (.1, -.05), (-.05, .05), (.06, .05))]
    p.e(1, b, (0, 0, .1), (.172, .102, .066)); p.e(1, masa('#f2c47a', '#d99a4a', .4), (0, -.006, .13), (.1, .018, .04))


@cosa('tortas', grupo=FO)
def _(p, n=7, tam=2.6):
    """Montaña de tortas de 1.5 m, para que Taco se pare encima."""
    base = p.sub('torta', (0, 0, 0), 0, tam); r = random.Random(5); h = .215
    for c in range(n):
        R1 = 1.25 * (1 - c / (n + 1.2)); z = c * h
        for a, q in [(i / max(1, int(R1 * 9)) * math.tau + c * .4, R1) for i in range(max(1, int(R1 * 9)))] + ([(i * 1.9, R1 * .5) for i in range(int(R1 * 4))]): mundos.copiar(base, (math.cos(a) * q, math.sin(a) * q * .8, z), a + r.uniform(-.5, .5) + 1.57, tam)


@cosa('pizza', grupo=FO)
def _(p, rebanada=True):
    N_ = 7 if rebanada else 8; q = material('queso', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 26, 5), [(.42, 0.), (.62, 1.)]), rgb('#ffcb52'), n.mezcla(n.rampa(n.ruido(n.coord('Object'), 60, 3), [(.55, 0.), (.7, 1.)]), rgb('#f08a24'), rgb('#a8481a'))), .3, n.bump(n.ruido(n.coord('Object'), 32, 5), .8, .008), Coat__Weight=.4)); m = masa('#e0a050', '#b0682a'); r = random.Random(2)
    for i in range(N_):
        a = i * math.tau / 8; A = [a + math.tau / 8 * j / 8 for j in range(9)]; p.pl([(0, 0, .012)] + [(math.cos(t) * .155, math.sin(t) * .155, .012) for t in A], [(0, j + 1, j + 2) for j in range(8)], q, .008); p.pl([(0, 0, .003)] + [(math.cos(t) * .16, math.sin(t) * .16, .003) for t in A], [(0, j + 1, j + 2) for j in range(8)], m, .006); p.tubo([(math.cos(t) * .165, math.sin(t) * .165, .014) for t in A], [.013 + .002 * math.sin(t * 9) for t in A], m, 12)
        for d in (.065, .115, .125): t = a + math.tau / 8 * r.uniform(.25, .75) ; p.y(.017, .0175, .004, masa('#c8321a', '#8a1a10', .35), (math.cos(t) * d, math.sin(t) * d, .0185), (r.uniform(-.1, .1), 0, 0), 22)
        for _ in range(2): t, d = a + r.uniform(.1, .7), r.uniform(.05, .13); p.pl([(-.012, 0, 0), (0, .006, .003), (.013, 0, 0), (0, -.006, .003)], [(0, 1, 2, 3)], plastico('#2f8a2a', .5), .001, p=(math.cos(t) * d, math.sin(t) * d, .021), rot=(0, 0, t * 3))
    p.y(.19, .19, .006, mad('#c99a63'), (0, 0, -.004), seg=64)


@cosa('taco_comida', 'tacos', grupo=FO)
def _(p, n=3):
    r = random.Random(4); t = masa('#f0c25a', '#d99a34', .55); C = [masa('#7a3a18', '#4a200c', .45), plastico('#5fb82f', .4), plastico('#e8301f', .25), plastico('#fff3cf', .5)]
    for k in range(n):
        g = P(vacio('t', p.g, (0, (k - (n - 1) / 2) * .062, 0))); vs = [(math.cos(a) * .075 * d, s * (.006 + .021 * (1 - d * .1) * min(1, math.sin(a) * d * 2.2)), .006 + math.sin(a) * .075 * d) for s in (-1, 1) for d in (.02, .4, .75, 1) for a in [i / 20 * math.pi for i in range(21)]]; g.pl(vs, [(s * 84 + i * 21 + j, s * 84 + i * 21 + j + 1, s * 84 + (i + 1) * 21 + j + 1, s * 84 + (i + 1) * 21 + j) for s in (0, 1) for i in range(3) for j in range(20)] + [(j, j + 1, 84 + j + 1, 84 + j) for j in range(20)], t, .0022, True)
        for i in range(130): a = r.uniform(.12, 3.02); d = r.uniform(.35, .98); g.c((r.uniform(.006, .013),) * 2 + (.005,), C[0 if d < .72 else r.choice((0, 1, 1, 2, 3))], (math.cos(a) * .072 * d, r.uniform(-.011, .011), .012 + math.sin(a) * .073 * d), [r.random() * 3 for _ in range(3)], .0015)


@cosa('huevo_frito', grupo=FO)
def _(p): N_ = 40; vs = [(0, 0, .006)] + [(math.cos(i / N_ * 6.283) * d * (.055 + .008 * math.sin(i * .5) + .004 * math.sin(i * 1.3)), math.sin(i / N_ * 6.283) * d * (.055 + .008 * math.sin(i * .5)), z) for d, z in ((.5, .006), (.85, .005), (1, 0)) for i in range(N_)]; p.pl(vs, [(0, 1 + i, 1 + (i + 1) % N_) for i in range(N_)] + [(1 + k * N_ + i, 1 + (k + 1) * N_ + i, 1 + (k + 1) * N_ + (i + 1) % N_, 1 + k * N_ + (i + 1) % N_) for k in range(2) for i in range(N_)], plastico('#fffdf6', .2), .003, True, (0, 0, .004)); p.e(.022, liquido('#ff9f0a'), (.005, 0, .012), (1, 1, .6))


@cosa('pastel', grupo=FO)
def _(p, color='#ff9fc4', velas=5):
    c = plastico(color, .4); w = plastico('#fffaf2', .4); p.sub('plato', esc=1.35); p.y(.13, .13, .12, c, (0, 0, .07), seg=64, bis=.012); p.y(.085, .085, .09, w, (0, 0, .175), seg=56, bis=.01)
    for R, z, m, n in ((.13, .13, w, 26), (.13, .014, w, 26), (.085, .22, c, 18), (.085, .134, c, 18)): [p.e(.0125, m, (math.cos(a) * R * .97, math.sin(a) * R * .97, z), (1, 1, .9), 14) for a in [i / n * math.tau for i in range(n)]]
    for i in range(velas): a = i / velas * math.tau; x, y = math.cos(a) * .05, math.sin(a) * .05; p.y(.0035, .0035, .06, plastico(('#ff4f5e', '#3f9fff', '#ffc21a')[i % 3], .3), (x, y, .25)); p.e(.0055, luz('#ffb030', 14), (x, y, .29), (.75, .75, 1.7), 12)
    [p.sub('fresa', (math.cos(a) * .108, math.sin(a) * .108, .132), a, .55) for a in [(i + .5) / 6 * math.tau for i in range(6)]]; p.luz((0, 0, .32), .4, '#ffb050', .02)


@cosa('fresa', grupo=FO)
def _(p): p.k([(0, 0), (.009, .004), (.018, .02), (.021, .034), (.014, .044), (0, .046)], plastico('#e8172a', .22), seg=26); [p.e(.0012, plastico('#ffd86a', .4), (math.cos(i * 2.4) * R, math.sin(i * 2.4) * R, z), (1, 1, 1.6), 6) for i in range(36) for z in [.006 + i / 36 * .034] for R in [.0205 * math.sin(min(1.57, (z + .003) * 48)) + .0004]]; [p.pl([(0, 0, 0), (.008, .004, .003), (.018, 0, .001), (.008, -.004, .003)], [(0, 1, 2, 3)], plastico('#4aa02c', .5), .0008, p=(0, 0, .046), rot=(0, 0, i * 1.05)) for i in range(6)]


@cosa('manzana', grupo=FO)
def _(p, color='#d9202a'): p.k([(0, .006), (.012, 0), (.026, .008), (.037, .035), (.034, .058), (.02, .068), (.008, .064), (0, .056)], material(f'mzn{color}', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n('Mapping', Vector=n.coord('Object'), Scale=(1, 1, .15)).outputs[0], 80, 4), [(.5, 0.), (.75, .55)]), rgb(color), rgb('#ffd060')), .18, Coat__Weight=.8)), seg=40); p.tubo([(0, 0, .055), (.003, 0, .075), (.009, 0, .088)], .0016, mad('#5a3a1f'), 8); p.pl([(0, 0, 0), (.012, .009, .005), (.03, 0, .006), (.012, -.009, .005)], [(0, 1, 2, 3)], plastico('#4a9a2c', .4), .0008, p=(.004, 0, .077))


@cosa('platano', 'banana', grupo=FO)
def _(p): m = material('platano', lambda n: pbr(n, n.mezcla(n.rampa(n.ruido(n.coord('Object'), 45, 4), [(.62, 0.), (.72, .7)]), rgb('#ffd21f'), rgb('#8a5a14')), .4)); [(p.tubo([(math.cos(a) * .1 - .1, k * .031, math.sin(a) * .1 + .02) for a in [-.55 + i / 10 * 1.9 for i in range(11)]], [.004, .012, .0155, .017, .0175, .0175, .017, .016, .014, .008, .005], m, 14)) for k in range(3)]


@cosa('naranja', grupo=FO)
def _(p, color='#ff8a0f'): p.e(.038, material(f'nar{color}', lambda n: pbr(n, color, .35, n.bump(n.ruido(n.coord('Object'), 260, 2), .7, .004), Subsurface__Weight=.2, Subsurface__Radius=(.02, .01, .003))), (0, 0, .037), (1, 1, .95), 36); p.y(.004, .003, .003, plastico('#4a7a2c'), (0, 0, .0735))


@cosa('sandia', grupo=FO)
def _(p): R = .15; N_ = 40; w = lambda r, a, x: (x, math.cos(a) * r, .0 + R - math.sin(a) * r); [p.pl([w(r0, a, x) for x in (-.022, .022) for r0 in (r, r2) for a in [i / N_ * math.pi for i in range(N_ + 1)]], [(k * 82 + i, k * 82 + i + 1, k * 82 + 41 + i + 1, k * 82 + 41 + i) for k in (0, 1) for i in range(N_)] + [(41 * o + i, 41 * o + i + 1, 82 + 41 * o + i + 1, 82 + 41 * o + i) for o in (0, 1) for i in range(N_)], m, suave=False) for r, r2, m in ((.0, .125, plastico('#ff3344', .3)), (.125, .138, plastico('#f4fbdc', .4)), (.138, .15, plastico('#2a7a2a', .3)))]; [p.c((.044, b - a, .003), m, (0, s * (a + b) / 2, R), r=0) for s in (-1, 1) for a, b, m in ((0, .125, plastico('#ff3344', .3)), (.125, .138, plastico('#f4fbdc', .4)), (.138, .15, plastico('#2a7a2a', .3)))]; r = random.Random(3); [p.e(.0045, negro(.2), w(q, a, s * .0225), (.4, .8, 1.3), 10) for s in (-1, 1) for q, a in [(r.uniform(.04, .11), r.uniform(.25, 2.9)) for _ in range(15)]]


@cosa('frutero', grupo=FO)
def _(p): p.k([(0, 0), (.06, 0), (.07, .01), (.15, .07), (.147, .07), (.065, .015), (0, .012)], mad('#8a5a34')); [p.sub(n, q, g, 1) for n, q, g in (('manzana', (.06, .02, .035), 0), ('manzana', (-.05, .06, .035), 2), ('naranja', (-.06, -.04, .035), 0), ('naranja', (.03, -.07, .035), 0), ('naranja', (.01, .02, .085), 0), ('platano', (.1, -.01, .095), .5))]


@cosa('helado', grupo=FO)
def _(p, colores=('#ff8fb8', '#fff3cf', '#7a4420')): p.k([(0, 0), (.004, .002), (.032, .12), (.029, .12)], material('cono', lambda n: pbr(n, '#d99a4a', .7, n.bump(n('TexBrick', Vector=n('Mapping', Vector=n.coord('Object'), Rotation=(0, .78, 0)).outputs[0], Scale=60).outputs[1], -1, .01)))); [p.e(.036 - i * .003, masa(c, c, .45), (0, 0, .135 + i * .045), seg=32) for i, c in enumerate(colores)]; p.e(.011, plastico('#e8102a', .1), (0, 0, .268)); p.tubo([(0, 0, .275), (.006, 0, .3)], .001, plastico('#4a7a2c'), 6)


@cosa('dona', grupo=FO)
def _(p, color='#ff7ab0'): p.t(.036, .0195, masa('#e0a050', '#c07a30'), (0, 0, .018), seg=56, esc=(1, 1, .9)); p.t(.036, .0195, plastico(color, .15), (0, 0, .0215), seg=56, esc=(1.005, 1.005, .85)); r = random.Random(5); [p.y(.0012, .0012, .007, plastico(r.choice(('#ffffff', '#ffd23f', '#3f9fff', '#5fd06a')), .3), (math.cos(a) * R, math.sin(a) * R, .0385 - (R - .036) ** 2 * 26), (1.571, 0, r.random() * 3), 8) for a, R in [(r.random() * 6.28, r.uniform(.025, .047)) for _ in range(60)]]


@cosa('refresco', 'soda', grupo=FO)
def _(p, color='#e8102a'): p.k([(0, .004), (.024, 0), (.032, .012), (.032, .108), (.026, .12), (.024, .12), (.023, .117), (0, .117)], material(f'lata{color}', lambda n: pbr(n, n.mezcla(n.math('GREATER_THAN', n.math('SINE', n.math('ADD', n.math('MULTIPLY', n('SeparateXYZ', n.coord('Object')).outputs[2], 75), n.math('MULTIPLY', n('SeparateXYZ', n.coord('Object')).outputs[0], 60))), .78), rgb(color), (1, 1, 1, 1)), .22, Metallic=.75, Coat__Weight=.6)), seg=48); p.y(.0225, .0225, .002, cromo(), (0, 0, .118)); p.b((.012, .02, .002), cromo(), (0, .002, .1205), n=.6)


@cosa('palomitas', grupo=FO)
def _(p): N_ = 24; p.pl([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((.05, 0), (.075, .17)) for a in [i / N_ * math.tau for i in range(N_)]], [(i, (i + 1) % N_, N_ + (i + 1) % N_, N_ + i) for i in range(N_)], material('bote', lambda n: pbr(n, n.mezcla(n.math('GREATER_THAN', n.math('SINE', n.math('MULTIPLY', n.math('ARCTAN2', n('SeparateXYZ', n.coord('Object')).outputs[1], n('SeparateXYZ', n.coord('Object')).outputs[0]), 12)), 0), (.95, .95, .92, 1), rgb('#e8172a')), .5)), .002, True); r = random.Random(6); m = masa('#fff6d9', '#ffd97a', .8); [p.e(r.uniform(.007, .012), m, (math.cos(a) * d * .075, math.sin(a) * d * .075, .165 + (1 - d * d) * .05 + r.uniform(-.006, .01)), [r.uniform(.7, 1.2) for _ in range(3)], 8) for a, d in [(r.random() * 6.28, math.sqrt(r.random())) for _ in range(230)]]


# ---------- transporte ----------
def llanta(p, pos, R=.34, w=.16, rin='#c8ccd2', radios=10):
    x, y, z = pos; p.t(R - w * .42, w * .42, material('caucho', lambda n: pbr(n, '#141416', .75, n.bump(n.ruido(n.coord('Object'), 60, 3), .4, .01))), pos, (0, 1.571, 0), 56, (1, 1, 1.15)); m = metal(rin, .2); p.t(R - w * .85, w * .12, m, pos, (0, 1.571, 0)); p.y(R * .16, R * .16, w * .8, m, pos, (0, 1.571, 0)); [p.tubo([(x, y, z), (x, y + math.cos(a) * (R - w * .85), z + math.sin(a) * (R - w * .85))], .004 if radios > 14 else .02, m, 6) for a in [i / radios * math.tau for i in range(radios)]]


@cosa('bicicleta', 'bici', grupo=TR)
def _(p, color='#ff2f3a'):
    c = plastico(color, .12); n = negro(.4); [llanta(p, (0, y, .34), .34, .05, '#d8dce2', 28) for y in (-.52, .52)]; S, B, H = (0, .2, .78), (0, .1, .3), (0, -.36, .8); [p.tubo(q, r, c) for q, r in (([S, B], .017), ([S, (0, -.35, .76)], .016), ([B, (0, -.39, .68)], .02))]; [p.tubo([(s * .03, .52, .34), q], .009, c) for s in (-1, 1) for q in (S, B)]; [p.tubo([(s * .035, -.52, .34), (s * .035, -.41, .66), (0, -.38, .72)], .011, c) for s in (-1, 1)]; p.tubo([(0, -.38, .7), (0, -.33, .92)], .014, cromo()); p.tubo([(-.27, -.27, .97), (-.2, -.33, .95), (0, -.35, .93), (.2, -.33, .95), (.27, -.27, .97)], .011, cromo()); [p.tubo([(s * .29, -.25, .975), (s * .2, -.32, .95)], .016, n) for s in (-1, 1)]; p.tubo([S, (0, .23, .88)], .013, cromo()); p.b((.15, .27, .06), tel('#17181c', 'cuero'), (0, .22, .91), n=.7); p.t(.09, .006, cromo(), (.05, .1, .3), (0, 1.571, 0)); [p.tubo([(s * .05, .1, .3), (s * .08, .1 + s * .1, .3 - s * .12), (s * .15, .1 + s * .1, .3 - s * .12)], .01, cromo()) for s in (-1, 1)]; [p.tubo([(.05, .1, .3 + e * .09), (.05, .52, .34 + e * .035)], .004, n) for e in (-1, 1)]


@cosa('moto', 'motocicleta', grupo=TR)
def _(p, color='#ff5a00'):
    from objetos import pintura; c = pintura(color); n = negro(.4); K = cromo(); [llanta(p, (0, y, .32), .32, w, '#2a2c32', 7) for y, w in ((-.72, .13), (.7, .19))]; o = fundir([('o', (0, -.12, .83), (.16, .3, .15), (.15, 0, 0)), ('o', (0, -.42, .72), (.17, .22, .2)), ('h', [((0, .2, .76), .13), ((0, .62, .92), .09), ((0, .85, 1.0), .03)])], .014, 6); o.data.materials.append(c); o.parent = p.g
    p.b((.27, .55, .1), tel('#141518', 'cuero'), (0, .34, .89), (.14, 0, 0), .55); p.b((.3, .5, .36), metal('#4a4d54', .35), (0, -.02, .5), n=.4); [p.t(.14, .012, metal('#8a8f98', .3), (.0, y, .5 + z), (0, 1.571, 0)) for y, z in ((-.12, .05), (.1, -.03))]
    for s in (-1, 1): p.tubo([(s * .09, -.72, .32), (s * .09, -.5, .95)], .024, metal('#d9a53a', .2)); p.tubo([(s * .07, .7, .32), (s * .09, .12, .5)], .028, n); p.tubo([(s * .07, -.46, .98), (s * .24, -.44, 1.04), (s * .36, -.34, 1.02)], .014, n); p.tubo([(s * .34, -.36, 1.03), (s * .24, -.44, 1.04)], .02, n); p.tubo([(s * .2, -.46, 1.04), (s * .27, -.5, 1.2)], .006, n); p.b((.12, .02, .07), K, (s * .29, -.5, 1.23), n=.6)
    p.tubo([(.1, -.2, .4), (.13, -.1, .24), (.16, .3, .28), (.18, .8, .46)], [.03, .035, .05, .055], K); p.e(.1, K, (0, -.6, .86), (1, .7, 1)); p.e(.085, luz('#fff6dc', 5), (0, -.635, .86), (1, .5, 1)); p.b((.14, .03, .05), luz('#ff1a1a', 4), (0, .86, 1.0), n=.6); p.pl([(-.14, -.55, .98), (.14, -.55, .98), (.09, -.42, 1.2), (-.09, -.42, 1.2)], [(0, 1, 2, 3)], claro('#5a6a80', .3), .004); p.tubo([(-.08, .1, .3), (-.25, .15, .02)], .012, n)


def ventanas(p, L, z, h, w, x, m, y0=0, gap=.12): n = int(L // (w + gap)); [p.c((.02, w, h), m, (s * x, y0 - L / 2 + (i + .5) * L / n, z), r=.05) for i in range(n) for s in (-1, 1)]


@cosa('autobus', 'camion_escolar', grupo=TR)
def _(p, color='#ffb300', texto='ESCUELA'):
    from objetos import pintura, cristal; c, v = pintura(color), cristal(); n = negro(.4); p.b((2.4, 8.4, 2.35), c, (0, .4, 1.75), n=.13); p.b((2.1, 1.5, 1.2), c, (0, -4.3, 1.1), n=.3); p.c((2.05, .03, 1.0), v, (0, -3.81, 2.25), r=.1); ventanas(p, 7.4, 2.2, .75, .95, 1.2, v, .55); [p.c((.03, 8.2, .06), n, (s * 1.2, .4, z), r=.01) for s in (-1, 1) for z in (1.62, 1.3, .95)]; [llanta(p, (s * 1.0, y, .5), .5, .3, '#e8eaee', 8) for s in (-1, 1) for y in (-3.8, 2.9)]; p.c((1.3, .05, .5), n, (0, -5.03, 1.05), r=.03); [p.c((1.2, .03, .03), cromo(), (0, -5.06, .88 + i * .085), r=.01) for i in range(5)]
    for s in (-1, 1): p.e(.15, cromo(), (s * .82, -4.95, 1.1), (1, .5, 1)); p.e(.125, luz('#fff6dc', 5), (s * .82, -5.0, 1.1), (1, .5, 1)); p.e(.09, luz('#ff7a1a', 3), (s * .85, -3.8, 2.82), (1, .5, 1)); p.tubo([(s * 1.1, -3.9, 2.0), (s * 1.4, -4.2, 2.1)], .02, n); p.b((.06, .25, .4), n, (s * 1.42, -4.2, 2.05), n=.4)
    p.c((2.4, .25, .28), n, (0, -5.0, .55), r=.05); p.letra(texto, n, (0, -3.83, 2.86), .26, prof=.01)


@cosa('camion', 'trailer', grupo=TR)
def _(p, color='#1f6fd9'):
    from objetos import pintura, cristal; c, v = pintura(color), cristal(); K, n = cromo(), negro(.4); p.b((2.4, 2.2, 2.3), c, (0, -3.2, 2.0), n=.2); p.c((2.1, .04, .95), v, (0, -4.28, 2.5), (-.06, 0, 0), .08); [p.c((.03, 1.1, .8), v, (s * 1.2, -3.4, 2.45), r=.06) for s in (-1, 1)]; p.c((1.6, .06, .9), n, (0, -4.31, 1.45), r=.05); [p.c((1.5, .05, .04), K, (0, -4.35, 1.1 + i * .12), r=.01) for i in range(7)]; p.c((2.4, .3, .4), K, (0, -4.3, .65), r=.08); p.c((2.5, 7.6, 2.7), plastico('#f4f5f7', .3), (0, 1.9, 2.45), r=.05); [p.c((.02, .05, 2.6), plastico('#d8dce2', .3), (s * 1.26, -1.7 + i * .6, 2.45), r=.01) for i in range(13) for s in (-1, 1)]; p.c((1.0, 9.4, .25), n, (0, .4, .92)); [llanta(p, (s * 1.02, y, .5), .5, .34, '#e8eaee', 8) for s in (-1, 1) for y in (-3.6, -1.2, 3.8, 4.9)]
    for s in (-1, 1): p.b((.36, .08, .2), luz('#fff6dc', 5), (s * .95, -4.34, 1.0), n=.5); p.tubo([(s * 1.05, -2.0, 1.0), (s * 1.05, -2.0, 3.7)], .07, K); p.b((.07, .2, .5), K, (s * 1.45, -4.1, 2.4), n=.4)


@cosa('tractor', grupo=TR)
def _(p, color='#2fa03a'):
    from objetos import pintura, cristal; c = pintura(color); n = negro(.45); a = '#ffc81f'; [llanta(p, (s * .8, .7, .75), .75, .42, a, 8) for s in (-1, 1)]; [llanta(p, (s * .62, -1.1, .42), .42, .26, a, 8) for s in (-1, 1)]; p.b((.75, 1.7, .7), c, (0, -.75, 1.05), n=.25); p.c((.62, .05, .55), n, (0, -1.6, 1.05), r=.05); [p.c((.55, .03, .03), metal('#8a8f98'), (0, -1.63, .85 + i * .1)) for i in range(5)]; p.c((.6, 1.4, .3), n, (0, .5, .7)); [p.b((.4, 1.1, .08), c, (s * .78, .62, 1.55), n=.4) for s in (-1, 1)]; [p.tubo([(s * .5, y, 1.1), (s * .46, y + (.05 if y > 0 else .12), 2.35)], .03, n) for s in (-1, 1) for y in (0, .95)]; p.b((1.25, 1.3, .1), c, (0, .52, 2.4), n=.25); p.b((.48, .45, .12), tel('#1a1a1c', 'cuero'), (0, .6, 1.15), n=.4); p.b((.48, .12, .5), tel('#1a1a1c', 'cuero'), (0, .84, 1.42), n=.4); p.t(.2, .02, n, (0, .12, 1.55), (.6, 0, 0)); p.tubo([(0, .1, 1.5), (0, -.05, 1.3)], .025, n); p.tubo([(.25, -.9, 1.3), (.25, -.9, 2.05)], .04, cromo()); [p.e(.09, luz('#fff6dc', 5), (s * .24, -1.6, 1.28), (1, .4, 1)) for s in (-1, 1)]


@cosa('avion', grupo=TR)
def _(p, color='#1f7ad9', volando=False):
    from objetos import cristal; w = plastico('#f8f9fb', .15); c = plastico(color, .15); K = metal('#c8ccd4', .22); z = 2.6
    p.k([(0, -11), (.5, -10.7), (1.05, -9.9), (1.55, -8.4), (1.75, -6.5), (1.75, 5), (1.6, 7.5), (1.1, 10), (.4, 12), (0, 12.2)], w, (0, 0, z), 56, (-1.571, 0, 0)) ; [p.c((.03, .22, .32), cristal(), (s * 1.735, -6 + i * .62, z + .38), r=.08) for i in range(21) for s in (-1, 1)]; [p.c((.02, 17, .16), c, (s * 1.752, -.5, z - .12), r=0) for s in (-1, 1)]; p.pl([(-.95, -9.35, z + .68), (.95, -9.35, z + .68), (.72, -8.75, z + 1.22), (-.72, -8.75, z + 1.22)], [(0, 1, 2, 3)], cristal(), .03)
    for s in (-1, 1): p.pl([(s * 1.3, -2.5, z - .9), (s * 1.3, 2.2, z - .9), (s * 11, 5.2, z + .3), (s * 11, 3.9, z + .3)], [(0, 1, 2, 3)], w, .22); p.pl([(s * 11, 3.9, z + .3), (s * 11, 5.2, z + .3), (s * 11.3, 5.5, z + 1.5), (s * 11.3, 5.0, z + 1.5)], [(0, 1, 2, 3)], c, .08); p.pl([(s * .5, 9, z + .5), (s * .5, 11, z + .5), (s * 4.2, 12, z + .8), (s * 4.2, 11, z + .8)], [(0, 1, 2, 3)], w, .14); p.k([(.62, -1.3), (.72, -1.1), (.74, 0), (.5, 1.5), (.35, 1.7), (.45, .5), (.6, -1)], w, (s * 4.3, -.3, z - 1.45), 40, (-1.571, 0, 0)); p.k([(0, -.4), (.2, 0), (.6, .1), (.6, .14)], K, (s * 4.3, -1.0, z - 1.45), 40, (-1.571, 0, 0)); [p.c((.05, .02, .56), K, (s * 4.3 + math.sin(a) * .32, -1.0, z - 1.45 + math.cos(a) * .32), (0, a, .3), 0) for a in [i / 18 * math.tau for i in range(18)]]; p.c((.1, 1.6, .6), w, (s * 4.3, .3, z - .8))
    p.pl([(0, 7.2, z + 1.4), (0, 11.2, z + 1.1), (0, 12.9, z + 5.4), (0, 11.4, z + 5.4)], [(0, 1, 2, 3)], c, .2)
    if not volando: [(p.tubo([(x, y, z - 1.4), (x, y, .45)], .09, K), [llanta(p, (x + e * .22, y, .42), .42, .26, '#c8ccd2', 8) for e in (-1, 1)]) for x, y in ((0, -8), (-1.6, 1.8), (1.6, 1.8))]


@cosa('helicoptero', grupo=TR)
def _(p, color='#e8202e', volando=False):
    from objetos import pintura, cristal; c = pintura(color); n = negro(.4); o = fundir([('o', (0, 0, 1.45), (.75, 1.5, .8)), ('h', [((0, .9, 1.75), .55), ((0, 2.2, 1.95), .2), ((0, 4.6, 2.15), .1)]), ('o', (0, .3, 2.25), (.35, .8, .25))], .04, 8); o.data.materials.append(c); o.parent = p.g; v = fundir([('o', (0, -.42, 1.55), (.7, 1.14, .69))], .035, 4); v.data.materials.append(cristal()); v.parent = p.g
    p.tubo([(0, .2, 2.4), (0, .2, 2.8)], .06, cromo()); [p.c((.24, 4.1, .03), n, (math.sin(a) * -2.05, .2 + math.cos(a) * 2.05, 2.8), (0, .05, a), .01) for a in (.4, 1.97, 3.54, 5.11)]; p.pl([(0, 4.1, 2.1), (0, 4.8, 2.1), (0, 5.2, 3.2), (0, 4.8, 3.2)], [(0, 1, 2, 3)], c, .08); [p.c((.02, .1, 1.1), n, (.14, 4.75, 2.45), (a, 0, 0), .005) for a in (.3, 1.87)]
    for s in (-1, 1): p.tubo([(s * .8, -1.6, .25), (s * .8, -1.3, .06), (s * .8, 1.3, .06)], .045, metal('#5a5f68')); [p.tubo([(s * .8, y, .06), (s * .45, y, .85)], .035, metal('#5a5f68')) for y in (-.7, .7)]


@cosa('cohete', grupo=TR)
def _(p, color='#ff3b2e', fuego=False):
    w = plastico('#f8f9fb', .15); c = plastico(color, .15); p.k([(.5, .8), (.62, 1.1), (.85, 2.2), (.92, 3.6), (.8, 5.2), (.62, 6.1)], w, seg=56); p.k([(.625, 6.08), (.42, 6.8), (.16, 7.4), (0, 7.65)], c, seg=56); p.k([(.86, 2.15), (.875, 2.3), (.866, 2.32)], c, seg=56); p.k([(.3, .45), (.55, .3), (.6, .3), (.5, .85), (.4, .85)], metal('#5a5f68', .3), seg=40); p.t(.36, .07, metal('#d9b25a', .2), (0, -.84, 4.5), (1.45, 0, 0)); p.e(.33, claro('#5fb8ff', .5), (0, -.8, 4.5), (1, .35, 1)); p.e(.32, plastico('#123a6a', .2), (0, -.74, 4.5), (1, .3, 1)); [p.pl([(0, -.7, 2.4), (0, -1.6, 1.1), (0, -1.7, .0), (0, -1.45, 0), (0, -.55, 1.0)], [(0, 1, 2, 3, 4)], c, .12, rot=(0, 0, a)) for a in (.785, 2.356, 3.927, 5.498)]
    if fuego: p.k([(.3, .35), (.5, -.3), (.32, -1.4), (0, -2.4)], luz('#ff8a1a', 9)); p.k([(.2, .35), (.28, -.2), (0, -1.4)], luz('#fff0b0', 20))


# ---------- edificios ----------
def ventana(p, x, y, z, w=1.1, h=1.4, giro=0, noche=False, marco='#ffffff', flores=False):
    from objetos import cristal; g = P(vacio('v', p.g, (x, y, z), (0, 0, giro))); m = plastico(marco, .4); g.c((w, .04, h), luz('#ffc870', 2.2) if noche else cristal('#2a4a60'), (0, .03, 0), r=0); [g.c(d, m, q, r=.01) for d, q in (((w + .16, .12, .09), (0, 0, h / 2)), ((w + .28, .24, .07), (0, -.05, -h / 2)), ((.08, .12, h), (-w / 2, 0, 0)), ((.08, .12, h), (w / 2, 0, 0)), ((.045, .07, h), (0, 0, 0)), ((w, .07, .045), (0, 0, h * .12)))]
    if flores: g.c((w, .22, .18), mad('#7a4a28'), (0, -.18, -h / 2 + .03)); r = random.Random(int(x * 9)); [g.sub('flor', (-w / 2 + .08 + i * .1, -.18 + r.uniform(-.06, .06), -h / 2 + .1), i, .7, color=r.choice(('#ff4f8a', '#ff3b2e', '#ffc21a')), tallo=.16) for i in range(int(w / .1))]


def teja(c, c2): return material(f'teja{c}', lambda n: pbr(n, n.mezcla(n('TexWhiteNoise', Vector=n('VectorMath', n('VectorMath', n.coord('Object'), (3.4, 2.6, 2.6), operation_='MULTIPLY').outputs[0], operation_='FLOOR').outputs[0]).outputs[0], rgb(c), rgb(c2)), .75))


def tejado(p, W, D, z, h, c='#a8432c', c2='#c8603c', ale=.45):
    """Dos aguas con tejas reales, una por una."""
    m = teja(c, c2); L = math.hypot(W / 2 + ale, h * (1 + ale * 2 / W)); an = math.atan2(h, W / 2); zz = z + h
    for s in (-1, 1):
        a = V3((s * math.cos(an), 0, -math.sin(an))); n = V3((s * math.sin(an), 0, math.cos(an))); vs, fs = [], []; F, C = int(L / .3), int((D + ale * 2) / .24)
        for i in range(F):
            for j in range(C):
                y = -(D / 2 + ale) + (j + .5) * (D + ale * 2) / C; b = len(vs)
                for t, up in ((0, .02), (.36, .06)):
                    for k in range(6): q = k / 5 * math.pi; vs.append(tuple(V3((0, y - math.cos(q) * .118, zz)) + a * (i * .3 + t) + n * (up + math.sin(q) * .055)))
                fs += [(b + k, b + k + 1, b + 7 + k, b + 6 + k) for k in range(5)]
        p.pl(vs, fs, m, .012, True); p.pl([tuple(V3((0, y, zz)) + a * t - n * .02) for y, t in ((-D / 2 - ale, 0), (D / 2 + ale, 0), (D / 2 + ale, L), (-D / 2 - ale, L))], [(0, 1, 2, 3)], mad('#6a4526'), .05)
    p.tubo([(0, -D / 2 - ale, zz + .06), (0, D / 2 + ale, zz + .06)], .11, m, 14)


def puerta(p, x, y, color='#8a3a1f', w=1.0, h=2.1, z=0): m = mad(color); K = metal('#d9b25a', .2); p.c((w + .2, .12, h + .12), blanco(.4), (x, y + .03, z + h / 2 + .03), r=.015); p.c((w, .08, h), m, (x, y - .02, z + h / 2), r=.01); [p.c((w * .36, .03, h * a), m, (x + s * w * .22, y - .065, z + h * b), r=.012) for s in (-1, 1) for a, b in ((.34, .24), (.4, .68))]; p.e(.035, K, (x + w * .4, y - .1, z + 1.0)); p.c((w + .7, .8, .14), muro('#b8b0a4'), (x, y - .4, z - .07))


@cosa('casa', grupo=ED)
def _(p, color='#f6ead2', techo='#a8432c', techo2='#c8603c', puerta_c='#1f6f8a', noche=False, garaje=True):
    """Casa de dos pisos con porche, garaje y jardín. ~10 x 8 m."""
    mu = muro(color); pi = material('piedra_casa', lambda n: pbr(n, n.mezcla(n('TexVoronoi', Vector=n.coord('Object'), Scale=3.2).outputs[1], rgb('#8a8078'), n.mezcla(n('TexVoronoi', Vector=n.coord('Object'), Scale=3.2).outputs[1], rgb('#b8a894'), rgb('#6f6860'))), .85, n.bump(n.math('MINIMUM', n('TexVoronoi', Vector=n.coord('Object'), Scale=3.2, feature_='DISTANCE_TO_EDGE').outputs[0], .12), 1, .3))); w = blanco(.4)
    p.c((6.6, 7, 5.8), mu, (-1.2, 0, 2.9), r=.02); p.c((6.7, 7.1, .8), pi, (-1.2, 0, .4), r=.02); g = P(vacio('t', p.g, (-1.2, 0, 0))); tejado(g, 6.6, 7, 5.8, 2.3, techo, techo2); [g.pl([(-3.3, y, 5.8), (3.3, y, 5.8), (0, y, 8.08)], [(0, 1, 2)], mu, .02) for y in (-3.49, 3.49)]
    [ventana(p, x, -3.5, 4.2, 1.2, 1.5, noche=noche, flores=True) for x in (-3.2, -1.2, .8)]; ventana(p, -3.2, -3.5, 1.75, 1.5, 1.5, noche=noche); p.t(.42, .06, w, (-1.2, -3.5, 6.6), (1.571, 0, 0)); p.y(.42, .42, .05, luz('#ffc870', 2) if noche else plastico('#2a4a60', .05), (-1.2, -3.49, 6.6), (1.571, 0, 0)); [ventana(p, 2.1, y, 4.2, 1.1, 1.4, 1.571, noche) for y in (-1.6, 1.6)]; [ventana(p, -4.5, y, z, 1.1, 1.4, -1.571, noche) for y in (-1.6, 1.6) for z in (1.8, 4.2)]; puerta(p, .6, -3.5, puerta_c, z=.15)
    p.c((3.4, 1.9, .16), muro('#c9c0b2'), (.4, -4.4, .06)); [p.c((.22, .22, 2.6), w, (x, -5.2, 1.4), r=.02) for x in (-1.1, 1.9)]; p.c((3.6, 2.1, .16), w, (.4, -4.4, 2.75), r=.03); p.pl([(-1.6, -5.6, 2.85), (2.4, -5.6, 2.85), (2.4, -3.5, 3.35), (-1.6, -3.5, 3.35)], [(0, 1, 2, 3)], teja(techo, techo2), .1); [p.sub('maceta', (x, -4.9, .14), i, .75, color='#c8603c') for i, x in enumerate((-.7, 1.55))]; p.sub('farol', (1.35, -3.6, 1.95), noche=noche)
    if garaje: p.c((3.8, 5.6, 3.0), mu, (4.0, .4, 1.5), r=.02); p.c((3.9, 5.7, .8), pi, (4.0, .4, .4), r=.02); h = P(vacio('t2', p.g, (4.0, .4, 0))); tejado(h, 3.8, 5.6, 3.0, 1.2, techo, techo2, .35); [h.pl([(-1.9, y, 3), (1.9, y, 3), (0, y, 4.18)], [(0, 1, 2)], mu, .02) for y in (-2.79, 2.79)]; p.c((2.9, .1, 2.4), w, (4.0, -2.42, 1.2)); [p.c((2.7, .06, .5), plastico('#e4e6e8', .35), (4.0, -2.47, .32 + i * .57), r=.03) for i in range(4)]; p.c((3.0, 3.6, .04), muro('#a8a49c'), (4.0, -4.3, .02), r=0)
    p.c((.9, .9, 2.4), mundos.m_ladrillo('#8a4030', '#a85a40'), (-3.3, 1.4, 7.4)); p.c((1.1, 1.1, .15), muro('#b8b0a4'), (-3.3, 1.4, 8.65))


@cosa('farol', grupo=ED)
def _(p, noche=False): n = negro(.4); p.c((.14, .04, .2), n); p.tubo([(0, 0, .05), (0, -.12, .16), (0, -.16, .08)], .01, n); p.c((.12, .12, .2), claro('#ffe8b0', .3), (0, -.16, -.05), r=.006); p.e(.035, luz('#ffd890', 25 if noche else 5), (0, -.16, -.05)); p.y(.1, .02, .07, n, (0, -.16, .085), seg=4, rot=(0, 0, .785)); noche and p.luz((0, -.25, -.05), 25)


@cosa('casa_blanca', 'casa_moderna', 'mansion', grupo=ED)
def _(p, noche=False):
    """Casa moderna blanca: volúmenes, madera, ventanales, alberca."""
    from objetos import cristal; w = muro('#fbfaf6', .5); m = mad('#a8683a'); n = negro(.35); v = luz('#ffcf8a', 1.6) if noche else cristal('#1f3a4a'); g = muro('#55585e')
    p.c((9, 7, 3.1), w, (0, 0, 1.55)); p.c((7.4, 7.6, 3.0), w, (-1.6, -.6, 4.75)); p.c((9.6, 7.8, .22), w, (0, -.3, 3.2)); p.c((7.8, 8.2, .2), g, (-1.6, -.6, 6.35)); p.c((2.0, 7.2, 6.9), g, (3.2, .4, 3.45))
    for x, z, a, h in ((-2.4, 1.6, 4.0, 2.6), (-2.6, 4.75, 4.6, 2.2)): y = -3.53 if z < 3 else -4.43; p.c((a, .04, h), v, (x, y, z), r=0); [p.c((.06, .1, h), n, (x - a / 2 + i * a / 4, y - .02, z), r=.005) for i in range(5)]; [p.c((a + .06, .1, .06), n, (x, y - .02, z + s * h / 2), r=.005) for s in (-1, 1)]
    [p.c((.09, .08, 2.9), m, (.75 + i * .15, -4.45, 4.75), r=.008) for i in range(9)]; p.c((1.2, .1, 2.5), m, (1.15, -3.54, 1.35), r=.01); p.c((.03, .08, 1.4), cromo(), (.72, -3.64, 1.35)); p.c((4.8, .03, .9), claro('#c8e8f0', .15), (-2.6, -5.35, 3.8), r=0); p.c((4.8, .05, .04), cromo(), (-2.6, -5.35, 4.26)); p.c((5.0, 1.2, .16), w, (-2.6, -4.9, 3.28)); p.c((.5, .04, 4.6), v, (3.2, -3.21, 3.6), r=0)
    p.c((9.5, 5, .12), mad('#b98a5a', .5), (-.6, -6.2, .06), r=.005); p.c((5.4, 2.5, .05), ceram('#7fe0ea'), (-2.2, -7.1, .115), r=0); p.c((5.3, 2.4, .02), material('alberca', lambda n: pbr(n, '#2fc4d8', .03, n.bump(n.ruido(n.coord('Object'), 3.5, 4), .25, .05), Coat__Weight=1.)), (-2.2, -7.1, .15), r=0); [p.sub('maceta', (x, -4.0, .12), i, 1.2, color='#3a3d42') for i, x in enumerate((.2, 2.0))]; [p.sub('silla_playa', (x, -5.2, .12), 3.14) for x in (-3.6, -2.4)]


@cosa('silla_playa', grupo=VA)
def _(p, color='#ffffff'): m = mad('#c99a63'); [p.tubo([(s * .3, -.7, .3), (s * .3, .35, .3), (s * .3, .85, .75)], .02, m) for s in (-1, 1)]; [p.tubo([(s * .3, y, .3), (s * .3, y, 0)], .02, m) for s in (-1, 1) for y in (-.6, .3)]; p.b((.58, 1.1, .09), tel(color), (0, -.16, .35), n=.25); p.b((.58, .75, .09), tel(color), (0, .62, .6), (.73, 0, 0), .25)


@cosa('escuela', grupo=ED)
def _(p, texto='ESCUELA', noche=False):
    l = mundos.m_ladrillo('#a84a34', '#c06a48'); w = blanco(.45); p.c((22, 9, 7.2), l, (0, 0, 3.6)); p.c((22.4, 9.4, .5), w, (0, 0, 7.3)); p.c((22.2, 9.2, .22), w, (0, 0, 3.6)); [ventana(p, x, -4.5, z, 1.7, 1.8, noche=noche) for z in (1.9, 5.4) for x in (-9.5, -7.2, -4.9, 4.9, 7.2, 9.5)]; p.c((6.4, 1.6, 8), l, (0, -4.9, 4)); p.c((6.8, 2, .4), w, (0, -4.9, 8.1)); p.pl([(-3.4, -5.9, 8.3), (3.4, -5.9, 8.3), (0, -5.9, 9.9)], [(0, 1, 2)], w, 2.0); p.sub('reloj', (0, -6.06, 8.95), esc=2.4); [ventana(p, x, -5.7, 6.3, 1.3, 1.6, noche=noche) for x in (-1.9, 0, 1.9)]; [p.y(.22, .22, 3.6, w, (x, -7.2, 2.0), seg=28) for x in (-2.6, -1, 1, 2.6)]; p.c((6.8, 2.2, .4), w, (0, -6.7, 4.0)); p.c((4.6, .1, .8), plastico('#1f3a5a', .3), (0, -5.75, 4.85)); p.letra(texto, metal('#ffd27a', .2), (0, -5.83, 4.62), .55, prof=.03); [puerta(p, x, -5.7, '#1f4a7a', 1.1, 2.6, .5) for x in (-.6, .6)]; [p.c((7.4 - i * .3, 3.4 - i * .5, .17), muro('#c9c0b2'), (0, -7.0, .08 + i * .16)) for i in range(3)]


@cosa('granero', 'granja', grupo=ED)
def _(p, color='#b0281e'):
    m = material(f'tabla{color}', lambda n: pbr(n, n.mezcla(n('TexWhiteNoise', Vector=n('CombineXYZ', n.math('FLOOR', n.math('MULTIPLY', n.math('ADD', n('SeparateXYZ', n.coord('Object')).outputs[0], n('SeparateXYZ', n.coord('Object')).outputs[1]), 5)), 0.)).outputs[0], rgb(color), n.mezcla(.35, rgb(color), rgb('#3a120c'))), .8, n.bump(n.math('LESS_THAN', n.math('FRACT', n.math('MULTIPLY', n.math('ADD', n('SeparateXYZ', n.coord('Object')).outputs[0], n('SeparateXYZ', n.coord('Object')).outputs[1]), 5)), .07), -1, .04))); w = blanco(.5); p.c((8, 11, 4.4), m, (0, 0, 2.2)); q = [(-4, 4.4), (-3, 6.4), (0, 7.8), (3, 6.4), (4, 4.4)]; [p.pl([(x, y, z) for x, z in q], [(0, 1, 2, 3, 4)], m, .02) for y in (-5.5, 5.5)]; t = material('lamina', lambda n: pbr(n, n.mezcla(n.ruido(n.coord('Object'), 1.5, 6), rgb('#7a8088'), rgb('#a8adb4')), .4, n.bump(n.math('SINE', n.math('MULTIPLY', n('SeparateXYZ', n.coord('Object')).outputs[1], 24)), .6, .05), Metallic=.6)); e = [(-4.3, 4.1), (-3.1, 6.55), (0, 8), (3.1, 6.55), (4.3, 4.1)]
    [p.pl([(a[0], -6, a[1]), (b[0], -6, b[1]), (b[0], 6, b[1]), (a[0], 6, a[1])], [(0, 1, 2, 3)], t, .08) for a, b in zip(e, e[1:])]
    for s in (-1, 1): p.c((1.7, .1, 3.3), m, (s * .88, -5.56, 1.65)); [p.c(d, w, (s * .88 + x, -5.63, z), rot, .01) for d, x, z, rot in (((1.7, .06, .16), 0, .1, (0, 0, 0)), ((1.7, .06, .16), 0, 3.2, (0, 0, 0)), ((.16, .06, 3.3), -.77, 1.65, (0, 0, 0)), ((.16, .06, 3.3), .77, 1.65, (0, 0, 0)), ((.16, .05, 3.4), 0, 1.65, (0, .46, 0)), ((.16, .05, 3.4), 0, 1.65, (0, -.46, 0)))]; p.c((.2, .08, 4.4), w, (s * 3.95, -5.52, 2.2))
    [p.c(d, w, (0, -5.56, z), r=.01) for d, z in (((1.5, .1, .14), 5.0), ((1.5, .1, .14), 6.4))]; [p.c((.14, .1, 1.5), w, (x, -5.56, 5.7)) for x in (-.7, .7)]; p.c((1.3, .06, 1.3), negro(.8), (0, -5.52, 5.7)); r = random.Random(1); [p.sub('paja', (x, y, 0), g) for x, y, g in ((-3.0, -6.6, .1), (-1.9, -6.8, -.2)) ]


@cosa('paja', grupo=ED)
def _(p): m = material('paja', lambda n: pbr(n, n.mezcla(n.ruido(n('Mapping', Vector=n.coord('Object'), Scale=(4, 30, 30)).outputs[0], 6, 5), rgb('#a87a24'), rgb('#f0cc62')), .95, n.bump(n.ruido(n('Mapping', Vector=n.coord('Object'), Scale=(3, 30, 30)).outputs[0], 7, 4), 1, .04))); p.b((1.0, .55, .5), m, (0, 0, .25), n=.13); [p.c((.012, .565, .515), mad('#6a4a20'), (x, 0, .25), r=.004) for x in (-.25, .25)]; r = random.Random(2); tubos([[(V3((r.uniform(-.5, .5), r.uniform(-.28, .28), r.uniform(0, .5))), .0022), (V3((r.uniform(-.56, .56), r.uniform(-.34, .34), r.uniform(0, .56))), .0014)] for _ in range(500)], m, padre=p.g, seg=3)


@cosa('rascacielos', 'edificio', grupo=ED)
def _(p, pisos=24, color='#2a5a7a', noche=False):
    from objetos import cristal; h = pisos * 3.3; v = cristal('#1f4a66') if not noche else mundos.m_vidrio_edificio(True, 3); m = metal('#c8ccd4', .3); p.c((16, 16, h), v, (0, 0, h / 2 + 5), r=.05); [p.c((16.3, 16.3, .35), m, (0, 0, 5 + i * 3.3), r=.03) for i in range(pisos + 1)]; [p.c((.22, 16.34, h) if e else (16.34, .22, h), m, ((x, 0, h / 2 + 5) if e else (0, x, h / 2 + 5)), r=.02) for e in (0, 1) for x in [-8 + i * 2 for i in range(9)]]; p.c((14, 14, 5), luz('#ffd9a0', 1.2) if noche else cristal('#3a5a66'), (0, 0, 2.5)); [p.c((.9, .9, 5), muro('#d8d4cc'), (x, y, 2.5)) for x in (-7.4, -2.5, 2.5, 7.4) for y in (-7.4, 7.4)]; p.c((7, 3.4, .3), m, (0, -8.6, 3.6)); p.c((8, 8, 4), m, (0, 0, h + 7)); p.tubo([(0, 0, h + 8), (0, 0, h + 20)], [.3, .05], m); p.e(.3, luz('#ff2020', 20), (0, 0, h + 20))


@cosa('tienda', grupo=ED)
def _(p, texto='LA TIENDITA', color='#ffd98a', toldo=('#e8202e', '#ffffff'), noche=False):
    from objetos import cristal; p.c((7, 6, 4.4), muro(color), (0, 0, 2.2)); p.c((7.3, 6.3, .3), blanco(.4), (0, 0, 4.45)); puerta(p, 2.3, -3.0, '#1f6f4a'); p.c((3.9, .06, 2.0), claro('#bfe0ea', .2), (-1.1, -3.05, 1.7), r=0); p.c((3.9, .05, 2.0), luz('#ffd9a0', .8) if noche else plastico('#5a4030', .7), (-1.1, -2.7, 1.7), r=0); [p.c(d, mad('#1f6f4a'), q) for d, q in (((4.1, .14, .1), (-1.1, -3.05, 2.72)), ((4.1, .3, .1), (-1.1, -3.1, .68)), ((.1, .14, 2.1), (-3.1, -3.05, 1.7)), ((.1, .14, 2.1), (.9, -3.05, 1.7)))]; n = 14
    for i in range(n): x = -3.4 + i * 6.8 / n; w = 6.8 / n; p.pl([(x, -3.0, 3.25), (x + w, -3.0, 3.25), (x + w, -4.3, 2.75), (x, -4.3, 2.75), (x, -4.33, 2.5), (x + w / 2, -4.33, 2.42), (x + w, -4.33, 2.5)], [(0, 1, 2, 3), (3, 2, 6, 5, 4)], tel(toldo[i % 2], 'liso'), .012)
    p.c((5.4, .14, .75), mad('#5a3420'), (0, -3.06, 3.8)); p.letra(texto, plastico('#fff3cf', .4), (0, -3.16, 3.62), .48, prof=.03); C = ['manzana', 'naranja', 'naranja', 'manzana']; [(p.c((.85, .6, .28), mad('#b98a5a'), (-2.4 + i * .95, -3.6, .45), (.25, 0, 0)), [p.sub(C[i], (-2.4 + i * .95 - .34 + a * .097, -3.83 + b * .1, .53 + b * .027), a * b, 1.25) for a in range(8) for b in range(5)]) for i in range(4)]; p.c((3.9, .4, .3), mad('#8a5a34'), (-.98, -3.55, .15))


@cosa('iglesia', grupo=ED)
def _(p, color='#fbf6ea'): w = muro(color); p.c((7, 13, 6), w, (0, 0, 3)); tejado(p, 7, 13, 6, 3); [p.pl([(-3.5, y, 6), (3.5, y, 6), (0, y, 8.95)], [(0, 1, 2)], w, .02) for y in (-6.49, 6.49)]; p.c((3, 3, 11), w, (0, -6.8, 5.5)); [p.c((3.3, 3.3, .3), blanco(.4), (0, -6.8, z)) for z in (7.4, 11)]; p.y(2.3, .05, 4, teja('#a8432c', '#c8603c'), (0, -6.8, 13.1), (0, 0, .785), 4); p.tubo([(0, -6.8, 15), (0, -6.8, 16.6)], .07, oro_()); p.tubo([(-.45, -6.8, 16.1), (.45, -6.8, 16.1)], .07, oro_()); p.k([(.05, 1), (.35, .85), (.45, .3), (.65, 0)], oro_(), (0, -8.2, 8.6)); puerta(p, 0, -8.32, '#6a3a1c', 1.7, 3.0); [ventana(p, s * 3.5, y, 3.2, .9, 2.6, s * 1.571) for s in (-1, 1) for y in (-4, -1, 2, 5)]


# ---------- varios ----------
@cosa('balon', 'pelota', grupo=VA)
def _(p, r=.11):
    f = (1 + 5 ** .5) / 2; V = [V3(v).normalized() for a, b in ((1, f), (-1, f), (1, -f), (-1, -f)) for v in ((0, a, b), (a, b, 0), (b, 0, a))]; me = bpy.data.meshes.new('b'); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=6, radius=r); w, n = plastico('#fbfbf9', .28), plastico('#121316', .28); me.materials.append(w); me.materials.append(n)
    E = [(V[i] + V[j]).normalized() for i in range(12) for j in range(i) if (V[i] - V[j]).length < 1.1]
    for v in b.verts:
        d = v.co.normalized(); s = sorted((d.dot(q) for q in V), reverse=True); k = min(abs(s[0] - .9435) * 1.6, abs(s[0] - s[1]) * .9 if s[0] < .9435 else 1); v.co *= 1 - .022 * math.exp(-(k / .012) ** 2)
    for q in b.faces: q.smooth = True; q.material_index = int(max(q.calc_center_median().normalized().dot(z) for z in V) > .9435)
    b.to_mesh(me); b.free(); o = objeto('balon', me); o.parent = p.g; o.location.z = r


@cosa('balon_basket', grupo=VA)
def _(p, r=.12): p.e(r, material('basket', lambda n: pbr(n, '#d9601a', .6, n.bump(n('TexVoronoi', Vector=n.coord('Object'), Scale=150).outputs[0], .5, .003))), (0, 0, r), seg=48); [p.t(r, .0025, negro(.6), (0, 0, r), q, 64) for q in ((0, 0, 0), (1.571, 0, 0), (0, 1.571, 0))]


@cosa('guitarra', grupo=VA)
def _(p, color='#c8762a'): o = fundir([('o', (0, 0, .22), (.2, .05, .2)), ('o', (0, 0, .47), (.15, .05, .15)), ('o', (0, 0, .35), (.12, .05, .15))], .01, 5); [setattr(v.co, 'y', max(-.045, min(.045, v.co.y * 2))) for v in o.data.vertices]; o.data.materials.append(mundos.m_madera(color)); o.parent = p.g; p.y(.048, .048, .004, negro(.7), (0, -.046, .42), (1.571, 0, 0)); p.t(.053, .004, mad('#3a1f10'), (0, -.046, .42), (1.571, 0, 0)); p.c((.055, .025, .55), mad('#3a1f10'), (0, -.045, .8)); p.c((.08, .02, .16), mad('#5a3018'), (0, -.03, 1.13), (-.15, 0, 0)); p.c((.14, .014, .025), mad('#3a1f10'), (0, -.05, .18)); [p.tubo([((i - 2.5) * .0085, -.06, .18), ((i - 2.5) * .007, -.061, 1.07)], .0007, cromo(), 4) for i in range(6)]; [p.c((.05, .003, .003), cromo(), (0, -.059, 1.05 - .55 * (1 - .5 ** (i / 7))), r=0) for i in range(14)]; [p.y(.007, .007, .02, cromo(), (s * .05, -.02, 1.08 + i * .045), (0, 1.571, 0)) for s in (-1, 1) for i in range(3)]


@cosa('robot', grupo=VA)
def _(p, color='#f4f6f8', luces='#2fd8ff'):
    b = plastico(color, .18); n = negro(.35); L = luz(luces, 10); p.b((.42, .32, .46), b, (0, 0, .72), n=.45); p.b((.44, .36, .34), b, (0, 0, 1.17), n=.45); p.b((.36, .06, .22), negro(.06), (0, -.165, 1.17), n=.45); [p.e(.035, L, (s * .085, -.196, 1.18), (1, .3, 1.3)) for s in (-1, 1)]; p.tubo([(-.04, -.197, 1.11), (0, -.199, 1.1), (.04, -.197, 1.11)], .005, L); p.y(.06, .06, .08, n, (0, 0, .97)); p.e(.05, L, (0, -.155, .78), (1, .3, 1)); p.t(.055, .008, cromo(), (0, -.158, .78), (1.571, 0, 0)); p.tubo([(0, 0, 1.33), (0, 0, 1.45)], .006, cromo()); p.e(.025, L, (0, 0, 1.46))
    for s in (-1, 1): p.e(.06, n, (s * .24, 0, .87)); p.tubo([(s * .25, 0, .86), (s * .34, 0, .68), (s * .31, -.1, .52)], [.042, .038, .045], b); p.e(.055, n, (s * .31, -.11, .49)); p.tubo([(s * .11, 0, .52), (s * .12, 0, .3), (s * .12, 0, .12)], [.055, .045, .06], b); p.b((.15, .24, .1), n, (s * .12, -.03, .05), n=.45); p.e(.05, n, (s * .12, 0, .3)); p.y(.05, .05, .03, L, (s * .225, 0, 1.17), (0, 1.571, 0))


@cosa('maleta', grupo=VA)
def _(p, color='#1f9f9a'): c = plastico(color, .3); p.b((.44, .25, .62), c, (0, 0, .38), n=.2); [p.c((.012, .254, .55), c, (x, 0, .38), r=.005) for x in (-.15, -.09, -.03, .03, .09, .15)]; [p.tubo([(s * .1, .09, .66), (s * .1, .09, 1.0)], .008, cromo()) for s in (-1, 1)]; p.b((.25, .035, .035), negro(), (0, .09, 1.01), n=.6); [p.e(.03, negro(), (s * .17, t * .08, .03)) for s in (-1, 1) for t in (-1, 1)]


@cosa('paraguas', grupo=VA)
def _(p, color='#ff2f5a', color2='#ffffff'): N_ = 8; [p.pl([tuple(V3((math.cos(a) * math.sin(u) * .6, math.sin(a) * math.sin(u) * .6, .62 + math.cos(u) * .42))) for u in [k / 6 * 1.35 for k in range(7)] for a in [(i + j / 4) / N_ * math.tau for j in range(5)]], [(k * 5 + j, k * 5 + j + 1, k * 5 + j + 6, k * 5 + j + 5) for k in range(6) for j in range(4)], tel((color, color2)[i % 2], 'liso'), .002, True) for i in range(N_)]; p.tubo([(0, 0, 1.1), (0, 0, .1), (.03, 0, .04), (.07, 0, .04), (.09, 0, .09)], .009, mad('#6a3a1c'))


@cosa('globos', grupo=VA)
def _(p, colores=('#ff2f4a', '#ffc21a', '#2f9fff', '#5fd06a', '#b04fff')):
    for i, c in enumerate(colores): a = i * 2.4; x, y, z = math.cos(a) * .2, math.sin(a) * .2, 1.5 + (i % 3) * .2; p.k([(0, -.17), (.05, -.13), (.115, -.02), (.12, .05), (.08, .125), (0, .15)], material(f'globo{c}', lambda n, c=c: pbr(n, c, .08, Coat__Weight=1., Subsurface__Weight=.4, Subsurface__Radius=(.1, .05, .05))), (x, y, z)); p.tubo([(x, y, z - .17), (x * .5, y * .5, z * .55), (0, 0, .4)], .0012, blanco(), 5)


@cosa('oso_peluche', 'peluche', grupo=VA)
def _(p, color='#b9783f'): o = fundir([('o', (0, 0, .15), (.12, .1, .13)), ('o', (0, -.01, .32), (.1, .09, .09))] + [z for s in (-1, 1) for z in (('o', (s * .08, 0, .395), (.036, .025, .036)), ('h', [((s * .09, -.02, .22), .04), ((s * .17, -.06, .15), .042)]), ('h', [((s * .07, -.05, .06), .05), ((s * .1, -.17, .055), .052)]))] + [('o', (0, -.09, .3), (.045, .035, .035))], .009, 4); pintar(o, lambda v: '#f0d4a8' if (v.y < -.1 and .26 < v.z < .34) or v.y < -.205 else color); o.data.materials.append(m_piel_animal()); o.parent = p.g; pelaje(o, 40000, .011, .0005, libre=[((s * .038, -.093, .345), .015) for s in (-1, 1)] + [((0, -.128, .315), .02)]); [p.e(.012, negro(.05), (s * .038, -.093, .345)) for s in (-1, 1)]; p.e(.015, negro(.1), (0, -.128, .315), (1.2, .7, .8)); [p.b((.06, .02, .045), tel('#e8202e'), (s * .035, -.1, .235), (0, s * .3, 0), .7) for s in (-1, 1)]


@cosa('corona', grupo=VA)
def _(p): N_ = 60; o = oro_(); p.pl([(math.cos(i / N_ * 6.283) * r, math.sin(i / N_ * 6.283) * r, z + (.055 * abs(((i / N_ * 6) % 1) - .5) * 2 if k else 0)) for k, (r, z) in enumerate(((.09, 0), (.1, .05))) for i in range(N_)], [(i, (i + 1) % N_, N_ + (i + 1) % N_, N_ + i) for i in range(N_)], o, .005); p.t(.091, .008, o, (0, 0, .008)); [(p.e(.011, o, (math.cos(a) * .102, math.sin(a) * .102, .112)), p.e(.012, vidrio(('#ff1f3a', '#2f6fff')[i % 2], .02), (math.cos(a + .52) * .098, math.sin(a + .52) * .098, .03))) for i, a in enumerate([i / 6 * math.tau for i in range(6)])]


@cosa('espada', grupo=VA)
def _(p, color='#1f3aa0'): m = metal('#e8edf4', .1); p.pl([(-.045, 0, .22), (0, -.01, .22), (.045, 0, .22), (0, .01, .22), (-.036, 0, .95), (0, -.008, .95), (.036, 0, .95), (0, .006, .95), (0, 0, 1.06)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], m); p.tubo([(-.12, 0, .225), (0, 0, .2), (.12, 0, .225)], [.012, .018, .012], oro_()); p.y(.014, .014, .16, tel(color, 'cuero'), (0, 0, .115)); p.e(.024, oro_(), (0, 0, .025)); p.e(.014, vidrio('#ff1f3a', .02), (0, -.018, .2))


@cosa('pocion', grupo=VA)
def _(p, color='#b04fff'): p.k([(0, 0), (.05, 0), (.075, .03), (.075, .07), (.04, .11), (.02, .12), (.02, .16), (.026, .165), (.017, .165), (.016, .12), (.036, .107), (.071, .07), (.071, .032), (0, .005)], claro()); p.k([(0, .006), (.05, .006), (.07, .034), (.07, .062), (0, .062)], material(f'poc{color}', lambda n: pbr(n, color, .1, Emission__Color=rgb(color), Emission__Strength=1.6))); p.y(.018, .015, .035, mad('#c99a63'), (0, 0, .172)); r = random.Random(3); [p.e(r.uniform(.002, .005), luz(color, 6), (r.uniform(-.04, .04), r.uniform(-.04, .04), r.uniform(.05, .1)), seg=10) for _ in range(20)]


@cosa('semaforo', grupo=VA)
def _(p, encendido='verde'): n = plastico('#22262c', .4); p.tubo([(0, 0, 0), (0, 0, 3.2)], .055, n); p.y(.16, .13, .2, n, (0, 0, .1)); p.c((.34, .24, .95), n, (0, -.05, 3.2), r=.04); [(p.e(.115, luz(c, 14) if k == encendido else plastico(c, .2), (0, -.17, z), (1, .35, 1)), p.t(.125, .014, n, (0, -.2, z), (1.571, 0, 0))) for k, c, z in (('rojo', '#ff1f1f', 3.5), ('amarillo', '#ffb400', 3.2), ('verde', '#1fd84f', 2.9))]


@cosa('banca', grupo=VA)
def _(p): m = mad('#a86a34'); n = negro(.45); [p.c((1.7, .09, .035), m, (0, -.18 + i * .11, .45)) for i in range(4)]; [p.c((1.7, .03, .09), m, (0, .24 + i * .025, .6 + i * .12), (-.2, 0, 0)) for i in range(3)]; [p.tubo([(s * .7, -.22, 0), (s * .7, -.2, .42), (s * .7, .2, .42), (s * .7, .32, .92)], .022, n) for s in (-1, 1)]; [p.tubo([(s * .7, .2, .42), (s * .7, .26, 0)], .022, n) for s in (-1, 1)]


@cosa('fogata', grupo=VA)
def _(p): [p.sub('roca', (math.cos(a) * .5, math.sin(a) * .5, 0), a * 3, .22, semilla=i) for i, a in enumerate([i / 10 * math.tau for i in range(10)])]; [p.y(.05, .055, .75, mundos.m_corteza('#4a3020'), (math.cos(a) * .12, math.sin(a) * .12, .2), (.95 * math.sin(a), -.95 * math.cos(a), 0), 14) for a in [i / 5 * math.tau for i in range(5)]]; fantasia.fuego((0, 0, .1), p.g, e=1.2); p.luz((0, 0, .6), 60, '#ff8a3a')


@cosa('tienda_campana', 'casa_campana', grupo=VA)
def _(p, color='#ff7a1a'): t = tel(color, 'liso'); L, W, H = 1.2, 1.1, 1.45; [p.pl([(0, -L, H), (0, L, H), (s * W * .55, L, H * .55), (s * W, L, 0), (s * W, -L, 0), (s * W * .55, -L, H * .55)], [(0, 1, 2, 5), (5, 2, 3, 4)], t, .008) for s in (-1, 1)]; p.pl([(0, L, H), (-W * .55, L, H * .55), (-W, L, 0), (W, L, 0), (W * .55, L, H * .55)], [(0, 1, 2, 3, 4)], tel('#fff0d0', 'liso'), .006); [p.pl([(0, -L, H), (s * W * .55, -L, H * .55), (s * W, -L, 0), (s * W * .6, -L - .1, 0), (s * W * .3, -L - .05, H * .5)], [(0, 1, 2, 3, 4)], tel('#fff0d0', 'liso'), .006) for s in (-1, 1)]; p.c((W * 2, L * 2, .03), tel('#3a4a5a'), (0, 0, .015)); p.b((.6, 1.7, .16), tel('#2f6fd9'), (0, .1, .1), n=.3); [p.tubo([(s * W * .8, y, .4), (s * W * 1.5, y * 1.25, 0)], .004, blanco(), 5) for s in (-1, 1) for y in (-L, L)]


@cosa('dron', grupo=VA)
def _(p, color='#f4f6f8'): b = plastico(color, .2); n = negro(.3); p.b((.16, .24, .07), b, (0, 0, .09), n=.45); [(p.tubo([(0, 0, .1), (s * .2, t * .2, .11)], [.016, .011], b), p.y(.02, .02, .04, n, (s * .2, t * .2, .125)), p.c((.25, .018, .003), n, (s * .2, t * .2, .148), (0, 0, s * t * .7), .001), p.t(.14, .004, n, (s * .2, t * .2, .135)), p.e(.008, luz('#2fff6a' if t > 0 else '#ff2f3a', 12), (s * .2, t * .2, .1))) for s in (-1, 1) for t in (-1, 1)]; p.e(.032, n, (0, -.12, .06)); p.e(.02, vidrio('#2a3a7a', .02), (0, -.142, .06)); [p.tubo([(s * .06, .06, .07), (s * .1, .06, .0), (s * .1, -.08, .0), (s * .06, -.06, .07)], .005, n) for s in (-1, 1)]


@cosa('martillo', grupo=VA)
def _(p): p.tubo([(0, 0, 0), (0, 0, .3)], [.016, .012], mad('#d9a05a')); m = metal('#8a9098', .25); p.y(.02, .02, .06, m, (-.035, 0, .3), (0, 1.571, 0), bis=.003); p.c((.05, .024, .028), m, (.01, 0, .3), r=.004); [p.tubo([(.03, s * .008, .3), (.07, s * .012, .297), (.1, s * .015, .28)], [.011, .008, .003], m) for s in (-1, 1)]


@cosa('llave', grupo=VA)
def _(p): o = oro_(); p.t(.03, .006, o, (0, 0, .09), (1.571, 0, 0)); p.tubo([(0, 0, .06), (0, 0, -.04)], .005, o); [p.c((.022, .006, .009), o, (.012, 0, z)) for z in (-.035, -.018)]
@cosa('foco', grupo=VA)
def _(p): p.k([(0, .1), (.02, .097), (.031, .075), (.029, .055), (.014, .03), (.013, .028)], luz('#ffe9b0', 5)); [p.t(.012, .0025, cromo(), (0, 0, .008 + i * .005)) for i in range(5)]; p.y(.012, .012, .03, cromo(), (0, 0, .015)); p.y(.006, .003, .006, negro(), (0, 0, -.002))
