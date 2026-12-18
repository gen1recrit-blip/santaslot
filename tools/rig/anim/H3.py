"""The Christmas tree. Three tiers on a chain of holders (g_bot -> g_mid -> g_top), baubles hanging from their hooks,
the gold star on top. It lands like an accordion (the tiers slide down into each other and spring back up one after
the other, the star bobbing last), sways at rest with its bulbs blinking one by one, shimmies for a win while the
star flies up spinning and sprays sparkles, blazes every light for a multiplier, and pops its tiers apart (the star
shooting off, the baubles flung out) when it goes."""

BAUBLES = ["b_bot_red", "b_bot_gold", "b_bot_blue", "b_mid_blue", "b_mid_red", "b_mid_gold", "b_top_red", "b_top_gold"]
# the bulbs on the strings of lights (canvas px) and the holder each rides
BULBS = [((490, 387), "top"), ((568, 401), "top"), ((653, 386), "top"),
         ((392, 621), "bot"), ((540, 644), "bot"), ((609, 637), "bot"), ((684, 606), "bot")]
STAR_MID = (540, 150)


def P(x, y):
    """canvas px -> box units"""
    return (x * 100 / 1024, y * 100 / 1024)


def swing_baubles(c, gain=1.0, limit=30.0, zeta=0.18):
    for i, b in enumerate(BAUBLES):
        small = b.startswith("b_top")
        c.dangle(b, freq=(2.7 if small else 2.3) + 0.08 * (i % 3), zeta=zeta, gain=gain, limit=limit)


def bulb_glow(c, i, f0, f1, size=7.0, peak=0.85, sprite=None):
    (x, y), tier = BULBS[i]
    return c.glow(sprite if sprite is not None else (c.R.FX.GLOW_YELLOW if i % 2 else c.R.FX.GLOW_WARM),
                  P(x, y), f0, f1, size=size, peak=peak, z="tier_" + tier, parent="g_" + tier)


def animate(R):
    FX = R.FX

    # ---- land: it hits the reel squashed, the tiers stacked down into each other; they spring back up one after
    # the other, bottom to top, and the star bobs last ------------------------------------------------------------
    c = R.clip("land", 24)
    c.key("root", 0, sx=1.12, sy=.87, y=0, ease="out")
    c.key("root", 4, sx=.95, sy=1.06, y=1.0, ease="inout")
    c.key("root", 8, sx=1.03, sy=.97, y=0, ease="inout")
    c.key("root", 12, sx=.99, sy=1.01, ease="inout")
    c.key("root", 16)
    c.key("g_bot", 0, y=-.5, sy=.98, r=0, ease="inout")
    c.key("g_bot", 3, y=.7, sy=1.03, r=-.8, ease="inout")
    c.key("g_bot", 7, y=-.2, sy=.99, r=.4, ease="inout")
    c.key("g_bot", 11)
    c.key("g_mid", 0, y=-1.3, sy=.97, r=0, ease="inout")
    c.key("g_mid", 2, y=-1.4, sy=.97, ease="out")
    c.key("g_mid", 6, y=1.3, sy=1.05, r=1.4, ease="inout")
    c.key("g_mid", 10, y=-.4, sy=.98, r=-.8, ease="inout")
    c.key("g_mid", 14)
    c.key("g_top", 0, y=-1.4, sy=.96, r=0, ease="inout")
    c.key("g_top", 4, y=-1.6, sy=.95, ease="out")
    c.key("g_top", 8, y=1.7, sy=1.07, r=-2.0, ease="inout")
    c.key("g_top", 12, y=-.5, sy=.97, r=1.2, ease="inout")
    c.key("g_top", 17)
    c.key("star", 0, y=-.5, sx=1.12, sy=.84, r=0, ease="inout")
    c.key("star", 6, y=-.8, sx=1.1, sy=.86, ease="out")
    c.key("star", 10, y=2.6, sx=.94, sy=1.1, r=11, ease="inout")
    c.key("star", 14, y=0, sx=1.04, sy=.96, r=-7, ease="inout")
    c.key("star", 18, sx=1, sy=1, r=3.5, ease="inout")
    c.key("star", 22)
    swing_baubles(c, gain=1.5, limit=28)
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 7, f=0, dist=30, size=16, dur=13, z="back", angle=90, spread=200, rise=-3)
    c.burst(FX.FLAKE, R.at("tier_mid.mid"), 5, f=1, dist=34, size=8, dur=15, spin=220)
    for i in range(len(BULBS)):
        bulb_glow(c, i, 1 + (6 - i) % 7 // 2, 12 + i % 3, size=7.5, peak=.9)
    c.twinkle(FX.STAR_WHITE, P(588, 92), 10, size=13, dur=11, parent="star")

    # ---- idle: a breeze sways the tree from the pot up (each tier a little later and a little more), the bulbs
    # blink on one at a time, the star catches the light -------------------------------------------------------
    c = R.clip("idle", 90)
    for bone, d, a in (("g_bot", 0, .45), ("g_mid", 5, .6), ("g_top", 10, .8)):
        c.key(bone, 0, r=0, ease="inout")
        if d:
            c.key(bone, d, r=0, ease="inout")
        c.key(bone, d + 20, r=a, ease="inout")
        c.key(bone, d + 44, r=-a, ease="inout")
        c.key(bone, d + 66, r=a * .45, ease="inout")
        c.key(bone, min(89, d + 80), r=0, ease="inout")
    c.key("star", 0, r=0, sx=1, sy=1, ease="inout")
    c.key("star", 50, r=0, sx=1, sy=1, ease="out")
    c.key("star", 54, r=4, sx=1.06, sy=1.06, ease="inout")
    c.key("star", 60, r=-2, sx=1, sy=1, ease="inout")
    c.key("star", 66, r=0, ease="inout")
    swing_baubles(c, gain=1.0, limit=10, zeta=.22)
    for k, i in enumerate((4, 0, 5, 2, 6, 1, 3)):
        f0 = 4 + k * 11
        bulb_glow(c, i, f0, f0 + 16, size=6.5, peak=.85)
    c.twinkle(FX.STAR_WHITE, P(588, 92), 53, size=12, dur=12, parent="star")
    c.twinkle(FX.STAR_PALE, R.at("b_mid_red.mid"), 30, size=7, dur=9, parent="b_mid_red")

    # ---- win: it crouches, springs, and the star shoots up off the top spinning like a coin and spraying sparkles
    # while the tiers shimmy under it; the star drops back on and wobbles ----------------------------------------
    c = R.clip("win", 48)
    c.key("root", 0, sx=1, sy=1, y=0, ease="inout")
    c.key("root", 6, sx=1.08, sy=.88, ease="out")
    c.key("root", 11, y=3.2, sx=.95, sy=1.08, ease="out")
    c.key("root", 15, y=0, sx=1.02, sy=.99, ease="in")
    c.key("root", 17, sx=1.1, sy=.9, ease="out")
    c.key("root", 22, sx=.98, sy=1.03, ease="inout")
    c.key("root", 27, sx=1.01, sy=.99, ease="inout")
    c.key("root", 31, sx=1, sy=1, ease="inout")
    c.key("root", 34, sx=1.05, sy=.95, ease="out")       # the star lands back on
    c.key("root", 38, sx=.99, sy=1.01, ease="inout")
    c.key("root", 42)
    # the shimmy: each tier the other way from the one below, quick and dying away
    for bone, d, a, sgn in (("g_bot", 0, 2.2, 1), ("g_mid", 1, 3.0, -1), ("g_top", 2, 3.6, 1)):
        c.key(bone, 0, r=0, y=0, ease="inout")
        c.key(bone, 6, r=0, y=-.6 if bone != "g_bot" else 0, ease="out")
        c.key(bone, 11 + d, y=.8 if bone != "g_bot" else 0, r=0, ease="inout")
        for j, f in enumerate(range(15 + d, 36 + d, 3)):
            c.key(bone, f, r=a * sgn * (1 if j % 2 == 0 else -1) * (1 - j / 8), y=0, ease="inout")
        c.key(bone, 39 + d)
    c.key("star", 0, y=0, sx=1, sy=1, r=0, ease="inout")
    c.key("star", 6, y=-.8, sx=1.12, sy=.84, ease="out")
    c.key("star", 9, y=-.8, sx=1.12, sy=.84, ease="out")
    c.key("star", 13, y=7.5, sx=1, sy=1.08, ease="out")
    c.key("star", 25, y=8.5, sy=1, ease="in")
    c.key("star", 31, y=0, ease="const")
    # the spin round its upright: sx through zero to a mirror and back, a turn and a half, slowing
    for f, sx in ((12, 1), (16, -1), (20, 1), (24.5, -1), (30, 1)):
        c.key("star", f, sx=sx, ease="inout")
    c.key("star", 31, sx=1.1, sy=.86, r=0, ease="out")
    c.key("star", 35, sx=.96, sy=1.05, r=7, ease="inout")
    c.key("star", 39, sx=1.02, sy=.98, r=-4.5, ease="inout")
    c.key("star", 43, sx=1, sy=1, r=2, ease="inout")
    c.key("star", 47)
    swing_baubles(c, gain=1.4, limit=32, zeta=.16)
    c.glow(FX.RAYS_GOLD, P(*STAR_MID), 12, 30, size=58, peak=.75, z="back", parent="star")
    c.burst(FX.STAR_GOLD, P(*STAR_MID), 9, f=14, dist=36, size=11, dur=15, spin=260, parent="g_top")
    c.burst(FX.STAR_WHITE, P(*STAR_MID), 6, f=19, dist=30, size=8, dur=12, spin=200, angle=-90, spread=220,
            parent="g_top")
    c.twinkle(FX.STAR_WHITE, P(470, 80), 16, size=12, dur=10)
    c.twinkle(FX.STAR_GOLD, P(620, 60), 22, size=11, dur=10)
    c.twinkle(FX.STAR_WHITE, P(560, 40), 27, size=10, dur=9)
    for i in range(len(BULBS)):
        bulb_glow(c, i, 10 + (i * 3) % 7, 36 + i % 3 * 2, size=9, peak=.95, sprite=FX.GLOW_WARM)
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 5, f=15, dist=24, size=13, dur=11, z="back", angle=90, spread=200)
    c.flash(0, 0); c.flash(13, .3, ease="inout"); c.flash(28, 0)

    # ---- multi: every light blazes up and the tree shivers with the charge, squeezed down into itself; it lets go
    # in one swell, the star jumping, gold everywhere -----------------------------------------------------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.3 if i % 2 else -1.3) * (1 + i * .25), sx=1 + .015 * i, sy=1 - .02 * i, ease="inout")
    c.key("root", 10, x=0, sx=1.05, sy=.9, ease="out3")
    c.key("root", 14, sx=1.1, sy=1.14, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    for bone, dy in (("g_mid", -.9), ("g_top", -1.0)):
        c.key(bone, 0, y=0, ease="inout")
        c.key(bone, 10, y=dy, ease="out")
        c.key(bone, 14, y=-dy * 1.3, ease="back")
        c.key(bone, 23)
    c.key("star", 0, r=0, y=0, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("star", f, r=(3 if i % 2 else -3) * (1 + i * .3), ease="inout")
    c.key("star", 10, r=0, y=-.6, ease="out")
    c.key("star", 14, y=3.5, r=0, ease="out")
    c.key("star", 18, y=0, ease="in")
    c.key("star", 20, sy=.88, sx=1.08, ease="back")
    c.key("star", 25)
    c.key("star", 0, sx=1, sy=1); c.key("star", 18, sx=1, sy=1, ease="out")
    swing_baubles(c, gain=1.3, limit=26)
    for i in range(len(BULBS)):
        bulb_glow(c, i, 0, 17, size=10, peak=1.0, sprite=FX.GLOW_GOLD)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 16, size=105, peak=.8, pulse=10)
    c.glow(FX.GLOW_WHITE, P(*STAR_MID), 2, 16, size=34, peak=.9, pulse=10, parent="star")
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=125, dur=12, z="back")
    c.burst(FX.STAR_GOLD, R.at("core"), 8, f=11, dist=46, size=12, dur=14, spin=260)
    c.burst(FX.STAR_GOLD, P(*STAR_MID), 5, f=13, dist=22, size=9, dur=11, spin=200, angle=-90, spread=200)
    c.flash(0, 0); c.flash(10, .92, ease="out"); c.flash(22, 0)

    # ---- pop: it strains (the tiers twisting against each other), then blows: the tiers burst up and apart, the
    # star shoots off spinning, the baubles are flung out every way, all of it shrinking away ---------------------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.05, sy=.94, x=-1, ease="inout")
    c.key("root", 4, sx=.96, sy=1.05, x=1.1, ease="inout")
    c.key("root", 6, sx=1.09, sy=.9, x=-1.2, ease="inout")
    c.key("root", 8, sx=1, sy=1, x=0, ease="lin")
    for bone, a in (("g_bot", 1.2), ("g_mid", -2.0), ("g_top", 2.6)):
        c.key(bone, 0, r=0, ease="inout"); c.key(bone, 3, r=a, ease="inout"); c.key(bone, 5, r=-a * .8, ease="inout")
        c.key(bone, 7, r=a * .5, ease="inout"); c.key(bone, 8, r=0, ease="out")
    c.key("star", 0, r=0, ease="inout"); c.key("star", 3, r=-6, ease="inout"); c.key("star", 6, r=5, ease="inout")
    c.vanish("pot", 8, dur=5, swell=1.14, y=-3)
    c.vanish("trunk", 8, dur=4, swell=1.05, y=-1)
    c.vanish("tier_bot", 8, dur=6, swell=1.16, y=-1.5)
    c.vanish("tier_mid", 8, dur=7, swell=1.2, y=4, r=8)
    c.vanish("tier_top", 8, dur=7, swell=1.15, y=10, r=-14, end_s=.1)
    # the star: straight up, spinning, shrinking last
    c.key("star", 8, y=0, x=0, r=0, s=1, ease="out")
    c.key("star", 9, s=1.15, ease="in")
    c.key("star", 19, y=26, x=-5, r=280, s=0.1, ease="const")
    c.key("star", 19, a=1, ease="const"); c.key("star", 20, a=0)
    c.key("star", 0, a=1)
    # the baubles: flung out from the middle of the tree, each its own way
    cx, cy = R.at("core")
    for i, b in enumerate(BAUBLES):
        bx, by = R.at(b + ".mid")
        dx, dy = bx - cx, cy - by
        n = max(1e-6, (dx * dx + dy * dy) ** .5)
        reach = 22 + 5 * (i % 3)
        c.vanish(b, 8, dur=7 + i % 3, swell=1.18, x=dx / n * reach, y=dy / n * reach + 4, r=(-1) ** i * (90 + 30 * (i % 3)),
                 end_s=.15, ease="in")
    c.burst(FX.PUFF, R.at("core"), 12, f=8, dist=38, size=28, dur=14, z="front", jitter=.8)
    c.burst(FX.PUFF, R.at("tier_top.mid"), 5, f=9, dist=22, size=20, dur=11, z="front", jitter=.8)
    c.burst(FX.STAR_GOLD, R.at("core"), 10, f=8, dist=50, size=11, dur=15, spin=300)
    c.burst(FX.STAR_WHITE, R.at("tier_top.mid"), 6, f=10, dist=40, size=9, dur=12, spin=240, angle=-90, spread=180)
    c.ring(FX.RING_GOLD, R.at("core"), 8, size=120, dur=9, z="back")
    c.twinkle(FX.STAR_GOLD, P(540, 120), 18, size=14, dur=5)
