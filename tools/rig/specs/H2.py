# The snowman: three snowballs stacked (base, mid, head), the hat on his head, the scarf round his neck with its end
# hanging, two twig arms from behind the middle ball.
TWIG = ("hsv", 3, 24, 120, 255, 40, 255)          # orange-brown
SNOW = ("or", ("hsv", 85, 140, 0, 140, 150, 255), ("hsv", 0, 180, 0, 22, 170, 255))   # icy blue to white (and the sticker edge)
RED, GREEN = ("hsv", 170, 8, 120, 255, 110, 255), ("hsv", 40, 85, 100, 255, 90, 255)
CARROT = ("and", ("poly", [(560, 315), (705, 315), (705, 385), (560, 385)]), ("hsv", 0, 30, 150, 255, 150, 255))
HAT = ("poly", [(230, 170), (420, 20), (580, 20), (700, 230), (700, 255), (610, 253), (540, 248), (470, 248),
                (410, 266), (348, 328), (326, 430), (240, 420)])
ROOT, CORE = (516, 972), (512, 600)
PARTS = [
    dict(name="arm_l", pivot=(392, 600), parent="core", ink=10,
         seed=[("and", ("poly", [(110, 380), (330, 380), (430, 580), (430, 660), (320, 660), (110, 540)]), TWIG),
               ("and", ("rect", 310, 520, 420, 610), TWIG)],
         fill=[("and", ("poly", [(372, 572), (440, 612), (424, 646), (356, 606)]), ("part", "mid"))], fill_from=[TWIG]),
    dict(name="arm_r", pivot=(694, 566), parent="core", ink=10,
         seed=[("and", ("poly", [(700, 200), (940, 200), (940, 420), (730, 610), (660, 580)]), TWIG)],
         fill=[("and", ("poly", [(688, 536), (716, 556), (684, 624), (656, 604)]), ("part", "mid"))], fill_from=[TWIG]),
    dict(name="base", pivot=(516, 900), parent="core",
         seed=[("and", ("ellipse", 516, 836, 262, 160), ("rect", 0, 702, 1024, 1024), SNOW)],
         fill=[("and", ("ellipse", 516, 836, 256, 150), ("part", "scarf_end"))], fill_from=[SNOW]),
    dict(name="mid", pivot=(510, 690), parent="core",
         seed=[("and", ("ellipse", 506, 604, 192, 132), ("rect", 0, 470, 1024, 676), SNOW)],
         fill=[("and", ("ellipse", 506, 604, 182, 118), ("grow", ("part", "scarf_end"), 2))], fill_from=[SNOW]),
    dict(name="head", pivot=(510, 478), parent="core",
         seed=[("and", ("ellipse", 510, 372, 168, 150), ("not", HAT), ("rect", 0, 0, 1024, 470), SNOW), CARROT],
         fill=[("and", ("ellipse", 510, 368, 162, 150), ("grow", ("part", "hat"), 2)),
               ("and", ("ellipse", 510, 368, 162, 150), ("grow", ("part", "scarf_wrap"), 2))], fill_from=[SNOW]),
    dict(name="scarf_wrap", pivot=(520, 500), parent="core", ink=6,
         seed=[("and", ("poly", [(330, 425), (710, 425), (710, 560), (520, 560), (470, 540), (330, 530)]), ("or", RED, GREEN))]),
    dict(name="scarf_end", pivot=(418, 536), parent="scarf_wrap", ink=14,
         seed=[("and", ("poly", [(320, 552), (505, 552), (505, 815), (320, 815)]), ("or", RED, GREEN))]),
    dict(name="hat", pivot=(478, 300), parent="head", ink=10, own_scale=True,
         seed=[("and", HAT, ("not", SNOW))]),
]
