"""The Wild (W): the gold letters W I L D in a gold box wrapped in a string of Christmas lights. The FS/XFS family (the
letters live in the box and jump out of it), with its own character: a marquee. The lights run round the box, the
letters ripple like a stadium wave (W first, D last), each letter has its own trick when it leaps out (W spins, I
flips like a coin, L twirls the other way, D tumbles forward), and when it goes its bulbs pop one after another
while the letters scatter. Gold and lights where the FS is candy and the XFS is ice."""

# the bulbs on the frame (box coords, 0..100), clockwise from the top left, and the glow each one shines with
BULBS = [((25.6, 24.4), "GLOW_RED"), ((49.3, 20.7), "GLOW_GREEN"), ((73.0, 23.4), "GLOW_CYAN"),
         ((85.0, 42.2), "GLOW_RED"), ((83.8, 67.4), "GLOW_YELLOW"), ((75.0, 87.9), "GLOW_VIOLET"),
         ((48.0, 91.3), "GLOW_CYAN"), ((24.4, 87.6), "GLOW_GREEN"), ((15.4, 68.6), "GLOW_VIOLET"),
         ((14.6, 43.0), "GLOW_YELLOW")]
SPARK = {"GLOW_RED": "STAR_WHITE", "GLOW_GREEN": "STAR_WHITE", "GLOW_CYAN": "STAR_PALE", "GLOW_YELLOW": "STAR_GOLD",
         "GLOW_VIOLET": "STAR_PALE"}
LETTERS = ("W", "I", "L", "D")


def bulb(c, R, i, size=20):
    """a glow bone on bulb i, riding the box, drawn just above it (under the cap and the letters)"""
    at, spr = BULBS[i]
    return c.fx_bone(getattr(R.FX, spr), at, size, z="box", parent="box")


def blink(c, b, f, peak=.9, up=2, dur=8, s0=.6, s1=1.1):
    """one pulse of a bulb: lights fast, fades slower"""
    c.key(b, f, a=0, s=s0, ease="out")
    c.key(b, f + up, a=peak, s=s1, ease="inout")
    c.key(b, f + dur, a=0, s=.8 * s1, ease="inout")


def implode(c, bone, f, dur=6, swell=1.12, rise=0.0, ease="in3"):
    """an exit for the box (its pivot is at its foot): it swells and shrinks to nothing about its own middle, `rise`
    units above the pivot, and is gone (a = 0) the frame after; never a see-through ghost"""
    c.key(bone, 0, a=1)
    c.key(bone, f, s=1, y=0, ease="out")
    c.key(bone, f + 1, s=swell, y=(1 - swell) * rise, ease=ease)
    c.key(bone, f + dur, s=0, y=rise, ease="const")
    c.key(bone, f + dur, a=1, ease="const")
    c.key(bone, f + dur + 1, a=0)


def hop(c, foot, f, up, top, land, h, x=0.0, squash=(1.14, .84), stretch=(.9, 1.15)):
    """a letter's leap out of the box on its foot bone: a crouch at f, takeoff at up, the top of the leap at top
    (h units up), back in at land with a squash and a settle"""
    c.key(foot, f, y=0, x=0, sx=1, sy=1, ease="inout")
    c.key(foot, up - 2, y=-1.6, sx=squash[0], sy=squash[1], ease="out")
    c.key(foot, up, y=h * .3, sx=stretch[0], sy=stretch[1], ease="out")
    c.key(foot, up + 3, sx=1, sy=1, ease="inout")
    c.key(foot, up, y=h * .3, ease="out"); c.key(foot, top, y=h, x=x, ease="in")
    c.key(foot, land, y=0, x=0, ease="const")
    c.key(foot, land - 2, sx=.95, sy=1.08, ease="inout")
    c.key(foot, land, sx=.95, sy=1.08, ease="const")
    c.key(foot, land + 1, sx=squash[0], sy=squash[1], ease="out")
    c.key(foot, land + 4, sx=.97, sy=1.04, ease="inout")
    c.key(foot, land + 8, sx=1, sy=1)


def animate(R):
    FX = R.FX
    N = len(BULBS)
    BOX_IN = R.offset("box.mid", 0, -4)          # inside the box, behind the letters
    TOP = R.offset("cap.mid", 0, -2)
    FOOT = R.offset("foot", 0, -3)

    # ---- land: the box thumps down (frame 0 is the hit), the cap hops, the letters bounce up in a ripple W..D and
    # drop back in, the lights flash on round the box ------------------------------------------------------------------
    c = R.clip("land", 24)
    c.key("box", 0, sx=1.15, sy=.82, ease="out")
    c.key("box", 4, sx=.95, sy=1.05, ease="inout")
    c.key("box", 8, sx=1.02, sy=.985, ease="inout")
    c.key("box", 12, sx=1, sy=1, ease="out")
    c.key("box", 14, sx=1.03, sy=.965, ease="inout")         # the letters drop back in
    c.key("box", 17, sx=.995, sy=1.005, ease="inout")
    c.key("box", 21)
    c.key("cap", 0, y=-1.5, sy=.85, ease="out")
    c.key("cap", 4, y=5, sy=1.08, ease="in")
    c.key("cap", 8, y=0, sy=1, ease="const")
    c.key("cap", 9, sy=.88, sx=1.05, ease="out")
    c.key("cap", 13, sy=1.02, sx=.99, ease="inout")
    c.key("cap", 16)
    for i, L in enumerate(LETTERS):
        foot, d = L + "_foot", i * 1.5
        f0 = round(d)
        c.key(foot, 0, y=-2.2, sx=1.12, sy=.82, ease="out")
        c.key(foot, f0 + 3, y=4, sx=.92, sy=1.12, ease="out")
        c.key(foot, f0 + 7, y=9 - i * .8, sx=1, sy=1, ease="in")
        c.key(foot, f0 + 11, y=0, sx=.96, sy=1.06, ease="const")
        c.key(foot, f0 + 12, y=0, sx=1.12, sy=.86, ease="out")
        c.key(foot, f0 + 15, sx=.98, sy=1.03, ease="inout")
        c.key(foot, min(f0 + 18, 22))
        c.key(L, 0, r=0, ease="inout"); c.key(L, f0 + 5, r=(4 if i % 2 else -4), ease="inout")
        c.key(L, f0 + 10, r=(-2 if i % 2 else 2), ease="inout"); c.key(L, min(f0 + 15, 22))
    for i in range(N):
        blink(c, bulb(c, R, i, size=19), 1 + i, peak=.85, dur=7)
    c.burst(FX.PUFF, FOOT, 7, f=0, dist=28, size=17, dur=13, z="back", angle=90, spread=220, rise=-3)
    c.burst(FX.FLAKE, TOP, 5, f=2, dist=24, size=9, dur=13, spin=200, angle=90, spread=160)
    c.twinkle(FX.STAR_GOLD, R.offset("W.top", 4, 6), 13, size=12, dur=9)
    c.twinkle(FX.STAR_WHITE, R.offset("D.top", -4, 6), 17, size=12, dur=9)

    # ---- idle: the lights chase round the box (one bulb after another, the whole ring once a loop), the letters bob
    # in a slow wave W..D twice, the box breathes, a gold glint runs over a letter --------------------------------------
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("box", f, sy=1 + .012 * k, sx=1 - .006 * k, ease="inout")
    c.key("cap", 0, sy=1, ease="inout"); c.key("cap", 30, sy=1.03, ease="inout"); c.key("cap", 60, sy=1, ease="inout")
    for i, L in enumerate(LETTERS):
        foot = L + "_foot"
        for wave in (0, 45):
            f = wave + 4 + i * 5
            c.key(foot, f, y=0, sy=1, ease="inout")
            c.key(foot, f + 6, y=1.8, sy=1.02, ease="inout")
            c.key(foot, f + 13, y=0, sy=1, ease="inout")
        c.key(L, 0, r=0, ease="inout"); c.key(L, 10 + i * 5, r=(1.5 if i % 2 else -1.5), ease="inout")
        c.key(L, 22 + i * 5, r=0, ease="inout")
    for i in range(N):
        blink(c, bulb(c, R, i, size=19), i * 9, peak=.8, up=3, dur=12)
    c.twinkle(FX.STAR_WHITE, R.offset("L.mid", 2, -4), 34, size=11, dur=11)
    c.twinkle(FX.STAR_GOLD, R.offset("W.mid", -4, -2), 76, size=11, dur=11)

    # ---- win: the letters leap out of the box one after another, each with its own trick (W spins, I flips like a
    # coin, L twirls the other way, D tumbles forward), dropping back in as the box catches them; every bulb blazes,
    # gold stars and rays pour out of the box -------------------------------------------------------------------------
    c = R.clip("win", 48)
    c.key("box", 0, sx=1, sy=1, ease="inout")
    c.key("box", 4, sx=1.07, sy=.91, ease="out")
    c.key("box", 7, sx=.95, sy=1.06, ease="inout")
    c.key("box", 11, sx=1.02, sy=.98, ease="inout")
    for k, f in enumerate((20, 23, 26, 29)):                 # it catches each letter
        c.key("box", f, sx=1, sy=1, ease="out")
        c.key("box", f + 1, sx=1.06 + .01 * k, sy=.92 - .01 * k, ease="inout")
    c.key("box", 33, sx=.97, sy=1.035, ease="inout")
    c.key("box", 37, sx=1.01, sy=.99, ease="inout")
    c.key("box", 41)
    for f, r in ((4, 0), (6, -2.4), (8, 2.4), (10, -1.6), (12, 1), (14, 0), (30, 0), (32, 1.2), (34, -.8), (36, 0)):
        c.key("box", f, r=r, ease="inout")
    c.key("cap", 0, y=0, ease="inout"); c.key("cap", 5, y=-1, sy=.9, ease="out"); c.key("cap", 8, y=4.5, sy=1.06, ease="in")
    c.key("cap", 12, y=0, sy=1, ease="const"); c.key("cap", 13, sy=.9, sx=1.04, ease="out"); c.key("cap", 17, sy=1, sx=1)
    TRICK = {"W": dict(r=360), "I": dict(sx=-1), "L": dict(r=-360), "D": dict(r=360, flip=True)}
    for i, L in enumerate(LETTERS):
        foot = L + "_foot"
        up, land = 6 + i * 3, 20 + i * 3
        top = (up + land) // 2 + 1
        hop(c, foot, 0, up, top, land, h=24 - i * 1.5, x=(-3, -1, 1, 3)[i])
        t = TRICK[L]
        c.key(L, 0, r=0, sx=1, ease="inout")
        if "sx" in t:   # a coin flip: it turns edge-on and over, twice
            c.key(L, up, sx=1, ease="inout"); c.key(L, up + (land - up) // 4, sx=-1, ease="inout")
            c.key(L, up + (land - up) // 2, sx=1, ease="inout"); c.key(L, up + 3 * (land - up) // 4, sx=-1, ease="inout")
            c.key(L, land - 1, sx=1, ease="inout")
            c.key(L, land + 2, r=3, ease="inout"); c.key(L, land + 6, r=-2, ease="inout"); c.key(L, land + 10, r=0)
        else:
            c.key(L, up - 2, r=(-6 if t["r"] > 0 else 6), ease="out")
            c.key(L, up + 1, r=0, ease="inout")
            c.key(L, land - 2, r=t["r"], ease="const")
            c.key(L, land - 1, r=0, ease="inout")
            c.key(L, land + 2, r=(-4 if t["r"] > 0 else 4), ease="inout"); c.key(L, land + 6, r=2, ease="inout")
            c.key(L, land + 10, r=0)
    for i in range(N):   # every bulb blazes, twice round
        b = bulb(c, R, i, size=26)
        blink(c, b, 4 + i, peak=1.0, up=2, dur=10, s1=1.25)
        blink(c, b, 20 + i, peak=1.0, up=2, dur=11, s1=1.3)
    c.glow(FX.GLOW_GOLD, BOX_IN, 4, 26, size=96, peak=.7, pulse=12)
    c.burst(FX.STAR_GOLD, BOX_IN, 5, f=7, dist=48, size=16, dur=16, z="box", angle=90, spread=150, spin=300)
    c.burst(FX.STAR_GOLD, BOX_IN, 5, f=13, dist=50, size=14, dur=16, z="box", angle=90, spread=150, spin=300)
    c.burst(FX.STAR_WHITE, R.offset("I.mid", 0, -26), 6, f=16, dist=24, size=12, dur=12, spin=240)
    c.burst(FX.STAR_GOLD, R.offset("D.mid", 0, -24), 6, f=21, dist=24, size=12, dur=12, spin=240)
    rays = c.fx_bone(FX.RAYS_GOLD, R.at("core"), 120, "back")
    c.key(rays, 8, a=0, s=.5, r=0, ease="out"); c.key(rays, 14, a=.85, s=1, ease="inout")
    c.key(rays, 30, a=.85, ease="inout"); c.key(rays, 38, a=0, s=.9, r=60, ease="lin")
    c.key(rays, 14, r=15, ease="lin")
    c.ring(FX.RING_GOLD, FOOT, 30, size=90, dur=10, z="back")
    c.burst(FX.PUFF, FOOT, 6, f=30, dist=24, size=15, dur=11, z="back", angle=90, spread=210)
    c.flash(0, 0); c.flash(14, .4, ease="inout"); c.flash(32, 0)

    # ---- multi: the box shakes while the bulbs light one by one and the letters huddle down into it, then it all
    # springs: the letters pop up together, every bulb flares, a gold ring and stars ------------------------------------
    c = R.clip("multi", 30)
    c.key("box", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(1, 11)):
        c.key("box", f, x=(1.2 if i % 2 else -1.2) * (1 + i * .12), sx=1 + .006 * i, sy=1 - .009 * i, ease="inout")
    c.key("box", 11, x=0, sx=1.06, sy=.9, ease="out3")
    c.key("box", 15, sx=1.12, sy=1.13, ease="inout")
    c.key("box", 19, sx=.97, sy=.965, ease="inout")
    c.key("box", 23, sx=1.01, sy=1.012, ease="inout")
    c.key("box", 27)
    c.key("cap", 0, y=0, ease="inout"); c.key("cap", 11, y=-1.2, sy=.9, ease="out"); c.key("cap", 15, y=4, sy=1.05, ease="in")
    c.key("cap", 19, y=0, sy=1, ease="const"); c.key("cap", 20, sy=.92, ease="out"); c.key("cap", 24, sy=1)
    for i, L in enumerate(LETTERS):
        foot, sgn = L + "_foot", (-1, -.4, .4, 1)[i]
        c.key(foot, 0, x=0, y=0, sx=1, sy=1, ease="inout")
        c.key(foot, 10, x=-1.4 * sgn, y=-2.4, sx=1.1, sy=.82, ease="out")
        c.key(foot, 14 + i % 2, x=3 * sgn, y=9, sx=.94, sy=1.1, ease="in")
        c.key(foot, 19 + i % 2, x=1 * sgn, y=0, sx=.96, sy=1.05, ease="const")
        c.key(foot, 20 + i % 2, x=.5 * sgn, y=0, sx=1.1, sy=.88, ease="out")
        c.key(foot, 24 + i % 2, x=0, sx=.98, sy=1.02, ease="inout")
        c.key(foot, 28)
        c.key(L, 0, r=0, ease="inout"); c.key(L, 10, r=3 * sgn, ease="out")
        c.key(L, 15, r=-10 * sgn, ease="inout"); c.key(L, 21, r=3 * sgn, ease="inout"); c.key(L, 26)
    for i in range(N):
        b = bulb(c, R, i, size=24)
        c.key(b, 0, a=0, s=.5, ease="out")
        c.key(b, 1 + i, a=0, s=.5, ease="out")
        c.key(b, 2 + i, a=.75, s=.9, ease="inout")
        c.key(b, 11, a=.8, s=1, ease="out")
        c.key(b, 13, a=1, s=1.6, ease="inout")
        c.key(b, 21, a=0, s=1.1)
        c.burst(getattr(FX, SPARK[BULBS[i][1]]), BULBS[i][0], 2, f=12, dist=12, size=8, dur=9, spin=200, jitter=.5)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 18, size=110, peak=.85, pulse=11)
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=176, dur=13, z="back", peak=1.0)
    c.burst(FX.STAR_GOLD, R.at("core"), 8, f=11, dist=46, size=13, dur=14, spin=260)
    c.flash(0, 0); c.flash(11, .92, ease="out"); c.flash(22, 0)

    # ---- pop: it strains and rattles while the bulbs flicker, then the bulbs pop one after another round the box, the
    # letters scatter spinning and shrink away, the cap flies up, the box shrinks to nothing --------------------------
    c = R.clip("pop", 24)
    c.key("box", 0, sx=1, sy=1, x=0, r=0, ease="inout")
    c.key("box", 1, sx=1.04, sy=.95, x=-1.2, r=1.5, ease="inout")
    c.key("box", 3, sx=.95, sy=1.06, x=1.5, r=-2, ease="inout")
    c.key("box", 5, sx=1.07, sy=.92, x=-1.6, r=2, ease="inout")
    c.key("box", 7, sx=.96, sy=1.05, x=1.2, r=-1.4, ease="inout")
    c.key("box", 8, sx=1, sy=1, x=0, r=0, ease="lin")
    for i, L in enumerate(LETTERS):
        foot, sgn = L + "_foot", (-1, -.4, .4, 1)[i]
        c.key(foot, 0, y=0, sx=1, sy=1, ease="inout")
        c.key(foot, 3, y=-1.2, sx=1.06, sy=.9, ease="inout")
        c.key(foot, 6, y=1.4, sx=.96, sy=1.06, ease="inout")
        c.key(foot, 8, y=0, sx=1, sy=1, ease="lin")
        c.key(L, 0, r=0, ease="inout"); c.key(L, 2 + i % 2, r=-3 * sgn, ease="inout")
        c.key(L, 5, r=3 * sgn, ease="inout"); c.key(L, 7, r=-2 * sgn, ease="inout")
        c.vanish(L, 8 + i % 2, dur=8, swell=1.14, x=(-20, -8, 8, 20)[i], y=(14, 22, 21, 13)[i],
                 r=(90, -60, 60, -90)[i], ease="in")
    c.vanish("cap", 8, dur=7, swell=1.08, y=14, r=-20)
    implode(c, "box", 9, dur=6, swell=1.12, rise=40)
    for i in range(N):   # flicker, then each bulb pops in sparks, round the box
        b = bulb(c, R, i, size=22)
        c.key(b, 0, a=0, s=.7, ease="const")
        c.key(b, 2 + i % 3, a=.7, s=.9, ease="const")
        c.key(b, 4 + i % 3, a=.1, ease="const")
        c.key(b, 5 + i % 2, a=.8, s=1, ease="out")
        c.key(b, 8 + i // 3, a=1, s=1.7, ease="in")
        c.key(b, 10 + i // 3, a=1, s=0, ease="const")
        c.key(b, 11 + i // 3, a=0)
        c.burst(getattr(FX, SPARK[BULBS[i][1]]), BULBS[i][0], 3, f=9 + i // 3, dist=16, size=9, dur=8, spin=220, jitter=.5)
    c.burst(FX.STAR_GOLD, R.at("core"), 10, f=9, dist=40, size=13, dur=11, spin=280)
    c.ring(FX.RING_GOLD, R.at("core"), 9, size=124, dur=9, z="back")
    c.burst(FX.FLAKE, TOP, 5, f=9, dist=22, size=9, dur=11, spin=200, rise=-10)
    for i, (dx, dy) in enumerate(((-20, -12), (18, -18), (-12, 16), (20, 12), (0, -2))):
        c.twinkle(FX.STAR_WHITE if i % 2 else FX.STAR_GOLD, R.offset("core", dx, dy), 10 + i, size=13, dur=7)
    c.flash(0, 0); c.flash(9, .5, ease="out"); c.flash(17, 0)
