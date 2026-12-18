# Mr. & Mrs. Claus

A 7x5 cluster-pays Christmas slot for Stake Engine (engine.io, team `smukiez`, game `mrandmrs-claus`, first made as `santas-wonderland`).

* `front/` is the front-end bundle exactly as it goes up to engine.io's **front** scratch area
  (`index.html` at its root).
* `math/` is the math bundle as it goes up to the **math** scratch area (math v18: base, bonus, christmas,
  extremebonus and miracle). Books over GitHub's 100 MB limit are kept as `.partNN` pieces (`tools/split_big.py`);
  `tools/up_tab.js` joins them in the browser and uploads each file under its real name.
* `mathsrc/` is the math's source (math-sdk game `mrandmrs_claus`) with its report; `tools/` holds the local test
  server (`mock_rgs.py`), the test-page builder (`test_page.py`), and the art and sound pipelines (`tools/art`, `tools/sfx`), and the symbol rigs (`tools/rig`: cut, Blender skeleton, clips, pack;
  see `tools/rig/README.md`).
* `art/` holds the lobby art, the drawn sources of the v2.1 board (`art/v18`), the v2.3 symbols and their baked clips
  (`art/v19`) and the sound masters.
