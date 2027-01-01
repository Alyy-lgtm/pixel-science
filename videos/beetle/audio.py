"""audio.py SFXDIR OUT.wav - original D minor tune and every cue. Times are story seconds."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import mix
from mix import sfx, blip, note, add, BEAT, BAR, SR, SPEED
Dm, Bb, C, F, Gm, A = (38, [57, 62, 65]), (46, [58, 62, 65]), (36, [60, 64, 67]), (41, [57, 60, 65]), (43, [58, 62, 67]), (45, [57, 61, 64])
q8 = lambda *ms: [(k / 2, m, .4) for k, m in enumerate(ms) if m]
mix.band([Dm, Dm, C, None, Dm, F, C, A, Dm, Bb, Gm, A, F, None, Dm, C, F, C, Bb, C, F, C, Bb, A], {
    0: [(0, 86, .5), (.75, 81, .25), (1, 77, .5), (1.5, 79, .5), (2, 81, 1), (3, 74, .5), (3.5, 76, .5)], 1: q8(77, 0, 74, 77, 81, 0, 79, 77), 2: [(0, 79, .5), (.5, 76, .5), (1, 72, 1), (2.5, 76, .5), (3, 73, .5), (3.5, 69, .5)],
    4: q8(74, 81, 77, 81, 86, 81, 77, 81), 5: [(0, 84, 1), (1.5, 81, .5), (2, 77, 1), (3, 79, .5), (3.5, 81, .5)], 6: q8(79, 84, 76, 84, 88, 84, 79, 76), 7: [(0, 81, .5), (.5, 85, .5), (1, 88, 1), (2.5, 85, .5), (3, 81, 1)],
    8: [(0, 74, .5), (.75, 74, .25), (1, 77, .5), (2, 74, .5), (2.75, 74, .25), (3, 81, .5)], 9: [(0, 82, 1), (1.5, 77, .5), (2, 74, 1), (3.5, 77, .5)], 10: q8(79, 82, 86, 82, 79, 82, 86, 91), 11: q8(85, 88, 81, 85, 88, 93, 88, 85),
    12: [(0, 77, .75), (1, 72, .5), (1.5, 77, .5), (2, 81, 1.5)], 14: q8(86, 81, 77, 81, 86, 89, 86, 81), 15: q8(84, 79, 76, 79, 84, 88, 84, 79),
    16: [(0, 81, .5), (.5, 84, .5), (1, 89, 1), (2.5, 88, .5), (3, 84, 1)], 17: [(0, 88, .5), (.5, 84, .5), (1, 79, 1), (2.5, 84, .5), (3, 88, 1)], 18: [(0, 86, .75), (1, 82, .5), (1.5, 86, .5), (2, 89, 1.5)], 19: q8(88, 84, 79, 84, 88, 91, 88, 84),
    20: [(0, 89, 1), (1.5, 84, .5), (2, 81, .5), (2.5, 84, .5), (3, 89, 1)], 21: [(0, 88, .5), (.5, 84, .5), (1, 79, 1), (2.5, 84, .5), (3, 79, 1)], 22: [(0, 77, .5), (1, 74, .5), (2, 82, .5), (3, 77, .5)], 23: q8(81, 0, 81, 85, 81, 85, 88, 85)},
    {3: (38, 33), 13: (38, 33)}, (4, 8, 12, 14, 16, 20), (2, 12), 1, {1, 2, 4, 5, 6, 7, 10, 11, 14, 15, 17, 18, 19, 20, 21, 23})
for b in (3, 13):
    for k, m in enumerate((74, 81, 77, 76)): add(mix.mus, note(m, BEAT * .9, 'sq', .125, .01, .2, 2), b * BAR + k * BEAT, .085, (-1) ** k * .35)
every = lambda t0, t1, step: [t0 + k * step for k in range(int((t1 - t0) / step))]
def spray(t, d, g=1.):
    """pulses: a fast rattle with a soft steam tail"""
    sfx('boomshort', t, .8 * g, .5, sp=1.1, dk=.6); sfx('burst', t, .6 * g, min(d / SPEED, .6), sp=1.25, lp=5000, dk=.35); sfx('steam', t, .32 * g, d / SPEED, lp=4200, dk=.1); sfx('boil', t + .1, .4 * g, d / SPEED, lp=4000, dk=.1)

for t, d in ((0, 2.), (13.4, 6.5), (19.9, 1.7), (36.8, 3.2)): sfx('forest', t, .22, d / SPEED, dk=0)
# the strike
sfx('whip', .0, .9, dk=.6); sfx('splat', .1, 1., dk=.7); sfx('thud', .1, .9, sp=1.1, dk=.7); sfx('deep', .1, .6); blip(.16, (93, 86, 93), .1)
sfx('swoop', .2, .5, .4, sp=1.6); sfx('thud', .45, .8, .2, sp=1.2, dk=.5); sfx('squish', .46, .6, .25)
sfx('gulp', .6, 1., dk=.6); sfx('gulp', .92, .8, sp=1.15, dk=.4); blip(.65, (81, 86), .12); sfx('squelch', 1.15, .7, sp=.9)
for k, t in enumerate(every(1.3, 2.0, .2083)): sfx('tap', t, .35, .1, sp=1.5 + .1 * (k % 3), pan=(-1) ** k * .3, dk=.05)
# down the hatch
sfx('whoosh', 2.05, .5, sp=.9); sfx('swoop', 2.25, .5, .6, sp=.9, dk=.2); blip(2.5, (81, 86), .12)
sfx('splash', 2.94, .8, 1.); sfx('squelch', 2.94, .8, sp=.8, dk=.5); sfx('pool', 2.96, .5, 1.); sfx('bubbles', 3.1, .4, 1.2, lp=3500, dk=.05)
for k, t in enumerate(every(3.3, 4.4, .2083)): sfx('pop2' if k % 2 else 'squish', t, .28, .2, sp=.8 + .07 * (k % 4), pan=(-1) ** k * .35, dk=.05)
blip(4.02, (86, 89, 93), .12); sfx('whoosh', 4.35, .45)
# the gun
blip(4.8, (81, 86), .12); sfx('bubbles', 4.6, .35, 1.3, sp=.8, lp=3000, dk=.05)
for k, t in enumerate(every(4.7, 5.8, .2083)): sfx('pop', t, .25, sp=.8 + .06 * (k % 5), pan=(-1) ** k * .35, dk=.05)
def shot(b, g=1.):
    sfx('valve', b - .36, .55 * g, .3, sp=1.3, dk=.2); sfx('bottle', b - .2, .45 * g, .2, sp=1.1, dk=.1)
    sfx('boomshort', b, 1. * g, dk=.8); sfx('thud', b, .7 * g, sp=.9, dk=.6); sfx('steam', b + .05, .25 * g, .4, lp=4000, dk=.05)
sfx('riser', 6.14 - len(mix.S.setdefault('riser', mix.load('riser'))) / SR * .93 * SPEED / 2, .5, sp=2, dk=.25)
shot(6.14); sfx('boom', 6.14, .75, 1.3, dk=.8); sfx('subdrop', 6.16, .4, 1., dk=.5); blip(6.32, (81, 86), .12); shot(6.8, .75); shot(7.35, .8); sfx('whoosh', 7.75, .45)
# spray against the stomach wall
for t, d, g in ((8.0, .7, 1), (9.0, .75, .9), (10.1, 1.0, .85), (11.1, 1.0, .8), (12.35, .8, .9)): spray(t, d, g); sfx('squish', t + .1, .6, sp=.75, dk=.2)
blip(8.35, (81, 86), .12); blip(10.55, (86, 86, 86, 86), .12, .06)
for k in range(9): sfx('zap2', 10.6 + k * .15, .2, .07, sp=.9 + .04 * k, pan=(-1) ** k * .35, lp=5000, dk=.05)
for k in range(5): sfx('squelch', 11.95 + k * .22, .5, .25, sp=.8 + .06 * k, pan=(-1) ** k * .3, dk=.2)
# heard from outside
for k, b in enumerate((13.6, 14.15, 14.6, 15.1)): sfx('muffle', b, .55, .7, sp=1.1 + .05 * k, dk=.6); sfx('thud', b, .6, sp=.85, lp=1400, dk=.6); sfx('croak2', b + .1, .45, .35, sp=1.15 - .04 * k, pan=.2)
blip(13.8, (81, 86), .12)
for k, t in enumerate(every(15.9, 19.0, .2083)): sfx('tap', t, .32 + .012 * k, .08, sp=1.3 + .2 * (k % 2), pan=(-1) ** k * .3, dk=.05)
sfx('crickets', 15.9, .18, 2.5, dk=0); blip(16.35, (81, 86), .12); sfx('heart', 16.0, .5, .17); sfx('heart', 16.83, .5, .17); sfx('croak', 17.2, .5, .8, sp=1.1); sfx('squelch', 18.2, .6, sp=.7); sfx('heart', 17.66, .5, .17)
# out
sfx('riser', 19.9 - len(mix.S['riser']) / SR * .93 * SPEED / 2.4, .4, sp=2.4, dk=.2)
sfx('gulp', 19.33, .8, sp=.8); sfx('gulp', 19.63, .9, sp=.9); sfx('burp', 19.86, .9, .8, sp=1.05, dk=.5); sfx('splat', 19.94, .9, sp=.8, dk=.5); sfx('splash', 19.95, .5, .8); sfx('swoop', 19.95, .5, .5, sp=1.3)
sfx('thud', 20.42, .7, sp=1.3); sfx('squish', 20.42, .7, dk=.3); blip(20.45, (81, 84, 89), .12)
for k in range(5): sfx('tap', 20.77 + k * .07, .45, .06, sp=1.5 + .1 * k, pan=(-1) ** k * .3, dk=.05)
sfx('rustle', 20.75, .4, .4, dk=.05)
for k, t in enumerate(every(21.1, 21.6, .104)): sfx('tap', t, .35, .06, sp=1.7 + .1 * (k % 2), pan=.3, dk=.05)
sfx('glitch', 21.6, .7, .8); sfx('whoosh', 21.95, .5, rev=True, sp=.7); sfx('ratchet', 22.2, .4); sfx('thud', 22.65, .7, sp=1.1)
# how it repeats
for b, g in ((23.45, 1.), (24.3, .85), (25.05, .9), (25.65, .8), (26.2, .8), (26.7, .7)): shot(b, g); sfx('ratchet', b + .02, .45, .1, sp=1.2, dk=.2)
blip(23.55, (81, 86), .12); blip(25.2, (86, 89, 93), .12); sfx('bubbles', 22.9, .3, 2., sp=.8, lp=3000, dk=.05)
# ants
for k, t in enumerate(every(26.95, 27.4, .07)): sfx('tap', t, .28, .05, sp=1.9 + .2 * (k % 2), pan=-.5, dk=0)
spray(27.45, .5); blip(27.4, (81, 86), .12); sfx('swoop', 27.58, .5, .4, sp=1.7, pan=-.5)
for k, t in enumerate(every(27.95, 28.45, .07)): sfx('tap', t, .28, .05, sp=1.9 + .2 * (k % 2), pan=.5, dk=0)
spray(28.5, .55); sfx('swoop', 28.64, .5, .4, sp=1.7, pan=.5); sfx('rustle', 27.0, .25, 1.8, dk=0)
# seven toads
for k, t in enumerate((29.95, 30.45, 30.95)): sfx('burp', t - .03, .75, .4, sp=1.15 + .1 * k, pan=(.4, 0, -.4)[k], dk=.4); sfx('splat', t + .02, .7, sp=1. + .1 * k, pan=(.4, 0, -.4)[k]); blip(t + .33, (89 + 2 * k, 96), .14)
sfx('croak2', 29.55, .5, sp=1.1); sfx('croak2', 32.2, .4, sp=.95, pan=-.3); [(sfx('pop', t, .5, sp=1.1 + .1 * k), sfx('whoosh', t - .12, .35, sp=1.3, lp=5000), blip(t, (89 + 3 * k, 96 + 3 * k), .13)) for k, t in enumerate((31.55, 32.2, 32.8))]; sfx('sparkle', 31.7, .3, lp=4500, dk=.1)
# big and small
for k, t in enumerate(every(33.4, 36.7, .2083)): sfx('tap', t, .42, .09, sp=1. + .15 * (k % 2), pan=.2 * (-1) ** k, dk=.05); sfx('tap', t + .1, .22, .05, sp=1.9, pan=-.4, dk=0)
blip(33.85, (81, 86, 89), .13); sfx('sparkle', 34.4, .3, lp=4500, dk=.1); sfx('rustle', 33.4, .25, 2.5, dk=0)
# it never learns
for k, t in enumerate(every(36.9, 38.9, .2083)): sfx('tap', t, .3, .07, sp=1.5 + .2 * (k % 2), pan=.4, dk=.05)
sfx('whoosh', 34.0, .4, sp=1.2, lp=5000); sfx('whoosh', 39.1, .4, sp=1.3, lp=5000); sfx('croak', 38.1, .6, .9, pan=-.2); sfx('under', 38.9, .5, 1.); sfx('squish', 39.3, .5, .3, sp=.8, pan=-.2); sfx('swoop', 39.75, .6, .35, sp=1.5, dk=.2)
for t, sp in ((7.9, 1.1), (9.85, 1), (13.4, 1), (15.8, .95), (19.1, 1), (26.85, 1), (29.4, 1), (31.3, .95), (33.3, 1.05), (36.8, .9), (37.95, 1.1)): sfx('whoosh', t, .4, sp=sp, lp=5500, pan=.25 * float(mix.np.sin(t * 3)), dk=.25)
mix.finish()
