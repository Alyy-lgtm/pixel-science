"""audio.py SFXDIR OUT.wav - original E minor tune and every cue. Times are story seconds."""
import os, sys
os.environ['FRAMES'] = '1000'
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import mix
from mix import sfx, blip, note, add, BEAT, BAR, SR, SPEED
np = mix.np
Em, C, G, D, Am, B = (40, [59, 64, 67]), (36, [60, 64, 67]), (43, [59, 62, 67]), (38, [57, 62, 66]), (45, [57, 60, 64]), (47, [59, 63, 66])
q8 = lambda *ms: [(k / 2, m, .4) for k, m in enumerate(ms) if m]
mix.band([Em, C, B, None, None, Em, C, G, D, Em, C, Am, B, Em, G, D, C, G, D, G, C, Am, C, B], {
    0: [(0, 76, .5), (.5, 79, .5), (1, 83, .5), (1.5, 79, .5), (2, 76, .5), (2.75, 79, .25), (3, 83, .75)], 1: [(0, 84, .75), (.75, 83, .25), (1, 79, .5), (1.5, 76, .5), (2, 79, 1), (3, 72, .5), (3.5, 76, .5)], 2: q8(75, 0, 78, 0, 81, 78, 75, 71),
    5: q8(76, 83, 88, 83, 76, 83, 88, 86), 6: q8(84, 79, 76, 79, 84, 88, 84, 79), 7: [(0, 83, .5), (.5, 86, .5), (1, 83, .5), (1.5, 79, .5), (2, 74, 1), (3, 79, .5), (3.5, 83, .5)], 8: [(0, 81, 1), (1, 78, .5), (1.5, 74, .5), (2, 78, .5), (2.5, 81, .5), (3, 86, 1)],
    9: q8(88, 0, 83, 0, 79, 83, 88, 0), 10: [(0, 84, .5), (.75, 84, .25), (1, 88, .5), (2, 84, .5), (2.5, 79, .5), (3, 76, 1)], 11: q8(81, 84, 88, 84, 81, 76, 81, 84), 12: q8(83, 87, 83, 78, 75, 78, 83, 87),
    13: [(0, 88, .5), (.5, 86, .5), (1, 83, 1), (2, 79, .5), (2.5, 83, .5), (3, 88, 1)], 14: [(0, 86, 1), (1, 83, .5), (1.5, 79, .5), (2, 83, 1.5)], 15: [(0, 81, 1), (1, 86, .5), (1.5, 81, .5), (2, 78, 1.5)],
    16: q8(79, 84, 88, 84, 79, 84, 88, 91), 17: [(0, 86, .5), (.5, 83, .5), (1, 86, 1), (2, 83, .5), (2.5, 79, .5), (3, 83, 1)], 18: q8(86, 81, 78, 81, 86, 90, 86, 81), 19: [(0, 91, .5), (.5, 86, .5), (1, 83, .5), (1.5, 86, .5), (2, 91, 1.5)],
    20: [(0, 88, .75), (1, 84, .5), (1.5, 79, .5), (2, 84, 1.5)], 21: [(0, 84, .5), (.5, 81, .5), (1, 76, 1), (2, 81, .5), (2.5, 84, .5), (3, 88, 1)], 22: q8(84, 0, 79, 0, 76, 79, 84, 0), 23: q8(75, 78, 83, 78, 83, 87, 83, 78)},
    {3: (40, 35), 4: (40, 41)}, (0, 5, 9, 13, 16, 19), (2, 12, 15, 18), 1, {5, 6, 7, 9, 11, 12, 16, 17, 18, 23})
for k, m in enumerate((64, 66, 67, 70, 71, 73, 75, 78)): add(mix.mus, note(m, BEAT * .8, 'sq', .125, .01, .2, 2), 3 * BAR + k * BEAT, .07 + .006 * k, (-1) ** k * .35)      # climbs while the nail lifts
every = lambda t0, t1, step: [t0 + k * step for k in range(int((t1 - t0) / step))]
rise = lambda t, g, sp: sfx('riser', t - len(mix.S.setdefault('riser', mix.load('riser'))) / SR * .93 * SPEED / sp, g, sp=sp, dk=.2)
side = lambda k, w=.4: (-1) ** k * w
# the knock
sfx('whoosh', 39.86, .6, sp=1.2, dk=.1); sfx('thud', .2, 1., dk=.8); sfx('barrel', .2, .9, .7, dk=.6); sfx('crack1', .2, .9, dk=.6); sfx('boomshort', .2, .8, 1.2, dk=.6); sfx('subdrop', .2, .45, .9); sfx('twang', .26, .4, .7, sp=1.4, pan=-.2, dk=.1); sfx('splat', .3, .4, .3)
blip(.45, (88, 83, 88), .11); [sfx('swoop', .4 + k * .17, .22, .16, sp=1.6, pan=-.1 * k, dk=.04) for k in range(4)]; sfx('tap', 1.14, .8, .12, sp=1.3, pan=-.3, dk=.1); sfx('tap', 1.44, .6, .1, sp=1.6, pan=-.35, dk=.08)
[sfx('heart', t, .7, .25, dk=.25) for t in (.95, 1.45, 1.95)]; [sfx('pop2', t, .3, .1, sp=.8 + .1 * k, pan=.2, dk=.04) for k, t in enumerate((1.3, 1.7, 2.05))]; sfx('glitch', 2.36, .5, .7, lp=7000, dk=.3); sfx('swoop', 2.4, .5, .6, rev=True, dk=.1)
# slow motion
sfx('under', 3.1, .55, 2.6, dk=.1); sfx('boomshort', 3.05, .5, dk=.3); blip(3.35, (76, 79), .12); [sfx('heart', 3.4 + .62 * k, .75, .25, dk=.25) for k in range(8)]
sfx('thud', 4.45, .8, sp=.7, dk=.4); blip(5.2, (71, 76), .12); blip(6.75, (75, 78), .12)
for t in (4.6, 5.42, 6.45, 7.55): sfx('crack2', t, .45, .35, sp=.7, lp=5000, dk=.2); sfx('squelch', t, .6, .5, sp=.8, dk=.15); sfx('ratchet', t, .3, .3, sp=.7, dk=.05)
for k, t in enumerate((5.48, 5.56, 5.63, 5.72, 6.5, 6.57, 6.63, 6.7, 6.79, 6.9, 7.58, 7.63, 7.69, 7.76, 7.84, 7.95)): sfx('pop', t, .42, .09, sp=.9 + .06 * k, pan=side(k), dk=.05)
[sfx('zap2' if k % 2 else 'zap', t, .26, .16, sp=1.1 + .1 * (k % 3), lp=6000, pan=side(k, .3), dk=.05) for k, t in enumerate((6.25, 6.6, 6.95, 7.3, 7.6, 7.9))]; rise(8.33, .75, 1.5)
# it tears off
sfx('crack1', 8.33, 1., dk=.8); sfx('boom', 8.33, .9, 1.5, dk=.8); sfx('whip', 8.33, .7, .5, dk=.3); sfx('splat', 8.35, .9, .5, dk=.5); sfx('subdrop', 8.33, .55, 1.1); sfx('swoop', 8.45, .6, .8, pan=-.3, dk=.1)
sfx('squelch', 8.7, .6, .8, dk=.1); sfx('ubub', 8.8, .4, 2., sp=1.2, dk=.05); blip(8.95, (79, 76), .12); [sfx('heart', 8.9 + .42 * k, .7, .22, dk=.2) for k in range(5)]; [sfx('splash', t, .2, .22, sp=1.5 + .1 * (k % 3), pan=.3, lp=6000, dk=.03) for k, t in enumerate((10.1, 10.5, 10.9, 11.4, 12., 12.6))]
# clot
blip(10.95, (83, 88), .12); [sfx('pop2', 10.9 + k * .1042, .3 + .1 * (k % 4 == 0), .1, sp=.9 + .07 * (k % 7), pan=side(k), dk=.04) for k in range(20)]
blip(13.45, (79, 83, 88), .12); [sfx('twang', 13.35 + k * .1042, .2, .16, sp=1.2 + .07 * k, pan=side(k, .5), dk=.04) for k in range(16)]; [blip(13.4 + k * .1042, (76 + k,), .06) for k in range(15)]
sfx('debris', 15.7, .4, 1.1, sp=.8, lp=3500, dk=.1); sfx('thud', 15.85, .6, sp=.8); blip(15.95, (76, 71), .12); [sfx('tap', 15.9 + k * .2083, .35, .08, sp=.6, pan=side(k), dk=.05) for k in range(7)]
# germs and cells
sfx('bubbles', 17.5, .5, .6, sp=1.1, dk=.08); blip(17.75, (75, 72), .13); [sfx('squish', 17.6 + k * .2083, .3, .14, sp=1.2 + .1 * (k % 3), pan=side(k), dk=.05) for k in range(7)]
sfx('boomshort', 19.2, .5, dk=.3); blip(19.35, (83, 88, 91), .13)
for i, g in enumerate(sorted(19.0 + 1.9 * np.random.default_rng(9).random((900, 5))[200:224, 2])): sfx('gulp' if i % 3 == 0 else 'pop', g, .45 if i % 3 == 0 else .36, .2, sp=1.1 + .05 * (i % 5), pan=side(i), dk=.06)
# new skin
sfx('swoop', 21.6, .35, .7, dk=.1); blip(21.85, (79, 83, 86), .12); [sfx('squish', 21.8 + k * .2083, .26, .13, sp=1.4 + .03 * k, pan=side(k, .6 - .04 * k), dk=.04) for k in range(13)]; [blip(21.9 + k * .2083, (67 + k,), .07) for k in range(13)]; sfx('thud', 24.5, .6, dk=.3); sfx('sparkle', 24.5, .3, lp=6000, dk=.05)
# the root builds a nail
sfx('debris', 24.7, .4, 1., lp=4000, dk=.1); blip(24.45, (79, 84), .12); sfx('magic', 26.3, .4, lp=6000, dk=.1); blip(26.35, (83, 88), .12); [sfx('pop2', 26.25 + k * .2083, .34, .11, sp=.8 + .05 * (k % 4), pan=-.2, dk=.04) for k in range(8)]; blip(28.15, (83, 86, 91), .13); sfx('boomshort', 26.25, .5, dk=.3)
[sfx('ratchet', 26.25 + k * .2083, .36, .1, sp=.8 + .02 * k, pan=-.3 + .03 * k, dk=.03) for k in range(25)]
T = np.interp(np.arange(150, 462, 15), [140, 460], [24.65, 25.75])
[blip(26.25 + k * .2083, (64 + k,), .07) for k in range(24)]
for i, t in enumerate(T): sfx('crack2' if i % 2 else 'crack1', t, .3 + .1 * (i % 3 == 0), .14, sp=1.2 + .08 * (i % 4), pan=-.4 + .04 * i, lp=6500, dk=.06)
sfx('thud', 31.4, .5, sp=1.1, dk=.2); blip(31.6, (91, 95), .13); sfx('sparkle', 32.1, .45, lp=7000, dk=.08); sfx('magic', 32.1, .35, lp=6000, dk=.05)
# healed, and off again
sfx('whoosh', 33.4, .4, lp=5500, dk=.2); sfx('sparkle', 34.55, .45, lp=7000, dk=.08); blip(34.6, (88, 91, 95), .13); [sfx('tap', t, .4, .1, sp=.7, dk=.05) for t in (34.9, 35.35, 35.8)]; sfx('crickets', 33.5, .1, 5., lp=5500, dk=0)
sfx('rustle', 36.6, .5, .9, lp=6000, pan=-.1, dk=.08); sfx('swoop', 36.9, .4, .9, sp=.8, pan=-.3, dk=.08); sfx('tap', 38.1, .5, .12, sp=.5, pan=-.5, dk=.08); sfx('swoop', 38.8, .55, 1., pan=-.2, dk=.1); rise(40.2, .55, 1.6)
mix.lim.__defaults__ = (.76,)                                # headroom, so the AAC copy does not clip
mix.finish()
