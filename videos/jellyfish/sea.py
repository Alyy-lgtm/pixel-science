"""Jellyfish sting - sprites and backdrops. Shared painting tools, skin slice and body come from the rabies and bone films."""
import os, sys
_v = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path += [os.path.join(_v, 'rabies'), os.path.join(_v, 'broken-bone')]
from art import (np, Image, ImageDraw, edt, gf, binary_erosion, binary_dilation, hexc, pal, rng, noise, ss, lin, tone, voro, W, H, Y, X, n1, n2, n3,
                 spline, poly, stroke, value, put, paste, blank, SKIN, SKINT, SURF, SH, BODY, PATH, fist)

B4 = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (H // 4, W // 4 + 1))[:H, :W]


# ------------------------------------------------------------------ under water
def ocean():
    a = np.zeros((H, W, 3))
    v = Y / 980 + .03 * np.sin(X / 70) + .015 * n1
    a[:] = tone(np.clip(v, 0, .99), pal('d8fff0 9af0e4 5ad8dc 30b4d0 1c8cbc 1468a0 104c84 0c366a'), .9)
    for x0, w, sl, s in ((60, 34, .32, .5), (170, 60, .2, .42), (300, 26, .1, .5), (400, 70, -.05, .36), (520, 40, -.2, .45)):      # sun rays
        m = (np.abs(X - x0 - sl * Y) < w * (.5 + Y / 700)) & (B4 < s * (1 - Y / 820)); a[m] = a[m] * .6 + hexc('e8fff0') * .4
    k = (Y < 46 + 9 * np.sin(X / 34) + 5 * np.sin(X / 13)) & (np.sin(X / 15 + Y / 4 + 2 * np.sin(Y / 9)) > .1); a[k] = hexc('ffffff')
    r = rng(4)
    for base, c, n in ((812, '1a6a98', 11), (862, '125080', 9)):                                # reef layers fading with distance
        m = Y > base + 14 * np.sin(X / 47 + base) + 7 * n2 * .6; a[m] = hexc(c)
        for i in range(n):
            x, h = r.integers(0, W), r.integers(36, 110)
            for b in range(5):
                an = (b - 2) * .3; p = [(x, base + 20), (x + np.sin(an) * h * .5, base - h * .45), (x + np.sin(an) * h * .8 + 6, base - h * np.cos(an))]
                a[stroke(p, 6 if c == '1a6a98' else 8)] = hexc(c)
    sand = Y > 905 + 8 * np.sin(X / 60); a[sand] = tone(np.clip(.4 + (Y - 905) / 160 + .05 * n3 + .1 * np.sin(Y / 3 + X / 40), 0, .99), pal('2a6a88 4f98a0 86c0b0 bcdcc0'), .7)[sand]
    for x, y, c, h in ((40, 930, 'f0567a ff9ab0', 92), (120, 945, 'f0a030 ffd880', 60), (505, 935, 'b04ad0 e8a0f8', 84), (455, 950, 'f0567a ff9ab0', 50)):     # near corals
        d, l = c.split()
        for b in range(7):
            an = (b - 3) * .24; p = [(x, y + 20), (x + np.sin(an) * h * .5, y - h * .5), (x + np.sin(an) * h, y - h * np.cos(an) * .95)]
            a[stroke(p, 7)] = hexc('10304a'); a[stroke(p, 5)] = hexc(d); a[stroke([(u + 1.5, w - 1) for u, w in p], 1.6)] = hexc(l)
    for i in range(16):                                                                        # a school of fish far away
        x, y = 330 + (i * 47) % 190, 640 + (i * 31) % 90; m = (np.hypot((X - x) / 9, (Y - y) / 3.6) < 1) | ((np.abs(X - x + 11) < 4) & (np.abs(Y - y) < (x - 7 - X) * .8))
        a[m] = hexc('0f5a8c'); a[m & (Y < y - 1)] = hexc('7ad0e0')
    return a


OCEAN = ocean()


# ------------------------------------------------------------------ the beach
def beach():
    a = np.zeros((H, W, 3))
    a[:] = tone(np.clip(Y / 440 + .02 * n1, 0, .99), pal('2f8fdc 4cb0ec 7cccf4 b0e6f8 dcf6f4'), .8)
    for cx, cy, s in ((100, 130, 1.5), (480, 210, 1), (250, 70, .8)):
        m = np.zeros((H, W), bool)
        for dx, dy, r in ((-50, 8, 18), (-22, -4, 26), (12, 0, 24), (42, 9, 16)):
            m |= ((X - cx - dx * s) ** 2 + ((Y - cy - dy * s) * 1.5) ** 2 < (r * s) ** 2) & (Y < cy + 14 * s)
        a[m] = tone(np.clip(.95 - (Y - cy + 20) / 55 + .04 * n2, 0, .99), pal('a8d0e8 d8eef6 f4fbfc ffffff'), .6)[m]
    g = (Y > 400) & (Y < 600)
    a[g] = tone(np.clip((Y - 400) / 200 + .05 * np.sin(Y / 2.6 + 3 * np.sin(X / 37)) + .03 * n2, 0, .99), pal('0f5f9c 1880b4 28a4c4 50c8cc 90e4d4'), .7)[g]
    k = g & (rng(2).random((H, W)) < .012); a[k] = 255; a[np.roll(k, 1, 1)] = 255; a[np.roll(k, 2, 1)] = 255
    m = (X < 190 - 30 * np.sin(Y / 9)) & (Y > 362 + .0016 * (X - 40) ** 2 + 6 * n2 * .4) & (Y < 404); a[m] = tone(np.clip(.5 + .2 * n3 + (380 - Y) / 60, 0, .99), pal('1a4a50 2f7058 5a9a54 a0c060'), .6)[m]
    s = Y >= 590 + 9 * np.sin(X / 70)
    d = (Y - 590) / 370
    a[s] = tone(np.clip(.34 + .45 * d + .035 * n2 + .05 * n3 + .05 * np.sin(Y / 5 + 2 * np.sin(X / 45)), 0, .99), pal('b0885c cca474 e2c08c f2d8a4 fdecc0'), .6)[s]
    wet = s & (Y < 626 + 9 * np.sin(X / 70)); a[wet] = a[wet] * .72 + hexc('5a8a98') * .18
    r = rng(9)
    for _ in range(40):
        x, y = r.integers(0, W - 8), r.integers(660, 950); a[y:y + 3, x:x + 5] = hexc(('fff8e8', 'f0a890', 'c08a60')[r.integers(3)]); a[y + 3, x:x + 5] = hexc('a07850')
    for x in range(8):                                                                          # parasol
        an0, an1 = 3.14 + x * .3927, 3.14 + (x + 1) * .3927; th = np.arctan2(Y - 560, X - 64) % 6.283
        m = (np.hypot(X - 64, (Y - 560) * 1.25) < 92) & (th >= an0) & (th < an1) & (Y < 560); a[m] = hexc('f05a4a' if x % 2 else 'fff4e0')
    a[560:700, 62:66] = hexc('8a6a50')
    return a


BEACH = beach()


def bath():
    a = np.zeros((H, W, 3))
    a[:] = tone(np.clip(.45 + (270 - X) / 1500 - Y / 2600 + .02 * n1, 0, .99), pal('4a8a98 74b0b4 a4d2cc d0ece0 f2fbf0'), .8)
    k = (X % 60 < 2) | (Y % 60 < 2); a[k] *= .86; k = (X % 60 == 2) | (Y % 60 == 2); a[k] = np.minimum(a[k] * 1.1, 255)
    b = (Y > 300) & (Y < 345); a[b] = hexc('f0845a'); a[b & ((X // 15 + Y // 15) % 2 == 0)] = hexc('ffd8a0')
    f = Y > 850; a[f] = tone(np.clip(.4 + (Y - 850) / 260 + .03 * n2, 0, .99), pal('7a5a48 9c7658 bc946c d8b484'), .6)[f]; a[846:852] = hexc('e8f4ec')
    return a


BATH = bath()

# ------------------------------------------------------------------ the swimmer's leg, same calf under water and on land
_calf = [(300, -60), (297, 60), (272, 190), (257, 300), (266, 420), (296, 560), (318, 660)]
_back = [(398, 660), (416, 520), (434, 360), (440, 200), (452, 60), (458, -60)]
SWIM = poly(_calf + [(324, 740), (330, 790), (352, 842), (398, 892), (444, 922), (466, 912), (462, 876), (440, 822), (412, 760), (396, 710)] + _back)
STAND = poly(_calf + [(318, 740), (302, 800), (304, 842), (340, 856), (420, 856), (500, 858), (532, 846), (524, 824), (482, 804), (430, 772), (402, 726)] + _back)
NERVE = [(352, -40), (346, 80), (322, 220), (306, 320), (312, 430), (330, 560), (342, 700), (360, 790)]
WHIPS = [[(262, 262), (300, 292), (352, 300), (402, 286), (436, 250)], [(260, 352), (306, 386), (360, 396), (404, 380), (430, 344)], [(272, 446), (316, 478), (362, 486), (400, 468), (418, 438)], [(296, 552), (330, 574), (368, 576), (408, 552)]]


def leg(m, swim, xray=False):
    s = blank()
    toes = [(468 - 4 * i, 908 - 9 * i, 11 - i) for i in range(4)] if swim else [(526 - 13 * i, 840 - 4 * i, 12 - i) for i in range(4)]
    for x, y, r in toes: m = m | (np.hypot(X - x, Y - y) < r)
    if xray:
        v = .25 + .5 * np.clip(1 - edt(m) / 26, 0, 1) + .03 * n2
        s[m, :3] = tone(np.clip(v, 0, .99), pal('06162c 0b2a4c 14507a 2c86ac 7fe0f0'), .5)[m]; s[m, 3] = 255
        for p, r in (([(392, -40), (388, 60), (384, 260), (372, 480), (362, 690)], 15), ([(338, 60), (330, 260), (332, 480), (340, 690)], 7), ([(352, 730), (372, 790), (400, 842)], 12), ([(404, 852), (432, 888)], 6), ([(392, 860), (420, 894)], 5)):
            b = stroke(p, r); b |= np.hypot(X - p[-1][0], Y - p[-1][1]) < r * 1.35; put(s, b & m, '5aa0c0 a8dcea d8f6fc f4ffff', 12, .1, .4, 1)
        for p, r in ((NERVE, 4), ([(300, 330), (276, 372), (268, 400)], 3), ([(306, 300), (284, 300), (268, 280)], 2.4), ([(316, 460), (292, 480), (284, 510)], 2.4)):
            for q, c in ((r + 2, '7a3a08'), (r, 'ffc23c'), (r * .4, 'fff4b0')): b = stroke(p, q) & m; s[b, :3] = hexc(c)
        k = m & ~binary_erosion(m, iterations=2, border_value=1); s[k, :3] = hexc('9aeaf6')
    else:
        mus = .10 * np.exp(-((X - 300) / 26) ** 2 - ((Y - 330) / 130) ** 2) - .12 * np.exp(-((X - 345 - 12 * np.sin(Y / 120)) / 9) ** 2) * ss(150, 300, Y) * (1 - ss(560, 700, Y))
        bone = .16 * np.exp(-np.hypot((X - 352) / 13, (Y - 716) / 15) ** 2)
        hair = -.11 * ((noise(H, W, (4, .7), 21) > 1.8) & (Y > 150) & (Y < 640))
        put(s, m, SKIN, 62, mus + bone + hair + .025 * n2, .55, 2, blur=5)
        for x, y, r in toes:
            k = np.hypot((X - x - r * .3) / 5, (Y - y + r * .35) / 3.6) < 1; s[k & m, :3] = hexc('ffe8dc')
            k = stroke([(x - r - 1, y - r * .8), (x - r - 2, y + r * .6)], 1.2) & m; s[k, :3] = hexc('9a5244')
    sh = poly([(276, -60), (272, 60), (262, 138), (352, 156), (476, 134), (478, -60)])
    fold = .1 * np.sin(X / 13 + Y / 30) + .05 * np.sin(Y / 9)
    put(s, sh, '5a0e2a 9c1e3c d83a4c f46a5c ffa87c', 60, fold, .5, 2, blur=4)
    for x, y in ((300, 30), (352, 92), (404, 40), (448, 100), (300, 118)):                       # flowers on the swim shorts
        for i in range(5): k = sh & (np.hypot(X - x - 8 * np.cos(i * 1.257), Y - y - 8 * np.sin(i * 1.257)) < 6); s[k, :3] = hexc('fff0d8')
        k = sh & (np.hypot(X - x, Y - y) < 4); s[k, :3] = hexc('ffc23c')
    return s, m


LEGW, MW = leg(SWIM, True); LEGWX, _ = leg(SWIM, True, True); LEGB, MB = leg(STAND, False)


def band(p, n=200):
    q = spline(p, False, 40); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.linspace(0, d[-1], n)
    return np.c_[np.interp(u, d, q[:, 0]), np.interp(u, d, q[:, 1])]


BANDS = [band(p) for p in WHIPS]
WELT = np.minimum.reduce([edt(~stroke(p, 1.2)) for p in WHIPS])                                 # distance to the nearest sting line


# ------------------------------------------------------------------ tentacle skin and its loaded cells
def flesh():
    i, d1, d2, ox, oy = voro(H, W, 30, 27, 41, .3)
    c = tone(np.clip(1.0 - d1 / 30 - (ox + oy) * .012, 0, .99), pal('3a1250 642478 9440a0 c468bc eca0d4 ffd4ec'), .4)
    c[d2 - d1 < 2.2] = hexc('4a1660')
    k = np.hypot(ox, oy) < 5; c[k] = hexc('5a1a78'); c[np.hypot(ox + 1, oy + 1) < 2] = hexc('ffc8f0')
    return c


FLESH = flesh()


def capsule(fired=False):
    """a loaded stinging cell, lid and trigger hair pointing down; lid at 22,50"""
    h, w = 72, 44; s = blank(h, w); yy, xx = np.mgrid[0:h, 0:w].astype(float)
    m = np.hypot((xx - 22) / 15, (yy - 27) / 23) < 1
    put(s, m, '2a0a3a 6a2a80 a860b0 e4a8dc fff0fa' if not fired else '2a0a3a 54306a 7c5a90 a890b8', 15, .05, .3, 2)
    if not fired:
        for i in range(7):
            yc = 12 + i * 5; r = 10 - abs(i - 3) * 1.3; k = np.abs(np.hypot((xx - 22) / r, (yy - yc) / 3.4) - 1) < .22; s[k & m, :3] = hexc('18506a' if i % 2 else '1c90a8')
        k = np.abs(xx - 22) < 1.5; s[k & m & (yy > 14) & (yy < 48), :3] = hexc('e8ffff')
        put(s, poly([(13, 48), (31, 48), (27, 54), (17, 54)], h, w, False), '5a3a10 d09030 ffd870', 4, 0, .2, 1)
    s[stroke([(32, 46), (36, 56), (35, 69)], 1.6, h, w)] = [*hexc('ffe070'), 255]
    return s


CAP, CAPF = capsule(), capsule(True)


def droplet(c='0a4a78 1a9ad8 5ae4ff d8ffff'):
    s = blank(13, 13); d = np.hypot(X[:13, :13] - 6, Y[:13, :13] - 6); p = [hexc(x) for x in c.split()]
    for r, q in ((6.2, p[0]), (5, p[1]), (3.4, p[2])): s[d < r] = [*q, 255]
    s[3:5, 3:6] = [*p[3], 255]; return s


VENOM, GREY, HIST, WATER = droplet(), droplet('4a4a5a 7a7a8c a8a8b8 e0e0e8'), droplet('7a2a08 f08a20 ffc858 fff4c8'), droplet('3a78a8 88c8e8 c8ecfa ffffff')


def nerves():
    """pain nerve: one trunk that frays into the upper skin"""
    s = blank(); tr = []
    for p, r in (([(318, 980), (306, 860), (280, 760), (276, 660), (270, 580)], 11), ([(270, 580), (226, 520), (196, 470), (172, 410)], 6), ([(270, 580), (286, 510), (276, 450), (284, 396)], 6), ([(270, 580), (330, 530), (364, 480), (392, 412)], 6),
                 ([(226, 520), (236, 470), (226, 424)], 4), ([(196, 470), (140, 440), (104, 404)], 4), ([(330, 530), (326, 470), (338, 408)], 4), ([(364, 480), (424, 456), (456, 406)], 4)):
        put(s, stroke(p, r), '5a3208 b47818 eab43a ffe07a fff8cc', r, .03 * n3, .3, 2); tr.append(band(p, 60))
    return s, tr


NRV, TRUNK = nerves()


# ------------------------------------------------------------------ hands and tools
def bucket():
    """tipped bucket; mouth centre at 236,96"""
    h, w = 240, 300; s = blank(h, w)
    s[stroke([(104, 52), (150, 14), (216, 42)], 3, h, w)] = [*hexc('d8e4ec'), 255]
    put(s, poly([(84, 84), (92, 70), (222, 34), (266, 148), (126, 176), (112, 168)], h, w), '0e3a7a 1c64b8 3a94e0 7cc8f8 c8ecff', 46, 0, .4)
    for o, c in ((0, '0e3a7a'), (3, '9adcff')): s[stroke([(134 + o, 62), (172 + o, 168)], 2, h, w)] = [*hexc(c), 255]
    yy, xx = np.mgrid[0:h, 0:w].astype(float); u, v = (xx - 244) * .934 - (yy - 91) * .357, (xx - 244) * .357 + (yy - 91) * .934; q = np.hypot(u / 19, v / 64)
    for lim, c in ((1, '0e3a7a'), (.95, 'd8f4ff'), (.8, '0c3a6c')): s[q < lim] = [*hexc(c), 255]
    s[(q < .8) & (v > 6)] = [*hexc('5ad0dc'), 255]; s[(q < .8) & (np.abs(v - 7) < 2)] = [*hexc('f0ffff'), 255]
    fist(s, 128, 40, SKIN, .6)
    return s


def tweezers():
    """tips at 340,70"""
    h, w = 210, 346; s = blank(h, w)
    for d in (-1, 1): put(s, stroke([(90, 70 + 4 * d), (200, 70 + 17 * d), (300, 70 + 9 * d), (338, 70 + 2 * d)], 4.5, h, w), '2a3a4a 7a94a8 c8dce8 ffffff', 5, 0, .3, 1)
    fist(s, 176, 70, SKIN, .8)
    return s


def palm():
    """open hand, fingers to the right, tips near 300,90"""
    h, w = 220, 320; s = blank(h, w)
    put(s, poly([(-30, 90), (-30, 180), (70, 176), (150, 168), (196, 140), (190, 84), (140, 66), (60, 74)], h, w), SKIN, 40)
    for i, L in enumerate((88, 108, 104, 80)):
        put(s, stroke([(170, 82 + i * 20), (210, 76 + i * 21), (186 + L, 78 + i * 22)], 11.5, h, w), SKIN, 11)
    put(s, stroke([(110, 84), (150, 50), (196, 40)], 12, h, w), SKIN, 12)
    return s


BUCKET, TWEEZ, PALM = bucket(), tweezers(), palm()

if __name__ == '__main__':
    ims = [OCEAN.copy(), OCEAN.copy(), BEACH.copy(), BATH.copy(), FLESH.copy(), SKINT[40:1000, 30:570].copy()]
    paste(ims[0], LEGW, 0, 0); paste(ims[1], LEGWX, 0, 0); paste(ims[2], LEGB, 0, 0); paste(ims[3], LEGB, 0, 0); paste(ims[5], NRV, 0, 0)
    for i, q in enumerate((CAP, CAPF, VENOM, HIST)): paste(ims[4], q, 20 + i * 130, 60, 0, (0, 0), 3)
    paste(ims[4], BUCKET, 10, 260); paste(ims[4], TWEEZ, 20, 500); paste(ims[4], PALM, 40, 720)
    im = Image.new('RGB', (len(ims) * 405, 720))
    for i, q in enumerate(ims): im.paste(Image.fromarray(q.clip(0, 255).astype('uint8')).resize((405, 720), Image.LANCZOS), (i * 405, 0))
    im.save(sys.argv[1])
