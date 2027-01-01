"""Broken Bone - pixel engine. frame(t) -> 270x480 RGB. Shared by storyboard and video."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates, binary_erosion, binary_dilation
from scipy.spatial import cKDTree

W, H, FPS, DUR = 270, 480, 30, 1100 / 30
PAD = 60
CX, FY = 135, 285
Y, X = np.mgrid[0:H, 0:W].astype(float)


def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)


def pal(s):
    return np.array([hexc(c) for c in s.split()])


def rng(s):
    return np.random.default_rng(s)


def noise(h, w, sig, seed):
    n = gaussian_filter(rng(seed).standard_normal((h, w)), sig, mode='wrap')
    return n / n.std()


def ss(a, b, t):
    u = np.clip((t - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def lin(a, b, t):
    return float(np.clip((t - a) / (b - a), 0, 1))


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.


def tone(v, palette, dither=.35):
    """0..1 value -> palette entry with ordered dither"""
    h, w = v.shape
    b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] - .5
    i = np.clip(np.floor(v * len(palette) + b * dither), 0, len(palette) - 1).astype(int)
    return palette[i]


def voro(h, w, sx, sy, seed, jit=.38, asp=1.):
    """jittered hex grid voronoi: id, d1, d2, offsets to the seed"""
    r = rng(seed)
    p = []
    for j in range(-1, int(h / sy) + 2):
        for i in range(-1, int(w / sx) + 2):
            p.append(((i + .5 * (j % 2)) * sx + r.uniform(-jit, jit) * sx,
                      (j * sy + r.uniform(-jit, jit) * sy) * asp))
    p = np.array(p)
    yy, xx = np.mgrid[0:h, 0:w]
    d, k = cKDTree(p).query(np.c_[xx.ravel(), yy.ravel() * asp], k=2)
    a = p[k[:, 0]]
    s = (h, w)
    return (k[:, 0].reshape(s), d[:, 0].reshape(s), d[:, 1].reshape(s),
            xx - a[:, 0].reshape(s), yy - a[:, 1].reshape(s) / asp)


# ------------------------------------------------------------------ textures
TH = H + 2 * PAD
TY, TX = np.mgrid[0:TH, 0:W].astype(float)
RY = TY - PAD


def packed_cells(seed, size=6, p='2a040b 4d0812 7d0f1c a81b28 cc3338 ee6a5f'):
    i, d1, d2, ox, oy = voro(TH, W, size, size * .87, seed, .16)
    v = 1 - d1 / (size * .62)
    v = v * .62 + .2 - (ox + oy) * .05
    c = tone(np.clip(v, 0, .8), pal(p), .2)
    c[(d2 - d1) < .9] = pal(p)[0] * .5 + pal(p)[1] * .5
    hi = (np.abs(ox + 1.4) < .8) & (np.abs(oy + 1.4) < .8)
    c[hi] = pal(p)[-1]
    c *= (1 + .09 * np.sign(noise(TH, W, 9, seed + 1)))[..., None]
    return c


RBC = packed_cells(3)
CLOT = packed_cells(3, p='1d060a 350a10 561019 731b22 8a2c2c a8483f')


VM = np.zeros((TH, W), int)                                    # vessel lumen: -1 artery, 1 vein


def make_soft():
    wob = 2.2 * np.sin(RY / 31) + 1.3 * np.sin(RY / 13 + 1)
    side = np.where(TX < CX, -1, 1)
    d = np.abs(TX - CX + .5) + wob * np.where(side < 0, 1, .8)
    img = np.zeros((TH, W, 3))
    # muscle: vertical striated fibres
    fw = 9.
    wav = 1.5 * np.sin(RY / 44 + np.floor(d / 27)) + d
    fi = np.floor(wav / fw)
    fx = (wav / fw) % 1
    rr = rng(8).uniform(-.1, .1, 60)
    v = .82 - 1.5 * (fx - .42) ** 2 * 2 + rr[fi.astype(int) % 60]
    stri = ((RY + np.abs(fx - .5) * 6 + rr[fi.astype(int) % 60] * 30) % 4) < 1.1
    v = v - .17 * stri + .04 * noise(TH, W, 1.2, 4)
    mp = pal('3d0711 650f1c 8b1a24 aa2a2d c13d38 d85f50')
    img[:] = tone(np.clip(v, 0, .99), mp, .3)
    img[(fx < .11)] = hexc('3a0610')
    r = rng(5)
    for _ in range(150):                         # muscle nuclei
        x, y = r.integers(0, W), r.integers(0, TH)
        if 50 < d[y, x] < 95 and .2 < fx[y, x] < .8:
            img[y:y + 5, x:x + 2] = hexc('4a1236')
            img[y:y + 2, x] = hexc('7d2b5e')
    # long vessels inside the muscle
    for s, c0, hw, ps in ((-1, 72, 6.5, '5a0712 9c1220 c9262b e8544b ffa08d'),
                          (1, 76, 6, '1d1638 33285e 4c3f85 6d61aa a79fd6')):
        q = d - c0 - 2.5 * np.sin(RY / 37)
        m = (side == s) & (np.abs(q) < hw)
        p = pal(ps)
        img[m] = p[1]
        img[m & (np.abs(q) > hw - 1.1)] = hexc('24040c')
        w1 = m & (np.abs(q) <= hw - 1.1) & (np.abs(q) > hw - 2.6)
        img[w1] = p[3]
        img[m & (q * s < -hw + 2.6) & (q * s > -hw + 1.1)] = p[4]
        k = m & (np.abs(q) <= hw - 2.6)
        VM[k] = s
        img[k] = (RBC if s < 0 else RBC[:, :, [0, 1, 2]] * [.55, .6, 1.5] + [5, 5, 25])[k].clip(0, 255)
    # nerve
    q = d - 90 - 2 * np.sin(RY / 25)
    m = np.abs(q) < 2.2
    img[m] = hexc('d9a72e')
    img[m & (q > .8)] = hexc('8a5b14')
    img[m & (np.abs(q + 1) < .6)] = hexc('ffe27a')
    # fascia
    img[(d > 97) & (d < 100)] = hexc('e9c9b4')
    img[(d > 99) & (d < 100)] = hexc('a5606a')
    # fat
    i, d1, d2, ox, oy = voro(TH, W, 11, 12, 21, .3)
    f = tone(np.clip(.78 - d1 / 14 - (ox + oy) * .03 + rng(2).uniform(-.1, .1, 9999)[i], 0, .99),
             pal('9a5a1e c98a2c e5b244 f5cf66 ffe9a0'), .3)
    f[(d2 - d1) < 1.6] = hexc('b0605a')
    f[((d2 - d1) >= 1.6) & ((d2 - d1) < 2.5)] = hexc('a4672a')
    m = (d >= 100) & (d < 115)
    img[m] = f[m]
    # dermis with capillary loops
    m = (d >= 115) & (d < 125)
    dm = tone(.5 + .16 * noise(TH, W, 1.6, 31), pal('a3415a bf5a6c d67a82 e69a98'), .4)
    img[m] = dm[m]
    loop = np.abs((RY % 17) - 8.5)
    cap = m & (np.abs(loop - (125 - d) * .55) < 1.5)
    img[cap] = hexc('7d0f1f')
    img[cap & (loop < (125 - d) * .55)] = hexc('c92d35')
    img[(d >= 115) & (d < 117)] = hexc('8c1a2b')
    # epidermis
    i, d1, d2, ox, oy = voro(TH, W, 5.4, 6, 41, .2)
    e = tone(np.clip(.9 - d1 / 7, 0, .99), pal('a83c62 d0607f ec8ea0 f9b7bd'), .2)
    e[(d2 - d1) < .9] = hexc('8e2f55')
    e[d1 < 1.3] = hexc('7c2450')
    edge = 125 + 1.8 * np.sin(RY / 8.5 * 3.14159)
    m = d >= edge
    img[m] = e[m]
    img[(d >= edge - 1.1) & (d < edge)] = hexc('ffd9cf')
    m = d >= 132.5
    img[m] = hexc('e3b478')
    img[m & ((RY + 3 * np.sin(TX)) % 7 < 1)] = hexc('9f6a3c')
    return img


def trabec(seed, sx, sy, th, bone='8a6a4c c9ab7e ecd9b0 fff6dc', hole='3a0a14 64121d 8c2029'):
    i, d1, d2, ox, oy = voro(TH, W, sx, sy, seed, .42)
    e = d2 - d1
    g = tone(np.clip(1 - e / th * .8 - (ox + oy) * .02, 0, .99), pal(bone), .3)
    h = tone(np.clip(.95 - d1 / sx * 1.3, 0, .99), pal(hole), .4)
    yel = rng(seed + 1).random(9999)[i] < .24
    hy = tone(np.clip(1 - d1 / sx * 1.2, 0, .99), pal('b0701f e0a63c ffd873'), .3)
    h[yel] = hy[yel]
    return np.where((e < th)[..., None], g, h)


def make_bone():
    d = np.abs(TX - CX + .5)
    img = trabec(51, 11, 13, 2.7)
    grain = .68 + .09 * gaussian_filter(rng(6).standard_normal((TH, W)), (9, .6)) / .09 * .35
    sh = -.0052 * (TX - CX + 30)
    sh = sh - .12 * ss(38, 44, d)
    c = tone(np.clip(grain + sh, 0, .99), pal('8f7350 b99b6d d9c193 efdfb7 fbf3d8 fffdf0'), .5)
    m = d > 25 + 1.6 * np.sin(RY / 7) + 1.1 * np.sin(RY / 3.1 + 1)
    img[m] = c[m]
    en = m & (d < 27.5 + 1.6 * np.sin(RY / 7))
    img[en] = hexc('b88f62')
    r = rng(77)
    for s in (-1, 1):                            # haversian canals: blood-filled dashes
        for lane in (30.5, 35.5, 40.5):
            y = r.integers(-5, 20)
            while y < TH:
                L = r.integers(13, 27)
                x = int(CX + s * lane)
                y0, y1 = max(y, 0), min(y + L, TH)
                if y1 > y0:
                    img[y0:y1, x - 1:x + 2] = hexc('fffdf0')
                    img[y0 + 1:y1 - 1, x - 1:x + 1] = hexc('7d1220')
                    img[y0 + 1:y1 - 1:3, x] = hexc('e0524a')
                y += L + r.integers(8, 20)
    for _ in range(330):                         # lacunae
        x, y = r.integers(CX - 43, CX + 43), r.integers(0, TH - 3)
        if d[y, x] > 29:
            img[y:y + 2, x] = hexc('9c7c56')
    img[d > 43] = hexc('6b4a32')
    return img


SOFT = make_soft()
BONE = make_bone()
PERI = tone(.5 + .2 * noise(TH, W, (4, .7), 91), pal('a9782f dcae4f f6d988 fff3c4'), .4)
WOVEN = trabec(61, 7.5, 7.5, 2.9, hole='5a1420 8c2230 b43a3e')


def make_cart():
    i, d1, d2, ox, oy = voro(TH, W, 11, 10, 71, .36)
    c = tone(np.clip(.58 + .11 * noise(TH, W, 2, 72) - d1 * .012, 0, .99),
             pal('2f6f86 4b98a8 76bdc2 a5d9d4 d3f2e8'), .5)
    a = np.hypot(ox * 1.15, oy)
    c[a < 3.9] = hexc('e6fbf2')
    c[a < 3.1] = hexc('2a5a78')
    c[(a < 2.5)] = hexc('6e8fc0')
    c[np.hypot(ox + .4, oy + .4) < 1.1] = hexc('1f2f5c')
    return c


CART = make_cart()
_r = rng(12)
JAG = np.interp(np.arange(W + 120), np.arange(0, W + 124, 5),
                np.cumsum(_r.choice([-1, 1], size=len(np.arange(0, W + 124, 5))) * _r.uniform(1, 6, len(np.arange(0, W + 124, 5)))) * .5)
JAG = JAG - np.interp(np.arange(W + 120), [135, 255], [JAG[CX + 60 - 44], JAG[CX + 60 + 44]])


def fline(x):
    return FY - .36 * (x - CX) + JAG[np.clip(np.rint(x).astype(int) + 60, 0, W + 119)]


N1 = noise(H, W, 11, 101)
N2 = noise(H, W, 4, 102)
N3 = noise(H, W, 2.2, 103)
CELLN = rng(104).random(9999)[voro(H, W, 7, 7, 105)[0]]


# ------------------------------------------------------------------ sprites
class Cv:
    def __init__(s, img):
        s.a = img

    def blob(s, x, y, R, p, t=0, seed=0, lob=.22, nuc=1, sx=1., sy=1., rot=0, ncol='5a2410 8a3f18'):
        R2 = int(R * 1.7 * max(sx, sy)) + 2
        x0, x1, y0, y1 = int(max(x - R2, 0)), int(min(x + R2, W)), int(max(y - R2, 0)), int(min(y + R2, H))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        u, v = xx - x, yy - y
        c, q = np.cos(rot), np.sin(rot)
        u, v = (c * u + q * v) / sx, (-q * u + c * v) / sy
        th = np.arctan2(v, u)
        r = np.hypot(u, v)
        rad = R * (1 + lob * np.sin(3 * th + seed + t * 1.7) + lob * .7 * np.sin(5 * th - seed * 2 + t * 2.3)
                   + lob * .45 * np.sin(8 * th + seed * 3 - t))
        k = r < rad
        P = pal(p)
        rel = r / np.maximum(rad, .1)
        val = .95 - rel * .55 - (xx - x + yy - y) / (R * 6)
        col = tone(np.clip(val, 0, .99), P[1:], .3)
        col[rel > 1 - 1.25 / R] = P[0]
        offs = {1: [(0, 0)], 3: [(-.42, .05), (.05, -.3), (.45, .1)]}.get(nuc, [])
        for ox, oy in offs:
            nr = np.hypot(u - ox * R, v - oy * R) / (R * (.36 if nuc == 1 else .23))
            n2 = pal(ncol)
            col[nr < 1] = n2[1]
            col[nr < .72] = n2[0]
        s.a[y0:y1, x0:x1][k] = col[k]

    def rect(s, x, y, w, h, c):
        x, y = int(round(x)), int(round(y))
        if x + w > 0 and y + h > 0:
            s.a[max(y, 0):max(y + h, 0), max(x, 0):max(x + w, 0)] = hexc(c)

    def line(s, pts, c, w=1):
        im = Image.fromarray(s.a.clip(0, 255).astype('uint8'))
        ImageDraw.Draw(im).line([tuple(p) for p in pts], fill=tuple(int(v) for v in hexc(c)), width=w)
        s.a[:] = np.asarray(im)


F5 = dict(A='7E1111117E', B='7F49494936', C='3E41414122', D='7F4141221C', E='7F49494941', F='7F09090901',
          G='3E4149497A', H='7F0808087F', I='00417F4100', J='2040413F01', K='7F08142241', L='7F40404040',
          M='7F020C027F', N='7F0408107F', O='3E4141413E', P='7F09090906', Q='3E4151215E', R='7F09192946',
          S='4649494931', T='01017F0101', U='3F4040403F', V='1F2040201F', W='3F4038403F', X='6314081463',
          Y='0708700807', Z='6151494543')
F5['-'] = '0808080808'


def text(a, x, y, s, col='ffffff'):
    def put(dx, dy, c):
        for i, ch in enumerate(s):
            if ch == ' ':
                continue
            g = F5[ch]
            for k in range(5):
                b = int(g[2 * k:2 * k + 2], 16)
                for r in range(7):
                    if b >> r & 1:
                        px, py = x + i * 6 + k + dx, y + r + dy
                        if 0 <= px < W and 0 <= py < H:
                            a[py, px] = c
    for o in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
        put(*o, hexc('060b10'))
    put(0, 0, hexc(col))


def hud(a, s, mode, t):
    w = 20 + len(s) * 6 + 6
    a[32:49, 8:8 + w] = hexc('060b10')
    a[32, 8:8 + w] = a[48, 8:8 + w] = hexc('2e4450')
    a[32:49, 8] = a[32:49, 8 + w - 1] = hexc('2e4450')
    n = 1 if mode == 'slow' else 2
    for k in range(n):
        for i in range(5):
            x = 13 + k * 6 + (4 - i if mode == 'rew' else i)
            a[36 + i:45 - i, x] = 255
    text(a, 13 + n * 6 + 3, 37, s)


# label, t0, t1, text x, target fn -> (x, y)
LABELS = [
    ('RADIUS BONE', 3.0, 4.45, 176, (172, 190)),
    ('FRACTURE', 5.45, 6.95, 176, (160, 273)),
    ('TORN VESSELS', 7.35, 8.9, 20, (97, 268)),
    ('PLATELETS', 9.5, 11.0, 190, (181, 250)),
    ('HEMATOMA', 12.0, 13.5, 24, (82, 298)),
    ('BONE SET', 14.3, 15.7, 180, (164, 335)),
    ('MACROPHAGES', 16.9, 18.4, 20, None),
    ('SOFT CALLUS', 19.3, 20.9, 184, (193, 284)),
    ('OSTEOCLASTS', 21.9, 23.3, 20, (104, 265)),
    ('OSTEOBLASTS', 23.9, 25.3, 184, (207, 272)),
    ('HARD CALLUS', 26.0, 27.6, 22, (79, 288)),
    ('REMODELING', 29.0, 30.7, 184, (180, 290)),
    ('HEALED BONE', 33.9, 35.3, 182, (122, 262)),
]
HUDS = [(2.3, 2.95, 'REWIND', 'rew'), (2.95, 5.2, 'SLOW', 'slow'), (5.2, 11.5, 'MINUTES', 'ff'),
        (11.5, 16, 'HOURS', 'ff'), (16, 21.4, 'DAYS', 'ff'), (21.4, 28.2, 'WEEKS', 'ff'),
        (28.2, 31.9, 'MONTHS', 'ff'), (32.2, 35.5, 'MONTHS LATER', 'ff')]


def overlay(a, t):
    for t0, t1, s, m in HUDS:
        if t0 <= t < t1:
            hud(a, s, m, t)
    for s, t0, t1, lx, tg in LABELS:
        if t0 <= t < t1:
            tx, ty = tg if tg else mac_pos(0, t)
            ly = 60
            n = int((t - t0 - .15) * 24)
            p = lin(t0, t0 + .2, t)
            ax, ay = (lx + len(s) * 6 - 4 if lx < 100 else lx + 4), ly + 10
            if s == 'RADIUS BONE':
                ax = lx + 2
            ex, ey = ax + (tx - ax) * p, ay + (ty - ay) * p
            k = int(max(abs(ex - ax), abs(ey - ay))) + 1
            xs, ys = np.rint(np.linspace(ax, ex, k)).astype(int), np.rint(np.linspace(ay, ey, k)).astype(int)
            for o in (-1, 1):
                a[ys, np.clip(xs + o, 0, W - 1)] = hexc('10161c')
            a[ys, xs] = 255
            if p >= 1:
                x, y = int(tx), int(ty)
                a[y - 2:y + 3, x - 2:x + 3] = hexc('10161c')
                a[y - 1:y + 2, x - 1:x + 2] = 255
            if n > 0:
                if t > 32:                                          # dark plate over the bright sky
                    a[ly - 4:ly + 11, lx - 5:lx + 6 * len(s[:n]) + 4] = hexc('060b10')
                text(a, lx, ly, s[:n])


# ------------------------------------------------------------------ micro scene
def mac_pos(i, t):
    u = t * .9 + i * 1.7
    bx, by = [(82, 262), (186, 316), (92, 330), (182, 246), (134, 286), (72, 300)][i]
    e = 1 - ss(15.9 + i * .12, 17.0 + i * .12, t)
    side = -1 if bx < CX else 1
    return bx + 7 * np.sin(u) + side * e * 90, by + 8 * np.cos(u * 1.3) + e * 30


PART = [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(.4, 1), r.uniform(0, 1)) for r in [rng(200)] for _ in range(150)]
CHORDS = []
for _i in range(95):
    _a, _b = _r.uniform(0, 6.283), _r.uniform(1.8, 4.4)
    CHORDS.append((_a, _a + _b, _r.uniform(-9, 9)))


def state(t):
    """all simulation variables as functions of time"""
    if t < 2.3:
        q = 5.25 + (t - 2) * .5
    elif t < 2.95:
        q = 5.4 - 2.45 * ((t - 2.3) / .6)      # rewind
        q = max(q, 2.95)
    else:
        q = t
    s = dict(q=q)
    s['bow'] = 11 * ss(3.3, 4.5, q) * (1 - ss(4.58, 4.66, q))
    s['crack'] = lin(4.1, 4.6, q)
    sn = lin(4.6, 4.8, q)
    wob = np.exp(-max(q - 4.8, 0) * 5) * np.cos(max(q - 4.8, 0) * 26) if q > 4.8 else 1
    setb = ss(13.9, 14.9, q)
    s['dx'] = (23 * sn + 3 * (wob - 1) * (q > 4.8)) * (1 - setb)
    s['rot'] = .1 * sn * (1 - setb)
    s['gap'] = 15 * sn - 6 * setb
    s['hem'] = ((.3 * ss(4.6, 4.9, q) + .7 * ss(4.8, 7.8, q)) * .86 + .14 * ss(9, 13, q)) * (1 - ss(27.8, 30.5, q))
    s['clot'] = ss(8.5, 13, q)
    s['fib'] = lin(10.4, 13.2, q)
    s['soft'] = ss(17.6, 20.6, q)
    s['shrink'] = ss(18, 26.5, q)
    s['hard'] = lin(24.2, 27.6, q)
    s['vess'] = lin(21.2, 24.5, q)
    s['rem'] = lin(28.5, 31.2, q)
    return s


def micro(t):
    s = state(t)
    q = s['q']
    broken = q > 4.6
    # inverse warp
    bell = np.exp(-((Y - FY) / 92) ** 2)
    edge = np.clip(1.25 - np.abs(X - CX) / 106, 0, 1)
    wx = X + s['bow'] * bell * edge
    ys = ss(FY - 40, FY + 40, Y)
    lowx = s['dx'] + s['rot'] * (Y - FY)
    soft_s = ys * edge
    sx, sy = wx - lowx * soft_s, Y.copy()
    jolt = 0
    if 4.6 < q < 5.1:
        jolt = np.exp(-(q - 4.6) * 7) * 3
        sx = sx + jolt * np.sin(Y / 9 - q * 60)

    def samp(T, x, y):
        return T[np.clip(np.rint(y + PAD).astype(int), 0, TH - 1), np.clip(np.rint(x).astype(int), 0, W - 1)]

    a = samp(SOFT, sx, sy).copy()
    vm = samp(VM, sx, sy)                                          # blood keeps flowing
    fa, fv = samp(RBC, sx, (sy - t * 34) % H), samp(RBC, sx, (sy + t * 20) % H)
    a[vm < 0] = fa[vm < 0]
    a[vm > 0] = (fv * [.55, .6, 1.5] + [5, 5, 25]).clip(0, 255)[vm > 0]
    # shadow next to bone for depth
    near = np.abs(sx - CX + .5)
    a *= (1 - .35 * (1 - ss(48, 60, near)))[..., None]

    # haematoma
    fl = fline(X)
    R = s['hem']
    shr = s['shrink']
    if R > 0:
        ax, by = 96 * (1 - .42 * shr), 112 * (1 - .5 * shr)
        met = np.hypot((X - CX - 6) / ax, (Y - FY) / by) + .085 * N1 + .035 * N2
        hm = (met < R) & (near < 118)
        flow = (q - 4.6) * 9 * (1 - ss(8, 11, q)) if broken else 0
        ang = np.sign(X - CX)
        ba = samp(RBC, X - ang * (flow % 6), Y)
        bb = samp(CLOT, X, Y)
        bl = np.where((CELLN < s['clot'])[..., None], bb, ba)
        a[hm] = bl[hm]
        rim = hm & ~binary_erosion(hm, iterations=2)
        a[rim] = hexc('36060f')
        rim2 = binary_erosion(hm, iterations=2) & ~binary_erosion(hm, iterations=3)
        a[rim2] = hexc('b5323a')

    # callus
    prof = np.exp(-(np.abs(Y - FY) / 50) ** 2.6)
    dd = np.abs(X - CX + .5)
    bul = 27 * (1 - .84 * ss(28.6, 31.2, q))
    cal = (dd < 43 + bul * prof + 1.2 * N3 * prof) & (np.abs(Y - FY) < 66 + 5 * N2)
    core = (dd < 43) & (np.abs(Y - FY) < 40 + 4 * N2)
    callus = np.zeros((H, W), bool)
    if s['soft'] > 0:
        grow = np.hypot((X - CX) / 78, (Y - FY) / 74) + .09 * N2
        callus = (cal | core) & (grow < s['soft'] * 1.25)
        tex = samp(CART, X, Y)
        hk = (CELLN * .35 + .65 * np.clip(1 - dd / 72, 0, 1)) < s['hard'] * 1.05 if s['hard'] else np.zeros((H, W), bool)
        hk = (CELLN * .35 + .65 * np.clip(dd / 72, 0, 1)) > 1 - s['hard'] * 1.02 if s['hard'] else hk
        tex = np.where(hk[..., None], samp(WOVEN, X, Y), tex)
        a[callus] = tex[callus]
        ed = callus & ~binary_erosion(callus)
        a[ed] = hexc('3c2030')
        e2 = binary_erosion(callus) & ~binary_erosion(callus, iterations=3)
        a[e2 & (hk if s['hard'] else False)] = hexc('fff3cf')
        a[e2 & ~(hk if s['hard'] else np.zeros((H, W), bool))] = hexc('b9e8de')

    # bone fragments
    lx, ly = X - s['dx'] - s['rot'] * (Y - FY), Y - s['rot'] * 0 - s['gap'] * .5
    ly = ly + s['rot'] * (X - CX)
    upx, upy = X + s['bow'] * bell, Y + s['gap'] * .5
    res = ss(21.6, 24, q) * 4.5                                  # osteoclasts nibble the dead ends
    nib = res * (1 + .55 * N2)
    for (bx, byy, up) in ((lx, ly, False), (upx, upy, True)):
        db = np.abs(bx - CX + .5)
        bf = fline(bx)
        if not broken:
            sel = np.ones((H, W), bool) if up else np.zeros((H, W), bool)
        else:
            sel = (byy < bf - nib * .6) if up else (byy > bf + nib * .6)
        bm = sel & (db < 44)
        pm = sel & (db >= 44) & (db < 48)
        if broken:                                                # periosteum peels at the break
            peel = np.abs(byy - bf) < 14 + 4 * np.sin(bx)
            pm &= ~peel
        a[pm] = samp(PERI, bx, byy)[pm]
        a[bm] = samp(BONE, bx, byy)[bm]
        if broken:
            dist = np.abs(byy - bf) - nib * .6
            lip = bm & (dist < 1.3)
            a[lip] = hexc('4a2a24')
            a[bm & (dist >= 1.3) & (dist < 2.6) & (db > 27)] = hexc('fffdf0')

    # remodel: woven -> compact, medulla reopens
    if s['rem'] > 0:
        zone = (np.abs(Y - FY) < 78)
        g = CELLN * .5 + .5 * np.clip(np.abs(Y - FY) / 78, 0, 1)
        rv = zone & (dd < 44) & (1 - g < s['rem'] * 1.03)
        a[rv] = samp(BONE, X, Y)[rv]
        if s['rem'] > .55:
            pv = zone & (dd >= 44 + bul * prof) & (dd < 48 + bul * prof) & (CELLN < (s['rem'] - .55) / .4)
            a[pv] = samp(PERI, X, Y)[pv]
            outer = zone & (dd >= 43) & (dd < 44 + bul * prof) & (CELLN < (s['rem'] - .55) / .4)
            a[outer] = samp(BONE, CX + (dd - 10), Y)[outer]

    c = Cv(a)
    r = rng(300)
    # crack before the snap
    if 0 < s['crack'] and not broken:
        xs = np.arange(CX + 43, CX + 43 - int(88 * s['crack']), -1)
        by = 11 * 0 + fline(xs)
        xo = xs - s['bow']
        for k in range(len(xs)):
            w = 1 + int((1 - k / 88) * 3 * s['crack'])
            yy = int(by[k])
            a[yy - 1:yy + w + 1, int(xo[k])] = hexc('fff8e0')
            a[yy:yy + w, int(xo[k])] = hexc('14060a')
        for k0, sg in ((18, 1), (34, -1), (55, 1), (70, -1)):
            if len(xs) > k0:
                n = min(len(xs) - k0, 16)
                c.line([(xo[k0], by[k0]), (xo[k0] - n * .5, by[k0] + sg * n * .5), (xo[k0] - n * .6, by[k0] + sg * n)], '2a0e10')
    # stress waves
    if 3.05 < q < 4.6 and t > 2.9:
        for k in range(4):
            yy = 480 - ((q - 3.05) * 330 - k * 62)
            if 90 < yy < 478:
                for x in range(CX - 46, CX + 46):
                    yq = int(yy + ((x - CX) / 46) ** 2 * 11)
                    if yq < H and (x + k) % 5 < 4:
                        xx = int(x - s['bow'] * np.exp(-((yq - FY) / 92) ** 2))
                        a[yq:yq + 2, xx] = hexc('fff6b8' if k == 0 else 'ffd45e')
    # blood burst, splinters
    if 4.6 < q < 9.2 and t > 2.9 or t < 2.3:
        for i, (ux, uy, sp, ph) in enumerate(PART):
            T = ((q - 4.6) * (.55 + .5 * sp) + (ph if q > 5.3 else ph * .25)) % 1.0
            if q > 8 and i % 3:
                continue
            fade = 1 - T
            x = CX + ux * 42 + np.sign(ux) * T * 62 * sp * max(R, .6)
            y = fline(np.array([CX + ux * 42.]))[0] + uy * 60 * T * max(R, .6) + 10 * T
            if fade > .1:
                c.rect(x, y, 3, 3, '8f1420')
                c.rect(x, y, 2, 2, 'e8413f')
                c.rect(x, y, 1, 1, 'ffb0a0')
    if broken and q < 23:
        f = ss(4.6, 4.95, q)
        gone = ss(21.6, 23, q)
        for i in range(15):
            if i / 15 < gone:
                continue
            u, v, z = r.uniform(-1, 1), r.uniform(-1, 1), r.integers(3, 7)
            x, y = CX + 8 + u * 44 * (.4 + .6 * f) + u * 15 * f, FY - .36 * (u * 44) + v * 15 * f
            for k in range(z):
                c.rect(x + k, y + k * v, max(z - k, 1), 1, 'fffbe6' if k < z // 2 else 'b39468')
            c.rect(x, y + z * .7, z, 1, '4a2a24')
    if 4.58 < q < 4.78 and t > 2.9:                              # snap flash
        for i in range(26):
            an = i * 6.283 / 26 + .1
            r0, r1 = 22 + 200 * (q - 4.58), 60 + (i % 3) * 30 + 260 * (q - 4.58)
            c.line([(CX + np.cos(an) * r0, FY + np.sin(an) * r0), (CX + np.cos(an) * r1, FY + np.sin(an) * r1)],
                   'ffffff' if i % 2 else 'ffe27a', 2)
    # platelets
    if 8.9 < q < 19:
        for i in range(64):
            if i / 64 > lin(8.9, 10.8, q) or i / 64 < ss(17, 19, q):
                continue
            an = i * 2.399
            e = 1 - ss(8.9 + i / 45, 9.4 + i / 45, q)
            rr = .72 + .2 * ((i * 7) % 10) / 10 + .5 * e
            x, y = CX + 6 + np.cos(an) * 70 * rr, FY + np.sin(an) * 84 * rr
            if abs(x - CX) < 50 and abs(y - FY) > 22:
                x = CX + np.sign(x - CX) * (52 + i % 9)
            x += np.sin(q * 2 + i)
            c.rect(x - 2, y - 2, 6, 6, '7a4310')
            c.rect(x - 3, y, 8, 2, 'f2b43c')
            c.rect(x, y - 3, 2, 8, 'f2b43c')
            c.rect(x - 1, y - 1, 4, 4, 'ffd970')
            c.rect(x, y, 1, 1, 'fffbe0')
    # fibrin
    if s['fib'] > 0 and q < 20.5:
        n = int(len(CHORDS) * s['fib'] * (1 - ss(18, 20.5, q)))
        im = Image.fromarray(a.clip(0, 255).astype('uint8'))
        dr = ImageDraw.Draw(im)
        col = ('fff4d6', 'e6c793') if q < 16 else ('dcc29a', 'b89468')
        mask = ~binary_dilation(np.abs(a - a).sum(2) > 0)
        keep = a.copy()
        for i in range(n):
            a0, a1, sg = CHORDS[i]
            p0 = (CX + 6 + 84 * np.cos(a0), FY + 96 * np.sin(a0))
            p1 = (CX + 6 + 84 * np.cos(a1), FY + 96 * np.sin(a1))
            pm_ = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + sg)
            dr.line([p0, pm_, p1], fill=tuple(int(v) for v in hexc(col[i % 2])))
        b = np.asarray(im).astype(float)
        fragm = (((Y < fl - s['gap'] * .5) & (np.abs(X - CX) < 46)) |
                 ((ly > fline(lx)) & (np.abs(lx - CX) < 46)))
        met_ok = np.hypot((X - CX - 6) / 92, (Y - FY) / 106) + .085 * N1 < R
        k = met_ok & ~fragm & ~callus
        a[k] = b[k]
    # white cells + macrophages
    if 15.6 < q < 21:
        for i in range(12):
            e = ss(15.6, 16.6, q)
            out = ss(18.6, 20.6, q)
            an = i * 2.4 + .3
            x = CX + np.cos(an) * (70 + 60 * (1 - e) + 50 * out) + 4 * np.sin(q * 2 + i)
            y = FY + np.sin(an) * 78 + 4 * np.cos(q * 1.7 + i)
            c.blob(x, y, 4.6, '5a3040 c9a0a8 f0d8d8 ffffff', q * 2, i, .2, 1, ncol='6a4a9a 9a7ac0')
    if 15.9 < q < 21.5:
        for i in range(6):
            x, y = mac_pos(i, q)
            x += np.sign(x - CX) * 110 * ss(19.6, 21.4, q)
            c.blob(x, y, 10.5, '5a2a08 b0661a e08f2a f7b64a ffe08a', q, i * 1.9, .17, 1, 1.15, .9, i + q * .25)
    # new vessels
    if s['vess'] > 0 and q < 31:
        keepv = 1 - lin(29, 31, q)
        for i, (x0, y0, x1, y1) in enumerate([(50, 232, 104, 268), (222, 240, 170, 276), (48, 338, 100, 306),
                                              (224, 338, 172, 300), (60, 285, 92, 287), (214, 290, 182, 290)]):
            g = s['vess'] * keepv
            n = int(40 * g)
            pts = [(x0 + (x1 - x0) * u + 3 * np.sin(u * 9 + i), y0 + (y1 - y0) * u + 4 * np.sin(u * 7 + i)) for u in np.linspace(0, 1, 41)[:n + 1]]
            if len(pts) > 2:
                c.line(pts, '4d0812', 4)
                c.line(pts, 'd63a3a', 2)
                for k in range(int(q * 12) % 5, len(pts), 5):
                    c.rect(pts[k][0], pts[k][1], 1, 1, 'ffb9a8')
    # osteoclasts
    if 21.4 < q < 25.6:
        e = ss(21.4, 22.1, q) * (1 - ss(24.6, 25.6, q))
        for i, (ox, side) in enumerate([(-31, -1), (30, -1), (-28, 1), (33, 1)]):
            x = CX + ox + 2 * np.sin(q * 2.2 + i)
            y = fline(np.array([CX + ox]))[0] + side * (9 + 3 * ss(21.6, 24, q))
            if e > .1:
                c.blob(x, y - side * 2, 12 * e, '3a0f3a 7a2a6a a8488a d070a8 f0a0c8', q, i * 2, .07, 3, 1.15, .78, 0, '3a0f4a 6a2a7a')
                for k in range(9):
                    u = (q * 1.5 + k * .37) % 1
                    c.rect(x - 11 + k * 2.7, y + side * (6 - 10 * u) * -1, 2, 2, 'c8f06a' if k % 2 else '8fd044')
    # osteoblasts lining the callus
    if 23.3 < q < 30.6:
        for sd in (-1, 1):
            for i in range(13):
                on = ss(23.3 + i * .05, 23.8 + i * .05, q) * (1 - ss(28.8 + i * .09, 29.3 + i * .09, q))
                if on < .5:
                    continue
                y = FY - 54 + i * 9
                x = CX + sd * (43 + bul * np.exp(-(abs(y - FY) / 50) ** 2.6) + 3) + .6 * np.sin(q * 5 + i)
                c.rect(x - 4, y - 4, 9, 9, '0b3b3a')
                c.rect(x - 3, y - 3, 7, 7, '2fb59a')
                c.rect(x - 3, y - 3, 7, 2, '8ff0cf')
                c.rect(x - 1, y - 1, 3, 3, '0f5a55')
    # cast padding seen at the frame edges
    cst = ss(14.6, 15.4, q)
    if cst > 0:
        w = int(9 * cst)
        for sl in (slice(0, w), slice(W - w, W)):
            a[:, sl] = tone(.72 + .15 * np.sin(Y / 2.5 + X)[:, sl] * .8, pal('8fa3ad c4d2d6 e8f0ee ffffff'), .4)
        a[:, w - 1:w] = a[:, W - w:W - w + 1] = hexc('4a5a66')
    # dark space above the slice
    top = 86 + 2 * np.sin(X / 17) + 1.2 * np.sin(X / 5)
    bt = 80 + ((X - CX) / 46) ** 2 * 4
    top = np.where(np.abs(X - CX) < 46, bt, top)
    bgm = Y < top
    a[bgm] = np.where((Y % 24 < 12)[..., None], hexc('0a1418'), hexc('0b171c'))[bgm]
    a[(Y >= top) & (Y < top + 1.2)] = hexc('ffe9d6')
    a[(Y >= top + 1.2) & (Y < top + 2.4)] *= .55
    a = a.clip(0, 255)
    # rewind glitch
    if 2.3 <= t < 2.95:
        g = rng(int(t * 30))
        for _ in range(9):
            y, h = g.integers(0, H - 12), g.integers(2, 11)
            a[y:y + h] = np.roll(a[y:y + h], g.integers(-16, 17), 1)
        a[::3] *= .72
        y = int((t - 2.3) * 700) % H
        a[y:y + 5] = (g.random((min(5, H - y), W, 1)) > .5) * 200
        a[..., 0] = np.roll(a[..., 0], 2, 1)
    if 4.6 <= t < 4.64:
        a = 255 - (255 - a) * .25
    return a


# ------------------------------------------------------------------ macro scene
def make_bg():
    a = np.zeros((H, W, 3))
    sky = pal('3fa9c4 5cc0cf 84d4d6 b0e5dc d9f3e4 f4fbea')
    b = Y / 36 + .35 * np.sin(X / 47) + .2 * np.sin(X / 19)
    a[:] = sky[np.clip(b.astype(int), 0, 5)]
    a[::] = a
    for x, y, s in ((206, 38, 1.), (62, 74, .8), (246, 104, .7), (150, 92, .5)):
        for dx, dy, r in ((-16, 3, 8), (-5, -2, 11), (8, 0, 10), (18, 4, 7)):
            m = ((X - x - dx * s) ** 2 + ((Y - y - dy * s) * 1.3) ** 2 < (r * s) ** 2) & (Y < y + 7 * s)
            a[m] = hexc('fbfaf0')
            a[m & (Y > y + 3 * s)] = hexc('cfe6e2')
    r = rng(9)                                                      # skyline
    for lay, base, col, lit in ((0, 236, '8fc3c4', 'b9dcd6'), (1, 242, '5b98a3', 'd8e9b8')):
        x = -4
        while x < W:
            w = r.integers(14, 30)
            h = r.integers(30, 88) - lay * 24
            y0 = base - max(h, 14)
            a[y0:base, max(x, 0):x + w] = hexc(col)
            a[y0:base, max(x + w - 4, 0):x + w] = hexc(col) * .86
            for yy in range(y0 + 5, base - 3, 7):
                for xx in range(x + 3, x + w - 6, 5):
                    if r.random() < .55 and 0 <= xx < W:
                        a[yy:yy + 3, xx:xx + 2] = hexc(lit)
            x += w + r.integers(-2, 5)
    g = pal('1f5e46 2f7d4c 4a9d4f 74bd58 a6d86c')                    # bushes
    for i in range(17):
        x, y, R = i * 18 + r.integers(-6, 6), 247 + r.integers(-5, 4), r.integers(15, 24)
        d = np.hypot(X - x, (Y - y) * 1.1)
        v = .75 - d / R * .55 - (X - x - 0) * -.006 - (Y - y) * .012
        m = d + 1.5 * N3[:, :] < R
        a[m] = tone(np.clip(v + .09 * N3, 0, .99), g, .6)[m]
    m = (Y > 252)                                                   # far kerb + quarter pipe
    a[m] = hexc('a9b0ac')
    ramp = (X > 176) & (Y > 318 - 122 * np.clip((X - 176) / 86, 0, 1) ** 2.3) & (Y < 320)
    a[ramp] = tone(np.clip(.95 - (X - 176) / 130 + .03 * N1, 0, .99), pal('6d7a86 8a98a0 a9b5b7 c9d1ca'), .5)[ramp]
    edge = ramp & ~np.roll(ramp, 2, 0)
    a[edge] = hexc('eef2e6')
    a[(X > 255) & (Y > 196) & (Y < 200)] = hexc('d24a3a')
    flo = Y > 300                                                    # slabs in perspective
    dep = (Y - 262) / 218
    gv = tone(np.clip(.28 + .5 * dep + .05 * N1 + .05 * N3, 0, .99), pal('767f86 8b9496 a2a9a5 b9beb4 cfd1c2'), .5)
    gm = (Y > 262) & ~ramp
    a[gm] = gv[gm]
    a[(Y > 256) & (Y < 262)] = hexc('dfe3d6')
    a[(Y >= 262) & (Y < 264)] = hexc('5f6a72')
    for yy in (284, 316, 364, 434):
        k = np.abs(Y - yy - .6 * np.sin(X / 9)) < (1 if yy > 320 else .6)
        a[k & gm] = hexc('5f6a70')
        a[np.roll(k, 1, 0) & gm & (yy > 320)] = hexc('dadccc')
    for sx in (-260, -120, 20, 160, 300, 440):
        k = np.abs(X - (135 + (sx - 60) * dep)) < (.5 + .7 * dep)
        a[k & gm] = hexc('5f6a70')
    sp = rng(44).random((H, W))
    a[gm & (sp < .012)] = hexc('7b8488')
    a[gm & (sp > .99)] = hexc('e3e4d6')
    return a


BG = make_bg()
SKIN = pal('7a3a34 a85a4a cc8064 e3a07e f2bd97 fbd8b4')
TONES = pal('a85a4a cc8064 e3a07e f2bd97 fbd8b4')
WY = 352                                                            # wrist height


def arm_geom(y, kink):
    u = np.clip((y - 60) / (WY - 60), -.4, 1.1)
    cx = 88 + 26 * u + 4 * np.sin(u * 3.1)
    hw = 41 - 15 * u + 5 * np.sin(np.clip(u, 0, 1) * 3.14) * (1 - u)
    k = kink * (ss(236, 262, y) - .55 * ss(262, WY, y))
    return cx + k, hw


FING = [((138, 372), (206, 381), 9, 6), ((136, 380), (216, 393), 9.5, 6), ((130, 387), (207, 407), 9.5, 6),
        ((122, 391), (185, 419), 9, 5.5)]
THUMB = [((104, 378), (88, 404), 11, 8), ((88, 404), (98, 424), 8, 6)]


def capsule(a, p, q, r0, r1, dy, body, xr):
    px, py, qx, qy = p[0], p[1] + dy, q[0], q[1] + dy
    vx, vy = qx - px, qy - py
    L = vx * vx + vy * vy
    u = np.clip(((X - px) * vx + (Y - py) * vy) / L, 0, 1)
    ex, ey = X - px - u * vx, Y - py - u * vy
    d = np.hypot(ex, ey)
    r = r0 + (r1 - r0) * u
    m = d < r
    v = .62 - ey / r * .33 + ex / r * .15 - .12 * (np.abs(u - .55) < .025)
    c = tone(np.clip(v, 0, .99), TONES, .25)
    c[d > r - 1.3] = hexc('5c2630')
    a[m] = c[m]
    body |= m
    if xr is not None:
        xr |= (d < r * .36) & (np.abs(((u * 3) % 1) - .5) < .44)


def macro(t, still=False):
    a = BG.copy()
    later = t > 20
    fall = 0.
    if t < .1:
        fall = -150 * (1 - t / .1) * .55
    if t > 36.2:
        fall = -380 + (380 - 82) * ((t - 36.2) / (DUR - 36.2)) ** 1.6
    lift = 0
    if later and t <= 36.2:                                       # arm lifts away before the loop
        lift = -420 * ss(35.55, 36.15, t)
    dy = fall + lift
    hitq = t - .1
    sh = 0
    if not later and 0 <= hitq < .5:
        sh = 0                                                     # fixed camera: no shake
    kink = 0
    if not later and hitq >= 0:
        kink = 15 * ss(0, .1, hitq) + 7 * np.exp(-hitq * 6) * np.cos(hitq * 32)
    # skateboard shoots away
    bt = t if not later else t - DUR
    bx = 168 + 210 * bt if (not later or t > 35.6) else 999
    c = Cv(a)
    if bx < 330:
        by = 338
        for w in (-22, 20):
            c.blob(bx + w, by + 7, 5, '1c1f2a f0e8d0 f7f2e2 ffffff', 0, 0, 0, 0)
            c.rect(bx + w - 1, by + 6, 2, 2, 'd24a3a')
        c.rect(bx - 34, by - 1, 68, 4, '1c1f2a')
        c.rect(bx - 33, by, 66, 2, 'f2b43c')
        c.rect(bx - 40, by - 5, 8, 4, '1c1f2a')
        c.rect(bx + 32, by - 5, 8, 4, '1c1f2a')
        for k in range(4):
            c.rect(bx - 62 - k * 9, by - 4 + k * 4, 18, 1, 'ffffff')
    # ground shadow
    g = np.clip(1 + dy / 260, .15, 1)
    shd = ((X - 148) / (82 * g)) ** 2 + ((Y - 408) / (20 * g)) ** 2 < 1
    shd &= (X + Y) % 2 < (2 if g > .9 else 1)
    a[shd] *= .62
    # arm
    yy = Y - dy
    cx, hw = arm_geom(yy, kink)
    swell = 0
    if not later:
        swell = 9 * ss(.5, 1.9, t)
    hw = hw + swell * np.exp(-((yy - 262) / 34) ** 2)
    o = (X - cx) / hw
    arm = (np.abs(o) < 1) & (yy < WY + 26)
    # bones for the x-ray view
    xr = np.zeros((H, W), bool)
    body = np.zeros((H, W), bool)
    wg = ss(32.07, 32.3, t) * (1 - ss(35.2, 35.5, t)) if later else 0    # fingers test themselves
    FG = [(p, (q[0], q[1] - wg * (3.5 + 3.5 * np.sin(t * 9 - i * .9))), r0, r1) for i, (p, q, r0, r1) in enumerate(FING)]
    for f in FG[:2]:
        capsule(a, *f, dy, body, xr)
    palm = np.hypot((X - 122) / 30, (Y - dy - 376) / 23) < 1
    va = .55 + o * .3 - .28 * (np.abs(o) > .88) + .045 * N1 - .1 * np.exp(-((o + .25) / .12) ** 2) * (yy > 150)
    col = tone(np.clip(va, 0, .99), TONES, .45)
    vein = np.abs(o - .15 - .25 * np.sin(yy / 31)) < .025
    col[vein & (yy > 140)] = hexc('b98a8e')
    if not later:                                                   # bruise
        b = ss(.55, 1.9, t)
        dm = np.hypot((X - cx - 4) / 36, (yy - 262) / 44) + .1 * N1 + .06 * N3
        for lim, cc in ((1.0 * b, 'd98a78'), (.76 * b, 'bd5f72'), (.5 * b, '8f3f6b'), (.27 * b, '5f2a5a')):
            k = (dm < lim) & (b > 0)
            col[k] = hexc(cc) * .72 + col[k] * .28
    a[arm] = col[arm]
    pv = .6 + (X - 122) / 30 * .2 - (Y - dy - 376) / 23 * .3
    pc = tone(np.clip(pv, 0, .99), TONES, .4)
    pm = palm & ~arm
    a[pm] = pc[pm]
    union = arm | palm
    body |= union
    ol = union & ~binary_erosion(union, iterations=1)
    a[ol] = hexc('5c2630')
    if sh == sh and hitq > .0 or later:                            # wrist creases
        k = arm & (np.abs(yy - WY + 3 - 4 * o * o) < .7)
        a[k] = hexc('a85a4a')
    for f in FG[2:] + THUMB:
        capsule(a, *f, dy, body, xr)
    for f in FG:                                                   # nails
        x, y = f[1][0] + 1, f[1][1] + dy - 3
        c.rect(x, y, 5, 4, 'ffe6d8')
        c.rect(x, y + 3, 5, 1, 'c98478')
    # forearm bones
    for off, wd, brk in ((.34, .2, True), (-.4, .17, False)):
        kk = (kink if brk else kink * .3)
        bcx, bhw = arm_geom(yy, 0)
        bcx = bcx + off * bhw * (1 - .12 * np.sin(np.clip((yy - 60) / 292, 0, 1) * 3.14))
        w = bhw * wd * (1 + .5 * ss(300, 350, yy) + .35 * (1 - ss(60, 120, yy)))
        zf = 262 - (X - bcx) * .5 + 3 * np.sin(X * 1.3)
        lowr = yy > zf
        bb = bcx + np.where(lowr, kk * (1.25 if brk else 1), 0)
        bump = 3.2 * np.exp(-((yy - 262) / 13) ** 2) if later and brk else 0
        m = (np.abs(X - bb) < w + bump) & (yy < WY - 2)
        if brk and kink > 1:
            m &= np.abs(yy - zf) > min(6, kink * .5)
        xr |= m
    for px, py in ((110, 360), (120, 358), (130, 362), (114, 369), (125, 370)):
        xr |= np.hypot(X - px, Y - dy - py) < 5
    # sleeve
    sl = (yy < 118 + 5 * o) & (np.abs(o) < 1.17 + .05 * np.sin(yy / 6))
    sv = .5 + o * .28 + .1 * np.sin(yy / 9 + o * 4) + .06 * N1
    sc = tone(np.clip(sv, 0, .99), pal('7a1f2a a8322c d4502e ee7a38 f9a552'), .5)
    a[sl] = sc[sl]
    cuff = sl & (yy > 104 + 5 * o)
    a[cuff] = tone(np.clip(.55 + o * .3 - .25 * ((X % 5) < 1), 0, .99), pal('5a1626 86242a b23c2c d65a34'), .3)[cuff]
    a[sl & ~binary_erosion(sl)] = hexc('3a0f1c')
    full = body | sl
    # cast in the payoff
    if later and t < 36:
        off = lin(33.0, 33.6, t)
        cm = (yy > 142) & (yy < 372) & (np.abs(o) < 1.2)
        cv = tone(np.clip(.66 + o * .25 + .07 * np.sin(yy / 2.2 + o * 5) + .05 * N3, 0, .99),
                  pal('8fa3ad b4c4ca d5e0e0 eef4f0 ffffff'), .5)
        olm = cm & ~binary_erosion(cm)
        cv[olm] = hexc('4a5a66')
        ck = lin(32.55, 33.0, t)                                     # crack runs down the cast
        zz = np.abs(X - cx - 5 * np.sin(yy / 5) - 2 * np.sin(yy / 2)) < 1.2
        cv[zz & cm & (yy < 142 + 230 * ck)] = hexc('2a3640')
        hb = (np.abs(yy - 215 - 5 * np.sin(X / 9)) < .0)
        cv[hb] = hexc('d24a3a')
        sx, sy = 120, 205                                            # a little signed heart
        u, v = (X - 104) / 9, -(yy - 222) / 9
        heart = (u * u + v * v - 1) ** 3 - u * u * v ** 3 < 0
        cv[heart & cm] = hexc('e0483e')
        if off <= 0:
            a[cm] = cv[cm]
            full |= cm
        elif off < 1:
            for sd in (-1, 1):
                half = cm & ((X - cx) * sd > 0)
                ys_, xs_ = np.nonzero(half)
                nx = xs_ + int(sd * 190 * off ** 1.2)
                ny = ys_ + int(-40 * off + 150 * off * off)
                k = (nx >= 0) & (nx < W) & (ny >= 0) & (ny < H)
                a[ny[k], nx[k]] = cv[ys_[k], xs_[k]]
            r = rng(5)
            for i in range(26):
                x, y = 110 + r.uniform(-1, 1) * 120 * off, r.uniform(150, 350) + 90 * off * off
                c.rect(x, y, r.integers(1, 5), r.integers(1, 4), 'eef4f0')
    # x-ray
    xa = np.zeros((H, W), bool)
    if not later and .1 <= t < .95:
        ph = t - .1
        if ph < .62 or int(ph * 30) % 4 < 2:
            xa = np.ones((H, W), bool)
    if later and 33.75 < t < 35.4:                                 # scanner bar
        top = 150 + 200 * ss(33.75, 34.4, t)
        xa = (Y > 150) & (Y < top)
        if t > 35.1 and int(t * 30) % 4 < 2:
            xa[:] = False
    reg = xa & full
    if reg.any():
        x0 = tone(np.clip(.45 + .2 * np.abs(o) + .05 * N3, 0, .99), pal('071a30 0d2c4a 164a6e 2a6f92'), .6)
        a[reg] = x0[reg]
        a[full & ~binary_erosion(full) & xa] = hexc('7fe0f0')
        k = xr & reg
        a[k] = hexc('dffaff')
        a[k & ~binary_erosion(xr)] = hexc('6fb8d0')
        a[k & (np.roll(xr, -2, 1) == 0)] = hexc('a0dcea')
        if later:
            for yb in (150, min(top, 350)):
                a[int(yb):int(yb) + 2, 40:190] = hexc('7fe0f0')
    # impact effects
    if not later and 0 <= hitq < .5:
        r = rng(2)
        e = hitq / .5
        for i in range(30):                                        # dust + chips from the slab
            an = r.uniform(3.3, 6.1)
            sp = r.uniform(40, 150)
            x, y = 130 + np.cos(an) * sp * e * 1.3, 400 + np.sin(an) * sp * e + 150 * e * e
            z = r.integers(2, 5)
            c.rect(x, y, z, z, ['e9eadb', 'b9beb4', 'ffe27a', 'ffffff'][i % 4])
        if hitq < .17:
            for i in range(22):
                an = i * 6.283 / 22 + .12
                r0, r1 = 62 + 260 * hitq, 150 + (i % 3) * 50 + 260 * hitq
                c.line([(118 + np.cos(an) * r0, 262 + np.sin(an) * r0), (118 + np.cos(an) * r1, 262 + np.sin(an) * r1)],
                       'ffffff' if i % 2 else 'ffe27a', 2)
        for i in range(8):                                          # slab cracks
            an = i * .785 + .2
            L = 46 * ss(0, .08, hitq)
            c.line([(130, 420), (130 + np.cos(an) * L, 420 + np.sin(an) * L * .45),
                    (130 + np.cos(an + .2) * L * 1.5, 420 + np.sin(an + .2) * L * .7)], '3c464c')
    if (not later and t < .1) or t > 36.2:                         # speed lines
        for i in range(9):
            x = 48 + i * 15
            y1 = 330 + dy - (i * 37) % 120
            c.line([(x, y1 - 120), (x, y1 - 20)], 'ffffff')
    if not later and t > 1.15:                                      # target brackets
        g = 1 - ss(1.15, 1.35, t)
        h = 34 + 50 * g
        x0, x1, y0, y1 = 122 - h, 122 + h, 262 - h, 262 + h
        for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            for c2, d in (('10161c', 1), ('e8fbff', 0)):
                c.line([(x + sx * 12 + d, y + d), (x + d, y + d), (x + d, y + sy * 12 + d)], c2)
    if sh:
        a = np.roll(a, sh, 0)
    if .1 <= t < .12:
        a = 255 - (255 - a) * .3
    return a.clip(0, 255)


def wipe(f0, f1, p):
    """scanline wipe opening from the middle"""
    h = int(H / 2 * p)
    a = f0.copy()
    a[H // 2 - h:H // 2 + h] = f1[H // 2 - h:H // 2 + h]
    for y in (H // 2 - h, H // 2 + h - 1):
        if 0 <= y < H:
            a[max(y - 1, 0):y + 1] = hexc('8ff0f0')
    return a


def frame(t):
    if t < 1.9:
        a = macro(t)
    elif t < 2.07:
        a = wipe(macro(t), micro(2.0), (t - 1.9) / .17)
    elif t < 31.9:
        a = micro(t)
    elif t < 32.07:
        a = wipe(micro(31.9), macro(t), (t - 31.9) / .17)
    else:
        a = macro(t)
    a = a.copy()
    overlay(a, t)
    return a.clip(0, 255).astype('uint8')


def save(t, path, k=4):
    Image.fromarray(frame(t)).resize((W * k, H * k), 0).save(path)


if __name__ == '__main__':
    import sys, time
    out, ts = sys.argv[1], [float(x) for x in sys.argv[2:]]
    t0 = time.time()
    n = len(ts)
    cols = min(n, 6)
    sheet = Image.new('RGB', (cols * W * 1, ((n - 1) // cols + 1) * H))
    for i, t in enumerate(ts):
        sheet.paste(Image.fromarray(frame(t)), ((i % cols) * W, (i // cols) * H))
    sheet.save(out)
    print('sec/frame', (time.time() - t0) / n)
