# Santa's Sack: a bulging red velvet sack tied with a gold rope bow (its two ends hang loose), presents and a waving
# teddy peeking out of its open top, a patch of snow on its shoulder.
RED = ("hsv", 170, 6, 200, 255, 40, 255)
GOLD_GIFT = ("hsv", 18, 36, 110, 255, 170, 255)
BROWN = ("hsv", 3, 16, 120, 255, 60, 250)
GOLD = ("hsv", 14, 36, 110, 255, 140, 255)
GREEN = ("hsv", 40, 88, 90, 255, 50, 255)
BLUE = ("hsv", 88, 120, 110, 255, 50, 255)
SNOW = ("or", ("hsv", 75, 140, 0, 140, 170, 255), ("hsv", 0, 180, 0, 25, 200, 255))
LIGHT = ("hsv", 0, 180, 0, 255, 90, 255)                     # not ink
GIFTS = ("poly", [(150, 40), (640, 30), (640, 120), (612, 200), (606, 300), (618, 345), (594, 348), (517, 360), (440, 360),
                  (363, 345), (286, 329), (232, 314), (150, 300)])
TEDDY = ("poly", [(612, 92), (800, 92), (806, 200), (786, 262), (756, 292), (746, 360), (700, 372), (626, 368),
                  (612, 300), (606, 200)])
ARM = ("poly", [(772, 180), (856, 176), (862, 282), (806, 304), (760, 292), (768, 250)])
ROPE = ("poly", [(205, 415), (520, 396), (560, 376), (690, 392), (760, 356), (880, 372), (892, 470), (862, 522),
                 (760, 520), (735, 500), (660, 500), (600, 530), (520, 520), (300, 505), (205, 480)])
ENDS = ("poly", [(655, 492), (735, 492), (760, 540), (790, 600), (815, 650), (818, 730), (588, 730), (598, 650),
                 (618, 600), (640, 540)])
SACK = ("poly", [(170, 330), (290, 332), (440, 362), (600, 350), (700, 345), (800, 300), (838, 340), (842, 430),
                 (850, 520), (900, 620), (930, 760), (930, 900), (890, 990), (140, 990), (100, 900), (110, 720),
                 (150, 600), (200, 520), (210, 420)])
ROOT, CORE = (515, 985), (515, 640)
PARTS = [
    dict(name="gifts", pivot=(440, 362), parent="core", ink=8,
         seed=[("and", GIFTS, ("or", RED, GREEN, BLUE, GOLD_GIFT))],
         # their bottoms, down in the sack under its lip: in its shadow
         fill=[("and", ("poly", [(236, 300), (630, 300), (630, 385), (236, 365)]), ("part", "body"))],
         paint=(74, 10, 16), fill_ink=0),
    dict(name="teddy", pivot=(686, 372), parent="core", ink=8,
         seed=[("and", TEDDY, LIGHT, ("not", ("or", RED, BLUE, GREEN, GOLD_GIFT)))],
         fill=[("and", ("poly", [(612, 330), (756, 330), (756, 420), (612, 420)]), ("part", "body")),
               ("and", ("ellipse", 764, 284, 24, 20), ("part", "arm"))],
         fill_from=[BROWN]),
    dict(name="arm", pivot=(772, 290), parent="teddy", ink=8,
         seed=[("and", ARM, LIGHT, ("not", RED))]),
    dict(name="body", pivot=(515, 985), parent="core",
         seed=[("and", ("rect", 0, 280, 1024, 1024), ("not", ARM), ("not", GIFTS), RED),
               ("and", ("rect", 0, 280, 1024, 1024), ("not", TEDDY), ("not", ARM), ("not", GIFTS), SNOW)],
         fill=[("and", SACK, ("grow", ("part", "rope"), 3)),
               ("and", SACK, ("grow", ("part", "rope_end"), 3)),
               ("and", SACK, ("rect", 0, 338, 1024, 1024), ("grow", ("part", "teddy"), 3))],
         fill_from=[RED]),
    dict(name="rope", pivot=(694, 450), parent="core", ink=8,
         seed=[("and", ROPE, GOLD, ("not", ("and", ENDS, ("rect", 0, 530, 1024, 1024))))]),
    dict(name="rope_end", pivot=(694, 492), parent="rope", ink=8,
         seed=[("and", ENDS, ("rect", 0, 535, 1024, 1024), GOLD)]),
]
