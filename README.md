# Squawk Rock (work in progress)

Branch `squawk-rock`: a 7x5 cluster slot on Garden Stash's engine code and math (team `smukiez`, engine.io slug `squawk-rock`).
The math files in `math/` are Garden Stash's, unchanged (math v1 on engine.io).

### 2026-12-21: after the fix list
- Music: five new island loops (base, menu, bonus intro, bonus, total win) made with OpenArt; nothing from Garden Stash is left in the music.
- Loading card "Hot Features" redrawn with the new cannon (golden coconut loaded).
- Coconut Cannon: its clip is built at run time for the cells that exist (`cannonClip` in index.html), so at the board's edge it no longer turns toward missing cells.
- Parrot: every background clip was remade from a beak-shut picture. He stands with a slow sway (beak shut), sips, fans himself with a wing, and flies to the bar and back after putting his drink down on the sand (two wings, no hand). The old dance clip is gone. `bonus_wall.webp` shows the shut beak too.

### 2026-12-21: the parrot reacts to the game
- Three OpenArt clips (Wan 2.7, with an open beak forbidden outright; every frame checked with `tools/squawk/beakstrip.py`): `react_lean` when the second pearl lands, `react_slump` when the tease misses, `react_toast` for a round that paid twice the bet or more, a big win, or a bonus. They are small clips laid over the spot where he stands (`.bgr` videos, `__parrot` in index.html; built by `tools/squawk/react_compose.py`), so the beach video underneath never jumps.
- After six rounds in a row that paid nothing, his next move is the sip.
- The tease's sound is an island drum roll (`sq_tease_roll`); it and the lean start on the second pearl and the roll stops with the last column.
- Desktop and wide windows only, like the parrot himself. Nothing here hints at what the next spin will do.

### 2026-12-21: lava-rock lettering and the eruption
- Win banners (BIG / MEGA / EPIC / SQUAWK-TASTIC! / TOTAL WIN), mode names, loading-card titles and the win numbers redrawn with OpenArt in the logo's lava rock (`tools/squawk/wordart_layers.py`). Each banner and loading title has a `*_hot.webp` of its cracks alone, swept by a wave of heat (CSS `lavaHeat`), like the A-10 symbols on a win.
- The amount plate (`total_bg.webp`) is lava rock for spin wins and bonus totals alike.
- A bonus's TOTAL WIN: the volcano erupts behind it (`scene/erupt.mp4`, OpenArt; `tools/squawk/erupt_compose.py`) while the parrot cheers; the rays and coin burst give way to it.
- Loading-card title plates are molten orange so the dark letters read.

## Front end, 2026-12-20 fix list (owner's 25 items)
What the player sees:
- Background: the volcano's lava, smoke, torches and clouds move (the approved loop). On a wide screen the parrot stands on the
  right and, in turn, sips, stretches a wing, dances, and flies across behind the board and back; his beak stays shut otherwise.
  Phones: the same beach, no parrot.
- Board: a skinny lava rock frame with bamboo ties at the corners (no flowers, no mask); the cells sit on dark volcanic rock.
- Lava Flow: hops to the top of its column, a cartoon stream pours down, each cell floods with a pool of lava in turn, the
  multiplier stands on a lava rock slab, then the lava drains and the cells are back with their multipliers. No grass.
- Coconut Cannon: redrawn with a golden coconut loaded and nothing under it. It turns to each cell round it, one at a time, and
  fires a golden coconut; cracked golden shells lie on the cells it cleared until the multipliers are on.
- Crabs: new sand. Torch: no white round the flame.
- Bonus Buy: new pictures for Pearl Dive, Beach Luau, Midnight Eruption and Lava Surge, a lava rock panel, a new button.
  Title redrawn with no hat or feather. HUD: same shape, lava colours.
- Sound: lava bubbling under every scene with the volcano; water and a far-off whale in Pearl Dive; a bonfire and small waves in
  Beach Luau; the parrot, tiki mask, coconut drink and torch each have their own win sound (A, K, Q, J, 10 keep the break only);
  new cannon, lava and crab sounds.
Removed: the garden's effect sprites and sounds, the gnome-era scene scripts (gardenfx.js, platefx.js), shooting stars, gold
twinkles, the garden cloud layer.
All new art and sound was made with OpenArt; `tools/squawk/` holds the scripts that cut, key and encode it, and a local
stand-in for the RGS used only for testing (`mock_rgs.py`, `matrix.py` - never part of `front/`).
Music is still Garden Stash's. Nothing has been submitted for review.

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
