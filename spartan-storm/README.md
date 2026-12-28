# Spartan Storm

A 6x5 pay-anywhere tumble slot for Stake Engine (team `smukiez`). Two Spartans, a black knight and a gold knight,
fight for three bonuses: Night Tournament, Flooded Arena and Fight for Freedom.

* `front/` is the front-end bundle exactly as it goes up to engine.io's **front** scratch area.
* `math/` is the math bundle for the **math** scratch area: base, boost (3x), random (90x), night (60x), flood (120x),
  free (240x), every mode 96.50 % RTP, top win 50,000x. Books over GitHub's 100 MB limit are kept as `.partNN` pieces
  (`tools/split_big.py`); `tools/up_tab.js` joins them in the browser and uploads each file under its real name.
* `mathsrc/` is the math's source (a simulator in C, driven by Python) with its report.
* `game/` is the source of the front end (TypeScript, PixiJS).
* `art/` holds the lobby tile and cover.
