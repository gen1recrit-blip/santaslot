# The reindeer: a grinning head (the holly sprig and the string of lights across its brow are its own) with a glowing
# red nose, floppy ears, two branching antlers hung with coloured bulbs, a bulb dangling on its wire below the left
# ear, and a red-and-green scarf round the neck whose end hangs down in front. Everything on the head rides a holder
# bone, `skull` (pivoting at the neck, where the head sits in the scarf), so a head bob or shake carries the ears and
# antlers; each part's own bone only does its own move (a flop, a wobble, its pop).
LIGHT = ("hsv", 0, 180, 0, 255, 70, 255)
GREEN = ("hsv", 38, 80, 120, 255, 60, 255)
RED = ("or", ("hsv", 168, 180, 150, 255, 90, 255), ("hsv", 0, 8, 150, 255, 90, 255))
SKIN = ("hsv", 10, 25, 60, 255, 120, 255)           # the brown fur and the tan muzzle (not the nose's red glow)
FUR = ("hsv", 6, 22, 150, 255, 90, 255)             # brown (antlers, the backs of the ears)
PINK = ("hsv", 0, 10, 100, 190, 150, 255)
KNIT = ("or", RED, GREEN)

HOLLY = [(296, 350), (330, 312), (380, 305), (420, 330), (474, 318), (484, 360), (476, 420), (466, 470), (436, 516),
         (390, 512), (338, 518), (294, 500), (290, 460), (296, 420)]
HOLLY_GREEN = ("hsv", 35, 85, 100, 255, 30, 255)
BULBS_HEAD = [("ellipse", 505, 400, 42, 46), ("ellipse", 697, 384, 52, 46)]     # the blue and the purple on the brow
HEAD = [(430, 330), (470, 318), (520, 300), (600, 300), (612, 345), (650, 350), (690, 365), (700, 420), (720, 500),
        (745, 560), (775, 620), (765, 700), (735, 760), (700, 782), (630, 794), (540, 791), (470, 777), (430, 760),
        (370, 720), (340, 650),
        (338, 560), (350, 515), (400, 500), (440, 460)]
ANTLER_L = [(60, 30), (420, 20), (450, 250), (430, 300), (400, 308), (350, 310), (300, 335), (292, 380), (230, 390),
            (205, 394), (182, 420), (176, 448), (60, 452)]
ANTLER_R = [(595, 150), (700, 20), (965, 40), (965, 420), (900, 420), (850, 392), (820, 362), (760, 352), (720, 348),
            (690, 340), (650, 338), (612, 340), (600, 300)]
EAR_L = [(190, 404), (295, 398), (316, 440), (330, 482), (338, 522), (300, 546), (230, 542), (186, 470)]
EAR_R = [(705, 400), (760, 366), (838, 366), (842, 430), (800, 502), (740, 506), (712, 470)]
BULB_L = [(205, 515), (242, 515), (304, 552), (304, 645), (230, 645), (205, 582)]
SCARF_END = [(345, 775), (452, 782), (470, 802), (468, 958), (440, 986), (270, 982), (260, 930), (300, 842), (330, 800)]
SCARF_L = [(222, 690), (326, 690), (334, 760), (322, 840), (292, 842), (238, 800)]
SCARF_R = [(482, 812), (650, 815), (745, 798), (778, 806), (778, 932), (620, 966), (482, 962)]

# what the parts in front hide, continued on: the chin and neck under the scarf, the skin under the nose, each ear's
# root and each antler's base under the head
CHIN = ("ellipse", 552, 690, 216, 116)
NOSE = ("ellipse", 686, 620, 66, 61)
EAR_L_ROOT = [(280, 392), (350, 408), (404, 452), (404, 522), (346, 548), (300, 542), (290, 470)]
EAR_R_ROOT = [(684, 380), (742, 360), (764, 400), (752, 502), (702, 502), (680, 440)]
ANTLER_L_BASE = [(330, 296), (424, 286), (466, 326), (456, 402), (404, 424), (342, 384)]
ANTLER_R_BASE = [(606, 296), (726, 296), (730, 384), (640, 388), (604, 350)]
SCARF_BEHIND = [[(430, 776), (500, 780), (500, 968), (420, 968)], [(312, 752), (372, 766), (360, 870), (300, 860)]]

ROOT, CORE = (512, 978), (535, 560)
BONES = [dict(name="skull", pivot=(545, 790), parent="core")]
PARTS = [
    dict(name="bulb_l", pivot=(224, 514), parent="skull", ink=6,
         seed=[("and", ("poly", BULB_L), LIGHT), ("and", ("rect", 203, 494, 247, 522), GREEN)]),
    dict(name="ear_l", pivot=(336, 466), parent="skull", ink=8,
         seed=[("and", ("poly", EAR_L), LIGHT, ("not", ("poly", HOLLY)))],
         fill=[("and", ("poly", EAR_L_ROOT), ("or", ("part", "head"), ("part", "antler_l")))], fill_from=[("or", PINK, FUR)]),
    dict(name="ear_r", pivot=(724, 442), parent="skull", ink=8,
         seed=[("and", ("poly", EAR_R), LIGHT)],
         fill=[("and", ("poly", EAR_R_ROOT), ("or", ("part", "head"), ("part", "antler_r")))], fill_from=[("or", PINK, FUR)]),
    dict(name="antler_l", pivot=(410, 330), parent="skull", ink=8,
         seed=[("and", ("poly", ANTLER_L), LIGHT)],
         fill=[("and", ("poly", ANTLER_L_BASE), ("part", "head"))], fill_from=[FUR]),
    dict(name="antler_r", pivot=(662, 342), parent="skull", ink=8,
         seed=[("and", ("poly", ANTLER_R), LIGHT)],
         fill=[("and", ("poly", ANTLER_R_BASE), ("part", "head"))], fill_from=[FUR]),
    dict(name="head", pivot=(545, 560), parent="skull", ink=6,
         seed=[("and", ("poly", HEAD), LIGHT, ("not", NOSE)), ("and", ("poly", HOLLY), ("or", HOLLY_GREEN, RED)),
               *[("and", b, LIGHT) for b in BULBS_HEAD]],
         fill=[("and", CHIN, ("or", ("part", "scarf"), ("part", "scarf_end"))),
               ("and", ("ellipse", 686, 620, 94, 88), ("grow", ("part", "nose"), 3))],
         fill_from=[SKIN]),
    dict(name="nose", pivot=(686, 620), parent="skull", ink=8,
         seed=[("and", ("ellipse", 686, 620, 56, 51), ("or", RED, ("hsv", 0, 20, 200, 255, 200, 255)))]),
    dict(name="scarf", pivot=(530, 870), parent="core", ink=6,
         seed=[("and", ("poly", SCARF_L), LIGHT), ("and", ("poly", SCARF_R), LIGHT)],
         fill=[("and", ("poly", q), ("part", "scarf_end")) for q in SCARF_BEHIND], fill_from=[KNIT], fill_ink=0),
    dict(name="scarf_end", pivot=(400, 792), parent="core", ink=8,
         seed=[("and", ("poly", SCARF_END), LIGHT), ("and", ("poly", [(336, 752), (470, 786), (478, 812), (330, 800)]), KNIT)]),
]
