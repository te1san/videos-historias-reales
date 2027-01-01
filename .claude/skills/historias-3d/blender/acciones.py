"""Animaciones por nombre: accion(nombre, t, dur, fase) -> (pose, extras). t en segundos.
extras: dx, dy (metros), giro (rad). Se puede encadenar en el guion: "accion": [[0,"caminar"],[1.2,"saludar"]]."""
from math import sin, cos, pi, exp
S = lambda t, f=1., p=0.: sin(2 * pi * (f * t + p))
facil = lambda x: 0 if x < 0 else 1 if x > 1 else x * x * (3 - 2 * x)


def base(t, p):
    r = S(t, .32, p); return dict(brazoD=(4 + 2 * r, 5 + r, 0), brazoI=(4 - 2 * r, -5 - r, 0), codoD=14 + 2 * r, codoI=14 - 2 * r, piernaD=(0, 0, 0), piernaI=(0, 0, 0), cabeza=(1.5 * r, 1.6 * S(t, .21, p), 3 * S(t, .17, p)), torso=(0, .8 * S(t, .21, p), 0), alto=.006 * r)


def accion(n, t, dur=3, fase=0):
    b = base(t, fase); e = {}; k = facil(t / .28)
    def m(**q):
        for a, v in q.items(): o = b[a]; o = (o, 0, 0) if isinstance(v, tuple) and not isinstance(o, tuple) else o; b[a] = tuple(x + (y - x) * k for x, y in zip(o, v)) if isinstance(v, tuple) else o + (v - (o if not isinstance(o, tuple) else 0)) * k
    if n == 'quieto': pass
    elif n == 'hablar': g = S(t, .9, fase); h = S(t, .55, fase + .3); m(brazoD=(34 + 12 * g, 10, 8), codoD=62 + 20 * h, brazoI=(22 + 10 * h, -10, -6), codoI=50 + 16 * g, cabeza=(3 * S(t, 1.7), 3 * h, 6 * g), torso=(0, 1.5 * g, 3 * h))
    elif n == 'saludar': m(brazoD=(166, -24 - 16 * S(t, 2.2), 0), codoD=6, cabeza=(0, -6, 0), torso=(0, -2, 0))
    elif n in ('caminar', 'correr'):
        c = n == 'correr'; f = 2.1 if c else 1.15; a = 52 if c else 30; s = S(t, f / 1.0); b.update(piernaD=(a * s, 0, 0), piernaI=(-a * s, 0, 0), brazoD=(-a * 1.1 * s, 6, 0), brazoI=(a * 1.1 * s, -6, 0), codoD=80 if c else 24, codoI=80 if c else 24, alto=(.09 if c else .035) * abs(cos(2 * pi * f * t)), torso=(-14 if c else -3, 1.5 * s, 5 * s), cabeza=(6 if c else 0, 0, -4 * s))
    elif n == 'brincar': q = (t * 1.5) % 1; h = 4 * q * (1 - q); b.update(alto=.42 * h, brazoD=(150 * h + 10, 22 - 48 * h, 0), brazoI=(150 * h + 10, -22 + 48 * h, 0), piernaD=(18 * h, 0, 0), piernaI=(-12 * h, 0, 0), torso=(-8 * (1 - h) * (q > .1), 0, 0))
    elif n == 'celebrar': m(brazoD=(166 + 8 * S(t, 2.4), -26, 0), brazoI=(166 - 8 * S(t, 2.4), 26, 0), codoD=6, codoI=6, cabeza=(10, 6 * S(t, 1.2), 0)); b['alto'] = .09 * abs(S(t, 1.2))
    elif n == 'senalar': m(brazoD=(88, 0, -10 + 2 * S(t, 1.5)), codoD=0, torso=(-5, 0, 10), brazoI=(-10, -12, 0), codoI=40)
    elif n == 'pensar': m(brazoD=(58, 0, 34), codoD=112, brazoI=(38, 0, -44), codoI=80, cabeza=(8, 9 + 2 * S(t, .4), 10))
    elif n == 'cruzado': m(brazoD=(24, -6, 58), codoD=(74, 0, 26), brazoI=(42, 6, -58), codoI=(74, 0, -26), cabeza=(4, 0, 6 * S(t, .3)), torso=(4, 0, 0))
    elif n == 'cadera': m(brazoD=(-14, 32, 0), codoD=(74, 0, 42), brazoI=(-14, -32, 0), codoI=(74, 0, -42), torso=(4, 0, 0))
    elif n == 'reir': q = abs(S(t, 2.6)); m(brazoD=(40, 0, 26), codoD=86, brazoI=(40, 0, -26), codoI=86, torso=(6 - 9 * q, 0, 0), cabeza=(14 - 8 * q, 0, 0)); b['alto'] = .02 * q
    elif n == 'llorar': q = S(t, 2.8); m(brazoD=(98, 0, 24), codoD=106, brazoI=(98, 0, -24), codoI=106, torso=(-10 + 2 * q, 0, 0), cabeza=(-10 + 3 * q, 0, 3 * q))
    elif n == 'asustado': q = S(t, 7); m(brazoD=(118, 14, 0), codoD=80, brazoI=(118, -14, 0), codoI=80, torso=(10, q, 0), cabeza=(6, 1.5 * q, 0)); e['dx'] = .006 * q
    elif n == 'enojado': q = S(t, 5); m(brazoD=(18, 26, 0), codoD=78, brazoI=(18, -26, 0), codoI=78, torso=(-7, .8 * q, 0), cabeza=(-6, 1.2 * q, 0)); e['dx'] = .004 * q
    elif n == 'salir': m(brazoD=(-30, 16, 0), brazoI=(-30, -16, 0)); e['giro'] = pi * k
    elif n == 'triste': m(brazoD=(4, 2, 0), brazoI=(4, -2, 0), codoD=6, codoI=6, torso=(-9, 0, 0), cabeza=(-18, 0, 4 * S(t, .2)))
    elif n == 'poder': m(brazoD=(92 + 3 * S(t, 9), 0, 6), codoD=0, brazoI=(-16, -26, 0), codoI=66, torso=(-6, 0, 12), cabeza=(-4, 0, -8)); b['piernaD'] = (20 * k, 0, 0); b['piernaI'] = (-18 * k, 0, 0)
    elif n == 'saludo_militar': m(brazoD=(96, 58, 0), codoD=(118, 0, 0), torso=(3, 0, 0), brazoI=(0, -3, 0), codoI=2)
    elif n == 'caer': q = facil(t / .5); b['torso'] = (0, 0, 0); e['tumbar'] = 88 * q; e['giro'] = 1.25 * q; b.update(brazoD=(150 * q, 30, 0), brazoI=(150 * q, -30, 0))
    else: raise ValueError(f'acción "{n}" no existe; ver references/guion.md')
    return b, e
