"""One stubbed toe - a nail is torn off and grows back. Story time in seconds, 40 in all."""
import sys
import toe as T
from toe import *
from scipy.spatial import Delaunay
import film
from film import F, bump, dots, lines, circle, frame, sheet
SPEED = F.SPEED = 1.2; F.FRAMES = 1000; F.ACC = 'ffe0a0'
R = rng(9).random((900, 5)); RIP, HITT = 8.33, .2
at = lambda K, t: float(np.interp(t, *zip(*K)))
mid = lambda s: (s.shape[1] / 2, s.shape[0] / 2)


# ------------------------------------------------------------------ the bedroom
def pose(t):
    """where the foot is: shift and tilt about the ankle"""
    if t > 33: t2 = t; return (at([(33, -34), (36.5, -34), (37.1, -60), (38.4, -285), (40, -46)], t2), at([(33, 0), (36.5, 0), (37.1, -36), (38.6, -60), (39.6, -18), (40, -10)], t2) - 3 * abs(np.sin(t * 7)) * bump(t, 35.2, .5), at([(33, 0), (36.5, 0), (37.2, .2), (38.6, .12), (40, .04)], t2) - .05 * abs(np.sin(t * 7)) * bump(t, 35.2, .5))
    if t < HITT: q = 1 - t / HITT; return -46 * q, -10 * q, .04 * q
    u = t - HITT; sh = np.exp(-u * 3) * np.sin(u * 46); tr = np.sin(t * 38) * 1.3 * ss(.5, 1, t)
    return -34 * ss(.04, .5, u) + 5 * sh + tr, -34 * ss(.1, .55, u) - 16 * bump(u, .45, .2), -.15 * ss(.05, .5, u) + .03 * sh


def bedroom(t):
    a = ROOM.copy(); dx, dy, an = pose(t); hurt = HITT <= t < 30; c, s = np.cos(an), np.sin(an)
    world = lambda x, y: (190 + dx + (x - 190) * c - (y - 520) * s, 520 + dy + (x - 190) * s + (y - 520) * c)
    paste(a, SLIP, 24, 822); k = np.exp(-max(t - HITT, 0) * 9) * (t >= HITT) * (t < 30); paste(a, BED, 5 * k * np.sin(t * 70), 0, .006 * k * np.sin(t * 70))
    x, y = world(250, 752); sh = (np.hypot((X - 250 - dx) / 168, (Y - 764) / 17) < 1 - .3 * min(-dy / 60, 1)) & (B4() < .75); a[sh] = a[sh] * .5
    if hurt and t > .9:                                          # a few drops on the boards
        g = .3 + .7 * ss(.9, 2.2, t); k = np.hypot((X - 356) / (30 * g), (Y - 772 - 1.5 * np.sin(X / 4)) / (7 * g)) < 1; a[k] = hexc('a81828'); a[k & (Y < 770)] = hexc('e03c44')
        for i in range(5): q = (t * 1.9 + i / 5) % 1; x, y = world(392, 742); y += (770 - y) * q * q; dots(a, x - 8 + 4 * (i % 3), y, 2, 'd02838')
    paste(a, FOOTH if hurt else FOOT, 190 + dx, 520 + dy, an, (190, 520))
    if hurt and t < 2.9:                                         # the nail leaves, spins and lands on the floor
        u = min(t - HITT, .94); x, y = 376 - 150 * u, 700 - 520 * u + 712 * u * u; b = t - HITT - .94
        if b > 0: x -= 34 * min(b, .3); y -= 30 * np.sin(np.pi * min(b / .3, 1))
        paste(a, FLY, x, y, .3 - 15 * u - (4.4 * min(b / .3, 1) if b > 0 else 0), (32, 14), 1)
        u = t - HITT; x0, y0 = 398, 704
        if u < .34:                                              # the knock
            r = 16 + 190 * u; lines(a, [([(x0 + r * .6 * np.cos(q), y0 + r * .6 * np.sin(q)), (x0 + r * 1.1 * np.cos(q), y0 + r * 1.1 * np.sin(q))], 'fff4b8' if i % 2 else 'ffb040', 4) for i, q in enumerate(np.arange(11) * TAU / 11 + .2)])
        for i in range(26):
            g = R[i]; v = 260 * (.3 + g[0]); q = -np.pi * (.15 + .8 * g[1]); x, y = x0 - 8 + v * np.cos(q) * u, y0 + v * 1.2 * np.sin(q) * u + 640 * u * u
            if y < 800: dots(a, x, y, 1 + i % 3 // 2, ('d82838', 'ff7060', 'dca060', 'b0602c')[i % 4])
        x, y = world(388, 706)
        for i in range(3): q = (t * 1.5 + i / 3) % 1; t > .7 and circle(a, x, y, 12 + 54 * q, 'ff5848', None, 2.4 * (1 - q))      # it throbs
    if t > 33:
        q = bump(t, 34.7, .35); x, y = world(390, 696)
        if q > .1: lines(a, [([(x - 20 * q, y), (x + 20 * q, y)], 'ffffff', 2), ([(x, y - 24 * q), (x, y + 24 * q)], 'ffffff', 2), ([(x - 8 * q, y - 8 * q), (x + 8 * q, y + 8 * q)], 'fff0b0', 2), ([(x - 8 * q, y + 8 * q), (x + 8 * q, y - 8 * q)], 'fff0b0', 2)])
    sp = t < HITT or t > 39.2
    if sp: lines(a, [([(g[0] * 330 - 40, 560 + 200 * g[1]), (g[0] * 330 + 40, 560 + 200 * g[1])], 'd8f0ff', 2) for g in R[int(t * 27) % 40 + 60:int(t * 27) % 40 + 72]])
    return a


_b4 = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (H // 4, W // 4 + 1))[:H, :W]
B4 = lambda: _b4


# ------------------------------------------------------------------ inside
ANG = [(3, 0), (4.35, 0), (4.6, .05), (5.3, .07), (5.5, .14), (6.3, .17), (6.55, .27), (7.4, .31), (7.65, .42), (8.1, .46), (RIP, .62)]
PIV = (106., float(bed(106)))
DOUT = edt(~FLESH); BEDY = bed(X); RIDGE = ss(132, 200, X[0]) * (1 - .3 * ss(415, 455, X[0])) * (1 + .1 * np.sin(X[0] / 21) + .06 * np.sin(X[0] / 9))
surf = lambda t: bed(xs) - 40 * RIDGE * ss(8.35, 10.7, t) * (1 - .12 * ss(16, 18, t)) * (1 - .1 * ss(24.4, 25.6, t)) + 1.6 * np.sin(xs / 11 - t * 7) * (1 - ss(12, 14, t))
TIPX = (X > 428) & ~FLESH & (Y > 436)
NP = 78; PX = 158 + 288 * R[:NP, 0]; PF = .08 + .84 * R[:NP, 1]; PY = np.array([bed(x) - 36 * f * RIDGE[int(x)] for x, f in zip(PX, PF)]); PT = 10.75 + 1.7 * R[:NP, 2]
_tri = Delaunay(np.c_[PX, PY * 2]); WEB = sorted({tuple(sorted((int(s[i]), int(s[j])))) for s in _tri.simplices for i, j in ((0, 1), (1, 2), (0, 2))}); WEB = [(i, j) for i, j in WEB if abs(PX[i] - PX[j]) < 44]
WT = {e: 13.35 + 1.5 * ((PX[e[0]] - 158) / 288) + .3 * R[k, 3] for k, e in enumerate(WEB)}
def _web():
    z = np.zeros((H, W, 3)); lines(z, [([(PX[i], PY[i]), (PX[j], PY[j])], 'ffffff', 2) for i, j in WEB]); return z[..., 0] > 0
WEBM = _web()
NG = 24; GX = 170 + 262 * R[200:200 + NG, 0]; GF = .25 + .85 * R[200:200 + NG, 1]; GY = np.array([bed(x) - 38 * f * RIDGE[int(x)] for x, f in zip(GX, GF)]); GK = 19.0 + 1.9 * R[200:200 + NG, 2]     # germs, and when each is eaten
FR = [(25.9, 98), (27.1, 150), (28.1, 236), (29.4, 330), (30.7, 412), (31.4, EDGE)]
SCX = np.arange(150, 462, 15); SCT = np.interp(SCX, [140, 460], [24.65, 25.75])      # the scab lifts off in week three, before the nail
def chunk(i):
    n = 30; s = blank(n, n); y, x = np.mgrid[:n, :n] - 15; a = np.arctan2(y, x); m = np.hypot(x * .8, y * 1.15) < 10 + 2.6 * np.sin(3 * a + i * 2) + 1.6 * np.sin(7 * a + i); s[m, :3] = CRUST[200 + 31 * i:230 + 31 * i, 200:230][m]; s[m & ~binary_erosion(m, iterations=1)] = [*hexc('240808'), 255]; s[m, 3] = 255; return s
CHUNK = [chunk(i) for i in range(5)]
MP = [(ROOT + 4 + 74 * g[0], 0, g) for g in R[300:318]]
along = lambda P, q: P[int(np.clip(q, 0, .999) * len(P))]


def inside(t):
    a = BASE.copy(); A = at(ANG, t) + (.006 * np.sin(t * 60) * (4.4 < t < RIP)); front = at(FR, t) if t > 25.9 else 0; nail_on = t < RIP
    beat = max(np.sin(t * 9), 0) ** 3; hurt = ss(4.5, 6, t) * (1 - ss(11, 13, t))
    # blood runs through the vessels all the time
    for i in range(22):
        q = (t * .22 + i / 22) % 1; x, y = along(ART, q); paste(a, RBC[i % 3], x, y + 2 * np.sin(i * 2), i, mid(RBC[i % 3]))
        if i < 15: x, y = along(VEIN, 1 - (t * .16 + i / 15) % 1); dots(a, x, y, 2, 'a8b8ec')
    for i, (x, yy) in enumerate(LOOPS): q = (t * .9 + i * .37) % 1; yt = bed(x) + 13; dots(a, x - 5 if q < .5 else x + 5, yy + (yt - yy) * (q * 2 if q < .5 else 2 - 2 * q), 1, 'ffd0c0')
    if 4.6 < t < 12:                                             # pain runs home along the nerve
        for i in range(int(4 + 12 * hurt)): q = 1 - (t * .75 + i / 16) % 1; x, y = along(NERVE, q); circle(a, x, y, 5, 'fff4a0', 'ffffff', 1.6); dots(a, x, y, 2, 'ffffff')
        it = []
        for i, (x, y) in enumerate(ENDS):
            if (int(t * 12) + i * 3) % 5 < 3 and (t > 6.2 or x > 330): z = [(x + (j % 2 * 2 - 1) * (4 + 3 * R[i + int(t * 12) % 50, j % 5]), y - 5 * j + 4) for j in range(6)]; it += [(z, 'a84c00', 5), (z, 'fff06c', 2)]
        lines(a, it)
    if nail_on or t < 9.6:                                       # the bed post hooks the nail
        ox = at([(3, 92), (4.35, -16)], t) + 338 * (np.cos(A) - 1) + 420 * max(t - RIP, 0) ** 1.3; b = a.copy(); paste(b, POST, ox, -5 - 338 * np.sin(A)); k = ~FLESH; a[k] = b[k]
    if nail_on:
        c, s = np.cos(A), np.sin(A); und = lambda x: (PIV[0] + (x - PIV[0]) * c + (bed(x) - PIV[1]) * s, PIV[1] - (x - PIV[0]) * s + (bed(x) - PIV[1]) * c); it = []
        if A > .01:
            torn = 0
            for i, x in enumerate(range(150, 432, 5)):           # the threads that hold it stretch and snap
                px, py = und(x); gap = bed(x) - py; lim = 15 + 26 * R[i, 3]; w = 2 * np.sin(t * 20 + i)
                if gap < lim: it.append(([(x, bed(x) + 1), ((x + px) / 2 + w, (bed(x) + py) / 2), (px, py)], 'ffd0c0' if i % 3 else 'e85870', 2))
                else: it += [([(x, bed(x) + 1), (x + w, bed(x) - 7 - 3 * R[i, 1])], 'f08c94', 2), ([(px, py), (px + w * s, py + 7 + 4 * R[i, 2])], 'ffc8b8', 2)]; torn += 1
            k = FLESH & (Y >= BEDY) & (Y < BEDY + 5) & (X > 430 - 5.2 * torn) & (X < 432); a[k] = hexc('d81c34')
            lines(a, it)
        paste(a, NAIL, PIV[0], PIV[1], -A, PIV)
    elif t < 9.4:
        u = t - RIP; paste(a, NAIL, PIV[0] - 90 * u, PIV[1] - 620 * u + 120 * u * u, -.62 - 3.4 * u, (270, 440) if u > .12 else PIV)
        for i in range(60):
            g = R[i + 400]; v = 340 * (.3 + g[0]); q = -np.pi * g[1]; x0 = 160 + 260 * g[2]; x, y = x0 + v * .5 * np.cos(q) * u, bed(x0) + v * np.sin(q) * u + 420 * u * u
            if y < bed(x0) + 4: paste(a, RBC[i % 3], x, y, g[3] * 6, mid(RBC[i % 3])) if i % 3 else dots(a, x, y, 2, 'ffb0a0')
    # ---- blood, clot, scab
    if 8.33 <= t < 31.5:
        sf = surf(t); o = 46 * min(t, 11) + 46 * 1.6 * (1 - np.exp(-max(t - 11, 0) / 1.6)); dry = ss(15.7, 17.7, t); yd = 438 + 178 * ss(9, 10.9, t) * 1
        m = (Y < BEDY + 1) & (Y > sf[None]) & (X > 132) & (X < 458) & ~FOLD & (~FLESH | (Y < BEDY)); tip = TIPX & (DOUT < (8 + 2.5 * np.sin(Y / 12 - min(t, 13) * 6)) * ss(yd + 4, yd - 26, Y)) & (t > 9)
        if t > 24.6: off = np.interp(t, [24.65, 25.75], [140, 460]); m &= X > off; tip &= off < 450
        al = m | tip; c = BLOOD[((Y + o * .8) % 240).astype(int), ((X - o) % W).astype(int)]; c = c * (1 - .42 * dry) + hexc('50200c') * .34 * dry
        cr = al & ((Y < sf[None] + 15 * dry) | tip) & (dry > .05) & (_b4 < dry * 1.3); a[al] = c[al]; a[cr] = CRUST[cr]
        ed = al & ((Y < sf[None] + 2) | tip & (DOUT > 6.5)) & (dry < .5); a[ed] = hexc('ff9488')
        if t < 14:                                               # welling up, running over the tip, dripping
            for i in range(70):
                g = R[i + 100]; q = (t * (.9 + g[2]) + g[0]) % 1; fl = 1 - ss(12, 14, t); x = 160 + 275 * g[1] + 24 * q; y = bed(x) + (sf[int(min(x, W - 1))] - bed(x)) * q * 1.12
                if fl > g[3]: paste(a, RBC[i % 3], x, y, q * 5 + i, mid(RBC[i % 3]), 1.25)
            for i in range(9):
                g = R[i + 180]; q = (t * 1.25 + g[0]) % 1
                if t > 10 and q < 1 - ss(12, 13.6, t) and t - q / 1.25 > 9.9: y = yd - 6 + (826 - yd) * q * q; x = 484 + 9 * (g[1] - .5); dots(a, x, y, 3, 'c81c30'); dots(a, x, y - 4, 1, 'ff7868')
        if 10.3 < t < 18: w = 52 * ss(10.3, 13, t); k = (np.hypot((X - 484) / max(w, 1), (Y - 829) / 6) < 1) & (Y > 824); a[k] = hexc('a01424') * (1 - .5 * dry); a[k & (Y < 827)] = hexc('e84450') * (1 - .5 * dry)
        for i in range(NP):                                      # platelets stick, turn spiky, then hold the net
            if t < PT[i] or t > 22 + 2.2 * R[i, 4]: continue
            q = ss(PT[i], PT[i] + .75, t); x0, y0 = min(LOOPS, key=lambda v: abs(v[0] - PX[i])); y0 = bed(x0) + 14; x, y = x0 + (PX[i] - x0) * q + 7 * np.sin(q * np.pi) * np.sin(i), y0 + (PY[i] - y0) * q
            if dry < .6 or PF[i] < .55: s = PLT[0 if q < .96 else 1 + i % 2]; paste(a, s, x, y, .4 * np.sin(t * 2 + i) + i, mid(s), 1 if q < .96 else 1 + .35 * bump(t, PT[i] + .85, .12))
        if 13.3 < t < 15.4:
            it = []
            for i, j in WEB:
                q = lin(WT[i, j], WT[i, j] + .28, t)
                if q > 0: it.append(([(PX[i], PY[i]), (PX[i] + (PX[j] - PX[i]) * q, PY[i] + (PY[j] - PY[i]) * q)], 'fff4c8' if q == 1 else 'ffffff', 2))
            lines(a, it)
        elif t >= 15.4: k = WEBM & al & ~cr; a[k] = hexc('fff4c8') * (1 - .25 * dry)
        # ---- germs and the cells that eat them
        if 17.3 < t < 24.4:
            for i in range(NG):
                if t < GK[i]:
                    k = ss(17.4 + .9 * R[i, 4], 17.8 + .9 * R[i, 4], t)
                    for d in range(3): k > 0 and paste(a, GERM, GX[i] + 8 * np.cos(i + d * 2.1 + t) * k, GY[i] + 6 * np.sin(i + d * 2.1 + t) * k, 0, mid(GERM), 1.1 * k + .01)
                elif t < GK[i] + .3: circle(a, GX[i], GY[i], 8 + 50 * (t - GK[i]), 'eaff90', None, 2)
            for i in range(NG):
                q = ss(GK[i] - 1.1, GK[i], t); g = R[i + 230]
                if q <= 0: continue
                x0, _ = min(LOOPS, key=lambda v: abs(v[0] - GX[i] + 30)); y0 = bed(x0) + 30; out = ss(21.3 + g[0], 22.3 + g[0], t); x = x0 + (GX[i] - x0) * q + 7 * np.sin(t * 3 + i) * q; y = y0 + (GY[i] - y0) * q + 5 * np.cos(t * 2.6 + i) * q + 60 * out
                if out < .9: s = WBC[i % 3]; paste(a, s, x, y, .5 * np.sin(t * 3 + i), mid(s), .55 + .4 * q + .1 * beat)
            for i in range(6):
                q = ss(19.7 + .22 * i, 20.9 + .22 * i, t); out = ss(22.6 + .2 * i, 23.8 + .2 * i, t)
                if q > 0 and out < .95: x = 182 + 46 * i + 14 * np.sin(t * 1.7 + i * 2); y = bed(x) + 40 - 58 * q + 70 * out; paste(a, MAC[(i + int(t * 5)) % 4], x, y, .3 * np.sin(t * 2 + i), mid(MAC[(i + int(t * 5)) % 4]), .7 + .2 * q)
        if t > 21.6:                                             # new skin creeps in from both sides and closes
            p = ss(21.7, 24.5, t); flat = ss(24.4, 25.6, t); Lf, Rt = 146 + 150 * p, 434 - 138 * p
            for row in range(3):
                for j, x in enumerate(np.arange(150 + 5 * (row % 2), 434, 12.)):
                    d = max(Lf - 9 * row - x, x - Rt - 9 * row)
                    if d > 0 and x > front + 6: s = SKINC[(j + row) % 3]; k = min(.3 + d / 16, 1) * (1 + .22 * bump(d, 10, 9) * (p < 1)); paste(a, s, x, bed(x) - 3 - 9 * row * (1 - .72 * flat) + 1.3 * np.sin(t * 5 + j) * (1 - flat), .2 * np.sin(t * 3 + j), mid(s), k * (1 - .2 * flat))
    # ---- the matrix builds the new nail
    if t > 24.6:
        k = ss(24.6, 25.3, t) * (1 - ss(31.6, 32.4, t)); gl = np.hypot((X - 124) / 70, (Y - 470) / 34); z = (gl < 1) & (_b4 < .5 * k * (1 - gl) * (1.2 + .5 * np.sin(t * 8))) & FLESH; a[z] = a[z] * .4 + hexc('ff90f0') * .6
        for i, (x, _, g) in enumerate(MP):
            y = bed(x) + 8 + 17 * g[1]; q = (t * .8 + g[2]) % 1; d = 7 * ss(.45, .9, q); s = MATC[i % 3]; z = k * (.9 + .25 * bump(q, .45, .15))
            if z > .1:
                for sg in (-1, 1): paste(a, s, x + sg * d * np.cos(i), y + sg * d * .6 * np.sin(i), 0, mid(s), z * (.95 - .15 * (d > 1)))
    if t > 25.9:
        paste(a, nail(front, front), 0, 0)
        if 32 < t: u = lin(32.1, 33.1, t); k = (np.abs(X - Y * .6 + 250 - (120 + 420 * u)) < 15) & (X > 150) & (X < EDGE) & (Y < BEDY - 2) & (Y > BEDY - thick(X) + 2); a[k] = a[k] * .25 + 191
    if 24.6 < t < 27.6:
        sf = surf(20)
        for i, x0 in enumerate(SCX):
            u = t - SCT[i]
            if 0 < u < 1.7: x0 = float(x0); v = 190 + 60 * R[i, 1]; paste(a, CHUNK[i % 5], x0 + (512 - x0) * u, sf[int(x0)] + 2 - v * u + v * u * u, (R[i, 2] - .3) * 9 * u, (15, 15), 1.25)
        for i in range(6):                                       # the crust on the tip comes away with the last of it
            u = t - 25.72 - .03 * i; y0 = 462 + 26 * i
            if 0 < u < 1.3: paste(a, CHUNK[i % 5], 484 + 46 * u + 3 * i, y0 - 40 * u + 420 * u * u, (i - 2) * 1.6 * u, (15, 15), 1.15)
    if t < RIP + .02 or t > 25.7: a[FOLD] = BASE[FOLD]
    return a


# ------------------------------------------------------------------ cut, camera, words
F.SHOTS = [
    (0, bedroom, [(0, 262, 590, 1.3), (.2, 300, 600, 1.34), (.9, 310, 650, 1.42), (1.5, 348, 690, 2.1), (2.35, 366, 690, 3.3), (3.1, 366, 690, 3.5)]),
    (3.05, inside, [(3.0, 262, 560, 1.05), (3.7, 330, 470, 1.6), (4.35, 392, 446, 2.3), (5.3, 384, 424, 2.2), (6.3, 318, 420, 1.85), (7.0, 290, 440, 2.15), (8.25, 262, 400, 1.6), (8.45, 268, 400, 1.28), (9.6, 320, 470, 1.35), (10.6, 352, 476, 1.75), (11.1, 310, 434, 2.45), (13.2, 262, 430, 2.75), (14.9, 340, 430, 2.6), (15.7, 330, 440, 2.0), (17.5, 290, 436, 1.8), (18.3, 320, 430, 2.5), (19.8, 290, 436, 2.6), (21.5, 250, 436, 2.35), (22.1, 218, 440, 2.5), (24.5, 300, 430, 2.35), (25.7, 330, 436, 1.95), (26.5, 172, 450, 2.9), (27.4, 184, 446, 2.7), (29.6, 320, 440, 2.1), (31.3, 380, 450, 1.9), (32.2, 320, 470, 1.5), (33.5, 270, 540, 1.1)]),
    (33.4, bedroom, [(33.4, 352, 690, 3.0), (34.7, 344, 690, 2.3), (36.4, 310, 660, 1.6), (38.4, 262, 600, 1.22), (40, 262, 590, 1.3)]),
]
PK = int(np.argmin(np.abs(PX - 300) + 200 * (PT > 11.3)))
nl = lambda x: (lambda t: (PIV[0] + (x - PIV[0]) * np.cos(at(ANG, t)), PIV[1] - (x - PIV[0]) * np.sin(at(ANG, t)) - 14))
F.LABELS = [
    ('TOENAIL', '', 3.3, 5.0, 'l', nl(360)),
    ('NAIL BED', '', 5.15, 6.55, 'l', lambda t: (350, bed(350) + 8)),
    ('PAIN NERVES', '', 6.7, 8.25, 'l', lambda t: (304, 486)),
    ('BLEEDING', '', 8.9, 10.55, 'l', lambda t: (360, bed(360) - 24)),
    ('PLATELETS', '', 10.9, 13.0, 'l', lambda t: (PX[PK], PY[PK])),
    ('FIBRIN NET', '', 13.4, 15.5, 'l', lambda t: (330, bed(330) - 20)),
    ('SCAB', '', 15.9, 17.4, 'l', lambda t: (300, bed(300) - 32)),
    ('GERMS', '', 17.7, 19.1, 'l', lambda t: (GX[4], GY[4])),
    ('WHITE CELLS', '', 19.3, 21.5, 'l', lambda t: (274 + 14 * np.sin(t * 1.7 + 4), bed(274) - 12)),
    ('NEW SKIN', '', 21.8, 24.25, 'l', lambda t: (144 + 150 * ss(21.7, 24.5, t), bed(200) - 10)),
    ('SCAB FALLS OFF', '', 24.4, 26.1, 'l', lambda t: (float(np.interp(t, [24.65, 25.75], [170, 440])), bed(300) - 26)),
    ('NAIL ROOT', '', 26.3, 27.9, 'l', lambda t: (126, 466)),
    ('NEW NAIL', '', 28.1, 30.9, 'l', lambda t: (at(FR, t) - 14, bed(at(FR, t) - 14) - 12)),
    ('12-18 MONTHS', '', 31.5, 33.35, 'l', lambda t: (350, bed(350) - 14)),
]
F.HITS = [(HITT, 17), (4.45, 5), (5.4, 4), (6.45, 5), (7.55, 6), (RIP, 15)]
F.FLASH = [HITT, RIP]; F.REW = (2.35, 3.05, 2.33, .0); F.BRIGHT = ()


def chips(t):
    c = lambda a, b, lo, hi: int(round(lo + (hi - lo) * lin(a, b, t)))
    if t < 2.35: return None, None
    if t < 3.05: return ('REWIND', 'rew'), None
    if t < 8.6: return ('SLOW MOTION', 'slow'), None
    if t < 10.7: return ('SECONDS', 'ff'), None
    if t < 15.7: return ('MINUTES', 'ff'), None
    if t < 17.5: return ('HOURS', 'ff'), None
    if t < 21.6: return ('DAY %d' % c(18, 21.4, 1, 3), 'ff'), None
    if t < 24.6: return ('DAY %d' % c(21.7, 24.4, 4, 14), 'ff'), None
    if t < 26: return ('WEEK 3', 'ff'), None
    if t < 33.4: return ('MONTH %d' % c(26, 31.4, 1, 15), 'ff'), None
    if t < 36.5: return ('MONTHS LATER', 'ff'), None
    return None, None


F.chips = staticmethod(chips)
if __name__ == '__main__': sheet(sys.argv)
