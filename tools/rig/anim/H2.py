"""The snowman. A heavy, happy fellow: he lands like a dropped sack of snow (his hat pops off his head and lands back
on it), breathes and waves at rest, hops for a win with his hat spun up into the air, shudders and swells when a
multiplier charges him, and blows apart into powder when he goes (the hat sailing off last)."""


def animate(R):
    FX = R.FX

    # ---- land: he hits the reel (frame 0 is the hit) ----------------------------------------------------------------
    c = R.clip("land", 24)
    c.key("root", 0, y=0, sx=1.22, sy=.76, ease="out")
    c.key("root", 4, y=3, sx=.93, sy=1.1, ease="inout")
    c.key("root", 8, y=0, sx=1.04, sy=.96, ease="inout")
    c.key("root", 12, sx=.99, sy=1.01, ease="inout")
    c.key("root", 15)
    c.key("head", 0, y=-3.5, r=-3, ease="inout")
    c.key("head", 5, y=2.5, r=4, ease="inout")
    c.key("head", 10, y=0, r=-2, ease="inout")
    c.key("head", 15)
    c.key("hat", 0, y=-2, sy=.86, sx=1.08, r=0, ease="out3")
    c.key("hat", 5, y=11, r=-13, sy=1.05, sx=.97, ease="in")
    c.key("hat", 10, y=0, r=3, sy=1, sx=1, ease="out")
    c.key("hat", 12, sy=.84, sx=1.1, r=0, ease="back", back=2.0)
    c.key("hat", 17)
    c.key("arm_l", 0, r=17, ease="inout"); c.key("arm_l", 6, r=-13, ease="inout")
    c.key("arm_l", 11, r=4, ease="inout"); c.key("arm_l", 16)
    c.key("arm_r", 0, r=-17, ease="inout"); c.key("arm_r", 6, r=14, ease="inout")
    c.key("arm_r", 11, r=-4, ease="inout"); c.key("arm_r", 16)
    c.dangle("scarf_end", freq=2.4, zeta=.22, gain=1.2)
    c.burst(FX.PUFF, R.offset("foot", 0, -4), 7, f=0, dist=30, size=17, dur=13, z="back", angle=90, spread=210, rise=-3)
    c.burst(FX.FLAKE, R.at("head.mid"), 4, f=1, dist=28, size=9, dur=14, spin=200)

    # ---- idle: he breathes, sways, and waves now and then -----------------------------------------------------------
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("root", f, sy=1 + .022 * k, sx=1 - .012 * k, ease="inout")
    for f, r in ((0, 0), (25, 2.5), (55, -2.5), (80, 0)):
        c.key("head", f, r=r, ease="inout")
    for f, r in ((0, 0), (10, 13), (18, -4), (26, 12), (34, -3), (44, 0)):
        c.key("arm_r", f, r=r, ease="inout")
    for f, r in ((0, 0), (30, -5), (60, 4)):
        c.key("arm_l", f, r=r, ease="inout")
    c.dangle("hat", freq=1.6, zeta=.3, gain=.6, spin_gain=.8, limit=8)
    c.dangle("scarf_end", freq=1.8, zeta=.25, gain=1.0, limit=14)
    c.twinkle(FX.STAR_WHITE, R.offset("hat.top", 6, 18), 58, size=11, dur=12)

    # ---- win: a happy hop, his hat spun up into the air and caught --------------------------------------------------
    c = R.clip("win", 48)
    c.key("root", 0, ease="inout", y=0, sx=1, sy=1)
    c.key("root", 6, sy=.84, sx=1.12, ease="out")
    c.key("root", 13, y=17, sy=1.12, sx=.92, ease="out")
    c.key("root", 19, y=0, sy=1.02, sx=.99, ease="in")
    c.key("root", 21, sy=.8, sx=1.18, ease="out")
    c.key("root", 27, sy=1.06, sx=.96, y=1.5, ease="inout")
    c.key("root", 33, sy=.98, sx=1.01, y=0, ease="inout")
    c.key("root", 38)
    c.key("head", 0, r=0, y=0, ease="inout"); c.key("head", 6, r=-3, y=-2.5, ease="out"); c.key("head", 13, r=6, y=2, ease="inout")
    c.key("head", 21, r=-5, y=-2, ease="inout"); c.key("head", 28, r=3, y=0, ease="inout"); c.key("head", 36)
    c.key("hat", 0, y=0, r=0, sx=1, sy=1, ease="inout")
    c.key("hat", 6, y=-2, sy=.9, sx=1.06, ease="out")
    c.key("hat", 9, y=4, sy=1, sx=1, ease="out")
    c.key("hat", 20, y=30, r=200, ease="in")
    c.key("hat", 27, y=0, r=360, ease="const")
    c.key("hat", 28, y=0, r=0, sy=.8, sx=1.12, ease="back", back=2.2)
    c.key("hat", 34)
    for b, sgn in (("arm_l", 1), ("arm_r", -1)):
        c.key(b, 0, r=0, ease="inout"); c.key(b, 6, r=18 * sgn, ease="out"); c.key(b, 12, r=-26 * sgn, ease="back")
        c.key(b, 21, r=10 * sgn, ease="inout"); c.key(b, 26, r=-20 * sgn, ease="inout"); c.key(b, 31, r=8 * sgn, ease="inout")
        c.key(b, 36, r=-12 * sgn, ease="inout"); c.key(b, 42)
    c.dangle("scarf_end", freq=2.2, zeta=.2, gain=1.3, limit=40)
    c.burst(FX.STAR_GOLD, R.at("head.mid"), 7, f=12, dist=40, size=13, dur=16, spin=240)
    c.burst(FX.PUFF, R.offset("foot", 0, -4), 6, f=20, dist=28, size=16, dur=12, z="back", angle=90, spread=200)
    c.ring(FX.RING_WHITE, R.offset("foot", 0, -6), 20, size=70, dur=10, z="back")
    c.twinkle(FX.STAR_WHITE, R.offset("hat.mid", 0, -8), 27, size=16, dur=10)
    c.flash(0, 0); c.flash(12, .35, ease="inout"); c.flash(24, 0)

    # ---- multi: a multiplier charges him; he shudders, swells and lets it go -----------------------------------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.6 if i % 2 else -1.6) * (1 + i * .2), sx=1 + .02 * i, sy=1 + .025 * i, ease="inout")
    c.key("root", 10, x=0, sx=.92, sy=.9, ease="out3")
    c.key("root", 14, sx=1.16, sy=1.18, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    c.key("hat", 0, y=0, ease="out"); c.key("hat", 11, y=0, ease="out"); c.key("hat", 15, y=10, r=-8, ease="in")
    c.key("hat", 20, y=0, r=0, sy=.86, ease="back"); c.key("hat", 25)
    for b, sgn in (("arm_l", 1), ("arm_r", -1)):
        c.key(b, 0, r=0); c.key(b, 10, r=10 * sgn, ease="out"); c.key(b, 14, r=-28 * sgn, ease="back"); c.key(b, 25)
    c.dangle("scarf_end", freq=2.6, zeta=.25, gain=1.2)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 16, size=110, peak=.85, pulse=10)
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=120, dur=12, z="back")
    c.burst(FX.STAR_GOLD, R.at("core"), 8, f=11, dist=46, size=13, dur=14, spin=260)
    c.flash(0, 0); c.flash(10, .95, ease="out"); c.flash(22, 0)

    # ---- pop: he strains, then blows apart into powder snow; the hat sails off last ---------------------------------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.06, sy=.93, x=-1, ease="inout")
    c.key("root", 4, sx=.95, sy=1.07, x=1.2, ease="inout")
    c.key("root", 6, sx=1.1, sy=.9, x=-1.2, ease="inout")
    c.key("root", 8, sx=1.0, sy=1.0, x=0, ease="lin")
    c.key("hat", 0, y=0, r=0); c.key("hat", 3, y=4, r=-7, ease="inout"); c.key("hat", 6, y=1, r=4, ease="inout")
    c.vanish("base", 8, dur=5, swell=1.16)
    c.vanish("mid", 8, dur=4, swell=1.2, y=4)
    c.vanish("head", 8, dur=6, swell=1.1, y=16, r=-30, end_s=.15)
    c.vanish("scarf_wrap", 8, dur=5, y=8, r=15)
    c.vanish("scarf_end", 8, dur=6, x=-10, y=2, r=40)
    c.vanish("arm_l", 8, dur=7, swell=1.05, x=-24, y=8, r=70, end_s=.2)
    c.vanish("arm_r", 8, dur=7, swell=1.05, x=24, y=10, r=-70, end_s=.2)
    c.key("hat", 8, y=0, r=0, x=0, s=1, ease="out")
    c.key("hat", 15, s=.85, ease="in")
    c.key("hat", 20, y=46, x=12, r=80, s=.25, ease="const")
    c.key("hat", 20, a=1, ease="const"); c.key("hat", 21, a=0)
    # powder: a few big soft puffs that bloom and are gone, a second smaller wave, flakes that fly and then fall
    c.burst(FX.PUFF, R.at("core"), 8, f=8, dist=30, size=36, dur=10, z="front", jitter=.9, grow=(.5, 1.35, 0))
    c.burst(FX.PUFF, R.at("head.mid"), 4, f=9, dist=18, size=26, dur=9, z="front", jitter=.9, grow=(.5, 1.25, 0))
    c.burst(FX.PUFF, R.offset("foot", 0, -6), 4, f=10, dist=24, size=22, dur=10, z="back", angle=90, spread=170,
            grow=(.4, 1.2, 0))
    c.burst(FX.FLAKE, R.at("core"), 10, f=8, dist=54, size=11, dur=17, spin=300, rise=-12)
    c.ring(FX.RING_WHITE, R.at("core"), 8, size=100, dur=8, z="back")
