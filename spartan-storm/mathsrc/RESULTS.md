# SPARTAN STORM: the payouts (version A, CALM)

| | |
|---|---|
| The whole game pays back (RTP) | **96.50%** |
| You win something | **every 3.5 spins** |
| You win 100x or more | **every 882 spins** |
| A bonus comes | **every 191 spins** |
| A typical bonus pays | **34x (half pay more, half pay less)** |
| The average bonus pays | **91x (rare big ones pull it up)** |
| Boost, 3 bets a spin | **a bonus every 38 spins, RTP 96.50%** |
| A challenger lands / is beaten | **every 12 spins / every 60 spins** |
| Top win, 50,000x | **1 in 8.0 million spins, with the boost 1 in 1.8 million** |
| 100 bets last a typical player | **about 250 spins** |

| Buy | Price | RTP | A typical one pays | The average | 50,000x |
|---|---|---|---|---|---|
| Random fight | **90x** | 96.50% | 33x | 87x | 1 in 55,000 |
| Night Tournament | **60x** | 96.50% | 32x | 58x | 1 in 5.0 million |
| Flooded Arena | **120x** | 96.50% | 40x | 116x | 1 in 2.5 million |
| Fight for Freedom | **240x** | 96.50% | 30x | 232x | 1 in 5,500 |

RTP, wins and 50,000x rates in these two tables are worked out from the files in `publish/`. How often bonuses and challengers come, and how long 100 bets last, are counted in the simulator.

# The full count

This part is the simulator alone, before the weight tables bring every mode to exactly 96.50%. "±" is one standard error; the true value is within twice that about 95 times in 100.

## The whole game

|  | A, CALM |
|---|---|
| **RTP, added up from its parts** | **96.50%** ± 0.03 |
| RTP, counted directly | 96.63% ± 0.11 |
| Spins played (1x a spin) | 1.00 billion |
| Any win | 1 in 3.48 spins |
| Tumbles a spin, on average | 0.39 |
| Tumbles in a winning spin | 1.37 |
| Challenger lands | 1 in 12.0 |
| Challenger beaten | 1 in 59.7 spins (20% of those that land) |
| His wild then joins a win | 58% |
| A bonus starts | 1 in 190.9 |
| A bonus pays, on average | 90.9x |
| A typical bonus pays (half pay more, half less) | 34.5x |
| ... the weak quarter stays under / the good quarter is over | 16.2x / 83.2x |
| ... started by 5 gates / 6 or more | 11.3% / 1.3% |
| 3 gates (one short) | 1 in 36.0 |
| Night Tournament | 1 in 273, pays 60.8x |
| Flooded Arena | 1 in 953, pays 120.0x |
| Fight for Freedom | 1 in 1,912, pays 243.0x |
| Spread (standard deviation, in bets) | 34.3 |
| ... leaving out wins of 5,000x and more | 14.9 |
| Biggest win seen | 50,000x |
| The 50,000x cap, from the bonus runs | 1 in 9.6 million |
| ... its share of the RTP | 0.52 points |
| The 50,000x cap, counted directly | 1 in 9.2 million (109 times) |
| 100 bets last (typical player, 1 a spin) | 248 spins |
| ... unlucky quarter / lucky quarter | 186 / 506 |

## Where the money comes back (points of RTP)

|  | A, CALM |
|---|---|
| Ordinary wins | 42.26 |
| Ordinary spins, wins with a beaten challenger's wild | 6.77 |
| Night Tournament | 22.30 |
| Flooded Arena | 12.59 |
| Fight for Freedom | 12.71 |

Split by the size of the win:

|  | A, CALM |
|---|---|
| under 10x | 42.88 |
| 10x to 100x | 18.94 |
| 100x to 1,000x | 24.55 |
| 1,000x to 5,000x | 5.95 |
| 5,000x and more | 4.31 |

## How often big wins come (1x spins)

| at least | A, CALM |
|---|---|
| 1x | 1 in 6.7 |
| 5x | 1 in 55.6 |
| 10x | 1 in 127.7 |
| 20x | 1 in 227 |
| 50x | 1 in 465 |
| 100x | 1 in 881 |
| 500x | 1 in 9,899 |
| 1,000x | 1 in 28,465 |
| 5,000x | 1 in 304,971 |
| 10,000x | 1 in 735,835 |
| 50,000x | 1 in 9.2 million |

## The boost: 3 bets a spin

|  | A, CALM |
|---|---|
| **RTP, added up from its parts** | **96.45%** ± 0.04 |
| RTP, counted directly | 96.19% ± 0.17 |
| Spins played | 200 million |
| A bonus starts | 1 in 38.2 |
| Times as often as without | 5.00 |
| Any win | 1 in 3.49 |
| Spread, per bet paid | 24.7 |
| 100x or more / 1,000x or more (of one bet) | 1 in 174 / 1 in 5,447 |
| The 50,000x cap | 1 in 1.8 million |

## The four buys

**A, CALM**

| Buy | Price | Pays on average | Typical (half pay more) | RTP | Error | Rounds played | Good ones | 1,000x+ | 5,000x+ | 10,000x+ | 50,000x cap | Spread |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Random fight | 90x | 86.83x | 32.9x | **96.40%** | ± 0.03 | 10 million | 37% pay 50x or more | 0.63% | 0.059% | 0.024% | 1 in 53,476 | 440x |
| Night Tournament | 60x | 57.92x | 32.4x | **96.53%** | ± 0.04 | 20 million | 33% pay 50x or more | 0.09% | 0.002% | 0.000% | not seen | 95x |
| Flooded Arena | 120x | 115.58x | 39.2x | **96.32%** | ± 0.04 | 23 million | 34% pay 100x or more | 0.82% | 0.020% | 0.004% | 1 in 2.3 million | 244x |
| Fight for Freedom | 240x | 230.95x | 30.2x | **96.23%** | ± 0.08 | 44 million | 17% pay 200x or more | 4.07% | 0.527% | 0.229% | 1 in 5,492 | 1309x |

The RTP of the random fight is added up from the three bonuses, which were played far more often than the random fight itself.

## Inside the bonuses (bought, 10 spins to start)

**Night Tournament**

|  | A, CALM |
|---|---|
| Spins played, on average / most seen | 14.6 / 107 |
| Wins | 1 in 1.50 spins |
| Tumbles a spin / most in one spin | 1.32 / 23 |
| Challengers beaten, on average | 4.35 |
| Nobody beaten all bonus | 4.8% |
| 3 or more gates give 5 spins at least once | 22.6% |
| Rounds won: none / 1 / 2 / 3 or more | 38% / 36% / 16% / 10% |
| Pays with 10 / 12 / 15 spins to start | 58x / 78x / 111x |

**Flooded Arena**

|  | A, CALM |
|---|---|
| Spins played, on average / most seen | 10.8 / 55 |
| Wins | 1 in 2.05 spins |
| Tumbles a spin / most in one spin | 1.16 / 42 |
| Challengers beaten, on average | 1.71 |
| Nobody beaten all bonus | 3.5% |
| 3 or more gates give 5 spins at least once | 14.6% |
| Wilds at the end: 0 / 1 / 2 / 3 / 4 or more | 3% / 45% / 31% / 18% / 3% |
| Pays with 10 / 12 / 15 spins to start | 116x / 145x / 192x |

**Fight for Freedom**

|  | A, CALM |
|---|---|
| Spins played, on average / most seen | 10.8 / 55 |
| Wins | 1 in 2.13 spins |
| Tumbles a spin / most in one spin | 1.08 / 50 |
| Challengers beaten, on average | 1.55 |
| Nobody beaten all bonus | 2.9% |
| 3 or more gates give 5 spins at least once | 14.2% |
| Wilds at the end: 0 / 1 / 2 / 3 / 4 or more | 3% / 57% / 25% / 13% / 2% |
| Pays with 10 / 12 / 15 spins to start | 231x / 297x / 408x |

## Pay tables (times the bet)

**A, CALM**

| Symbol | 8-9 | 10-11 | 12-14 | 15+ | 8 or more lands |
|---|---|---|---|---|---|
| helmet | 4 | 8 | 20 | 60 | 1 in 163 |
| shield | 2.5 | 5 | 15 | 40 | 1 in 94 |
| sword | 2 | 4 | 10 | 25 | 1 in 59 |
| trident | 1.2 | 2.5 | 7 | 20 | 1 in 39 |
| cup | 0.9 | 1.8 | 5 | 12 | 1 in 18 |
| jug | 0.8 | 1.6 | 4.5 | 10 | 1 in 16 |
| horn | 0.7 | 1.5 | 4 | 9 | 1 in 14 |
| torch | 0.6 | 1.3 | 3.5 | 8 | 1 in 13 |
| shackles | 0.5 | 1.1 | 3 | 7 | 1 in 12 |

## The rules in the model

Drew decided: 4 gates start the fight, 5 give 2 extra spins, 6 give 5 extra. 3 or more gates in one bonus spin add 5 spins, every time. One boost: 3 bets a spin, 5 times the chance of a fight. Numbers X2 to X25, all numbers in a win multiply each other. Four buys. Version A.

Nobody had decided these, so I picked them:

1. A win needs at least 6 real symbols, so at most 2 wilds help the count. Every wild still multiplies. (Drew has asked about this one; he can still say no.)
2. A wild in the win also counts as "a winning symbol next to him".
3. Two different symbols winning beside a challenger in the same tumble take 2 health.
4. Challengers land only with the first board of a spin, never in the tumbles.
5. A plain wild without a number can land in ordinary spins, not in the bonuses.
6. In every spin two random symbols fall thicker (three when a challenger lands).
7. Night Tournament: 1 or 2 challengers every spin. Rounds are counted when a spin is over. After 9 rounds won it stops going up.
8. Flooded Arena holds at most 6 wilds, Fight for Freedom at most 8.
9. 7 gates or more count like 6. A bought bonus always starts with 10 spins.

## Good to know

- **On paper this is not a medium game.** The boost (3 bets for 5 times the fights) only adds up if about half of all the money sits in the bonuses. Between bonuses a player gets back about half of every bet, and 100 bets last a typical player about 250 spins. A calmer game needs another boost, for example 3 bets for 6 times the fights (about 39% of the money in the bonuses).
- **The 50,000x top win makes the results swing even more.** Stake wants it to come more often than about 1 in 10 million, so it cannot be hidden away further.
- **Two top-win rates are set by hand in the weight tables.** By its own odds the Night Tournament never reached 50,000x in 20 million played rounds. The table gives it 12 such rounds at 1 in 5 million together. They follow every rule of the game, but I found them by playing with far more big numbers than normal. In the Flooded Arena 9 of the 12 top-win rounds were found the same way, but there the rate is its own (about 1 in 2.3 million). The base game gets its top win at 1 in 8 million; by its own odds it is about 1 in 9.6 million.
- **Fight for Freedom reaches 10,000x about once in 430 buys.** The owner's notes say Stake may answer that with a lower highest bet for this buy.

## How it was checked

- Boards worked out by hand (`tests.json`, 14 boards): all right, cell by cell.
- A second program (`check.py`), written from the rules, played 400,000 ordinary spins, 200,000 boost spins and 33,333 of each bonus. 27 figures compared with the fast simulator; the largest gap was 2.4 standard errors, which is normal for 27 comparisons.
- A referee (`check_books.py`) that knows only `EVENTS.md` and the rules. In the final files it went through every line (ids, pays equal in both files, steps of 0.1x) and replayed about 20,000 rounds of each mode in full, among them every 50,000x round. No fault. The other rounds were not replayed in full.
- The referee itself (`break_test.py`): 15,600 values changed on purpose in the sample rounds. 14,297 noticed, 1,303 only swapped a symbol on a board where nothing pays, which breaks no rule, 0 missed. An earlier version had missed a numbered wild landing on its own; that is fixed.
- The weight tables against the long count: chances of every size up to 1,000x agree within 1%, 5,000x within 6%. Above that the rounds are too rare to compare closely.

## Not done, still open

- The math-sdk's own check (`rgs_verification`) has not been run on the files.
- The limits used here (every mode 96.00 to 96.70%, within 0.5 of each other, top win more often than about 1 in 10 million, steps of 0.1x) come from the owner's workflow notes. The official Stake page did not load in my tools, so read the live page before the upload.
- Nothing is uploaded. To upload from `publish/`: `index.json`, the six `lookUpTable_*_0.csv` and the six `books_*.jsonl.zst`, and nothing else from that folder. Packed they are 870 MB together, the largest (Night) 209 MB.

## Files

`configs/A.json` every number of the game. `publish/` the files for Stake Engine; `publish/sample/` and `publish/cases.json` example rounds by name. `EVENTS.md` the round format. `model.c` the game and simulator. `make_books.py` makes the files, `check_books.py` checks them. `runs/` all raw counts, `report.py` makes this page. Versions B and C: `configs/not_picked/`.

