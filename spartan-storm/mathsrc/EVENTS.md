# SPARTAN STORM: what a round looks like (events)

One format for the math and the game. It is the one in `game/src/book.ts`; the books from the math use the same event names and fields, so the game shows a real round exactly like a pretend one.

## The files for Stake Engine (in `math/publish/`)

| Mode | Cost (bets) | Books | Weights |
|---|---|---|---|
| `base` | 1 | `books_base.jsonl.zst` | `lookUpTable_base_0.csv` |
| `boost` | 3 | `books_boost.jsonl.zst` | `lookUpTable_boost_0.csv` |
| `random` | 90 | `books_random.jsonl.zst` | `lookUpTable_random_0.csv` |
| `night` | 60 | `books_night.jsonl.zst` | `lookUpTable_night_0.csv` |
| `flood` | 120 | `books_flood.jsonl.zst` | `lookUpTable_flood_0.csv` |
| `free` | 240 | `books_free.jsonl.zst` | `lookUpTable_free_0.csv` |

- `index.json`: `{"modes":[{"name":"base","cost":1.0,"events":"books_base.jsonl.zst","weights":"lookUpTable_base_0.csv"}, ...]}`
- Weights: no header, one line a round: `id,weight,payoutMultiplier`, all whole numbers. Ids count from 0, id = line number.
- Books: one JSON object a line, packed with zstd:

```json
{"id":0,"payoutMultiplier":240,"events":[ ... ]}
```

`payoutMultiplier` is what the round pays in **hundredths of one bet** (240 = 2.40x), always a multiple of 10. In every mode it is counted in single bets, also with the boost and in the buys: a Night Tournament for 60 bets that pays 57.80x has 5780.

In the game: `pays` = `payoutMultiplier`, `play` = the mode the round was asked for.
From the live server the events are in `round.state`, and `round.payoutMultiplier` is a plain number there (2.4, not 240). The money inside the events stays in hundredths.

## Words

- Places: `[column, row]`, column 0-5 from the left, row 0-4 from the top.
- A board is 6 columns of 5 cells: `grid[column][row]`.
- A cell is a word: `helmet shield sword trident cup jug horn torch shackles`, `gate`, `wild` (no number), `wild2` ... `wild25` (X2 ... X25), `ch2` / `ch1` (challenger with 2 / 1 health). Numbers on wilds: 2 3 4 5 8 10 15 20 25.
- Money: whole hundredths of the bet.

## Events, field `t`

| `t` | Fields | When |
|---|---|---|
| `reveal` | `mode` `base`/`night`/`flood`/`free`, `grid`, and in a bonus `left`; `step` in `night`; `float` in `flood` | A new board falls in. `left`: spins left after this one. `step`: what the tournament multiplies wins by. `float`: only when wilds stand: `[{"from":[c,r],"to":[c,r],"m":5}]`, `grid` already has them at `to` |
| `win` | `wins`, `wilds`, `base`, `mult`, `step`, `amt`, `total` | Something pays. `wins`: one entry a symbol, `{"s":"cup","n":9,"at":[[c,r],...],"amt":180}`; `at` are the real symbols, `n` counts the helping wilds too (2 at most), `amt` is before any multiplier. `wilds`: every wild on the board, `{"at":[c,r],"m":5}`, `m` 0 = no number. `mult`: all wild numbers multiplied. `amt` = `base` x `mult` x `step`, cut at the cap. `total`: the round so far |
| `max` | `amt` | Right after the win that reaches 50,000x. No more spins or tumbles; in a bonus `total` follows, then `end` |
| `hurt` | `list` of `{"at":[c,r],"hp":1}` | Challengers beside the win lose health. `hp` is what is left, 0 = beaten |
| `beaten` | `list` of `{"at":[c,r],"m":3}`, in `night` also `beaten` | The beaten ones turn into wilds with their number, in their place. `beaten`: 1, 2 or 3 of this round of the tournament (stays at 3 if more fall in the same spin) |
| `tumble` | `grid`, `from` | Winners are gone (in `flood` and `free` the numbered wilds stay where they are), the rest dropped. `grid`: the board now. `from[column][row]`: the row this cell came from, below 0 = from above the board (-1 is the lowest new one) |
| `gates` | `at`, `spins` | The tumbling is over and 4 gates or more stand. `spins`: 10, 12 or 15 |
| `fight` | `winner` `night`/`flood`/`free` | The knights' fight decides the bonus |
| `enter` | `mode`, `spins` | The bonus opens |
| `more` | `at`, `add`, `left` | 3 gates or more at the end of a bonus spin: `add` 5 spins. Comes before `round` if both happen |
| `round` | `round`, `add`, `step`, `left`, `beaten` | Night Tournament: 3 beaten, the round is won. `step` is the new multiplier from the next spin on. `beaten`: how many already count for the next round. At most once a spin (no more than 2 challengers land per tournament spin) |
| `total` | `amt` | The bonus is over. `amt`: the whole round so far, the opening spin included |
| `end` | `amt` | Always the last event. `amt` = `payoutMultiplier` |

## The order

Ordinary spin: `reveal`, then as often as something pays `win` (`hurt` (`beaten`)) `tumble`, then `end`.
With a bonus: ... `gates`, `fight`, `enter`, for every spin `reveal`, the wins, `more`?, `round`?, and at the end `total`, `end`.
A buy: `reveal` with a quiet board that has exactly 4 gates in 4 different columns (nothing pays, no wild, no challenger), `gates`, `fight`, `enter`, ... In the three single buys the winner is the one that was bought.

## Samples

`publish/sample/<mode>.jsonl` (not packed) and `publish/sample/index.json`, which names every case: `[{"mode":"base","id":3,"pays":0,"what":"losing spin"}, ...]`. For the big files the same list is `publish/cases.json`.

## What always holds (the checker tests it for every round)

- `end.amt` = `payoutMultiplier` = the last `total` in the round (0 when nothing paid), at most 5,000,000.
- Every `win` can be worked out from the board before it: 8 or more with at most 2 wilds helping, so at least 6 real ones.
- Every `tumble.grid` follows from the board before it, `from`, and the winners that went.
- Challengers stand only on the first board of a spin. Sticky wilds (`flood`, `free`) never disappear.
- `left` counts down by one a spin and up only through `more` and `round`.
