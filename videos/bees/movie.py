"""Honeybees cook a giant hornet - scenes, camera, labels. Times are story seconds; the film plays them 1.2x faster."""
from hive import *
from film import F, bump, dots, lines, circle, frame, sheet

SPEED = F.SPEED
R = rng(31).uniform(0, 1, (700, 6))
G = np.pi * (3 - np.sqrt(5))
head = lambda dx, dy: np.arctan2(dx, -dy)                        # heading of a movement
MID = (180, 200)


def puff(a, x, y, r, k, c='ffffff'):
    y0, y1, x0, x1 = int(max(y - r, 0)), int(max(y + r + 1, 0)), int(max(x - r, 0)), int(max(x + r + 1, 0)); z = a[y0:y1, x0:x1]
    if 0 in z.shape: return
    d = np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y) / r; m = B4[y0:y1, x0:x1] < k * (1.25 - d) * (d < 1); z[m] = z[m] * .25 + hexc(c) * .75


def shade(a, x, y, rx, ry, k=.5):
    y0, y1, x0, x1 = int(max(y - ry, 0)), int(max(y + ry + 1, 0)), int(max(x - rx, 0)), int(max(x + rx + 1, 0)); z = a[y0:y1, x0:x1]
    if 0 in z.shape: return
    z[((X[y0:y1, x0:x1] - x) / rx) ** 2 + ((Y[y0:y1, x0:x1] - y) / ry) ** 2 < 1] *= k


def horn(a, x, y, ang, k, t, mode='walk', jaw=None, sh=10):
    j = int(np.sin(t * 24) > 0) if jaw is None else jaw; s = HOR['dead'] if mode == 'dead' else HOR[mode, int(t * (11 if mode == 'walk' else 22)) % 2, j]
    shade(a, x + sh, y + sh * 1.3, 74 * k + 20, 150 * k * abs(np.cos(ang)) + 80 * k, .55); paste(a, s, x, y, ang, MID, k)


# ------------------------------------------------------------------ outside, at the entrance of the hive
def guards(a, t, u, alarm):
    """bees round the entrance; u = time to the strike"""
    for i in range(26):
        g = R[i]; an = G * i; r = 1.25 + .5 * g[0] + .25 * (i % 3); x, y = HOLE[0] + 78 * r * np.cos(an), HOLE[1] + 96 * r * np.sin(an); w = .15 * np.sin(t * 5 + i * 2)
        if alarm:                                                # back into the hole
            f = ss(.05 + .5 * g[1], .5 + .6 * g[1], u); x, y = x + (HOLE[0] - x) * f, y + (HOLE[1] - y) * f
            if f > .93: continue
            w += head(HOLE[0] - x, HOLE[1] - y); blit(a, x, y, w, int(t * 16 + i) % 2, .34, 1 - .5 * f)
        else:
            x += 9 * np.sin(t * 1.7 + i); shade(a, x + 4, y + 5, 11, 15, .6); blit(a, x, y, an + 1.57 + w if i % 3 else w, int(t * 9 + i) % 2, .34)
    if u < 0 or not alarm:
        for i in range(9):                                       # foragers come and go
            g = R[i + 40]; f = (t * (.5 + .25 * g[0]) + g[1]) % 1; out = i % 2; q = f if out else 1 - f; x, y = HOLE[0] + (g[2] - .5) * 760 * q, HOLE[1] - 640 * q ** 1.3 + 40 * np.sin(q * 9 + i)
            blit(a, x, y, head((g[2] - .5) * (1 if out else -1), -.9 if out else .9), 2 + int(t * 30 + i) % 2, .34 if q < .6 else .46)


def tree_scene(t):
    late = t > 35; u = t - F.DUR if late else t; a = TREE.copy()
    for i in range(7):                                           # drifting leaves
        g = R[i + 300]; f = (t * (.13 + .1 * g[0]) + g[1]) % 1; im = Image.fromarray(a.clip(0, 255).astype('uint8')) if i == 0 else im; ImageDraw.Draw(im).polygon(leafshape(g[2] * 600 - 30 + 50 * np.sin(f * 9 + i), -30 + 1030 * f, 11 + 7 * g[3], t * 2 + i), fill='#' + ('c03818', 'e8641c', 'f89c2c')[i % 3])
    a[:] = np.asarray(im)
    if late or t < 2.1:                                          # the raid
        guards(a, t, u, u > 0)
        vx, vy = 262, 462                                        # the guard it hits
        hit = ss(-1.9, .1, u) ** 1.7; x, y = 560 - 282 * hit + 60 * np.sin(hit * 3.1), -130 + 530 * hit; w = 12 * np.sin(u * 7) * (u < 0); x += w
        if u < .1: blit(a, vx, vy, .25 * np.sin(t * 9), int(t * 12) % 2, .46)
        if u > -1.95:
            if u < .3: horn(a, x, y + 26 * ss(.1, .2, u), 3.35 - .25 * hit, .62, t, 'fly', int(u < .1), 34 * (1 - hit) + 12)
            else:
                f = ss(.4, 1.6, u); px, py = 278 - 8 * f, 426 + 176 * f; horn(a, px, py, 3.1 + .1 * np.sin(t * 15), .62 - .14 * ss(1, 1.7, u), t); m = np.hypot((X - HOLE[0]) / 62, (Y - HOLE[1]) / 82) < 1; a[m] *= 1 - .5 * ss(1.1, 1.8, u)
        if .1 <= u < .7:                                         # guard knocked away
            f = (u - .1) / .6; blit(a, vx - 330 * f, vy + 40 * f - 240 * f * (1 - f) * 2, 14 * f, 0, .46)
        if .1 < u < .34:
            s = u - .1
            for i in range(20):
                an = i * TAU / 20
                for r_ in np.arange(24 + 560 * s, 60 + 24 * (i % 3) + 640 * s, 3): dots(a, 264 + np.cos(an) * r_, 462 + np.sin(an) * r_, 1, 'fff4c0' if i % 2 else 'ffb040')
            for i in range(26): g = R[i]; an = TAU * g[0]; r_ = 420 * s * (.3 + g[1]); dots(a, 264 + np.cos(an) * r_, 462 + np.sin(an) * r_ + 600 * s * s, 1 + i % 2, ('6a3c1c', 'a06a34', 'dca860')[i % 3])
    else:                                                        # the scent mark, then the whole team
        k = ss(24.7, 25.4, t); a *= np.array([1 - .12 * k, 1 - .34 * k, 1 - .42 * k])
        for i in range(7): g = R[i]; an = TAU * i / 7 + .5 * (g[0] - .5) + .1 * np.sin(t * 4 + i); blit(a, HOLE[0] + 42 * np.cos(an), HOLE[1] + 56 * np.sin(an), head(-np.cos(an), -np.sin(an)) + np.pi, int(t * 12 + i) % 2, .34, .8)
        for i in range(34):
            g = R[i + 60]; f = (t * .6 + g[0]) % 1; b = t - f / .6
            if b > 22.9: puff(a, 268 + (g[1] - .5) * 90 + 260 * (g[2] - .5) * f, 470 - 330 * f, 12 + 46 * f, .8 * (1 - f), ('ff5aa0', 'ffa0d0', 'c83c90')[i % 3])
        rub = 15 * np.sin(t * 17); horn(a, 270 + .3 * rub, 372, .07 * np.sin(t * 17), .62, t, 'walk', 0)
        if t > 24.7:
            for i in range(8):
                g = R[i + 90]; f = ss(24.65 + .07 * i, 25.55 + .08 * i, t); an = -3.05 + 2.96 * (i + .5) / 8; L = 800 - 500 * f + 150 * (i % 2); x, y = 270 + np.cos(an) * L + 10 * np.sin(t * 8 + i), 520 + np.sin(an) * L + 8 * np.cos(t * 9 + i)
                if f > 0: horn(a, x, y, head(270 - x, 600 - y), .46 + .2 * (i % 2) * f, t + i * .13, 'fly', None, 30)
    return a


# ------------------------------------------------------------------ the comb
C0 = (270, 470); NB = 190
ARR = 5.2 + 2.0 * (np.arange(NB) / NB) ** .6; ARR[1:] += .12 * R[1:NB, 0]                                   # when each bee lands on the hornet
DISC = np.array([[165 * np.sqrt((i + .5) / NB) * np.cos(G * i), 165 * np.sqrt((i + .5) / NB) * np.sin(G * i)] for i in range(NB)])[rng(5).permutation(NB)]
RING = np.array([[(205 + 300 * R[i, 1]) * np.cos(G * i * 3 + R[i, 2]), (225 + 330 * R[i, 1]) * np.sin(G * i * 3 + R[i, 2])] for i in range(NB)])
ORDER = np.argsort(-np.hypot(*DISC.T))


def ball(a, t, land=None, gone=None, k=.46, c=C0):
    """every bee has its place on the ball; land and gone say when it jumps on and lets go"""
    shade(a, c[0] + 16, c[1] + 24, 186, 190, .5) if (land is None or t > 6.3) and (gone is None or t < 19.6) else None
    for late in (0, 1):                                          # bees in the air are drawn last
        for i in ORDER:
            px, py = DISC[i]; qx, qy = RING[i]; r = np.hypot(px, py) / 172; z = np.sqrt(max(1 - r * r, 0)); an = G * i * 5 + .25 * np.sin(t * 3 + i); f = 1.
            if land is not None: f = ss(land[i] - .42, land[i], t)
            if gone is not None: f = 1 - ss(gone[i], gone[i] + .7, t); qx, qy = qx * 1.15, qy * 1.25
            air = 0 < f < 1
            if air != bool(late): continue
            sw = 2.2 * np.sin(t * 70 + i * 1.7); x, y = c[0] + qx + (px - qx) * f, c[1] + qy + (py - qy) * f - 90 * f * (1 - f)
            if f == 0: an = head(-qx, -qy) + .3 * np.sin(t * 6 + i); x += 5 * np.sin(t * 4 + i); y += 5 * np.cos(t * 3.1 + i); shade(a, x + 4, y + 6, 15, 20, .6)
            elif f == 1: x += sw; y += 2.2 * np.cos(t * 64 + i); an += .06 * sw
            else: an = head(px - qx, py - qy) + (np.pi if gone is not None else 0)
            br = 1. if f < 1 else .5 + .62 * z + .16 * (px - py) / 172
            blit(a, x, y, an, 2 + int(t * 30 + i) % 2 if air else int(t * 14 + i) % 2, .62 if air and .25 < f < .8 else k, br)


CAMH = [hexc(c) for c in '0a0830 2a1070 6a1890 b02080 e84848 ff8a20 ffc828 fff8a0 ffffff'.split()]
temp = lambda t: 35 + 11 * ss(11.1, 13.1, t) if t < 15.9 else 46.


def heatcam(a, T, c=C0):
    """temperature picture: cool comb, hot ball"""
    d = np.hypot(X - c[0], Y - c[1]); L = a.mean(2) / 255; q = (T - 30) / 17; h = .13 + .12 * L + (q * (1.02 - .42 * np.clip(d / 178, 0, 1) ** 2) + .16 * (L - .4)) * (d < 178) + .34 * q * np.exp(-np.maximum(d - 178, 0) / 60) * (d >= 178)
    return np.array(CAMH)[np.clip(h * 8 + B4 * .9 - .45, 0, 8).astype(int)]


def comb_scene(t):
    a = COMB.copy()
    if t < 7.95:
        f = ss(2.0, 4.3, t); hx, hy = 270 + 16 * np.sin(t * 3) * (1 - f), -60 + (C0[1] + 60) * f; pin = ss(5.3, 6.6, t)
        if t < 4.9:
            for i in range(NB):                                  # they back off and close the ring behind it
                qx, qy = RING[i]; x, y = C0[0] + qx, C0[1] + qy; dx, dy = x - hx, (y - hy) * .8; d = np.hypot(dx, dy) + 1; p = max(165 - d, 0); x += dx / d * p; y += dy / d * p; sh = 5 * np.sin(t * 4 + i)
                shade(a, x + sh + 4, y + 6, 15, 20, .6); blit(a, x + sh, y + 5 * np.cos(t * 3.1 + i), head(hx - x, hy - y) + .3 * np.sin(t * 6 + i), int(t * 12 + i) % 2, .46)
            horn(a, hx, hy, np.pi + .16 * np.sin(t * 9) * (1 - f) + 1.0 * np.sin((t - 4.2) * 3) * (t > 4.2), .62, t)
        else:
            w = ss(4.9, 5.2, t) * (1 - pin) * .5 * np.sin(t * 13); horn(a, C0[0] + 10 * np.sin(t * 31) * (t > 5.2), C0[1] + 8 * np.sin(t * 27) * (t > 5.2), np.pi + 1.0 * np.sin(.7 * 3) + w, .62, t); ball(a, t, ARR)
            if 5.2 < t < 5.45:
                for i in range(16): an = i * TAU / 16; s = t - 5.2; lines(a, [([(C0[0] + np.cos(an) * (70 + 500 * s), C0[1] + np.sin(an) * (70 + 500 * s)), (C0[0] + np.cos(an) * (120 + 700 * s), C0[1] + np.sin(an) * (120 + 700 * s))], 'fff4c0', 3)])
        return a
    if t < 14: ball(a, t); return heatcam(a, temp(t))
    if t < 19.2:                                                 # thermometer race
        ball(a, t); T = 40 + 6 * ss(16.0, 18.2, t); k = .5 + .3 * np.sin(t * 9); d = np.hypot(X - C0[0], Y - C0[1]); m = (d < 185) & (B4 < (T - 38) / 18 * (1.2 - d / 185)); a[m] = a[m] * .5 + hexc('ff5a18') * .5
        for i in range(16): g = R[i]; f = (t * .7 + g[0]) % 1; puff(a, C0[0] + (g[1] - .5) * 330, C0[1] - 60 - 330 * f, 12 + 34 * f, .4 * (1 - f), 'ffe0b0')
        gauge(a, T, t); return a
    if t < 21.6:                                                 # it lets go
        gone = 19.3 + .9 * R[:NB, 3]; f = max(t - 19.95, 0); y = C0[1] + 900 * f * f; fl = 838; b = 20.59
        if t > b: y = fl - 46 * abs(np.sin((t - b) * 9)) * np.exp(-(t - b) * 6)
        ang = np.pi + 1.0 * np.sin(2.1) + (1.75 - np.pi - np.sin(2.1)) * ss(19.95, b, t)
        if t < 19.95: horn(a, C0[0], C0[1], ang, .62, t, 'dead'); ball(a, t, None, gone)
        else: ball(a, t, None, gone); horn(a, C0[0] + 10 * f, y, ang, .62, t, 'dead')
        if t > b:
            for i in range(34): g = R[i + 20]; s = t - b; x, yy = 290 + (g[0] - .5) * 620 * s, fl + 30 - 420 * g[1] * s + 900 * s * s; dots(a, x, min(yy, fl + 36), 1 + i % 2, ('dcb078', 'b07c48', 'ffe8a8')[i % 3])
        for i in range(8): g = R[i]; f = (t * .7 + g[0]) % 1; puff(a, C0[0] + 10 + (g[1] - .5) * 150, min(y, fl) - 130 * f, 9 + 22 * f, .5 * (1 - f), 'fff0d8')
        return a
    ball(a, t); return a                                         # holding on


def gauge(a, T, t):
    """thermometer on the comb, 36 to 52 C"""
    x, y0, y1 = 484, 250, 700; yy = lambda c: y1 - (c - 36) / 16 * (y1 - y0)
    m = (np.abs(X - x) < 21) & (Y > y0 - 20) & (Y < y1 + 10) | (np.hypot(X - x, Y - y1 - 24) < 38); a[m] = hexc('1a0c06'); m = (np.abs(X - x) < 16) & (Y > y0 - 15) & (Y < y1 + 10) | (np.hypot(X - x, Y - y1 - 24) < 33); a[m] = hexc('f4ecd8')
    m = (np.abs(X - x) < 9) & (Y > yy(T)) & (Y < y1 + 10) | (np.hypot(X - x, Y - y1 - 24) < 26); a[m] = hexc('e82818'); m &= (X < x - 2) & (X > x - 7); a[m] = hexc('ff9a70')
    for c in range(36, 53, 2): a[int(yy(c)) - 1:int(yy(c)) + 1, x + 6:x + 16] = hexc('1a0c06')
    for c, col in ((45, 'ff7020'), (50.5, '50d060')):
        h = int(yy(c)); z = a[h - 44:h + 44, x - 146:x - 50]; z[:] = z * .2 + hexc('1a0c06') * .8; z[:3] = z[-3:] = hexc(col); z[:, :3] = z[:, -3:] = hexc(col); q = int(2 * (c == 45 and T >= 44) * (1 + np.sin(t * 30))); a[h - 3 - q:h + 3 + q, x - 74:x + 18] = hexc('1a0c06'); a[h - 1 - q:h + 1 + q, x - 74:x + 18] = hexc(col)
        if c == 45: paste(a, HOR['walk', 0, 0], x - 98, h, 1.2, MID, .24)
        else: blit(a, x - 98, h, 1.2, 0, .46)


# ------------------------------------------------------------------ face to face inside the ball
def face_scene(t):
    a = COMB * .35; s1, s2 = 4 * np.sin(t * 41), 3 * np.sin(t * 37)
    for i in range(44): g = R[i + 200]; blit(a, g[0] * 600 - 30 + 2 * np.sin(t * 66 + i), g[1] * 980 - 10 + 2 * np.cos(t * 61 + i), TAU * g[2], int(t * 14 + i) % 2, .9, .42 + .2 * g[3])
    o = .10 + .16 * (np.sin(t * 11) > 0) * (1 - .6 * ss(14.6, 15.8, t)); L = blank(); paste(L, JL, 200, 575, o, (200, 575)); paste(L, JR, 340, 575, -o, (340, 575)); paste(a, L, s1, s2); paste(a, FACE, s1, s2)
    f = ss(13.4, 15.9, t); m = B4 < .42 * f; a[m] = a[m] * .55 + hexc('ff4a10') * .45
    for i in range(20):                                          # bees press in over the rim
        g = R[i + 250]; an = TAU * i / 20; r = 1.12 - .1 * f + .03 * np.sin(t * 5 + i); x, y = 270 + 262 * r * np.cos(an) + 3 * np.sin(t * 68 + i), 440 + 345 * r * np.sin(an) + 3 * np.cos(t * 63 + i); shade(a, x + 8, y + 12, 46, 52, .6); blit(a, x, y, head(270 - x, 440 - y) + .5 * (g[0] - .5), int(t * 14 + i) % 2, .9)
    for i in range(30): g = R[i + 20]; q = (t * .55 + g[0]) % 1; puff(a, 270 + (g[1] - .5) * (520 - 120 * q), 860 - 760 * q, 22 + 60 * q, .62 * np.sin(np.pi * q) * (.4 + .6 * f), ('e8f0e8', 'c8dcd8', 'fff4e0')[i % 3])
    return a


# ------------------------------------------------------------------ inside one bee: the flight muscles
TH = poly([(270, 190), (400, 220), (486, 330), (500, 480), (470, 630), (380, 730), (270, 756), (160, 730), (70, 630), (40, 480), (54, 330), (140, 220)])
_i = binary_erosion(TH, iterations=26)
_m = COMB2 * .5; _h = edt(~TH); _ang = np.arctan2(Y - 470, X - 270); _fur = (_h > 0) & (_h < 34 + 13 * np.sin(_ang * 131) + 12 * np.sin(_ang * 211 + 2) + 6 * n2)
_m[_fur] = tone(np.clip(.75 - _h / 90 + .16 * np.sin(_ang * 150) + .05 * n3, 0, .99), pal('5a3010 a06424 d89c48 f8cc7c ffeab0'), .5)[_fur]
put(_m, TH, '1a0a04 4a2410 8a4c1c c07c34 eab064', 30, .04 * n2, .5, 3); _m[_i] = tone(np.clip(.4 - edt(_i) / 300 + .06 * n1, 0, .99), pal('1a0408 340a14 541420'), .6)[_i]
_m[(edt(_i) > 0) & (edt(_i) < 4)] = hexc('ffd890')
_m = np.dstack([_m, np.full((H, W), 255.)])
for sd in (-1, 1): wing(_m, [(270 + sd * 190, 262), (270 + sd * 232, 200), (270 + sd * 300, 60), (270 + sd * 250, 20), (270 + sd * 190, 90), (270 + sd * 160, 220)], ('f0e8d8', '9a7a50'), .6)
_m = _m[..., :3]
TUBES = [(x, 470, 30, h, 1) for x, h in ((96, 150), (444, 150), (140, 205), (400, 205), (182, 232), (358, 232))] + [(270 + 7 * (i % 2), y, 176 - 9 * abs(i - 3), 34, 0) for i, y in enumerate((320, 370, 420, 470, 520, 570, 620))]


def muscle_scene(t):
    a = _m.copy(); w = np.sin(t * 62); heat = ss(8.3, 10.6, t); P = [pal(p) for p in ('3a0814 8a1c30 cc4450 f08078 ffc4b0', '5a0c08 c03010 f87020 ffb840 fff4b0')]
    for n, (cx, cy, rx, ry, vert) in enumerate(TUBES):
        q = w * (1 if vert else -1) * .07; RX, RY = (rx * (1 - q), ry * (1 + q)) if vert else (rx * (1 + q), ry * (1 - q))
        y0, y1, x0, x1 = int(cy - RY - 2), int(cy + RY + 3), int(cx - RX - 2), int(cx + RX + 3); yy, xx = Y[y0:y1, x0:x1], X[y0:y1, x0:x1]; u, v = (xx - cx) / RX, (yy - cy) / RY
        if vert: u, v = v, -u
        e = 1 - .62 * np.abs(u) ** 3; v = v + .1 * np.sin(u * 4 + n); m = (np.abs(u) < 1) & (np.abs(v) < e) & _i[y0:y1, x0:x1]; val = np.clip(.78 - .55 * (v + .25) ** 2 - .1 * (np.sin(v * 17) > .5) - .2 * (np.sin(u * 46 + 2.2 * v * v) > .78) + .05 * n3[y0:y1, x0:x1] + .12 * heat, 0, .99)
        hot = B4[y0:y1, x0:x1] < heat; c = np.where(hot[..., None], tone(val, P[1], .4), tone(val, P[0], .4)); z = a[y0:y1, x0:x1]; z[m] = c[m]; z[m & (np.abs(v) > e - .1)] = hexc('2a0610')
    for i in range(46):                                          # heat leaves through the skin
        g = R[i + 60]; f = (t * (.7 + .4 * g[0]) + g[1]) % 1; an = TAU * g[2]; r = 120 + 330 * f; x, y = 270 + np.cos(an) * r * .86, 470 + np.sin(an) * r * 1.1; puff(a, x, y, 7 + 20 * f, .85 * (1 - f) * heat, ('ff7a20', 'ffc040', 'fff0a0')[i % 3])
    for i in range(3):
        f = (t * 1.6 + i / 3) % 1; e = np.hypot((X - 270) / 232, (Y - 472) / 284) - 1 - .5 * f; k = (np.abs(e) < .012) & (B4 < (1 - f) * heat); a[k] = hexc('ffd060')
    for i in range(18): g = R[i + 120]; f = (t * .5 + g[0]) % 1; x, y = 130 + 280 * g[1] + 10 * np.sin(f * 20), 318 + 320 * f; circle(a, x, y, 4, '7a3000', 'ffd040', 1.2) if t > 8 else None      # sugar in the blood
    return a


# ------------------------------------------------------------------ what it costs, and who goes again
def bees_scene(t):
    a = COMB2.copy(); al = ss(33.55, 33.9, t)
    for i in range(20):
        g = R[i + 150]; x, y = g[0] * 640 - 50 + 14 * np.sin(t * .8 + i), g[1] * 1000 - 20; d = np.hypot(x - 270, y - 500)
        if d < 150: y += 260 * (1 if y > 500 else -1)
        an = TAU * g[2] + .3 * np.sin(t * 2 + i); pace = int(t * 7 + i) % 2
        if i % 2 and t > 33.9 + .3 * g[3]: s = t - 33.9 - .3 * g[3]; y -= 420 * s * s + 60 * s; an *= max(1 - 4 * s, 0); pace = int(t * 18 + i) % 2
        shade(a, x + 8, y + 12, 28, 40, .6); blit(a, x, y, an, pace, .9, .82)
    for i in range(26 if t > 33.9 else 0):                       # the hive answers the alarm
        g = R[i + 400]; y = 1060 + 260 * g[1] - (430 + 160 * g[2]) * ((t - 33.9 - 2.2 * g[0]) if t > 33.9 + 2.2 * g[0] else -9); x = g[3] * 620 - 40 + 12 * np.sin(t * 7 + i)
        if y < 1100: shade(a, x + 8, y + 12, 28, 40, .6); blit(a, x, y, .2 * np.sin(t * 9 + i), int(t * 18 + i) % 2, .9, .88)
    run = max(t - 34.5, 0); hx, hy = 270 + 6 * np.sin(t * 1.3), 560 - 46 * ss(29.4, 33, t) - 20 * run - 90 * run * run; slow = 1 - al
    for i in range(10): g = R[i]; f = (t * .5 + g[0]) % 1; puff(a, hx + (g[1] - .5) * 110, hy - 150 * f, 10 + 24 * f, .6 * (1 - f) * slow * (1 - ss(31, 33.5, t) * .6), 'ffb060')
    for sd in (-1, 1):                                           # two sisters tend to it
        k = ss(29.9, 30.7, t); x, y = hx + sd * (230 - 105 * k) + 3 * np.sin(t * 14 + sd) * k, 500 + 26 * sd + 5 * np.sin(t * 9 + sd)
        if al < 1 or t < 34.4: shade(a, x + 8, y + 12, 32, 44, .6); blit(a, x, y, -sd * 1.45, int(t * 9) % 2, .9)
    shade(a, hx + 10, hy + 14, 40, 54, .55); z = blank(); paste(z, BEES[int(t * (4 if al == 0 else 18)) % 2], hx, hy, .12 * np.sin(t * 2.2) * slow, (90, 105), 1.0 + .25 * bump(t, 33.7, .12)); m = z[..., 3] > 0; c = z[..., :3]; gl = (1 - ss(30, 33, t)) * .35 + .1; a[m] = (c * (1 - gl) + hexc('ff8020') * gl)[m]
    e = m & ~binary_erosion(m, iterations=1); a[e] = hexc('ffd45e')
    if t > 33.5:
        for i in range(3): f = (t * 1.3 + i / 3) % 1; circle(a, 270, 60, 60 + 620 * f, 'ff5aa0', None, 3 * (1 - f) + .5)
        for i in range(26): g = R[i + 60]; f = min((t - 33.5) * (.6 + .6 * g[0]), 1); puff(a, g[1] * W, -60 + 760 * g[2] * f, 20 + 34 * f, .5 * (1 - .6 * f), ('ff5aa0', 'ffa0d0')[i % 2])
    return a


# ------------------------------------------------------------------ the cut
F.ACC, F.BRIGHT, F.NOWIPE, F.FLASH = 'ffc040', (tree_scene, muscle_scene, bees_scene, comb_scene), (22.65,), (.1, 5.2)
F.HITS = [(.1, 14), (5.2, 13), (5.9, 6), (6.5, 7), (7.1, 7), (8.0, 5), (20.59, 13), (25.4, 7), (33.55, 8)]
F.SHOTS = [
    (0, tree_scene, [(0, 290, 440, 1.3), (.1, 285, 445, 1.3), (.2, 268, 450, 1.95), (.55, 275, 470, 1.7), (1.3, 270, 540, 1.9), (2.1, 270, 600, 7)]),
    (2.05, comb_scene, [(2.05, 270, 130, 2.3), (2.8, 270, 260, 1.5), (3.7, 270, 430, 1.3), (4.55, 270, 470, 1.75)]),
    (4.5, comb_scene, [(4.5, 270, 470, 1.9), (5.15, 270, 470, 1.25), (5.25, 270, 470, 1.9), (6.0, 270, 470, 1.5), (7.0, 270, 470, 1.3), (7.55, 262, 455, 2.0), (7.95, 255, 440, 7)]),
    (7.9, muscle_scene, [(7.9, 270, 470, 3.2), (8.5, 270, 470, 1.2), (9.6, 250, 440, 1.7), (10.5, 290, 480, 1.35), (11.05, 270, 470, 1.0)]),
    (11.0, comb_scene, [(11.0, 255, 445, 4.5), (11.6, 270, 470, 1.35), (12.6, 270, 470, 1.15), (13.2, 270, 470, 1.5), (13.45, 270, 470, 3.6)]),
    (13.4, face_scene, [(13.4, 270, 440, 2.4), (13.9, 270, 450, 1.25), (14.9, 270, 460, 1.5), (15.5, 300, 420, 1.9), (15.9, 390, 390, 3.4)]),
    (15.85, comb_scene, [(15.85, 300, 470, 1.9), (16.4, 300, 480, 1.0), (17.4, 320, 480, 1.18), (18.0, 400, 440, 1.6), (18.7, 380, 400, 1.5), (19.2, 290, 470, 1.9)]),
    (19.15, comb_scene, [(19.15, 270, 470, 1.9), (19.9, 270, 480, 1.35), (20.3, 275, 640, 1.5), (20.6, 285, 780, 1.9), (21.6, 290, 800, 2.3)]),
    (22.65, tree_scene, [(22.65, 270, 400, 2.3), (23.5, 270, 400, 1.7), (24.5, 270, 390, 2.0), (25.1, 270, 450, 1.0), (26.2, 270, 440, 1.15), (26.9, 270, 560, 2.4)]),
    (26.85, comb_scene, [(26.85, 270, 470, 3.6), (27.4, 270, 470, 1.45), (28.2, 220, 420, 1.9), (28.9, 320, 520, 1.9), (29.45, 270, 470, 3.4)]),
    (29.4, bees_scene, [(29.4, 270, 520, 2.6), (30.2, 270, 510, 1.45), (31.6, 270, 490, 1.8), (33.0, 270, 480, 2.1), (33.5, 270, 480, 2.2), (33.75, 270, 440, 1.3), (34.5, 270, 480, 1.45), (35.4, 270, 400, 1.3), (36.3, 270, 260, 1.55), (36.85, 270, 170, 2.6)]),
    (36.8, tree_scene, [(36.8, 270, 590, 3.2), (37.5, 270, 560, 1.5), (38.2, 330, 380, 1.45), (38.9, 360, 330, 1.7), (39.5, 320, 410, 1.5), (39.95, 290, 440, 1.3), (41, 290, 440, 1.3)]),
]
F.LABELS = [
    ('GIANT HORNET', 'KILLS UP TO 40 BEES A MINUTE', .45, 1.85, 'r', lambda t: (277 - 6 * ss(.4, 1.6, t), 400 + 176 * ss(.4, 1.6, t))),
    ('IT WALKS INSIDE', 'THE BEES CLOSE IN AROUND IT', 2.6, 4.3, 'l', lambda t: (270, -60 + 530 * ss(2.0, 4.3, t))),
    ('OVER 500 BEES', 'PILE ON AT ONCE', 5.45, 7.3, 'l', lambda t: (270, 440)),
    ('FLIGHT MUSCLES', 'SHIVER WITH THE WINGS STILL', 8.5, 10.7, 'l', lambda t: (300, 408)),
    ('BEE BALL', 'HITS 46 C WITHIN 5 MINUTES', 11.4, 13.15, 'l', lambda t: (270, 440)),
    ('TRAPPED BREATH', 'MAKES THE HEAT DEADLIER', 13.75, 15.6, 'l', lambda t: (200, 610)),
    ('HORNET LIMIT', '44 TO 46 C', 16.3, 17.5, 'l', lambda t: (386, 447)),
    ('BEE LIMIT', 'AROUND 50 C', 17.65, 18.95, 'l', lambda t: (392, 292)),
    ('IT DIED INSIDE', 'WITHIN 10 MINUTES', 20.0, 21.5, 'l', lambda t: (280, min(C0[1] + 900 * max(t - 19.95, 0) ** 2, 838))),
    ('ITS SCENT MARK', 'CALLS MORE HORNETS', 22.95, 24.55, 'l', lambda t: (272, 452)),
    ('IF IT GETS AWAY', 'THE WHOLE HIVE CAN DIE', 24.9, 26.6, 'l', None),
    ('SO THEY HOLD ON', 'FOR AROUND 30 MINUTES', 27.3, 29.1, 'l', lambda t: (270, 440)),
    ('BEES FROM THE BALL', 'LIVE SHORTER LIVES', 30.0, 32.6, 'l', lambda t: (270, 540 - 46 * ss(29.4, 33, t))),
    ('YET THE SAME BEES', 'JOIN THE NEXT BALL MORE OFTEN', 33.8, 36.2, 'l', None),
]


def chips(t):
    c = lambda a, b, lo, hi: int(round(lo + (hi - lo) * lin(a, b, t)))
    if 2.1 <= t < 4.55: return ('MINUTE 0', 'ff'), None
    if 4.55 <= t < 7.95: return ('SLOW', 'slow'), '%d BEES' % (0 if t < 5.2 else max(c(5.2, 7.2, 1, 500), 1))
    if 7.95 <= t < 11.05: return ('SLOW', 'slow'), None
    if 11.05 <= t < 13.45: return ('MINUTE %d' % c(11.1, 13.1, 0, 5), 'ff'), '%d C' % round(temp(t))
    if 13.45 <= t < 15.9: return ('MINUTE 5', 'ff'), '4 PERCENT CO2'
    if 15.9 <= t < 19.2: return ('MINUTE %d' % c(16, 19, 5, 9), 'ff'), None
    if 19.2 <= t < 21.6: return ('MINUTE %d' % c(19.2, 19.95, 10, 30), 'ff'), None
    if 21.6 <= t < 22.65: return ('REWIND', 'rew'), None
    if 22.65 <= t < 26.9: return ('BEFORE', 'rew'), None
    if 26.9 <= t < 29.45: return ('MINUTE %d' % c(27, 29.2, 10, 30), 'ff'), None
    if 29.45 <= t < 33.55: return ('DAYS LATER', 'ff'), None
    if 33.55 <= t < 36.85: return ('NEXT RAID', 'ff'), None
    return None, None


F.chips = staticmethod(chips)
if __name__ == '__main__': sheet(sys.argv)
