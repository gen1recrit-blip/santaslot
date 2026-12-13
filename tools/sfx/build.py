"""Assemble every Mr. & Mrs. Claus sound effect from the cleaned generated takes (art/sfx_raw/clean) and the pitched
voices (cabin.py), master them and write art/sfx_raw/build/<file stem>.wav + build/report.json.
  python build.py [cue ...]

The sound (owner, 2026-11-30 and 2026-12-12): a snowed-in wooden bar - soft wood, snow, paper, cloth, mugs, cork, the
fireplace, warm marimba and kalimba. NO bells, NO jingles, NO voices, nothing shrill. Every pitched part is in
C major pentatonic (C D E G A), the music's key (musickey.py). A cue the page plays at other rates is either unpitched
or sits on one root (with its fifth or octave), so a scale of rates stays in key.

Each cue: its builder returns one (stereo signal, info) per take. Takes of a cue are made from different generated
takes and, where they are pitched, a different voicing - distinct.py checks that no two are near alike."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import cabin as C
from audio import SR, hz
from kit import *      # noqa: F401,F403  (the excerpt pickers, mix, whoosh, thump, loops)
import kit

BEFORE = json.load(open(os.path.join(A.RAW, 'assets_before.json')))
CEIL = -6.3            # dBFS: every master's peak ceiling (the delivered copies are held under -6.0)
MAX_LIMIT = 5.0        # dB: the most the limiter may take off a sound's peaks to reach its loudness target


# ------------------------------------------------------------------ the notes
# Every marimba and kalimba note is two things at once: a real recorded note (a generated single note, its pitch
# measured and resampled onto the note wanted - kit.Sampler) and, 7 dB under it, the synthesised voice (cabin.py) at
# exactly that pitch, its phase lined up with the recording's so the two add rather than cancel. The recording gives
# the mallet, the wood and the room; the voice holds the pitch dead on. A note no recording reaches (more than
# 7 semitones down or 12 up from the nearest take), a drooping note and the celesta are the voice alone.
# 't' is a third instrument, a hollow wooden tongue drum (its voice: the marimba's, struck very softly).
SAMP = {}
NOTE_SRC = []          # the generated takes the notes of the take being built were cut from (drained by inf())


def sampler(v):
    if v not in SAMP:
        SAMP[v] = kit.Sampler({'m': 'marimba_note', 'k': 'kalimba_note', 't': 'tongue_note'}[v])
    return SAMP[v]


def _align(syn, rec, f):
    """Delay the synthesised note by up to one period so its fundamental is in phase with the recording's."""
    per = int(round(SR / f))
    a, b = int(.01 * SR), min(len(syn), len(rec), int(.16 * SR))
    if b - a < 2 * per:
        return syn
    r = rec[a:b]
    best, lag = -1e9, 0
    for L in range(per):
        c = float(np.dot(r[L:], syn[a:b - L]))
        if c > best:
            best, lag = c, L
    return np.concatenate([np.zeros(lag), syn])[:len(syn)]


def voice(v, n, dur=.7, vel=.8, seed=0, tau=None, **kw):
    """One note, stereo: v 'm' marimba, 'k' kalimba, 't' wooden tongue drum, 'c' celeste; n a note name or Hz."""
    f = hz(n) if isinstance(n, str) else float(n)
    # the note's own decay, never longer than lets it die away (-26 dB) inside its length: a note still ringing when
    # the cue ends would be chopped by the end fade
    tau_v = tau or {'m': float(np.clip(.42 * (262 / f) ** .55, .1, .75)), 'k': float(np.clip(.36 * (523 / f) ** .4, .12, .6)),
                    't': float(np.clip(.38 * (262 / f) ** .5, .1, .7)), 'c': float(np.clip(.26 * (1047 / f) ** .3, .1, .4))}[v]
    tau_v = min(tau_v, dur / 3.0)
    if v == 't':           # the tongue drum's synthesised half: the marimba voice struck very softly (almost a sine)
        kw.setdefault('hard', .1)
    syn = C.VOICES['m' if v == 't' else v](f, dur=dur, vel=vel, seed=seed, tau=tau_v, **kw)
    if v == 'c' or kw.get('bend'):
        return st(syn, 0)
    smp = sampler(v)
    c = sorted(smp.good, key=lambda q: abs(12 * np.log2(f / q['f0'])))
    c = [q for q in c if -7.0 <= 12 * np.log2(f / q['f0']) <= 12.0][:4]
    if not c:
        return st(syn, 0)
    q = c[seed % len(c)]
    sh = 12 * np.log2(f / q['f0'])
    rec = A.pitch_shift_resample(q['seg'], sh) if abs(sh) > .02 else q['seg']
    rec = np.array(rec[:len(syn)], dtype=float)
    t = np.arange(len(rec)) / SR
    # the recording rings on for a second or more: bring its decay in to the voice's own
    d = A.envelope_db(rec, SR, .01)
    pk = int(np.argmax(d)); below = np.nonzero(d[pk:] < d[pk] - 20)[0]
    tau_r = (below[0] / SR if len(below) else len(rec) / SR) / 2.3
    if tau_v < tau_r:
        rec = rec * np.exp(-t * (1 / tau_v - 1 / tau_r))[:, None]
    rec = ends(rec, min(.05, dur / 4))
    w = int(.15 * SR)
    g = np.sqrt(np.mean(syn[:w] ** 2) / (np.mean(rec[:w] ** 2) + 1e-20))
    rec = rec * g
    syn = _align(syn, rec.mean(1), f)
    out = np.zeros((len(syn), 2))
    out[:len(rec)] += .84 * rec            # the recording leads (its mallet, wood and room are what tell takes apart);
    out += .36 * syn[:, None]              # the voice sits 7 dB under it, holding the pitch
    NOTE_SRC.append(q['key'])
    return out


def nt(v, n, dur=.7, vel=.8, **kw):
    """One note (stereo)."""
    return voice(v, n, dur=dur, vel=vel, **kw)


def inf(src=None, **kw):
    """A take's info: the generated takes it was made from (its foley and its notes' recordings)."""
    src = [src] if isinstance(src, str) else list(src or [])
    notes = sorted(set(NOTE_SRC))
    NOTE_SRC.clear()
    return dict(src=src + notes, **kw)


def syn(x, wet=-17.0, t60=.26, seed=7):
    """A pitched part put in the small wooden room the foley was recorded in (stereo)."""
    return C.room(x if x.ndim == 2 else st(x, .2), wet_db=wet, t60=t60, seed=seed)


def phrase(seq, seed=0, human=.004, spread=.0):
    """Notes played by hand: seq = [(voice, note, at s, vel, {kwargs})]. Each lands a few ms early or late (human) and
    a touch louder or softer, a little to one side (spread). Stereo."""
    rng = np.random.default_rng(seed)
    end = max(at + (rest[0] if rest else {}).get('dur', .8) for _, _, at, _, *rest in seq)
    out = np.zeros((int((end + .02) * SR), 2))
    for j, (v, n, at, vel, *rest) in enumerate(seq):
        kw = dict(rest[0]) if rest else {}
        kw.setdefault('dur', .8)
        y = voice(v, n, vel=vel * rng.uniform(.9, 1.0), seed=seed * 131 + j, **kw)
        if spread:
            p = rng.uniform(-spread, spread)
            y = y * np.array([1 - max(0, p) * .6, 1 + min(0, p) * .6])
        C.put(out, y, max(0, at + (rng.uniform(-human, human) if j else 0)))
    return out


def ph(seq, seed=0, wet=-17.0, t60=.26, spread=.25, human=.004):
    """A phrase of notes, in the room."""
    return syn(phrase(seq, seed=seed, spread=spread, human=human), wet, t60, seed=seed + 3)


def roll(v, note, dur, rate=11.0, vel=.6, swell=None, seed=0, tau=.22):
    """A two-mallet tremolo roll on one bar: strokes `rate` a second, a little uneven, shaped by swell(u), u = 0..1."""
    rng = np.random.default_rng(seed)
    out = np.zeros((int((dur + .5) * SR), 2))
    n = int(dur * rate)
    for j in range(n):
        u = j / max(1, n - 1)
        g = (swell(u) if swell else 1.0) * rng.uniform(.8, 1.0)
        C.put(out, voice(v, note, dur=.5, vel=vel * g, tau=tau, seed=seed * 17 + j, **({'hard': .35} if v == 'm' else {})),
              max(0, j / rate + rng.uniform(-.006, .006)))
    return out


# ------------------------------------------------------------------ small helpers
LPF_K = 1.4            # every low-pass a recipe asks for is opened up by this much (a 12 dB/octave roll-off: soft, not muffled)


def one(name, maxdur, i=0, mode='main', lpf=None, n=None, **kw):
    """The i-th excerpt of a generated set (each from a different take while the set has that many good ones)."""
    ps = pick(name, maxdur, n or max(3, i + 1), mode=mode, lpf=lpf and min(11000, lpf * LPF_K), **kw)
    return ps[i % len(ps)]


def hit1(name, dur, i=0, lpf=None, n=None):
    """The i-th sharpest transient of a generated set, `dur` s from just before its attack."""
    hs = hit(name, dur, n or max(3, i + 1), lpf=lpf and min(11000, lpf * LPF_K))
    seg, key = hs[i % len(hs)]
    return lone(seg), key


def lone(seg):
    """One hit only: if, 20 ms or more after the hit and once it has fallen 15 dB, the level climbs 10 dB again (the
    next bead or knock starting inside the excerpt), the excerpt ends in the dip before it, faded over 4 ms.
    (Level over 6 ms windows: a shorter window follows the wave of a low knock, not its level.)"""
    d = A.envelope_db(seg, SR, .006)
    p = int(np.argmax(d))
    low, at = d[p], p
    for j in range(p, len(d), int(.001 * SR)):
        if d[j] < low:
            low, at = d[j], j
        elif low < d[p] - 15 and d[j] > low + 10 and at - p > int(.02 * SR):
            return ends(seg[:at], .004)
    return seg


def puff(dur=.2, f0=1800, f1=600, lp=4200, seed=0, peak=.12):
    """A soft puff of powder: a short falling band of air."""
    return whoosh(dur, f0, f1, peak=peak, q=.7, lp=lp, seed=seed)


# ================================================================== the board
def land():
    # a symbol landing (35 of them a spin, each a hair off pitch by its row): eight soft things set down, each a
    # different material, a small warm body under it
    src = [('snow_pat', .16, 3200), ('bar_knock', .14, 3000), ('box_drop', .16, 4500), ('wool_pat', .14, 5000),
           ('wood_block', .14, 3500), ('snow_poof', .18, 4000), ('cork_drop', .12, 5000), ('mug_set', .16, 2800)]
    out = []
    for i, (nm, d, lpf) in enumerate(src):
        seg, key = one(nm, d, 0, lpf=lpf)
        body = thump(150 + 12 * (i % 4), 78, .13, tau=.035, glide=.02)
        out.append((mix([(seg, 0, 0), (body, .002, -10)], d + .02), inf(key)))
    return out


def pop():
    # a winning symbol bursting / a tumble: packed snow bursting, a cork, a box lid, powder
    rec = [('snow_poof', 0, .2, 5000), ('cork_pop', 0, .16, 5500), ('snow_poof', 1, .2, 5000), ('box_lid', 0, .18, 5500),
           ('snow_pat', 1, .16, 4800)]
    out = []
    for i, (nm, k, d, lpf) in enumerate(rec):
        seg, key = one(nm, d, k, lpf=lpf)
        out.append((mix([(seg, 0, 0), (thump(250 - 15 * i, 120, .1, tau=.03, glide=.015), .001, -8),
                         (puff(.17, 1900 - 150 * i, 650, seed=40 + i), .004, -11)], d + .03), inf(key)))
    return out


def reel_thud():
    # a column landing on the board: something heavy and soft set down, a log-drum body
    rec = [('snow_dump', .38, 3500), ('log_drop', .34, 3800), ('mitten_thump', .3, 3000), ('stocking', .38, 4500), ('box_drop', .3, 3500)]
    out = []
    for i, (nm, d, lpf) in enumerate(rec):
        seg, key = one(nm, d, 0 if nm != 'box_drop' else 1, lpf=lpf)
        out.append((mix([(seg, 0, 0), (C.logdrum(68 + 5 * i, .34, tau=.085 + .01 * i, seed=i), .003, -5)], d + .04), inf(key)))
    return out


def line():
    # the shared note under every cluster: always the root C4 (so a scale of rates climbs in key), five ways of
    # playing it - marimba, kalimba or tongue drum, with its fifth or octave (root, fifth and octave only: any pentatonic
    # rate keeps those in key), a different thing knocked under each
    att = [('wood_block', 0, 4500), ('bar_knock', 1, 4000), ('cork_drop', 1, 5000), ('mug_set', 1, 3500), ('wood_block', 1, 4500)]
    voic = [
        [('m', 'C4', 0, .85, dict(dur=.6)), ('m', 'G4', .012, .6, dict(dur=.55))],                                           # bar and fifth together
        [('k', 'C4', 0, .85, dict(dur=.6)), ('k', 'C5', .085, .6, dict(dur=.48))],                                           # the root, then its octave
        [('t', 'C4', 0, .9, dict(dur=.6)), ('t', 'C3', 0, .6, dict(dur=.6)), ('c', 'G5', .02, .22, dict(dur=.4))],          # hollow drum, the octave below
        [('m', 'C4', 0, .8, dict(dur=.6, hard=.75)), ('m', 'G4', .05, .6, dict(dur=.5)), ('k', 'C5', .10, .6, dict(dur=.46))],  # rolled up C G C
        [('k', 'G4', 0, .6, dict(dur=.3)), ('t', 'C4', .07, .9, dict(dur=.5)), ('k', 'C5', .07, .4, dict(dur=.45))],          # a grace fifth falling onto the root
    ]
    out = []
    for i in range(5):
        nm, k, lpf = att[i]
        seg, key = one(nm, .09, k, lpf=lpf)
        out.append((mix([(ph(voic[i], seed=10 + i, human=0), .003, 0), (seg, 0, -6)], .58), inf(key, root='C4')))
    return out


def sym(sid):
    w = SYM[sid]
    out = []
    for i in range(2):
        L, srcs = [], []
        for nm, d, md, lpf, rel, at in w['foley']:
            seg, key = one(nm, d, i, mode=md, lpf=lpf)
            L.append((seg, at, rel)); srcs.append(key)
        L.append((ph(w['notes'][i], seed=20 + 7 * i + len(sid), t60=.3), w.get('at', .02), w.get('tone_rel', 0)))
        out.append((mix(L, w['cap']), inf(srcs)))
    return out


def _n(seq, dur=.5, vel=.8, gap=.075, v='m', at=0.0, **kw):
    """Notes one after another: 'C4 E4 G4' -> [(v, note, at, vel, {dur})]."""
    return [(v, n, at + j * gap, vel * (.92 ** j if len(seq.split()) > 2 else 1), dict(dur=dur, **kw)) for j, n in enumerate(seq.split())]


SYM = {   # foley: [(set, excerpt s, mode, low-pass, level dB, at s)]; notes: the motif, played two ways
    'H2': dict(foley=[('snow_crunch', .32, 'main', 4500, -2, 0), ('snow_pat', .16, 'main', 3500, -5, .2)], cap=.75,
               notes=[_n('C4 E4', .5, .85, .17), _n('C4', .5, .85, v='t') + _n('E4', .5, .8, at=.17, v='k')],
               purpose='Snowman: a boot in crunchy snow and a pat of packed snow, two low round notes C4 E4'),
    'H3': dict(foley=[('pine_brush', .5, 'longest', 6000, -1, 0)], cap=.8,
               notes=[_n('E5 G5 C6', .45, .7, .07, v='k'), _n('E5 G5 C6', .45, .65, .07, v='k') + _n('E4 G4', .4, .4, .07)],
               purpose='Christmas Tree: a hand brushed through its branches, a kalimba run E5 G5 C6'),
    'H4': dict(foley=[('hoof', .42, 'main', 4000, -1, 0)], cap=.6,
               notes=[_n('G4 C5', .4, .8, .13), _n('G4 C5', .4, .75, .13, v='k') + _n('G3', .4, .45)],
               purpose='Reindeer: two soft hoof steps on packed snow, two bouncing notes G4 C5'),
    'H6': dict(foley=[('gingerbread', .22, 'main', 7000, -1, 0)], cap=.65,
               notes=[_n('A4 C5', .45, .8, .1, v='k'), _n('A3', .4, .85, v='t') + _n('C5', .4, .75, at=.1) + _n('A5', .32, .5, at=.2, v='k')],
               purpose='Gingerbread Man: a crisp cookie snapped, two playful notes A4 C5 (or a skip up A3 C5 A5)'),
    'H7': dict(foley=[('stocking', .4, 'main', 5000, -1, 0)], cap=.62,
               notes=[_n('D4 G4', .45, .8, .12), _n('D3 G3', .45, .8, .12, v='t') + _n('D5', .3, .3, at=.12, v='c')],
               purpose='Stuffed Stocking: the stocking and its wooden toys dropped, two soft notes D G (marimba D4 G4 / tongue drum D3 G3)'),
    'L6': dict(foley=[('mug_set', .2, 'main', 4000, -3, 0)], cap=.44,
               notes=[_n('D5', .42, .8, v='k'), _n('D4', .42, .85, v='t') + _n('D5', .3, .3, at=.008, v='c')],
               purpose='Ace: a cocoa mug set on the bar, one note D (kalimba D5 / tongue drum D4)'),
    'L7': dict(foley=[('cork_pop', .16, 'main', 5500, -3, 0)], cap=.44,
               notes=[_n('C5', .42, .8, v='k'), _n('C4', .42, .85, v='t') + _n('C5', .3, .3, at=.008, v='c')],
               purpose='King: a cork pulled, one note C (kalimba C5 / tongue drum C4)'),
    'L8': dict(foley=[('wool_pat', .16, 'main', 5500, -2, 0)], cap=.44,
               notes=[_n('A4', .42, .8, v='k'), _n('A3', .42, .85, v='t') + _n('A4', .3, .3, at=.008, v='c')],
               purpose='Queen: two wool mittens patted together, one note A (kalimba A4 / tongue drum A3)'),
    'L9': dict(foley=[('card_flick', .14, 'main', 6500, -2, 0)], cap=.44,
               notes=[_n('G4', .42, .8, v='k'), _n('G3', .42, .85, v='t') + _n('G4', .3, .3, at=.008, v='c')],
               purpose='Jack: a playing card snapped down on the bar, one note G (kalimba G4 / tongue drum G3)'),
    'L10': dict(foley=[('bar_knock', .14, 'main', 4000, -3, 0)], cap=.44,
                notes=[_n('E4', .42, .8, v='k'), _n('E3', .42, .85, v='t') + _n('E4', .3, .3, at=.008, v='c')],
                purpose='Ten: a knuckle on the bar top, one note E (kalimba E4 / tongue drum E3)'),
}


def gift_pop():
    # the present Multi bursting open (rated .9 - 1.7, so nothing pitched): the lid off, the paper torn, a soft pop
    rec = [[('box_lid', 0, .22, 6000, 0, 0), ('gift_rip', 0, .22, 6500, -5, .03)],
           [('gift_rip', 1, .24, 6500, 0, 0), ('cork_pop', 1, .14, 5000, -4, .01)],
           [('box_lid', 1, .22, 6000, 0, 0), ('paper_crumple', 0, .22, 6000, -5, .04)],
           [('ribbon', 0, .2, 6000, -2, 0), ('box_lid', 2, .2, 5500, 0, .05)]]
    out = []
    for i, r in enumerate(rec):
        L, srcs = [], []
        for nm, k, d, lpf, rel, at in r:
            seg, key = one(nm, d, k, lpf=lpf)
            L.append((seg, at, rel)); srcs.append(key)
        L.append((thump(270 - 20 * i, 130, .12, tau=.04, glide=.02), .002 + (.05 if i == 3 else 0), -7))
        out.append((mix(L, .32), inf(srcs)))
    return out


def jingle_pop():
    # a multiplier's value coming out of its snow: a puff of snow and two kalimba notes up
    pairs = [('E5', 'G5'), ('G5', 'A5'), ('D5', 'G5'), ('G5', 'C6')]
    snow = [('snow_poof', 2), ('snow_pat', 2), ('snow_poof', 3), ('snow_brush', 0)]
    out = []
    for i, (a, b) in enumerate(pairs):
        seg, key = one(snow[i][0], .2, snow[i][1], lpf=5000)
        v2 = 'k' if i % 2 == 0 else 'm'
        seq = [('k', a, 0, .8, dict(dur=.4)), (v2, b, .085, .8, dict(dur=.4)), ('c', b[:-1] + str(int(b[-1]) + 1), .09, .22, dict(dur=.3))]
        out.append((mix([(seg, 0, -3), (ph(seq, seed=30 + i, t60=.22), .03, 0)], .46), inf(key)))
    return out


def chill():
    # the Blizzard's cold gust (rated .85 - 1.2): wind past the door, ice ticking, cold air
    out = []
    gs = texture('wind_gust', .62, 3, fin=.08, fout=.25, lpf=5000)
    ice = [('ice_crack', 0), ('icicle_snap', 0), ('ice_crack', 1)]
    for i in range(3):
        g, key = gs[i % len(gs)]
        c, kc = one(ice[i][0], .14, ice[i][1], lpf=7000)
        w = whoosh(.6, 700 + 80 * i, 2400, peak=.35 + .08 * i, q=.8, lp=5000, seed=50 + i)
        out.append((mix([(g, 0, 0), (pan(w, -.3 + .3 * i, .3 - .3 * i), 0, -5), (c, .03, -7)], .62), inf([key, kc])))
    return out


def frostland():
    # a Frost Scatter landing (rated .9 - 1.3): ice cracking, an icicle, a cold puff, a soft thud
    c, kc = one('ice_crack', .3, 2, lpf=7500)
    s, ks = one('icicle_snap', .3, 1, lpf=7000)
    w = whoosh(.45, 2600, 900, peak=.1, q=.8, lp=5500, seed=61)
    return [(mix([(c, 0, 0), (s, .05, -5), (w, .01, -8), (C.logdrum(95, .3, tau=.07), .004, -6)], .5), inf([kc, ks]))]


def icecrack():
    c, kc = one('ice_crack', .17, 3, lpf=8000, n=5)
    return [(mix([(c, 0, 0)], .18), inf(kc))]


def fsland():
    # a Jolly Scatter landing (rated .8 - 1.3): snow coming down heavy, a fist on the bar, a low log-drum body
    s, ks = one('snow_dump', .5, 1, lpf=4000)
    m, km = one('mitten_thump', .3, 1, lpf=3000)
    return [(mix([(s, 0, 0), (m, .004, -2), (C.logdrum(62, .5, tau=.14, drop=.5), .004, -3)], .62), inf([ks, km]))]


def fsbell():
    # the note each Jolly Scatter rings as it lands, and the count's note (rated 1, 1.26, 1.5, 2, 2.52 = C E G C E):
    # the root C4 on marimba and its octave on kalimba, a mallet on a wooden block
    seg, key = one('wood_block', .1, 2, lpf=5000)
    seq = [('m', 'C4', 0, .9, dict(dur=.6, hard=.6)), ('k', 'C5', .004, .55, dict(dur=.55))]
    return [(mix([(ph(seq, seed=70, human=0, t60=.3), .003, 0), (seg, 0, -8)], .6), inf(key, root='C4'))]


def fsfanfare():
    # three Jolly Scatters: the fire flaring, a run up the marimba in open fifths, a rolled chord, a warm glow.
    # Voiced on root, fifth, octave and ninth (the third only in the last chord, quietly), so the rates the page plays
    # it at (.94 - 1.12) move it less far out of key than a full major chord would go.
    fw, kf = one('fire_whoomp', .9, 0, mode='main', lpf=3500)
    pc, kp = one('paper_crumple', .3, 1, lpf=6000)
    run = _n('C4 G4 C5 D5 G5', .7, .85, .07) + _n('C5 G5 C6', .9, .5, .07, v='k', at=.14)
    chord = [('m', 'C4', .46, .9, dict(dur=1.3, tau=.6)), ('m', 'G4', .475, .75, dict(dur=1.3, tau=.55)), ('k', 'C5', .49, .7, dict(dur=1.2, tau=.5)),
             ('k', 'E5', .505, .4, dict(dur=1.0, tau=.4)), ('k', 'G5', .52, .55, dict(dur=1.1, tau=.45)), ('c', 'C6', .535, .3, dict(dur=.8))]
    glow = C.pad([hz('C3'), hz('G3'), hz('C4')], 1.5, att=.3, rel=.9, cutoff=1400, seed=71)
    return [(mix([(ph(run + chord, seed=72, t60=.4, wet=-15), .03, 0), (fw, 0, -6), (glow, .3, -10), (pc, .44, -12)], 1.8),
             inf([kf, kp], root='C'))]


def fsjingle():
    # with the fanfare (rated 1.1 - 1.2, unpitched): a flourish of wrapping paper and a little wooden rattle
    pc, kp = one('paper_crumple', .28, 2, lpf=6500)
    wb, kw = one('wood_beads', .26, 0, mode='longest', lpf=6000)
    return [(mix([(pc, 0, 0), (fade_in(wb, .02), .02, -5)], .3), inf([kp, kw]))]


def heartbeat():
    # the near-miss wait: lub-dub, a mittened fist on the bar and a low drum under it
    a, ka = one('mitten_thump', .22, 2, lpf=1800)
    b, kb = one('mitten_thump', .22, 3, lpf=1500, n=4)
    lub = C.logdrum(58, .3, tau=.09, drop=.4)
    dub = C.logdrum(52, .34, tau=.11, drop=.3, seed=1)
    return [(mix([(a, 0, -2), (lub, .003, 0), (b, .27, -6), (dub, .273, -3)], .9), inf([ka, kb]))]


# ================================================================== the spin, the HUD
def spin():
    # every spin's start: something knocked on the bar, a soft swish of cloth or snow, a low warm note under it
    rec = [('wood_latch', 0, 'cloth_swish', 0, 'C3'), ('bar_knock', 2, 'snow_brush', 1, 'G3'), ('mitten_thump', 0, 'cloth_swish', 1, 'C3')]
    out = []
    for i, (a, ka_i, b, kb_i, note) in enumerate(rec):
        k, ka = one(a, .12, ka_i, lpf=4500)
        s, kb = one(b, .34, kb_i, mode='longest', lpf=5500)
        out.append((mix([(k, 0, -3), (fade_in(s, .03), .02, 0), (syn(nt('m', note, .34, .8, hard=.2)), .01, -9)], .36), inf([ka, kb])))
    return out


def skip():
    # a reveal hurried along: a quick brush of snow
    out = []
    for i in range(2):
        s, ks = one('snow_brush', .17, i + 2, mode='longest', lpf=6000, n=5)
        out.append((mix([(fade_in(s, .008), 0, 0), (puff(.15, 2200, 900, seed=80 + i, peak=.3), 0, -8)], .17), inf(ks)))
    return out


def ui_click():
    # any button: four small wooden things
    rec = [('wood_tap', 0, 6000), ('cork_drop', 2, 5500), ('wood_latch', 1, 5500), ('abacus', 0, 6000)]
    out = []
    for nm, k, lpf in rec:
        seg, key = hit1(nm, .075, k, lpf=lpf)
        out.append((mix([(seg, 0, 0)], .078), inf(key)))
    return out


def ui_hover():
    out = []
    for i, nm in enumerate(['felt_tick', 'wool_pat']):
        seg, key = hit1(nm, .035, 1, lpf=4500)
        out.append((mix([(seg, 0, 0)], .038), inf(key)))
    return out


def slider_tick():
    out = []
    for i, nm in enumerate(['felt_tick', 'wood_tap']):
        seg, key = hit1(nm, .05, 2, lpf=6000)
        out.append((mix([(seg, 0, 0)], .052), inf(key)))
    return out


def count_tick():
    # the win figure counting: four little wooden ticks
    rec = [('felt_tick', 0, 6500), ('wood_tap', 1, 6500), ('abacus', 1, 6500), ('card_flick', 0, 7000)]
    out = []
    for nm, k, lpf in rec:
        seg, key = hit1(nm, .05, k, lpf=lpf)
        out.append((mix([(seg, 0, 0)], .052), inf(key)))
    return out


def count():
    # the bonus intro counting its spins up (rated .9 - 1.4, unpitched): an abacus bead clacked along
    seg, key = hit1('abacus', .12, 2, lpf=6500)
    return [(mix([(seg, 0, 0), (thump(420, 300, .06, tau=.012, glide=.01, att=.001), .001, -10)], .13), inf(key))]


def bet():
    # bet + / - and the Bonus panel's choices (rated .8 - 1.22 today; 1.26 / .841 / 1.122 keep it in key): a wooden
    # bead or tap, and a short kalimba C5 inside it
    rec = [('abacus', 3, 6000), ('wood_tap', 2, 6000), ('wood_block', 3, 5000), ('cork_drop', 0, 5500)]
    out = []
    for i, (nm, k, lpf) in enumerate(rec):
        seg, key = hit1(nm, .09, k, lpf=lpf, n=4)
        v = 'k' if i % 2 == 0 else 'm'
        out.append((mix([(seg, 0, 0), (nt(v, 'C5', .11, .8, tau=.035, **({'hard': .7} if v == 'm' else {})), .002, -4)], .11),
                    inf(key, root='C5')))
    return out


def toggle():
    # rapid on and off: a wooden latch and a tiny kalimba E5
    out = []
    for i in range(2):
        seg, key = one('wood_latch', .14, i + 2, lpf=6000, n=4)
        out.append((mix([(seg, 0, 0), (nt('k', 'E5', .13, .7, tau=.04, seed=i), .03 + .02 * i, -6)], .15), inf(key, root='E5')))
    return out


def menu(opening):
    # a panel opening: two kalimba notes up (G5 C6) over a wooden click; closing: down (C6 G5) over a drawer's thump
    out = []
    notes = ('G5', 'C6') if opening else ('C6', 'G5')
    for i in range(2):
        seg, key = one('wood_latch' if opening else 'drawer', .1, i, lpf=5500)
        if i == 0:
            seq = [('k', notes[0], 0, .75, dict(dur=.12, tau=.04)), ('k', notes[1], .045, .75, dict(dur=.14, tau=.045))]
        else:              # the same step an octave down on the marimba, the kalimba only on the last note
            lo = [n[:-1] + str(int(n[-1]) - 1) for n in notes]
            seq = [('m', lo[0], 0, .8, dict(dur=.12, tau=.04, hard=.7)), ('m', lo[1], .05, .8, dict(dur=.14, tau=.045, hard=.7)), ('k', notes[1], .05, .35, dict(dur=.14, tau=.045))]
        out.append((mix([(seg, 0, -4), (phrase(seq, seed=40 + i, human=0), .004, 0)], .19), inf(key)))
    return out


def swish(rising, durs):
    # under every menu: a scarf through the air (in: its swell kept to the end; out: falling away)
    out = []
    for i, d in enumerate(durs):
        s, ks = one('cloth_swish', d, i + (0 if rising else 2), mode='longest', lpf=6000, n=5)
        s = cut(s, d, .06)
        w = whoosh(d, 500, 1900, peak=.8, q=.9, lp=4500, seed=90 + i) if rising else whoosh(d, 1700, 450, peak=.2, q=.9, lp=4500, seed=95 + i)
        out.append((mix([(fade_in(s, d * .3) if rising else s, 0, 0), (pan(w, -.25, .25) if rising else pan(w, .25, -.25), 0, -4)], d), inf(ks)))
    return out


def auto(start):
    # autoplay: three quick kalimba notes up (on) or down (off) over a wooden latch
    seg, key = one('wood_latch', .12, 0 if start else 3, lpf=5500, n=4)
    seq = _n('C5 E5 G5' if start else 'G5 E5 C5', .14, .75, .05, v='k', tau=.05)
    return [(mix([(seg, 0, -5), (phrase(seq, seed=100 + start, human=0), .004, 0)], .23), inf(key))]


# ================================================================== the win presentation
def win_text():
    # the win figure popping up: a card flicked, a cork or a ribbon, and three quick notes up the marimba
    rec = [('card_flick', 1, 'G4 C5 E5'), ('cork_pop', 2, 'A4 C5 G5'), ('ribbon', 1, 'C5 E5 G5')]
    out = []
    for i, (nm, k, seqs) in enumerate(rec):
        seg, key = one(nm, .14, k, lpf=6500)
        seq = _n(seqs, .2, .8, .028, v='m' if i != 1 else 'k', tau=.07)
        out.append((mix([(seg, 0, -4), (ph(seq, seed=110 + i, human=0, t60=.16, wet=-19), .004, 0)], .24), inf(key)))
    return out


def count_end():
    # the figure lands: a cocoa mug set down on the bar, C G C rolled on the marimba with a kalimba E on top
    seg, key = one('mug_set', .3, 2, lpf=4000)
    seq = [('m', 'C4', 0, .9, dict(dur=.65)), ('m', 'G4', .02, .7, dict(dur=.6)), ('m', 'C5', .04, .65, dict(dur=.55)), ('k', 'E5', .06, .4, dict(dur=.5))]
    return [(mix([(seg, 0, -2), (ph(seq, seed=120, t60=.3), .005, 0)], .7), inf(key))]


def mult_slam():
    # x<N> slamming onto the figure: something heavy down on the bar, a low boom
    rec = [('mitten_thump', 4, .36, 2600), ('log_drop', 1, .3, 3500), ('mug_set', 3, .3, 3000)]
    out = []
    for i, (nm, k, d, lpf) in enumerate(rec):
        seg, key = one(nm, d, k, lpf=lpf, n=5)
        out.append((mix([(seg, 0, 0), (C.logdrum(60 + 4 * i, d, tau=.1, drop=.6, seed=i), .003, -3)], d + .04), inf(key)))
    return out


def count_whoosh():
    # the figure climbing again after the slam (rated up to 1.4, unpitched): wind and a scarf, swelling to the end
    out = []
    gs = texture('wind_gust', 1.3, 2, fin=.5, fout=.2, lpf=4500)
    for i in range(2):
        g, kg = gs[(i + 1) % len(gs)]
        w = whoosh(1.4, 260 + 40 * i, 1700, peak=.84, q=.9, lp=4200, seed=130 + i)
        out.append((mix([(pan(w, -.2, .2), 0, 0), (fade_in(g, .7), .05, -4)], 1.4), inf(kg)))
    return out


def float_away():
    # the figure floating down into the bar: a falling breath of air, a scarf, three kalimba notes down
    out = []
    for i, seqs in enumerate(['A5 G5 E5', 'G5 E5 C5']):
        s, ks = one('cloth_swish', .6, i + 1, mode='longest', lpf=5000)
        w = whoosh(1.7, 1300, 420, peak=.4 + .08 * i, q=.8, lp=3600, seed=140 + i)
        seq = _n(seqs, .6, .7, .23, v='k', at=.2)
        out.append((mix([(pan(w, .25, -.1), 0, 0), (s, .03, -4), (ph(seq, seed=141 + i, t60=.35, wet=-14), 0, -7)], 1.8), inf(ks)))
    return out


def bust():
    # Multis with nothing to multiply: a soft falling pair of notes drooping at the end, something settling
    rec = [('log_shift', 0, [('k', 'G4', 0, .8, dict(dur=.3)), ('k', 'E4', .16, .8, dict(dur=.42, bend=-1.2, bend_t=.25))]),
           ('snow_pat', 3, [('m', 'E4', 0, .8, dict(dur=.3)), ('m', 'C4', .17, .8, dict(dur=.42, bend=-1.2, bend_t=.25))]),
           ('paper_crumple', 3, [('k', 'A4', 0, .75, dict(dur=.25)), ('k', 'G4', .12, .75, dict(dur=.25)), ('m', 'E4', .25, .8, dict(dur=.34, bend=-1.0, bend_t=.2))])]
    out = []
    for i, (nm, k, seq) in enumerate(rec):
        seg, key = one(nm, .3, k, lpf=4000, n=4)
        out.append((mix([(ph(seq, seed=150 + i, human=0, t60=.3), 0, 0), (seg, .2, -9)], .58), inf(key)))
    return out


def alert(which):
    # every third Multi in a round / a board of presents: a marimba arpeggio up, wrapping paper fluttering
    seqs = 'C4 E4 G4 C5' if which == 0 else 'D4 G4 A4 D5'
    pc, kp = one('paper_crumple', .4, 4 + which, lpf=6000, n=6)
    seq = _n(seqs, .5, .85, .065) + _n(seqs.split()[-1][:-1] + '6', .45, .3, at=.2, v='c') + _n(seqs.split()[0][:-1] + '3', .5, .5)
    return [(mix([(ph(seq, seed=160 + which, t60=.3), 0, 0), (pc, .03, -10)], .63), inf(kp))]


def medium_win():
    # the win screen's ring at each mark (rated 1, 1.22, 1.5 today; 1, 1.335, 1.498 = C F G stay in key): a run up
    # the marimba in open fifths, a tremolo roll on C5 and G5 dying away, a warm glow, paper confetti settling
    fw, kf = one('fire_whoomp', .8, 1, mode='main', lpf=3200)
    gl, kg = one('glitter', 1.6, 0, mode='longest', lpf=6000)
    run = _n('C4 G4 C5 D5 G5 C6', .8, .85, .055) + _n('C3', 1.2, .6, tau=.7)
    r1 = roll('m', 'C5', 1.1, rate=11, vel=.55, swell=lambda u: (1 - u) ** 1.2, seed=170)
    r2 = roll('m', 'G5', 1.1, rate=12.5, vel=.4, swell=lambda u: (1 - u) ** 1.2, seed=171)
    glow = C.pad([hz('C3'), hz('G3'), hz('C4'), hz('G4')], 2.4, att=.35, rel=1.6, cutoff=1500, seed=172)
    t = np.arange(len(gl)) / SR
    gl = gl * np.exp(-t / .8)[:, None]
    return [(mix([(ph(run, seed=173, t60=.45, wet=-14), .02, 0), (syn(add(r1, r2), wet=-14, t60=.45), .36, -3), (fw, 0, -7),
                  (glow, .25, -9), (gl, .35, -15)], 2.6), inf([kf, kg], root='C'))]


def trophy():
    # TOTAL WIN arriving: a log dropped on the hearth, the marimba walking down the scale onto a warm C chord that
    # glows on, the fire catching
    lg, kl = one('log_drop', .4, 2, lpf=3000)
    fw, kf = one('fire_whoomp', 1.0, 2, mode='main', lpf=3200)
    down = _n('C6 A5 G5 E5 D5 C5', .5, .7, .055, v='k')
    chord = [('m', 'C3', .36, .9, dict(dur=1.5, tau=.75)), ('m', 'G3', .37, .8, dict(dur=1.5, tau=.7)), ('m', 'C4', .38, .8, dict(dur=1.4, tau=.6)),
             ('m', 'E4', .395, .6, dict(dur=1.3, tau=.55)), ('m', 'G4', .41, .65, dict(dur=1.3, tau=.5)), ('k', 'C5', .425, .5, dict(dur=1.1, tau=.5))]
    glow = C.pad([hz('C3'), hz('G3'), hz('E4')], 1.6, att=.3, rel=1.0, cutoff=1300, seed=180)
    return [(mix([(ph(down + chord, seed=181, t60=.45, wet=-14), 0, 0), (lg, .35, -5), (C.logdrum(65, .6, tau=.16, drop=.5), .36, -5),
                  (fw, .3, -8), (glow, .36, -9)], 2.0), inf([kl, kf]))]


def coins_rain():
    # ... and with it: wooden beads poured out, paper confetti, kalimba notes sprinkling down
    wb, kw = one('wood_beads', 1.5, 1, mode='longest', lpf=6000)
    gl, kg = one('glitter', 1.5, 1, mode='longest', lpf=6500)
    t = np.arange(len(wb)) / SR
    wb = fade_in(wb, .04) * np.minimum(1, np.exp(-(t - .7) / .5))[:, None]
    rng = np.random.default_rng(190)
    notes = ['C6', 'A5', 'G5', 'E5', 'D5', 'C5', 'A5', 'G5', 'E5', 'C5']
    seq = [('k' if j % 3 else 'c', n, .04 + j * .12 + rng.uniform(-.02, .02), .7 * .93 ** j, dict(dur=.5)) for j, n in enumerate(notes)]
    return [(mix([(wb, 0, 0), (gl, .05, -6), (ph(seq, seed=191, t60=.35, wet=-14, spread=.6), 0, -5)], 1.6), inf([kw, kg]))]


# ================================================================== the features
def touch():
    # Mrs. Claus's Touch: a warm sweep up the kalimba and the celesta over a scarf's swish, a glow at the end
    out = []
    for i, seqs in enumerate(['C5 D5 E5 G5 A5 C6 D6 E6', 'G4 A4 C5 D5 E5 G5 A5 C6']):
        s, ks = one('cloth_swish', .7, i + 3, mode='longest', lpf=5000, n=5)
        gl, kg = one('glitter', .9, i + 2, mode='longest', lpf=6000, n=4)
        ns = seqs.split()
        seq = [('k', n, j * .05, .55 + .04 * j, dict(dur=.6)) for j, n in enumerate(ns)]
        seq += [('c', n, j * .05 + .012, .22, dict(dur=.45)) for j, n in enumerate(ns) if j >= 3]
        w = whoosh(.75, 400, 2200, peak=.7, q=.8, lp=4200, seed=200 + i)
        glow = C.pad([hz('C4'), hz('E4'), hz('G4')] if i == 0 else [hz('C4'), hz('G4'), hz('C5')], .95, att=.4, rel=.45, cutoff=1500, seed=201 + i)
        out.append((mix([(ph(seq, seed=202 + i, t60=.4, wet=-13, spread=.5), .03, 0), (fade_in(s, .2), 0, -6), (pan(w, -.4, .4), 0, -9),
                         (glow, .1, -9), (fade_in(gl, .15), .1, -14)], 1.0), inf([ks, kg])))
    return out


def wild_land():
    # a Star Wild landing: a soft mallet on wood, one warm bright kalimba note with its octave, paper glitter settling
    out = []
    for i, n in enumerate(['G4', 'C5', 'E5']):
        seg, key = one('wood_block', .1, i + 2, lpf=5000, n=6)
        gl, kg = one('glitter', .5, i, mode='longest', lpf=6500, n=4)
        up = n[:-1] + str(int(n[-1]) + 1)
        seq = [('k', n, 0, .85, dict(dur=.6)), ('m', n, .003, .5, dict(dur=.5, hard=.7)), ('c', up, .012, .3, dict(dur=.45))]
        t = np.arange(len(gl)) / SR
        out.append((mix([(ph(seq, seed=210 + i, human=0, t60=.32, wet=-15), .003, 0), (seg, 0, -8),
                         (fade_in(gl, .03) * np.exp(-t / .22)[:, None], .03, -11)], .62), inf([key, kg], note=n)))
    return out


def wild_win():
    # a Star Wild joining a win: two notes up (G5 C6) on kalimba, a celesta shimmer, a flick of paper glitter
    out = []
    for i in range(2):
        gl, kg = one('glitter', .45, i + 2, mode='longest', lpf=6500, n=4)
        if i == 0:
            seq = [('k', 'G5', 0, .8, dict(dur=.4)), ('k', 'C6', .09, .8, dict(dur=.5)), ('c', 'G6', .1, .25, dict(dur=.4)), ('m', 'C4', 0, .4, dict(dur=.4, hard=.2))]
        else:              # three notes up from an octave lower: tongue drum C5, marimba G5, kalimba C6
            seq = [('t', 'C5', 0, .8, dict(dur=.4)), ('m', 'G5', .07, .75, dict(dur=.4)), ('k', 'C6', .14, .8, dict(dur=.44)), ('c', 'E6', .15, .25, dict(dur=.4))]
        t = np.arange(len(gl)) / SR
        out.append((mix([(ph(seq, seed=220 + i, human=0, t60=.32, wet=-15), 0, 0), (fade_in(gl, .02) * np.exp(-t / .2)[:, None], .01, -10)], .6),
                    inf(kg)))
    return out


LIGHT_NOTES = ['E4', 'G4', 'A4', 'C5']


def light_up(step):
    # the frame's string lights switching on one step further with each win in a row: an old Bakelite switch and a
    # warm mallet note, each step the next note up the scale (E4 G4 A4 C5), the fourth a full C chord
    seg, key = one('switch_click', .12, step, lpf=6500, n=6)
    n = LIGHT_NOTES[step]
    up = n[:-1] + str(int(n[-1]) + 1)
    seq = [('m', n, 0, .85, dict(dur=.6, hard=.55))]
    if step >= 1:
        seq.append(('k', up, .006, .4, dict(dur=.5)))
    if step >= 2:
        seq.append(('c', up, .012, .22, dict(dur=.4)))
    cap = .55 + .05 * step
    L = [(seg, 0, -5), (ph(seq, seed=230 + step, human=0, t60=.3, wet=-15), .025, 0)]
    if step == 3:
        ch = [('m', 'C4', .0, .7, dict(dur=.9, tau=.5)), ('m', 'E4', .012, .55, dict(dur=.85, tau=.45)), ('m', 'G4', .024, .6, dict(dur=.85, tau=.45)),
              ('k', 'C6', .04, .3, dict(dur=.6))]
        L += [(ph(ch, seed=235, human=0, t60=.36, wet=-14), .025, -3), (C.pad([hz('C3'), hz('G3'), hz('C4')], .9, att=.15, rel=.5, cutoff=1300, seed=236), .03, -12)]
        cap = .95
    return [(mix(L, cap), inf(key, note=n))]


def lights_out():
    # the lights settling back when the spin ends: a soft switch and three notes stepping down and away, C5 A4 G4
    # (stepped, not slid: a sliding note reads as a voice)
    out = []
    for i in range(2):
        seg, key = one('switch_click', .1, 4 + i, lpf=3800, n=6)
        v = 'k' if i == 0 else 'm'
        seq = [(v, 'C5', 0, .7, dict(dur=.42)), (v, 'A4', .12, .5, dict(dur=.36)), ('m', 'G4' if i == 0 else 'E4', .24, .36, dict(dur=.32, hard=.15))]
        out.append((mix([(seg, 0, -7), (ph(seq, seed=240 + i, human=0, t60=.3, wet=-15), .02, 0)], .58), inf(key)))
    return out


def hohoho():
    # in place of Santa's voice (the owner: no voices): he stirs in his sleep - a fist settling on the bar and three
    # low, round marimba notes going down, G3 E3 C3, the fire ticking behind
    m, km = one('mitten_thump', .3, 5, lpf=2500, n=6)
    fc, kf = one('fire_crackle', 1.5, 0, mode='longest', lpf=5000)
    seq = [('m', 'G3', .1, .9, dict(dur=.6, hard=.2, tau=.4)), ('m', 'E3', .4, .85, dict(dur=.6, hard=.2, tau=.4)), ('m', 'C3', .7, .9, dict(dur=1.0, hard=.2, tau=.6))]
    return [(mix([(ph(seq, seed=250, t60=.4, wet=-14), 0, 0), (m, 0, -6), (fade_in(fc, .2), .05, -14)], 1.7), inf([km, kf]))]


def merry():
    # in place of his "Merry Christmas" (no voices): four warm notes up G4 A4 C5 E5, a C chord glowing, the fire
    fc, kf = one('fire_crackle', 1.8, 1, mode='longest', lpf=5000)
    seq = _n('G4 A4 C5', .5, .8, .16) + [('m', 'E5', .5, .8, dict(dur=1.1, tau=.5)), ('m', 'C4', .5, .7, dict(dur=1.2, tau=.6)), ('k', 'G4', .51, .5, dict(dur=1.1, tau=.5))]
    glow = C.pad([hz('C3'), hz('G3'), hz('E4')], 1.5, att=.3, rel=.9, cutoff=1300, seed=260)
    return [(mix([(ph(seq, seed=261, t60=.42, wet=-14), 0, 0), (glow, .45, -9), (fade_in(fc, .2), 0, -14)], 2.0), inf(kf))]


# ================================================================== the loops
def reels():
    # under the falling reels, its pitch following their speed (rated .55 - 1.5): a wooden sled sliding over packed
    # snow - a real stretch of it, its end crossfaded into its start - over a low even rumble. 2.0 s, not the old
    # 0.68 s, so the loop point comes round a third as often
    n = 2 * SR
    xf = int(.25 * SR)
    best = None
    for k in takes('sled'):
        x = clean(k)
        ev = A.events(x, SR, -30, gap=.15, min_len=.5)
        for a, b, _ in ev:
            if b - a >= n + xf + int(.1 * SR):
                # the steadiest stretch: least swing in its 50 ms level
                seg0 = x[a + int(.05 * SR):b]
                d, idx, _ = A.win_rms(seg0, SR, .05)
                step = max(1, len(seg0) - (n + xf))
                for s0 in range(0, step, int(.05 * SR)):
                    lo, hi = np.searchsorted(idx, s0), np.searchsorted(idx, s0 + n + xf)
                    sw = float(d[lo:hi].std()) if hi - lo > 4 else 99
                    if best is None or sw < best[0]:
                        best = (sw, k, seg0[s0:s0 + n + xf])
    f = lambda v: loop_freq(v, n)
    t = np.arange(n) / SR
    rum = circ_noise(n, 70, 320, seed=11, tilt=-5)
    pulse = .8 + .2 * np.sin(2 * np.pi * f(3.0) * t) ** 2
    rumble = np.stack([rum * pulse, np.roll(rum, 4800) * pulse], 1)
    if best is None:                        # no take long and steady enough: periodic snow-slide noise instead
        s = circ_noise(n, 350, 3000, seed=12, tilt=-4)
        slide = np.stack([s, np.roll(s, 7200)], 1) * (.75 + .25 * np.sin(2 * np.pi * f(2.0) * t + 1) ** 2)[:, None]
        info = inf('synth', note='no sled take was long and steady enough')
    else:
        slide = loop_xfade(dark(best[2], 5000), n, xf)
        info = inf(best[1], level_swing_db=round(best[0], 2))
    x = slide / (np.sqrt(np.mean(slide ** 2)) + 1e-12) + .45 * rumble / (np.sqrt(np.mean(rumble ** 2)) + 1e-12)
    return [(x, info)]


def _ticks(n, N, sets, seed, deep_every=10, tick_dur=.07, jit=.0):
    """N evenly spaced wooden ticks round a loop of n samples, drawn in turn from several generated sets."""
    rng = np.random.default_rng(seed)
    pool, keys = [], []
    for nm, cnt, lpf in sets:
        for seg, key in hit(nm, tick_dur, cnt, lpf=lpf):
            pool.append(seg / (np.abs(seg).max() + 1e-12)); keys.append(key)
    x = np.zeros((n, 2))
    for j in range(N):
        seg = pool[(j * 3 + (j // len(pool))) % len(pool)] * rng.uniform(.7, 1.0)
        if deep_every and j % deep_every == 0:
            b = thump(380, 260, .07, tau=.02, glide=.012, att=.001) * .5
            seg = add(seg, st(b))
        at = j * n // N + int(rng.uniform(-jit, jit) * SR)
        wrap_add(x, seg, at % n)
    return x, keys


def money_tick():
    # the counting figure's ticker loop (rated .7 - 1.95): thirty small wooden ticks in 2.7 s, a deeper one every
    # tenth; evenly spaced and wrapped round the end, so it runs on into its start
    n = int(2.7 * SR)
    x, keys = _ticks(n, 30, [('abacus', 3, 6500), ('wood_tap', 3, 6500), ('felt_tick', 2, 6000)], seed=21)
    return [(x, inf(keys))]


def coins():
    # the bonus tally's run (rated .75 - 1.55): wooden beads tumbling - sixteen clacks in 1.6 s over a real pour of
    # beads, its end crossfaded into its start
    n = int(1.6 * SR)
    xf = int(.2 * SR)
    x, keys = _ticks(n, 16, [('abacus', 4, 6500), ('cork_drop', 2, 5500), ('wood_block', 2, 5000)], seed=22, deep_every=4, jit=.006)
    bed, kb = None, None
    for k in takes('wood_beads'):
        w = clean(k)
        ev = A.events(w, SR, -30, gap=.2, min_len=.5)
        for a, b, _ in ev:
            if b - a >= n + xf + int(.1 * SR) and (bed is None or b - a > len(bed)):
                bed, kb = w[a + int(.05 * SR):b], k
    if bed is not None:
        bl = loop_xfade(dark(bed, 6000), n, xf)
        x = x / (np.sqrt(np.mean(x ** 2)) + 1e-12) + .7 * bl / (np.sqrt(np.mean(bl ** 2)) + 1e-12)
        keys = keys + [kb]
    return [(x, inf(keys, bed=kb))]


# ================================================================== the table
# cue key -> dict(fn, stem (under front/assets, no extension), n takes, old (the live cue keys it replaces: their
#   measured loudness is the target and their level the starting level), fout (fade-out s), jitter (random pitch
#   jitter is fine: nothing pitched in it), purpose (what it is now), plus single / loop / target / level for the
#   cases below). A single cue is one file <stem>.<ext>; the others are <stem>_<n>.<ext>.
def S_(fn, stem, n, old, fout, jitter, purpose, **kw):
    return dict(fn=fn, stem=stem, n=n, old=old, fout=fout, jitter=jitter, purpose=purpose, **kw)


SETS = {
    # ---- the board
    'land': S_(land, 'xmas/sfx_c_land', 8, ['land_a', 'land_b', 'land_c', 'land_d', 'land_e', 'land_f'], .02, True,
               'A symbol landing: eight soft things set down - snow patted, a knuckle on the bar, a gift box, mittens, a mallet on a wood block, a snowball, a cork, a mug'),
    'pop': S_(pop, 'xmas/sfx_c_pop', 5, ['pop'], .04, True, 'A symbol bursting / a tumble: packed snow bursting, a cork, a box lid, powder'),
    'reelThud': S_(reel_thud, 'xmas/sfx_y_thud', 5, ['reelThud_1', 'reelThud_2', 'reelThud_3'], .05, True,
                   'A column landing: snow off the roof, a log on the hearth, a mittened fist, a stocking, a box - each over a log-drum body'),
    'line': S_(line, 'xmas/sfx_y_line', 5, ['line_1', 'line_2', 'line_3'], .08, False,
               'The cluster note, always on the root C4 (rate it up a scale): marimba, kalimba or tongue drum with its fifth or octave, a different thing knocked under each take'),
    'giftpop': S_(gift_pop, 'xmas/sfx_w_giftpop', 4, ['giftpop'], .05, True, 'The present Multi bursting open: the box lid off, wrapping paper torn, a ribbon, a soft pop (unpitched)'),
    'jinglepop': S_(jingle_pop, 'xmas/sfx_w_jinglepop', 4, ['jinglepop'], .07, False, 'A multiplier value appearing: a puff of snow and two kalimba notes up (E-G, G-A, D-G, G-C)'),
    'chill': S_(chill, 'xmas/sfx_w_chill', 3, ['chill'], .1, True, "The Blizzard's cold gust: wind past the door, ice ticking, cold air (unpitched)"),
    'frostland': S_(frostland, 'xmas/sfx_w_frostland', 1, ['frostland'], .08, True, 'A Frost Scatter landing: ice cracking, an icicle, a cold puff, a soft thud (unpitched)', single=True),
    'icecrack': S_(icecrack, 'xmas/sfx_n_icecrack', 1, ['icecrack'], .03, True, 'A frozen square cracking: thin ice splitting (unpitched)', single=True),
    'fsland': S_(fsland, 'xmas/sfx_w_fsland', 1, ['fsland'], .08, True, 'A Jolly Scatter landing: heavy snow coming down, a fist on the bar, a low log drum (unpitched)', single=True),
    'fsbell': S_(fsbell, 'xmas/sfx_w_bell', 1, ['fsbell'], .1, False, "The note each Jolly Scatter rings (rated C E G C E) and the count's note: marimba C4 with a kalimba octave, a mallet on a wood block", single=True, keys=['fsbell', 'bell']),
    'fsfanfare': S_(fsfanfare, 'xmas/sfx_w_fsfanfare', 1, ['fsfanfare'], .2, False, 'Three Jolly Scatters: the fire flaring, a marimba run up in open fifths, a rolled C chord, a warm glow', single=True),
    'fsjingle': S_(fsjingle, 'xmas/sfx_x_jingle', 1, ['fsjingle'], .05, True, 'With the fanfare: a flourish of wrapping paper and a small wooden rattle (unpitched)', single=True),
    'heartbeat': S_(heartbeat, 'xmas/sfx_w_heartbeat', 1, ['heartbeat'], .1, False, 'The near-miss wait: lub-dub, a mittened fist on the bar over a low drum', single=True),
    # ---- the spin, the HUD
    'spin': S_(spin, 'xmas/sfx_c_spin', 3, ['spin'], .06, False, 'Spin: a knock on the bar, a swish of cloth or snow, a low warm marimba note far under it'),
    'skip': S_(skip, 'xmas/sfx_y_skip', 2, ['skip_1', 'skip_2'], .04, True, 'Skip: a quick brush of snow'),
    'uiClick': S_(ui_click, 'sfx_ui_click', 4, ['uiClick_1', 'uiClick_2', 'uiClick_3'], .012, True, 'Any button: a fingertip on a wooden box, a cork, a wooden latch, an abacus bead'),
    'uiHover': S_(ui_hover, 'sfx_ui_hover', 2, ['uiHover_1', 'uiHover_2'], .008, True, 'Pointer arriving on a button: a faint soft tick'),
    'sliderTick': S_(slider_tick, 'sfx_slider_tick', 2, ['sliderTick_1', 'sliderTick_2'], .01, True, 'Volume bar notch: a small wooden tick'),
    'bet': S_(bet, 'xmas/sfx_y_tink', 4, ['bet_1', 'bet_2', 'bet_3'], .03, False, 'Bet + / - and the panel choices: a wooden bead or tap with a short kalimba C5 inside it'),
    'toggle': S_(toggle, 'xmas/sfx_y_toggle', 2, ['toggle_1', 'toggle_2'], .04, False, 'Rapid on / off: a wooden latch and a tiny kalimba E5'),
    'menuOpen': S_(lambda: menu(True), 'xmas/sfx_y_open', 2, ['menuOpen_1', 'menuOpen_2'], .05, False, 'A panel opening: a wooden click, two kalimba notes up G5 C6'),
    'menuClose': S_(lambda: menu(False), 'xmas/sfx_y_close', 2, ['menuClose_1', 'menuClose_2'], .05, False, 'A panel closing: a drawer pushed shut, two notes down C6 G5'),
    'swishIn': S_(lambda: swish(True, [.26, .5]), 'sfx_swish_in', 2, ['swishIn_1', 'swishIn_2'], .05, True, 'Under every menu opening: a scarf through the air, rising'),
    'swishOut': S_(lambda: swish(False, [.5, .42]), 'sfx_swish_out', 2, ['swishOut_1', 'swishOut_2'], .06, True, 'Under every menu closing: a scarf through the air, falling away'),
    'autoStart': S_(lambda: auto(True), 'xmas/sfx_y_auto_on', 1, ['autoStart'], .05, False, 'Autoplay on: a latch, three kalimba notes up C5 E5 G5', single=True),
    'autoStop': S_(lambda: auto(False), 'xmas/sfx_y_auto_off', 1, ['autoStop'], .05, False, 'Autoplay off: a latch, three kalimba notes down G5 E5 C5', single=True),
    # ---- the win presentation
    'winText': S_(win_text, 'xmas/sfx_y_winpop', 3, ['winText_1', 'winText_2'], .05, False, 'The win figure popping up: a card flicked, a cork or a ribbon, three quick notes up'),
    'countTick': S_(count_tick, 'sfx_count_tick', 4, ['countTick_1', 'countTick_2', 'countTick_3'], .008, True, 'The win figure counting: one small wooden tick'),
    'countEnd': S_(count_end, 'sfx_count_end', 1, ['countEnd_1'], .1, False, 'The figure lands: a cocoa mug set on the bar, C G C rolled on the marimba, a kalimba E'),
    'multSlam': S_(mult_slam, 'sfx_mult_slam', 3, ['multSlam_1', 'multSlam_2', 'multSlam_3'], .05, True, 'x<N> slamming onto the figure: a fist, a log or a mug down hard, a low boom'),
    'countWhoosh': S_(count_whoosh, 'sfx_count_whoosh', 2, ['countWhoosh_1', 'countWhoosh_2'], .08, True, 'The figure climbing after the slam: wind and air swelling to the end (unpitched)'),
    'floatAway': S_(float_away, 'sfx_float_away', 2, ['floatAway_1', 'floatAway_2'], .1, False, 'The figure floating into the bar: falling air, a scarf, three kalimba notes down'),
    'bust': S_(bust, 'xmas/sfx_y_bust', 3, ['bust_1', 'bust_2'], .08, False, 'Multis with nothing to multiply: two soft notes falling, the last one drooping, something settling'),
    'alertA': S_(lambda: alert(0), 'xmas/sfx_y_alert_1', 1, ['alertA'], .08, False, 'Every third Multi / a board of presents: marimba arpeggio C E G C, paper fluttering', single=True),
    'alertB': S_(lambda: alert(1), 'xmas/sfx_y_alert_2', 1, ['alertB'], .08, False, 'Every sixth Multi / a row of presents: marimba arpeggio D G A D, paper fluttering', single=True),
    'mediumWin': S_(medium_win, 'xmas/sfx_y_mark', 1, ['mediumWin'], .3, False, 'Win screen mark: a marimba run up in open fifths, a tremolo roll on C5 G5 dying away, a warm glow, paper confetti', single=True),
    'trophy': S_(trophy, 'xmas/sfx_y_total', 1, ['trophy'], .25, False, 'TOTAL WIN: a log on the hearth, the kalimba walking down onto a warm marimba C chord, the fire catching', single=True),
    'coinsRain': S_(coins_rain, 'xmas/sfx_y_shower', 1, ['coinsRain'], .2, False, 'With TOTAL WIN: wooden beads poured out, paper confetti, kalimba notes sprinkling down', single=True),
    'count': S_(count, 'xmas/sfx_c_count', 1, ['count'], .02, True, 'The bonus intro counting its spins: an abacus bead clacked along (unpitched)', single=True),
    # ---- the features
    'touch': S_(touch, 'xmas/sfx_n_touch', 2, ['touch'], .12, False, "Mrs. Claus's Touch: a warm sweep up the kalimba and celesta over a scarf's swish, a glow"),
    'wildLand': S_(wild_land, 'xmas/sfx_wild_land', 3, [], .1, False, 'NEW. A Star Wild landing: a mallet on wood, one warm kalimba note (G4 / C5 / E5) with its octave, paper glitter', target=-21.0, level=.5),
    'wildWin': S_(wild_win, 'xmas/sfx_wild_win', 2, [], .1, False, 'NEW. A Star Wild joining a win: notes up to C6 (G5 C6, or C5 G5 C6), a celesta shimmer, paper glitter', target=-21.0, level=.5),
    **{f'lightUp_{s + 1}': S_((lambda s=s: light_up(s)), f'xmas/sfx_light_up_{s + 1}', 1, [], .1, False,
                              f'NEW. The frame lights, step {s + 1}: a Bakelite switch and marimba {LIGHT_NOTES[s]}' + (' over a full C chord' if s == 3 else ''),
                              single=True, target=[-23.0, -22.5, -22.0, -21.0][s], level=[.42, .44, .46, .5][s]) for s in range(4)},
    'lightsOut': S_(lights_out, 'xmas/sfx_lights_out', 2, [], .1, False, 'NEW. The lights settling back: a soft switch, three notes stepping down and away C5 A4 G4', target=-24.0, level=.36),
    'hohoho': S_(hohoho, 'xmas/sfx_w_hohoho', 1, ['hohoho'], .2, False, "In place of Santa's voice: a fist settling on the bar, three low marimba notes down G3 E3 C3, the fire", single=True, target=-21.0, level=.6),
    'merry': S_(merry, 'xmas/sfx_w_merry', 1, ['merry'], .2, False, 'In place of his "Merry Christmas": four warm notes up, a C chord glowing, the fire', single=True, target=-21.0, level=.45),
    # ---- the loops (mastered with no trim, fade or limiter: the last sample runs on into the first)
    'reels': S_(reels, 'sfx_reels', 1, ['reels'], 0, False, 'Loop under the falling reels: a wooden sled sliding over packed snow, a low rumble (seamless 2.0 s)', single=True, loop=True),
    'moneyTick': S_(money_tick, 'sfx_money_tick', 1, ['moneyTick'], 0, False, 'Counter ticker loop: thirty small wooden ticks, a deeper one every tenth (seamless 2.7 s)', single=True, loop=True),
    'coins': S_(coins, 'xmas/sfx_y_coins', 1, ['coins'], 0, False, 'Bonus tally loop: wooden beads tumbling (seamless 1.6 s)', single=True, loop=True),
}
SETS.update({f'sym_{s}': S_((lambda s=s: sym(s)), f'xmas/sfx_sym_{s.lower()}', 2, [f'sym_{s}'], .08, False, SYM[s]['purpose']) for s in SYM})


def target_of(c):
    if 'target' in c:
        return c['target']
    return float(np.mean([BEFORE[k]['lufs'] for k in c['old']]))


def level_of(c):
    if 'level' in c:
        return c['level']
    return float(np.mean([BEFORE[k]['level'] for k in c['old']]))


CREST = 15.0           # dB: a lone spike standing further than this above the sound's loudest 50 ms is rounded off


def tame(x):
    """Round off a lone spike (a cork's click, a latch's first contact): anything standing more than CREST dB above
    the level of the sound's loudest 50 ms is soft-clipped (tanh) towards that height. No memory, so nothing pumps;
    a sound without such a spike passes untouched."""
    d, _, _ = A.win_rms(x, SR, .05, hop=int(.005 * SR))
    T = 10 ** ((d.max() + CREST) / 20)
    if np.abs(x).max() <= T:
        return x
    return T * np.tanh(x / T)


def prep(x, fout):
    """Trimmed, a lone spike rounded off, the air shelf, the fades: what goes into the limiter."""
    return A.fades(A.shelf_soften(tame(A.trim(x, SR)), SR, 7500, +2.5), SR, .004, fout)


def reach(pre, limit=MAX_LIMIT):
    """The loudest a sound can be mastered: the limiter at CEIL taking `limit` dB off its top. (A short, peaky
    recording pressed further than that turns to mush; a low thump measures quiet however hard it is pressed.)"""
    g = CEIL + limit - A.peak_db(pre)
    return A.lufs(A.limiter(pre * 10 ** (g / 20), SR, CEIL), SR)


def to_loudness(pre, L, fout):
    """Gain into the limiter (bisected) so the result measures L LUFS; ends re-asserted at exact zero.
    Returns (mastered, dB the limiter took off the top)."""
    lo = L - A.lufs(pre, SR) - 1.0
    hi = lo + MAX_LIMIT + 12.0
    for _ in range(14):
        g = (lo + hi) / 2
        if A.lufs(A.limiter(pre * 10 ** (g / 20), SR, CEIL), SR) < L:
            lo = g
        else:
            hi = g
    g = (lo + hi) / 2
    y = A.limiter(pre * 10 ** (g / 20), SR, CEIL)
    y = A.fades(A.trim(y, SR, -80), SR, .004, min(fout, .03))
    for _ in range(2):         # the last trim and fade move the measure a little: put it back with plain gain, under the ceiling
        d = L - A.lufs(y, SR)
        if abs(d) < .03:
            break
        y = y * 10 ** (min(d, CEIL - A.peak_db(y)) / 20)
    return y, max(0.0, A.peak_db(pre) + g - CEIL)


def files_of(key):
    c = SETS[key]
    return [c['stem']] if c.get('single') else [f"{c['stem']}_{i}" for i in range(1, c['n'] + 1)]


def main():
    os.makedirs(kit.BUILD, exist_ok=True)
    rp = os.path.join(kit.BUILD, 'report.json')
    rep = json.load(open(rp)) if os.path.exists(rp) else {}
    want = sys.argv[1:]
    for key, c in SETS.items():
        if want and key not in want:
            continue
        res = c['fn']()
        if len(res) != c['n']:
            raise SystemExit(f"{key}: {c['n']} takes wanted, {len(res)} made")
        tgt = target_of(c)
        files = []
        if c.get('loop'):
            outs = [(master_loop(x, SR, tgt, CEIL), 0.0) for x, _ in res]
            aim = tgt
        else:
            # one loudness for every take of the cue: the old file's, or - if the takes cannot be pressed that far -
            # what half of them reach with MAX_LIMIT dB of limiting and all of them with 3 dB more.
            # tables.py makes the difference up in the page's level for the cue.
            pres = [prep(x, c['fout']) for x, _ in res]
            aim = min(tgt, float(np.median([reach(p) for p in pres])), min(reach(p, MAX_LIMIT + 3) for p in pres))
            outs = [to_loudness(p, aim, c['fout']) for p in pres]
        for stem, (x, info), (y, took) in zip(files_of(key), res, outs):
            p = os.path.join(kit.BUILD, stem + '.wav')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            A.write_wav(p, y)
            z = A.read_wav(p)[0]
            m = A.measure(z)
            m['frames'] = len(z)
            m['limited_db'] = round(took, 1)
            src = info.get('src')
            src = [src] if isinstance(src, str) else (src or [])
            sp = [kit.REP[k]['speech'] for k in src if k in kit.REP]
            m['source_speech'] = round(max(sp), 3) if sp else 0.0   # worst speech score of the generated takes it draws from
            files.append(dict(file=stem, **m, aim=round(aim, 2), info=info))
            print(f"{stem:28s} {m['seconds']:5.2f}s {m['lufs']:6.1f} LUFS (old {tgt:6.1f}) pk {m['peak_db']:6.1f} lim {took:4.1f} tail {m['tail_floor_db']:6.1f} "
                  f"cen {m['centroid_hz']:5d} sp {m['speech']:.3f}/{m['source_speech']:.3f} {info}" + ('   << limited hard' if took > MAX_LIMIT + 3.2 else ''), flush=True)
        rep[key] = dict(target=round(tgt, 2), level0=round(level_of(c), 3), purpose=c['purpose'], files=files, loop=bool(c.get('loop')),
                        single=bool(c.get('single')), jitter=c['jitter'], old=c['old'], keys=c.get('keys', [key]), stem=c['stem'], n=c['n'])
    json.dump(rep, open(rp, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
