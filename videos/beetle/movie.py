"""Bombardier beetle against toad - scenes, camera, labels. Times are story seconds; the film plays them 1.2x faster."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
from art2 import *
from film import F, bump, dots, lines, circle, frame, sheet

SPEED = F.SPEED
R = rng(77).uniform(0, 1, (400, 6))
GUTQ = np.vstack([spline([(300, 568)] + GUT + [(106, 664)], False, 30)])


def puff(a, x, y, r, k, c='ffffff'):
    """dithered cloud, k = how dense"""
    y0, y1, x0, x1 = int(max(y - r, 0)), int(max(y + r + 1, 0)), int(max(x - r, 0)), int(max(x + r + 1, 0)); z = a[y0:y1, x0:x1]
    if 0 in z.shape: return
    d = np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y) / r; m = B4[y0:y1, x0:x1] < k * (1.25 - d) * (d < 1); z[m] = hexc(c)


def jet(a, x, y, ang, age, L, k=1., n=0, rate=34., cone=.17, dur=9.):
    """a spray made of separate pulses: every puff left the nozzle on its own"""
    n = n or int(L / 13)
    for j in range(n):
        f = (age * rate / n + j / n) % 1; born = age - f * n / rate
        if born < 0 or born > dur: continue
        d = L * f ** .8; r = (4 + d * cone) * k; cx, cy = x + np.cos(ang) * d, y + np.sin(ang) * d
        puff(a, cx, cy, r * 1.5, .62 * (1 - f * .75), 'fff4dc'); puff(a, cx, cy, r, .95 * (1 - f * .8), 'ffb050' if f < .55 else 'f8d8a0')
        for q in range(4): g = R[(j * 4 + q) % 400]; dots(a, cx + (g[0] - .5) * r * 2.6, cy + (g[1] - .5) * r * 2.6, 1, ('ff7a28', 'ffe080', 'fffbe8')[q % 3])
    if 0 < age < dur: puff(a, x, y, 13 * k, 1.1, 'fffbe0')


# ------------------------------------------------------------------ the toad as a puppet
def toad(a, t, op=0., sink=0., xr=False, tilt=0., bul=0., bug=None, glow=0., slide=0.):
    P, E = (TOADX, EYEX) if xr else (TOAD, EYE)
    L = blank(); paste(L, E, 238, 522 + 17 * sink, 0, (32, 32))
    hx, hy = HINGE; c, q = np.cos(op), np.sin(op)
    if op > .02:                                                 # inside of the mouth
        tip = (hx + 90 * c + 22 * q, hy + 90 * q - 22 * c); m = poly([(hx - 8, hy - 6), (256, 570), (302, 556), tip, (hx + 40 * c, hy + 40 * q), (hx - 8, hy + 8)], smooth=False)
        L[m, :3] = tone(np.clip((X - 200) / 130 + .05 * n2, 0, .99), pal('2a0610 6a1428 b03a50 e87888'), .5)[m]; L[m, 3] = 255
    paste(L, P[1], hx, hy, op, HINGE); paste(L, P[0], 0, 0)
    if bug is not None and xr:
        x, y = GUTQ[int(np.clip(bug, 0, 1) * (len(GUTQ) - 1))]
        if glow > 0: puff(L[..., :3], x, y, 46, glow * 1.1, 'ff9a30'); puff(L[..., :3], x, y, 27, glow * 1.3, 'fff0a0')
        beetle(L, x, y + 8, .2, t, 1, .5 * np.sin(t * 7) * (bug > .95) - 1.2 * (bug < .95), flip=True)
    if abs(bul) > .004:                                          # belly swells
        z = L[540:736, 0:236]; yy, xx = Y[540:736, 0:236], X[540:736, 0:236]; k = 1 - bul * np.exp(-((xx - 100) / 84) ** 2 - ((yy - 650) / 62) ** 2)
        L[540:736, 0:236] = L[np.clip(650 + (yy - 650) * k, 0, H - 1).astype(int), np.clip(100 + (xx - 100) * k, 0, W - 1).astype(int)]
    m = ((X - 130) / 150) ** 2 + ((Y - 734) / 11) ** 2 < 1; a[m] *= .5
    paste(a, P[2], slide, 0) if xr else None
    paste(a, L, 64 + slide, 715, tilt, (64, 715))
    if not xr: paste(a, P[2], slide, 0)
    paste(a, P[3], slide, 0)


STONE = (440, 690)
BOOMS = (13.6, 14.15, 14.6, 15.1)


def leaves(a, t, n=9):
    for i in range(n):
        g = R[i + 300]; f = (t * (.12 + .1 * g[0]) + g[1]) % 1
        leaf(a, g[2] * 600 - 30 + 40 * np.sin(f * 9 + i), -20 + 800 * f, t * 2 + i, 15 + 9 * g[3], ('5a2410 a04a1c d87c2c f4b04c', '4a3412 8a6420 c49434 ecc860')[i % 2], .3)
    for i in range(26):                                          # pollen in the light
        g = R[i + 40]; dots(a, (g[0] * W + 24 * np.sin(t * .9 + i)) % W, (g[1] * 700 - t * 22 * g[2]) % 700, int(g[3] > .6), 'fff8c0')


def forest_scene(t):
    late = t > 30; u = t - F.DUR if late else t
    sway = (2.2 * np.sin(Y / 90 + t * 1.8) * np.clip((700 - Y) / 500, 0, 1))
    a = FOREST[Y.astype(int), np.clip(X + sway, 0, W - 1).astype(int)]
    if late or t < 2.1:                                          # the strike
        hit = u - .1
        bx = STONE[0] + 125 * (1 - ss(-3.3, -1.2, u)); stuck = hit > 0
        ext = ss(-.09, .1, u) * (1 - ss(.15, .36, u)); op = .56 * ss(-.2, -.04, u) * (1 - ss(.34, .46, u))
        crouch = ss(-1.0, -.3, u) * (1 - ss(-.16, .02, u)); tilt = -.05 * crouch + .09 * ss(-.12, .06, u) * (1 - ss(.3, .6, u))
        xr = not late and (.5 < u < .58 or u > .7); bug = ss(.5, 1.15, u); sink = bump(u, .62, .11) + .8 * bump(u, .95, .1)
        if not stuck: beetle(a, bx, STONE[1], .26, t, float(u < -1.1))
        toad(a, t, op, sink, xr, tilt, .10 * np.sin(t * 5) * .3 + .16 * bump(u, 1.15, .12), bug if u > .45 else None)
        if ext > .01:
            x0, y0 = 292 + 30 * tilt, 584 + 110 * tilt; tx, ty = x0 + (STONE[0] - 34 - x0) * ext, y0 + (STONE[1] - 24 - y0) * ext
            q = spline([(x0 - 40, y0 + 4), ((x0 + tx) / 2, (y0 + ty) / 2 - 16 * ext * (hit < 0) + 12 * (hit > 0)), (tx, ty)], False)
            lines(a, [(q, '5a0c20', 17), (q, 'e0607c', 13), (q + [0, -3], 'ffb0c0', 4)])
            r_ = 13 + 7 * bump(u, .12, .06)
            circle(a, tx, ty, r_, '5a0c20', 'e0607c', 2); a[np.hypot(X - tx, Y - ty) < r_ - 2] = hexc('f08098'); dots(a, tx - 3, ty - 5, 2, 'ffe0e8')
            if stuck: beetle(a, tx + 34, ty + 24, .26, t, 1, .3 * np.sin(u * 50))
        if 0 < hit < .24:
            x, y = STONE[0] - 24, STONE[1] - 24
            for i in range(18):
                an = i * .349 + .1
                for r_ in np.arange(26 + 560 * hit, 60 + (i % 3) * 26 + 640 * hit, 3): dots(a, x + np.cos(an) * r_, y + np.sin(an) * r_, 1, 'fff8d0' if i % 2 else 'ffc0d0')
            for i in range(24): g = R[i]; an = -2.9 * g[0] - .1; r_ = 300 * hit * (.3 + g[1]); dots(a, x + np.cos(an) * r_, y + np.sin(an) * r_ + 500 * hit * hit, 2, ('90bc44', 'dcec80', 'ffd0dc')[i % 3])
    elif t < 15.85:                                              # muffled blasts
        last = max([b for b in BOOMS if b <= t], default=-9); f = t - last; k = np.exp(-f * 7)
        toad(a, t, .16 * k, -.35 * k, not (.0 <= f < .05), -.06 * k * np.cos(f * 30), .30 * k + .03 * np.sin(t * 9), 1., k)
        for i in range(3): circle(a, 100, 655, 50 + 300 * f + 26 * i, 'ffe0a0', None, 1.3) if 0 < f < .3 else None
    elif t < 19.15:                                              # the long wait, light moving across the floor
        k = np.sin(t * 9) ; xr = t < 18.5
        toad(a, t, .05 * bump(t, 18.8, .15), .6 * bump(t, 17.3, .1) + .6 * bump(t, 18.3, .1), xr, .012 * np.sin(t * 6), .07 + .06 * k, 1., 0.)
        sh = (t - 15.8) / 3.4; m = np.abs(X - (-160 + 900 * sh) - .5 * (Y - 500)) < 120; a[m & (B4 < .8)] = np.minimum(a[m & (B4 < .8)] * 1.16 + [16, 12, 0], 255)
        a *= np.array([1 + .10 * sh, 1 - .02 * sh, 1 - .16 * sh])
    else:                                                        # out it comes
        h = bump(t, 19.35, .09) + bump(t, 19.65, .09); go = ss(19.8, 19.95, t) * (1 - ss(20.7, 20.95, t)); xr = 19.25 < t < 19.85
        toad(a, t, .5 * h * .4 + .68 * go, .5 * h - .3 * go, xr, .05 * h + .12 * go, .16 * h - .10 * go, 1 - ss(19.5, 19.88, t) if t < 19.9 else None)
        f = lin(19.92, 20.42, t); x, y = 322 + 126 * f, 622 + 68 * f - 190 * f * (1 - f)
        if t > 19.92:
            if f < 1: beetle(a, x, y + 10, .26, t, 1, 6.283 * f, slime=1)
            else:
                sh = np.sin(t * 60) * (20.75 < t < 21.1); beetle(a, 448 + 2.5 * sh + 30 * ss(21.1, 21.7, t), STONE[1], .26, t, float(t > 21.1), .05 * sh, slime=1 - .6 * ss(20.75, 21.1, t))
            for i in range(60):                                  # stomach slime
                g = R[i + 100]; s = t - 19.9 - .35 * g[0]
                if s < 0: continue
                px, py = 316 + (70 + 230 * g[1]) * s, 622 + (-190 * g[2]) * s + 620 * s * s; fl = 742 - 50 * (px > 384)
                if py < fl: circle(a, px, py, 2 + 4 * g[3], '7a8a20', 'e0f0a0', 1)
                else: dots(a, px, fl, 2, 'd8e890')
            if f < 1: q = spline([(300, 606), ((300 + x) / 2, (600 + y) / 2 + 7), (x, y - 8)], False); lines(a, [(q, '7a8a20', 6), (q, 'e8f4b0', 3)])
            if 20.75 < t < 21.1:
                for i in range(20): g = R[i]; s = (t - 20.75) * 260 * (.3 + g[0]); an = 6.283 * g[1]; dots(a, 448 + np.cos(an) * s, 672 + np.sin(an) * s * .7, 1, 'f4fcd0')
    leaves(a, t * (5 if 15.85 < t < 19.15 else 1))
    return a


# ------------------------------------------------------------------ inside the stomach
def stomach_scene(t):
    spray = t > 7; sq = .5 + .5 * np.sin(t * 3.4); spasm = ss(11.9, 12.5, t) * np.sin(t * 24) * .8 if spray else 0
    k = 1 + .05 * sq + .05 * spasm; w = 5 * np.sin(Y / 46 - t * 5)
    a = STOMACH[np.clip(130 + (Y - 130) * k + 4 * np.sin(X / 40 + t * 3), 0, H - 1).astype(int), np.clip(270 + (X - 270 + w) * k, 0, W - 1).astype(int)]
    lvl = 742 + 5 * np.sin(X / 34 + t * 4) + 3 * np.sin(X / 13 - t * 7)
    bxp, byp = (270, 762) if not spray else (330, 762)
    if not spray:
        f = lin(2.25, 2.95, t); x, y, s = 270 + 50 * np.sin(f * 5) * (1 - f), 160 + (byp - 160) * f * f, .35 + .65 * f
        an = 5 * (1 - f) if f < 1 else .05 * np.sin(t * 5)
        if t > 2.2: beetle(a, x, y, s, t, .7 if f < 1 or t < 3.9 else .15, an, slime=.5, piv=(160, 184) if f >= 1 else (160, 110))
        if t > 4.0: gun_xray(a, x, y, t)
    else:
        rec = sum(np.exp(-(t - s) * 9) for s in SPR if t >= s); tail = .10 * (t > 8)
        beetle(a, bxp + 7 * rec, byp, 1, t, .3, -tail + .03 * rec * np.sin(t * 60), slime=.3)
    m = Y > lvl; c = tone(np.clip(.8 - (Y - 742) / 260 + .09 * np.sin(X / 17 + 2 * np.sin(Y / 13 + t * 3)) + .04 * n2, 0, .99), pal('5a5a10 8c9418 bcc83a e0ec78 fbffc8'), .6); a[m] = a[m] * .42 + c[m] * .58; a[np.abs(Y - lvl) < 2.2] = hexc('fbffd0')
    for i in range(22):                                          # bubbles and drips
        g = R[i]; f = (t * (.5 + .5 * g[0]) + g[1]) % 1; circle(a, g[2] * W, 955 - 205 * f, 2 + 5 * g[3], 'fbffd0', None, 1)
        if i < 9: y = 120 + 620 * ((t * .9 + g[4]) % 1) ** 2; x = 40 + 460 * g[5]; lines(a, [([(x, y - 9), (x, y)], 'f4fcc0', 3)]); dots(a, x, y, 2, 'fbffe0')
    if not spray and 2.9 < t < 3.6:                              # splash
        for i in range(60): g = R[i + 30]; s = t - 2.92; px, py = 270 + (g[0] - .5) * 560 * s * 1.6, 744 - (420 * g[1] + 120) * s + 900 * s * s; circle(a, px, py, 3 + 5 * g[2], 'fbffd0', 'd0dc58', 1) if py < 750 and s > 0 else None
    if spray:
        nx, ny = bxp - 136, byp - 90
        for s, an, L, d in SHOOT:
            age = t - s
            if 0 < age < d + .4:
                hx, hy = nx + np.cos(an) * L, ny + np.sin(an) * L; h = np.clip(age * 3, 0, 1) * (1 - ss(d, d + .4, age))
                m = (np.hypot(X - hx, Y - hy) < 105 * h + 9 * n2) & (B4 < .75 * h); a[m] = a[m] * .35 + hexc('ff3018') * .65
                jet(a, nx, ny, an + .05 * np.sin(t * 40), age, L, 1.25, dur=d)
                for i in range(16): g = R[i + 200]; f = (age * 2 + g[0]) % 1; puff(a, hx + (g[1] - .5) * 170 * f, hy - 70 * f + (g[2] - .5) * 90 * f, 10 + 34 * f, .6 * (1 - f) * h, 'fff4e4')
        for i in range(18): g = R[i + 250]; f = (t * .5 + g[0]) % 1; puff(a, g[1] * W, 740 - 560 * f, 14 + 34 * f, .28 * (1 - f) * ss(8, 9, t), 'fff0e0')
    return a


SHOOT = [(8.0, -2.5, 210, .7), (9.0, -1.9, 420, .75), (10.1, -2.75, 200, 2.0), (12.35, -2.2, 260, .8)]        # start, direction, reach, length
SPR = [s[0] for s in SHOOT]


def gun_xray(a, x, y, t):
    """tank and chamber glow through the tail"""
    k = ss(4.0, 4.15, t); px, py = x - 160, y - 184
    for cx, cy, rx, ry, c, e in ((88, 100, 27, 17, '3aa0f0', 'c8f4ff'), (48, 110, 13, 11, 'ff8a28', 'ffe0a0')):
        d = np.hypot((X - px - cx) / rx, (Y - py - cy) / ry); m = (d < k); a[m] = hexc(c); a[m & (d < .6) & (B4 < .6)] = hexc(e); a[(d >= k) & (d < k + .14)] = hexc('fff8e0')


# ------------------------------------------------------------------ the gun fires
BL = [6.14, 6.8, 7.35, 23.45, 24.3, 25.05, 25.65, 26.2, 26.7]
TI, CI, NI = binary_erosion(TANK, iterations=20), binary_erosion(CHAM, iterations=17), binary_erosion(NOZ, iterations=15, border_value=1)
NECK = (np.abs(X - 270) < 46) & (Y > 410) & (Y < 545); NECKI = (np.abs(X - 270) < 27) & (Y > 400) & (Y < 560)
_g = GLAND.copy()
for _m in (TANK | CHAM | NOZ | NECK,): put(_g, _m, '2a0c04 7a3810 b8621c e89a3c ffcc78 fff0c0', 24, .03 * n2, .5, 3)
OPEN = TI | CI | NI | NECKI | (NOZ & (Y > 730) & (Y < 800) & (np.abs(X - 270) < 18))
_r = edt(~OPEN)
_g[OPEN] = tone(np.clip(.25 + (Y / 2400) + .05 * n1, 0, .99), pal('14060c 2a0e18 401824 582430'), .6)[OPEN]; _g[(_r > 0) & (_r < 3)] = hexc('2a0c04'); _g[(_r >= 3) & (_r < 5)] = hexc('fff0c0')
LIQ = TI & (Y > 96); EN = [(x, y) for x, y in spline([(270, 540), (330, 536), (378, 575), (388, 640), (346, 704), (270, 735), (194, 704), (152, 640), (162, 575), (212, 536)], True, 3)]


def gland_scene(t):
    nxt = min([b for b in BL if b > t], default=99); last = max([b for b in BL if b <= t], default=-9); f = t - last
    o = ss(nxt - .36, nxt - .2, t); hot = np.exp(-f * 5.5) if f < 2 else 0; ex = .05 * np.exp(-f * 9) * (f < 2)
    sy, sx = np.clip(640 + (Y - 640) * (1 - ex * np.exp(-np.hypot(X - 270, Y - 640) / 220)), 0, H - 1).astype(int), np.clip(270 + (X - 270) * (1 - ex * np.exp(-np.hypot(X - 270, Y - 640) / 220)), 0, W - 1).astype(int)
    a = _g[sy, sx]
    sq = .02 * np.sin(t * 6) + .03 * o                           # liquid in the tank
    lv = 96 + 5 * np.sin(X / 26 + t * 4) + 26 * (t > 20) + 9 * len([b for b in BL if t - 4 < b <= t]); m = TI & (Y > lv); c = tone(np.clip(.7 - (Y - 96) / 600 + .07 * np.sin(X / 23 + 2 * np.sin(Y / 31 + t * 2)), 0, .99), pal('0a2a3c 145068 1c7c94 3cb0c0 90e4e0'), .6); a[m] = c[m]; a[TI & (np.abs(Y - lv) < 2)] = hexc('e0ffff')
    m = NECKI & (Y > 400) & (Y < 452 + 60 * o) ; a[m] = c[m]
    for i in range(64):                                          # the two chemicals drift, side by side and calm
        g = R[i]; an = 6.283 * g[0] + t * (.5 + .5 * g[1]) * (1 if i % 2 else -1); r_ = .25 + .68 * g[2] ** .5; x, y = 270 + 138 * r_ * np.cos(an), 232 + 118 * r_ * np.sin(an * 1.3 + i)
        x = 270 + (x - 270) * (1 - .55 * np.clip((y - 240) / 150, 0, 1))
        if y > 112 + 9 * (t > 20): paste(a, (PEROX, HYDRO)[i % 2], x, y, 0, (7, 7), 1.25)
    for i, (x, y) in enumerate(EN[::2]):                         # enzymes wait on the walls
        paste(a, ENZ, x + 2 * np.sin(t * 5 + i), y + 2 * np.cos(t * 6 + i), 0, (9, 9), 1.15 + .3 * hot)
    if nxt - .2 < t < nxt:                                       # one drop goes through
        s = (t - nxt + .2) / .2; y = 470 + 150 * s * s
        d = np.hypot((X - 270) / 26, (Y - y) / 36); m = (d < 1) & OPEN; a[m] = hexc('3cb0c0'); a[m & (d < .6)] = hexc('90e4e0'); a[m & (d > .86)] = hexc('e0ffff')
        for i in range(4): paste(a, (PEROX, HYDRO)[i % 2], 262 + 16 * (i % 2), y - 14 + 15 * (i // 2), 0, (7, 7), 1.1)
    if f < .62:                                                  # blast
        d = np.hypot((X - 270) / 1.1, Y - 640); r_ = 40 + 900 * f; m = CI & (d < r_)
        c = tone(np.clip(1.05 - d / 190 - f * 1.25 + .09 * n2 + .1 * np.sin(d / 9 - t * 60), 0, .99), pal('5a0c04 b82808 f86018 ffac30 ffe880 fffff0'), .8); k = m & (B4 < 1.5 - f * 2.1); a[k] = c[k]
        k = (NI | (NOZ & (np.abs(X - 270) < 18))) & (Y > 730) & (Y < 735 + 1900 * f) & (B4 < 1.5 - f * 2.0); c = tone(np.clip(.95 - np.abs(X - 270) / 110 + .14 * np.sin(Y / 11 - t * 90) - f * .7, 0, .99), pal('b82808 f86018 ffac30 ffe880 fffff0'), .8); a[k] = c[k]
        for i in range(56):
            g = R[i + 120]; s = (f * (1.6 + g[0])) ; an = 6.283 * g[1]; r_ = 125 * min(s * 3, 1) * g[2] ** .5; x, y = 270 + np.cos(an) * r_, 640 + np.sin(an) * r_ * .9
            if g[3] > .45 and s > .14: q = (s - .14) * 2.1; x, y = 270 + (x - 270) * max(1 - q * 3, .12), y + (1000 - y) * min(q * (1 + g[4]), 1.2)
            if y < H + 10: paste(a, QUIN, x, y, 0, (7, 7), .8 + .9 * g[5])
    # valve flaps: hang open for a drop, slammed shut by the blast
    sh = .32 * np.exp(-f * 4) * (f < 2); an = 1.15 * o - sh; it = []
    for sd in (-1, 1):
        hx = 270 + 29 * sd; p = [(hx, 484), (hx - sd * 29 * np.cos(an), 484 + 32 * np.sin(an) + (4 if o > .1 else 0))]; it += [(p, '2a0c04', 17), (p, 'f8d080', 11), ([(u, v - 3) for u, v in p], 'fffbe0', 3)]
    lines(a, it)
    if f < .55 and t > 20:                                       # pressure arrows on the valve
        for x in (236, 270, 304): y = 600 - 70 * ss(0, .35, f); lines(a, [([(x, y + 34), (x, y)], '5a0c04', 9), ([(x, y + 34), (x, y)], 'fff0a0', 4), ([(x - 11, y + 11), (x, y), (x + 11, y + 11)], '5a0c04', 9), ([(x - 11, y + 11), (x, y), (x + 11, y + 11)], 'fff0a0', 4)])
    return a


# ------------------------------------------------------------------ out in the open: aiming, and big against small
_e = np.minimum(X, W - X); _k = np.where(Y < 575, np.clip(_e / 130, 0, 1), _e >= 70 + 22 * n2)[..., None]
LOGT = LOG * _k + np.roll(LOG, W // 2, 1) * (1 - _k)             # the log as a seamless loop: soft blend in the background, ragged edge in the moss


def log_scene(t):
    a = LOGT[:, (X[0] + 150 * (t - 33)).astype(int) % W] if t > 30 else LOG.copy()                        # tracking shot
    if t < 30:
        s1, s2 = t - 27.45, t - 28.5; nx, ny = 300 - 134, 612 - 74
        x1 = -70 + 148 * ss(26.9, 27.35, t) - 330 * ss(.12, .6, s1); x2 = 610 - 122 * ss(27.9, 28.4, t) + 330 * ss(.14, .6, s2)
        rec = np.exp(-s1 * 9) * (s1 > 0) - np.exp(-s2 * 9) * (s2 > 0)
        beetle(a, 300 + 8 * rec, 612, 1, t, .25, -.05 * (s2 > -.2))
        for x, s, fl in ((x1, s1, False), (x2, s2, True)):
            A = ANT[:, ::-1] if fl else ANT; z = A.copy(); im = Image.fromarray(z.astype('uint8')); d = ImageDraw.Draw(im)
            for i in range(3): w = 9 * np.sin(t * 34 + i * 2); cx = (56 if not fl else 64) + (i - 1) * 9; d.line([(cx, 42), (cx + (i - 1) * 12 + w * .4, 50), (cx + (i - 1) * 17 + w, 68)], fill='#44161aff', width=4)
            paste(a, np.asarray(im).astype(float), x, 608 - 120 * max(s, 0) * (s < .7), (6 * max(s, 0)) * (1 if fl else -1), (60, 66), 1.15)
        if 0 < s1 < .75: jet(a, nx - 8, ny, 2.55, s1, 190, 1.3, dur=.5)
        if 0 < s2 < .8:                                          # tail bent under the body, firing forwards
            q = spline([(nx + 20, ny + 4), (nx + 8, ny + 30), (nx + 40, ny + 44)], False); lines(a, [(q, '4a1c08', 20), (q, 'dc7c1c', 14), (q, 'f8b040', 5)]); jet(a, nx + 44, ny + 44, .02, s2, 330, 1.2, dur=.55)
    else:
        u = t - 33.4; beetle(a, 104 + 5 * np.sin(t * 3), 608, .5, t * 1.5, 1); beetle(a, 338 + 6 * np.sin(t * 2), 622, 1.0, t, 1)
    leaves(a, t, 6)
    return a


# ------------------------------------------------------------------ seven toads, three give up
def mini(op):
    L = blank(); toad(L, 0, op, 0, False, .08 * (op > 0)); a = np.zeros((H, W, 3)); L = blank(); paste(L, EYE, 238, 522, 0, (32, 32)); hx, hy = HINGE
    if op: m = poly([(hx, hy - 6), (302, 556), (hx + 90 * np.cos(op), hy + 90 * np.sin(op)), (hx, hy + 8)], smooth=False); L[m] = [*hexc('8a2038'), 255]
    paste(L, TOAD[1], hx, hy, op, HINGE)
    for i in (0, 2, 3): paste(L, TOAD[i], 0, 0)
    im = Image.fromarray(L[480:745, 0:320].clip(0, 255).astype('uint8')).convert('RGBa').resize((150, 124), Image.BOX).convert('RGBA'); s = np.asarray(im).astype(float).copy(); s[..., 3] = (s[..., 3] > 110) * 255.
    return s


MIN0, MIN1 = mini(0), mini(.6)
CELL = [(145, 350), (395, 350), (95, 560), (270, 560), (445, 560), (145, 770), (395, 770)]
OUT = {1: 29.95, 3: 30.45, 5: 30.95}


def lab_scene(t):
    a = LAB.copy()
    for y in (358, 568, 778): m = (Y > y) & (Y < y + 20); a[m] = tone(np.clip(.8 - (Y - y) / 30 + .08 * np.sin(X / 9 + n2), 0, .99), pal('4a2a14 7a4a24 b07838 e0ac60'), .5)[m]; a[(Y >= y + 20) & (Y < y + 30)] *= .7
    for i, (cx, cy) in enumerate(CELL):
        x0, x1, y0, y1 = cx - 82, cx + 82, cy - 158, cy + 8; z = a[y0:y1, x0:x1]; b = FOREST[330:330 + 166, 180:344]; z[:] = z * .25 + b * .62
        k = Y[y0:y1, x0:x1] > cy - 12 + 2 * n2[y0:y1, x0:x1]; z[k] = tone(np.clip(.6 + .1 * n3, 0, .99), pal('2a4a24 446e2c 6c9636 9cc04a'), .5)[y0:y1, x0:x1][k]
        s = t - OUT.get(i, 99); op = 0 < s < .55; h = bump(s, -.1, .08) * 5; br = 1.5 * np.sin(t * 5 + i)
        paste(a, MIN1 if op else MIN0, cx - 80, cy + 2 - br * .4, .03 * h / 5, (0, 124), 1)
        if s > 0:
            f = min(s / .35, 1); x, y = cx + 52 - 6 * (1 - f) + 2 * np.sin(t * 9), cy - 50 + 46 * f - 90 * f * (1 - f); beetle(a, x - 8, y + 4, .17, t, .3, 6.28 * f if f < 1 else 0)
            if s < .5:
                for j in range(14): g = R[j + i * 20]; dots(a, cx + 50 + 110 * s * g[0], cy - 48 - 130 * s * g[1] + 420 * s * s, 1, 'e0f0a0')
        rim = '7ae060' if s > .3 else 'c8e4f0'; w = 3 if s > .3 else 2
        for p, q in (((x0, x0 + w), (y0, y1)), ((x1 - w, x1), (y0, y1)), ((x0, x1), (y0, y0 + w)), ((x0, x1), (y1 - w, y1))): a[q[0]:q[1], p[0]:p[1]] = hexc(rim)
        for d in (18, 26): m = np.abs((X - x0 - d) + (Y - y0 - 40) * .6) < 1.6; m &= (X > x0) & (Y > y0) & (Y < y0 + 60); a[m] = hexc('f0fcff')
        if .3 < s < .8: circle(a, x, y - 12, 14 + 90 * (s - .3), 'c0ff90')
    return a


# ------------------------------------------------------------------ the cut
F.ACC, F.BRIGHT, F.NOWIPE, F.FLASH = 'ffcc78', (forest_scene, log_scene, lab_scene), (22.65,), (.1, 6.14)
F.HITS = [(.1, 13), (2.94, 7), (6.14, 15), (6.8, 8), (7.35, 8), (8.0, 8), (9.0, 6), (12.35, 6), (19.92, 9), (23.45, 12), (24.3, 9), (25.05, 8), (25.65, 6), (26.2, 6), (27.45, 7), (28.5, 7)] + [(b, 9) for b in BOOMS]
F.SHOTS = [
    (0, forest_scene, [(0, 300, 560, 1.18), (.1, 300, 560, 1.18), (.17, 350, 620, 1.6), (.5, 250, 590, 1.5), (1.1, 190, 610, 1.9), (1.7, 140, 640, 2.4), (2.1, 106, 655, 6)]),
    (2.05, stomach_scene, [(2.05, 270, 300, 1.5), (2.6, 270, 420, 1.15), (2.95, 270, 660, 1.45), (3.8, 262, 660, 1.7), (4.2, 190, 680, 2.6), (4.55, 172, 680, 7)]),
    (4.5, gland_scene, [(4.5, 270, 230, 1.9), (5.3, 270, 300, 1.35), (5.9, 270, 470, 1.8), (6.14, 270, 560, 1.9), (6.35, 270, 560, 1.15), (7.2, 270, 600, 1.3), (7.95, 270, 760, 2.6)]),
    (7.9, stomach_scene, [(7.9, 196, 660, 2.6), (8.4, 230, 620, 1.35), (9.0, 260, 560, 1.2), (9.9, 240, 560, 1.3), (10.5, 190, 650, 2.3), (11.9, 165, 640, 2.0), (12.6, 270, 520, 1.1), (13.45, 270, 300, 2.2)]),
    (13.4, forest_scene, [(13.4, 110, 640, 2.8), (13.9, 170, 610, 1.75), (14.9, 190, 600, 1.6), (15.5, 230, 540, 2.2), (15.9, 236, 524, 3.2)]),
    (15.8, forest_scene, [(15.8, 236, 530, 2.6), (16.5, 170, 600, 1.55), (18.0, 150, 620, 1.9), (18.8, 250, 540, 1.9), (19.2, 250, 540, 2.4)]),
    (19.1, forest_scene, [(19.1, 210, 590, 1.6), (19.8, 270, 590, 1.8), (20.1, 360, 620, 1.7), (20.6, 400, 640, 1.9), (21.6, 440, 660, 2.4)]),
    (22.65, gland_scene, [(22.65, 270, 420, 1.1), (23.3, 270, 520, 1.5), (23.9, 270, 530, 1.9), (24.7, 270, 490, 2.1), (25.3, 270, 540, 1.4), (26.4, 270, 620, 1.25), (26.9, 270, 820, 2.8)]),
    (26.85, log_scene, [(26.85, 200, 560, 2.2), (27.4, 210, 540, 1.5), (28.1, 300, 540, 1.4), (28.7, 330, 560, 1.55), (29.45, 300, 540, 1.15)]),
    (29.4, lab_scene, [(29.4, 270, 480, 1.0), (30.0, 330, 400, 1.3), (30.5, 290, 500, 1.3), (31.0, 220, 590, 1.3), (31.5, 180, 710, 2.3), (31.9, 180, 710, 2.5), (32.15, 300, 500, 2.3), (32.5, 305, 500, 2.5), (32.75, 420, 290, 2.3), (33.35, 430, 290, 2.9)]),
    (33.3, log_scene, [(33.3, 100, 560, 2.6), (33.75, 120, 560, 2.2), (34.2, 270, 540, 1.12), (35.2, 270, 545, 1.18), (35.8, 340, 550, 1.6), (36.85, 430, 550, 2.9)]),
    (36.8, forest_scene, [(36.8, 450, 640, 2.4), (37.7, 430, 640, 1.9), (38.1, 200, 560, 2.0), (38.8, 225, 555, 2.4), (39.2, 410, 640, 2.0), (39.55, 340, 600, 1.5), (39.85, 300, 560, 1.18), (41, 300, 560, 1.18)]),
]
F.LABELS = [
    ('BOMBARDIER BEETLE', 'SWALLOWED ALIVE BY A TOAD', .6, 1.95, 'r', lambda t: tuple(GUTQ[int(ss(.5, 1.15, t) * (len(GUTQ) - 1))])),
    ('TOAD STOMACH', 'ACID BREAKS DOWN ITS PREY', 2.5, 4.0, 'l', lambda t: (400, 800)),
    ('FUEL TANK', 'TWO CHEMICALS STORED TOGETHER', 4.75, 5.95, 'l', lambda t: (300, 240)),
    ('BLAST CHAMBER', 'ENZYMES SET OFF AN EXPLOSION', 6.3, 7.8, 'l', lambda t: (330, 640)),
    ('CHEMICAL SPRAY', 'AS HOT AS 100 C', 8.3, 9.95, 'r', lambda t: (150, 620)),
    ('NOT ONE LONG SPRAY', 'ABOUT 500 PULSES A SECOND', 10.5, 12.2, 'r', lambda t: (150, 655)),
    ('THE EXPLOSION', 'CAN BE HEARD FROM OUTSIDE', 13.75, 15.5, 'r', lambda t: (106, 655)),
    ('STILL ALIVE IN THERE', 'FOR 12 TO 107 MINUTES', 16.3, 18.3, 'r', lambda t: (106, 660)),
    ('THE TOAD THROWS UP', 'THE BEETLE WALKS AWAY', 20.05, 21.5, 'l', lambda t: (322 + 126 * lin(19.92, 20.42, t), 588 + 64 * lin(19.92, 20.42, t) - 190 * lin(19.92, 20.42, t) * (1 - lin(19.92, 20.42, t)))),
    ('BLAST PRESSURE', 'PUSHES THE VALVE SHUT', 23.5, 24.85, 'l', lambda t: (270, 486)),
    ('NEXT DROP', 'FIRES THE NEXT SHOT', 25.1, 26.7, 'l', lambda t: (270, 640)),
    ('SPRAY GUN', 'AIMS IN ALMOST ANY DIRECTION', 27.3, 29.2, 'r', lambda t: (166, 540) if t < 28.4 else (212, 582)),
    ('43 PERCENT OF TOADS', 'THREW THE BEETLE BACK UP', 30.0, 31.5, 'l', None),
    ('THOSE BEETLES', 'ALL CAME OUT ALIVE', 31.7, 33.2, 'l', None),
    ('BIGGER BEETLES', 'ESCAPED MORE OFTEN', 33.8, 35.9, 'r', lambda t: (306 + 6 * np.sin(t * 2), 484)),
]


def chips(t):
    c = lambda a, b, lo, hi: int(round(lo + (hi - lo) * lin(a, b, t)))
    if 2.1 <= t < 4.55: return ('MINUTE 1', 'ff'), None
    if 4.55 <= t < 7.95: return ('SLOW', 'slow'), '%d MILLISECONDS' % c(6.14, 7.45, 0, 4)
    if 7.95 <= t < 15.85: return ('MINUTE 1', 'ff'), None
    if 15.85 <= t < 21.6: return ('MINUTE %d' % c(15.9, 19, 1, 44), 'ff'), None
    if 21.6 <= t < 22.65: return ('REWIND', 'rew'), None
    if 22.65 <= t < 26.9: return ('SLOW', 'slow'), '%d MILLISECONDS' % c(23.45, 26.7, 0, 8)
    if 26.9 <= t < 29.45: return ('SLOW', 'slow'), None
    if 29.45 <= t < 33.35: return ('LAB TEST', 'ff'), None
    if 33.35 <= t < 36.85: return ('LATER', 'ff'), None
    return None, None


F.chips = staticmethod(chips)
if __name__ == '__main__': sheet(sys.argv)
