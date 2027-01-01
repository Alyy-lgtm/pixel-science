"""Profile pictures on a 90x90 pixel grid, scaled 12x to 1080x1080."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'videos', 'broken-bone'))
import numpy as np
from PIL import Image
from engine import hexc, pal, tone
N = 90
Y, X = np.mgrid[0:N, 0:N].astype(float)

def bg(p):
    return tone(np.clip(1 - np.hypot(X - 45, Y - 45) / 66, 0, .99), pal(p), .5)

def grow(m, n):
    for _ in range(n):
        q = np.pad(m, 1); m = m | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
    return m

def seg(x0, y0, x1, y1, r):
    dx, dy = x1 - x0, y1 - y0
    u = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - x0 - u * dx, Y - y0 - u * dy) < r

def bone():
    a = bg('0a2f4a 0f4a68 17708a 28a0ae 5fd0cc')
    c = np.sqrt(.5); u, v = (X - 45) * c - (Y - 45) * c, (X - 45) * c + (Y - 45) * c      # u runs along the bone
    k = np.zeros((N, N), bool); k |= (np.abs(u) < 24) & (np.abs(v) < 8.5)
    for su in (-1, 1):
        for sv in (-1, 1): k |= np.hypot(u - su * 26, v - sv * 8) < 10.5
    a[grow(k, 3)] = hexc('071a2b')
    a[k] = tone(np.clip(.78 - (X + Y - 90) / 75 - v / 50, 0, .99), pal('a88a5c d2b582 ecd9ab fbf0cf fffdf0'), .4)[k]
    zig = 3.2 * (np.abs((v + 40) % 8 - 4) - 2)
    d = np.abs(u - zig)
    a[k & (d < 5)] = hexc('7a3a12'); a[k & (d < 3.8)] = hexc('f29a1f'); a[k & (d < 2)] = hexc('ffe27a')
    for x, y in ((66, 62), (24, 27), (69, 69), (20, 34)):
        a[y - 2:y + 3, x] = a[y, x - 2:x + 3] = hexc('ffe27a'); a[y, x] = hexc('fffdf0')
    return a

def hand():
    a = bg('3a0f24 7a1f34 c43c3c f0743c ffb04a')
    F = [[(38, 52), (29, 35), (25, 24), (22, 17)], [(44, 50), (41, 29), (40, 18), (39, 11)], [(51, 51), (54, 30), (55, 19), (56, 12)],
         [(56, 54), (65, 37), (69, 28), (72, 21)], [(35, 62), (23, 54), (17, 47), (13, 42)]]
    m = seg(46, 58, 46, 62, 15) | seg(46, 62, 46, 92, 11)
    for f in F:
        for p, q in zip(f, f[1:]): m |= seg(*p, *q, 5)
    a[grow(m, 3)] = hexc('06182c'); a[grow(m, 1)] = hexc('7fe6f0')
    a[m] = tone(np.clip(.55 - (X + Y - 95) / 130, 0, .99), pal('0b2c50 124a72 1a6a92'), .5)[m]
    b = np.zeros((N, N), bool)
    for f in F:
        for p, q in zip(f, f[1:]):
            p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.hypot(*(q - p)) * 2.4
            b |= seg(*(p + d), *(q - d), 1.7)
    for x, y in ((39, 61), (45, 59), (51, 60), (42, 67), (49, 67)): b |= np.hypot(X - x, Y - y) < 2.9
    b |= seg(42, 75, 42, 92, 2.7) | seg(50, 75, 50, 92, 2.3)
    a[b] = hexc('f2feff')
    return a

def cell():
    a = bg('071f3a 0d3a5c 13607e 1f8f9e 58c8c0')
    dx, dy = X - 45, Y - 46; th, r = np.arctan2(dy, dx), np.hypot(dx, dy)
    R = 28 + 4.5 * np.sin(5 * th + .6) + 1.8 * np.sin(9 * th + 2)
    k = r < R
    a[grow(k, 3)] = hexc('3a1504')
    a[k] = tone(np.clip(1.05 - r / R * .55 - (dx + dy) / 110, 0, .99), pal('a5560f d47c1c f0a035 ffc95c ffeaa0'), .35)[k]
    for x, y, q in ((26, 58, 3), (62, 62, 3.4), (60, 29, 2.6), (33, 28, 2.4)):
        z = np.hypot(X - x, Y - y); a[k & (z < q + 1)] = hexc('a5560f'); a[k & (z < q)] = hexc('ffdf8a')
    for x in (35, 55):                                       # eyes
        z = np.hypot((X - x) / 1, (Y - 42) / 1.2)
        a[z < 8] = hexc('3a1504'); a[z < 6.8] = 255
        z = np.hypot(X - x - 1, (Y - 43) / 1.15); a[z < 4.4] = hexc('1a1030')
        a[39:42, x - 1:x + 2] = 255
    m = (np.hypot(X - 45, Y - 54) < 8) & (Y > 55)            # grin
    a[grow(m, 1)] = hexc('3a1504'); a[m] = hexc('c0392f'); a[m & (Y < 58)] = 255
    return a

if __name__ == '__main__':
    out = os.path.dirname(os.path.abspath(__file__))
    for i, f in enumerate((bone, hand, cell), 1):
        im = Image.fromarray(f().clip(0, 255).astype('uint8')).resize((1080, 1080), Image.NEAREST)
        im.save(f'{out}/pfp-{i}-{f.__name__}.png')
