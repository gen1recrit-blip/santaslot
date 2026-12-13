# Mr. & Mrs. Claus: the sound-effect pipeline

Every sound effect of the game, made by program: recorded-sounding foley from a sound generator (a snowed-in wooden
bar: wood, snow, paper, cloth, cork, mugs, ice, the fire), cut and cleaned, layered with warm mallet notes, mastered
to the loudness of the file each replaces, and encoded in the two formats the page's loader fetches.

Ported from the Slay Ride pipeline (`tools/slayride/sfx`, left untouched) on 2026-12-12. The standing rule for this
game (2026-11-30): soft wood, snow, paper, cloth and warm marimba; **no bells, no jingles or sleigh bells, no voices,
nothing shrill**.

Nobody has listened to the result. The checks here measure; they do not hear.

## Running it

Use the `X:` drive (the repo is deep enough that long paths break scipy) and the venv's Python through its 8.3 short
path (the long path fails on `import scipy.linalg`):

    cd X:/tools/sfx
    PY="<the venv's python.exe, by its 8.3 short path>"

    "$PY" measure_assets.py     # the files the page loads today -> art/sfx_raw/assets_before.json (run BEFORE deliver.py)
    "$PY" musickey.py           # the key of assets/xmas/amb_base.ogg (C major pentatonic, A = 440)
    "$PY" gen.py                # generate the raw takes of spec.py that are missing -> art/sfx_raw/<set>_<n>.pcm
    "$PY" gen.py --cost         # fill in and sum the real cost of every logged call
    "$PY" analyze.py            # clean and score every take -> art/sfx_raw/clean/*.wav, analysis.json
    "$PY" review.py takes       # spectrogram sheets of the cleaned takes -> art/sfx_raw/review/takes_*.png
    "$PY" build.py [cue ...]    # the recipes -> art/sfx_raw/build/<stem>.wav + report.json
    "$PY" review.py build       # spectrogram sheets of the built cues -> art/sfx_raw/review/build_*.png
    "$PY" distinct.py           # are the takes of a cue different sounds? -> art/sfx_raw/distinct.json
    "$PY" deliver.py            # encode into front/assets (.ogg + .wav/.mp3), masters to art/sfx_masters
    "$PY" verify.py --table tables.json    # decode, length, loudness, peak, silence, seams, speech -> art/sfx_raw/verify.json
    "$PY" tables.py             # TABLES.md + tables.json (what the page should name, levels, jitter, rates)
    "$PY" sfx_list.py           # X:/docs/sfx_redo.md (before / now for every cue)

A full build takes about two minutes; the generation about twenty.

## The generator, the key, the budget

`orapi.py` calls OpenRouter (`bytedance-seed/seed-audio-1-0`; takes come back as 24 kHz stereo PCM, 2.5 to 11 s). It
reads the key itself from `%USERPROFILE%\.xmasslot\openrouter-key.txt`; nothing else here opens, prints or copies that
file, and the key is never in a command line or a log. The request carries a generic client name, not the project's.

`gen.py` refuses to start a run that could pass its budget (`BUDGET = 6.0` dollars in all): it sums the real cost of
every logged call (`art/sfx_raw/log.jsonl`), counts every call not yet priced and every take still to make at
`EST = $0.012`, and stops if that is over the budget. Takes already on disk are never generated again.

## Files

| file | what |
|---|---|
| `spec.py` | the prompts: 42 sets of foley and single notes, how many takes of each |
| `gen.py`, `orapi.py` | generation, the cost log, the budget guard |
| `audio.py` | reading and writing, cleaning a take (band limits, gating to exact zero), events, LUFS, the limiter, fades, the speech score, pitch measurement, the key (`PENTA`, `hz()`) |
| `analyze.py` | cleans every take, rejects the speech-like (score over 0.08), the clipped and the hissy |
| `kit.py` | cutting excerpts and hits from takes, layering, whooshes, loop tools, the `Sampler` (generated single notes with measured pitch) |
| `cabin.py` | the synthesised voices (marimba, kalimba, celesta-like top, log drum, pad), the small wooden room |
| `build.py` | one recipe per cue, the cue table `SETS` (stem, takes, old keys, fade, jitter, what it is), the mastering |
| `cues.py` | when the page plays each cue, and what it sounded like before |
| `distinct.py`, `verify.py`, `review.py` | the checks and the spectrogram sheets |
| `deliver.py` | encoding and the peak guard; never deletes anything |
| `tables.py`, `sfx_list.py` | `TABLES.md`, `tables.json`, `X:/docs/sfx_redo.md` |
| `codec.py`, `measure_assets.py`, `musickey.py` | ffmpeg, measuring the old files, the music's key |

## How a sound is made

- Foley: `one(set, seconds, i)` takes the i-th best excerpt of a generated set, each from a different take while
  there are that many; `hit1` takes a transient. Low-passed gently (12 dB/octave) where a recipe asks, never brightened.
- Notes: `voice(v, note)` is a generated recording of one struck note (marimba, kalimba or wooden tongue drum), its
  pitch measured and resampled onto the note wanted, with the synthesised voice 7 dB under it at exactly that pitch,
  in phase. A recording is used only if its pitch is clear (30 dB over the noise) and steady (12 cents). A note's
  decay is shortened to die away inside its length, so the end fade never chops a ringing note.
- Everything pitched is C major pentatonic (C D E G A). Cues the page plays at changing rates are unpitched, or hold
  only the root, fifth and octave.
- Mastering (`build.py main`): trim, round off a lone spike more than 15 dB over the sound's loudest 50 ms, a gentle
  air shelf, fades to exact zero, then gain into a limiter at -6.3 dBFS. All takes of a cue get one loudness: the old
  file's, or the most that half the takes reach with 5 dB of limiting and all of them with 8. `tables.py` raises the
  cue's level in the page by what that falls short, so the cue plays as loud as before.
- Loops (`reels`, `moneyTick`, `coins`) are built circular (crossfaded or wrapped round), mastered with gain only,
  and delivered as `.wav` and Opus; `verify.py` tests the seam in the master and both copies.

## Formats

The page's loader (`sfxFetch`) asks for `<stem>.ogg` (Opus) first when the browser plays Opus, then the file the table
names. `deliver.py` writes the `.ogg` (48 kHz, 96 kb/s) and the named file: the same extension the page names today
where the stem is reused, `.mp3` (128 kb/s, LAME header) for new stems, `.wav` for the loops. Every decoded copy is
held under -6.0 dBFS (re-encoded a little quieter if the codec overshoots).

## Limits

- Loudness is matched by measurement (LUFS, K-weighted); a low thud and a bright tick of equal LUFS do not always
  feel equally loud.
- The speech score catches voices and babble; a sliding pitch can trip it and a whispery texture can pass it.
- `distinct.py` compares waveforms and band spectrograms. Two takes on the same note share that note, and correlate
  for it, however different the instrument.
