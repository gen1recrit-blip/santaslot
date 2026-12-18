"""Santa's Sack. A heavy velvet sack stuffed full: it lands with a whump that throws its presents up and the teddy waving,
breathes at rest while the teddy peeks up and waves, hops twice for a win with the presents and the teddy jumping out
of it, rumbles and swells when a multiplier charges it, and when it goes the rope snaps, the presents and the teddy
fly out and the sack is gone in a gold burst."""


def animate(R):
    FX = R.FX

    # ---- land: a heavy whump (frame 0 is the hit) -------------------------------------------------------------------
    c = R.clip("land", 24)
    c.key("root", 0, y=0, sx=1.26, sy=.74, ease="out")
    c.key("root", 5, y=2.5, sx=.91, sy=1.11, ease="inout")
    c.key("root", 10, y=0, sx=1.06, sy=.95, ease="inout")
    c.key("root", 15, sx=.985, sy=1.015, ease="inout")
    c.key("root", 20)
    c.key("gifts", 0, y=-4, r=0, ease="out")
    c.key("gifts", 6, y=6.5, r=-5, ease="inout")
    c.key("gifts", 10, y=-1.5, r=2, ease="out")
    c.key("gifts", 13, y=1, r=-1, ease="inout")
    c.key("gifts", 17)
    c.key("teddy", 0, y=-3, r=0, ease="out")
    c.key("teddy", 7, y=7, r=6, ease="inout")
    c.key("teddy", 12, y=-1.5, r=-3, ease="out")
    c.key("teddy", 15, y=.5, r=1, ease="inout")
    c.key("teddy", 19)
    c.key("arm", 0, r=-26, ease="out"); c.key("arm", 7, r=30, ease="inout"); c.key("arm", 12, r=-12, ease="inout")
    c.key("arm", 17, r=6, ease="inout"); c.key("arm", 21)
    c.dangle("rope_end", freq=2.0, zeta=.2, gain=1.5, limit=30)
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 7, f=0, dist=34, size=18, dur=13, z="back", angle=90, spread=200, rise=-3)
    c.burst(FX.FLAKE, R.at("gifts.top"), 3, f=4, dist=22, size=9, dur=14, spin=200)

    # ---- idle: the sack breathes; the teddy peeks up and waves; a present jiggles -----------------------------------
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("root", f, sy=1 + .018 * k, sx=1 + .01 * k, ease="inout")
    c.key("teddy", 0, y=0, r=0, ease="inout"); c.key("teddy", 12, y=3.5, r=-3, ease="out")
    c.key("teddy", 30, y=3.5, r=3, ease="inout"); c.key("teddy", 42, y=0, r=0, ease="inout")
    for f, r in ((0, 0), (14, 0), (19, 24), (24, -6), (29, 22), (34, -4), (40, 0)):
        c.key("arm", f, r=r, ease="inout")
    c.key("gifts", 0, y=0, r=0); c.key("gifts", 58, y=0, r=0, ease="out"); c.key("gifts", 62, y=3, r=-2, ease="in")
    c.key("gifts", 65, y=0, r=1, ease="out"); c.key("gifts", 68, y=1, r=0, ease="inout"); c.key("gifts", 72)
    c.dangle("rope_end", freq=1.6, zeta=.3, gain=.9, limit=10)
    c.twinkle(FX.STAR_WHITE, R.offset("gifts.top", 4, 6), 66, size=12, dur=12)

    # ---- win: two happy hops; the presents and the teddy jump right out of it ---------------------------------------
    c = R.clip("win", 48)
    c.key("root", 0, y=0, sx=1, sy=1, ease="inout")
    c.key("root", 5, sy=.84, sx=1.14, ease="out")
    c.key("root", 11, y=12, sy=1.1, sx=.93, ease="out")
    c.key("root", 16, y=0, sy=1.02, ease="in")
    c.key("root", 18, sy=.82, sx=1.16, ease="out")
    c.key("root", 23, y=8, sy=1.08, sx=.95, ease="out")
    c.key("root", 28, y=0, sy=1, sx=1, ease="in")
    c.key("root", 30, sy=.88, sx=1.1, ease="out")
    c.key("root", 36, sy=1.03, sx=.98, ease="inout")
    c.key("root", 41)
    c.key("gifts", 0, y=0, r=0, ease="inout"); c.key("gifts", 5, y=-2, ease="out")
    c.key("gifts", 14, y=8.5, r=-6, sy=1.06, ease="out")
    c.key("gifts", 21, y=-2, r=3, sy=.96, ease="in")
    c.key("gifts", 24, y=2, r=-1, sy=1, ease="out"); c.key("gifts", 29, y=0, r=0, ease="inout"); c.key("gifts", 33)
    c.key("teddy", 0, y=0, r=0, ease="inout"); c.key("teddy", 7, y=-2, ease="out")
    c.key("teddy", 17, y=10, r=12, ease="out")
    c.key("teddy", 25, y=-2.5, r=-4, ease="in")
    c.key("teddy", 29, y=2, r=2, ease="out"); c.key("teddy", 34, y=0, r=0, ease="inout"); c.key("teddy", 38)
    for f, r in ((0, 0), (6, -15), (12, 34), (17, -8), (21, 30), (25, -10), (30, 22), (35, -4), (41, 0)):
        c.key("arm", f, r=r, ease="inout")
    c.dangle("rope_end", freq=2.2, zeta=.18, gain=1.6, limit=40)
    c.burst(FX.STAR_GOLD, R.at("gifts.top"), 8, f=12, dist=42, size=14, dur=16, spin=240, angle=90, spread=220)
    c.burst(FX.PEPPERMINT, R.at("gifts.mid"), 3, f=14, dist=34, size=11, dur=16, spin=300, angle=90, spread=160)
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 6, f=16, dist=30, size=16, dur=12, z="back", angle=90, spread=200)
    c.ring(FX.RING_GOLD, R.offset("foot", 0, -5), 28, size=74, dur=11, z="back")
    c.twinkle(FX.STAR_WHITE, R.offset("teddy.top", 0, -2), 20, size=15, dur=10)
    c.flash(0, 0); c.flash(13, .38, ease="inout"); c.flash(26, 0)

    # ---- multi: it rumbles, swells gold and lets it go --------------------------------------------------------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.8 if i % 2 else -1.8) * (1 + i * .2), sx=1 + .025 * i, sy=1 + .02 * i, r=(-1.5 if i % 2 else 1.5),
              ease="inout")
    c.key("root", 10, x=0, r=0, sx=.9, sy=.9, ease="out3")
    c.key("root", 14, sx=1.17, sy=1.16, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    for f, y in ((0, 0), (3, 2.5), (5, 0), (7, 3), (9, 0)):
        c.key("gifts", f, y=y, ease="inout")
    c.key("gifts", 11, y=0, ease="out"); c.key("gifts", 15, y=7, r=-4, ease="out"); c.key("gifts", 20, y=0, r=0, ease="in")
    c.key("gifts", 24)
    c.key("teddy", 0, y=0); c.key("teddy", 10, y=-2, ease="out"); c.key("teddy", 15, y=8, r=8, ease="out")
    c.key("teddy", 21, y=0, r=0, ease="in"); c.key("teddy", 25)
    c.key("arm", 0, r=0); c.key("arm", 10, r=-10, ease="out"); c.key("arm", 15, r=32, ease="back"); c.key("arm", 25)
    c.dangle("rope_end", freq=2.6, zeta=.22, gain=1.4, limit=30)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 16, size=112, peak=.85, pulse=10)
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=122, dur=12, z="back")
    c.burst(FX.STAR_GOLD, R.at("core"), 8, f=11, dist=46, size=13, dur=14, spin=260)
    c.flash(0, 0); c.flash(10, .95, ease="out"); c.flash(22, 0)

    # ---- pop: it swells till the rope snaps, its load flies out and the sack is gone --------------------------------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.07, sy=.94, x=-1, ease="inout")
    c.key("root", 4, sx=.96, sy=1.08, x=1.2, ease="inout")
    c.key("root", 6, sx=1.11, sy=1.03, x=-1, ease="inout")
    c.key("root", 8, sx=1.0, sy=1.0, x=0, ease="lin")
    c.key("gifts", 0, y=0); c.key("gifts", 4, y=2.5, ease="inout"); c.key("gifts", 7, y=0, ease="in")
    c.key("teddy", 0, y=0, r=0); c.key("teddy", 5, y=3, r=-4, ease="inout"); c.key("teddy", 7, y=0, r=0, ease="in")
    c.vanish("body", 8, dur=5, swell=1.18)
    c.vanish("rope", 8, dur=5, swell=1.1, x=14, y=-4, r=-20)
    c.vanish("rope_end", 8, dur=7, swell=1.0, x=20, y=-14, r=-70, end_s=.2)
    c.vanish("gifts", 8, dur=9, swell=1.08, x=-12, y=30, r=40, end_s=.2)
    c.vanish("teddy", 9, dur=9, swell=1.05, x=14, y=34, r=-150, end_s=.2)
    c.burst(FX.STAR_GOLD, R.at("core"), 12, f=8, dist=50, size=15, dur=14, spin=260)
    c.burst(FX.PUFF, R.at("body.mid"), 5, f=8, dist=26, size=30, dur=8, z="front", jitter=.9)
    c.burst(FX.PEPPERMINT, R.at("gifts.mid"), 4, f=9, dist=40, size=12, dur=14, spin=300, angle=90, spread=180)
    c.ring(FX.RING_GOLD, R.at("core"), 8, size=118, dur=9, z="back")
    c.flash(0, 0); c.flash(7, .55, ease="in"); c.flash(9, 0)
