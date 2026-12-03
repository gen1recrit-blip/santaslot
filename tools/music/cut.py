# Cut one cue out of a Lyria take: python3 cut.py <cue name> <take key> <bpm hint> <bar a> <bar b> [head]
#   loop = bars a..b of the take, its last 1/8 note crossfaded into what led up to bar a, so the end runs into the start
#   head = everything in the take before bar a (the build and hit of the total screen), played once before the loop
import json, sys, subprocess
import numpy as np, soundfile as sf, pyloudnorm as pyln
from numba import njit
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from mlib import *
LUFS = -15.0; CEIL = -1.5
name, key, bpm, ba, bb = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); OPT = dict((o.split("=") + ["1"])[:2] for o in sys.argv[6:]); HEAD = "head" in OPT
y = load(key); m, oenv, tempo, bt = beats(y, bpm); ph, _, _ = downbeat_phase(m, bt)
ia, ib = ph + 4 * (ba - 1), ph + 4 * (bb - 1); ta, tb = float(bt[ia]), float(bt[ib]); per = float(np.median(np.diff(bt)))
mono = y.mean(1)
def onset_near(t, win=.035):
    """the sample where the hit nearest t starts rising"""
    i0 = int((t - win) * SR); seg = np.abs(mono[i0: int((t + win) * SR)])
    e = signal.sosfiltfilt(signal.butter(2, 150, "low", fs=SR, output="sos"), seg); d = np.diff(e)
    return i0 + int(np.argmax(d))
a = onset_near(ta) - int(.008 * SR)
# line b up with a: first by the shape of the hits, then by the waveform if the two really are alike
L = int(.25 * SR); S = int(.045 * SR); b0 = int(tb * SR) - (int(ta * SR) - a)
envf = lambda x: np.maximum(0, np.diff(signal.sosfiltfilt(signal.butter(2, 60, "low", fs=SR, output="sos"), np.abs(x))))
ea = envf(mono[a - L: a + L]); best = (-2, 0)
for lag in range(-S, S + 1, 12):
    eb = envf(mono[b0 + lag - L: b0 + lag + L]); c = float(ea @ eb / (np.linalg.norm(ea) * np.linalg.norm(eb) + 1e-12))
    if c > best[0]: best = (c, lag)
env_c, lag = best
bpf = lambda x: signal.sosfiltfilt(signal.butter(2, [60, 2500], "band", fs=SR, output="sos"), x)
wa = bpf(mono[a - L: a + L]); bestw = (-2, 0)
for d in range(-144, 145):
    wb = bpf(mono[b0 + lag + d - L: b0 + lag + d + L]); c = float(wa @ wb / (np.linalg.norm(wa) * np.linalg.norm(wb) + 1e-12))
    if c > bestw[0]: bestw = (c, d)
b = b0 + lag + (bestw[1] if bestw[0] > .3 else 0)
# the loop. Its ends are joined by a 1/8-note crossfade, on whichever side the take is more alike:
#   "end":   the loop's last 1/8 note fades into what led up to bar a  (so the end runs into the start)
#   "start": the loop's first 1/8 note fades in from what followed bar b (so the end carries on as it did in the take)
x = int(float(OPT["xf"]) * per * SR) if "xf" in OPT else int(min(.30, max(.12, per / 2)) * SR)
cc = lambda p, q: max(0.0, float(np.corrcoef(p.mean(1), q.mean(1))[0, 1]))
c_pre, c_post = cc(y[a - x:a], y[b - x:b]), cc(y[a:a + x], y[b:b + x])
MODE = "end" if (HEAD or "end" in OPT) else "start" if "start" in OPT else ("end" if c_pre >= c_post else "start")
fi = np.linspace(0, 1, x)[:, None]; fo = 1 - fi
loop = y[a:b].copy()
if MODE == "end":
    c = c_pre; g = 1 / np.sqrt(fo ** 2 + fi ** 2 + 2 * fo * fi * c); loop[-x:] = (loop[-x:] * fo + y[a - x:a] * fi) * g
else:
    c = c_post; g = 1 / np.sqrt(fo ** 2 + fi ** 2 + 2 * fo * fi * c); loop[:x] = (y[b:b + x] * fo + loop[:x] * fi) * g
head = np.zeros((0, 2), np.float32)
if HEAD:
    s = int(float(OPT["head"]) * SR) if OPT["head"] != "1" else max(0, int(np.argmax(np.abs(mono) > 10 ** (-48 / 20))) - int(.006 * SR))
    if "hend" in OPT:      # the head stops at an earlier bar and its last 1/8 note fades into the lead-up to the loop
        h = onset_near(float(bt[ph + 4 * (int(OPT["hend"]) - 1)])) - int(.008 * SR); head = y[s:h].copy()
        ch = cc(y[h - x:h], y[a - x:a]); gh = 1 / np.sqrt(fo ** 2 + fi ** 2 + 2 * fo * fi * ch); head[-x:] = (head[-x:] * fo + y[a - x:a] * fi) * gh
    else:
        head = y[s:a].copy()
    k = int(.004 * SR); head[:k] *= np.linspace(0, 1, k)[:, None]
# level: -15 LUFS over the cue as it plays, peaks held under -1.5 dBFS by a gentle look-ahead limiter
@njit(cache=True)
def release(g, k):
    out = g.copy()
    for i in range(1, len(g)):
        r = out[i - 1] + (1 - out[i - 1]) * k
        if out[i] > r: out[i] = r
    return out
def limiter(z, circular):
    thr = 10 ** (CEIL / 20); zz = np.concatenate([z, z, z]) if circular else z
    need = np.minimum(1, thr / np.maximum(np.abs(zz).max(1), 1e-9)); n = int(.005 * SR)
    gg = minimum_filter1d(need, size=2 * n + 1, mode="nearest"); gg = release(gg, 1 - np.exp(-1 / (.12 * SR))); gg = uniform_filter1d(gg, size=n, mode="nearest")
    gg = np.minimum(gg, minimum_filter1d(need, size=3, mode="nearest"))
    out = zz * gg[:, None]
    return (out[len(z): 2 * len(z)] if circular else out), float(20 * np.log10(gg.min()))
meter = pyln.Meter(SR)
gain = 10 ** ((LUFS - meter.integrated_loudness(np.concatenate([head, loop]).astype(np.float64))) / 20)
loop *= gain; head *= gain
if HEAD:
    both, red = limiter(np.concatenate([head, loop, loop, loop]), False); head = both[:len(head)]; loop = both[len(head) + len(loop): len(head) + 2 * len(loop)]
else:
    loop, red = limiter(loop, True)
cue = np.concatenate([head, loop]).astype(np.float32)
sf.write(f"out/{name}.wav", cue, SR, subtype="PCM_24")
# how it plays in the game: head, loop, and the loop coming round again
again = np.concatenate([head, loop, loop[: int(min(len(loop), 14 * SR))]])
sf.write(f"out/{name}_play.wav", again.astype(np.float32), SR, subtype="PCM_16")
seam = np.concatenate([loop[-int(8 * SR):], loop[: int(8 * SR)]]); sf.write(f"out/{name}_seam.wav", seam.astype(np.float32), SR, subtype="PCM_16")
frames = len(loop); bars = bb - ba; ld = layer_diff(mono, a, b, per)
meta = dict(name=name, take=key, bars=bars, a=round(a / SR, 3), b=round(b / SR, 3), frames=frames, head=len(head), dur=round(frames / SR, 3), head_s=round(len(head) / SR, 3),
            bpm=round(bars * 4 * 60 / (frames / SR), 3), env_corr=round(env_c, 3), wave_corr=round(bestw[0], 3), xfade_ms=round(x / SR * 1000), xfade_corr=round(c, 3), mode=MODE, layers=ld, c_pre=round(c_pre, 3), c_post=round(c_post, 3),
            lufs=round(float(meter.integrated_loudness(cue.astype(np.float64))), 2), peak=round(float(20 * np.log10(np.abs(cue).max())), 2), limiter_db=round(red, 2), gain_db=round(float(20 * np.log10(gain)), 2))
json.dump(meta, open(f"out/{name}.json", "w")); print(json.dumps(meta))
