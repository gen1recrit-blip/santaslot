"""The tables the page needs to be wired to the delivered set: X:/tools/sfx/TABLES.md (to read) and tables.json (the
same thing in the shape of tools/sfx_live_table.json, so `python verify.py --table tables.json` can check every path).

  python tables.py

Reads art/sfx_manifest.json (deliver.py), art/sfx_raw/assets_before.json (measure_assets.py), art/sfx_raw/verify.json
and distinct.json if they are there, cues.py (when each cue plays), and lists front/assets to say which old files the
set leaves unused. Writes nothing into front/.

The level of a cue: its level in the page today, times what its new files are quieter (or louder) than the files they
replace - level = level0 x 10^((old LUFS - new LUFS) / 20), never over 1. So a cue plays as loud as it did."""
import os, sys, json, re, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A
import cues

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(A.ROOT, 'front', 'assets')
MAN = json.load(open(os.path.join(A.ROOT, 'art', 'sfx_manifest.json')))
BEFORE = json.load(open(os.path.join(A.RAW, 'assets_before.json')))
LIVE = json.load(open(os.path.join(A.ROOT, 'tools', 'sfx_live_table.json')))


def opt(name):
    p = os.path.join(A.RAW, name)
    return json.load(open(p)) if os.path.exists(p) else {}


VER, DIST = opt('verify.json'), opt('distinct.json')

# what the page does with each cue's pitch (index.html as read on 2026-12-12) and what would keep it in key
PITCHED = ['line', 'jinglepop', 'fsbell', 'bell', 'fsfanfare', 'bet', 'toggle', 'menuOpen', 'menuClose', 'autoStart', 'autoStop', 'winText',
           'countEnd', 'floatAway', 'bust', 'alertA', 'alertB', 'mediumWin', 'trophy', 'coinsRain', 'touch', 'wildLand', 'wildWin',
           'lightUp_1', 'lightUp_2', 'lightUp_3', 'lightUp_4', 'lightsOut', 'hohoho', 'merry', 'spin', 'heartbeat']
RATES = [
    ('fsbell', '1 / 1.26 / 1.5 / 2 / 2.52', 'keep', 'the file is C4, so this is C E G C E'),
    ('bell (spins added)', '1.15', '1.122', 'a whole tone up (D); 1.15 is 42 cents sharp of it'),
    ('bet +', '1.22', '1.26', 'the file is C5: a third up (E)'),
    ('bet -', '.8', '.841', 'a third down (A)'),
    ('bet (panel choice, win screen closing)', '1.1', '1.122', 'a tone up (D)'),
    ('mediumWin marks', '1 / 1.22 / 1.5', '1 / 1.335 / 1.498', 'the phrase is in open fifths: C, then a fourth up (F), then a fifth up (G)'),
    ('fsfanfare bonus trigger', '1.06', '1', 'as written, on C'),
    ('fsfanfare Blizzard trigger', '.94', '.841', 'a third down: the same phrase on A (the minor side of the key) for the cold feature'),
    ('fsfanfare Middle Present / Miracle', '1.12', '1.122', 'a tone up (D A E)'),
    ('jinglepop in the Christmas bonus', '1.1', '1.122', 'a tone up; it is two kalimba notes now'),
    ('line', '1', '1, or a step up the scale per cluster of a tumble: 1 / 1.1225 / 1.2599 / 1.4983 / 1.6818 / 2', 'the file is always C4; these are C D E G A C'),
    ('heartbeat', '1 / 1.04', 'keep', 'a low drum; no pitch to clash'),
    ('every other cue', 'as today', 'keep', 'unpitched (land, pop, reelThud, giftpop, chill, frostland, icecrack, fsland, fsjingle, count, the ticks, the swishes and the loops take any rate)'),
]
DEAD = [
    ('giftdrop', 'xmas/sfx_s_drop', 'only call: `sfx("giftdrop", ...)` in sleighGift (index.html:9754 of the 2026-12-12 page), which only sleighDrop / sleighPreDrop call', 'not remade'),
    ('giftland', 'xmas/sfx_s_giftland', 'calls at 9762 (sleighGift), 9912 (snowballThrows), 10167 (santaThrow): every one inside a function being removed', 'not remade'),
    ('spawn', 'xmas/sfx_x_twinkle', 'only call at 9865, in snowballThrows', 'not remade'),
    ('toss', 'xmas/sfx_s_toss', "retired with Santa's Toss", 'not remade'),
    ('together', 'xmas/sfx_n_together', 'retired', 'not remade'),
    ('hohoho', 'xmas/sfx_w_hohoho', 'played only by santaWake("hohoho") (9139 freeSpinTrigger, 10017 sackCollect, 10152 santaThrow); dead once santaWake goes',
     'remade without a voice anyway (same stem), so no voice file is left if a call survives'),
    ('merry', 'xmas/sfx_w_merry', 'no call site at all in the page as read: santaWake("merry") is never called (the name appears at 8281, 8339, 10188, 10193 only)',
     'remade without a voice anyway (same stem)'),
]


def old_lufs(c):
    """The measured loudness of the files the cue replaces (None for a new cue)."""
    o = [BEFORE[k]['lufs'] for k in c['old'] if k in BEFORE]
    return sum(o) / len(o) if o else None


def level_for(c, cue, key):
    """(level for the page, level it starts from, the level before capping at 1). The starting level is the cue's
    (build.py: the page's level today, or the one set by hand for a new cue or a replaced voice); a second key on
    the same file (`bell` on fsbell's) starts from its own level in the page."""
    l0 = BEFORE[key]['level'] if key != cue and key in BEFORE else c['level0']
    new = sum(f['lufs'] for f in c['files']) / len(c['files'])
    lv = l0 * 10 ** ((c['target_lufs'] - new) / 20)
    return round(min(1.0, lv), 2), l0, round(lv, 2)


def rows():
    """One row per page key (a set is one row; fsbell's stem is also `bell`)."""
    out = []
    for key, c in MAN.items():
        keys = c['keys'] if c['keys'] != [key] else [key]
        for k in keys:
            lv, l0, raw = level_for(c, key, k)
            ol = old_lufs(c)
            paths = [f"{f['stem']}.{c['fallback']}" for f in c['files']]
            out.append(dict(key=k, cue=key, stem=c['stem'], takes=c['takes'], single=c['single'], loop=c['loop'], ext=c['fallback'], paths=paths,
                            level=lv, level0=l0, level_uncapped=raw, jitter=c['jitter'], new=not c['old'], purpose=c['purpose'],
                            lufs=round(sum(f['lufs'] for f in c['files']) / len(c['files']), 1), old_lufs=None if ol is None else round(ol, 1),
                            page_level=BEFORE[k]['level'] if k in BEFORE else (sum(BEFORE[o]['level'] for o in c['old'] if o in BEFORE) / max(1, sum(1 for o in c['old'] if o in BEFORE)) if c['old'] else None), by_hand=ol is None or abs(ol - c['target_lufs']) > .05,
                            seconds=[f['seconds'] for f in c['files']], frames=[f['frames'] for f in c['files']]))
    return out


def was_lv(r):
    return 'new' if r['page_level'] is None else f"{r['page_level']:.2f}"


def old_takes(c):
    return len(c['old'])


def unused(R):
    """Files under front/assets this set no longer needs."""
    mine = set()
    for c in MAN.values():
        for f in c['files']:
            mine.add(f"{f['stem']}.ogg"); mine.add(f"{f['stem']}.{c['fallback']}")
    stems = {os.path.splitext(m)[0] for m in mine}
    replaced, stale, dead, other = [], [], [], []
    dead_stems = {d[1] for d in DEAD if d[3] == 'not remade'}
    old_of = {}
    for k, o in BEFORE.items():
        old_of.setdefault(os.path.splitext(o['file'])[0], []).append(k)
    page = open(os.path.join(A.ROOT, 'front', 'index.html'), encoding='utf-8', errors='replace').read() if os.path.exists(os.path.join(A.ROOT, 'front', 'index.html')) else ''
    for p in sorted(glob.glob(os.path.join(ASSETS, 'sfx_*.*')) + glob.glob(os.path.join(ASSETS, 'xmas', 'sfx_*.*'))):
        rel = os.path.relpath(p, ASSETS).replace('\\', '/')
        if rel in mine or os.path.splitext(rel)[1] not in ('.ogg', '.wav', '.mp3', '.m4a'):
            continue
        stem = os.path.splitext(rel)[0]
        if stem in stems:
            stale.append(rel)
        elif stem in dead_stems:
            dead.append(rel)
        elif stem in old_of:
            replaced.append((rel, ', '.join(old_of[stem])))
        else:
            base = os.path.basename(stem)
            other.append((rel, base in page))
    return replaced, stale, dead, other


def main():
    R = rows()
    by = {r['key']: r for r in R}
    L = []
    w = L.append
    w('# Sound table for the remade set')
    w('')
    w('Written by `python tables.py` from what `deliver.py` put in `X:/front/assets` (manifest: `X:/art/sfx_manifest.json`). '
      'The same table as JSON, in the shape of `X:/tools/sfx_live_table.json`: `X:/tools/sfx/tables.json`. Nothing in `X:/front/index.html` or `rules.js` was edited.')
    w('')
    renamed = [r['key'] for r in R if not r['single'] and not r['loop'] and not r['new'] and old_takes(MAN[r['cue']]) != r['takes'] and not any(
        os.path.splitext(BEFORE[o]['file'])[0] == f"{r['stem']}_1" for o in MAN[r['cue']]['old'] if o in BEFORE)]
    w('## State of the page until it is rewired')
    w('')
    w('- Stems that were reused were overwritten in place, so the page as it stands already plays the new sound for those keys, at its old level (levels below differ where the new files are quieter).')
    w('- These keys have new file names and still play the OLD files until the table is changed: ' + ', '.join(f'`{k}`' for k in renamed) + '.')
    w('- The old files as they were before this change are also kept in `X:/art/sfx_raw/old_assets/` (and in git).')
    w('')
    w('## Formats (the loader contract, unchanged)')
    w('')
    w('- Every file has an Opus copy `<stem>.ogg` (48 kHz stereo, 96 kb/s) beside the file the table names. `sfxFetch` asks for the `.ogg` first when the browser plays Opus and falls back to the named file.')
    w('- The named file keeps the extension the page uses today wherever the stem is reused (so an untouched entry still plays the new sound): the HUD sets in `SFX_SETS` are `.wav`, the `XMAS_SETS` are `.mp3`.')
    w('- New stems and sets that grew from one take are `.mp3` (128 kb/s, 48 kHz, with the LAME gapless header). The three loops are `.wav` (an MP3 would pad the loop).')
    w('- Peaks: masters at -6.3 dBFS or under, every decoded copy under -6.0 dBFS. One-shots start and end on exact digital zero.')
    w('')
    w('## Sets (one of n takes per play)')
    w('')
    w('`sfx(name)` already never plays the same take twice running. Level = today\'s level x what the new files are quieter than the old (see the bottom of this file); "was" is the level in the page now.')
    w('')
    w('| key | files the page names | takes (was) | level (was) | random pitch | seconds | notes |')
    w('|---|---|---|---|---|---|---|')
    for r in R:
        if r['single'] or r['loop']:
            continue
        c = MAN[r['cue']]
        tmpl = f"`assets/{r['stem']}_<1..{r['takes']}>.{r['ext']}`" if r['takes'] > 1 else f"`assets/{r['stem']}_1.{r['ext']}`"
        was = old_takes(c)
        jit = 'yes, +-2.5% (unpitched)' if r['jitter'] else 'NO (pitched: keep it in key)'
        note = ('NEW cue. ' if r['new'] else '') + ('was one file: new names `_1..n`' if was == 1 and r['takes'] > 1 and not r['new'] else '')
        if r['key'] == 'land':
            note = 'replaces land_a..f: LAND_SFX becomes land_1..8 (or one set "land")'
        if r['key'].startswith('sym_'):
            note = 'was one file per symbol; now a set of 2'
        w(f"| `{r['key']}` | {tmpl} | {r['takes']} ({was if was else 'new'}) | **{r['level']:.2f}** ({was_lv(r)}) | {jit} | {min(r['seconds']):.2f}-{max(r['seconds']):.2f} | {note} |")
    w('')
    w('## Single files')
    w('')
    w('| key | file the page names | level (was) | random pitch | seconds | notes |')
    w('|---|---|---|---|---|---|')
    for r in R:
        if not r['single'] or r['loop']:
            continue
        jit = 'yes, +-3% (add to JITTER)' if r['jitter'] else 'NO (pitched)'
        note = 'NEW cue' if r['new'] else ''
        if r['key'] in ('hohoho', 'merry'):
            note = 'no voice any more; dead code path, see below'
        if r['key'] == 'bell':
            note = 'same file as fsbell'
        w(f"| `{r['key']}` | `assets/{r['paths'][0]}` | **{r['level']:.2f}** ({was_lv(r)}) | {jit} | {r['seconds'][0]:.2f} | {note} |")
    w('')
    w('## Loops (`loopSfx` / `loopHold`, `src.loop = true` over the whole buffer)')
    w('')
    w('| key | file the page names | length at 48 kHz | level (was) | seam |')
    w('|---|---|---|---|---|')
    for r in R:
        if not r['loop']:
            continue
        v = VER.get(r['stem'], {})
        sm = v.get('seam_master'); so = v.get('seam_ogg'); sf = v.get('seam_fb')
        seam = (f"master step {sm['step_ratio']}, click {sm['click_db']} dB; .wav step {sf['step_ratio']}, click {sf['click_db']} dB; Opus step {so['step_ratio']}, click {so['click_db']} dB"
                if sm and so and sf else 'run verify.py')
        w(f"| `{r['key']}` | `assets/{r['paths'][0]}` | **{r['frames'][0]} frames** ({r['seconds'][0]:.3f} s) | **{r['level']:.2f}** ({was_lv(r)}) | {seam} |")
    w('')
    w('Seam figures: "step" is the sample jump across the join over the 99.9th percentile of the jumps inside the loop (1 or under = no jump); "click" is the >5 kHz energy at the join against the loudest 3 ms anywhere else in the loop (0 dB or under = no click). The Opus copy decodes to the same number of frames as the WAV.')
    w('')
    w('## New cues: when to play them')
    w('')
    w('| key | when | what it is |')
    w('|---|---|---|')
    for r in R:
        if r['new']:
            w(f"| `{r['key']}` | {cues.WHEN.get(r['key'], cues.WHEN.get(r['cue'], ''))} | {r['purpose'].replace('NEW. ', '')} |")
    w('')
    w('`lightUp_1..4` are four single files that climb (E4 G4 A4, then C5 over a full C chord): play step n when the n-th light level comes on; `lightsOut` only if any were lit.')
    w('')
    w('## Pitch: the key, the rates, the jitter')
    w('')
    w('- Every pitched part is in **C major pentatonic (C D E G A)**, A = 440 Hz: the key measured on `assets/xmas/amb_base.ogg` (`python musickey.py`: best fit A minor .83 / C major .72, tuning within 1 cent).')
    w('- Random pitch: the loader detunes every set by +-2.5% (+-43 cents) and every key in `JITTER` by +-3%. That is right for the foley and wrong for the notes: the keys marked NO above should skip it (a `NO_JITTER` set checked where the rate is drawn). `tables.json` lists them under `no_jitter`.')
    w('- The bonus plays the music at rate 1.07 (+117 cents), which puts every pitched cue out of key with it. Either play the bonus music at 1.0595 (one true semitone) and multiply the rate of the keys in `tables.json` `pitched` by the same 1.0595 while the bonus runs, or leave the music at 1.')
    w('')
    w('| cue | rate today | rate that stays in key | why |')
    w('|---|---|---|---|')
    for cue, now, rec, why in RATES:
        w(f'| {cue} | {now} | {rec} | {why} |')
    w('')
    w('## Cues that are dead or retired')
    w('')
    w('| key | stem | evidence | what was done |')
    w('|---|---|---|---|')
    for k, stem, ev, done in DEAD:
        w(f'| `{k}` | `{stem}` | {ev} | {done} |')
    w('')
    w('Also silent today and not remade: `scatterLand`, `sleighLong` / `sleighShort`, `hoverLoop`, `sym_H1` (none is in the live table).')
    w('')
    replaced, stale, dead, other = unused(R)
    w('## Old files this set leaves unused (nothing was deleted)')
    w('')
    w('Replaced by a file with a new name:')
    w('')
    for rel, keys in replaced:
        w(f'- `assets/{rel}` (was {keys})')
    w('')
    w('Same stem as a delivered file but another extension: these still hold the OLD sound, so the table must not name them:')
    w('')
    for rel in stale:
        w(f'- `assets/{rel}`')
    if not stale:
        w('- none')
    w('')
    w('Dead or retired cues (not remade):')
    w('')
    for rel in dead:
        w(f'- `assets/{rel}`')
    w('')
    w('Other `sfx_*` files in `front/assets` that the live table never named (unused before this change too; "in page" = the file name still appears somewhere in `index.html`):')
    w('')
    for rel, inpage in other:
        w(f"- `assets/{rel}`" + (' (in page)' if inpage else ''))
    if not other:
        w('- none')
    w('')
    w('## Levels: old loudness, new loudness')
    w('')
    w('All takes of a cue are mastered to one loudness. Where a short, peaky recording cannot reach the old file\'s LUFS under the -6.3 dBFS ceiling without being crushed, it is left quieter and the level above makes up the difference.')
    w('')
    w('| key | old LUFS | new LUFS | level was | level now | note |')
    w('|---|---|---|---|---|---|')
    for r in R:
        note = ''
        if r['level_uncapped'] > 1.0:
            note = f"wants {r['level_uncapped']:.2f}: capped at 1, so {20 * __import__('math').log10(r['level_uncapped']):.1f} dB quieter than before"
        if r['new']:
            note = 'new cue: loudness and level chosen to sit with its neighbours'
        elif r['by_hand']:
            note = 'replaces a voice: loudness and level chosen by hand, not matched'
        w(f"| `{r['key']}` | {'-' if r['old_lufs'] is None else r['old_lufs']} | {r['lufs']} | {was_lv(r)} | {r['level']:.2f} | {note} |")
    w('')
    open(os.path.join(HERE, 'TABLES.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))

    # ---- the same as JSON
    sfx, sets, stems = {}, {}, {}
    for r in R:
        if r['single'] or r['loop']:
            sfx[r['key']] = [r['paths'][0], r['level']]
        else:
            sets[r['key']] = r['takes']
            stems[r['key']] = [r['stem'], r['takes'], r['level'], r['ext']]
            for i, p in enumerate(r['paths'], 1):
                sfx[f"{r['key']}_{i}"] = [p, r['level']]
    tj = dict(_note='The table for the remade set (tables.py). sfx: key -> [file under front/assets, level]. sets: takes per set. set_stems: key -> [stem, takes, level, ext]. '
                    'jitter: one-take keys to detune +-3%. no_jitter: keys (sets and singles) that must not be detuned. pitched: keys to rate with the music if it is transposed. '
                    'loops: frames at 48 kHz.',
              sfx=sfx, sets=sets, set_stems=stems, **{'with': LIVE.get('with', {})},
              jitter=sorted(r['key'] for r in R if r['jitter'] and r['single'] and not r['loop']),
              no_jitter=sorted(r['key'] for r in R if not r['jitter'] and not r['loop']),
              pitched=sorted(set(PITCHED) | {r['key'] for r in R if r['key'].startswith('sym_')}),
              loops={r['key']: r['frames'][0] for r in R if r['loop']})
    json.dump(tj, open(os.path.join(HERE, 'tables.json'), 'w'), indent=1)
    print(os.path.join(HERE, 'TABLES.md'))
    print(os.path.join(HERE, 'tables.json'))
    print(f"{len(R)} keys, {sum(len(r['paths']) for r in R if r['key'] != 'bell')} files; {len(replaced)} replaced, {len(stale)} stale, {len(dead)} dead, {len(other)} other old files")


if __name__ == '__main__':
    main()
