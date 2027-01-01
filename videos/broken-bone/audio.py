"""Broken Bone - original chiptune (144 BPM, 22 bars = 36.667 s) + recorded SFX, loop-safe (tails wrap)."""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 48000; BEAT = 60 / 144; BAR = 4 * BEAT; N = int(round(SR * 1100 / 30))
sfxdir, out = sys.argv[1], sys.argv[2]
mus = np.zeros((N, 2)); fx = np.zeros((N, 2)); duck = np.zeros(N)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def add(buf, x, t, g=1., pan=0.):
    i = (int(round(t * SR)) + np.arange(len(x))) % N
    np.add.at(buf, i, np.c_[x * g * min(1, 1 - pan), x * g * min(1, 1 + pan)])

def note(m, d, kind='sq', duty=.5, vib=0, rel=.05, dec=3.):
    n = int((d + rel) * SR); t = np.arange(n) / SR
    f = hz(m) * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.clip(t * 5, 0, 1))
    ph = np.cumsum(f) / SR
    # band-limited additive waves keep the top end clean
    K = max(1, min(18, int(9000 / hz(m)))); x = np.zeros(n)
    for k in range(1, K + 1):
        if kind == 'sq': a = 2 / (np.pi * k) * np.sin(np.pi * k * duty)
        else: a = (8 / np.pi ** 2) * (-1) ** ((k - 1) // 2) / k ** 2 if k % 2 else 0
        if a: x += a * np.sin(2 * np.pi * k * ph)
    e = np.minimum(t / .004, 1) * np.exp(-t * dec) * np.clip((d + rel - t) / rel, 0, 1)
    return x * e

r = np.random.default_rng(1)
def kick():
    t = np.arange(int(.16 * SR)) / SR
    return np.sin(2 * np.pi * (48 * t + 110 / 28 * (1 - np.exp(-28 * t)))) * np.exp(-t * 20)
def snare():
    n = int(.11 * SR); t = np.arange(n) / SR
    z = np.repeat(r.uniform(-1, 1, n // 5 + 1), 5)[:n]
    return (z * .6 + np.sin(2 * np.pi * 190 * t) * .5) * np.exp(-t * 34)
def hat():
    n = int(.03 * SR); return np.repeat(r.uniform(-1, 1, n // 2 + 1), 2)[:n] * np.exp(-np.arange(n) / SR * 130)

# bar -> (root, chord, mood)
Bm, Gb, Ab, Db, Eb, Fm, F = (46, [58, 61, 65]), (42, [58, 61, 66]), (44, [56, 60, 63]), (49, [56, 61, 65]), (39, [58, 63, 66]), (41, [56, 60, 65]), (41, [57, 60, 65])
prog = [Bm, None, None, Bm, Gb, Eb, F, Bm, Gb, Ab, Bm, Gb, Db, Ab, Gb, Db, Ab, Db, Ab, Db, Gb, F]
lead = {  # original melody: (beat, midi, length in beats)
 0: [(0, 77, .5), (.5, 73, .5), (1, 70, .5), (1.5, 73, .5), (2, 75, .5), (2.5, 72, .5), (3, 69, 1)],
 4: [(0, 70, 1), (1.5, 73, .5), (2, 78, 1.5)], 6: [(0, 77, 1), (1.5, 75, .5), (2, 72, 1.5)],
 8: [(0, 73, 1.5), (2, 70, 1)], 9: [(0, 72, 1), (1.5, 75, .5), (2, 80, 1.5)],
 11: [(0, 73, .75), (1, 75, .5), (1.5, 77, .5), (2, 78, 1.5)], 12: [(0, 77, 1), (1.5, 73, .5), (2, 80, 1.5)],
 13: [(0, 75, .75), (1, 72, .5), (1.5, 75, .5), (2, 80, 1.5)], 14: [(0, 82, .75), (1, 78, .5), (1.5, 82, .5), (2, 85, 1.5)],
 15: [(0, 80, .5), (.5, 77, .5), (1, 80, .5), (1.5, 85, 1), (3, 84, .5), (3.5, 82, .5)], 16: [(0, 80, 1.5), (2, 75, .5), (2.5, 77, .5), (3, 80, 1)],
 17: [(0, 77, .5), (.5, 80, .5), (1, 85, 1), (2.5, 84, .5), (3, 80, 1)], 18: [(0, 82, .5), (.5, 80, .5), (1, 75, 1), (2.5, 77, .5), (3, 75, 1)],
 19: [(0, 77, .5), (.5, 80, .5), (1, 85, 1.5), (3, 89, 1)], 20: [(0, 85, 1), (1.5, 82, .5), (2, 78, 1.5)],
 21: [(0, 77, .5), (.5, 72, .5), (1, 69, .5), (1.5, 72, .5), (2, 77, .5), (2.5, 81, .5), (3, 84, .5), (3.5, 81, .5)]}
for b, c in enumerate(prog):
    t0 = b * BAR
    if c is None: continue
    root, ch = c
    warm = b >= 10
    for s in range(8):                                   # bass in eighths
        m = root + (12 if s in (3, 6) else 0)
        add(mus, note(m, BEAT * .42, 'tri', dec=2), t0 + s * BEAT / 2, .44)
        add(mus, note(m, BEAT * .3, 'sq', .5, dec=9), t0 + s * BEAT / 2, .07)
    if b >= 3:
        pat = [0, 1, 2, 1, 3, 2, 1, 2] * 2 if warm else [0, 2, 1, 2] * 4
        cc = ch + [ch[0] + 12]
        st = BEAT / 4
        for s in range(16):
            if not warm and s % 2 and b < 7: continue
            add(mus, note(cc[pat[s]] + 12, st * .8, 'sq', .25, dec=9), t0 + s * st, .075, .3 if s % 2 else -.3)
    for s in range(4):
        if b < 20 or s < 4: add(mus, kick(), t0 + s * BEAT, .5 if s % 2 == 0 else .25 if warm else 0)
        if s % 2: add(mus, snare(), t0 + s * BEAT, .2 if b not in (7, 8, 9) else .1)
        add(mus, hat(), t0 + (s + .5) * BEAT, .05)
    for bt, m, L in lead.get(b, []):
        x = note(m, L * BEAT * .92, 'sq', .5 if warm else .25, .005, .07, 1.6)
        add(mus, x, t0 + bt * BEAT, .13); add(mus, x, t0 + (bt + .75) * BEAT, .035, .6)
# rewind + slow motion: eerie half-time bed (bars 1-2)
for k, m in enumerate((46, 46, 41, 46)): add(mus, note(m, BEAT * 1.9, 'tri', dec=.5), BAR + k * 2 * BEAT, .5)
for k, m in enumerate((70, 77, 76, 73, 70, 77, 76, 69)): add(mus, note(m, BEAT * .9, 'sq', .125, .01, .2, 2), BAR + k * BEAT, .085, (-1) ** k * .35)

def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{sfxdir}/{n}.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, 'f4').astype(float); x = x / np.abs(x).max()
    return x[max(np.argmax(np.abs(x) > .06) - 60, 0):]
S = {n: load(n) for n in 'bubbles crack1 crack2 debris debris2 glitch heart riser skate squelch squish thud whoosh'.split()}
log = []
def sfx(n, t, g, d=None, sp=1., pan=0., rev=False, lp=None, dk=.5):
    x = S[n]
    if sp != 1: x = np.interp(np.arange(0, len(x) - 1, sp), np.arange(len(x)), x)
    if d: x = x[:int(d * SR)].copy()
    if rev: x = x[::-1]
    if lp: x = sosfilt(butter(2, lp, fs=SR, output='sos'), x)
    x = x.copy(); f = min(len(x) // 4, int(.06 * SR)); x[-f:] *= np.linspace(1, 0, f); x[:60] *= np.linspace(0, 1, 60)
    add(fx, x, t, g, pan)
    i = (int(t * SR) + np.arange(len(x))) % N
    duck[i] = np.maximum(duck[i], dk * np.minimum(1, uniform_filter1d(maximum_filter1d(np.abs(x), 1200), 1200) * 1.6))
    log.append((round(t, 2), n))
def blip(t, ms, g=.16, gap=.07):
    for k, m in enumerate(ms): add(fx, note(m, .06, 'sq', .25, dec=14), t + k * gap, g, .2 * (-1) ** k)
# --- every cue sits on the frame of its picture
sfx('whoosh', 36.25, .5, pan=-.2)
sfx('thud', .1, 1.0, dk=.7); sfx('crack2', .12, .95, dk=.7); sfx('debris', .17, .5); sfx('skate', .25, .32, .9, pan=.5, dk=.1)
blip(1.2, (82, 89), .13)
sfx('whoosh', 1.86, .45)
sfx('glitch', 2.3, .6, .64); sfx('crack2', 2.5, .2, .4, rev=True)
sfx('riser', 4.6 - len(S['riser']) / SR * .93, .55, dk=.2)
sfx('crack1', 4.15, .4, .3); sfx('crack1', 4.4, .5, .2)
sfx('crack2', 4.6, 1.0, sp=.85, dk=.8); sfx('thud', 4.6, 1.0, sp=.8, dk=.8); sfx('debris2', 4.72, .5)
sfx('debris', 5.5, .35)
sfx('squish', 7.0, .5); sfx('heart', 7.3, .5, 2.0, dk=.3)
for k in range(8): blip(9.1 + k * .2, (80 + [0, 3, 7, 5, 8, 7, 12, 10][k],), .09)
sfx('bubbles', 11.6, .4, 2.0, dk=.2)
sfx('crack1', 14.0, .4, sp=1.2); sfx('thud', 14.9, .55, sp=1.25)
sfx('squelch', 16.5, .4, pan=-.3); sfx('squelch', 17.6, .35, sp=1.15, pan=.3); sfx('squelch', 18.5, .3, sp=.9)
sfx('bubbles', 18.9, .45, 1.9, sp=1.15, dk=.2)
for k in range(4): sfx('debris', 21.9 + k * .42, .3, .22, sp=1.3, pan=(-1) ** k * .3, dk=.2)
blip(23.5, (73, 77, 80, 85), .12); blip(26.0, (77, 80, 85, 89, 92), .13)
blip(28.5, (80, 85, 87, 92), .09, .1)
sfx('whoosh', 31.86, .45)
sfx('crack2', 32.55, .5, sp=1.2); sfx('debris2', 33.0, .8, 1.2); sfx('whoosh', 33.0, .4)
blip(33.75, (77, 84, 89), .12, .12); blip(34.45, (85, 89, 92, 97), .13)
sfx('whoosh', 35.55, .35, rev=True)

g = 1 - uniform_filter1d(duck, int(.03 * SR), mode='wrap')
x = mus * g[:, None] * .8 + fx * .8
x = np.r_[x[-SR:], x]                                    # filter with pre-roll so the loop point is continuous
x = sosfilt(butter(2, 32, 'high', fs=SR, output='sos'), x, axis=0)[SR:]
def lim(y, ceil=.80):
    a = np.abs(y).max(1); w = int(.005 * SR)
    gr = np.minimum(1, ceil / np.maximum(maximum_filter1d(a, 2 * w + 1, mode='wrap'), 1e-9))
    return y * uniform_filter1d(gr, w, mode='wrap')[:, None]
def write(y, p):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', p], input=y.astype('f4').tobytes(), check=True)
def lufs(p):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(o.split('I:')[-1].split()[0])
gain = 1.
for _ in range(4):
    write(lim(x * gain), out); L = lufs(out); gain *= 10 ** ((-16.0 - L) / 20)
write(lim(x * gain), out); print('LUFS', lufs(out)); print(sorted(log))
