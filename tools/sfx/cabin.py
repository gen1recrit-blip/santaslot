"""The pitched voices of Mr. & Mrs. Claus's sound effects (48 kHz mono float, noise-free by construction): a warm
rosewood marimba, a kalimba, a soft celesta-like felt mallet, a log drum, and a small wooden room to sit them in.

The owner's rule (2026-11-30): soft wood, snow, paper, cloth and warm marimba; NO bells, NO jingles, NO voices, nothing
shrill. So nothing here rings like metal for long: upper partials are few, quiet and gone within a few tens of
milliseconds, and every voice is low-passed.

Everything pitched is in C major pentatonic (C D E G A = A minor pentatonic), the key the music loop measures
(musickey.py)."""
import numpy as np
from scipy import signal
from audio import SR, hz

TAU = 2 * np.pi


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def env(n, att, tau):
    """A raised-cosine attack (att s), then an exponential decay (time constant tau)."""
    t = np.arange(n) / SR
    a = np.where(t < att, .5 - .5 * np.cos(np.pi * np.clip(t / max(att, 1e-6), 0, 1)), 1.0)
    return a * np.exp(-np.maximum(0, t - att) / tau)


def endfade(x, t=.03):
    x = np.array(x, dtype=float)
    k = min(len(x) // 3, int(t * SR))
    if k > 2:
        f = .5 + .5 * np.cos(np.linspace(0, np.pi, k))
        x[-k:] *= f[:, None] if x.ndim == 2 else f
    return x


def bandnoise(rng, n, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), rng.standard_normal(n))


def _lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, min(f, SR * .45), 'lowpass', fs=SR, output='sos'), x)


def _bend(f, t, bend, bend_t):
    """A pitch that starts at f and settles `bend` semitones away (time constant bend_t): a drooping or rising note."""
    if not bend:
        return TAU * f * t
    fi = f * 2 ** (bend * (1 - np.exp(-t / bend_t)) / 12)
    return TAU * np.cumsum(fi) / SR


# ------------------------------------------------------------------ the voices
def marimba(f, dur=.8, vel=.8, tau=None, seed=0, bend=0.0, bend_t=.12, hard=.5):
    """A rosewood marimba bar under a yarn mallet. A tuned bar's modes sit at 1 : 4 : ~9.9; the upper two are short
    (the mallet's knock), the fundamental sings on over its resonator. Low bars ring longer. `hard` 0..1 is the
    mallet: softer = fewer highs, a slower contact."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    tau = tau or float(np.clip(.42 * (262 / f) ** .55, .1, .75))
    ph = _bend(f, t, bend, bend_t)
    att = .0035 - .002 * hard
    x = np.sin(ph + rng.uniform(0, TAU)) * env(len(t), att, tau)
    x += .12 * np.sin(ph * 2.0 + rng.uniform(0, TAU)) * env(len(t), att, tau * .45)          # the tube's octave, faint
    if 4 * f < 9000:
        x += (.16 + .22 * hard) * vel * np.sin(ph * 4.0 * (1 + rng.uniform(-.002, .002)) + rng.uniform(0, TAU)) * env(len(t), att * .7, tau * .16)
    if 9.9 * f < 9000:
        x += (.04 + .10 * hard) * vel * np.sin(ph * 9.9 + rng.uniform(0, TAU)) * env(len(t), att * .5, tau * .06)
    # the mallet's contact: a few ms of soft low noise, darker for a softer mallet
    n = int(.03 * SR)
    k = _lp(rng.standard_normal(n), 900 + 2600 * hard) * env(n, .0008, .004 + .004 * (1 - hard))
    x[:n] += (.10 + .16 * hard) * vel * k / (np.abs(k).max() + 1e-9)
    return endfade(x * vel, min(.05, dur / 4))


def kalimba(f, dur=.9, vel=.8, tau=None, seed=0, bend=0.0, bend_t=.12):
    """A kalimba tine plucked with a thumb over a wooden box: the tine's own second mode is far up and inharmonic
    (~5.9x) and gone in a blink; what stays is a round fundamental and the box's soft thump."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    tau = tau or float(np.clip(.36 * (523 / f) ** .4, .12, .6))
    ph = _bend(f, t, bend, bend_t)
    x = np.sin(ph + rng.uniform(0, TAU)) * env(len(t), .0015, tau)
    x += .10 * np.sin(2 * ph + rng.uniform(0, TAU)) * env(len(t), .0015, tau * .5)
    x += .05 * np.sin(3 * ph + rng.uniform(0, TAU)) * env(len(t), .0015, tau * .3)
    if 5.9 * f < 9000:
        x += .17 * vel * np.sin(5.9 * ph + rng.uniform(0, TAU)) * env(len(t), .001, max(.012, tau * .08))
    n = int(.04 * SR)
    box = np.sin(TAU * 190 * t[:n] + rng.uniform(0, TAU)) * env(n, .001, .012)               # the box under the thumb
    nail = bandnoise(rng, n, 1200, 4200) * env(n, .0004, .0018)
    x[:n] += .22 * vel * box + .09 * vel * nail / (np.abs(nail).max() + 1e-9)
    return endfade(x * vel, min(.05, dur / 4))


def celeste(f, dur=.7, vel=.7, tau=None, seed=0, detune=.0008):
    """A soft celesta-like tone: a felt hammer, two voices a hair apart, three quiet harmonics that die early. Kept
    short and dark so it reads as a music-box sparkle on top of a mallet note, never as a bell."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    tau = tau or float(np.clip(.26 * (1047 / f) ** .3, .1, .4))
    x = np.zeros_like(t)
    for dt in (-detune, detune):
        ph = TAU * f * (1 + dt) * t + rng.uniform(0, TAU)
        x += np.sin(ph) * env(len(t), .005, tau)
        x += .22 * np.sin(2 * ph) * env(len(t), .004, tau * .45)
        x += .08 * np.sin(3 * ph) * env(len(t), .003, tau * .22)
    return endfade(_lp(x * .5 * vel, 7000), min(.05, dur / 4))


def logdrum(f=110, dur=.4, vel=.9, tau=.11, seed=0, drop=.35):
    """A felt beater on a hollow log: a low note that falls a little as it sounds, a second mode at ~2.4x, a soft knock."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    fi = f * (1 + drop * np.exp(-t / .018))
    ph = TAU * np.cumsum(fi) / SR
    x = np.sin(ph) * env(len(t), .003, tau) + .22 * np.sin(2.4 * ph + 1) * env(len(t), .002, tau * .3)
    n = int(.03 * SR)
    k = _lp(rng.standard_normal(n), 1500) * env(n, .0008, .005)
    x[:n] += .2 * k / (np.abs(k).max() + 1e-9)
    return endfade(x * vel, min(.04, dur / 4))


def pad(freqs, dur, att=.2, rel=.4, cutoff=1500, seed=0, detune=.003):
    """A warm glow under a chord: detuned sines with a little triangle, low-passed, a slow swell (a pump organ far off)."""
    rng = np.random.default_rng(seed)
    t = _t(dur)
    x = np.zeros_like(t)
    for f in freqs:
        for dt in (-detune, 0, detune):
            p = TAU * (f * (1 + dt) * t + rng.uniform(0, 1))
            x += np.sin(p) + .25 * np.sin(3 * p) / 3 + .12 * np.sin(2 * p)
    x = _lp(x / (3 * len(freqs)), cutoff)
    n = len(t); a, r = min(n // 2, int(att * SR)), min(n // 2, int(rel * SR))
    e = np.ones(n)
    e[:a] = .5 - .5 * np.cos(np.linspace(0, np.pi, a))
    e[-r:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, r))
    return x * e


VOICES = {'m': marimba, 'k': kalimba, 'c': celeste}


def put(dst, src, at, gain=1.0, pan=None):
    """Add src (mono or stereo) into dst at `at` seconds; a mono src into a stereo dst is panned (-1 .. 1)."""
    i = int(round(at * SR))
    if i < 0:
        src, i = src[-i:], 0
    m = min(len(src), len(dst) - i)
    if m <= 0:
        return dst
    s = src[:m] * gain
    if dst.ndim == 2 and s.ndim == 1:
        a = ((0.0 if pan is None else pan) + 1) * np.pi / 4
        dst[i:i + m, 0] += s * np.cos(a) * 1.4142
        dst[i:i + m, 1] += s * np.sin(a) * 1.4142
    else:
        dst[i:i + m] += s
    return dst


def stereo(dur):
    return np.zeros((int(dur * SR), 2))


def phrase(seq, dur=None, seed=0, human=.004, spread=.0):
    """Notes played by hand: seq = [(voice 'm'|'k'|'c', note name or Hz, at s, vel, {kwargs})]. Each note lands a few ms
    early or late (human), a touch louder or softer, and (spread) a little to one side. Returns stereo."""
    rng = np.random.default_rng(seed)
    end = max(at + kw.get('dur', .8) for _, _, at, _, *rest in seq for kw in [rest[0] if rest else {}])
    out = stereo((dur or end) + .02)
    for j, (v, n, at, vel, *rest) in enumerate(seq):
        kw = dict(rest[0]) if rest else {}
        f = hz(n) if isinstance(n, str) else float(n)
        kw.setdefault('dur', .8)
        y = VOICES[v](f, vel=vel * rng.uniform(.9, 1.0), seed=seed * 131 + j, **kw)
        put(out, y, max(0, at + (rng.uniform(-human, human) if j else 0)), 1.0, rng.uniform(-spread, spread) if spread else 0.0)
    return out


def roll(voice, note, dur, rate=11.0, vel=.6, swell=None, seed=0, tau=.22):
    """A two-mallet tremolo roll on one bar: strokes `rate` a second, a little uneven, shaped by swell(u) (u = 0..1)."""
    rng = np.random.default_rng(seed)
    out = np.zeros(int((dur + .5) * SR))
    n = int(dur * rate)
    for j in range(n):
        at = j / rate + rng.uniform(-.006, .006)
        u = j / max(1, n - 1)
        g = (swell(u) if swell else 1.0) * rng.uniform(.8, 1.0)
        y = VOICES[voice](hz(note) if isinstance(note, str) else note, dur=.5, vel=vel * g, tau=tau, seed=seed * 17 + j, hard=.35) \
            if voice == 'm' else VOICES[voice](hz(note) if isinstance(note, str) else note, dur=.5, vel=vel * g, tau=tau, seed=seed * 17 + j)
        put(out, y, max(0, at))
    return out


def room(x, wet_db=-17.0, t60=.28, seed=7, pre=.006, lp=4500, hp=250):
    """A small wooden room: the dry sound plus a short, dark, decorrelated tail (filtered noise decaying 60 dB in
    t60), so the synthesised voices and the recorded foley sit in one space. Stereo in, stereo out, t60 longer."""
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    rng = np.random.default_rng(seed)
    n = int(t60 * 1.15 * SR)
    t = np.arange(n) / SR
    out = np.zeros((len(x) + n + int(pre * SR), 2))
    out[:len(x)] += x
    sos = signal.butter(2, [hp, lp], 'bandpass', fs=SR, output='sos')
    for c in range(2):
        ir = signal.sosfilt(sos, rng.standard_normal(n)) * 10 ** (-3 * t / t60)
        ir[:int(.002 * SR)] *= np.linspace(0, 1, int(.002 * SR))
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-12
        w = signal.fftconvolve(x[:, c], ir)[:len(x) + n - 1]
        i = int(pre * SR)
        out[i:i + len(w), c] += w * 10 ** (wet_db / 20)
    return out
