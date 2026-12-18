# L7, the letter K: a green 3D block K with red extruded sides, a string of Christmas lights wrapped round it, its loose
# end (a wire and three bulbs: red, yellow, blue) hanging off the lower right, a snow cap on top of the upright.
# Skeleton: root > core > letter (with the wrapped lights), cap (pivot at its base on the upright; the upright's top is
# painted in under it), string_a (the loose wire from where it leaves the letter to the red bulb: it dangles) >
# string_b (the wire on down with the yellow and blue bulbs, pivot at the red bulb's socket: it dangles off string_a).
SNOW = ("hsv", 85, 130, 0, 170, 150, 255)            # the cap's icy blue shading
WHITE = ("hsv", 0, 180, 0, 40, 190, 255)
GREEN = ("hsv", 40, 90, 120, 255, 60, 255)
RED = ("hsv", 165, 8, 120, 255, 60, 255)
INK = ("hsv", 0, 180, 0, 255, 0, 45)
SHADE = ("or", ("hsv", 35, 95, 60, 255, 30, 255), ("hsv", 160, 10, 60, 255, 30, 255))   # the letter's dark green / red
CAP = ("poly", [(70, 50), (490, 50), (490, 192), (450, 204), (436, 210), (428, 204), (410, 196), (316, 194), (310, 234),
                (300, 242), (256, 242), (250, 230), (236, 222), (198, 220), (190, 234), (162, 244), (156, 296),
                (126, 302), (70, 292)])
STRING = ("poly", [(746, 612), (772, 604), (800, 590), (1000, 584), (1000, 1020), (700, 1020), (745, 850), (752, 816), (770, 780),
                   (790, 744), (806, 708), (793, 660), (770, 650), (744, 642)])
LOWER = ("poly", [(700, 712), (848, 712), (852, 750), (870, 762), (1000, 792), (1000, 1020), (700, 1020)])
ROOT, CORE = (470, 845), (450, 500)
PARTS = [
    dict(name="letter", pivot=(450, 500),
         seed=[("and", ("not", ("grow", CAP, 2)), ("not", STRING), ("all",)), ("and", CAP, SHADE),
               ("and", WHITE, ("poly", [(735, 560), (772, 560), (772, 604), (746, 612)]))],
         fill=[("and", ("poly", [(148, 140), (444, 140), (444, 262), (148, 262)]), ("grow", ("part", "cap"), 3))],
         fill_from=[GREEN, RED]),
    dict(name="string_a", pivot=(742, 624),
         seed=[("and", STRING, ("not", LOWER), ("all",))]),
    dict(name="string_b", pivot=(838, 708), parent="string_a",
         seed=[("and", STRING, LOWER, ("all",))]),
    dict(name="cap", pivot=(290, 214),
         seed=[("and", CAP, ("or", SNOW, WHITE, INK))]),
]
