# L10, the number 10: glassy cyan ice-block numerals (darker blue sides, icicles), a red Santa hat sitting on the top
# of the 1 (white fur brim), its floppy tip with a white pom-pom hanging over towards the 0. The 1 and the 0 move on
# their own (each has a mover bone at its foot); the hat rides the 1's mover, not the 1's picture, so it can fly off
# while the 1 shatters.
ICE = ("hsv", 80, 125, 60, 255, 100, 255)          # cyan ice and its blue sides
RED = ("hsv", 165, 8, 120, 255, 70, 255)

CONE = ("poly", [(577, 235), (563, 207), (531, 166), (469, 110), (414, 82), (387, 76), (351, 77), (299, 96), (241, 142),
                 (209, 184), (191, 220), (185, 222), (184, 215), (176, 219), (152, 247), (133, 292), (129, 321), (153, 300),
                 (201, 273), (270, 253), (305, 248), (355, 252), (442, 282), (470, 302), (461, 260), (435, 211), (413, 184),
                 (419, 178), (429, 187), (426, 159), (435, 167), (454, 221), (468, 237), (541, 264), (551, 264),
                 (573, 251)])
BRIM = ("poly", [(481, 334), (461, 307), (419, 283), (363, 273), (364, 265), (342, 260), (280, 261), (243, 275), (231, 274),
                 (201, 284), (160, 307), (129, 334), (123, 331), (100, 359), (90, 396), (93, 391), (99, 393), (99, 428),
                 (106, 434), (111, 455), (119, 461), (163, 425), (239, 377), (277, 361), (320, 352), (379, 353), (417, 367),
                 (438, 385), (436, 391), (426, 387), (443, 416), (461, 405), (473, 387), (474, 346), (481, 345)])
CUFF = ("poly", [(594, 227), (581, 221), (587, 232), (581, 253), (556, 271), (542, 273), (532, 269), (535, 280), (560, 285),
                 (586, 272), (599, 247)])
POM = ("poly", [(637, 253), (621, 246), (608, 246), (600, 269), (578, 288), (560, 294), (532, 289), (520, 308), (525, 314),
                (519, 327), (521, 346), (524, 342), (530, 344), (533, 362), (550, 379), (558, 376), (577, 387), (605, 385),
                (644, 357), (653, 333), (658, 331), (656, 301), (661, 295)])
# the hat's tip: the cone right of the fold line (from the cone's top down the crease to the tip's underside)
TIP_SIDE = ("poly", [(432, 30), (720, 30), (720, 420), (525, 420), (472, 252), (418, 140)])

HATS = ("not", ("grow", ("or", CONE, BRIM, CUFF, POM), 5))
# hidden outlines (outer edge of the ink), for the fills
ONE = ("poly", [(118, 462), (205, 357), (408, 352), (450, 396), (450, 640), (118, 640)])            # the 1's top under the brim
ZERO = ("poly", [(474, 520), (474, 832), (488, 862), (940, 862), (940, 330), (668, 328), (625, 338), (578, 356), (540, 384),
                 (505, 440)])                                                                       # the 0's top-left and left edge
HAT_CAP = ("ellipse", 432, 142, 46, 62)                                                             # the cone running on under the tip

ROOT, CORE = (500, 962), (510, 560)
BONES = [dict(name="one_m", pivot=(300, 955), parent="core"),       # the 1's mover (hops, lands) at its foot
         dict(name="zero_m", pivot=(705, 955), parent="core")]      # the 0's mover
PARTS = [
    dict(name="zero", pivot=(705, 640), parent="zero_m",
         seed=[("and", ICE, HATS, ("rect", 480, 330, 960, 960)), ("and", ("rect", 640, 520, 740, 750), ("hsv", 0, 180, 0, 30, 200, 255))],
         fill=[("and", ZERO, ("grow", ("part", "tip"), 3)), ("and", ZERO, ("grow", ("part", "one"), 3))],
         fill_from=[ICE], fill_ink=9),
    dict(name="one", pivot=(290, 650), parent="one_m", ink=10,
         seed=[("and", ICE, HATS, ("poly", [(110, 350), (456, 350), (456, 742), (470, 742), (470, 960), (110, 960)]))],
         fill=[("and", ONE, ("grow", ("part", "hat"), 3))], fill_from=[ICE], fill_ink=9),
    dict(name="hat", pivot=(290, 405), parent="one_m", ink=10,
         seed=[("and", CONE, ("not", ("grow", TIP_SIDE, 7))), BRIM],
         fill=[("and", HAT_CAP, ("part", "tip"))], fill_from=[RED], fill_ink=8),
    dict(name="tip", pivot=(420, 142), parent="hat", ink=10,
         seed=[("and", CONE, TIP_SIDE), CUFF, POM]),
]
