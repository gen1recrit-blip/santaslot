"""The Multi present. A heavy glossy box with a lid that never sits still: it thumps down and its lid bounces; at rest
something inside rattles it now and then, the lid peeks up (a gold glow leaks out) and it gives a little hop; for a
win the lid pops right up with the bow spinning and drops back while gold light and stars pour out; a multiplier
makes it shudder with gold and kick; when it is cleared it blows apart in gold stars and streamers; and when the game
sets it off (`burst`, played with hold) it strains and rattles until the lid blows off with the bow spinning away,
gold light and stars pour out, and it stands open, glowing inside, on its last frame.

The lid is its own part (its ribbon and the two tails ride it), the bow sits on it (knot `bow` with its own size,
loops `bow_l`/`bow_r` springing from it), the box carries its bands, its painted dark inside (`inside`) and the light
in it (`light1..3`: flat pools of pale gold, one inside the other, dark at rest and lit through their alpha whenever
the lid comes off; an effect cannot hold the burst's last frame, a part can)."""
import math

OPEN = (49.8, 46.5)          # the middle of the box's opening (under the lid), box coords
LIGHT_A = (.58, .62, .85)     # the three light pools' alpha at full light (outer, middle, core)


def lights(c, rows):
    """the light in the box: rows of (frame, level 0..1, ease); the core lags the outer pool a frame on the way up
    (the light fills the box from its middle out ... seen as rings catching). Dark at frame 0 and at a resting
    clip's end unless keyed there (a part rests lit, a = 1)."""
    rows = sorted(rows)
    if rows[0][0] != 0:
        rows.insert(0, (0, 0.0, "inout"))
    if c.end_rest and not c.loop and rows[-1][0] != c.n - 1:
        rows.append((c.n - 1, 0.0, "inout"))
    for i, a in enumerate(LIGHT_A):
        for f, lv, e in rows:
            c.key(f"light{i + 1}", f, a=round(a * lv, 3), ease=e)


def ground_ring(c, sprite, at, f, w=70, dur=10, peak=.7):
    """a shock ring flat on the ground (an ellipse spreading out under the foot)"""
    b = c.fx_bone(sprite, at, w, "back")
    c.key(b, f, a=peak, sx=.25, sy=.08, ease="expo_out")
    c.key(b, f + dur, sx=1.0, sy=.3)
    c.key(b, f + int(dur * .4), a=peak, ease="in")
    c.key(b, f + dur, a=0)
    return b


def shafts(c, sprite, f, n=4, length=46, spread=56, dur=14, hold=None, peak=.85, z="light3"):
    """light shafts fanning up out of the open box: each a beam standing on the opening, growing up from it; it fades
    with its size after dur frames, or stays lit from `hold` on (the burst's last frame)"""
    names = []
    for i in range(n):
        th = (-spread / 2 + spread * (i + .5) / n) if n > 1 else 0.0
        t = math.radians(th)
        cx, cy = OPEN[0] + math.sin(t) * length * .42, OPEN[1] - math.cos(t) * length * .42
        b = c.fx_bone(sprite, (cx, cy), length, z)
        d = i % 2
        c.key(b, f + d, a=peak, sx=.4, sy=.1, r=-th, y=-length * .4, ease="expo_out")
        c.key(b, f + d + 5, sx=1.0, sy=1.0, y=0, ease="inout")
        if hold is None:
            c.key(b, f + d + dur - 4, sx=.85, sy=1.05, ease="in")
            c.key(b, f + d + dur, sx=0, sy=.6, a=peak)
            c.key(b, f + d + dur + 1, a=0)
        else:
            c.key(b, hold, sx=.8, sy=.9, a=peak * .75, ease="inout")
        names.append(b)
    return names


def animate(R):
    FX = R.FX

    # ---- land: the box thumps down (frame 0 is the hit), the lid bounces --------------------------------------------
    c = R.clip("land", 24)
    c.key("root", 0, sx=1.13, sy=.85, ease="out")
    c.key("root", 4, sx=.96, sy=1.05, ease="inout")
    c.key("root", 8, sx=1.02, sy=.98, ease="inout")
    c.key("root", 12)
    c.key("lid", 0, y=-1.2, r=0, sx=1.03, sy=.95, ease="out")
    c.key("lid", 3, y=0, sx=1, sy=1, ease="out")
    c.key("lid", 7, y=5, r=3.5, ease="inout")              # it jumps off the box, one side higher ...
    c.key("lid", 11, y=0, r=-1, ease="in")                 # ... claps back down ...
    c.key("lid", 12, sx=1.03, sy=.96, ease="out")
    c.key("lid", 15, y=1.3, r=.6, sx=1, sy=1, ease="inout")  # ... and a little skip
    c.key("lid", 18, y=0, r=0, ease="in")
    c.key("lid", 21)
    c.key("bow", 0, sx=1.12, sy=.84, ease="out")
    c.key("bow", 5, sx=.94, sy=1.08, ease="inout")
    c.key("bow", 10, sx=1.04, sy=.96, ease="inout")
    c.key("bow", 13, sx=.98, sy=1.02, ease="inout")
    c.key("bow", 17)
    c.dangle("bow_l", freq=2.3, zeta=.2, gain=1.2, limit=16)
    c.dangle("bow_r", freq=2.1, zeta=.2, gain=1.2, limit=16)
    c.glow(FX.GLOW_GOLD, OPEN, 4, 13, size=80, peak=.8, z="light3")
    lights(c, [(4, 0, "out"), (7, .45, "inout"), (10, .1, "in"), (11, 0, "inout"), (14, .12, "inout"), (17, 0, "inout")])
    c.burst(FX.STAR_GOLD, R.offset("lid.mid", 0, 6), 4, f=6, dist=26, size=9, dur=11, spin=220, angle=-90, spread=160)
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 7, f=0, dist=32, size=17, dur=13, z="back", angle=90, spread=220, rise=-3)
    ground_ring(c, FX.RING_WHITE, R.offset("foot", 0, -1), 0, w=96, dur=11)

    # ---- idle: a rattle from inside, the lid peeks up (a glow leaks out), a little hop -------------------------------
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (8, 1), (16, 0)):
        c.key("root", f, sy=1 + .012 * k, sx=1 - .006 * k, x=0, r=0, ease="inout")
    for i, f in enumerate(range(18, 30, 2)):                # something inside rattles it
        c.key("root", f, x=(.7 if i % 2 else -.7) * (1 - i * .12), r=(1.2 if i % 2 else -1.2) * (1 - i * .12), ease="inout")
    c.key("root", 30, x=0, r=0, sy=1, sx=1, ease="inout")
    c.key("root", 66, sx=1, sy=1, y=0, ease="out")
    c.key("root", 69, sx=1.05, sy=.94, ease="out")         # ... and a little hop
    c.key("root", 74, y=2.4, sx=.98, sy=1.03, ease="in")
    c.key("root", 78, y=0, sx=1.04, sy=.95, ease="out")
    c.key("root", 82)
    c.key("lid", 0, y=0, r=0, ease="inout")
    for i, f in enumerate(range(19, 29, 2)):
        c.key("lid", f, y=.7 if i % 2 == 0 else 0, ease="inout")
    c.key("lid", 29, y=0, r=0, ease="inout")
    c.key("lid", 40, y=0, r=0, ease="out")                 # the lid peeks up ...
    c.key("lid", 46, y=3, r=4, ease="inout")
    c.key("lid", 52, y=2.6, r=3, ease="in")
    c.key("lid", 56, y=0, r=-.5, ease="out")               # ... and claps shut
    c.key("lid", 60, y=0, r=0, ease="inout")
    c.key("lid", 70, y=0, ease="inout")
    c.key("lid", 76, y=1.2, ease="in")                     # (the hop's follow-through)
    c.key("lid", 80, y=-.4, ease="inout")
    c.key("lid", 84)
    c.dangle("bow_l", freq=1.8, zeta=.25, gain=1.0, limit=9)
    c.dangle("bow_r", freq=1.7, zeta=.25, gain=1.0, limit=9)
    c.glow(FX.GLOW_GOLD, OPEN, 42, 57, size=70, peak=.75, z="light3")
    lights(c, [(18, 0, "inout"), (21, .2, "inout"), (24, .08, "inout"), (27, .2, "inout"), (30, 0, "inout"),
               (41, 0, "out"), (46, .6, "inout"), (52, .5, "in"), (56, 0, "inout")])
    c.twinkle(FX.STAR_GOLD, R.offset("lid.mid", -10, -2), 47, size=9, dur=10)
    c.twinkle(FX.STAR_WHITE, R.offset("bow.mid", 7, -6), 6, size=11, dur=12)

    # ---- win: the lid pops right up, the bow spins, gold pours out, the lid drops back -------------------------------
    c = R.clip("win", 48)
    c.key("root", 0, y=0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 3, x=-.8, sx=1.04, sy=.95, ease="inout")
    c.key("root", 5, x=.8, sx=1.08, sy=.9, ease="out")     # it gathers ...
    c.key("root", 8, x=0, y=2.5, sx=.95, sy=1.08, ease="out")   # ... and kicks the lid off
    c.key("root", 13, y=0, sx=1.02, sy=.98, ease="inout")
    c.key("root", 23, sx=1, sy=1, ease="out")
    c.key("root", 25, sx=1.08, sy=.9, ease="out")          # the lid lands on it
    c.key("root", 29, sx=.97, sy=1.04, ease="inout")
    c.key("root", 33, sx=1.01, sy=.99, ease="inout")
    c.key("root", 36)
    c.key("lid", 0, y=0, r=0, sx=1, sy=1, ease="inout")
    c.key("lid", 5, y=-.8, sx=1.03, sy=.96, ease="out")
    c.key("lid", 8, y=4, sx=.97, sy=1.04, ease="out")
    c.key("lid", 14, y=16, r=9, sx=1, sy=1, ease="out")    # up it goes, tipping
    c.key("lid", 17, y=16.5, r=6, ease="in")
    c.key("lid", 24, y=0, r=-1.5, ease="out")              # and drops back on
    c.key("lid", 25, sx=1.04, sy=.94, ease="out")
    c.key("lid", 29, y=2, r=1, sx=.99, sy=1.02, ease="inout")
    c.key("lid", 32, y=0, r=0, sx=1, sy=1, ease="in")
    c.key("lid", 35, sy=.98, sx=1.01, ease="inout")
    c.key("lid", 38)
    c.key("bow", 0, r=0, sx=1, sy=1, ease="inout")
    c.key("bow", 8, r=0, sx=.9, sy=1.12, ease="out")
    c.key("bow", 22, r=-360, sx=1.08, sy=1.08, ease="const")    # one full spin in the air
    c.key("bow", 23, r=0, sx=1.04, sy=1.04, ease="out")
    c.key("bow", 25, sx=1.12, sy=.86, ease="out")
    c.key("bow", 30, sx=.96, sy=1.05, ease="inout")
    c.key("bow", 35)
    c.dangle("bow_l", freq=2.2, zeta=.18, gain=1.0, spin_gain=.3, limit=22)
    c.dangle("bow_r", freq=2.0, zeta=.18, gain=1.0, spin_gain=.3, limit=22)
    c.glow(FX.GLOW_GOLD, OPEN, 7, 26, size=120, peak=.95, z="light3", pulse=14)
    lights(c, [(6, 0, "out"), (10, 1, "inout"), (15, .8, "inout"), (19, 1, "inout"), (23, .6, "in"), (24, 0, "inout")])
    shafts(c, FX.STREAK, 8, n=5, length=50, spread=70, dur=15)
    c.burst(FX.STAR_GOLD, R.offset("lid.mid", 0, 2), 9, f=10, dist=44, size=13, dur=16, spin=260, angle=-90, spread=150,
            z="light3")
    c.burst(FX.STAR_WHITE, R.offset("lid.mid", 0, 0), 5, f=12, dist=34, size=10, dur=13, spin=200, angle=-90, spread=200)
    c.ring(FX.RING_GOLD, R.offset("lid.mid", 0, 4), 24, size=110, dur=11, z="back", peak=.8)
    c.twinkle(FX.STAR_WHITE, R.offset("bow.mid", -12, -6), 30, size=13, dur=10)
    c.twinkle(FX.STAR_GOLD, R.offset("box.mid", 22, 4), 34, size=11, dur=10)
    c.flash(0, 0); c.flash(13, .4, ease="inout"); c.flash(28, 0)

    # ---- multi: it shudders with gold, swells and kicks ---------------------------------------------------------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.5 if i % 2 else -1.5) * (1 + i * .2), sx=1 + .018 * i, sy=1 + .012 * i, r=(-1 if i % 2 else 1) * i * .5,
              ease="inout")
    c.key("root", 10, x=0, r=0, sx=1.1, sy=.87, ease="out3")
    c.key("root", 14, sx=.95, sy=1.15, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    c.key("lid", 0, y=0, r=0, ease="inout")
    for i, f in enumerate(range(3, 10, 2)):
        c.key("lid", f, y=.9 + .3 * i, r=(2 if i % 2 else -2), ease="inout")
    c.key("lid", 10, y=0, r=0, ease="out")
    c.key("lid", 15, y=6, r=-4, ease="out")
    c.key("lid", 20, y=0, r=1, ease="in")
    c.key("lid", 22, sy=.96, sx=1.03, ease="out")
    c.key("lid", 26)
    c.key("bow", 0, r=0, sx=1, sy=1, ease="inout")
    c.key("bow", 10, r=0, sx=1.1, sy=.9, ease="out")
    c.key("bow", 15, r=25, sx=1.1, sy=1.1, ease="back")
    c.key("bow", 22, r=-6, sx=1, sy=1, ease="inout")
    c.key("bow", 27)
    c.dangle("bow_l", freq=2.6, zeta=.22, gain=1.0, limit=18)
    c.dangle("bow_r", freq=2.4, zeta=.22, gain=1.0, limit=18)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 18, size=130, peak=.85, pulse=10)
    c.glow(FX.GLOW_GOLD, OPEN, 12, 22, size=90, peak=.9, z="light3")
    lights(c, [(3, 0, "inout"), (5, .2, "inout"), (7, .1, "inout"), (9, .3, "inout"), (11, .1, "out"), (15, .8, "inout"),
               (19, .3, "in"), (20, 0, "inout")])
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=130, dur=12, z="back")
    c.burst(FX.STAR_GOLD, R.at("core"), 9, f=11, dist=50, size=13, dur=14, spin=260)
    c.flash(0, 0); c.flash(10, .92, ease="out"); c.flash(23, 0)

    # ---- pop: it strains, then blows apart in gold stars and streamers -----------------------------------------------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.05, sy=.95, x=-1, ease="inout")
    c.key("root", 4, sx=.96, sy=1.05, x=1.2, ease="inout")
    c.key("root", 6, sx=1.1, sy=.92, x=-1, ease="inout")
    c.key("root", 8, sx=1, sy=1, x=0, ease="lin")
    c.key("lid", 0, y=0, r=0, ease="inout"); c.key("lid", 3, y=1.5, r=-3, ease="inout"); c.key("lid", 6, y=.6, r=2, ease="inout")
    c.vanish("lid", 8, dur=9, swell=1.06, y=20, r=35, end_s=.1)
    c.vanish("bow", 8, dur=11, swell=1.15, x=-4, y=14, r=-300, end_s=.1)
    c.vanish("box", 8, dur=6, swell=1.16, y=-2)
    lights(c, [(2, 0, "inout"), (3, .15, "inout"), (5, .05, "inout"), (7, .1, "out"), (10, 1, "inout")])
    c.dangle("bow_l", freq=2.6, zeta=.2, gain=1.0, limit=25)
    c.dangle("bow_r", freq=2.4, zeta=.2, gain=1.0, limit=25)
    c.glow(FX.GLOW_GOLD, R.at("core"), 6, 16, size=150, peak=.95, pulse=9)
    c.burst(FX.STAR_GOLD, R.at("core"), 12, f=8, dist=48, size=15, dur=14, spin=280, jitter=.8)
    c.burst(FX.STREAK, R.at("core"), 7, f=8, dist=40, size=26, dur=12, spin=120, jitter=.6, grow=(0.5, 1.0, 0.0))
    c.burst(FX.STAR_WHITE, R.offset("lid.mid", 0, -4), 6, f=10, dist=30, size=11, dur=10, spin=200)
    c.ring(FX.RING_GOLD, R.at("core"), 8, size=130, dur=10, z="back")

    # ---- burst: it strains and rattles, the lid blows off, light pours out, it stands open (held) -------------------
    c = R.clip("burst", 36, end_rest=False)
    c.key("root", 0, x=0, r=0, sx=1, sy=1, y=0, ease="inout")
    for i, f in enumerate(range(2, 13, 2)):                 # the rattle grows
        k = .4 + i * .14
        c.key("root", f, x=(1.6 if i % 2 else -1.6) * k, r=(1.6 if i % 2 else -1.6) * k,
              sx=1 + .025 * k, sy=1 + (.03 if i % 2 else -.02) * k, ease="inout")
    c.key("root", 13, x=0, r=0, sx=1.1, sy=.88, ease="out")       # the last squeeze
    c.key("root", 16, sx=.94, sy=1.1, y=1.5, ease="out")           # the blow kicks it up
    c.key("root", 20, sx=1.05, sy=.95, y=0, ease="inout")
    c.key("root", 25, sx=.99, sy=1.01, ease="inout")
    c.key("root", 29, x=0, r=0, sx=1, sy=1, y=0)                   # and it stands (held from here)
    c.key("lid", 0, y=0, r=0, ease="inout")
    for i, f in enumerate(range(3, 13, 2)):
        c.key("lid", f, y=.6 + .35 * i, r=(2.5 if i % 2 else -2.5) * (1 + i * .15), ease="inout")
    c.key("lid", 13, y=0, r=0, sx=1.03, sy=.96, ease="out")
    c.key("lid", 15, y=8, r=6, sx=.98, sy=1.03, ease="out")         # it blows off ...
    c.key("lid", 21, y=28, r=22, sx=.75, sy=.75, ease="in")         # ... flies up, tumbling, getting smaller ...
    c.key("lid", 25, y=36, r=34, sx=0, sy=0, ease="const")          # ... and is gone
    c.key("lid", 0, a=1); c.key("lid", 25, a=1, ease="const"); c.key("lid", 26, a=0)
    c.key("bow", 0, r=0, x=0, y=0, sx=1, sy=1, ease="inout")
    c.key("bow", 13, r=0, x=0, y=0, sx=1.08, sy=.9, ease="out")
    c.key("bow", 17, r=-200, x=-2, y=6, sx=1.05, sy=1.05, ease="out")   # the bow spins away off the lid, higher
    c.key("bow", 23, r=-520, x=-5, y=12, sx=.6, sy=.6, ease="in")
    c.key("bow", 27, r=-700, x=-7, y=16, sx=0, sy=0, ease="const")
    c.key("bow", 0, a=1); c.key("bow", 27, a=1, ease="const"); c.key("bow", 28, a=0)
    c.dangle("bow_l", freq=2.4, zeta=.2, gain=1.0, spin_gain=.15, limit=24)
    c.dangle("bow_r", freq=2.2, zeta=.2, gain=1.0, spin_gain=.15, limit=24)
    c.glow(FX.GLOW_GOLD, OPEN, 3, 14, size=90, peak=.7, z="light3", pulse=12)       # light leaking from the seams
    # the light in the box: it leaks through the rattling seams, blazes as the lid goes, and stays (held)
    lights(c, [(2, 0, "inout"), (5, .15, "inout"), (7, .05, "inout"), (9, .25, "inout"), (11, .1, "inout"),
               (13, .3, "out"), (16, 1, "inout"), (20, 1, "inout"), (35, 1, "lin")])
    c.twinkle(FX.STAR_GOLD, R.offset("lid.mid", -26, 8), 6, size=8, dur=8)
    c.twinkle(FX.STAR_GOLD, R.offset("lid.mid", 25, 3), 9, size=8, dur=8)
    c.flash(0, 0); c.flash(12, .55, ease="in"); c.flash(15, .85, ease="out"); c.flash(26, .05, ease="inout"); c.flash(35, 0)
    # the light above it settles and fades by the last frame (the game drops every effect on a clip's last frame: what
    # is held there is the box and the light pools in it)
    shafts(c, FX.STREAK, 14, n=5, length=54, spread=74, dur=19, peak=.9)
    held = c.fx_bone(FX.GLOW_GOLD, OPEN, 110, "light3")             # the light pouring up out of it ...
    c.key(held, 14, a=1, s=.3, ease="expo_out")
    c.key(held, 19, s=1.25, ease="inout")
    c.key(held, 27, s=1.0, a=.7, ease="inout")
    c.key(held, 34, s=.85, a=0)
    rays = c.fx_bone(FX.RAYS_GOLD, OPEN, 96, "light3")              # ... and slow gold rays over the opening
    c.key(rays, 14, a=.9, s=.2, r=0, ease="expo_out")
    c.key(rays, 20, s=1.1, r=-8, ease="inout")
    c.key(rays, 28, s=.9, a=.45, r=-18, ease="inout")
    c.key(rays, 34, s=.8, a=0, r=-25)
    c.burst(FX.STAR_GOLD, OPEN, 10, f=14, dist=48, size=14, dur=16, spin=280, angle=-90, spread=170, z="light3")
    c.burst(FX.STAR_WHITE, OPEN, 6, f=18, dist=40, size=11, dur=13, spin=220, angle=-90, spread=140)
    c.ring(FX.RING_GOLD, OPEN, 14, size=140, dur=11, z="back")
    c.twinkle(FX.STAR_WHITE, (OPEN[0] - 18, OPEN[1] - 10), 25, size=12, dur=10)
    c.twinkle(FX.STAR_GOLD, (OPEN[0] + 20, OPEN[1] - 14), 24, size=11, dur=9)
