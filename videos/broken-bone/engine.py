"""Broken Bone - shared pixel helpers and the outdoor scene (270x480 grid)."""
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


N1 = noise(H, W, 11, 101)
N2 = noise(H, W, 4, 102)
N3 = noise(H, W, 2.2, 103)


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


F5 = dict({'.': '0060600000'}, A='7E1111117E', B='7F49494936', C='3E41414122', D='7F4141221C', E='7F49494941', F='7F09090901',
          G='3E4149497A', H='7F0808087F', I='00417F4100', J='2040413F01', K='7F08142241', L='7F40404040',
          M='7F020C027F', N='7F0408107F', O='3E4141413E', P='7F09090906', Q='3E4151215E', R='7F09192946',
          S='4649494931', T='01017F0101', U='3F4040403F', V='1F2040201F', W='3F4038403F', X='6314081463',
          Y='0708700807', Z='6151494543')
F5['-'] = '0808080808'
F5.update(zip('0123456789', ('3E5149453E', '00427F4000', '4261514946', '2141454B31', '1814127F10', '2745454539', '3C4A494930', '0171090503', '3649494936', '064949291E')))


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
    k = kink * (ss(222, 264, y) - .7 * ss(264, WY, y))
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
        kink = 30 * ss(0, .08, hitq) + 13 * np.exp(-hitq * 5) * np.cos(hitq * 30)
    # skateboard shoots away
    bt = t if not later else t - DUR
    bx = 168 + 210 * bt if (not later or t > 35.6) else 999
    c = Cv(a)
    if bx < 420:
        up = max(bt - .1, 0) if not later else 0
        spr = Image.new('RGBA', (90, 90))
        d = ImageDraw.Draw(spr)
        for w in (-22, 20):
            d.ellipse((45 + w - 5, 47, 45 + w + 5, 57), fill=(247, 242, 226), outline=(28, 31, 42))
            d.rectangle((45 + w - 1, 51, 45 + w + 1, 53), fill=(210, 74, 58))
        d.rectangle((11, 42, 79, 47), fill=(28, 31, 42))
        d.rectangle((12, 43, 78, 45), fill=(242, 180, 60))
        d.line((11, 42, 4, 37), fill=(28, 31, 42), width=4)
        d.line((79, 42, 86, 37), fill=(28, 31, 42), width=4)
        sp = np.asarray(spr.rotate(up * 620, Image.NEAREST)).astype(float)
        ox, oy = int(bx) - 45, int(338 - 620 * up + 700 * up * up) - 45
        xs, ys = np.arange(90) + ox, np.arange(90) + oy
        kx, ky = (xs >= 0) & (xs < W), (ys >= 0) & (ys < H)
        sub = sp[ky][:, kx]
        if sub.size:
            reg_ = a[ys[ky][0]:ys[ky][-1] + 1, xs[kx][0]:xs[kx][-1] + 1]
            reg_[sub[..., 3] > 0] = sub[sub[..., 3] > 0][:, :3]
        if up == 0:
            for k in range(4):
                c.rect(bx - 62 - k * 9, 334 + k * 4, 18, 1, 'ffffff')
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
    if not later and .1 <= t < 2.1 and not .8 < t < 1.2:
        ph = t - .1
        if ph < .55 or t > 1.45 or (ph > 1.1 and int(ph * 30) % 4 < 2):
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
    if not later and 1.0 < t < 1.75:                                      # target brackets
        g = 1 - ss(1.0, 1.2, t)
        h = 34 + 50 * g
        x0, x1, y0, y1 = 134 - h, 134 + h, 262 - h, 262 + h
        for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            for c2, d in (('10161c', 1), ('e8fbff', 0)):
                c.line([(x + sx * 12 + d, y + d), (x + d, y + d), (x + d, y + sy * 12 + d)], c2)
    if sh:
        a = np.roll(a, sh, 0)
    if .1 <= t < .12:
        a = 255 - (255 - a) * .3
    return a.clip(0, 255)
