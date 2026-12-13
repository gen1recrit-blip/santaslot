"""Encode the built files into front/assets in the two formats the page's loader fetches (index.html sfxFetch): an
Opus-in-Ogg copy `<stem>.ogg` (48 kHz, 96 kb/s stereo), which every browser that plays Opus takes, and the file the
page's table names, which a browser without Opus gets (and any browser if the Opus copy fails to load or decode):

  .mp3  (MPEG-1 Layer III, 48 kHz, 128 kb/s, with LAME's gapless header) for the one-shots the page names as .mp3
        today, and for every new or grown set;
  .wav  (16-bit PCM, the master itself) for the stems the page names as .wav today - so an entry left untouched still
        plays the new sound - and for the three loops, which must not carry an MP3's padding.

  python deliver.py [--fallback mp3] [cue ...]       --fallback mp3: an .mp3 for every one-shot (loops stay .wav)

The 16-bit WAV masters are kept in art/sfx_masters/<stem>.wav. Nothing in front/assets is ever deleted: a file of the
same name is overwritten (the stems the page already loads are reused on purpose), and the old files this set no
longer needs are only listed (art/sfx_manifest.json "unused_now", tables.py prints them).
If a codec's overshoot pushes a decoded peak over -6.0 dBFS the copy is re-encoded only as much quieter as it takes."""
import os, sys, json, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import codec as D

BUILD = os.path.join(A.RAW, 'build')
ASSETS = os.path.join(A.ROOT, 'front', 'assets')
MAN = os.path.join(A.ROOT, 'art', 'sfx_manifest.json')
MASTERS = os.path.join(A.ROOT, 'art', 'sfx_masters')
BEFORE = json.load(open(os.path.join(A.RAW, 'assets_before.json')))
OPUS = ['-c:a', 'libopus', '-b:a', '96k', '-ar', '48000', '-vbr', 'on', '-application', 'audio']
MP3 = ['-c:a', 'libmp3lame', '-b:a', '128k', '-ar', '48000', '-write_xing', '1', '-id3v2_version', '0']
CEIL = -6.0


def encode(src, dst, codec_args, ceil=CEIL):
    """Encode; if the decoded peak is over `ceil` dBFS, re-encode quieter - bisected to within .25 dB of the loudest
    that stays under it. Returns (decoded peak dBFS, gain applied dB)."""
    def at(vol):
        D.ff('-i', src, *(['-af', f'volume={vol:.2f}dB'] if vol else []), *codec_args, dst)
        return A.peak_db(D.decode(dst))
    pk = at(0.0)
    if pk <= ceil:
        return pk, 0.0
    lo = ceil - pk - .15
    plo = at(lo)
    for _ in range(3):
        if plo <= ceil:
            break
        lo += ceil - plo - .15
        plo = at(lo)
    hi, last = 0.0, lo
    while hi - lo > .25:
        mid = (lo + hi) / 2
        p = at(mid)
        last = mid
        if p <= ceil:
            lo, plo = mid, p
        else:
            hi = mid
    if last != lo:
        plo = at(lo)
    return plo, lo


def fallback_ext(r, force_mp3=False):
    """The extension the page's table names for this cue's files (see the module note)."""
    if r.get('loop'):
        return 'wav'
    if force_mp3:
        return 'mp3'
    old = {os.path.splitext(BEFORE[k]['file'])[0]: os.path.splitext(BEFORE[k]['file'])[1][1:] for k in r.get('old', []) if k in BEFORE}
    for f in r['files']:
        if f['file'] in old:
            return old[f['file']]
    return 'mp3'


def main():
    args = sys.argv[1:]
    force = False
    if args[:2] == ['--fallback', 'mp3']:
        force, args = True, args[2:]
    rep = json.load(open(os.path.join(BUILD, 'report.json')))
    man = json.load(open(MAN)) if os.path.exists(MAN) else {}
    for key, r in rep.items():
        if args and key not in args:
            continue
        ext = fallback_ext(r, force)
        out = []
        for f in r['files']:
            stem = f['file']
            src = os.path.join(BUILD, stem + '.wav')
            for d in (MASTERS, ASSETS):
                os.makedirs(os.path.dirname(os.path.join(d, stem)), exist_ok=True)
            shutil.copyfile(src, os.path.join(MASTERS, stem + '.wav'))
            po, go = encode(src, os.path.join(ASSETS, stem + '.ogg'), OPUS)
            if ext == 'wav':
                shutil.copyfile(src, os.path.join(ASSETS, stem + '.wav'))
                pf, gf = A.peak_db(D.decode(os.path.join(ASSETS, stem + '.wav'))), 0.0
            else:
                pf, gf = encode(src, os.path.join(ASSETS, stem + '.mp3'), MP3)
            out.append(dict(stem=stem, fallback=ext, seconds=f['seconds'], frames=f['frames'], lufs=f['lufs'], peak_db=f['peak_db'],
                            peak_db_ogg=round(po, 2), peak_db_fallback=round(pf, 2), gain_ogg=round(go, 2), gain_fallback=round(gf, 2),
                            bytes_ogg=os.path.getsize(os.path.join(ASSETS, stem + '.ogg')),
                            bytes_fallback=os.path.getsize(os.path.join(ASSETS, stem + '.' + ext)),
                            tail_floor_db=f['tail_floor_db'], centroid_hz=f['centroid_hz'], source_speech=f['source_speech'],
                            speech=f['speech'], sources=f['info'].get('src')))
        man[key] = dict(keys=r.get('keys', [key]), stem=r['stem'], takes=r['n'], single=r['single'], loop=r['loop'], fallback=ext,
                        target_lufs=r['target'], level0=r['level0'], jitter=r['jitter'], purpose=r['purpose'], old=r['old'], files=out)
        print(f"{key:12s} {len(out)} file(s)  .ogg + .{ext}   ogg pk {max(o['peak_db_ogg'] for o in out):6.2f}  .{ext} pk {max(o['peak_db_fallback'] for o in out):6.2f}", flush=True)
    json.dump(man, open(MAN, 'w'), indent=1, default=float)
    print(MAN)


if __name__ == '__main__':
    main()
