"""L6, the red graffiti A. Wet paint and a glass bauble: it lands with a heavy splat that sends its paint drips
stretching and its bauble rocking, sways its bauble and grows a drip at rest, leaps into a full spin for a win with
the bauble whipped round on its thread, squeezes in and bursts out bigger under a multiplier, and splatters into
paint when it goes while the bauble drops away on its own."""


def seal(c):
    """an effect keyed to start after frame 0 must be off until then (the kit's own rest key at 0 would ease its
    opacity up from 0 over the frames before: a ghost)"""
    for b in c.fx_bones:
        ks = c.keys.get((b, "a"), {})
        if ks and min(ks) > 0:
            c.key(b, 0, a=0, ease="const")


def flat_ring(c, sprite, at, f, w=80, dur=10, flat=.3, peak=.8, z="back"):
    """a shock ring lying flat on the ground (an ellipse spreading out from a stamp)"""
    b = c.fx_bone(sprite, at, w, z)
    c.key(b, f, a=peak, sx=.25, sy=.25 * flat, ease="expo_out")
    c.key(b, f + dur, sx=1, sy=flat)
    c.key(b, f + int(dur * .4), a=peak, ease="in")
    c.key(b, f + dur, a=0)
    return b


def flare(c, sprite, at, f, w=90, dur=8, spin=40, peak=.9, z="back"):
    """a burst of rays: flicks open, turns a little and shrinks away"""
    b = c.fx_bone(sprite, at, w, z)
    c.key(b, f, a=peak, s=.3, r=0, ease="expo_out")
    c.key(b, f + max(2, dur // 3), s=1.1, ease="inout")
    c.key(b, f + dur, s=0, r=spin, ease="lin")
    c.key(b, f + dur, a=peak)
    return b


def animate(R):
    FX = R.FX
    FEET = R.at((47, 80))
    FOOT_L, FOOT_R = R.offset("drip_l.pivot", -3, 2), R.offset("drip_r.pivot", 2, 2)
    BALL = R.offset("bauble.mid", 0, 6)

    # ---- land: a heavy splat (frame 0 is the hit), the paint drips stretch and snap back, the bauble rocks ---------
    c = R.clip("land", 24)
    c.key("root", 0, y=0, sx=1.2, sy=.78, r=-3, ease="out")
    c.key("root", 4, y=3.2, sx=.92, sy=1.1, r=2.4, ease="inout")
    c.key("root", 8, y=0, sx=1.06, sy=.95, r=-1.1, ease="inout")
    c.key("root", 12, sx=.985, sy=1.015, r=.4, ease="inout")
    c.key("root", 16)
    for b, d, amp in (("drip_l", 0, 1.48), ("drip_r", 1, 1.38)):
        c.key(b, 0, sy=1, sx=1, ease="out")
        c.key(b, 3 + d, sy=amp, sx=.93, ease="inout")
        c.key(b, 7 + d, sy=.86, sx=1.04, ease="inout")
        c.key(b, 11 + d, sy=1.13, sx=.98, ease="inout")
        c.key(b, 15 + d, sy=.97, sx=1, ease="inout")
        c.key(b, 19 + d)
    c.key("holly", 0, y=-1.5, sy=.84, sx=1.1, r=0, ease="out")
    c.key("holly", 4, y=2.4, sy=1.08, sx=.95, r=-7, ease="inout")
    c.key("holly", 8, y=0, sy=.97, sx=1.02, r=5, ease="inout")
    c.key("holly", 12, sy=1, sx=1, r=-2, ease="inout")
    c.key("holly", 16)
    c.dangle("bauble", freq=1.5, zeta=.16, gain=1.6, limit=30)
    for at, ang in ((FOOT_L, 130), (FOOT_R, 50)):
        c.burst(FX.GLOW_RED, at, 4, f=0, dist=15, size=20, dur=10, angle=ang, spread=100, z="back")
        c.burst(FX.PUFF, at, 3, f=0, dist=18, size=13, dur=11, z="back", angle=180 if ang > 90 else 0, spread=70)
    flat_ring(c, FX.RING_WHITE, FEET, 0, w=96, dur=10, peak=.75)
    seal(c)

    # ---- idle: the bauble swings on its thread, the right drip grows slowly and springs back, a glint ---------------
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("root", f, sy=1 + .014 * k, sx=1 - .008 * k, ease="inout")
    for f, r in ((0, 0), (22, 6), (45, 0), (67, -6)):
        c.key("bauble", f, r=r, ease="inout")
    for f, r in ((0, 0), (30, 1.8), (60, -1.8)):
        c.key("holly", f, r=r, ease="inout")
    c.key("drip_r", 0, sy=1, sx=1, ease="inout")
    c.key("drip_r", 30, sy=1, sx=1, ease="in")
    c.key("drip_r", 52, sy=1.3, sx=.95, ease="out")
    c.key("drip_r", 56, sy=.9, sx=1.03, ease="inout")
    c.key("drip_r", 60, sy=1.07, sx=.99, ease="inout")
    c.key("drip_r", 64, sy=.98, sx=1, ease="inout")
    c.key("drip_r", 68)
    c.key("drip_l", 0, sy=1, ease="inout"); c.key("drip_l", 12, sy=1.07, ease="inout"); c.key("drip_l", 26)
    c.twinkle(FX.STAR_WHITE, R.at((29, 40)), 34, size=13, dur=12)
    c.twinkle(FX.STAR_WHITE, R.offset("bauble.mid", -5, 2), 74, size=9, dur=10)
    seal(c)

    # ---- win: a crouch, a leap into a full spin, the bauble whipped round its thread, a splashy landing --------------
    c = R.clip("win", 48)
    c.key("root", 0, y=0, sx=1, sy=1, ease="inout")
    c.key("root", 6, sy=.8, sx=1.16, ease="out")
    c.key("root", 13, y=12, sy=1.1, sx=.93, ease="out")
    c.key("root", 19, y=13, sy=1, sx=1, ease="in")
    c.key("root", 24, y=0, sy=1.05, sx=.96, ease="lin")
    c.key("root", 25, sy=.78, sx=1.2, ease="out")
    c.key("root", 30, y=2, sy=1.05, sx=.97, ease="inout")
    c.key("root", 35, y=0, sy=.98, sx=1.02, ease="inout")
    c.key("root", 40)
    c.key("core", 0, r=0, ease="inout")
    c.key("core", 6, r=9, ease="inout3")
    c.key("core", 21, r=-372, ease="inout")
    c.key("core", 27, r=-356, ease="inout")
    c.key("core", 32, r=-360, ease="const")
    c.key("core", 33, r=0)
    for b, d in (("drip_l", 0), ("drip_r", 1)):
        c.key(b, 0, sy=1, sx=1, ease="inout")
        c.key(b, 6 + d, sy=.88, sx=1.04, ease="out")
        c.key(b, 12 + d, sy=1.42, sx=.93, ease="inout")
        c.key(b, 18 + d, sy=.86, sx=1.03, ease="inout")
        c.key(b, 24 + d, sy=1, sx=1, ease="out")
        c.key(b, 27 + d, sy=1.36, sx=.94, ease="inout")
        c.key(b, 31 + d, sy=.9, sx=1.03, ease="inout")
        c.key(b, 35 + d, sy=1.06, sx=1, ease="inout")
        c.key(b, 40 + d)
    c.key("holly", 0, r=0, y=0, sy=1, sx=1, ease="inout")
    c.key("holly", 6, r=-5, sy=.86, sx=1.08, ease="out")
    c.key("holly", 13, r=11, y=3, sy=1.1, sx=.95, ease="inout")
    c.key("holly", 19, r=-8, y=0, sy=1, sx=1, ease="inout")
    c.key("holly", 25, r=7, sy=.84, sx=1.1, ease="out")
    c.key("holly", 29, r=-9, y=2, sy=1.06, sx=.97, ease="inout")
    c.key("holly", 34, r=4, y=0, sy=1, sx=1, ease="inout")
    c.key("holly", 39, r=-1.5, ease="inout")
    c.key("holly", 43)
    c.dangle("bauble", freq=1.7, zeta=.3, gain=1.2, spin_gain=.6, limit=80, window=10)
    c.burst(FX.STAR_GOLD, R.at("core"), 8, f=13, dist=44, size=13, dur=16, spin=260)
    c.twinkle(FX.STAR_WHITE, R.offset("holly.mid", 10, 0), 16, size=14, dur=10)
    for at, ang in ((FOOT_L, 130), (FOOT_R, 50)):
        c.burst(FX.GLOW_RED, at, 5, f=25, dist=18, size=20, dur=11, angle=ang, spread=110, z="back")
        c.burst(FX.PUFF, at, 3, f=25, dist=20, size=14, dur=12, z="back", angle=180 if ang > 90 else 0, spread=70)
    flat_ring(c, FX.RING_WHITE, FEET, 25, w=110, dur=11, peak=.8)
    c.twinkle(FX.STAR_WHITE, R.offset("bauble.mid", -6, 4), 36, size=11, dur=10)
    seal(c)
    c.flash(0, 0); c.flash(14, .35, ease="inout"); c.flash(28, 0)

    # ---- multi: it squeezes in, shaking, the drips sucked up and the holly pressed; then it bursts out bigger ---------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.4 if i % 2 else -1.4) * (1 + i * .25), sx=1 - .02 * i, sy=1 - .025 * i, ease="inout")
    c.key("root", 10, x=0, sx=.9, sy=.88, ease="out3")
    c.key("root", 14, sx=1.17, sy=1.19, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    for b in ("drip_l", "drip_r"):
        c.key(b, 0, sy=1, sx=1, ease="inout"); c.key(b, 10, sy=.72, sx=1.08, ease="out")
        c.key(b, 13, sy=1.5, sx=.92, ease="inout"); c.key(b, 17, sy=.9, sx=1.03, ease="inout")
        c.key(b, 21, sy=1.06, sx=1, ease="inout"); c.key(b, 25)
    c.key("holly", 0, y=0, sy=1, sx=1, ease="inout"); c.key("holly", 10, y=-1.2, sy=.84, sx=1.08, ease="out")
    c.key("holly", 14, y=4, sy=1.12, sx=.94, r=-6, ease="inout"); c.key("holly", 19, y=0, sy=.96, sx=1.03, r=4, ease="inout")
    c.key("holly", 24)
    c.dangle("bauble", freq=1.8, zeta=.18, gain=1.3, limit=35)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 16, size=120, peak=.85, pulse=10)
    c.glow(FX.GLOW_GREEN, BALL, 2, 18, size=60, peak=.8, pulse=10)
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=124, dur=12, z="back")
    c.burst(FX.STAR_GOLD, R.at("core"), 8, f=11, dist=48, size=13, dur=14, spin=260)
    for at in (R.at("drip_l.bottom"), R.at("drip_r.bottom")):
        c.twinkle(FX.STAR_GOLD, R.offset(at, 0, 2), 13, size=12, dur=9)
    seal(c)
    c.flash(0, 0); c.flash(10, .95, ease="out"); c.flash(22, 0)

    # ---- pop: it strains and melts, then splatters into paint; the holly flies off, the bauble drops away ------------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.05, sy=.94, x=-1, ease="inout")
    c.key("root", 4, sx=.96, sy=1.05, x=1.1, ease="inout")
    c.key("root", 6, sx=1.09, sy=.9, x=-1.2, ease="inout")
    c.key("root", 8, sx=1, sy=1, x=0, ease="lin")
    for b in ("drip_l", "drip_r"):
        c.key(b, 0, sy=1, sx=1, ease="in"); c.key(b, 7, sy=1.38, sx=.94, ease="out")
    c.key("holly", 0, r=0, y=0); c.key("holly", 3, r=-5, y=.8, ease="inout"); c.key("holly", 6, r=4, y=0, ease="inout")
    c.vanish("letter", 8, dur=5, swell=1.16)
    c.vanish("drip_l", 8, dur=6, swell=1.05, x=-8, y=-14, end_s=.1)
    c.vanish("drip_r", 8, dur=6, swell=1.05, x=8, y=-14, end_s=.1)
    c.vanish("holly", 8, dur=8, swell=1.1, y=16, x=6, r=-50, end_s=.1)
    c.key("bauble", 0, r=0, y=0, s=1)
    c.key("bauble", 3, r=-4, ease="inout"); c.key("bauble", 6, r=3, ease="inout")
    c.key("bauble", 8, r=0, y=0, s=1, ease="out")
    c.key("bauble", 10, y=2, s=1.04, ease="in")
    c.key("bauble", 19, y=-30, r=34, s=.25, ease="const")
    c.key("bauble", 19, a=1, ease="const"); c.key("bauble", 20, a=0)
    c.twinkle(FX.STAR_WHITE, R.offset("bauble.mid", 0, 24), 17, size=12, dur=4)
    flare(c, FX.RAYS_WIDE, R.at("core"), 8, w=120, dur=9)
    c.burst(FX.GLOW_RED, R.at("core"), 12, f=8, dist=44, size=20, dur=13, jitter=.8, grow=(.2, 1, 0))
    c.burst(FX.GLOW_RED, R.at("core"), 8, f=8, dist=30, size=32, dur=11, jitter=.8, z="back")
    c.burst(FX.STAR_WHITE, R.at("core"), 6, f=8, dist=48, size=12, dur=13, spin=260)
    c.burst(FX.GLOW_GREEN, R.at("holly.mid"), 5, f=9, dist=22, size=18, dur=11, jitter=.6)
    c.ring(FX.RING_WHITE, R.at("core"), 8, size=110, dur=8, z="back")
    seal(c)
