"""L8, the violet cracked-ice Q. A hard, brittle thing: it lands with a clink and a dead stop that sets its icicles
shivering, glints with frost at rest while its icy tail sways, flips over like a coin in a flurry of snow for a win,
grows its icicles and frosts over cyan as a multiplier charges it, and when it goes it shatters into shards of ice."""

# box coords (0..100, y down)
TAIL_TIP = (73.0, 93.2)        # the long icicle under the tail
HOOK = (80.5, 65.0)            # the curl of the tail's hook
ICE_TIPS = [(25.6, 76.2), (35.7, 86.6), (45.1, 84.0), (56.2, 79.2), (60.5, 85.2)]
FROST = [(30.0, 40.0), (62.0, 30.0), (44.0, 60.0), (70.0, 50.0), (36.0, 22.0)]   # glints on the cracked ice


def seal(c):
    """an effect keyed to start after frame 0 stays off until then (an explicit a=0 key at 0; harmless now the
    builder hides effects before their first key itself)"""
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


def flare(c, sprite, at, f, w=90, dur=8, spin=40, peak=.9, z="back", parent=None):
    """a burst of rays: flicks open, turns a little and shrinks away"""
    b = c.fx_bone(sprite, at, w, z, parent)
    c.key(b, f, a=peak, s=.3, r=0, ease="expo_out")
    c.key(b, f + max(2, dur // 3), s=1.1, ease="inout")
    c.key(b, f + dur, s=0, r=spin, ease="lin")
    c.key(b, f + dur, a=peak)
    return b


def shiver(c, bone, f0, n, amp, step=1, decay=.7, sx=0.0):
    """a quick brittle tremble: turns left and right every `step` frames, dying away, then still"""
    for k in range(n):
        s = 1 if k % 2 == 0 else -1
        a = amp * decay ** k
        c.key(bone, f0 + k * step, r=s * a, sx=1 + s * sx * decay ** k, ease="inout")
    c.key(bone, f0 + n * step, r=0, sx=1, ease="inout")


def drift(c, sprite, at, f, dur, size=8, fall=10, sway=3, spin=120, z="front"):
    """a snowflake drifting down: pops in small, sways as it falls, shrinks away"""
    b = c.fx_bone(sprite, at, size, z)
    c.key(b, f, a=1, s=0, x=0, y=0, r=0, ease="out")
    c.key(b, f + dur // 4, s=1, x=sway * .6, ease="inout")
    c.key(b, f + dur // 2, x=-sway * .4, ease="inout")
    c.key(b, f + 3 * dur // 4, s=.9, x=sway * .5, ease="inout")
    c.key(b, f + dur, s=0, x=0, ease="in")
    c.key(b, f, y=0, r=0, ease="lin")
    c.key(b, f + dur, y=-fall, r=spin, a=1)
    return b


def animate(R):
    FX = R.FX
    BASE = R.offset("foot", 0, -1)
    CORE = R.at("core")

    # ---- land: an icy clink, a dead stop, then the icicles and tail shiver; a few flakes shaken off the cap --------
    c = R.clip("land", 24)
    c.key("root", 0, y=0, x=0, sx=1.12, sy=.84, r=-1.5, ease="out")
    c.key("root", 2, sx=.97, sy=1.04, r=.6, ease="out")
    c.key("root", 4, x=.7, sx=1.01, sy=.99, r=-.4, ease="inout")
    c.key("root", 5, x=-.6, ease="inout")
    c.key("root", 6, x=.45, sx=1, sy=1, r=.2, ease="inout")
    c.key("root", 7, x=-.3, ease="inout")
    c.key("root", 8, x=.18, r=0, ease="inout")
    c.key("root", 9, x=-.08, ease="inout")
    c.key("root", 11, x=0)
    c.key("cap", 0, y=-.8, sx=1.06, sy=.88, ease="out")
    c.key("cap", 3, y=1.2, sx=.95, sy=1.08, r=1.5, ease="inout")
    c.key("cap", 7, y=0, sx=1.02, sy=.98, r=-.8, ease="inout")
    c.key("cap", 11, sx=1, sy=1, r=0, ease="inout")
    c.key("ice_l", 0, sy=1.12, ease="out"); c.key("ice_l", 3, sy=.98, ease="inout"); c.key("ice_l", 6, sy=1.02)
    c.key("ice_l", 9, sy=1, ease="inout")
    c.key("ice_r", 0, sy=1.1, ease="out"); c.key("ice_r", 4, sy=.98, ease="inout"); c.key("ice_r", 7, sy=1.02)
    c.key("ice_r", 10, sy=1, ease="inout")
    shiver(c, "ice_l", 2, 9, 4.0, decay=.72, sx=.03)
    shiver(c, "ice_r", 3, 9, -3.6, decay=.72, sx=.03)
    c.dangle("tail", freq=2.4, zeta=.22, gain=1.4, spin_gain=.8, limit=9)
    # the clink: a hard white glint where the ice strikes, a thin ring off it
    c.twinkle(FX.STAR_WHITE, R.offset(TAIL_TIP, 0, -2), 1, size=22, dur=9, spin=60)
    c.twinkle(FX.STAR_PALE, ICE_TIPS[1], 2, size=14, dur=8, spin=-60)
    c.twinkle(FX.STAR_PALE, ICE_TIPS[4], 3, size=12, dur=8, spin=70)
    c.ring(FX.RING_WHITE, R.offset(TAIL_TIP, 0, -2), 1, size=34, dur=7, z="front", peak=.8)
    c.burst(FX.FLAKE, R.offset("cap.top", 0, 3), 4, f=1, dist=18, size=7, dur=13, angle=90, spread=150, spin=200)
    c.burst(FX.PUFF, BASE, 5, f=0, dist=24, size=13, dur=11, z="back", angle=90, spread=200)
    flat_ring(c, FX.RING_WHITE, BASE, 0, w=96, dur=9, peak=.6)
    seal(c)

    # ---- idle: frost glints come and go on the ice, a flake drifts down, the tail sways slowly, the cap breathes ----
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("cap", f, sy=1 + .025 * k, sx=1 - .01 * k, ease="inout")
    for f, r in ((0, 0), (22, 2.6), (45, 0), (67, -2.6)):
        c.key("tail", f, r=r, ease="inout")
    for f, r in ((0, 0), (30, .9), (60, -.9)):
        c.key("ice_l", f, r=r, ease="inout")
    for f, r in ((0, 0), (15, -.8), (45, .8), (75, -.4)):
        c.key("ice_r", f, r=r, ease="inout")
    for i, (at, f) in enumerate(zip(FROST, (6, 24, 41, 58, 73))):
        c.twinkle(FX.STAR_PALE if i % 2 == 0 else FX.STAR_WHITE, at, f, size=17 if i % 2 else 21, dur=14,
                  spin=80 if i % 2 else -80, peak=.95)
    c.twinkle(FX.STAR_PALE, R.offset(TAIL_TIP, 0, -3), 50, size=15, dur=12, spin=60)
    drift(c, FX.FLAKE, (14, 22), 12, 34, size=10, fall=14, sway=2.5)
    drift(c, FX.FLAKE, (88, 28), 52, 30, size=9, fall=12, sway=-2.5, spin=-120)
    seal(c)

    # ---- win: a crouch, then it leaps and flips over like a coin (sx through -1 and back), lands hard in a flurry of
    # snowflakes with its icicles rattling --------------------------------------------------------------------------
    c = R.clip("win", 50)
    c.key("root", 0, y=0, sx=1, sy=1, r=0, ease="inout")
    c.key("root", 5, sx=1.12, sy=.84, r=1.5, ease="out")
    c.key("root", 8, y=4, sx=.94, sy=1.1, r=-2, ease="out")
    c.key("root", 8, sx=.94, ease="in")                      # into edge-on slow, out of it fast: a turning coin
    c.key("root", 12, sx=0, ease="out")
    c.key("root", 16, sx=-1.03, ease="in")
    c.key("root", 20, sx=0, ease="out")
    c.key("root", 24, sx=.96, ease="out")
    c.key("root", 13, y=11, sy=1.03, r=3, ease="out")
    c.key("root", 19, y=11.5, sy=1, r=-2, ease="in")
    c.key("root", 25, y=0, sy=1.05, r=0, ease="lin")
    c.key("root", 26, sx=1.18, sy=.8, r=-1.5, ease="out")
    c.key("root", 30, y=1.2, sx=.96, sy=1.05, r=1, ease="inout")
    c.key("root", 34, y=0, sx=1.02, sy=.98, r=-.4, ease="inout")
    c.key("root", 38, sx=1, sy=1, r=0, ease="inout")
    c.key("cap", 0, y=0, sx=1, sy=1, r=0, ease="inout")
    c.key("cap", 5, y=-.8, sx=1.08, sy=.86, ease="out")
    c.key("cap", 9, y=-1, sx=1.05, sy=.9, ease="out")
    c.key("cap", 14, y=3.5, sx=.96, sy=1.07, r=3, ease="inout")
    c.key("cap", 21, y=2, sx=1, sy=1, r=-2, ease="in")
    c.key("cap", 25, y=0, r=0, ease="in")
    c.key("cap", 27, sx=1.16, sy=.78, ease="out")
    c.key("cap", 31, y=1, sx=.95, sy=1.08, ease="inout")
    c.key("cap", 35, y=0, sx=1.02, sy=.98, ease="inout")
    c.key("cap", 39, sx=1, sy=1, ease="inout")
    for bone, d in (("ice_l", 0), ("ice_r", 1)):
        c.key(bone, 0, sy=1, r=0, ease="inout")
        c.key(bone, 5 + d, sy=.97, ease="out")
        c.key(bone, 9 + d, sy=1.14, ease="out")
        c.key(bone, 15 + d, sy=1.03, ease="inout")
        c.key(bone, 22 + d, sy=1.06, ease="in")
        c.key(bone, 26 + d, sy=1.16, ease="out")
        c.key(bone, 30 + d, sy=.98, ease="inout")
        c.key(bone, 34 + d, sy=1.02, ease="inout")
        c.key(bone, 38 + d, sy=1, ease="inout")
        shiver(c, bone, 26 + d, 12, 5.5 if d == 0 else -5, decay=.8, sx=.035)
    for f, r, e in ((0, 0, "inout"), (5, 3, "out"), (9, -7, "inout"), (15, 4, "inout"), (21, -2, "in"), (25, 0, "lin"),
                    (26, 9, "out"), (29, -5, "inout"), (32, 3, "inout"), (35, -1.5, "inout"), (39, 0, "inout")):
        c.key("tail", f, r=r, ease=e)
    c.glow(FX.GLOW_CYAN, CORE, 6, 28, size=170, peak=.55, pulse=16)
    c.twinkle(FX.STAR_WHITE, CORE, 11, size=34, dur=6, spin=40)          # glints as it turns edge-on
    c.twinkle(FX.STAR_WHITE, CORE, 19, size=30, dur=6, spin=-40)
    c.burst(FX.FLAKE, CORE, 6, f=13, dist=40, size=10, dur=16, spin=220)
    c.burst(FX.FLAKE_BIG, CORE, 6, f=26, dist=44, size=14, dur=18, spin=200)
    c.burst(FX.FLAKE, R.offset("cap.top", 0, 4), 4, f=26, dist=16, size=9, dur=14, spin=220, angle=90, spread=200)
    c.burst(FX.STAR_PALE, CORE, 6, f=26, dist=44, size=12, dur=14, spin=260)
    c.burst(FX.PUFF, BASE, 6, f=25, dist=28, size=16, dur=12, z="back", angle=90, spread=200)
    flat_ring(c, FX.RING_WHITE, BASE, 25, w=110, dur=11, peak=.8)
    for k, at in enumerate(ICE_TIPS + [TAIL_TIP]):
        c.twinkle(FX.STAR_PALE, R.offset(at, 0, -2), 29 + 2 * k, size=10, dur=8, spin=70 if k % 2 else -70)
    c.flash(0, 0); c.flash(16, .35, ease="inout"); c.flash(32, 0)
    seal(c)

    # ---- multi: it shakes and frosts over (a cyan glow, a violet one behind) while its icicles grow; then the cold
    # breaks out in a ring and a burst of frost as it swells ---------------------------------------------------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.2 if i % 2 else -1.2) * (1 + i * .25), sx=1 - .015 * i, sy=1 - .02 * i, ease="inout")
    c.key("root", 10, x=0, sx=.92, sy=.9, ease="out3")
    c.key("root", 14, sx=1.16, sy=1.18, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    c.key("cap", 0, y=0, sy=1, sx=1, ease="inout"); c.key("cap", 10, y=-.8, sy=.86, sx=1.07, ease="out")
    c.key("cap", 14, y=1.5, sy=1.08, sx=.96, r=-3, ease="inout"); c.key("cap", 19, y=0, sy=.97, sx=1.02, r=1.5, ease="inout")
    c.key("cap", 24)
    for bone, d in (("ice_l", 0), ("ice_r", 1)):
        c.key(bone, 0, sy=1, ease="inout")
        c.key(bone, 10, sy=1.22, ease="inout")                   # the ice grows as the cold builds
        c.key(bone, 13 + d, sy=.94, ease="out")
        c.key(bone, 17 + d, sy=1.06, ease="inout")
        c.key(bone, 21 + d, sy=.99, ease="inout")
        c.key(bone, 25, sy=1, ease="inout")
        shiver(c, bone, 10 + d, 8, 3.5 if d == 0 else -3.2, decay=.72, sx=.03)
    c.dangle("tail", freq=2.0, zeta=.22, gain=1.4, spin_gain=.8, limit=12)
    c.glow(FX.GLOW_VIOLET, CORE, 0, 20, size=180, peak=.5, pulse=10)         # a wide halo (not a disc in the counter)
    c.glow(FX.GLOW_CYAN, CORE, 1, 18, size=120, peak=.45, pulse=10, z="front")
    for k, at in enumerate(ICE_TIPS):
        c.twinkle(FX.STAR_PALE, R.offset(at, 0, 1), 2 + int(k * 1.5), size=9, dur=7, spin=60)
    c.ring(FX.RING_WHITE, CORE, 10, size=130, dur=12, z="back")
    c.burst(FX.STAR_PALE, CORE, 8, f=10, dist=48, size=13, dur=14, spin=260)
    c.burst(FX.FLAKE, CORE, 6, f=11, dist=42, size=10, dur=14, spin=220)
    c.flash(0, 0); c.flash(10, .95, ease="out"); c.flash(22, 0)
    seal(c)

    # ---- pop: it shivers and strains with cold, then shatters: shards and flakes fly out, the cap and tail are
    # thrown off and the icicles drop, every piece shrinking away -----------------------------------------------------
    c = R.clip("pop", 24, end_rest=False)
    c.key("root", 0, x=0, sx=1, sy=1, r=0, ease="inout")
    for i, f in enumerate(range(1, 8)):
        c.key("root", f, x=(.6 if i % 2 else -.6) * (1 + i * .2), sx=1 + .01 * i, sy=1 - .008 * i, ease="inout")
    c.key("root", 8, x=0, sx=1.06, sy=.95, ease="out")
    shiver(c, "ice_l", 0, 8, 2.0, decay=1.0)
    shiver(c, "ice_r", 0, 8, -2.0, decay=1.0)
    c.key("tail", 0, r=0, ease="inout"); c.key("tail", 4, r=2, ease="inout"); c.key("tail", 7, r=-1, ease="inout")
    c.vanish("letter", 8, dur=5, swell=1.1, end_s=0)
    c.vanish("cap", 8, dur=8, swell=1.08, y=14, x=-4, r=50, end_s=.1)
    c.vanish("tail", 8, dur=8, swell=1.06, x=10, y=-8, r=-60, end_s=.1)
    c.vanish("ice_l", 9, dur=8, swell=1.04, x=-4, y=-14, r=25, end_s=.1)
    c.vanish("ice_r", 9, dur=8, swell=1.04, x=3, y=-15, r=-20, end_s=.1)
    for k, (at, f) in enumerate(zip(FROST, (1, 3, 4, 6, 7))):
        c.twinkle(FX.STAR_WHITE if k % 2 else FX.STAR_PALE, at, f, size=14, dur=5, spin=90 if k % 2 else -90)
    c.burst(FX.SHARD, CORE, 12, f=8, dist=48, size=17, dur=12, spin=420, grow=(.5, 1.0, 0.0))
    c.burst(FX.SHARD, R.at("tail.mid"), 4, f=8, dist=26, size=13, dur=11, spin=360, angle=-30, spread=160)
    c.burst(FX.SHARD, R.offset("cap.mid", 0, 2), 4, f=8, dist=28, size=12, dur=11, spin=360, angle=90, spread=180)
    c.burst(FX.FLAKE, CORE, 8, f=9, dist=46, size=11, dur=12, spin=240)
    c.burst(FX.STAR_PALE, CORE, 6, f=8, dist=36, size=12, dur=10, spin=260)
    b = c.fx_bone(FX.GLOW_WHITE, CORE, 70, "front")
    c.key(b, 8, a=.85, s=.4, ease="expo_out"); c.key(b, 10, s=1.0, ease="inout"); c.key(b, 14, a=0, s=1.2)
    c.ring(FX.RING_WHITE, CORE, 9, size=120, dur=9, z="back")
    seal(c)
