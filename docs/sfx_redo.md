# Mr. & Mrs. Claus: every sound effect remade (2026-12-12)

63 cues, 132 sounds, each delivered as an Opus `.ogg` and the file the page names (`.wav` or `.mp3`), under `X:/front/assets` and `X:/front/assets/xmas`. 16-bit 48 kHz WAV masters: `X:/art/sfx_masters`. The tables for wiring it in: `X:/tools/sfx/TABLES.md`. How it was made and how to remake it: `X:/tools/sfx/README.md`.

**Nobody has listened to any of this.** Every sound was generated, cut, mixed and checked by program: the checks below measure length, loudness, peaks, silence, loop seams, how speech-like a sound is and how different the takes of a cue are. None of them can say whether a sound is pleasant or right for its moment. It needs ears before it ships.

## What changed

- Before: thin synthesised bells, jingles and thumps, most cues one take, two of them a voice.
- Now: recorded-sounding foley from the sound generator (a snowed-in wooden bar: wood, snow, paper, cloth, cork, mugs, ice, the fire) for every hit, tick and whoosh, and warm mallet notes (marimba, kalimba, a wooden tongue drum, a soft celesta-like top) for everything pitched: each note a generated recording of a single note, tuned by measurement, with a quiet synthesised voice under it holding the pitch.
- No bells, no jingles or sleigh bells, no voices. Everything pitched is in C major pentatonic (C D E G A), the key measured on the music loop.
- More takes so nothing repeats: land 8, pop 5, column thud 5, line 5, giftpop 4, jinglepop 4, winText 3, spin 3, chill 3, bust 3, button click 4, bet 4, count tick 4, every symbol 2.
- New for v18: `wildLand` (3), `wildWin` (2), `lightUp_1..4`, `lightsOut` (2), `touch` (2).
- Not remade: `toss`, `together` (retired); `giftdrop`, `giftland`, `spawn` (dead code paths: see TABLES.md). `hohoho` and `merry` are dead too but were remade without a voice so no voice file stays behind.

## The board

| cue | when it plays | before | now | files | length before -> now (s) | LUFS before -> now | level before -> now |
|---|---|---|---|---|---|---|---|
| `land` | Every symbol landing - `sfx("dripLand", landRate(row, pace))`, 35 a spin, rate .81-1.28 by row and fall speed | six synthesised snow thumps, each with a bell tick (6 takes) | A symbol landing: eight soft things set down - snow patted, a knuckle on the bar, a gift box, mittens, a mallet on a wood block, a snowball, a cork, a mug (8 takes) | `xmas/sfx_c_land_<1..8>` .ogg + .mp3 | 0.17 -> 0.12 to 0.17 | -28.4 to -26.5 -> -27.3 | 0.45 -> 0.45 |
| `pop` | Each winning symbol bursting (rate .8-1.35); a Multi's neighbours filling in, ring by ring (.9 + .05 x ring); the spin count landing in the bonus intro (1.1) | one synthesised burst of packed snow with ice crystals tinkling (1 take) | A symbol bursting / a tumble: packed snow bursting, a cork, a box lid, powder (5 takes) | `xmas/sfx_c_pop_<1..5>` .ogg + .mp3 | 0.16 -> 0.14 to 0.19 | -18.5 -> -25.5 | 0.30 -> 0.67 |
| `reelThud` | A column's last tile landing (rate .96 + .02 x reel) | three soft synthesised thunks (1.5 s files, mostly tail) (3 takes) | A column landing: snow off the roof, a log on the hearth, a mittened fist, a stocking, a box - each over a log-drum body (5 takes) | `xmas/sfx_y_thud_<1..5>` .ogg + .mp3 | 1.45 to 1.51 -> 0.31 to 0.36 | -17.5 to -16.5 -> -25.7 | 0.26 -> 0.70 |
| `line` | A winning cluster lighting up, once per cluster (`sfx("line")`) | two celesta notes (synth), three takes | The cluster note, always on the root C4 (rate it up a scale): marimba, kalimba or tongue drum with its fifth or octave, a different thing knocked under each take (5 takes) | `xmas/sfx_y_line_<1..5>` .ogg + .mp3 | 0.58 -> 0.56 to 0.57 | -17.9 to -17.3 -> -17.6 | 0.30 -> 0.30 |
| `giftpop` | A Present Multi bursting open (rate 1 -> 1.25 over a round's Multis); other callers .9 - 1.7 | a lid pop, sleigh bells and a celesta run (one take) | The present Multi bursting open: the box lid off, wrapping paper torn, a ribbon, a soft pop (unpitched) (4 takes) | `xmas/sfx_w_giftpop_<1..4>` .ogg + .mp3 | 0.23 -> 0.23 to 0.24 | -15.9 -> -23.1 | 0.36 -> 0.82 |
| `jinglepop` | A multiplier's value coming out of its snow (snowRun); each free spin of the Christmas bonus (1.1) | "jin-gle bells" on a celesta in a puff of snow (one take) | A multiplier value appearing: a puff of snow and two kalimba notes up (E-G, G-A, D-G, G-C) (4 takes) | `xmas/sfx_w_jinglepop_<1..4>` .ogg + .mp3 | 0.44 -> 0.44 to 0.45 | -14.5 -> -16.5 | 0.30 -> 0.38 |
| `chill` | Each free spin of The Blizzard (.9); its line of presents (.85); a symbol shattered off the bar (1.2) | one synthesised chilly gust (1 take) | The Blizzard's cold gust: wind past the door, ice ticking, cold air (unpitched) (3 takes) | `xmas/sfx_w_chill_<1..3>` .ogg + .mp3 | 0.60 -> 0.59 to 0.60 | -19.4 -> -19.4 | 0.50 -> 0.50 |
| `frostland` | A Frost Scatter landing; each Blizzard present appearing (1 + .06 x i); the Blizzard trigger (.9) | a cold gust and a crystal shimmer (synth) (1 take) | A Frost Scatter landing: ice cracking, an icicle, a cold puff, a soft thud (unpitched) (1 take) | `xmas/sfx_w_frostland` .ogg + .wav | 0.50 -> 0.40 | -19.0 -> -19.0 | 0.45 -> 0.45 |
| `icecrack` | A frozen square cracking and growing (iceGrow), rate .92 - 1.08 | a soft synthesised crack (1 take) | A frozen square cracking: thin ice splitting (unpitched) (1 take) | `xmas/sfx_n_icecrack` .ogg + .wav | 0.17 -> 0.17 | -25.1 -> -25.1 | 0.34 -> 0.34 |
| `fsland` | A Jolly Scatter landing (1 + .09 per scatter so far); a retrigger; each free spin of the standard bonus (.8) | a sleigh-bell shake and a chime (1 take) | A Jolly Scatter landing: heavy snow coming down, a fist on the bar, a low log drum (unpitched) (1 take) | `xmas/sfx_w_fsland` .ogg + .wav | 0.62 -> 0.49 | -19.7 -> -19.7 | 0.50 -> 0.50 |
| `fsbell` + `bell` | With each Jolly Scatter landing, rated 1 / 1.26 / 1.5 / 2 / 2.52 (C E G C E) | a bell, a step higher per scatter (1 take) | The note each Jolly Scatter rings (rated C E G C E) and the count's note: marimba C4 with a kalimba octave, a mallet on a wood block (1 take) | `xmas/sfx_w_bell` .ogg + .wav | 0.60 -> 0.58 | -17.1 -> -17.1 | 0.40 -> 0.40 |
| `fsfanfare` | The third Jolly Scatter landing; the bonus trigger (1.06); the Blizzard trigger (.94); the Middle Present and the Miracle (1.12) | rising bells, sleigh bells and a ringing chord (1 take) | Three Jolly Scatters: the fire flaring, a marimba run up in open fifths, a rolled C chord, a warm glow (1 take) | `xmas/sfx_w_fsfanfare` .ogg + .wav | 1.80 -> 1.76 | -16.4 -> -16.4 | 0.50 -> 0.50 |
| `fsjingle` | With every fsfanfare (rate 1.1 - 1.2) | a sleigh-bell jingle (1 take) | With the fanfare: a flourish of wrapping paper and a small wooden rattle (unpitched) (1 take) | `xmas/sfx_x_jingle` .ogg + .wav | 0.30 -> 0.27 | -21.6 -> -21.6 | 0.20 -> 0.20 |
| `heartbeat` | The near-miss wait after two Jolly Scatters: once, then every 760 ms at 1.04 | a synthesised heartbeat (1 take) | The near-miss wait: lub-dub, a mittened fist on the bar over a low drum (1 take) | `xmas/sfx_w_heartbeat` .ogg + .wav | 0.90 -> 0.60 | -20.8 -> -20.8 | 0.70 -> 0.70 |

## The symbols

| cue | when it plays | before | now | files | length before -> now (s) | LUFS before -> now | level before -> now |
|---|---|---|---|---|---|---|---|
| `sym_H2` | A Snowman cluster lighting up (with line) | one synthesised take ("snowman") | Snowman: a boot in crunchy snow and a pat of packed snow, two low round notes C4 E4 (2 takes) | `xmas/sfx_sym_h2_<1..2>` .ogg + .mp3 | 0.75 -> 0.71 to 0.72 | -16.4 -> -16.4 | 0.40 -> 0.40 |
| `sym_H3` | A Christmas Tree cluster lighting up (with line) | one synthesised take ("tree") | Christmas Tree: a hand brushed through its branches, a kalimba run E5 G5 C6 (2 takes) | `xmas/sfx_sym_h3_<1..2>` .ogg + .mp3 | 0.80 -> 0.65 | -17.3 -> -17.3 | 0.38 -> 0.38 |
| `sym_H4` | A Reindeer cluster lighting up (with line) | one synthesised take ("reindeer") | Reindeer: two soft hoof steps on packed snow, two bouncing notes G4 C5 (2 takes) | `xmas/sfx_sym_h4_<1..2>` .ogg + .mp3 | 0.50 -> 0.56 to 0.57 | -19.5 -> -19.5 | 0.36 -> 0.36 |
| `sym_H6` | A Gingerbread Man cluster lighting up (with line) | one take ("yippee") | Gingerbread Man: a crisp cookie snapped, two playful notes A4 C5 (or a skip up A3 C5 A5) (2 takes) | `xmas/sfx_sym_h6_<1..2>` .ogg + .mp3 | 0.67 -> 0.60 | -16.8 -> -20.9 | 0.40 -> 0.64 |
| `sym_H7` | A Stuffed Stocking cluster lighting up (with line) | one take ("thuds") | Stuffed Stocking: the stocking and its wooden toys dropped, two soft notes D G (marimba D4 G4 / tongue drum D3 G3) (2 takes) | `xmas/sfx_sym_h7_<1..2>` .ogg + .mp3 | 0.62 -> 0.59 | -16.6 -> -17.8 | 0.40 -> 0.46 |
| `sym_L6` | An Ace cluster lighting up (with line) | one take ("bubbles") | Ace: a cocoa mug set on the bar, one note D (kalimba D5 / tongue drum D4) (2 takes) | `xmas/sfx_sym_l6_<1..2>` .ogg + .mp3 | 0.44 -> 0.42 | -16.8 -> -17.0 | 0.34 -> 0.35 |
| `sym_L7` | A King cluster lighting up (with line) | one take ("ding") | King: a cork pulled, one note C (kalimba C5 / tongue drum C4) (2 takes) | `xmas/sfx_sym_l7_<1..2>` .ogg + .mp3 | 0.44 -> 0.42 | -16.6 -> -17.3 | 0.34 -> 0.37 |
| `sym_L8` | A Queen cluster lighting up (with line) | one take ("wool") | Queen: two wool mittens patted together, one note A (kalimba A4 / tongue drum A3) (2 takes) | `xmas/sfx_sym_l8_<1..2>` .ogg + .mp3 | 0.44 -> 0.42 | -17.0 -> -19.6 | 0.34 -> 0.46 |
| `sym_L9` | A Jack cluster lighting up (with line) | one take ("snowflake") | Jack: a playing card snapped down on the bar, one note G (kalimba G4 / tongue drum G3) (2 takes) | `xmas/sfx_sym_l9_<1..2>` .ogg + .mp3 | 0.44 -> 0.42 | -16.6 -> -21.3 | 0.34 -> 0.58 |
| `sym_L10` | A Ten cluster lighting up (with line) | one take ("wreath") | Ten: a knuckle on the bar top, one note E (kalimba E4 / tongue drum E3) (2 takes) | `xmas/sfx_sym_l10_<1..2>` .ogg + .mp3 | 0.44 -> 0.42 | -16.8 -> -16.8 | 0.34 -> 0.34 |

## The spin and the HUD

| cue | when it plays | before | now | files | length before -> now (s) | LUFS before -> now | level before -> now |
|---|---|---|---|---|---|---|---|
| `spin` | Spin pressed; every free spin starting | sleigh bells shaken with a gust of snowy wind (one take) | Spin: a knock on the bar, a swish of cloth or snow, a low warm marimba note far under it (3 takes) | `xmas/sfx_c_spin_<1..3>` .ogg + .mp3 | 0.34 -> 0.34 | -20.3 -> -20.3 | 0.34 -> 0.34 |
| `skip` | Skip pressed, or the board clicked, during a spin | a synthesised brush of snow (2 takes) | Skip: a quick brush of snow (2 takes) | `xmas/sfx_y_skip_<1..2>` .ogg + .mp3 | 0.16 -> 0.17 | -21.1 to -21.0 -> -21.1 | 0.24 -> 0.24 |
| `uiClick` | Any button pressed, under its own note (.85 on the spin button) | three clicks kept from the street game (3 takes) | Any button: a fingertip on a wooden box, a cork, a wooden latch, an abacus bead (4 takes) | `sfx_ui_click_<1..4>` .ogg + .wav | 0.06 to 0.08 -> 0.07 | -29.6 to -26.5 -> -28.1 | 0.32 -> 0.33 |
| `uiHover` | A mouse pointer arriving on a button | two faint ticks kept from the street game (2 takes) | Pointer arriving on a button: a faint soft tick (2 takes) | `sfx_ui_hover_<1..2>` .ogg + .wav | 0.03 to 0.04 -> 0.03 | -32.8 to -28.3 -> -30.6 | 0.14 -> 0.14 |
| `sliderTick` | A volume bar moving a notch (rate .85 - 1.2 with the level) | two ticks kept from the street game (2 takes) | Volume bar notch: a small wooden tick (2 takes) | `sfx_slider_tick_<1..2>` .ogg + .wav | 0.04 to 0.06 -> 0.05 | -27.2 to -27.0 -> -27.1 | 0.22 -> 0.22 |
| `bet` | Bet + (1.22) and - (.8); a Bonus panel choice and a win screen closing (1.1); the SFX bar let go (1) | a glockenspiel tink on a wooden tap (synth) (3 takes) | Bet + / - and the panel choices: a wooden bead or tap with a short kalimba C5 inside it (4 takes) | `xmas/sfx_y_tink_<1..4>` .ogg + .mp3 | 0.09 -> 0.10 | -25.8 to -24.9 -> -25.7 | 0.26 -> 0.27 |
| `toggle` | Rapid switched on or off | a latch and a tiny bell (synth) (2 takes) | Rapid on / off: a wooden latch and a tiny kalimba E5 (2 takes) | `xmas/sfx_y_toggle_<1..2>` .ogg + .mp3 | 0.15 -> 0.14 | -23.0 to -22.9 -> -23.0 to -22.9 | 0.26 -> 0.26 |
| `menuOpen` | A panel or menu opening (with swishIn under it) | a shimmer of sleigh bells, three bells up (2 takes) | A panel opening: a wooden click, two kalimba notes up G5 C6 (2 takes) | `xmas/sfx_y_open_<1..2>` .ogg + .mp3 | 0.12 -> 0.17 to 0.18 | -21.1 to -21.0 -> -21.5 | 0.26 -> 0.27 |
| `menuClose` | A panel or menu closing (with swishOut under it) | three bells down (2 takes) | A panel closing: a drawer pushed shut, two notes down C6 G5 (2 takes) | `xmas/sfx_y_close_<1..2>` .ogg + .mp3 | 0.12 -> 0.17 to 0.18 | -20.9 -> -21.1 | 0.24 -> 0.25 |
| `swishIn` | Under every menuOpen | a synthesised swish (2 takes) | Under every menu opening: a scarf through the air, rising (2 takes) | `sfx_swish_in_<1..2>` .ogg + .wav | 0.24 to 0.54 -> 0.25 to 0.47 | -27.2 to -25.1 -> -26.1 | 0.30 -> 0.30 |
| `swishOut` | Under every menuClose | a synthesised swish (2 takes) | Under every menu closing: a scarf through the air, falling away (2 takes) | `sfx_swish_out_<1..2>` .ogg + .wav | 0.41 to 0.55 -> 0.40 to 0.47 | -26.3 to -25.6 -> -25.9 | 0.28 -> 0.28 |
| `autoStart` | Autoplay starts | three bells up (1 take) | Autoplay on: a latch, three kalimba notes up C5 E5 G5 (1 take) | `xmas/sfx_y_auto_on` .ogg + .mp3 | 0.23 -> 0.22 | -22.7 -> -22.7 | 0.26 -> 0.26 |
| `autoStop` | Autoplay stops | three bells down (1 take) | Autoplay off: a latch, three kalimba notes down G5 E5 C5 (1 take) | `xmas/sfx_y_auto_off` .ogg + .mp3 | 0.23 -> 0.22 | -23.3 -> -23.3 | 0.26 -> 0.26 |

## The win presentation

| cue | when it plays | before | now | files | length before -> now (s) | LUFS before -> now | level before -> now |
|---|---|---|---|---|---|---|---|
| `winText` | The win figure popping up on the board | a run up the glockenspiel and a puff of jingle (2 takes) | The win figure popping up: a card flicked, a cork or a ribbon, three quick notes up (3 takes) | `xmas/sfx_y_winpop_<1..3>` .ogg + .mp3 | 0.12 to 0.13 -> 0.23 | -17.2 to -14.8 -> -19.6 | 0.30 -> 0.46 |
| `countTick` | The win figure counting: each change of the figure, at most one per 70 ms | three ticks kept from the street game (3 takes) | The win figure counting: one small wooden tick (4 takes) | `sfx_count_tick_<1..4>` .ogg + .wav | 0.02 to 0.06 -> 0.05 | -27.6 to -26.0 -> -29.5 | 0.26 -> 0.37 |
| `countEnd` | The win figure landing | a register ka-chunk and a bell (1 take) | The figure lands: a cocoa mug set on the bar, C G C rolled on the marimba, a kalimba E (1 take) | `sfx_count_end_1` .ogg + .wav | 0.70 -> 0.66 | -21.9 -> -21.9 | 0.40 -> 0.40 |
| `multSlam` | x<N> slamming onto the win figure | three slams kept from the street game (3 takes) | x<N> slamming onto the figure: a fist, a log or a mug down hard, a low boom (3 takes) | `sfx_mult_slam_<1..3>` .ogg + .wav | 0.30 to 0.43 -> 0.29 to 0.35 | -19.5 to -18.7 -> -21.2 | 0.62 -> 0.78 |
| `countWhoosh` | The figure climbing again after the slam (rate up to 1.4) | a rising synthesised whoosh (2 takes) | The figure climbing after the slam: wind and air swelling to the end (unpitched) (2 takes) | `sfx_count_whoosh_<1..2>` .ogg + .wav | 1.40 -> 1.27 | -27.4 to -25.9 -> -26.6 | 0.40 -> 0.40 |
| `floatAway` | The figure floating down into the bar's WIN | a falling synthesised whoosh (2 takes) | The figure floating into the bar: falling air, a scarf, three kalimba notes down (2 takes) | `sfx_float_away_<1..2>` .ogg + .wav | 1.80 -> 1.55 to 1.56 | -26.4 to -25.9 -> -26.2 | 0.36 -> 0.36 |
| `bust` | A spin ending with Multis on the board and no win | a soft falling "aww" (synth) (2 takes) | Multis with nothing to multiply: two soft notes falling, the last one drooping, something settling (3 takes) | `xmas/sfx_y_bust_<1..3>` .ogg + .mp3 | 0.57 -> 0.56 | -16.7 to -16.6 -> -16.6 | 0.22 -> 0.22 |
| `alertA` | The 3rd, 9th, 15th ... Multi of a round; a whole board of presents | sleigh bells and a celesta climbing over them (1 take) | Every third Multi / a board of presents: marimba arpeggio C E G C, paper fluttering (1 take) | `xmas/sfx_y_alert_1` .ogg + .mp3 | 0.63 -> 0.61 | -15.6 -> -17.0 | 0.30 -> 0.35 |
| `alertB` | The 6th, 12th ... Multi of a round; a row of presents | the same, another take | Every sixth Multi / a row of presents: marimba arpeggio D G A D, paper fluttering (1 take) | `xmas/sfx_y_alert_2` .ogg + .mp3 | 0.63 -> 0.61 | -16.0 -> -16.1 | 0.30 -> 0.30 |
| `mediumWin` | Win screen: each mark (Big / Mega / Xtreme) rings, rated 1 / 1.22 / 1.5 today; each cuts the one before | handbells and a celesta flourish (3.8 s) (1 take) | Win screen mark: a marimba run up in open fifths, a tremolo roll on C5 G5 dying away, a warm glow, paper confetti (1 take) | `xmas/sfx_y_mark` .ogg + .mp3 | 3.77 -> 2.52 | -13.9 -> -16.4 | 0.28 -> 0.37 |
| `trophy` | TOTAL WIN arriving at the end of a bonus | a peal of bells down the scale onto a ringing chord (1 take) | TOTAL WIN: a log on the hearth, the kalimba walking down onto a warm marimba C chord, the fire catching (1 take) | `xmas/sfx_y_total` .ogg + .mp3 | 2.00 -> 1.89 | -20.8 -> -20.8 | 0.50 -> 0.50 |
| `coinsRain` | With trophy, at TOTAL WIN | a long fall of twinkles and jingles (1 take) | With TOTAL WIN: wooden beads poured out, paper confetti, kalimba notes sprinkling down (1 take) | `xmas/sfx_y_shower` .ogg + .mp3 | 1.60 -> 1.55 | -16.3 -> -20.5 | 0.30 -> 0.48 |
| `count` | The bonus intro counting its spins up, one per number (rate .9 - 1.4) | one bell tick per spin counted (1 take) | The bonus intro counting its spins: an abacus bead clacked along (unpitched) (1 take) | `xmas/sfx_c_count` .ogg + .wav | 0.13 -> 0.07 | -25.3 -> -25.3 | 0.55 -> 0.55 |

## The features (new in v18 unless said)

| cue | when it plays | before | now | files | length before -> now (s) | LUFS before -> now | level before -> now |
|---|---|---|---|---|---|---|---|
| `touch` | Mrs. Claus's Touch starting (clausTouchFx), before the card symbols turn | a soft synthesised sweep (one take) | Mrs. Claus's Touch: a warm sweep up the kalimba and celesta over a scarf's swish, a glow (2 takes) | `xmas/sfx_n_touch_<1..2>` .ogg + .mp3 | 0.85 -> 0.95 to 0.96 | -16.1 -> -16.1 | 0.40 -> 0.40 |
| `wildLand` | NEW (v18): a Star Wild landing | did not exist | A Star Wild landing: a mallet on wood, one warm kalimba note (G4 / C5 / E5) with its octave, paper glitter (3 takes) | `xmas/sfx_wild_land_<1..3>` .ogg + .mp3 | - -> 0.59 to 0.60 | - -> -21.0 | - -> 0.50 |
| `wildWin` | NEW (v18): a Star Wild joining a winning cluster (with line and the symbol's own sound) | did not exist | A Star Wild joining a win: notes up to C6 (G5 C6, or C5 G5 C6), a celesta shimmer, paper glitter (2 takes) | `xmas/sfx_wild_win_<1..2>` .ogg + .mp3 | - -> 0.56 to 0.57 | - -> -21.0 | - -> 0.50 |
| `lightUp_1` | NEW (v18): the first win in a row - the frame's string lights switch on one step | did not exist | The frame lights, step 1: a Bakelite switch and marimba E4 (1 take) | `xmas/sfx_light_up_1` .ogg + .mp3 | - -> 0.53 | - -> -23.0 | - -> 0.42 |
| `lightUp_2` | NEW (v18): the second win in a row - one step further | did not exist | The frame lights, step 2: a Bakelite switch and marimba G4 (1 take) | `xmas/sfx_light_up_2` .ogg + .mp3 | - -> 0.58 | - -> -22.5 | - -> 0.44 |
| `lightUp_3` | NEW (v18): the third win in a row | did not exist | The frame lights, step 3: a Bakelite switch and marimba A4 (1 take) | `xmas/sfx_light_up_3` .ogg + .mp3 | - -> 0.63 | - -> -22.0 | - -> 0.46 |
| `lightUp_4` | NEW (v18): the fourth win in a row (and any after it) - all the lights | did not exist | The frame lights, step 4: a Bakelite switch and marimba C5 over a full C chord (1 take) | `xmas/sfx_light_up_4` .ogg + .mp3 | - -> 0.91 | - -> -21.0 | - -> 0.50 |
| `lightsOut` | NEW (v18): the spin ends and the lights settle back (only if any were lit) | did not exist | The lights settling back: a soft switch, three notes stepping down and away C5 A4 G4 (2 takes) | `xmas/sfx_lights_out_<1..2>` .ogg + .mp3 | - -> 0.55 | - -> -24.0 | - -> 0.36 |
| `hohoho` | Santa stirring: reached only through santaWake("hohoho") (the bonus trigger, Santa's Sack, his Toss). Dead once santaWake goes | a voice: "Ho ho ho!" (1 take) | In place of Santa's voice: a fist settling on the bar, three low marimba notes down G3 E3 C3, the fire (1 take) | `xmas/sfx_w_hohoho` .ogg + .wav | 2.98 -> 1.66 | -18.8 -> -21.0 | 0.80 -> 0.60 |
| `merry` | No call site in the page as read (santaWake("merry") is never called). Kept only so no voice file is left behind | a voice: "Merry Christmas!" (1 take) | In place of his "Merry Christmas": four warm notes up, a C chord glowing, the fire (1 take) | `xmas/sfx_w_merry` .ogg + .wav | 2.20 -> 1.85 | -15.9 -> -21.0 | 0.45 -> 0.45 |

## The loops

| cue | when it plays | before | now | files | length before -> now (s) | LUFS before -> now | level before -> now |
|---|---|---|---|---|---|---|---|
| `reels` | Loop under the falling reels for the whole reveal, its rate following their speed (.55 - 1.5) | a 0.68 s loop kept from the street game (1 take) | Loop under the falling reels: a wooden sled sliding over packed snow, a low rumble (seamless 2.0 s) (1 take) | `sfx_reels` .ogg + .wav | 0.68 -> 2.00 | -32.4 -> -32.3 | 0.30 -> 0.30 |
| `moneyTick` | Loop under every counting figure: the balance (level x .4), the bonus total (x .3), the win screen (rate .72 - 1.95) | a 2.74 s ticker loop kept from the street game (1 take) | Counter ticker loop: thirty small wooden ticks, a deeper one every tenth (seamless 2.7 s) (1 take) | `sfx_money_tick` .ogg + .wav | 2.74 -> 2.70 | -20.9 -> -25.4 | 0.40 -> 0.67 |
| `coins` | Loop under the bonus tally counting up (rate .75 - 1.55) | a 0.8 s loop of jingles (1 take) | Bonus tally loop: wooden beads tumbling (seamless 1.6 s) (1 take) | `xmas/sfx_y_coins` .ogg + .wav | 0.80 -> 1.60 | -21.6 -> -21.5 | 0.20 -> 0.20 |

Level: the cue's level in the page (0-1). Where the new files are quieter than the old (a short recorded hit cannot be pressed to the loudness of a synthesised tone under the same -6 dBFS ceiling without being crushed) the level goes up by the same amount, so the cue plays as loud as it did.

## What was checked

- Decoding: all 132 sounds decode in both formats (264 files) with ffmpeg. Opus and WAV copies are the master's length to the sample; an MP3 is within 60 ms.
- Peaks: masters -6.30 dBFS at most; Opus copies -6.00; fallbacks -6.16. Nothing clips.
- Loudness of each copy against its master: Opus within 0.62 dB, fallback within 0.49 dB.
- Silence: 129 of 129 one-shot masters start and end on exact digital zero.
- Speech: the highest speech score of any delivered sound is 0.050, of any generated take used 0.052 (a take is rejected over 0.08; real speech scores about 0.18-0.20).
- Loop seams (step: the jump across the join over the 99.9th percentile jump inside the loop; click: >5 kHz energy at the join against the loudest 3 ms elsewhere; level: the 30 ms either side against the largest such change inside):

| loop | frames at 48 kHz | master | .wav | Opus |
|---|---|---|---|---|
| `reels` | 96000 | step 0.013, click -7.09 dB, level 0.052 | step 0.013, click -7.09 dB, level 0.052 | step 0.008, click -6.96 dB, level 0.008 |
| `moneyTick` | 129600 | step 0.031, click -41.86 dB, level 0.718 | step 0.031, click -41.86 dB, level 0.718 | step 0.029, click -41.61 dB, level 0.745 |
| `coins` | 76800 | step 0.315, click -3.17 dB, level 0.452 | step 0.315, click -3.17 dB, level 0.452 | step 0.402, click -3.14 dB, level 0.451 |

- Takes: 129 pairs of takes compared in 38 cues (`distinct.py`). A pair is "near alike" if its waveforms cross-correlate over 0.7 or its band spectrograms differ by no more than the same take played 6% faster. Near-alike pairs: 0.

| cue | takes | least different pair (dB) | same take 6% faster (dB) | highest cross-correlation |
|---|---|---|---|---|
| `land` | 8 | 6.21 | 3.10 | 0.54 |
| `pop` | 5 | 8.14 | 3.36 | 0.32 |
| `reelThud` | 5 | 8.81 | 3.90 | 0.30 |
| `line` | 5 | 5.99 | 5.55 | 0.68 |
| `giftpop` | 4 | 8.92 | 3.79 | 0.27 |
| `jinglepop` | 4 | 8.59 | 5.25 | 0.43 |
| `chill` | 3 | 5.52 | 4.69 | 0.10 |
| `spin` | 3 | 6.67 | 3.87 | 0.30 |
| `skip` | 2 | 8.46 | 5.33 | 0.12 |
| `uiClick` | 4 | 7.42 | 2.80 | 0.68 |
| `uiHover` | 2 | 11.44 | 4.03 | 0.31 |
| `sliderTick` | 2 | 14.44 | 1.97 | 0.14 |
| `bet` | 4 | 7.36 | 3.76 | 0.56 |
| `toggle` | 2 | 12.00 | 3.50 | 0.28 |
| `menuOpen` | 2 | 11.65 | 5.70 | 0.25 |
| `menuClose` | 2 | 11.14 | 5.24 | 0.23 |
| `swishIn` | 2 | 15.94 | 3.00 | 0.54 |
| `swishOut` | 2 | 8.02 | 3.49 | 0.13 |
| `winText` | 3 | 8.69 | 4.54 | 0.57 |
| `countTick` | 4 | 5.39 | 2.09 | 0.45 |
| `multSlam` | 3 | 9.29 | 4.23 | 0.41 |
| `countWhoosh` | 2 | 5.42 | 4.27 | 0.07 |
| `floatAway` | 2 | 4.81 | 4.18 | 0.10 |
| `bust` | 3 | 10.92 | 4.96 | 0.60 |
| `touch` | 2 | 7.55 | 4.09 | 0.35 |
| `wildLand` | 3 | 11.70 | 5.55 | 0.12 |
| `wildWin` | 2 | 9.79 | 5.59 | 0.63 |
| `lightsOut` | 2 | 7.85 | 5.10 | 0.62 |
| `sym_H2` | 2 | 7.51 | 4.81 | 0.60 |
| `sym_H3` | 2 | 15.02 | 5.33 | 0.61 |
| `sym_H4` | 2 | 9.48 | 4.19 | 0.52 |
| `sym_H6` | 2 | 14.78 | 5.84 | 0.35 |
| `sym_H7` | 2 | 11.01 | 4.74 | 0.06 |
| `sym_L6` | 2 | 13.53 | 4.78 | 0.22 |
| `sym_L7` | 2 | 18.32 | 5.46 | 0.20 |
| `sym_L8` | 2 | 15.09 | 5.10 | 0.20 |
| `sym_L9` | 2 | 14.10 | 4.45 | 0.20 |
| `sym_L10` | 2 | 17.39 | 4.77 | 0.13 |

- Cost: 318 calls to the sound generator returned audio, $2.7246 in all; 1 more call failed and cost nothing (the provider refused the result). Budget: $6.
