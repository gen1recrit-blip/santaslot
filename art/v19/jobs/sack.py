import json, sys
sys.path.insert(0, 'X:/art/v19/jobs')
from style import STYLE, FRAME, RIG
RAW = 'X:/art/v19/raw/'; OLD = 'X:/front/assets/flat/'
AS, AK = RAW + 'anchor_H2_a.png', RAW + 'anchor_L7_b.png'   # the chosen anchors: the shared style
# Santa's Sack (H1): on the board only when the sack feature lands it, and on the drums; redrawn so every board symbol
# is in the one style (2026-12-17)
desc = ("The subject: Santa's big round sack of rich red velvet, bulging full, its neck gathered and tied with a thick "
        "gold rope in a bow with two loose rope ends hanging down; out of its open top peek a few small wrapped presents "
        "(green with a red bow, blue with a gold bow) and a little brown teddy bear waving; a soft patch of snow on its "
        "shoulder. The sack sits on the ground, its bottom slightly squashed. ")
tail = ("The reference pictures show the subject to follow, and the finished symbols this one must match exactly in "
        "rendering, outline weight, gloss and sticker border.")
jobs = [dict(name=f'H1_{v}', aspect_ratio='1:1', background='transparent', refs=[OLD + 'H1.webp', AS, AK],
             prompt=STYLE + desc + FRAME + RIG + tail) for v in 'ab']
json.dump(jobs, open('X:/art/v19/jobs/sack.json', 'w'), indent=1)
print(len(jobs), 'jobs')
