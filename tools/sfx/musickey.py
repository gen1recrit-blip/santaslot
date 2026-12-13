"""The key of the music loop (front/assets/xmas/amb_base.ogg): a chromagram of the whole loop (and of its bass),
its tuning against A440, and the best-matching keys (Krumhansl-Kessler profiles). The pitched parts of every sound
effect are written in this key (cabin.KEY).
  python musickey.py [file]"""
import os, sys
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A, codec as D

NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def chroma(m, sr, lo, hi, nfft=16384):
    f, t, Z = signal.stft(m, sr, nperseg=nfft, noverlap=nfft * 3 // 4, window='hann')
    P = np.abs(Z) ** 2
    band = (f >= lo) & (f <= hi)
    f, P = f[band], P[band]
    # spectral peaks only (a note, not the noise between notes)
    pk = (P > np.roll(P, 1, 0)) & (P > np.roll(P, -1, 0)) & (P > 8 * np.median(P, 0, keepdims=True))
    midi = 69 + 12 * np.log2(f / 440)
    dev = midi - np.round(midi)
    w = (P * pk).sum(1)
    # tuning: energy-weighted circular mean of the deviation from equal temperament
    tune = np.angle((w * np.exp(2j * np.pi * dev)).sum()) / (2 * np.pi)
    pc = np.round(midi - tune).astype(int) % 12
    c_t = np.zeros((12, P.shape[1]))
    for k in range(12):
        c_t[k] = (P * pk)[pc == k].sum(0)
    c_t = np.sqrt(c_t)                       # compress: a loud note does not own the profile
    return c_t.sum(1) / c_t.sum(), tune, c_t


def keys(c):
    out = []
    for k in range(12):
        out.append((np.corrcoef(c, np.roll(MAJ, k))[0, 1], NAMES[k] + ' major'))
        out.append((np.corrcoef(c, np.roll(MIN, k))[0, 1], NAMES[k] + ' minor'))
    return sorted(out, reverse=True)


def main():
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(A.ROOT, 'front', 'assets', 'xmas', 'amb_base.ogg')
    x = D.decode(p)
    m = x.mean(1)
    print(f'{os.path.basename(p)}: {len(m) / A.SR:.2f} s, {A.lufs(x):.1f} LUFS')
    for name, lo, hi in (('all 65-2000 Hz', 65, 2000), ('bass 40-260 Hz', 40, 260), ('mid 260-2000 Hz', 260, 2000)):
        c, tune, c_t = chroma(m, A.SR, lo, hi)
        print(f'\n{name}: tuning {tune * 100:+.0f} cents')
        print('  ' + '  '.join(f'{NAMES[k]}:{c[k] * 100:4.1f}' for k in range(12)))
        print('  ' + ', '.join(f'{n} {r:.2f}' for r, n in keys(c)[:5]))
    # by quarter of the loop (the four passes)
    c, tune, c_t = chroma(m, A.SR, 65, 2000)
    q = c_t.shape[1] // 4
    for i in range(4):
        cc = c_t[:, i * q:(i + 1) * q].sum(1); cc /= cc.sum()
        print(f'pass {i + 1}: ' + ', '.join(f'{n} {r:.2f}' for r, n in keys(cc)[:3]))


if __name__ == '__main__':
    main()
