"""Camera, labels, HUD, wipes and rewind shared by the films. A movie.py fills in F and calls frame(t)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from engine import text, hud, BAYER, hexc, rng, ss, lin

W, H = 540, 960
Y, X = np.mgrid[0:H, 0:W].astype(float)


class F:                                                         # filled in by the movie
    SPEED, FRAMES, DUR, WIPE, ACC = 1.2, 1000, 40., .14, 'ffc0f0'
    SHOTS, LABELS, HITS, FLASH, BRIGHT, NOWIPE, REW = [], [], [], [], (), (), (21.6, 22.65, 21.5, 1.5)
    chips = staticmethod(lambda t: (None, None))


bump = lambda t, c, w: float(np.exp(-((t - c) / w) ** 2))


def dots(a, x, y, r, c):
    x, y = int(x), int(y)
    if x + r >= 0 and y + r >= 0: a[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1] = hexc(c)


def lines(a, items):
    """(points, colour, width), all in one pass"""
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    for p, c, w in items: d.line([tuple(map(float, v)) for v in p], fill='#' + c, width=w, joint='curve')
    a[:] = np.asarray(im)


def circle(a, x, y, r, rim='ffffff', fill=None, w=1.6):
    y0, y1, x0, x1 = int(max(y - r - 2, 0)), int(y + r + 3), int(max(x - r - 2, 0)), int(x + r + 3)
    if y1 <= 0 or x1 <= 0: return
    d = np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y); z = a[y0:y1, x0:x1]
    if fill: z[d < r] = z[d < r] * .45 + hexc(fill) * .55
    z[np.abs(d - r) < w] = hexc(rim)


def cam(K, t):
    k = np.array(K, float); i = int(np.clip(np.searchsorted(k[:, 0], t, 'right') - 1, 0, len(k) - 2))
    u = np.clip((t - k[i, 0]) / (k[i + 1, 0] - k[i, 0]), 0, 1); u = .45 * u + .55 * u * u * (3 - 2 * u)
    x, y = k[i, 1:3] + (k[i + 1, 1:3] - k[i, 1:3]) * u
    z = np.exp(np.log(k[i, 3]) * (1 - u) + np.log(k[i + 1, 3]) * u)
    for t0, amp in F.HITS:
        if t0 <= t < t0 + .6: j = amp * np.exp(-(t - t0) * 8); x += j * np.sin(t * 92); y += j * np.cos(t * 79)
    vw, vh = W / z, H / z
    return float(np.clip(x - vw / 2, 0, W - vw)), float(np.clip(y - vh / 2, 0, H - vh)), vw, vh


_yy, _xx = np.mgrid[0:480, 0:270]
_d = np.hypot((_xx - 135) / 150, (_yy - 262) / 235)
FOCUS = np.repeat(np.repeat((1 - .11 * np.floor(np.clip((_d - .66) * 5, 0, 3) + np.tile(BAYER, (120, 68))[:480, :270])).clip(.55, 1), 4, 0), 4, 1)[..., None]
shot = lambda t: int(np.searchsorted([s[0] for s in F.SHOTS], t, 'right') - 1)


def shoot(i, t):
    _, f, K = F.SHOTS[i]; x0, y0, vw, vh = cam(K, t)
    xs, ys = (x0 + (np.arange(1080) + .5) * vw / 1080).astype(int), (y0 + (np.arange(1920) + .5) * vh / 1920).astype(int)
    a = f(t)[ys][:, xs]
    return a if f in F.BRIGHT else a * FOCUS


def raw(t):
    i = shot(t); a = np.array(shoot(i, t), float); t0 = F.SHOTS[i][0]
    if i and t0 not in F.NOWIPE and t < t0 + F.WIPE:
        h = int(960 * (t - t0) / F.WIPE); b = np.array(shoot(i - 1, t), float); b[960 - h:960 + h] = a[960 - h:960 + h]
        for y in (960 - h, 960 + h): b[max(y - 8, 0):y + 8] = hexc(F.ACC)
        a = b
    return a


def overlay(img, t):
    o = np.full((480, 270, 3), -1.); h, far = F.chips(t)
    if h: hud(o, h[0], h[1], t)
    if far:
        x = 262 - len(far) * 6 - 8
        o[32:49, x:262] = hexc('060b10'); o[32, x:262] = o[48, x:262] = hexc(F.ACC); o[32:49, x] = o[32:49, 261] = hexc(F.ACC); text(o, x + 5, 37, far, 'ffe8c0')
    for s, sub, t0, t1, side, tg in F.LABELS:                    # title, meaning, start, end, side, target in the scene or None
        if not t0 <= t < t1: continue
        z = 1 if sub else 2; bw = max(len(s), len(sub)) * 6 * z + 8; bx = 8 if side == 'l' else 262 - bw
        if tg:
            x0, y0, vw, vh = cam(F.SHOTS[shot(t)][2], t)
            tx, ty = tg(t); tx, ty = np.clip((tx - x0) * 270 / vw, 6, 263), np.clip((ty - y0) * 480 / vh, 94, 440)
            p = ss(t0, t0 + .2, t); ax, ay = (bx + 14 if side == 'r' else bx + bw - 14), 82; k = int(max(abs(tx - ax), abs(ty - ay)) * p) + 2
            xs, ys = np.rint(np.linspace(ax, ax + (tx - ax) * p, k)).astype(int), np.rint(np.linspace(ay, ay + (ty - ay) * p, k)).astype(int)
            for d in (-1, 1): o[ys, np.clip(xs + d, 0, 269)] = hexc('10161c')
            o[ys, xs] = 255
            if p >= 1:
                x, y = int(tx), int(ty)
                o[y - 4:y + 5, max(x - 4, 0):x + 5] = hexc('10161c'); o[y - 3:y + 4, max(x - 3, 0):x + 4] = 255; o[y - 2:y + 3, max(x - 2, 0):x + 3] = hexc('ffd45e')
        n = int((t - t0) * 60)
        o[56:83, bx:bx + bw] = hexc('060b10'); o[56, bx:bx + bw] = o[82, bx:bx + bw] = hexc('2e4450'); o[56:83, bx:bx + 2] = hexc('ffd45e')
        if z == 2:                                               # a title alone is set twice as big, for phones
            b = np.full((9, 135, 3), -1.); text(b, 1, 1, s[:n // 2]); b = np.repeat(np.repeat(b, 2, 0), 2, 1)[:, :262 - bx - 3]; q = o[61:79, bx + 3:bx + 3 + b.shape[1]]; q[b >= 0] = b[b >= 0]
            continue
        text(o, bx + 5, 60, s[:n]); text(o, bx + 5, 71, sub[:max(n - len(s), 0)], 'ffd45e')
    big = np.repeat(np.repeat(o[..., 0] >= 0, 4, 0), 4, 1); img[big] = np.repeat(np.repeat(o, 4, 0), 4, 1)[big]


def frame(t):
    r0, r1, hi, lo = F.REW
    if r0 <= t < r1:                                             # everything runs backwards
        a = raw(hi - (hi - lo) * ss(r0, r1 - .05, t) ** .9); g = np.random.default_rng(int(t * 30 + .5))
        for _ in range(9): y, h = g.integers(0, 1860), g.integers(8, 48); a[y:y + h] = np.roll(a[y:y + h], g.integers(-90, 91), 1)
        a[(np.arange(1920) // 4) % 3 == 0] *= .74; a[..., 0] = np.roll(a[..., 0], 8, 1)
    else: a = raw(t)
    if any(f <= t < f + .04 for f in F.FLASH): a = 255 - (255 - a) * .38
    overlay(a, t)
    return a.clip(0, 255).astype('uint8')


def sheet(argv):
    """movie.py OUT.png COLS t1 t2 ..."""
    from multiprocessing import Pool
    ts, c = [float(x) for x in argv[3:]], int(argv[2])
    with Pool(4) as p: fr = p.map(frame, ts, chunksize=1)
    im = Image.new('RGB', (c * 360, -(-len(ts) // c) * 640))
    for i, f in enumerate(fr): im.paste(Image.fromarray(f).resize((360, 640)), (i % c * 360, i // c * 640))
    im.save(argv[1])
