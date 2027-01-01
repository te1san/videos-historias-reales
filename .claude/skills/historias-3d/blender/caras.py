"""Caras tipo anime dibujadas en SVG. cara(p, expr, boca, parpadeo) -> ruta PNG (con caché)."""
import os, hashlib, resvg_py
CACHE = os.path.expanduser('~/.cache/historias3d/caras'); os.makedirs(CACHE, exist_ok=True)

# ojo: abierto|feliz|cerrado|x  ap: apertura  ceja: (ángulo, altura)  boca: forma en reposo
EXPR = {
    'neutral': dict(ojo='abierto', ap=.95, ceja=(0, 0), boca='sonrisa'),
    'feliz': dict(ojo='abierto', ap=1, ceja=(-6, -8), boca='grande'),
    'risa': dict(ojo='feliz', ap=1, ceja=(-8, -10), boca='grande'),
    'triste': dict(ojo='abierto', ap=.8, ceja=(-20, 0), boca='triste', mira=(0, 8)),
    'llora': dict(ojo='cerrado', ap=1, ceja=(-24, 0), boca='grito', lagrimas=1),
    'suplica': dict(ojo='abierto', ap=1.28, ceja=(-30, -22), boca='llanto', iris=.8, lagrimas=1),
    'terror': dict(ojo='abierto', ap=1.36, ceja=(-22, -44), boca='llanto', iris=.45, sudor=1),
    'enojo': dict(ojo='abierto', ap=.72, ceja=(22, 14), boca='aprieta'),
    'susto': dict(ojo='abierto', ap=1.18, ceja=(-10, -26), boca='o', iris=.7, sudor=1),
    'panico': dict(ojo='abierto', ap=1.3, ceja=(-16, -40), boca='enorme', iris=.55, sudor=1),
    'pena': dict(ojo='abierto', ap=.85, ceja=(-14, -2), boca='chueca', rubor=1.8, mira=(12, 4)),
    'duda': dict(ojo='abierto', ap=.85, ceja=(-4, -12), ceja2=(12, 8), boca='chueca', mira=(12, -6)),
    'orgullo': dict(ojo='abierto', ap=.6, ceja=(8, 0), boca='lado'),
    'serio': dict(ojo='abierto', ap=.62, ceja=(10, 8), boca='recta'),
    'decidido': dict(ojo='abierto', ap=.9, ceja=(16, 8), boca='grande'),
    'malvado': dict(ojo='abierto', ap=.6, ceja=(24, 12), boca='dientes'),
    'amor': dict(ojo='abierto', ap=1.05, ceja=(-10, -12), boca='grande', rubor=2, corazon=1),
    'dormido': dict(ojo='cerrado', ap=1, ceja=(0, 4), boca='recta'),
}


def _ojo(x, p, e, s, parp):
    y, w, h = 510, 92 * p.get('ojoW', 1), 118 * p.get('ojoW', 1)
    L = '#1d120f'
    if e['ojo'] == 'feliz':
        return f'<path d="M{x-w} {y+22} Q{x} {y-74} {x+w} {y+22}" fill="none" stroke="{L}" stroke-width="22" stroke-linecap="round"/>'
    if e['ojo'] == 'cerrado' or parp > .7:
        return f'<path d="M{x-w} {y+4} Q{x} {y+52} {x+w} {y+4}" fill="none" stroke="{L}" stroke-width="20" stroke-linecap="round"/>'
    ap = e['ap'] * (1 - parp); H = h * ap; mx, my = e.get('mira', (0, 0)); ir = e.get('iris', 1); top = y + h * .55 - H * 1.45; bot = y + h * .8
    c, c2 = p['ojos'], p.get('ojos2', p['ojos']); rx, ry = 62 * ir * p.get('ojoW', 1), 84 * ir * p.get('ojoW', 1); id = f'{x}'
    forma = f'M{x-w} {y+18} C{x-w+4} {top+6} {x-26} {top-10} {x+s*8} {top-10} C{x+40} {top-10} {x+w-4} {top+8} {x+w} {y+18} C{x+w-6} {bot+4} {x-w+6} {bot+4} {x-w} {y+18}Z'
    pest = f'<path d="M{x+s*w} {y+10} l{s*30} {-20} M{x+s*(w-8)} {y-16} l{s*28} {-26}" stroke="{L}" stroke-width="13" stroke-linecap="round"/>' if p.get('pestanas') else ''
    luzc = f'<path d="M{x} {y+30} c-60 -40 -34 -78 0 -46 c34 -32 60 6 0 46Z" fill="#ff5d8f"/>' if e.get('corazon') else ''
    return f'''<defs><clipPath id="k{id}"><path d="{forma}"/></clipPath><linearGradient id="g{id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c2}"/><stop offset="1" stop-color="{c}"/></linearGradient></defs>
<path d="{forma}" fill="#fff"/><g clip-path="url(#k{id})"><ellipse cx="{x+mx}" cy="{y+10+my}" rx="{rx}" ry="{ry}" fill="url(#g{id})" stroke="{L}" stroke-width="9"/>
<ellipse cx="{x+mx}" cy="{y+4+my}" rx="{rx*.5}" ry="{ry*.55}" fill="#120a0a"/><ellipse cx="{x+mx}" cy="{y+46+my}" rx="{rx*.62}" ry="{ry*.24}" fill="#fff" opacity=".28"/>{luzc}
<ellipse cx="{x+mx-18}" cy="{y-20+my}" rx="21" ry="27" fill="#fff"/><circle cx="{x+mx+20}" cy="{y+36+my}" r="9" fill="#fff"/>
<rect x="{x-w-9}" y="{top-20}" width="{2*w+18}" height="34" fill="#5a4a6a" opacity=".28"/></g>
<path d="M{x-w-4} {y+20} C{x-w+2} {top+2} {x-26} {top-12} {x+s*8} {top-12} C{x+40} {top-12} {x+w-2} {top+4} {x+w+4} {y+20}" fill="none" stroke="{L}" stroke-width="19" stroke-linecap="round"/>
<path d="M{x-w*.5} {bot+1} Q{x} {bot+9} {x+w*.5} {bot+1}" fill="none" stroke="{L}" stroke-width="7" stroke-linecap="round" opacity=".7"/>{pest}'''


def _boca(tipo, a):
    """a = apertura al hablar (0..1). a>0 manda sobre la forma en reposo."""
    X, Y, L = 512, 735, '#3a1512'
    def abierta(w, h, curva=0, dientes=True):
        f = f'M{X-w} {Y-h*.45+curva} Q{X} {Y-h*.3-curva} {X+w} {Y-h*.45+curva} C{X+w*.95} {Y+h*.8} {X-w*.95} {Y+h*.8} {X-w} {Y-h*.45+curva}Z'
        d = f'<rect x="{X-w}" y="{Y-h*.7}" width="{2*w}" height="{h*.5}" fill="#fff"/>' if dientes else ''
        return f'<defs><clipPath id="b"><path d="{f}"/></clipPath></defs><path d="{f}" fill="#7a1420"/><g clip-path="url(#b)"><ellipse cx="{X}" cy="{Y+h*.62}" rx="{w*.62}" ry="{h*.42}" fill="#f2606c"/>{d}</g><path d="{f}" fill="none" stroke="{L}" stroke-width="11" stroke-linejoin="round"/>'
    if a > .08:
        if tipo in ('triste', 'grito', 'o', 'enorme', 'llanto'): return abierta(52 + 26 * a, 34 + 78 * a, 12, a > .5)
        return abierta(70 + 34 * a, 24 + 88 * a, -10)
    p = lambda d, w=15: f'<path d="{d}" fill="none" stroke="{L}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    q = f'M{X-92} {Y+52} C{X-112} {Y-112} {X+112} {Y-112} {X+92} {Y+52} Q{X} {Y+14} {X-92} {Y+52}Z'  # boca de llanto: esquinas hacia abajo
    llanto = f'<defs><clipPath id="b"><path d="{q}"/></clipPath></defs><path d="{q}" fill="#7a1420"/><g clip-path="url(#b)"><ellipse cx="{X}" cy="{Y+50}" rx="62" ry="44" fill="#f2606c"/><rect x="{X-100}" y="{Y-90}" width="200" height="46" fill="#fff"/></g><path d="{q}" fill="none" stroke="{L}" stroke-width="12" stroke-linejoin="round"/>'
    return {'llanto': llanto, 'sonrisa': p(f'M{X-62} {Y-14} Q{X} {Y+38} {X+62} {Y-14}'), 'grande': abierta(104, 112, -12), 'triste': p(f'M{X-50} {Y+18} Q{X} {Y-28} {X+50} {Y+18}'),
            'recta': p(f'M{X-46} {Y} L{X+46} {Y}'), 'lado': p(f'M{X-50} {Y+8} Q{X+10} {Y+20} {X+66} {Y-24}'), 'chueca': p(f'M{X-54} {Y+4} q27 -24 54 0 q27 22 54 -4'),
            'o': abierta(48, 96, 14, False), 'grito': abierta(92, 120, 16), 'enorme': abierta(98, 172, 48),
            'aprieta': f'<path d="M{X-80} {Y+34} Q{X-70} {Y-30} {X} {Y-32} Q{X+70} {Y-30} {X+80} {Y+34} Q{X} {Y+12} {X-80} {Y+34}Z" fill="#fff" stroke="{L}" stroke-width="12" stroke-linejoin="round"/>' + p(f'M{X-72} {Y+10} Q{X} {Y-12} {X+72} {Y+10}', 6),
            'dientes': f'<path d="M{X-84} {Y-22} Q{X} {Y-8} {X+84} {Y-22} Q{X+76} {Y+40} {X} {Y+40} Q{X-76} {Y+40} {X-84} {Y-22}Z" fill="#fff" stroke="{L}" stroke-width="12" stroke-linejoin="round"/>' + p(f'M{X-76} {Y+8} Q{X} {Y+18} {X+76} {Y+8}', 6)}[tipo]


def svg(p, expr='neutral', habla=0, parp=0):
    e = EXPR[expr]; xs = 178 * p.get('sepOjos', 1); o = ''
    r = e.get('rubor', 1) * p.get('rubor', 1)
    for s in (-1, 1):
        o += f'<ellipse cx="{512+s*285*p.get("sepOjos",1)}" cy="655" rx="62" ry="34" fill="#ff6b6b" opacity="{min(.6,.26*r)}"/>'
        o += _ojo(512 + s * xs, p, e, s, parp)
        a, dy = e.get('ceja2', e['ceja']) if s > 0 else e['ceja']; g = p.get('cejaG', 26); x = 512 + s * xs
        o += f'<g transform="translate({x} {340+dy+p.get("cejaY",0)}) rotate({s*-a}) scale({s} 1)"><path d="M-78 {g*.55} Q-10 {-g*1.3} 88 {g*.1} Q-6 {-g*.1} -72 {g*1.35}Z" fill="{p["cejas"]}" stroke="{p["cejas"]}" stroke-width="8" stroke-linejoin="round"/></g>'
        if e.get('lagrimas'):
            o += f'<path d="M{x-34} 545 q34 22 68 0 l10 330 q-44 40 -88 0Z" fill="#7fd6ff" opacity=".85"/><path d="M{x-12} 580 l-4 250" stroke="#fff" stroke-width="12" opacity=".7" stroke-linecap="round"/>'
    if p.get('nariz', 1): o += '<path d="M498 640 q14 12 28 0" fill="none" stroke="#a8573f" stroke-width="9" stroke-linecap="round" opacity=".7"/>'
    if p.get('arrugas'): o += '<g fill="none" stroke="#a8654a" stroke-width="7" stroke-linecap="round" opacity=".6"><path d="M352 690 q-18 40 -2 78"/><path d="M672 690 q18 40 2 78"/><path d="M430 262 q82 -16 164 0"/><path d="M452 226 q60 -12 120 0"/></g>'
    if e.get('sudor'): o += '<path d="M868 330 q44 74 0 92 q-44 -18 0 -92Z" fill="#8fdcff" stroke="#3a8fc0" stroke-width="7"/>'
    if p.get('bigote'): o += f'<path d="M512 690 C430 640 330 668 290 742 C380 716 440 752 512 726 C584 752 644 716 734 742 C694 668 594 640 512 690Z" fill="{p["bigote"]}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">{o}<g transform="translate(0 {24 if p.get("bigote") else 0})">{_boca(e["boca"], habla)}</g></svg>'


def cara(p, expr='neutral', habla=0, parp=0):
    s = svg(p, expr, round(habla * 5) / 5, round(parp * 2) / 2)
    f = os.path.join(CACHE, hashlib.sha1(s.encode()).hexdigest()[:20] + '.png')
    if not os.path.exists(f):
        open(f, 'wb').write(bytes(resvg_py.svg_to_bytes(svg_string=s)))
    return f
