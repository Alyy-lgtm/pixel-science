"""Rabies - original chiptune (172.8 BPM, 24 bars = 33.333 s) + recorded SFX, loop-safe (tails wrap)."""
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
Dm, Bb, C, Gm, A, F, Cm = (38, [62, 65, 69]), (46, [58, 62, 65]), (48, [60, 64, 67]), (43, [58, 62, 67]), (45, [57, 61, 64]), (41, [60, 65, 69]), (48, [60, 63, 67])
prog = [Dm, None, None, Dm, Bb, Gm, A, Dm, C, Bb, A, Gm, Cm, None, F, C, Dm, Bb, F, C, Bb, C, F, A]
lead = {  # original melody: (beat, midi, length in beats)
 0: [(0, 74, .5), (.5, 77, .5), (1, 81, .5), (1.5, 77, .5), (2, 76, .5), (2.5, 73, .5), (3, 69, 1)],
 4: [(0, 70, 1), (1.5, 74, .5), (2, 77, 1.5)], 5: [(0, 79, 1), (1.5, 77, .5), (2, 74, 1.5)], 6: [(0, 73, .5), (1, 76, .5), (2, 81, 1.5)],
 7: [(k / 2, m, .4) for k, m in enumerate((74, 74, 81, 74, 77, 74, 76, 72))], 8: [(k / 2, m, .4) for k, m in enumerate((72, 72, 79, 72, 76, 72, 74, 76))],
 9: [(k / 2, m, .4) for k, m in enumerate((77, 77, 82, 77, 81, 77, 79, 77))], 10: [(k / 2, m, .4) for k, m in enumerate((76, 76, 81, 76, 85, 81, 88, 85))],
 11: [(0, 86, 1.5), (2, 82, .5), (2.5, 79, 1)], 12: [(0, 87, 1.5), (2, 84, .5), (2.5, 79, 1)],
 14: [(0, 77, .5), (.5, 81, .5), (1, 84, 1), (2.5, 82, .5), (3, 81, 1)], 15: [(0, 79, .75), (1, 76, .5), (1.5, 79, .5), (2, 84, 1.5)],
 16: [(0, 81, .5), (.5, 77, .5), (1, 74, 1), (2.5, 77, .5), (3, 81, 1)], 17: [(0, 82, .75), (1, 77, .5), (1.5, 82, .5), (2, 86, 1.5)],
 18: [(0, 84, .5), (.5, 81, .5), (1, 84, .5), (1.5, 89, 1), (3, 88, .5), (3.5, 86, .5)], 19: [(0, 84, 1.5), (2, 79, .5), (2.5, 81, .5), (3, 84, 1)],
 20: [(0, 86, .5), (.5, 82, .5), (1, 77, 1), (2.5, 79, .5), (3, 82, 1)], 21: [(0, 84, .5), (.5, 88, .5), (1, 91, 1.5), (3, 88, 1)],
 22: [(0, 89, 1), (1.5, 84, .5), (2, 81, 1.5)], 23: [(0, 81, .5), (.5, 76, .5), (1, 73, .5), (1.5, 76, .5), (2, 81, .5), (2.5, 85, .5), (3, 88, .5), (3.5, 85, .5)]}
for b, c in enumerate(prog):
    t0 = b * BAR
    if c is None: continue
    root, ch = c
    for k, m in enumerate(ch + [ch[0] + 12]):             # warm pad, four detuned voices spread left to right
        n = int((BAR + .25) * SR); tt = np.arange(n) / SR; e = np.minimum(tt / .12, 1) * np.clip((BAR + .25 - tt) / .25, 0, 1)
        for d, pan in ((-.06, -.7), (.06, .7)):
            w = 2 * np.pi * hz(m + d) * tt + k; add(mus, (np.sin(w) + .4 * np.sin(2 * w) + .18 * np.sin(3 * w)) * e, t0, .03, pan)
    if b in (3, 7, 14, 18, 20):                          # soft crash opens each chapter
        n = int(1.1 * SR); z = sosfilt(butter(2, (1500, 9000), 'band', fs=SR, output='sos'), r.normal(size=n)) * np.exp(-np.arange(n) / SR * 5)
        add(dr, z, t0, .075, -.2)
    warm = b >= 14; fill = b % 4 == 3 or b in (10, 12)
    for s in range(8):                                   # bass in eighths
        m = root + (12 if s % 2 else 0)
        add(mus, note(m, BEAT * .42, 'tri', dec=2), t0 + s * BEAT / 2, .2)
        add(mus, note(m + 12, BEAT * .3, 'sq', .5, dec=9), t0 + s * BEAT / 2, .1)
    if b >= 3:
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
    if 7 <= b <= 12 or b >= 18:
        for s in range(8): add(dr, hat(), t0 + (s / 2 + .25) * BEAT, .05)      # race: double-time hats
    if fill:
        for k in range(4): add(dr, snare(), t0 + (3 + k / 4) * BEAT, .1 + .05 * k)
    for bt, m, L in lead.get(b, []):
        x = note(m, L * BEAT * .92, 'sq', .5 if warm else .25, .005, .07, 1.6)
        add(mus, x, t0 + bt * BEAT, .15, -.25); add(mus, note(m + .07, L * BEAT * .92, 'sq', .5 if warm else .25, .005, .07, 1.6), t0 + bt * BEAT + .011, .12, .45)   # two detuned voices, left and right
        add(mus, note(m, L * BEAT * .9, 'tri', dec=1.6), t0 + bt * BEAT, .14); add(mus, x, t0 + (bt + .75) * BEAT, .035, .6)
# slow motion and rewind: eerie half-time bed
for b0, ms in ((1, (38, 38, 37, 38)), (13, (37, 33))):
    for k, m in enumerate(ms): add(mus, note(m + 12, BEAT * 1.9, 'tri', dec=.5), b0 * BAR + k * 2 * BEAT, .5)
for k, m in enumerate((74, 81, 80, 77, 74, 81, 80, 73)): add(mus, note(m, BEAT * .9, 'sq', .125, .01, .2, 2), BAR + k * BEAT, .085, (-1) ** k * .35)

lp = butter(1, 5200, fs=SR, output='sos')                # round off the square waves
mus = sosfilt(lp, np.r_[mus[-SR:], mus], axis=0)[SR:]
ph = (np.arange(N) / SR / BEAT) % 1; on = np.array([c is not None for c in prog])[(np.arange(N) / SR / BAR).astype(int) % len(prog)]
mus = mus * (1 - .32 * np.exp(-ph * 5) * uniform_filter1d(on.astype(float), 2000))[:, None] + dr      # everything breathes with the kick

def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{sfxdir}/{n}.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, 'f4').astype(float); x = x / np.abs(x).max()
    return x[max(np.argmax(np.abs(x) > .06) - 60, 0):]
S = {n: load(n) for n in 'bark barrel bite bubbles crack1 crack2 debris deep fan foam glitch growl growlbark heart magic pop pop2 puff ratchet riser shield sparkle splash squelch squish subdrop tap thud train whoosh'.split()}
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
        ch = (prog[int((t / SPEED + k * gap) / BAR) % len(prog)] or Dm)[1]
        m = min((c + 12 * o for c in ch for o in range(5)), key=lambda c: abs(c - m))
        add(fx, note(m, .06, 'sq', .25, dec=14), t / SPEED + k * gap, g, .35 * (-1) ** k)
# --- every cue sits on the frame of its picture
sfx('growl', 38.5, .6, .9, dk=.3); sfx('whoosh', 39.5, .5, sp=1.1, pan=-.3); sfx('bark', 39.72, .8, .24, dk=.4)
sfx('bite', .1, 1.0, .45, dk=.7); sfx('thud', .1, 1.0, dk=.7); sfx('squelch', .12, .7); sfx('crack2', .1, .5, .25); sfx('deep', .1, .8, dk=.6); blip(.16, (93, 86, 93, 86), .1)
sfx('growlbark', .55, .6, .24, sp=.9, pan=-.3); sfx('bark', 1.0, .5, .25, pan=-.6)
blip(1.12, (82, 89), .13); sfx('whoosh', 1.72, .55, sp=.8)
sfx('subdrop', 2.15, .5, .8, dk=.3); sfx('riser', 2.9 - len(S['riser']) / SR * .93 * SPEED / 2.2, .5, sp=2.2, dk=.2)
sfx('thud', 2.9, 1.0, sp=.8, dk=.8); sfx('squelch', 2.9, 1.0, sp=.8, dk=.8); sfx('bite', 2.9, .7, .2, dk=.6); sfx('barrel', 2.9, .7, dk=.6); sfx('subdrop', 2.92, .7, 1.1, dk=.5)
for k, tt in enumerate((3.15, 3.38, 3.6, 3.82, 4.02)): sfx('squelch', tt, .4 + .04 * k, sp=.95 - .06 * k, pan=(-1) ** k * .2)
sfx('thud', 4.18, .7, sp=.75, dk=.5)
sfx('squish', 4.85, .6, sp=1.2); sfx('whoosh', 5.05, .45, rev=True)
sfx('bubbles', 5.5, .5, 1.6, lp=3500, dk=.2)
for k in range(16): sfx('pop' if k % 2 else 'pop2', 6.7 + k * .15, .22, sp=.9 + .04 * k, pan=(-1) ** k * .35, dk=.1)
for k in range(8): sfx('squelch', 9.55 + k * .2083, .6, sp=1.05 + .06 * k, pan=(-1) ** k * .3, lp=4500, dk=.12); sfx('deep', 9.55 + k * .2083, .25, .12, sp=1 + .05 * k, dk=.1)
sfx('riser', 11.35 - len(S['riser']) / SR * .93 * SPEED / 1.8, .45, sp=1.8, dk=.2)
sfx('train', 11.4, .55, 3.2, sp=1.5, lp=5000, dk=.15); sfx('thud', 11.42, .7, sp=1.2)
for k in range(18): sfx('bite', 11.6 + k * .2083, .28, .12, sp=1.25 + .05 * (k % 4), pan=(-1) ** k * .3, dk=.1)          # the walking feet
for k in range(14): sfx('deep', 15.42 + k * .2083, .36 + .02 * k, .14, sp=1 + .03 * k, dk=.2); blip(15.42 + k * .2083, (72 + k,), .11)
sfx('riser', 18.3 - len(S['riser']) / SR * .93 * SPEED, .5, dk=.2)
sfx('subdrop', 18.32, .5, 1.4, dk=.5); sfx('barrel', 18.32, .7, dk=.5)
for k in range(13): sfx('squish' if k % 3 == 0 else 'pop', 18.7 + k * .2083, .3, .3, sp=.8 + .03 * k, pan=(-1) ** k * .35, dk=.1)
for k in range(5): sfx('heart', 18.55 + k * .625, .7, .17, dk=.3)
for k in range(2): blip(20.55 + k * .57, (86, 79), .13, .16)
sfx('glitch', 21.6, .7, .8); sfx('whoosh', 21.95, .5, rev=True, sp=.7); sfx('ratchet', 22.2, .4); sfx('thud', 22.65, .8, sp=1.1)
sfx('splash', 22.72, .8); sfx('tap', 22.55, .55, 2.2, dk=.15); sfx('foam', 23.0, .5, 1.6, dk=.15); sfx('bubbles', 23.3, .5, 1.5, sp=1.2, dk=.15)
for k in range(10): sfx('pop2', 23.15 + k * .17, .24, sp=1 + .06 * (k % 5), pan=(-1) ** k * .3, dk=.05)
sfx('whoosh', 25.45, .35, sp=1.3); sfx('crack1', 25.72, .6, .15); sfx('pop', 25.75, .6, sp=1.3)
sfx('squelch', 26.2, .8, sp=1.3, dk=.5); sfx('thud', 26.2, .6, sp=1.4); sfx('puff', 26.55, .5); sfx('bubbles', 26.65, .4, .8, sp=1.4, dk=.1); blip(26.65, (77, 81, 84, 89), .12, .1)
for k in range(5): sfx('pop', 27.85 + k * .1, .4, sp=.75 + .08 * k, pan=(-1) ** k * .35, dk=.2)
for k in range(10): blip(28.3 + k * .2083, ((77, 84), (81, 89), (79, 86), (84, 91))[k % 4], .07); sfx('pop2', 28.3 + k * .2083, .2, sp=1.1 + .03 * k, pan=(-1) ** k * .35, dk=.05)
sfx('magic', 28.3, .4)
for k in range(11): sfx('bite', 31.35 + k * .11, .42, .14, sp=1.1 + .04 * k, pan=(-1) ** k * .3, dk=.2); blip(31.35 + k * .11, (84 + k,), .09)     # antibodies lock on
for k in range(5): sfx('squish', 32.35 + k * .2083, .45, .25, sp=.9 + .08 * k, pan=(-1) ** k * .3, lp=3000, dk=.12); sfx('pop', 32.4 + k * .2083, .3, sp=.7 + .06 * k, lp=3000, dk=.1)
sfx('shield', 33.72, .5, lp=3000, dk=.3); sfx('deep', 33.72, .6)
for k in range(5): sfx('heart', 34.1 + k * .4167, .4, .17, sp=1.1, dk=.15)
sfx('sparkle', 34.9, .4, lp=4500, dk=.25); sfx('magic', 34.95, .25, lp=3500, dk=.2); blip(34.95, (77, 81, 84, 89, 93), .13)
blip(36.62, (82, 89), .13); sfx('sparkle', 36.75, .25, lp=4500, dk=.2)
for tt, sp in ((7.0, 1), (9.2, 1.1), (11.35, .9), (13.6, 1.05), (15.28, .95), (17.0, 1.1), (18.22, .9), (19.9, 1.1), (25.15, 1.05), (26.0, 1.2), (27.88, 1), (30.25, .95), (33.55, 1.05), (36.05, .9), (38.2, 1.1)):
    sfx('whoosh', tt, .42, sp=sp, pan=.25 * np.sin(tt * 3), dk=.25)           # camera moves and wipes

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
