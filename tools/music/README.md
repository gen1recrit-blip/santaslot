# Gnome Rush music and sound tools

- `../sfx/make_v2.py` - the 71 garden sound effects (and the bonus intro's tune), synthesised from scratch. `python3 make_v2.py <out dir>`
- `intro_build.py` - lays the bonus intro out as the game plays it (an opening once, then the loop).
- `lyria.py`, `gen_all.py`, `prompts.json` - the base game, menu, bonus and total music takes (Google Lyria 3 Pro through OpenRouter; the key is read from `~/.secrets/openrouter`, never stored here).
- `mlib.py`, `seams.py`, `cands.py`, `cut.py` - find where a take repeats and cut a loop whose end runs into its start.
- `finish.py` - encodes a cue as the game reads it (Opus in Ogg, AAC) and prints its `MUSIC` table entry.
- `listen.py` - asks a model that can hear to describe a clip (used to check for voices, harsh spots and audible joins).
- `picked_table.json` - the table entries of every cut made for the owner's sound review (2026-12-02). His picks, now in `front/assets`:
  base = base_B (lo-fi), menu = menu_B (lo-fi), bonus = bonus_B (disco-funk), total = total_A (smooth disco-funk), intro = intro.
