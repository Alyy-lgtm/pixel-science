"""Chiptune band, recorded-sound placer and master shared by the films (172.8 BPM, 24 bars = 33.333 s, loop-safe)."""
import os, sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR = 48000; FRAMES = int(os.environ.get('FRAMES', 1000)); SPEED = 1200 / FRAMES;   # every film is 40 story seconds; more frames = slower
BEAT = 60 / 144 / SPEED; BAR = 4 * BEAT; N = int(round(SR * FRAMES / 30))
sfxdir, out = sys.argv[1], sys.argv[2]; prog = []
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

def band(progression, lead, bed, crash, fills, arp, fast):
    """prog: one (bass, chord) per bar, None = slow-motion bar; lead: bar -> (beat, midi, length); bed: bar -> low notes"""
    global mus
    prog[:] = progression
    for b, c in enumerate(prog):
        t0 = b * BAR
        if c is None: continue
        root, ch = c
        for k, m in enumerate(ch + [ch[0] + 12]):             # warm pad, four detuned voices spread left to right
            n = int((BAR + .25) * SR); tt = np.arange(n) / SR; e = np.minimum(tt / .12, 1) * np.clip((BAR + .25 - tt) / .25, 0, 1)
            for d, pan in ((-.06, -.7), (.06, .7)):
                w = 2 * np.pi * hz(m + d) * tt + k; add(mus, (np.sin(w) + .4 * np.sin(2 * w) + .18 * np.sin(3 * w)) * e, t0, .03, pan)
        if b in crash:                          # soft crash opens each chapter
            n = int(1.1 * SR); z = sosfilt(butter(2, (1500, 9000), 'band', fs=SR, output='sos'), r.normal(size=n)) * np.exp(-np.arange(n) / SR * 5)
            add(dr, z, t0, .075, -.2)
        warm = b >= 14; fill = b % 4 == 3 or b in fills
        for s in range(8):                                   # bass in eighths
            m = root + (12 if s % 2 else 0)
            add(mus, note(m, BEAT * .42, 'tri', dec=2), t0 + s * BEAT / 2, .2)
            add(mus, note(m + 12, BEAT * .3, 'sq', .5, dec=9), t0 + s * BEAT / 2, .1)
        if b >= arp:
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
        if b in fast:
            for s in range(8): add(dr, hat(), t0 + (s / 2 + .25) * BEAT, .05)      # race: double-time hats
        if fill:
            for k in range(4): add(dr, snare(), t0 + (3 + k / 4) * BEAT, .1 + .05 * k)
        for bt, m, L in lead.get(b, []):
            x = note(m, L * BEAT * .92, 'sq', .5 if warm else .25, .005, .07, 1.6)
            add(mus, x, t0 + bt * BEAT, .15, -.25); add(mus, note(m + .07, L * BEAT * .92, 'sq', .5 if warm else .25, .005, .07, 1.6), t0 + bt * BEAT + .011, .12, .45)   # two detuned voices, left and right
            add(mus, note(m, L * BEAT * .9, 'tri', dec=1.6), t0 + bt * BEAT, .14); add(mus, x, t0 + (bt + .75) * BEAT, .035, .6)
    for b0, ms in bed.items():
        for k, m in enumerate(ms): add(mus, note(m + 12, BEAT * 1.9, 'tri', dec=.5), b0 * BAR + k * 2 * BEAT, .5)
    lp = butter(1, 5200, fs=SR, output='sos')                # round off the square waves
    mus = sosfilt(lp, np.r_[mus[-SR:], mus], axis=0)[SR:]
    ph = (np.arange(N) / SR / BEAT) % 1; on = np.array([c is not None for c in prog])[(np.arange(N) / SR / BAR).astype(int) % len(prog)]
    mus = mus * (1 - .32 * np.exp(-ph * 5) * uniform_filter1d(on.astype(float), 2000))[:, None] + dr      # everything breathes with the kick


def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{sfxdir}/{n}.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, 'f4').astype(float); x = x / np.abs(x).max()
    return x[max(np.argmax(np.abs(x) > .06) - 60, 0):]
S = {}
log = []
def sfx(n, t, g, d=None, sp=1., pan=0., rev=False, lp=None, dk=.5):
    if n not in S: S[n] = load(n)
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
        ch = (prog[int((t / SPEED + k * gap) / BAR) % len(prog)] or next(c for c in prog if c))[1]
        m = min((c + 12 * o for c in ch for o in range(5)), key=lambda c: abs(c - m))
        add(fx, note(m, .06, 'sq', .25, dec=14), t / SPEED + k * gap, g, .35 * (-1) ** k)

def room(y, sec, g):                                     # short stereo room, circular so the loop stays seamless
    n = int(sec * SR); h = np.zeros((N, 2)); h[:n] = np.random.default_rng(5).normal(size=(n, 2)) * np.exp(-np.arange(n) / SR * 6.9 / sec)[:, None]
    h[:int(.012 * SR)] = 0; h /= np.sqrt((h ** 2).sum(0))
    F = np.fft.rfft(y.mean(1))[:, None] * np.fft.rfft(h, axis=0); f = np.fft.rfftfreq(N, 1 / SR)[:, None]
    return np.fft.irfft(F / (1 + (250 / np.maximum(f, 1)) ** 4) / (1 + (f / 7000) ** 2), N, axis=0) * g
def lim(y, ceil=.84):
    a = np.abs(y).max(1); w = int(.005 * SR)
    gr = np.minimum(1, ceil / np.maximum(maximum_filter1d(a, 2 * w + 1, mode='wrap'), 1e-9))
    return y * uniform_filter1d(gr, w, mode='wrap')[:, None]
def write(y, p):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', p], input=y.astype('f4').tobytes(), check=True)
def lufs(p):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(o.split('I:')[-1].split()[0])

def finish():
    """duck, room, master tone, -14 LUFS"""
    g = 1 - uniform_filter1d(duck, int(.03 * SR), mode='wrap')
    x = mus * g[:, None] * .78 + fx * .76 + room(mus, .5, .14) * g[:, None] + room(fx, .9, .2)
    # master tone: less boom, clearer voice range, a little air (phone speakers)
    f = np.fft.rfftfreq(N, 1 / SR); lf = np.log2(np.maximum(f, 10)); bell = lambda c, w, db: db * np.exp(-((lf - np.log2(c)) / w) ** 2)
    x = np.fft.irfft(np.fft.rfft(x, axis=0) * 10 ** ((bell(150, .7, -3.5) + bell(1300, .9, 2) + bell(8000, .8, 2)) / 20)[:, None], N, axis=0)
    x = np.r_[x[-SR:], x]                                    # filter with pre-roll so the loop point is continuous
    x = sosfilt(butter(2, 32, 'high', fs=SR, output='sos'), x, axis=0)[SR:]
    gain = 1.
    for _ in range(4):
        write(lim(x * gain), out); L = lufs(out); gain *= 10 ** ((-14.0 - L) / 20)
    if len(sys.argv) > 3: write(mus * g[:, None] * .78, out + '.mus.wav'); write(fx * .76, out + '.fx.wav')
    write(lim(x * gain), out); print('LUFS', lufs(out)); print(sorted(log))
