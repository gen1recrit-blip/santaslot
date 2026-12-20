# Gnome Stash

The Stake Engine build of **Gnome Stash** (called Gnome Rush until 2026-12-02 and Gnome Gold until 2026-12-20, when Engine's review asked for a new title; the engine.io slug is still `gnome-gold`) (team `smukiez`): a 7x5 cluster slot in a moonlit garden.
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
