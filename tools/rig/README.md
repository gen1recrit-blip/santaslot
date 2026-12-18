# Symbol skeletons (v19, 2026-12-17)

Every board symbol is a picture drawn by OpenRouter (`tools/art/orgen.py`, jobs in `art/v19/jobs/`), cut into parts,
put on a **2D skeleton in Blender** and animated there: five clips per symbol, each its own. The game plays exactly
what Blender evaluates: every part's matrix and opacity per frame, baked into `front/assets/brig/brig.json`.

Owner's brief: "split up with skeletons and realistic animations", "exciting high quality and well tweened
animations with all of these skeletonized we want a drop, idle, multiplier, line hit, pop / disappear animation for
all of them that's unique", the FS / XFS scatters "jump out of the box / animated differently with the box".

## The steps for one symbol `<SID>`

Python: the session venv (`.venv/Scripts/python.exe`: numpy, PIL, cv2; scipy is broken there, don't use it).
Blender: `"C:/Program Files/Blender Foundation/Blender 4.2/blender.exe"` (background only: never the owner's open
Blender, never the MCP socket).

1. **Picture** `art/v19/icons/<SID>.png` (1024 square, transparent; `tools/rig/prep.py` makes them from
   `art/v19/raw`). The scatters are two pictures on the same canvas: `<SID>_box.png` and `<SID>_letters.png`.
2. **Grid** `python tools/rig/grid.py <SID>` -> `art/v19/qa/grid_<SID>.png` (64 px grid, canvas px) to read
   coordinates off. Zoom a region with your own crop when it is fiddly.
3. **Cut spec** `tools/rig/specs/<SID>.py` (see `cut.py`'s docstring and `specs/H2.py`): `ROOT` (the foot), `CORE`
   (the middle), `PARTS` back to front, each with a rough `seed` (a shape, usually ANDed with a colour range), a
   `pivot` (where it turns: a shoulder, a hat's brim, a thread's top), a `parent` (default `core`), `ink` (let it
   take its own outline), `fill` (paint it on where a part in front hides it: the head under the hat, an arm's end
   behind the body), `fill_from` (paint only from these colours), `own_scale` (follows its parent's place and turn,
   not its size). Keep the skeleton shallow: parts that must vanish on their own should not be each other's parents.
4. **Cut** `python tools/rig/cut.py <SID>` -> `art/v19/parts/<SID>/` and `art/v19/qa/<SID>_parts.png`: the art, the
   parts laid back together ("rest vs art" must stay under ~1/255), the cut in colours, every part. LOOK at it:
   each part must hold only itself (no crumbs of a neighbour's outline, no stray bits), filled areas must look like
   the part (no smears of another colour).
5. **Clips** `tools/rig/anim/<SID>.py`, `def animate(R)`, written in `tools/rig/moves.py` (read its docstring):
   `c = R.clip(name, frames)`, `c.key(bone, frame, ease=..., x=, y=, r=, sx=, sy=, s=, a=)`, `c.dangle(bone, ...)`
   (spring follow-through for anything loose), effects `c.burst / c.twinkle / c.ring / c.glow / c.fx_bone`,
   `c.flash(frame, value)`, `c.vanish(bone, frame, ...)` for exits. `R.at("part.mid")`, `R.at("foot")`,
   `R.offset(what, dx, dy)` give places (box coords: x right, y DOWN, 0..100); key offsets are y UP.
6. **Build** `blender -b --factory-startup --python tools/rig/blender/build.py -- <SID>` (about 20 s): builds the
   armature and planes, keys the Actions, runs the springs, bakes -> `art/v19/clips/<SID>.json` and
   `art/v19/blend/<SID>.blend`.
7. **Check** `python tools/rig/qa.py <SID> [clip ...]` -> `art/v19/qa/<SID>/<clip>_sheet.jpg` (every frame, every
   other one for long clips) and `<clip>.webp`. READ every sheet, every time, and fix what shows.

## The clips (every symbol has all five, each its own)

| clip | frames | when the game plays it | rules |
|---|---|---|---|
| `land` | 24 | the symbol has just hit its place (the reel stopped): frame 0 IS the impact | start on the squash of the hit (not above the box), spring, overlap, settle; end exactly at rest |
| `idle` | 90, loop | at rest, now and then, on every symbol of the board at once | calm and small (a breath, a sway, one accent); starts and ends at rest, loops seamlessly |
| `win` | 48 | it is part of a paying cluster (the big moment) | anticipation, action, overshoot, settle; the biggest clip; ends at rest |
| `multi` | 30 | a multiplier lands on / powers it | it charges up (shake, `c.flash` up to ~.9, gold glow) and releases (swell, ring, gold stars); ends at rest |
| `pop` | 24 | it is cleared from the board | strain frames 0-7, it BLOWS at frame 8 (the game's pop sound), its pieces burst out and shrink to nothing under its effects; by frame ~20 nothing is left; the last frame is empty |

The Present (M) also keeps `burst` (36 frames, played with hold): the lid blows off and the box stays open on its
last frame (`R.clip("burst", 36, end_rest=False)`).

## Style rules (the owner's, and what went wrong before)

- Every clip unique per symbol, and every symbol unique: different moves, not one shared jump with a wiggle.
- Squash and stretch, anticipation, follow-through, overlap (`dangle` the loose parts: threads, ribbons, scarf ends,
  hat tips, strings of lights, icicles that can swing). Ease everything (`out`, `inout`, `back`, `elastic`...);
  `lin` only for a final travel.
- NEVER a see-through ghost: nothing fades out at half opacity over the board. Exits shrink to nothing (`vanish`),
  effects shrink as they go. A cut to `a=0` is fine once a thing is tiny or covered.
- Stay near the box: the symbol's own motion within about 15 units of it; effects may spill further (up to ~45).
- Effects are the game's existing sprites (`R.FX`: stars, puffs, snowflakes, rings, rays, glows in many colours,
  crumbs, ice shards, candy). Effects behind the symbol use `z="back"`.
- No sounds here; no CSS. Nothing is "zoomed": parts really move.

## Into the game

`python tools/rig/pack.py` packs every symbol with a baked rig (`art/v19/clips/*.json`) into the game: the atlas
pages `front/assets/brig/d16|d24|d32|d48/p<N>.webp`, `front/assets/brig/brig.json` (the effect sprites `fx/` stay as
they are) and the flat icons `front/assets/flat/<SID>.webp` (400 px, framed as the rig's box). `--check` only reports.
It takes a minute or two (WebP at its slowest, smallest setting).

The game plays `land` as a symbol lands, `idle` now and then, `win` on a paying cluster, `multi` when a multiplier
powers it, the Present's `burst` (held) when it goes off, and `pop` (held, on its empty last frame) when the tumble
clears it: `tumbleBoard` in `front/index.html` plays the rig's own pop instead of the old picture shatter whenever the
rig has one, and the cell's next symbol replaces the held, empty rig.

Santa's Sack (H1) is on the board only when the sack feature lands it, and on the drums; it was redrawn and rigged with
the rest (2026-12-17).
