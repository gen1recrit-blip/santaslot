# L9, the letter J: a chunky gold glitter J, a snow cap on its top bar, a red satin ribbon round the bar (the band)
# tied in a big bow at the front, two ribbon tails hanging free from the knot (the right one across the stem).
# Seeds are the picture's own ink-bounded regions (traced), so every border falls in the middle of an ink line.
GOLD = ("hsv", 8, 40, 110, 255, 70, 255)
RED = ("hsv", 165, 7, 120, 255, 60, 255)

SNOW = [("poly", [(804, 212), (789, 183), (787, 154), (767, 126), (741, 111), (707, 110), (680, 87), (642, 74), (617, 74),
                  (588, 81), (541, 111), (473, 91), (427, 96), (409, 105), (386, 126), (351, 129), (322, 144), (301, 165),
                  (284, 201), (284, 217), (291, 226), (299, 217), (314, 218), (330, 212), (358, 185), (378, 181), (409, 201),
                  (440, 199), (455, 224), (482, 233), (510, 220), (536, 180), (552, 167), (566, 165), (598, 179), (617, 180),
                  (655, 165), (685, 181), (725, 171), (747, 196), (772, 199), (788, 223), (790, 237), (800, 230)])]
BAND = [("poly", [(329, 280), (298, 283), (286, 290), (284, 354), (290, 362), (290, 356), (297, 350), (332, 348), (319, 326),
                  (320, 304)]),
        ("poly", [(704, 266), (713, 310), (696, 344), (755, 342), (773, 347), (780, 356), (786, 269), (768, 262)])]
BOW = [("poly", [(354, 240), (330, 302), (328, 323), (334, 338), (355, 360), (371, 369), (395, 369), (471, 338), (469, 326),
                 (429, 330), (428, 320), (417, 313), (419, 307), (469, 317), (471, 306), (465, 303), (465, 293), (474, 293),
                 (482, 282), (461, 262), (433, 243), (396, 229), (372, 229)]),
       ("poly", [(663, 213), (642, 212), (619, 218), (571, 249), (547, 282), (547, 295), (552, 288), (560, 294), (549, 306),
                 (549, 324), (563, 325), (563, 331), (551, 332), (552, 336), (596, 357), (631, 366), (659, 364), (681, 349),
                 (698, 326), (704, 301), (686, 233), (677, 220)]),
       ("poly", [(499, 277), (486, 287), (479, 302), (477, 330), (481, 344), (488, 352), (501, 356), (541, 350), (545, 344),
                 (540, 319), (543, 280), (533, 275)])]
TAIL_L = [("poly", [(462, 351), (409, 378), (380, 379), (356, 422), (325, 447), (246, 456), (207, 474), (186, 497), (175, 517),
                    (165, 548), (160, 587), (181, 573), (202, 567), (231, 613), (241, 570), (256, 545), (282, 526), (341, 512),
                    (365, 497), (383, 473), (422, 398)])]
TAIL_R = [("poly", [(553, 346), (571, 374), (605, 467), (648, 521), (642, 424), (630, 380), (622, 373), (584, 365)]),
          ("poly", [(645, 395), (652, 427), (655, 512), (662, 547), (678, 572), (724, 609), (745, 632), (760, 659), (769, 702),
                    (806, 634), (839, 643), (861, 657), (859, 599), (852, 576), (837, 550), (821, 534), (799, 521), (745, 508),
                    (717, 494), (696, 470), (672, 417)])]
RIBBON = ("or",) + tuple(BAND + BOW + TAIL_L + TAIL_R)
# the gold underside of the bar left of the stem (cut off from the J by the band end, the bow and the left tail)
BAR_L = [("poly", [(300, 359), (302, 371), (312, 377), (368, 377), (339, 357)]), ("poly", [(307, 384), (320, 394), (358, 396), (362, 388)])]

# the J's own silhouette (the outer edge of its ink line), where the snow, the bow and the tails hide it
J = ("poly", [(284, 165), (785, 165), (790, 262), (782, 372), (768, 398), (748, 412), (705, 420), (657, 420), (657, 720),
              (438, 720), (438, 426), (400, 412), (350, 405), (300, 390), (282, 370), (279, 300)])
# the band's strip across the bar's front, where the bow hides it
BAND_STRIP = ("poly", [(280, 272), (800, 253), (800, 356), (280, 363)])
# the tails running on under the bow to the knot
TAIL_L_EXT = ("poly", [(372, 392), (392, 362), (468, 322), (516, 306), (530, 336), (476, 372), (430, 404)])
TAIL_R_EXT = ("poly", [(530, 312), (566, 314), (612, 344), (634, 382), (600, 392), (548, 356), (524, 340)])

ROOT, CORE = (440, 966), (500, 520)
BONES = [dict(name="hang", pivot=(520, 150), parent="core")]      # what the J swings from (its top)
PARTS = [
    dict(name="letter", pivot=(480, 560), parent="hang",
         seed=[("and", GOLD, ("not", ("grow", RIBBON, 4)), ("not", ("grow", SNOW[0], 4)), ("not", ("grow", ("or",) + tuple(BAR_L), 6)))],
         fill=[("and", J, ("grow", ("part", "snow"), 3)), ("and", J, ("grow", ("part", "bow"), 3)),
               ("and", J, ("grow", ("part", "tail_l"), 3)), ("and", J, ("grow", ("part", "tail_r"), 3))],
         fill_from=[GOLD], fill_ink=7),
    dict(name="bar_l", pivot=(340, 380), parent="letter", seed=BAR_L),
    dict(name="band", pivot=(540, 310), parent="letter", seed=BAND,
         fill=[("and", BAND_STRIP, ("grow", ("part", "bow"), 3))], fill_from=[RED], fill_ink=7),
    dict(name="snow", pivot=(545, 205), parent="letter", seed=SNOW, ink=10),
    dict(name="tail_l", pivot=(482, 340), parent="hang", seed=TAIL_L, ink=10,
         fill=[("and", TAIL_L_EXT, ("grow", ("part", "bow"), 3))], fill_from=[RED], fill_ink=7),
    dict(name="tail_r", pivot=(538, 342), parent="hang", seed=TAIL_R, ink=10,
         fill=[("and", TAIL_R_EXT, ("grow", ("part", "bow"), 3))], fill_from=[RED], fill_ink=7),
    dict(name="bow", pivot=(511, 316), parent="hang", seed=BOW, ink=10),
]
