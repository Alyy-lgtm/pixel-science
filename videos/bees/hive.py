"""Honeybees against giant hornet - sprites and backdrops. Everything is seen from above, heads point up in the sprite."""
import os, sys
_v = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path += [os.path.join(_v, 'rabies'), os.path.join(_v, 'broken-bone'), os.path.join(_v, 'common')]
from art import (np, Image, ImageDraw, edt, gf, binary_erosion, hexc, pal, rng, noise, ss, lin, tone, W, H, Y, X, n1, n2, n3, spline, poly, stroke, put, paste, blank)

B4 = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (H // 4, W // 4 + 1))[:H, :W]
TAU = 2 * np.pi


def limb(s, pts, w, c):
    """jointed leg: dark rim, colour, highlight; thinner towards the foot"""
    im = Image.fromarray(s.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); n = len(pts) - 1
    for j, q in enumerate((c[0], c[1], c[2])):
        for i in range(n):
            k = max(int(round(w * (1 - .22 * i) * (1, .6, .2)[j])), 1); d.line([tuple(pts[i]), tuple(pts[i + 1])], fill='#' + q + 'ff', width=k)
            if j < 2: r = k / 2; x, y = pts[i + 1]; d.ellipse([x - r, y - r, x + r, y + r], fill='#' + q + 'ff')
    s[:] = np.asarray(im)


def wing(s, pts, c, a=.62, blurred=False):
    """veined, see-through by dither; blurred = a beating fan"""
    h, w = s.shape[:2]; m = poly(pts, h, w); b = np.tile(B4[:4, :4], (h // 4 + 1, w // 4 + 1))[:h, :w]
    k = m & (b < (.34 if blurred else a)); s[k] = [*hexc(c[0]), 255]
    if not blurred:
        s[m & ~binary_erosion(m, iterations=2)] = [*hexc(c[1]), 255]
        r = np.array(pts, float); o = r[0]
        for q in r[2:-1]: s[stroke([o, (o + q) / 2 + [2, 0], q], 1.1, h, w) & m] = [*hexc(c[1]), 255]


BC = ('1a0c06', '5a3414', 'b07a38')
def bee(ph, fly=False):
    """180x200, body centre 90,105"""
    s = blank(200, 180); q = 9 * (1 if ph else -1)
    for i, (y, kx, ky, fx, fy) in enumerate(((66, 34, 48, 50, 22), (80, 46, 84, 62, 104), (92, 40, 118, 48, 164))):
        for sd in (-1, 1):
            z = q * sd * (-1) ** i; f = .55 if fly else 1
            limb(s, [(90 + sd * 12, y), (90 + sd * kx * f, ky + z * .5), (90 + sd * fx * f, fy + z)], 9 if i < 2 else 11, BC)
    Xs, Ys = X[:200, :180], Y[:200, :180]
    ab = poly([(90, 92), (114, 104), (120, 132), (108, 162), (90, 182), (72, 162), (60, 132), (66, 104)], 200, 180)
    put(s, ab, '120806 2e1a10 5a3418 8a5424 b87a3a', 26, 0, .4)
    for i, y in enumerate((108, 124, 140, 155)):                  # pale hair bands of the Asian honeybee
        k = ab & (np.abs(Ys - y - .006 * (Xs - 90) ** 2) < 3.4 + .6 * (i == 0)); s[k, :3] = tone(np.clip(.75 - (Xs - 84) ** 2 / 1500 + .06 * n3[:200, :180], 0, .99), pal('7a4a1c c88c3c f0c468 ffe8a8'), .5)[k]
    th = np.hypot((Xs - 90) / (28 + 1.6 * n3[:200, :180]), (Ys - 76) / (25 + 1.6 * n3[200:400, :180])) < 1
    put(s, th, '3a1e0a 8a5420 cc8c3c f0bc64 ffe2a0', 24, .11 * n3[:200, :180], .6, 1); k = np.hypot(Xs - 90, Ys - 78) < 9; s[k, :3] = hexc('5a3414'); s[np.hypot(Xs - 88, Ys - 75) < 3, :3] = hexc('b07a38')
    hd = poly([(68, 48), (74, 32), (90, 28), (106, 32), (112, 48), (102, 58), (78, 58)], 200, 180); put(s, hd, '140a06 3a2212 6a4420 a8743c', 16, .04 * n3[:200, :180], .4)
    for sd in (-1, 1):
        e = np.hypot((Xs - 90 - sd * 19) / 8, (Ys - 43) / 12) < 1; s[e] = [*hexc('0a0608'), 255]; s[np.hypot(Xs - 90 - sd * 19 - 2, Ys - 38) < 2.6] = [*hexc('d8e8ff'), 255]
        limb(s, [(90 + sd * 7, 32), (90 + sd * 15, 14), (90 + sd * (30 + q * .4), 4)], 5, BC)
        if fly:
            for o in (0, 1): wing(s, [(90 + sd * 16, 70), (90 + sd * 50, 50 + 22 * o), (90 + sd * 84, 52 + 30 * o + 2 * q), (90 + sd * 74, 84 + 22 * o), (90 + sd * 36, 88)], ('f4f8ff', 'a8b8c8'), blurred=True)
        else: wing(s, [(90 + sd * 15, 72), (90 + sd * 32, 92), (90 + sd * 40, 130), (90 + sd * 30, 158), (90 + sd * 15, 140), (90 + sd * 8, 96)], ('e8f0f4', '8a7a68'), .5)
    return s


HC = ('1a0a04', '7a3408', 'f0a030')
def hornet(ph, jaw=0., mode='walk'):
    """360x440, body centre 180,220. mode: walk, fly, dead"""
    s = blank(440, 360); q = 16 * (1 if ph else -1); Xs, Ys = X[:440, :360], Y[:440, :360]; N3 = n3[:440, :360]; N2 = n2[:440, :360]
    for i, (y, kx, ky, fx, fy) in enumerate(((140, 72, 96, 104, 44), (168, 100, 172, 142, 216), (190, 88, 238, 118, 334))):
        for sd in (-1, 1):
            z = q * sd * (-1) ** i; p = [(180 + sd * 24, y), (180 + sd * kx, ky + z * .5), (180 + sd * fx, fy + z), (180 + sd * (fx + 8), fy + z + (-20 if i == 0 else 22))]
            if mode == 'fly': p = [(180 + sd * 24, y), (180 + sd * kx * .7, ky + 30), (180 + sd * fx * .5, fy + 64 + z * .4)]
            if mode == 'dead': p = [(180 + sd * 24, y), (180 + sd * 64, y - 4 + 14 * i), (180 + sd * 30, y + 26 + 14 * i), (180 + sd * 8, y + 16 + 14 * i)]
            if mode != 'dead': limb(s, p, 17, HC)
    def wings():
        for sd in (-1, 1):
            if mode == 'fly':
                for o in (0, 1): wing(s, [(180 + sd * 30, 138), (180 + sd * 92, 84 + 50 * o), (180 + sd * 172, 84 + 62 * o + q), (180 + sd * 166, 140 + 50 * o), (180 + sd * 80, 184)], ('ffe0a0', 'a86828'), blurred=True)
            else: wing(s, [(180 + sd * 28, 142), (180 + sd * 64, 182), (180 + sd * 92, 262), (180 + sd * 86, 322), (180 + sd * 62, 306), (180 + sd * 34, 220)], ('e0a048', '6a3410'), .5)
    ab = poly([(180, 196), (220, 208), (250, 252), (246, 312), (218, 370), (180, 418), (142, 370), (114, 312), (110, 252), (140, 208)], 440, 360)
    put(s, ab, '4a1c06 a85410 e8941c ffc440 ffe890', 54, .03 * N2, .5)
    for i, y in enumerate((232, 270, 308, 344, 378)):            # dark belts
        k = ab & (np.abs(Ys - y - .0026 * (Xs - 180) ** 2 - 4 * np.sin((Xs - 180) / 11) * (i < 4)) < 11 - i); s[k, :3] = tone(np.clip(.5 - (Xs - 168) ** 2 / 5000 + .05 * N3, 0, .99), pal('120604 3a1608 7a3810'), .5)[k]
    th = poly([(180, 110), (214, 122), (226, 152), (214, 190), (180, 204), (146, 190), (134, 152), (146, 122)], 440, 360); put(s, th, '0c0404 2a1008 5a2a10 9a5420', 40, .05 * N3, .5)
    for pts in ([(150, 128), (180, 118), (210, 128)], [(156, 184), (180, 192), (204, 184)]): s[stroke(pts, 4, 440, 360) & th, :3] = hexc('e8941c')
    wings()
    hd = poly([(118, 88), (124, 56), (150, 36), (180, 32), (210, 36), (236, 56), (242, 88), (220, 110), (180, 116), (140, 110)], 440, 360); put(s, hd, '5a2406 c06810 f8a020 ffc850 ffeaa0', 34, .03 * N2, .5)
    for sd in (-1, 1):
        o = .55 * jaw; c_, s_ = np.cos(sd * o), np.sin(sd * o); px, py = 180 + sd * 26, 42
        md = [(px + (u * sd) * c_ - v * s_, py + (u * sd) * s_ + v * c_) for u, v in ((12, 6), (18, -18), (6, -36), (-20, -40), (-10, -24), (-10, 2))]
        put(s, poly(md, 440, 360), '1a0804 5a2008 b05010 f0902c', 12, 0, .4)
        e = np.hypot((Xs - 180 - sd * 46) / 15, (Ys - 72) / 24) < 1; s[e, :3] = tone(np.clip(.7 - (Ys - 50) / 60 + .1 * N3, 0, .99), pal('0a0404 2a0c08 6a2410 b0502c'), .5)[e]; s[np.hypot((Xs - 180 - sd * 46 - 4) / 4, (Ys - 60) / 7) < 1, :3] = hexc('ffe8d0')
        limb(s, [(180 + sd * 12, 48), (180 + sd * 42, 14), (180 + sd * (86 + q * .3), 6 + q * .3)], 9, HC)
    k = poly([(150, 52), (180, 74), (210, 52), (206, 70), (186, 96), (180, 108), (174, 96), (154, 70)], 440, 360) & hd; s[k, :3] = s[k, :3] * .5 + hexc('5a1c04') * .5      # dark frown
    for dx, dy in ((0, 60), (-5, 67), (5, 67)): s[np.hypot(Xs - 180 - dx, Ys - dy) < 2.4, :3] = hexc('1a0804')
    if mode == 'dead':
        for i, y in enumerate((150, 176, 198)):
            for sd in (-1, 1): limb(s, [(180 + sd * 26, y), (180 + sd * (62 - 6 * i), y + 4 + 10 * i), (180 + sd * 26, y + 30 + 8 * i), (180 + sd * 6, y + 18 + 8 * i)], 15, HC)
    return s


def turns(s, k, n=32):
    """one sprite at one size in n directions"""
    im = Image.fromarray(s.clip(0, 255).astype('uint8')); out = []
    for i in range(n):
        r = im.rotate(-360 * i / n, Image.NEAREST, expand=True); r = r.convert('RGBa').resize((max(int(r.width * k), 1), max(int(r.height * k), 1)), Image.BOX).convert('RGBA'); a = np.asarray(r).astype(float).copy()
        out.append((a[..., :3], a[..., 3] > 105))
    return out


BEES = [bee(0), bee(1), bee(0, True), bee(1, True)]
SIZES = (.24, .34, .46, .62, .9)
LIB = {(p, k): turns(BEES[p], k) for p in range(4) for k in SIZES}


def blit(a, x, y, ang, p=0, k=.46, br=1., tint=None):
    """bee with its middle at x,y heading ang (0 = up, clockwise)"""
    s, m = LIB[p, k][int(round(ang / TAU * 32)) % 32]; h, w = m.shape; x0, y0 = int(x - w / 2), int(y - h / 2)
    u0, v0 = max(-x0, 0), max(-y0, 0); z = a[max(y0, 0):max(y0 + h, 0), max(x0, 0):max(x0 + w, 0)]
    if 0 in z.shape: return
    m = m[v0:v0 + z.shape[0], u0:u0 + z.shape[1]]; c = s[v0:v0 + z.shape[0], u0:u0 + z.shape[1]][m] * br
    z[m] = c if tint is None else c * .6 + tint * .4


HOR = {(md, p, j): hornet(p, j, md) for md in ('walk', 'fly') for p in (0, 1) for j in (0, 1)}; HOR['dead'] = hornet(0, .5, 'dead')


# ------------------------------------------------------------------ old tree with the way in
HOLE = (270, 600)
def leafshape(x, y, r, a0):
    """maple leaf"""
    th = np.linspace(0, TAU, 41)[:-1]; rr = r * (.42 + .58 * np.abs(np.cos(2.5 * (th - a0))) ** 1.6); return [(x + np.cos(q) * u, y + np.sin(q) * u) for q, u in zip(th, rr)]


def tree():
    a = np.zeros((H, W, 3)); a[:] = tone(np.clip(.95 - Y / 1300 + .07 * n1, 0, .99), pal('b85018 e88c28 f8c048 ffe488 fff8d0'), .9)
    r = rng(4); ims = Image.fromarray(a.astype('uint8')); d = ImageDraw.Draw(ims)
    for i in range(230):                                         # autumn leaves behind the trunk
        x = r.choice([r.integers(-20, 90), r.integers(450, 560)]); y = r.integers(-20, H); c = ('8a1c10', 'c03818', 'e8641c', 'f89c2c', 'ffd058')[min(int(i / 46), 4)]; d.polygon(leafshape(x, y, r.integers(16, 38), r.uniform(0, 6)), fill='#' + c)
    a = np.asarray(ims).astype(float)
    wl, wr = 52 + 16 * np.sin(Y / 120) + 7 * n2, 492 + 14 * np.sin(Y / 150 + 2) + 7 * n2; m = (X > wl) & (X < wr); u = (X - wl) / (wr - wl)
    d0 = np.hypot((X - HOLE[0]) / 1., (Y - HOLE[1]) / 1.35); bend = 60 * np.exp(-(d0 / 150) ** 2) * np.tanh((X - HOLE[0]) / 16)                                # grain flows around the knot
    g = np.sin((X - bend + 15 * np.sin(Y / 70 + n1 * 2) + 9 * n2) / 7.5); g2 = np.sin((X - bend + 11 * n1) / 21 + np.sin(Y / 37 + n1))
    v = .5 + .17 * g + .12 * g2 + .07 * n3 + .3 * (u - .5) - .5 * np.abs(u - .55) ** 2 - .22 * np.exp(-(g + 1) ** 2 * 10); a[m] = tone(np.clip(v, 0, .99), pal('1e0e0a 3e2014 663a20 92603a c0905c e8c48c'), .6)[m]
    mo = m & (n1 + .5 * n2 + 1.5 * (Y / H) + .9 * (1 - u) > 1.9) & (g > -.6); a[mo] = tone(np.clip(.5 + .16 * n3 + .2 * g + .2 * u, 0, .99), pal('2a2c14 465020 6a7830 98a048 ccc878'), .6)[mo]
    e = np.hypot((X - HOLE[0]) / 62, (Y - HOLE[1]) / 82) + .05 * n2
    k = (e < 1.5) & (e >= 1); a[k] = tone(np.clip(.9 - (e - 1) * 1.2 + .12 * np.sin(e * 40) + .05 * n3 - (X - 270) / 500, 0, .99), pal('3a1c0c 70401e a86c34 dca45c f8d494'), .5)[k]
    k = e < 1; a[k] = tone(np.clip(.08 + .5 * ss(1, .3, e) * 0 + .42 * np.clip(1 - np.hypot((X - 262) / 52, (Y - 640) / 44), 0, 1) + .12 * (np.sin(X / 8) * np.sin(Y / 8 + X / 15) > .4), 0, .99), pal('0c0406 2a1008 5a2a0c a8641c'), .6)[k]
    for x0, sl, w in ((120, .32, 40), (300, .3, 24), (420, .34, 50)):                                                                                   # sun through the leaves
        q = (np.abs(X - x0 - sl * (480 - Y)) < w) & (B4 < .5) & m & (e > 1); a[q] = np.minimum(a[q] * 1.22 + [22, 14, 2], 255)
    return a


TREE = tree()


# ------------------------------------------------------------------ honeycomb
def hexgrid(s):
    """cell centre offset, distance to the wall, cell id"""
    q, r = (np.sqrt(3) / 3 * X - Y / 3) / s, (2 / 3 * Y) / s; z = -q - r; a, b, c = np.round(q), np.round(r), np.round(z)
    i = (abs(a - q) > abs(b - r)) & (abs(a - q) > abs(c - z)); j = ~i & (abs(b - r) > abs(c - z)); a[i] = (-b - c)[i]; b[j] = (-a - c)[j]
    cx, cy = s * np.sqrt(3) * (a + b / 2), s * 1.5 * b; u, v = X - cx, Y - cy
    w = s * np.sqrt(3) / 2 - np.maximum.reduce([np.abs(u), np.abs(u / 2 + v * np.sqrt(3) / 2), np.abs(u / 2 - v * np.sqrt(3) / 2)]); return u, v, w, a * 131 + b * 17, cx, cy


def comb(s=25, seed=0):
    u, v, w, i, cx, cy = hexgrid(s); rnd = (np.sin(i * 12.9898 + seed) * 43758.5453) % 1; a = np.zeros((H, W, 3)); r = np.hypot(u, v) / s
    hon = (.5 * np.sin(cx / 130 + seed) + .5 * np.sin(cy / 170) + .5 * rnd > .35) | (cy < 170); cap = hon & (rnd > .45); brood = ~hon & (rnd > .35) & (np.hypot(cx - 270, cy - 560) < 330)
    dep = np.clip(.5 - .42 * (1 - r) + .016 * (v - u), 0, .99); a[:] = tone(dep, pal('1c0a04 3e1c08 7a4010 b87020 e0a040'), .5)
    k = hon & ~cap; a[k] = tone(np.clip(.45 + .022 * (v - u) + .1 * n2, 0, .99), pal('7a3000 b85804 e88c10 ffb828 ffe070'), .5)[k]; k &= np.hypot(u - 7, v + 7) < 3.4; a[k] = hexc('fffbe0')
    k = cap; a[k] = tone(np.clip(.78 - r * .28 + .014 * (u - v) + .07 * n3, 0, .99), pal('a86418 d89834 f0bc58 fcdc90 fff4cc'), .5)[k]
    k = brood; a[k] = tone(np.clip(.8 - r * .5 + .016 * (u - v) + .05 * n3, 0, .99), pal('6a3c14 9c6428 c48c48 e4b878'), .5)[k]
    k = w < 3.4; a[k] = tone(np.clip(.55 + .02 * (u - v) + .05 * n2, 0, .99), pal('6a3408 b06c1c e8a83c ffdc80 fff6c8'), .4)[k]; k = (w >= 3.4) & (w < 4.8) & (v < u); a[k] = a[k] * .6
    return a * np.clip(.9 - .34 * np.hypot((X - 300) / 430, (Y - 420) / 620)[..., None], .42, .9) * [1, .93, .86]


COMB = comb()
_f = Y > 868 + 3 * np.sin(X / 23)                                # hive floor: wood with wax crumbs
COMB[_f] = tone(np.clip(.7 - (Y - 868) / 130 + .1 * np.sin(Y / 4 + 3 * np.sin(X / 90)) + .05 * n3, 0, .99), pal('1e0e0a 4a2814 7c4c28 b07c48 dcb078'), .6)[_f]; COMB[(Y > 866) & (Y < 872) & _f] = hexc('e8c48c')
COMB2 = comb(42, 3)                                              # closer, for the bees' own story


# ------------------------------------------------------------------ the hornet's face, from inside the ball
def face():
    s = blank(); hd = poly([(58, 400), (84, 286), (164, 214), (270, 196), (376, 214), (456, 286), (482, 400), (436, 530), (352, 606), (270, 622), (188, 606), (104, 530)])
    dark = .42 * np.exp(-((Y - 372) / 58) ** 2 - ((X - 270) / 62) ** 2) + .3 * np.clip((Y - 470) / 160, 0, 1) + .16 * np.clip((270 - Y) / 70, 0, 1)
    put(s, hd, '3a1404 7a3406 b85c0c e88a18 fcb83c ffe08a', 120, .05 * n2 + .04 * n3 - dark + .06, .6, blur=4)
    r = rng(9)
    for _ in range(420):                                         # bristles
        x, y = r.uniform(70, 470), r.uniform(205, 610); L = r.uniform(5, 15)
        if hd[int(y), int(x)]: k = stroke([(x, y), (x + (x - 270) / 40, y - L)], .9); s[k & hd, :3] = hexc(('ffe8a8', '5a2406')[int(r.random() < .55)])
    cl = poly([(184, 486), (214, 452), (270, 444), (326, 452), (356, 486), (352, 560), (318, 604), (292, 590), (270, 606), (248, 590), (222, 604), (188, 560)]); put(s, cl, '4a1a04 a04c0c dc8418 fcb438 ffe48c', 40, .06 * (n3 > 1.1) + .03 * n2 - .1, .5)
    for sd in (-1, 1):
        e = poly([(270 + sd * q, y) for q, y in ((92, 300), (150, 262), (200, 312), (206, 430), (172, 532), (126, 528), (134, 446), (96, 384))]); put(s, e, '060204 1e0808 4a140c 842c14 d07838', 66, .09 * ((np.sin(X / 2.4) * np.sin(Y / 2.4)) > .3) - .1, .5, blur=3)
        s[poly([(270 + sd * 158 + q, y) for q, y in ((-10, 306), (12, 300), (22, 344), (6, 366))]), :3] = hexc('ffe8d0'); s[np.hypot(X - 270 - sd * 158 + 8, Y - 400) < 6, :3] = hexc('e89868')
        k = poly([(270 + sd * q, y) for q, y in ((10, 418), (40, 352), (96, 286), (150, 244), (196, 264), (150, 276), (106, 320), (74, 380), (34, 436))]); put(s, k & hd, '1e0804 5a2006 964408 cc7414 f0a838', 15, .05 * n2, .5)           # brow ridge
        k = poly([(270 + sd * q, y) for q, y in ((84, 540), (128, 548), (104, 596), (66, 606))]); s[k & hd & (B4 < .7), :3] = hexc('4a1a04')
        limb(s, [(270 + sd * 42, 420), (270 + sd * 96, 322)], 30, ('1e0804', 'b85c0c', 'ffc850'))
        for i in range(9): u = i / 8; x, y = 96 + 150 * u, 322 - 250 * u ** .8; limb(s, [(270 + sd * x, y), (270 + sd * (x + 17), y - 29)], 21 - i, ('0c0404', '4a1c0c', '8a4420'))
        put(s, np.hypot(X - 270 - sd * 42, Y - 420) < 17, '1e0804 7a3406 c86c10 f8b040', 16, 0, .4)
    for dx, dy in ((0, 250), (-17, 274), (17, 274)): k = np.hypot(X - 270 - dx, Y - dy) < 9; s[k, :3] = hexc('1a0604'); s[np.hypot(X - 268 - dx, Y - dy + 3) < 3, :3] = hexc('ffb870')
    jl = blank(); put(jl, poly([(212, 556), (150, 580), (122, 660), (150, 744), (232, 792), (276, 770), (268, 750), (232, 742), (262, 722), (226, 704), (258, 684), (224, 664), (250, 630), (250, 592)]), '100404 3a1006 7a3008 c06814 f8a83c', 46, .05 * n2 - .05, .5); return s, jl, jl[:, ::-1]


FACE, JL, JR = face()

if __name__ == '__main__':
    ims = []
    for q in range(5):
        a = (TREE, COMB, COMB2, COMB, np.zeros((H, W, 3)) + 60)[q].copy()
        if q == 0: [blit(a, 190 + 40 * i, 520 - 20 * i, i, i % 4, .34) for i in range(5)]; paste(a, HOR['fly', 0, 1], 300, 420, 2.8, (180, 220), .42)
        if q == 1: [blit(a, 60 + 60 * i, 200, i, i % 2, .46) for i in range(8)]; paste(a, HOR['walk', 0, 1], 270, 470, 3.1, (180, 220), .55); paste(a, HOR['dead'], 270, 800, 1.5, (180, 220), .55)
        if q == 2: [blit(a, 140 + 130 * i, 400, .5 + i, i, .9) for i in range(4)]
        if q == 3: a[:] = a * .5; paste(a, FACE, 0, 0); paste(a, JL, 0, 0); paste(a, JR, 0, 0)
        if q == 4: paste(a, BEES[0], 0, 0, k=2); paste(a, HOR['walk', 0, 1], 60, 440, k=1.1)
        ims.append(Image.fromarray(a.clip(0, 255).astype('uint8')).resize((480, 853), Image.LANCZOS))
    im = Image.new('RGB', (5 * 480, 853)); [im.paste(f, (i * 480, 0)) for i, f in enumerate(ims)]; im.save(sys.argv[1])
