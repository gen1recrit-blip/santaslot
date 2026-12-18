"""The reindeer. A happy head on a neck in a scarf: everything on the head rides `skull` (the neck), the ears and the
hanging bulb flop on springs, the antlers wobble with a lag, the scarf's end swings. He lands with a bob (ears
flopping, antlers splaying and springing back), breathes at rest with his nose glowing softly and an ear twitching now
and then, shakes his head for joy for a win with his nose blazing, charges his nose like a beacon for a multiplier,
and pops (antlers and ears flung off, the nose last) when he goes."""

# the bulbs (canvas px) and the part each hangs on
BULBS = {"antler_l": [((305, 100), "GLOW_RED"), ((130, 228), "GLOW_YELLOW"), ((380, 230), "GLOW_GREEN"),
                      ((135, 388), "GLOW_RED")],
         "antler_r": [((880, 140), "GLOW_CYAN"), ((655, 205), "GLOW_YELLOW"), ((890, 346), "GLOW_VIOLET")],
         "head": [((505, 400), "GLOW_CYAN"), ((697, 384), "GLOW_VIOLET")],
         "bulb_l": [((262, 592), "GLOW_GREEN")]}
NOSE = (686, 620)


def P(x, y):
    return (x * 100 / 1024, y * 100 / 1024)


def bulbs(R):
    for part, rows in BULBS.items():
        for (x, y), glow in rows:
            yield part, P(x, y), getattr(R.FX, glow)


def loose(c, ears=1.0, antlers=1.0, bulb=1.0, scarf=1.0, ear_limit=24, antler_limit=9):
    c.dangle("ear_l", freq=2.1, zeta=.2, gain=1.3 * ears, spin_gain=1.0 * ears, limit=ear_limit)
    c.dangle("ear_r", freq=2.3, zeta=.2, gain=1.3 * ears, spin_gain=1.0 * ears, limit=ear_limit)
    c.dangle("antler_l", freq=2.8, zeta=.3, gain=.8 * antlers, spin_gain=.6 * antlers, limit=antler_limit)
    c.dangle("antler_r", freq=2.7, zeta=.3, gain=.8 * antlers, spin_gain=.6 * antlers, limit=antler_limit)
    c.dangle("bulb_l", freq=1.9, zeta=.16, gain=1.6 * bulb, limit=35)
    c.dangle("scarf_end", freq=2.0, zeta=.25, gain=.8 * scarf, limit=9)


def animate(R):
    FX = R.FX

    # ---- land: the hit bobs his head down into the scarf; it springs back up, ears flopping, antlers splaying
    # out and springing in, his nose giving a startled pulse -------------------------------------------------------
    c = R.clip("land", 24)
    c.key("root", 0, sx=1.14, sy=.85, ease="out")
    c.key("root", 4, sx=.95, sy=1.06, ease="inout")
    c.key("root", 8, sx=1.02, sy=.98, ease="inout")
    c.key("root", 12)
    c.key("skull", 0, y=-2.2, r=0, ease="inout")
    c.key("skull", 3, y=-2.4, r=-1.5, ease="out")
    c.key("skull", 7, y=1.8, r=2.5, ease="inout")
    c.key("skull", 11, y=-.6, r=-1.2, ease="inout")
    c.key("skull", 15, y=.2, r=.5, ease="inout")
    c.key("skull", 19)
    c.key("antler_l", 0, r=7, ease="inout"); c.key("antler_l", 5, r=-5, ease="inout")
    c.key("antler_l", 10, r=2.5, ease="inout"); c.key("antler_l", 15, r=-1, ease="inout"); c.key("antler_l", 19)
    c.key("antler_r", 0, r=-7, ease="inout"); c.key("antler_r", 6, r=5, ease="inout")
    c.key("antler_r", 11, r=-2.5, ease="inout"); c.key("antler_r", 16, r=1, ease="inout"); c.key("antler_r", 20)
    c.key("ear_l", 0, r=14, ease="out"); c.key("ear_l", 5, r=-10, ease="inout"); c.key("ear_l", 10, r=4, ease="inout")
    c.key("ear_l", 15)
    c.key("ear_r", 0, r=-14, ease="out"); c.key("ear_r", 6, r=10, ease="inout"); c.key("ear_r", 11, r=-4, ease="inout")
    c.key("ear_r", 16)
    c.key("nose", 0, sx=1.16, sy=.86, ease="out"); c.key("nose", 4, s=1.14, ease="inout")
    c.key("nose", 8, s=.97, ease="inout"); c.key("nose", 12)
    loose(c, ears=1.0, antlers=.7)
    c.burst(FX.PUFF, R.offset("foot", 0, -3), 7, f=0, dist=30, size=16, dur=13, z="back", angle=90, spread=210, rise=-3)
    c.burst(FX.FLAKE, R.at("head.mid"), 4, f=2, dist=36, size=9, dur=14, spin=200)
    c.glow(FX.GLOW_RED, P(*NOSE), 1, 12, size=20, peak=.9, z="head", parent="nose")
    for i, (part, at, glow) in enumerate(bulbs(R)):
        c.glow(glow, at, 2 + (i * 3) % 7, 12 + i % 3, size=8, peak=.85, z=part, parent=part)

    # ---- idle: he breathes, his nose glows and dims, an ear twitches, then the other; a bulb on an antler blinks --
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("root", f, sy=1 + .018 * k, sx=1 - .01 * k, ease="inout")
    for f, r in ((0, 0), (24, 1.6), (54, -1.6), (78, 0)):
        c.key("skull", f, r=r, ease="inout")
    for f, s in ((0, 1), (15, 1.07), (30, 1), (45, 1.07), (60, 1), (75, 1.07)):
        c.key("nose", f, s=s, ease="inout")
    for f, r in ((0, 0), (18, 0), (20, 11), (23, -5), (26, 3), (30, 0)):
        c.key("ear_r", f, r=r, ease="inout" if f != 18 else "out")
    for f, r in ((0, 0), (56, 0), (58, -11), (61, 5), (64, -2.5), (68, 0)):
        c.key("ear_l", f, r=r, ease="inout" if f != 56 else "out")
    c.dangle("bulb_l", freq=1.8, zeta=.2, gain=1.2, limit=8)
    c.dangle("scarf_end", freq=1.6, zeta=.3, gain=.6, limit=3)
    for f0 in (0, 30, 60):
        c.glow(FX.GLOW_RED, P(*NOSE), f0, f0 + 30, size=22, peak=.6, z="head", parent="nose")
    c.glow(FX.GLOW_CYAN, P(880, 140), 34, 52, size=9, peak=.9, z="antler_r", parent="antler_r")
    c.twinkle(FX.STAR_WHITE, P(870, 125), 40, size=10, dur=10, parent="antler_r")
    c.glow(FX.GLOW_YELLOW, P(130, 228), 70, 86, size=8, peak=.85, z="antler_l", parent="antler_l")

    # ---- win: he ducks, then shakes his head for joy (antlers swinging, ears flapping, the bulb flying round on
    # its wire), his nose blazing in pulses, stars thrown off his antlers ------------------------------------------
    c = R.clip("win", 48)
    c.key("root", 0, sx=1, sy=1, y=0, ease="inout")
    c.key("root", 5, sx=1.07, sy=.91, ease="out")
    c.key("root", 10, y=2.6, sx=.96, sy=1.06, ease="out")
    c.key("root", 15, y=0, sx=1.03, sy=.97, ease="in")
    c.key("root", 17, sx=1.06, sy=.94, ease="out")
    c.key("root", 23, sx=.99, sy=1.01, ease="inout")
    c.key("root", 30)
    c.key("skull", 0, r=0, y=0, ease="inout")
    c.key("skull", 5, y=-1.8, r=-2, ease="out")
    c.key("skull", 9, y=1.2, r=9, ease="inout")
    for j, f in enumerate(range(13, 38, 4)):
        c.key("skull", f, y=0, r=(-1 if j % 2 == 0 else 1) * 9.5 * (1 - j / 7.5), ease="inout")
    c.key("skull", 42)
    for f, s in ((0, 1), (6, .92), (10, 1.32), (14, 1.12), (18, 1.32), (22, 1.12), (26, 1.28), (31, 1.05), (36, 1.12),
                 (42, 1)):
        c.key("nose", f, s=s, ease="back" if s > 1.2 else "inout")
    loose(c, ears=1.4, antlers=1.6, bulb=1.4, scarf=1.2, ear_limit=30, antler_limit=12)
    c.glow(FX.GLOW_RED, P(*NOSE), 7, 40, size=42, peak=1.0, z="head", parent="nose")
    c.glow(FX.GLOW_WHITE, P(*NOSE), 9, 30, size=18, peak=.9, z="nose", parent="nose")
    c.glow(FX.RAYS, P(*NOSE), 9, 34, size=56, peak=.55, z="back", parent="nose")
    c.burst(FX.STAR_GOLD, P(250, 150), 5, f=11, dist=30, size=11, dur=14, spin=240, angle=-120, spread=150,
            parent="antler_l")
    c.burst(FX.STAR_GOLD, P(800, 150), 5, f=15, dist=30, size=11, dur=14, spin=240, angle=-60, spread=150,
            parent="antler_r")
    c.burst(FX.STAR_WHITE, P(*NOSE), 6, f=19, dist=34, size=8, dur=12, spin=200, angle=-20, spread=200)
    c.twinkle(FX.STAR_GOLD, P(520, 280), 24, size=13, dur=10)
    c.twinkle(FX.STAR_WHITE, P(170, 330), 28, size=10, dur=9)
    for i, (part, at, glow) in enumerate(bulbs(R)):
        c.glow(glow, at, 9 + (i * 5) % 11, 30 + i % 4 * 2, size=9, peak=.95, z=part, parent=part)
    c.flash(0, 0); c.flash(12, .3, ease="inout"); c.flash(28, 0)

    # ---- multi: his nose charges like a beacon (swelling in jolts, glowing ever redder, the whole of him shivering,
    # his ears pricked up) and lets go in a flash; his head jerks back, his ears flop -------------------------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.2 if i % 2 else -1.2) * (1 + i * .25), sy=1 - .015 * i, sx=1 + .01 * i, ease="inout")
    c.key("root", 10, x=0, sx=1.03, sy=.94, ease="out3")
    c.key("root", 14, sx=1.08, sy=1.1, ease="elastic", amp=.2, period=.3)
    c.key("root", 26)
    for f, s in ((0, 1), (3, 1.08), (4, 1.03), (6, 1.14), (7, 1.09), (9, 1.22), (10, 1.18)):
        c.key("nose", f, s=s, ease="out")
    c.key("nose", 12, s=1.45, ease="elastic", amp=.25, period=.35)
    c.key("nose", 24)
    c.key("skull", 0, r=0, y=0, ease="inout"); c.key("skull", 10, r=1.5, y=-.8, ease="out")
    c.key("skull", 13, r=-5, y=1.2, ease="back"); c.key("skull", 19, r=1.5, y=0, ease="inout"); c.key("skull", 25)
    c.key("ear_l", 0, r=0, ease="inout"); c.key("ear_l", 9, r=-14, ease="out"); c.key("ear_l", 13, r=10, ease="back")
    c.key("ear_l", 20)
    c.key("ear_r", 0, r=0, ease="inout"); c.key("ear_r", 9, r=14, ease="out"); c.key("ear_r", 13, r=-10, ease="back")
    c.key("ear_r", 20)
    loose(c, ears=.8, antlers=1.2, bulb=1.3)
    c.glow(FX.GLOW_RED, P(*NOSE), 0, 18, size=44, peak=1.0, z="head", pulse=11, parent="nose")
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 16, size=100, peak=.75, pulse=10)
    c.glow(FX.GLOW_WHITE, P(*NOSE), 6, 16, size=20, peak=.95, z="nose", pulse=11, parent="nose")
    c.ring(FX.RING_GOLD, P(*NOSE), 11, size=110, dur=12, z="back")
    c.ring(FX.RING_WHITE, P(*NOSE), 12, size=60, dur=9, z="front")
    c.burst(FX.STAR_GOLD, P(*NOSE), 9, f=11, dist=44, size=12, dur=14, spin=260)
    c.flash(0, 0); c.flash(10, .92, ease="out"); c.flash(22, 0)

    # ---- pop: he strains (nose swelling, ears and antlers trembling), then blows: the antlers are flung up and
    # out spinning, the ears off to the sides, the bulb off its wire, the head and scarf burst, the nose last ---------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.05, sy=.95, x=-1, ease="inout")
    c.key("root", 4, sx=.96, sy=1.05, x=1.1, ease="inout")
    c.key("root", 6, sx=1.08, sy=.92, x=-1.2, ease="inout")
    c.key("root", 8, sx=1, sy=1, x=0, ease="lin")
    c.key("nose", 0, s=1, ease="inout"); c.key("nose", 4, s=1.12, ease="inout"); c.key("nose", 7, s=1.22, ease="out")
    for b, a in (("antler_l", 3), ("antler_r", -3), ("ear_l", 6), ("ear_r", -6)):
        c.key(b, 0, r=0, ease="inout"); c.key(b, 2, r=a, ease="inout"); c.key(b, 4, r=-a, ease="inout")
        c.key(b, 6, r=a, ease="inout")
    c.vanish("antler_l", 8, dur=9, swell=1.08, x=-16, y=18, r=110, end_s=.15, ease="in")
    c.vanish("antler_r", 8, dur=9, swell=1.08, x=16, y=17, r=-120, end_s=.15, ease="in")
    c.vanish("ear_l", 8, dur=7, swell=1.1, x=-18, y=2, r=80, end_s=.15)
    c.vanish("ear_r", 8, dur=7, swell=1.1, x=18, y=4, r=-80, end_s=.15)
    c.vanish("bulb_l", 8, dur=8, swell=1.2, x=-14, y=-8, r=140, end_s=.2)
    c.vanish("head", 8, dur=6, swell=1.14, y=2)
    c.vanish("scarf", 8, dur=5, swell=1.12, y=-3)
    c.vanish("scarf_end", 8, dur=6, swell=1.08, x=-8, y=-6, r=40)
    c.key("nose", 8, s=1.22, x=0, y=0, ease="out")
    c.key("nose", 9, s=1.4, ease="in")
    c.key("nose", 17, s=0, x=4, y=12, ease="const")
    c.key("nose", 0, a=1); c.key("nose", 17, a=1, ease="const"); c.key("nose", 18, a=0)
    c.burst(FX.PUFF, R.at("head.mid"), 12, f=8, dist=38, size=28, dur=11, z="front", jitter=.8)
    c.burst(FX.PUFF, R.at("scarf.mid"), 5, f=9, dist=24, size=20, dur=9, z="front", jitter=.8)
    c.burst(FX.STAR_GOLD, R.at("head.mid"), 9, f=8, dist=50, size=11, dur=12, spin=300)
    for i, g in enumerate((FX.GLOW_RED, FX.GLOW_GREEN, FX.GLOW_CYAN, FX.GLOW_YELLOW, FX.GLOW_VIOLET)):
        c.burst(g, R.at("head.top"), 2, f=8 + i % 2, dist=46, size=9, dur=11, spin=0, angle=-90 + (i - 2) * 40,
                spread=60)
    c.glow(FX.GLOW_RED, P(*NOSE), 4, 18, size=36, peak=1.0, z="head", pulse=9, parent="nose")
    c.ring(FX.RING_GOLD, R.at("head.mid"), 8, size=120, dur=9, z="back")
