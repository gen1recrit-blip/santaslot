# Stake's list, checked on version 9 (28 Dec 2026; engine.io counts it as front v7)

Tools: game/tools/stake_list.mjs (stand-in server that writes down every request), tools/social.mjs (words).

| # | Point | Result | How |
|---|---|---|---|
| 1 | [PreChecks] Game authenticates with RGS successfully on game launch | pass | one authenticate with the session on opening |
| 2 | [PreChecks] Game authentication fails correctly with an invalid rgs_url | pass | window NO CONNECTION with TRY AGAIN, no crash |
| 3 | [PreChecks] Clicking on the bet button sends a successful play request to RGS | pass | one play request with the right amount and mode |
| 4 | [PreChecks] Game should not contain the Stake Engine Loader | pass | own loading screen, nothing of theirs in the files |
| 5 | [Compliance] Game title is unique and does not use restricted terms | pass | no game of that name found in a web search on 28 Dec; no brand or restricted word in it |
| 6 | [Compliance] Game assets and imagery do not contain offensive or inappropriate content | pass | cartoon fight, no blood, nothing offensive |
| 7 | [Compliance] Game is sufficiently distinct from existing titles and series | pass | own drawings, own rules (6x5, knights who fight for the bonus) |
| 8 | [Thumbnail] Game thumbnail meets Stake artwork guidelines | pass on our side, in review at engine.io | FIRE AND STORM, picked 28 Dec, saved in the Media Editor (3:4 and 16:9) |
| 9 | [Bet levels] Game dynamically uses all betting parameters from the authenticate response | pass | levels, default and balance come from the server; plus reaches the highest, minus the lowest |
| 10 | [Bet levels] Active rounds restore the bet amount from the authenticate response | pass | an open bonus went on with its own bet, no second play |
| 11 | [Currency] Game supports and displays currencies correctly | pass | 24 currencies looked at |
| 12 | [Currency] Game displays sub-cent payouts correctly | pass | 0.004 shows as 0.004 |
| 13 | [RGS requests] Zero-win bets do not send an end-round request to the RGS | pass | no end-round without a win, exactly one with a win |
| 14 | [RGS requests] Insufficient balance bets do not send a play request to the RGS | pass | nothing sent for a spin, a bonus, or a bet raised on the price window; a window says so |
| 15 | [Front end] Space bar should be bound to the bet button | pass | yes; can be switched off in the settings |
| 16 | [Front end] Main game frame should not be scrollable | pass | yes, nothing scrolls |
| 17 | [Game rules] RTP and Max Win are clearly stated within the game rules | pass | 96.50% and 50,000X for all six ways to play |
| 18 | [Game rules] Payout information per symbol must be clearly communicated | pass | all 36 payouts on the first page |
| 19 | [Game rules] Win combinations are displayed in the game rules | pass | 8 or more anywhere, tumble, wilds |
| 20 | [Game rules] Game modes include description and cost information | pass | all six with price and what they do |
| 21 | [Game rules] Free game and re-trigger conditions are clearly displayed in the game rules | pass | 4 / 5 / 6 gates = 10 / 12 / 15 spins; 3 gates in a bonus add 5 |
| 22 | [Game rules] General disclaimer is included in the game information | pass | FINE PRINT on the RULES page |
| 23 | [Auto play] Auto-bet requires a confirmation step before starting | pass | window with number of spins, limits and START |
| 24 | [Auto play] High cost bet modes require confirmation before activation | pass | every bonus has its own BUY / NO window; the boost is a switch in the bonus screen and the bar shows BET 3X |
| 25 | [Responsive] Game functions correctly on Desktop/Laptop | pass | 1200x675 and 1024x576 |
| 26 | [Responsive] Game functions correctly on Popout S/L | pass | 800x450 and 400x225 |
| 27 | [Responsive] Game functions correctly on Mobile | pass | 425x821, 375x667, 320x568 |
| 28 | [Responsive] Double tap to zoom is disabled on mobile | pass | yes |
| 29 | [Responsive] User interaction guide is included in the game information | pass | BUTTONS page |
| 30 | [Sounds] Game provides an option to disable sounds | pass | SOUND and MUSIC sliders, both to 0 |
| 31 | [Language] Game supports English language | pass | yes |
| 32 | [Language] Invalid language parameters do not break game display | pass | xx, %00, zh-Hant-TW and nothing: opens in English |
| 33 | [Wins] Check 5 wins for each game mode against the Game Rules | pass | all 2,158 wins in the sample rounds worked out again from the pay table, none wrong |
| 34 | [Wins] If Mystery Mode is present, numerical values representing chances are accurate | pass | Random Fight shows no chances as numbers |
| 35 | [Stake.US] Is the game compliant with the required translations for a social game? | pass | every text checked against the word list, on the screen too |
| 36 | [Stake.US] Game supports SC and GC currencies & values do not display a "$" prefix | pass | 999.93 SC, no $ |
| 37 | [Stake.US] Game mode naming follows Social Mode terminology guidelines | pass | GET BONUS, PLAY instead of BUY and BET |
| 38 | [Stake.US] Replay window does not contain restricted words | pass | start and end window checked |
| 39 | [Stake.US] English is the only supported language in Social Mode | pass | yes, also with lang=de |
| 40 | [Replay] Supports replay urls, loads and plays desired event | pass | night, freedom and a normal spin |
| 41 | [Replay] Supports all optional parameters like currency, language, amount | pass | EUR and 2.00 from the address; without them 1 USD or 1 SC |
| 42 | [Replay] Replay allows replaying the event again after completion | pass | PLAY AGAIN after each |
| 43 | [Replay] UI clearly displays bet cost and applied multiplier | pass | "Bet 2.00 x 60, Price 120.00" (multiplier new in version 7) |
| 44 | [Replay] Supports Replays in Popout S view | pass | 400x225 |
| 45 | [Final] Game has bet-level templates applied | Stake, later | set by Stake at the approval |
| 46 | [Final] Provably Fair and Replay are enabled | Stake, later | set by Stake at the approval |
| 47 | [Final] Front and Math requests are approved | Stake, later | after you send it for review |
| 48 | [Final] Game is posted in the stake-engine-game-approved channel | Stake, later | Stake does this after the approval |
| 49 | [Final] Game works correctly on older mobile devices (Android and iOS) | partly | runs in the engines of Chrome, Safari and Firefox and on the iPhone (iOS 18); no old Android or old iPhone here to try |
| 50 | [Final] Approval request is closed after the game is live | Stake, later | after it is live |
| 51 | [Final] Game released | Stake, later | after it is live |
