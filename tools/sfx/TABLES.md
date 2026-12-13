# Sound table for the remade set

Written by `python tables.py` from what `deliver.py` put in `X:/front/assets` (manifest: `X:/art/sfx_manifest.json`). The same table as JSON, in the shape of `X:/tools/sfx_live_table.json`: `X:/tools/sfx/tables.json`. Nothing in `X:/front/index.html` or `rules.js` was edited.

## State of the page until it is rewired

- Stems that were reused were overwritten in place, so the page as it stands already plays the new sound for those keys, at its old level (levels below differ where the new files are quieter).
- These keys have new file names and still play the OLD files until the table is changed: `land`, `pop`, `giftpop`, `jinglepop`, `chill`, `spin`, `touch`, `sym_H2`, `sym_H3`, `sym_H4`, `sym_H6`, `sym_H7`, `sym_L6`, `sym_L7`, `sym_L8`, `sym_L9`, `sym_L10`.
- The old files as they were before this change are also kept in `X:/art/sfx_raw/old_assets/` (and in git).

## Formats (the loader contract, unchanged)

- Every file has an Opus copy `<stem>.ogg` (48 kHz stereo, 96 kb/s) beside the file the table names. `sfxFetch` asks for the `.ogg` first when the browser plays Opus and falls back to the named file.
- The named file keeps the extension the page uses today wherever the stem is reused (so an untouched entry still plays the new sound): the HUD sets in `SFX_SETS` are `.wav`, the `XMAS_SETS` are `.mp3`.
- New stems and sets that grew from one take are `.mp3` (128 kb/s, 48 kHz, with the LAME gapless header). The three loops are `.wav` (an MP3 would pad the loop).
- Peaks: masters at -6.3 dBFS or under, every decoded copy under -6.0 dBFS. One-shots start and end on exact digital zero.

## Sets (one of n takes per play)

`sfx(name)` already never plays the same take twice running. Level = today's level x what the new files are quieter than the old (see the bottom of this file); "was" is the level in the page now.

| key | files the page names | takes (was) | level (was) | random pitch | seconds | notes |
|---|---|---|---|---|---|---|
| `land` | `assets/xmas/sfx_c_land_<1..8>.mp3` | 8 (6) | **0.45** (0.45) | yes, +-2.5% (unpitched) | 0.12-0.17 | replaces land_a..f: LAND_SFX becomes land_1..8 (or one set "land") |
| `pop` | `assets/xmas/sfx_c_pop_<1..5>.mp3` | 5 (1) | **0.67** (0.30) | yes, +-2.5% (unpitched) | 0.14-0.19 | was one file: new names `_1..n` |
| `reelThud` | `assets/xmas/sfx_y_thud_<1..5>.mp3` | 5 (3) | **0.70** (0.26) | yes, +-2.5% (unpitched) | 0.31-0.36 |  |
| `line` | `assets/xmas/sfx_y_line_<1..5>.mp3` | 5 (3) | **0.30** (0.30) | NO (pitched: keep it in key) | 0.56-0.57 |  |
| `giftpop` | `assets/xmas/sfx_w_giftpop_<1..4>.mp3` | 4 (1) | **0.82** (0.36) | yes, +-2.5% (unpitched) | 0.23-0.24 | was one file: new names `_1..n` |
| `jinglepop` | `assets/xmas/sfx_w_jinglepop_<1..4>.mp3` | 4 (1) | **0.38** (0.30) | NO (pitched: keep it in key) | 0.44-0.45 | was one file: new names `_1..n` |
| `chill` | `assets/xmas/sfx_w_chill_<1..3>.mp3` | 3 (1) | **0.50** (0.50) | yes, +-2.5% (unpitched) | 0.59-0.60 | was one file: new names `_1..n` |
| `spin` | `assets/xmas/sfx_c_spin_<1..3>.mp3` | 3 (1) | **0.34** (0.34) | NO (pitched: keep it in key) | 0.34-0.34 | was one file: new names `_1..n` |
| `skip` | `assets/xmas/sfx_y_skip_<1..2>.mp3` | 2 (2) | **0.24** (0.24) | yes, +-2.5% (unpitched) | 0.17-0.17 |  |
| `uiClick` | `assets/sfx_ui_click_<1..4>.wav` | 4 (3) | **0.33** (0.32) | yes, +-2.5% (unpitched) | 0.07-0.07 |  |
| `uiHover` | `assets/sfx_ui_hover_<1..2>.wav` | 2 (2) | **0.14** (0.14) | yes, +-2.5% (unpitched) | 0.03-0.03 |  |
| `sliderTick` | `assets/sfx_slider_tick_<1..2>.wav` | 2 (2) | **0.22** (0.22) | yes, +-2.5% (unpitched) | 0.05-0.05 |  |
| `bet` | `assets/xmas/sfx_y_tink_<1..4>.mp3` | 4 (3) | **0.27** (0.26) | NO (pitched: keep it in key) | 0.10-0.10 |  |
| `toggle` | `assets/xmas/sfx_y_toggle_<1..2>.mp3` | 2 (2) | **0.26** (0.26) | NO (pitched: keep it in key) | 0.14-0.14 |  |
| `menuOpen` | `assets/xmas/sfx_y_open_<1..2>.mp3` | 2 (2) | **0.27** (0.26) | NO (pitched: keep it in key) | 0.17-0.18 |  |
| `menuClose` | `assets/xmas/sfx_y_close_<1..2>.mp3` | 2 (2) | **0.25** (0.24) | NO (pitched: keep it in key) | 0.17-0.18 |  |
| `swishIn` | `assets/sfx_swish_in_<1..2>.wav` | 2 (2) | **0.30** (0.30) | yes, +-2.5% (unpitched) | 0.25-0.47 |  |
| `swishOut` | `assets/sfx_swish_out_<1..2>.wav` | 2 (2) | **0.28** (0.28) | yes, +-2.5% (unpitched) | 0.40-0.47 |  |
| `winText` | `assets/xmas/sfx_y_winpop_<1..3>.mp3` | 3 (2) | **0.46** (0.30) | NO (pitched: keep it in key) | 0.23-0.23 |  |
| `countTick` | `assets/sfx_count_tick_<1..4>.wav` | 4 (3) | **0.37** (0.26) | yes, +-2.5% (unpitched) | 0.05-0.05 |  |
| `countEnd` | `assets/sfx_count_end_1.wav` | 1 (1) | **0.40** (0.40) | NO (pitched: keep it in key) | 0.66-0.66 |  |
| `multSlam` | `assets/sfx_mult_slam_<1..3>.wav` | 3 (3) | **0.78** (0.62) | yes, +-2.5% (unpitched) | 0.29-0.35 |  |
| `countWhoosh` | `assets/sfx_count_whoosh_<1..2>.wav` | 2 (2) | **0.40** (0.40) | yes, +-2.5% (unpitched) | 1.27-1.27 |  |
| `floatAway` | `assets/sfx_float_away_<1..2>.wav` | 2 (2) | **0.36** (0.36) | NO (pitched: keep it in key) | 1.55-1.56 |  |
| `bust` | `assets/xmas/sfx_y_bust_<1..3>.mp3` | 3 (2) | **0.22** (0.22) | NO (pitched: keep it in key) | 0.56-0.56 |  |
| `touch` | `assets/xmas/sfx_n_touch_<1..2>.mp3` | 2 (1) | **0.40** (0.40) | NO (pitched: keep it in key) | 0.95-0.96 | was one file: new names `_1..n` |
| `wildLand` | `assets/xmas/sfx_wild_land_<1..3>.mp3` | 3 (new) | **0.50** (new) | NO (pitched: keep it in key) | 0.59-0.60 | NEW cue.  |
| `wildWin` | `assets/xmas/sfx_wild_win_<1..2>.mp3` | 2 (new) | **0.50** (new) | NO (pitched: keep it in key) | 0.56-0.57 | NEW cue.  |
| `lightsOut` | `assets/xmas/sfx_lights_out_<1..2>.mp3` | 2 (new) | **0.36** (new) | NO (pitched: keep it in key) | 0.55-0.55 | NEW cue.  |
| `sym_H2` | `assets/xmas/sfx_sym_h2_<1..2>.mp3` | 2 (1) | **0.40** (0.40) | NO (pitched: keep it in key) | 0.71-0.72 | was one file per symbol; now a set of 2 |
| `sym_H3` | `assets/xmas/sfx_sym_h3_<1..2>.mp3` | 2 (1) | **0.38** (0.38) | NO (pitched: keep it in key) | 0.65-0.65 | was one file per symbol; now a set of 2 |
| `sym_H4` | `assets/xmas/sfx_sym_h4_<1..2>.mp3` | 2 (1) | **0.36** (0.36) | NO (pitched: keep it in key) | 0.56-0.57 | was one file per symbol; now a set of 2 |
| `sym_H6` | `assets/xmas/sfx_sym_h6_<1..2>.mp3` | 2 (1) | **0.64** (0.40) | NO (pitched: keep it in key) | 0.60-0.60 | was one file per symbol; now a set of 2 |
| `sym_H7` | `assets/xmas/sfx_sym_h7_<1..2>.mp3` | 2 (1) | **0.46** (0.40) | NO (pitched: keep it in key) | 0.59-0.59 | was one file per symbol; now a set of 2 |
| `sym_L6` | `assets/xmas/sfx_sym_l6_<1..2>.mp3` | 2 (1) | **0.35** (0.34) | NO (pitched: keep it in key) | 0.42-0.42 | was one file per symbol; now a set of 2 |
| `sym_L7` | `assets/xmas/sfx_sym_l7_<1..2>.mp3` | 2 (1) | **0.37** (0.34) | NO (pitched: keep it in key) | 0.42-0.42 | was one file per symbol; now a set of 2 |
| `sym_L8` | `assets/xmas/sfx_sym_l8_<1..2>.mp3` | 2 (1) | **0.46** (0.34) | NO (pitched: keep it in key) | 0.42-0.42 | was one file per symbol; now a set of 2 |
| `sym_L9` | `assets/xmas/sfx_sym_l9_<1..2>.mp3` | 2 (1) | **0.58** (0.34) | NO (pitched: keep it in key) | 0.42-0.42 | was one file per symbol; now a set of 2 |
| `sym_L10` | `assets/xmas/sfx_sym_l10_<1..2>.mp3` | 2 (1) | **0.34** (0.34) | NO (pitched: keep it in key) | 0.42-0.42 | was one file per symbol; now a set of 2 |

## Single files

| key | file the page names | level (was) | random pitch | seconds | notes |
|---|---|---|---|---|---|
| `frostland` | `assets/xmas/sfx_w_frostland.wav` | **0.45** (0.45) | yes, +-3% (add to JITTER) | 0.40 |  |
| `icecrack` | `assets/xmas/sfx_n_icecrack.wav` | **0.34** (0.34) | yes, +-3% (add to JITTER) | 0.17 |  |
| `fsland` | `assets/xmas/sfx_w_fsland.wav` | **0.50** (0.50) | yes, +-3% (add to JITTER) | 0.49 |  |
| `fsbell` | `assets/xmas/sfx_w_bell.wav` | **0.40** (0.40) | NO (pitched) | 0.58 |  |
| `bell` | `assets/xmas/sfx_w_bell.wav` | **0.34** (0.34) | NO (pitched) | 0.58 | same file as fsbell |
| `fsfanfare` | `assets/xmas/sfx_w_fsfanfare.wav` | **0.50** (0.50) | NO (pitched) | 1.76 |  |
| `fsjingle` | `assets/xmas/sfx_x_jingle.wav` | **0.20** (0.20) | yes, +-3% (add to JITTER) | 0.27 |  |
| `heartbeat` | `assets/xmas/sfx_w_heartbeat.wav` | **0.70** (0.70) | NO (pitched) | 0.60 |  |
| `autoStart` | `assets/xmas/sfx_y_auto_on.mp3` | **0.26** (0.26) | NO (pitched) | 0.22 |  |
| `autoStop` | `assets/xmas/sfx_y_auto_off.mp3` | **0.26** (0.26) | NO (pitched) | 0.22 |  |
| `alertA` | `assets/xmas/sfx_y_alert_1.mp3` | **0.35** (0.30) | NO (pitched) | 0.61 |  |
| `alertB` | `assets/xmas/sfx_y_alert_2.mp3` | **0.30** (0.30) | NO (pitched) | 0.61 |  |
| `mediumWin` | `assets/xmas/sfx_y_mark.mp3` | **0.37** (0.28) | NO (pitched) | 2.52 |  |
| `trophy` | `assets/xmas/sfx_y_total.mp3` | **0.50** (0.50) | NO (pitched) | 1.89 |  |
| `coinsRain` | `assets/xmas/sfx_y_shower.mp3` | **0.48** (0.30) | NO (pitched) | 1.55 |  |
| `count` | `assets/xmas/sfx_c_count.wav` | **0.55** (0.55) | yes, +-3% (add to JITTER) | 0.07 |  |
| `lightUp_1` | `assets/xmas/sfx_light_up_1.mp3` | **0.42** (new) | NO (pitched) | 0.53 | NEW cue |
| `lightUp_2` | `assets/xmas/sfx_light_up_2.mp3` | **0.44** (new) | NO (pitched) | 0.58 | NEW cue |
| `lightUp_3` | `assets/xmas/sfx_light_up_3.mp3` | **0.46** (new) | NO (pitched) | 0.63 | NEW cue |
| `lightUp_4` | `assets/xmas/sfx_light_up_4.mp3` | **0.50** (new) | NO (pitched) | 0.91 | NEW cue |
| `hohoho` | `assets/xmas/sfx_w_hohoho.wav` | **0.60** (0.80) | NO (pitched) | 1.66 | no voice any more; dead code path, see below |
| `merry` | `assets/xmas/sfx_w_merry.wav` | **0.45** (0.45) | NO (pitched) | 1.85 | no voice any more; dead code path, see below |

## Loops (`loopSfx` / `loopHold`, `src.loop = true` over the whole buffer)

| key | file the page names | length at 48 kHz | level (was) | seam |
|---|---|---|---|---|
| `reels` | `assets/sfx_reels.wav` | **96000 frames** (2.000 s) | **0.30** (0.30) | master step 0.013, click -7.09 dB; .wav step 0.013, click -7.09 dB; Opus step 0.008, click -6.96 dB |
| `moneyTick` | `assets/sfx_money_tick.wav` | **129600 frames** (2.700 s) | **0.67** (0.40) | master step 0.031, click -41.86 dB; .wav step 0.031, click -41.86 dB; Opus step 0.029, click -41.61 dB |
| `coins` | `assets/xmas/sfx_y_coins.wav` | **76800 frames** (1.600 s) | **0.20** (0.20) | master step 0.315, click -3.17 dB; .wav step 0.315, click -3.17 dB; Opus step 0.402, click -3.14 dB |

Seam figures: "step" is the sample jump across the join over the 99.9th percentile of the jumps inside the loop (1 or under = no jump); "click" is the >5 kHz energy at the join against the loudest 3 ms anywhere else in the loop (0 dB or under = no click). The Opus copy decodes to the same number of frames as the WAV.

## New cues: when to play them

| key | when | what it is |
|---|---|---|
| `wildLand` | NEW (v18): a Star Wild landing | A Star Wild landing: a mallet on wood, one warm kalimba note (G4 / C5 / E5) with its octave, paper glitter |
| `wildWin` | NEW (v18): a Star Wild joining a winning cluster (with line and the symbol's own sound) | A Star Wild joining a win: notes up to C6 (G5 C6, or C5 G5 C6), a celesta shimmer, paper glitter |
| `lightUp_1` | NEW (v18): the first win in a row - the frame's string lights switch on one step | The frame lights, step 1: a Bakelite switch and marimba E4 |
| `lightUp_2` | NEW (v18): the second win in a row - one step further | The frame lights, step 2: a Bakelite switch and marimba G4 |
| `lightUp_3` | NEW (v18): the third win in a row | The frame lights, step 3: a Bakelite switch and marimba A4 |
| `lightUp_4` | NEW (v18): the fourth win in a row (and any after it) - all the lights | The frame lights, step 4: a Bakelite switch and marimba C5 over a full C chord |
| `lightsOut` | NEW (v18): the spin ends and the lights settle back (only if any were lit) | The lights settling back: a soft switch, three notes stepping down and away C5 A4 G4 |

`lightUp_1..4` are four single files that climb (E4 G4 A4, then C5 over a full C chord): play step n when the n-th light level comes on; `lightsOut` only if any were lit.

## Pitch: the key, the rates, the jitter

- Every pitched part is in **C major pentatonic (C D E G A)**, A = 440 Hz: the key measured on `assets/xmas/amb_base.ogg` (`python musickey.py`: best fit A minor .83 / C major .72, tuning within 1 cent).
- Random pitch: the loader detunes every set by +-2.5% (+-43 cents) and every key in `JITTER` by +-3%. That is right for the foley and wrong for the notes: the keys marked NO above should skip it (a `NO_JITTER` set checked where the rate is drawn). `tables.json` lists them under `no_jitter`.
- The bonus plays the music at rate 1.07 (+117 cents), which puts every pitched cue out of key with it. Either play the bonus music at 1.0595 (one true semitone) and multiply the rate of the keys in `tables.json` `pitched` by the same 1.0595 while the bonus runs, or leave the music at 1.

| cue | rate today | rate that stays in key | why |
|---|---|---|---|
| fsbell | 1 / 1.26 / 1.5 / 2 / 2.52 | keep | the file is C4, so this is C E G C E |
| bell (spins added) | 1.15 | 1.122 | a whole tone up (D); 1.15 is 42 cents sharp of it |
| bet + | 1.22 | 1.26 | the file is C5: a third up (E) |
| bet - | .8 | .841 | a third down (A) |
| bet (panel choice, win screen closing) | 1.1 | 1.122 | a tone up (D) |
| mediumWin marks | 1 / 1.22 / 1.5 | 1 / 1.335 / 1.498 | the phrase is in open fifths: C, then a fourth up (F), then a fifth up (G) |
| fsfanfare bonus trigger | 1.06 | 1 | as written, on C |
| fsfanfare Blizzard trigger | .94 | .841 | a third down: the same phrase on A (the minor side of the key) for the cold feature |
| fsfanfare Middle Present / Miracle | 1.12 | 1.122 | a tone up (D A E) |
| jinglepop in the Christmas bonus | 1.1 | 1.122 | a tone up; it is two kalimba notes now |
| line | 1 | 1, or a step up the scale per cluster of a tumble: 1 / 1.1225 / 1.2599 / 1.4983 / 1.6818 / 2 | the file is always C4; these are C D E G A C |
| heartbeat | 1 / 1.04 | keep | a low drum; no pitch to clash |
| every other cue | as today | keep | unpitched (land, pop, reelThud, giftpop, chill, frostland, icecrack, fsland, fsjingle, count, the ticks, the swishes and the loops take any rate) |

## Cues that are dead or retired

| key | stem | evidence | what was done |
|---|---|---|---|
| `giftdrop` | `xmas/sfx_s_drop` | only call: `sfx("giftdrop", ...)` in sleighGift (index.html:9754 of the 2026-12-12 page), which only sleighDrop / sleighPreDrop call | not remade |
| `giftland` | `xmas/sfx_s_giftland` | calls at 9762 (sleighGift), 9912 (snowballThrows), 10167 (santaThrow): every one inside a function being removed | not remade |
| `spawn` | `xmas/sfx_x_twinkle` | only call at 9865, in snowballThrows | not remade |
| `toss` | `xmas/sfx_s_toss` | retired with Santa's Toss | not remade |
| `together` | `xmas/sfx_n_together` | retired | not remade |
| `hohoho` | `xmas/sfx_w_hohoho` | played only by santaWake("hohoho") (9139 freeSpinTrigger, 10017 sackCollect, 10152 santaThrow); dead once santaWake goes | remade without a voice anyway (same stem), so no voice file is left if a call survives |
| `merry` | `xmas/sfx_w_merry` | no call site at all in the page as read: santaWake("merry") is never called (the name appears at 8281, 8339, 10188, 10193 only) | remade without a voice anyway (same stem) |

Also silent today and not remade: `scatterLand`, `sleighLong` / `sleighShort`, `hoverLoop`, `sym_H1` (none is in the live table).

## Old files this set leaves unused (nothing was deleted)

Replaced by a file with a new name:

- `assets/xmas/sfx_c_land_a.ogg` (was land_a)
- `assets/xmas/sfx_c_land_a.wav` (was land_a)
- `assets/xmas/sfx_c_land_b.ogg` (was land_b)
- `assets/xmas/sfx_c_land_b.wav` (was land_b)
- `assets/xmas/sfx_c_land_c.ogg` (was land_c)
- `assets/xmas/sfx_c_land_c.wav` (was land_c)
- `assets/xmas/sfx_c_land_d.ogg` (was land_d)
- `assets/xmas/sfx_c_land_d.wav` (was land_d)
- `assets/xmas/sfx_c_land_e.ogg` (was land_e)
- `assets/xmas/sfx_c_land_e.wav` (was land_e)
- `assets/xmas/sfx_c_land_f.ogg` (was land_f)
- `assets/xmas/sfx_c_land_f.wav` (was land_f)
- `assets/xmas/sfx_c_pop.ogg` (was pop)
- `assets/xmas/sfx_c_pop.wav` (was pop)
- `assets/xmas/sfx_c_spin.ogg` (was spin)
- `assets/xmas/sfx_c_spin.wav` (was spin)
- `assets/xmas/sfx_n_touch.ogg` (was touch)
- `assets/xmas/sfx_n_touch.wav` (was touch)
- `assets/xmas/sfx_w_bubbles.ogg` (was sym_L6)
- `assets/xmas/sfx_w_bubbles.wav` (was sym_L6)
- `assets/xmas/sfx_w_chill.ogg` (was chill)
- `assets/xmas/sfx_w_chill.wav` (was chill)
- `assets/xmas/sfx_w_ding.ogg` (was sym_L7)
- `assets/xmas/sfx_w_ding.wav` (was sym_L7)
- `assets/xmas/sfx_w_giftpop.ogg` (was giftpop)
- `assets/xmas/sfx_w_giftpop.wav` (was giftpop)
- `assets/xmas/sfx_w_jinglepop.ogg` (was jinglepop)
- `assets/xmas/sfx_w_jinglepop.wav` (was jinglepop)
- `assets/xmas/sfx_w_reindeer.ogg` (was sym_H4)
- `assets/xmas/sfx_w_reindeer.wav` (was sym_H4)
- `assets/xmas/sfx_w_snowflake.ogg` (was sym_L9)
- `assets/xmas/sfx_w_snowflake.wav` (was sym_L9)
- `assets/xmas/sfx_w_snowman.ogg` (was sym_H2)
- `assets/xmas/sfx_w_snowman.wav` (was sym_H2)
- `assets/xmas/sfx_w_thuds.ogg` (was sym_H7)
- `assets/xmas/sfx_w_thuds.wav` (was sym_H7)
- `assets/xmas/sfx_w_tree.ogg` (was sym_H3)
- `assets/xmas/sfx_w_tree.wav` (was sym_H3)
- `assets/xmas/sfx_w_wool.ogg` (was sym_L8)
- `assets/xmas/sfx_w_wool.wav` (was sym_L8)
- `assets/xmas/sfx_w_wreath.ogg` (was sym_L10)
- `assets/xmas/sfx_w_wreath.wav` (was sym_L10)
- `assets/xmas/sfx_w_yippee.ogg` (was sym_H6)
- `assets/xmas/sfx_w_yippee.wav` (was sym_H6)

Same stem as a delivered file but another extension: these still hold the OLD sound, so the table must not name them:

- none

Dead or retired cues (not remade):

- `assets/xmas/sfx_n_together.ogg`
- `assets/xmas/sfx_n_together.wav`
- `assets/xmas/sfx_s_drop.ogg`
- `assets/xmas/sfx_s_drop.wav`
- `assets/xmas/sfx_s_giftland.ogg`
- `assets/xmas/sfx_s_giftland.wav`
- `assets/xmas/sfx_s_toss.ogg`
- `assets/xmas/sfx_s_toss.wav`
- `assets/xmas/sfx_x_twinkle.ogg`
- `assets/xmas/sfx_x_twinkle.wav`

Other `sfx_*` files in `front/assets` that the live table never named (unused before this change too; "in page" = the file name still appears somewhere in `index.html`):

- none

## Levels: old loudness, new loudness

All takes of a cue are mastered to one loudness. Where a short, peaky recording cannot reach the old file's LUFS under the -6.3 dBFS ceiling without being crushed, it is left quieter and the level above makes up the difference.

| key | old LUFS | new LUFS | level was | level now | note |
|---|---|---|---|---|---|
| `land` | -27.3 | -27.3 | 0.45 | 0.45 |  |
| `pop` | -18.5 | -25.5 | 0.30 | 0.67 |  |
| `reelThud` | -17.0 | -25.7 | 0.26 | 0.70 |  |
| `line` | -17.6 | -17.6 | 0.30 | 0.30 |  |
| `giftpop` | -15.9 | -23.1 | 0.36 | 0.82 |  |
| `jinglepop` | -14.5 | -16.5 | 0.30 | 0.38 |  |
| `chill` | -19.4 | -19.4 | 0.50 | 0.50 |  |
| `frostland` | -19.0 | -19.0 | 0.45 | 0.45 |  |
| `icecrack` | -25.1 | -25.1 | 0.34 | 0.34 |  |
| `fsland` | -19.7 | -19.7 | 0.50 | 0.50 |  |
| `fsbell` | -17.1 | -17.1 | 0.40 | 0.40 |  |
| `bell` | -17.1 | -17.1 | 0.34 | 0.34 |  |
| `fsfanfare` | -16.4 | -16.4 | 0.50 | 0.50 |  |
| `fsjingle` | -21.6 | -21.6 | 0.20 | 0.20 |  |
| `heartbeat` | -20.8 | -20.8 | 0.70 | 0.70 |  |
| `spin` | -20.3 | -20.3 | 0.34 | 0.34 |  |
| `skip` | -21.1 | -21.1 | 0.24 | 0.24 |  |
| `uiClick` | -28.0 | -28.1 | 0.32 | 0.33 |  |
| `uiHover` | -30.6 | -30.6 | 0.14 | 0.14 |  |
| `sliderTick` | -27.1 | -27.1 | 0.22 | 0.22 |  |
| `bet` | -25.4 | -25.7 | 0.26 | 0.27 |  |
| `toggle` | -22.9 | -23.0 | 0.26 | 0.26 |  |
| `menuOpen` | -21.0 | -21.5 | 0.26 | 0.27 |  |
| `menuClose` | -20.9 | -21.1 | 0.24 | 0.25 |  |
| `swishIn` | -26.1 | -26.1 | 0.30 | 0.30 |  |
| `swishOut` | -25.9 | -25.9 | 0.28 | 0.28 |  |
| `autoStart` | -22.7 | -22.7 | 0.26 | 0.26 |  |
| `autoStop` | -23.3 | -23.3 | 0.26 | 0.26 |  |
| `winText` | -16.0 | -19.6 | 0.30 | 0.46 |  |
| `countTick` | -26.6 | -29.5 | 0.26 | 0.37 |  |
| `countEnd` | -21.9 | -21.9 | 0.40 | 0.40 |  |
| `multSlam` | -19.2 | -21.2 | 0.62 | 0.78 |  |
| `countWhoosh` | -26.6 | -26.6 | 0.40 | 0.40 |  |
| `floatAway` | -26.2 | -26.2 | 0.36 | 0.36 |  |
| `bust` | -16.6 | -16.6 | 0.22 | 0.22 |  |
| `alertA` | -15.6 | -17.0 | 0.30 | 0.35 |  |
| `alertB` | -16.0 | -16.1 | 0.30 | 0.30 |  |
| `mediumWin` | -13.9 | -16.4 | 0.28 | 0.37 |  |
| `trophy` | -20.8 | -20.8 | 0.50 | 0.50 |  |
| `coinsRain` | -16.3 | -20.5 | 0.30 | 0.48 |  |
| `count` | -25.3 | -25.3 | 0.55 | 0.55 |  |
| `touch` | -16.1 | -16.1 | 0.40 | 0.40 |  |
| `wildLand` | - | -21.0 | new | 0.50 | new cue: loudness and level chosen to sit with its neighbours |
| `wildWin` | - | -21.0 | new | 0.50 | new cue: loudness and level chosen to sit with its neighbours |
| `lightUp_1` | - | -23.0 | new | 0.42 | new cue: loudness and level chosen to sit with its neighbours |
| `lightUp_2` | - | -22.5 | new | 0.44 | new cue: loudness and level chosen to sit with its neighbours |
| `lightUp_3` | - | -22.0 | new | 0.46 | new cue: loudness and level chosen to sit with its neighbours |
| `lightUp_4` | - | -21.0 | new | 0.50 | new cue: loudness and level chosen to sit with its neighbours |
| `lightsOut` | - | -24.0 | new | 0.36 | new cue: loudness and level chosen to sit with its neighbours |
| `hohoho` | -18.8 | -21.0 | 0.80 | 0.60 | replaces a voice: loudness and level chosen by hand, not matched |
| `merry` | -15.9 | -21.0 | 0.45 | 0.45 | replaces a voice: loudness and level chosen by hand, not matched |
| `reels` | -32.4 | -32.3 | 0.30 | 0.30 |  |
| `moneyTick` | -20.9 | -25.4 | 0.40 | 0.67 |  |
| `coins` | -21.6 | -21.5 | 0.20 | 0.20 |  |
| `sym_H2` | -16.4 | -16.4 | 0.40 | 0.40 |  |
| `sym_H3` | -17.3 | -17.3 | 0.38 | 0.38 |  |
| `sym_H4` | -19.5 | -19.5 | 0.36 | 0.36 |  |
| `sym_H6` | -16.8 | -20.9 | 0.40 | 0.64 |  |
| `sym_H7` | -16.6 | -17.8 | 0.40 | 0.46 |  |
| `sym_L6` | -16.8 | -17.0 | 0.34 | 0.35 |  |
| `sym_L7` | -16.6 | -17.3 | 0.34 | 0.37 |  |
| `sym_L8` | -17.0 | -19.6 | 0.34 | 0.46 |  |
| `sym_L9` | -16.6 | -21.3 | 0.34 | 0.58 |  |
| `sym_L10` | -16.8 | -16.8 | 0.34 | 0.34 |  |
