"""The kit every recipe in build.py is made with (ported from Slay Ride's build.py, 2026-12-12): choosing excerpts of
the cleaned generated takes (art/sfx_raw/clean), mixing layers by loudness, soft whooshes and thumps, and the seamless
loop helpers."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import cabin as C
from audio import SR, hz

CLEAN = os.path.join(A.RAW, 'clean')
BUILD = os.path.join(A.RAW, 'build')
REP = json.load(open(os.path.join(A.RAW, 'analysis.json')))
_cache = {}


# ------------------------------------------------------------------ foley pieces
def clean(key):
    if key not in _cache:
        _cache[key] = A.read_wav(os.path.join(CLEAN, key + '.wav'))[0]
    return _cache[key]


EXCLUDE = set()     # takes rejected by eye on the review sheet (review.py)


def takes(name):
    return sorted([k for k, r in REP.items() if r['name'] == name and not r['reject'] and k not in EXCLUDE],
                  key=lambda k: REP[k]['take'])


def _onset(x, a, b):
    """Precise onset inside event [a, b): first point within 30 dB of the event's peak, minus 4 ms."""
    d = A.envelope_db(x[a:b], SR, .002)
    i = int(np.argmax(d > d.max() - 30))
    return max(0, a + i - int(.004 * SR))


def _end_trim(seg, rel=-45):
    d = A.envelope_db(seg, SR, .005)
    on = np.nonzero(d > d.max() + rel)[0]
    return seg[:on[-1] + 1] if len(on) else seg


def tail_fade(seg, t=.09):
    """Every excerpt ends on a raised-cosine fade (over 90 ms or the last quarter): a sound still going
    where the window cuts it fades away instead of stopping dead."""
    seg = seg.copy()
    n = min(len(seg) // 4, int(t * SR))
    if n > 2:
        seg[-n:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    return seg


def _score(seg, full_after, ideal):
    """Higher is better: complete (decays inside the window), not speech-like, near the ideal length."""
    d = A.envelope_db(seg, SR, .01)
    end_lvl = d[-int(.01 * SR):].mean() - d.max() if len(seg) > SR // 50 else 0
    e_in = np.square(seg).sum(); e_all = np.square(full_after).sum() + 1e-20
    sp = A.speech_score(seg, SR)[0]
    s = 2.0 * (e_in / e_all) - abs(len(seg) / SR - ideal) / ideal - 8 * sp
    if end_lvl > -20:
        s -= .5
    return float(s)


def excerpts(name, maxdur, ideal=None, mode='main', min_peak_rel=-6, min_event=0.0):
    """Candidate excerpts from every good take of `name`.
    mode 'main': from the first event within min_peak_rel dB of the take's loudest, maxdur long.
    mode 'end':  the last maxdur seconds of the longest event (ends on its natural stop).
    mode 'each': every event on its own (trimmed to maxdur).
    mode 'longest': from the onset of the longest continuous event."""
    ideal = ideal or maxdur * .8
    out = []
    for k in takes(name):
        x = clean(k)
        ev = A.events(x, SR, -36, gap=.05, min_len=.02)
        if not ev:
            continue
        top = max(p for _, _, p in ev)
        if mode == 'each':
            for a, b, p in ev:
                if p < top - 12:
                    continue
                s = _onset(x, a, b)
                seg = _end_trim(x[s:min(b + int(.03 * SR), s + int(maxdur * SR))])
                out.append(dict(key=k, at=s / SR, seg=seg, score=_score(seg, x[s:b + int(.05 * SR)], ideal), peak=p))
            continue
        if mode == 'end':
            a, b, p = max(ev, key=lambda e: e[1] - e[0])
            s = max(a, b - int(maxdur * SR))
            seg = _end_trim(x[s:b + int(.03 * SR)])
            out.append(dict(key=k, at=s / SR, seg=seg, score=(b - a) / SR, peak=p))
            continue
        if mode == 'longest':          # the longest continuous event (a whoosh, not the click before it)
            a, b, p = max(ev, key=lambda e: e[1] - e[0])
            if (b - a) / SR < min_event:
                continue
        else:
            a, b, p = next(e for e in ev if e[2] >= top + min_peak_rel)
        s = _onset(x, a, b)
        seg = _end_trim(x[s:s + int(maxdur * SR)])
        out.append(dict(key=k, at=s / SR, seg=seg, score=_score(seg, x[s:s + int(2.5 * SR)], ideal), peak=p))
    for c in out:
        c['sp'] = A.speech_score(c['seg'], SR)[0]
        c['seg'] = tail_fade(c['seg'])
    return sorted([c for c in out if c['sp'] <= .08], key=lambda c: -c['score'])


def choose(cands, n=3, distinct=True):
    """Best candidate, then the most alike of the next best (duration and brightness), distinct takes."""
    if not cands:
        raise RuntimeError('no candidates')
    best = cands[0]
    cands_all = list(cands)
    feat = lambda c: (np.log(len(c['seg']) / SR + .02), np.log(A.centroid(c['seg'], SR) + 1))
    fb = feat(best)
    dmin = .6 * len(best['seg'])
    cands = [c for c in cands if len(c['seg']) >= dmin] or cands
    pool = [c for c in cands[1:10] if c['score'] > best['score'] - 1.2]
    pool.sort(key=lambda c: abs(feat(c)[0] - fb[0]) + .7 * abs(feat(c)[1] - fb[1]) - .15 * c['score'])
    pick, used = [best], {best['key']}
    for rnd in (0, 1, 2):          # 0: alike + distinct takes; 1: any length, distinct; 2: any
        src = pool + cands if rnd == 0 else (cands_all if rnd == 1 else cands_all)
        for c in src:
            if len(pick) == n:
                break
            if any(c is p for p in pick) or (rnd < 2 and c['key'] in used):
                continue
            pick.append(c); used.add(c['key'])
    return pick


def tune(seg, min_peaky=18, max_shift=1.6):
    """If the excerpt has a clear pitch, nudge it (by resampling) onto the key (audio.PENTA)."""
    f, pk = A.dominant_pitch(seg, SR)
    if pk < min_peaky:
        return seg, 0.0
    _, sh = A.penta_snap(f)
    if abs(sh) > max_shift:
        return seg, 0.0
    return A.pitch_shift_resample(seg, sh), float(sh)


# ------------------------------------------------------------------ mixing
def st(m, width=.35):
    return A.to_stereo(m, width) if m.ndim == 1 else m


def lvl(x, rel_db, ref=-24.0):
    """Scale a layer so its loudness is ref + rel_db LUFS (relative balance between layers)."""
    if np.abs(x).max() == 0:
        return x
    return x * 10 ** ((ref + rel_db - A.lufs(st(x), SR)) / 20)


def mix(layers, cap=None):
    """layers: [(signal, at_seconds, rel_db)] -> stereo sum, cut at cap seconds (with a fade)."""
    n = max(int(at * SR) + len(x) for x, at, _ in layers)
    out = np.zeros((n, 2))
    for x, at, rel in layers:
        y = lvl(st(x), rel)
        i = int(at * SR)
        out[i:i + len(y)] += y
    if cap and len(out) > cap * SR:
        out = out[:int(cap * SR)]
        nf = int(.08 * SR)
        out[-nf:] *= (.5 + .5 * np.cos(np.linspace(0, np.pi, nf)))[:, None]
    return out


def fade_in(x, t):
    n = int(t * SR); x = x.copy()
    x[:n] *= np.linspace(0, 1, n)[:, None] if x.ndim == 2 else np.linspace(0, 1, n)
    return x


def soft(x, f=6500):
    # (2026-11-13) a gentle roll-off far above where it was: every call's own cutoff is raised to at least 11 kHz
    return A.lp(x, max(f, 11000), SR, 2)



# ------------------------------------------------------------------ shared helpers
def ends(x, t=.025):
    """A raised-cosine fade over a synth piece's last t s, so a layer that stops inside a file never clicks."""
    x = np.array(x, dtype=float)
    n = min(len(x) // 3, int(t * SR))
    if n > 2:
        f = .5 + .5 * np.cos(np.linspace(0, np.pi, n))
        x[-n:] *= f[:, None] if x.ndim == 2 else f
    return x








def svf_band(x, fc, q=.8):
    """Band-pass x (mono) through a TPT state-variable filter whose centre follows fc (Hz, one per sample)."""
    g = np.tan(np.pi * np.clip(fc, 20, SR * .45) / SR)
    k = 1.0 / q
    a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2
    out = np.empty_like(x)
    ic1 = ic2 = 0.0
    for i in range(len(x)):
        v3 = x[i] - ic2
        v1 = a1[i] * ic1 + a2[i] * v3
        v2 = ic2 + a2[i] * ic1 + a3[i] * v3
        ic1 = 2 * v1 - ic1; ic2 = 2 * v2 - ic2
        out[i] = v1
    return out


def whoosh(dur, f0, f1, peak=.5, q=.9, lp=3500, seed=0, curve=1.5):
    """Soft air whoosh: noise through a band-pass sweeping f0 -> f1 (exponentially), swelling to its
    loudest at `peak` (fraction of dur) and away again; low-passed so it never hisses."""
    n = int(dur * SR)
    t = np.arange(n) / n
    rng = np.random.default_rng(seed)
    y = svf_band(rng.standard_normal(n), f0 * (f1 / f0) ** t, q)
    pk = max(.02, min(.98, peak))
    e = np.where(t < pk, .5 - .5 * np.cos(np.pi * t / pk), .5 + .5 * np.cos(np.pi * (t - pk) / (1 - pk))) ** curve
    return A.lp(y * e, lp, SR, 4)


def pan(m, p0=0.0, p1=None):
    """Mono -> stereo, equal-power pan moving from p0 to p1 (-1 left .. 1 right)."""
    p1 = p0 if p1 is None else p1
    p = np.linspace(p0, p1, len(m))
    a = (p + 1) * np.pi / 4
    return np.stack([m * np.cos(a), m * np.sin(a)], 1)


def thump(f0, f1, dur, tau=.12, glide=.05, att=.003):
    """Soft low thump: a sine falling from f0 to f1 (time constant glide) under a soft attack."""
    t = np.arange(int(dur * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t / glide)
    return ends(np.sin(2 * np.pi * np.cumsum(f) / SR) * C.env(len(t), att, tau), min(.03, dur / 4))






def loop_freq(f, n):
    """The frequency nearest f that fits a whole number of cycles into n samples (a seamless loop)."""
    return max(1, round(f * n / SR)) * SR / n


def circ_noise(n, lo, hi, seed=0, tilt=-3.0):
    """Exactly periodic band-limited noise (n samples): shaped in the FFT domain, so its end runs on into its start."""
    rng = np.random.default_rng(seed)
    F = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    w = np.clip((f - lo * .7) / (lo * .3), 0, 1) * np.clip((hi * 1.3 - f) / (hi * .3), 0, 1)
    w = w * (np.maximum(f, lo) / lo) ** (tilt / 6.02)          # tilt dB/oct: darker as it goes up
    y = np.fft.irfft(F * w, n)
    return y / (np.abs(y).max() + 1e-12)


def master_loop(x, sr, target, ceil_db=-6.5):
    """A loop: the warm shelf applied around the loop (three copies, the middle kept), gain to the target
    loudness, and if that peaks over the ceiling a plain gain down - no trim, no fades, no limiter, so the
    last sample still runs on into the first."""
    n = len(x)
    y = A.shelf_soften(np.concatenate([x, x, x]), sr, 6000, -3)[n:2 * n]
    y = y * 10 ** ((target - A.lufs(np.concatenate([y, y, y]), sr)) / 20)
    pk = np.abs(y).max()
    if pk > 10 ** (ceil_db / 20):
        y *= 10 ** (ceil_db / 20) / pk
    return y


def foley(name, maxdur, n, ideal=None, mode='each', lpf=6500, tune_it=False, min_s=0.0, max_s=None):
    """n alike excerpts of a generated take set (cleaned), low-passed, optionally nudged onto the scale."""
    cands = [c for c in excerpts(name, maxdur, ideal, mode=mode) if len(c['seg']) >= min_s * SR
             and (max_s is None or len(c['seg']) <= max_s * SR)] or excerpts(name, maxdur, ideal, mode=mode)
    out = []
    for c in choose(cands, n):
        seg, sh = tune(c['seg']) if tune_it else (c['seg'], 0.0)
        out.append((soft(seg, lpf), dict(src=c['key'], at=round(c['at'], 3), tuned_st=round(sh, 2))))
    return out


def around_peak(name, pre, post, n):
    """The loudest moment of each take's longest event, from `pre` s before it to `post` s after (a pass-by)."""
    out = []
    for k in takes(name):
        x = clean(k)
        ev = A.events(x, SR, -36, gap=.1, min_len=.1)
        if not ev:
            continue
        a, b, _ = max(ev, key=lambda e: e[1] - e[0])
        d = A.envelope_db(x[a:b], SR, .03)
        pk = a + int(np.argmax(d))
        s0, s1 = max(0, pk - int(pre * SR)), min(len(x), pk + int(post * SR))
        seg = x[s0:s1]
        out.append(dict(key=k, at=s0 / SR, seg=seg, pk=(pk - s0) / SR, score=(b - a) / SR - abs(pk - s0 - pre * SR) / SR,
                        sp=A.speech_score(seg, SR)[0]))
    out = sorted([c for c in out if c['sp'] <= .08], key=lambda c: -c['score'])
    return out[:n]



def loudest_hit(name, dur, n, rise_db=20):
    """Each take's loudest transient: from where its attack rises within rise_db of the peak (less 4 ms), dur s
    long - so the hit sits 4 ms in, never after a stretch of lead-in."""
    out = []
    for k in takes(name):
        x = clean(k)
        d = A.envelope_db(x, SR, .002)
        pk = int(np.argmax(d))
        i = pk
        while i > 0 and d[i] > d[pk] - rise_db and pk - i < int(.05 * SR):
            i -= 1
        s0 = max(0, i - int(.004 * SR))
        seg = tail_fade(x[s0:s0 + int(dur * SR)], .15)
        crest = d[pk] - np.median(d[s0:s0 + int(dur * SR)])
        out.append(dict(key=k, at=s0 / SR, seg=seg, score=crest, sp=A.speech_score(seg, SR)[0]))
    return sorted([c for c in out if c['sp'] <= .08], key=lambda c: -c['score'])[:n]


# ------------------------------------------------------------------ more helpers (2026-12-12)
def dark(x, f, order=2):
    """A real low-pass (soft() never goes under 11 kHz)."""
    return A.lp(x, f, SR, order)


def add(*xs):
    """Sum signals of different lengths (padded to the longest)."""
    n = max(len(x) for x in xs)
    out = np.zeros((n,) + xs[0].shape[1:])
    for x in xs:
        out[:len(x)] += x
    return out


def rev(x):
    return np.array(x[::-1], dtype=float)


def cut(x, dur, fade=.03):
    """The first dur seconds, faded out over the last `fade` s."""
    x = np.array(x[:int(dur * SR)], dtype=float)
    return ends(x, fade)


def pick(name, maxdur, n=3, mode='main', ideal=None, tune_it=False, min_s=0.0, max_s=None, lpf=None, **kw):
    """n excerpts of a generated set (cleaned), each from a different take where the set has enough good ones, nudged
    onto the key if asked, darkened if asked. Returns [(stereo segment, take key)] - fewer than n when the set has fewer
    good takes (callers cycle)."""
    allc = excerpts(name, maxdur, ideal, mode=mode, **kw)
    cands = [c for c in allc if len(c['seg']) >= min_s * SR and (max_s is None or len(c['seg']) <= max_s * SR)] or allc
    if not cands:
        raise RuntimeError(f'{name}: no usable take')
    out = []
    for c in choose(cands, n):
        seg, sh = tune(c['seg']) if tune_it else (c['seg'], 0.0)
        if lpf:
            seg = dark(seg, lpf)
        out.append((seg, c['key']))
    return out


def hit(name, dur, n=3, lpf=None):
    """Each take's loudest transient, `dur` s from just before its attack: [(stereo segment, take key)], the
    sharpest first."""
    hs = loudest_hit(name, dur, n)
    if not hs:
        raise RuntimeError(f'{name}: no usable take')
    return [(dark(h['seg'], lpf) if lpf else h['seg'], h['key']) for h in hs]


def texture(name, dur, n=2, fin=.05, fout=.15, lpf=None):
    """n stretches of a continuous generated sound (a gust, a pour, a slide): `dur` s around each take's loudest
    moment, faded in and out. [(stereo segment, take key)], the longest events first."""
    cs = around_peak(name, dur * .45, dur * .55, n)
    if not cs:
        raise RuntimeError(f'{name}: no usable take')
    out = []
    for c in cs:
        seg = tail_fade(fade_in(c['seg'], fin), fout)
        out.append((dark(seg, lpf) if lpf else seg, c['key']))
    return out


def loop_xfade(x, n, xf):
    """A seamless loop of n samples cut from a continuous texture x (len >= n + xf): the xf samples after the loop's
    end are crossfaded (equal power) over its first xf samples, so its last sample runs on into its first."""
    assert len(x) >= n + xf
    y = np.array(x[:n], dtype=float)
    u = np.linspace(0, np.pi / 2, xf)
    fi, fo = np.sin(u), np.cos(u)
    if y.ndim == 2:
        fi, fo = fi[:, None], fo[:, None]
    y[:xf] = y[:xf] * fi + x[n:n + xf] * fo
    return y


def wrap_add(dst, src, at):
    """Add src into the loop dst at sample `at`, wrapping round its end (so a sound that rings past the loop point
    comes back in at the start)."""
    idx = (int(at) + np.arange(len(src))) % len(dst)
    np.add.at(dst, idx, src)
    return dst


# ------------------------------------------------------------------ generated single notes, played as a sampler
def measure_pitch(seg, lo=80, hi=1600):
    """The fundamental of a single struck or plucked note: the lowest strong spectral peak (within 18 dB of the
    strongest in lo..hi) of the part that rings (30 - 450 ms), refined by parabolic interpolation on a zero-padded
    FFT. Returns (Hz, how far the peak stands above the band's median in dB, drift in cents between the first and
    the second half of that stretch)."""
    m = seg.mean(1) if seg.ndim == 2 else seg
    a, b = int(.03 * SR), min(len(m), int(.45 * SR))
    if b - a < int(.08 * SR):
        return 0.0, 0.0, 0.0

    def peak(x):
        N = 1 << 17
        X = np.abs(np.fft.rfft(x * np.hanning(len(x)), N))
        f = np.fft.rfftfreq(N, 1 / SR)
        band = (f >= lo) & (f <= hi)
        Xb, fb = X[band], f[band]
        top = Xb.max()
        from scipy.signal import find_peaks
        pk, _ = find_peaks(Xb, height=top * 10 ** (-18 / 20), distance=int(30 / (f[1] - f[0])))
        if not len(pk):
            return 0.0, 0.0
        i = pk[0]
        y0, y1, y2 = np.log(Xb[i - 1] + 1e-20), np.log(Xb[i] + 1e-20), np.log(Xb[i + 1] + 1e-20)
        d = .5 * (y0 - y2) / (y0 - 2 * y1 + y2 + 1e-20)
        return float(fb[i] + d * (f[1] - f[0])), float(20 * np.log10(Xb[i] / (np.median(Xb) + 1e-20)))

    f0, conf = peak(m[a:b])
    h = (a + b) // 2
    f1, _ = peak(m[a:h]); f2, _ = peak(m[h:b])
    drift = 1200 * np.log2(f2 / f1) if f1 > 0 and f2 > 0 else 99.0
    return f0, conf, float(drift)


class Sampler:
    """The good takes of a set of generated single notes (spec kind 'tone'), each with its pitch measured, played
    at any pitch by resampling the nearest one (within max_st semitones). A real recorded mallet under the
    synthesised voice."""

    def __init__(self, name, min_conf=30.0, max_drift=12.0, min_len=.25):
        self.name, self.notes = name, []
        for k in takes(name):
            x = clean(k)
            ev = A.events(x, SR, -40, gap=.15, min_len=.1)
            if not ev:
                continue
            a, b, p = max(ev, key=lambda e: e[2])              # the loudest event: the note
            s = _onset(x, a, b)
            seg = x[s:min(len(x), b + int(.05 * SR))]
            if len(seg) < min_len * SR:
                continue
            f0, conf, drift = measure_pitch(seg)
            ok = f0 > 0 and conf >= min_conf and abs(drift) <= max_drift and len(ev) <= 2
            self.notes.append(dict(key=k, seg=seg, f0=f0, conf=conf, drift=drift, ok=ok, events=len(ev), seconds=len(seg) / SR))
        self.good = [n for n in self.notes if n['ok']]

    def play(self, f, dur, idx=0, max_st=7.0):
        """(stereo segment at pitch f cut to dur, take key, semitones it was moved), or None if no take is near."""
        c = sorted(self.good, key=lambda n: abs(12 * np.log2(f / n['f0'])))
        c = [n for n in c if abs(12 * np.log2(f / n['f0'])) <= max_st][:3]
        if not c:
            return None
        n = c[idx % len(c)]
        st_ = 12 * np.log2(f / n['f0'])
        seg = A.pitch_shift_resample(n['seg'], st_) if abs(st_) > .02 else n['seg']
        return cut(seg, dur, min(.08, dur / 3)), n['key'], float(st_)
