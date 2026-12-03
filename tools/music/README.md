# Gnome Rush music and sound tools

- `../sfx/make_v2.py` - the 71 garden sound effects (and the bonus intro's tune), synthesised from scratch. `python3 make_v2.py <out dir>`
- `intro_build.py` - lays the bonus intro out as the game plays it (an opening once, then the loop).
- `lyria.py`, `gen_all.py`, `prompts.json` - the base game, menu, bonus and total music takes (Google Lyria 3 Pro through OpenRouter; the key is read from `~/.secrets/openrouter`, never stored here).
- `mlib.py`, `seams.py`, `cands.py`, `cut.py` - find where a take repeats and cut a loop whose end runs into its start.
- `finish.py` - encodes a cue as the game reads it (Opus in Ogg, AAC) and prints its `MUSIC` table entry.
- `listen.py` - asks a model that can hear to describe a clip (used to check for voices, harsh spots and audible joins).
- `candidates/` - round 4 of the owner's sound review (2026-12-02): two takes of the total win music (smooth disco-funk, lo-fi with piano), with
  their table entries in `table.json`. They are NOT in the game (`front/`) until the owner picks. The base, menu and free spins
  music he picked in round 3 are in `front/assets`.
