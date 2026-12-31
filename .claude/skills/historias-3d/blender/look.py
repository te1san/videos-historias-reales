"""El "look" del canal: la nitidez y el brillo de las miniaturas, aplicados a los videos. Solo imagen, sin Blender."""
import math
import numpy as np
from PIL import Image, ImageFilter, ImageChops, ImageEnhance
# saturación, contraste, calidez, viñeta. Se elige con "tono" en la escena; si no, sale de la música.
TONOS = {'alegre': (1.24, .17, .012, .16), 'aventura': (1.22, .22, .02, .22), 'tension': (1.1, .26, -.012, .32), 'misterio': (1.14, .22, -.018, .32), 'triste': (.98, .14, -.014, .3), 'magico': (1.26, .2, .006, .24)}
BRILLO = {'dia': '#fff4cf', 'atardecer': '#ffb45e', 'noche': '#7cc4ff'}
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
_v = {}


def tono(esc): return esc.get('tono') or {'tension': 'tension', 'misterio': 'misterio', 'triste': 'triste'}.get(esc.get('musica'), 'alegre')


def acabado(im, t='alegre', color=1.):
    """Resplandor en las luces, contraste, color, claridad (relieve) y enfoque fino."""
    s, c, cal, vi = TONOS[t]; s = 1 + (s - 1) * color; W, H = im.size; a = np.asarray(im, np.float32) / 255; ch = im.resize((W // 4, H // 4), Image.BILINEAR)
    luz = ch.point(lambda v: max(0, v - 184) * 3.6).filter(ImageFilter.GaussianBlur(W / 130)); med = ch.convert('L').filter(ImageFilter.GaussianBlur(W / 200)); up = lambda q: np.asarray(q.resize((W, H), Image.BICUBIC), np.float32) / 255
    a = 1 - (1 - a) * (1 - up(luz) * .22); l = a.mean(2, keepdims=True); a = a + .2 * (l - up(med)[..., None]) * (1 - np.abs(2 * l - 1))
    a = np.clip(a, 0, 1); a = a + c * (a * a * (3 - 2 * a) - a); l = a.mean(2, keepdims=True); a = l + (a - l) * s; a = a * (1 + np.array([cal, 0, -cal], np.float32))
    if (W, H, vi) not in _v: y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; _v[W, H, vi] = (1 - vi * np.clip((x * x + y * y) / 2, 0, 1) ** 1.6).astype(np.float32)[..., None]
    return Image.fromarray((np.clip(a * _v[W, H, vi], 0, 1) * 255).astype('uint8')).filter(ImageFilter.UnsharpMask(W / 1300, 55, 2))


def orilla(al):
    """Alisa el borde dentado que deja dibujar con pocas muestras. Las sombras suaves no se tocan."""
    W = al.width; q = al.resize((al.width // 2, al.height // 2), Image.BILINEAR); zona = ImageChops.subtract(q.filter(ImageFilter.MaxFilter(5)), q.filter(ImageFilter.MinFilter(5))).point(lambda v: 255 if v > 150 else 0).filter(ImageFilter.MaxFilter(3)).resize(al.size)
    lisa = al.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(W / 500)).point(lambda v: max(0, min(255, int((v - 138) * 2.3 + 128)))); return Image.composite(lisa, al, zona)


def pegar(bg, capa, color='#fff4cf', f=.35):
    """Pone a los personajes sobre el fondo con más color, enfoque y un contorno de luz fino, como en las miniaturas. f = 0 lo apaga."""
    al = orilla(capa.getchannel('A')); rgb = capa.convert('RGB')
    if f:
        W, H = bg.size; m = al.point(lambda v: 255 if v > 248 else 0); q = m.resize((W // 4, H // 4), Image.BILINEAR); g = q.filter(ImageFilter.GaussianBlur(W / 210)).resize((W, H), Image.BICUBIC); fino = m.filter(ImageFilter.GaussianBlur(W / 900))
        bg = Image.composite(ImageChops.screen(bg, Image.new('RGB', (W, H), hx(color))), bg, ImageChops.lighter(g.point(lambda v: int(v * f * .75)), fino.point(lambda v: int(v * min(1, f * 1.5)))))
        rgb = ImageEnhance.Color(rgb).enhance(1 + .3 * f); rgb = rgb.filter(ImageFilter.UnsharpMask(W / 1100, 70, 2))
    else: bg = bg.copy()
    bg.paste(rgb, (0, 0), al); return bg


class Agua:
    """Mueve el agua de un fondo quieto. pos = puntos del mundo por pixel (rejilla chica), dist = distancia, hay = dónde hay agua."""
    def __init__(s, im, pos, dist, hay, focal, todo=False):
        W, H = im.size; up = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((W, H), Image.BILINEAR)); s.im = np.asarray(im, np.float32); m = Image.fromarray((hay * 255).astype('uint8')).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(W / 500)); s.m = np.clip((np.asarray(m, np.float32) / 255 - .5) * 2, 0, 1)
        ys, xs = np.nonzero(s.m > 0); s.ok = len(ys) > 400
        if not s.ok: return
        s.c = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1); a, b, c, d = s.c; s.m = s.m[a:b, c:d]; s.x, s.y = up(pos[..., 0])[a:b, c:d], up(pos[..., 1])[a:b, c:d]; di = up(dist)[a:b, c:d]; s.Y, s.X = np.mgrid[a:b, c:d].astype(np.float32)
        s.a = np.clip((.022 if todo else .07) * focal / np.maximum(di, 1), 0, W / 210) * s.m

    def cuadro(s, t):
        if not s.ok: return Image.fromarray(s.im.astype('uint8'))
        a, b, c, d = s.c; H, W = s.im.shape[:2]; o1 = np.sin(1.15 * s.y + .5 * s.x + 1.9 * t); o2 = np.sin(2.3 * s.x - 1.5 * s.y + 2.7 * t); o3 = np.sin(.45 * s.y - .3 * s.x + 1.1 * t)
        y = np.clip(s.Y + s.a * (.6 * o1 + .4 * o3), 0, H - 1.01); x = np.clip(s.X + s.a * .7 * o2, 0, W - 1.01); y0, x0 = y.astype(np.int32), x.astype(np.int32); fy, fx = (y - y0)[..., None], (x - x0)[..., None]; I = s.im
        q = (I[y0, x0] * (1 - fx) + I[y0, x0 + 1] * fx) * (1 - fy) + (I[y0 + 1, x0] * (1 - fx) + I[y0 + 1, x0 + 1] * fx) * fy; q *= (1 + .05 * s.m * (o1 * o2))[..., None]
        r = I.copy(); r[a:b, c:d] = I[a:b, c:d] * (1 - s.m[..., None]) + q * s.m[..., None]; return Image.fromarray(np.clip(r, 0, 255).astype('uint8'))
