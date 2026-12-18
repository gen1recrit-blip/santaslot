# L6, the letter A: a fat glossy red graffiti A, a red paint drip running down from each foot, a holly sprig with three
# berries on its peak, a green bauble hanging on a gold thread from the middle of its crossbar.
# Skeleton: root > core > letter (> under, a flat patch of the crossbar's underside behind the thread), drip_l, drip_r
# (pivots at their tops: they stretch with sy), bauble (pivot where its thread leaves the crossbar: it dangles), holly
# (pivot at its base on the peak; the letter's peak is painted in under it).
RED = ("hsv", 168, 10, 120, 255, 40, 255)          # the letter's red, its dark red sides too
BRIGHT = ("hsv", 168, 10, 150, 255, 150, 255)       # the lit red of the faces and the drips (not the dark sides)
GREEN = ("hsv", 30, 100, 80, 255, 30, 255)          # holly leaves (and their cyan rims)
GOLD = ("hsv", 12, 34, 60, 255, 100, 255)
BERRIES = ("or", ("ellipse", 473, 190, 30, 30), ("ellipse", 543, 163, 35, 35), ("ellipse", 523, 220, 40, 40))
HOLLY_AREA = ("poly", [(180, 60), (780, 60), (780, 200), (690, 232), (600, 244), (560, 262), (480, 262),
                       (440, 252), (400, 236), (330, 222), (180, 222)])
DRIP_L = ("rect", 207, 763, 246, 1024)               # the columns the drips hang in, below the feet's front faces
DRIP_R = ("rect", 703, 765, 741, 1024)
UNDER = ("rect", 436, 586, 534, 640)                 # the crossbar's dark underside, where the thread hangs over it
WHITE = ("hsv", 0, 180, 0, 50, 180, 255)
BAUBLE_SHAPE = ("or", ("rect", 468, 590, 502, 660), ("ellipse", 484, 668, 28, 24), ("rect", 438, 680, 532, 738),
                ("ellipse", 489, 840, 118, 118))  # thread, ring, cap, ball: its own white sticker lies round this
ROOT, CORE = (486, 952), (488, 520)
PARTS = [
    dict(name="letter", pivot=(488, 520),
         seed=[("and", RED, ("not", ("grow", BERRIES, 6)), ("rect", 0, 236, 1024, 1024),
                ("not", ("and", BRIGHT, ("or", DRIP_L, DRIP_R))), ("not", UNDER)),
               ("and", GOLD, ("rect", 460, 440, 512, 590)),          # the thread's loop over the crossbar stays painted on
               ("and", WHITE, ("rect", 380, 630, 600, 650), ("not", ("rect", 456, 600, 514, 660))),
               ("and", WHITE, ("rect", 300, 630, 680, 830), ("not", ("grow", BAUBLE_SHAPE, 22)))],
         fill=[("and", ("poly", [(318, 312), (392, 214), (440, 194), (592, 194), (634, 214), (712, 312)]),
                ("grow", ("part", "holly"), 3))],
         fill_from=[RED]),
    dict(name="under", pivot=(488, 520), parent="letter",        # a patch of the underside: flat dark red under the thread
         seed=[("and", RED, UNDER, ("not", BRIGHT))],
         fill=[("and", ("rect", 440, 592, 530, 634), ("grow", ("part", "bauble"), 3))], paint=(95, 0, 6), fill_ink=0),
    dict(name="drip_l", pivot=(226, 762), ink=6,
         seed=[("and", ("rect", 210, 770, 243, 918), BRIGHT)]),
    dict(name="drip_r", pivot=(721, 764), ink=6,
         seed=[("and", ("rect", 706, 772, 737, 942), BRIGHT)]),
    dict(name="bauble", pivot=(485, 594), ink=6,
         seed=[("and", ("rect", 466, 598, 504, 680), GOLD), ("and", ("rect", 430, 660, 540, 742), GOLD),
               ("ellipse", 489, 840, 104, 104), ("and", WHITE, ("grow", BAUBLE_SHAPE, 10), ("rect", 0, 656, 1024, 1024))]),
    dict(name="holly", pivot=(512, 246), ink=6,
         seed=[("and", HOLLY_AREA, GREEN), ("and", BERRIES, RED)]),
]
