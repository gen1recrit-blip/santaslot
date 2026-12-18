# The Multi present: a glossy red box (seen corner-on) with a wide gold ribbon band down each front face, under a red
# lid whose ribbon runs over its top into two notched tails that hang over the box, and a big gold bow on the lid
# (two loops behind the knot). The box has an inside: a deep dark red opening painted under the lid (`inside`, a part
# riding the box), so the lid can lift or blow off and the box stands open. The box is painted on under the tails,
# the bands too, the lid under the bow, the loops under the knot.
RED = ("hsv", 166, 10, 150, 255, 60, 255)
GOLD = ("hsv", 8, 40, 110, 255, 110, 255)
GOLD_LIT = ("hsv", 14, 32, 150, 255, 225, 255)
DARK = ("hsv", 0, 180, 0, 255, 0, 75)
LIGHT = ("not", DARK)

# the lid's bottom edge (the box's rim): L (140, 488) -> F (550, 592) -> R (878, 458); its top face 143 px above
RIM = ("poly", [(144, 493), (550, 597), (876, 463), (470, 359)])        # (reaches 4 px under the box's top)
LID_TOP = ("poly", [(122, 341), (455, 205), (884, 311), (550, 449)])
LID_AREA = ("poly", [(116, 336), (455, 198), (888, 306), (888, 458), (550, 600), (116, 490)])
TAIL_L = ("poly", [(244, 420), (232, 500), (214, 580), (186, 646), (196, 658), (271, 626), (312, 702), (322, 698),
                   (334, 660), (343, 620), (349, 580), (352, 540), (360, 420)])
TAIL_R = ("poly", [(668, 420), (678, 520), (682, 550), (686, 578), (690, 602), (698, 628), (708, 652), (719, 664),
                   (728, 656), (756, 584), (834, 606), (842, 594), (792, 520), (772, 420)])
BOX_POLY = ("poly", [(140, 488), (550, 592), (880, 457), (880, 832), (527, 1000), (140, 864)])
BOX_BODY = ("poly", [(150, 500), (545, 602), (870, 470), (868, 820), (527, 985), (165, 850)])
BAND_L = ("poly", [(257, 519), (374, 548), (374, 935), (257, 905)])
BAND_R = ("poly", [(656, 550), (758, 508), (758, 910), (656, 922)])
KNOT = ("ellipse", 496, 307, 50, 50)
LOOP_L = ("poly", [(178, 252), (184, 190), (218, 128), (270, 94), (330, 80), (382, 90), (422, 128), (452, 178),
                   (470, 236), (452, 262), (446, 320), (400, 318), (340, 314), (260, 306), (218, 292)])
LOOP_R = ("poly", [(546, 262), (540, 220), (558, 160), (600, 112), (660, 90), (722, 90), (772, 108), (808, 150),
                   (830, 200), (832, 262), (822, 302), (790, 322), (700, 324), (620, 322), (548, 320)])
BACK = ("rect", 470, 214, 552, 262)      # the lid's top showing between the loops, above the knot
SPOT = ("rect", 800, 720, 805, 725)       # the inside's own few pixels (red, on the box's right face; it rides the box)
# the light in the open box: three pools of pale gold lying flat in the opening, one inside the other. Each is seen
# through its alpha only (0 at rest; stacked they step up to a bright middle, toon-lit). Their seeds are a few box
# pixels that the box paints over (box fill), so nothing of them ever shows at rest.
LIGHT_SEEDS = [("rect", 812, 640 + 14 * i, 816, 644 + 14 * i) for i in range(3)]
LENS = [("poly", [(701, 531), (730, 516), (748, 499), (755, 481), (749, 463), (731, 446), (702, 431), (663, 419), (617, 410), (565, 404), (511, 402), (456, 405), (405, 411), (358, 420), (319, 433), (290, 448), (272, 465), (265, 483), (271, 501), (289, 518), (318, 533), (357, 545), (403, 554), (455, 560), (509, 562), (564, 559), (615, 553), (662, 544)]),
        ("poly", [(648, 517), (669, 506), (682, 494), (687, 481), (683, 468), (670, 456), (649, 445), (621, 436), (587, 430), (550, 426), (511, 424), (471, 426), (434, 430), (400, 437), (372, 447), (351, 458), (338, 470), (333, 483), (337, 496), (350, 508), (371, 519), (399, 528), (433, 534), (470, 538), (509, 540), (549, 538), (586, 534), (620, 527)]),
        ("poly", [(591, 503), (604, 496), (611, 489), (614, 482), (612, 474), (604, 467), (592, 461), (575, 455), (555, 451), (534, 449), (510, 448), (487, 449), (465, 452), (445, 456), (429, 461), (416, 468), (409, 475), (406, 482), (408, 490), (416, 497), (428, 503), (445, 509), (465, 513), (486, 515), (510, 516), (533, 515), (555, 512), (575, 508)])]
UNDER_LID = ("or", ("part", "lid"), ("part", "lid_back"), ("part", "bow"), ("part", "bow_l"), ("part", "bow_r"))

ROOT, CORE = (527, 984), (512, 560)
PARTS = [
    dict(name="inside", pivot=(510, 470), parent="box",
         seed=[("and", SPOT, RED)],
         fill=[("and", RIM, UNDER_LID)], paint=(78, 6, 14), fill_ink=8),
    *[dict(name=f"light{i + 1}", pivot=(510, 482), parent="box", seed=[("and", LIGHT_SEEDS[i], RED)],
           fill=[("and", LENS[i], UNDER_LID)], paint=(255, 214, 112), fill_ink=0) for i in range(3)],
    dict(name="box", pivot=(520, 760), parent="core",
         seed=[("and", BOX_BODY, RED, ("not", TAIL_L), ("not", TAIL_R), ("not", BAND_L), ("not", BAND_R)),
               ("minus", ("grow", SPOT, 1)), *[("minus", ("grow", q, 1)) for q in LIGHT_SEEDS]],
         fill=[("and", BOX_POLY, ("part", "lid")),
               ("and", ("or", *[("grow", q, 2) for q in LIGHT_SEEDS]), ("or", *[("part", f"light{i + 1}") for i in range(3)]))],
         fill_from=[RED], fill_ink=8),
    dict(name="band_l", pivot=(316, 720), parent="box",
         seed=[("and", BAND_L, GOLD, ("not", TAIL_L), ("rect", 0, 600, 1024, 1024))],
         fill=[("and", BAND_L, ("part", "lid"))], fill_from=[GOLD_LIT], fill_ink=0),
    dict(name="band_r", pivot=(706, 716), parent="box",
         seed=[("and", BAND_R, GOLD, ("not", TAIL_R), ("rect", 0, 560, 1024, 1024))],
         fill=[("and", BAND_R, ("part", "lid"))], fill_from=[GOLD_LIT], fill_ink=0),
    dict(name="lid", pivot=(510, 470), parent="core", ink=10,
         seed=[("and", ("or", LID_AREA, TAIL_L, TAIL_R), ("not", LOOP_L), ("not", LOOP_R), ("not", ("grow", KNOT, 6)),
                LIGHT)],
         fill=[("and", LID_TOP, ("or", ("part", "bow"), ("part", "bow_l"), ("part", "bow_r")))]),
    # a piece of the lid on its own (the cut gives a stranded island of a part to its neighbour): it rides the lid
    dict(name="lid_back", pivot=(510, 240), parent="lid",
         seed=[("and", BACK, RED)]),
    dict(name="bow_l", pivot=(452, 292), parent="bow", ink=8,
         seed=[("and", LOOP_L, ("not", ("grow", KNOT, 4)), ("not", RED), LIGHT)],
         fill=[("and", ("grow", KNOT, -4), ("part", "bow"), ("rect", 0, 0, 500, 1024))], fill_from=[GOLD], fill_ink=0),
    dict(name="bow_r", pivot=(542, 292), parent="bow", ink=8,
         seed=[("and", LOOP_R, ("not", ("grow", KNOT, 4)), ("not", RED), LIGHT)],
         fill=[("and", ("grow", KNOT, -4), ("part", "bow"), ("rect", 492, 0, 1024, 1024))], fill_from=[GOLD], fill_ink=0),
    dict(name="bow", pivot=(496, 310), parent="lid", ink=10, own_scale=True,
         seed=[("and", KNOT, LIGHT)]),
]
