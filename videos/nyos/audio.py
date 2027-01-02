"""audio.py SFXDIR OUT.wav - original D minor tune and every cue. Times are story seconds."""
import os, sys
os.environ['FRAMES'] = '1090'
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import mix
from mix import sfx, blip, note, add, BEAT, BAR, SR, SPEED
Dm, Bb, Gm, A, F, C = (38, [57, 62, 65]), (46, [58, 62, 65]), (43, [58, 62, 67]), (45, [57, 61, 64]), (41, [57, 60, 65]), (36, [55, 60, 64])
q8 = lambda *ms: [(k / 2, m, .4) for k, m in enumerate(ms) if m]
mix.band([Dm, F, C, Dm, Gm, Bb, A, None, Dm, Bb, Dm, Gm, A, None, Gm, Dm, Bb, F, Gm, F, C, Bb, Gm, A], {
    0: [(0, 74, .5), (.5, 77, .5), (1, 81, 1), (2, 79, .5), (2.5, 77, .5), (3, 76, 1)], 1: [(0, 77, 1), (1, 81, .5), (1.5, 84, .5), (2, 81, 1.5)], 2: [(0, 79, .75), (1, 76, .5), (1.5, 79, .5), (2, 84, 1), (3, 79, 1)],
    3: q8(74, 0, 77, 0, 74, 72, 69, 0), 4: q8(70, 74, 79, 74, 70, 74, 79, 82), 5: [(0, 81, 1), (1.5, 77, .5), (2, 74, 1.5)], 6: [(0, 76, .5), (.75, 76, .25), (1, 79, .5), (2, 81, .5), (2.75, 79, .25), (3, 76, .5)],
    8: q8(74, 77, 81, 77, 74, 77, 81, 86), 9: q8(77, 82, 86, 82, 77, 82, 86, 89), 10: [(0, 86, .5), (.5, 84, .5), (1, 81, 1), (2, 77, .5), (2.5, 81, .5), (3, 86, 1)], 11: q8(82, 79, 82, 86, 87, 86, 82, 79), 12: [(0, 81, .5), (1, 79, .5), (2, 76, .5), (3, 73, 1)],
    14: [(0, 74, 1.5), (2, 70, 1.5)], 15: [(0, 69, 1.5), (2, 74, 1.5)], 16: [(0, 74, 1), (1, 77, 1), (2, 82, 1.5)], 17: [(0, 81, 1.5), (2, 77, .5), (2.5, 79, .5), (3, 81, 1)], 18: q8(82, 79, 74, 79, 82, 86, 82, 79),
    19: q8(81, 77, 72, 77, 81, 84, 89, 84), 20: [(0, 88, 1), (1, 84, .5), (1.5, 79, .5), (2, 84, 1.5)], 21: [(0, 86, .5), (.5, 82, .5), (1, 77, 1), (2, 82, .5), (2.5, 86, .5), (3, 89, 1)], 22: [(0, 82, 1), (1.5, 79, .5), (2, 74, 1.5)], 23: q8(73, 76, 79, 76, 81, 79, 76, 73)},
    {7: (38, 33), 13: (38, 33)}, (0, 3, 8, 10, 16, 19), (6, 9, 21), 1, {3, 4, 6, 8, 9, 10, 11, 12, 18, 19, 20, 21, 23})
for k, m in enumerate((81, 77, 74, 69)): add(mix.mus, note(m, BEAT * .95, 'tri', .5, .008, .5, 1.5), 13 * BAR + k * BEAT, .2, (-1) ** k * .3)      # the lamp has a tune of its own
for k, m in enumerate((62, 65, 68, 71)): add(mix.mus, note(m, BEAT * .9, 'sq', .125, .01, .2, 2), 7 * BAR + k * BEAT, .09, (-1) ** k * .35)
every = lambda t0, t1, step: [t0 + k * step for k in range(int((t1 - t0) / step))]
rise = lambda t, g, sp: sfx('riser', t - len(mix.S.setdefault('riser', mix.load('riser'))) / SR * .93 * SPEED / sp, g, sp=sp, dk=.2)
def blast(t, g=1.):
    sfx('boom', t, 1. * g, 1.9, dk=.8); sfx('boomshort', t, .8 * g, dk=.7); sfx('hsplash', t, .9 * g, 1.6, sp=.8, dk=.4); sfx('splash', t + .05, .7 * g, sp=.7); sfx('subdrop', t, .6 * g, 1.2); sfx('rumble', t + .15, .7 * g, 2., dk=.3); sfx('foamwave', t + .2, .35 * g, 1.7, lp=5000, dk=.1)
# the night it broke
blast(.1); blip(.5, (86, 81, 86), .12); sfx('whoosh', .25, .6, sp=.8); [sfx('splash', .5 + k * .24, .3, .3, sp=1.2 + .1 * k, pan=(-1) ** k * .5, dk=.05) for k in range(6)]
# that evening
sfx('crickets', 2.1, .2, 2.1, lp=6000, dk=0); sfx('fire', 2.1, .5, 2., lp=6000, dk=.05); sfx('moo', 2.35, .5, 1.5, pan=-.3, dk=.15); blip(2.6, (77, 81), .12); [sfx('bell', t, .28, .25, sp=.8 + .05 * k, pan=-.3, dk=.05) for k, t in enumerate((2.5, 2.95, 3.3, 3.9))]; [sfx('tap', t, .35, .07, sp=.7 + .1 * (k % 2), pan=.3, dk=.04) for k, t in enumerate(every(2.3, 4.3, .26))]
# down
sfx('hsplash', 4.52, .8, 1., dk=.4); sfx('under', 4.7, .8, 2.3, dk=.2); sfx('ubub', 4.9, .6, 2.6, dk=.1); sfx('swoop', 5.0, .6, 1., sp=.6, dk=.15); [blip(5.0 + k * .16, (81 - 2 * k,), .09) for k in range(12)]; sfx('deep', 6.95, .9, dk=.5); sfx('quake', 6.6, .5, 1.1, lp=1500, dk=.1); blip(6.15, (74, 77), .12)
for k, t in enumerate(every(6.4, 7.8, .2083)): sfx('bubbles' if k % 2 else 'pop2', t, .36, .12, sp=.9 + .1 * (k % 4), pan=(-1) ** k * .4, dk=.04)
# pressed in
sfx('thud', 8.0, .8, sp=.8); blip(8.05, (74, 77), .12)
for k, t in enumerate(every(8.1, 9.45, .2083)): sfx('pop', t, .36, .1, sp=.9 + .12 * (k % 5), pan=(-1) ** k * .45, dk=.04); sfx('heart', t, .34, .14, sp=1., dk=.1)
# the bottle
[sfx('bubbles', 9.55 + k * .1, .5, .1, sp=1.2 + .2 * (k % 2), pan=(-1) ** k * .2, dk=.08) for k in range(6)]; [sfx('ratchet', 9.55 + k * .1, .22, .07, sp=.8, dk=.03) for k in range(6)]; blip(9.75, (77, 81), .12)
sfx('bottle', 10.35, 1., .5, dk=.6); sfx('can', 10.33, .6, .5); sfx('pop', 10.35, .9, dk=.4); sfx('foam', 10.4, .55, .8, lp=6500, dk=.15); sfx('splat', 10.6, .35, .3)
# something moves
sfx('stinger', 11.45, .5, 1.6, lp=3500, dk=.2); sfx('quake', 11.5, .9, 1.7, lp=1400, dk=.2); blip(11.55, (69, 68), .13); sfx('slide', 11.7, .35, 1.4, lp=1500, dk=.1); [sfx('heart', 11.9 + k * .42, .7, .2, dk=.3) for k in range(3)]
[sfx('pop2', 12.1 + k * .13 * (1 - k * .03), .3 + .03 * k, .1, sp=.9 + .08 * k, pan=(-1) ** k * .3, dk=.05) for k in range(11)]; rise(13.35, .45, 2)
# up
sfx('boomshort', 13.35, .8, dk=.6); sfx('ubub2', 13.3, .8, 2.5, sp=1.1, dk=.1); sfx('ubub', 13.5, .6, 2.3, sp=1.3, dk=.1); blip(13.7, (74, 77), .12); [blip(13.5 + k * .15, (69 + k,), .08) for k in range(16)]
for k, t in enumerate(every(13.4, 15.9, .125)): sfx('pop', t, .22 + .012 * k, .09, sp=.8 + .05 * k, pan=(-1) ** k * .45, dk=.03)
sfx('train', 14.3, .3, 1.5, lp=1800, dk=.1); rise(16.05, .75, 1.4)
# it breaks
blast(16.08, 1.); blip(16.5, (86, 81, 86), .12); sfx('thud', 17.0, .8, sp=.7); sfx('rumble', 17.3, .7, 1.8, sp=.9, dk=.2); sfx('whoosh', 17.6, .5, sp=.7); [sfx('splash', 16.5 + k * .27, .32, .3, sp=1. + .1 * k, pan=(-1) ** k * .5, dk=.05) for k in range(8)]
# over the rim
sfx('gust', 19.0, .6, 2.1, sp=.8, lp=2800, dk=.1); sfx('swoop', 19.2, .6, 1.2, sp=.6, pan=-.2, dk=.1); blip(19.4, (74, 70), .12); sfx('slide', 19.5, .4, 1.7, lp=1600, dk=.1); [sfx('drum', 19.1 + k * .2083, .42 + .03 * k, .2, dk=.2) for k in range(12)]; sfx('moo', 20.5, .5, 1., sp=.9, pan=-.3, dk=.15); [sfx('bell', 20.4 + k * .17, .25, .2, sp=.9, pan=-.3, dk=.03) for k in range(5)]
# the lamp: almost nothing else
sfx('fire', 21.7, .5, 1.2, lp=5000, dk=.05); sfx('crickets', 21.7, .13, 1., lp=5500, dk=0); [sfx('heart', t, .75, .22, dk=.2) for t in (21.9, 22.35, 22.85)]; sfx('flut', 22.3, .25, .8, lp=3000, dk=.03); sfx('blow', 23.15, .8, .7, lp=4000, dk=.3); sfx('deep', 23.27, .8, dk=.4); blip(22.5, (74, 72), .1)
# one by one
for k in range(7): t = 24.55 + .27 * k; sfx('tap', t, .55, .09, sp=.75, pan=(-1) ** k * .4, dk=.1); blip(t, (81 - 2 * k,), .1)
sfx('gust', 24.4, .35, 1.9, sp=.7, lp=2200, dk=.05); blip(24.75, (70, 69), .11); sfx('under', 24.4, .4, 2., dk=.05)
# morning
sfx('gust', 26.9, .35, 2., lp=3000, dk=.05); sfx('door', 27.15, .6, .9, pan=.2, dk=.15); [sfx('steps', 27.5, .8, 1.6, dk=.1)]; blip(27.25, (77, 82), .12); sfx('magic', 26.95, .3, lp=4000, dk=.1)
# rust
sfx('splash', 29.45, .4, .8, sp=.8); sfx('pool', 29.5, .5, 1.9, dk=.05); blip(29.75, (77, 81), .12); [sfx('splash', 29.8 + k * .31, .24, .25, sp=1.3 + .1 * (k % 3), pan=(-1) ** k * .5, dk=.03) for k in range(6)]
# the pipe
sfx('clang', 31.65, .7, dk=.3); sfx('valve', 31.75, .5, .6, dk=.2); sfx('ubub2', 31.7, .7, 2., sp=1.2, dk=.1); blip(31.9, (77, 81, 84), .12); [sfx('clang', 32.05 + k * .2083, .2, .2, sp=1.3 + .05 * k, pan=(-1) ** k * .3, dk=.05) for k in range(7)]; [blip(32.0 + k * .13, (69 + k,), .08) for k in range(14)]; rise(33.9, .5, 2.)
sfx('splash', 33.9, .8, lp=5000, dk=.4); sfx('thud', 33.9, .8, dk=.5); sfx('fount', 33.95, .45, 1.95, lp=3200, dk=.05); blip(34.15, (81, 84, 89), .13); sfx('sparkle', 34.5, .25, lp=5000, dk=.1); sfx('birds', 34.3, .14, 1.6, dk=0); [sfx('splash', 34.4 + k * .25, .22, .3, sp=.9 + .1 * (k % 3), lp=3500, pan=(-1) ** k * .4, dk=.03) for k in range(6)]
# another lake, then this one again
sfx('thud', 36.03, .8, sp=.8); sfx('rumble', 36.1, .4, 1.5, dk=.1); blip(36.15, (77, 74), .12); sfx('pool', 36.2, .4, 1.4, dk=.05)
sfx('crickets', 37.75, .22, 1.2, lp=6000, dk=0); sfx('quake', 38.3, .8, 1.6, lp=1500, dk=.15); [sfx('pop2', 38.3 + k * .12, .2 + .03 * k, .1, sp=.8 + .06 * k, pan=(-1) ** k * .3, dk=.04) for k in range(13)]; sfx('ubub2', 38.7, .55, 1.2, sp=1.2, dk=.1); [sfx('heart', 38.5 + k * .42, .7, .2, dk=.25) for k in range(3)]; rise(40.08, .6, 1.7)
for t, sp in ((2.05, 1), (4.45, .9), (7.9, 1), (9.5, 1.1), (11.15, .8), (19.0, .9), (26.85, .8), (29.4, .9), (31.6, 1.1), (36.0, .8), (37.7, .9)): sfx('whoosh', t, .38, sp=sp, lp=5500, pan=.25 * float(mix.np.sin(t * 3)), dk=.2)
mix.lim.__defaults__ = (.76,)                                # headroom, so the AAC copy does not clip
mix.finish()
