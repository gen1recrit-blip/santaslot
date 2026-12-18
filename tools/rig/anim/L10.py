"""L10, the ice-block 10 with a Santa hat on the 1. Two numerals with their own feet and a floppy hat: the 1 lands and
the 0 lands a beat after it (the hat's tip flopping), the pom-pom sways at rest with a frost glint, the 1 and the 0
hop in turn for a win (a little dance, the hat bouncing on the 1 and its tip whipping), a freezing charge for a
multiplier, and for the exit the hat flies off while the numerals shatter into ice shards."""
import math


def wave(c, bone, n, parts, step=3, ch="r", base=0.0):
    """a smooth looping sum of sines on one channel (keys every `step` frames); parts = [(amp, period), ...], each
    period dividing n, so it starts and ends at rest"""
    for f in range(0, n + 1, step):
        c.key(bone, f, ease="lin", **{ch: base + sum(a * math.sin(2 * math.pi * f / p) for a, p in parts)})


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


def hop(c, bone, f, h, lean=0.0, air=5, squash=(1.12, .86), land=(1.14, .85)):
    """a squash, a hop of height h (leaning), and a landing squash on a mover bone, starting at frame f"""
    c.key(bone, f, y=0, r=0, sx=1, sy=1, ease="out")
    c.key(bone, f + 3, sx=squash[0], sy=squash[1], ease="out")
    c.key(bone, f + 3 + air, y=h, r=lean, sx=.94, sy=1.08, ease="in")
    c.key(bone, f + 3 + 2 * air, y=0, r=0, sx=land[0], sy=land[1], ease="out")
    c.key(bone, f + 6 + 2 * air, sx=.98, sy=1.03, ease="inout")
    c.key(bone, f + 9 + 2 * air, sx=1, sy=1, ease="inout")


def animate(R):
    FX = R.FX
    FROST = [(24, 52), (34, 80), (62, 50), (80, 70), (73, 88)]
    FOOT1, FOOT0 = (29.3, 91), (68.8, 91)                          # the feet of the 1 and the 0

    # ---- land: the 1 hits (frame 0), the 0 drops in a beat later; the hat bobs and its tip flops ---------------------
    c = R.clip("land", 24)
    c.key("one_m", 0, y=0, sx=1.17, sy=.81, ease="out")
    c.key("one_m", 4, y=2.5, sx=.94, sy=1.08, ease="inout")
    c.key("one_m", 8, y=0, sx=1.04, sy=.96, ease="inout")
    c.key("one_m", 12)
    c.key("zero_m", 0, y=9, sx=.93, sy=1.09, ease="in")
    c.key("zero_m", 4, y=0, sx=1.18, sy=.8, ease="out")
    c.key("zero_m", 8, y=2, sx=.95, sy=1.07, ease="inout")
    c.key("zero_m", 12, y=0, sx=1.03, sy=.97, ease="inout")
    c.key("zero_m", 16)
    c.key("hat", 0, y=-1, sx=1.08, sy=.86, r=0, ease="out")
    c.key("hat", 5, y=3, sx=.96, sy=1.06, r=3, ease="inout")
    c.key("hat", 9, y=0, sx=1.05, sy=.94, r=-2, ease="back", back=1.8)
    c.key("hat", 14)
    c.key("tip", 0, r=16, ease="out")                              # streaming up from the fall
    c.key("tip", 5, r=-14, ease="inout")                           # flops down past rest
    c.key("tip", 10, r=7, ease="inout")
    c.key("tip", 15, r=-2.5, ease="inout")
    c.key("tip", 20)
    c.dangle("tip", freq=1.7, zeta=.2, gain=1.3, spin_gain=1.2, limit=20)
    burst(c, FX.PUFF, FOOT1, 5, f=0, dist=22, size=15, dur=11, z="back", angle=90, spread=200, rise=-3)
    burst(c, FX.PUFF, FOOT0, 5, f=4, dist=22, size=15, dur=11, z="back", angle=90, spread=200, rise=-3)
    burst(c, FX.FLAKE, R.at("zero.top"), 4, f=4, dist=20, size=9, dur=12, spin=200, angle=-90, spread=150)

    # ---- idle: the pom-pom sways on its floppy tip, the numerals breathe in turn, a frost glint now and then ---------
    c = R.clip("idle", 90)
    wave(c, "hat", 90, [(1.2, 90)])
    wave(c, "tip", 90, [(4.5, 45), (1.2, 18)])
    wave(c, "one_m", 90, [(.012, 90)], ch="sy", base=1.0)
    wave(c, "zero_m", 90, [(-.012, 90)], ch="sy", base=1.0)
    c.dangle("tip", freq=1.3, zeta=.2, gain=1.0, spin_gain=1.3, limit=10)
    twinkle(c, FX.STAR_WHITE, FROST[0], 14, size=12, dur=12, parent="one")
    twinkle(c, FX.STAR_PALE, FROST[3], 50, size=13, dur=12, parent="zero")
    twinkle(c, FX.STAR_WHITE, FROST[2], 56, size=8, dur=10, parent="zero")

    # ---- win: the 1 and the 0 hop in turn (a little dance), the hat bounces on the 1 and its tip whips --------------
    c = R.clip("win", 48)
    hop(c, "one_m", 0, 12, lean=7)                                 # the 1 hops, kicking out to the left (lands 13)
    hop(c, "zero_m", 8, 12, lean=-7)                               # the 0 answers, kicking out to the right (lands 21)
    hop(c, "one_m", 20, 7, lean=4, air=4)                          # and again, smaller (lands 31)
    hop(c, "zero_m", 28, 7, lean=-4, air=4)                        # (lands 39)
    c.key("one_m", 46); c.key("zero_m", 46)
    c.key("hat", 0, y=0, r=0, sx=1, sy=1, ease="out")
    c.key("hat", 3, y=-1, sx=1.08, sy=.88, ease="out")             # pressed down by the take-off
    c.key("hat", 8, y=0, sx=1, sy=1, ease="out")
    c.key("hat", 11, y=7, r=-8, sx=.96, sy=1.06, ease="in")         # flies on when the 1 stops rising
    c.key("hat", 15, y=0, r=-4, sx=1.1, sy=.86, ease="back", back=2.0)
    c.key("hat", 19, r=2, sx=1, sy=1, ease="inout")
    c.key("hat", 23, y=-1, r=0, sx=1.06, sy=.9, ease="out")
    c.key("hat", 27, y=0, sx=1, sy=1, ease="out")
    c.key("hat", 29, y=4, r=-6, ease="in")
    c.key("hat", 32, y=0, r=3, sx=1.07, sy=.9, ease="back")
    c.key("hat", 37)
    c.key("tip", 0, r=0, ease="inout"); c.key("tip", 6, r=-10, ease="inout"); c.key("tip", 12, r=18, ease="inout")
    c.key("tip", 17, r=-16, ease="inout"); c.key("tip", 22, r=9, ease="inout"); c.key("tip", 30, r=-6, ease="inout")
    c.key("tip", 36, r=3, ease="inout"); c.key("tip", 42)
    c.dangle("tip", freq=1.9, zeta=.18, gain=1.3, spin_gain=1.2, limit=30)
    for f, at in ((13, FOOT1), (21, FOOT0), (31, FOOT1), (39, FOOT0)):
        burst(c, FX.FLAKE, at, 4, f=f, dist=22, size=10, dur=12 if f < 35 else 7, z="back", angle=90, spread=200, spin=200)
    ring(c, FX.RING_WHITE, FOOT1, 13, size=55, dur=10, z="back")
    ring(c, FX.RING_WHITE, FOOT0, 21, size=60, dur=10, z="back")
    burst(c, FX.STAR_GOLD, R.offset("hat.top", 6, 4), 7, f=11, dist=36, size=13, dur=15, spin=240)
    burst(c, FX.STAR_WHITE, R.at("zero.mid"), 6, f=18, dist=40, size=12, dur=14, spin=240)
    twinkle(c, FX.STAR_PALE, FROST[1], 24, size=14, dur=10, parent="one")
    twinkle(c, FX.STAR_WHITE, FROST[3], 30, size=14, dur=10, parent="zero")
    twinkle(c, FX.STAR_GOLD, R.offset("tip.mid", 6, 6), 36, size=12, dur=10, parent="tip")
    c.glow(FX.GLOW_CYAN, R.at("core"), 8, 34, size=110, peak=.55, z="back")
    c.flash(0, 0); c.flash(12, .35, ease="inout"); c.flash(20, .3, ease="inout"); c.flash(32, 0)

    # ---- multi: a freezing charge (frost drawn in, the numerals shiver) and a release ------------------------------
    c = R.clip("multi", 30)
    for bone, sg in (("one_m", 1), ("zero_m", -1)):
        c.key(bone, 0, x=0, r=0, sx=1, sy=1, ease="inout")
        for i, f in enumerate(range(2, 10, 2)):
            c.key(bone, f, x=sg * (1.1 if i % 2 else -1.1) * (1 + i * .3), r=sg * (1 if i % 2 else -1) * (1 + i * .4),
                  sx=1 - .02 * i, sy=1 - .025 * i, ease="inout")
        c.key(bone, 10, x=0, r=0, sx=.92, sy=.9, ease="out3")
        c.key(bone, 14, sx=1.12, sy=1.16, ease="elastic", amp=.2, period=.3)
        c.key(bone, 26)
    c.key("hat", 0, y=0, r=0, ease="out"); c.key("hat", 10, y=-1, sy=.9, ease="out")
    c.key("hat", 15, y=8, r=-8, sy=1.05, ease="in"); c.key("hat", 20, y=0, r=3, sy=.88, sx=1.08, ease="back")
    c.key("hat", 25)
    c.dangle("tip", freq=2.0, zeta=.2, gain=1.3, spin_gain=1.4, limit=28)
    core = R.at("core")
    for i in range(9):                                             # frost crystals drawn in from round it
        th = math.radians(10 + i * 40)
        f0 = i % 4
        d = 44 + 6 * (i % 3)
        b = c.fx_bone(FX.FLAKE_BIG if i % 3 == 0 else FX.FLAKE, core, 13 if i % 3 == 0 else 10)
        hidden_until(c, b, f0)
        c.key(b, f0, a=1, x=math.cos(th) * d, y=math.sin(th) * d, s=0, r=0, ease="in")
        c.key(b, f0 + 3, s=1.0, ease="in")
        c.key(b, 10, x=0, y=0, s=.3, r=180 * (1 if i % 2 else -1), ease="const")
        c.key(b, 10, a=1, ease="const"); c.key(b, 11, a=0)
    c.glow(FX.GLOW_CYAN, core, 0, 14, size=115, peak=.8, pulse=9)
    c.glow(FX.GLOW_GOLD, core, 8, 20, size=100, peak=.7, pulse=11)
    ring(c, FX.RING_GOLD, core, 11, size=120, dur=12, z="back")
    ring(c, FX.RING_PALE, core, 12, size=95, dur=10, z="back")
    burst(c, FX.STAR_GOLD, core, 8, f=11, dist=46, size=13, dur=14, spin=260)
    burst(c, FX.FLAKE, core, 6, f=11, dist=40, size=10, dur=13, spin=200, angle=20)
    c.flash(0, 0); c.flash(10, .9, ease="out"); c.flash(22, 0)

    # ---- pop: the numerals shiver, the hat flies off and they shatter into ice shards --------------------------------
    c = R.clip("pop", 24)
    for bone, sg in (("one_m", 1), ("zero_m", -1)):
        c.key(bone, 0, x=0, sx=1, sy=1, ease="inout")
        c.key(bone, 2, x=-sg * 1.1, sx=1.04, sy=.95, ease="inout")
        c.key(bone, 4, x=sg * 1.3, sx=.96, sy=1.05, ease="inout")
        c.key(bone, 6, x=-sg * 1.3, sx=1.07, sy=.92, ease="inout")
        c.key(bone, 8, x=0, sx=1, sy=1, ease="lin")
    c.key("hat", 0, y=0, x=0, r=0, s=1, a=1, ease="inout")
    c.key("hat", 3, y=1.5, r=4, ease="inout")
    c.key("hat", 6, y=.5, r=-3, ease="in")
    c.key("hat", 8, y=0, r=0, x=0, s=1, ease="out")
    c.key("hat", 11, y=16, x=-6, r=22, s=1.06, ease="inout")
    c.key("hat", 18, y=34, x=-14, r=75, s=0, ease="const")
    c.key("hat", 18, a=1, ease="const"); c.key("hat", 19, a=0)
    c.dangle("tip", freq=2.2, zeta=.2, gain=1.4, spin_gain=1.3, limit=40)
    c.vanish("one", 8, dur=5, swell=1.15)
    c.vanish("zero", 9, dur=5, swell=1.15)
    burst(c, FX.SHARD, R.at("one.mid"), 10, f=8, dist=42, size=22, dur=12, spin=320, jitter=.7)
    burst(c, FX.SHARD, R.offset("one.mid", 0, 18), 5, f=9, dist=30, size=17, dur=11, spin=320, jitter=.7, z="back")
    burst(c, FX.SHARD, R.at("zero.mid"), 11, f=9, dist=44, size=23, dur=12, spin=320, jitter=.7)
    burst(c, FX.SHARD, R.offset("zero.mid", 0, 18), 5, f=10, dist=30, size=17, dur=10, spin=320, jitter=.7, z="back")
    burst(c, FX.FLAKE_BIG, R.at("core"), 6, f=8, dist=48, size=14, dur=12, spin=200)
    burst(c, FX.FLAKE, R.at("core"), 8, f=9, dist=40, size=10, dur=12, spin=260)
    burst(c, FX.STAR_PALE, R.at("core"), 6, f=8, dist=30, size=14, dur=10, spin=200, z="back")
    ring(c, FX.RING_WHITE, R.at("core"), 8, size=120, dur=9, z="back")
    c.glow(FX.GLOW_CYAN, R.at("core"), 4, 14, size=110, peak=.8, pulse=8)
    c.flash(0, 0); c.flash(7, .5, ease="out"); c.flash(10, 0)
