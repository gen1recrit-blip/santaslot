"""The write-up of the remade set: X:/docs/sfx_redo.md - for every cue when it plays, what it was, what it is now, its
files, and its length and loudness before and after.

  python sfx_list.py

Reads art/sfx_manifest.json (deliver.py), art/sfx_raw/assets_before.json (measure_assets.py, the old files),
art/sfx_raw/verify.json and distinct.json (the checks), the generation log for the cost, and cues.py."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import cues
import tables as T

MAN = T.MAN
BEFORE = T.BEFORE
VER, DIST = T.VER, T.DIST
OUT = os.path.join(A.ROOT, 'docs', 'sfx_redo.md')

GROUPS = [
    ('The board', ['land', 'pop', 'reelThud', 'line', 'giftpop', 'jinglepop', 'chill', 'frostland', 'icecrack', 'fsland', 'fsbell', 'fsfanfare', 'fsjingle', 'heartbeat']),
    ('The symbols', ['sym_H2', 'sym_H3', 'sym_H4', 'sym_H6', 'sym_H7', 'sym_L6', 'sym_L7', 'sym_L8', 'sym_L9', 'sym_L10']),
    ('The spin and the HUD', ['spin', 'skip', 'uiClick', 'uiHover', 'sliderTick', 'bet', 'toggle', 'menuOpen', 'menuClose', 'swishIn', 'swishOut', 'autoStart', 'autoStop']),
    ('The win presentation', ['winText', 'countTick', 'countEnd', 'multSlam', 'countWhoosh', 'floatAway', 'bust', 'alertA', 'alertB', 'mediumWin', 'trophy', 'coinsRain', 'count']),
    ('The features (new in v18 unless said)', ['touch', 'wildLand', 'wildWin', 'lightUp_1', 'lightUp_2', 'lightUp_3', 'lightUp_4', 'lightsOut', 'hohoho', 'merry']),
    ('The loops', ['reels', 'moneyTick', 'coins']),
]


def cost():
    """(calls that returned audio, their real cost in dollars, calls not yet priced, calls that failed and cost nothing)."""
    p = os.path.join(A.RAW, 'log.jsonl')
    if not os.path.exists(p):
        return 0, 0.0, 0, 0
    n, tot, miss, failed = 0, 0.0, 0, 0
    for line in open(p, encoding='utf-8'):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not r.get('id'):
            failed += 1
            continue
        n += 1
        if r.get('cost') is None:
            miss += 1
        else:
            tot += float(r['cost'])
    return n, tot, miss, failed


def rng(v, fmt='{:.2f}'):
    lo, hi = fmt.format(min(v)), fmt.format(max(v))
    return lo if lo == hi else f'{lo} to {hi}'


def main():
    R = {r['key']: r for r in T.rows()}
    L = []
    w = L.append
    n_files = sum(len(c['files']) for c in MAN.values())
    w('# Mr. & Mrs. Claus: every sound effect remade (2026-12-12)')
    w('')
    w(f'{len(MAN)} cues, {n_files} sounds, each delivered as an Opus `.ogg` and the file the page names (`.wav` or `.mp3`), under `X:/front/assets` and `X:/front/assets/xmas`. '
      '16-bit 48 kHz WAV masters: `X:/art/sfx_masters`. The tables for wiring it in: `X:/tools/sfx/TABLES.md`. How it was made and how to remake it: `X:/tools/sfx/README.md`.')
    w('')
    w('**Nobody has listened to any of this.** Every sound was generated, cut, mixed and checked by program: the checks below measure length, loudness, peaks, silence, loop seams, '
      'how speech-like a sound is and how different the takes of a cue are. None of them can say whether a sound is pleasant or right for its moment. It needs ears before it ships.')
    w('')
    w('## What changed')
    w('')
    w('- Before: thin synthesised bells, jingles and thumps, most cues one take, two of them a voice.')
    w('- Now: recorded-sounding foley from the sound generator (a snowed-in wooden bar: wood, snow, paper, cloth, cork, mugs, ice, the fire) for every hit, tick and whoosh, '
      'and warm mallet notes (marimba, kalimba, a wooden tongue drum, a soft celesta-like top) for everything pitched: each note a generated recording of a single note, tuned by measurement, with a quiet synthesised voice under it holding the pitch.')
    w('- No bells, no jingles or sleigh bells, no voices. Everything pitched is in C major pentatonic (C D E G A), the key measured on the music loop.')
    w('- More takes so nothing repeats: land 8, pop 5, column thud 5, line 5, giftpop 4, jinglepop 4, winText 3, spin 3, chill 3, bust 3, button click 4, bet 4, count tick 4, every symbol 2.')
    w('- New for v18: `wildLand` (3), `wildWin` (2), `lightUp_1..4`, `lightsOut` (2), `touch` (2).')
    w('- Not remade: `toss`, `together` (retired); `giftdrop`, `giftland`, `spawn` (dead code paths: see TABLES.md). `hohoho` and `merry` are dead too but were remade without a voice so no voice file stays behind.')
    w('')
    for title, keys in GROUPS:
        w(f'## {title}')
        w('')
        w('| cue | when it plays | before | now | files | length before -> now (s) | LUFS before -> now | level before -> now |')
        w('|---|---|---|---|---|---|---|---|')
        for k in keys:
            c = MAN.get(k)
            if not c:
                continue
            r = R[k]
            old = [BEFORE[o] for o in c['old'] if o in BEFORE]
            files = (f"`{c['stem']}`" if c['single'] or c['loop'] else f"`{c['stem']}_<1..{c['takes']}>`" if c['takes'] > 1 else f"`{c['stem']}_1`") + f" .ogg + .{c['fallback']}"
            lb = rng([o['seconds'] for o in old]) if old else '-'
            ub = rng([o['lufs'] for o in old], '{:.1f}') if old else '-'
            ln = rng([f['seconds'] for f in c['files']])
            un = rng([f['lufs'] for f in c['files']], '{:.1f}')
            before = cues.BEFORE.get(k, 'did not exist')
            takes_b = f" ({len(old)} take{'s' if len(old) != 1 else ''})" if old and 'take' not in before else ''
            w(f"| `{k}`" + (' + `bell`' if k == 'fsbell' else '') + f" | {cues.WHEN.get(k, '')} | {before}{takes_b} | {c['purpose'].replace('NEW. ', '')} ({c['takes']} take{'s' if c['takes'] != 1 else ''}) | {files} | {lb} -> {ln} | {ub} -> {un} | "
              f"{'-' if not old else T.was_lv(r)} -> {r['level']:.2f} |")
        w('')
    w('Level: the cue\'s level in the page (0-1). Where the new files are quieter than the old (a short recorded hit cannot be pressed to the loudness of a synthesised tone under the same -6 dBFS ceiling without being crushed) the level goes up by the same amount, so the cue plays as loud as it did.')
    w('')
    w('## What was checked')
    w('')
    if VER:
        v = list(VER.values())
        one = [x for x in v if not x['loop']]
        w(f"- Decoding: all {len(v)} sounds decode in both formats ({len(v) * 2} files) with ffmpeg. Opus and WAV copies are the master's length to the sample; an MP3 is within 60 ms.")
        w(f"- Peaks: masters {max(x['peak_db'] for x in v):.2f} dBFS at most; Opus copies {max(x['peak_db_ogg'] for x in v):.2f}; fallbacks {max(x['peak_db_fb'] for x in v):.2f}. Nothing clips.")
        w(f"- Loudness of each copy against its master: Opus within {max(abs(x['lufs_ogg'] - x['lufs']) for x in v):.2f} dB, fallback within {max(abs(x['lufs_fb'] - x['lufs']) for x in v):.2f} dB.")
        w(f"- Silence: {sum(1 for x in one if x.get('ends_zero'))} of {len(one)} one-shot masters start and end on exact digital zero.")
        w(f"- Speech: the highest speech score of any delivered sound is {max(x['speech'] for x in v):.3f}, of any generated take used {max(x['source_speech'] for x in v):.3f} (a take is rejected over 0.08; real speech scores about 0.18-0.20).")
        w('- Loop seams (step: the jump across the join over the 99.9th percentile jump inside the loop; click: >5 kHz energy at the join against the loudest 3 ms elsewhere; level: the 30 ms either side against the largest such change inside):')
        w('')
        w('| loop | frames at 48 kHz | master | .wav | Opus |')
        w('|---|---|---|---|---|')
        for x in v:
            if x['loop']:
                f = lambda s: f"step {s['step_ratio']}, click {s['click_db']} dB, level {s['level_ratio']}"
                w(f"| `{x['key']}` | {x['frames']} | {f(x['seam_master'])} | {f(x['seam_fb'])} | {f(x['seam_ogg'])} |")
        w('')
    if DIST:
        alike = [(k, p) for k, d in DIST.items() for p in d['pairs'] if p['alike']]
        w(f"- Takes: {sum(len(d['pairs']) for d in DIST.values())} pairs of takes compared in {len(DIST)} cues (`distinct.py`). A pair is \"near alike\" if its waveforms cross-correlate over 0.7 or its band spectrograms differ by no more than the same take played 6% faster. Near-alike pairs: {len(alike)}"
          + (': ' + ', '.join(f"`{k}` {p['a']}-{p['b']} (xcorr {p['xcorr']}, {p['specdist']} dB)" for k, p in alike) if alike else '') + '.')
        w('')
        w('| cue | takes | least different pair (dB) | same take 6% faster (dB) | highest cross-correlation |')
        w('|---|---|---|---|---|')
        for k, d in DIST.items():
            w(f"| `{k}` | {d['takes']} | {d['min_specdist']:.2f} | {d['pitch_only_ref']:.2f} | {d['max_xcorr']:.2f} |")
        w('')
    n, tot, miss, failed = cost()
    w(f"- Cost: {n} calls to the sound generator returned audio, ${tot:.4f} in all" + (f" ({miss} calls not yet priced)" if miss else '')
      + (f"; {failed} more call{'s' if failed != 1 else ''} failed and cost nothing (the provider refused the result)" if failed else '') + '. Budget: $6.')
    w('')
    open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print(OUT)


if __name__ == '__main__':
    main()
