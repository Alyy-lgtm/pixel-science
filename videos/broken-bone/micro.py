"""Broken Bone - the cross-section, drawn in a 540x960 world that a moving camera looks into.
micro(t, x0, y0, x1, y1) renders only the visible window."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_erosion
from engine import hexc, pal, rng, noise, ss, lin, tone, voro

W, H, PAD = 540, 960, 70
CX, FY = 270, 500
TH = H + 2 * PAD
TY, TX = np.mgrid[0:TH, 0:W].astype(float)
RY = TY - PAD
BO, BI, PE = 86, 52, 94                 # bone outer / marrow half widths, periosteum edge


# ------------------------------------------------------------------ textures
def balls(seed, size, p):
    """packed shaded spheres (red cells, clot)"""
    i, d1, d2, ox, oy = voro(TH, W, size, size * .87, seed, .17)
    P = pal(p)
    v = np.clip(.9 - d1 / (size * .62) * .75 - (ox + oy) / size * .35, 0, .99)
    c = tone(v, P[1:], .25)
    c[(d2 - d1) < 1.3] = P[0]
    hi = np.hypot(ox + size * .2, oy + size * .2) < size * .13
    c[hi] = P[-1]
    c *= (1 + rng(seed).uniform(-.13, .1, 99999)[i])[..., None]
    return c.clip(0, 255)


RBC = balls(3, 10, '3a0510 5c0a16 8a121f b51d2a d83a3a ff8f7c')
CLOT = balls(3, 10, '4a0c16 6e1420 8a1f2a a32f34 b84640 d4766a')
VBL = (RBC * [.5, .55, 1.5] + [8, 6, 30]).clip(0, 255)

VM = np.zeros((TH, W), int)


def make_soft():
    wob = 4.5 * np.sin(RY / 61) + 2.6 * np.sin(RY / 26 + 1)
    left = TX < CX
    d = np.abs(TX - CX + .5) + wob * np.where(left, 1, .8)
    img = np.zeros((TH, W, 3))
    fw = 15.                                            # striated muscle
    wav = 3 * np.sin(RY / 88 + np.floor(d / 45)) + d
    fi = np.floor(wav / fw).astype(int)
    fx = (wav / fw) % 1
    rr = rng(8).uniform(-.1, .1, 60)[fi % 60]
    v = .8 - 2.6 * (fx - .4) ** 2 + rr * .6
    ph = (RY + np.abs(fx - .5) * 11 + rr * 60) % 6
    v = v - .12 * (ph < 1.6) + .05 * (ph > 4.6) + .05 * noise(TH, W, 1.5, 4)
    img[:] = tone(np.clip(v, 0, .99), pal('38060f 5d0d19 7f1621 a02429 be3835 d9574b f08a72'), .35)
    img[fx < .09] = hexc('2c040b')
    img[(fx > .09) & (fx < .17)] = hexc('e8786a')
    r = rng(5)
    for _ in range(420):
        x, y = r.integers(0, W - 4), r.integers(0, TH - 10)
        if 100 < d[y, x] < 182 and .25 < fx[y, x] < .7:
            img[y:y + 9, x:x + 4] = hexc('3b0d2c')
            img[y + 1:y + 8, x + 1:x + 3] = hexc('7a2a5c')
            img[y + 2:y + 4, x + 1] = hexc('c070a0')
    for s, c0, hw, ps in ((-1, 142, 12, '5a0712 a5141f d8333a f2705f ffb3a0'),
                          (1, 148, 11, '1d1638 3a2b68 5545a0 7b6cc4 b8b0ee')):
        q = d - c0 - 5 * np.sin(RY / 73)
        m = (left == (s < 0)) & (np.abs(q) < hw)
        p = pal(ps)
        img[m] = p[1]
        img[m & (np.abs(q) > hw - 1.6)] = hexc('1c0309')
        img[m & (np.abs(q) <= hw - 1.6) & (np.abs(q) > hw - 3.2)] = p[2]
        img[m & (q * s < -hw + 4) & (q * s > -hw + 1.6)] = p[4]
        k = m & (np.abs(q) <= hw - 4)
        VM[k] = s
        img[k] = (RBC if s < 0 else VBL)[k]
    q = d - 172 - 4 * np.sin(RY / 49)                   # nerve
    for lim, cc in ((4.6, '5f3c0c'), (3.6, 'd9a72e'), (1.6, 'ffe98a')):
        img[np.abs(q + (.8 if lim < 2 else 0)) < lim] = hexc(cc)
    img[(np.abs(q) < 3.6) & (RY % 23 < 2)] = hexc('a5761d')
    img[(d > 186) & (d < 191)] = hexc('f2d6c4')         # fascia
    img[(d > 189.5) & (d < 191)] = hexc('93505e')
    i, d1, d2, ox, oy = voro(TH, W, 21, 22, 21, .3)     # fat
    f = tone(np.clip(.95 - d1 / 21 - (ox + oy) * .018 + rng(2).uniform(-.1, .1, 9999)[i], 0, .99),
             pal('9a5a1e c98a2c e2ae40 f3c95e ffe08a fff4c4'), .3)
    e = d2 - d1
    f[e < 2.6] = hexc('a8505a')
    f[e < 1] = hexc('7d2f45')
    f[(e >= 2.6) & (e < 4)] = hexc('9a5a24')
    m = (d >= 191) & (d < 222)
    img[m] = f[m]
    m = (d >= 222) & (d < 243)                          # dermis + capillary loops
    dm = tone(.5 + .15 * noise(TH, W, 2.4, 31), pal('8f3450 b3546a cc7180 e296a0 f2bcbc'), .4)
    img[m] = dm[m]
    lp = np.abs((RY % 32) - 16)
    off = lp - (243 - d) * .6
    img[m & (np.abs(off) < 3.1)] = hexc('5c0a18')
    img[m & (np.abs(off) < 2)] = hexc('c92d35')
    img[m & (np.abs(off + .7) < .6)] = hexc('ff8f80')
    img[(d >= 222) & (d < 225)] = hexc('7a1426')
    i, d1, d2, ox, oy = voro(TH, W, 9.5, 10.5, 41, .2)  # epidermis cells
    ec = tone(np.clip(1 - d1 / 10 - (ox + oy) * .02, 0, .99), pal('a83c62 d0607f ec8ea0 f9b7bd ffdcd8'), .2)
    ec[(d2 - d1) < 1.4] = hexc('7c2450')
    ec[d1 < 2.3] = hexc('8e2f6a')
    ec[d1 < 1.2] = hexc('4f1546')
    edge = 243 + 3.5 * np.sin(RY / 16 * 3.14159)
    m = d >= edge
    img[m] = ec[m]
    img[(d >= edge - 2) & (d < edge)] = hexc('ffe3d8')
    m = d >= 262
    img[m] = hexc('e3b478')
    img[m & ((RY + 6 * np.sin(TX)) % 13 < 1.6)] = hexc('8f5a34')
    return img


def trabec(seed, sx, sy, th, bone='7d5c40 b08f63 d9bb86 f2dfb8 fff8e2', hole='2c0610 520d1a 781824 9c2b2f', yel=.26):
    i, d1, d2, ox, oy = voro(TH, W, sx, sy, seed, .42)
    e = d2 - d1
    g = tone(np.clip(1.05 - e / th * .75 - (ox + oy) / sx * .25, 0, .99), pal(bone), .3)
    h = tone(np.clip(1.05 - d1 / sx * 1.4, 0, .99), pal(hole), .4)
    y = rng(seed + 1).random(99999)[i] < yel
    hy = tone(np.clip(1.1 - d1 / sx * 1.3 - (ox + oy) / sx * .3, 0, .99), pal('c98a34 e2a948 f2c566 fbdc8c fff0c0'), .3)
    h[y] = hy[y]
    out = np.where((e < th)[..., None], g, h)
    out[(e >= th) & (e < th + 1.2)] = hexc('7a4a2c')
    return out.clip(0, 255)


def make_bone():
    d = np.abs(TX - CX + .5)
    img = trabec(51, 27, 31, 4.2, hole='8f4038 b35a48 cc7658 df9470', yel=.72)   # fatty yellow marrow, calm shapes
    g = noise(TH, W, (16, .8), 6)
    v = .7 + .085 * g - .0024 * (TX - CX + 40) - .16 * ss(74, 86, d)
    c = tone(np.clip(v, 0, .99), pal('856844 ab8c5d cdb07f e4cd9c f3e4bf fcf5dd fffdf2'), .5)
    inner = BI + 3 * np.sin(RY / 14) + 2 * np.sin(RY / 6.1 + 1)
    m = d > inner
    img[m] = c[m]
    img[m & (d < inner + 3.5)] = hexc('b88f62')
    img[m & (d < inner + 1.5)] = hexc('6b4a32')
    r = rng(77)
    for s in (-1, 1):
        for lane in (64, 76):                       # haversian canals with flowing blood
            y = r.integers(-10, 40)
            while y < TH:
                L = r.integers(26, 56)
                x = int(CX + s * lane)
                y0, y1 = max(y, 0), min(y + L, TH)
                if y1 > y0 + 4:
                    img[y0:y1, x - 3:x + 4] = hexc('fffdf0')
                    img[y0 + 1:y1 - 1, x - 2:x + 3] = hexc('9a5a44')
                    img[y0 + 2:y1 - 2, x - 1:x + 2] = hexc('cf6a58')
                    img[y0 + 3:y1 - 2:5, x - 1:x + 1] = hexc('f5b09a')
                y += L + r.integers(40, 90)
    for _ in range(900):                                # osteocyte lacunae
        x, y = r.integers(CX - 84, CX + 82), r.integers(0, TH - 6)
        if d[y, x] > 57:
            img[y:y + 4, x:x + 2] = hexc('8a6a46')
            img[y + 1:y + 3, x] = hexc('4f3524')
    img[d > BO - 1.5] = hexc('5a3c28')
    return img


SOFT = make_soft()
BONE = make_bone()
PERI = tone(np.clip(.52 + .17 * noise(TH, W, (8, .8), 91) - .012 * (np.abs(TX - CX) - 90), 0, .99), pal('94641f c9962f eec25a fbe08f fff6cf'), .4)
WOVEN = trabec(61, 15, 15, 5.4, hole='5a1420 8c2230 b43a3e d8605a', yel=.04)


def make_cart():
    i, d1, d2, ox, oy = voro(TH, W, 20, 18, 71, .36)
    c = tone(np.clip(.6 + .1 * noise(TH, W, 3, 72) - d1 * .008, 0, .99), pal('1f5870 3a86a0 5fb0ba 8fd3d0 c2eee4 effff8'), .5)
    a = np.hypot(ox * 1.1, oy)
    for lim, cc in ((7.4, 'e6fff6'), (6.2, '16405c'), (5.1, '5a86c8'), (4.3, '86aee8')):
        c[a < lim] = hexc(cc)
    c[np.hypot(ox + .8, oy + .8) < 2.2] = hexc('1a2456')
    c[np.hypot(ox + 2.6, oy + 2.6) < 1] = hexc('f4fbff')
    return c


def make_gran():
    v = .5 + .16 * noise(TH, W, (1.3, 4), 75) + .12 * noise(TH, W, 3, 76)
    c = tone(np.clip(v, 0, .99), pal('8a2338 b53f50 d3626a ea8f8c fbc2b4'), .4)
    i, d1, d2, ox, oy = voro(TH, W, 17, 13, 77, .4)
    s = np.hypot(ox * .55, oy * 1.3)
    c[s < 3.4] = hexc('7a1a3c')
    c[s < 2] = hexc('4a0f35')
    return c


CART, GRAN = make_cart(), make_gran()
_r = rng(12)
_k = np.arange(-60, W + 70, 9)
_j = np.cumsum(_r.choice([-1, 1], len(_k)) * _r.uniform(2, 11, len(_k))) * .55
JAG = np.interp(np.arange(-60, W + 60), _k, _j)
JAG -= np.interp(np.arange(-60, W + 60), [CX - BO, CX + BO], [JAG[CX - BO + 60], JAG[CX + BO + 60]])


def fline(x):
    return FY - .36 * (x - CX) + JAG[np.clip(np.rint(x).astype(int) + 60, 0, W + 119)]


_Y, _X = np.mgrid[0:H, 0:W].astype(float)
NA, NB, NC, ND = (noise(H, W, s, 100 + k) for k, s in enumerate((24, 24, 8, 4)))
CID = voro(H, W, 17, 17, 105)[0]
CR = rng(104).random(99999)[CID]                       # reveal order per cell clump


# ------------------------------------------------------------------ sprites in world space
class View:
    def __init__(s, a, x0, y0):
        s.a, s.x0, s.y0 = a, x0, y0
        s.h, s.w = a.shape[:2]

    def blob(s, x, y, R, p, t=0, seed=0, lob=.2, nuc=1, sx=1., sy=1., rot=0, ncol='4a1c0c 8a3f18 d07a3a', gran=None):
        x, y = x - s.x0, y - s.y0
        R2 = int(R * 1.7 * max(sx, sy)) + 2
        x0, x1, y0, y1 = int(max(x - R2, 0)), int(min(x + R2, s.w)), int(max(y - R2, 0)), int(min(y + R2, s.h))
        if x1 <= x0 or y1 <= y0 or R < 1:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
        u, v = xx - x, yy - y
        c, q = np.cos(rot), np.sin(rot)
        u, v = (c * u + q * v) / sx, (-q * u + c * v) / sy
        th, r = np.arctan2(v, u), np.hypot(u, v)
        rad = R * (1 + lob * np.sin(3 * th + seed + t * 2) + lob * .7 * np.sin(5 * th - seed * 2 + t * 2.7)
                   + lob * .5 * np.sin(9 * th + seed * 3 - t * 1.6))
        k = r < rad
        P = pal(p)
        rel = r / np.maximum(rad, .1)
        val = 1.02 - rel * .6 - (xx - x + yy - y) / (R * 5.5)
        if gran is not None:
            val = val + .1 * np.sin(u * 1.1 + seed) * np.sin(v * 1.1)
        col = tone(np.clip(val, 0, .99), P[1:], .3)
        col[rel > 1 - 2.2 / R] = P[0]
        col[(rel > 1 - 4 / R) & (rel <= 1 - 2.2 / R) & (u + v < 0)] = P[-1]
        for ox, oy in {1: [(0, 0)], 4: [(-.45, .1), (-.1, -.28), (.28, .16), (.52, -.2)]}.get(nuc, []):
            nr = np.hypot(u - ox * R, v - oy * R) / (R * (.36 if nuc == 1 else .2))
            n2 = pal(ncol)
            col[nr < 1] = n2[0]
            col[nr < .8] = n2[1]
            col[np.hypot(u - ox * R + R * .1, v - oy * R + R * .1) < R * .09] = n2[2]
        s.a[y0:y1, x0:x1][k] = col[k]

    def rect(s, x, y, w, h, c):
        x, y = int(round(x - s.x0)), int(round(y - s.y0))
        if x + w > 0 and y + h > 0:
            s.a[max(y, 0):y + h, max(x, 0):x + w] = hexc(c)

    def cell(s, x, y, k=0):
        """one red blood cell"""
        for i, cc in ((0, '4a0710'), (1, 'b51d2a'), (2, 'e8433f')):
            s.rect(x - 4 + i, y - 3 + i, 9 - 2 * i, 7 - 2 * i, cc)
            s.rect(x - 3 + i, y - 4 + i, 7 - 2 * i, 9 - 2 * i, cc)
        s.rect(x - 2, y - 2, 2, 2, 'ffb3a0')

    def star(s, x, y, t):
        r = 5 + (np.sin(t) > 0)
        for cc, g in (('6e3a0c', 1), ('f2b43c', 0)):
            s.rect(x - r - g, y - 1 - g, 2 * r + 2 * g, 3 + 2 * g, cc)
            s.rect(x - 1 - g, y - r - g, 3 + 2 * g, 2 * r + 2 * g, cc)
            s.rect(x - 3 - g, y - 3 - g, 7 + 2 * g, 7 + 2 * g, cc)
        s.rect(x - 2, y - 2, 4, 4, 'ffe08a')
        s.rect(x - 1, y - 1, 2, 2, 'fffbe0')

    def lines(s, items):
        """items: (points, colour, width) drawn in one pass"""
        im = Image.fromarray(s.a.clip(0, 255).astype('uint8'))
        d = ImageDraw.Draw(im)
        for pts, c, w in items:
            d.line([(px - s.x0, py - s.y0) for px, py in pts], fill=tuple(int(v) for v in hexc(c)), width=w)
        s.a[:] = np.asarray(im)


# ------------------------------------------------------------------ simulation state
def state(t):
    if t < 2.3:
        q = 5.0 + (t - 1.9) * 2.2
    elif t < 2.95:
        q = max(5.9 - 2.95 * ((t - 2.3) / .58), 2.95)
    else:
        q = t
    s = dict(q=q)
    s['bow'] = 40 * ss(3.15, 4.55, q) ** 1.3 * (1 - ss(4.58, 4.64, q))
    s['crack'] = lin(3.95, 4.58, q) ** 1.4
    p = max(q - 4.6, 0)
    sn = (1 - np.exp(-p * 16) * np.cos(p * 30)) if q > 4.6 else 0
    beat = np.exp(-((q * 2.4) % 1) * 5) * (4.7 < q < 11)
    st = ss(13.75, 14.75, q)
    s['dx'] = (62 * sn + 5 * beat) * (1 - st) + 7 * np.exp(-max(q - 14.75, 0) * 7) * np.sin((q - 14.75) * 34) * (q > 14.75)
    s['rot'] = .15 * sn * (1 - st)
    s['gap'] = 46 * min(sn, 1.15) - 18 * st
    s['hem'] = .24 * ss(4.6, 4.8, q) + .66 * ss(4.7, 8.6, q) + .1 * ss(9, 12, q)
    s['beat'] = beat
    s['clot'] = ss(8.8, 12.6, q)
    s['gran'] = lin(16.6, 19.2, q)
    s['soft'] = lin(18.3, 20.9, q)
    s['shrink'] = ss(18.5, 25.5, q)
    s['eat'] = lin(21.3, 23.7, q)
    s['hard'] = lin(23.7, 27.3, q)
    s['vess'] = lin(20.6, 23.6, q)
    s['rem'] = lin(28.3, 31.1, q)
    return s


BITES = [(-62, 0), (-18, .25), (30, .1), (66, .35)]     # x offset, delay - used on both ends


def bulge(dy):
    """callus outline: a smooth spindle around the break"""
    return np.clip(1 - (np.abs(dy) / 138) ** 2.1, 0, 1) ** .8


def nib(bx, e, sd):
    d = np.zeros_like(bx)
    for i, (u, dl) in enumerate(BITES):
        g = np.clip((e - dl * .7) / .65, 0, 1)
        chew = np.floor(g * 7) / 7                       # goes in visible bites
        uu = u + (9 if sd > 0 else -7)
        d = np.maximum(d, 24 * chew * np.sqrt(np.clip(1 - ((bx - CX - uu) / 27) ** 2, 0, 1)))
    return d


def mac(i, t):
    bx, by = [(146, 440), (392, 560), (160, 590), (388, 430), (262, 492), (120, 520), (420, 500), (196, 660), (352, 350)][i]
    u = t * 1.5 + i * 1.7
    e = 1 - ss(15.7 + i * .1, 16.7 + i * .1, t)
    o = ss(19.0 + i * .08, 20.6 + i * .08, t)
    sd = -1 if bx < CX else 1
    return bx + 22 * np.sin(u) + sd * (e * 190 + o * 230), by + 20 * np.cos(u * 1.3) + e * 60


RP = rng(200).uniform(0, 1, (420, 5))
_c = rng(210)
CH = [(_c.uniform(0, 6.283), _c.uniform(1.6, 4.4), _c.uniform(-22, 22), _c.uniform(.55, .97), _c.uniform(.5, .97)) for _ in range(84)]


def micro(t, x0=0, y0=0, x1=W, y1=H):
    s = state(t)
    q = s['q']
    X, Y = _X[y0:y1, x0:x1], _Y[y0:y1, x0:x1]
    sl = (slice(y0, y1), slice(x0, x1))
    na, nb, nc, nd, cr = (n[sl] for n in (NA, NB, NC, ND, CR))
    broken = q > 4.6

    def samp(T, x, y):
        return T[np.clip(np.rint(y + PAD).astype(int), 0, TH - 1), np.clip(np.rint(x).astype(int), 0, W - 1)]

    er = lambda m, n=1: binary_erosion(m, iterations=n, border_value=1)

    # soft tissue warp: bending, displacement, shock waves, pulse
    bell = np.exp(-((Y - FY) / 185) ** 2)
    edge = np.clip(1.25 - np.abs(X - CX) / 212, 0, 1)
    sx = X + s['bow'] * bell * edge
    low = s['dx'] + s['rot'] * (Y - FY)
    sx = sx - low * ss(FY - 90, FY + 80, Y) * edge
    sy = Y.copy()
    rad = np.hypot(X - CX, Y - FY)
    if broken and q < 6.2 and t > 2.9:                   # the snap whips through the muscle
        p = q - 4.6
        am = 15 * np.exp(-p * 3.2) * np.exp(-((rad - p * 620) / 150) ** 2)
        sx = sx + am * np.sin(rad / 15 - p * 55) * edge
        sy = sy + am * np.cos(rad / 17 - p * 50) * edge
    brea = 2.6 * np.sin(Y / 46 - t * 3.4) * edge * np.clip((np.abs(X - CX) - 90) / 40, 0, 1)
    sx = sx + brea
    a = samp(SOFT, sx, sy).copy()
    a = a * .8 + a.mean(2, keepdims=True) * .08                    # calmer backdrop, the bone is the hero
    vm = samp(VM, sx, sy)
    m = vm < 0
    a[m] = samp(RBC, sx, (sy - t * 90) % H)[m]
    m = vm > 0
    a[m] = samp(VBL, sx, (sy + t * 70) % H)[m]
    near = np.abs(sx - CX + .5)
    a *= (.62 + .38 * ss(94, 122, near))[..., None]

    fl = fline(X)
    R, shr = s['hem'], s['shrink']
    act = 1 - ss(9, 12, q)                               # bleeding still active
    if R > 0 and shr < 1:
        R = R * (1 + .05 * s['beat'])
        ax, by = 205 * (1 - .55 * shr), 262 * (1 - .6 * shr)
        mix = na * np.cos(min(q, 11) * 1.7) + nb * np.sin(min(q, 11) * 1.7)
        met = np.hypot((X - CX - 14) / ax, (Y - FY) / by) + .085 * mix + .03 * nc
        hm = (met < R) & (near < 236)
        fx_ = 11 * np.sin(Y / 31 + q * 4) * act
        fy_ = 11 * np.cos(X / 27 - q * 3.4) * act
        ba = samp(RBC, X + fx_, Y + fy_)
        depth = np.clip(.72 + .3 * (1 - met / max(R, .01)) + .07 * nc, .55, 1.15)[..., None]
        ba = ba * depth
        if s['clot'] > 0:
            k = cr * .6 + .4 * np.clip(met, 0, 1) < s['clot'] * 1.02
            ba[k] = (samp(CLOT, X, Y) * depth)[k]
        if s['gran'] > 0:
            g = .55 * cr + .45 * np.clip(met / max(R, .01), 0, 1)
            k = g < s['gran'] * 1.02
            ba[k] = samp(GRAN, X, Y)[k]
            fr = (g < s['gran'] * 1.02) & (g > s['gran'] * 1.02 - .05) & (s['gran'] < 1)
            ba[fr] = hexc('ffd9c8')
        a[hm] = ba[hm]
        a[hm & ~er(hm, 3)] = hexc('2e050c')
        e1 = er(hm, 3)
        a[e1 & ~er(e1, 2)] = hexc('d8454a' if q < 16.6 else 'f0a090')

    # callus: cartilage, then woven bone, then a remodelling front
    dd = np.abs(X - CX + .5)
    prof = bulge(Y - FY)
    front = FY - 190 + 380 * s['rem']                    # remodelling sweeps down the bone
    done = (Y < front + 5 * nc) if s['rem'] > 0 else np.zeros(X.shape, bool)
    full = BO + 60 * prof + 2 * nd * prof
    slim = BO + 9 * prof
    lim = np.where(done, slim, full)
    callus = np.zeros(X.shape, bool)
    if s['soft'] > 0:
        grow = np.hypot((X - CX) / 158, (Y - FY) / 140) * .72 + .28 * cr
        g = s['soft'] * 1.2
        callus = (dd < lim) & (np.abs(Y - FY) < 135) & (grow < g)
        tex = samp(CART, X + 2.5 * np.sin(Y / 18 + t * 2.5), Y + 2.5 * np.cos(X / 18 + t * 2.2))
        pop = (grow > g - .07) & (s['soft'] < 1)
        tex[pop] = hexc('f2fffb')
        hk = np.zeros(X.shape, bool)
        if s['hard'] > 0:
            o = .72 * np.clip(1 - np.abs(Y - fl) / 125, 0, 1) + .28 * cr
            o = np.where(dd > BO, .25 + .5 * np.clip(1 - (dd - BO) / 62, 0, 1) + .25 * cr, .3 + .7 * o)
            hk = o < s['hard'] * 1.03
            tex[hk] = samp(WOVEN, X, Y)[hk]
            tex[(o < s['hard'] * 1.03 + .05) & ~hk] = hexc('fff3c0')
        a[callus] = tex[callus]
        e1 = er(callus, 2)
        a[callus & ~e1] = hexc('2a1420')
        e2 = e1 & ~er(e1, 3)
        a[e2 & hk] = hexc('fff6d8')
        a[e2 & ~hk] = hexc('c8f5ea')

    # bone fragments
    lx, ly = X - s['dx'] - s['rot'] * (Y - FY), Y - s['gap'] * .5 + s['rot'] * (X - CX)
    upx, upy = X + s['bow'] * bell, Y + s['gap'] * .5
    fused = s['hard'] >= 1
    for bx, by, sd in ((lx, ly, 1), (upx, upy, -1)):
        db = np.abs(bx - CX + .5)
        bf = fline(bx)
        if not broken:
            sel, dist = np.full(X.shape, sd < 0), np.full(X.shape, 99.)
        else:
            dist = (by - bf) * sd - nib(bx, s['eat'], sd)
            sel = dist > 0
        bm, pm = sel & (db < BO), sel & (db >= BO) & (db < PE)
        if broken:
            pm &= np.abs(by - bf) > 24 + 9 * np.sin(bx / 2)
        if s['soft'] > 0:
            pm &= ~callus
        pm &= ~done
        a[pm] = samp(PERI, bx, by)[pm]
        a[bm] = samp(BONE, bx, by)[bm]
        if broken and not fused:
            a[bm & (dist < 2.2)] = hexc('3a1c18')
            a[bm & (dist >= 2.2) & (dist < 5) & ((db > BI) | (s['eat'] == 0))] = hexc('fffdf2')

    if s['rem'] > 0:                                     # finished bone behind the front
        k = done & (np.abs(Y - FY) < 196) & (dd < slim)
        bxx = np.where(dd < 70, X, CX + np.sign(X - CX) * (70 + (dd - 70) * (BO - 70) / np.maximum(slim - 70, 1)))
        a[k] = samp(BONE, bxx, Y - s['gap'] * .5 * np.clip((Y - FY) / 150, -1, 1))[k]
        k = done & (np.abs(Y - FY) < 196) & (dd >= slim) & (dd < slim + PE - BO)
        a[k] = samp(PERI, np.where(X < CX, CX - 90, CX + 90) + (X % 5), Y)[k]
        k = (np.abs(Y - front - 5 * nc) < 3) & (dd < full) & (np.abs(Y - FY) < 190)
        a[k] = hexc('fffbe0')

    v = View(a, x0, y0)
    vis = lambda x, y, m=40: x0 - m < x < x1 + m and y0 - m < y < y1 + m
    L = []
    # ---- load, bending, crack
    if 2.95 < q < 4.6 and t > 2.9:
        for k in range(7):
            yy = 980 - ((q - 2.95) * 900 - k * 105)
            for w, cc in ((7, 'b5651a'), (4, 'ffd45e'), (1, 'fffbe0')):
                if 130 < yy < 1000:
                    pts = []
                    for u in np.linspace(-1, 1, 13):
                        yq = yy + u * u * 26
                        pts.append((CX + u * 84 - s['bow'] * np.exp(-((yq - FY) / 185) ** 2), yq))
                    L.append((pts, cc, w))
    if 0 < s['crack'] and not broken:
        n = int(176 * s['crack'])
        xs = np.arange(CX + BO, CX + BO - n, -1)
        ys = fline(xs)
        xo = xs - s['bow']
        op = 9 * s['crack']
        for k in range(0, max(len(xs) - 1, 0)):
            w = int(1 + op * (1 - k / 176))
            v.rect(xo[k], ys[k] - w / 2 - 2, 2, w + 4, 'fff8e0')
        for k in range(0, max(len(xs) - 1, 0)):
            w = int(1 + op * (1 - k / 176))
            v.rect(xo[k], ys[k] - w / 2, 2, w, '12040a')
        for k0, sg in ((20, 1), (42, -1), (66, 1), (88, -1), (112, 1), (140, -1)):
            if len(xs) > k0:
                m_ = min(len(xs) - k0, 46)
                p_ = [(xo[k0], ys[k0]), (xo[k0] - m_ * .35, ys[k0] + sg * m_ * .5), (xo[k0] - m_ * .3, ys[k0] + sg * m_ * .8), (xo[k0] - m_ * .7, ys[k0] + sg * m_ * 1.2)]
                L.append((p_, '1c070b', 2))
        if len(xs):
            for i in range(14):
                an, rr = RP[i, 0] * 6.28, 8 + 34 * ((q * 5 + RP[i, 1]) % 1)
                v.rect(xo[-1] + np.cos(an) * rr, ys[-1] + np.sin(an) * rr, 3, 3, 'ffe27a' if i % 2 else 'ffffff')
    if L:
        v.lines(L)
    # ---- bleeding
    if broken and q < 11.5:
        amt = 130 if q < 9 else int(130 * (1 - (q - 9) / 2.5))       # readable, not gory
        for i in range(amt):
            a0, b0, c0, d0, e0 = RP[i]
            sp = .75 + .6 * c0
            T = ((q - 4.6) * sp + d0 * ss(4.8, 5.6, q)) % 1 if q > 4.9 else min((q - 4.6) * 2.6 * sp, 1)
            side = 1 if b0 > .5 else -1
            if i % 3:                                    # out of the gap, sideways
                x = CX + side * (70 + 150 * T * (.5 + e0) * (.6 + .5 * R)) + s['dx'] * .5
                y = fline(np.array([CX + side * 70.]))[0] + (a0 - .5) * (40 + 330 * T * R)
            else:                                        # inside the gap
                x = CX - 90 + 190 * ((a0 + q * .22 * side) % 1) + s['dx'] * .4
                y = fline(np.array([x - s['dx'] * .3]))[0] + (c0 - .5) * s['gap'] * .9
            if vis(x, y):
                v.cell(x, y)
    if broken and q < 23.5:                              # splinters
        f = 1 - np.exp(-(q - 4.6) * 7)
        gone = ss(21.5, 23.3, q)
        r = rng(300)
        for i in range(16):
            u, w, z, an = r.uniform(-1, 1), r.uniform(-1, 1), r.integers(5, 15), r.uniform(0, 6.28) + (q - 4.6) * 9 * np.exp(-(q - 4.6) * 2)
            if i / 16 < gone:
                continue
            x = CX + 24 + u * (66 + 54 * f)
            y = FY - .36 * u * 90 + w * (14 + 46 * f) + 2 * np.sin(q * 2 + i)
            if vis(x, y):
                ca, sa = np.cos(an), np.sin(an)
                for k in range(-z, z + 1):
                    h = max(int((1 - abs(k) / z) * z * .5), 1)
                    v.rect(x + ca * k, y + sa * k - h / 2 - 1, 2, h + 2, '3a1c18')
                for k in range(-z + 1, z):
                    h = max(int((1 - abs(k) / z) * z * .5), 1)
                    v.rect(x + ca * k, y + sa * k - h / 2, 2, h, 'fffbe6' if k < 1 else 'd6b98a')
    # ---- platelets + fibrin
    if 8.7 < q < 19.5:
        for i in range(64):
            st0 = 8.7 + i / 64 * 2.1
            if q < st0 or i / 64 < ss(17, 19.4, q):
                continue
            an, e = i * 2.39996, 1 - ss(st0, st0 + .55, q)
            rr = .5 + .46 * RP[i, 0]
            x, y = CX + 14 + np.cos(an) * 196 * rr, FY + np.sin(an) * 245 * rr
            if abs(x - CX) < 104 and abs(y - FY) > 50:
                x = CX + np.sign(x - CX + .1) * (108 + 30 * RP[i, 1])
            x += np.sign(x - CX) * e * 150 + 2 * np.sin(q * 3 + i)
            y += -e * 120
            if vis(x, y):
                v.star(x, y, q * 6 + i)
    if q > 10.3 and q < 20:
        f = lin(10.3, 13.2, q) * (1 - ss(17.4, 19.8, q))
        keep = a.copy()
        L = []
        for i in range(int(len(CH) * f) + 1):
            if i >= len(CH):
                break
            a0, b0, sg, r0, r1 = CH[i]
            gpr = np.clip(f * len(CH) - i, 0, 8) / 8 if q < 14 else 1
            p0 = np.array([CX + 14 + 196 * r0 * np.cos(a0), FY + 246 * r0 * np.sin(a0)])
            p1 = np.array([CX + 14 + 196 * r1 * np.cos(a0 + b0), FY + 246 * r1 * np.sin(a0 + b0)])
            pts = []
            for u in np.linspace(0, gpr, 7):
                z = p0 + (p1 - p0) * u
                pts.append((z[0], z[1] + sg * 4 * u * (1 - u) + 2 * np.sin(q * 3 + i) * u * (1 - u)))
            old = q > 16
            L.append((pts, ('c9a878', 'e8cfa0', 'a88458')[i % 3] if old else ('fffaf0', 'f2dcb0', 'd9b882')[i % 3], 2 if i % 4 == 0 else 1))
        v.lines(L)
        up = (np.abs(upx - CX) < BO) & (upy < fline(upx))
        lo = (np.abs(lx - CX) < BO) & (ly > fline(lx))
        bad = up | lo | callus | (np.hypot((X - CX - 14) / 205, (Y - FY) / 262) > .97)
        a[bad] = keep[bad]
    # ---- immune cells
    if 15.3 < q < 21.5:
        for i in range(14):
            e, o = 1 - ss(15.3 + i * .03, 16.3 + i * .03, q), ss(18.5 + i * .03, 20.5, q)
            an = i * 2.4 + .3
            rr = .45 + .5 * RP[i, 2]
            x = CX + np.cos(an) * (200 * rr + 260 * e + 240 * o) + 9 * np.sin(q * 3 + i)
            y = FY + np.sin(an) * 240 * rr + 9 * np.cos(q * 2.6 + i)
            if vis(x, y):
                v.blob(x, y, 9, '4a2436 b98f9c e6cccd fff6f2 ffffff', q * 3, i, .16, 1, ncol='5a3a94 8f72c4 d8c8ff')
    if 15.5 < q < 22.3:
        for i in range(7):
            x, y = mac(i, q)
            if vis(x, y, 60):
                v.blob(x, y, 25, '3f1c04 a5560f d47c1c f0a035 ffc95c ffeaa0', q * 1.4, i * 1.9, .17, 1, 1.15, .9, i + q * .5, gran=1)
                for k in range(3):                       # swallowed debris
                    an = k * 2.1 + q * 1.5 + i
                    v.rect(x + 15 * np.cos(an) - 2, y + 13 * np.sin(an) - 2, 5, 5, '5a141a')
                    v.rect(x + 15 * np.cos(an) - 1, y + 13 * np.sin(an) - 1, 3, 3, 'c0443c')
    # ---- new vessels sprout in
    if s['vess'] > 0 and q < 31:
        g = s['vess']
        L, dots = [], []
        for i, (ax_, ay, bx_, by_) in enumerate([(124, 380, 214, 462), (420, 390, 330, 470), (118, 620, 206, 548), (424, 622, 336, 540),
                                                 (116, 500, 190, 506), (426, 506, 352, 512), (128, 440, 200, 490), (414, 570, 344, 530)]):
            pts = [(ax_ + (bx_ - ax_) * u + 9 * np.sin(u * 8 + i), ay + (by_ - ay) * u + 9 * np.sin(u * 6 + i * 2)) for u in np.linspace(0, g, 24)]
            pts = [p for p in pts if p[1] > front or s['rem'] == 0]
            if len(pts) > 2:
                L += [(pts, '3d0610', 9), (pts, 'c0262e', 6), (pts, 'f2655a', 2)]
                dots += [pts[k] for k in range(int(q * 22) % 4, len(pts), 4)]
        if L:
            v.lines(L)
        for x, y in dots:
            v.rect(x - 1, y - 1, 3, 3, 'ffd0c0')
    # ---- osteoclasts eat the dead ends
    if 21.0 < q < 25:
        e = ss(21.0, 21.6, q) * (1 - ss(24, 24.9, q))
        for sd in (-1, 1):
            for i, (u, dl) in enumerate(BITES):
                xb = CX + u + (9 if sd > 0 else -7)
                g = np.clip((s['eat'] - dl * .7) / .65, 0, 1)
                yb = fline(np.array([xb]))[0] + sd * (s['gap'] * .5 - 6 + 20 * np.floor(g * 7) / 7)
                yb += sd * 3 * np.sin(q * 11 + i)
                if not vis(xb, yb, 50):
                    continue
                v.blob(xb, yb, 23 * e, '2c0830 7a2470 b04694 d672b4 f2a4d2 ffdcf0', q * 2, i * 2 + sd, .07, 4, 1.2, .8, 0, '2f0a44 6a2a8a c79af0', gran=1)
                for k in range(11):                      # acid fizz against the bone
                    ff = (q * 2.2 + k * .37) % 1
                    v.rect(xb - 24 + k * 4.6, yb + sd * (15 + 7 * ff), 3, 3, ('d8ff6a', '9be84a', 'f6ffc0')[k % 3])
                for k in range(3):                       # crumbs of old bone
                    ff = (q * 1.6 + k * .33 + i * .2) % 1
                    v.rect(xb + (k - 1) * 22, yb + sd * 16 - sd * ff * 46, 4, 4, 'f6e6bf')
    # ---- osteoblasts: a sheet on the callus and a front closing the gap
    if 23.0 < q < 31.2:
        def osteo(x, y, k, big=1):
            n = 13 if big else 11
            b = 1.2 * np.sin(q * 7 + k)
            v.rect(x - n // 2 - 1, y - n // 2 - 1 + b, n + 2, n + 2, '052a2c')
            v.rect(x - n // 2, y - n // 2 + b, n, n, '24a78c')
            v.rect(x - n // 2, y - n // 2 + b, n, 3, '9dffdc')
            v.rect(x - n // 2, y - n // 2 + b, 2, n, '5fe0bb')
            v.rect(x - 3, y - 2 + b, 7, 6, '0a4a4c')
            v.rect(x - 2, y - 1 + b, 2, 2, 'b8fff0')
        for sd in (-1, 1):
            for i in range(19):
                y = FY - 126 + i * 14
                if q < 23.0 + i * .05 or (s['rem'] > 0 and y < front + 8):
                    continue
                x = CX + sd * (BO + 60 * bulge(y - FY) + 7)
                if vis(x, y):
                    osteo(x, y, i)
        if 23.9 < q < 27.3:
            for i in range(13):
                x = CX - 78 + i * 13
                f0 = fline(np.array([float(x)]))[0]
                h = (s['gap'] * .5 + 20) * (1 - s['hard']) + 2
                for sd in (-1, 1):
                    if vis(x, f0):
                        osteo(x, f0 + sd * h, i + sd, 0)
    # ---- remodelling crew rides the front
    if 0 < s['rem'] < 1:
        for i in range(7):
            x = CX - 120 + i * 40
            if abs(x - CX) > BO + 60 * bulge(front - FY) + 4:
                continue
            v.blob(x, front + 14 + 3 * np.sin(q * 9 + i), 17, '2c0830 7a2470 b04694 d672b4 f2a4d2 ffdcf0', q * 2, i, .08, 4, 1.15, .85, 0, '2f0a44 6a2a8a c79af0', gran=1)
            for k in range(2):
                xx, yy = x - 9 + 18 * k, front - 12 + 1.5 * np.sin(q * 7 + i + k)
                v.rect(xx - 7, yy - 7, 14, 13, '052a2c')
                v.rect(xx - 6, yy - 6, 12, 11, '24a78c')
                v.rect(xx - 6, yy - 6, 12, 3, '9dffdc')
                v.rect(xx - 3, yy - 1, 6, 5, '0a4a4c')
    # ---- cast lining, top edge, dark room
    cst = ss(14.4, 14.9, q)
    if cst > 0:
        w = 34 * cst
        k = (X < w) | (X >= W - w)
        cv = tone(np.clip(.7 + .15 * np.sin(Y / 4 + X * .7), 0, .99), pal('7f95a0 b7c8ce e0eae9 ffffff'), .4)
        a[k] = cv[k]
        a[(np.abs(X - w) < 1.5) | (np.abs(X - W + w) < 1.5)] = hexc('3c4c58')
    top = 168 + 4 * np.sin(X / 34) + 2.4 * np.sin(X / 10) + 3 * np.sin(t * 1.5 + X / 60)
    top = np.where(np.abs(X - CX) < 90, 152 + ((X - CX) / 90) ** 2 * 10, top)
    k = Y < top
    a[k] = np.where((Y % 48 < 24)[..., None], hexc('0a1418'), hexc('0c191e'))[k]
    a[(Y >= top) & (Y < top + 3)] = hexc('ffe9d6')
    a[(Y >= top + 3) & (Y < top + 6)] *= .5
    return a.clip(0, 255)
