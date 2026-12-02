# Gnome Rush

The Stake Engine build of **Gnome Rush** (team `smukiez`): a 7x5 cluster slot in a moonlit garden.
This branch (`gnome-rush`) is separate from the Mr. and Mrs. Claus files on `main`.

- `front/` - the game as engine.io serves it (static files, `index.html` at the top).
- `math/` - the published math files (books, lookup tables, `index.json`). They are Moo From Mars's math, unchanged.
- `tools/up_tab.js` - uploads a pushed commit of this branch to the game's scratch area on engine.io from the
  signed-in Files page (set `CFG.commit` first). It never publishes.
