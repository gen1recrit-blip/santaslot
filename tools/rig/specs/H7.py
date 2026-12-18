# The stuffed stocking: a red velvet stocking (sock) under a thick fluffy white cuff, stuffed full: a candy cane, a
# green present with a gold bow and a teddy bear (waving one arm, resting the other paw on the cuff) sticking out.
# The toys sit behind the cuff and pivot low, inside the stocking; each is painted on under the cuff (its own colours,
# a rounded inked bottom) so it can rise a little without a cut edge showing. The resting paw sits in front of the cuff.
RED = ("hsv", 166, 10, 140, 255, 90, 255)              # stocking red, cane red, the teddy's bow
CANE_W = ("hsv", 95, 150, 12, 110, 130, 245)           # the cane's bluish-white stripes
FUR = ("hsv", 5, 28, 90, 255, 110, 255)                # teddy fur (and the present's gold: keep them apart by shape)
TAN = ("hsv", 8, 28, 30, 150, 190, 255)                # muzzle, paw pads
GOLD = ("hsv", 10, 38, 120, 255, 120, 255)
GREEN = ("hsv", 40, 76, 100, 255, 40, 255)
TEAL = ("hsv", 72, 100, 120, 255, 50, 255)
CUFF_W = ("or", ("hsv", 90, 150, 0, 95, 150, 255), ("hsv", 0, 180, 0, 25, 170, 255))   # bluish white fluff
CYAN = ("hsv", 85, 105, 60, 255, 150, 255)
DARK = ("hsv", 0, 180, 0, 255, 0, 80)
LIGHT = ("not", DARK)

CANE_ZONE = ("poly", [(176, 205), (212, 160), (262, 144), (308, 152), (342, 186), (366, 238), (384, 300), (390, 345),
                      (378, 362), (344, 360), (318, 312), (296, 254), (272, 236), (256, 250), (250, 318), (236, 338),
                      (196, 342), (174, 300)])
PRESENT_ZONE = ("poly", [(668, 142), (722, 128), (792, 140), (836, 172), (866, 250), (862, 322), (826, 368),
                         (792, 392), (742, 382), (700, 372), (640, 368), (612, 345), (614, 300), (640, 258), (662, 236),
                         (664, 190)])
ARM_ZONE = ("poly", [(582, 166), (606, 158), (640, 164), (656, 184), (653, 214), (641, 240), (622, 268), (604, 292),
                     (586, 298), (568, 284), (566, 248), (574, 208)])
PAW_ZONE = ("poly", [(382, 314), (400, 305), (420, 310), (445, 324), (462, 342), (474, 362), (474, 380), (465, 391),
                     (440, 392), (410, 386), (386, 370), (374, 350), (374, 330)])
TEDDY_ZONE = ("poly", [(330, 140), (345, 100), (385, 86), (430, 104), (470, 94), (505, 74), (545, 62), (582, 72),
                       (596, 104), (582, 150), (572, 190), (565, 240), (580, 282), (606, 300), (622, 326), (612, 368),
                       (568, 384), (495, 392), (480, 330), (440, 306), (382, 300), (372, 250), (362, 196), (336, 176)])
CUFF_ZONE = ("poly", [(230, 410), (262, 362), (300, 356), (340, 366), (366, 388), (400, 398), (440, 414), (466, 402),
                      (484, 394), (490, 376), (500, 372), (540, 376), (560, 372), (580, 374), (592, 358), (620, 348), (645, 350),
                      (660, 368), (690, 360), (712, 364), (726, 388), (768, 398), (796, 396), (832, 420), (852, 470), (830, 520), (770, 530),
                      (690, 552), (500, 556), (300, 545), (232, 492)])
SOCK_ZONE = ("poly", [(236, 470), (706, 470), (712, 690), (878, 752), (878, 1000), (196, 1000), (200, 470)])

HEAD = ("ellipse", 476, 196, 104, 96)
SHOULDER = ("ellipse", 556, 318, 52, 62)
BODY = ("ellipse", 490, 392, 128, 100)
STICK = ("poly", [(322, 300), (381, 300), (408, 440), (400, 456), (380, 462), (360, 456), (350, 440)])
BOX = ("poly", [(606, 270), (638, 336), (668, 388), (694, 416), (784, 414), (812, 394), (836, 350), (850, 300)])
CUFF_TOP = ("ellipse", 425, 480, 140, 92)
SOCK_TOP = ("poly", [(266, 462), (676, 462), (694, 578), (248, 578)])

ROOT, CORE = (560, 966), (520, 560)
PARTS = [
    dict(name="sock", pivot=(470, 560), parent="core",
         seed=[("and", SOCK_ZONE, RED)],
         fill=[("and", SOCK_TOP, ("part", "cuff"))], fill_from=[RED], fill_ink=8),
    dict(name="cane", pivot=(386, 468), parent="core",
         seed=[("and", CANE_ZONE, ("or", RED, CANE_W))],
         fill=[("and", STICK, ("or", ("part", "cuff"), ("part", "teddy_paw"), ("part", "teddy")))],
         fill_from=[RED]),
    dict(name="present", pivot=(724, 462), parent="core",
         seed=[("and", PRESENT_ZONE, ("or", GOLD, GREEN, TEAL))],
         fill=[("and", BOX, ("part", "cuff"))], fill_from=[("or", GOLD, GREEN)]),
    dict(name="teddy", pivot=(486, 470), parent="core", ink=8,
         seed=[("and", TEDDY_ZONE, ("not", ARM_ZONE), ("not", ("grow", PAW_ZONE, 8)), LIGHT, ("not", CUFF_W), ("not", GREEN),
                ("not", TEAL))],
         fill=[("and", BODY, ("part", "cuff")),
               ("and", HEAD, ("grow", ("part", "teddy_arm"), 3)),
               ("and", BODY, ("grow", ("part", "teddy_arm"), 3)),
               ("and", SHOULDER, ("grow", ("part", "teddy_arm"), 3)),
               ("and", BODY, ("grow", ("part", "teddy_paw"), 3))], fill_from=[FUR]),
    dict(name="teddy_arm", pivot=(586, 292), parent="teddy", ink=10,
         seed=[("and", ARM_ZONE, LIGHT, ("not", GREEN), ("not", TEAL))]),
    dict(name="cuff", pivot=(520, 546), parent="core", ink=16,
         seed=[("and", CUFF_ZONE, ("or", CUFF_W, CYAN))],
         fill=[("and", CUFF_TOP, ("grow", ("part", "teddy_paw"), 2))], fill_from=[CUFF_W]),
    dict(name="teddy_paw", pivot=(404, 306), parent="teddy", ink=12,
         seed=[("and", PAW_ZONE, ("or", FUR, TAN))]),
]
