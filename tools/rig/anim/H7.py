"""The stuffed stocking. A heavy velvet sack of toys: it lands with a thump and the toys inside jostle up and settle one
after another; at rest the teddy peeks up and waves, the candy cane wiggles, the present gives a hop; for a win the
toys jump up out of the stocking in turn while it swings happily on its heel; a multiplier makes the whole stuffed
thing tremble and burst up with gold; and when it goes the toys fly out spinning and the empty stocking flops and is
gone under sparkles.

The toys are painted on under the cuff only so far, so their rises stay small (teddy <= 7, cane <= 6, present <= 5
units) and they never sink more than ~2 units (the painted part would show under the cuff), except in the pop."""


def ground_ring(c, sprite, at, f, w=70, dur=10, peak=.7):
    """a shock ring flat on the ground (an ellipse spreading out under the foot)"""
    b = c.fx_bone(sprite, at, w, "back")
    c.key(b, f, a=peak, sx=.25, sy=.08, ease="expo_out")
    c.key(b, f + dur, sx=1.0, sy=.3)
    c.key(b, f + int(dur * .4), a=peak, ease="in")
    c.key(b, f + dur, a=0)
    return b


def animate(R):
    FX = R.FX
    top = R.offset("cuff.top", 0, 4)                  # the stocking's mouth, where the toys sit

    # ---- land: a heavy sack hits the reel (frame 0 is the hit) ------------------------------------------------------
    c = R.clip("land", 24)
    c.key("root", 0, sx=1.2, sy=.78, ease="out")
    c.key("root", 4, sx=1.07, sy=.92, ease="inout")         # a heavy thing recovers slowly ...
    c.key("root", 8, sx=.97, sy=1.04, ease="inout")         # ... and only just rises past rest
    c.key("root", 12, sx=1.015, sy=.985, ease="inout")
    c.key("root", 16)
    c.key("cuff", 0, sx=1.08, sy=.86, ease="out")           # the fluffy cuff squashes on its own and springs back
    c.key("cuff", 5, sx=1, sy=1.07, ease="inout")           # (never narrower than at rest: the sock's top is under it)
    c.key("cuff", 10, sx=1.02, sy=.97, ease="inout")
    c.key("cuff", 14)
    c.key("sock", 0, r=0, ease="inout"); c.key("sock", 5, r=-1.6, ease="inout"); c.key("sock", 11, r=.8, ease="inout")
    c.key("sock", 16)
    # the toys jostle up one after another and settle
    c.key("teddy", 0, y=-1.5, r=0, ease="out")
    c.key("teddy", 5, y=5, r=-4, ease="inout")
    c.key("teddy", 10, y=-1, r=2.5, ease="inout")
    c.key("teddy", 14, y=.8, r=-1, ease="inout")
    c.key("teddy", 18)
    c.key("cane", 0, y=-1, r=0, ease="inout")
    c.key("cane", 3, y=-1.6, r=-2, ease="out")
    c.key("cane", 8, y=4.5, r=7, ease="inout")
    c.key("cane", 13, y=-.8, r=-3, ease="inout")
    c.key("cane", 17, y=.4, r=1, ease="inout")
    c.key("cane", 20)
    c.key("present", 0, y=-.8, r=0, ease="inout")
    c.key("present", 5, y=-1.6, r=2, ease="out")
    c.key("present", 10, y=3, r=-6, ease="inout")
    c.key("present", 15, y=-.6, r=3, ease="inout")
    c.key("present", 19, y=.3, r=-1, ease="inout")
    c.key("present", 22)
    c.key("teddy_arm", 0, r=-14, ease="out")                # the waving arm is flung down by the hit, then whips up
    c.key("teddy_arm", 6, r=16, ease="inout")
    c.key("teddy_arm", 11, r=-7, ease="inout")
    c.key("teddy_arm", 16, r=3, ease="inout")
    c.key("teddy_arm", 20)
    c.key("teddy_paw", 0, r=7, ease="out")                  # the resting paw bounces on the cuff
    c.key("teddy_paw", 4, r=-5, ease="inout")
    c.key("teddy_paw", 8, r=3, ease="inout")
    c.key("teddy_paw", 12)
    c.burst(FX.PUFF, R.offset("foot", -4, -3), 7, f=0, dist=30, size=18, dur=13, z="back", angle=90, spread=220, rise=-3)
    c.burst(FX.FLAKE, R.offset("cuff.top", 0, 2), 5, f=2, dist=30, size=9, dur=15, spin=220, angle=-90, spread=200)
    ground_ring(c, FX.RING_WHITE, R.offset("foot", -4, -1), 0, w=80, dur=11)

    # ---- idle: the teddy peeks up and waves, the stocking sways, the cane wiggles, the present hops ------------------
    c = R.clip("idle", 90)
    for f, r, k in ((0, 0, 0), (22, 1.2, 1), (45, 0, 0), (67, -1.2, 1)):
        c.key("root", f, r=r, sy=1 + .012 * k, sx=1 - .006 * k, ease="inout")
    c.key("teddy", 0, y=0, r=0, ease="inout")
    c.key("teddy", 12, y=2.6, r=3, ease="inout")           # he peeks up ...
    c.key("teddy", 34, y=2.2, r=-2, ease="inout")
    c.key("teddy", 50, y=0, r=0, ease="inout")              # ... and sinks back
    c.key("teddy_arm", 0, r=0, ease="inout")
    for f, r in ((14, 6), (19, -14), (24, 5), (29, -13), (34, 4), (40, -8), (48, 0)):
        c.key("teddy_arm", f, r=r, ease="inout")            # a wave (out to the side and back)
    c.key("teddy_paw", 52, r=0, ease="inout"); c.key("teddy_paw", 56, r=5, ease="out")
    c.key("teddy_paw", 60, r=-1.5, ease="inout"); c.key("teddy_paw", 64)   # a pat on the cuff
    c.key("cane", 0, r=0, y=0, ease="inout")
    c.key("cane", 56, r=0, y=0, ease="inout")
    for f, r in ((60, 5), (64, -4), (68, 2.5), (72, -1)):
        c.key("cane", f, r=r, y=.8 if f == 60 else 0, ease="inout")
    c.key("cane", 77)
    c.key("present", 0, y=0, r=0, sx=1, sy=1, ease="inout")
    c.key("present", 70, y=0, r=0, sx=1, sy=1, ease="out")
    c.key("present", 72, sx=1.04, sy=.95, ease="out")
    c.key("present", 76, y=2.4, r=-4, sx=.98, sy=1.03, ease="in")
    c.key("present", 80, y=0, r=1, sx=1.03, sy=.97, ease="inout")
    c.key("present", 84)
    c.twinkle(FX.STAR_WHITE, R.offset("present.top", 2, 4), 76, size=11, dur=12)
    c.twinkle(FX.STAR_GOLD, R.offset("teddy_arm.top", 3, -1), 21, size=9, dur=10)

    # ---- win: the toys jump up out of the stocking in turn; it swings happily on its heel ----------------------------
    c = R.clip("win", 48)
    c.key("root", 0, y=0, r=0, sx=1, sy=1, ease="inout")
    c.key("root", 6, sx=1.12, sy=.85, ease="out")           # gathers itself
    c.key("root", 12, y=7, sx=.94, sy=1.1, r=-4, ease="out")    # hops up off its heel
    c.key("root", 18, y=0, sx=1.08, sy=.9, r=7, ease="in")      # lands leaning ...
    c.key("root", 21, sx=1, sy=1, r=6, ease="inout")
    c.key("root", 27, r=-6, ease="inout")                   # ... and swings happily
    c.key("root", 33, r=3.5, ease="inout")
    c.key("root", 39, r=-1.5, ease="inout")
    c.key("root", 44)
    c.key("cuff", 0, sx=1, sy=1, ease="inout"); c.key("cuff", 6, sx=1.05, sy=.92, ease="out")
    c.key("cuff", 12, sx=1, sy=1.06, ease="inout"); c.key("cuff", 19, sx=1.05, sy=.93, ease="inout")
    c.key("cuff", 24)
    # each toy crouches, jumps out and drops back in
    for b, f0, up, rr, sc in (("cane", 7, 6, 12, 1.1), ("teddy", 11, 7, -6, 1.1), ("present", 15, 3, -7, 1.04)):
        c.key(b, 0, y=0, r=0, sx=1, sy=1, ease="inout")
        c.key(b, f0, y=-1.5, r=0, sx=1.04, sy=.95, ease="out")       # crouch
        c.key(b, f0 + 5, y=up, r=rr, sx=sc * .97, sy=sc * 1.03, ease="out")   # out of the stocking, nearer to us
        c.key(b, f0 + 9, y=up * .9, r=rr * .6, sx=sc, sy=sc, ease="in")
        c.key(b, f0 + 13, y=-1.5, r=-rr * .25, sx=1.05, sy=.94, ease="out")  # drops back in
        c.key(b, f0 + 17, y=.8, r=rr * .1, sx=1, sy=1, ease="inout")
        c.key(b, f0 + 21)
    c.key("teddy_arm", 0, r=0, ease="inout")
    for f, r in ((10, -10), (15, 26), (19, 2), (23, 24), (27, 2), (31, 20), (36, -4), (41, 0)):
        c.key("teddy_arm", f, r=r, ease="inout")
    c.key("teddy_paw", 0, r=0, ease="inout"); c.key("teddy_paw", 12, r=-4, ease="out")
    c.key("teddy_paw", 17, r=10, ease="out"); c.key("teddy_paw", 25, r=-4, ease="inout"); c.key("teddy_paw", 31)
    c.burst(FX.PEPPERMINT, R.offset("cane.top", -2, 4), 3, f=12, dist=30, size=10, dur=15, spin=300, angle=-130, spread=80)
    c.burst(FX.STAR_GOLD, R.offset("teddy.top", 0, 8), 7, f=16, dist=38, size=12, dur=16, spin=240, angle=-90, spread=220)
    c.burst(FX.PEPPERMINT, R.offset("present.top", 0, 6), 3, f=20, dist=26, size=10, dur=15, spin=300, angle=-60, spread=100)
    c.twinkle(FX.STAR_WHITE, R.offset("teddy_arm.top", 4, 0), 18, size=13, dur=10)
    c.twinkle(FX.STAR_WHITE, R.offset("present.top", -4, 2), 28, size=12, dur=10)
    c.twinkle(FX.STAR_GOLD, R.offset("cane.top", -2, 4), 33, size=11, dur=10)
    ground_ring(c, FX.RING_WHITE, R.offset("foot", -4, -1), 18, w=84, dur=11, peak=.6)
    c.flash(0, 0); c.flash(15, .35, ease="inout"); c.flash(30, 0)

    # ---- multi: the stuffed stocking trembles with gold and bursts up ------------------------------------------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.4 if i % 2 else -1.4) * (1 + i * .25), sx=1 + .015 * i, sy=1 - .02 * i, ease="inout")
    c.key("root", 10, x=0, sx=1.08, sy=.88, ease="out3")
    c.key("root", 14, sx=.94, sy=1.12, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    for b, d, rr in (("teddy", 0, 0), ("cane", 1, 1), ("present", 2, -1)):
        c.key(b, 0, y=0, r=0, ease="inout")
        for i, f in enumerate(range(2 + d, 10, 2)):
            c.key(b, f, y=(.8 if (i + d) % 2 else -.6), r=rr * (2 if i % 2 else -2), ease="inout")
        c.key(b, 10, y=-1.4, r=0, ease="out")
        c.key(b, 14 + d, y=(5, 4.5, 3)[d], r=rr * 8, ease="out")
        c.key(b, 20 + d, y=-.5, r=-rr * 2, ease="inout")
        c.key(b, 25 + d)
    c.key("teddy_arm", 0, r=0); c.key("teddy_arm", 10, r=-8, ease="out"); c.key("teddy_arm", 14, r=28, ease="back")
    c.key("teddy_arm", 20, r=-4, ease="inout"); c.key("teddy_arm", 25)
    c.key("teddy_paw", 0, r=0); c.key("teddy_paw", 10, r=-4, ease="out"); c.key("teddy_paw", 14, r=10, ease="back")
    c.key("teddy_paw", 21)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 17, size=120, peak=.85, pulse=10)
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=120, dur=12, z="back")
    c.burst(FX.STAR_GOLD, top, 9, f=11, dist=44, size=13, dur=14, spin=260, angle=-90, spread=260)
    c.flash(0, 0); c.flash(10, .92, ease="out"); c.flash(22, 0)

    # ---- pop: it strains, the toys fly out, the empty stocking flops and is gone -------------------------------------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.05, sy=.95, x=-1, ease="inout")
    c.key("root", 4, sx=.96, sy=1.05, x=1.2, ease="inout")
    c.key("root", 6, sx=1.09, sy=.91, x=-1, ease="inout")
    c.key("root", 8, sx=1, sy=1, x=0, ease="lin")
    for b, d in (("teddy", 0), ("cane", 1), ("present", 2)):  # the toys push up against the cuff
        c.key(b, 0, y=0, ease="inout"); c.key(b, 3 + d % 2, y=1.5, ease="inout"); c.key(b, 6, y=.3, ease="inout")
    c.key("teddy_arm", 0, r=0); c.key("teddy_arm", 4, r=14, ease="inout"); c.key("teddy_arm", 7, r=-4, ease="inout")
    c.vanish("cane", 8, dur=9, swell=1.08, x=-20, y=28, r=150, end_s=.1)
    c.vanish("present", 8, dur=10, swell=1.08, x=20, y=26, r=-170, end_s=.1)
    c.vanish("teddy", 8, dur=11, swell=1.1, x=-2, y=32, r=25, end_s=.15)
    c.key("teddy_arm", 8, r=0, ease="inout"); c.key("teddy_arm", 12, r=30, ease="inout"); c.key("teddy_arm", 16, r=-10)
    c.vanish("cuff", 8, dur=5, swell=1.14, y=-4)
    c.key("sock", 0, r=0, sx=1, sy=1, y=0, a=1, ease="inout")   # the empty stocking flops over and shrinks away
    c.key("sock", 8, r=0, sx=1, sy=1, y=0, ease="out")
    c.key("sock", 11, r=-12, sx=1.14, sy=.8, y=-2, ease="in3")
    c.key("sock", 17, r=-34, sx=0, sy=0, y=-6, ease="const")
    c.key("sock", 17, a=1, ease="const"); c.key("sock", 18, a=0)
    c.burst(FX.STAR_GOLD, R.at("core"), 10, f=8, dist=44, size=14, dur=14, spin=260, jitter=.8)
    c.burst(FX.PUFF, top, 7, f=8, dist=26, size=24, dur=12, z="front", jitter=.8)
    c.burst(FX.FLAKE, R.at("core"), 6, f=9, dist=48, size=10, dur=14, spin=300)
    c.burst(FX.STAR_WHITE, R.offset("sock.mid", 0, 6), 6, f=12, dist=30, size=11, dur=10, spin=200)
    c.ring(FX.RING_WHITE, R.at("core"), 8, size=120, dur=9, z="back")
