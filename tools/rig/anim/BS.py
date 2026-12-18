"""The Jolly Scatter (FS). A candy-cane jack-in-the-box without a lid: the box is a springy, sweet thing that thumps,
squashes, rattles and pumps on its own bone, and the two candy letters live in it, hopping out and dropping back in
one after the other (each letter squashes on its foot and spins about its middle). Bouncy and sugary where the Frost
Scatter is crisp and cold."""


def hold_fx(c):
    """keep every effect of the clip hidden until its first key and gone after its last one. The kit's rest keys
    (a = 0, s = 1 at the clip's first and last frame, blended smoothly) would otherwise fade an effect in from frame 0
    and grow a twinkle back after it has shrunk away: see-through ghosts. A held (constant) a = 0 before and after."""
    last = c.n if c.loop else c.n - 1
    for b in c.fx_bones:
        ka = c.keys.get((b, "a"))
        if not ka:
            continue
        on = sorted(f for f, (v, e, o) in ka.items() if v > 0)
        if not on:
            continue
        f0, f1 = on[0], on[-1]
        if f0 > 0 and 0 not in ka:
            ka[0] = (0.0, "const", {})
        if f1 == max(ka) and f1 + 1 <= last:
            v, e, o = ka[f1]
            ka[f1] = (v, "const", o)
            ka[f1 + 1] = (0.0, "const", {})


def implode(c, bone, f, dur=6, swell=1.12, rise=0.0, ease="in3"):
    """an exit for a part whose pivot is at its foot (the box): it swells at f and shrinks to nothing about its own
    middle, `rise` units above the pivot (not sinking into its foot: the travel is keyed with the same ease as the
    size, so the middle stays put), and is gone (a = 0) the frame after; never a see-through ghost"""
    c.key(bone, 0, a=1)
    c.key(bone, f, s=1, y=0, ease="out")
    c.key(bone, f + 1, s=swell, y=(1 - swell) * rise, ease=ease)
    c.key(bone, f + dur, s=0, y=rise, ease="const")
    c.key(bone, f + dur, a=1, ease="const")
    c.key(bone, f + dur + 1, a=0)


def animate(R):
    FX = R.FX
    BOX_IN = R.offset("box.mid", 0, -6)          # inside the box, just behind the letters
    TOP = R.offset("box.top", 8, 14)              # the frosting on the box's top

    # ---- land: the box thumps down (frame 0 is the hit); F then S bounce up out of it and drop back in -------------
    c = R.clip("land", 24)
    c.key("box", 0, sx=1.17, sy=.8, ease="out")
    c.key("box", 4, sx=.95, sy=1.06, ease="inout")
    c.key("box", 8, sx=1.02, sy=.98, ease="inout")
    c.key("box", 11, sx=1, sy=1, ease="out")
    c.key("box", 12, sx=1.05, sy=.94, ease="inout")         # F drops back in
    c.key("box", 14, sx=1, sy=1, ease="out")
    c.key("box", 16, sx=1.05, sy=.94, ease="inout")         # S drops back in
    c.key("box", 19, sx=.99, sy=1.01, ease="inout")
    c.key("box", 22)
    # F: rides the hit down, springs out, hangs, drops in and squashes
    c.key("F_foot", 0, y=-2.4, sx=1.14, sy=.8, ease="out")
    c.key("F_foot", 3, y=5.5, sx=.9, sy=1.14, ease="out")
    c.key("F_foot", 7, y=14, sx=1, sy=1, ease="in")
    c.key("F_foot", 11, y=0, sx=.95, sy=1.07, ease="const")
    c.key("F_foot", 12, y=0, sx=1.14, sy=.84, ease="out")
    c.key("F_foot", 15, sx=.97, sy=1.04, ease="inout")
    c.key("F_foot", 18)
    c.key("F", 0, r=0, ease="inout"); c.key("F", 4, r=5, ease="inout"); c.key("F", 9, r=-4, ease="inout")
    c.key("F", 13, r=2, ease="inout"); c.key("F", 17)
    # S: a beat later
    c.key("S_foot", 0, y=-2.4, sx=1.14, sy=.8, ease="inout")
    c.key("S_foot", 3, y=-1.5, sx=1.1, sy=.85, ease="out")
    c.key("S_foot", 6, y=5, sx=.9, sy=1.14, ease="out")
    c.key("S_foot", 10, y=12, sx=1, sy=1, ease="in")
    c.key("S_foot", 15, y=0, sx=.95, sy=1.07, ease="const")
    c.key("S_foot", 16, y=0, sx=1.13, sy=.85, ease="out")
    c.key("S_foot", 19, sx=.97, sy=1.04, ease="inout")
    c.key("S_foot", 22)
    c.key("S", 0, r=0, ease="inout"); c.key("S", 7, r=-5, ease="inout"); c.key("S", 12, r=4, ease="inout")
    c.key("S", 17, r=-2, ease="inout"); c.key("S", 21)
    c.dangle("holly", freq=2.6, zeta=.18, gain=1.4, limit=16)
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 7, f=0, dist=28, size=17, dur=13, z="back", angle=90, spread=220, rise=-3)
    c.burst(FX.FLAKE, TOP, 4, f=1, dist=24, size=9, dur=13, spin=200, angle=90, spread=160)
    c.twinkle(FX.STAR_WHITE, R.offset("F.top", 6, 4), 12, size=12, dur=9)
    c.twinkle(FX.STAR_WHITE, R.offset("S.top", -4, 6), 16, size=12, dur=9)

    # ---- idle: the letters bob in a slow wave, S peeks up over the box's edge, the box breathes, a sparkle -----------
    hold_fx(c)
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("box", f, sy=1 + .016 * k, sx=1 - .008 * k, ease="inout")
    c.key("F_foot", 0, y=0, ease="inout"); c.key("F_foot", 14, y=1.8, ease="inout"); c.key("F_foot", 30, y=0, ease="inout")
    c.key("F_foot", 64, y=0, ease="inout"); c.key("F_foot", 72, y=1.2, ease="inout"); c.key("F_foot", 82, y=0, ease="inout")
    c.key("F", 0, r=0, ease="inout"); c.key("F", 16, r=1.8, ease="inout"); c.key("F", 32, r=0, ease="inout")
    c.key("F", 66, r=0, ease="inout"); c.key("F", 74, r=-2.5, ease="inout"); c.key("F", 84, r=0, ease="inout")
    # S: the wave a beat behind F, then it peeks up, has a look round and sinks back with a little squash
    c.key("S_foot", 0, y=0, sy=1, sx=1, ease="inout")
    c.key("S_foot", 22, y=1.8, ease="inout")
    c.key("S_foot", 38, y=0, ease="inout")
    c.key("S_foot", 46, y=0, sy=1, sx=1, ease="inout")
    c.key("S_foot", 50, y=-.6, sy=.95, sx=1.03, ease="out")
    c.key("S_foot", 56, y=4.8, sy=1.03, sx=.98, ease="inout")
    c.key("S_foot", 66, y=4.2, sy=1, sx=1, ease="in")
    c.key("S_foot", 72, y=0, sy=1, sx=1, ease="out")
    c.key("S_foot", 74, sy=.95, sx=1.03, ease="inout")
    c.key("S_foot", 79, sy=1, sx=1, ease="inout")
    c.key("S", 0, r=0, ease="inout"); c.key("S", 24, r=-1.5, ease="inout"); c.key("S", 40, r=0, ease="inout")
    c.key("S", 52, r=0, ease="inout"); c.key("S", 58, r=-5, ease="inout"); c.key("S", 64, r=4, ease="inout")
    c.key("S", 71, r=0, ease="inout")
    c.dangle("holly", freq=1.7, zeta=.3, gain=.8, limit=6)
    c.twinkle(FX.STAR_WHITE, R.offset("S.top", 6, 7), 58, size=11, dur=12)
    c.twinkle(FX.STAR_SOFT, R.offset("holly.mid", 4, 4), 20, size=9, dur=10)

    # ---- win: the letters leap out of the box one by one with a spin, the box rattles and pumps, candy and stars ----
    # burst out, the letters drop back in and the box squashes as each one lands
    hold_fx(c)
    c = R.clip("win", 48)
    # the box: gathers, pumps as F leaves, rattles, pumps as S leaves, catches F and then S
    c.key("box", 0, sx=1, sy=1, ease="inout")
    c.key("box", 5, sx=1.08, sy=.9, ease="out")
    c.key("box", 8, sx=.94, sy=1.08, ease="inout")
    c.key("box", 10, sx=1.07, sy=.92, ease="out")
    c.key("box", 13, sx=.95, sy=1.07, ease="inout")
    c.key("box", 17, sx=1, sy=1, ease="inout")
    c.key("box", 20, sx=1, sy=1, ease="out")
    c.key("box", 21, sx=1.09, sy=.89, ease="inout")
    c.key("box", 23, sx=.98, sy=1.02, ease="inout")
    c.key("box", 24, sx=1, sy=1, ease="out")
    c.key("box", 25, sx=1.11, sy=.86, ease="inout")
    c.key("box", 29, sx=.96, sy=1.05, ease="inout")
    c.key("box", 33, sx=1.02, sy=.98, ease="inout")
    c.key("box", 37)
    for f, r, x in ((5, 0, 0), (7, -3.2, -.9), (9, 3.2, .9), (11, -2.8, -.8), (13, 2.4, .6), (15, -1.8, -.4), (17, 1.1, .2),
                    (19, 0, 0), (26, -1.8, 0), (28, 1.3, 0), (30, -.7, 0), (32, 0, 0)):
        c.key("box", f, r=r, x=x, ease="inout")
    # F: crouch, leap high out of the box with a full spin, drop back in, squash
    c.key("F_foot", 0, y=0, x=0, sx=1, sy=1, ease="inout")
    c.key("F_foot", 5, y=-2, sx=1.13, sy=.84, ease="out")
    c.key("F_foot", 7, y=10, sx=.88, sy=1.17, ease="out")
    c.key("F_foot", 11, sx=1, sy=1, ease="inout")
    c.key("F_foot", 7, y=10, ease="out"); c.key("F_foot", 14, y=32, ease="in")
    c.key("F_foot", 20, y=0, ease="const")
    c.key("F_foot", 5, x=0, ease="out"); c.key("F_foot", 14, x=-4, ease="inout"); c.key("F_foot", 21, x=0, ease="inout")
    c.key("F_foot", 18, sx=.95, sy=1.08, ease="inout")
    c.key("F_foot", 20, sx=.95, sy=1.08, ease="const")
    c.key("F_foot", 21, sx=1.15, sy=.83, ease="out")
    c.key("F_foot", 25, sx=.97, sy=1.04, ease="inout")
    c.key("F_foot", 29)
    c.key("F", 0, r=0, ease="inout"); c.key("F", 5, r=-6, ease="out")
    c.key("F", 8, r=0, ease="inout"); c.key("F", 18, r=360, ease="const")
    c.key("F", 19, r=0, ease="inout"); c.key("F", 23, r=-5, ease="inout"); c.key("F", 27, r=3, ease="inout"); c.key("F", 31)
    # S: a beat behind F, the other way round
    c.key("S_foot", 0, y=0, x=0, sx=1, sy=1, ease="inout")
    c.key("S_foot", 5, y=-1.4, sx=1.08, sy=.88, ease="inout")
    c.key("S_foot", 9, y=-2.2, sx=1.14, sy=.82, ease="out")
    c.key("S_foot", 11, sx=.88, sy=1.17, ease="out")
    c.key("S_foot", 15, sx=1, sy=1, ease="inout")
    c.key("S_foot", 11, y=10, ease="out"); c.key("S_foot", 18, y=30, ease="in")
    c.key("S_foot", 24, y=0, ease="const")
    c.key("S_foot", 9, x=0, ease="out"); c.key("S_foot", 18, x=4, ease="inout"); c.key("S_foot", 25, x=0, ease="inout")
    c.key("S_foot", 22, sx=.95, sy=1.08, ease="inout")
    c.key("S_foot", 24, sx=.95, sy=1.08, ease="const")
    c.key("S_foot", 25, sx=1.16, sy=.82, ease="out")
    c.key("S_foot", 29, sx=.97, sy=1.04, ease="inout")
    c.key("S_foot", 33)
    c.key("S", 0, r=0, ease="inout"); c.key("S", 9, r=6, ease="out")
    c.key("S", 12, r=0, ease="inout"); c.key("S", 22, r=-360, ease="const")
    c.key("S", 23, r=0, ease="inout"); c.key("S", 27, r=5, ease="inout"); c.key("S", 31, r=-3, ease="inout"); c.key("S", 35)
    c.dangle("holly", freq=2.4, zeta=.16, gain=1.6, limit=22)
    # candy bursts out of the box as each letter leaves (the first wave from inside it, behind the letters), stars at
    # the top of each leap, a thump and a puff of snow as the box catches them
    c.burst(FX.CANDY_CANE, BOX_IN, 3, f=6, dist=50, size=27, dur=17, z="holly", angle=115, spread=120, spin=420)
    c.burst(FX.PEPPERMINT, BOX_IN, 3, f=6, dist=46, size=20, dur=16, z="holly", angle=70, spread=120, spin=300)
    c.burst(FX.PEPPERMINT, BOX_IN, 3, f=10, dist=50, size=20, dur=16, angle=60, spread=110, spin=300)
    c.burst(FX.CANDY_CANE, BOX_IN, 3, f=10, dist=52, size=26, dur=17, angle=105, spread=110, spin=420)
    c.burst(FX.STAR_GOLD, R.offset("F.mid", -4, -32), 6, f=14, dist=24, size=13, dur=13, spin=240)
    c.burst(FX.STAR_GOLD, R.offset("S.mid", 4, -30), 6, f=18, dist=24, size=13, dur=13, spin=240)
    c.ring(FX.RING_WHITE, R.offset("foot", 0, -4), 25, size=84, dur=10, z="back")
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 6, f=21, dist=24, size=15, dur=11, z="back", angle=90, spread=210)
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 6, f=25, dist=28, size=16, dur=12, z="back", angle=90, spread=210)
    c.twinkle(FX.STAR_WHITE, R.offset("F.top", 4, 6), 22, size=14, dur=9)
    c.twinkle(FX.STAR_WHITE, R.offset("S.top", -2, 6), 26, size=14, dur=9)
    c.flash(0, 0); c.flash(14, .38, ease="inout"); c.flash(30, 0)

    # ---- multi: the box shakes and the letters huddle down into it as it charges, then it all springs loose ---------
    hold_fx(c)
    c = R.clip("multi", 30)
    c.key("box", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("box", f, x=(1.5 if i % 2 else -1.5) * (1 + i * .25), sx=1 + .015 * i, sy=1 - .02 * i, ease="inout")
    c.key("box", 10, x=0, sx=1.06, sy=.9, ease="out3")
    c.key("box", 14, sx=1.13, sy=1.14, ease="inout")
    c.key("box", 18, sx=.97, sy=.96, ease="inout")
    c.key("box", 22, sx=1.01, sy=1.015, ease="inout")
    c.key("box", 26)
    for foot, part, sgn in (("F_foot", "F", 1), ("S_foot", "S", -1)):
        c.key(foot, 0, x=0, y=0, sx=1, sy=1, ease="inout")
        c.key(foot, 10, x=1.6 * sgn, y=-2.2, sx=1.1, sy=.84, ease="out")
        c.key(foot, 15, x=-2.6 * sgn, y=7, sx=.95, sy=1.08, ease="in")
        c.key(foot, 19, x=-1 * sgn, y=0, sx=.96, sy=1.05, ease="const")
        c.key(foot, 20, x=-.6 * sgn, y=0, sx=1.1, sy=.88, ease="out")
        c.key(foot, 24, x=0, sx=.98, sy=1.02, ease="inout")
        c.key(foot, 27)
        c.key(part, 0, r=0, ease="inout"); c.key(part, 10, r=-3 * sgn, ease="out")
        c.key(part, 15, r=9 * sgn, ease="inout"); c.key(part, 21, r=-3 * sgn, ease="inout"); c.key(part, 26)
    c.dangle("holly", freq=2.4, zeta=.26, gain=1.0, limit=12)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 17, size=112, peak=.85, pulse=10)
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=176, dur=13, z="back", peak=1.0)
    c.burst(FX.STAR_GOLD, R.at("core"), 8, f=11, dist=46, size=13, dur=14, spin=260)
    c.burst(FX.PEPPERMINT, BOX_IN, 3, f=12, dist=34, size=10, dur=12, z="holly", angle=90, spread=160, spin=300)
    c.flash(0, 0); c.flash(10, .92, ease="out"); c.flash(22, 0)

    # ---- pop: it strains and rattles, the letters fly out and shrink away, the box shrinks to nothing under sparkles -
    hold_fx(c)
    c = R.clip("pop", 24)
    c.key("box", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("box", 1, sx=1.04, sy=.95, x=-1.2, r=1.5, ease="inout")
    c.key("box", 3, sx=.95, sy=1.06, x=1.5, r=-2, ease="inout")
    c.key("box", 5, sx=1.08, sy=.91, x=-1.8, r=2.2, ease="inout")
    c.key("box", 7, sx=.96, sy=1.05, x=1.4, r=-1.5, ease="inout")
    c.key("box", 8, sx=1, sy=1, x=0, r=0, ease="lin")
    for foot, part, sgn in (("F_foot", "F", 1), ("S_foot", "S", -1)):
        c.key(foot, 0, y=0, sx=1, sy=1, ease="inout")
        c.key(foot, 3, y=-1.2, sx=1.06, sy=.9, ease="inout")
        c.key(foot, 6, y=1.5, sx=.96, sy=1.06, ease="inout")
        c.key(foot, 8, y=0, sx=1, sy=1, ease="lin")
        c.key(part, 0, r=0, ease="inout"); c.key(part, 2, r=-3 * sgn, ease="inout")
        c.key(part, 4, r=3 * sgn, ease="inout"); c.key(part, 6, r=-4 * sgn, ease="inout")
    c.vanish("F", 8, dur=8, swell=1.12, x=-15, y=19, r=80, ease="in")
    c.vanish("S", 8, dur=9, swell=1.12, x=15, y=17, r=-80, ease="in")
    c.vanish("holly", 8, dur=6, swell=1.1, x=-6, y=8, r=50)
    implode(c, "box", 8, dur=6, swell=1.14, rise=42)
    c.burst(FX.CANDY_CANE, BOX_IN, 4, f=8, dist=40, size=14, dur=11, spin=420, jitter=.6)
    c.burst(FX.PEPPERMINT, BOX_IN, 4, f=8, dist=36, size=12, dur=11, spin=320, jitter=.6)
    c.burst(FX.STAR_WHITE, R.at("core"), 8, f=9, dist=34, size=11, dur=10, spin=260)
    c.ring(FX.RING_WHITE, R.at("core"), 8, size=120, dur=9, z="back")
    for i, (dx, dy) in enumerate(((-18, -14), (16, -20), (-12, 16), (20, 10), (0, -2))):
        c.twinkle(FX.STAR_WHITE if i % 2 else FX.STAR_GOLD, R.offset("core", dx, dy), 9 + i, size=13, dur=7)
    hold_fx(c)
