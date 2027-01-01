"""Rabies - every sprite and backdrop, painted once on a 540x960 pixel grid."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'broken-bone'))
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, binary_erosion, binary_dilation
from engine import hexc, pal, rng, noise, ss, lin, tone, voro

W, H = 540, 960
Y, X = np.mgrid[0:H, 0:W].astype(float)
n1, n2, n3 = noise(H, W, 30, 1), noise(H, W, 7, 2), noise(H, W, 1.6, 3)


def spline(p, closed=True, n=10):
    p = np.array(p, float)
    q = np.vstack([p[-1], p, p[:2]]) if closed else np.vstack([p[0], p, p[-1]])
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        u = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    if not closed:
        out.append(p[-1:])
    return np.vstack(out)


def poly(pts, h=H, w=W, smooth=True):
    im = Image.new('L', (w, h))
    ImageDraw.Draw(im).polygon([tuple(v) for v in (spline(pts) if smooth else pts)], fill=255)
    return np.asarray(im) > 0


def stroke(pts, r, h=H, w=W, closed=False):
    im = Image.new('L', (w, h), 255)
    ImageDraw.Draw(im).line([tuple(v) for v in spline(pts, closed)], fill=0, width=1)
    return edt(np.asarray(im) > 0) < r


def value(m, r=30, light=(.5, -.6, .62), blur=2):
    """light on a shape as if it were inflated"""
    d = np.clip(edt(m) / r, 0, 1)
    gy, gx = np.gradient(gf(np.sqrt(1 - (1 - d) ** 2) * r, blur))
    return np.clip(.08 + .8 * (-gx * light[0] - gy * light[1] + light[2]) / np.sqrt(1 + gx * gx + gy * gy), 0, .99)


def put(a, m, p, r=30, tex=0, dith=.4, out=2, light=(.5, -.6, .62), blur=2):
    """paint a lit shape with a dark outline into an rgb or rgba image"""
    c = tone(np.clip(value(m, r, light, blur) + tex, 0, .99), pal(p), dith)
    if out:
        c[m & ~binary_erosion(m, iterations=out, border_value=1)] = pal(p)[0]
    a[m, :3] = c[m]
    if a.shape[2] == 4:
        a[m, 3] = 255


def paste(a, s, x, y, ang=0., piv=(0, 0), k=1., row=None):
    """nearest-neighbour sprite paste: pivot lands on x,y; row(y) shears"""
    h, w = s.shape[:2]
    c, q = np.cos(ang), np.sin(ang)
    cx = np.array([[u - piv[0], v - piv[1]] for u in (0, w) for v in (0, h)]) * k
    ox, oy = cx[:, 0] * c - cx[:, 1] * q + x, cx[:, 0] * q + cx[:, 1] * c + y
    pad = 40 if row is not None else 1
    x0, x1, y0, y1 = int(max(ox.min() - pad, 0)), int(min(ox.max() + pad, a.shape[1])), int(max(oy.min() - 1, 0)), int(min(oy.max() + 1, a.shape[0]))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    if row is not None:
        xx = xx - row(yy)
    u, v = xx + .5 - x, yy + .5 - y
    iu, iv = np.floor((c * u + q * v) / k + piv[0]).astype(int), np.floor((-q * u + c * v) / k + piv[1]).astype(int)
    ok = (iu >= 0) & (iu < w) & (iv >= 0) & (iv < h)
    g = s[np.where(ok, iv, 0), np.where(ok, iu, 0)]
    ok &= g[..., 3] > 0
    a[y0:y1, x0:x1][ok] = g[ok][:, :a.shape[2]]


blank = lambda h=H, w=W: np.zeros((h, w, 4))


# ------------------------------------------------------------------ street at golden hour
def street():
    a = np.zeros((H, W, 3))
    v = Y / 500 + .03 * np.sin(X / 60) + .02 * n1
    a[:] = tone(np.clip(v, 0, .99), pal('2f6f9a 4a90b0 79b3ba b3cdb2 ecd9a0 f9c577 f6a65a'), .7)
    d = np.hypot(X - 452, Y - 300)
    for r, c, w in ((150, 'ffe0a0', .25), (95, 'ffe8b0', .4), (48, 'fff6d8', 1)):
        m = d < r + 2 * n2 * (r > 50)
        a[m] = a[m] * (1 - w) + hexc(c) * w
    for cx, cy, s in ((120, 110, 1.3), (330, 190, 1), (30, 250, .9), (500, 90, 1.1)):
        m = np.zeros((H, W), bool)
        for dx, dy, r in ((-50, 8, 18), (-22, -4, 26), (12, 0, 24), (42, 9, 16)):
            m |= ((X - cx - dx * s) ** 2 + ((Y - cy - dy * s) * 1.5) ** 2 < (r * s) ** 2) & (Y < cy + 14 * s)
        a[m] = tone(np.clip(.9 - (Y - cy + 20) / 50 + .05 * n2, 0, .99), pal('e8a070 f4c490 fce2b8 fff6e0'), .6)[m]
    r = rng(5)
    for base, c, lit, hh in ((470, 'c08a72', 'ffe2a0', 190), (480, '7a5a66', 'ffd27a', 130)):   # town
        x = -10
        while x < W:
            w, h = r.integers(36, 74), r.integers(50, hh)
            m = (X >= x) & (X < x + w) & (Y > base - h) & (Y < base)
            a[m] = hexc(c)
            a[m & (X > x + w - 5)] = np.minimum(hexc(c) * 1.35, 255)
            for yy in range(base - h + 9, base - 8, 15):
                for xx in range(x + 7, x + w - 12, 12):
                    if r.random() < .5:
                        a[yy:yy + 7, max(xx, 0):max(xx + 5, 0)] = hexc(lit)
            x += w + r.integers(-3, 9)
    for i in range(22):                                           # trees, lit from the sun side
        x, y, R = i * 27 + r.integers(-9, 9), 462 + r.integers(-16, 10), r.integers(28, 46)
        m = np.hypot(X - x, (Y - y) * 1.15) + 4 * n3 + 3 * n2 < R
        a[m] = tone(np.clip(.42 + (X - x) / R * .25 - (Y - y) / R * .3 + .08 * n3, 0, .99), pal('1a3a38 28564a 3f7a4c 72994a b8b84c f0d070'), .6)[m]
    m = (Y > 488) & (Y < 540)
    a[m] = tone(np.clip(.35 + (Y - 488) / 110 + .1 * n3 + .05 * n2, 0, .99), pal('2f5a3e 4c7a42 7d9a48 b8b455 e8cf70'), .7)[m]
    for x in range(-10, W, 34):                                   # park fence
        m = (np.abs(X - x) < 3) & (Y > 452) & (Y < 528)
        a[m] = hexc('3a2a34')
        a[m & (X > x + 1)] = hexc('d08a5a')
    for y in (466, 504):
        a[y:y + 5] = hexc('3a2a34'); a[y] = hexc('e0a068')
    dep = (Y - 540) / 420
    g = Y >= 540
    v = .3 + .34 * dep + .035 * n2 + .05 * n3 + .16 * np.exp(-((X - 452) / (70 + 120 * np.clip(dep, 0, 1))) ** 2)
    a[g] = tone(np.clip(v, 0, .99), pal('4f4652 6b5d64 8a7672 ab9283 cdb096 ecd2a8'), .6)[g]
    a[540:548] = hexc('e6c79a'); a[548:552] = hexc('43394a')
    for yy in (592, 660, 760, 890):
        k = np.abs(Y - yy - .8 * np.sin(X / 13)) < 1.2
        a[k] = hexc('473d4a'); a[np.roll(k, 2, 0)] = hexc('d9bb96')
    for sx in np.arange(-900, 1500, 190):
        k = (np.abs(X - (300 + (sx - 300) * (.45 + .75 * dep))) < .8 + 1.2 * dep) & g
        a[k] = hexc('473d4a')
    k = g & (rng(3).random((H, W)) < .01)
    a[k] = hexc('5a4c56')
    r = rng(8)                                                     # fallen leaves
    for _ in range(46):
        x, y = r.integers(0, W - 8), r.integers(560, 950)
        a[y:y + 3, x:x + 6] = hexc(('d0702a', 'e8a03c', '9a4a26')[r.integers(3)])
        a[y, x + 1:x + 4] = hexc('f8c860')
    return a


STREET = street()
SKIN = '5a2a2c 9a5244 c07a5c dba07a efc49c fde3c0'


# ------------------------------------------------------------------ leg
LEGM = poly([(300, -60), (297, 60), (272, 190), (257, 300), (266, 420), (296, 560), (318, 660), (322, 760), (400, 760), (398, 660), (416, 520), (434, 360), (440, 200), (452, 60), (458, -60)])


def leg(xray=False):
    s = blank()
    if xray:
        v = .25 + .5 * np.clip(1 - edt(LEGM) / 26, 0, 1) + .03 * n2
        s[LEGM, :3] = tone(np.clip(v, 0, .99), pal('06162c 0b2a4c 14507a 2c86ac 7fe0f0'), .5)[LEGM]
        s[LEGM, 3] = 255
        for p, r, k in (([(392, -40), (388, 60), (384, 260), (372, 480), (362, 690)], 15, 7), ([(338, 60), (330, 260), (332, 480), (340, 690)], 7, 4)):
            b = stroke(p, r) | (stroke([p[0], p[1]], r + k)) | stroke(p[-1:] + [(p[-1][0], 640)], r + k)
            put(s, b & LEGM, '5aa0c0 a8dcea d8f6fc f4ffff', 12, .1, .4, 1)
        for p, r in ((NERVE, 4), ([(300, 330), (276, 372), (268, 400)], 3), ([(306, 300), (284, 300), (268, 280)], 2.4), ([(316, 460), (292, 480), (284, 510)], 2.4), ([(330, 620), (352, 680), (350, 750)], 2.4)):
            b = stroke(p, r + 2) & LEGM; s[b, :3] = hexc('7a3a08')
            b = stroke(p, r) & LEGM; s[b, :3] = hexc('ffc23c')
            b = stroke(p, r * .4) & LEGM; s[b, :3] = hexc('fff4b0')
    else:
        mus = .10 * np.exp(-((X - 300) / 26) ** 2 - ((Y - 330) / 130) ** 2) - .12 * np.exp(-((X - 345 - 12 * np.sin(Y / 120)) / 9) ** 2) * ss(150, 300, Y) * (1 - ss(560, 700, Y))
        hair = -.13 * ((noise(H, W, (4, .7), 21) > 1.75) & (Y > 150))
        put(s, LEGM, SKIN, 70, mus + hair + .025 * n2, .55, 2, blur=5)
        k = LEGM & (np.abs(X - 372 - 9 * np.sin(Y / 42)) < 1.6) & (Y > 420) & (Y < 640)
        s[k, :3] = hexc('b48a86')
    sh = poly([(276, -60), (274, 40), (270, 104), (352, 118), (474, 100), (478, -60)])
    fold = .1 * np.sin(X / 11 + Y / 26) + .06 * np.sin(Y / 8)
    put(s, sh, '0e1a30 1c3458 2c5480 4a7ea8 86b4cc', 60, fold, .5, 2, blur=4)
    k = sh & (np.abs(Y - 92 - 10 * np.sin((X - 270) / 62)) < 1.3); s[k, :3] = hexc('b8d4dc')
    so = poly([(312, 655), (316, 700), (318, 790), (408, 790), (402, 700), (404, 652), (358, 662)])
    put(s, so, '6a6a7a b4b2b8 dedad4 f6f0e2 ffffff', 34, -.1 * ((X % 7) < 2), .4)
    k = so & (Y > 678) & (Y < 690); s[k, :3] = hexc('d0452e')
    k = so & (Y > 696) & (Y < 702); s[k, :3] = hexc('2c5480')
    sn = poly([(304, 742), (300, 800), (302, 846), (400, 850), (520, 850), (528, 822), (498, 800), (440, 778), (412, 742), (360, 752)])
    put(s, sn, '3a1016 8a1f28 c03a30 e0603c f6a060', 34, .03 * n3, .5)
    s[poly([(300, 838), (300, 866), (420, 870), (528, 866), (532, 840), (420, 846)]), :] = [*hexc('f6ead2'), 255]
    s[poly([(302, 858), (302, 868), (420, 872), (526, 868), (528, 858), (420, 862)]), :] = [*hexc('b89a88'), 255]
    for i in range(5):
        k = stroke([(408 + i * 15, 752 + i * 9), (396 + i * 18, 776 + i * 7)], 3); s[k, :] = [*hexc('fff6e6'), 255]
    s[stroke([(312, 820), (350, 796), (400, 816), (452, 826)], 5), :] = [*hexc('fff0dc'), 255]
    return s


NERVE = [(352, -40), (346, 80), (322, 220), (306, 320), (312, 430), (330, 560), (342, 700)]
LEG, LEGX = leg(), leg(True)
BITE = (287, 402)


# ------------------------------------------------------------------ dog
def dog():
    h, w = 470, 440
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    fur = .07 * noise(h, w, (1, 5), 31) + .05 * noise(h, w, (2, 9), 32)
    rag = noise(h, w, 2, 33)
    coat = '1c0e0c 4a2716 7c4620 ae7030 d9a256 f6d896'
    dark = '08080c 17141c 2c262e 4a3e44 7a6660 b09a84'
    hd = blank(h, w)
    m = poly([(402, 196), (394, 176), (350, 166), (304, 160), (276, 140), (250, 112), (206, 92), (150, 96), (90, 124), (-40, 150), (-40, 480), (90, 440),
              (160, 350), (205, 300), (238, 262), (282, 240), (340, 236), (388, 228)], h, w)
    m = m & (edt(m) + 2.2 * rag * (xx < 250) > 1.5)
    put(hd, m, coat, 70, fur, .6, 2, blur=4)
    dk = m & ((xx > 318 - .3 * (yy - 160) + 7 * rag) | (yy < 128 + .35 * (200 - xx).clip(0) + 9 * rag) & (xx < 250))
    tmp = hd.copy(); put(tmp, m, dark, 70, fur + .05, .6, 2, blur=4); hd[dk] = tmp[dk]
    k = m & (np.hypot((xx - 190) / 50, (yy - 215) / 46) + .12 * rag < 1); hd[k, :3] = hd[k, :3] * .7 + hexc('f2c67e') * .3
    for i in range(4):                                             # snarl folds on the muzzle
        hd[stroke([(300 + i * 18, 176 + i), (292 + i * 18, 196), (300 + i * 18, 214)], 1.6, h, w) & m, :3] = hexc('08080c')
    ns = poly([(384, 176), (404, 178), (412, 194), (402, 208), (386, 202)], h, w); put(hd, ns, '050508 15151c 30303a 6a6a78 c8c8d4', 11, 0, .3, 1)
    hd[stroke([(398, 198), (404, 194)], 2.4, h, w), :3] = 0
    k = np.hypot((xx - 268) / 15, (yy - 160) / 9.5) < 1; hd[k] = [*hexc('0a0608'), 255]
    k = np.hypot((xx - 269) / 10, (yy - 161) / 7.5) < 1; hd[k] = [*hexc('e89a20'), 255]
    k = np.hypot((xx - 269) / 7, (yy - 163) / 4) < 1; hd[k] = [*hexc('ffd050'), 255]
    k = np.hypot(xx - 271, yy - 161) < 4; hd[k] = [*hexc('0a0608'), 255]
    hd[156:159, 272:275] = [255, 255, 255, 255]
    hd[stroke([(246, 150), (266, 148), (288, 158)], 3.4, h, w), :3] = hexc('08080c')
    teeth = blank(h, w)
    for x, L, b in ((366, 46, 9), (386, 16, 5), (396, 13, 4), (338, 17, 7), (318, 20, 8), (296, 18, 9), (274, 14, 8)):
        y0 = 226 + (366 - x) * .11
        put(teeth, poly([(x - b, y0 - 9), (x - b * .9, y0 + L * .4), (x - 2, y0 + L), (x + b * .6, y0 + L * .5), (x + b, y0 - 9)], h, w), '6a5040 c8ac80 efe0b8 fffbe8 ffffff', 7, 0, .3, 1)
    gum = blank(h, w)                                              # inside of the mouth
    put(gum, poly([(214, 268), (262, 236), (392, 220), (388, 240), (300, 262), (232, 292)], h, w), '2a0610 5a1020 8f2434 c04a50 e88a80', 16, 0, .4, 0)
    jaw = blank(h, w)
    put(jaw, poly([(236, 262), (300, 262), (380, 252), (384, 262), (300, 280), (236, 284)], h, w), '2a0610 5a1020 8f2434 c04a50 e88a80', 14, 0, .4, 0)
    put(jaw, poly([(246, 254), (300, 248), (348, 250), (366, 258), (340, 268), (262, 274)], h, w), '6a1828 b0404c e07078 f6a09a ffd0c0', 12, 0, .4, 1)
    for x, L, b in ((358, 36, 8), (374, 13, 4), (330, 13, 7), (308, 15, 8), (286, 14, 8)):
        put(jaw, poly([(x - b, 272), (x - b * .8, 262 - L * .4), (x + 2, 262 - L), (x + b * .8, 262 - L * .3), (x + b, 272)], h, w), '6a5040 c8ac80 efe0b8 fffbe8 ffffff', 7, 0, .3, 1)
    jm = poly([(196, 262), (246, 272), (320, 270), (372, 262), (386, 268), (378, 286), (330, 304), (262, 312), (190, 330)], h, w)
    jm = jm & (edt(jm) + 1.4 * rag * (xx < 300) > 1)
    put(jaw, jm, coat, 22, fur, .6, 2); tmp = jaw.copy(); put(tmp, jm, dark, 22, fur + .06, .6, 2); k = jm & (xx > 290 + 8 * rag); jaw[k] = tmp[k]
    ear = blank(h, w)
    em = poly([(196, 116), (170, 72), (110, 30), (92, 34), (104, 84), (140, 136), (176, 142)], h, w)
    em = em & (edt(em) + 1.2 * rag > 1)
    put(ear, em, dark, 22, fur + .05, .6, 2)
    put(ear, poly([(176, 112), (150, 76), (118, 52), (126, 86), (150, 120)], h, w), '3a1418 7a3a34 b46a54 dca080', 14, fur, .5, 0)
    return hd, teeth, gum, jaw, ear


DOG, TEETH, GUM, JAW, EAR = dog()


# ------------------------------------------------------------------ viruses, antibodies
def virus(L=64, dead=False):
    """bullet-shaped particle, nose to the right"""
    h, w = 64, L + 40
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    s = blank(h, w)
    sp = '2a3440 5a6874 8a98a0 b8c4c8' if dead else '3a1a00 b04a08 ff8a1c ffd070'
    bd = '20262e 4a5560 76848c a4b0b4 d0d8d8' if dead else '0c2a10 1f6a24 3fae34 86e04a d8ff8a'
    x0, x1 = 20, w - 38
    for x in np.arange(x0 + 3, x1 + 2, 8):
        for d in (-1, 1):
            put(s, stroke([(x, 32), (x, 32 + d * 23)], 1.8, h, w) | (np.hypot(xx - x, yy - 32 - d * 24) < 3.7), sp, 4, .1, .2, 1)
    for an in (-50, -18, 18, 50):
        u, v = np.cos(np.radians(an)), np.sin(np.radians(an))
        put(s, stroke([(x1, 32), (x1 + 23 * u, 32 + 23 * v)], 1.8, h, w) | (np.hypot(xx - x1 - 24 * u, yy - 32 - 24 * v) < 3.7), sp, 4, .1, .2, 1)
    m = (xx >= x0) & (xx <= x1) & (np.abs(yy - 32) < 17) | (np.hypot(xx - x1, yy - 32) < 17)
    put(s, m, bd, 15, -.16 * (((xx + (yy - 32) * .3) % 8) < 2.4), .3, 2)
    return s


VIR, VDEAD = virus(), virus(dead=True)


def antibody():
    s = blank(40, 40)
    for p, c in (([(20, 38), (20, 20)], '0a2a50 2a7ac8 7ad0ff e8fbff'), ([(20, 21), (8, 6)], '0a2a50 2a7ac8 7ad0ff e8fbff'), ([(20, 21), (32, 6)], '0a2a50 2a7ac8 7ad0ff e8fbff')):
        put(s, stroke(p, 3.6, 40, 40), c, 4, .1, .2, 1)
    for x in (7, 33):
        yy, xx = np.mgrid[0:40, 0:40]
        put(s, np.hypot(xx - x, yy - 6) < 4.6, '6a4a00 e0a020 ffe070 fffbd0', 5, 0, .2, 1)
    return s


ANTI = antibody()


# ------------------------------------------------------------------ skin slice
SURF, MUS = 300, 600
SH = H + 160
_y, _x = np.mgrid[0:SH, 0:W + 200].astype(float)


def skin():
    hh, ww = SH, W + 200
    wob = 5 * np.sin(_x / 53) + 3 * np.sin(_x / 21)
    a = np.zeros((hh, ww, 3))
    y = _y - wob * np.clip((_y - 200) / 200, .4, 1)
    q = [noise(hh, ww, s, 60 + i) for i, s in enumerate((2, (1, 9), 14, 5))]
    a[:] = tone(np.clip(.5 + .1 * q[0] + .12 * q[1], 0, .99), pal('8a3a50 b0586a cf7f86 e8a8a4 f8cfc2'), .5)   # dermis
    r = rng(4)
    for x in range(8, ww, 30):                                     # capillary loops
        t = 388 + r.integers(-8, 8)
        im = Image.new('L', (ww, hh), 255)
        ImageDraw.Draw(im).line([tuple(v) for v in spline([(x, 452), (x - 2, t + 14), (x + 6, t), (x + 13, t + 14), (x + 12, 452)], False)], fill=0, width=1)
        x0, x1 = max(x - 12, 0), min(x + 28, ww)
        d = edt(np.asarray(im)[t - 10:456, x0:x1] > 0)
        b = a[t - 10:456, x0:x1]
        for lim, c in ((5, '4a0a1a'), (3.6, 'b8242e'), (1.6, 'f4695a')):
            b[d < lim] = hexc(c)
    i, d1, d2, ox, oy = voro(hh, ww, 15, 15, 11, .24)              # epidermis
    dep = (y - 308) / 64
    c = tone(np.clip(1.02 - d1 / 15 - (ox + oy) * .02, 0, .99), pal('b04a72 d8708c f09ca4 fcc6c0 ffe6dc'), .3)
    c = c * np.clip(1.06 - .22 * dep, .7, 1.1)[..., None]
    c[(d2 - d1) < 1.7] = hexc('8a2c58')
    c[np.hypot(ox, oy) < 3.8] = hexc('9a3a78'); c[np.hypot(ox + 1, oy + 1) < 1.6] = hexc('5a1a58')
    edge = 372 + 9 * np.sin(_x / 30 * 6.283)
    m = y < edge; a[m] = c[m]
    a[(y >= edge) & (y < edge + 3)] = hexc('ffe8dc')
    m = y < 312
    a[m] = tone(np.clip(.6 + .3 * np.sin(_y * 1.3 + 3 * np.sin(_x / 17)), 0, .99), pal('a8744a d8a468 f0cc90 fdeabc'), .4)[m]
    i, d1, d2, ox, oy = voro(hh, ww, 34, 30, 22, .32)              # fat
    f = tone(np.clip(.98 - d1 / 32 - (ox + oy) * .012, 0, .99), pal('a8641e d0902c ecb848 f8d870 ffeea0 fffbd8'), .35)
    f[d2 - d1 < 3.6] = hexc('a85048'); f[d2 - d1 < 1.4] = hexc('74283a')
    m = (y > 474) & (y < 584); a[m] = f[m]
    a[(y > 470) & (y < 475)] = hexc('7a2440')
    m = (y >= 584) & (y < MUS); a[m] = tone(np.clip(.5 + .2 * q[1], 0, .99), pal('b07a80 dcb0a8 f6dccc fff4e8'), .5)[m]
    fw = 30.; yy = y + 5 * np.sin(_x / 90 + np.floor(y / 90)); fi = np.floor(yy / fw).astype(int); fy = yy / fw % 1   # muscle
    v = .84 - 2.5 * (fy - .42) ** 2 + rng(8).uniform(-.07, .07, 99)[fi % 99] - .1 * (((_x + np.abs(fy - .5) * 14) % 9) < 3) + .03 * q[0]
    c = tone(np.clip(v, 0, .99), pal('3c0814 6a1420 92242c b83c3a d8604e ee947a'), .45)
    c[fy < .07] = hexc('280510'); c[(fy >= .07) & (fy < .13)] = hexc('e88a78')
    m = y >= MUS; a[m] = c[m]
    for _ in range(70):
        x0, k = r.integers(5, ww - 20), r.integers(0, 15)
        y0 = int(MUS + k * 30 + 20)
        if y0 < hh - 8:
            a[y0:y0 + 6, x0:x0 + 15] = hexc('3a1038'); a[y0 + 1:y0 + 5, x0 + 2:x0 + 13] = hexc('8a3a78'); a[y0 + 1:y0 + 3, x0 + 3:x0 + 8] = hexc('d08ab8')
    return a


SKINT = skin()
BULB = (404, 752)                                                  # nerve ending


def nerve_sprite():
    s = blank()
    main = [(600, 540), (530, 590), (486, 660), (440, 712), (404, 752)]
    side = [[(486, 660), (502, 740), (478, 806), (430, 842)], [(530, 590), (470, 610), (420, 640), (372, 660)]]
    for p, r in [(side[0], 8), (side[1], 7), (main, 15)]:
        put(s, stroke(p, r), '5a3208 b47818 eab43a ffe07a fff8cc', r, .04 * n3, .3, 2)
    for i, f in enumerate(np.linspace(.12, .8, 6)):                # myelin segments
        q = spline(main, False); j = int(f * (len(q) - 1)); d = np.hypot(X - q[j][0], Y - q[j][1]); k = (d < 17) & (np.abs((X - q[j][0]) * (q[j + 1][0] - q[j][0]) + (Y - q[j][1]) * (q[j + 1][1] - q[j][1])) < 9)
        s[k & (s[..., 3] > 0), :3] = hexc('8a5a14')
    for x, y, r in ((BULB[0], BULB[1], 30), (430, 842, 18), (372, 660, 17)):
        put(s, np.hypot(X - x, (Y - y) * 1.1) < r, '5a3208 c8871c f2c24a ffe68a fffbd8', r * .8, 0, .3, 2)
    return s


NRV = nerve_sprite()


# ------------------------------------------------------------------ inside the nerve: tile repeats every 960 rows
def axon():
    a = np.zeros((H, W, 3))
    q = [noise(H, W, s, 80 + i) for i, s in enumerate((2.5, (14, 1.5), 10))]
    d = np.abs(X - 270)
    a[:] = tone(np.clip(.45 + .1 * q[0] + .1 * q[2], 0, .99), pal('0c1440 16246a 20409a 3068c0'), .8)
    i, d1, d2, ox, oy = voro(H, W, 24, 24, 91, .4)
    k = (d1 < 3.4) & (i % 3 == 0); a[k] = hexc('58a8e8'); a[(d1 < 1.4) & (i % 3 == 0)] = hexc('d8f4ff')
    for x in (178, 270, 362):                                      # transport tracks
        u = np.abs(X - x)
        bead = ((Y + 5 * ((X - x) // 6 % 2)) % 10)
        m = u < 13
        a[m] = tone(np.clip(.95 - u / 15 - .35 * (bead < 2), 0, .99), pal('0a3a4a 127a86 2ab8b0 7ae8cc dcfff0'), .3)[m]
        a[(u >= 13) & (u < 15)] = hexc('061a30')
    node = np.minimum(Y % 480, 480 - Y % 480)                      # gaps in the myelin
    side = 142 + 10 * np.exp(-(node / 26) ** 2) * -1
    sh = (d > side) & (node > 16)
    u = np.clip((d - side) / 70, 0, 1)
    c = tone(np.clip(.8 - .35 * np.abs(u - .35) * 2 - .26 * ((d - side + 2 * q[2]) % 9 < 2.6) + .04 * q[0], 0, .99), pal('5a3a10 a8742a dcae4e f6dc8a fffbe0'), .4)
    m = sh & (d < side + 70); a[m] = c[m]
    a[(np.abs(d - side) < 2.5)] = hexc('2a1408')
    m = (d >= side + 70) | ((d > side) & (node <= 16))
    a[m] = tone(np.clip(.5 + .15 * q[1] - .2 * (d > 220), 0, .99), pal('2a0a20 58182e 8a2c3e b85056'), .6)[m]
    return a


AXON = axon()


def mito():
    s = blank(70, 120)
    yy, xx = np.mgrid[0:70, 0:120].astype(float)
    m = np.hypot(np.clip(np.abs(xx - 60) - 28, 0, None), yy - 35) < 22
    put(s, m, '4a1408 a03a14 e06a2a f8a450 ffd89a', 20, -.28 * ((np.abs(np.sin(xx / 7)) * 30 > np.abs(yy - 35) * 1.6 + 6) & (np.abs(np.sin(xx / 7)) > .8)), .3, 2)
    return s


MITO = mito()


# ------------------------------------------------------------------ whole body, front view
PATH = spline([(330, 772), (322, 690), (312, 600), (298, 520), (272, 470), (270, 380), (270, 280), (270, 190), (270, 118)], False)


def body():
    a = np.zeros((H, W, 3))
    a[:] = tone(np.clip(.55 - np.hypot(X - 270, Y - 420) / 900 + .02 * n1, 0, .99), pal('040a16 06142a 0a2240 0e3050'), 1)
    a[(X % 36 < 1) | (Y % 36 < 1)] = hexc('103050')
    caps = [((270, 112), (270, 126), 50), ((270, 160), (270, 210), 24), ((226, 236), (314, 236), 32), ((250, 250), (290, 250), 52), ((262, 300), (278, 420), 48), ((246, 462), (294, 462), 44),
            ((212, 236), (178, 360), 21), ((178, 360), (160, 470), 16), ((158, 480), (154, 512), 13), ((328, 236), (362, 360), 21), ((362, 360), (380, 470), 16), ((382, 480), (386, 512), 13),
            ((240, 480), (222, 660), 34), ((222, 660), (214, 840), 23), ((212, 870), (196, 900), 15), ((300, 480), (318, 660), 34), ((318, 660), (326, 840), 23), ((328, 870), (344, 900), 15)]
    m = np.zeros((H, W), bool)
    for p, q, r in caps:
        vx, vy = q[0] - p[0], q[1] - p[1]
        u = np.clip(((X - p[0]) * vx + (Y - p[1]) * vy) / (vx * vx + vy * vy), 0, 1)
        m |= np.hypot(X - p[0] - u * vx, Y - p[1] - u * vy) < r
    m = gf(m.astype(float), 5) > .5
    v = .2 + .6 * np.clip(1 - edt(m) / 15, 0, 1) + .03 * n2
    a[m] = tone(np.clip(v, 0, .99), pal('0a2444 0f3a62 1a5c86 3a9cc0 9aeaf6'), .5)[m]
    b = blank()
    bn = '3a7a9a 7ab8cc b4e0e8 e0f8fa'
    for p, r in (([(212, 240), (182, 352)], 7), ([(178, 368), (160, 466)], 5), ([(328, 240), (358, 352)], 7), ([(362, 368), (380, 466)], 5), ([(242, 492), (224, 650)], 10), ([(222, 672), (214, 850)], 8),
                 ([(298, 492), (316, 650)], 10), ([(318, 672), (326, 850)], 8), ([(216, 232), (262, 222)], 4), ([(324, 232), (278, 222)], 4)):
        k = stroke(p, r)
        for e in (p[0], p[-1]):
            k |= np.hypot(X - e[0], Y - e[1]) < r * 1.5
        put(b, k, bn, 8, -.12, .4, 1)
    for i in range(7):
        for sd in (-1, 1):
            w = 46 + 5 * np.sin(i / 2)
            put(b, stroke([(270 + sd * 7, 250 + i * 17), (270 + sd * w, 244 + i * 18), (270 + sd * (w + 2), 262 + i * 18), (270 + sd * 16, 274 + i * 17)], 2.8), bn, 4, -.2, .4, 1)
    put(b, poly([(226, 440), (252, 452), (288, 452), (314, 440), (318, 474), (296, 500), (270, 490), (244, 500), (222, 474)]), bn, 18, -.15, .4, 1)
    for y in range(184, 452, 13):
        put(b, (np.abs(X - 270) < 9) & (np.abs(Y - y) < 5), bn, 5, -.15, .4, 1)
    sk = poly([(270, 66), (306, 82), (314, 118), (298, 150), (286, 172), (254, 172), (242, 150), (226, 118), (234, 82)])
    put(b, sk, bn, 30, -.2, .4, 1)
    br = np.hypot((X - 270) / 36, (Y - 104) / 28) < 1
    g = np.abs(noise(H, W, 4, 15))
    put(b, br, '6a1c3a b04a66 e08090 f8b4ae ffe0d4', 20, -.3 * (g < .28), .3, 1)
    k = b[..., 3] > 0; a[k] = b[k][:, :3]
    nv = [[(270, 290), (226, 252), (196, 320), (176, 400), (158, 500)], [(270, 290), (314, 252), (344, 320), (364, 400), (382, 500)], [(270, 470), (242, 520), (228, 620), (218, 740), (210, 870)], [(322, 690), (316, 780), (330, 880)]]
    for p in nv:
        a[stroke(p, 3)] = hexc('6a3a08'); a[stroke(p, 1.7)] = hexc('e8a830')
    im = Image.new('L', (W, H), 255); ImageDraw.Draw(im).line([tuple(p) for p in PATH], fill=0); d = edt(np.asarray(im) > 0)
    a[d < 5] = hexc('6a3a08'); a[d < 3.4] = hexc('ffc23c'); a[d < 1.2] = hexc('fff6c0')
    return a


BODY = body()


# ------------------------------------------------------------------ head in profile
def head():
    a = np.zeros((H, W, 3))
    a[:] = tone(np.clip(.6 - np.hypot(X - 250, Y - 420) / 760 + .02 * n1, 0, .99), pal('040a16 06142a 0a2240 0e3050 144266'), 1)
    hd = poly([(250, 150), (360, 170), (432, 250), (444, 340), (452, 390), (488, 470), (462, 492), (466, 528), (456, 552), (462, 590), (430, 630), (360, 640), (330, 700), (340, 1000), (80, 1000), (110, 800), (92, 640), (58, 520), (48, 380), (84, 250), (160, 172)])
    v = .18 + .62 * np.clip(1 - edt(hd) / 24, 0, 1) + .025 * n2
    a[hd] = tone(np.clip(v, 0, .99), pal('0a2444 0f3a62 1a5c86 3a9cc0 9aeaf6'), .5)[hd]
    b = blank()
    bn = '3a7a9a 7ab8cc b4e0e8 e0f8fa'
    sk = poly([(250, 176), (350, 194), (408, 262), (420, 340), (424, 390), (436, 440), (428, 500), (430, 540), (400, 560), (340, 556), (270, 560), (180, 560), (110, 500), (76, 380), (106, 262), (170, 196)])
    put(b, sk & ~binary_erosion(sk, iterations=15), bn, 9, -.08, .4, 1)
    put(b, poly([(300, 556), (420, 566), (436, 604), (400, 620), (330, 590)]), bn, 16, -.15, .4, 1)
    k = np.hypot((X - 392) / 28, (Y - 420) / 26) < 1; b[k & (b[..., 3] > 0), :3] = hexc('0a2444')
    for i in range(9):
        put(b, poly([(170 - i * 2, 612 + i * 36), (222 - i * 2, 606 + i * 36), (224 - i * 2, 634 + i * 36), (172 - i * 2, 640 + i * 36)]), bn, 9, -.15, .4, 1)
    k = b[..., 3] > 0; a[k] = b[k][:, :3]
    brain = poly([(250, 198), (336, 212), (388, 270), (396, 340), (372, 396), (310, 410), (286, 446), (220, 440), (160, 436), (108, 400), (94, 330), (120, 256), (180, 210)])
    cereb = poly([(112, 420), (160, 440), (226, 452), (214, 506), (160, 526), (116, 494)])
    stem = stroke([(250, 430), (238, 500), (236, 580), (232, 700), (226, 980)], 17) | stroke([(262, 410), (244, 480)], 24)
    g = np.abs(noise(H, W, 9, 15) + .4 * noise(H, W, 5, 16))
    c = blank()
    put(c, stem, '5a3208 b47818 eab43a ffe07a fff8cc', 17, .04 * n3, .3, 2)
    put(c, cereb, '5a1834 a8446a d87a90 f4b0ac', 24, -.25 * (np.sin(Y / 3.2 + 2 * np.sin(X / 20)) > .55), .3, 2)
    put(c, brain, '5a1834 a8446a dc7c8c f6aca6 ffdcd0', 60, .12 * np.tanh(g * 1.5) - .34 * (g < .2), .35, 2, blur=4)
    k = c[..., 3] > 0; a[k] = c[k][:, :3]
    return a, brain | cereb, stem


HEAD, BRAINM, STEMM = head()
BORD = np.hypot(X - 250, Y - 440) / 300 + .07 * n2 + .05 * n1      # how far infection must spread



# ------------------------------------------------------------------ infection follows the brain's own wiring
def wiring():
    r = rng(21)
    ys, xs = np.nonzero(binary_erosion(BRAINM, iterations=7))
    k = r.permutation(len(ys))[:330]; p = np.c_[xs[k], ys[k]].astype(float)
    b = BORD[ys[k], xs[k]]; o = np.argsort(b); p = p[o]
    im = Image.new('L', (W, H)); dr = ImageDraw.Draw(im)
    for i in range(1, len(p)):
        q = p[:i]; j = np.argmin(np.hypot(*(q - p[i]).T)); m = (p[i] + q[j]) / 2 + r.uniform(-5, 5, 2)
        dr.line([tuple(v) for v in spline([p[i], m, q[j]], False, 6)], fill=255, width=2)
    soma = np.zeros((H, W), bool)
    for x, y in p[::3]:
        soma |= np.hypot(X - x, Y - y) < 4.2
    return np.asarray(im) > 0, soma & BRAINM


WIRE, SOMA = wiring()
CORE = edt(STEMM) > 12


def mini(dead=False):
    """virus seen from far away: 26x16"""
    s = blank(16, 26); yy, xx = np.mgrid[0:16, 0:26].astype(float)
    o, sp, c = ('20262e', '8a98a0', '4a5560 76848c a4b0b4') if dead else ('0c2a10', 'ffb040', '2a8a28 4fc43c b8f070')
    m = (xx >= 4) & (xx <= 18) & (np.abs(yy - 8) < 5) | (np.hypot(xx - 18, yy - 8) < 5)
    for x in range(5, 21, 3):
        s[1, x] = s[15, x] = s[2, x] = s[14, x] = [*hexc(sp), 255]
    for y, x in ((4, 24), (8, 25), (12, 24)):
        s[y, x] = s[y, x - 1] = [*hexc(sp), 255]
    s[binary_dilation(m)] = [*hexc(o), 255]
    s[m, :3] = tone(np.clip(.75 - (yy - 4) / 10, 0, .99), pal(c), .2)[m]
    s[m & (xx % 4 == 1)] = [*(hexc(c.split()[0])), 255]
    return s


MINI, MDEAD = mini(), mini(True)


def drop():
    s = blank(9, 9); d = np.hypot(X[:9, :9] - 4, Y[:9, :9] - 4)
    s[d < 4.3] = [*hexc('0e6a70'), 255]; s[d < 3.3] = [*hexc('4ad8c8'), 255]; s[2:4, 2:4] = [*hexc('f0fffa'), 255]
    return s


DROP = drop()


# ------------------------------------------------------------------ things people hold
GLOVE = '10305a 2a62a0 4a90cc 82c0ea c8ecff'


def fist(s, x, y, p, k=1.):
    """fingers wrapped over a horizontal tool whose axis is y"""
    h, w = s.shape[:2]
    put(s, poly([(x - 150 * k, y + 34 * k), (x - 150 * k, y + 116 * k), (x - 40 * k, y + 84 * k), (x + 44 * k, y + 62 * k), (x + 60 * k, y + 20 * k), (x + 10 * k, y + 2 * k), (x - 50 * k, y + 10 * k)], h, w), p, 30 * k)
    for i in range(4):
        fx = x + (44 - 25 * i) * k
        put(s, stroke([(fx - 4 * k, y + 44 * k), (fx + 4 * k, y + 10 * k), (fx - 2 * k, y - 15 * k)], 12.5 * k, h, w), p, 12 * k)
    put(s, stroke([(x - 52 * k, y + 20 * k), (x - 20 * k, y - 24 * k), (x + 22 * k, y - 29 * k)], 12 * k, h, w), p, 12 * k)


def syringe():
    """needle tip at 395,70"""
    h, w = 210, 400; s = blank(h, w); yy, xx = np.mgrid[0:h, 0:w].astype(float)
    def box(x0, x1, r, p): put(s, (xx >= x0) & (xx < x1) & (np.abs(yy - 70) < r), p, r, 0, .3, 1)
    box(300, 396, 2.2, '1c2a3a 8aa4b8 e8f4fa ffffff'); s[:, 396:] = 0
    box(286, 304, 7, '0e6a70 2ab8b0 8af0e0'); box(60, 130, 7, '6a7a8a b4c4d0 eef6fa'); box(52, 62, 22, '6a7a8a b4c4d0 eef6fa')
    box(124, 288, 19, '5a7890 a8c8d8 d8eef6 ffffff'); box(168, 284, 13, '0e6a70 2ab8b0 6ae8d8 c8fff4'); box(158, 168, 15, '10141c 30343e 5a606c'); box(118, 128, 30, '6a7a8a b4c4d0 eef6fa')
    for i, x in enumerate(range(178, 282, 9)):
        s[52:52 + (14 if i % 3 == 0 else 8), x:x + 2] = [*hexc('1c3a50'), 255]
    fist(s, 196, 70, GLOVE, .95)
    return s


SYR = syringe()


def hose():
    """nozzle mouth at 196,70"""
    s = blank(210, 230); h, w = 210, 230
    put(s, stroke([(-20, 40), (50, 58), (120, 68)], 15, h, w), '0e3a1e 1f6a34 3f9a4a 8ad070', 15, 0, .4)
    put(s, poly([(116, 52), (160, 54), (172, 60), (198, 60), (198, 82), (172, 82), (160, 88), (116, 86)], h, w, False), '5a3a10 a87420 e0b040 ffe890', 13, 0, .3)
    fist(s, 78, 62, SKIN, .85)
    return s


HOSE = hose()


# ------------------------------------------------------------------ the clinic: a shot in the upper arm
def clinic():
    a = np.zeros((H, W, 3))
    a[:] = tone(np.clip(.35 + (540 - X) / 1100 + .2 * np.exp(-((X - 120) / 170) ** 2 - ((Y - 260) / 260) ** 2) + .02 * n1, 0, .99), pal('2a6a78 4a949c 7abcb8 b4dcd0 e4f4e6'), 1)
    k = (X > 22) & (X < 212) & (Y > 90) & (Y < 400); a[k] = tone(np.clip((Y - 90) / 320 + .03 * n1, 0, .99), pal('5aa8d0 9ad0e0 ecdca8 f9c577'), .8)[k]
    for m in ((np.abs(X - 117) > 91) & (np.abs(X - 117) < 102) & (Y > 80) & (Y < 410), (np.abs(X - 117) < 4) & (Y > 90) & (Y < 400), (np.abs(Y - 245) > 153) & (np.abs(Y - 245) < 166) & (np.abs(X - 117) < 102)):
        a[m] = hexc('f4f8f0'); a[m & (np.roll(m, -3, 1) == 0)] = hexc('8ab4b0')
    k = Y > 640; a[k] = tone(np.clip(.5 - (Y - 640) / 700 + .02 * n2, 0, .99), pal('2a5a6a 3f7c88 5c9ca0'), .8)[k]; a[634:642] = hexc('d8ece0')
    for x, c in ((60, 'e07a4a'), (104, '4a90cc'), (146, 'e8c050')):                   # bottles on the shelf
        m = (np.abs(X - x) < 15) & (Y > 572) & (Y < 634) | (np.abs(X - x) < 8) & (Y > 556) & (Y < 574); a[m] = hexc(c); a[m & (X < x - 7)] = np.minimum(hexc(c) * 1.3, 255); a[m & (Y > 592) & (Y < 614)] = hexc('f8f8f0')
    s = blank()
    SH = '5a1a10 a83a1c e0662c f8984a ffd08a'
    fold = .09 * np.sin(X / 17 + Y / 30) + .05 * np.sin(Y / 11)
    nk = poly([(470, -40), (462, 60), (420, 96), (600, 110), (600, -40)]); put(s, nk, SKIN, 60, .02 * n2, .55, 2, blur=5)
    to = poly([(330, 110), (430, 78), (480, 104), (620, 110), (620, 1020), (404, 1020), (410, 700), (398, 420)])      # chest behind the arm
    put(s, to, SH, 90, fold - .14 * np.exp(-((X - 424) / 26) ** 2), .5, 2, blur=5)
    arm = poly([(288, 180), (276, 260), (284, 390), (298, 500), (306, 600), (300, 690), (306, 780), (330, 900), (344, 1020), (430, 1020), (436, 880), (434, 760), (420, 660), (424, 540), (428, 400), (430, 240)])
    tri = .08 * np.exp(-((X - 325) / 30) ** 2 - ((Y - 330) / 100) ** 2) - .1 * np.exp(-((X - 350 + (Y - 500) * .15) / 9) ** 2) * ss(430, 500, Y) * (1 - ss(600, 680, Y)) - .12 * np.exp(-((Y - 694 - 6 * np.sin(X / 20)) / 4) ** 2) * (X < 380)
    put(s, arm, SKIN, 62, tri + .02 * n2 + .01 * n3, .55, 2, blur=6)
    sl = poly([(470, 70), (400, 84), (326, 112), (276, 170), (262, 290), (340, 318), (444, 306), (450, 200)])
    put(s, sl, SH, 60, fold, .5, 2, blur=4)
    k = sl & (np.abs(Y - 288 - 14 * np.sin((X - 262) / 62)) < 1.4); s[k, :3] = hexc('ffe0a8')
    k = s[..., 3] > 0; a[k] = s[k][:, :3]
    return a


CLINIC = clinic()
JAB = (288, 400)                                                    # where the needle enters the arm

if __name__ == '__main__':
    d = STREET.copy(); paste(d, LEG, 0, 0)
    dog_ = np.zeros((H, W, 3)) + 90
    for s in (GUM, TEETH, JAW, DOG, EAR): paste(dog_, s, 30, 100)
    for i in range(4): paste(dog_, [VIR, VDEAD, ANTI, MITO][i], 20 + i * 130, 700)
    e = STREET.copy(); paste(e, LEGX, 0, 0)
    sl = SKINT[40:1000, 60:600].copy(); paste(sl, NRV, 0, 0)
    ims = [d, e, dog_, sl, AXON, BODY, HEAD]
    im = Image.new('RGB', (len(ims) * 360, 640))
    for i, q in enumerate(ims): im.paste(Image.fromarray(q.clip(0, 255).astype('uint8')).resize((360, 640), Image.LANCZOS), (i * 360, 0))
    im.save(sys.argv[1])
