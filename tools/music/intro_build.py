# The bonus intro the owner approved in round 2 (make_v2.py music_intro), laid out the way the game plays an intro:
# a head that plays once (bars 1-3) and a loop (bars 4-11). Same notes, same instruments, same bar length; the last
# bar's ring-out is folded onto the loop's first bar instead of being faded out, so it goes round with no seam.
import json, sys, numpy as np, soundfile as sf, pyloudnorm as pyln
V2 = "/home/claude/gsg2/sfx/make_v2.py"
src = open(V2).read(); src = src[:src.index("# ---------------------------------------------------------------- render, level, encode")]
sys.argv = ["make_v2", "/tmp/unused"]; g = {"__file__": V2, "__name__": "make_v2"}; exec(compile(src, V2, "exec"), g)
SR, hz, T, mar, kal, pad, hp, noise, thud, knock, C, MOODS, INFO = (g[k] for k in "SR hz T mar kal pad hp noise thud knock C MOODS INFO".split())
prog = [C("A1", "A3", "C4", "E4", "A4"), C("F1", "F3", "A3", "C4", "F4"), C("C2", "C4", "E4", "G4", "C5"), C("G1", "G3", "B3", "D4", "G4")]
lead = [["A4", None, "C5", None, "E5", None, "A5", None], ["C5", None, "F5", None, "A5", None, "C6", None], ["E5", None, "G5", None, "C6", None, "E6", None], ["D5", "G5", "B5", "D6", "G6", None, None, None]]
mood = MOODS["intro"]; bars = 11; HEADBARS = 3
span = INFO["music_intro"]["dur"] / bars; beat = span / 4
bar_n = lambda k: int(round(k * span * SR)); total = bar_n(bars); x = np.zeros((total + 4 * SR, 2))
def put(s, at, gain=1.0, pan=0.0):
    i = int(at * SR); st = np.stack([s * (1 - max(0, pan)), s * (1 + min(0, pan))], 1) * gain; k = min(len(st), len(x) - i); x[i:i + k] += st[:k]
for b in range(bars):
    root, chord = prog[b % len(prog)]; t0 = b * span; rf = hz(root)
    for k, mult in ((0, 1), (2, 1.5 if b % 2 else 1)):
        n = int(SR * beat * 1.6); tt = T(n)
        put((np.sin(2 * np.pi * rf * mult * tt) + .35 * np.sin(4 * np.pi * rf * mult * tt)) * np.exp(-tt * 3.2) * np.minimum(1, tt / .008), t0 + k * beat, .5)
    for k, step in enumerate(mood["pattern"]):
        if step is None: continue
        put(mar(hz(chord[step % len(chord)]) * (2 if step >= len(chord) else 1), .3), t0 + k * beat / 2, mood["pluck"], (-.35, .35)[k % 2])
    ph = lead[b % len(lead)]
    for k, nm in enumerate(ph):
        if nm: put(kal(hz(nm), .9 if k == len(ph) - 1 else .6), t0 + k * beat / 2, mood["lead"], .1)
    put(pad([hz(c) for c in chord[:3]], span * 1.02, span * .2, span * .25), t0, mood["pad"])
    div = mood["shake"]
    for k in range(4 * div):
        n = int(SR * .05); put(hp(noise(n), 5000) * np.exp(-T(n) * 70), t0 + k * beat / div, mood["shaker"] * (1 if k % div == 0 else .55), .2)
    for k in mood["kick"]: put(thud(95, 45, .22, .09), t0 + k * beat, mood["thump"])
    for k in mood["tick"]: put(knock(1000, .04, .4), t0 + k * beat, mood["thump"] * .5, -.2)
hs = bar_n(HEADBARS); cue = x[:total].copy(); tail = x[total:]; cue[hs: hs + len(tail)] += tail[: total - hs]
cue[: int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))[:, None]
sys.path.insert(0, "."); import importlib
meter = pyln.Meter(SR); cue *= 10 ** ((-15.0 - meter.integrated_loudness(cue)) / 20)
# peaks under -1.5 dBFS: the same gentle limiter as the other cues (head, then the loop as it comes round)
from scipy.ndimage import minimum_filter1d, uniform_filter1d
def limiter(z):
    thr = 10 ** (-1.5 / 20); need = np.minimum(1, thr / np.maximum(np.abs(z).max(1), 1e-9)); n = int(.005 * SR)
    gg = minimum_filter1d(need, size=2 * n + 1, mode="nearest"); out = gg.copy(); k = 1 - np.exp(-1 / (.12 * SR))
    for i in range(1, len(out)):
        r = out[i - 1] + (1 - out[i - 1]) * k
        if out[i] > r: out[i] = r
    gg = np.minimum(uniform_filter1d(out, size=n, mode="nearest"), minimum_filter1d(need, size=3, mode="nearest")); return z * gg[:, None], float(20 * np.log10(gg.min()))
head, loop = cue[:hs], cue[hs:]
both, red = limiter(np.concatenate([head, loop, loop, loop])); head = both[:hs]; loop = both[hs + len(loop): hs + 2 * len(loop)]
cue = np.concatenate([head, loop]).astype(np.float32)
sf.write("out/intro.wav", cue, SR, subtype="PCM_24")
sf.write("out/intro_play.wav", np.concatenate([head, loop, loop[: 10 * SR]]).astype(np.float32), SR, subtype="PCM_16")
meta = dict(name="intro", take="make_v2 music_intro", bars=bars - HEADBARS, frames=len(loop), head=hs, dur=round(len(loop) / SR, 3), head_s=round(hs / SR, 3), bpm=round((bars - HEADBARS) * 4 * 60 / (len(loop) / SR), 3),
            lufs=round(float(meter.integrated_loudness(cue.astype(np.float64))), 2), peak=round(float(20 * np.log10(np.abs(cue).max())), 2), limiter_db=round(red, 2))
json.dump(meta, open("out/intro.json", "w")); print(json.dumps(meta))
