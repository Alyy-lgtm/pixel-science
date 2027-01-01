"""Rabies - scenes, camera, labels. frame(t) -> 1080x1920 RGB. Times are story seconds; the film plays them at SPEED."""
from art import *
from engine import text, hud, BAYER
from micro import View, balls

SPEED, FRAMES, DUR = 1.2, 1000, 40.
_b = np.tile(BAYER, (H // 4, W // 4 + 1))[:H, :W]
RBC = np.tile(balls(3, 10, '3a0510 5c0a16 8a121f b51d2a d83a3a ff8f7c'), (1, 1, 1))[:H, :W]
LYM = np.vstack([balls(9, 34, '140a34 2a1a5c 46308a 6a52b4 8f7cd0 c4b8f4')] * 1)[:H, :W]
R = rng(77).uniform(0, 1, (400, 6))
bump = lambda t, c, w: float(np.exp(-((t - c) / w) ** 2))


def dots(a, x, y, r, c):
    x, y = int(x), int(y)
    if x + r > 0 and y + r > 0:
        a[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1] = hexc(c)


# ------------------------------------------------------------------ 1. the street
TSUNK = TEETH.copy(); TSUNK[252:, 352:] = 0                            # buried part of the canine


def put_dog(a, x, y, op, k=1.12, tilt=0., ear=0., sunk=False):
    """x,y = tip of the muzzle"""
    piv = (366, 250)
    hx, hy = 214 - piv[0], 268 - piv[1]                            # jaw hinge, relative to the pivot
    c, q = np.cos(tilt), np.sin(tilt)
    jx, jy = x + (hx * c - hy * q) * k, y + (hx * q + hy * c) * k
    paste(a, GUM, x, y, tilt, piv, k)
    paste(a, JAW, jx, jy, tilt + op, (214, 268), k)
    paste(a, TSUNK if sunk else TEETH, x, y, tilt, piv, k)
    if sunk:                                                       # skin puckers round the tooth
        m = np.hypot((X - x) / 1.5, Y - y - 2) < 11; a[m & (_b < .8)] = hexc('8a1c26')
        m = np.hypot((X - x) / 1.5, Y - y - 2) < 7; a[m] = hexc('3a0610')
        paste(a, TSUNK, x, y, tilt, piv, k)
        for i in range(7): dots(a, x - 3 + 2 * np.sin(i), y + 9 + i * 3, 1, 'c02430')
    paste(a, DOG, x, y, tilt, piv, k)
    ex, ey = 160 - piv[0], 128 - piv[1]
    paste(a, EAR, x + (ex * c - ey * q) * k, y + (ex * q + ey * c) * k, tilt + ear, (160, 128), k)


def street_scene(t):
    a = STREET.copy()
    late = t > 20
    u = t if not late else t - DUR                                 # bite clock: 0.1 is the clamp
    hit = u - .1
    jolt = 15 * np.exp(-hit * 6) * np.sin(hit * 34) if hit > 0 and not late else 0
    lift = 3 * np.sin(t * 2.2) if late else 0
    row = lambda y: (jolt + lift * .6) * np.clip((770 - y) / 420, 0, 1.3)
    sd = ((X - 430 - .2 * (Y - 850)) / 190) ** 2 + ((Y - 866) / 20) ** 2 < 1
    a[sd] *= np.where(_b[sd] < .8, .5, .75)[:, None]
    xr = False
    if not late and hit > 0:
        xr = hit < .52 or t > 1.5 or (1.2 < t and int(t * 30) % 4 < 2)
    paste(a, LEGX if xr else LEG, 0, 0, row=row)
    if xr:                                                         # a pulse of pain shoots up the nerve
        q = spline(NERVE, False)[::-1]
        for k in range(3):
            j = int((hit * 2.2 + k / 3) % 1 * (len(q) - 1))
            px, py = q[j]
            dots(a, px + row(py), py, 5, 'ffffff'); dots(a, px + row(py), py, 3, 'ffe070')
    bx = BITE[0] + row(BITE[1])
    if late and t < 39.2 or hit > .5 and not late:                   # the wound
        for dx, dy, r in ((0, 0, 8), (4, 38, 6)):
            x, y = bx + dx, BITE[1] + dy
            if late and t > 30:
                m = np.hypot((X - x) / 1.5, Y - y) < r * .6 * (1 - ss(38.2, 39.2, t)); a[m] = hexc('f7c9b0'); a[m & (Y > y + 1)] = hexc('c98468')
                continue
            m = np.hypot(X - x, (Y - y) * 1.15); wash = ss(23.2, 24.6, t) if late else 0
            a[(m < r + 8) & (_b < .7)] = hexc('d2675a')
            a[m < r + 2] = hexc('8a1c26'); a[m < r - 1] = hexc('2c040c')
            n = 0 if wash > .3 else int(26 + 34 * ss(.6, 2, t if not late else 2))
            for j in range(n):                                     # one thin trickle, not a flood
                xx = x + 3 * np.sin(j / 7 + dx) + .3 * j; a[int(y + r + j):int(y + r + j) + 1, int(xx) - 2:int(xx) + 3] = hexc('a81c28'); a[int(y + r + j), int(xx) - 1] = hexc('f0685c')
            if wash < .6:                                          # saliva left behind
                for j in range(7):
                    g = R[j + int(dx)]; dots(a, x - 14 + 30 * g[0], y - 12 + 26 * g[1], 1 + (j % 2), 'b8f070'); dots(a, x - 15 + 30 * g[0], y - 13 + 26 * g[1], 0, 'f8ffe0')
    # dog
    if u < 1.25 and not (late and t < 38.3):
        if late and t < 39.55:                                     # creeps in, growling
            g = ss(38.3, 39.3, t); x, y, op, tl = -150 + 236 * g, 404 + 3 * np.sin(t * 50) * g, .12 + .1 * g + .02 * np.sin(t * 60), .05
        elif u < .1:
            g = ss(-.45, .1, u); x, y, op, tl = 86 + 204 * g ** 1.5, 404 - 34 * np.sin(g * 3.14), .2 + .5 * ss(-.45, -.12, u) - .9 * ss(.0, .1, u), .05 - .27 * ss(-.45, -.1, u) + .22 * ss(.0, .1, u)
        else:                                                      # clamp, shake, let go
            g = ss(.62, 1.15, u); x = 290 + 7 * np.sin(hit * 40) * np.exp(-hit * 3) + row(402) - 430 * g; y, op, tl = 404 + 16 * g, -.2 + .62 * bump(u, .78, .16), .06 * np.sin(hit * 38) * np.exp(-hit * 3)
        put_dog(a, x, y, op, tilt=tl, sunk=0 < hit < .55, ear=-.25 * (hit > -.3) + .12 * np.sin(t * 30) * (0 < hit < .6))
        if -.35 < u < 1.1:                                         # spit strings and drops
            for i in range(16):
                g = R[i]; v = (u * 2.2 + g[0]) % 1
                dots(a, x - 30 + 60 * g[1] + 50 * v * (g[2] - .3), y + 20 + 120 * v * v, 1 + (i % 3 == 0), ('e8fbff', 'b8f070')[i % 2])
    if 0 < hit < .24 and not late:                                 # impact burst
        for i in range(20):
            an = i * .3142 + .1; r0, r1 = 50 + 900 * hit, 110 + (i % 3) * 40 + 1000 * hit
            for r_ in np.arange(r0, r1, 3):
                dots(a, BITE[0] + np.cos(an) * r_, BITE[1] + np.sin(an) * r_, 2 if i % 2 else 1, 'fff8e0' if i % 2 else 'ffd45e')
    if 22.7 < t < 25.3:                                            # soap and running water
        g = ss(22.75, 23.05, t) * (1 - ss(25.1, 25.3, t))
        x0 = 120 + (X[0, 0]); end = 395
        cx = 182 + 103 * (np.clip(Y - 190, 0, 999) / 212) ** .8 + 3 * np.sin(Y / 15 - t * 30)
        m = (np.abs(X - cx) < 15 + 3 * np.sin(Y / 9 - t * 40)) & (Y < 196 + 209 * ss(22.72, 22.95, t)) & (Y > 190) & (X < bx + 8)
        v = .55 + .3 * np.sin((X - cx) / 4 + Y / 40 - t * 22) + .1 * np.sin(Y / 6 - t * 50)
        c = tone(np.clip(v, 0, .99), pal('3a8ac0 6ab8dc a4e0f0 e4fbff ffffff'), .5)
        a[m] = c[m] * .78 + a[m] * .22
        for st in (-16, 2, 20):                                    # runs down the calf
            cx2 = bx + 8 + st + 7 * np.sin(Y / 34 + st) + 3 * np.sin(Y / 11 - t * 16)
            m = (np.abs(X - cx2) < 6 + 2 * np.sin(Y / 13 - t * 20)) & (Y > 400) & (Y < 400 + 360 * ss(22.9, 23.4, t))
            a[m] = c[m] * .6 + a[m] * .4
        for i in range(70):                                        # splash
            q = R[i]; v = (t * (1.6 + q[0]) + q[1]) % 1; an = -2.9 + 2.6 * q[2]
            dots(a, bx + np.cos(an) * 150 * v * q[3], 400 + np.sin(an) * 130 * v * q[3] + 230 * v * v, 1 + (i % 4 == 0), ('ffffff', 'a4e0f0', 'c8f09a' if t < 24 else '6ab8dc')[i % 3])
        paste(a, HOSE, 186 - 260 * (1 - g), 186 + 2 * np.sin(t * 9), .72, (196, 70), .95)
        f = ss(23.1, 24.3, t) * (1 - .55 * ss(24.5, 25.2, t))
        for i in range(int(90 * f)):                               # foam
            q = R[i + 90]; slide = (t * .25 * q[4]) % 1 * 90
            x, y, r = bx + 14 + (q[0] - .45) * 78, 398 + (q[1] - .42) * 120 + slide, (4 + 11 * q[2]) * (1 + .1 * np.sin(t * 9 + i))
            y0, y1, x0_, x1 = int(y - r - 1), int(y + r + 2), int(x - r - 1), int(x + r + 2)
            d = np.hypot(X[y0:y1, x0_:x1] - x, Y[y0:y1, x0_:x1] - y); z = a[y0:y1, x0_:x1]
            z[d < r] = hexc('ffffff'); z[(d < r) & (d > r - 1.6)] = hexc('a8cfe4')
            k = (d < r - 1.6) & (Y[y0:y1, x0_:x1] > y + r * .25); z[k] = hexc('dcecf8')
    if 1.0 < t < 1.9 or 36.6 < t < 37.6:                           # target brackets
        g = 1 - ss(1.0, 1.2, t) if t < 3 else 1 - ss(36.6, 36.8, t); h = 46 + 60 * g; cx, cy = bx + 8, BITE[1] + 16
        for sx in (-1, 1):
            for sy in (-1, 1):
                for w, c in ((3, '10161c'), (1, 'e8fbff')):
                    for j in range(0, 20):
                        dots(a, cx + sx * (h - j), cy + sy * h, w // 2, c); dots(a, cx + sx * h, cy + sy * (h - j), w // 2, c)
    return a


# ------------------------------------------------------------------ 2. inside the skin
CXT = 210                                                          # tooth column


def tip(t):
    """depth of the tooth (or the needle) tip"""
    if t < 20:
        return 130 + 212 * ss(2.05, 2.9, t) + 383 * ss(2.85, 4.2, t) ** 1.2 - 900 * ss(4.9, 5.7, t)
    return 200 + 114 * ss(25.95, 26.2, t) + 386 * ss(26.18, 26.6, t) - 800 * ss(27.55, 28.1, t)


def half(h):
    return 62 * np.clip(h / 430, 0, 1) ** .68


def skin_scene(t):
    needle, war = 25 < t < 28.2, t > 30
    ty = tip(t) if t < 28 else -500
    deep = 725 if not needle else 0
    dx = X - CXT - (18 * (np.clip(ty - Y, 0, 500) / 430) ** 2 if not needle else 0)
    hh = ty - Y
    if needle:
        tw = np.where(hh > 0, np.minimum(hh * .5, 9.5), 0)
    else:
        tw = np.where(hh > 0, half(np.maximum(hh, 0)), 0)
    hole = np.zeros((H, W))
    opened = heal = 0
    if not needle:                                                 # the wound stays open, then knits shut
        reach = max(ty, 725 * (t > 4.2)) if t < 28 else 725
        heal = ss(6.8, 9.2, t) if t < 28 else 1
        opened = .42 * (1 - .68 * heal) if t < 28 else .13 * (1 - ss(30.6, 33, t))
        hole = half(np.maximum(reach - Y, 0)) * (opened if (t > 4.2 or t > 28) else 0)
    w = np.maximum(tw, hole) * (Y > SURF - 40)
    w = gf(w, (4, 0))
    sg = np.where(dx < 0, -1, 1)
    ad = np.abs(dx)
    sx = X + 30 - sg * w * np.exp(-np.maximum(ad - w, 0) / 95)
    lim, wd = (340, 62) if not needle else (313, 24)               # skin follows the point, then gives way
    dent = np.exp(-(dx / wd) ** 2) * (max(ty - SURF + 3, 0) if ty < lim else (lim - SURF + 3) * np.exp(-(ty - lim) / 45)) * (t < 4.9 or needle and t < 27.5)
    p = t - 2.9 if t < 20 else t - 26.2
    wave = 7 * np.exp(-p * 3) * np.sin(np.hypot(dx, Y - 400) / 17 - p * 30) if p > 0 and p < 1.5 else 0
    puff = 12 * np.exp(-np.maximum(ad - w, 0) / 60) * (w > 1) * np.clip((420 - Y) / 120, 0, 1)
    sy = Y + 40 + puff - dent * np.clip((620 - Y) / 300, 0, 1) + wave + 1.6 * np.sin(X / 37 + t * 2.6)
    a = SKINT[np.clip(sy, 0, SH - 1).astype(int), np.clip(sx + wave, 0, W + 199).astype(int)]
    air = sy - 40 < SURF + 5 * np.sin((sx) / 53) * .8
    a[air] = np.where((Y % 48 < 24)[..., None], hexc('0a1418'), hexc('0d1b21'))[air]
    if t > 28 or not needle:
        nn = np.zeros((H, W, 4)); paste(nn, NRV, 0, 0, row=lambda y: 2 * np.sin(y / 30 + t * 2)); k = (nn[..., 3] > 0) & ~air & (ad > w)
        a[k] = nn[k][:, :3]
    ins = (ad < w) & ~air
    rim = (ad < w + 4) & (ad >= w) & ~air & (w > 1); a[rim] = hexc('4a0a18')
    if not needle:
        fill = ins & (Y > SURF + 14 - 20 * ss(4.9, 6.2, t))
        sh = np.clip(1.15 - (ad / np.maximum(w, 1)) ** 2 * .6, .5, 1.1)[..., None]
        bl = RBC[(Y - t * 40).astype(int) % 800, X.astype(int)] * sh
        a[ins] = hexc('1c0309'); a[fill] = bl[fill]
        new = fill & (_b < heal * 1.02); a[new] = tone(np.clip(.55 + .12 * n3 + .1 * n2, 0, .99), pal('8a3a50 b0586a d88a8e f0b8ae'), .5)[new]      # clot turns into new tissue
        cap = ins & (Y > SURF - 4) & (Y < SURF + 22) & (_b < heal * 1.02); a[cap] = tone(np.clip(.5 + .2 * n3, 0, .99), pal('3a1410 6a2a1c 9a4a2c'), .5)[cap]
    # the thing going in
    m = (ad < tw) & (hh > 0)
    if m.any():
        u = np.clip(dx / np.maximum(tw, 1), -1, 1)
        if needle:
            v = .62 - .45 * np.abs(u - .35) + .05 * np.sin(Y)
            c = tone(np.clip(v, 0, .99), pal('1c2a3a 4a6278 8aa4b8 ccdde6 ffffff'), .3)
            k = m & (hh < 30) & (dx > -hh * .25) & (dx < 4); c[k] = hexc('1c2a3a')
            a[m] = c[m]; a[m & (tw - ad < 1.5)] = hexc('101a26')
            k = m & (np.abs(dx) < 3) & (hh > 30); a[k] = hexc('8af0e0' if int(t * 20) % 2 else 'd8fff4')
        else:
            v = .74 - .5 * (u - .3) ** 2 + .035 * n2 - .0009 * np.maximum(hh - 260, 0) + .04 * np.sin(hh / 9)
            c = tone(np.clip(v, 0, .99), pal('5a3c28 94704a c8a874 ead4a4 fbf0d0 ffffff'), .5)
            k = m & (np.abs(u + .15 - .1 * np.sin(Y / 30)) < .03) & (hh > 90); c[k] = hexc('b08c5c')
            a[m] = c[m]; a[m & (tw - ad < 2.4)] = hexc('3a2014')
            a[m & (np.abs(u - .48) < .07) & (hh > 46)] = hexc('ffffff')
            k = m & (hh > 380 + 14 * np.cos(u * 2.4)); gum = tone(np.clip(.7 - .4 * np.abs(u - .2) + .05 * n2, 0, .99), pal('4a0f1c 8f2434 c8505a f09090'), .4); a[k] = gum[k]
            for i in range(9):                                     # saliva film sliding down the tooth
                g = R[i]; f = (t * .6 + g[0]) % 1; h_ = 360 * (1 - f) + 12; yy = ty - h_; xx = CXT + 18 * (h_ / 430) ** 2 + half(h_) * (g[1] * 1.5 - .75)
                for j in range(int(26 + 30 * g[2])):
                    dots(a, xx + 1.5 * np.sin(j / 6), yy - j, 2 if j < 9 else 1, 'd6f59a')
                dots(a, xx - 1, yy - 3, 0, 'ffffff')
                paste(a, MINI, xx, yy - 12, 1.57 + .3 * np.sin(t * 5 + i), (13, 8), .8)
    if 0 < t - 2.9 < 1.5:                                          # cells burst from the breach
        p = t - 2.9
        for i in range(22):                                        # a few drops fly, above the skin only
            g = R[i + 40]; sd = -1 if g[0] < .5 else 1
            x, y = CXT + sd * (16 + 120 * p * g[1]), SURF + 4 - 170 * p * g[2] + 260 * p * p
            if y < SURF: dots(a, x, y, 1, ('d83a3a', 'f4695a', 'a8f070')[i % 3]); dots(a, x, y - 1, 0, 'ffe0d8')
    # viruses
    if 4.0 < t < 11.6:
        for i in range(64):
            g = R[i + 120]; s0 = 4.1 + 2.0 * g[0]
            if t < s0: continue
            f = ss(s0, s0 + 1.3, t); h_ = ss(6.6 + g[1], 9.0 + g[1], t)
            x0, y0 = CXT + (g[2] - .5) * 22, 420 + 290 * f * (.35 + .65 * g[3])
            x1, y1 = 300 + 190 * g[4], 640 + 210 * g[5]
            x, y = x0 + (x1 - x0) * h_ + 9 * np.sin(t * 2.3 + i), y0 + (y1 - y0) * h_ + 8 * np.cos(t * 2.7 + i * 2)
            e = ss(9.5 + .9 * g[0], 10.5 + .9 * g[0], t)           # drawn into the nerve ending
            x, y = x + (BULB[0] + 8 - x) * e, y + (BULB[1] - y) * e
            if e < .97 and ss(s0, s0 + .1, t) > 0:
                paste(a, MINI, x, y, np.arctan2(y1 - y0, x1 - x0) * h_ + 1.5 * (1 - h_) + .5 * np.sin(t * 2 + i), (13, 8))
        if 9.3 < t:
            k = (np.hypot(X - BULB[0], Y - BULB[1]) < 34 + 5 * np.sin(t * 14)) & (_b < .5 * ss(9.4, 11.3, t)); a[k] = hexc('9be84a')
            for i in range(5):                                     # swallowed viruses climb
                f = (t * .9 + i / 5) % 1 * ss(10.2, 10.6, t); q = spline([BULB, (440, 712), (486, 660), (530, 590), (600, 540)], False); j = int(f * (len(q) - 1))
                if t > 10.2: paste(a, MINI, *q[j], -.9, (13, 8))
    if 26.6 < t < 28.2:                                            # vaccine leaves the needle
        for i in range(90):
            g = R[i]; f = ss(26.6 + g[0] * .6, 27.5 + g[0] * .6, t)
            if f <= 0: continue
            an = g[1] * 6.283; r_ = 190 * f * (.3 + .7 * g[2]); x, y = CXT + np.cos(an) * r_ * 1.15, 700 + np.sin(an) * r_ * .8 + 4 * np.sin(t * 5 + i)
            if i % 3 == 0: paste(a, MDEAD, x, y, an + t, (13, 8))
            else: paste(a, DROP, x, y, 0, (4, 4), .6 + .5 * g[3])
    if war:                                                        # antibodies reach the wound first
        for i in range(26):
            g = R[i + 120]; x, y = 195 + 150 * g[4] + 7 * np.sin(t * 3 + i), 600 + 210 * g[5] + 6 * np.cos(t * 2.6 + i)
            c = ss(31.0 + 1.1 * g[0], 31.35 + 1.1 * g[0], t); gone = ss(32.5 + .7 * g[1], 32.9 + .7 * g[1], t)
            if gone >= 1: continue
            an = g[2] * 6 + t * (1 - c) * 2
            paste(a, MDEAD if c > .9 else MINI, x, y, an, (13, 8), 1.25 * (1 - gone))
            for j in range(4):
                b_ = an + j * 1.57 + .4; far = 260 * (1 - ss(30.3 + .9 * g[0] + .08 * j, 31.2 + 1.1 * g[0] + .06 * j, t)); r_ = 13 + far
                if gone < .5: paste(a, ANTI, x + np.cos(b_) * r_, y + np.sin(b_) * r_, b_ - 1.571, (20, 6), .5)
            if 0 < t - (31.35 + 1.1 * g[0]) < .2:
                rr = 16 + 130 * (t - 31.35 - 1.1 * g[0]); k = np.abs(np.hypot(X - x, Y - y) - rr) < 1.8; a[k] = hexc('d8fbff')
        v = View(a, 0, 0)
        for i, (x, y) in enumerate(((150, 690), (330, 850), (468, 800))):
            e = 1 - ss(31.5 + i * .2, 32.5 + i * .2, t); x += (-300 if i == 0 else 260) * e + 16 * np.sin(t * 2 + i)
            v.blob(x, y + 9 * np.cos(t * 3 + i), 40, '3f1c04 a5560f d47c1c f0a035 ffc95c ffeaa0', t * 1.6, i * 2, .15, 1, 1.1, .92, t * .6 + i, gran=1)
    return a


# ------------------------------------------------------------------ 2b. the shot
def arm_scene(t):
    a = CLINIC.copy()
    g = ss(25.15, 25.75, t); push = ss(25.75, 26.1, t)
    x = JAB[0] - 120 * (1 - g ** 1.6) + 3 * np.sin(t * 7) * (1 - g) + 34 * push
    if t > 25.75:                                                  # needle disappears under the skin
        s = SYR.copy(); s[:, max(395 - int(x - JAB[0]), 300):] = 0
    else:
        s = SYR
    m = np.hypot((X - JAB[0] - 4) * 1.4, Y - JAB[1]) < 20 * ss(25.7, 25.8, t); a[m & (_b < .45)] = hexc('e8907a')
    paste(a, s, x, JAB[1] + 2 * np.sin(t * 5) * (1 - g), 0, (395, 70))
    return a


# ------------------------------------------------------------------ 3. inside the nerve
def axon_scene(t):
    p = t - 11.4
    s = 300 * p + 330 * ss(0, 2.2, p) * p
    a = AXON[(Y - s).astype(int) % H, X.astype(int)].copy()
    for i in range(7):                                             # cell power plants drift past
        g = R[i + 30]; y = (g[0] * 1500 + s * (.9 + .25 * g[1])) % 1300 - 150
        paste(a, MITO, (224, 318)[i % 2] + 8 * np.sin(i), y, 1.57 + .4 * (g[2] - .5), (60, 35), .62)
    for i in range(26):                                            # speed streaks
        g = R[i + 60]; y = (g[0] * 1200 + s * 1.9) % 1200 - 100; x = 142 + 256 * g[1]
        a[int(max(y, 0)):int(max(y + 30 + 60 * g[2], 0)), int(x):int(x) + 2] = hexc('a8e0ff' if i % 3 else 'ffffff')
    pack = [(270, 470, .95)] + [((178, 362, 270, 178, 362, 270)[i % 6], 640 + i * 62 + 26 * np.sin(t * 2 + i), .55) for i in range(6)] + [(178, 330 + 30 * np.sin(t * 1.3), .6), (362, 260 + 40 * np.sin(t * 1.1 + 2), .6)]
    for i, (x, y, k) in reversed(list(enumerate(pack))):
        st = t * 17 + i
        y += 5 * np.sin(st) * k
        r_ = 54 * k                                                # bubble that carries the virus
        ox = x + 30 * k
        d = np.hypot(X - ox, (Y - y) * .9)
        for f, sg in ((st, -1), (st + 3.14, 1)):                   # two walking feet on the track
            fy = y + 56 * k + 17 * k * np.sin(f); fx = x
            for j in np.linspace(0, 1, 14): dots(a, ox + (fx - ox) * j + 6 * k * np.sin(j * 3.1) * sg, y + 30 * k + (fy - y - 30 * k) * j, max(int(3 * k), 1), 'ffb43c' if sg > 0 else 'e07a1c')
            dots(a, fx, fy, int(7 * k), '5a2a08'); dots(a, fx, fy, int(5 * k), 'ffd070')
        m = d < r_
        a[m] = a[m] * .45 + hexc('b8f0ff') * .25
        a[m & (d > r_ - 3)] = hexc('c8f6ff'); a[(d >= r_) & (d < r_ + 2)] = hexc('0a2040')
        paste(a, VIR, ox, y, -1.571 + .06 * np.sin(st), (52, 32), 1.05 * k)
        k2 = (np.hypot(X - ox + r_ * .45, Y - y + r_ * .55) < 6 * k); a[k2] = 255
    return a


# ------------------------------------------------------------------ 4. whole body
def climb(t): return ss(15.35, 18.3, t) * .97 if t < 20 else 0


def body_scene(t):
    a = BODY.copy()
    n = len(PATH)
    if t < 20:
        f = climb(t); j = int(f * (n - 1))
        for i in range(0, j, 1):
            x, y = PATH[i]; r_ = 3 + (np.sin(i * .8 - t * 20) > .3) * 2; dots(a, x, y, r_ + 1, '1f6a24')
        for i in range(0, j, 1):
            x, y = PATH[i]; r_ = 2 + (np.sin(i * .8 - t * 20) > .3) * 2; dots(a, x, y, r_, 'a8f04a')
        hx, hy = PATH[j]; d = np.hypot(X - hx, Y - hy)
        k = (d < 30 + 5 * np.sin(t * 20)) & (_b < .75 - d / 46); a[k] = hexc('e4ff90'); a[d < 7] = 255
        k = np.abs(d - (t * 1.8 % 1) * 70) < 1.5; a[k] = hexc('a8f04a')
    else:
        for i in range(3):                                         # healthy signals run both ways
            j = int((t * .9 + i / 3) % 1 * (n - 1)); x, y = PATH[j]; dots(a, x, y, 6, 'ffb43c'); dots(a, x, y, 4, 'fffbe0')
        d = np.hypot(X - 270, Y - 104); k = (np.abs(d - 44 - 60 * ((t * .9) % 1)) < 1.8) & (_b < 1 - (t * .9) % 1); a[k] = hexc('8ff0f0')
        d = np.hypot(X - 330, Y - 772); g = ss(33.7, 34.0, t)      # shield over the bite
        k = (d < 26 * g); a[k] = a[k] * .6 + hexc('3ad8c8') * .4; a[np.abs(d - 26 * g) < 1.6] = hexc('d8fff4')
    return a


# ------------------------------------------------------------------ 5. brain
def brain_scene(t):
    a = HEAD.copy()
    f = ss(18.3, 21.2, t)
    lim = f * 1.25
    inf = BRAINM & (BORD < lim)
    c = a[inf]; a[inf] = np.stack([c[:, 0] * .66, c[:, 1] * .62, c[:, 2] * .86], 1)           # sick tissue loses its colour
    glow = np.sin(BORD * 42 - t * 13) > .35
    k = WIRE & inf; a[k] = hexc('5fae2c'); a[k & glow] = hexc('e0ff8a')
    k = SOMA & inf; a[k] = hexc('a8e84a'); a[k & glow] = hexc('ffffe0')
    k = BRAINM & (BORD > lim - .02) & (BORD < lim + .006) & (_b < .6); a[k] = hexc('e4ff90')
    st = CORE & ~BRAINM & (Y > 960 - 700 * ss(18.1, 18.9, t)); a[st] = hexc('5fae2c'); a[st & (np.sin(Y / 14 + 1.4 * np.sin(X / 4) + t * 22) > .5)] = hexc('d0ff7a')
    r = rng(6)
    pts = [(r.uniform(104, 386), r.uniform(214, 510)) for _ in range(70)]
    for i, (x, y) in enumerate(pts):
        if not BRAINM[int(y), int(x)]: continue
        b = BORD[int(y), int(x)]
        if b < lim:
            if i % 2: paste(a, MINI, x + 4 * np.sin(t * 4 + i), y + 4 * np.cos(t * 5 + i), i + t * .8, (13, 8), 1.1 * min((lim - b) * 8, 1))
        elif int(t * 9 + i) % 5 == 0:                              # healthy sparks still firing
            dots(a, x, y, 3, 'ffe070'); dots(a, x, y, 1, 'ffffff')
    for i in range(8):
        y = 980 - ((t * 1.3 + i / 8) % 1) * 560; paste(a, MINI, 240 + 7 * np.sin(y / 30), y, -1.571, (13, 8), 1.1)
    if t > 20.4:                                                   # alarm
        k = _b < .7 * max(np.sin((t - 20.4) * 11), 0) * np.clip((np.hypot((X - 250) / 142, (Y - 355) / 253) - .85) * 2, 0, 1); a[k] = hexc('d02838')
    return a


# ------------------------------------------------------------------ 6. antibody factory
def factory(t):
    a = LYM[((Y + 6 * np.sin(X / 50 + t * 2)).astype(int)) % 900, X.astype(int)] * .55
    v = View(a, 0, 0)
    cells = [(270, 560, 92), (96, 360, 58), (450, 350, 62), (110, 790, 62), (440, 800, 66)]
    for i in range(150):
        g = R[i]; src = cells[i % 5]; f = (t * (.55 + .3 * g[0]) + g[1]) % 1
        if t < 28.2 + .7 * (1 - g[2]) * (i % 5 > 0) + f * .6: continue
        an = g[3] * 6.283; r_ = src[2] * .8 + 400 * f
        paste(a, ANTI, src[0] + np.cos(an) * r_, src[1] + np.sin(an) * r_, an + 1.571 + .3 * np.sin(t * 5 + i), (20, 22), .9 + .7 * f)
    for i, (x, y, r_) in enumerate(cells):
        pop = 1 + .07 * np.sin(t * 15.1 + i)                       # throbs on the beat
        g = ss(27.8 + i * .1, 28.1 + i * .1, t)
        v.blob(x + 5 * np.sin(t * 3 + i), y, r_ * pop * g, '081a4a 1c4a9a 2f7ad0 58aaf0 9ad8ff e8fbff', t, i * 2, .035, 1, 1, 1, .2 * np.sin(t + i), ncol='2a1060 5a30a8 b08af0', gran=1)
    return a


# ------------------------------------------------------------------ camera: time, x, y, zoom, per shot
SHOTS = [
    (0, street_scene, [(0, 270, 480, 1), (.1, 270, 480, 1), (.17, 285, 430, 1.35), (.55, 275, 450, 1.1), (1.1, 290, 430, 1.35), (1.5, 292, 418, 1.7), (2.1, 290, 404, 4.5)]),
    (2.05, skin_scene, [(2.05, 250, 330, 1.25), (2.85, 225, 340, 1.5), (3.1, 225, 400, 1.3), (4.2, 225, 600, 1.75), (4.9, 220, 560, 1.5), (5.3, 225, 520, 1.35), (6.6, 225, 660, 2.6), (7.2, 250, 660, 1.5), (8.9, 330, 700, 1.75), (9.5, 385, 735, 2.3), (11.3, 410, 745, 3.4), (11.5, 440, 720, 6)]),
    (11.4, axon_scene, [(11.4, 285, 470, 2.6), (12.0, 270, 500, 1.1), (13.3, 285, 480, 1.35), (13.8, 290, 470, 1.9), (15.0, 280, 500, 1.15), (15.4, 285, 430, 2.4)]),
    (15.3, body_scene, [(15.3, 325, 770, 4), (15.9, 318, 700, 2.4), (16.9, 285, 440, 2.3), (17.7, 270, 260, 2.3), (18.35, 270, 110, 4.6)]),
    (18.3, brain_scene, [(18.3, 245, 620, 2.2), (19.0, 250, 430, 1.35), (20.3, 250, 360, 1.5), (21.3, 250, 350, 1.9), (21.7, 250, 360, 2.1)]),
    (22.65, street_scene, [(22.65, 270, 480, 1), (23.1, 262, 400, 1.3), (24.5, 262, 365, 1.6), (25.3, 262, 360, 1.85)]),
    (25.2, arm_scene, [(25.2, 270, 440, 1.02), (25.75, 265, 420, 1.35), (26.2, 285, 402, 3.2)]),
    (26.05, skin_scene, [(26.05, 215, 340, 1.6), (26.25, 215, 360, 1.5), (26.65, 215, 640, 1.6), (27.9, 215, 690, 2.2), (28.1, 215, 690, 3)]),
    (27.9, factory, [(27.9, 270, 560, 3), (28.4, 270, 540, 1.2), (29.3, 270, 560, 1.45), (30.1, 270, 540, 1.1), (30.4, 270, 560, 2.2)]),
    (30.3, skin_scene, [(30.3, 290, 700, 1.25), (31.0, 285, 700, 1.7), (32.5, 285, 710, 2.0), (33.3, 340, 720, 1.7), (33.7, 400, 745, 3)]),
    (33.6, body_scene, [(33.6, 328, 760, 3.2), (34.1, 320, 720, 2.1), (35.1, 272, 250, 2.0), (35.8, 270, 180, 2.5), (36.2, 270, 150, 3)]),
    (36.1, street_scene, [(36.1, 290, 430, 2.2), (36.7, 295, 425, 1.7), (37.8, 290, 430, 1.55), (38.6, 270, 480, 1.08), (39.3, 272, 478, 1.05), (39.9, 270, 480, 1), (41, 270, 480, 1)]),
]


def cam(K, t):
    k = np.array(K, float)
    i = int(np.clip(np.searchsorted(k[:, 0], t, 'right') - 1, 0, len(k) - 2))
    u = np.clip((t - k[i, 0]) / (k[i + 1, 0] - k[i, 0]), 0, 1)
    u = .45 * u + .55 * u * u * (3 - 2 * u)
    x, y = k[i, 1:3] + (k[i + 1, 1:3] - k[i, 1:3]) * u
    z = np.exp(np.log(k[i, 3]) * (1 - u) + np.log(k[i + 1, 3]) * u)
    for t0, amp in ((.1, 15), (2.9, 9), (25.75, 6), (26.2, 6)):               # hits kick the camera
        if t0 <= t < t0 + .6:
            j = amp * np.exp(-(t - t0) * 8); x += j * np.sin(t * 92); y += j * np.cos(t * 79)
    vw, vh = W / z, H / z
    return float(np.clip(x - vw / 2, 0, W - vw)), float(np.clip(y - vh / 2, 0, H - vh)), vw, vh


def shoot(i, t):
    _, f, K = SHOTS[i]
    x0, y0, vw, vh = cam(K, t)
    xs, ys = (x0 + (np.arange(1080) + .5) * vw / 1080).astype(int), (y0 + (np.arange(1920) + .5) * vh / 1920).astype(int)
    a = f(t)[ys][:, xs]
    return a if f is street_scene else a * FOCUS


_yy, _xx = np.mgrid[0:480, 0:270]
_d = np.hypot((_xx - 135) / 150, (_yy - 262) / 235)
FOCUS = np.repeat(np.repeat((1 - .11 * np.floor(np.clip((_d - .66) * 5, 0, 3) + np.tile(BAYER, (120, 68))[:480, :270])).clip(.55, 1), 4, 0), 4, 1)[..., None]
CUTS = [s[0] for s in SHOTS]
WIPE = .14


def raw(t):
    i = int(np.searchsorted(CUTS, t, 'right') - 1)
    a = np.array(shoot(i, t), float)
    if i and i != 5 and t < CUTS[i] + WIPE:
        h = int(960 * (t - CUTS[i]) / WIPE)
        b = np.array(shoot(i - 1, t), float)
        b[960 - h:960 + h] = a[960 - h:960 + h]
        for y in (960 - h, 960 + h): b[max(y - 8, 0):y + 8] = hexc('8ff0f0')
        a = b
    return a


LABELS = [  # title, meaning, start, end, side, target in the scene
    ('RABIES FROM DOGS', 'UP TO 99 PERCENT OF HUMAN CASES', .5, 1.95, 'r', lambda t: (BITE[0], BITE[1])),
    ('CANINE TOOTH', 'CARRIES INFECTED SALIVA', 2.45, 4.3, 'r', lambda t: (CXT + 20, tip(t) - 110)),
    ('RABIES VIRUS', 'LIVES IN THE SALIVA', 5.1, 6.85, 'r', lambda t: (CXT + 2, 640)),
    ('NO SYMPTOMS YET', 'THIS CAN LAST 1 TO 3 MONTHS', 7.2, 9.0, 'l', lambda t: (290, 690)),
    ('NERVE ENDING', 'THE VIRUS SLIPS INSIDE', 9.6, 11.3, 'l', lambda t: BULB),
    ('NERVE', 'A HIGHWAY TO THE BRAIN', 11.75, 13.4, 'r', lambda t: (362, 420)),
    ('RABIES VIRUS', 'MOVES 5 TO 10 CM A DAY', 13.65, 15.2, 'l', lambda t: (298, 470)),
    ('SPINAL CORD', 'THE LAST STOP BEFORE THE BRAIN', 16.5, 18.15, 'r', lambda t: (270, 330)),
    ('BRAIN', 'AFTER SYMPTOMS NEARLY ALWAYS FATAL', 18.9, 21.4, 'r', lambda t: (300, 300)),
    ('WASH IT NOW', 'SOAP AND WATER FOR 15 MINUTES', 23.1, 25.0, 'r', lambda t: (BITE[0] + 30, BITE[1] + 30)),
    ('VACCINE', 'GET IT BEFORE SYMPTOMS START', 25.45, 27.6, 'r', lambda t: JAB if t < 26.05 else (CXT + 6, min(tip(t) - 30, 670))),
    ('PLASMA CELL', 'POURS OUT ANTIBODIES', 28.4, 30.15, 'l', lambda t: (320, 590)),
    ('VIRUS CAUGHT', 'ANTIBODIES LOCK IT DOWN', 31.0, 32.9, 'l', lambda t: (195 + 150 * R[124][4], 600 + 210 * R[124][5])),
    ('BRAIN SAFE', 'RABIES STOPPED IN TIME', 34.5, 36.0, 'r', lambda t: (284, 110)),
    ('ANY ANIMAL BITE', 'SEE A DOCTOR THE SAME DAY', 36.7, 38.5, 'r', lambda t: (BITE[0] + 8, BITE[1] + 8)),
]


def chips(t):
    c = lambda a, b, lo, hi: int(round(lo + (hi - lo) * lin(a, b, t)))
    if 2.1 <= t < 4.9: return ('SLOW', 'slow'), None
    if 4.9 <= t < 6.9: return ('DAY 1', 'ff'), '110 CM TO BRAIN'
    if 6.9 <= t < 11.4: return ('DAY %d' % c(6.9, 11.3, 1, 30), 'ff'), '110 CM TO BRAIN'
    if 11.4 <= t < 18.3:
        cm = c(11.4, 15.3, 110, 90) if t < 15.3 else int(round(90 * (1 - climb(t) / .97)))
        return ('DAY %d' % int(round(30 + (110 - cm) / 7)), 'ff'), '%d CM TO BRAIN' % cm
    if 18.3 <= t < 21.6: return ('DAY %d' % c(18.3, 21.3, 46, 60), 'ff'), None
    if 21.6 <= t < 22.65: return ('REWIND', 'rew'), None
    if 22.65 <= t < 25.2: return ('MINUTE %d' % c(22.9, 25.1, 1, 15), 'ff'), None
    if 25.2 <= t < 27.9: return ('SAME DAY', 'ff'), None
    if 27.9 <= t < 33.6: return ('DAY %d' % c(27.9, 33.2, 3, 21), 'ff'), None
    if 33.6 <= t < 38.5: return ('WEEKS LATER', 'ff'), None
    return None, None


def overlay(img, t):
    o = np.full((480, 270, 3), -1.)
    h, far = chips(t)
    if h: hud(o, h[0], h[1], t)
    if far:
        w = len(far) * 6 + 8; x = 262 - w
        o[32:49, x:262] = hexc('060b10'); o[32, x:262] = o[48, x:262] = hexc('5a8a1c'); o[32:49, x] = o[32:49, 261] = hexc('5a8a1c')
        text(o, x + 5, 37, far, 'b8f070')
    for s, sub, t0, t1, side, tg in LABELS:
        if not t0 <= t < t1: continue
        x0, y0, vw, vh = cam(SHOTS[int(np.searchsorted(CUTS, t, 'right') - 1)][2], t)
        tx, ty = tg(t); tx, ty = np.clip((tx - x0) * 270 / vw, 6, 263), np.clip((ty - y0) * 480 / vh, 94, 440)
        bw = max(len(s), len(sub)) * 6 + 8; bx = 8 if side == 'l' else 262 - bw
        p = ss(t0, t0 + .2, t); ax, ay = (bx + 14 if side == 'r' else bx + bw - 14), 82
        k = int(max(abs(tx - ax), abs(ty - ay)) * p) + 2
        xs, ys = np.rint(np.linspace(ax, ax + (tx - ax) * p, k)).astype(int), np.rint(np.linspace(ay, ay + (ty - ay) * p, k)).astype(int)
        for d in (-1, 1): o[ys, np.clip(xs + d, 0, 269)] = hexc('10161c')
        o[ys, xs] = 255
        if p >= 1:
            x, y = int(tx), int(ty)
            o[y - 4:y + 5, max(x - 4, 0):x + 5] = hexc('10161c'); o[y - 3:y + 4, max(x - 3, 0):x + 4] = 255; o[y - 2:y + 3, max(x - 2, 0):x + 3] = hexc('ffd45e')
        n = int((t - t0) * 46)
        o[56:83, bx:bx + bw] = hexc('060b10'); o[56, bx:bx + bw] = o[82, bx:bx + bw] = hexc('2e4450'); o[56:83, bx:bx + 2] = hexc('ffd45e')
        text(o, bx + 5, 60, s[:n]); text(o, bx + 5, 71, sub[:max(n - len(s), 0)], 'ffd45e')
    big = np.repeat(np.repeat(o[..., 0] >= 0, 4, 0), 4, 1)
    img[big] = np.repeat(np.repeat(o, 4, 0), 4, 1)[big]


def frame(t):
    if 21.6 <= t < 22.65:                                          # the whole infection runs backwards
        a = raw(21.5 - 20.0 * ss(21.6, 22.6, t) ** .9)
        g = np.random.default_rng(int(t * 30 + .5))
        for _ in range(9):
            y, h = g.integers(0, 1860), g.integers(8, 48); a[y:y + h] = np.roll(a[y:y + h], g.integers(-90, 91), 1)
        a[(np.arange(1920) // 4) % 3 == 0] *= .74
        a[..., 0] = np.roll(a[..., 0], 8, 1)
    else:
        a = raw(t)
    if .1 <= t < .14 or 2.9 <= t < 2.94:
        a = 255 - (255 - a) * .38
    overlay(a, t)
    return a.clip(0, 255).astype('uint8')


if __name__ == '__main__':
    from multiprocessing import Pool
    ts, c = [float(x) for x in sys.argv[3:]], int(sys.argv[2])
    with Pool(4) as p: fr = p.map(frame, ts, chunksize=1)
    im = Image.new('RGB', (c * 360, -(-len(ts) // c) * 640))
    for i, f in enumerate(fr): im.paste(Image.fromarray(f).resize((360, 640)), (i % c * 360, i // c * 640))
    im.save(sys.argv[1])
