"""Lake Nyos, 21 August 1986 - scenes, camera, labels. Times are story seconds; 1090 frames play them 1.1x faster."""
from lake import *
from film import F, bump, dots, lines, circle, frame, sheet

F.FRAMES = 1090; F.SPEED = SPEED = 1200 / F.FRAMES
R = rng(86).uniform(0, 1, (900, 6))
ring = lambda a, x, y, rx, ry, c, k=1., w=.05: a.__setitem__((np.abs(np.hypot((X - x) / max(rx, 1), (Y - y) / max(ry, 1)) - 1) < w) & (B4 < k) & WM, hexc(c))


def tint(s, m): z = s.copy(); z[..., :3] *= m; return z
NT = np.array([.3, .42, .72]); DT = np.array([.92, .72, .78])
COWS = {'dusk': [tint(COW, DT)], 'night': [tint(COW, NT)], 'dawn': [COWL]}


# ------------------------------------------------------------------ the lake from its rim
E0 = (262, 590)
def burst(a, u, H1, c, gas=0., sp=1.):
    """water and gas column; u = seconds since it broke the surface"""
    t = u = u * sp; gr = 1 - np.exp(-u * 2.3); L = []          # clocked from the burst itself, so the loop has no jump
    for i in range(120):                                         # surge running out over the lake
        g = R[i + 500]; an = GOLD * i; q = (1 - np.exp(-max(u - .05 * g[1], 0) * 1.25)); rr = (150 + (230 + 60 * g[2]) * q) * (.3 + .7 * (i / 120) ** .5) + 8 * np.sin(t * 5 + i); x, y = E0[0] + rr * np.cos(an), E0[1] + .34 * rr * np.sin(an); L.append((y, x, y - 8 - 22 * abs(np.sin(t * 3.1 + i)) * (1 - .5 * q), 13 + 22 * g[3] * (.6 + q), (1 - .3 * q) * (.55 + .45 * i / 120), -.1 + .1 * i / 120, i))
    P = 1.35
    for i in range(170):
        g = R[i]; q = (t / P + g[0]) % 1; b = u - q * P
        if b < 0: continue
        f = 1 - (1 - q) ** 2.1; hh = H1 * gr * (.55 + .5 * g[1]) * f; sp = (g[2] - .5) * 2; top = ss(.5, 1, f); x = E0[0] + sp * (52 + 34 * f + 104 * top * g[3]) + 9 * np.sin(t * 7 + i); y = E0[1] - hh + 34 * max(q - .75, 0) * 4 * abs(sp); L.append((E0[1] - .05 + .1 * (1 - q), x, y, 12 + 40 * f * (.55 + .6 * g[4]), 1. if q < .7 else 1 - 2.4 * (q - .7), .12 * (1 - f) - .16 * max(sp, 0) + .06 * f - .05, i))
    for i in range(64):                                          # boiling skirt where the column leaves the water
        g = R[i + 620]; an = GOLD * i; rr = (30 + 105 * (i / 64) ** .5) * (.35 + .65 * gr); y0 = E0[1] + 2 + .3 * rr * np.sin(an); h = (.5 + .5 * np.sin(t * (5 + 3 * g[0]) + 6 * g[1])) * 44 * gr * (1 - .6 * i / 64); L.append((y0, E0[0] + rr * np.cos(an), y0 - 4 - h, (15 + 13 * g[2]) * (.5 + .5 * gr), 1., .06 - .12 * np.cos(an), i))
    for y0, x, y, r, k, sh, i in sorted(L): puff(a, x, y, r, c, k, i, sh)
    for i in range(70):                                          # heavy drops thrown clear
        g = R[i + 200]; q = (t * .8 + g[0]) % 1
        if u - q / .8 < 0: continue
        vx = (g[1] - .5) * 560; y = E0[1] - (620 + 500 * g[2]) * q + 900 * q * q; x = E0[0] + vx * q
        if y < E0[1] + 60: dots(a, x, y, 1 + i % 3 // 2, 'e8f8ff' if i % 2 else 'a8d0e8')
    if gas:                                                      # the heavy gas finds the gap in the rim
        for i in range(90):
            g = R[i + 300]; q = (gas * .42 + g[0]) % 1
            if gas - q / .42 < 0: continue
            x = E0[0] + 30 + (470 - E0[0]) * q + (g[1] - .5) * 210 * (1 - .8 * q); y = E0[1] + 40 - 190 * q ** .8 + (g[2] - .5) * 90 * (1 - q) + 40 * max(q - .85, 0) * 6; puff(a, x, y, 34 - 14 * q + 14 * g[3], FOAM['gas'], .9 * min(4 * q, 1, 6 * (1 - q)), i, .06)


def lake_scene(t):
    day = 29 < t < 36; rust = t < 31.7 and day; mode = 'dawn' if rust else 'day' if day else 'night'; a = LAND[mode].copy()
    t = t - F.DUR if t > 36 else t; hook = t < 3; u = t + .22 if hook else t - 16.05
    if not day and u > -.2: a = a + 16 * bump(u, .05, .25)
    calm = 1 if u < -1.6 or day else 1 + 2.2 * ss(-1.6, 0, u) * (1 if u < 1 else .6); water(a, 'rust' if rust else mode, t, calm)
    if day:
        if rust:
            for i in range(64):                                  # mats of weed and foam torn loose, drifting
                g = R[i + 120]; x = (g[0] * 700 + t * 9) % 640 - 50; y = 450 + 360 * g[1] ** 1.3; s = .3 + (y - 430) / 330; k = (np.hypot((X - x) / (30 * s), (Y - y) / (4.5 * s)) + .25 * n2 < 1) & WM & (B4 < .8); a[k] = hexc('5c6c2c' if i % 3 else 'f0d8b0'); 
            for i in range(40): g = R[i + 160]; puff(a, (g[1] * 700 + t * 12) % 640 - 50, 424 + 16 * g[2], 12 + 14 * g[3], DUSTF['dawn'], .55, i, .1)      # morning mist along the far shore
        else: fountain(a, t)
    elif u < 0:                                                  # something is coming up
        f = ss(-2.0, 0, u); k = np.clip(1 - np.hypot((X - E0[0]) / (40 + 120 * f), (Y - E0[1]) / (14 + 40 * f)), 0, 1)
        if f > 0:
            m = (k > 0) & WM & (B4 < 1.5 * k * f + .25 * (np.sin(Y * 1.3 - t * 14 + X / 9) > .2)); a[m] = tone(np.clip(.3 + .6 * k * f + .1 * n2, 0, .99), FOAM['night'], .5)[m]
            for i in range(5): q = (t * .8 + i / 5) % 1; ring(a, *E0, 40 + 330 * q, (40 + 330 * q) * .32, 'a8ccec', (1 - q) * f, .03)
            for i in range(120): g = R[i + 40]; q = (t * (1.4 + g[0]) + g[1]) % 1; an = TAU * g[2]; rr = (20 + 130 * f) * g[3] ** .5; puff(a, E0[0] + rr * np.cos(an), E0[1] + .32 * rr * np.sin(an) - 46 * f * f * (1 - g[3]) - 10 * q, (6 + 22 * f * (1 - .5 * g[3])) * np.sin(np.pi * q) + 3, FOAM['night'], .95, i)
    else: burst(a, u, 390 if hook else 430, FOAM['night'], 0 if hook else u - .5, 1.7 if hook else 1.15)
    f, k = FRONT[mode]; a[k] = f[k]
    if u > 0 and not day:                                        # blast of air over the grass
        for i in range(26): g = R[i + 60]; q = (t * 1.7 + g[0]) % 1; x = -40 + 640 * q; y = 790 + 150 * g[1]; lines(a, [([(x, y), (x + 34, y - 3)], '6888b0', 1)])
    return a


def fountain(a, t):
    bx, by = 270, 604; gr = ss(33.7, 34.6, t); ring(a, bx, by + 6, 66 + 5 * np.sin(t * 5), 17, 'e0f8f4', .8, .09)
    for i in range(3): q = (t * .8 + i / 3) % 1; ring(a, bx, by + 6, 60 + 170 * q, 16 + 46 * q, 'c0ece8', .8 * (1 - q), .03)
    for x in range(-2, 2): a[by - 7:by + 8, bx + x * 15:bx + x * 15 + 14] = hexc('b87c20'); a[by - 7:by + 2, bx + x * 15:bx + x * 15 + 14] = hexc('f0b838')
    a[by - 11:by - 7, bx - 34:bx + 34] = hexc('8c5830'); a[by - 26:by - 10, bx - 4:bx + 4] = hexc('90a4b0'); L = []
    for i in range(210):
        g = R[i + 300]; q = (t * 1.05 + g[0]) % 1; sp = (g[1] - .5) * 2; h = 262 * gr * (.72 + .3 * g[2]); up = 1 - (1 - min(q / .55, 1)) ** 2; dn = max(q - .55, 0) / .45
        x = bx + sp * (5 + 20 * up + 54 * dn) + 20 * dn; y = by - 24 - h * up + (h + 20) * dn ** 2; L.append((q < .55, x, y, 5 + 9 * up + 13 * dn, 1 - .55 * dn, i))
    for _, x, y, r, k, i in sorted(L): puff(a, x, y, r, FOAM['day'], k, i, .12)
    if gr > .8: d = np.hypot(X - 196, Y - 640) - 236; [a.__setitem__((np.abs(d - 7 * j) < 3.5) & (X > 290) & (Y < 600) & (B4 < .34), hexc(c)) for j, c in enumerate(('f05848', 'f8a840', 'f8e860', '60d070', '50a0f0'))]


# ------------------------------------------------------------------ the valley
def flame(a, x, y, s, t):
    for i in range(16): g = R[i + 20]; q = (t * 2.2 + g[0]) % 1; puff(a, x + (g[1] - .5) * 16 * s * (1 - q), y - 30 * s * q, 8 * s * (1 - q) + 1, pal('c03010 f07818 ffb838 fff4a8'), 1, i, .2 - .3 * q)
    for i in range(10): g = R[i + 70]; q = (t * .7 + g[0]) % 1; dots(a, x + 14 * np.sin(q * 9 + i), y - 20 - 120 * q, 0, 'ffb040')
    for j in (-1, 1): lines(a, [([(x - 13 * s * j, y + 3), (x + 9 * s * j, y - 4)], '2c140c', int(4 * s))])


def glow(a, x, y, r, c, k):
    d = np.hypot(X - x, (Y - y) * 1.3) / r; m = d < 1; a[m] = a[m] + (hexc(c)[None] * ((1 - d[m]) ** 2)[:, None] * k)


def village(t):
    mode = 'dusk' if t < 10 else 'night' if t < 26.85 else 'dawn'; a = VAL[mode].copy()
    off = lambda i: 24.55 + .27 * ((i * 3) % 7)                  # when each window goes dark
    lit = lambda i: mode != 'dawn' and t < off(i)
    for i, (wx, wy, wr) in enumerate(WINDOWS):
        if not lit(i): a[int(wy - wr):int(wy + wr), int(wx - wr):int(wx + wr)] = hexc('0c1020' if mode == 'night' else '3c2418'); continue
        fl = 1 + .06 * np.sin(t * 13 + i * 2); die = 1 - ss(off(i) - .25, off(i), t); glow(a, wx, wy + 4, wr * 6, 'ff9838', .55 * fl * die); z = a[int(wy - wr):int(wy + wr), int(wx - wr):int(wx + wr)]; z[:] = hexc('ffcc60') * (.4 + .6 * die); z[int(wr) - 1:int(wr) + 1] = z[:, int(wr) - 1:int(wr) + 1] = hexc('6c3414')
    cs = COWS[mode]
    for i, (x, y, k, fl) in enumerate(((196, 694, .48, 1), (256, 704, .54, -1), (232, 668, .4, 1))):
        s = cs[0][:, ::fl]; a[int(y) - 2:int(y) + 2, int(x - 40 * k):int(x + 44 * k)] *= .6; paste(a, s, x, y, .03 * np.sin(t * 2.3 + i * 2) * (mode != 'dawn'), (85, 112), k)
    if mode == 'dusk':
        glow(a, 228, 800, 150, 'ff8030', .5 + .06 * np.sin(t * 17)); flame(a, 228, 806, 1., t)
        for i in range(18): g = R[i + 90]; q = (t * .3 + g[0]) % 1; puff(a, 228 + 50 * q + 12 * np.sin(q * 7 + i), 780 - 330 * q, 8 + 26 * q, pal('5c4868 8c7088 b898a0 dcb8ac'), .55 * (1 - q), i)
        for x, y, s, k, w in ((180, 830, MAN, .95, 0), (292, 822, WOMAN, .88, 0)): a[y - 2:y + 3, x - 16:x + 18] *= .6; paste(a, s, x, y + .8 * np.sin(t * 3 + x), .03 * np.sin(t * 2.6 + x), (30, 116), k)
        x = 420 - 60 * (t - 2.05); s = tint(WOMAN, [.8, 1.1, .7]); a[856:861, int(x) - 16:int(x) + 16] *= .6; paste(a, s, x, 858 - 3 * abs(np.sin(t * 8)), .05 * np.sin(t * 8), (30, 116), 1.)
        for i in range(9): x, y = 60 + 90 * (t - 2) + 22 * i, 120 + 9 * abs(i - 4) + 14 * np.sin(t + i * .2); q = 5 * np.sin(t * 11 + i); lines(a, [([(x - 7, y - q), (x, y), (x + 7, y - q)], '1c1430', 2)])
    if mode == 'night' and t < 24:                               # the cloud comes over the edge and down the track
        fr = ss(18.9, 21.9, t) * 1.02; c = FOAM['gas']; L = []
        for i in range(230):
            g = R[i]; s = (g[0] + .32 * (t - 19)) % 1 * fr; x, y = path(s); wd = 20 + 46 * np.exp(-s * 9) + 266 * s ** 1.3; edge = ss(fr, fr - .12, s); x += (g[1] - .5) * 2 * wd * (.55 + .45 * edge); y += -6 + 16 * np.sin(t * 2.4 + i) * s - 26 * s * g[2]; L.append((y, x, 9 + 62 * s * (.5 + .6 * g[3]), .97 if g[4] < .8 else .6, i))
        for i in range(44): g = R[i + 240]; q = (t * .5 + g[0]) % 1; f = ss(18.7, 19.3, t); L.append((226 + 40 * q + 12 * g[2] + 40 * (1 - f), path(0)[0] + (g[1] - .5) * 170 * (1 - .35 * q) * (1 - .3 * g[2]), 11 + 11 * g[3], min(4 * q, 1, 4 * (1 - q)), i))      # brimming over the rim
        for y, x, r, k, i in sorted(L): puff(a, x, y, r, c, k, i, .05 * np.sin(t * 2 + i))
    elif mode == 'night':                                        # all of it under gas
        for y, i in sorted((430 + 560 * R[i, 0], i) for i in range(150)):
            g = R[i]; puff(a, (g[1] * 760 + t * 26 * (.6 + g[2])) % 740 - 100, y + 9 * np.sin(t * 1.5 + i), 24 + 50 * (y - 380) / 560 * (.6 + .5 * g[3]), FOAM['gas'], .5 * ss(425, 540, y) + .16 * (y > 760), i, -.05)
    elif mode == 'dawn':
        for i in range(26): g = R[i + 30]; puff(a, (g[1] * 760 + t * 13) % 740 - 100, 500 + 400 * g[0] + 6 * np.sin(t + i), 26 + 40 * g[3], DUSTF['dawn'], .42 * (1 - ss(27, 29.4, t) * .7) * (.4 + .6 * g[2]), i, .1)
        f = ss(27.3, 29.3, t); x, y = 391 - 62 * f, 744 + 46 * f; a[int(y) - 2:int(y) + 3, int(x) - 18:int(x) + 30] *= .62; st = abs(np.sin(f * 15)) * (0 < f < 1); paste(a, LONE[:, ::-1], x, y - 2.5 * st, .07 * np.sin(f * 15) * (f < 1), (30, 116), .92)
        for j in range(5): an = .9 + .22 * j + .02 * np.sin(t); q = (np.abs((X - 400) * np.sin(an) - (Y - 196) * np.cos(an)) < 16 + .05 * (Y - 196)) & (Y > 200) & (B4 < .16) & ((X - 400) * np.cos(an) + (Y - 196) * np.sin(an) > 0); a[q] = a[q] * .6 + hexc('fff0c0') * .4
    return a


# ------------------------------------------------------------------ down through the lake
LAYER = 1560                                                     # top of the gas-rich water
CX = (206, 256, 304, 346)
SC = [tuple(z.astype(float) for z in (np.asarray(Image.fromarray(CO2.astype('uint8')).resize((n, n), Image.BOX)).copy(),))[0] for n in (18, 26)]
for z in SC: z[..., 3] = np.where(z[..., 3] > 110, 255, 0)
OFF = [(4.5, 0), (5.0, 60), (6.3, 1500), (7.0, 1740), (11.15, 1330), (12.9, 1240), (13.35, 1180), (15.2, 300), (16.2, 0)]
off = lambda t: float(np.interp(t, *zip(*OFF)))

_y = np.arange(len(TALL))[:, None, None]                         # the same lake by moonlight; the deep is dark either way
NIGHT = TALL * np.where(_y < SURF - 1, hexc('1c3460') / 255, 1 - (1 - hexc('2c5890') / 255) * np.clip(1 - (_y - SURF) / 850, 0, 1))


def streaks(a, o, segs, c):                                      # specks racing past, in the water only
    b = a.copy(); lines(b, [(p, c, 1) for p in segs]); y = Y + int(o); w = wall(y) + 4; m = (y > SURF + 2) & (X > w) & (X < W - w); a[m] = b[m]


def section(t):
    o = off(t); up = t > 11; a = (NIGHT if up else TALL)[int(o):int(o) + H].copy(); stir = ss(11.5, 13.3, t); foam = FOAM['night' if up else 'day']
    for i in range(300):                                         # dissolved gas, kept below the layer line
        g = R[i]; y = LAYER + (BED - LAYER - 20) * g[1] + 7 * np.sin(t * 2 + i); w = wall(y) + 22; x = w + (W - 2 * w) * g[0] + 8 * np.sin(t * 1.3 + i * 2)
        if t < 7.9: y = BED - (BED - y) * ss(4.8, 7.2, t + .5 * g[2])
        if up: d = np.exp(-((x - 270) / 90) ** 2); y -= 210 * stir * d * (1 - (y - LAYER) / 900); x += 34 * stir * np.sin(t * 7 + y / 40) * d
        if -20 < y - o < H + 20: paste(a, SC[i % 2], x, y - o, .6 * np.sin(t + i), (9, 9) if i % 2 == 0 else (13, 13))
    yy = np.arange(W); ly = LAYER - o + 5 * np.sin(yy / 24. + t * 2) - 230 * stir * np.exp(-((yy - 270) / 80.) ** 2) * up; w = wall(LAYER) + 8
    m = (np.abs(Y - ly[None]) < 1.6) & (X > w) & (X < W - w) & (np.sin(X / 4) > -.3); a[m] = hexc('a898e8')
    for j, x0 in enumerate(CX):                                  # seeping in through the cracks
        for i in range(12): q = (t * .55 + i / 12 + j * .1) % 1; y = 2590 - 560 * q; x = CRACK(x0, y) if y > BED else CRACK(x0, BED) + 14 * np.sin(y / 20 + i); circle(a, x, y - o, 3.5 + 3 * (y < BED), 'ffe0b0' if y > BED else 'b8d8ff', None, 1.2) if y > BED - 110 else None
    if t < 7.2:                                                  # falling fast
        L = 6 + 46 * bump(t, 5.8, .6); streaks(a, o, [[(g[0] * W, y), (g[0] * W, y + L)] for g in R[400:446] for y in [(g[1] * 1300 - 2.2 * o) % 1100 - 70]], '90d8e0')
        for i in range(5): g = R[i + 60]; x = g[0] * 300 + 120 + 30 * np.sin(t * 2 + i); y = SURF + 90 + 190 * g[1] - o; s = 1 if i % 2 else -1; k = (np.hypot((X - x) / 15, (Y - y) / 5) < 1) | ((np.abs(Y - y) < (x - X) * s * .6 - 6) & ((x - X) * s < 22) & ((x - X) * s > 8)); a[k] = hexc('1c5878')
    if up:                                                       # bubbles are born, and pull more water up behind them
        head = float(np.interp(t, (12.3, 13.3, 14.6, 16.0), (1420, 1230, 760, 300)))
        for i in range(210 if t > 13 else 110):
            g = R[i + 200]; q = (g[0] + t * 1.1) % 1; y = 1700 - (1700 - head) * q if t > 12.3 else 1560 - 130 * q * stir
            r = (2 + 24 * ((1700 - y) / 1400) ** 1.3 * (.4 + .9 * g[1])) * ss(11.9, 12.6, t); wd = 16 + 125 * ((1700 - y) / 1400) ** .8
            x = 270 + (g[2] - .5) * 2 * wd + 9 * np.sin(y / 30 + i)
            if r > 1.2 and -40 < y - o < H + 40:
                if i % 3 == 0 and r > 7: puff(a, x, y - o, r * 1.25, foam, .75, i)
                else: circle(a, x, y - o, r, 'b8d8e8', '4c70a0', max(r * .1, 1)); dots(a, x - r * .35, y - o - r * .4, int(r > 9) + int(r > 18), 'ffffff')
        if t > 13.2:
            streaks(a, o, [[(x, y), (x, y + 40)] for g in R[640:670] for x, y in [(270 + (g[1] - .5) * 330, H - (H + 90) * ((t * 1.8 + g[0]) % 1))]], '80a8c8')
            hy = head - o; [puff(a, 270 + (R[i, 0] - .5) * 250, hy + 50 * R[i, 1] + 12 * np.sin(t * 9 + i) + .0014 * ((R[i, 0] - .5) * 250) ** 2, 26 + 26 * R[i, 2], foam, .95, i, .06) for i in range(26)]
    return a


def pipe_scene(t):
    o = float(np.interp(t, (31.5, 31.9, 33.3, 33.9), (1740, 1500, 120, 0))); a = TPIPE[int(o):int(o) + H].copy()
    for i in range(150): g = R[i]; y = LAYER + (BED - LAYER - 20) * g[1]; w = wall(y) + 22; x = w + (W - 2 * w) * g[0] + 6 * np.sin(t + i); (-20 < y - o < H + 20) and (abs(x - 270) > 24) and paste(a, SC[i % 2], x, y - o, .6 * np.sin(t + i), (9, 9) if i % 2 == 0 else (13, 13))
    for i in range(44): q = (t * 1.3 + i / 44) % 1; y = BED - 110 - (BED - 20 - SURF) * q; r = 1.5 + 6.5 * q; (-9 < y - o < H + 9) and circle(a, 270 + 2 * np.sin(i), y - o, r, 'f0ffff', 'a0e0f0', 1.3)
    for i in range(12): q = (t * 1.5 + i / 12) % 1; an = np.pi * (i * .618 % 1); rr = 120 * (1 - q); y = BED - 100 + rr * np.sin(an); paste(a, SC[i % 2], 270 + rr * np.cos(an), y - o, t * 3 + i, (9, 9) if i % 2 == 0 else (13, 13))
    for i in range(90): g = R[i + 300]; q = (t * 1.4 + g[0]) % 1; sp = (g[1] - .5) * 2; y = SURF - 78 - 200 * (1 - (1 - q) ** 2) + 120 * q * q * abs(sp); puff(a, 270 + sp * (4 + 54 * q), y - o, 7 + 15 * q, FOAM['day'], 1 - .4 * q, i, .1)
    streaks(a, o, [[(g[1] * W, y), (g[1] * W, y + 30 * bump(t, 32.6, .7) + 3)] for g in R[640:674] if abs(g[1] * W - 270) > 30 for y in [H * (1 - (t * 1.6 + g[0]) % 1)]], '90d8e0')
    return a


# ------------------------------------------------------------------ pressed in
def molecules(t):
    a = np.zeros((H, W, 3)); a[:] = tone(np.clip(.5 - np.hypot((X - 270) / 620, (Y - 480) / 800) * .6 + .06 * n1 + .05 * np.sin(X / 30 + t * 2 + n1), 0, .99), pal('060a20 0c1638 142a5c 204484'), .8); sq = 1 - .09 * ss(7.95, 8.5, t) - .012 * np.sin(t * 26)
    for j in range(14):
        for i in range(9):
            g = R[j * 9 + i]; x, y = 270 + ((i - 4 + .5 * (j % 2)) * 74 + 7 * np.sin(t * 9 + i * 2 + j)) * sq, 480 + ((j - 6.5) * 74 + 7 * np.cos(t * 8 + j * 3 + i)) * sq; co = (i * 2 + j * 3) % 5 == 0 or (i + j * 2) % 7 == 0
            if co: d = np.hypot(X - x, Y - y); m = (d < 46) & (B4 < .5 * (1 - d / 46)); a[m] = a[m] * .4 + hexc('ff6050') * .6
            paste(a, CO2 if co else H2O, x, y, g[0] * 6 + .5 * np.sin(t * 5 + i + j), (30, 30), 1.3 if co else 1.15)
    for s in range(4):                                           # the weight of the lake on every side
        for k in range(4):
            q = (t * 2.2 + k * .1) % 1; d = (104 if s % 2 else 172) + 50 * q; p = 108 + k * (108 if s % 2 else 230); x, y, dx, dy = ((W / 2 + (k - 1.5) * 92, d + 24, 0, 1), (W - d, 480 + (k - 1.5) * 140, -1, 0), (W / 2 + (k - 1.5) * 92, H - d, 0, -1), (d, 480 + (k - 1.5) * 140, 1, 0))[s]
            if 0 < x < W: z = [(x - dx * 26 - dy * 7, y - dy * 26 - dx * 7), (x + dx * 2 - dy * 7, y + dy * 2 - dx * 7), (x + dx * 2 - dy * 17, y + dy * 2 - dx * 17), (x + dx * 26, y + dy * 26), (x + dx * 2 + dy * 17, y + dy * 2 + dx * 17), (x + dx * 2 + dy * 7, y + dy * 2 + dx * 7), (x - dx * 26 + dy * 7, y - dy * 26 + dx * 7)]; m = poly(z, smooth=False); a[m] = hexc('ffd060'); a[m & ~binary_erosion(m, iterations=2)] = hexc('7c3810')
    return a


OPEN = 10.35
def bottle(t):
    a = TABLE.copy(); u = t - OPEN; sh = (7 * np.sin(t * 46)) * ss(9.5, 9.7, t) * (1 - ss(10.1, 10.25, t)); z = blank(); lv = 372 if u < 0 else 372 + 150 * (1 - np.exp(-u * 1.6))
    z[BOT] = [*hexc('88c0b0'), 255]; z[BIN] = [*hexc('1c4c50'), 255]; lq = BIN & (Y > lv); c = tone(np.clip(.62 - ((X - 255) / 130) ** 2 * .4 + .1 * n2 + .1 * np.sin(Y / 40 + t * 3), 0, .99), pal('5c1404 a03408 dc6414 ff9c30 ffd070'), .6); z[lq, :3] = c[lq]
    den = 40 if u < -.9 else 120
    for i in range(den if u < 0 else 190):
        g = R[i + 100]; q = (t * (.5 if u < 0 else 2) + g[0]) % 1; y = 806 - (806 - lv) * q; x = 270 + (g[1] - .5) * 176; r = (2 + 3 * g[2]) * (1 if u < 0 else 1 + 1.6 * q)
        if lq[int(min(y, 815)), int(np.clip(x, 0, W - 1))]: circle(z[..., :3], x, y, r, 'fff0c8', 'ffd890', 1.1)
    lb = BIN & (Y > 560) & (Y < 690); z[lb, :3] = tone(np.clip(.7 - ((X - 250) / 140) ** 2 * .5, 0, .99), pal('0c2c5c 1c5494 3c88c8 90c8e8'), .4)[lb]; ww = lb & (np.abs(Y - 625 - 12 * np.sin(X / 24)) < 11); z[ww, :3] = hexc('f4fcff')
    k = BIN & (np.abs(X - 196 - 16 * np.sin((Y - 400) / 90)) < 6) & (Y > 440) & (Y < 800); z[k, :3] = z[k, :3] * .4 + 150; k = (np.abs(X - 246) < 3) & (Y > 262) & (Y < 380); z[k, :3] = hexc('d8f4ec'); z[BOT & ~binary_erosion(BOT, iterations=2), :3] = hexc('0c2428')
    a[812:826, 196:366] *= .5
    if u >= 0:
        L = []
        for i in range(190):
            g = R[i]; P = .8; q = (t / P + g[0]) % 1
            if u - q * P < 0: continue
            sp = (g[1] - .5) * 2; f = 1 - (1 - q) ** 2; x = 270 + sp * (12 + 190 * q ** 1.4); y = 384 - (200 + 90 * g[2]) * f + 560 * q ** 2.6 * abs(sp); L.append((-q, x, y, 12 + 26 * q, 1 - .5 * max(q - .5, 0), i))
        for _, x, y, r, k, i in sorted(L): puff(a, x, y, r, pal('b86820 e8a040 ffd890 fff4d8 ffffff'), k, i, .1)
    paste(a, z, 270 + sh, 818, sh * .008, (270, 818), .78)
    cx, cy, an = (270 + sh * 1.5, 376, sh * .008) if u < 0 else (270 + 330 * u, 376 - 900 * u + 900 * u * u, 11 * u)
    cap = blank(40, 100); k = poly([(8, 34), (12, 8), (88, 8), (92, 34)], 40, 100, False); put(cap, k, '4c0808 a81c18 e84838 ffb098', 12, .14 * (np.sin(X[:40, :100] * .9) > 0), .3); paste(a, cap, cx, cy, an, (50, 24), .78)
    return a


# ------------------------------------------------------------------ the lamp
def lamp_scene(t):
    die = ss(21.9, 23.25, t); fl = (1 - die) * (1 + .07 * np.sin(t * 23) + .05 * np.sin(t * 37)); gone = t > 23.25; fl = 0 if gone else max(fl, .13)
    a = ROOM.copy(); v = VAL['night']; py = int(6 * np.sin(t * .8)); a[WIN] = np.roll(v, (-40, py), (0, 1))[WIN]; fog = ss(21.3, 22.4, t); z = a.copy()
    for y, i in sorted((250 + 460 * R[i, 0], i) for i in range(70)): g = R[i]; puff(z, (g[1] * 700 + t * 40) % 640 - 50, y + 220 * (1 - fog), 30 + 40 * g[2], FOAM['gas'], .85, i)
    a[WIN] = z[WIN]; a[BAR] = tone(np.clip(.5 + .2 * np.sin((X + Y) / 5), 0, .99), pal('2c1408 5c3014 905824'), .5)[BAR]
    d = np.hypot(X - 270, (Y - 500) * .9); out = ~WIN | BAR; L = .25 + 1.0 * fl * np.exp(-(d / 330) ** 2); L = np.floor(L * 9 + B4 * .9) / 9; cold = np.array([.55, .75, 1.25]); warm = np.array([1.12, 1., .8]); w = np.clip(fl * 1.4, 0, 1); a[out] = (a * L[..., None] * (warm * w + cold * (1 - w)))[out]
    k = WIN & ~BAR; a[k] = a[k] + hexc('ff9838') * (.16 * fl * np.exp(-(d / 200) ** 2))[k][:, None]
    s = LAMP.copy(); m = s[..., 3] > 0; lit = .3 + .8 * fl * np.exp(-((Y - 500) / 190) ** 2); s[..., :3] *= lit[..., None] * (np.array([1.1, 1, .85]) * w + np.array([.6, .8, 1.3]) * (1 - w)); a[m] = s[m, :3]
    g = GLASS & ~m; a[g] = a[g] * .78 + np.array([22, 26, 30]) + hexc('ffb040') * (.5 * fl * np.exp(-(np.hypot(X - 270, Y - 490) / 70) ** 2))[g][:, None]; e = GLASS & ~binary_erosion(GLASS, iterations=2); a[e] = a[e] * .5 + np.array([90, 96, 100]) * (.5 + .6 * fl); k = (np.abs(X - 236 - ((Y - 470) / 60) ** 2 * 2) < 3) & (Y > 400) & (Y < 540); a[k] = a[k] * .4 + 130 * (.5 + .5 * fl)
    a[548:572, 264:276] = hexc('3c2c28'); a[546:550, 266:274] = hexc('ff7020' if t < 23.9 and not gone else 'b03818' if t < 23.8 else '302020')
    if fl:
        h = 92 * fl + 8; wv = 5 * np.sin(t * 15) * (1 + 2 * die)
        for c, q in (('e85010', 1.), ('ff9820', .8), ('ffd850', .58), ('fffbe0', .34)): p = poly([(270 - 20 * q * (.4 + .6 * fl), 540), (270 - 15 * q * (.4 + .6 * fl), 548 - h * q * .5), (270 + wv * q, 548 - h * q), (270 + 15 * q * (.4 + .6 * fl), 548 - h * q * .5), (270 + 20 * q * (.4 + .6 * fl), 540), (270, 550)]); a[p] = hexc(c)
        ht = 548 - h * .2; p = np.hypot((X - 270) / (9 * fl + 2), (Y - ht) / (7 * fl + 2)) < 1; a[p & (B4 < .7)] = hexc('5090f0')
    else:
        for i in range(16): gq = R[i]; q = (t - 23.25) * .8 - i * .045; (0 < q < 1) and puff(a, 270 + 16 * np.sin(q * 7 + i * .2) * q, 540 - 330 * q, 5 + 15 * q, pal('384458 607088 98a8b8'), .75 * (1 - q), i)
    for i in range(90):                                          # gas slides over the sill and falls into the room
        gq = R[i + 50]; q = (t * .5 + gq[0]) % 1
        if t - 22.1 < q / .5 * .6: continue
        x = 70 + 400 * gq[1]; y = 630 + 20 * q if q < .3 else 636 + 480 * (q - .3) ** 1.5; puff(a, x + 14 * np.sin(t * 2 + i), y, 20 + 34 * q, FOAM['gas'], .5 * min(q * 5, 1), i, -.06 - .1 * (1 - w))
    return a


def kivu_scene(t):
    a = KIVU.copy(); glow(a, 200, 220, 150, 'ff5818', .35 + .12 * np.sin(t * 5))
    for i in range(16): g = R[i]; q = (t * .3 + g[0]) % 1; puff(a, 200 + 70 * q + (g[1] - .5) * 30, 222 - 180 * q, 10 + 26 * q, pal('4c1c38 84304c c05040 f09050'), .7 * (1 - q), i)
    water(a, 'night', t, 1., False)
    for x, y, c, p in CITY:
        b = np.sin(t * 5 + p) > -.85; b and dots(a, x, y, 0 if y < 425 else int(p > 3), c)
        if y > 428 and b: L = int(26 + 60 * (p / 6)); k = slice(446, 446 + L); z = a[k, max(x - 1, 0):x + 1]; w = (np.sin(np.arange(L) * 1.1 + t * 9 + p) > 0) & (np.arange(L) % 2 == 0); z[w] = z[w] * .4 + hexc(c) * .6
    for i in range(3): x = (90 + 190 * i + t * (9 + 4 * i)) % 560; y = 540 + 84 * i; s = .8 + .4 * i; lines(a, [([(x - 24 * s, y - 4 * s), (x - 16 * s, y + 3 * s), (x + 16 * s, y + 3 * s), (x + 25 * s, y - 5 * s)], '100810', int(5 * s)), ([(x - 4, y), (x - 4, y - 13 * s)], '100810', int(4 * s))]); dots(a, x + 11 * s, y - 9 * s, 1, 'ffe890'); glow(a, x + 11 * s, y - 4, 40, 'ffa040', .5)
    f, k = FRONT['night']; a[k] = f[k]; return a


# ------------------------------------------------------------------ the cut
F.ACC, F.BRIGHT, F.FLASH = '9ce0f0', (lake_scene, section, pipe_scene, bottle, village, molecules, kivu_scene), (.1, 16.1)
F.REW = (99, 99, 0, 0); F.NOWIPE = (21.65,)
F.HITS = [(.1, 15), (OPEN, 9), (12.4, 5), (13.35, 6), (16.05, 16), (17.0, 6), (33.9, 5)]
F.SHOTS = [
    (0, lake_scene, [(0, 265, 470, 1.22), (.1, 265, 470, 1.22), (.28, 265, 400, 1.75), (.9, 268, 420, 1.3), (2.1, 275, 440, 1.02)]),
    (2.05, village, [(2.05, 236, 800, 3.0), (2.8, 240, 740, 1.5), (3.7, 262, 560, 1.18), (4.55, 268, 300, 2.3)]),
    (4.5, section, [(4.5, 270, 330, 1.7), (5.0, 270, 480, 1.1), (6.3, 270, 480, 1.0), (7.0, 270, 500, 1.15), (7.6, 272, 440, 1.6), (7.95, 274, 400, 5)]),
    (7.9, molecules, [(7.9, 270, 480, 4.2), (8.35, 270, 480, 1.35), (9.1, 290, 500, 1.55), (9.55, 270, 480, 1.0)]),
    (9.5, bottle, [(9.5, 270, 660, 2.6), (9.85, 270, 560, 1.34), (10.3, 270, 555, 1.45), (10.5, 270, 480, 1.05), (11.2, 270, 420, 1.3)]),
    (11.15, section, [(11.15, 270, 620, 2.2), (11.9, 270, 480, 1.15), (12.8, 270, 430, 1.5), (13.4, 270, 480, 1.3), (14.2, 270, 470, 1.0), (15.3, 270, 450, 1.15), (16.05, 270, 330, 2.1)]),
    (16.0, lake_scene, [(16.0, 262, 560, 2.3), (16.15, 262, 540, 2.0), (16.6, 265, 410, 1.1), (17.6, 270, 400, 1.02), (18.3, 300, 420, 1.3), (19.05, 440, 420, 2.5)]),
    (19.0, village, [(19.0, 268, 270, 3.0), (19.6, 268, 330, 1.7), (20.6, 262, 520, 1.1), (21.3, 255, 590, 1.3), (21.7, 340, 720, 2.9)]),
    (21.65, lamp_scene, [(21.65, 270, 470, 1.0), (22.4, 270, 480, 1.25), (23.2, 270, 500, 1.75), (23.9, 270, 490, 1.5), (24.35, 270, 440, 1.25)]),
    (24.3, village, [(24.3, 330, 660, 2.4), (25.1, 260, 620, 1.3), (26.2, 262, 520, 1.05), (26.9, 268, 420, 1.25)]),
    (26.85, village, [(26.85, 380, 240, 1.9), (27.5, 320, 500, 1.1), (28.6, 320, 660, 1.5), (29.45, 325, 720, 2.1)]),
    (29.4, lake_scene, [(29.4, 300, 640, 2.4), (30.1, 275, 560, 1.15), (31.0, 260, 540, 1.3), (31.65, 265, 620, 2.6)]),
    (31.6, pipe_scene, [(31.6, 270, 480, 2.0), (32.0, 270, 500, 1.15), (33.2, 270, 480, 1.05), (33.95, 270, 270, 1.7)]),
    (33.9, lake_scene, [(33.9, 270, 560, 2.4), (34.6, 272, 470, 1.35), (35.4, 285, 450, 1.1), (36.05, 290, 430, 1.35)]),
    (36.0, kivu_scene, [(36.0, 210, 250, 2.2), (36.6, 270, 440, 1.15), (37.3, 290, 500, 1.2), (37.75, 300, 600, 2.3)]),
    (37.7, lake_scene, [(37.7, 400, 200, 2.0), (38.4, 330, 430, 1.25), (39.3, 268, 560, 1.75), (39.72, 264, 560, 1.9), (40, 265, 470, 1.22), (41, 265, 470, 1.22)]),
]
_c = lambda x, yw: (lambda t: (x, yw - off(t)))
F.LABELS = [
    ('LAKE NYOS', 'KILLED 1746 PEOPLE IN ONE NIGHT', .45, 1.95, 'l', lambda t: (262, 560)),
    ('NYOS VILLAGE', 'SAT IN THE VALLEY BELOW', 2.55, 4.25, 'l', lambda t: (366, 650)),
    ('MAGMA FAR BELOW', 'LEAKS CO2 INTO THE LAKE', 6.1, 7.75, 'l', lambda t: (CRACK(256, 2300), 2300 - off(t))),
    ('DEEP WATER PRESSURE', 'KEEPS THE GAS DISSOLVED', 8.0, 9.45, 'l', None),
    ('LIKE SHAKEN SODA', 'OPEN IT AND THE GAS RUSHES OUT', 9.7, 11.1, 'l', None),
    ('THE DEEP WATER STIRRED', 'NOBODY IS SURE WHY', 11.5, 13.2, 'l', lambda t: (270, LAYER - 230 * ss(11.5, 13.3, t) - off(t))),
    ('GAS LIFTS THE WATER', 'AND PULLS UP EVEN MORE', 13.65, 15.6, 'l', lambda t: (270, float(np.interp(t, (12.3, 13.3, 14.6, 16.0), (1420, 1230, 760, 300))) + 60 - off(t))),
    ('CO2 CLOUD', 'SHOT UP AT NEARLY 100 KM AN HOUR', 16.45, 18.6, 'l', lambda t: (262, 330)),
    ('HEAVIER THAN AIR', 'IT POURED DOWN THE VALLEYS', 19.35, 21.35, 'l', lambda t: path(max(ss(18.9, 21.9, t) * .8, .02))),
    ('OIL LAMPS WENT OUT', 'CO2 PUSHED THE OXYGEN AWAY', 22.45, 24.15, 'l', lambda t: (270, 530)),
    ('UP TO 25 KM AWAY', 'PEOPLE DIED IN THEIR SLEEP', 24.7, 26.6, 'l', None),
    ('SURVIVORS WOKE UP', '6 TO 36 HOURS LATER', 27.2, 29.15, 'l', lambda t: (391 - 62 * ss(27.3, 29.3, t), 690 + 46 * ss(27.3, 29.3, t))),
    ('THE LAKE TURNED RUSTY', 'IRON ROSE FROM THE DEEP', 29.7, 31.45, 'l', lambda t: (230, 560)),
    ('NOW A PIPE', 'LETS THE GAS OUT SLOWLY', 31.85, 33.65, 'l', lambda t: (270, 560)),
    ('IT RUNS BY ITSELF', 'RISING GAS PUMPS THE WATER', 34.1, 35.85, 'l', lambda t: (270, 440)),
    ('LAKE KIVU HOLDS GAS TOO', '2 MILLION PEOPLE LIVE NEAR IT', 36.1, 37.6, 'l', None),
]


def chips(t):
    c = lambda a, b, lo, hi: int(round(lo + (hi - lo) * lin(a, b, t))); dp = '%d M DEEP' % np.clip(round(depth(off(t) + (480 if t < 11 else 300))), 0, 208)
    if t < 2.05 or t >= 37.9: return ('21 AUG 1986', 'slow'), None
    if t < 4.5: return ('THAT EVENING', 'ff'), None
    if t < 7.9: return ('FOR YEARS', 'ff'), dp if t < 6.9 else '208 M DEEP'
    if t < 9.5: return ('FOR YEARS', 'ff'), '208 M DEEP'
    if t < 11.15: return None, None
    if t < 13.35: return ('9.30 PM', 'slow'), '208 M DEEP'
    if t < 16: return ('9.30 PM', 'slow'), '%d M DEEP' % max(round(depth(float(np.interp(t, (13.3, 14.6, 16.0), (1230, 760, SURF))))), 0)
    if t < 19: return ('9.30 PM', 'slow'), None
    if t < 21.65: return ('MINUTES LATER', 'ff'), None
    if t < 24.3: return ('THAT NIGHT', 'slow'), None
    if t < 26.85: return ('THAT NIGHT', 'ff'), '%d KM' % c(24.4, 26.2, 0, 25)
    if t < 29.4: return ('HOUR %d' % c(27, 29, 6, 36), 'ff'), None
    if t < 31.6: return ('DAYS LATER', 'ff'), None
    if t < 33.9: return ('SINCE 2001', 'ff'), None
    if t < 36: return ('SINCE 2001', 'ff'), '%d M HIGH' % c(33.9, 34.7, 0, 45)
    return ('TODAY', 'ff'), None


F.chips = staticmethod(chips)
if __name__ == '__main__': sheet(sys.argv)
