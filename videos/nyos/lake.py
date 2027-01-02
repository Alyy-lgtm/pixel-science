"""Lake Nyos - every backdrop and sprite, painted once on a 540x960 pixel grid."""
import hashlib, inspect, os, pickle, sys, tempfile
_v = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path += [os.path.join(_v, 'rabies'), os.path.join(_v, 'broken-bone'), os.path.join(_v, 'common')]
from art import (np, Image, ImageDraw, edt, gf, binary_erosion, hexc, pal, rng, noise, ss, lin, tone, W, H, Y, X, n1, n2, n3, spline, poly, stroke, put, paste, blank)

TAU = 2 * np.pi
B4 = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (H // 4, W // 4 + 1))[:H, :W]
def once(f):
    """keep a painted backdrop on disk until its source changes, so test sheets start fast"""
    def g(*a):
        p = os.path.join(tempfile.gettempdir(), 'nyos-%s.pkl' % hashlib.sha1((inspect.getsource(f) + CONST + repr(a)).encode()).hexdigest()[:16])
        if os.path.exists(p): return pickle.load(open(p, 'rb'))
        v = f(*a); q = p + str(os.getpid()); pickle.dump(v, open(q, 'wb')); os.replace(q, p); return v
    return g
CONST = ''.join(l for l in open(os.path.abspath(__file__)) if l.split(' =')[0] in ('SKY', 'ROCK', 'GRASS', 'VS', 'VH', 'VG', 'HUTS', 'NOTCH'))
GOLD = np.pi * (3 - 5 ** .5)


# ------------------------------------------------------------------ lit puffs: one shade map, any palette
RAD = (5, 8, 12, 18, 26, 38, 54, 76)
def _puff(r, k):
    n = int(r * 2.5) | 1; y, x = (np.mgrid[:n, :n] - n // 2) / r; g = rng(k * 31 + r); a = np.arctan2(y, x); d = np.hypot(x, y)
    e = 1 + .05 * np.sin(a * 3 + g.uniform(0, 6)) + .045 * np.sin(a * 7 + g.uniform(0, 6)) + .035 * np.sin(a * 12 + g.uniform(0, 6)); q = np.clip(d / e, 0, 1); z = np.sqrt(1 - q * q); u = gf(g.standard_normal((n, n)), max(r / 7, 1)); u /= u.std()
    return np.clip(.3 + .36 * (-.45 * x - .75 * y) + .3 * z + .1 * u, 0, .999), d < e
PUFF = {(r, k): _puff(r, k) for r in RAD for k in range(4)}


def puff(a, x, y, r, c, k=1., v=0, sh=0.):
    """c: palette array; k: share of pixels kept (dithered); sh: lift or drop the light"""
    r = RAD[int(np.argmin([abs(r - q) for q in RAD]))]; s, m = PUFF[r, v % 4]; n = len(s); x0, y0 = int(x) - n // 2, int(y) - n // 2; u, w = max(-x0, 0), max(-y0, 0); z = a[max(y0, 0):max(y0 + n, 0), max(x0, 0):max(x0 + n, 0)]
    if 0 in z.shape: return
    h, b = z.shape[:2]; q = B4[max(y0, 0):max(y0, 0) + h, max(x0, 0):max(x0, 0) + b]; m = m[w:w + h, u:u + b] & (q < k); z[m] = c[np.clip((s[w:w + h, u:u + b] + sh) * len(c) + (q - .5) * .5, 0, len(c) - 1).astype(int)][m]


FOAM = {'night': pal('142044 2c4474 4c70a0 80a8c8 b8d8e8 f0fcff'), 'day': pal('5888a8 88b8cc b8dce4 e4f4f4 ffffff'), 'gas': pal('243050 405078 6880a4 98b0c8 ccdcec')}
DUSTF = {'dawn': pal('8c7088 b898a0 dcc0b4 f4dcc8 fff4e4')}


# ------------------------------------------------------------------ plants
def tree(d, x, y, s, cols, r):
    """round savanna tree in three tones"""
    d.line([(x, y), (x + s * .05, y - s * .7)], fill='#' + cols[0], width=max(int(s * .09), 2))
    for j, c in enumerate(cols):
        for _ in range(12):
            q, u = r.uniform(-.48, .48), r.uniform(-.34, .3); k = s * (.19 - .035 * j); cx, cy = x + q * s * (1 - .12 * j) + j * s * .05, y - s * .88 + u * s * .6 - j * s * .07; d.ellipse([cx - k, cy - k * .8, cx + k, cy + k * .8], fill='#' + c)


def banana(d, x, y, s, cols, r):
    d.line([(x, y), (x, y - s * .55)], fill='#' + cols[1], width=max(int(s * .1), 2))
    for i in range(9):
        an = -np.pi / 2 + (i - 4) * .36 + r.uniform(-.08, .08); L = s * r.uniform(.5, .66); p0 = np.array([x, y - s * .55]); p1 = p0 + L * .55 * np.array([np.cos(an), np.sin(an)]); p2 = p0 + L * np.array([np.cos(an) * 1.1, np.sin(an) * .62 + .18]); n = np.array([-np.sin(an), np.cos(an)]) * s * .07
        d.polygon([tuple(p0), tuple(p1 + n), tuple(p2), tuple(p1 - n)], fill='#' + cols[min(i % 3, len(cols) - 1)]); d.line([tuple(p0), tuple(p1), tuple(p2)], fill='#' + cols[-1], width=1)


# ------------------------------------------------------------------ the crater lake, seen from its rim
SKY = {'night': '060a24 0a1236 12204e 1c346c 2c4e88', 'dawn': '384070 7c5c88 c8788c f4a488 ffd4a0 fff0c8', 'day': '2870b0 4894cc 78b8dc b0dce8 e0f4f0'}
ROCK = {'night': '060a1c 0e1630 18284a 284068 406088', 'dawn': '281c38 4c3450 805468 b88070 e8b488', 'day': '243424 3c5434 64784c 98a070 d0d0a0'}
GRASS = {'night': '040a14 08182a 103040 1c4a54', 'dawn': '1c2030 383c3c 68643c a89850', 'day': '143018 285428 50883c 90bc54'}
WATER = {'night': '081030 0c1c48 143464 245488 3c7cac', 'dawn': '4c1c14 84341c b8582c e08c4c ffc890', 'day': '0c3c64 145c88 2484a8 50b0c4 a0e0dc', 'rust': '4c1808 7c2c0c ac4c18 d47c34 f4b870'}
@once
def land(mode):
    a = np.zeros((H, W, 3)); a[:] = tone(np.clip(Y / 400 + .05 * n1, 0, .99), pal(SKY[mode]), .9); r = rng(8)
    if mode == 'night':
        q = np.exp(-((X * .55 + Y - 300) / 70) ** 2) * (.5 + .25 * n1 + .2 * n2); k = (q > .28 + .5 * B4) & (Y < 380); a[k] = a[k] + [16, 20, 38]
        for _ in range(260):
            x, y = r.integers(0, W), r.integers(0, 380); c = ('8ca0d0', 'd0dcff', 'ffffff', 'ffe8c0')[r.integers(0, 4)]; a[y, x] = hexc(c)
            if r.random() < .1: a[y:y + 2, x:x + 2] = hexc(c)
        d = np.hypot(X - 420, Y - 106); k = (d < 84) & (B4 < .34 * (1 - d / 84)); a[k] = a[k] * .5 + hexc('b8d0f0') * .5; k = d < 32; a[k] = tone(np.clip(.86 - np.hypot(X - 410, Y - 96) / 110 - .09 * (n2 > .8), 0, .99), pal('8898b8 c0cce0 e8f0f8 ffffff'), .4)[k]
    else:
        for cx, cy, s in ((110, 150, 1.5), (380, 90, 1.2), (480, 220, 1.), (230, 260, .8)):
            for i in range(9): puff(a, cx + (i - 4) * 17 * s, cy + 7 * np.sin(i * 2), (26 - 2.4 * abs(i - 4)) * s, DUSTF['dawn'] if mode == 'dawn' else FOAM['day'], .85, i, .1)
    for j, (b, h, f) in enumerate(((360, 46, 90), (404, 74, 130))):                                            # far hills, then the crater wall
        x = np.arange(W); y = b - h * (.55 + .45 * np.sin(x / f + 1.4 + j * 2)) - 10 * np.sin(x / 23. + j) + (-96 * np.exp(-((x - 70) / 105.) ** 2) + 62 * np.exp(-((x - 452) / 46.) ** 2) if j else 0); m = (Y > y[None]) & (Y < 436)
        v = .42 + .07 * np.sin(X / 9 + 2.4 * n1 + Y / 30) + .11 * np.sin(X / 7 + Y / 17 + .8 * n1) + .1 * n2 + .3 * (1 - (Y - y[None]) / 120) - .16 * (X < 120) * np.sin(X / 5 + n1); c = tone(np.clip(v, 0, .99), pal(ROCK[mode]), .6)
        if not j: c = c * .6 + a * .4
        a[m] = c[m]
        if j:
            im = Image.fromarray(a.clip(0, 255).astype('uint8')); dr = ImageDraw.Draw(im); g = GRASS[mode].split()
            for i in range(46): q = int(r.integers(0, W)); tree(dr, q, y[q] + r.integers(0, 14), r.integers(14, 27), g[:3] if mode == 'night' else g, r)
            a[:] = np.asarray(im)
    return a


WM = (Y > 424 + 8 * np.sin(X / 70) + 1.5 * n2) & (Y < 1000)
def front(a, mode):
    """near rim with grass and a tree that frames the shot"""
    r = rng(12); y = 838 - 46 * np.exp(-((np.arange(W) - 40) / 130.) ** 2) - 74 * np.exp(-((np.arange(W) - 540) / 120.) ** 2) + 9 * np.sin(np.arange(W) / 31.); m = Y > y[None]
    a[m] = tone(np.clip(.62 - (Y - y[None]) / 260 + .09 * n2 + .05 * n3, 0, .99), pal(GRASS[mode]), .6)[m]; im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); g = GRASS[mode].split()
    for i in range(520):
        x = r.integers(-5, W + 5); b = y[min(max(x, 0), W - 1)] + r.uniform(-2, 110); L = r.uniform(10, 24) * (1 + (b - 820) / 200); q = r.uniform(-7, 7); d.line([(x, b), (x + q * .4, b - L * .6), (x + q, b - L)], fill='#' + g[r.integers(0, len(g))], width=int(r.integers(1, 3)))
    tree(d, 500, 800, 150, g[:3], r); tree(d, 22, 826, 92, g[:3], r); return np.asarray(im).astype(float)


_dist = np.clip((Y - 402) / 438, .02, 1)
_rip = np.log(_dist + .06) * 46
def water(a, mode, t, amp=1., moon=True):
    """ripples run towards us; moonlight glitters on them"""
    y0 = 410; s = np.s_[y0:900]; m = WM[s]; ph = _rip[s] + .5 * n1[s] + X[s] / 60
    w = np.sin(ph * 2 - t * 3.2) * .5 + np.sin(ph * 3.7 + X[s] / (9 + 40 * _dist[s]) + t * 2.1) * .5
    v = .30 + .34 * (1 - _dist[s]) ** 2 + .11 * w * amp + .05 * n2[s]; c = tone(np.clip(v, 0, .99), pal(WATER[mode]), .6)
    if moon:
        g = np.abs(X[s] - 412 + 50 * _dist[s]) < (12 + 74 * _dist[s]) * (.55 + .45 * np.sin(ph * 5 + n2[s] * 2)); k = g & (w > .18); c[k] = hexc('a8ccec' if mode == 'night' else 'fff0c8'); k = g & (w > .6); c[k] = hexc('f4fcff')
    a[s][m] = c[m]


LAND = {k: land(k) for k in ('night', 'dawn', 'day')}
@once
def _fr(k):
    z = np.zeros((H, W, 3)) - 1; f = front(z.clip(0), k); return f, f.sum(2) > 0
FRONT = {k: _fr(k) for k in LAND}


# ------------------------------------------------------------------ the valley and the village under the lake
VS = {'dusk': '141c48 2c2c68 64408c b45c88 f08c70 ffc880', 'night': '050920 0a1234 12204c 1e3468 2e4c84', 'dawn': '405080 8c6c98 d48c94 f8b890 ffe0b0 fff4d8'}
VH = {'dusk': '100c24 241c3c 44305c 7c4c70 b87474', 'night': '04081a 0a142c 142644 22405f 386080', 'dawn': '20283c 405048 708058 a8b078 e4dca0'}
VG = {'dusk': '180c1c 382030 683c3c a46848 dc9c60', 'night': '050818 0c162c 182c44 2a4a60 447080', 'dawn': '2c2c28 54502c 8c7c40 c4a860 f0d890'}
HUTS = [(118, 560, 54, 1), (424, 548, 50, 1), (318, 520, 34, 0), (206, 508, 30, 1), (484, 660, 84, 0), (70, 716, 104, 1), (366, 742, 112, 1)]     # x, ground y, half width, thatch or tin
NOTCH = (268, 246)
path = lambda u: (268 + 64 * np.sin(u * 5.2) * (1 - .35 * u) - 26 * u, 246 + 714 * u ** .86)
def hut(a, x, y, w, th, mode):
    p = {'dusk': ('2c1018 6c2c20 a84c2c d87840 f8ac64', '1c1018 4c2c24 845030 bc8040 f0b868', '24283c 50587c 8890a8 c0c8d0'), 'night': ('080a1c 141c38 22344f 365270', '060a1a 101c34 1e3450 34546e', '0c1630 20385c 406890 80a8c8'), 'dawn': ('442018 84442c bc7044 e8a468 ffd498', '3c2818 745030 ac8048 dcb470 fce4a4', '485064 808898 b8bcc0 f0f0e8')}[mode]
    hh = w * .95; m = (np.abs(X - x) < w * .78) & (Y > y - hh) & (Y < y + 2 * np.sin(X / 7)); u = (X - x) / w
    a[m] = tone(np.clip(.58 + .3 * u * (-1 if mode == 'dawn' else 1) + .07 * n3 + .06 * n2 - .12 * (np.sin(Y / (w * .05) + .6 * n3) > .86) - .25 * np.clip((Y - y + hh) / -w + .35, 0, 1), 0, .99), pal(p[0]), .6)[m]
    m2 = (np.abs(X - x) < w * .78) & (Y > y - hh) & (Y < y - hh + w * .22); a[m2] *= .55                                              # shade under the eaves
    rf = poly([(x - w * 1.12, y - hh + w * .16), (x - w * .1, y - hh - w * .95), (x + w * .1, y - hh - w * .95), (x + w * 1.12, y - hh + w * .16)], smooth=False) if th else poly([(x - w, y - hh + w * .06), (x - w * .8, y - hh - w * .42), (x + w * .86, y - hh - w * .42), (x + w, y - hh + w * .06)], smooth=False)
    st = np.sin((X - x) / np.maximum((Y - (y - hh - w * 1.1)) / w, .1) * 2.2 + .8 * n3) if th else np.sin((X - x) * .9 * 40 / w)
    a[rf] = tone(np.clip((.55 if th else .6) + .2 * st * (1 if th else .6) - .3 * u * (1 if mode == 'dawn' else -1) * .8 + .06 * n3 - .1 * (np.sin((Y - y) / (w * .09)) > .7) * th, 0, .99), pal(p[1 + (not th)]), .5)[rf]; a[rf & ~binary_erosion(rf, iterations=1)] = pal(p[1])[0]
    dr = (np.abs(X - x - w * .22) < w * .17) & (Y > y - hh * .62) & (Y < y); a[dr] = pal(p[0])[0] * .7
WINDOWS = [(x - w * .36, y - w * .52, w * .15) for x, y, w, _ in HUTS]


@once
def valley(mode):
    a = np.zeros((H, W, 3)); a[:] = tone(np.clip(Y / 270 + .05 * n1, 0, .99), pal(VS[mode]), .9); r = rng(21); x = np.arange(W)
    if mode == 'night':
        for _ in range(150): q, w = r.integers(0, W), r.integers(0, 250); a[w, q] = hexc(('8ca0d0', 'd0dcff', 'ffffff')[r.integers(0, 3)])
        d = np.hypot(X - 434, Y - 92); k = (d < 70) & (B4 < .34 * (1 - d / 70)); a[k] = a[k] * .5 + hexc('b8d0f0') * .5; a[d < 24] = hexc('f0f8ff')
    if mode == 'dawn': d = np.hypot(X - 400, Y - 196); k = (d < 120) & (B4 < .6 * (1 - d / 120)); a[k] = a[k] * .4 + hexc('fff4c0') * .6; a[d < 30] = hexc('fffce8')
    for j, (b, h, f, c) in enumerate(((262, 54, 80, 190), (330, 92, 70, 268), (430, 90, 95, 240))):
        y = b - h * (.5 + .5 * np.sin(x / f + j * 2.1)) - 7 * np.sin(x / 19. + j) + (88 * np.exp(-((x - 268) / 52.) ** 2) - 30 * np.exp(-((x - 110) / 90.) ** 2) - 30 * np.exp(-((x - 430) / 80.) ** 2) if j == 1 else 0) + (140 * np.exp(-((x - 262) / 120.) ** 2) if j == 2 else 0)
        m = Y > y[None]; v = .5 + .05 * np.sin(X / 11 + 2 * n1 + Y / 23) + .11 * np.sin(X / 9 + np.sign(j - 1.5) * Y / 21 + .8 * n1) + .07 * n3 + .09 * n2 - (Y - y[None]) / 340 + .1; k = tone(np.clip(v, 0, .99), pal(VH[mode]), .6); a[m] = (k * (.62 + .19 * j) + a * (.38 - .19 * j))[m]
        if j:
            im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
            for _ in range(40): q = int(r.integers(0, W)); tree(d, q, y[q] + r.integers(2, 40), r.integers(12, 24) + 8 * (j - 1), VH[mode].split()[:3], r)
            a[:] = np.asarray(im)
    g = 470 + 12 * np.sin(X / 60) + 30 * ((X - 262) / 270) ** 2 * -1; m = Y > g; a[m] = tone(np.clip(.34 + (Y - 470) / 1300 + .1 * n2 + .05 * n3 + .1 * np.sin(Y / 17 + n1 * 2), 0, .99), pal(VG[mode]), .6)[m]
    uu = np.linspace(.03, 1, 260); pts = np.array([path(u) for u in uu])                                                                  # the track down the valley
    for (px, py), u in zip(pts[::-1], uu[::-1]):
        if py > 380: w = 4 + 44 * u ** 1.5; k = (np.abs(Y - py) < 3) & (np.abs(X - px) < w + 2 * n2); a[k] = tone(np.clip(.72 + .07 * n3 - .2 * np.abs(X - px) / w, 0, .99), pal(VG[mode]), .5)[k]
    for q in HUTS[:4]: hut(a, *q, mode)
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); g = VG[mode].split()[:1] + GRASS[{'dusk': 'dawn'}.get(mode, mode)].split()[1:]
    for bx, by, s in ((20, 590, 84), (168, 560, 62), (520, 590, 90), (376, 560, 58)): banana(d, bx, by, s, g[:3], r)
    a = np.asarray(im).astype(float)
    for q in HUTS[4:]: hut(a, *q, mode)
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); banana(d, 524, 790, 170, g[:3], r)
    for i in range(9): q = 150 + i * 17; c = '#' + VG[mode].split()[0]; d.line([(q, 690), (q + 1, 664)], fill=c, width=3); d.line([(150, 672 + i % 2), (286, 672)], fill=c, width=2) if i == 0 else None
    for i in range(420): q, b = r.integers(-5, W + 5), r.uniform(800, 965); L = r.uniform(8, 20); d.line([(q, b), (q + r.uniform(-6, 6), b - L)], fill='#' + g[r.integers(0, len(g))], width=int(r.integers(1, 3)))
    return np.asarray(im).astype(float)
VAL = {k: valley(k) for k in VS}


@once
def cow(lie=False):
    """long-horned zebu, 170x120, feet at y 112"""
    s = blank(120, 170); c = '3c1c10 7c4024 b46c3c dca068 fcd8a8'; o = 30 if lie else 0
    if not lie:
        for x, k in ((40, .6), (54, 1), (104, .6), (118, 1)): m = poly([(x - 6, 66), (x + 7, 66), (x + 4, 90), (x + 5, 112), (x - 4, 112), (x - 3, 90)], 120, 170); put(s, m, c, 8, -.16 if k < 1 else 0, .4)
    else: put(s, poly([(44, 96), (70, 92), (88, 104), (60, 112), (36, 110)], 120, 170), c, 8, -.1, .4)
    put(s, poly([(26, 44 + o), (44, 34 + o), (88, 36 + o), (104, 22 + o), (118, 30 + o), (134, 46 + o), (130, 68 + o * .9), (104, 78 + o), (60, 80 + o), (30, 72 + o)], 120, 170), c, 24, .05 * (n2[:120, :170] > .9), .5)
    for q in ((27, 46 + o), (20, 62 + o), (22, 84 + o * .8)): s[int(q[1]) - 7:int(q[1]) + 9, int(q[0]) - 2:int(q[0]) + 2] = [*hexc('5c2c18'), 255]
    y = 40 + (52 if lie else 0); put(s, poly([(122, 34 + o), (138, y - 14), (152, y - 8), (164, y + 10), (160, y + 18), (148, y + 14), (134, y + 20), (120, 56 + o)], 120, 170), c, 12, 0, .4); s[y - 3:y, 147:150] = [*hexc('100804'), 255]
    for q in ([(142, y - 12), (136, y - 28), (146, y - 42)], [(147, y - 11), (152, y - 26), (163, y - 38)]): k = stroke(q, 2.6, 120, 170); s[k] = [*hexc('f0e4c8'), 255]
    return s
COW, COWL = cow(), cow(True)


def person(c='c84c28 f08c3c', face=True):
    """someone seen from a distance: wrap cloth, head scarf; 60x120, feet at y 116"""
    s = blank(120, 60); a, b = c.split(); sk = '2c1410 5c2c1c 8c4c30'
    for x in (25, 34): put(s, poly([(x - 4, 84), (x + 4, 84), (x + 3, 116), (x - 4, 116)], 120, 60, False), sk, 5)
    put(s, poly([(18, 40), (30, 36), (42, 40), (44, 70), (46, 100), (30, 103), (14, 100), (16, 70)], 120, 60), '240c10 %s %s ffd888' % (a, b), 13, .09 * (np.sin(Y[:120, :60] / 3 + X[:120, :60] / 6) > .6), .4)
    for sd in (-1, 1): put(s, stroke([(30 + sd * 11, 43), (30 + sd * 17, 58), (30 + sd * 14, 74)], 3.6, 120, 60), sk, 4)
    put(s, np.hypot(X[:120, :60] - 30, (Y[:120, :60] - 24)) < 10, sk, 9)
    if face: s[22:25, 25:27] = s[22:25, 33:35] = [*hexc('fff4e0'), 255]; s[23:25, 26:27] = s[23:25, 34:35] = [*hexc('100808'), 255]; s[29:30, 27:33] = [*hexc('f0c8a8'), 255]
    put(s, poly([(18, 22), (22, 9), (30, 6), (39, 9), (42, 22), (30, 18)], 120, 60), '240c10 %s %s ffd888' % (b, a), 7); return s
MAN, WOMAN, LONE = person('2c5c88 5c9cc0'), person(), person('2c5c88 5c9cc0', False)   # LONE is seen from behind


# ------------------------------------------------------------------ 208 metres down: one tall picture
TH = 2700; SURF, BED = 330, 2230                                 # lake surface and lake floor
_Y, _X = np.mgrid[0:TH, 0:W].astype(float)
wall = lambda y: 46 + 120 * np.clip((y - SURF) / (BED - SURF), 0, 1) ** 1.6
depth = lambda y: 208 * (y - SURF) / (BED - SURF)
@once
def tall():
    _t1, _t2, _t3 = noise(TH, W, 34, 41), noise(TH, W, 8, 42), noise(TH, W, 1.6, 43); a = np.zeros((TH, W, 3)); u = np.clip((_Y - SURF) / (BED - SURF), 0, 1)
    a[:] = tone(np.clip(u ** .8 + .03 * _t1 + .012 * _t3, 0, .99), pal('58c4cc 3ca0bc 2880a8 1c6090 184878 143460 10244c 0c183c 0a102c'), .9)
    k = (_Y < SURF + 620) & (_Y > SURF) & (np.sin((_X + .35 * _Y) / 34 + _t1) > .45) & (np.tile(B4, (3, 1))[:TH] < .5 * (1 - (_Y - SURF) / 620)); a[k] = a[k] * .7 + hexc('a0f0e8') * .3
    k = _Y < SURF; a[k] = tone(np.clip(_Y / SURF, 0, .99), pal(SKY['dawn'] if 0 else '2870b0 4894cc 78b8dc b0dce8'), .8)[k]
    hill = 280 - 90 * np.abs(np.sin(_X / 130 + .6)) - 20 * _t1 * .3; k = (_Y < SURF) & (_Y > hill); a[k] = tone(np.clip(.5 + .1 * _t2 + .07 * np.sin(_X / 14 + _t1) + .07 * _t3 - (_Y - hill) / 400, 0, .99), pal(ROCK['day']), .6)[k]
    w = wall(_Y) + 15 * _t1 * .5 + 5 * _t2; k = ((_X < w) | (_X > W - w)) & (_Y > SURF - 26 + 6 * _t2); dd = np.minimum(np.abs(_X - w), np.abs(W - w - _X)); L = np.sin(_Y / 13 + 2 * _t1 + _X / 60)
    c = tone(np.clip(.5 + .16 * L + .1 * _t2 + .05 * _t3 - dd / 190, 0, .99), pal('1c1018 3c2430 685048 a08464 d8c090'), .6) * np.clip(1.05 - .62 * u, .4, 1)[..., None]; a[k] = c[k]; k2 = k & (dd < 3); a[k2] = a[k2] * 1.4 + 12
    k = _Y > BED + 10 * np.sin(_X / 50) + 5 * _t2; v = (_Y - BED) / (TH - BED); a[k] = tone(np.clip(.34 + .5 * v ** 2 + .1 * np.sin(_Y / 10 + 2.5 * _t1) + .07 * _t2, 0, .99), pal('140c18 2c1820 50282c 843c30 c0602c'), .6)[k]
    mg = _Y > 2560 + 26 * np.sin(_X / 80) + 12 * _t1; a[mg] = tone(np.clip(.2 + (_Y - 2540) / 170 + .2 * _t1 * .6, 0, .99), pal('8c1808 d83c0c ff8418 ffc838 fff4a0'), .7)[mg]
    for x0 in (206, 256, 304, 346):                              # cracks that let the gas through
        y = np.arange(BED - 4, 2590); xx = x0 + 16 * np.sin(y / 33. + x0) + 6 * np.sin(y / 11.)
        for q, z in zip(y, xx): a[q, int(z) - 4:int(z) + 4] = hexc('180810'); a[q, int(z) - 2:int(z) + 2] = hexc('ff8a30' if q > 2480 else '902c20')
    return a
TALL = tall(); CRACK = lambda x0, y: x0 + 16 * np.sin(y / 33. + x0) + 6 * np.sin(y / 11.)


@once
def pipe_img():
    a = TALL.copy()
    for y0, y1, x0, x1, p in ((SURF - 90, BED - 110, 258, 282, 'x'),):
        k = (_Y > y0) & (_Y < y1) & (_X >= x0) & (_X < x1); a[k] = tone(np.clip(.25 + .6 * np.abs(np.sin((_X - x0) / (x1 - x0) * np.pi)) ** .7 - .12 * (_X > 272), 0, .99), pal('18202c 3c4c5c 788c98 c0d0d4'), .3)[k]
        k &= (_X >= x0 + 5) & (_X < x1 - 5); a[k] = hexc('081428')
        for y in range(y0 + 40, y1, 120): a[y:y + 7, x0 - 4:x1 + 4] = hexc('e87828'); a[y + 5:y + 7, x0 - 4:x1 + 4] = hexc('84380c')
    for x in range(190, 350, 40): a[SURF - 16:SURF + 14, x + 2:x + 38] = hexc('b87c20'); a[SURF - 16:SURF + 4, x + 2:x + 38] = hexc('f0b838'); a[SURF - 14:SURF - 9, x + 6:x + 34] = hexc('ffe490')
    a[SURF - 24:SURF - 16, 184:356] = hexc('784c28'); a[SURF - 24:SURF - 21, 184:356] = hexc('c89058'); a[SURF - 90:SURF - 24, 262:278] = hexc('98a8b0'); return a
TPIPE = pipe_img()


# ------------------------------------------------------------------ CO2 and water, close
def ball(c, r):
    s = blank(2 * r + 3, 2 * r + 3); y, x = np.mgrid[:2 * r + 3, :2 * r + 3] - r - 1; m = np.hypot(x, y) < r + .4; s[m, :3] = tone(np.clip(.9 - np.hypot(x + r * .35, y + r * .4) / (1.7 * r), 0, .99), pal(c), .4)[m]; s[m, 3] = 255; return s
_C, _O, _H = ball('0c0c14 24283c 4c5470 98a4c0', 13), ball('4c0810 b01c20 f04c38 ffb090', 11), ball('5888b0 a8d0e8 e8f8ff ffffff', 6); _W = ball('0c3480 1c60c0 4098e8 a8e0ff', 10)
def mol(w):
    s = blank(60, 60)
    if w: paste(s, _W, 30, 30, 0, (11.5, 11.5)); [paste(s, _H, 30 + q * 11, 39, 0, (7.5, 7.5)) for q in (-1, 1)]
    else: [paste(s, _O, 30 + q * 17, 30, 0, (12.5, 12.5)) for q in (-1, 1)]; paste(s, _C, 30, 30, 0, (14.5, 14.5))
    return s
CO2, H2O = mol(0), mol(1)


# ------------------------------------------------------------------ a bottle that explains it
@once
def table():
    a = np.zeros((H, W, 3)); a[:] = tone(np.clip(.9 - np.hypot((X - 300) / 420, (Y - 380) / 560) * .8 + .04 * n1, 0, .99), pal('10283c 1c4c60 2c7c84 58aca0 a0d8b8'), .9); k = Y > 770 + 2 * n2; a[k] = tone(np.clip(.72 - (Y - 770) / 330 + .12 * np.sin(Y / 7 + 2.5 * np.sin(X / 90) + n1) + .05 * n3, 0, .99), pal('2c140c 5c3018 90542c c48848 f0c080'), .6)[k]; a[770:774] = hexc('ffdc9c'); return a
TABLE = table(); BOT = poly([(232, 250), (308, 250), (310, 330), (330, 392), (368, 462), (378, 560), (370, 640), (378, 720), (374, 800), (350, 818), (190, 818), (166, 800), (162, 720), (170, 640), (162, 560), (172, 462), (210, 392), (230, 330)]); BIN = binary_erosion(BOT, iterations=7); LIQ = BIN & (Y > 372)


# ------------------------------------------------------------------ the lamp on the sill
@once
def room():
    a = np.zeros((H, W, 3)); v = .5 + .09 * n2 + .05 * n3 + .1 * n1 - .18 * (np.abs(((Y + 30 * ((X // 90) % 2)) % 64) - 32) > 29) - .12 * (np.abs(((X + 45 * ((Y // 64) % 2)) % 90) - 45) > 42)
    a[:] = tone(np.clip(v, 0, .99), pal('3c1810 74341c ac5c30 d88c4c f8bc78'), .6)
    for x0, x1, y0, y1 in ((86, 454, 180, 640),): k = (X > x0 - 26) & (X < x1 + 26) & (Y > y0 - 26) & (Y < y1 + 20); a[k] = tone(np.clip(.55 + .12 * np.sin(X / 5 + n1 * 2) * (Y > y1) + .12 * np.sin(Y / 30) + .1 * np.sin((X if 1 else Y) / 4 + n2), 0, .99), pal('2c1408 5c3014 905824 c48c44'), .5)[k]
    k = (Y > 640) & (Y < 704) & (X > 30) & (X < 510); a[k] = tone(np.clip(.82 - (Y - 640) / 90 + .1 * np.sin(X / 24 + 3 * np.sin(Y / 5)), 0, .99), pal('2c1408 643418 9c602c d09c54 ffd890'), .5)[k]; a[640:644, 30:510] = hexc('ffe4a4'); a[704:716, 30:510] *= .4
    return a
ROOM = room(); WIN = (X > 86) & (X < 454) & (Y > 180) & (Y < 640); BAR = WIN & ((np.abs(X - 270) < 8) | (np.abs(Y - 392) < 7))
@once
def lantern():
    s = blank(); put(s, poly([(196, 590), (344, 590), (356, 640), (350, 664), (190, 664), (184, 640)]), '180c0c 4c2018 984028 d87840 ffc080', 26, 0, .4)
    put(s, poly([(216, 572), (324, 572), (330, 594), (210, 594)], smooth=False), '20100c 6c3820 b87038 f8c070', 10)
    put(s, poly([(226, 352), (246, 320), (294, 320), (314, 352), (306, 366), (234, 366)]), '180c0c 4c2018 984028 d87840 ffc080', 20)
    for sd in (-1, 1): k = stroke([(270 + sd * 76, 606), (270 + sd * 92, 480), (270 + sd * 66, 340), (270 + sd * 30, 318)], 4.6); put(s, k, '180c0c 6c3020 c86c38 ffc080', 5)
    k = stroke([(214, 330), (228, 262), (270, 240), (312, 262), (326, 330)], 3); s[k] = [*hexc('c0a890'), 255]; return s
LAMP = lantern(); GLASS = poly([(238, 366), (302, 366), (322, 430), (326, 500), (304, 572), (236, 572), (214, 500), (218, 430)])


# ------------------------------------------------------------------ another lake, today
@once
def kivu():
    a = land('night'); a[:] = tone(np.clip(Y / 440 + .05 * n1, 0, .99), pal('0a0820 1c1040 401c5c 7c2c60 c04c54'), .9); r = rng(77)
    for _ in range(190): a[r.integers(0, 260), r.integers(0, W)] = hexc(('8ca0d0', 'ffffff')[r.integers(0, 2)])
    d = np.hypot((X - 200) / 1.2, Y - 226); k = (d < 130) & (B4 < .75 * (1 - d / 130)); a[k] = a[k] * .4 + hexc('ff6820') * .6
    for b, pts, c in ((0, [(-20, 440), (60, 350), (150, 250), (176, 232), (224, 232), (252, 252), (340, 356), (420, 440)], '0c0818 241430 44243c 6c3440'), (1, [(300, 440), (380, 372), (450, 330), (560, 300), (560, 440)], '0a0818 1c1230 342040 543048'), (2, [(-20, 440), (-20, 396), (90, 410), (200, 404), (330, 414), (450, 398), (560, 408), (560, 440)], '060612 120c20 20142c')):
        m = poly(pts, smooth=False); a[m] = tone(np.clip(.5 + .2 * np.sin(X / 13 + n1 * 2) + .1 * n2 + .2 * (X - 200) / 300, 0, .99), pal(c), .6)[m]
    a[228:236, 176:226] = hexc('ffb040'); a[225:229, 182:220] = hexc('fff0a0'); return a
KIVU = kivu(); _r = rng(5); CITY = [(int(_r.uniform(0, W)), int(438 - abs(_r.normal(0, 17))), ('ffd070', 'ffb040', 'fff0c0', 'ff8838')[_r.integers(0, 4)], _r.uniform(0, 6)) for _ in range(520)]

if __name__ == '__main__':
    ims = []
    for m in ('night', 'dawn', 'day'):
        a = LAND[m].copy(); water(a, m, 0); f, k = FRONT[m]; a[k] = f[k]; ims.append(a)
    for m in VAL: a = VAL[m].copy(); paste(a, COW, 190, 704, 0, (85, 112), .5); paste(a, COWL, 250, 712, 0, (85, 112), .5); paste(a, WOMAN, 240, 800, 0, (30, 116), .8); paste(a, MAN, 180, 830, 0, (30, 116), .8); ims.append(a)
    ims += [TALL[200:1160], TALL[1740:2700], TPIPE[200:1160]]; a = TABLE.copy(); a[BOT] = a[BOT] * .6 + 60; a[LIQ] = hexc('c05018'); ims.append(a); a = ROOM.copy(); a[WIN] = VAL['night'][WIN]; a[BAR] = hexc('5c3014'); paste(a, LAMP, 0, 0); ims.append(a); a = KIVU.copy(); water(a, 'night', 0); ims.append(a)
    im = Image.new('RGB', (6 * 400, 2 * 711)); [im.paste(Image.fromarray(f.clip(0, 255).astype('uint8')).resize((400, 711), Image.LANCZOS), (i % 6 * 400, i // 6 * 711)) for i, f in enumerate(ims)]; im.save(sys.argv[1])
