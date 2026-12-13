"""What the generator is asked for (Mr. & Mrs. Claus, 2026-12-12: owner, "sound effects are too repetitive and low
quality"). Each entry: raw name -> (prompt, takes, kind). Every prompt is prefixed with PREFIX. The kind drives the
high-pass / low-pass / gate in analyze.py.

The palette (the owner's standing rule, 2026-11-30): a snowed-in wooden bar and cabin - soft wood, snow, paper, cloth,
mugs, cork, the fireplace. NO bells, NO jingles or sleigh bells, NO voices, nothing shrill. The pitched parts are
synthesised (cabin.py: marimba, kalimba, a soft celesta-like mallet) in the music's key, so nothing here asks for a
note."""

PREFIX = 'Sound effect only, no voice, no music, no bells: '

S = {
    # ---- wood: the bar top, boxes, the hearth ----
    'bar_knock':    ('a knuckle rapping once on a thick wooden bar top, one warm hollow wooden knock, close up, dry room', 8, 'foley'),
    'wood_tap':     ('a fingertip tapping once on a small wooden box, one tiny soft wooden tick, close up, dry room', 8, 'foley'),
    'wood_block':   ('a soft felt mallet striking a wooden block once, one warm round wooden tock, close up, dry room', 8, 'foley'),
    'log_drop':     ('a split firewood log dropped onto a stone hearth, one heavy dull wooden thud, close up', 6, 'foley'),
    'wood_latch':   ('a small wooden cabinet latch flipped shut, one soft wooden click-clack, close up, dry room', 6, 'foley'),
    'switch_click': ('an old Bakelite light switch flipped on, one solid plastic clack, close up, dry room', 8, 'foley'),
    'drawer':       ('a wooden drawer pushed shut, a short slide and a soft wooden thump, close up', 6, 'foley'),
    'wood_beads':   ('a handful of small wooden beads poured slowly into a wooden bowl, soft clattering, close up', 6, 'texture'),
    'abacus':       ('one wooden bead flicked along an abacus rod and hitting the next bead, a single soft wooden clack, close up', 8, 'foley'),
    'felt_tick':    ('a pencil eraser tapping once on a wooden table, one very soft small dull tick, close up, dry room', 8, 'foley'),
    'mitten_thump': ('a fist in a thick wool mitten thumping once on a wooden bar top, one deep soft thud, close up', 8, 'foley'),
    # ---- snow and ice ----
    'snow_pat':     ('a mittened hand patting packed snow once, one soft dull pat, close up, outdoors, quiet', 8, 'noisy'),
    'snow_crunch':  ('a boot stepping once into deep crunchy snow, one step, close up', 6, 'noisy'),
    'snow_poof':    ('a snowball hitting a snowbank and bursting into powder, one soft poof, close up', 8, 'noisy'),
    'snow_dump':    ('a pile of wet snow sliding off a roof and landing with a heavy soft thump', 6, 'noisy'),
    'snow_brush':   ('a mittened hand brushing loose snow off a wooden table in one quick sweep, a short soft swish', 6, 'noisy'),
    'ice_crack':    ('a thin sheet of pond ice cracking once, a short crisp crack, close up', 6, 'noisy'),
    'icicle_snap':  ('a small icicle snapping off and dropping into soft snow, one soft crisp snap and a tiny thud', 6, 'noisy'),
    'wind_gust':    ('a short gust of cold winter wind blowing snow past a cabin door, a soft low airy whoosh, no whistling', 6, 'texture'),
    'sled':         ('a wooden sled sliding steadily over packed snow, a continuous soft even scraping hiss', 4, 'texture'),
    # ---- paper, cardboard, ribbon, cloth ----
    'gift_rip':     ('wrapping paper ripped off a present in one quick tear, close up, dry room', 8, 'noisy'),
    'paper_crumple': ('a sheet of wrapping paper crumpled once in a hand, a short soft crinkle, close up, dry room', 6, 'noisy'),
    'box_lid':      ('the lid of a cardboard gift box pulled off quickly, one soft hollow cardboard pop, close up', 8, 'foley'),
    'box_drop':     ('a small cardboard gift box set down on a wooden table, one soft hollow thock, close up', 8, 'foley'),
    'ribbon':       ('a satin ribbon pulled quickly off a present, one short soft silky zip, close up', 6, 'noisy'),
    'card_flick':   ('a single playing card snapped down on a wooden table, one soft papery flick, close up, dry room', 8, 'foley'),
    'glitter':      ('a pinch of paper confetti sprinkled onto a wooden table, a soft light papery patter, close up', 6, 'texture'),
    'wool_pat':     ('two thick wool mittens clapped together once, one soft muffled pat, close up, dry room', 8, 'foley'),
    'cloth_swish':  ('a wool scarf swished quickly through the air once, one soft low cloth whoosh', 8, 'whoosh'),
    'stocking':     ('a Christmas stocking stuffed with wooden toys dropped on a wooden floor, a soft lumpy thump with a small wooden rattle', 6, 'foley'),
    # ---- the bar: mugs, cork, cocoa, the fireplace ----
    'mug_set':      ('a heavy ceramic mug full of cocoa set down on a wooden bar, one dull warm thunk, close up', 8, 'foley'),
    'cork_pop':     ('a cork pulled out of a bottle with one soft hollow pop, close up, dry room', 8, 'foley'),
    'cork_drop':    ('a wine cork dropped onto a wooden table, one soft light knock, close up', 6, 'foley'),
    'fire_whoomp':  ('a fireplace flaring up softly as a dry log catches, a soft low whoomp, then gentle crackling', 6, 'whoosh'),
    'fire_crackle': ('a log fire crackling gently in a stone fireplace, a few soft pops, close up', 4, 'texture'),
    'log_shift':    ('a burning log shifting and settling in a fireplace, one soft woody clunk and a few ember crackles', 6, 'foley'),
    # ---- the symbols ----
    'gingerbread':  ('a crisp gingerbread cookie snapped in half, one dry crunchy snap, close up, dry room', 8, 'noisy'),
    'pine_brush':   ('a hand brushing once through the branches of a Christmas tree, a short soft dry rustle of pine needles', 6, 'noisy'),
    'hoof':         ('a reindeer taking two slow steps on packed snow, two soft muffled hoof thuds, close up', 6, 'noisy'),
    # ---- single mallet notes, to be played as a sampler (kit.Sampler: each one's pitch measured, then resampled onto
    #      the note wanted). Their prefix does not say "no music": a note is what is asked for.
    'marimba_note': ('one single low note struck once on a rosewood marimba with a soft yarn mallet, a warm round woody tone ringing out, close up, dry room', 20, 'tone'),
    'kalimba_note': ('one single tine plucked once on a wooden kalimba thumb piano, a warm round mellow note ringing out, close up, dry room', 20, 'tone'),
    'tongue_note': ('one single note struck once with a soft felt mallet on a hollow wooden tongue drum, a warm mellow hollow wooden tone ringing out, close up, dry room', 12, 'tone'),
}
PREFIX_OF = {'tone': 'Sound effect only, no voice, no bells, one note only: '}


def jobs():
    for name, (p, n, kind) in S.items():
        yield name, PREFIX_OF.get(kind, PREFIX) + p, n, kind
