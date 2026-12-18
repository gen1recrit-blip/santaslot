import json, sys
sys.path.insert(0, 'X:/art/v19/jobs')
from style import STYLE, FRAME, RIG
RAW = 'X:/art/v19/raw/'; ICONS = 'X:/art/v19/icons/'
AK, AS = RAW + 'anchor_L7_b.png', RAW + 'anchor_H2_a.png'   # the chosen anchors: the shared style
# The Wild in a box (owner, 2026-12-17: "Get rid of the star for the wild and just make it say wild in a box like the
# FS and XFS and animate it like the FS / XFS"). Two pictures on one canvas like the scatters: the rounded box and the
# word that jumps out of it. Gold, the Wild's colour since the star, so it stands apart from the candy-cane FS and the
# ice XFS on the board.
S = {
 'W_letters': ([ICONS + 'BS_letters.png', AK],
   "The subject: the four letters W, I, L and D side by side, spelling WILD, with a small clear gap between each letter "
   "so no two letters touch. Each is a fat chunky 3D block letter in shining glossy warm metallic gold with a deep "
   "darker amber-orange extruded side, crisp white highlights and a few twinkling sparkle glints, and a soft little cap "
   "of snow on its top. Only the four letters W I L D, nothing else. The word must be spelled exactly W-I-L-D and read "
   "clearly. "),
 'W_box': ([ICONS + 'BS_box.png', ICONS + 'ES_box.png', AK],
   "The subject: an empty rounded-corner square box seen straight from the front, like a little stage. Its thick "
   "rounded border is glossy shining warm gold, with a string of small colourful Christmas light bulbs (red, green, "
   "blue, yellow, purple) on a dark green wire wrapped loosely around the border, a soft cap of snow along its top "
   "edge. Inside the border, a recessed deep candy-apple red velvet panel lit softly from the top, with a faint warm "
   "glow. Completely empty inside: no letters, no text, no objects in it. "),
}
jobs = []
for sid, (refs, desc) in S.items():
    wide = sid.endswith('_letters')
    frame = FRAME.replace('the square canvas', 'the wide canvas') if wide else FRAME
    rig = '' if sid.endswith('_box') else RIG
    tail = ("The reference pictures show the finished symbols this one must match exactly in rendering, outline "
            "weight, gloss and sticker border" + (", and the box family it belongs to (same shape and proportions)."
                                                  if sid.endswith('_box') else "."))
    for v in 'ab':
        jobs.append(dict(name=f'{sid}_{v}', aspect_ratio='3:2' if wide else '1:1', background='transparent',
                         refs=refs, prompt=STYLE + desc + frame + rig + tail))
json.dump(jobs, open('X:/art/v19/jobs/wild_box.json', 'w'), indent=1)
print(len(jobs), 'jobs')
