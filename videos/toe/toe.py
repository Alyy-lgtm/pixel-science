"""The toe - inside view, bedroom and every sprite, painted once on a 540x960 pixel grid."""
import os, sys
_v = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path += [os.path.join(_v, 'rabies'), os.path.join(_v, 'broken-bone'), os.path.join(_v, 'common')]
from art import (np, Image, ImageDraw, edt, gf, binary_erosion, hexc, pal, rng, noise, ss, lin, tone, W, H, Y, X, n1, n2, n3, spline, poly, stroke, put, paste, blank)
from engine import voro
TAU = 2 * np.pi; xs = np.arange(W)

# ------------------------------------------------------------------ inside the toe: cut lengthwise, nail on top, tip to the right
ROOT, EDGE = 96, 444                                             # where the nail starts and ends
bed = lambda x: 452 - 16 * np.sin(np.pi * np.clip((x - 95) / 345., 0, 1)) + 12 * np.exp(-((x - 88) / 34.) ** 2)
thick = lambda x: 7 + 17 * np.clip((x - 95) / 110., 0, 1)
BX = [(float(x), float(bed(x))) for x in range(170, 425, 18)]
TIP = [(430, 446), (456, 466), (478, 516), (483, 590), (464, 668), (412, 728), (320, 766)]
FLESH = poly([(-60, 398), (50, 395), (112, 401), (148, 414), (160, 430)] + BX + TIP + [(200, 784), (-60, 792)])
FOLD = FLESH & (Y < bed(X) - thick(X) - 1) & (X < 164)
SLOT = FLESH & (Y >= bed(X) - thick(X) - 1) & (Y < bed(X)) & (X > ROOT - 4) & (X < 168)
BONE = poly([(70, 548), (100, 540), (150, 560), (230, 574), (310, 566), (362, 552), (398, 566), (404, 598), (394, 630), (356, 640), (300, 622), (230, 622), (150, 640), (102, 664), (72, 654), (82, 600)])
BONE2 = poly([(-60, 540), (10, 536), (44, 552), (56, 600), (46, 654), (8, 672), (-60, 664)])
ART = spline([(-40, 500), (60, 496), (160, 508), (270, 520), (350, 508), (420, 530), (446, 586), (420, 650)], False, 30)
VEIN = spline([(-40, 706), (80, 712), (220, 700), (330, 690), (404, 664), (436, 610)], False, 30)
NERVE = spline([(-40, 738), (90, 740), (230, 730), (340, 708), (424, 656), (456, 580), (430, 506), (372, 484), (290, 486), (210, 484)], False, 30)
LOOPS = [(x, float(np.interp(x, ART[:, 0], ART[:, 1]))) for x in range(118, 420, 21)]
ENDS = [(x, float(bed(x)) + 24) for x in (196, 232, 268, 304, 340, 376, 408)]


def micro():
    a = np.zeros((H, W, 3)); g = np.hypot((X - 250) / 420, (Y - 330) / 360)
    a[:] = tone(np.clip(.86 - g * .62 + .04 * n1, 0, .99), pal('0c1030 141a44 1e2858 2a3870 3a4c88'), .9)
    k = Y > 826; a[k] = tone(np.clip(.72 - (Y - 826) / 190 + .07 * np.sin(Y / 5 + 2 * n1 + X / 90) + .05 * n2, 0, .99), pal('2c1410 54281c 84482c b87040 dc9c5c'), .6)[k]
    a[826:830] = hexc('f0bc78'); a[(np.abs(X - 128) < 1.6) & k] = hexc('2c1410'); a[(np.abs(X - 402) < 1.6) & k] = hexc('2c1410')
    d = edt(FLESH)
    i, d1, d2, ox, oy = voro(H, W, 33, 29, 22, .32)                      # fat pad
    fat = tone(np.clip(.98 - d1 / 31 - (ox + oy) * .012, 0, .99), pal('b06420 d8942c f0bc48 fcdc74 fff0a4'), .35); fat[(d2 - d1) < 2.2] = hexc('c06848')
    fi = np.sin(Y / 4.2 + 2.2 * np.sin(X / 38 + n1) + .8 * n2)                                  # dermis with its collagen
    der = tone(np.clip(.54 + .13 * fi + .07 * n2, 0, .99), pal('a03858 c45470 dc7888 f09ca0 fcc0b8'), .45)
    i, e1, e2, ox, oy = voro(H, W, 11, 10, 11, .22)                      # living skin cells
    epi = tone(np.clip(1.04 - e1 / 10 - (ox + oy) * .025, 0, .99), pal('8c3068 c0508c e078a8 f4a4c0 ffd0d8'), .3); nu = e1 < 2.4; epi[nu] = hexc('7c2c70')
    a[FLESH] = der[FLESH]
    low = FLESH & (d > 52) & ((Y > 650) | (X > 408) | (X < 64)) & (Y > 500); a[low] = fat[low]
    lf = bed(X) + 74; k = FLESH & (Y > lf + 8 * np.sin(X / 17)) & (d > 46); a[k] = fat[k]
    top = (X > 168) & (X < 430) & (Y < bed(X) + 60)
    m = FLESH & (d < 30 + 2.5 * np.sin(X / 7 + Y / 9)) & ~top; a[m] = epi[m]                     # epidermis all round
    m = FLESH & (d < 11) & ~top; a[m] = tone(np.clip(.55 + .3 * np.sin(d * 2.1 + .8 * n2) + .1 * n3, 0, .99), pal('d89880 ecb898 fcd8b8 fff0d8'), .4)[m]; a[FLESH & (d < 2.2) & ~top] = hexc('5c2030')
    y = Y - bed(X); nb = FLESH & (X > ROOT - 10) & (X < 432) & (y >= 0) & (y < 21 + 3 * np.sin(X / 5.5)); a[nb] = (epi * [1.0, .74, .84])[nb]                               # nail bed
    mx = FLESH & (np.hypot((X - 118) / 52, (Y - bed(X) - 10) / 24) < 1) & (y >= 0); a[mx] = (epi * [1.05, .62, 1.18]).clip(0, 255)[mx]                                     # matrix
    a[SLOT] = hexc('581430')
    for b in (BONE2, BONE):
        v = blank(); put(v, b, '5c3420 a87850 dcb888 f4dcb0 fff4d8', 20, .03 * n2, .5, 3); k = v[..., 3] > 0; a[k] = v[k][:, :3]
        i, d1, d2, ox, oy = voro(H, W, 15, 13, 31, .36); q = edt(b) > 10; k = q & ((d2 - d1) > 3.4); a[k] = tone(np.clip(.9 - d1 / 11, 0, .99), pal('5c1420 8c2430 b84444'), .4)[k]; k = q & ((d2 - d1) <= 3.4); a[k] = hexc('e8c490')
    for b in (stroke([(72, 552), (84, 600), (76, 650)], 5), stroke([(50, 556), (60, 600), (50, 650)], 5)): a[b] = hexc('a4dce8')                                            # cartilage
    tn = stroke([(-40, 522), (20, 518), (64, 530), (98, 546)], 9); a[tn] = tone(np.clip(.6 + .3 * np.sin((Y - np.interp(X, (-40, 64, 98), (522, 530, 546))) * 1.5), 0, .99), pal('b89878 e0c8a8 fff0d8'), .4)[tn]
    vs = lambda p, r, c: [a.__setitem__(stroke(p, r + 2), hexc(c[0])), a.__setitem__(stroke(p, r), hexc(c[1])), a.__setitem__(stroke([(x - 1, y - r * .45) for x, y in p], max(r * .3, .8)), hexc(c[2]))]
    vs(VEIN[::8], 6, ('1c1c48', '3c4c98', '7c94d8'))
    for x, yy in LOOPS:                                                     # capillary loops feed the nail bed
        t = float(bed(x)) + 13; p = [(x - 5, yy), (x - 5, (yy + t) / 2), (x - 4, t + 3), (x, t), (x + 4, t + 3), (x + 5, (yy + t) / 2), (x + 6, yy)]; vs(p, 1.6, ('50081c', 'e03444', 'ff9088'))
    vs(ART[::8], 8, ('50081c', 'c82438', 'ff7868'))
    vs(NERVE[::8], 4, ('6c4c10', 'f0c840', 'fff8b8'))
    for x, yy in ENDS: vs([(x, 486), (x + 3, (486 + yy) / 2), (x, yy)], 1.3, ('6c4c10', 'f8d850', 'fff8b8'))
    for x, yy, q in ((250, 672, .2), (372, 676, -.5), (30, 756, 0), (440, 626, 1.1)):             # pressure sensors
        c, s = np.cos(q), np.sin(q); r = np.hypot(((X - x) * c + (Y - yy) * s) / 17, (-(X - x) * s + (Y - yy) * c) / 10); k = r < 1; a[k] = tone(np.clip(.5 + .45 * np.sin(r * 17), 0, .99), pal('a86848 e8b490 fff0dc'), .3)[k]; a[(r > .88) & k] = hexc('6c3428')
    return a
BASE = micro()


def nail(end=EDGE, slide=0.):
    """the plate as a sprite the size of the world; its pattern slides along as it grows"""
    s = blank(); m = (X >= ROOT) & (X < end + 3 * np.sin(Y) - 9 * ((bed(X) - Y) / thick(X) - .5) ** 2 * (end < EDGE) * 4) & (Y < bed(X)) & (Y > bed(X) - thick(X)); u = (bed(X) - Y) / thick(X); row = np.floor(u * 5); j = (X - slide + row * 17 + 5 * np.sin(row * 9)) % 34
    v = .5 + .34 * u + .06 * np.sin(X / 40) + .05 * n2; c = tone(np.clip(v, 0, .99), pal('b88468 e0b48c f4d4ac fff0cc fffce8'), .4); c[(j < 1.4) | ((u * 5) % 1 < .16)] = hexc('cc9870')
    c[u > .9] = hexc('fffcf0'); lf = X > 424; c[lf] = np.minimum(c[lf] * [1.02, 1.06, 1.1], 255); e = m & ~binary_erosion(m, iterations=2); c[e] = hexc('6c3c30'); s[m, :3] = c[m]; s[m, 3] = 255
    return s
NAIL = nail()


def wood_tex(seed, p='341410 642c18 984c24 c87838 eca858 ffd08c'):
    v = .5 + .14 * np.sin(X / 6 + 3 * n1 + Y / 130) + .07 * np.sin(X / 2.6 + n2) + .04 * n3
    return v, pal(p)


def post_micro():
    """the turned bed post from the side: one ring of its moulding catches the nail"""
    s = blank(); rd = lambda c, r: np.sqrt(np.clip(1 - ((Y - c) / r) ** 2, 0, 1)); prof = 502 - 56 * rd(478, 30) - 24 * rd(528, 19) - 24 * rd(428, 19) + 3 * np.sin(Y / 90)
    m = X > prof; v, p = wood_tex(3); q = X - prof; c = tone(np.clip(v + .34 * np.exp(-((q - 9) / 9) ** 2) - .22 * (q > 60) - .3 * np.exp(-((Y - 508) / 4) ** 2) - .3 * np.exp(-((Y - 448) / 4) ** 2), 0, .99), p, .5); c[m & (q < 3)] = hexc('2c100c'); s[m, :3] = c[m]; s[m, 3] = 255
    return s
POST = post_micro()


# ------------------------------------------------------------------ cells
def cell(r, p, lob=.1, f=3, nuc=None, spk=0, seed=0):
    n = int(r * 2.9) | 1; s = blank(n, n); y, x = np.mgrid[:n, :n] - n // 2; a = np.arctan2(y, x); d = np.hypot(x, y)
    R = r * (1 + lob * np.sin(f * a + seed) + lob * .6 * np.sin((2 * f + 1) * a - seed * 2)); R = R * (1 - spk * .45 * (1 - np.abs(np.cos(a * 3.5 + seed)) ** 3)) if spk else R
    q = d / R; m = q < 1; c = tone(np.clip(.95 - .5 * q ** 2 - (x + y) / (r * 5), 0, .99), pal(p)[1:], .35); c[q > 1 - 1.8 / r] = pal(p)[0]
    for nx, ny, nr in nuc or (): k = np.hypot(x - nx * r, y - ny * r) < nr * r; c[k] = hexc('5c3c9c'); k = np.hypot(x - nx * r + 1, y - ny * r + 1) < nr * r * .5; c[k] = hexc('9c78dc')
    s[m, :3] = c[m]; s[m, 3] = 255; return s
RBC = [cell(r, '5c0818 a81428 d82c38 f45850 ff9080', .03, 2) for r in (6, 7, 8)]
for s in RBC: n = len(s); y, x = np.mgrid[:n, :n] - n // 2; k = np.hypot(x, y) < n * .13; s[k, :3] = hexc('b81c2c')
PLT = [cell(6, '4c2c7c 8c64cc b894f0 e0ccff', .05, 2), cell(9, '4c2c7c a078e0 ccacff f0e4ff', .05, 3, spk=1), cell(9, '4c2c7c a078e0 ccacff f0e4ff', .05, 3, spk=1, seed=1)]
WBC = [cell(14, '506ca0 a8c8ec d8ecfc ffffff', .07, 4, [(-.34, .05, .3), (.05, -.3, .28), (.38, .12, .3)], seed=i) for i in range(3)]
MAC = [cell(25, '0c5470 1c94a8 48c8cc 94f0e0 dcfff4', .13, 4, [(.05, .05, .36)], seed=i * 1.7) for i in range(4)]
GERM = cell(5, '3c5c08 7cb010 b4e42c f0ff90', .03, 2)
SKINC = [cell(r, '8c2c60 e0649c f898bc ffc4d4 ffe8ec', .05, 4, [(0, 0, .34)], seed=i) for i, r in enumerate((9, 10, 9))]
MATC = [cell(r, '6c1c6c c83ca4 f070cc ffa8e0 ffe0f4', .05, 4, [(0, 0, .36)], seed=i) for i, r in enumerate((10, 11, 12))]


def packed():
    """a wrapping sheet of red cells"""
    hh = 240; a = np.zeros((hh, W, 3)) + hexc('6c0c1c'); g = rng(5)
    for i in range(2600):
        x, y = g.uniform(0, W), g.uniform(0, hh); s = RBC[i % 3]
        for dx in (-W, 0, W):
            for dy in (-hh, 0, hh):
                if -12 < x + dx < W + 12 and -12 < y + dy < hh + 12: paste(a, s, x + dx, y + dy, 0, (len(s) / 2, len(s) / 2))
    return a
BLOOD = packed()
_i, _d1, _d2, _ox, _oy = voro(H, W, 27, 19, 77, .36)
CRUST = tone(np.clip(.92 - _d1 / 21 - (_ox + _oy) * .02 + .05 * n3, 0, .99), pal('2c0c08 5c1c10 8c3818 b85c28 dc8844'), .45); CRUST[(_d2 - _d1) < 2.2] = hexc('240808')


# ------------------------------------------------------------------ the bedroom at night
def room():
    a = np.zeros((H, W, 3)); g = np.exp(-(np.hypot((X - 60) / 330, (Y - 250) / 420)) ** 2)
    st = .035 * np.sign(np.sin(X / 13.5)); a[:] = tone(np.clip(.22 + .62 * g + st + .02 * n1, 0, .99), pal('102440 18385c 24547c 38789c 64a4b4 a4d0c0'), .7)
    wx = (X > 24) & (X < 196) & (Y > 90) & (Y < 372); a[(X > 12) & (X < 208) & (Y > 78) & (Y < 386)] = hexc('f0dcb4'); a[(X > 16) & (X < 204) & (Y > 82) & (Y < 382)] = hexc('b88c64')
    sk = tone(np.clip((Y - 80) / 330 + .05 * n1, 0, .99), pal('0c1038 182058 2c3c80 4c60a8'), .9); a[wx] = sk[wx]; r = rng(4)
    for _ in range(36): x, y = r.integers(28, 192), r.integers(94, 330); a[y:y + 2, x:x + 2] = hexc('f0f4ff')
    d = np.hypot(X - 136, Y - 168); a[wx & (d < 30)] = hexc('fff4d0'); a[wx & (np.hypot(X - 146, Y - 160) < 25)] = sk[wx & (np.hypot(X - 146, Y - 160) < 25)]
    a[(np.abs(X - 110) < 4) & (Y > 90) & (Y < 372)] = hexc('f0dcb4'); a[(np.abs(Y - 232) < 4) & (X > 24) & (X < 196)] = hexc('f0dcb4')
    k = (Y > 606) & (Y < 642); a[k] = tone(np.clip(.9 - (Y - 606) / 60, 0, .99), pal('a89478 dcc8a4 fff0d0'), .3)[k]; a[604:607] = hexc('fffae8'); a[640:643] = hexc('3c2418')      # skirting board
    k = Y > 642; dp = (Y - 642) / 318; u = (X - 270) / (.45 + .75 * dp) + 270; pl = np.floor(u / 78); v = .46 + .12 * np.sin(pl * 7.3) + .1 * np.sin(u / 7 + 3 * n1 + pl * 5 + Y / 160) + .2 * np.exp(-((X - 190) / 210) ** 2 - ((Y - 800) / 190) ** 2) + .04 * n3
    a[k] = tone(np.clip(v, 0, .99), pal('4c2014 7c3c1c b0602c d88c40 f4b864 ffdc98'), .5)[k]; a[k & ((u / 78) % 1 < .03)] = hexc('3c180c'); jt = (np.abs(Y - 700 - 74 * (pl % 3) - 30 * (pl % 2)) < 1.2) & k; a[jt] = hexc('3c180c')
    return a
ROOM = room()


def bedpost():
    s = blank(); bl = poly([(330, 150), (420, 136), (560, 130), (560, 420), (486, 436), (404, 424), (338, 436), (326, 300)])
    put(s, bl, '501c3c 8c3058 c84c74 f0809c ffb8c0', 46, .07 * np.sin(X / 15 + Y / 60) + .03 * n2, .5, 3); ch = bl & ((np.floor((X + Y * .12) / 34) % 2 == 0) ^ (np.floor((Y - X * .08) / 34) % 2 == 0)); s[ch, :3] = (s[ch, :3] * [.82, .7, .9])
    hm = stroke([(326, 424), (404, 412), (486, 424), (560, 412)], 8) & bl; s[hm, :3] = hexc('ffe8d8')
    m = poly([(352, 372), (560, 372), (560, 440), (352, 440)], smooth=False) & ~bl; put(s, m, '341410 642c18 984c24 c87838 eca858', 22, .05 * np.sin(X / 9 + n1), .5, 3)
    prof = 30 + 15 * np.exp(-((Y - 700) / 11) ** 2) + 8 * np.exp(-((Y - 728) / 6) ** 2) + 8 * np.exp(-((Y - 672) / 6) ** 2) + 12 * np.exp(-((Y - 520) / 30) ** 2) + 9 * np.exp(-((Y - 466) / 8) ** 2) - 6 * ss(740, 772, Y); p = (np.abs(X - 444) < prof) & (Y > 428) & (Y < 776)
    put(s, p, '341410 642c18 984c24 c87838 eca858 ffd08c', 24, .06 * np.sin(X / 5 + 2 * n1) + .03 * n3 - .16 * (np.abs(Y - 716) < 3) - .16 * (np.abs(Y - 684) < 3), .5, 3)
    return s
BED = bedpost()


SK = '5c2820 a04c34 d07848 f0a468 fcc890 ffe8c0'
def foot(hurt):
    """left foot seen from its inner side: big toe nearest to us, nail on top; toe tip at (400, 736)"""
    s = blank(); tx = .018 * n2
    for i in (3, 2, 1): m = poly([(300 + 4 * i, 690 - 3 * i), (350 + 4 * i, 700 - 4 * i), (374 + 4 * i, 706 - 4 * i), (382 + 4 * i, 730 - 3 * i), (350, 744), (300, 740)]); put(s, m, '4c2018 7c3c2c b06440 d48c5c', 16, tx - .05 * i, .5, 2)
    m = poly([(128, 300), (122, 420), (126, 540), (112, 610), (94, 668), (98, 726), (126, 754), (170, 756), (222, 738), (276, 742), (318, 758), (350, 758), (384, 760), (403, 744), (404, 716), (388, 694), (354, 684), (322, 676), (288, 654), (262, 606), (246, 540), (250, 420), (254, 300)])
    v = .05 * np.exp(-((X - 190) / 26) ** 2 - ((Y - 560) / 30) ** 2) - .07 * np.exp(-((X - 226) / 60) ** 2 - ((Y - 736) / 16) ** 2) - .08 * (np.abs(Y - 704 - (X - 322) * .2 + 4) < 2) * (X > 316) * (X < 336); put(s, m, SK, 42, tx + v, .5, 3, blur=4)
    for c, x, y, rx, ry in (('ffd8a8', 176, 556, 13, 17), ('fcc890', 314, 700, 18, 9)): k = np.hypot((X - x) / rx, (Y - y) / ry) < 1; s[k, :3] = s[k, :3] * .6 + hexc(c) * .4
    for x, y in ((336, 704), (341, 705)): k = stroke([(x, y - 5), (x + 2, y), (x, y + 4)], 1); s[k, :3] = hexc('a04c34')
    nl = poly([(350, 690), (364, 682), (388, 690), (407, 712), (404, 724), (388, 708), (366, 698)])
    if not hurt: put(s, nl, '84503c e8bc9c fce0c4 fff4e4 ffffff', 7, .1, .4, 2)
    if hurt: k = m & nl; s[k, :3] = tone(np.clip(.55 + .2 * n3 + .1 * n2, 0, .99), pal('700c1c b01c2c e03c40 ff8074'), .5)[k]
    pj = poly([(112, -60), (106, 180), (104, 420), (100, 476), (182, 492), (270, 474), (268, 420), (272, 180), (280, -60)]); put(s, pj, '182858 28488c 4470bc 7ca4e0 c0dcfc', 50, .08 * np.sin(Y / 23 + X / 40) + .03 * n2, .5, 3); k = pj & (np.abs((X + 4 * np.sin(Y / 40)) % 34 - 17) < 3.5); s[k, :3] = s[k, :3] * .35 + hexc('fff0d8') * .65; k = pj & (Y > 448 + 10 * np.sin((X - 100) / 54)); s[k, :3] = s[k, :3] * .7 + hexc('fff0d8') * .3
    return s
FOOT, FOOTH = foot(False), foot(True)
def flynail():
    s = blank(30, 64); m = poly([(4, 12), (26, 5), (52, 9), (61, 18), (50, 20), (26, 17), (8, 20)], 30, 64); put(s, m, '8c5c48 e8c4a8 fce4cc fffcf0', 7, 0, .4, 2); return s
FLY = flynail()
def slipper():
    s = blank(120, 200); so = poly([(8, 84), (60, 92), (140, 92), (192, 84), (190, 104), (140, 110), (40, 110), (6, 102)], 120, 200); put(s, so, '3c2418 7c5034 b88458', 12, 0, .4, 2)
    up = poly([(84, 88), (96, 42), (130, 26), (170, 40), (194, 72), (192, 90)], 120, 200); put(s, up, '145048 1c8070 38b498 84e4c0 d4fff0', 26, .05 * n2[:120, :200], .5, 2); k = stroke([(84, 86), (94, 46), (128, 28)], 7, 120, 200); s[k] = [*hexc('fff4e0'), 255]; return s
SLIP = slipper()


if __name__ == '__main__':
    a = BASE.copy(); paste(a, NAIL, 0, 0); a[FOLD] = BASE[FOLD]; paste(a, POST, 0, 0)
    b = ROOM.copy(); paste(b, SLIP, 20, 820); paste(b, BED, 0, 0); paste(b, FOOT, 0, 0); paste(b, NAIL, -900, 0)
    c = b * 0 + 40; paste(c, FOOTH, 0, 0); y = 40
    for L in (RBC, PLT, WBC, MAC, [GERM], SKINC, MATC, [FLY]):
        for i, s in enumerate(L): paste(c, s, 320 + 66 * i, y, 0, (0, 0), 1)
        y += 76
    c[700:940] = BLOOD; c[700:940, 270:] = CRUST[:240, 270:]
    im = Image.fromarray(np.hstack([a, b, c]).clip(0, 255).astype('uint8')); im.save(sys.argv[1])
