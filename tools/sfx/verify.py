"""Proof that what was delivered is what was built (art/sfx_manifest.json against front/assets):

  every file decodes, in both formats (the Opus copy and the named fallback), with ffmpeg;
  its length matches its master (the Opus and WAV copies to the sample, an MP3 within 60 ms);
  its loudness is within 1 dB of the master and its peak under -6.0 dBFS in both formats;
  a one-shot ends in silence (the master in exact digital zero);
  a loop has no seam: played round its end into its start, the sample step across the join, the click energy
    (above 5 kHz, 3 ms frames) at the join and the level either side of it are no different from anywhere else in
    the loop - for the master, the WAV the page loops, and the decoded Opus copy;
  no file is speech-like (audio.speech_score of the delivered sound and of the generated takes it was cut from).

  python verify.py [--table file.json]     -> art/sfx_raw/verify.json, a line per file, and FAIL lines if any
  --table: also check a dump of the page's own table ({"sfx": {key: [path, level]}} like tools/sfx_live_table.json):
           every path it names, and the .ogg beside it, must exist and be the same sound as each other."""
import os, sys, json, re
import numpy as np
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import codec as D

ASSETS = os.path.join(A.ROOT, 'front', 'assets')
MASTERS = os.path.join(A.ROOT, 'art', 'sfx_masters')
MAN = os.path.join(A.ROOT, 'art', 'sfx_manifest.json')


def seam(x):
    """How the join of a loop compares with the rest of it. Returns dict:
    step_ratio   |x[0] - x[-1]| over the 99.9th percentile of the sample steps inside the loop (<= 1: no jump)
    click_db     the 3 ms frame of >5 kHz energy that straddles the join, against the loudest such frame elsewhere
                 in the loop (dB; <= 0: no click)
    level_db     the level of the 30 ms after the join less the 30 ms before it, against the largest such change
                 between neighbouring 30 ms stretches inside the loop (ratio of dB; <= 1: no bump)"""
    m = x.mean(1)
    d = np.abs(np.diff(m))
    step = abs(m[0] - m[-1]) / (np.percentile(d, 99.9) + 1e-12)
    n = len(m)
    w = int(.003 * A.SR)
    y = np.concatenate([m, m, m])
    hf = signal.sosfiltfilt(signal.butter(4, 5000, 'highpass', fs=A.SR, output='sos'), y)
    e = np.convolve(hf ** 2, np.ones(w) / w, 'same')[n:2 * n]             # one period, with its join at index 0
    at = 10 * np.log10(e[0] + 1e-20)                                      # the frame centred on the join
    rest = 10 * np.log10(np.max(e[2 * w:n - 2 * w]) + 1e-20)
    L = int(.03 * A.SR)
    rms = lambda s: 10 * np.log10(np.mean(s ** 2) + 1e-20)
    join = abs(rms(m[:L]) - rms(m[-L:]))
    k = n // L
    lv = np.array([rms(m[i * L:(i + 1) * L]) for i in range(k)])
    inner = np.abs(np.diff(lv)).max() if k > 2 else 1e-9
    return dict(step_ratio=round(float(step), 3), click_db=round(float(at - rest), 2), level_ratio=round(float(join / (inner + 1e-9)), 3))


def same_sound(a, b):
    """Peak normalised cross-correlation of two decoded files (1 = the same clip)."""
    x, y = a.mean(1), b.mean(1)
    c = signal.fftconvolve(x, y[::-1])
    return float(np.abs(c).max() / (np.sqrt(np.sum(x ** 2) * np.sum(y ** 2)) + 1e-20))


def main():
    args = sys.argv[1:]
    man = json.load(open(MAN))
    rep, fails = {}, []

    def fail(what):
        fails.append(what); print('FAIL ' + what, flush=True)

    for key, c in man.items():
        for f in c['files']:
            stem, ext = f['stem'], f['fallback']
            mp = os.path.join(MASTERS, stem + '.wav')
            m = A.read_wav(mp)[0]
            r = dict(key=key, frames=len(m), seconds=round(len(m) / A.SR, 3), lufs=round(A.lufs(m), 2), peak_db=round(A.peak_db(m), 2),
                     speech=round(A.speech_score(m, A.SR)[0], 3), source_speech=f['source_speech'], loop=c['loop'])
            if not c['loop']:
                r['ends_zero'] = bool(np.all(m[0] == 0) and np.all(m[-1] == 0))
                if not r['ends_zero']:
                    fail(f'{stem}: master does not start and end on digital zero')
            else:
                r['seam_master'] = seam(m)
            for tag, e in (('ogg', 'ogg'), ('fb', ext)):
                p = os.path.join(ASSETS, stem + '.' + e)
                try:
                    x = D.decode(p)
                except Exception as ex:
                    fail(f'{stem}.{e}: does not decode ({ex})'); continue
                r[f'frames_{tag}'] = len(x)
                r[f'lufs_{tag}'] = round(A.lufs(x), 2)
                r[f'peak_db_{tag}'] = round(A.peak_db(x), 2)
                r[f'match_{tag}'] = round(same_sound(m, x), 4)
                tol = int(.06 * A.SR) if e == 'mp3' else 0
                if abs(len(x) - len(m)) > tol:
                    fail(f'{stem}.{e}: {len(x)} frames, master {len(m)}')
                if abs(r[f'lufs_{tag}'] - r['lufs']) > 1.0:
                    fail(f"{stem}.{e}: {r[f'lufs_{tag}']} LUFS, master {r['lufs']}")
                if r[f'peak_db_{tag}'] > -6.0 + .05:
                    fail(f"{stem}.{e}: peak {r[f'peak_db_{tag}']} dBFS")
                if r[f'match_{tag}'] < .97:
                    fail(f"{stem}.{e}: is not its master (correlation {r[f'match_{tag}']})")
                if c['loop']:
                    r[f'seam_{tag}'] = seam(x)
            if c['loop']:
                for tag in ('master', 'ogg', 'fb'):
                    s = r.get('seam_' + tag)
                    if s and (s['step_ratio'] > 1.0 or s['click_db'] > 0 or s['level_ratio'] > 1.0):
                        fail(f'{stem} ({tag}): seam {s}')
            if max(r['speech'], r['source_speech']) > .08:
                fail(f"{stem}: speech-like ({r['speech']} built, {r['source_speech']} source)")
            rep[stem] = r
            print(f"{stem:30s} {r['seconds']:5.2f}s {r['lufs']:6.1f} LUFS pk {r['peak_db']:6.1f} | ogg {r.get('frames_ogg', 0) - r['frames']:+5d} fr {r.get('lufs_ogg', 0):6.1f} pk {r.get('peak_db_ogg', 0):6.1f} "
                  f"| .{ext} {r.get('frames_fb', 0) - r['frames']:+5d} fr {r.get('lufs_fb', 0):6.1f} pk {r.get('peak_db_fb', 0):6.1f} | speech {r['speech']:.3f}/{r['source_speech']:.3f}"
                  + (f" | seam m{r['seam_master']} o{r.get('seam_ogg')}" if c['loop'] else ''), flush=True)
    if args[:1] == ['--table']:
        tab = json.load(open(args[1]))['sfx']
        for k, (path, level) in sorted(tab.items()):
            fb = os.path.join(ASSETS, path)
            og = re.sub(r'\.(wav|mp3)$', '.ogg', fb)
            if not os.path.exists(fb) or not os.path.exists(og):
                fail(f'table {k}: {path} or its .ogg is missing'); continue
            a, b = D.decode(og), D.decode(fb)
            c = same_sound(a, b)
            if c < .9:
                fail(f'table {k}: {path} and its .ogg are different sounds (correlation {c:.2f}) - a stale fallback?')
    json.dump(rep, open(os.path.join(A.RAW, 'verify.json'), 'w'), indent=1)
    print(f'{len(rep)} files checked, {len(fails)} failure(s)')


if __name__ == '__main__':
    main()
