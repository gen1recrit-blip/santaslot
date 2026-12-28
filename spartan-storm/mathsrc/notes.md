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
