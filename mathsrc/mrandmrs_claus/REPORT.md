# Mr. & Mrs. Claus - math v18 - report

Written 2026-12-13 06:02 by `build_report.py` from the files in this folder: every number below is read off the published lookup tables with integer arithmetic, or measured by replaying every book of every mode from its events with the book weighted by its lookup-table weight (what a player meets, not the raw simulated pool).

Set: base 300,000, bonus 100,000, christmas 100,000, extremebonus 100,000, miracle 100,000 books (700,000 in all). Game id `mrandmrs_claus`, 7 x 5, clusters of 5+, tumbles, max win 10,000x.

Owner's ask: *"add more to the gameplay with math also get rid of the santa tossing gifts"*. v17's source is lost, so v18 is written anew in the math-sdk (a port of the sibling game `broadway_5x5`) against v17's published books and strips; the source is in `X:/mathsrc/mrandmrs_claus/`.

## 1. Hard requirements - all confirmed on the files in this folder

| requirement | result | how it was checked |
|---|---|---|
| every mode's RTP inside 96.0% - 96.7%, aimed at 0.967 and trimmed just under, never over | PASS: base 96.69999961%, bonus 96.69999999%, christmas 96.69999999%, extremebonus 96.69999999%, miracle 96.69999999% | exact fractions of the lookup tables |
| modes within 0.5% of each other | PASS: spread 3.8e-09 | same |
| max win 10,000x (1,000,000 hundredths) reachable, more often than 1 in 10,000,000 | PASS: base 1 in 5,000,001, bonus 1 in 25,000, christmas 1 in 13,333, extremebonus 1 in 13,889, miracle 1 in 13,889 | lookup tables; 1,217 of the 1,217 books paying 10,000x end on a `wincap` event |
| no book over 512 KiB (524,288 bytes) | PASS: largest book, bytes: base 62,524, bonus 66,931, christmas 75,872, extremebonus 67,731, miracle 15,824 | `shrink_books.py` on every file, then `check_books.py` |
| no `santaToss`, no `wallDrop` of kind `toss` | PASS: 0 events; 0 of 700,000 books hold the text "toss" anywhere | every event of every book typed and counted; plain-text scan of every book line |
| no `together` | PASS: 0 events; 0 of 700,000 books hold the text "together" | same |
| Star Wild `W` present | PASS: `{"name":"W","wild":true}` in 576,953 of 700,000 books | same; every W checked for that exact shape |
| Light Up `step` present | PASS: 2,684,805 `lineMults` events carry an integer `step` 1-4, in 544,428 books | every one replayed: step = boards paid so far in the spin (cap 4), every value from that step's table |
| 3 Jolly Scatters = Snowed In, 10 spins | PASS: 118,000 Snowed In bonuses, all on exactly 3 `BS`, all 10 spins | the scatters counted on the board the trigger fired on, in every book |
| 4 = Christmas Morning, 12 spins; 5+ = 15 spins | PASS: 90,384 on 4 `BS` all 12 spins; 17,266 on 5+ `BS` all 15 spins | same |
| bought Snowed In shows exactly 3 | PASS: 100,000 of 100,000 bought books trigger on exactly 3 `BS` | same |
| The Blizzard 17 spins | PASS: 62,371 direct Blizzards (2+ Frost Scatters), all 17 spins. The upgraded Blizzard (1 Frost Scatter on a Jolly trigger, 43,629 books) keeps the Jolly trigger's 10 / 12 / 15 spins, as in v17 and on the rules page - see section 8 | same |
| no Light Up in The Blizzard | PASS: 0 cluster-drop events in 1,521,994 Blizzard free spins | same |
| Mrs. Claus's Touch always pays | PASS: 16,902 of 16,902 Touches are followed by a win of the `to` symbol holding a converted cell | every `clausTouch` replayed |
| a Touch never converts a Star Wild | PASS: 0 | same |
| every Christmas Miracle book pays | PASS: 100,000 of 100,000 | same |
| every book obeys every rule of the game | PASS: 0 of 700,000 books with a violation | `bookwalk.py` replays board, cell values, wins, drops, bursts, tumbles, triggers and totals from the events alone |
| payouts in 0.1x steps; sum of weights < 2^64; ids 0..n-1; book payout = table payout | PASS: weight sums 1.126e+15, 1.126e+15, 1.126e+15, 1.126e+15, 1.126e+15 | `verify_publish.py` (SDK RGS verification on these files) and `check_books.py --lut` |
| every mode wins more often than 1 in 50; base std >= 0.6 | PASS: hit rates 1 in 2.500, 1 in 1.000, 1 in 1.000, 1 in 1.000, 1 in 1.000; base std 12.193 | lookup tables |
| 100,000+ books per mode | PASS: 300,000, 100,000, 100,000, 100,000, 100,000 | |

## 2. Numbers for the rules page (weighted by the optimised base lookup table)

Per base-game spin (the base mode plays one base spin per round):

| event | odds per base spin | note |
|---|---|---|
| a winning spin (any payout) | 1 in 2.500 | hit rate |
| Mrs. Claus's Touch | 1 in 59.8 | always pays; mean win of a Touch spin 3.00x |
| Present Avalanche | 1 in 21,600 | mean 173x |
| a Star Wild on the board when the reels stop | 1 in 2.36 | 0.53 wilds per board on average |
| a Star Wild on the board at some point in the spin (tumbles included) | 1 in 2.07 | |
| a Star Wild in a winning cluster | 1 in 7.2 | 29.6% of all clusters paid hold one |
| Light Up step 1 (the first win of the spin) | 1 in 2.5 | mean win of such a spin 1.32x |
| Light Up reaches step 2 (two paying boards) | 1 in 20.0 | mean win of such a spin 6.66x |
| Light Up reaches step 3 | 1 in 87.5 | mean win of such a spin 20.06x |
| Light Up reaches step 4 (four or more paying boards) | 1 in 227 | mean win of such a spin 35.21x |
| Snowed In (3 Jolly Scatters) | 1 in 516 | mean 101.7x |
| Christmas Morning (4+ Jolly Scatters) | 1 in 1,609 | mean 255.9x |
| The Blizzard, either way | 1 in 3,270 | mean 284.5x |
| - direct (2 Frost Scatters, 17 spins) | 1 in 11,754 | mean 371.6x |
| - upgraded (1 Frost Scatter on a Jolly trigger, 10 / 12 / 15 spins) | 1 in 4,530 | mean 251.0x |
| any bonus | 1 in 349 | |
| a win of 100x or more | 1 in 564 | |
| a win of 1,000x or more | 1 in 150,204 | |
| the max win, 10,000x | 1 in 5,000,001 | |

Light Up - the values a Cluster Drop can leave on each cell of a paid cluster, by the spin's step (step = the number of boards that have paid so far in this spin; the fourth and every later one are step 4; it starts again with every spin, free spins included; not in The Blizzard):

| step | values | chance of each |
|---|---|---|
| 1 | x1.25, x1.5, x2 | 60% / 25% / 15% |
| 2 | x2, x3, x4 | 60% / 25% / 15% |
| 3 | x3, x5, x8 | 60% / 25% / 15% |
| 4+ | x5, x10, x20 | 60% / 25% / 15% |

Paytable (multiples of the total bet, per cluster, by cluster size; unchanged from v17):

| symbol | 5 | 6 | 7-8 | 9-11 | 12-15 | 16+ |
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

Per mode:

| mode | cost | RTP | hit rate | max win | max-win odds |
|---|---|---|---|---|---|
| base - base game | 1x | 96.70% (0.9669999961) | 1 in 2.500 | 10,000x | 1 in 5,000,001 |
| bonus - Snowed In (bought) | 100x | 96.70% (0.9669999999) | every round pays | 10,000x | 1 in 25,000 |
| christmas - Christmas Morning (bought) | 250x | 96.70% (0.9669999999) | every round pays | 10,000x | 1 in 13,333 |
| extremebonus - The Blizzard (bought) | 400x | 96.70% (0.9669999999) | every round pays | 10,000x | 1 in 13,889 |
| miracle - Christmas Miracle (bought) | 600x | 96.70% (0.9669999999) | every round pays | 10,000x | 1 in 13,889 |

## 3. Every mode: return, volatility, the SDK's limits

| mode | books | RTP (exact) | hit rate | std (x base bet) | max win | most-drawn book | wins 100x+ | 1,000x+ | 5,000x+ |
|---|---|---|---|---|---|---|---|---|---|
| base | 300,000 | 0.966999996095 | 1 in 2.500 | 12.193 | 1 in 5,000,001 | id 1 (0x), 1 in 165,000 | 1 in 564 | 1 in 150,204 | 1 in 4,768,761 |
| bonus | 100,000 | 0.966999999900 | 1 in 1.000 | 147.142 | 1 in 25,000 | id 31101 (0.5x), 1 in 949 | 1 in 3.9 | 1 in 4,102 | 1 in 22,930 |
| christmas | 100,000 | 0.966999999900 | 1 in 1.000 | 315.313 | 1 in 13,333 | id 33310 (24.4x), 1 in 1,049 | 1 in 2.0 | 1 in 31.7 | 1 in 12,195 |
| extremebonus | 100,000 | 0.966999999900 | 1 in 1.000 | 464.507 | 1 in 13,889 | id 32570 (265.4x), 1 in 804 | 1 in 1.1 | 1 in 9.0 | 1 in 3,999 |
| miracle | 100,000 | 0.966999999900 | 1 in 1.000 | 503.154 | 1 in 13,889 | id 4 (300x), 1 in 67,061 | 1 in 1.0 | 1 in 8.3 | 1 in 1,045 |

`verify_publish.py` = the SDK's `utils/rgs_verification.execute_all_tests` on the full path (every book read, its payout compared with the table's) plus the publish requirements with exact arithmetic. The SDK's statistics (rounded to 3 places by the SDK) against its 3-star limits:

| mode | rtp | prob5k | prob10k | etl40b | etl10k | cvar | std | m2m | hr_max | non_zero_hr |
|---|---|---|---|---|---|---|---|---|---|---|
| **3-star limit** | <= 0.967 | <= 0.01 | <= 0.005 | <= 0.9 | <= 0.8 | <= 800 | | | | |
| base | 0.967 | 0.0 | 0.0 | 0.551 | 0.002 | 281.238 | 12.193 | 0 | 5000000.829 | 2.5 |
| bonus | 0.967 | 0.0 | 0.0 | 0.434 | 0.4 | 13.538 | 147.142 | 2.538 | 25000.0 | 1 |
| christmas | 0.967 | 0.0 | 0.0 | 0.75 | 0.75 | 11.959 | 315.313 | 2.452 | 13333.333 | 1 |
| extremebonus | 0.967 | 0.0 | 0.0 | 0 | 0.72 | 11.885 | 464.507 | 1.688 | 13888.889 | 1 |
| miracle | 0.967 | 0.0 | 0.0 | 0 | 0.72 | 12.005 | 503.154 | 1.612 | 13888.889 | 1 |

Every mode is inside every 3-star limit.

```
Exact (integer arithmetic on the tables):
  base          rtp 0.966999996095  hit rate 1 in 2.500  std 12.19x  max win 1 in 5,000,001  most-drawn book id 1 (1 in 165,000)  books 300,000  weight sum 1.126e+15
  bonus         rtp 0.966999999900  hit rate 1 in 1.000  std 147.14x  max win 1 in 25,000  most-drawn book id 31101 (1 in 949)  books 100,000  weight sum 1.126e+15
  christmas     rtp 0.966999999900  hit rate 1 in 1.000  std 315.31x  max win 1 in 13,333  most-drawn book id 33310 (1 in 1,049)  books 100,000  weight sum 1.126e+15
  extremebonus  rtp 0.966999999900  hit rate 1 in 1.000  std 464.51x  max win 1 in 13,889  most-drawn book id 32570 (1 in 804)  books 100,000  weight sum 1.126e+15
  miracle       rtp 0.966999999900  hit rate 1 in 1.000  std 503.15x  max win 1 in 13,889  most-drawn book id 4 (1 in 67,061)  books 100,000  weight sum 1.126e+15
  mode RTP spread 3.81e-09

ALL PUBLISH REQUIREMENTS MET
```

## 4. Base game (weighted by the base lookup table)

The targets were set before the run (`game_optimization.py`): RTP 0.967 in every mode, base hit rate 1 in 2.5, max win 10,000x, and the odds and return of each part below (v17's, but for the Touch). Asked against measured:

| part of the return | asked (odds, RTP) | odds | RTP | mean win | books |
|---|---|---|---|---|---|
| losing spins |  | 1 in 1.67 | 0.0000 | 0.00x | 99,000 |
| winning spins without a feature | the rest of a 1 in 2.5 hit rate and of 0.967 | 1 in 2.63 | 0.4660 | 1.22x | 156,750 |
| Mrs. Claus's Touch (spins with no bonus) | 1 in 60.0, 0.05 | 1 in 60.00 | 0.0500 | 3.00x | 12,000 |
| Snowed In | 1 in 516, 0.197 | 1 in 516 | 0.1970 | 101.66x | 18,000 |
| Christmas Morning | 1 in 1,610, 0.157 | 1 in 1,610 | 0.1570 | 252.77x | 7,500 |
| The Blizzard | 1 in 3,270, 0.087 | 1 in 3,270 | 0.0870 | 284.53x | 6,000 |
| Present Avalanche | 1 in 21,600, 0.008 | 1 in 21,600 | 0.0080 | 172.80x | 600 |
| max win | 1 in 5,000,000, 0.002 | 1 in 5,066,668 | 0.0020 | 10,000.00x | 150 |

- Hit rate 1 in 2.500; std 12.193; most-drawn book 1 in 165,000 (a 0x book; 99,000 books share that payout).
- Mrs. Claus's Touch: 1 in 59.8 base spins (1 in 60.0 on a spin with no bonus; the rest on triggering spins). It pays 100% of the time. Mean win of a Touch spin 3.00x; those spins return 0.0501 of the bet = 5.2% of the base game's return.
- Light Up: a base spin reaches step 1 1 in 2.5 (mean spin win 1.32x); 2+ 1 in 20.0 (mean spin win 6.66x); 3+ 1 in 87.5 (mean spin win 20.06x); 4+ 1 in 227 (mean spin win 35.21x).
- Star Wild: on the first board of 1 in 2.36 base spins (0.53 per board), in a winning cluster 1 in 7.2 base spins, in 29.6% of all clusters paid; one wild shared by two clusters of different symbols 1 in 131 rounds.
- Present Multis: 1.110 on a base spin's first board, 1.278 burst per base spin; a base-game Multi of 1,000x 1 in 2,779 rounds.
- Wins of 100x or more 1 in 564; 1,000x or more 1 in 150,204; 5,000x or more 1 in 4,768,761.
- Bonus entries: Snowed In 1 in 516, Christmas Morning 1 in 1,609, The Blizzard 1 in 3,270 (direct 1 in 11,754, upgraded 1 in 4,530), Present Avalanche 1 in 21,600.

How the optimiser weighs each part's own books (it brings each part's simulated mean down to the asked one mostly by thinning the top):

| part | mean as simulated | mean by the table | median / 90% / 99% by the table | 500x+ simulated -> table | 1,000x+ simulated -> table | 1,000x+ per base spin |
|---|---|---|---|---|---|---|
| Snowed In | 130.97x | 101.66x | 94.1x / 142.1x / 329.2x | 2.27% -> 0.27% | 0.47% -> 0.029% | 1 in 1,789,522 |
| Christmas Morning | 343.70x | 252.77x | 226.4x / 371.1x / 811.3x | 17.91% -> 5.63% | 3.21% -> 0.437% | 1 in 368,792 |
| The Blizzard | 396.05x | 284.53x | 264.4x / 489.4x / 997.7x | 26.78% -> 9.37% | 8.17% -> 0.996% | 1 in 328,412 |
| Present Avalanche | 246.36x | 172.80x | 139.2x / 326.1x / 702.6x | 11.67% -> 3.72% | 1.50% -> 0.120% | 1 in 18,019,254 |
| Mrs. Claus's Touch (spins with no bonus) | 5.13x | 3.00x | 0.8x / 8.2x / 28.1x | 0.04% -> 0.00% | 0.02% -> 0.000% | 1 in 27,781,502 |
| winning spins without a feature | 4.44x | 1.22x | 0.4x / 1.6x / 19.4x | 0.02% -> 0.00% | 0.01% -> 0.000% | 1 in 18,717,439 |

So a 1,000x+ win comes 1 in 150,204 base spins here (v17's published table: 1 in 64,995; the 140,000-book rehearsal of this same setup: 1 in 58,034) and a 100x+ win 1 in 564 (v17: 1 in 476). This part is the optimiser's draw: it is random per run and nothing in the setup asks for a top-end shape inside the bonuses. See section 8.

## 5. The bonuses

| where | bonus | odds | mean round win | spins awarded | spins played | a retrigger | retriggers per bonus |
|---|---|---|---|---|---|---|---|
| base | Snowed In | 1 in 516 | 101.7x | 10.00 | 10.02 | 1 in 259 bonuses | 0.0039 |
| base | Christmas Morning | 1 in 1,609 | 255.9x | 12.39 | 12.40 | 1 in 356 bonuses | 0.0028 |
| base | The Blizzard, direct | 1 in 11,754 | 371.6x | 17.00 | 17.04 | 1 in 132 bonuses | 0.0076 |
| base | The Blizzard, upgraded | 1 in 4,530 | 251.0x | 10.61 | 10.63 | 1 in 281 bonuses | 0.0036 |
| bonus | Snowed In | 1 in 1.00 | 96.7x | 10.00 | 10.02 | 1 in 218 bonuses | 0.0046 |
| christmas | Christmas Morning | 1 in 1.00 | 241.7x | 12.35 | 12.37 | 1 in 241 bonuses | 0.0042 |
| extremebonus | The Blizzard, direct | 1 in 1.60 | 490.7x | 17.00 | 17.03 | 1 in 160 bonuses | 0.0063 |
| extremebonus | The Blizzard, upgraded | 1 in 2.66 | 214.6x | 10.52 | 10.53 | 1 in 380 bonuses | 0.0026 |

Spins awarded: 3 Jolly Scatters 10, 4 12, 5+ 15; a direct Blizzard 17; in a bonus 3 / 4 / 5+ Jolly Scatters add 5 / 7 / 10. The trigger boards as played, over every book of every mode (bonus, Jolly Scatters, Frost Scatters, spins -> books):

| bonus | Jolly Scatters | Frost Scatters | spins awarded | books |
|---|---|---|---|---|
| Christmas Morning | 4 | 0 | 12 | 90,384 |
| Christmas Morning | 5 | 0 | 15 | 17,136 |
| Christmas Morning | 6 | 0 | 15 | 130 |
| The Blizzard, direct | 0 | 2 | 17 | 33,390 |
| The Blizzard, direct | 0 | 3 | 17 | 692 |
| The Blizzard, direct | 1 | 2 | 17 | 17,305 |
| The Blizzard, direct | 1 | 3 | 17 | 253 |
| The Blizzard, direct | 2 | 2 | 17 | 9,754 |
| The Blizzard, direct | 2 | 3 | 17 | 68 |
| The Blizzard, direct | 3 | 2 | 17 | 798 |
| The Blizzard, direct | 3 | 3 | 17 | 3 |
| The Blizzard, direct | 4 | 2 | 17 | 107 |
| The Blizzard, direct | 5 | 2 | 17 | 1 |
| The Blizzard, upgraded | 3 | 1 | 10 | 31,724 |
| The Blizzard, upgraded | 4 | 1 | 12 | 11,685 |
| The Blizzard, upgraded | 5 | 1 | 15 | 215 |
| The Blizzard, upgraded | 6 | 1 | 15 | 5 |
| Snowed In | 3 | 0 | 10 | 118,000 |

The bought Blizzard is direct 62.4% / upgraded 37.6% of buys by the table (simulated 60 / 40). The bought Christmas Morning starts on 12 spins 83.9% of its books (simulated 85 / 15).

Light Up inside the bonuses - a free spin reaches step:

| mode | step 1 | step 2 | step 3 | step 4 |
|---|---|---|---|---|
| bonus | 1 in 2.0 | 1 in 7.0 | 1 in 27.6 | 1 in 104 |
| christmas | 1 in 2.1 | 1 in 7.9 | 1 in 38.0 | 1 in 170 |
| extremebonus | 1 in 1.8 | 1 in 5.9 | 1 in 23.0 | 1 in 101 |  (paying boards; The Blizzard has no Cluster Drops, its cells grow by ice)

Present Multi value tables - final, and unchanged from v17 (its measured shares). The share of each value among the Multis that burst, weighted by the tables:

- **base game and Christmas Miracle** - configured: x1.25 47.76%, x1.5 27.87%, x2 15.09%, x3 5.89%, x5 2.10%, x10 0.76%, x20 0.28%, x50 0.13%, x100 0.05%, x250 0.02%, x500 0.02%, x1000 0.03%
  - as played in `base`: x1.25 47.69%, x1.5 27.97%, x2 15.19%, x3 5.83%, x5 2.06%, x10 0.75%, x20 0.27%, x50 0.13%, x100 0.05%, x250 0.02%, x500 0.02%, x1000 0.03%
- **Snowed In** - configured: x1.25 28.91%, x1.5 23.80%, x2 20.80%, x3 14.00%, x5 7.40%, x10 3.00%, x20 1.30%, x50 0.50%, x100 0.20%, x250 0.06%, x500 0.01%, x1000 0.01%
  - as played in `bonus`: x1.25 29.48%, x1.5 24.03%, x2 20.95%, x3 13.70%, x5 7.14%, x10 2.74%, x20 1.17%, x50 0.49%, x100 0.21%, x250 0.06%, x500 0.01%, x1000 0.02%
- **Christmas Morning** - configured: x5 65.29%, x10 24.20%, x20 7.80%, x50 1.90%, x100 0.60%, x250 0.14%, x500 0.04%, x1000 0.04%
  - as played in `christmas`: x5 66.57%, x10 23.54%, x20 7.25%, x50 1.80%, x100 0.61%, x250 0.15%, x500 0.03%, x1000 0.04%
- **The Blizzard** - configured: x20 88.36%, x50 9.50%, x100 1.70%, x250 0.30%, x500 0.08%, x1000 0.07%
  - as played in `extremebonus`: x20 89.62%, x50 8.60%, x100 1.44%, x250 0.20%, x500 0.07%, x1000 0.07%

- Present Avalanche (every cell but a scatter becomes a Multi): x2 30%, x5 30%, x10 25%, x20 12%, x50 3%.
- Christmas Morning's opened presents: 5 cells 37%, 6 cells 31%, 7 cells 20%, 8 cells 12%; values x5 50%, x10 30%, x20 12%, x50 6%, x100 2%.
- The Blizzard: a frozen cell under a winning cluster grows by 5 before the cluster is paid. Christmas Miracle: every cell starts at x150.

## 6. What changed from v17, and why

| | v17 (published) | v18 | why |
|---|---|---|---|
| Santa's Toss, Together | in | removed: no such event in any book | the owner's ask |
| Star Wild `W` | - | on every strip, 120 stops each: base (BR0) 2 per reel; base with Frost Scatters (BRE) 2 per reel; Christmas Miracle (BRM) 2 per reel; Snowed In (FR0) 2 per reel; Christmas Morning (FRX) 1 per reel; The Blizzard (FRE) 1 per reel | "add more to the gameplay". 3 per reel on the free strips (the starting suggestion) put the three free-spin buys' simulated pools at 1.74-1.95x of what a buy returns; with these counts the pools average 1.34 / 1.43 / 1.38 / 1.42x (Snowed In / Christmas Morning / The Blizzard / Christmas Miracle; asked: 1.15-1.5x) |
| Light Up | every Cluster Drop from one table | step tables 1.25/1.5/2, 2/3/4, 3/5/8, 5/10/20 (60/25/15), the brief's starting values, kept | new feature; with the wild counts above the pools sit inside the asked band, so the tables did not need trimming |
| Mrs. Claus's Touch | 1 base spin in 30, paid a third of the time, 0.021 of the return | always pays, 1 in 59.8 base spins, 0.050 of the return | the brief: always pays, about 1 in 60. It is a criteria of its own in the base mode, so the lookup table sets its odds |
| Snowed In / Christmas Morning share of the base return | 0.2305 / 0.1249 at 1 in 516 / 1 in 1,610 | 0.1970 / 0.1570 at 1 in 516 / 1 in 1,609 | same odds, same sum; 0.03 moved to Christmas Morning so each asks about the same fraction of its own pool's mean (wilds and Light Up lifted Christmas Morning's pool more) |
| The Blizzard from the base game | upgraded 1 in 4,672, direct 1 in 10,886 | upgraded 1 in 4,530, direct 1 in 11,754 | one criteria at v17's combined odds and return (1 in 3,270, 0.087); the split is the table's |
| Present Avalanche | 1 in 21,600, 0.008 | 1 in 21,600, 0.0080 | kept |
| winning spins without a feature | 0.517 of the return | 0.4660 | gives up the Touch's share; the win bands above 5x are asked at v17's frequencies |
| Christmas Miracle's lookup table | the optimiser's: its most-drawn board 1 buy in 42, half of all buys paid 301x-303x; the optimiser on v18's pool: 1 buy in 45 | weighted per book by a closed form (`tilt_lut.py`): most-drawn book 1 in 67,061 | a quarter of the Miracle pool pays exactly 300x and the optimiser, which weights payout values, piled ~2% of all buys on each of a handful of single books beside it. Same RTP, same max-win odds. See section 8 |
| max-win odds of each mode | base 1 in 5,000,000; buys 1 in 25,000 / 13,333 / 13,889 / 13,889 | base 1 in 5,000,001; buys 1 in 25,000 / 13,333 / 13,889 / 13,889 | kept (asked as a share of the return: base 0.002, buys 0.004 / 0.003 / 0.0018 / 0.0012) |
| book counts | 60,000 / 12,000 x 4 | 300,000 / 100,000 x 4 | Stake asks for 100,000+ per mode |
| everything else (paytable, Multi values, burst, cells, triggers, spin counts, costs, ice, x150, Avalanche values, opened presents, event shapes) | | as v17 | |

v17's published tables measured the same way, for comparison: base hit rate 1 in 2.50, std 13.50, wins 100x+ 1 in 476, 1,000x+ 1 in 64,995; std of the buys 107 / 297 / 484 / 593.

## 7. Constants for the info page

- **Costs:** base 1x; Snowed In 100x; Christmas Morning 250x; The Blizzard 400x; Christmas Miracle 600x. RTP 96.70% and max win 10,000x in every mode.
- **Paytable and Light Up tables:** section 2.
- **Spin counts:** 3 Jolly Scatters 10 (Snowed In), 4 12 and 5+ 15 (Christmas Morning); 2 Frost Scatters 17 (The Blizzard); 1 Frost Scatter on a Jolly trigger: The Blizzard with that trigger's 10 / 12 / 15; in a bonus 3 / 4 / 5+ Jolly Scatters add 5 / 7 / 10. The bought Snowed In always lands exactly 3.
- **Star Wild:** stands for any of the 10 paying symbols; not for the Present Multi or a scatter. A cluster needs at least one paying symbol (wilds alone pay nothing and stay). A wild counts toward the cluster's size, and two groups of one symbol joined by a wild are one cluster. One wild can be part of clusters of two different symbols at once: both pay in full, the wild leaves once and gets one Cluster Drop. A Touch never converts it. A Multi's burst removes it like any symbol. On the strips it never sits next to a scatter, a Multi or another wild.
- **Mrs. Claus's Touch:** after the reels stop on a base-game spin, every copy of one card symbol (A, K, Q, J, 10) becomes one high symbol, and it always makes a win: only pairs whose change makes a paying cluster of the high symbol holding a changed cell can be chosen (each weighted by how many copies of the card are on the board x the high symbol's weight: Snowman 3, Christmas Tree 4, Reindeer 7, Gingerbread Man 10, Stuffed Stocking 12). 1 in 59.8 base spins. Base-game spins only, the triggering spin of a bonus (bought or not) included; never in Christmas Miracle, never in free spins. On a triggering spin the roll is 1 in 57.
- **Light Up:** the step is the number of boards that have paid so far in the spin; Cluster Drops are drawn from that step's table; the event carries the integer `step`. A base spin reaches step 2 1 in 20.0, step 3 1 in 87.5, step 4 1 in 227.
- **Odds for the page:** Snowed In 1 in 516; Christmas Morning 1 in 1,609; The Blizzard 1 in 3,270; Present Avalanche 1 in 21,600; Mrs. Claus's Touch 1 in 59.8; hit rate 1 in 2.50.

## 8. Proof lists, and what is not verified

Events of every book of every mode, by type (unweighted counts):

| event | base | bonus | christmas | extremebonus | miracle | all |
|---|---|---|---|---|---|---|
| `booster` | 519,137 | 892,827 | 731,415 | 558,807 | 67,132 | 2,769,318 |
| `clausTouch` | 12,477 | 1,514 | 1,440 | 1,471 | 0 | 16,902 |
| `enterBonus` | 31,650 | 100,000 | 100,000 | 100,000 | 0 | 331,650 |
| `extremeTrigger` | 6,000 | 0 | 0 | 100,000 | 0 | 106,000 |
| `finalWin` | 300,000 | 100,000 | 100,000 | 100,000 | 100,000 | 700,000 |
| `freeSpinEnd` | 31,650 | 100,000 | 100,000 | 100,000 | 0 | 331,650 |
| `freeSpinRetrigger` | 177 | 576 | 526 | 622 | 0 | 1,901 |
| `freeSpinTrigger` | 31,650 | 100,000 | 100,000 | 100,000 | 0 | 331,650 |
| `iceGrow` | 35,425 | 0 | 0 | 725,061 | 0 | 760,486 |
| `lineMults` | 528,022 | 903,249 | 1,143,242 | 66,255 | 251,687 | 2,892,455 |
| `reveal` | 650,314 | 1,102,253 | 1,349,105 | 1,546,340 | 100,000 | 4,748,012 |
| `setTotalWin` | 650,314 | 1,102,253 | 1,349,105 | 1,546,340 | 100,000 | 4,748,012 |
| `setWin` | 383,196 | 623,834 | 746,914 | 866,741 | 99,472 | 2,720,157 |
| `tumbleBoard` | 871,795 | 1,417,611 | 1,447,922 | 1,570,717 | 172,416 | 5,480,461 |
| `updateFreeSpin` | 350,314 | 1,002,253 | 1,249,105 | 1,446,340 | 0 | 4,048,012 |
| `updateTumbleWin` | 582,167 | 903,349 | 1,043,458 | 1,247,486 | 152,215 | 3,928,675 |
| `wallDrop:cover` | 600 | 0 | 0 | 0 | 0 | 600 |
| `winInfo` | 582,167 | 903,349 | 1,043,458 | 1,247,486 | 152,215 | 3,928,675 |
| `wincap` | 152 | 100 | 216 | 221 | 528 | 1,217 |

No `together`, no `santaToss`, no `wallDrop:toss` row exists. Per mode:

- `base`: books holding the text "santaToss": 0; books holding the text "toss": 0; books holding the text "together": 0; books holding a W symbol: 208,004; books holding a lineMults "step": 197,504; books: 300,000; books with a rule violation: 0; toss events: 0; together events: 0; W converted by a Touch: 0; Touches: 12,477; Touches that pay: 12,477; books paying the max win: 152; max-win books that end on a wincap event: 152; wincap events in books paying less: 0; Light Up (step) events: 520,372; Light Up events in The Blizzard: 0; Blizzard free spins: 75,654
- `bonus`: books holding the text "santaToss": 0; books holding the text "toss": 0; books holding the text "together": 0; books holding a W symbol: 99,995; books holding a lineMults "step": 99,995; books: 100,000; books with a rule violation: 0; toss events: 0; together events: 0; W converted by a Touch: 0; Touches: 1,514; Touches that pay: 1,514; books paying the max win: 100; max-win books that end on a wincap event: 100; wincap events in books paying less: 0; Light Up (step) events: 903,249; Light Up events in The Blizzard: 0; Blizzard free spins: 0; bought Snowed In not on exactly 3 BS: 0
- `christmas`: books holding the text "santaToss": 0; books holding the text "toss": 0; books holding the text "together": 0; books holding a W symbol: 99,882; books holding a lineMults "step": 99,996; books: 100,000; books with a rule violation: 0; toss events: 0; together events: 0; W converted by a Touch: 0; Touches: 1,440; Touches that pay: 1,440; books paying the max win: 216; max-win books that end on a wincap event: 216; wincap events in books paying less: 0; Light Up (step) events: 1,043,242; Light Up events in The Blizzard: 0; Blizzard free spins: 0; bought Christmas Morning with fewer than 4 BS: 0
- `extremebonus`: books holding the text "santaToss": 0; books holding the text "toss": 0; books holding the text "together": 0; books holding a W symbol: 99,814; books holding a lineMults "step": 47,068; books: 100,000; books with a rule violation: 0; toss events: 0; together events: 0; W converted by a Touch: 0; Touches: 1,471; Touches that pay: 1,471; books paying the max win: 221; max-win books that end on a wincap event: 221; wincap events in books paying less: 0; Light Up (step) events: 66,255; Light Up events in The Blizzard: 0; Blizzard free spins: 1,446,340; bought Blizzard that is no Blizzard: 0
- `miracle`: books holding the text "santaToss": 0; books holding the text "toss": 0; books holding the text "together": 0; books holding a W symbol: 69,258; books holding a lineMults "step": 99,865; books: 100,000; books with a rule violation: 0; toss events: 0; together events: 0; W converted by a Touch: 0; Touches: 0; Touches that pay: 0; books paying the max win: 528; max-win books that end on a wincap event: 528; wincap events in books paying less: 0; Light Up (step) events: 151,687; Light Up events in The Blizzard: 0; Blizzard free spins: 0; Miracle books: 100,000; Miracle books that pay nothing: 0

Event shapes against v17's published books (`shape_diff.py`: per event type every key path, value type, enum value and event-order pair; allowed differences are the W symbol, the `step` field and the two removed events): TOTAL shape differences: 0.

```
only in ref: ['together', 'wallDrop:toss']   only in new: []
bigrams only in new: none
bigrams only in ref: clausTouch>booster (102), clausTouch>setTotalWin (28), clausTouch>wallDrop:toss (56), reveal>wallDrop:toss (383), together>booster (31), together>winInfo (25), wallDrop:toss>boost
only in ref: ['together', 'wallDrop:toss']   only in new: []
bigrams only in new: none
bigrams only in ref: clausTouch>booster (93), clausTouch>setTotalWin (73), clausTouch>wallDrop:toss (48), reveal>wallDrop:toss (383), together>booster (24), together>winInfo (24), wallDrop:toss>booste
only in ref: ['together', 'wallDrop:toss']   only in new: []
bigrams only in new: none
bigrams only in ref: clausTouch>booster (116), clausTouch>setTotalWin (89), clausTouch>wallDrop:toss (37), reveal>wallDrop:toss (380), together>booster (22), together>winInfo (15), wallDrop:toss>boost
only in ref: ['together', 'wallDrop:toss']   only in new: []
bigrams only in new: none
bigrams only in ref: clausTouch>booster (177), clausTouch>setTotalWin (38), clausTouch>wallDrop:toss (34), reveal>wallDrop:toss (376), together>booster (20), together>winInfo (14), wallDrop:toss>boost
```

Files checked (`check_books.py --lut`, the publisher's rules: strict JSON, no blank line, ids 0..n-1, every table id in the books, no book over 512 KiB):

- `base`: OK - this file will publish; largest book 69,632 -> 62,524 bytes after `shrink_books.py`; id / payout sequence preserved.
- `bonus`: OK - this file will publish; largest book 73,695 -> 66,931 bytes after `shrink_books.py`; id / payout sequence preserved.
- `christmas`: OK - this file will publish; largest book 85,613 -> 75,872 bytes after `shrink_books.py`; id / payout sequence preserved.
- `extremebonus`: OK - this file will publish; largest book 75,872 -> 67,731 bytes after `shrink_books.py`; id / payout sequence preserved.
- `miracle`: OK - this file will publish; largest book 19,056 -> 15,824 bytes after `shrink_books.py`; id / payout sequence preserved.


`shrink_books.py --check` (the shrunk file against the unshrunk one, book by book) was not run on this set to save an hour of machine time; it was run on the 140,000-book rehearsal set made with the same code (all five modes: ids, payouts, event order and win values match). On this set every shrunk book is replayed by `bookwalk.py` (each win's cells, size, multiplier and amount, every total) and its payout compared with the lookup table by `verify_publish.py`. The unshrunk books are kept in `library/books_orig/`.

`finish_luts.py`:

```
base: 122 books show a base-game wall of 1000x+; 0 capped; such a round comes 1 in 2,779 -> 1 in 2,779, the most-drawn such board 1 in 165,000
base: rtp 0.966999996095 -> 0.966999996095; largest payout-share drift 0.0e+00
bonus: rtp 0.966999999979 -> 0.966999999900 (+92102 weight on the lowest payout); largest payout-share drift 8.2e-11
  wrote lookUpTable_bonus_0.csv
christmas: rtp 0.966999999977 -> 0.966999999900 (+90021 weight on the lowest payout); largest payout-share drift 8.0e-11
  wrote lookUpTable_christmas_0.csv
extremebonus: rtp 0.966999999982 -> 0.966999999900 (+95859 weight on the lowest payout); largest payout-share drift 8.5e-11
  wrote lookUpTable_extremebonus_0.csv
miracle: rtp 0.966999999991 -> 0.966999999900 (+219397 weight on the lowest payout); largest payout-share drift 1.2e-10
  wrote lookUpTable_miracle_0.csv
```

`tilt_lut.py` (Christmas Miracle):

```
miracle: 100,000 books (528 at the max win, together 1 in 13,889); the others average 822.31x as simulated, asked 579.52x: w ~ payout^-0.674848
  rtp 0.966999999991; most-drawn book id 4 (300x) 1 in 67,062 (the table it replaces: 1 in 45); weight sum 1125899906852845
  wrote W:\math-sdk\games\mrandmrs_claus\library\publish_files\lookUpTable_miracle_0.csv
miracle: 100,000 books (528 at the max win, together 1 in 13,889); the others average 822.31x as simulated, asked 579.52x: w ~ payout^-0.674848
  rtp 0.966999999991; most-drawn book id 4 (300x) 1 in 67,062 (the table it replaces: 1 in 67,062); weight sum 1125899906852845
```

**Not verified, or to decide:**

- Nothing was uploaded: the Studio's own math validator and the publisher have not seen these files. The checks above are the SDK's `rgs_verification` (the version in this checkout) and the local tools.
- Christmas Miracle's table is hand-made (closed form per book), not the Rust optimiser's. Stake accepts hand-made weights; the optimiser's own Miracle table is kept in the source run's logs, and deleting the `tilt_lut.py` step puts it back (RTP and max-win odds are the same either way).
- "The Blizzard: 17 spins" is the direct Blizzard (2 Frost Scatters). The upgraded Blizzard (1 Frost Scatter on a Jolly trigger) keeps the Jolly trigger's 10 / 12 / 15 spins, as v17's books did and as the client's rules page already says ("its own 10, 12 or 15 spins"). From the base game 72% of Blizzards are upgraded.
- A Star Wild shared by two clusters of different symbols pays in both (the SDK's cluster rule). The client must list it once when removing symbols; it gets one Cluster Drop.
- The bought free-spin modes' tables are weighted by payout value, as v17's were, so their most-drawn books are single-payout books (1 in 949 / 1,049 / 804 buys: far under 1%).
- The optimiser is random per run: a re-optimisation gives the same targets but other weights; every check above was run on the files in this folder after the last optimisation.
- Top end of the base game: 1,000x+ wins come 1 in 150,204 base spins against v17's 1 in 64,995 (section 4: the optimiser thins the top of each natural bonus). RTP, hit rate, every feature's odds and the max-win odds are as asked. If the owner wants v17's top end back, re-optimise `base` alone (`opt_modes.py base`, ~20 minutes on 2 threads, then the finishing steps for that mode) or give the three bonus criteria a per-book table like Christmas Miracle's; neither was done.
- The pilot set in `X:/math_pilot` was built before tuning (3 wilds per reel on the free strips, a Touch 1 spin in 28): for wiring only, its numbers are not these.

## 9. Files

| file | bytes | sha256 |
|---|---|---|
| `books_base.jsonl.zst` | 208,311,287 | `6ed5d0647a6821ad2179f56ca33f36cea69fd573153d72a2f1b28dd9255ca6e0` |
| `books_bonus.jsonl.zst` | 348,308,837 | `bbe426d70bc14f520149dd45c06af9433778a241e05781f305340161bac498c8` |
| `books_christmas.jsonl.zst` | 389,220,987 | `aa80e75c9425fbe7eb2729bd832416fceecbde8a9ba2c62aa75058baa946f431` |
| `books_extremebonus.jsonl.zst` | 366,090,014 | `f16fd216ea8c14a02c8083689941cbfa3c3f422a8a293e8d0a4f3586a91d7c1c` |
| `books_miracle.jsonl.zst` | 38,139,149 | `1738b88e15a6d8e90323c82a81cfc054ec96ec1ba375035263aa3be04138070c` |
| `index.json` | 955 | `7ef13059002951648a9b287e607a0bc8081557b044da26d0d137b5e3f462ff76` |
| `lookUpTable_base_0.csv` | 6,162,471 | `cf3c2f0c36ce4c80f85f6042918698e3885c4f495731e67a5f28c6349d41fbce` |
| `lookUpTable_bonus_0.csv` | 2,262,218 | `4a9e8ac990901ca58fccbcefc3a153555e4fd075be820facab083f3118fce357` |
| `lookUpTable_christmas_0.csv` | 2,304,252 | `bc69b2e2c361e4666bc0c963a3badaa6f1ab6aeee9662eb5527b5c0ed0bc8c84` |
| `lookUpTable_extremebonus_0.csv` | 2,272,362 | `824283cd0c4de4f485839bcd63cd949cbfd47c43ec9d6a94e0f84ee6faf8f02c` |
| `lookUpTable_miracle_0.csv` | 2,366,808 | `5444cdda0b7b442b066b4b8043533fa3a1f27b6b42ebaa532b31b848cc8120cd` |
| `strips.js` | 26,193 | `8bb373b26ec40c0a693620c57169b11a154f757d016b052b37679ff122d56259` |

`strips.js`: the client's `STRIP_SETS` (BR0, BRE, BRM, FR0, FRX, FRE) from the reel CSVs these books were simulated on. Source, reels and the commands used: `X:/mathsrc/mrandmrs_claus/` (`readme.md`).

