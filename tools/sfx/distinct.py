"""Are the takes of each cue really different sounds, or one sound at different pitches?

For every cue with more than one take (art/sfx_raw/build + report.json) each pair of takes is compared three ways:
  xcorr    the peak of the normalised cross-correlation of the two waveforms over every lag (1 = the same clip)
  specdist the mean difference, in dB, between their band spectrograms (24 log bands 80 Hz - 11 kHz, 10 ms frames,
           each normalised to its own peak, aligned at the best lag within +-60 ms)
  ltas     the mean difference, in dB, between their long-term average band spectra
and against a reference: the same specdist between a take and itself played 6% faster (what "the same sound at
another pitch" measures - the page's own pitch jitter is +-2.5 to 3%). A pair is NEAR ALIKE if its waveforms
correlate over 0.7, or its specdist is no more than that pitch-only reference.

  python distinct.py [cue ...]      -> art/sfx_raw/distinct.json, and a line per pair"""
import os, sys, json, itertools
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A

BUILD = os.path.join(A.RAW, 'build')
EDGES = np.geomspace(80, 11000, 25)


def bands(x):
    m = x.mean(1) if x.ndim == 2 else x
    if len(m) < 1024:
        m = np.pad(m, (0, 1024 - len(m)))
    f, t, Z = signal.stft(m, A.SR, nperseg=1024, noverlap=1024 - 480, boundary=None, padded=True)
    P = np.abs(Z) ** 2
    B = np.stack([P[(f >= lo) & (f < hi)].sum(0) for lo, hi in zip(EDGES[:-1], EDGES[1:])])
    d = 10 * np.log10(B + 1e-20)
    return np.maximum(d - d.max(), -50.0)


def specdist(a, b, maxlag=6):
    A_, B_ = bands(a), bands(b)
    n = max(A_.shape[1], B_.shape[1]) + 2 * maxlag
    best = 1e9
    for lag in range(-maxlag, maxlag + 1):
        X = np.full((24, n), -50.0); Y = np.full((24, n), -50.0)
        X[:, maxlag:maxlag + A_.shape[1]] = A_
        Y[:, maxlag + lag:maxlag + lag + B_.shape[1]] = B_
        on = np.maximum(X, Y) > -45
        if on.any():
            best = min(best, float(np.abs(X - Y)[on].mean()))
    return best


def ltas(a, b):
    def L(x):
        m = x.mean(1) if x.ndim == 2 else x
        f, P = signal.welch(m, A.SR, nperseg=min(2048, len(m)))
        B = np.array([P[(f >= lo) & (f < hi)].sum() for lo, hi in zip(EDGES[:-1], EDGES[1:])])
        d = 10 * np.log10(B + 1e-20)
        return np.maximum(d - d.max(), -50.0)
    return float(np.abs(L(a) - L(b)).mean())


def xcorr(a, b):
    x = a.mean(1) if a.ndim == 2 else a
    y = b.mean(1) if b.ndim == 2 else b
    c = signal.fftconvolve(x, y[::-1])
    return float(np.abs(c).max() / (np.sqrt(np.sum(x ** 2) * np.sum(y ** 2)) + 1e-20))


def pitch_ref(a, r=1.06):
    """specdist between a take and itself played r times faster."""
    b = signal.resample(a, int(round(len(a) / r)), axis=0)
    return specdist(a, b)


def main():
    rep = json.load(open(os.path.join(BUILD, 'report.json')))
    want = sys.argv[1:]
    out, bad = {}, []
    for key, r in rep.items():
        if (want and key not in want) or len(r['files']) < 2:
            continue
        xs = [A.read_wav(os.path.join(BUILD, f['file'] + '.wav'))[0] for f in r['files']]
        ref = float(np.mean([pitch_ref(x) for x in xs]))
        pairs = []
        for i, j in itertools.combinations(range(len(xs)), 2):
            p = dict(a=i + 1, b=j + 1, xcorr=round(xcorr(xs[i], xs[j]), 3), specdist=round(specdist(xs[i], xs[j]), 2), ltas=round(ltas(xs[i], xs[j]), 2))
            p['alike'] = bool(p['xcorr'] > .7 or p['specdist'] <= ref)
            pairs.append(p)
            if p['alike']:
                bad.append((key, i + 1, j + 1, p))
        out[key] = dict(takes=len(xs), pitch_only_ref=round(ref, 2), min_specdist=min(p['specdist'] for p in pairs),
                        max_xcorr=max(p['xcorr'] for p in pairs), pairs=pairs)
        print(f"{key:12s} {len(xs)} takes  pitch-only ref {ref:5.2f} dB | least different pair {out[key]['min_specdist']:5.2f} dB, "
              f"highest xcorr {out[key]['max_xcorr']:.2f}" + ('   NEAR ALIKE: ' + ', '.join(f"{p['a']}-{p['b']}" for p in pairs if p['alike']) if any(p['alike'] for p in pairs) else ''), flush=True)
    json.dump(out, open(os.path.join(A.RAW, 'distinct.json'), 'w'), indent=1)
    print(f'{len(bad)} near-alike pair(s)')


if __name__ == '__main__':
    main()
