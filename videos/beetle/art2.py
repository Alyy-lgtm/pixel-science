"""Bombardier beetle - sprites and backdrops. Painting tools come from the rabies and bone films."""
import os, sys
_v = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path += [os.path.join(_v, 'rabies'), os.path.join(_v, 'broken-bone')]
from art import (np, Image, ImageDraw, edt, gf, binary_erosion, hexc, pal, rng, noise, ss, lin, tone, voro, W, H, Y, X, n1, n2, n3,
                 spline, poly, stroke, value, put, paste, blank)

B4 = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (H // 4, W // 4 + 1))[:H, :W]
TP = '2a1a10 5a3c1e 8a6230 b58a48 d8b468 f4dc98'                 # toad skin
CP = '4a3420 8a6a48 c4a070 e8cc98 fbecc4'                        # toad belly


def leaf(a, x, y, ang, L, c, w=.32):
    """one leaf with a midrib"""
    x0, y0 = int(max(x - L - 2, 0)), int(max(y - L - 2, 0)); z = a[y0:int(max(y + L + 3, 0)), x0:int(max(x + L + 3, 0))]
    if 0 in z.shape: return
    yy, xx = np.mgrid[y0:y0 + z.shape[0], x0:x0 + z.shape[1]]
    u, v = (xx - x) * np.cos(ang) + (yy - y) * np.sin(ang), -(xx - x) * np.sin(ang) + (yy - y) * np.cos(ang)
    k = np.clip(u / L, 0, 1); m = (u > 0) & (u < L) & (np.abs(v) < L * w * np.sin(np.pi * k ** .75))
    z[m] = tone(np.clip(.62 - v / (L * w) * .32 + .08 * np.sin(u / 3 + np.abs(v) / 2), 0, .99), pal(c), .4)[m]
    z[m & (np.abs(v) < 1.1)] = pal(c)[-1]; z[m & ~binary_erosion(m)] = pal(c)[0]


def forest():
    a = np.zeros((H, W, 3))
    a[:] = tone(np.clip(.94 - np.hypot((X - 360) / 560, (Y - 150) / 640) + .05 * n1, 0, .99), pal('0e3a34 1a5a42 2f8050 5ca85a 9cd070 d8ee98 fffbd0'), .9)
    r = rng(6)
    for _ in range(46):                                          # light through the canopy
        x, y, R = r.integers(0, W), r.integers(0, 430), r.integers(7, 30); m = (np.hypot(X - x, Y - y) < R) & (B4 < .5); a[m] = a[m] * .55 + hexc('f8ffc0') * .45
    for layer, (c, k) in enumerate((('2a6a4a 3f8a58 62aa68', 7), ('143e34 1f5840 347a50', 5))):
        for i in range(k):
            x, w = (i * 97 + 40 * layer + r.integers(-20, 20)) % 600 - 20, r.integers(14, 26) + 12 * layer
            d = (X - x - 10 * np.sin(Y / 130 + i)) / (w * (1 + .5 * ss(560, 740, Y))); m = (np.abs(d) < 1) & (Y < 745)
            a[m] = tone(np.clip(.5 + d * .4 + .14 * np.sin(X / 2.4 + 2 * np.sin(Y / 23)) + .05 * n2, 0, .99), pal(c), .5)[m]
    for x0, sl, w in ((300, -.34, 30), (400, -.3, 56), (520, -.36, 26)):
        m = (np.abs(X - x0 - sl * Y) < w * (.6 + Y / 900)) & (B4 < .36 * (1 - Y / 860)); a[m] = a[m] * .55 + hexc('fff8c0') * .45
    for x, y, h, c in ((30, 720, 250, '0c3428 1a5c38 2f8a48 66b858'), (505, 720, 300, '0c3428 1a5c38 2f8a48 66b858'), (255, 712, 170, '1a5040 2a7448 4a9a58 84c468')):     # ferns
        for b in range(7):
            an = -1.57 + (b - 3) * .3; L = h * (1 - .08 * abs(b - 3))
            q = [(x + np.cos(an) * L * s, y + np.sin(an) * L * s + 50 * s * s * abs(b - 3) / 3) for s in np.linspace(0, 1, 15)]
            a[stroke(q, 1.8)] = pal(c)[1]
            for j, (px, py) in enumerate(q[2:]):
                for sd in (-1, 1): leaf(a, px, py, an + sd * 1.05 + .3 * (b - 3) / 3, (1 - j / 15) * L * .2 + 5, c, .2)
    g = Y > 712 + 6 * np.sin(X / 41) + 3 * n2                     # mossy floor
    a[g] = tone(np.clip(.72 - (Y - 712) / 330 + .09 * n2 + .1 * n3 + .05 * n1, 0, .99), pal('1a2c1c 2a4a24 446e2c 6c9636 9cc04a d4e478'), .7)[g]
    for i in range(70):                                          # fallen leaves
        y = 760 + 200 * r.random() ** .8; leaf(a, r.integers(-20, W), y, r.uniform(-.5, .5) + 3.14 * r.integers(2), r.integers(18, 42), ('5a2410 a04a1c d87c2c f4b04c', '4a3412 8a6420 c49434 ecc860', '4a1a14 8a2e20 c04c30 e87c4c')[r.integers(3)], .26)
    for x, y, s in ((322, 742, 1.), (346, 752, .7), (20, 772, 1.2)):                 # mushrooms
        put(a, poly([(x - 7 * s, y + 4), (x - 5 * s, y - 34 * s), (x + 5 * s, y - 34 * s), (x + 8 * s, y + 4)]), '7a6248 c8b090 f4e6cc fffaf0', 7, 0, .3, 1)
        m = poly([(x - 30 * s, y - 32 * s), (x - 22 * s, y - 52 * s), (x, y - 62 * s), (x + 22 * s, y - 52 * s), (x + 30 * s, y - 32 * s), (x, y - 27 * s)]); put(a, m, '5a0c14 a81c20 e03c2c ff7a50 ffb890', 22, 0, .4)
        for dx, dy in ((-12, -44), (4, -52), (14, -40), (-2, -38)): a[(np.hypot(X - x - dx * s, (Y - y - dy * s) * 1.3) < 3.6 * s) & m] = hexc('fff4e0')
    st = poly([(372, 716), (384, 690), (430, 680), (500, 684), (560, 690), (570, 760), (470, 772), (390, 764)])     # the stone
    put(a, st, '23282a 4a5250 767e74 a4aa94 d0d2b4', 44, .06 * n2 + .05 * n3, .6)
    ms = st & (Y < 698 + 5 * np.sin(X / 13) + 4 * n2); a[ms] = tone(np.clip(.62 + .12 * n3 + (696 - Y) / 60, 0, .99), pal('2a4a24 446e2c 74a038 a8cc50 dcec80'), .5)[ms]
    return a


FOREST = forest()


# ------------------------------------------------------------------ the toad, looking right; mouth corner 212,590
HINGE = (212, 592)
TORSO = [(14, 704), (8, 660), (30, 606), (72, 556), (124, 524), (176, 510), (214, 516), (250, 518), (284, 532), (304, 552), (306, 566), (276, 576), (236, 586), (212, 592), (222, 630), (224, 680), (204, 716), (110, 724), (40, 722)]
JAW = [(206, 586), (250, 584), (302, 566), (304, 576), (292, 592), (262, 608), (222, 622), (196, 620)]
GUT = [(262, 580), (226, 594), (196, 600), (168, 612), (140, 632)]
STOM = poly([(152, 612), (166, 640), (150, 676), (108, 694), (62, 682), (48, 652), (66, 630), (104, 622), (130, 604)])


def warts(s, m, seed, n, box, c=('5a3c1e', 'f4dc98')):
    r = rng(seed)
    for _ in range(n):
        x, y, q = r.uniform(box[0], box[1]), r.uniform(box[2], box[3]), r.uniform(2, 5.5); k = np.hypot(X - x, Y - y) < q; s[k & m, :3] = hexc(c[0])
        k = np.hypot(X - x + .8, Y - y + 1) < q * .68; s[k & m, :3] = hexc('b58a48'); k = np.hypot(X - x + 1.5, Y - y + 1.8) < q * .3; s[k & m, :3] = hexc(c[1])


def toad_parts(xr):
    tor, jaw, hind, fore = blank(), blank(), blank(), blank(); mt, mj = poly(TORSO), poly(JAW)
    if xr:
        for s, m in ((tor, mt), (jaw, mj)):
            s[m, :3] = tone(np.clip(.25 + .5 * np.clip(1 - edt(m) / 24, 0, 1) + .03 * n2, 0, .99), pal('06162c 0b2a4c 14507a 2c86ac 7fe0f0'), .5)[m]; s[m, 3] = 255
            k = m & ~binary_erosion(m, iterations=2); s[k, :3] = hexc('9aeaf6')
        bone = lambda s, p, r: put(s, stroke(p, r), '5aa0c0 a8dcea d8f6fc f4ffff', r, .08, .4, 1)
        bone(tor, [(212, 582), (250, 572), (296, 556), (284, 540), (246, 530), (210, 536), (200, 560), (212, 582)], 4)
        for i in range(9): x, y = 196 - 17 * i, 544 + 1.5 * i + .95 * i * i; bone(tor, [(x - 5, y), (x + 5, y - 2)], 6); bone(tor, [(x, y), (x + 3, y - 13)], 2.4)
        bone(tor, [(52, 622), (36, 660), (30, 690)], 4); bone(tor, [(196, 560), (200, 600), (206, 632)], 4.5); bone(jaw, [(212, 596), (256, 592), (298, 576)], 3.6)
        g = stroke(GUT, 8); put(tor, g & mt, '5a1030 a02c54 e06088 ffa8c0', 8, 0, .4, 1)
        put(tor, STOM, '5a1030 8a2448 c0446c ee7c9c ffb8cc', 26, .03 * np.sin(X / 5 + Y / 9), .4); k = np.hypot((X - 106) / 40, (Y - 656) / 23) < 1; tor[k & STOM, :3] = hexc('3a0c24')
        put(hind, poly([(18, 700), (30, 650), (74, 634), (112, 656), (108, 700), (150, 712), (186, 722), (180, 734), (100, 734), (40, 730)]), '06162c 0b2a4c 14507a 2c86ac 7fe0f0', 20); hind[..., 3] *= .999
        bone(hind, [(34, 690), (92, 656), (60, 716), (110, 724), (176, 728)], 4)
        put(fore, poly([(194, 624), (226, 622), (232, 664), (222, 696), (244, 720), (262, 728), (254, 736), (206, 734), (192, 694)]), '06162c 0b2a4c 14507a 2c86ac 7fe0f0', 14); bone(fore, [(208, 634), (212, 690), (222, 724), (250, 730)], 4)
        return tor, jaw, hind, fore
    bell = ss(600, 690, Y + (X - 110) * .12)
    c0 = tone(np.clip(value(mt, 60, blur=4) + .05 * n2 + .03 * n3, 0, .99), pal(TP), .55); c1 = tone(np.clip(value(mt, 60, blur=4) + .18 + .03 * n2, 0, .99), pal(CP), .5)
    k = bell > B4 * .9 + .05; c = np.where(k[..., None], c1, c0); tor[mt, :3] = c[mt]; tor[mt, 3] = 255
    for p, w in (([(206, 560), (176, 580), (140, 612), (92, 634), (40, 660)], 7), ([(296, 560), (262, 568), (226, 574)], 3.4)):    # dark side band, lip line
        k = stroke(p, 9 * w / 7) & mt & (n3 * .9 + edt(~stroke(p, 1)) < w); tor[k, :3] = tor[k, :3] * .45 + hexc('3a1c10') * .55
    warts(tor, mt & (bell < .4), 3, 75, (20, 270, 515, 650))
    put(tor, poly([(150, 534), (176, 524), (206, 532), (208, 548), (180, 556), (152, 550)]) & mt, TP, 11, .1 + .08 * n3, .5, 1)           # venom gland
    k = np.hypot((X - 290) / 3, (Y - 546) / 2.2) < 1; tor[k, :3] = hexc('2a1a10')
    k = np.hypot((X - 188) / 9, (Y - 570) / 9) < 1; tor[k, :3] = hexc('7a5228'); k = np.hypot((X - 187) / 7, (Y - 569) / 7) < 1; tor[k, :3] = hexc('a87c40')   # ear drum
    tor[mt & ~binary_erosion(mt, iterations=2), :3] = hexc('2a1a10')
    put(jaw, mj, CP, 16, .04 * n2, .5); k = stroke([(214, 592), (256, 588), (302, 570)], 4) & mj; jaw[k, :3] = hexc('b58a48')
    th = poly([(18, 702), (26, 654), (68, 630), (108, 650), (114, 688), (84, 716), (34, 724)]); ft = poly([(36, 712), (96, 708), (140, 716), (190, 720), (196, 730), (150, 733), (100, 738), (40, 734)])
    put(hind, ft, TP, 10, .05 * n2, .5); put(hind, th, TP, 34, .05 * n2 + .03 * n3, .5, blur=3); warts(hind, th, 8, 22, (26, 108, 640, 712))
    for i, y in enumerate((722, 728, 734)): put(hind, stroke([(150, 724), (186, y - 2), (206 - 5 * i, y)], 3.4), TP, 4, .1, .3, 1)
    put(fore, poly([(190, 622), (226, 618), (236, 660), (226, 694), (246, 718), (238, 734), (206, 732), (194, 698), (186, 660)]), TP, 18, .04 * n2, .5)
    for i, (x, y) in enumerate(((268, 726), (264, 734), (250, 739), (222, 738))): put(fore, stroke([(226, 720), ((226 + x) / 2, y - 7), (x, y)], 4), TP, 4, .12, .3, 1)
    warts(fore, fore[..., 3] > 0, 11, 9, (192, 232, 630, 700))
    return tor, jaw, hind, fore


TOAD, TOADX = toad_parts(False), toad_parts(True)


def eye(xr=False):
    s = blank(64, 64); yy, xx = np.mgrid[0:64, 0:64].astype(float); m = np.hypot(xx - 32, yy - 32) < 27
    put(s, m, TP if not xr else '06162c 14507a 2c86ac 7fe0f0', 20, 0, .4)
    for r, c in ((20, '1a0e08'), (18, 'd88a1c'), (15, 'f8c040'), (11, 'ffe27a')): s[np.hypot(xx - 35, yy - 31) < r, :3] = hexc(c if not xr else {20: '06162c', 18: '2c86ac', 15: '7fe0f0', 11: 'c8f8ff'}[r])
    s[np.hypot((xx - 36) / 11, (yy - 31) / 6) < 1, :3] = hexc('0a0608'); s[np.hypot(xx - 30, yy - 25) < 3.4, :3] = 255
    return s


EYE, EYEX = eye(), eye(True)

# ------------------------------------------------------------------ the beetle, looking right, 340x200; rear nozzle at 26,112
BH, BW = 200, 340
by, bx = np.mgrid[0:BH, 0:BW].astype(float)
bn = noise(BH, BW, 2, 5)
ELY = poly([(44, 106), (48, 74), (84, 48), (140, 42), (190, 56), (206, 84), (204, 112), (150, 122), (90, 124)], BH, BW)
OR = '4a1c08 9a4410 dc7c1c f8b040 ffe088'


def beetle_body(xr=False):
    s = blank(BH, BW)
    ab = poly([(20, 112), (30, 98), (60, 92), (200, 104), (196, 128), (130, 140), (60, 136), (30, 124)], BH, BW)
    if xr:
        for m in (ab, ELY, poly([(200, 74), (222, 62), (252, 70), (258, 92), (246, 116), (212, 120), (200, 104)], BH, BW), poly([(252, 76), (276, 70), (298, 82), (300, 98), (284, 110), (256, 108)], BH, BW)):
            s[m, :3] = tone(np.clip(.2 + .5 * np.clip(1 - edt(m) / 14, 0, 1), 0, .99), pal('1c0c20 3a1a3a 6a2c4c b05a5a ffb070'), .5)[m]; s[m, 3] = 255; s[m & ~binary_erosion(m, iterations=2), :3] = hexc('ffc880')
        return s
    put(s, ab, OR, 14, .05 * bn, .4)
    for x in range(44, 190, 17): s[(np.abs(bx - x - 3 * np.sin(by / 9)) < 1.4) & ab, :3] = hexc('6a2c0c')
    put(s, poly([(200, 74), (222, 62), (252, 70), (258, 92), (246, 116), (212, 120), (200, 104)], BH, BW), OR, 20, .03 * bn, .4)
    put(s, poly([(252, 76), (276, 70), (298, 82), (300, 98), (284, 110), (256, 108)], BH, BW), OR, 16, .03 * bn, .4)
    k = (np.abs(by - 74 + (bx - 226) * .05) < 5) & (bx > 206) & (bx < 250); s[k, :3] = hexc('3a1408'); k = (np.hypot((bx - 264) / 9, (by - 76) / 4) < 1); s[k, :3] = hexc('3a1408')
    put(s, ELY, '05060e 12162a 242c48 46547c 9cb0d8', 40, .02 * bn, .5, blur=3)
    for i in range(6):                                           # grooves
        k = (np.abs(by - (62 + i * 11) - 9 * ((bx - 124) / 80) ** 2 * (1 - i / 3)) < 1.2) & ELY & (bx > 52) & (bx < 200); s[k, :3] = s[k, :3] * .5
    k = (np.hypot((bx - 128) / 24, (by - 86) / (30 + 4 * np.sin(bx / 5))) < 1) & ELY; s[k, :3] = tone(np.clip(.85 - (by - 56) / 110 + .06 * bn, 0, .99), pal(OR), .4)[k]                 # yellow patch
    k = (np.hypot((bx - 194) / 12, (by - 74) / 13) < 1) & ELY; s[k, :3] = hexc('f8b040')
    k = (np.hypot((bx - 120) / 62, (by - 54) / 3.4) < 1) & ELY; s[k, :3] = hexc('e8f4ff')
    s[np.hypot(bx - 282, by - 84) < 7.5, :3] = hexc('0a0a12'); s[np.hypot(bx - 280, by - 81) < 2.3, :3] = 255
    put(s, stroke([(294, 98), (310, 102), (318, 96)], 3.4, BH, BW), '3a1408 7a3010 c06020', 4, 0, .3, 1)
    put(s, poly([(14, 110), (30, 102), (36, 118), (20, 120)], BH, BW, False), '2a1008 6a2c10 b06020 f0a050', 6, 0, .3, 1)
    return s


BEET, BEETX = beetle_body(), beetle_body(True)


def legs(s, t, walk, far, c=('4a1c08', 'e89c30', 'ffdc80')):
    im = Image.fromarray(s.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    for i, (hx, kx, fx) in enumerate(((220, 250, 276), (176, 164, 148), (132, 84, 44))):
        p = t * 15 + i * 2.1 + 3.14 * far; sw, up = 16 * np.sin(p) * walk, 13 * max(np.cos(p), 0) * walk; dx = 12 * far
        pts = [(hx + dx, 118), (kx + sw * .5 + dx, 102 - 8 * (i == 2) + 6 * far), (fx + sw + dx - 12, 176 - up - 4 * far), (fx + sw + dx + (8 if i == 0 else -8), 184 - up - 4 * far)]
        for w, q in ((11, c[0]), (7, c[1] if not far else 'a86420'), (2, c[2] if not far else 'a86420')): d.line(pts, fill='#' + q + 'ff', width=w, joint='curve')
        d.ellipse([pts[1][0] - 5, pts[1][1] - 5, pts[1][0] + 5, pts[1][1] + 5], fill='#3a1408ff')
    if not far:
        for k in (0, 1):
            w = 7 * np.sin(t * 9 + k * 1.3); p = [(290, 80), (306, 58 + w - 8 * k), (326, 46 + w * 1.6 - 8 * k), (336, 52 + w * 2 - 8 * k)]
            d.line(p, fill='#4a1c08ff', width=6); d.line(p, fill='#f0a838ff', width=3)
    s[:] = np.asarray(im)


def beetle(a, x, y, k, t, walk=0., ang=0., flip=False, xr=False, slime=0., piv=(160, 184)):
    """pivot = ground point under the body"""
    s = blank(BH, BW); legs(s, t, walk, 1); paste(s, BEETX if xr else BEET, 0, 1.5 * np.sin(t * 30) * walk); legs(s, t, walk, 0)
    if slime:
        m = (s[..., 3] > 0) & (np.sin(bx / 9 + by / 15 + t) + .5 * np.sin(by / 5) > 1 - slime * .9); s[m, :3] = s[m, :3] * .4 + hexc('e0f0a0') * .6
    if flip: s = s[:, ::-1]; piv = (BW - piv[0], piv[1])
    if k < .9:                                                   # area-averaged when small, so it never shimmers
        im = Image.fromarray(s.clip(0, 255).astype('uint8')).convert('RGBa').resize((int(BW * k), int(BH * k)), Image.BOX).convert('RGBA'); s = np.asarray(im).astype(float).copy(); s[..., 3] = (s[..., 3] > 110) * 255.; piv = (piv[0] * k, piv[1] * k); k = 1
    paste(a, s, x, y, ang, piv, k)


# ------------------------------------------------------------------ inside the stomach
def stomach():
    th, r = np.arctan2(Y - 130, X - 270), np.hypot((X - 270) / 330, (Y - 130) / 720)
    f = np.sin(13 * th + 2.2 * np.sin(r * 7) + .9 * n1) ; v = .34 + .36 * np.clip(r, 0, 1.15) + .17 * f + .04 * n2 - .1 * np.exp(-(f + .9) ** 2 * 9)
    a = tone(np.clip(v, 0, .99), pal('2a0618 54102c 8a1e44 bc3c62 e0688a f69cb0 ffd0d4'), .6)
    k = (f > .8) & (np.sin(r * 46 + 3 * n1) > .75) & (r > .3); a[k] = hexc('fff0f0')
    d = np.hypot((X - 270) / 74, (Y - 150) / 54); k = d < 1.25; a[k] = hexc('8a1e44'); k = d < 1.1; a[k] = hexc('e0688a'); k = d < .95; a[k] = tone(np.clip(d * .5, 0, .99), pal('12020c 2a0618 54102c'), .5)[k]     # way in
    return a


STOMACH = stomach()


# ------------------------------------------------------------------ the gun: tank, valve, blast chamber
def gland():
    i, d1, d2, ox, oy = voro(H, W, 34, 30, 12, .32)
    a = tone(np.clip(.78 - d1 / 46 - (ox + oy) * .01, 0, .99), pal('3a1408 6a2a10 9c4a18 cc7428 eca044 ffcc78'), .4); a[d2 - d1 < 2.2] = hexc('4a1a0a'); a[np.hypot(ox, oy) < 4] = hexc('5a200c')
    return a


GLAND = gland() * .55
TANK = poly([(270, 30), (390, 60), (446, 170), (430, 300), (350, 392), (300, 440), (240, 440), (190, 392), (110, 300), (94, 170), (150, 60)])
CHAM = poly([(270, 520), (330, 512), (396, 560), (410, 640), (360, 720), (304, 760), (236, 760), (180, 720), (130, 640), (144, 560), (210, 512)])
NOZ = poly([(238, 744), (302, 744), (312, 850), (350, 970), (190, 970), (228, 850)], smooth=False)


def ball(c, r=7):
    n = 2 * r + 1; s = blank(n, n); d = np.hypot(X[:n, :n] - r, Y[:n, :n] - r); p = [hexc(q) for q in c.split()]
    for R, q in ((r + .2, p[0]), (r - 1, p[1]), (r * .55, p[2])): s[d < R] = [*q, 255]
    s[r // 2 - 1:r // 2 + 1, r // 2 - 1:r // 2 + 2] = [*p[3], 255]
    return s


PEROX, HYDRO, ENZ, QUIN = ball('0a3a78 1a86e0 60c8ff e0ffff'), ball('6a3a04 d89010 ffd048 fffbd0'), ball('1a4a1c 2f9a3c 7ce060 e8ffc0', 9), ball('5a0c04 e03c10 ff8c30 fff0a0')


# ------------------------------------------------------------------ mossy log, close up, and the test room
def log():
    a = gf(FOREST[80:560, 120:390], (5, 5, 0)); a = np.repeat(np.repeat(a, 2, 0), 2, 1)[:H, :W]; a = tone(np.clip(a.mean(2) / 255 * .95 + .05, 0, .99), pal('0e3a34 1a5a42 2f8050 5ca85a 9cd070 d8ee98 fffbd0'), .9)
    top = 600 + 12 * np.sin(X / 90) + 5 * np.sin(X / 23); m = Y > top
    a[m] = tone(np.clip(.66 - (Y - 600) / 560 + .14 * np.sin(Y / 9 + 4 * np.sin(X / 140) + n2) + .05 * n3, 0, .99), pal('2a1810 4e2e1a 7a4c28 a8713c cc9a58 ecc888'), .6)[m]
    k = (Y > top - 7 + 5 * n2) & (Y < top + 52 + 20 * np.sin(X / 37) + 9 * n2); a[k] = tone(np.clip(.7 - (Y - top) / 90 + .16 * n3 + .05 * n2, 0, .99), pal('1e3a1c 346026 5c8e30 90bc44 c8e468 f0f8a8'), .6)[k]
    r = rng(8)
    for _ in range(60):
        x = r.integers(0, W); y = 600 + 12 * np.sin(x / 90); h = r.integers(8, 26); a[stroke([(x, y + 6), (x + r.integers(-6, 7), y - h)], 1.3)] = hexc('90bc44'); a[np.hypot(X - x, Y - y + h) < 2.6] = hexc('ecc860')
    return a


LOG = log()


def ant():
    s = blank(70, 120)
    for x, y, rx, ry in ((26, 34, 22, 15), (56, 38, 13, 9), (86, 32, 15, 12)): put(s, np.hypot((X[:70, :120] - x) / rx, (Y[:70, :120] - y) / ry) < 1, '1a0a0c 44161a 7a2a24 b85038 f0906a', 10, 0, .4, 1)
    s[np.hypot(X[:70, :120] - 91, Y[:70, :120] - 28) < 2.6] = [*hexc('ffffff'), 255]
    for p in ([(98, 36), (110, 38), (114, 46)], [(98, 40), (106, 46), (108, 52)], [(92, 22), (102, 10), (114, 12)]): s[stroke(p, 1.8, 70, 120)] = [*hexc('44161a'), 255]
    return s


ANT = ant()


def lab():
    a = np.zeros((H, W, 3)); a[:] = tone(np.clip(.3 + Y / 1500 + .02 * n1, 0, .99), pal('1a2c4a 2a446a 42648c 6a8cb0 98b8d0'), .8)
    return a


LAB = lab()

if __name__ == '__main__':
    ims = []
    for q in range(6):
        a = (FOREST, FOREST, STOMACH, GLAND, LOG, LAB)[q].copy()
        if q < 2:
            P = (TOAD, TOADX)[q]; paste(a, (EYE, EYEX)[q], 236, 508, 0, (32, 32)); [paste(a, P[i], 0, 0) for i in (0, 1, 2, 3)]; beetle(a, 440, 690, .26, 0, 0)
        if q == 2: beetle(a, 300, 700, 1, 0, 1)
        if q == 3:
            put(a, TANK, '3a1408 7a5a30 b89a60 e8d0a0 fff4d8', 60); put(a, CHAM, '3a1408 7a3010 c06020 f0a050', 60); put(a, NOZ, '3a1408 7a3010 c06020 f0a050', 60)
            for i, b in enumerate((PEROX, HYDRO, ENZ, QUIN)): paste(a, b, 200 + 40 * i, 200)
        if q == 4: beetle(a, 300, 612, 1, 0, 1); paste(a, ANT, 30, 540)
        ims.append(Image.fromarray(a.clip(0, 255).astype('uint8')).resize((405, 720), Image.LANCZOS))
    im = Image.new('RGB', (6 * 405, 720)); [im.paste(f, (i * 405, 0)) for i, f in enumerate(ims)]; im.save(sys.argv[1])
