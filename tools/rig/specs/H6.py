# The gingerbread man: an iced cookie man with a red bow tie and three red buttons, waving his raised right arm (on
# the right of the picture), the other arm out to the left, standing on two wide feet.
# The arms sit behind the body: the body's white icing line down each side is the seam, and each arm's end is painted
# on under it, so an arm can swing from the shoulder without a gap. The head sits behind the body and the bow tie, its
# neck painted on under them. The legs sit behind the body too and join it along an arc round the hip, so a leg turns
# in its own socket (the disc turns into itself) without opening a gap.
DARK = ("hsv", 0, 180, 0, 255, 0, 80)
LIGHT = ("not", DARK)
ORANGE = ("hsv", 4, 30, 90, 255, 60, 255)               # the baked cookie, light and dark
RED = ("or", ("hsv", 165, 180, 110, 255, 80, 255), ("hsv", 0, 7, 110, 255, 80, 255))

HEAD_ELL = ("ellipse", 472, 243, 214, 192)
ARM_L_ZONE = ("poly", [(130, 520), (150, 468), (200, 425), (260, 398), (300, 392), (335, 405), (362, 414), (395, 434),
                       (397, 541), (350, 556),
                       (300, 590), (240, 622), (160, 615), (130, 575)])
ARM_R_ZONE = ("poly", [(636, 390), (730, 298), (762, 228), (860, 196), (970, 236), (970, 430), (880, 452), (760, 500),
                       (690, 545), (652, 540), (645, 480), (641, 470)])
BOW = ("poly", [(419, 388), (446, 380), (500, 404), (552, 398), (604, 372), (630, 384), (640, 410), (640, 470),
                (622, 494), (560, 474), (512, 472), (456, 508), (421, 497), (418, 450)])
BODY_ZONE = ("poly", [(380, 426), (660, 426), (660, 520), (700, 550), (780, 800), (250, 800), (300, 640), (330, 575),
                      (392, 548)])
HIP_L, HIP_R = (392, 775), (636, 782)
LEG_L_ZONE = ("and", ("or", ("ellipse", *HIP_L, 100, 100), ("rect", 0, HIP_L[1], 1024, 1024)), ("rect", 0, 0, 512, 1024))
LEG_R_ZONE = ("and", ("or", ("ellipse", *HIP_R, 100, 100), ("rect", 0, HIP_R[1], 1024, 1024)), ("rect", 512, 0, 1024, 1024))
NECK = ("and", ("ellipse", 528, 430, 112, 42), ("rect", 426, 380, 640, 480))
BOW_INK = ("and", BOW, ("grow", RED, 9), ("hsv", 0, 180, 0, 255, 0, 50))     # its black outline, not its brown shadow
BOW_CORE = ("and", BOW, ("or", RED, ("and", ("grow", RED, 5), LIGHT, ("not", ORANGE)), BOW_INK))
BOW_SHAPE = ("grow", BOW_CORE, 1)                       # the bow and its own outline, not the cookie round it

ROOT, CORE = (528, 968), (520, 560)
PARTS = [
    dict(name="leg_l", pivot=HIP_L, parent="core",
         seed=[LEG_L_ZONE],
         fill=[("and", ("ellipse", *HIP_L, 115, 115), ("part", "body"), ("rect", 0, 0, 512, 1024))], fill_ink=0),
    dict(name="leg_r", pivot=HIP_R, parent="core",
         seed=[LEG_R_ZONE],
         fill=[("and", ("ellipse", *HIP_R, 115, 115), ("part", "body"), ("rect", 512, 0, 1024, 1024))], fill_ink=0),
    dict(name="arm_l", pivot=(402, 486), parent="body", ink=8,
         seed=[("and", ARM_L_ZONE, LIGHT)],
         fill=[("and", ("ellipse", 402, 486, 42, 60), ("part", "body"))], fill_from=[ORANGE], fill_ink=0),
    dict(name="arm_r", pivot=(652, 462), parent="body", ink=8,
         seed=[("and", ARM_R_ZONE, LIGHT)],
         fill=[("and", ("ellipse", 652, 462, 44, 74), ("or", ("part", "body"), ("part", "bow")))], fill_from=[ORANGE],
         fill_ink=0),
    dict(name="head", pivot=(522, 425), parent="body", ink=6,
         seed=[("and", HEAD_ELL, LIGHT, ("rect", 0, 0, 1024, 423), ("not", ARM_L_ZONE), ("not", ARM_R_ZONE),
                ("not", BOW_SHAPE))],
         fill=[("and", NECK, ("or", ("part", "body"), ("part", "bow")))], fill_from=[ORANGE], fill_ink=0),
    dict(name="body", pivot=(515, 770), parent="core", ink=4,
         seed=[("and", BODY_ZONE, LIGHT, ("rect", 0, 428, 1024, 1024), ("not", ARM_L_ZONE), ("not", ARM_R_ZONE),
                ("not", BOW_SHAPE), ("not", ("grow", LEG_L_ZONE, 10)), ("not", ("grow", LEG_R_ZONE, 10)))],
         fill=[("and", ("rect", 400, 426, 660, 520), ("part", "bow"))], fill_from=[ORANGE], fill_ink=0),
    dict(name="bow", pivot=(527, 432), parent="body",
         seed=[BOW_CORE]),
]
