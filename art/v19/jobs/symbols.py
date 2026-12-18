import json, sys
sys.path.insert(0, 'X:/art/v19/jobs')
from style import STYLE, FRAME, RIG
R = 'X:/art/v19/ref/'; RAW = 'X:/art/v19/raw/'; OLD = 'X:/front/assets/flat/'
AK, AS = RAW + 'anchor_L7_b.png', RAW + 'anchor_H2_a.png'   # the chosen anchors: the shared style
LET = "No other letters, numbers or words. The letter must read instantly at a small size. "
S = {
 'L6': ([R + 'owner_xmas_graffiti.webp', AK],
   "The subject: the capital letter A in fat wild graffiti lettering (the lettering of the first reference picture): a "
   "rounded, chunky candy-apple red letter with a deep dark-red extruded side, a white inner highlight line and white "
   "sparkle glints, glossy; thick red paint drips run down from its two feet; a sprig of holly with red berries is tucked "
   "on its peak; a shiny green Christmas bauble hangs from the middle of its crossbar on a short gold thread, swinging "
   "free below it. " + LET),
 'L8': ([R + 'owner_ice_gothic.webp', AK],
   "The subject: the capital letter Q made of cracked frosty ice in a bold gothic style (the lettering of the first "
   "reference picture), tinted violet-purple like amethyst ice: glossy, with white frost cracks, a deep darker purple "
   "extruded side, a soft cap of snow on its top, a row of sharp icicles hanging from its lower edge, and the Q's tail "
   "a long curling icicle. Still a clear, bold, round Q. " + LET),
 'L9': ([AK],
   "The subject: the capital letter J as one big chunky 3D block letter in shining warm metallic gold with glitter "
   "sparkles, a deep darker-gold extruded side, glossy; a red satin ribbon is tied round its top bar in a big bow, its "
   "two ribbon tails fluttering down free beside the letter; a soft cap of snow on the top. " + LET),
 'L10': ([R + 'owner_2026_hat.webp', R + 'owner_ice_block.webp', AK],
   "The subject: the number 10 as chunky 3D ice-block numerals (the lettering of the first reference picture): glassy "
   "icy cyan blue ice with frosty white streaks and a deep darker blue extruded side; a red Santa hat with white fur "
   "trim sits on the top of the 1, its floppy tip with a white pom-pom hanging over towards the 0. Only the two "
   "characters 1 and 0. No other letters, numbers or words. "),
 'H3': ([OLD + 'H3.webp', AS],
   "The subject: a lush, cheerful Christmas tree in three distinct stacked tiers of evergreen branches (each tier a "
   "clear separate shape overlapping the one below), hung with shiny red, gold and blue baubles and a few glowing "
   "light bulbs, a sparkling gold star on its top, standing in a round red pot tied with a gold ribbon. "),
 'H4': ([OLD + 'H4.webp', AS],
   "The subject: a happy reindeer, head and neck, facing the viewer with a big grin, big shiny eyes, a glowing round "
   "red nose, two floppy ears, and two big branching antlers with a string of glowing colourful Christmas lights "
   "draped across them and a sprig of holly on one antler; a red scarf round the neck. Warm brown fur with a cream "
   "muzzle. "),
 'H6': ([OLD + 'H6.webp', AS],
   "The subject: a gingerbread man cookie character, golden-brown baked dough with darker baked edges, white icing "
   "piping squiggles on his wrists and ankles, an icing smile and eyebrows, big shiny eyes, rosy cheeks, three red "
   "gumdrop buttons and a little red bow tie. Standing with legs apart, both arms held out from the body (one raised "
   "in a cheer), clear of the body. "),
 'H7': ([OLD + 'H7.webp', AS],
   "The subject: a red velvet Christmas stocking with a thick fluffy white cuff, stuffed full: a small brown teddy bear "
   "peeking out of the top waving, a red and white candy cane and a small green wrapped present with a gold bow poking "
   "out beside it. The stocking's toe points to the right. "),
 'W': ([OLD + 'W.webp', AS],
   "The subject: a happy golden star character (five chunky rounded points, glossy warm gold, a cute face with big shiny "
   "eyes and a wide smile, rosy cheeks, a soft cap of snow on its top point), and in front of its lower half the word "
   "WILD in bold fat candy-apple red graffiti letters with a white outline and glossy highlights. The word WILD must be "
   "spelled exactly W-I-L-D and read clearly. "),
 'M': ([OLD + 'M.webp', AS],
   "The subject: a Christmas present: a square box wrapped in glossy candy-apple red paper, tied with a wide shiny gold "
   "ribbon crossing it, a big gold bow on top. The box's lid is a separate slightly wider lid sitting on top. Seen from "
   "the front and a little above. "),
 'BS_letters': ([OLD + 'BS.webp', AK],
   "The subject: the two letters F and S side by side with a small gap between them, each a fat chunky 3D letter "
   "striped like a candy cane (glossy red and white diagonal stripes) with a deep darker red extruded side; a sprig of "
   "holly with red berries on the top of the F and a soft cap of snow on both letters. Only the letters F and S, "
   "nothing else. The letters must read clearly. "),
 'ES_letters': ([OLD + 'ES.webp', R + 'owner_ice_block.webp', AK],
   "The subject: the three letters X, F and S side by side with a small gap between each, in chunky glossy frozen ice "
   "lettering: pale icy cyan blue ice with white frost streaks, a deep darker blue extruded side, little sharp icicles "
   "hanging under each letter and a few twinkling sparkles. Only the letters X F S, nothing else. The letters must read "
   "clearly. "),
 'BS_box': ([AK, AS],
   "The subject: an empty rounded-corner square box seen straight from the front, like a little stage. Its thick "
   "rounded border is a glossy red and white candy cane stripe, with a soft cap of snow along its top edge and a sprig "
   "of holly with red berries on its top left corner. Inside the border, a recessed deep evergreen green velvet panel "
   "lit softly from the top. Completely empty inside: no letters, no text, no objects in it. "),
 'ES_box': ([AK, AS],
   "The subject: an empty rounded-corner square box seen straight from the front, like a little stage. Its thick "
   "rounded border is glossy translucent cyan ice with white frost cracks, a soft cap of snow along its top edge and a "
   "row of sharp icicles hanging from its bottom edge. Inside the border, a recessed deep midnight blue panel with a "
   "faint frosty glow and a few tiny snowflakes. Completely empty inside: no letters, no text, no objects in it. "),
}
jobs = []
for sid, (refs, desc) in S.items():
    wide = sid.endswith('_letters')
    frame = FRAME.replace('the square canvas', 'the wide canvas') if wide else FRAME
    rig = '' if sid.endswith('_box') else RIG
    tail = ("The reference pictures show the subject and the lettering to follow, and the finished symbols this one must "
            "match exactly in rendering, outline weight, gloss and sticker border.")
    for v in 'ab':
        jobs.append(dict(name=f'{sid}_{v}', aspect_ratio='3:2' if wide else '1:1', background='transparent',
                         refs=refs, prompt=STYLE + desc + frame + rig + tail))
json.dump(jobs, open('X:/art/v19/jobs/symbols.json', 'w'), indent=1)
print(len(jobs), 'jobs')
