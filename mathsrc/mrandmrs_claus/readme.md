# Mr. & Mrs. Claus - math model (mrandmrs_claus, math v18, 7x5 cluster + tumbles)

Written anew for v18: the v17 source is lost, only its published books, tables and client strips survive
(`X:/math`, `X:/front/strips.js`), and they are the reference for everything v18 keeps. The engine side is a
port of the sibling game `broadway_5x5` (same Multi "booster", cell multipliers, cluster drops, wall cover,
extreme trigger). The event contract is v17's: a v17 client plays these books, plus one new symbol and one
new field (see "Events").

Owner's ask for v18: "add more to the gameplay with math also get rid of the santa tossing gifts".

| | v17 | v18 |
|---|---|---|
| Santa's Toss (`wallDrop` kind `toss`) | in | **removed** |
| Together (`together`) | in | **removed** |
| Star Wild `W` | - | **new** |
| Light Up (Cluster Drops grow with the spin's run of wins) | flat drops | **new** |
| Mrs. Claus's Touch | 1 base spin in 30, paid a third of the time | **always pays**, about 1 base spin in 60 |
| everything else | | as v17 |

## Wins

7 reels x 5 rows. A win is a cluster of 5 or more of one paying symbol touching side to side or up and down.
Every cluster on a board pays `paytable[size tier] x multiplier`, the winning cells leave, the columns
tumble and the new board is paid again, until a board pays nothing and holds no Multi. Tiers: 5 | 6 | 7-8 |
9-11 | 12-15 | 16+. Every paytable value is a multiple of 0.4 and every multiplier value a multiple of 0.25,
so every payout is a whole tenth of the bet. Max win 10,000x in every mode (the spin, or the bonus, ends there).

| | 5 | 6 | 7-8 | 9-11 | 12-15 | 16+ |
|---|---|---|---|---|---|---|
| H2 Snowman | 0.8 | 1.6 | 3.2 | 8 | 20 | 60 |
| H3 Christmas Tree | 0.8 | 1.2 | 2.4 | 6 | 16 | 48 |
| H4 Reindeer | 0.4 | 1.2 | 2 | 4.8 | 12 | 36 |
| H6 Gingerbread Man | 0.4 | 0.8 | 1.6 | 4 | 10 | 28 |
| H7 Stuffed Stocking | 0.4 | 0.8 | 1.2 | 3.2 | 8 | 20 |
| L6 Ace | 0.4 | 0.4 | 0.8 | 1.6 | 4 | 10 |
| L7 King | 0.4 | 0.4 | 0.8 | 1.2 | 3.2 | 8 |
| L8 Queen | 0.4 | 0.4 | 0.4 | 1.2 | 2.8 | 7.2 |
| L9 Jack | 0.4 | 0.4 | 0.4 | 0.8 | 2.4 | 6 |
| L10 Ten | 0.4 | 0.4 | 0.4 | 0.8 | 2 | 4.8 |

## Symbols

- `M` Present Multi (`{"name":"M","booster":true,"multiplier":v}`): its value is rolled when it lands. After a
  board's clusters are paid, every Multi on the board bursts: it and its 4 edge neighbours leave (scatters
  stay) and each of those cells keeps the value ADDED to what the cell already holds. A cluster is multiplied
  by the SUM of the values on its cells (1 when they hold nothing). Cell values last for the spin in the base
  game and for the whole bonus in free spins.
- `W` Star Wild (`{"name":"W","wild":true}`), new in v18: stands for any of the 10 paying symbols. Rules as
  built (the SDK's `Cluster.get_clusters(board, "wild")`):
  - a cluster needs at least one paying symbol: wilds alone pay nothing and stay on the board;
  - a wild counts toward the cluster's size, and two groups of the same symbol joined by a wild are one cluster;
  - one wild can be in clusters of two different symbols at once: it is listed in both `wins`, both pay their
    full size, the wild leaves once and gets ONE Cluster Drop;
  - never stands for `M`, `BS` or `ES`; a Touch never converts it; a Multi's burst removes it like any symbol;
  - on every strip, never next to a scatter, a Multi or another wild on the strip (so never stacked on a reveal).
- `BS` Jolly Scatter: 3 -> Snowed In (10 spins), 4 -> Christmas Morning (12), 5+ -> Christmas Morning (15).
  In a bonus 3 / 4 / 5+ add 5 / 7 / 10 spins.
- `ES` Frost Scatter (base game only): 2 -> The Blizzard (17 spins); 1 together with a Jolly trigger -> The
  Blizzard with the Jolly trigger's spins (10 / 12 / 15).
- Scatters never leave on a tumble and are immune to a burst.

## Cluster Drops and Light Up (v18)

Once a board's clusters are paid, every cell of every paid cluster gets a value added to it (`lineMults`
event, the cells of a cluster in shuffled order, one drop per cell), drawn from the table of the spin's
**step**: the number of boards that have paid so far in this spin, counting this one (1, 2, 3, then 4 for the
fourth and every one after). The step starts again with every spin, free spins included.

| step | values (weights 60 / 25 / 15) |
|---|---|
| 1 | 1.25, 1.5, 2 |
| 2 | 2, 3, 4 |
| 3 | 3, 5, 8 |
| 4+ | 5, 10, 20 |

The event carries the integer `"step"` (cluster-drop `lineMults` only, not the Miracle's or Christmas
Morning's opening ones). No Cluster Drops in The Blizzard (its cells grow by ice instead), and none on the
board that reaches the max win.

## Features

- **Mrs. Claus's Touch** (`clausTouch`, exactly v17's event): after the first reveal of a base-game spin every
  copy of one card symbol (`from`) becomes one high symbol (`to`). v18: it ALWAYS pays - only (card, high)
  pairs whose conversion makes a paying cluster of the high symbol holding at least one converted cell can be
  drawn, each weighted by the card's count on the board x the high's weight (H2 3, H3 4, H4 7, H6 10, H7 12:
  the cheaper highs more often, v17's shares). Wilds are never converted (and help the cluster). Base-game
  spins only: plain spins (criteria `touch`, forced, the optimiser sets how often: about 1 spin in 60) and the
  triggering spin of a bonus, bought or natural (roll `TOUCH_CHANCE_TRIGGER` = 1/57, about 1 such spin in 60).
  Never in Christmas Miracle, never in free spins.
- **Present Avalanche** (`wallDrop` kind `cover`): every cell but a scatter becomes a small Multi (2 / 5 / 10
  / 20 / 50, weights 30 / 30 / 25 / 12 / 3). Only in the books of criteria `wallcover`; the optimiser sets
  how rare it is (as v17: about 1 base spin in 21,600).
- **Snowed In** (3 `BS`, or bought 100x): 10 free spins on strip FR0, cell values kept for the whole bonus.
  The bought one always triggers on exactly 3 `BS`.
- **Christmas Morning** (4+ `BS`, or bought 250x): 12 / 15 spins on FRX, starts with 5-8 presents already
  open (cells holding 5 / 10 / 20 / 50 / 100) and its Multis are 5x and up. Bought: 4 `BS` 85%, 5 `BS` 15%.
- **The Blizzard** (2 `ES`, or 1 `ES` + a Jolly trigger, or bought 400x): strip FRE, Multis 20x and up, no
  Cluster Drops; a frozen cell (one that holds a value) under a winning cluster grows by 5 before the cluster
  is paid (`iceGrow`). Bought: 60% direct (17 spins), 40% upgrade (3 `BS` 75% / 4 `BS` 25%).
- **Christmas Miracle** (bought 600x): one base spin on strip BRM where every cell starts at x150. Every
  Miracle book pays.

Santa's Toss and Together are gone: no `wallDrop` of kind `toss` and no `together` event exists in any book.

## Events

As v17 (measured on its published books, `shape_diff.py` in the report): `reveal`, `clausTouch`, `wallDrop`
(kind `cover` only), `booster`, `lineMults`, `winInfo`, `updateTumbleWin`, `tumbleBoard`, `setWin`,
`setTotalWin`, `freeSpinTrigger`, `extremeTrigger`, `enterBonus`, `updateFreeSpin`, `iceGrow`,
`freeSpinRetrigger`, `freeSpinEnd`, `wincap`, `finalWin`. Differences, all of them:

- symbols may be `{"name":"W","wild":true}`;
- cluster-drop `lineMults` carry `"step": 1..4`;
- no `together`, no `wallDrop` kind `toss`.

Order inside a paying board: (`iceGrow`) `winInfo` `updateTumbleWin` (`lineMults`) (`booster`) `tumbleBoard`.
A client refills a column as `newSymbols[reel] + [the cells of the old column that did not explode]`.

## Modes

| mode | cost | what |
|---|---|---|
| base | 1x | the game |
| bonus | 100x | Snowed In |
| christmas | 250x | Christmas Morning |
| extremebonus | 400x | The Blizzard |
| miracle | 600x | Christmas Miracle |

RTP 0.967 in every mode (the optimiser's target; `finish_luts.py` trims each table 1e-10 under it).

## Reels

`reels/gen_reels.py` builds the strips from v17's (`reels/v17_strips.json`, copied out of the v17 client's
`strips.js`): it writes the Star Wild over card symbols at seeded positions that are not next to a scatter,
a Multi or another wild (also across the strip's wrap), and builds the wincap strip. Wilds per reel: BR0,
BRE, BRM, FR0 two; FRX, FRE one; FRWCAP three. Nothing else of v17's strips is changed.

## Files

| file | what |
|---|---|
| `game_config.py` | symbols, paytable, Light Up tables, Multi tables, bet modes and their criteria |
| `gamestate.py` | a spin: reveal, Touch, cascade, triggers, free spins |
| `game_executables.py` | the features (boards, Avalanche, Touch, drops, ice, bursts, triggers) |
| `game_calculations.py` | cluster evaluation with wilds |
| `game_events.py` | the events that are this game's own |
| `game_override.py` | resets, the Multi's value, repeat conditions |
| `game_optimization.py` | the optimiser's fences and per-book scaling |
| `run.py` | simulate / optimise |
| `opt_modes.py` | optimise chosen modes from the books on disk |
| `verify_publish.py` | SDK RGS verification + the publish requirements on the exact publish files |
| `bookwalk.py` | replays a book from its events and checks every rule |
| `analyze_books.py` | LUT-weighted statistics and the proof lists (uses `bookwalk.py`) |
| `tilt_lut.py` | Christmas Miracle's lookup table, weighted per book |
| `gen_strips_js.py` | the client's `strips.js` from the reel CSVs |
| `reels/` | strips, `gen_reels.py`, v17's strips |
| `tools/` | the runner for this machine's paths, the finishing driver, the v17 shape diff, the report builder, tuning helpers |

## Running

Python 3.12 with `PYTHONPATH` = `math-sdk`, from this folder. On this machine the checkout's real path is too
long for Windows, so everything runs through the short `W:` drive and `tools/run_short.py`, which pins the
SDK's paths to it (`python tools/run_short.py <run.py arguments>`, or `--script <file> <arguments>`);
`verify_publish.py` pins them itself. The Rust optimiser needs `cargo` on the PATH of the shell that starts
it (`export PATH="$HOME/.cargo/bin:$PATH"`). At most 2 processes / 2 optimiser threads were used (the machine
is shared). Never two simulations of this game at once: they write the same `library/`.

The commands of the published set, in order (`tools/full_run.sh`, then `tools/finish_par.py full`, then
`tools/handover.sh full`):

```
python reels/gen_reels.py                                   # strips from v17's, with the Star Wild (seeded)
python run.py --modes base --base 300000 --threads 2 --batch 2500 --no-opt-setup
python run.py --modes bonus christmas extremebonus miracle --bonus 100000 --christmas 100000 --extreme 100000 --miracle 100000 --threads 2 --batch 1250 --no-opt-setup
python run.py --no-sims --optimize --rust-threads 2        # optimisation setup from the pools, then every mode
python tilt_lut.py                                          # Christmas Miracle's per-book table (replaces the optimiser's)
python ../../../tools/finish_luts.py library/publish_files --rare-wall-modes base    # after EVERY optimisation
python ../../../tools/shrink_books.py library/publish_files/books_<mode>.jsonl.zst            # each of the five files; the .orig moved to library/books_orig
python ../../../tools/check_books.py library/publish_files/books_<mode>.jsonl.zst --lut library/publish_files/lookUpTable_<mode>_0.csv
python verify_publish.py                                    # SDK RGS verification on the final files + the publish requirements
python analyze_books.py <mode> --json <out>                 # every book replayed, weighted by the tables; the proof lists
python tools/shape_diff.py X:/math library/publish_files --max 20000    # event shapes against v17's published books
python gen_strips_js.py X:/math_v18/strips.js               # the client's spin-through strips
python tools/build_report.py <analysis.json> <finish logs> X:/math_v18 X:/math_v18/REPORT.md
```

`run.py --modes` simulates only the modes named and leaves the other modes' files alone; `--batch` is books
per process per batch (the bought modes' books are ~35 KB each, so half the base batch). `opt_modes.py
<mode> ...` optimises single modes again from the books on disk. After any optimisation: `tilt_lut.py`, `finish_luts.py`,
`check_books.py --lut`, `verify_publish.py`, `analyze_books.py` again (`tools/finish_par.py` does all of it
and skips the shrinking when the books have not been simulated again).

Time on this machine, 2 processes, the machine busy with other work: sims base 28 min, the four bought
modes 68 min; optimisation 26 min (base 18, the buys 2 each); the finishing steps about 1.5 hours (the tools
split lines quadratically: the base file of 300,000 short books is the slow one). `shrink_books.py --check`
(shrunk against unshrunk, book by book) was run on the 140,000-book rehearsal set (60,000 + 4 x 20,000, same
code: all OK) and not on the published set; there every shrunk book is replayed by `bookwalk.py`.
`tools/finish_par.py full --shrink-check --luts-twice` runs both extra checks.

Notes that cost time once:

- The optimiser weights payout values, not books. `game_optimization.book_scaling` therefore scales every
  payout of the base game's winning spins and of the Touch spins by its book count and a target win profile
  (`TAILS`), read off the pool after the sims - which is why the optimisation setup is built after them.
  The bought free-spin modes are weighted by payout (as v17's were). Christmas Miracle is not: see
  `tilt_lut.py`. Scaling each crowded Miracle payout inside the optimiser was tried: with ~1,000 scaling
  entries one mode of 20,000 books ran over 6 minutes on 2 threads (15 s without) and it still leaves narrow
  peaks on single books.
- `run.py --checks` uses the verification sidecars the sims write (the SHA-256 of the books as simulated);
  `shrink_books.py` rewrites the books (same ids, payouts and event order, compact `winInfo`), so the RGS
  checks are run on the final files with `verify_publish.py`, which reads every book and writes fresh sidecars.
- `game_override.FastBook` replaces the SDK's `Book.add_event` deep copy with a plain recursive copy: the
  same books byte for byte (two seeded runs of 5,600 books compared by SHA-256, `CLAUS_SDK_BOOK=1` turns it off).
- The wincap criteria use a Multi-rich strip (`FRWCAP`) and 1000x Multis so a max-win book takes a handful of
  tries; the lookup tables decide how rare the max win is.
- `library/` (books, tables, configs, optimiser files) is regenerated by the steps above and is not part of
  the source copy.

## The published set

2026-12-13: base 300,000, bonus 100,000, christmas 100,000, extremebonus 100,000, miracle 100,000 books. By the finished tables (`verify_publish.py`, `analyze_books.py`; the full report is `REPORT.md` beside the published files):

| mode | cost | rtp | hit rate | std | max win | most-drawn book |
|---|---|---|---|---|---|---|
| base | 1x | 0.9669999961 | 1 in 2.50 | 12.193 | 1 in 5,000,001 | 1 in 165,000 |
| bonus | 100x | 0.9669999999 | every buy | 147.142 | 1 in 25,000 | 1 in 949 |
| christmas | 250x | 0.9669999999 | every buy | 315.313 | 1 in 13,333 | 1 in 1,049 |
| extremebonus | 400x | 0.9669999999 | every buy | 464.507 | 1 in 13,889 | 1 in 804 |
| miracle | 600x | 0.9669999999 | every buy | 503.154 | 1 in 13,889 | 1 in 67,061 |

Base game: Snowed In 1 in 516, Christmas Morning 1 in 1,609, The Blizzard 1 in 3,270 (direct 1 in 11,754, upgraded 1 in 4,530), Present Avalanche 1 in 21,600, Mrs. Claus's Touch 1 in 59.8 (always pays, 3.00x on average), Light Up step 2 / 3 / 4 1 in 20.0 / 1 in 87.5 / 1 in 227, a Star Wild on the first board 1 in 2.36 and in a win 1 in 7.2, a 100x+ win 1 in 564, 1,000x+ 1 in 150,204. Every mode inside every 3-star limit of `rgs_verification`: yes.
