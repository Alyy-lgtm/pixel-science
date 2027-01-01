"""Jellyfish sting - original chiptune (172.8 BPM, 24 bars = 33.333 s) + recorded SFX, loop-safe (tails wrap)."""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 48000; SPEED = 1.2; BEAT = 60 / 144 / SPEED; BAR = 4 * BEAT; N = int(round(SR * 1000 / 30))
sfxdir, out = sys.argv[1], sys.argv[2]
mus = np.zeros((N, 2)); fx = np.zeros((N, 2)); dr = np.zeros((N, 2)); duck = np.zeros(N)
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

# bar -> (bass root, chord); None = slow-motion / rewind bed
Em, C, D, B, G, Am = (40, [59, 64, 67]), (48, [60, 64, 67]), (50, [57, 62, 66]), (47, [59, 63, 66]), (43, [59, 62, 67]), (45, [60, 64, 69])
prog = [Em, None, None, None, Em, G, D, Em, C, D, Em, Am, B, None, G, D, Em, C, G, D, C, Em, Am, B]
q8 = lambda *ms: [(k / 2, m, .4) for k, m in enumerate(ms) if m]
lead = {  # original melody: (beat, midi, length in beats)
 0: q8(76, 79, 83, 0, 81, 79, 78, 75),
 4: [(0, 83, 1), (1.5, 79, .5), (2, 76, 1.5)], 5: [(0, 79, .5), (.5, 81, .5), (1, 83, 1), (2.5, 86, .5), (3, 83, 1)], 6: [(0, 81, 1), (1.5, 78, .5), (2, 74, 1), (3.5, 75, .5)],
 7: q8(76, 0, 83, 76, 0, 83, 81, 79), 8: q8(79, 76, 84, 79, 88, 84, 79, 76), 9: q8(78, 74, 81, 78, 86, 81, 78, 74),
 10: [(0, 88, 1.5), (2, 86, .5), (2.5, 83, 1)], 11: [(0, 84, 1), (1.5, 81, .5), (2, 76, 1.5)], 12: q8(75, 78, 83, 78, 87, 83, 90, 87),
 14: [(0, 86, .5), (.5, 83, .5), (1, 79, 1), (2.5, 81, .5), (3, 83, 1)], 15: [(0, 81, .5), (.5, 78, .5), (1, 74, .5), (1.5, 78, .5), (2, 81, 1.5)],
 16: [(0, 83, .75), (1, 79, .5), (1.5, 83, .5), (2, 88, 1.5)], 17: [(0, 86, .5), (.5, 84, .5), (1, 79, 1), (2.5, 84, .5), (3, 88, 1)],
 18: q8(91, 86, 83, 86, 0, 83, 86, 91), 19: [(0, 90, 1), (1.5, 86, .5), (2, 81, 1), (3, 86, 1)], 20: [(0, 88, .5), (.5, 84, .5), (1, 79, 1), (2.5, 81, .5), (3, 84, 1)],
 21: [(0, 83, 1), (1.5, 79, .5), (2, 76, 1.5)], 22: q8(76, 81, 84, 81, 88, 84, 81, 84), 23: [(0, 87, .5), (.5, 83, .5), (1, 78, .5), (1.5, 83, .5), (2, 87, .5), (2.5, 90, .5), (3, 87, .5), (3.5, 83, .5)]}
for b, c in enumerate(prog):
    t0 = b * BAR
    if c is None: continue
    root, ch = c
    for k, m in enumerate(ch + [ch[0] + 12]):             # warm pad, four detuned voices spread left to right
        n = int((BAR + .25) * SR); tt = np.arange(n) / SR; e = np.minimum(tt / .12, 1) * np.clip((BAR + .25 - tt) / .25, 0, 1)
        for d, pan in ((-.06, -.7), (.06, .7)):
            w = 2 * np.pi * hz(m + d) * tt + k; add(mus, (np.sin(w) + .4 * np.sin(2 * w) + .18 * np.sin(3 * w)) * e, t0, .03, pan)
    if b in (4, 8, 14, 16, 20):                          # soft crash opens each chapter
        n = int(1.1 * SR); z = sosfilt(butter(2, (1500, 9000), 'band', fs=SR, output='sos'), r.normal(size=n)) * np.exp(-np.arange(n) / SR * 5)
        add(dr, z, t0, .075, -.2)
    warm = b >= 14; fill = b % 4 == 3 or b in (10, 12)
    for s in range(8):                                   # bass in eighths
        m = root + (12 if s % 2 else 0)
        add(mus, note(m, BEAT * .42, 'tri', dec=2), t0 + s * BEAT / 2, .2)
        add(mus, note(m + 12, BEAT * .3, 'sq', .5, dec=9), t0 + s * BEAT / 2, .1)
    if b >= 4:
        pat = [0, 1, 2, 1, 3, 2, 1, 2] * 2 if warm else [0, 2, 1, 2] * 4
        cc = ch + [ch[0] + 12]
        st = BEAT / 4
        for s in range(16):
            add(mus, note(cc[pat[s]] + 12, st * .8, 'sq', .25, dec=9), t0 + s * st, .12, .55 if s % 2 else -.55)
    for s in range(4):
        add(dr, kick(), t0 + s * BEAT, .42)
        if s % 2: add(dr, snare(), t0 + s * BEAT, .27)
        add(dr, hat(), t0 + (s + .5) * BEAT, .07)
    add(dr, kick(), t0 + 2.5 * BEAT, .34)
    if 5 <= b <= 12 or b >= 18:
        for s in range(8): add(dr, hat(), t0 + (s / 2 + .25) * BEAT, .05)      # race: double-time hats
    if fill:
        for k in range(4): add(dr, snare(), t0 + (3 + k / 4) * BEAT, .1 + .05 * k)
    for bt, m, L in lead.get(b, []):
        x = note(m, L * BEAT * .92, 'sq', .5 if warm else .25, .005, .07, 1.6)
        add(mus, x, t0 + bt * BEAT, .15, -.25); add(mus, note(m + .07, L * BEAT * .92, 'sq', .5 if warm else .25, .005, .07, 1.6), t0 + bt * BEAT + .011, .12, .45)   # two detuned voices, left and right
        add(mus, note(m, L * BEAT * .9, 'tri', dec=1.6), t0 + bt * BEAT, .14); add(mus, x, t0 + (bt + .75) * BEAT, .035, .6)
# slow motion and rewind: floating half-time bed
for b0, ms in ((1, (40, 40, 43, 42, 40, 39)), (13, (40, 35))):
    for k, m in enumerate(ms): add(mus, note(m + 12, BEAT * 1.9, 'tri', dec=.5), b0 * BAR + k * 2 * BEAT, .5)
for k, m in enumerate((76, 83, 78, 79, 71, 83, 78, 79, 76, 83, 78, 75)): add(mus, note(m, BEAT * .9, 'sq', .125, .01, .2, 2), BAR + k * BEAT, .085, (-1) ** k * .35)

lp = butter(1, 5200, fs=SR, output='sos')                # round off the square waves
mus = sosfilt(lp, np.r_[mus[-SR:], mus], axis=0)[SR:]
ph = (np.arange(N) / SR / BEAT) % 1; on = np.array([c is not None for c in prog])[(np.arange(N) / SR / BAR).astype(int) % len(prog)]
mus = mus * (1 - .32 * np.exp(-ph * 5) * uniform_filter1d(on.astype(float), 2000))[:, None] + dr      # everything breathes with the kick

def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{sfxdir}/{n}.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, 'f4').astype(float); x = x / np.abs(x).max()
    return x[max(np.argmax(np.abs(x) > .06) - 60, 0):]
S = {n: load(n) for n in 'boil bubbles crack1 crack2 deep foam foamwave glitch gull heart magic pool pop pop2 pour puff ratchet riser sparkle splash spring squelch squish subdrop swoop tap thud train twang under whip whoosh zap zap2'.split()}
log = []
def sfx(n, t, g, d=None, sp=1., pan=0., rev=False, lp=None, dk=.5):
    x = S[n]; t = t / SPEED                              # cues are written in story time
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
    for k, m in enumerate(ms):
        ch = (prog[int((t / SPEED + k * gap) / BAR) % len(prog)] or Em)[1]
        m = min((c + 12 * o for c in ch for o in range(5)), key=lambda c: abs(c - m))
        add(fx, note(m, .06, 'sq', .25, dec=14), t / SPEED + k * gap, g, .35 * (-1) ** k)
RL = len(S['riser']) / SR * .93 * SPEED                   # the riser peaks here
# --- every cue sits on the frame of its picture
sfx('under', 36.8, .5, 2.6, dk=0); sfx('under', 39.0, .4, 2.3, dk=0); sfx('swoop', 38.9, .6, 1., pan=-.3, dk=.2)
sfx('whip', .08, 1., dk=.7); sfx('zap', .1, .6, .5, lp=6000, dk=.6); sfx('thud', .1, 1., dk=.7); sfx('squelch', .12, .7); sfx('deep', .1, .8, dk=.6); blip(.16, (95, 88, 95, 88), .09)
for k in range(6): sfx('zap2', .28 + k * .2083, .3 - .03 * k, .1, sp=1 + .07 * k, pan=(-1) ** k * .35, lp=6000, dk=.15); sfx('bubbles', .3, .25, 1.2, lp=4000, dk=0) if k == 0 else None
blip(.55, (83, 91), .13); sfx('whoosh', 1.72, .55, sp=.8)
sfx('subdrop', 2.1, .5, .8, dk=.3); sfx('bubbles', 2.3, .35, 1.6, lp=3000, dk=.05); blip(2.45, (83, 91), .12)
for k in range(8): sfx('pop2', 2.5 + k * .2083, .25, sp=.8 + .05 * k, pan=(-1) ** k * .35, dk=.05)
sfx('squish', 4.15, .9, sp=.8, dk=.5); sfx('thud', 4.2, .6, sp=.75, dk=.5); sfx('whoosh', 4.4, .45)
blip(4.8, (83, 91), .12); sfx('tap', 5.28, .7, .3); sfx('ratchet', 5.5, .45, .35, sp=1.2, dk=.2)
sfx('riser', 5.98 - RL / 1.6, .55, sp=1.6, dk=.25)
sfx('spring', 5.98, 1., dk=.8); sfx('whip', 5.99, .9, dk=.7); sfx('thud', 5.99, .8, .12, sp=1.3, dk=.7); sfx('crack1', 5.99, .8, .2, dk=.7); sfx('twang', 6.02, .6, dk=.5); sfx('zap', 6.0, .4, .25, lp=6000, dk=.5)
sfx('squelch', 6.14, 1., sp=.85, dk=.8); sfx('thud', 6.14, 1., sp=.9, dk=.8); sfx('subdrop', 6.16, .7, 1.1, dk=.5); sfx('ratchet', 6.3, .4, .2)
for k in range(8): sfx('squish' if k % 2 else 'pop', 6.55 + k * .15, .4, .2, sp=.75 + .05 * k, pan=(-1) ** k * .2, dk=.15)
for k in range(12): sfx('spring', 7.95 + k * .09, .42, .09, sp=1.2 + .04 * k, pan=(-1) ** k * .4, dk=.25); sfx('pop', 8.02 + k * .09, .3, sp=.8 + .05 * k, pan=(-1) ** k * .4, dk=.1)
sfx('deep', 8.0, .6); blip(8.45, (79, 83), .11); sfx('bubbles', 8.9, .4, 1.4, lp=3500, dk=.1)
for k in range(5): sfx('squish', 9.2 + k * .2083, .35, .2, sp=.9 + .05 * k, pan=(-1) ** k * .3, dk=.1)
for k in range(14): sfx('zap2' if k % 2 else 'zap', 10.4 + k * .2083, .24 + .008 * k, .1, sp=1 + .05 * (k % 5), pan=(-1) ** k * .35, lp=6000, dk=.15)
blip(10.85, (88, 95), .13)
for k in range(3): sfx('heart', 11.25 + k * .8333, .6, .17, dk=.25)
sfx('train', 13.45, .55, 1.5, sp=1.5, lp=5000, dk=.15)
for k in range(9): sfx('deep', 13.6 + k * .2083, .3 + .03 * k, .14, sp=1 + .05 * k, dk=.2); blip(13.6 + k * .2083, (74 + 2 * k,), .11)
sfx('riser', 15.28 - RL / 2, .45, sp=2, dk=.2); sfx('zap', 15.3, .6, .4, lp=6000, dk=.5); sfx('thud', 15.3, .8, sp=1.2); sfx('deep', 15.3, .6)
for k in range(3): sfx('squelch', 16.1 + k * .22, .7, sp=.95 + .12 * k, pan=(k - 1) * .35, dk=.4); sfx('puff', 16.12 + k * .22, .4, sp=1 + .1 * k, pan=(k - 1) * .35)
for k in range(11): sfx('pop2' if k % 3 else 'squish', 16.85 + k * .2083, .28, .25, sp=.75 + .05 * k, pan=(-1) ** k * .35, dk=.08)
sfx('bubbles', 16.8, .35, 1.6, sp=.8, lp=3000, dk=.05)
for k in range(4): sfx('heart', 16.65 + k * .625, .55, .17, dk=.25)
sfx('gull', 19.15, .28, .9, pan=.5, dk=0); sfx('foamwave', 19.15, .3, 1.1, dk=0)
for k in range(5): sfx('whoosh', 19.42 + k * .2094, .4, .16, sp=1.3 + .15 * (k % 2), pan=.3 * (-1) ** k, lp=5000, dk=.2); sfx('squish', 19.46 + k * .2094, .4, .18, sp=1.1 + .1 * (k % 2), dk=.15)
for k in range(12): sfx('spring', 20.3 + k * .09, .42, .09, sp=1.15 + .04 * k, pan=(-1) ** k * .4, dk=.25); sfx('zap2', 20.34 + k * .09, .18, .07, sp=1.1, pan=(-1) ** k * .4, lp=6000, dk=.1)
sfx('subdrop', 20.32, .6, 1., dk=.5); sfx('thud', 20.3, .8, sp=.9)
sfx('glitch', 21.6, .7, .8); sfx('whoosh', 21.95, .5, rev=True, sp=.7); sfx('ratchet', 22.2, .4); sfx('thud', 22.65, .7, sp=1.1); sfx('gull', 22.66, .3, 1.2, sp=1.1, pan=.5, dk=0)
sfx('pour', 22.9, .7, 1.2, dk=.2); sfx('splash', 23.02, .6, 1.); blip(23.05, (83, 91), .12); sfx('foamwave', 24.2, .25, 2., dk=0)
for k in range(8): sfx('pop2', 23.15 + k * .15, .22, sp=1 + .06 * (k % 5), pan=(-1) ** k * .3, dk=.05)
for k in range(4):
    sfx('tap', 25.05 + k * .4, .6, .1, sp=1.1 + .05 * k); sfx('squelch', 25.09 + k * .4, .6, .3, sp=1.2 + .08 * k, pan=-.15, dk=.3); sfx('whoosh', 25.16 + k * .4, .35, .25, sp=1.3, pan=-.35, dk=.1); blip(25.1 + k * .4, (79 + 2 * k, 86 + 2 * k), .1)
sfx('pool', 26.82, .8, 1.3, dk=.4); sfx('boil', 27.0, .5, 1.75, lp=4500, dk=.1); blip(27.05, (79, 83, 86, 91), .12, .1)
for k in range(9): sfx('pop', 27.2 + k * .2083, .22, sp=.9 + .06 * (k % 4), pan=(-1) ** k * .35, dk=.05)
for k in range(3): sfx('squish', 29.3 + k * .15, .6, sp=.75 + .1 * k, pan=(k - 1) * .35, dk=.25)
for k in range(11): sfx('pop' if k % 2 else 'squelch', 29.95 + k * .2083, .36, .25, sp=.95 + .06 * (k % 5), pan=(-1) ** k * .35, lp=4500, dk=.1)
blip(30.25, (79, 83, 86), .12); sfx('magic', 30.9, .3, lp=4000, dk=.1)
sfx('foamwave', 32.8, .3, 3.2, dk=0); sfx('gull', 33.0, .25, 1.2, pan=.5, dk=0); blip(33.15, (83, 91), .12)
sfx('sparkle', 33.4, .35, lp=4500, dk=.2); sfx('magic', 34.6, .3, lp=3500, dk=.15); blip(34.75, (88, 88, 88), .13, .1); sfx('sparkle', 35.6, .35, lp=4500, dk=.2)
sfx('splash', 36.78, .9, dk=.4); sfx('pool', 36.85, .6, 1.3, dk=.3); sfx('whoosh', 38.1, .35, lp=5000, dk=.1); sfx('bubbles', 37.05, .5, 1.6, sp=.9, lp=4500, dk=.1)
for k in range(8): sfx('pop2', 37.3 + k * .2083, .2, sp=.8 + .07 * (k % 5), pan=(-1) ** k * .35, dk=.05)
for tt, sp in ((2.05, 1), (7.85, 1.1), (9.5, 1.1), (11.3, .9), (13.35, 1), (15.75, .95), (17.5, 1.1), (19.05, 1), (20.15, 1.2), (26.75, 1), (28.9, 1), (30.8, .95), (32.7, 1.05), (36.7, .9)):
    sfx('whoosh', tt, .4, sp=sp, lp=5500, pan=.25 * np.sin(tt * 3), dk=.25)           # camera moves and wipes

g = 1 - uniform_filter1d(duck, int(.03 * SR), mode='wrap')
def room(y, sec, g):                                     # short stereo room, circular so the loop stays seamless
    n = int(sec * SR); h = np.zeros((N, 2)); h[:n] = np.random.default_rng(5).normal(size=(n, 2)) * np.exp(-np.arange(n) / SR * 6.9 / sec)[:, None]
    h[:int(.012 * SR)] = 0; h /= np.sqrt((h ** 2).sum(0))
    F = np.fft.rfft(y.mean(1))[:, None] * np.fft.rfft(h, axis=0); f = np.fft.rfftfreq(N, 1 / SR)[:, None]
    return np.fft.irfft(F / (1 + (250 / np.maximum(f, 1)) ** 4) / (1 + (f / 7000) ** 2), N, axis=0) * g
x = mus * g[:, None] * .78 + fx * .76 + room(mus, .5, .14) * g[:, None] + room(fx, .9, .2)
# master tone: less boom, clearer voice range, a little air (phone speakers)
f = np.fft.rfftfreq(N, 1 / SR); lf = np.log2(np.maximum(f, 10)); bell = lambda c, w, db: db * np.exp(-((lf - np.log2(c)) / w) ** 2)
x = np.fft.irfft(np.fft.rfft(x, axis=0) * 10 ** ((bell(150, .7, -3.5) + bell(1300, .9, 2) + bell(8000, .8, 2)) / 20)[:, None], N, axis=0)
x = np.r_[x[-SR:], x]                                    # filter with pre-roll so the loop point is continuous
x = sosfilt(butter(2, 32, 'high', fs=SR, output='sos'), x, axis=0)[SR:]
def lim(y, ceil=.84):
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
    write(lim(x * gain), out); L = lufs(out); gain *= 10 ** ((-14.0 - L) / 20)
if len(sys.argv) > 3: write(mus * g[:, None] * .78, out + '.mus.wav'); write(fx * .76, out + '.fx.wav')
write(lim(x * gain), out); print('LUFS', lufs(out)); print(sorted(log))
