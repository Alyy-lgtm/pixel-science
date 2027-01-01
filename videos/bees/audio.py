"""audio.py SFXDIR OUT.wav - original G minor tune and every cue. Times are story seconds."""
import os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import mix
from mix import sfx, blip, note, add, BEAT, BAR, SR, SPEED
Gm, Eb, F, Bb, Cm, D = (43, [58, 62, 67]), (39, [55, 58, 63]), (41, [57, 60, 65]), (46, [58, 62, 65]), (36, [60, 63, 67]), (38, [57, 62, 66])
q8 = lambda *ms: [(k / 2, m, .4) for k, m in enumerate(ms) if m]
mix.band([Gm, Gm, Eb, None, Cm, Gm, Eb, F, Gm, Cm, Eb, D, Bb, None, Gm, D, Gm, F, Eb, Bb, Cm, F, Gm, D], {
    0: [(0, 79, .5), (.5, 82, .5), (1, 86, .5), (1.5, 82, .5), (2, 85, 1), (3, 82, .5), (3.5, 78, .5)], 1: q8(79, 0, 79, 82, 0, 81, 79, 74), 2: [(0, 75, .75), (1, 79, .5), (1.5, 82, .5), (2, 79, 1), (3, 78, 1)],
    4: q8(72, 75, 79, 75, 84, 79, 82, 79), 5: [(0, 86, 1), (1.5, 82, .5), (2, 79, .5), (2.5, 81, .5), (3, 82, 1)], 6: q8(79, 82, 75, 79, 87, 82, 79, 82), 7: q8(81, 84, 77, 81, 84, 89, 84, 81),
    8: [(0, 79, .5), (.75, 79, .25), (1, 74, .5), (2, 79, .5), (2.75, 82, .25), (3, 81, .5)], 9: q8(75, 79, 84, 79, 75, 79, 84, 87), 10: q8(79, 82, 87, 82, 79, 82, 87, 91), 11: q8(81, 78, 74, 78, 81, 86, 81, 78),
    12: [(0, 77, .75), (1, 74, .5), (1.5, 77, .5), (2, 82, 1.5)], 14: [(0, 79, .5), (.5, 80, .5), (1, 79, 1), (2.5, 74, .5), (3, 79, 1)], 15: q8(78, 74, 81, 78, 84, 81, 86, 84),
    16: q8(79, 82, 86, 82, 79, 82, 86, 89), 17: [(0, 88, .5), (.5, 84, .5), (1, 81, 1), (2.5, 84, .5), (3, 81, 1)], 18: [(0, 79, 1), (1.5, 82, .5), (2, 75, 1.5)], 19: [(0, 77, 1), (1.5, 82, .5), (2, 74, 1.5)],
    20: [(0, 75, .5), (.5, 79, .5), (1, 84, 1), (2.5, 82, .5), (3, 79, 1)], 21: q8(77, 81, 84, 81, 86, 84, 89, 84), 22: [(0, 82, 1), (1.5, 79, .5), (2, 74, .5), (2.5, 79, .5), (3, 82, 1)], 23: q8(78, 81, 78, 86, 81, 84, 81, 78)},
    {3: (43, 38), 13: (43, 38)}, (4, 7, 9, 12, 14, 16, 21), (6, 12), 1, {1, 2, 4, 5, 6, 7, 9, 10, 11, 14, 15, 16, 17, 20, 21, 23})
for b in (3, 13):
    for k, m in enumerate((79, 86, 82, 81)): add(mix.mus, note(m, BEAT * .9, 'sq', .125, .01, .2, 2), b * BAR + k * BEAT, .085, (-1) ** k * .35)
every = lambda t0, t1, step: [t0 + k * step for k in range(int((t1 - t0) / step))]
rise = lambda t, g, sp: sfx('riser', t - len(mix.S.setdefault('riser', mix.load('riser'))) / SR * .93 * SPEED / sp, g, sp=sp, dk=.2)
wings = lambda t, d, g, sp=1., pan=0.: sfx('bee2', t, g, d / SPEED, sp=sp, pan=pan, lp=4500, dk=.08)
beat = lambda t0, t1, g=.3, sp=1.: [sfx('tap', t, g, .07, sp=sp + .15 * (k % 3), pan=(-1) ** k * .3, dk=.04) for k, t in enumerate(every(t0, t1, .2083))]
# the raid: the hornet is a lower, heavier buzz than the bees
sfx('fly', 38.0, .55, 2.1 / SPEED, sp=.62, lp=3500, dk=.15); sfx('whip', 0, .7, dk=.5); sfx('anvil', .1, .5, .5, lp=5000, dk=.4); sfx('thud', .1, 1., dk=.7); sfx('crack1', .1, .8, .25, dk=.6); sfx('deep', .1, .7); blip(.16, (91, 86, 91), .1)
sfx('swoop', .18, .5, .4, sp=1.5, pan=-.4); wings(.15, .9, .3, 1.15, -.2); blip(.5, (79, 86), .12)
for k, t in enumerate(every(.5, 2.0, .13)): sfx('tap', t, .5, .07, sp=.75 + .1 * (k % 2), pan=(-1) ** k * .25, dk=.08)
# inside
sfx('whoosh', 2.05, .5, sp=.9); sfx('swarm', 2.1, .26, 2.6, lp=4500, dk=0); blip(2.65, (79, 86), .12)
for k, t in enumerate(every(2.2, 4.3, .2083)): sfx('tap', t, .5, .09, sp=.7 + .12 * (k % 2), pan=(-1) ** k * .2, dk=.08); sfx('ratchet', t + .1, .16, .06, sp=1.6, pan=(-1) ** k * .4, dk=0)
sfx('growl', 3.6, .35, .7, sp=1.3, lp=2500, dk=.15); rise(5.2, .5, 2)
# the jump
sfx('thud', 5.2, 1., dk=.8); sfx('boomshort', 5.2, .7, dk=.7); sfx('subdrop', 5.22, .4, 1.); sfx('swarm2', 5.15, .5, 2.2, lp=5000, dk=.1); blip(5.5, (79, 86), .12)
for k, t in enumerate(every(5.33, 7.25, .104)): sfx('thud' if k % 3 == 0 else 'pop2', t, .34, .12, sp=1.5 + .07 * (k % 6), pan=(-1) ** k * .45, dk=.1)
for k in range(5): sfx('swoop', 5.35 + k * .38, .3, .3, sp=1.5 + .1 * k, pan=(-1) ** k * .5, dk=.05)
for t in (5.9, 6.5, 7.1): sfx('deep', t, .6, dk=.4)
# the engine inside a bee
sfx('whoosh', 7.7, .5); sfx('thud', 8.0, .7, sp=.9); sfx('bee', 8.0, .5, 2.5, sp=.7, lp=2600, dk=.1); blip(8.55, (79, 86), .12)
for k, t in enumerate(every(8.3, 10.9, .2083)): sfx('heart', t, .42, .12, sp=1.3 + .02 * k, dk=.15); sfx('squish', t + .1, .2, .1, sp=1.4, pan=(-1) ** k * .4, dk=.03)
sfx('fire', 9.2, .3, 1.6, lp=5000, dk=.05); rise(11.0, .4, 2.2)
# heat camera
sfx('zap', 11.0, .5, .3, lp=6000, dk=.3); sfx('glitch', 11.02, .35, .3); sfx('swarm', 11.1, .3, 1.9, sp=1.1, lp=4500, dk=.05); blip(11.45, (79, 86), .12)
for k in range(12): blip(11.15 + k * .165, (67 + 2 * k,), .1)
sfx('sizzle', 12.2, .28, 1., lp=5000, dk=.05); sfx('deep', 13.1, .7, dk=.4); blip(13.1, (91, 91, 91), .11, .06)
# face to face
sfx('growl', 13.5, .55, 1., sp=1.1, lp=3000, dk=.25); sfx('exhale', 13.7, .6, 1.3, sp=.8, lp=4000, dk=.1); sfx('exhale', 14.8, .5, 1., sp=.75, lp=4000, dk=.1); blip(13.8, (79, 86), .12); sfx('swarm2', 13.5, .25, 2., lp=3500, dk=0)
for k, t in enumerate(every(13.6, 15.7, .2856)): sfx('ratchet', t, .4, .08, sp=.9 + .1 * (k % 2), pan=(-1) ** k * .2, dk=.1); sfx('crack2', t + .14, .22, .08, sp=1.5, dk=.05)
for k in range(3): sfx('heart', 13.9 + k * .6, .6, .17, dk=.25)
# degrees
for k, t in enumerate(every(16.0, 18.3, .2083)): sfx('tap', t, .5, .07, sp=1.2 + .04 * k, dk=.05); blip(t + .1, (70 + k,), .07)
blip(16.35, (79, 86), .12); blip(17.7, (82, 86, 91), .13); sfx('bubbles', 16.1, .25, 2., lp=3500, dk=0); sfx('sizzle', 17.3, .3, 1.5, lp=5000, dk=.05); rise(18.25, .35, 2.4); sfx('zap2', 18.2, .4, .2, lp=5000, dk=.3); sfx('deep', 18.2, .7, dk=.4)
# it falls
sfx('swarm2', 19.25, .5, 1.1, sp=1.15, lp=5000, dk=.05); sfx('swoop', 19.95, .7, .6, sp=.9, dk=.2); blip(20.05, (82, 86), .12)
for k in range(6): sfx('swoop', 19.35 + k * .13, .25, .25, sp=1.6 + .1 * k, pan=(-1) ** k * .5, dk=.03)
sfx('thud', 20.59, 1., dk=.8); sfx('barrel', 20.6, .6, .5, dk=.4); sfx('debris', 20.6, .4, .6); sfx('subdrop', 20.6, .5, .9, dk=.4); sfx('thud', 20.94, .4, sp=1.4); blip(20.75, (86, 89, 94), .13)
sfx('glitch', 21.6, .7, .8); sfx('whoosh', 21.95, .5, rev=True, sp=.7); sfx('ratchet', 22.2, .4); sfx('thud', 22.65, .7, sp=1.1)
# the scent, and who follows it
for k, t in enumerate(every(22.8, 24.5, .37)): sfx('puff', t, .5, sp=1 + .1 * (k % 3), pan=(-1) ** k * .2, dk=.1); sfx('squish', t, .25, .15, sp=1.2, dk=0)
blip(23.0, (79, 86), .12); sfx('fly', 24.3, .6, 2.1, sp=.6, pan=-.4, lp=3500, dk=.1); sfx('fly', 24.7, .6, 1.8, sp=.7, pan=.4, lp=3500, dk=.1)
for k in range(8): sfx('drum', 24.9 + k * .2083, .5 + .04 * k, .2, dk=.25)
blip(24.95, (79, 78, 79), .12); sfx('deep', 25.4, .8, dk=.5); sfx('swoop', 25.1, .4, .5, pan=-.5); sfx('swoop', 25.5, .4, .5, pan=.5)
# hold on
sfx('thud', 26.9, .8, sp=1.1); sfx('swarm', 26.95, .35, 2., lp=4500, dk=.05); blip(27.35, (82, 86), .12); beat(27.0, 29.3, .4, 1.3)
for k in range(5): sfx('heart', 27.1 + k * .4167, .5, .15, dk=.2)
# what it costs
sfx('exhale', 29.7, .55, 1.3, sp=1.1, lp=4000, dk=.1); blip(30.05, (82, 86, 89), .12); sfx('magic', 30.7, .3, lp=3500, dk=.1); wings(30.0, 2.6, .12, .9); beat(29.6, 33.4, .24, 1.6)
for k in range(4): sfx('squish', 30.8 + k * .5, .25, .15, sp=1.5 + .1 * k, pan=(-1) ** k * .4, dk=.03)
# next raid
sfx('zap', 33.55, .5, .35, lp=5500, dk=.4); sfx('deep', 33.55, .7, dk=.4)
for k in range(4): blip(33.55 + k * .4167, (91, 86), .12, .1)
blip(33.9, (79, 86), .1); sfx('swarm2', 34.0, .4, 2.3, sp=1.05, lp=4500, dk=.05)
for k, t in enumerate(every(34.0, 36.8, .104)): sfx('tap', t, .36, .06, sp=1.3 + .15 * (k % 3), pan=(-1) ** k * .35, dk=.04)
# quiet, then again
sfx('forest', 36.9, .25, 2.5, dk=0); wings(36.9, 2., .2, 1.05, .3); beat(36.9, 39.2, .2, 1.6); sfx('under', 38.4, .4, 1.4); rise(40.08, .45, 2)
for t, sp in ((4.5, 1.1), (7.9, 1), (11.0, 1.1), (13.4, .95), (15.85, 1), (19.15, 1), (26.85, 1), (29.4, .95), (33.5, 1.1), (36.8, .9), (37.9, 1)): sfx('whoosh', t, .4, sp=sp, lp=5500, pan=.25 * float(mix.np.sin(t * 3)), dk=.25)
mix.finish()
