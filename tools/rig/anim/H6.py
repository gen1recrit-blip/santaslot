"""The gingerbread man. The body carries the head, the bow tie and both arms (each swinging from its shoulder behind
the body's icing); the legs hang from the hips in their own sockets. He lands on his feet (legs splaying and
springing back, arms flailing), breathes and gives a little wave at rest, does a happy dance for a win (a hop and a
kick each way, arms pumping, head bobbing), tenses and bursts out star-shaped for a multiplier, and crumbles when he
goes (crumbs and puffs while his pieces fly apart and shrink)."""


def P(x, y):
    return (x * 100 / 1024, y * 100 / 1024)


HAND_R, HAND_L = P(872, 300), P(200, 540)
FOOT_L, FOOT_R = P(320, 905), P(740, 905)


def animate(R):
    FX = R.FX

    # ---- land: he hits on his feet, legs splayed and squashed; they spring back in (crossing a little), the arms
    # flail up and down after the hit, the head nods a beat later ------------------------------------------------
    c = R.clip("land", 24)
    c.key("root", 0, sx=1.13, sy=.86, ease="out")
    c.key("root", 5, sx=.95, sy=1.07, ease="inout")
    c.key("root", 10, sx=1.02, sy=.98, ease="inout")
    c.key("root", 14)
    c.key("leg_l", 0, r=-8, ease="out"); c.key("leg_l", 5, r=3, ease="inout"); c.key("leg_l", 10, r=-1.5, ease="inout")
    c.key("leg_l", 15)
    c.key("leg_r", 0, r=8, ease="out"); c.key("leg_r", 5, r=-3, ease="inout"); c.key("leg_r", 10, r=1.5, ease="inout")
    c.key("leg_r", 15)
    c.key("body", 0, y=-1.2, ease="out"); c.key("body", 5, y=.6, r=1.2, ease="inout")
    c.key("body", 10, y=0, r=-.6, ease="inout"); c.key("body", 15)
    c.key("arm_l", 0, r=-16, ease="out"); c.key("arm_l", 5, r=9, ease="inout"); c.key("arm_l", 10, r=-6, ease="inout")
    c.key("arm_l", 15, r=2, ease="inout"); c.key("arm_l", 19)
    c.key("arm_r", 0, r=16, ease="out"); c.key("arm_r", 6, r=-13, ease="inout"); c.key("arm_r", 11, r=6, ease="inout")
    c.key("arm_r", 16, r=-2, ease="inout"); c.key("arm_r", 20)
    c.key("head", 0, y=-.5, r=2.5, ease="out"); c.key("head", 6, y=.3, r=-3, ease="inout")
    c.key("head", 11, y=0, r=2, ease="inout"); c.key("head", 16, r=-.6, ease="inout"); c.key("head", 20)
    c.dangle("bow", freq=2.6, zeta=.25, gain=.8, spin_gain=.8, limit=10)
    c.burst(FX.PUFF, R.offset("foot", 0, -2), 7, f=0, dist=30, size=15, dur=12, z="back", angle=90, spread=200, rise=-3)
    c.burst(FX.CRUMB, FOOT_L, 4, f=0, dist=16, size=7, dur=12, angle=150, spread=80, rise=-6, spin=260)
    c.burst(FX.CRUMB, FOOT_R, 4, f=0, dist=16, size=7, dur=12, angle=30, spread=80, rise=-6, spin=260)

    # ---- idle: he breathes; halfway through he waves the raised hand (three rocks of the arm, the head leaning in
    # to it), and a twinkle catches the icing on his hand ----------------------------------------------------------
    c = R.clip("idle", 90)
    for f, k in ((0, 0), (22, 1), (45, 0), (67, 1)):
        c.key("body", f, sy=1 + .016 * k, sx=1 - .006 * k, ease="inout")
    c.key("arm_r", 0, r=0, ease="inout")
    c.key("arm_r", 28, r=0, ease="inout")
    c.key("arm_r", 33, r=9, ease="inout")
    c.key("arm_r", 38, r=-3, ease="inout")
    c.key("arm_r", 43, r=9, ease="inout")
    c.key("arm_r", 48, r=-3, ease="inout")
    c.key("arm_r", 53, r=7, ease="inout")
    c.key("arm_r", 60, r=0, ease="inout")
    c.key("head", 0, r=0, ease="inout"); c.key("head", 26, r=0, ease="inout"); c.key("head", 36, r=-2.4, ease="inout")
    c.key("head", 56, r=-2, ease="inout"); c.key("head", 68, r=0, ease="inout")
    c.key("arm_l", 0, r=0, ease="inout"); c.key("arm_l", 40, r=2.5, ease="inout"); c.key("arm_l", 70, r=0, ease="inout")
    c.dangle("bow", freq=1.8, zeta=.3, gain=.6, spin_gain=.6, limit=4)
    c.twinkle(FX.STAR_WHITE, P(842, 318), 44, size=11, dur=10, parent="arm_r")

    # ---- win: a happy dance. He crouches, hops and kicks out his right foot with both arms pumped up, lands,
    # hops again kicking the left, then pumps his arms twice with his head bobbing, and settles --------------------
    c = R.clip("win", 48)
    c.key("root", 0, y=0, sx=1, sy=1, ease="inout")
    c.key("root", 5, sx=1.07, sy=.9, ease="out")
    c.key("root", 11, y=4, r=4, sx=.95, sy=1.07, ease="out")
    c.key("root", 16, y=0, r=0, sx=1, sy=1, ease="in")
    c.key("root", 17, sx=1.08, sy=.91, ease="out")
    c.key("root", 23, y=3.2, r=-4, sx=.96, sy=1.05, ease="out")
    c.key("root", 28, y=0, r=0, sx=1, sy=1, ease="in")
    c.key("root", 29, sx=1.07, sy=.93, ease="out")
    c.key("root", 34, sx=.98, sy=1.02, ease="inout")
    c.key("root", 40)
    c.key("leg_l", 0, r=0, ease="inout"); c.key("leg_l", 5, r=-4, ease="out"); c.key("leg_l", 11, r=7, ease="inout")
    c.key("leg_l", 16, r=-3, ease="out"); c.key("leg_l", 23, r=-16, ease="back"); c.key("leg_l", 28, r=-2, ease="out")
    c.key("leg_l", 33, r=1, ease="inout"); c.key("leg_l", 38)
    c.key("leg_r", 0, r=0, ease="inout"); c.key("leg_r", 5, r=4, ease="out"); c.key("leg_r", 11, r=17, ease="back")
    c.key("leg_r", 16, r=3, ease="out"); c.key("leg_r", 23, r=-6, ease="inout"); c.key("leg_r", 28, r=2, ease="out")
    c.key("leg_r", 33, r=-1, ease="inout"); c.key("leg_r", 38)
    for b, sgn in (("arm_l", -.62), ("arm_r", 1)):            # the left arm's joint shows more: it swings less
        c.key(b, 0, r=0, ease="inout")
        c.key(b, 5, r=-sgn * 12, ease="out")
        c.key(b, 11, r=sgn * 24, ease="back")
        c.key(b, 16, r=-sgn * 4, ease="inout")
        c.key(b, 23, r=sgn * 20, ease="back")
        c.key(b, 28, r=-sgn * 3, ease="inout")
        c.key(b, 31, r=sgn * 16, ease="out")
        c.key(b, 34, r=-sgn * 2, ease="inout")
        c.key(b, 37, r=sgn * 13, ease="out")
        c.key(b, 41, r=-sgn * 2, ease="inout")
        c.key(b, 45)
    c.key("body", 0, r=0, ease="inout"); c.key("body", 11, r=-3, ease="inout"); c.key("body", 23, r=3, ease="inout")
    c.key("body", 31, r=-2, ease="inout"); c.key("body", 37, r=2, ease="inout"); c.key("body", 43)
    c.key("head", 0, r=0, y=0, ease="inout")
    c.key("head", 5, y=-.6, r=2, ease="out")
    c.key("head", 11, y=.7, r=-5, ease="inout")
    c.key("head", 17, y=-.6, r=3, ease="inout")
    c.key("head", 23, y=.6, r=5, ease="inout")
    c.key("head", 29, y=-.6, r=-2, ease="inout")
    c.key("head", 32, y=.4, r=4, ease="inout")
    c.key("head", 35, y=-.4, r=-3, ease="inout")
    c.key("head", 38, y=.3, r=3, ease="inout")
    c.key("head", 42, y=0, r=-1, ease="inout")
    c.key("head", 46)
    c.dangle("bow", freq=2.4, zeta=.22, gain=1.1, spin_gain=1.0, limit=14)
    c.glow(FX.GLOW_WARM, R.at("core"), 9, 40, size=110, peak=.55, z="back")
    c.burst(FX.STAR_GOLD, R.at("head.top"), 6, f=11, dist=34, size=12, dur=14, spin=260, angle=-90, spread=200)
    c.burst(FX.PEPPERMINT, R.at("core"), 5, f=12, dist=40, size=11, dur=16, spin=320, angle=-90, spread=300)
    c.burst(FX.CRUMB, FOOT_R, 4, f=16, dist=14, size=6, dur=10, angle=30, spread=90, rise=-5)
    c.burst(FX.STAR_GOLD, FOOT_R, 4, f=11, dist=18, size=9, dur=11, angle=-20, spread=120, parent="leg_r")
    c.burst(FX.STAR_GOLD, FOOT_L, 4, f=23, dist=18, size=9, dur=11, angle=200, spread=120, parent="leg_l")
    c.burst(FX.CRUMB, FOOT_L, 4, f=28, dist=14, size=6, dur=10, angle=150, spread=90, rise=-5)
    c.twinkle(FX.STAR_WHITE, HAND_R, 31, size=12, dur=9, parent="arm_r")
    c.twinkle(FX.STAR_WHITE, HAND_L, 37, size=11, dur=9, parent="arm_l")
    c.twinkle(FX.STAR_GOLD, P(520, 120), 26, size=13, dur=10)
    c.flash(0, 0); c.flash(12, .3, ease="inout"); c.flash(28, 0)

    # ---- multi: he tenses (crouching, shaking, arms pulled in, a gold glow building round him), then bursts out
    # star-shaped: a jump with arms and legs flung wide, a flash and a ring; he drops back and settles --------------
    c = R.clip("multi", 30)
    c.key("root", 0, x=0, y=0, sx=1, sy=1, ease="inout")
    for i, f in enumerate(range(2, 10, 2)):
        c.key("root", f, x=(1.1 if i % 2 else -1.1) * (1 + i * .25), sy=1 - .02 * (i + 1), sx=1 + .012 * (i + 1),
              ease="inout")
    c.key("root", 10, x=0, y=0, sx=1.06, sy=.9, ease="out3")
    c.key("root", 14, y=2.6, sx=1.08, sy=1.08, ease="inout")
    c.key("root", 19, y=0, sx=1.05, sy=.95, ease="out")
    c.key("root", 24, sx=.99, sy=1.01, ease="inout")
    c.key("root", 27)
    c.key("arm_l", 0, r=0, ease="inout"); c.key("arm_l", 9, r=16, ease="out"); c.key("arm_l", 13, r=-30, ease="back")
    c.key("arm_l", 19, r=4, ease="inout"); c.key("arm_l", 24, r=-2, ease="inout"); c.key("arm_l", 27)
    c.key("arm_r", 0, r=0, ease="inout"); c.key("arm_r", 9, r=-20, ease="out"); c.key("arm_r", 13, r=20, ease="back")
    c.key("arm_r", 19, r=-4, ease="inout"); c.key("arm_r", 24, r=2, ease="inout"); c.key("arm_r", 27)
    c.key("leg_l", 0, r=0, ease="inout"); c.key("leg_l", 9, r=3, ease="out"); c.key("leg_l", 13, r=-14, ease="back")
    c.key("leg_l", 19, r=2, ease="inout"); c.key("leg_l", 24)
    c.key("leg_r", 0, r=0, ease="inout"); c.key("leg_r", 9, r=-3, ease="out"); c.key("leg_r", 13, r=14, ease="back")
    c.key("leg_r", 19, r=-2, ease="inout"); c.key("leg_r", 24)
    c.key("head", 0, y=0, ease="inout"); c.key("head", 9, y=-.8, ease="out"); c.key("head", 13, y=.8, ease="back")
    c.key("head", 19, y=-.2, ease="inout"); c.key("head", 24)
    c.dangle("bow", freq=2.6, zeta=.25, gain=1.0, spin_gain=1.0, limit=12)
    c.glow(FX.GLOW_GOLD, R.at("core"), 0, 17, size=105, peak=.8, z="back", pulse=10)
    c.glow(FX.GLOW_WHITE, R.at("bow.mid"), 5, 15, size=24, peak=.95, z="bow", pulse=10, parent="bow")
    c.ring(FX.RING_GOLD, R.at("core"), 11, size=120, dur=12, z="back")
    c.burst(FX.STAR_GOLD, R.at("core"), 10, f=11, dist=46, size=12, dur=14, spin=260)
    c.burst(FX.CRUMB, R.at("core"), 6, f=11, dist=36, size=7, dur=12, spin=300)
    c.flash(0, 0); c.flash(10, .9, ease="out"); c.flash(22, 0)

    # ---- pop: he strains (shaking, cracking at the joints), then crumbles: a cloud of crumbs and puffs while his
    # head pops up, the arms and legs fly off spinning, the body breaks up, the bow tie spins up last ---------------
    c = R.clip("pop", 24)
    c.key("root", 0, sx=1, sy=1, x=0, ease="inout")
    c.key("root", 2, sx=1.04, sy=.96, x=-.9, ease="inout")
    c.key("root", 4, sx=.97, sy=1.04, x=1, ease="inout")
    c.key("root", 6, sx=1.07, sy=.93, x=-1.1, ease="inout")
    c.key("root", 8, sx=1, sy=1, x=0, ease="lin")
    for b, a in (("arm_l", -5), ("arm_r", 5), ("leg_l", -3), ("leg_r", 3), ("head", 3)):
        c.key(b, 0, r=0, ease="inout"); c.key(b, 2, r=a, ease="inout"); c.key(b, 4, r=-a, ease="inout")
        c.key(b, 6, r=a * 1.4, ease="inout")
    c.vanish("head", 8, dur=8, swell=1.06, x=-2, y=12, r=35, end_s=.15)
    c.vanish("arm_l", 8, dur=7, swell=1.06, x=-16, y=6, r=130, end_s=.15)
    c.vanish("arm_r", 8, dur=7, swell=1.06, x=15, y=9, r=-140, end_s=.15)
    c.vanish("leg_l", 8, dur=7, swell=1.05, x=-12, y=-6, r=-100, end_s=.15)
    c.vanish("leg_r", 8, dur=7, swell=1.05, x=12, y=-6, r=110, end_s=.15)
    c.vanish("body", 8, dur=5, swell=1.1, y=-2)
    c.vanish("bow", 8, dur=10, swell=1.2, x=3, y=16, r=360, end_s=.1)
    c.burst(FX.CRUMB, R.at("core"), 16, f=8, dist=44, size=9, dur=12, spin=360, jitter=.6)
    c.burst(FX.CRUMB, R.at("head.mid"), 8, f=9, dist=30, size=8, dur=11, spin=360, jitter=.6)
    c.burst(FX.PUFF, R.at("core"), 10, f=8, dist=34, size=26, dur=11, z="front", jitter=.8)
    c.burst(FX.PUFF, R.at("head.mid"), 4, f=9, dist=20, size=20, dur=9, z="front", jitter=.8)
    for part in ("arm_l", "arm_r", "leg_l", "leg_r"):
        c.burst(FX.CRUMB, R.at(part + ".mid"), 3, f=10, dist=12, size=6, dur=8, spin=300, parent=part)
    c.burst(FX.STAR_GOLD, R.at("bow.mid"), 5, f=16, dist=22, size=9, dur=7, spin=200)
