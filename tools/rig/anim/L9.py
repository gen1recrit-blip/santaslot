"""L9, the gold glitter J with a snow cap and a red satin bow. A heavy, shiny letter that hangs from its top bar: it
lands with a thump that flings its ribbon tails up, sways gently with the tails fluttering at rest, swings like a
pendulum from its top for a win with the bow popping bigger, sucks in gold sparks and lets them go for a multiplier,
and for its exit the ribbon flies off (bow up, tails apart) while the J bursts into gold stars."""
import math


def wave(c, bone, n, parts, step=3, ch="r"):
    """a smooth looping sum of sines on one channel (keys every `step` frames); parts = [(amp, period), ...], each
    period dividing n, so it starts and ends at rest"""
    for f in range(0, n + 1, step):
        c.key(bone, f, ease="lin", **{ch: sum(a * math.sin(2 * math.pi * f / p) for a, p in parts)})


def hidden_until(c, names, f):
    """the kit's burst / twinkle / ring key their sprite on at f with nothing before it, so Blender blends it in from
    frame 0 (a growing ghost): hold them hidden (a = 0, constant) up to the frame before"""
    for b in (names if isinstance(names, list) else [names]):
        if f >= 1:
            c.key(b, f - 1, a=0, ease="const")
    return names


def burst(c, *a, **k):
    return hidden_until(c, c.burst(*a, **k), k["f"])


def twinkle(c, sprite, at, f, **k):
    b = c.twinkle(sprite, at, f, **k)
    c.key(b, f + k.get("dur", 10) + 1, a=0)
    return hidden_until(c, b, f)


def ring(c, sprite, at, f, **k):
    return hidden_until(c, c.ring(sprite, at, f, **k), f)


def animate(R):
    FX = R.FX
    GLITTER = [(53, 44), (47, 62), (26, 77), (37, 87), (40, 22), (60, 79), (68, 23), (21, 70)]

    # ---- land: the J thumps down on its foot (frame 0 is the hit); the tails fling up and slap back -----------------
    c = R.clip("land", 24)
    c.key("root", 0, y=0, sx=1.17, sy=.81, r=0, ease="out")
    c.key("root", 4, y=3.5, sx=.93, sy=1.09, r=1.5, ease="inout")
    c.key("root", 8, y=0, sx=1.05, sy=.95, r=-1.2, ease="inout")
    c.key("root", 12, sx=.985, sy=1.015, r=.5, ease="inout")
    c.key("root", 16)
    c.key("snow", 0, y=-2, sx=1.1, sy=.84, ease="out")           # the cap is still coming down when the J stops
    c.key("snow", 5, y=3, sx=.95, sy=1.08, ease="inout")
    c.key("snow", 9, y=0, sx=1.06, sy=.92, ease="back", back=2.0)
    c.key("snow", 14)
    c.key("bow", 0, sx=1.15, sy=.87, r=0, ease="out")
    c.key("bow", 4, sx=.93, sy=1.1, r=-7, ease="inout")
    c.key("bow", 9, sx=1.04, sy=.97, r=4, ease="inout")
    c.key("bow", 14, sx=1, sy=1, r=-1.5, ease="inout")
    c.key("bow", 18)
    c.key("tail_l", 0, r=-22, ease="out")                          # streaming up from the fall...
    c.key("tail_l", 5, r=9, ease="inout")                           # ...slapped down past rest
    c.key("tail_l", 11, r=-4, ease="inout")
    c.key("tail_l", 17)
    c.key("tail_r", 0, r=24, ease="out")
    c.key("tail_r", 6, r=-10, ease="inout")
    c.key("tail_r", 12, r=4, ease="inout")
    c.key("tail_r", 18)
    c.dangle("tail_l", freq=2.0, zeta=.2, gain=1.2, limit=18)
    c.dangle("tail_r", freq=2.7, zeta=.26, gain=1.2, limit=18)
    burst(c, FX.PUFF, R.offset("foot", 0, -3), 7, f=0, dist=28, size=16, dur=12, z="back", angle=90, spread=200, rise=-3)
    burst(c, FX.FLAKE, R.offset("snow.top", 0, 4), 4, f=1, dist=22, size=9, dur=13, spin=200, angle=-90, spread=160)
    twinkle(c, FX.STAR_GOLD, GLITTER[1], 3, size=12, dur=10, parent="letter")
    twinkle(c, FX.STAR_GOLD, GLITTER[2], 6, size=10, dur=10, parent="letter")

    # ---- idle: it sways a little on its top, the tails flutter in a breeze, the glitter twinkles ---------------------
    c = R.clip("idle", 90)
    wave(c, "hang", 90, [(1.3, 90)])
    wave(c, "bow", 90, [(-2.0, 45), (.6, 18)])
    wave(c, "tail_l", 90, [(4.0, 30), (1.5, 18)])
    wave(c, "tail_r", 90, [(-4.5, 22.5), (1.2, 45)])
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("snow", f, sy=1 + .03 * k, sx=1 - .015 * k, ease="inout")
    c.dangle("tail_l", freq=1.5, zeta=.22, gain=1.0, spin_gain=1.4, limit=10)
    c.dangle("tail_r", freq=1.9, zeta=.26, gain=1.0, spin_gain=1.4, limit=10)
    twinkle(c, FX.STAR_GOLD, GLITTER[0], 8, size=10, dur=12, parent="letter")
    twinkle(c, FX.STAR_GOLD, GLITTER[3], 34, size=9, dur=11, parent="letter")
    twinkle(c, FX.STAR_WHITE, GLITTER[4], 52, size=9, dur=10, parent="letter")
    twinkle(c, FX.STAR_GOLD, GLITTER[5], 70, size=10, dur=12, parent="letter")

    # ---- win: it crouches, hops up and swings like a pendulum from its top; the bow pops bigger; gold stars ---------
    c = R.clip("win", 48)
    c.key("root", 0, y=0, sx=1, sy=1, ease="inout")
    c.key("root", 5, sx=1.1, sy=.86, ease="out")
    c.key("root", 11, y=9, sx=.95, sy=1.08, ease="inout")
    c.key("root", 30, y=6, sx=1, sy=1, ease="in")
    c.key("root", 36, y=0, sx=1.1, sy=.88, ease="out")
    c.key("root", 40, sx=.98, sy=1.03, ease="inout")
    c.key("root", 44)
    for f, r in ((0, 0), (5, 5), (12, -11), (19, 8.5), (25, -6), (31, 3.5), (37, -1.5), (42, .5), (46, 0)):
        c.key("hang", f, r=r, ease="inout")
    c.key("snow", 0, y=0, sx=1, sy=1, ease="out")
    c.key("snow", 5, y=-1.5, sx=1.08, sy=.88, ease="out")
    c.key("snow", 11, y=2.5, sx=.95, sy=1.08, ease="inout")
    c.key("snow", 17, y=0, sx=1.04, sy=.95, ease="inout")
    c.key("snow", 36, y=0, sx=1, sy=1, ease="out")
    c.key("snow", 38, y=-1, sx=1.1, sy=.86, ease="back")
    c.key("snow", 43)
    c.key("bow", 0, s=1, r=0, ease="inout")
    c.key("bow", 5, s=.88, r=3, ease="out")
    c.key("bow", 12, s=1.45, r=-6, ease="back", back=2.4)
    c.key("bow", 18, s=1.2, r=5, ease="inout")
    c.key("bow", 25, s=1.28, r=-3, ease="inout")
    c.key("bow", 33, s=1.05, r=2, ease="inout")
    c.key("bow", 40)
    for b in ("tail_l", "tail_r"):
        c.key(b, 0, s=1, ease="inout"); c.key(b, 12, s=1.15, ease="back"); c.key(b, 33, s=1.03, ease="inout"); c.key(b, 40)
    c.dangle("tail_l", freq=1.8, zeta=.18, gain=1.3, spin_gain=1.3, limit=30)
    c.dangle("tail_r", freq=2.4, zeta=.22, gain=1.3, spin_gain=1.3, limit=30)
    burst(c, FX.STAR_GOLD, R.at("bow"), 10, f=12, dist=46, size=15, dur=16, spin=260)
    ring(c, FX.RING_GOLD, R.at("bow"), 12, size=95, dur=12, z="back")
    c.glow(FX.GLOW_GOLD, R.at("bow"), 8, 26, size=75, peak=.75, pulse=13)
    for i, (f, at) in enumerate(((15, GLITTER[7]), (19, GLITTER[0]), (23, GLITTER[2]), (27, GLITTER[1]),
                                 (31, GLITTER[3]), (35, GLITTER[5]))):
        twinkle(c, FX.STAR_GOLD if i % 2 == 0 else FX.STAR_WHITE, at, f, size=14, dur=10, parent="letter")
    burst(c, FX.STAR_GOLD, R.at("letter.bottom"), 6, f=19, dist=26, size=10, dur=12, spin=200, angle=90, spread=150,
          parent="letter")
    burst(c, FX.PUFF, R.offset("foot", 0, -3), 5, f=36, dist=22, size=14, dur=10, z="back", angle=90, spread=200)
    c.flash(0, 0); c.flash(12, .45, ease="inout"); c.flash(28, 0)

    # ---- multi: gold sparks are sucked into it while it trembles, then it swells and lets them go ---------------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.3 if i % 2 else -1.3) * (1 + i * .25), sx=1 - .015 * i, sy=1 - .02 * i, ease="inout")
    c.key("root", 10, x=0, sx=.93, sy=.9, ease="out3")
    c.key("root", 14, sx=1.14, sy=1.17, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    for f, r in ((0, 0), (3, 1.5), (5, -1.8), (7, 2.1), (9, -2.2), (11, 0), (15, -3), (21, 1.5), (26, 0)):
        c.key("hang", f, r=r, ease="inout")
    c.key("bow", 0, s=1, ease="inout"); c.key("bow", 10, s=.86, ease="out"); c.key("bow", 13, s=1.3, ease="back", back=2.2)
    c.key("bow", 20, s=1.05, ease="inout"); c.key("bow", 25)
    c.key("snow", 0, y=0, ease="out"); c.key("snow", 11, y=0, sy=.9, ease="out"); c.key("snow", 15, y=5, sy=1.06, ease="in")
    c.key("snow", 20, y=0, sy=.86, sx=1.1, ease="back"); c.key("snow", 25)
    c.dangle("tail_l", freq=2.2, zeta=.2, gain=1.3, spin_gain=1.5, limit=26)
    c.dangle("tail_r", freq=2.8, zeta=.24, gain=1.3, spin_gain=1.5, limit=26)
    core = R.at("core")
    for i in range(10):                                            # sparks drawn in from round the J
        th = math.radians(15 + i * 36)
        f0 = i % 5
        d = 42 + 7 * (i % 3)
        b = c.fx_bone(FX.STAR_GOLD, core, 16 if i % 2 else 12)
        hidden_until(c, b, f0)
        c.key(b, f0, a=1, x=math.cos(th) * d, y=math.sin(th) * d, s=0, r=0, ease="in")
        c.key(b, f0 + 3, s=1.0, ease="in")
        c.key(b, 10, x=0, y=0, s=.3, r=220 * (1 if i % 2 else -1), ease="const")
        c.key(b, 10, a=1, ease="const"); c.key(b, 11, a=0)
    c.glow(FX.GLOW_GOLD, core, 0, 17, size=105, peak=.85, pulse=10)
    ring(c, FX.RING_GOLD, core, 11, size=120, dur=12, z="back")
    burst(c, FX.STAR_GOLD, core, 10, f=11, dist=48, size=14, dur=14, spin=260)
    c.flash(0, 0); c.flash(10, .9, ease="out"); c.flash(22, 0)

    # ---- pop: it strains, the ribbon flies off (bow up, tails apart) and the J bursts into gold stars ----------------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.05, sy=.94, x=-1, ease="inout")
    c.key("root", 4, sx=.95, sy=1.06, x=1.2, ease="inout")
    c.key("root", 6, sx=1.09, sy=.91, x=-1.2, ease="inout")
    c.key("root", 8, sx=1.0, sy=1.0, x=0, ease="lin")
    c.key("bow", 0, s=1, r=0, x=0, y=0, a=1, ease="inout")
    c.key("bow", 4, s=.9, r=-4, ease="inout")
    c.key("bow", 7, s=.84, r=3, ease="in")
    c.key("bow", 8, s=1.0, r=0, y=0, x=0, ease="out")
    c.key("bow", 10, s=1.3, y=9, x=2, r=-14, ease="out")
    c.key("bow", 14, s=.85, y=22, x=6, r=-45, ease="in")
    c.key("bow", 17, s=0, y=30, x=9, r=-80, ease="const")
    c.key("bow", 17, a=1, ease="const"); c.key("bow", 18, a=0)
    for b, sg, end in (("tail_l", -1, 16), ("tail_r", 1, 15)):
        c.key(b, 0, r=0, x=0, y=0, s=1, a=1, ease="inout")
        c.key(b, 4, r=6 * sg, ease="inout")
        c.key(b, 8, r=-3 * sg, x=0, y=0, s=1, ease="out")
        c.key(b, 11, x=11 * sg, y=2, r=28 * sg, s=1.05, ease="inout")
        c.key(b, end, x=25 * sg, y=-7, r=75 * sg, s=0, ease="const")
        c.key(b, end, a=1, ease="const"); c.key(b, end + 1, a=0)
    c.key("snow", 0, y=0, ease="inout"); c.key("snow", 4, y=1, ease="inout"); c.key("snow", 7, y=0, ease="in")
    c.vanish("letter", 9, dur=6, swell=1.14)
    c.vanish("snow", 8, dur=5, swell=1.2, y=6)
    burst(c, FX.STAR_GOLD, R.at("letter.mid"), 14, f=9, dist=48, size=15, dur=12, z="front", jitter=.7, spin=300)
    burst(c, FX.STAR_GOLD, R.at("bow"), 6, f=8, dist=28, size=11, dur=10, spin=240, z="back")
    burst(c, FX.PUFF, R.at("snow.mid"), 6, f=8, dist=26, size=20, dur=11, jitter=.8, z="snow")
    burst(c, FX.FLAKE, R.at("snow.mid"), 5, f=8, dist=34, size=9, dur=12, spin=260, z="snow")
    ring(c, FX.RING_GOLD, R.at("core"), 9, size=120, dur=9, z="back")
    c.glow(FX.GLOW_GOLD, R.at("core"), 5, 15, size=100, peak=.8, pulse=9)
    c.flash(0, 0); c.flash(7, .6, ease="out"); c.flash(10, 0)
