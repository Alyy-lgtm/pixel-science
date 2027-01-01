"""Broken Bone v2 - camera, labels and timeline. frame(t) -> 1080x1920 RGB."""
import numpy as np
from engine import hexc, ss, lin, text, hud, macro, BAYER
from micro import micro, mac, fline, W as WW, H as WH, FY

SPEED = 1.1                            # story time runs 1.1x: 36.667 s of story in 1000 frames
FRAMES = 1000
# time, centre x, centre y, zoom. Zoom 1 = the whole 540x960 slice
CAM = [(1.9, 270, 500, 2.3), (2.3, 270, 480, 1.0), (2.95, 270, 480, 1.0), (3.5, 285, 470, 1.12), (4.55, 268, 498, 2.25), (4.72, 275, 505, 1.5),
       (5.3, 285, 510, 2.0), (6.9, 305, 505, 2.3), (7.5, 262, 520, 1.3), (8.8, 240, 500, 1.5), (9.5, 372, 430, 2.1), (11.0, 395, 455, 2.35),
       (11.7, 270, 490, 1.12), (13.5, 285, 510, 1.42), (14.0, 270, 490, 1.03), (15.5, 270, 500, 1.09), (16.3, 180, 470, 1.8), (18.4, 170, 540, 2.3),
       (19.1, 270, 500, 1.3), (20.9, 285, 500, 1.85), (21.6, 240, 510, 2.5), (23.3, 300, 490, 2.75), (23.9, 395, 500, 2.5), (25.3, 385, 545, 2.2),
       (26.0, 270, 500, 1.9), (27.6, 270, 500, 1.4), (28.3, 290, 390, 1.9), (30.7, 290, 590, 1.9), (31.3, 270, 490, 1.05), (31.75, 270, 480, 1.0), (32.1, 270, 500, 2.2)]
# same for the 270x480 outdoor scene
MCAM = [(0, 135, 240, 1.0), (.1, 135, 240, 1.0), (.16, 132, 262, 1.3), (.45, 135, 250, 1.06), (1.0, 138, 255, 1.3), (1.5, 138, 259, 1.55), (2.07, 136, 258, 3.6),
        (31.9, 112, 222, 4.0), (32.5, 115, 250, 1.25), (32.95, 112, 255, 1.55), (33.15, 125, 250, 1.1), (33.7, 125, 250, 1.3), (34.9, 124, 262, 2.1),
        (35.5, 130, 245, 1.2), (36.1, 135, 240, 1.0), (40, 135, 240, 1.0)]


def cam(K, t, w, h):
    k = np.array(K)
    i = int(np.clip(np.searchsorted(k[:, 0], t, 'right') - 1, 0, len(k) - 2))
    u = np.clip((t - k[i, 0]) / (k[i + 1, 0] - k[i, 0]), 0, 1)
    u = .45 * u + .55 * u * u * (3 - 2 * u)                # never fully stops
    x, y = k[i, 1] + (k[i + 1, 1:3] - k[i, 1:3])[0] * u, k[i, 2] + (k[i + 1, 2] - k[i, 2]) * u
    z = np.exp(np.log(k[i, 3]) + (np.log(k[i + 1, 3]) - np.log(k[i, 3])) * u)
    if K is CAM:
        x += 3 * np.sin(t * 1.9)
        y += 3 * np.sin(t * 1.6 + 1)
        if 4.6 <= t < 5.2:                                # the snap kicks the camera
            j = np.exp(-(t - 4.6) * 8) * 16
            x += j * np.sin(t * 95)
            y += j * np.cos(t * 83)
    elif .1 <= t < .5:
        j = np.exp(-(t - .1) * 9) * 7
        x += j * np.sin(t * 90)
        y += j * np.cos(t * 77)
    vw, vh = w / z, h / z
    return float(np.clip(x - vw / 2, 0, w - vw)), float(np.clip(y - vh / 2, 0, h - vh)), vw, vh


def grid(x0, y0, vw, vh):
    return x0 + (np.arange(1080) + .5) * vw / 1080, y0 + (np.arange(1920) + .5) * vh / 1920


def shot_micro(t):
    x0, y0, vw, vh = cam(CAM, t, WW, WH)
    xs, ys = grid(x0, y0, vw, vh)
    a, b = int(xs[0]), int(ys[0])
    img = micro(t, a, b, min(int(xs[-1]) + 1, WW), min(int(ys[-1]) + 1, WH))
    return img[ys.astype(int) - b][:, xs.astype(int) - a]


def shot_macro(t):
    xs, ys = grid(*cam(MCAM, t, 270, 480))
    return macro(t)[ys.astype(int)][:, xs.astype(int)]


f1 = lambda x: float(fline(np.array([float(x)]))[0])
# title, what it does, t0, t1, label x, world target
LABELS = [
    ('RADIUS BONE', 'BENDING UNDER LOAD', 3.05, 4.5, 'r', lambda t: (340, 400)),
    ('FRACTURE', 'THE BONE SNAPS APART', 5.3, 6.9, 'r', lambda t: (322, f1(322) + 2)),
    ('TORN VESSELS', 'BLOOD FILLS THE GAP', 7.3, 8.9, 'l', lambda t: (166, 545)),
    ('PLATELETS', 'START THE CLOT', 9.6, 11.1, 'r', lambda t: (390, 470)),
    ('HEMATOMA', 'STOPS THE BLEEDING', 11.8, 13.5, 'l', lambda t: (150, 560)),
    ('BONE SET', 'A CAST HOLDS IT STILL', 14.2, 15.6, 'r', lambda t: (335, 585)),
    ('MACROPHAGES', 'EAT THE DEBRIS', 16.5, 18.3, 'l', lambda t: mac(0, t)),
    ('SOFT CALLUS', 'CARTILAGE BRIDGES THE GAP', 19.2, 20.9, 'r', lambda t: (372, 500)),
    ('OSTEOCLASTS', 'REMOVE DEAD BONE', 21.7, 23.3, 'r', lambda t: (300, f1(300) - 34)),
    ('OSTEOBLASTS', 'BUILD NEW BONE', 23.9, 25.4, 'l', lambda t: (422, 514)),
    ('HARD CALLUS', 'CARTILAGE TURNS TO BONE', 26.0, 27.7, 'r', lambda t: (378, 500)),
    ('REMODELING', 'BACK TO ITS OLD SHAPE', 28.7, 30.7, 'l', lambda t: (270, FY - 190 + 380 * lin(28.3, 31.1, t))),
    ('HEALED BONE', 'BARELY A TRACE LEFT', 33.95, 35.2, 'r', lambda t: (122, 262)),
]


def hud_text(t):
    c = lambda a, b, lo, hi: int(round(lo + (hi - lo) * lin(a, b, t)))
    if 2.3 <= t < 2.95: return 'REWIND', 'rew'
    if 2.95 <= t < 5.1: return 'SLOW', 'slow'
    if 5.1 <= t < 11.4: return 'MINUTE %d' % c(5.1, 11.2, 1, 59), 'ff'
    if 11.4 <= t < 15.8: return 'HOUR %d' % c(11.4, 15.6, 1, 24), 'ff'
    if 15.8 <= t < 21.3: return 'DAY %d' % c(15.8, 21.2, 1, 21), 'ff'
    if 21.3 <= t < 28.1: return 'WEEK %d' % c(21.3, 27.9, 3, 16), 'ff'
    if 28.1 <= t < 31.9: return 'MONTH %d' % c(28.1, 31.3, 4, 12), 'ff'
    if 32.15 <= t < 35.5: return 'MONTHS LATER', 'ff'


def overlay(img, t):
    """HUD and labels on their own fixed 270x480 grid, scaled 4x"""
    o = np.full((480, 270, 3), -1.)
    h = hud_text(t)
    if h:
        hud(o, h[0], h[1], t)
    for s, sub, t0, t1, side, tg in LABELS:
        if not t0 <= t < t1:
            continue
        K, w, hh = (CAM, WW, WH) if t < 31.9 else (MCAM, 270, 480)
        x0, y0, vw, vh = cam(K, t, w, hh)
        tx, ty = tg(t)
        tx, ty = np.clip((tx - x0) * 270 / vw, 6, 263), np.clip((ty - y0) * 480 / vh, 92, 440)
        bw = max(len(s), len(sub)) * 6 + 8
        bx = 8 if side == 'l' else 262 - bw
        p = ss(t0, t0 + .2, t)
        ax, ay = (bx + 14 if side == 'r' else bx + bw - 14), 82
        k = int(max(abs(tx - ax), abs(ty - ay)) * p) + 2
        xs, ys = np.rint(np.linspace(ax, ax + (tx - ax) * p, k)).astype(int), np.rint(np.linspace(ay, ay + (ty - ay) * p, k)).astype(int)
        for d in (-1, 1):
            o[ys, np.clip(xs + d, 0, 269)] = hexc('10161c')
        o[ys, xs] = 255
        if p >= 1:
            r = 3 + int(2 * max(0, 1 - (t - t0 - .2) * 5))
            x, y = int(tx), int(ty)
            o[y - r - 1:y + r + 2, max(x - r - 1, 0):x + r + 2] = hexc('10161c')
            o[y - r:y + r + 1, max(x - r, 0):x + r + 1] = 255
            o[y - r + 1:y + r, max(x - r + 1, 0):x + r] = hexc('ffd45e')
        n = int((t - t0) * 34)
        o[56:83, bx:bx + bw] = hexc('060b10')
        o[56, bx:bx + bw] = o[82, bx:bx + bw] = hexc('2e4450')
        o[56:83, bx:bx + 2] = hexc('ffd45e')
        text(o, bx + 5, 60, s[:n])
        text(o, bx + 5, 71, sub[:max(n - len(s), 0)], 'ffd45e')
    m = o[..., 0] >= 0
    big = np.repeat(np.repeat(m, 4, 0), 4, 1)
    img[big] = np.repeat(np.repeat(o, 4, 0), 4, 1)[big]


_yy, _xx = np.mgrid[0:480, 0:270]
_b = np.tile(BAYER, (120, 68))[:480, :270]
_d = np.hypot((_xx - 135) / 150, (_yy - 262) / 235)
FOCUS = 1 - .13 * np.floor(np.clip((_d - .62) * 5, 0, 3) + _b)          # dithered spotlight: one hero per shot
FOCUS = np.repeat(np.repeat(FOCUS.clip(.5, 1), 4, 0), 4, 1)[..., None]


def wipe(a, b, p):
    h = int(960 * p)
    a = a.copy()
    a[960 - h:960 + h] = b[960 - h:960 + h]
    for y in (960 - h, 960 + h):
        a[max(y - 8, 0):y + 8] = hexc('8ff0f0')
    return a


def frame(t):
    if t < 1.9: a = shot_macro(t)
    elif t < 2.07: a = wipe(shot_macro(t), shot_micro(t) * FOCUS, (t - 1.9) / .17)
    elif t < 31.9: a = shot_micro(t) * FOCUS
    elif t < 32.07: a = wipe(shot_micro(t) * FOCUS, shot_macro(t), (t - 31.9) / .17)
    else: a = shot_macro(t)
    a = np.array(a, float)
    if 2.3 <= t < 2.95:                                   # tape rewind
        g = np.random.default_rng(int(t * 30 + .5))
        for _ in range(10):
            y, h = g.integers(0, 1860), g.integers(8, 48)
            a[y:y + h] = np.roll(a[y:y + h], g.integers(-80, 81), 1)
        a[(np.arange(1920) // 4) % 3 == 0] *= .72
        a[..., 0] = np.roll(a[..., 0], 8, 1)
        y = int((t - 2.3) * 2800) % 1900
        a[y:y + 20] = np.repeat(np.repeat(g.random((5, 270, 1)) > .5, 4, 0), 4, 1)[:a[y:y + 20].shape[0]] * 210
    if 4.6 <= t < 4.63:
        a = 255 - (255 - a) * .3
    if 4.6 <= t < 4.85:                                   # snap rays
        p = (t - 4.6) / .25
        yy, xx = np.mgrid[0:480, 0:270]
        an, r = np.arctan2(yy - 240, xx - 135), np.hypot(xx - 135, yy - 240)
        k = (np.abs(((an * 18 / 6.2832 + .3 * np.sin(np.floor(an * 18 / 6.2832) * 7)) % 1) - .5) < .07) & (r > 60 + 190 * p) & (r < 150 + 260 * p)
        a[np.repeat(np.repeat(k, 4, 0), 4, 1)] = hexc('fff3b0')
    if 27.3 <= t < 27.75:                                 # the bridge closes
        x0, y0, vw, vh = cam(CAM, t, WW, WH)
        yy, xx = np.mgrid[0:480, 0:270]
        r = np.hypot(xx - (270 - x0) * 270 / vw, yy - (500 - y0) * 480 / vh)
        p = (t - 27.3) / .45
        k = np.abs(r - 30 - 220 * p) < 3 * (1 - p) + .6
        a[np.repeat(np.repeat(k, 4, 0), 4, 1)] = hexc('fff6c8')
    overlay(a, t)
    return a.clip(0, 255).astype('uint8')


if __name__ == '__main__':
    import sys
    from multiprocessing import Pool
    from PIL import Image
    ts = [float(x) for x in sys.argv[3:]]
    c = int(sys.argv[2])
    with Pool(4) as p:
        fr = p.map(frame, ts, chunksize=1)
    im = Image.new('RGB', (c * 360, -(-len(ts) // c) * 640))
    for i, f in enumerate(fr):
        im.paste(Image.fromarray(f).resize((360, 640)), (i % c * 360, i // c * 640))
    im.save(sys.argv[1])
