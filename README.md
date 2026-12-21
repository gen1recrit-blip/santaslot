# Squawk Rock (work in progress)

Branch `squawk-rock`: a new game being built on Garden Stash's front end and math (team `smukiez`, engine.io slug `squawk-rock`).
State on 2026-12-20: only the nine paying symbols (H1-H4, L1-L5: sheets, manifest entries, flat icons) and the page title are Squawk Rock.
Everything else, including the special symbols, scenes, character, sounds, rules text and the math files, is still Garden Stash, unchanged.
Test build only: not published, not submitted for review.

---

# Garden Stash

The Stake Engine build of **Garden Stash** (called Gnome Rush until 2026-12-02 and Gnome Gold until 2026-12-20, when Engine's review asked for a new title; Gnome Stash for an hour that night; the engine.io slug is `garden-stash`) (team `smukiez`): a 7x5 cluster slot in a moonlit garden.
This branch (`gnome-rush`) is separate from the Mr. and Mrs. Claus files on `main`.

- `front/` - the game as engine.io serves it (static files, `index.html` at the top).
- `math/` - the published math files (books, lookup tables, `index.json`). They are Moo From Mars's math, unchanged.
- `tools/up_tab.js` - uploads a pushed commit of this branch to the game's scratch area on engine.io from the
  signed-in Files page (set `CFG.commit` first). It never publishes.
- `tools/blender/symfx_build.py` - the Blender scene that animates the special symbols (shovel, mower, moles: gold flies out
  of the dirt) and the gold's twinkles; it bakes `front/assets/symfx/symfx.json`, which `front/symfx.js` only plays back.
- `tools/blender/rig2_*.py` - the gnome: his rig (`rig2_build.py`), every move he makes (`rig2_anim.py`: keyed poses, then
  damped springs on hat, beard and arms) and the bake to `front/assets/gnome/gnome_anim2.json` (`rig2_bake.py`).
- `tools/art/` - how the gold was set into the backgrounds, the cards and the two mole holes of the night garden
  (only the changed parts are blended into the original paintings, so everything else stays pixel-identical).

## Art that is newer on engine.io than here

The 2026-12-06 art pass was published from the owner's Mac and never pushed, so these files in `front/assets/` are older
here than the ones engine.io serves. Upload single files from this repo (`CFG.only` in `tools/up_tab.js`), never the whole
`front/` folder, until they have been brought back:

`bonus_wall.webp`, `bonus_wall_m.webp`, `gnome/gnome_anim2.json`, `gnome/hd_relax.webp`, `gnome/sleeve.webp`, `load/max.webp`,
`scene/plate_fillup.webp`, `scene/plate_fillup_m.webp`, `scene/plate_midnight.webp`, `scene/plate_midnight_m.webp`,
`scene/plate_zombie.webp`, `scene/plate_zombie_m.webp`, and (missing here) `fx/flake0.webp` to `fx/flake7.webp`,
`scene/glow_fillup.webp`, `scene/glow_zombie.webp`.
