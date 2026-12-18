"""The Frost Scatter (XFS). An ice box with a snow cap and a row of icicles, and three ice letters living in it. Where
the Jolly Scatter is bouncy and sugary, this one is crisp and cold: hard stops (expo and circ eases that brake dead),
clinks instead of thumps, shivers instead of wobbles, a coin-flip glint instead of a hop. The box clinks, shivers and
breathes on its own bone (its cap jolts and settles, its icicles twang); X, F and S pop out of it in turn, burst up
in a fan and spin, and drop back in with a clink."""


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


def shiver(c, bone, f0, f1, a0, a1, turn=0.0, lift=0.0):
    """a cold shiver: the bone jitters side to side every frame from f0 to f1, its size going from a0 to a1 (rig
    units), turning against it by `turn` degrees per unit, and comes to rest at f1 on a hard stop"""
    n = max(1, f1 - f0 - 1)
    for i, f in enumerate(range(f0, f1)):
        k = a0 + (a1 - a0) * i / n
        s = 1 if i % 2 == 0 else -1
        ch = dict(x=s * k)
        if turn:
            ch["r"] = -s * k * turn
        if lift:
            ch["y"] = lift * k
        c.key(bone, f, ease="inout", **ch)
    c.key(bone, f1, ease="out", **{k: 0 for k in (("x", "r", "y") if lift else ("x", "r") if turn else ("x",))})


def pop_up(c, foot, part, f, h, lean=0.0, hang=2, fall=3, settle=3):
    """a letter pops out of the box on a hard stop, hangs a breath, drops back in and lands with a clink:
    squashed at f (the push), up h at f + 3, falling from f + 3 + hang, down on f + 3 + hang + fall"""
    up, top = f + 3, f + 3 + hang
    down = top + fall
    c.key(foot, f, y=-1.4, sx=1.07, sy=.88, ease="out3")
    c.key(foot, up, y=h, sx=.97, sy=1.07, ease="inout")
    c.key(foot, top, y=h * 1.06, sx=1, sy=1, ease="in")
    c.key(foot, down, y=0, sx=.97, sy=1.05, ease="const")
    c.key(foot, down + 1, y=0, sx=1.07, sy=.9, ease="expo_out")
    c.key(foot, down + 1 + settle)
    c.key(part, f, r=0, ease="expo_out")
    c.key(part, up, r=lean, ease="inout")
    c.key(part, down, r=-lean * .3, ease="expo_out")
    c.key(part, down + 2, r=0)
    return down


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
    LET = (("X_foot", "X", 1), ("F_foot", "F", 0), ("S_foot", "S", -1))
    INSIDE = R.offset("box.mid", 0, -4)          # inside the box, behind the letters
    STAR_X, STAR_F, STAR_S = (18.2, 42.8), (47.0, 37.4), (81.6, 38.4)     # the sparkles drawn on the letters
    STAR_S2, FLAKE_BOX = (80.8, 59.6), (29.4, 29.0)                     # S's lower one; the box's snowflake

    # ---- land: the ice box hits with a hard clink and a shiver (frame 0 is the hit); X, F, S pop up in turn --------
    c = R.clip("land", 24)
    c.key("box", 0, sx=1.06, sy=.9, ease="circ_out")
    c.key("box", 2, sx=.98, sy=1.025, ease="out")
    c.key("box", 4, sx=1, sy=1, ease="out")
    for f in (10, 13, 16):                                          # each letter's clink back in
        c.key("box", f, sx=1, sy=1, ease="expo_out")
        c.key("box", f + 1, sx=1.025, sy=.965, ease="out")
        c.key("box", f + 3, sx=1, sy=1, ease="out")
    shiver(c, "box", 3, 11, 1.2, .25, turn=1.1)
    c.key("icicles", 0, sy=1.13, ease="expo_out"); c.key("icicles", 2, sy=.92, ease="inout")
    c.key("icicles", 4, sy=1.05, ease="inout"); c.key("icicles", 6, sy=.97, ease="inout")
    c.key("icicles", 8, sy=1.015, ease="inout"); c.key("icicles", 10, sy=1, ease="out")
    c.key("cap", 0, y=0, sx=1.06, sy=.84, ease="out")
    c.key("cap", 3, y=3.5, sx=.98, sy=1.05, ease="in")
    c.key("cap", 6, y=0, sx=1.06, sy=.88, ease="expo_out")
    c.key("cap", 9)
    for foot, part, _ in LET:                                        # all three ride the hit down
        c.key(foot, 0, y=-1.8, sx=1.06, sy=.88, ease="out")
    pop_up(c, "X_foot", "X", 2, 8, lean=5)
    pop_up(c, "F_foot", "F", 5, 8, lean=-3)
    pop_up(c, "S_foot", "S", 8, 8, lean=-5)
    c.ring(FX.RING_WHITE, R.offset("foot", 0, -10), 0, size=96, dur=9, z="back")
    c.burst(FX.FLAKE, R.offset("foot", 0, -6), 6, f=0, dist=28, size=11, dur=13, z="back", angle=90, spread=220, spin=200)
    c.burst(FX.SHARD, R.offset("icicles.mid", 0, 6), 4, f=1, dist=16, size=11, dur=10, angle=-90, spread=160, spin=260)
    for f, part in ((10, "X"), (13, "F"), (16, "S")):
        c.twinkle(FX.STAR_PALE, R.offset(part + ".bottom", 6, -5), f, size=12, dur=8, spin=120)
    hold_fx(c)

    # ---- idle: a slow cold breath of the box, the letters bob in turn, frost sparkles on the ice --------------------
    c = R.clip("idle", 90)
    c.key("box", 0, sx=1, sy=1, ease="inout"); c.key("box", 45, sx=.994, sy=1.013, ease="inout")
    c.key("cap", 0, sx=1, sy=1, ease="inout"); c.key("cap", 52, sx=.99, sy=1.03, ease="inout")
    c.key("icicles", 0, sy=1, ease="inout"); c.key("icicles", 48, sy=1.02, ease="inout")
    for i, (foot, part, sgn) in enumerate(LET):
        f = 4 + 16 * i
        c.key(foot, 0, y=0, ease="inout")
        c.key(foot, f, y=0, ease="circ_out")
        c.key(foot, f + 6, y=2.3, ease="inout")
        c.key(foot, f + 12, y=2.1, ease="in")
        c.key(foot, f + 17, y=0, ease="out")
        c.key(part, 0, r=0, ease="inout"); c.key(part, f, r=0, ease="circ_out")
        c.key(part, f + 6, r=1.6 * (sgn or 1), ease="inout"); c.key(part, f + 17, r=0, ease="inout")
    shiver(c, "box", 72, 79, .35, .1, turn=.8)                      # a little cold shudder
    c.twinkle(FX.STAR_PALE, STAR_X, 12, size=12, dur=12, parent="X")
    c.twinkle(FX.STAR_PALE, STAR_F, 28, size=11, dur=12, parent="F")
    c.twinkle(FX.STAR_PALE, STAR_S, 44, size=12, dur=12, parent="S")
    c.twinkle(FX.STAR_WHITE, FLAKE_BOX, 64, size=10, dur=12, parent="box")
    hold_fx(c)

    # ---- win: the letters burst up out of the box in a fan and spin, frost, flakes and shards fly, they drop back in -
    c = R.clip("win", 48)
    # the box: braces, kicks as they burst out, shivers, clinks three times as they drop back in
    c.key("box", 0, sx=1, sy=1, ease="inout")
    c.key("box", 5, sx=1.045, sy=.93, ease="expo_out")
    c.key("box", 7, sx=.96, sy=1.07, ease="out")
    c.key("box", 10, sx=1.01, sy=.985, ease="inout")
    c.key("box", 13, sx=1, sy=1, ease="inout")
    c.key("box", 21, sx=1, sy=1, ease="expo_out")                 # clink, clink, CLINK as X, F, S drop in
    c.key("box", 22, sx=1.03, sy=.955, ease="expo_out")
    c.key("box", 23, sx=1.01, sy=.985, ease="expo_out")
    c.key("box", 24, sx=1.05, sy=.925, ease="expo_out")
    c.key("box", 27, sx=.99, sy=1.012, ease="out")
    c.key("box", 30)
    shiver(c, "box", 7, 14, 1.1, .3, turn=1.3)
    shiver(c, "box", 24, 31, 1.0, .2, turn=1.1)
    c.key("icicles", 0, sy=1, ease="inout"); c.key("icicles", 5, sy=.95, ease="expo_out")
    c.key("icicles", 7, sy=1.12, ease="inout"); c.key("icicles", 9, sy=.94, ease="inout")
    c.key("icicles", 11, sy=1.04, ease="inout"); c.key("icicles", 13, sy=1, ease="inout")
    c.key("icicles", 24, sy=1.1, ease="inout"); c.key("icicles", 26, sy=.95, ease="inout")
    c.key("icicles", 28, sy=1.02, ease="inout"); c.key("icicles", 30, sy=1, ease="inout")
    c.key("cap", 0, y=0, r=0, sx=1, sy=1, ease="inout")
    c.key("cap", 5, sx=1.05, sy=.9, ease="expo_out")
    c.key("cap", 7, y=4.5, r=-3, sx=.97, sy=1.06, ease="out")
    c.key("cap", 11, y=5, r=-3.5, sx=1, sy=1, ease="in")
    c.key("cap", 15, y=0, r=0, sx=1, sy=1, ease="const")
    c.key("cap", 16, sx=1.07, sy=.86, ease="expo_out")
    c.key("cap", 19, sx=.99, sy=1.02, ease="out")
    c.key("cap", 22)
    # the letters: brace, burst up fanned out, spin (X one way, S the other, F flips like a coin), hang, drop in
    for i, (foot, part, sgn) in enumerate(LET):
        go = 5 + i                   # the burst
        top = go + 7                 # the top of it
        drop = top + 4               # falls from here
        down = 21 + i                # back in
        h = 30 if sgn == 0 else 26
        c.key(foot, 0, x=0, y=0, sx=1, sy=1, ease="inout")
        c.key(foot, go, x=0, y=-2, sx=1.07, sy=.87, ease="out3")
        c.key(foot, go + 2, sx=.9, sy=1.18, ease="out")
        c.key(foot, go + 6, sx=1, sy=1, ease="inout")
        c.key(foot, top, x=-9 * sgn, y=h, ease="inout")
        c.key(foot, drop, x=-9.6 * sgn, y=h + 1.6, ease="in3")
        c.key(foot, down - 1, sx=.97, sy=1.06, ease="inout")
        c.key(foot, down, x=0, y=0, sx=.97, sy=1.06, ease="const")
        c.key(foot, down + 1, sx=1.08, sy=.88, ease="expo_out")
        c.key(foot, down + 4, sx=.99, sy=1.01, ease="out")
        c.key(foot, down + 7)
        c.key(part, 0, r=0, ease="inout")
        c.key(part, go, r=6 * sgn, ease="inout")
        if sgn:
            c.key(part, go + 2, r=6 * sgn, ease="out")
            c.key(part, go + 12, r=6 * sgn + 360 * sgn, ease="const")
            c.key(part, go + 13, r=6 * sgn, ease="inout")
        else:
            c.key(part, go + 2, sx=1, ease="inout")          # one turn round its upright, glinting edge-on
            c.key(part, go + 6, sx=-1, ease="inout")
            c.key(part, go + 10, sx=1, ease="inout")
        c.key(part, down, r=0, ease="expo_out")
        c.key(part, down + 2, r=-2.5 * (sgn or 1), ease="inout")
        c.key(part, down + 5, r=0)
    c.glow(FX.GLOW_CYAN, R.at("core"), 3, 22, size=130, peak=.7, pulse=9)
    c.ring(FX.RING_WHITE, R.at("core"), 6, size=176, dur=11, z="back")
    c.burst(FX.SHARD, INSIDE, 7, f=6, dist=48, size=17, dur=16, z="cap", angle=90, spread=150, spin=300)
    c.burst(FX.FLAKE, R.offset("core", 0, -12), 6, f=7, dist=50, size=13, dur=16, angle=90, spread=200, spin=240)
    c.burst(FX.FLAKE_BIG, R.offset("core", 0, -6), 3, f=9, dist=40, size=16, dur=15, angle=90, spread=160, spin=200)
    c.burst(FX.STAR_PALE, R.offset("F.mid", 0, -30), 6, f=13, dist=30, size=13, dur=12, spin=180)
    c.burst(FX.FLAKE, R.offset("foot", 0, -8), 5, f=22, dist=26, size=10, dur=12, z="back", angle=90, spread=220)
    for f, part in ((21, "X"), (22, "F"), (23, "S")):
        c.twinkle(FX.STAR_PALE, R.offset(part + ".bottom", -5, -6), f, size=13, dur=8, spin=120)
    for f in (10, 14):                                              # F's glint as it turns edge-on
        c.twinkle(FX.STAR_WHITE, R.at("F.mid"), f - 2, size=18, dur=6, spin=90, parent="F_foot")
    hold_fx(c)

    # ---- multi: a freezing charge (the box shudders harder and harder, frost glows cyan), then it lets go ----------
    c = R.clip("multi", 30)
    shiver(c, "box", 1, 11, .3, 1.6, turn=1.1)
    c.key("box", 0, sx=1, sy=1, ease="inout")
    c.key("box", 10, sx=1.03, sy=.95, ease="circ_out")
    c.key("box", 12, sx=1.1, sy=1.1, ease="out")
    c.key("box", 16, sx=.97, sy=.97, ease="inout")
    c.key("box", 20, sx=1.01, sy=1.01, ease="inout")
    c.key("box", 24)
    c.key("icicles", 0, sy=1, ease="inout"); c.key("icicles", 10, sy=1.05, ease="expo_out")
    c.key("icicles", 12, sy=.93, ease="inout"); c.key("icicles", 14, sy=1.04, ease="inout"); c.key("icicles", 17, sy=1)
    c.key("cap", 0, y=0, sx=1, sy=1, ease="inout"); c.key("cap", 10, sy=.93, sx=1.03, ease="out")
    c.key("cap", 13, y=4, sy=1.05, sx=.98, ease="in"); c.key("cap", 16, y=0, sy=1, sx=1, ease="const")
    c.key("cap", 17, sy=.88, sx=1.05, ease="expo_out"); c.key("cap", 20)
    for i, (foot, part, sgn) in enumerate(LET):
        c.key(foot, 0, x=0, y=0, sx=1, sy=1, ease="inout")
        c.key(foot, 10, x=1.6 * sgn, y=-1.6, sx=1.05, sy=.9, ease="expo_out")
        c.key(foot, 13, x=-2 * sgn, y=6, sx=.97, sy=1.06, ease="inout")
        c.key(foot, 15, x=-2.2 * sgn, y=6.3, sx=1, sy=1, ease="in")
        c.key(foot, 18, x=0, y=0, sx=.98, sy=1.04, ease="const")
        c.key(foot, 19, sx=1.06, sy=.91, ease="expo_out")
        c.key(foot, 22)
        c.key(part, 0, r=0, ease="inout")
        for f in range(5, 10):
            c.key(part, f, r=(1 if (f + i) % 2 else -1) * (f - 4) * .35, ease="inout")
        c.key(part, 10, r=0, ease="expo_out"); c.key(part, 13, r=7 * (sgn or .5), ease="inout")
        c.key(part, 18, r=0, ease="expo_out")
    c.glow(FX.GLOW_CYAN, R.at("core"), 0, 17, size=150, peak=.95, pulse=10)
    c.glow(FX.GLOW_CYAN, R.offset("core", 0, -2), 2, 15, size=124, peak=1.0, z="cap", pulse=10)   # frost in the window
    c.ring(FX.RING_WHITE, R.at("core"), 10, size=180, dur=12, z="back", peak=1.0)
    c.ring(FX.RING_GOLD, R.at("core"), 12, size=160, dur=11, z="back")
    c.burst(FX.STAR_PALE, R.at("core"), 7, f=11, dist=48, size=13, dur=14, spin=200)
    c.burst(FX.STAR_GOLD, R.at("core"), 5, f=12, dist=40, size=12, dur=13, spin=260)
    c.burst(FX.SHARD, INSIDE, 5, f=11, dist=40, size=13, dur=12, z="cap", angle=90, spread=200, spin=300)
    c.flash(0, 0); c.flash(10, .9, ease="out"); c.flash(22, 0)
    hold_fx(c)

    # ---- pop: the ice strains and cracks, then the letters shatter into shards and the box shrinks to nothing --------
    c = R.clip("pop", 24)
    shiver(c, "box", 1, 8, .5, 1.8, turn=1.2)
    c.key("box", 0, sx=1, sy=1, ease="inout"); c.key("box", 7, sx=1.03, sy=.96, ease="in")
    c.key("icicles", 0, sy=1, ease="inout"); c.key("icicles", 7, sy=1.07, ease="in")
    c.key("cap", 0, y=0, ease="inout"); c.key("cap", 7, y=1.8, ease="in")
    for i, (foot, part, sgn) in enumerate(LET):
        c.key(foot, 0, y=0, sx=1, sy=1, ease="inout")
        c.key(foot, 7, y=1.2, sx=1.04, sy=1.04, ease="in")
        c.key(foot, 8, y=1.2, sx=1.04, sy=1.04, ease="const")
        c.key(part, 0, r=0, ease="inout")
        for f in range(2, 8):
            c.key(part, f, r=(1 if (f + i) % 2 else -1) * (.6 + .35 * f), ease="inout")
    c.vanish("X", 8, dur=4, swell=1.18, x=-4, y=3, r=22)
    c.vanish("F", 8, dur=5, swell=1.18, y=5, r=-14)
    c.vanish("S", 8, dur=4, swell=1.18, x=4, y=3, r=-22)
    c.vanish("cap", 8, dur=7, swell=1.08, y=12, r=24, ease="in")
    c.vanish("icicles", 8, dur=6, swell=1.05, y=-9)
    implode(c, "box", 8, dur=6, swell=1.12, rise=46)
    for part in ("X", "F", "S"):
        c.burst(FX.SHARD, R.at(part + ".mid"), 7, f=8, dist=36, size=19, dur=10, spin=320, jitter=.6)
    c.burst(FX.FLAKE, R.at("core"), 9, f=8, dist=50, size=12, dur=10, spin=260)
    c.burst(FX.STAR_PALE, R.at("core"), 6, f=9, dist=30, size=11, dur=9, spin=200)
    c.ring(FX.RING_WHITE, R.at("core"), 8, size=130, dur=9, z="back")
    c.twinkle(FX.STAR_PALE, R.offset("X.mid", 4, -6), 3, size=10, dur=5)
    c.twinkle(FX.STAR_PALE, R.offset("S.mid", -3, 4), 5, size=10, dur=5)
    hold_fx(c)
