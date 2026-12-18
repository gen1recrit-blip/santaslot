import json, sys
sys.path.insert(0, 'X:/art/v19/jobs')
from style import STYLE, FRAME, RIG
R = 'X:/art/v19/ref/'
K = ("The subject: the capital letter K as one big chunky 3D block letter. Its front face is glossy evergreen green, its "
     "deep extruded sides are candy-apple red (the lettering of the second reference picture: green block letters with "
     "red sides). A string of glowing Christmas light bulbs (red, yellow, blue, green, purple) on a dark green wire wraps "
     "loosely once around the letter, and its loose end hangs free off the lower right with three bulbs dangling. A soft "
     "cap of snow sits on the top of the letter's upright stroke. No other letters, no words. ")
H2 = ("The subject: a cheerful snowman character. Two stacked round snowballs (a big round body, a smaller round head), "
      "snow white with icy blue shading, three coal buttons, big friendly shiny eyes, a coal-dot smile and a carrot nose. "
      "A red and green striped knitted scarf round his neck with one end hanging down his side. A black top hat with a red "
      "band and a sprig of holly, tilted a little. Two twig stick arms reaching out to the sides, clear of the body, one "
      "of them raised in a wave, with little twig fingers. ")
jobs = []
for v in 'ab':
    jobs.append(dict(name=f'anchor_L7_{v}', aspect_ratio='1:1', background='transparent',
                     refs=[R + 'owner_xmas_lights.png', R + 'owner_ice_block.webp'], prompt=STYLE + K + FRAME + RIG +
                     "The first reference picture shows the letter style; the second shows the chunky 3D depth and gloss to match."))
    jobs.append(dict(name=f'anchor_H2_{v}', aspect_ratio='1:1', background='transparent',
                     refs=['X:/front/assets/flat/H2.webp', R + 'owner_xmas_graffiti.webp'], prompt=STYLE + H2 + FRAME + RIG +
                     "The first reference picture is the old snowman (same character, redraw him far richer); the second shows "
                     "the bold graffiti-sticker rendering, outlines and gloss to match."))
json.dump(jobs, open('X:/art/v19/jobs/anchors.json', 'w'), indent=1)
print(len(jobs), 'jobs')
