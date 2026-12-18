# L8, the letter Q: a violet cracked-ice gothic Q, a snow cap on top, a frosty band round its foot with a row of icicles
# hanging from it, its tail a curling hook of ice (with a long icicle under it) off the lower right.
# Skeleton: root > core > letter (the ring and its frost band; its top painted in under the cap, its tail's base under
# the tail), cap (pivot at its base on the ring), tail (pivot at its join with the ring: it sways), ice_l / ice_r (the
# icicles under the ring, left and middle, pivots along their tops: they shiver and stretch).
VIOLET = ("hsv", 116, 165, 60, 255, 25, 255)
ICE = ("hsv", 80, 118, 0, 255, 90, 255)
WHITE = ("hsv", 0, 180, 0, 35, 190, 255)
INK = ("hsv", 0, 180, 0, 255, 0, 45)
CAP = ("poly", [(240, 40), (810, 40), (810, 200), (745, 250), (700, 260), (650, 258), (630, 238), (600, 226), (570, 218),
                (556, 210), (540, 198), (520, 198), (500, 230), (480, 240), (450, 242), (410, 238), (402, 264),
                (364, 268), (358, 242), (300, 242), (298, 264), (260, 266), (240, 240)])
TAIL = ("poly", [(682, 700), (716, 700), (736, 680), (752, 650), (790, 635), (910, 630), (910, 1010), (682, 1010)])
ICE_L = ("or", ("poly", [(242, 700), (276, 700), (278, 740), (290, 760), (292, 796), (228, 796), (226, 760), (240, 740)]),
         ("poly", [(336, 738), (393, 738), (394, 768), (408, 782), (404, 902), (336, 902), (320, 792), (334, 764)]))
ICE_R = ("or", ("poly", [(432, 728), (494, 728), (488, 758), (484, 772), (500, 790), (494, 876), (436, 876), (418, 800),
                         (432, 772)]),
         ("poly", [(556, 736), (588, 736), (590, 770), (590, 806), (546, 806), (552, 766)]),
         ("poly", [(598, 762), (638, 762), (639, 796), (646, 808), (644, 882), (598, 882), (588, 805), (594, 790)]))
ROOT, CORE = (520, 960), (512, 480)
PARTS = [
    dict(name="letter", pivot=(512, 480),
         seed=[("and", ("not", ("grow", CAP, 2)), ("not", TAIL), ("not", ICE_L), ("not", ICE_R), ("all",)),
               ("and", ("or", CAP, ICE_L, ICE_R), VIOLET)],
         fill=[("and", ("poly", [(222, 300), (254, 222), (330, 172), (450, 148), (570, 148), (690, 174), (770, 230),
                                 (800, 300)]), ("grow", ("part", "cap"), 3)),
               ("poly", [(640, 680), (688, 676), (702, 700), (710, 740), (704, 782), (690, 812), (668, 832), (640, 836)])],
         fill_from=[VIOLET]),
    dict(name="tail", pivot=(684, 745),
         seed=[("and", TAIL, ("all",))]),
    dict(name="ice_l", pivot=(330, 724), ink=6,
         seed=[("and", ICE_L, ("or", ICE, WHITE))]),
    dict(name="ice_r", pivot=(540, 740), ink=6,
         seed=[("and", ICE_R, ("or", ICE, WHITE))]),
    dict(name="cap", pivot=(500, 232),
         seed=[("and", CAP, ("or", ICE, WHITE, INK))]),
]
