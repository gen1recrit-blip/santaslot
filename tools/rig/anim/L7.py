"""L7, the green block K wrapped in Christmas lights. A heavy block with a live string of bulbs: it lands with a thud
that whips its loose string of lights and knocks a puff off its snow cap, runs a slow chase of lights at rest, hops and
rocks with every bulb blazing for a win, lights bulb by bulb as a multiplier charges it and flares them all at once,
and when it goes its bulbs burst one after another in sparks while the block tips over and shrinks away."""

# the bulbs (box coords), their glow, and the part they ride (the wrapped ones are painted on the letter)
BULBS = [("red", (20.5, 34.4), "GLOW_RED", "letter"), ("yellow", (27.9, 53.0), "GLOW_YELLOW", "letter"),
         ("blue", (45.9, 46.4), "GLOW_CYAN", "letter"), ("green", (65.1, 30.4), "GLOW_GREEN", "letter"),
         ("violet", (66.8, 56.8), "GLOW_VIOLET", "letter"), ("d_red", (85.9, 69.3), "GLOW_RED", "string_a"),
         ("d_yellow", (82.3, 79.1), "GLOW_YELLOW", "string_b"), ("d_blue", (79.5, 89.3), "GLOW_CYAN", "string_b")]
SPARK = {"red": "STAR_WHITE", "yellow": "STAR_GOLD", "blue": "STAR_PALE", "green": "STAR_WHITE",
         "violet": "STAR_PALE", "d_red": "STAR_WHITE", "d_yellow": "STAR_GOLD", "d_blue": "STAR_PALE"}


def seal(c):
    """an effect keyed to start after frame 0 must be off until then (the kit's own rest key at 0 would ease its
    opacity up from 0 over the frames before: a ghost)"""
    for b in c.fx_bones:
        ks = c.keys.get((b, "a"), {})
        if ks and min(ks) > 0:
            c.key(b, 0, a=0, ease="const")


def bulb(c, R, i, size=24):
    """a glow bone on bulb i, riding its part, drawn just above it"""
    name, at, spr, part = BULBS[i]
    return c.fx_bone(getattr(R.FX, spr), at, size, z=part, parent=part)


def blink(c, b, f, peak=.85, up=3, dur=9, s0=.6, s1=1.1):
    """one pulse of a bulb's glow: lights fast, fades slower (keyed on its own glow bone)"""
    c.key(b, f, a=0, s=s0, ease="out")
    c.key(b, f + up, a=peak, s=s1, ease="inout")
    c.key(b, f + dur, a=0, s=.8 * s1, ease="inout")


def flat_ring(c, sprite, at, f, w=80, dur=10, flat=.3, peak=.8, z="back"):
    """a shock ring lying flat on the ground (an ellipse spreading out from a stamp)"""
    b = c.fx_bone(sprite, at, w, z)
    c.key(b, f, a=peak, sx=.25, sy=.25 * flat, ease="expo_out")
    c.key(b, f + dur, sx=1, sy=flat)
    c.key(b, f + int(dur * .4), a=peak, ease="in")
    c.key(b, f + dur, a=0)
    return b


def flare(c, sprite, at, f, w=90, dur=8, spin=40, peak=.9, z="back", parent=None):
    """a burst of rays: flicks open, turns a little and shrinks away"""
    b = c.fx_bone(sprite, at, w, z, parent)
    c.key(b, f, a=peak, s=.3, r=0, ease="expo_out")
    c.key(b, f + max(2, dur // 3), s=1.1, ease="inout")
    c.key(b, f + dur, s=0, r=spin, ease="lin")
    c.key(b, f + dur, a=peak)
    return b


def animate(R):
    FX = R.FX
    BASE = R.offset("foot", 0, -1)
    N = len(BULBS)

    # ---- land: a heavy thud; the loose string whips, a puff of snow jumps off the cap, the bulbs jolt -------------
    c = R.clip("land", 24)
    c.key("root", 0, y=0, sx=1.17, sy=.8, r=2.2, ease="out")
    c.key("root", 3, y=2.2, sx=.95, sy=1.06, r=-1.8, ease="inout")
    c.key("root", 7, y=0, sx=1.035, sy=.975, r=.8, ease="inout")
    c.key("root", 11, sx=.995, sy=1.008, r=-.3, ease="inout")
    c.key("root", 15)
    c.key("cap", 0, y=-1.2, sy=.78, sx=1.12, ease="out")
    c.key("cap", 4, y=2, sy=1.14, sx=.93, r=-3, ease="inout")
    c.key("cap", 8, y=0, sy=.95, sx=1.04, r=1.5, ease="inout")
    c.key("cap", 12, sy=1.01, sx=1, r=0, ease="inout")
    c.key("cap", 15)
    c.dangle("string_a", freq=1.5, zeta=.16, gain=2.2, limit=30)
    c.dangle("string_b", freq=1.9, zeta=.16, gain=2.0, limit=35)
    c.burst(FX.PUFF, R.offset("cap.top", -6, 4), 4, f=0, dist=14, size=11, dur=10, angle=90, spread=150, z="back")
    c.burst(FX.FLAKE, R.offset("cap.top", 0, 2), 3, f=1, dist=18, size=7, dur=12, angle=90, spread=140, spin=200)
    c.burst(FX.PUFF, BASE, 6, f=0, dist=26, size=15, dur=12, z="back", angle=90, spread=200)
    flat_ring(c, FX.RING_WHITE, BASE, 0, w=100, dur=10, peak=.7)
    for i in range(N):
        b = bulb(c, R, i, size=22)
        c.key(b, 0, a=.9, s=1.1, ease="out"); c.key(b, 2 + i % 3, a=.35, s=.9, ease="inout")
        c.key(b, 4 + i % 3, a=.75, s=1, ease="inout"); c.key(b, 10 + i % 4, a=0, s=.7)
    seal(c)

    # ---- idle: a slow chase of lights along the string, the loose end sways, the cap breathes, a glint -------------
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("cap", f, sy=1 + .03 * k, sx=1 - .012 * k, ease="inout")
    for f, r in ((0, 0), (22, 4), (45, 0), (67, -4)):
        c.key("string_a", f, r=r, ease="inout")
    c.dangle("string_b", freq=1.4, zeta=.3, gain=1.0, spin_gain=1.0, limit=12)
    for i in range(N):
        b = bulb(c, R, i, size=30)
        blink(c, b, 6 + i * 7, peak=.9, up=4, dur=14)
    c.twinkle(FX.STAR_WHITE, R.at((68.6, 16.8)), 64, size=13, dur=12)
    seal(c)

    # ---- win: a crouch, a hop leaning back, the cap tossed up, a rocking landing with every bulb blazing ------------
    c = R.clip("win", 48)
    c.key("root", 0, y=0, sx=1, sy=1, r=0, ease="inout")
    c.key("root", 6, sy=.82, sx=1.13, r=-3, ease="out")
    c.key("root", 13, y=12, sy=1.1, sx=.93, r=9, ease="out")
    c.key("root", 18, y=12.5, sy=1, sx=1, r=-4, ease="in")
    c.key("root", 22, y=0, sy=1.04, sx=.97, r=-7, ease="lin")
    c.key("root", 23, sy=.8, sx=1.17, r=-6, ease="out")
    c.key("root", 27, y=1.5, sy=1.05, sx=.97, r=6, ease="inout")
    c.key("root", 31, y=0, sy=.98, sx=1.02, r=-4, ease="inout")
    c.key("root", 35, sy=1, sx=1, r=2.5, ease="inout")
    c.key("root", 39, r=-1, ease="inout")
    c.key("root", 43)
    c.key("cap", 0, y=0, r=0, sx=1, sy=1, ease="inout")
    c.key("cap", 6, y=-1, sy=.86, sx=1.08, ease="out")
    c.key("cap", 10, y=2, sy=1.06, sx=.96, ease="out")
    c.key("cap", 17, y=13, r=24, sy=1.04, sx=.97, ease="inout")
    c.key("cap", 23, y=0, r=-4, sy=1, sx=1, ease="in")
    c.key("cap", 24, sy=.76, sx=1.16, r=-2, ease="out")
    c.key("cap", 28, y=1, sy=1.08, sx=.95, r=2, ease="inout")
    c.key("cap", 32, y=0, sy=.98, sx=1.02, r=0, ease="inout")
    c.key("cap", 36)
    c.dangle("string_a", freq=1.5, zeta=.28, gain=1.0, spin_gain=.7, limit=26, window=8)
    c.dangle("string_b", freq=1.9, zeta=.26, gain=1.0, spin_gain=.7, limit=28, window=8)
    for i in range(N):
        b = bulb(c, R, i, size=30)
        c.key(b, 6 + i, a=0, s=.5, ease="out")
        c.key(b, 10 + i, a=1, s=1.2, ease="inout")
        for k, f in enumerate(range(15 + i, 38, 5)):
            c.key(b, f, a=.55 if k % 2 == 0 else 1, s=.95 if k % 2 == 0 else 1.2, ease="inout")
        c.key(b, 42 + i % 3, a=0, s=.8)
    flare(c, FX.RAYS_GOLD, R.at("core"), 12, w=130, dur=12, spin=60, peak=.8)
    c.burst(FX.STAR_GOLD, R.at("core"), 7, f=13, dist=44, size=13, dur=16, spin=260)
    c.burst(FX.STAR_WHITE, R.offset("cap.top", 0, 4), 4, f=17, dist=20, size=10, dur=10, spin=200)
    c.burst(FX.PUFF, BASE, 6, f=23, dist=28, size=16, dur=12, z="back", angle=90, spread=200)
    flat_ring(c, FX.RING_WHITE, BASE, 23, w=110, dur=11, peak=.8)
    c.flash(0, 0); c.flash(14, .35, ease="inout"); c.flash(30, 0)
    seal(c)

    # ---- multi: the bulbs light one by one as it shakes and charges, then all flare at once as it swells ------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.3 if i % 2 else -1.3) * (1 + i * .25), sx=1 - .015 * i, sy=1 - .02 * i, ease="inout")
    c.key("root", 10, x=0, sx=.92, sy=.9, ease="out3")
    c.key("root", 14, sx=1.16, sy=1.18, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    c.key("cap", 0, y=0, sy=1, sx=1, ease="inout"); c.key("cap", 10, y=-.8, sy=.86, sx=1.07, ease="out")
    c.key("cap", 14, y=4, sy=1.12, sx=.94, r=5, ease="inout"); c.key("cap", 19, y=0, sy=.97, sx=1.02, r=-2, ease="inout")
    c.key("cap", 24)
    c.dangle("string_a", freq=1.6, zeta=.2, gain=1.8, limit=35)
    c.dangle("string_b", freq=2.0, zeta=.2, gain=1.8, limit=40)
    for i in range(N):
        b = bulb(c, R, i, size=28)
        c.key(b, i + 1, a=0, s=.5, ease="out")
        c.key(b, i + 2, a=.7, s=.9, ease="inout")
        c.key(b, 10, a=.8, s=.95, ease="out")
        c.key(b, 12, a=1, s=1.45, ease="inout")
        c.key(b, 20 + i % 3, a=0, s=1)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 16, size=120, peak=.85, pulse=10)
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=124, dur=12, z="back")
    c.burst(FX.STAR_GOLD, R.at("core"), 8, f=11, dist=48, size=13, dur=14, spin=260)
    c.flash(0, 0); c.flash(10, .95, ease="out"); c.flash(22, 0)
    seal(c)

    # ---- pop: the bulbs flicker as it strains, then burst one after another in sparks; the block tips and shrinks ---
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, r=0, ease="inout")
    c.key("root", 2, sx=1.04, sy=.95, x=-.9, ease="inout")
    c.key("root", 4, sx=.97, sy=1.04, x=1, ease="inout")
    c.key("root", 6, sx=1.06, sy=.93, x=-1, r=1.5, ease="inout")
    c.key("root", 8, sx=1, sy=1, x=0, r=0, ease="in")
    c.key("root", 18, r=-38, x=4, ease="const")
    c.key("cap", 0, y=0, r=0); c.key("cap", 3, y=1, r=-3, ease="inout"); c.key("cap", 6, y=0, r=2, ease="inout")
    c.vanish("letter", 11, dur=7, swell=1.08, end_s=0)
    c.vanish("cap", 9, dur=8, swell=1.1, y=12, x=-8, r=40, end_s=.1)
    c.vanish("string_b", 8, dur=5, swell=1.08, y=-6, r=-30, end_s=.1)
    c.vanish("string_a", 10, dur=5, swell=1.06, y=-4, r=-20, end_s=.1)
    order = [6, 7, 5, 4, 3, 2, 1, 0]          # the loose end first, then back along the string
    for k, i in enumerate(order):
        name, at, spr, part = BULBS[i]
        b = bulb(c, R, i, size=26)
        for j, f in enumerate(range(0, 8, 2)):
            c.key(b, f + (i % 2), a=(.75 if (j + i) % 2 else .15), s=1, ease="inout")
        fb = 8 + k
        c.key(b, fb, a=1, s=1.5, ease="out")
        c.key(b, fb + 3, a=0, s=.4)
        c.burst(getattr(FX, SPARK[name]), at, 4, f=fb, dist=12, size=8, dur=7, spin=240, parent="root")
    c.burst(FX.STAR_GOLD, R.at("core"), 6, f=12, dist=40, size=12, dur=10, spin=260)
    c.burst(FX.FLAKE, R.at("cap.mid"), 4, f=10, dist=22, size=8, dur=10, spin=200)
    c.ring(FX.RING_WHITE, R.at("core"), 12, size=110, dur=8, z="back")
    seal(c)
