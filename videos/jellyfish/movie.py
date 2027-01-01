"""Jellyfish sting - scenes, camera, labels. frame(t) -> 1080x1920 RGB. Times are story seconds; the film plays them at SPEED."""
from sea import *
from engine import text, hud, BAYER
from micro import View, balls

SPEED, FRAMES, DUR = 1.2, 1000, 40.
R = rng(77).uniform(0, 1, (400, 6))
RBC = balls(3, 10, '3a0510 5c0a16 8a121f b51d2a d83a3a ff8f7c')
bump = lambda t, c, w: float(np.exp(-((t - c) / w) ** 2))


def dots(a, x, y, r, c):
    x, y = int(x), int(y)
    if x + r >= 0 and y + r >= 0:
        a[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1] = hexc(c)


def lines(a, items):
    """(points, colour, width), all in one pass"""
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    for p, c, w in items: d.line([tuple(map(float, v)) for v in p], fill='#' + c, width=w, joint='curve')
    a[:] = np.asarray(im)


def circle(a, x, y, r, rim='ffffff', fill=None, w=1.6):
    y0, y1, x0, x1 = int(max(y - r - 2, 0)), int(y + r + 3), int(max(x - r - 2, 0)), int(x + r + 3)
    if y1 <= 0 or x1 <= 0: return
    d = np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y); z = a[y0:y1, x0:x1]
    if fill: z[d < r] = z[d < r] * .45 + hexc(fill) * .55
    z[np.abs(d - r) < w] = hexc(rim)


# ------------------------------------------------------------------ the animal
def jelly(a, cx, cy, t, tips, front=False):
    """tips: one end point per tentacle; back part (bell) and front part (tentacles) are drawn separately"""
    beat = .5 + .5 * np.sin(t * 5.2); rx, ry = 104 - 12 * beat, 92 + 12 * beat
    if not front:
        for r_, k in ((210, .10), (160, .14)):                     # glow in the water
            m = (np.hypot(X - cx, Y - cy) < r_) & (B4 < .5); a[m] = a[m] * (1 - k * 2) + hexc('ffb0f0') * k * 2
    if front:
        it = []
        for i, (ex, ey) in enumerate(tips):
            x0, y0 = cx + (i - (len(tips) - 1) / 2) * 2 * rx / (len(tips) + .5), cy + 24
            u = np.linspace(0, 1, 26); sag = 46 * np.sin(u * 3.14) * (1 if i % 2 else .5)
            x = x0 + (ex - x0) * u ** 1.5 + 9 * np.sin(u * 9 - t * 6 + i) * u * (1 - u) * 3
            y = y0 + (ey - y0) * u + sag
            p = np.c_[x, y]; it += [(p, '4a1060', 7), (p, 'd070d8', 5), (p + [-1, -1], 'ffc8f4', 2)]
        lines(a, it)
        return
    it = []
    for i in range(5):                                             # frilly arms
        u = np.linspace(0, 1, 30); x0 = cx + (i - 2) * 24
        p = np.c_[x0 + 15 * np.sin(u * 7 - t * 4 + i) * u + 14 * u * np.sin(t + i), cy + 10 + u * (190 + 26 * (i % 2))]
        it += [(p, '7a2468', 19), (p, 'f08ac0', 15), (p + np.c_[5 * np.sin(u * 40), 0 * u], 'ffd0e4', 6), (p, 'e060a8', 2)]
    lines(a, it)
    u, v = (X - cx) / rx, (Y - cy) / ry
    rim = .22 + .07 * np.cos(u * 21) + .05 * beat * (1 - u * u)
    m = (u * u + v * v < 1) & (v < rim)
    d = 1 - np.sqrt(np.clip(u * u + v * v, 0, 1))
    c = tone(np.clip(.95 - d * 1.0 + .25 * np.clip(-v, 0, 1) - .12 * u, 0, .99), pal('5a1a7a 9a3cb0 d868c8 f8a0dc ffd4f0 fffaff'), .7)
    a[m] = a[m] * .22 + c[m] * .78
    ray = m & (np.abs(np.sin(np.arctan2(u, -v + .25) * 7)) < .09) & (d > .12); a[ray] = a[ray] * .5 + hexc('ffe4f8') * .5
    for i in range(4):                                             # four rings, the mark of the animal
        gx, gy = (i - 1.5) * .36, -.34 - .16 * (i in (1, 2)); q = np.hypot((u - gx) / .16, (v - gy) / .17)
        a[m & (np.abs(q - .8) < .3)] = hexc('ff8a50'); a[m & (np.abs(q - .8) < .11)] = hexc('ffe0a0')
    e = m & ~binary_erosion(m, iterations=2); a[e] = hexc('5a1a7a')
    hi = (np.abs(np.hypot(u + .1, v + .02) - .86) < .035) & (u < -.15) & (v < -.3); a[hi] = 255


def wrap(a, t, g, broken=False, loose=0., n=4, lo=0.):
    """tentacles lying on the leg; g 0..1 how far they have wrapped, loose 0..1 lifted off one by one"""
    it = []
    for i, q in enumerate(BANDS[:n]):
        k = int(200 * np.clip(g * 1.5 - i * .12, 0, 1)); s = int(200 * lo)
        if k - s < 3: continue
        p = q[s:k].copy(); p[:, 1] += 1.5 * np.sin(np.arange(s, k) / 9 - t * 7)
        parts = [p[j:j + 34] for j in range(0, len(p), 50)] if broken else [p]
        for j, z in enumerate(parts):
            if loose * 4 > i + .3 or len(z) < 3: continue
            it += [(z, '4a1060', 9), (z, 'c060d0', 7), (z + [0, -2], 'ffc0f0', 2)]
    lines(a, it)


def welts(a, age, heal=0., rub=0.):
    """raised, beaded whip lines; age 0..1 how angry they are"""
    w = (3 + 3.5 * age) * (1 - heal)
    if w < .6: return
    bead = 1.6 * np.sin(X / 4.2 + Y / 7)
    a[MB & (WELT < w * 2.2 + 5 * rub) & (B4 < .5 * (1 - heal))] = hexc('d8584e')
    m = MB & (WELT + bead * .8 < w); a[m] = hexc('b8282e')
    m = MB & (WELT + bead < w * .62); a[m] = hexc('f0786a')
    m = MB & (WELT + bead < w * .2) & (age > .4); a[m] = hexc('ffc8b4')


def fizz(a, t, n=34, seed=0):
    for i in range(n):                                             # bubbles and drifting specks
        g = R[(i + seed) % 400]; y = (g[0] * 1100 - t * (60 + 110 * g[1])) % 1040 - 40; x = g[2] * W + 9 * np.sin(t * 3 + i)
        if i % 3: dots(a, x, (g[0] * 960 + t * 14) % 960, 0, 'd8fff4')
        else: circle(a, x, y, 3 + 6 * g[3], 'c8fff8', None, 1); dots(a, x - 2, y - 2, 1, 'ffffff')


# ------------------------------------------------------------------ 1. the sea
def sea_scene(t):
    late = t > 20; u = t - DUR if late else t; hit = u - .1
    a = OCEAN[:, np.clip(X[0] + 2 * np.sin(t), 0, W - 1).astype(int)]
    a = a[np.clip(Y + 2.5 * np.sin(X / 40 + t * 3), 0, H - 1).astype(int), X.astype(int)]
    kick = 17 * np.exp(-hit * 4) * np.sin(hit * 24) if hit > 0 and not late else 0
    sway = 5 * np.sin(u * 2.4)
    row = lambda y: (kick + sway) * np.clip((y - 60) / 500, 0, 1.4)
    drift = 0 if late else 150 * ss(.75, 1.9, u)
    near = ss(-2.9, -.25, u) if late else 1
    cx, cy = 128 - 330 * (1 - near) - drift, 236 + 10 * np.sin(t * 2.6) - .25 * drift + 90 * (1 - near)
    jelly(a, cx, cy, u, [])
    xr = not late and (0 < hit < .5 or 1.25 < t and int(t * 30) % 4 < 2)
    L = blank()
    L[:] = LEGWX if xr else LEGW
    z = L[..., :3].copy()
    if not xr:                                                     # light ripples crawl over the skin
        k = MW & (np.sin(X / 17 + 2 * np.sin(Y / 23 + t * 4) + t * 3) + np.sin(Y / 19 - t * 4) > 1.25); z[k] = np.minimum(z[k] * 1.16 + 12, 255)
        z[MW] = z[MW] * .9 + hexc('3ad0d8') * .1
    if hit > .12 and not late: welts(z, ss(.2, 2, t) * .8)
    if xr:
        q = spline(NERVE, False)[::-1]
        for k in range(4):
            px, py = q[int((hit * 2.4 + k / 4) % 1 * (len(q) - 1))]; dots(z, px, py, 5, 'ffffff'); dots(z, px, py, 3, 'ffe070')
    if u > -.02 and not (late and u < 0): wrap(z, t, ss(-.02, .34, u), broken=u > .95)
    L[..., :3] = z
    paste(a, L, 0, 0, row=row)
    # tentacles reach for the leg
    if u < .95:
        w = ss(-.5, .1, u)
        tips = []
        for i in range(9):
            hang = (cx - 90 + 24 * i + 14 * np.sin(u * 4 + i), cy + 330 + 60 * np.sin(i * 2.1) + 14 * np.cos(u * 5 + i))
            if i in (2, 4, 6, 8):
                b = BANDS[(8 - i) // 2][0]; tx, ty = b[0] + row(np.array(b[1])) - 24 * (1 - w) ** 1, b[1]
                tips.append((hang[0] + (tx - hang[0]) * (.35 + .65 * w), hang[1] + (ty - hang[1]) * (.35 + .65 * w)))
            else: tips.append(hang)
    else:
        tips = [(cx - 90 + 24 * i + 14 * np.sin(u * 4 + i), cy + 190 + 70 * np.sin(i * 2.1) + 14 * np.cos(u * 5 + i)) for i in range(9)]
    jelly(a, cx, cy, u, tips, front=True)
    if 0 < hit < .5 and not late:                                  # sparks run along every line of contact
        for i, q in enumerate(BANDS):
            for j in range(9):
                x, y = q[int((j / 9 + hit * .7) % 1 * 199)]; x += row(np.array(y)); r_ = 4 + 46 * hit * R[i * 9 + j, 0]
                for an in np.arange(0, 6.28, 1.05): dots(a, x + np.cos(an + j) * r_, y + np.sin(an + j) * r_, 1, 'fffbe0' if j % 2 else 'ffd45e')
    if 0 < hit < .22 and not late:
        for i in range(20):
            an = i * .3142 + .1
            for r_ in np.arange(60 + 900 * hit, 120 + (i % 3) * 40 + 1000 * hit, 3): dots(a, 345 + np.cos(an) * r_, 380 + np.sin(an) * r_, 2 if i % 2 else 1, 'fff8e0' if i % 2 else 'ffb0f0')
    fizz(a, u)
    if late and u < -2.7 + .9:                                     # the splash of stepping in
        f = ss(-3.6, -1.9, u)
        for i in range(90):
            g = R[i + 200]; x, y = 350 + (g[0] - .5) * 330, 60 + 800 * g[1] * (1 - f * .6) - 260 * f * g[2]
            if g[3] > f: circle(a, x, y, 4 + 12 * g[4] * (1 - f), 'f0ffff', 'd8ffff')
    return a


# ------------------------------------------------------------------ 2. the tentacle comes down on the skin
def touch_scene(t):
    gap = 120 * (1 - ss(2.05, 4.2, t))
    low = 520 - gap + 5 * np.sin(t * 3)                            # lower edge of the tentacle
    edge = low - 40 * ((X - 270) / 270) ** 2
    a = OCEAN[(Y * .5 + 260).astype(int), X.astype(int)] * .62
    sf = 560 + 10 * np.exp(-((X - 270) / 60) ** 2) * ss(3.9, 4.3, t) + 4 * np.sin(X / 47)
    k = Y > sf; yy = np.clip(Y - sf + SURF + 40, 0, SH - 1).astype(int); a[k] = SKINT[yy, X.astype(int) + 30][k]
    v = (edge - Y)
    m = v > 0
    c = FLESH[(Y + gap).astype(int) % H, (X + t * 14).astype(int) % W]
    sh = np.clip(.45 + .75 * np.clip(v / 150, 0, 1) ** .5 - .35 * np.clip((v - 260) / 260, 0, 1), .3, 1.15)[..., None]
    a[m] = (c * sh)[m]; a[m & (v < 3)] = hexc('3a0a50'); a[m & (v > 5) & (v < 8)] = hexc('ffc0f0')
    for j in range(2):
        for i in range(-1, 9):
            x = 30 + i * 62 + 31 * j - (t * 14) % 62 + 20; e = low - 40 * ((x - 270) / 270) ** 2
            paste(a, CAP, x, e - 10 - 74 * j, .05 * np.sin(t * 5 + i), (22, 54), 1.12)
    fizz(a, t, 14, 50)
    return a


# ------------------------------------------------------------------ 3. one cell, one shot
FIRE = 6.0


def shot_scene(t):
    f = t - FIRE; near = 26 * (1 - ss(4.5, 5.7, t)); ch = ss(5.7, FIRE, t) * (f < 0)
    cx, cy = 270, 268 + (3 * np.sin(t * 70) if ch else 0)
    a = FLESH[(Y * .55 + 40).astype(int), (X * .55 + 60).astype(int)] * .62
    low = 486 + 12 * np.cos(X / 86)
    sea = Y > low; a[sea] = (OCEAN[(Y * .6 + 240).astype(int), X.astype(int)] * .6)[sea]
    a[np.abs(Y - low) < 3] = hexc('2a0a3a'); a[np.abs(Y - low + 6) < 1.6] = hexc('ffc0f0')
    go = ss(0, .42, f); dep = 452 + (640 + near - 452) * ss(0, .16, f) + 300 * ss(.16, 1.5, f)      # how deep the tube has turned itself out
    sf = 628 + near + 4 * np.sin(X / 47) + (26 * np.exp(-((X - cx) / 40) ** 2) * bump(f, .15, .09) if f > 0 else 0)
    wv = 7 * np.exp(-max(f - .14, 0) * 3) * np.sin(np.hypot(X - cx, Y - 640) / 16 - f * 30) * (f > .14)
    k = Y > sf; hw = 15 * (f > .14) * np.exp(-np.abs(X - cx) / 50) * np.sign(X - cx) * np.clip((dep - Y) / 70, 0, 1)
    yy = np.clip((Y - sf + wv) / 1.9 + SURF + 42, 0, SH - 1).astype(int); xx = np.clip((X - hw) / 1.9 + 200 + wv, 0, W + 199).astype(int); a[k] = SKINT[yy, xx][k]
    # the capsule
    sw = 1 + .07 * ch - .10 * ss(0, .5, f); q = np.hypot((X - cx) / (104 * sw), (Y - cy) / (150 * sw))
    m = q < 1; val = 1.0 - q * .55 - (X - cx + Y - cy) / 900 + .03 * n2
    c = tone(np.clip(val, 0, .99), pal('4a1a62 7a3a92 b070c0 e0a8e0 fff0ff'), .6); a[m] = c[m]
    a[(q >= .93) & (q < 1)] = hexc('f4c8f0'); a[(q >= 1) & (q < 1.04)] = hexc('2a0a3a')
    if ch: k = (q > .6) & (q < 1.25) & (B4 < ch * .6 * (1.3 - q)); a[k] = hexc('fff0a0')
    it = []; left = 1 - ss(.05, 1.5, f)                            # coiled tube inside, used up as it fires
    turns = 8; u = np.linspace(0, turns * 6.283, 300); u = u[:max(int(300 * left), 2)]
    hx = cx + 66 * np.cos(u) * (1 - .25 * np.abs(u / u.max() - .5)) if left > .02 else None
    if hx is not None:
        hy = cy - 108 + 190 * u / (turns * 6.283) + 14 * np.sin(u)
        p = np.c_[hx, hy + 3 * np.sin(t * 20) * (f > 0)]; it += [(p, '0a3a58', 13), (p, '28a0c0', 9), (p + [-1, -2], 'a8f4ff', 3)]
    if f < 0: it += [([(cx, cy - 96), (cx, cy + 112)], '1a3a4a', 17), ([(cx, cy - 92), (cx, cy + 108)], 'c8dce8', 12), ([(cx - 3, cy - 88), (cx - 3, cy + 104)], 'ffffff', 3)]
    for d in (-1, 1):                                              # folded barbs
        if f < 0:
            for j in range(3): it += [([(cx + 6 * d, cy + 96 - j * 20), (cx + 18 * d, cy + 66 - j * 20)], '1a3a4a', 7), ([(cx + 6 * d, cy + 96 - j * 20), (cx + 18 * d, cy + 66 - j * 20)], 'ffe8a0', 3)]
    lines(a, it)
    # lid
    op = ss(0, .07, f) * 2.1; lx, ly = cx - 44, cy + 148
    c_, s_ = np.cos(op), np.sin(op); e = [(lx, ly), (lx + 88 * c_, ly + 88 * s_), (lx + 84 * c_ - 15 * s_, ly + 84 * s_ + 15 * c_), (lx - 15 * s_, ly + 15 * c_)]
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    d.polygon(e, fill='#e0a030', outline='#4a2a08'); d.line([e[0], e[1]], fill='#ffe890', width=3); a[:] = np.asarray(im)
    # trigger hair bends on the skin
    b = ss(5.25, 5.7, t); hp = spline([(372, 404), (396, 480), (402 + 22 * b, 560 + near * .6), (400 + 62 * b, 632 + near - 4 * b)], False)
    lines(a, [(hp, '5a3a08', 11), (hp, 'ffc840', 7), (hp + [-2, 0], 'fff8c8', 2)])
    if 0 < b and f < .1:
        circle(a, 400 + 62 * b, 628 + near, 12 + 40 * ((t * 2.4) % 1), 'fff0a0')
    if f > 0:                                                      # the harpoon
        y = np.arange(414, dep, 4.); w = 3.5 * np.sin(y / 22 - f * 16) * np.clip((y - 560) / 200, 0, 1)
        p = np.c_[cx + w, y]
        if len(p) > 2: lines(a, [(p, '0a3a58', 19), (p, '38b4d0', 14), (p + [-3, 0], 'd8fcff', 4)])
        tp = (cx + (w[-1] if len(w) else 0), dep); sp = ss(.12, .3, f)
        its = []
        for j in range(3):                                         # barbs snap open under the surface and hold
            by = min(dep - 12, 676 + near + j * 26)
            for sd in (-1, 1): z = [(cx + 5 * sd, by), (cx + sd * (12 + 34 * sp), by - 6 - 22 * sp)]; its += [(z, '4a2a08', 9), (z, 'ffe8a0', 5)]
        z = [(tp[0] - 9, tp[1] - 8), (tp[0], tp[1] + 22), (tp[0] + 9, tp[1] - 8)]; its += [(z + [z[0]], '0a3a58', 9), (z, 'ffffff', 4)]
        lines(a, its)
        for i in range(44):                                        # venom leaves the open tip
            g = R[i + 60]; s0 = .5 + 1.2 * g[0]
            if f < s0: continue
            v = ss(s0, s0 + .9, f); an = .3 + 2.5 * g[1]; paste(a, VENOM, tp[0] + np.cos(an) * 150 * v * g[2], tp[1] + 16 - 90 * (1 - v) * g[3] + np.sin(an) * 70 * v, 0, (6, 6), .8 + 1.1 * g[4])
        if f < .5:
            for i in range(26):
                g = R[i]; an = 3.5 + 5.6 * g[0]; r_ = 30 + 420 * f * (.4 + g[1]); dots(a, cx + np.cos(an) * r_, 440 + abs(np.sin(an)) * r_ * .5, 2, ('fffbe0', 'a8f4ff', 'ffc0f0')[i % 3])
    fizz(a, t, 10, 90)
    return a


# ------------------------------------------------------------------ 4. the skin slice: venom, pain, swelling, repair
def skin_scene(t):
    first, swell, again, mend = t < 13.6, 15 < t < 19.5, 19.5 < t < 22.7, t > 28
    puff = 4 * ss(8, 13, t) if first else 12 + 44 * ss(15.9, 18.8, t) if swell else 56 if again else 56 * (1 - ss(29.6, 32.6, t))
    lump = np.exp(-((X - 270) / 150) ** 2) * (1 + .12 * np.sin(X / 29))
    thump = 2.5 * np.sin(t * 15.1) * (again or swell)
    sy = Y + 40 + (puff + thump) * lump * np.clip((680 - Y) / 380, 0, 1) + 1.6 * np.sin(X / 37 + t * 2.6)
    a = SKINT[np.clip(sy, 0, SH - 1).astype(int), X.astype(int) + 30]
    skin = sy - 40 >= SURF + 5 * np.sin((X + 30) / 53) * .8
    red = (.55 if again else .5 * ss(15.9, 18, t) if swell else .2 * ss(9, 13, t) if first else .5 * (1 - ss(29.4, 32.4, t)))
    k = skin & (sy - 40 < 585) & (B4 < red * lump); a[k] = a[k] * .72 + hexc('ff3a3a') * .28
    a[~skin] = (OCEAN[(Y * .5 + 260).astype(int), X.astype(int)] * .62 if first else BEACH[(Y * .6).astype(int), X.astype(int)])[~skin]
    nn = np.zeros((H, W, 4)); paste(nn, NRV, 0, 0, row=lambda y: 2 * np.sin(y / 30 + t * 2)); k = (nn[..., 3] > 0) & skin; a[k] = nn[k][:, :3]
    top = lambda x: SURF - (puff + thump) * np.exp(-((x - 270) / 150) ** 2)
    if swell or again or mend:                                     # a small vessel opens up and leaks
        wd = (14 + 15 * (ss(15.9, 17.4, t) if swell else 1 if again else 1 - ss(29.6, 32, t)))
        vy = 560 + 9 * np.sin(X / 60); d = np.abs(Y - vy); m = d < wd
        a[m] = RBC[Y.astype(int), (X - t * 190).astype(int) % W][m]; a[(d >= wd) & (d < wd + 5)] = hexc('f08a8a'); a[(d >= wd + 5) & (d < wd + 7)] = hexc('5a0a1a')
        if not mend:
            for i in range(70):
                g = R[i + 20]; f = (t * (.5 + .3 * g[0]) + g[1]) % 1; paste(a, WATER, 60 + 420 * g[2] + 14 * np.sin(f * 7 + i), 560 - wd - (210 * g[3] + 40) * f, 0, (6, 6), .5 + .6 * g[4])
    if first or again:                                             # the tentacle on top and its volley of harpoons
        e = top(X) - 26 + 5 * np.sin(X / 40 + t * 3); v = e - Y; m = v > 0
        sh = np.clip(.5 + .6 * np.clip(v / 80, 0, 1) ** .5, .3, 1.1)[..., None]
        a[m] = (FLESH[Y.astype(int), (X + 40).astype(int) % W] * sh)[m]; a[m & (v < 3)] = hexc('3a0a50'); a[m & (v > 5) & (v < 8)] = hexc('ffc0f0')
        st = 7.95 if first else 20.3; it = []; tipsv = []
        for i in range(12):
            x = 26 + i * 45; s0 = st + .09 * ((i * 5) % 12); f = t - s0; y0 = top(x) - 26 + 5 * np.sin(x / 40 + t * 3)
            paste(a, CAPF if f > 0 else CAP, x, y0 + 2, 0, (22, 54), .95)
            if f > 0:
                dp = y0 + (118 + 46 * R[i, 0] - (0 if first else 26)) * ss(0, .22, f); yy = np.arange(y0, dp, 3.); p = np.c_[x + 2.5 * np.sin(yy / 8 + i), yy]
                if len(p) > 1: it += [(p, '0a3a58', 6), (p, '58d0e8', 3)]
                for b in range(2):
                    for sd in (-1, 1):
                        by = top(x) + 16 + 10 * b
                        if dp > by: it += [([(x, by), (x + 9 * sd, by - 7)], 'ffe8a0', 2)]
                tipsv.append((x, dp, f, i))
                if f < .16: circle(a, x, top(x), 8 + 130 * f, 'fff8d0')
        lines(a, it)
        for x, dp, f, i in tipsv:
            for j in range(9):
                g = R[i * 9 + j + 100]; w_ = ss(.15 + .5 * g[0], 1.9 + g[0], f)
                if f > .15 + .5 * g[0]: paste(a, VENOM, x + (g[1] - .5) * 70 * w_, dp + 78 * w_ * g[2], 0, (6, 6), (.55 + .6 * g[3]))
    if swell:                                                      # mast cells burst open
        v = View(a, 0, 0)
        for i, (x, y) in enumerate(((120, 470), (400, 480), (250, 500))):
            b = t - 16.1 - i * .22; r_ = 33 + 4 * np.sin(t * 15.1 + i) * (b > 0)
            v.blob(x, y, r_, '3a0828 7a1c50 c03c7c ec70a4 ffa8cc ffe0ee', t, i * 2, .05, 1, 1.1, .9, 0, ncol='4a1a5a 7a3a9a c89ae0', gran=1)
            for j in range(26):
                g = R[i * 26 + j]; f = (b * .6 + g[0]) % 1 if b > g[0] else -1
                if f >= 0: an = g[1] * 6.283; paste(a, HIST, x + np.cos(an) * (24 + 130 * f), y + np.sin(an) * (20 + 90 * f), 0, (6, 6), .9 - .5 * f)
    # pain nerve fires
    amp = ss(9.6, 10.4, t) if first else 1 if swell or again else 1 - ss(28.9, 31.4, t)
    if amp > .03:
        for i, q in enumerate(TRUNK[1:]):
            g = (t * 2.1 + i * .37) % 1
            if R[i, 1] < amp + .2: x, y = q[int((1 - g) * 59)]; dots(a, x, y, 4, 'ffb43c'); dots(a, x, y, 2, 'fffbe0')
        for k in range(4):
            g = (t * 1.7 + k / 4) % 1; x, y = TRUNK[0][int((1 - g) * 59)]
            if k / 4 < amp: dots(a, x, y, 8, 'ffb43c'); dots(a, x, y, 5, 'fffbe0')
        for i, q in enumerate(TRUNK[1:]):                          # crackle at every nerve tip
            x, y = q[-1]
            if R[i, 2] < amp and int(t * 15 + i) % 3:
                its = []
                for j in range(4): an = j * 1.57 + t * 9 + i; its.append(([(x, y), (x + 9 * np.cos(an), y + 9 * np.sin(an)), (x + 20 * np.cos(an + .5), y + 20 * np.sin(an + .5))], 'fff8b0', 2))
                lines(a, its)
    if mend:
        h = 1 - ss(28.6, 30.2, t)
        if t < 30.2:                                               # warmth spreads down from the surface
            for j in range(4):
                yy = 300 + ((t * .8 + j / 4) % 1) * 330; k = (np.abs(Y - yy - 9 * np.sin(X / 26 + t * 4)) < 3.5) & (B4 < .55 * h); a[k] = hexc('ffd890')
        v = View(a, 0, 0); cells = [(120, 430, 0), (300, 450, 1), (430, 425, 2)]
        for i in range(46):                                        # venom scraps are eaten
            g = R[i + 100]; c = cells[i % 3]; x, y = 60 + 420 * g[0], 350 + 130 * g[1]; f = ss(29.9 + 1.6 * g[2], 30.6 + 1.6 * g[2], t)
            if f < 1: paste(a, VENOM if f < .05 else GREY, x + (c[0] - x) * f, y + (c[1] - y) * f, 0, (6, 6), (.6 + .5 * g[3]) * (1 - .6 * f))
        for x, y, i in cells:
            g = ss(29.3 + i * .15, 30 + i * .15, t); v.blob(x + 9 * np.sin(t * 2.2 + i), y + 150 * (1 - g) + 7 * np.cos(t * 2 + i), 40 * g, '3f1c04 a5560f d47c1c f0a035 ffc95c ffeaa0', t * 1.6, i * 2, .15, 1, 1.1, .92, t * .5 + i, gran=1)
    if again:
        k = (B4 < .7 * max(np.sin((t - 20.3) * 11), 0) * np.clip((np.hypot((X - 270) / 170, (Y - 400) / 270) - .8) * 2, 0, 1)); a[k] = hexc('d02838')
    return a


# ------------------------------------------------------------------ 5. the pain signal
def body_scene(t):
    a = BODY.copy(); n = len(PATH); f = ss(13.6, 15.3, t); j = int(f * (n - 1))
    for lim, c in ((4, '8a1a1a'), (3, 'ff5a3a'), (1, 'ffe8a0')):
        for i in range(0, j): x, y = PATH[i]; dots(a, x, y, lim + (np.sin(i * .8 - t * 22) > .3) * (lim > 1), c)
    hx, hy = PATH[j]; d = np.hypot(X - hx, Y - hy); k = (d < 32 + 5 * np.sin(t * 20)) & (B4 < .8 - d / 46); a[k] = hexc('fff0a0'); a[d < 7] = 255
    for p in range(2): circle(a, hx, hy, ((t * 1.8 + p / 2) % 1) * 70, 'ff8a5a')
    for s in range(3): circle(a, PATH[0][0], PATH[0][1], 10 + ((t * 1.3 + s / 3) % 1) * 34, 'ff5a3a')
    if f > .96:
        b = np.hypot((X - 270) / 38, (Y - 104) / 30); k = (b < 1.5) & (B4 < (1.5 - b) * (.5 + .4 * np.sin(t * 22))); a[k] = hexc('ff7a4a')
    return a


# ------------------------------------------------------------------ 6. the beach
def pick_at(t):
    """tweezer tips: reach a strand, grip it, carry it away"""
    k = lin(24.95, 26.55, t) * 4; i = min(int(k), 3); f = k - i
    q = BANDS[i][14]; away = 1 - ss(0, .3, f) if f < .3 else ss(.35, 1, f)
    return q[0] - 80 * away - 260 * (1 - ss(24.5, 24.95, t)), q[1] - 26 * away * (f > .3), i, f


def beach_scene(t):
    a = BEACH.copy(); rub, rinse, pick, done = t < 22, 22.6 < t < 24.6, 24.5 < t < 27, t > 32
    k = (np.sin(Y / 2.3 + 2.4 * np.sin(X / 31 + t * 1.6) + t * 2) * np.sin(X / 17 + Y / 7 - t * 2.2) > .9) & (Y > 410) & (Y < 585); a[k] = 255
    fy = 598 + 9 * np.sin(X / 70) + 12 * np.sin(t * 2); k = (Y > fy - 5 + 2 * n2) & (Y < fy + 4 + 2 * n3); a[k] = hexc('ffffff')
    row = lambda y: 2.2 * np.sin(t * 2.2) * np.clip((800 - y) / 500, 0, 1)
    sd = ((X - 440) / 170) ** 2 + ((Y - 858) / 15) ** 2 < 1; a[sd] = a[sd] * .55 + hexc('3a2a50') * .1
    L = LEGB.copy(); z = L[..., :3]
    heal = ss(33.0, 36.4, t) if done else 0
    pull = lin(24.95, 26.55, t) if pick else 0
    g = ss(19.55, 21, t) if rub else 0
    welts(z, 1 if not rub else .55 + .45 * g, heal, g)
    if not done: wrap(z, t, 1., broken=True, loose=pull)
    paste(a, L, 0, 0, row=row)
    if rub:                                                        # the mistake
        s = 46 * np.sin((t - 19.2) * 15); x, y = 372 + .2 * s, 386 + s; gx = -420 * (1 - ss(19.15, 19.5, t))
        for i in range(16):
            q = BANDS[i % 4][int(R[i, 0] * 199)]; f = (t * 3 + R[i, 1]) % 1
            for an in np.arange(.4, 6.5, 1.57): dots(a, q[0] + np.cos(an) * 26 * f, q[1] + np.sin(an) * 26 * f, 1, 'fff0a0')
        paste(a, PALM, x + gx, y, .12 * np.sin((t - 19.2) * 15), (250, 110), 1.15)
    if rinse:
        g = ss(22.7, 23.05, t) * (1 - ss(24.3, 24.55, t)); bx, by = 205 - 320 * (1 - g), 196 + 3 * np.sin(t * 8)
        flow = ss(22.95, 23.1, t) * (1 - ss(24.2, 24.35, t))
        if flow > 0:
            cx = bx + 14 + 90 * (np.clip(Y - by, 0, 999) / 120) ** .55; m = (np.abs(X - cx - 4 * np.sin(Y / 9 - t * 30)) < 22 * flow) & (Y > by) & (Y < 318)
            v = .55 + .3 * np.sin((X - cx) / 4 + Y / 30 - t * 24) + .12 * n3; c = tone(np.clip(v, 0, .99), pal('1a80b4 3ab0d0 7ce0e4 d8fff8 ffffff'), .5); a[m] = c[m] * .82 + a[m] * .18
            run = np.sin(X / 7 + 1.6 * np.sin(Y / 31 - t * 9) + .8 * n2)                  # thin film running down the skin
            sh = MB & (Y > 282 + np.abs(X - 335) * .35 + 9 * n3) & (Y < 300 + 560 * ss(23.0, 23.5, t) + 40 * np.sin(X / 9) + 8 * n3)
            k = sh & (run > -.1); a[k] = a[k] * (1 - .3 * flow) + hexc('a8ecf4') * .3 * flow
            k = sh & (run > .62) & (np.sin(Y / 11 - t * 34 + X / 5) > -.2); a[k] = a[k] * (1 - .7 * flow) + hexc('f4ffff') * .7 * flow
            for i in range(80):
                q = R[i]; v = (t * (1.5 + q[0]) + q[1]) % 1; an = -2.9 + 2.7 * q[2]
                paste(a, WATER, 330 + np.cos(an) * 150 * v * q[3], 290 + np.sin(an) * 120 * v * q[3] + 260 * v * v, 0, (6, 6), .3 + .6 * q[4])
        paste(a, BUCKET, bx, by, .25 * g, (246, 96), .95)
    if pick:                                                       # one piece after another
        x, y, i, f = pick_at(t)
        if 0 < pull < 1 and f > .3:
            u = np.linspace(0, 1, 30); p = np.c_[x + 9 * np.sin(u * 7 - t * 14) * u + 46 * u * (1 - f), y + 150 * u]; lines(a, [(p, '4a1060', 9), (p, 'c060d0', 7), (p + [-1, -1], 'ffc0f0', 2)])
        if .3 < f < .6: circle(a, *BANDS[i][14], 6 + 90 * (f - .3), 'fffbe0', None, 1)
        paste(a, TWEEZ, x, y, .16, (340, 70), .95)
    if done and t < 36.4:
        for i in range(10):
            q = BANDS[i % 4][int(R[i + 40, 0] * 199)]; f = (t * .9 + R[i, 3]) % 1
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)): dots(a, q[0] + sx * 7 * np.sin(f * 3.14), q[1] - 22 * f + sy * 7 * np.sin(f * 3.14), 1 if f < .8 else 0, 'fffbe0')
    return a


# ------------------------------------------------------------------ 7. hot water
def bath_scene(t):
    a = BATH.copy(); L = LEGB.copy(); welts(L[..., :3], 1 - .45 * ss(26.9, 29, t), 0); paste(a, L, 0, 0)
    lvl = 236 + 4 * np.sin(X / 24 + t * 5) + 2.5 * np.sin(X / 9 - t * 8); in_ = (X > 176 + (Y - 200) * .03) & (X < 536 - (Y - 200) * .004) & (Y < 872)
    w = in_ & (Y > lvl); c = tone(np.clip(.75 - (Y - 236) / 1100 + .06 * np.sin(X / 19 + 2 * np.sin(Y / 21 + t * 4)) + .03 * n2, 0, .99), pal('1a7a9c 34a0b8 62c8d0 a0e8e4 e0fff8'), .6)
    al = np.where(MB, .2, .38)[..., None]; a[w] = (a * (1 - al) + c * al)[w]; a[in_ & (np.abs(Y - lvl) < 3)] = hexc('f4fffc')
    for x0, sg in ((176, 1), (530, -1)):                           # clear tub
        m = (np.abs(X - x0 - (Y - 200) * .03 * sg) < 6) & (Y > 196) & (Y < 880); a[m] = hexc('e8f8fc'); a[m & (np.abs(X - x0 - 3 - (Y - 200) * .03 * sg) < 2)] = hexc('8ab8c8')
    a[(Y > 866) & (Y < 884) & (X > 190) & (X < 530)] = hexc('c8e4ec'); a[(Y > 190) & (Y < 204) & (X > 164)] = hexc('f8ffff'); a[(Y > 204) & (Y < 208) & (X > 164)] = hexc('7aa8b8')
    for i in range(30):                                            # steam and small bubbles
        g = R[i]; f = (t * (.35 + .2 * g[0]) + g[1]) % 1; x, y = 200 + 320 * g[2] + 18 * np.sin(f * 7 + i), 226 - 210 * f; r_ = 9 + 24 * f
        y0, y1, x0, x1 = int(max(y - r_, 0)), int(max(y + r_, 0)), int(max(x - r_, 0)), int(min(x + r_, W)); z = a[y0:y1, x0:x1]
        k = (np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y) < r_) & (B4[y0:y1, x0:x1] < .42 * (1 - f)); z[k] = 255
        f = (t * .7 + g[3]) % 1; circle(a, 200 + 320 * g[4], 860 - 610 * f, 2 + 4 * g[5], 'f0ffff', None, 1)
    x0, y0 = 128, 520; lv = ss(26.7, 27.3, t)                        # bath thermometer
    m = np.hypot(np.clip(np.abs(Y - y0) - 120, 0, None), X - x0) < 24; a[m] = hexc('f8fff8'); a[m & ~binary_erosion(m, iterations=3)] = hexc('2a4a5a')
    a[(np.abs(X - x0) < 6) & (Y > y0 + 100 - 170 * lv) & (Y < y0 + 110)] = hexc('f0503a'); a[np.hypot(X - x0, Y - y0 - 116) < 13] = hexc('f0503a'); a[np.hypot(X - x0 + 4, Y - y0 - 112) < 3] = hexc('ffd0c0')
    for i in range(9): a[y0 - 110 + i * 24:y0 - 108 + i * 24, x0 + 9:x0 + 17] = hexc('2a4a5a')
    return a


# ------------------------------------------------------------------ camera: time, x, y, zoom, per shot
SHOTS = [
    (0, sea_scene, [(0, 270, 480, 1), (.1, 270, 480, 1), (.17, 300, 400, 1.35), (.55, 290, 420, 1.12), (1.1, 318, 390, 1.5), (1.5, 320, 385, 1.9), (2.1, 322, 388, 4.6)]),
    (2.05, touch_scene, [(2.05, 250, 420, 1.15), (3.0, 290, 440, 1.5), (4.0, 260, 490, 1.75), (4.55, 270, 480, 4)]),
    (4.5, shot_scene, [(4.5, 270, 300, 1.9), (5.2, 300, 420, 1.25), (5.85, 300, 470, 1.5), (6.0, 270, 470, 1.6), (6.15, 270, 560, 1.15), (6.9, 270, 620, 1.5), (7.6, 270, 790, 1.8), (8.0, 270, 860, 3)]),
    (7.9, skin_scene, [(7.9, 270, 300, 1.5), (8.5, 255, 330, 1.15), (9.6, 280, 380, 1.5), (10.4, 262, 440, 1.35), (11.4, 240, 440, 1.9), (12.6, 290, 540, 1.45), (13.5, 312, 860, 2.6)]),
    (13.4, body_scene, [(13.4, 325, 770, 4), (13.9, 318, 700, 2.4), (14.6, 285, 440, 2.3), (15.2, 270, 220, 2.3), (16.0, 270, 120, 3.4)]),
    (15.8, skin_scene, [(15.8, 270, 520, 1.9), (16.5, 255, 470, 1.35), (17.6, 300, 420, 1.55), (18.8, 270, 380, 1.2), (19.3, 270, 300, 2.4)]),
    (19.1, beach_scene, [(19.1, 270, 480, 1.05), (19.6, 320, 400, 1.35), (20.3, 330, 390, 1.9)]),
    (20.2, skin_scene, [(20.2, 270, 260, 1.9), (20.8, 250, 330, 1.25), (21.5, 290, 350, 1.55), (21.7, 290, 360, 1.7)]),
    (22.65, beach_scene, [(22.65, 270, 480, 1), (23.1, 285, 360, 1.3), (24.4, 290, 400, 1.45), (25.0, 236, 370, 1.3), (26.5, 244, 450, 1.4), (26.9, 290, 470, 2.4)]),
    (26.8, bath_scene, [(26.8, 270, 480, 1.0), (27.6, 268, 430, 1.2), (28.7, 280, 410, 1.4), (29.1, 345, 380, 3)]),
    (28.95, skin_scene, [(28.95, 270, 330, 1.7), (29.7, 260, 400, 1.3), (30.9, 285, 420, 1.65), (32.2, 265, 400, 1.3), (32.9, 270, 330, 2.4)]),
    (32.75, beach_scene, [(32.75, 340, 390, 2.3), (33.4, 320, 400, 1.55), (35.4, 320, 440, 1.3), (36.5, 300, 480, 1.1), (36.9, 300, 470, 1.3)]),
    (36.8, sea_scene, [(36.8, 300, 440, 1.3), (37.3, 330, 420, 1.55), (38.1, 300, 620, 1.45), (38.9, 190, 340, 1.6), (39.5, 215, 380, 1.3), (39.95, 270, 480, 1), (41, 270, 480, 1)]),
]
HITS = ((.1, 15), (4.2, 5), (6.14, 15), (8.0, 7), (20.35, 8), (37.0, 7))


def cam(K, t):
    k = np.array(K, float)
    i = int(np.clip(np.searchsorted(k[:, 0], t, 'right') - 1, 0, len(k) - 2))
    u = np.clip((t - k[i, 0]) / (k[i + 1, 0] - k[i, 0]), 0, 1); u = .45 * u + .55 * u * u * (3 - 2 * u)
    x, y = k[i, 1:3] + (k[i + 1, 1:3] - k[i, 1:3]) * u
    z = np.exp(np.log(k[i, 3]) * (1 - u) + np.log(k[i + 1, 3]) * u)
    for t0, amp in HITS:                                           # hits kick the camera
        if t0 <= t < t0 + .6: j = amp * np.exp(-(t - t0) * 8); x += j * np.sin(t * 92); y += j * np.cos(t * 79)
    vw, vh = W / z, H / z
    return float(np.clip(x - vw / 2, 0, W - vw)), float(np.clip(y - vh / 2, 0, H - vh)), vw, vh


_yy, _xx = np.mgrid[0:480, 0:270]
_d = np.hypot((_xx - 135) / 150, (_yy - 262) / 235)
FOCUS = np.repeat(np.repeat((1 - .11 * np.floor(np.clip((_d - .66) * 5, 0, 3) + np.tile(BAYER, (120, 68))[:480, :270])).clip(.55, 1), 4, 0), 4, 1)[..., None]
CUTS = [s[0] for s in SHOTS]
WIPE = .14


def shoot(i, t):
    _, f, K = SHOTS[i]; x0, y0, vw, vh = cam(K, t)
    xs, ys = (x0 + (np.arange(1080) + .5) * vw / 1080).astype(int), (y0 + (np.arange(1920) + .5) * vh / 1920).astype(int)
    a = f(t)[ys][:, xs]
    return a if f in (sea_scene, beach_scene, bath_scene) else a * FOCUS


def raw(t):
    i = int(np.searchsorted(CUTS, t, 'right') - 1); a = np.array(shoot(i, t), float)
    if i and CUTS[i] != 22.65 and t < CUTS[i] + WIPE:
        h = int(960 * (t - CUTS[i]) / WIPE); b = np.array(shoot(i - 1, t), float); b[960 - h:960 + h] = a[960 - h:960 + h]
        for y in (960 - h, 960 + h): b[max(y - 8, 0):y + 8] = hexc('ffc0f0')
        a = b
    return a


LABELS = [  # title, meaning, start, end, side, target in the scene
    ('JELLYFISH TENTACLES', 'LEAVE THOUSANDS OF TINY STINGS', .5, 1.95, 'r', lambda t: tuple(BANDS[1][90])),
    ('STINGING CELLS', 'EACH HOLDS A VENOM HARPOON', 2.4, 4.4, 'r', lambda t: (319 - t * 14, 486 - 120 * (1 - ss(2.05, 4.2, t)))),
    ('TRIGGER HAIR', 'ONE TOUCH SETS IT OFF', 4.75, 5.95, 'l', lambda t: (402 + 20 * ss(5.25, 5.7, t), 562)),
    ('TINY HARPOON', 'FIRES IN 700 NANOSECONDS', 6.15, 7.8, 'r', lambda t: (272, 452 + 200 * ss(0, .16, t - FIRE))),
    ('VENOM', 'INJECTED RIGHT INTO THE SKIN', 8.4, 10.2, 'l', lambda t: (251, 430)),
    ('PAIN NERVES', 'SOUND THE ALARM', 10.8, 12.7, 'r', lambda t: tuple(TRUNK[1][-1])),
    ('PAIN SIGNAL', 'RACES TO THE BRAIN', 13.85, 15.6, 'r', lambda t: tuple(PATH[int(ss(13.6, 15.3, t) * (len(PATH) - 1))])),
    ('SWELLING', 'FLUID LEAKS INTO THE SKIN', 16.6, 18.7, 'l', lambda t: (290, 520)),
    ('NEVER RUB IT', 'MORE STINGING CELLS FIRE', 19.5, 21.5, 'r', lambda t: (360, 390) if t < 20.2 else (296, 290)),
    ('RINSE WITH SEAWATER', 'NO FRESH WATER AND NO PEE', 23.0, 24.5, 'r', lambda t: (340, 300)),
    ('LIFT OFF EVERY PIECE', 'USE TWEEZERS OR A BANK CARD', 24.9, 26.7, 'r', lambda t: pick_at(t)[:2]),
    ('HOT WATER NOT SCALDING', 'SOAK FOR 30 MINUTES TO EASE PAIN', 27.0, 28.9, 'r', lambda t: (350, 388)),
    ('MACROPHAGES', 'CLEAR UP THE DAMAGE', 30.2, 32.3, 'l', lambda t: (300, 450)),
    ('THE MARKS FADE', 'IN ABOUT 1 TO 2 WEEKS', 33.1, 34.5, 'r', lambda t: tuple(BANDS[1][110])),
    ('BREATHING TROUBLE ANY TIME', 'CALL AN AMBULANCE RIGHT AWAY', 34.7, 36.5, 'r', None),                 # a warning, points at nothing
]


def chips(t):
    c = lambda a, b, lo, hi: int(round(lo + (hi - lo) * lin(a, b, t)))
    if 2.1 <= t < 7.95: return ('SLOW', 'slow'), '%d NANOSECONDS' % c(6.0, 7.5, 0, 700) if t >= 4.55 else None
    if 7.95 <= t < 13.45: return ('SECOND %d' % c(8, 13.3, 1, 5), 'ff'), None
    if 13.45 <= t < 15.85: return ('SECOND %d' % c(13.4, 15.6, 5, 6), 'ff'), None
    if 15.85 <= t < 19.15: return ('MINUTE %d' % c(15.9, 19, 1, 9), 'ff'), None
    if 19.15 <= t < 21.6: return ('MINUTE 10', 'ff'), None
    if 21.6 <= t < 22.65: return ('REWIND', 'rew'), None
    if 22.65 <= t < 26.85: return ('MINUTE %d' % c(22.8, 26.7, 1, 5), 'ff'), None
    if 26.85 <= t < 29.0: return ('MINUTE %d' % c(26.9, 28.9, 5, 35), 'ff'), None
    if 29.0 <= t < 32.8: return ('HOUR %d' % c(29.1, 32.7, 1, 48), 'ff'), None
    if 32.8 <= t < 36.85: return ('DAY %d' % c(32.9, 36.5, 2, 14), 'ff'), None
    return None, None


def overlay(img, t):
    o = np.full((480, 270, 3), -1.); h, far = chips(t)
    if h: hud(o, h[0], h[1], t)
    if far:
        w = len(far) * 6 + 8; x = 262 - w
        o[32:49, x:262] = hexc('060b10'); o[32, x:262] = o[48, x:262] = hexc('c060d0'); o[32:49, x] = o[32:49, 261] = hexc('c060d0'); text(o, x + 5, 37, far, 'ffc0f0')
    for s, sub, t0, t1, side, tg in LABELS:
        if not t0 <= t < t1: continue
        bw = max(len(s), len(sub)) * 6 + 8; bx = 8 if side == 'l' else 262 - bw
        if tg:
            x0, y0, vw, vh = cam(SHOTS[int(np.searchsorted(CUTS, t, 'right') - 1)][2], t)
            tx, ty = tg(t); tx, ty = np.clip((tx - x0) * 270 / vw, 6, 263), np.clip((ty - y0) * 480 / vh, 94, 440)
            p = ss(t0, t0 + .2, t); ax, ay = (bx + 14 if side == 'r' else bx + bw - 14), 82
            k = int(max(abs(tx - ax), abs(ty - ay)) * p) + 2
            xs, ys = np.rint(np.linspace(ax, ax + (tx - ax) * p, k)).astype(int), np.rint(np.linspace(ay, ay + (ty - ay) * p, k)).astype(int)
            for d in (-1, 1): o[ys, np.clip(xs + d, 0, 269)] = hexc('10161c')
            o[ys, xs] = 255
            if p >= 1:
                x, y = int(tx), int(ty)
                o[y - 4:y + 5, max(x - 4, 0):x + 5] = hexc('10161c'); o[y - 3:y + 4, max(x - 3, 0):x + 4] = 255; o[y - 2:y + 3, max(x - 2, 0):x + 3] = hexc('ffd45e')
        n = int((t - t0) * 60)
        o[56:83, bx:bx + bw] = hexc('060b10'); o[56, bx:bx + bw] = o[82, bx:bx + bw] = hexc('2e4450'); o[56:83, bx:bx + 2] = hexc('ffd45e')
        text(o, bx + 5, 60, s[:n]); text(o, bx + 5, 71, sub[:max(n - len(s), 0)], 'ffd45e')
    big = np.repeat(np.repeat(o[..., 0] >= 0, 4, 0), 4, 1); img[big] = np.repeat(np.repeat(o, 4, 0), 4, 1)[big]


def frame(t):
    if 21.6 <= t < 22.65:                                          # everything runs backwards
        a = raw(21.5 - 20.0 * ss(21.6, 22.6, t) ** .9); g = np.random.default_rng(int(t * 30 + .5))
        for _ in range(9): y, h = g.integers(0, 1860), g.integers(8, 48); a[y:y + h] = np.roll(a[y:y + h], g.integers(-90, 91), 1)
        a[(np.arange(1920) // 4) % 3 == 0] *= .74; a[..., 0] = np.roll(a[..., 0], 8, 1)
    else:
        a = raw(t)
    if .1 <= t < .14 or FIRE <= t < FIRE + .04: a = 255 - (255 - a) * .38
    overlay(a, t)
    return a.clip(0, 255).astype('uint8')


if __name__ == '__main__':
    from multiprocessing import Pool
    ts, c = [float(x) for x in sys.argv[3:]], int(sys.argv[2])
    with Pool(4) as p: fr = p.map(frame, ts, chunksize=1)
    im = Image.new('RGB', (c * 360, -(-len(ts) // c) * 640))
    for i, f in enumerate(fr): im.paste(Image.fromarray(f).resize((360, 640)), (i % c * 360, i // c * 640))
    im.save(sys.argv[1])
