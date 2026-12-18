# Changelog

## v2.3 - Mr. & Mrs. Claus (2026-12-17)

Every symbol on the board is redrawn and comes to life.

- All 15 board symbols are new pictures in one bold, glossy sticker style: Santa's Sack, the Snowman, Christmas Tree,
  Reindeer, Gingerbread Man, Stuffed Stocking, the Present Multi, the Wild, the two scatters, and the A, K, Q, J and 10
  in lettering of their own (a dripping red A, a green K wrapped in lights, an icy violet Q, a gold J with a bow, an ice
  10 in a Santa hat).
- Every symbol is cut into parts on a skeleton, and each has its own five animations: a drop as it lands, an idle at
  rest, a line hit when it wins, a charge when a multiplier lands on it, and a pop when it is cleared. The pop is new:
  a cleared symbol bursts and shrinks away instead of simply vanishing.
- The Jolly Scatter (FS), the Frost Scatter (XFS) and the Wild each stand in a rounded box of their own (candy cane,
  ice, and gold wrapped in Christmas lights), and their letters jump out of the box.
- The Wild is now a gold WILD in a box of lights (no more star), and is called simply Wild.
- Santa's Sack collects the board again with the animated symbols: each one flies into the open sack.
- Math unchanged (v18).

## v2.2 - Mr. & Mrs. Claus (2026-12-16)

Every square spins like a little slot reel.

- Each brown well is now its own reel window. While a spin runs, the symbols turn on a drum inside the well's opening
  only (never over the green of the board), curving away and darkening toward its top and bottom edges. Each well kicks
  back, whirls up to speed and stops with a clunk and a small kick past its stop; the columns stop left to right, each
  from the top down. A reel held for a near miss keeps spinning under the gold and rolls in slowly.
- The motion blur follows each symbol's speed frame by frame, growing and fading smoothly instead of switching on and off.
- Tumbles roll the same way: a square that changes rolls its new symbol down into its own well.
- The symbols are less still: every one breathes slowly at rest, each on its own timing, and their idle animations play
  about half again as often.
- Phones show no characters: neither Santa nor Mrs. Claus, upright or sideways (desktop and the pop-out sizes keep them).
- Math unchanged (v18).

## v2.1 - Mr. & Mrs. Claus (2026-12-13)

More to play for, a board with a back to it, and every sound and symbol move redone.

- Santa's Toss is gone, and Together with it: Santa sleeps at the bar and no longer throws presents. Present Avalanche stays.
- New: the Star Wild. It counts as any paying symbol, so it joins clusters together, and one Star Wild can be part of two
  different clusters at once. A group of Star Wilds alone wins nothing.
- New: Light Up. Every board in a row that wins in the same spin makes the Cluster Drops bigger (x1.25 to x2 on the first
  win, then x2 to x4, x3 to x8, and x5 to x20 from the fourth win on), and a garland over the board switches on one more
  bulb each time. Every spin and every free spin starts again at the first step. Not in The Blizzard.
- Mrs. Claus's Touch now always makes a winning cluster (about 1 base spin in 60; it used to come twice as often and win
  a third of the time).
- The board has a background again: a drawn evergreen panel behind the squares in the base game, a cranberry quilt in
  Christmas Morning and dark night glass in The Blizzard. The squares are new carved wells.
- The five card symbols (A, K, Q, J, 10) are redrawn, and the picture symbols now stand a little larger than the letters.
- Every sound effect is remade: 63 effects in 132 takes, so the same landing, pop or win sound no longer repeats, and
  the cluster note climbs through a run of wins. Still wood, snow, paper and warm marimba; no bells, jingles or voices.
  The music loop is unchanged.
- Symbol animation is smoother: a tile lands, lights, strains and bursts from the pose it is in instead of cutting from
  one move to the next, its neighbours give a little when it lands or bursts, a cluster lights from its middle out, and
  the symbols' own clips blend into each other. Nothing grows or shrinks by more than 8% between two frames.
- Fixed: the BONUS sign was half hidden behind the bar at the two small pop-out sizes (400x225 and 800x450).
- Rules page: Christmas Morning's 15 free spins for 5 or more Jolly Scatters are now stated (the math already gave
  them), The Blizzard's buy says 10, 12, 15 or 17 free spins, and the Star Wild and Light Up are described.
- Math v18: every mode 96.70% RTP, max win 10,000x, a base spin wins about 1 time in 2.5 (as before). 300,000 base
  rounds and 100,000 rounds for each buy. The source is in `mathsrc/`.

## v2.0 - Mr. & Mrs. Claus (2026-12-01)

A full rework after the first review.

- The board is 7 across and 5 down, see-through, with the multipliers shown as small badges over the symbols.
- 10 paying symbols: Snowman, Christmas Tree, Reindeer, Gingerbread Man, Stuffed Stocking, A, K, Q, J, 10. The Candy Cane,
  Jingle Bell and Holly are gone, so clusters land more often: about 1 base spin in 2.5 wins (was 1 in 3.2).
- New in the base game: Santa's Toss (Santa wakes at the bar and throws 1-3 presents onto the board), Mrs. Claus's Touch
  (every copy of one card symbol turns into one high symbol) and Together (both on one spin: every value laid that spin is
  doubled). They replace Present Line. Santa's Sleigh, Santa's Sack and the Middle Present are gone. Present Avalanche stays.
- The Blizzard plays differently now: the squares a present bursts onto freeze, and each one grows by +5 every time a
  winning cluster lands on it. Snowed In and Christmas Morning are as before.
- The Christmas Miracle always pays: it never lands without a winning cluster.
- New Mr. and Mrs. Claus drawings, a new window scene, Christmas lights, a grey glass bar, the Smukiez opening ident.
- Christmas Morning's fire is animated. TOTAL WIN and the big-win pop-ups are new ("Frosted Ice"): large icy numbers over a
  dimmed game with falling snow, no icon rain.
- "Line Drops" are now called Cluster Drops.
- Sounds: every bell, jingle and voice line was replaced by softer wood, snow and marimba sounds; background music added.
- Math v17: every mode 96.70% RTP, max win 10,000x.

## v1.7 - Mr. & Mrs. Claus (2026-11-09)

- The win amount that pops up over a winning cluster's line is now in the multipliers' own colours: the green of the
  smallest multiplier while it counts, and when Multis pay into the cluster, the figure and its "x" tag turn the very
  colour that multiplier wears on the board (green, yellow, orange, red, blue, violet as it gets bigger).
- The bar's WIN goes up the moment each win amount flies down into it, one cluster at a time, instead of waiting for
  the spin to finish; in a bonus each one raises the bonus's running total the same way.

## v1.6 - Mr. & Mrs. Claus (2026-11-09)

- The loading screen opens with the SMUKIEZ studio ident, in black and white: the SMUKIEZ letters drop out of the
  dark one by one and land with a bounce, the swash sweeps in, the seal stamps on, the glow comes up and a small
  "© 2026 Smukiez" line rolls up; then it lifts away into the Mr. & Mrs. Claus logo and loading bar as before. Taken
  from the studio's other game; silent, as the browser plays no sound before the player's first press.

## v1.5 - Mr. & Mrs. Claus (2026-11-06)

A new Mrs. Claus and a cleaner Blizzard. Math unchanged (v14).

**Mrs. Claus**
- A brand-new Mrs. Claus in the bar: a slimmer, flirty pin-up in a short red velvet dress with fur trim, striped
  thigh-high stockings and heels, legs crossed, rocking in her chair with a mug of cocoa in both hands. No quilt, no
  knitting.
- The cocoa's steam rises off the mug in soft wisps that sway and fade, rocking with her.
- Both eyes open: she blinks every few seconds and winks now and then.
- The side table keeps its jar of gingerbread cookies; the glass of milk is gone.

**The bar**
- Santa sits a little further left on his stool.

**The Blizzard**
- The snowflakes painted into its background picture are gone (they never moved); only the falling snow is left.

## v1.4 - Mr. & Mrs. Claus (2026-11-06)

After engine.io's first review (rated 60, not approved): a visual overhaul and animation polish, fewer symbols and
simpler bonuses.

**Math v14**
- The Snowball, the Ornament and the Icicle are gone: 13 paying symbols instead of 16. Their places on the reels are
  shared out among the others, and the paytable comes down to match (the clusters are bigger and more frequent).
- The normal bonus is now **Snowed In**: 3 Jolly Scatters, 10 free spins (bought, it always lands exactly 3). 4 or 5
  Jolly Scatters are always **Christmas Morning** (bought, it lands 4 or 5).
- No bonus has a feature of its own on its free spins any more: no sleigh drops in Snowed In, no presents thrown by
  Santa in Christmas Morning (which now starts with 5 to 8 presents open), and The Blizzard is a normal bonus with
  every present x20 or more (no Present Bar, no pop-in presents, no Present Line). The base game's sleigh stays.
- Re-simulated and re-optimised: every mode RTP 96.7%, max win 10,000x.

**The board**
- A solid board of the game's own planks, every square the same carved well; the symbols are about 15% bigger.
- A multiplier's snow fills its whole square.
- A winning cluster lights up its wells in gold as it pays, and snow puffs up where the bottom row lands.

**The bar and the shop**
- The bottom bar is a painted wooden sign; its figures are lettered in the game's heavy face, cream with an ink
  outline, the WIN in gold.
- Bonus Buy hangs like the opening screen's banners: a cloth in each bonus's colour on a snowy rod, its scene framed at
  the top, a wooden GET (CONFIRM turns it red), and a wooden balance and bet bar.
- The lettering in the game is Grandstander, a hand-drawn cartoon face (Luckiest Guy and Fredoka are gone from the
  game's screens; only the info page's small print keeps a plain face).

**Scenes**
- Snowed In has its own candy-cane title.
- Christmas Morning is the cabin's living room on its own, and The Blizzard the storm on its own: no Mr. and Mrs. Claus
  in either, nor at the bar while a bonus's TOTAL WIN is up.
- The Blizzard's snow is driven hard across the screen; the frost frame is gone, and more snowy pines stand round the
  street.
- At the bar, the elf and the spilled glass of milk are gone, and Santa sleeps on (he no longer looks up).

- Every multiplier's snow square is the same one, as bright under a symbol as bare.
- The Blizzard's background has no painted, standing-still snowflakes, and its storm stays behind the board.
- Christmas Morning has no big sunbeam across the room.

**Info page** - rewritten against the game as it is now: the new paytable (the Wreath centred in its last row), the
three bonuses on cards with their shop pictures and how each starts, the special symbols with the game's own pictures,
the shop, and nothing that is no longer in the game.

## v1.3 - Mr. & Mrs. Claus (2026-11-05)

Front only (math v12 unchanged).

**The bar and the shop**
- The bottom bar is stretched out, with WIN always in its middle (gold, dim at 0.00). Each cluster's win figure is pulled
  down off the board into it, and WIN pops and counts up as it lands. Balance and WIN shrink together only when they must.
- Bonus Buy is a shop of four cards - Bonus, Christmas Morning, The Blizzard, Christmas Miracle - each with its own
  Christmas scene and icon, a heat rating in snowflakes, the max win, the price at the current bet, and GET, which asks
  once more (CONFIRM) before it buys. Balance and bet sit in a bar under the cards.
- In a bonus the plate shows the free spins only; the bar's WIN carries the money (Big / Mega / Xtreme / Total Win stay).

**The board**
- A multiplier's value sits on a splat of snow (six of them, picked at random) instead of a plain square, and pops in
  only once the tile over it has finished exploding.
- The lean-in zoom for a third Jolly Scatter eases in and out (it was snapping), the camera goes home while the bonus
  intro has the screen dark, and the board glides back to size as a bonus ends.

**Phones and speed**
- Santa stands beside the sign with a mug of milk on a phone held upright; the Bonus button and Santa are always on
  screen there; no Claus in the bonuses on a phone; the wall is cut to its middle on narrow phones.
- The animated symbols draw on one canvas each; the candy-cane frame is drawn once; the characters stop drawing while
  off screen or behind a bonus scene; the bonuses' snow, blizzard, wind, confetti and window snow are canvas particles
  (Christmas Morning went from ~200 running animations to ~17, The Blizzard from ~360 to ~11); no filter on the board
  in the bonuses; the spin arrows turn on the compositor.
- The TOTAL WIN numerals no longer squeeze on narrow screens.

## v1.2 - Mr. & Mrs. Claus (2026-11-01)

**Math v12: The Blizzard** - every present in it is x20 or more (x20 to x1000; the pop-in present x20 or x50), with far
fewer of them: about 11 a bonus instead of ~55, so wins come bigger and less often. Price still x400, every mode RTP 96.7%,
max win 10,000x. The base game's natural Blizzards play the same rules.

**Front**
- The Icicle symbol (one cartoon icicle) in place of the ice block.
- The bar elf has new faces: wide-eyed on big wins, laughing on wins, wincing on a miss, a sly look at sleeping Santa and a
  whistle (with notes) between spins.
- The opening screen's six plates in two rows of three; the milk glass beside Santa's shoulder.
- The bonus cards: a foil shine, twinkling stars (snowflakes on The Blizzard), a glow under each picture, golden rays behind
  the Christmas Miracle, the prices on gold plates.
- The bonus TOTAL WIN no longer flickers while counting or blinks out before TOTAL WIN; Santa sleeps through it.
- The information page brought up to date (The Blizzard's x20 presents, the Present Bar, the Christmas Miracle staying on).

## v1.1 - Mr. & Mrs. Claus (2026-10-31)

**New**
- The Christmas Miracle (x600 buy): one base spin on a board whose 49 squares all start at x500. Clusters pay through
  the sum of their squares, so the smallest win is 1,000x; a spin with no cluster pays nothing. Once bought it stays on
  for every spin until the player turns it off with the gold "Miracle on" badge, and its title screen plays only once.
- The Middle Present: the centre square wears a candy-cane border, and a present on it adds its value to every square.
- Christmas Morning: a new Mrs. Claus seated in her rocking chair, opening a present on her lap.
- Bonus panel: the chosen bonus gets a thick gold outline and a ray of light behind it.
- The bar: milk and chocolate milk drip from the two taps; a pile of wrapped presents in place of the kegs.
- The Total Win figure sits on a bank of snow that stretches to fit the number.

**Math (v11b; every mode RTP 96.7%, max win 10,000x)**
- Santa's Wake-Up removed; every winning symbol leaves a multiplier on its square.
- Sleigh Ride: the sleigh drops a x10, x20 or x50 present on about every other free spin.
- Christmas Morning: every present x5 or more; Santa throws x10+ presents on about two free spins in three.
- 3 Jolly Scatters in the base game start the Sleigh Ride, 4 or more start Christmas Morning; retriggers +5/+7/+10.
- New mode `miracle` (cost 600).

## v1.0 - Mr. & Mrs. Claus (2026-10-30)

Mr. & Mrs. Claus: a 7x7 cluster-pays Christmas slot for Stake Engine, drawn in a cartoon style.

**What's in this build**
- Santa asleep at the bar: he wakes for "Ho ho ho" when 3+ Jolly Scatters land, and says "Merry Christmas" as the bonus total starts counting.
- Every symbol has its own win animation and sound: the snowball splat, the candy cane snap, the green ornament, the bell, holly, cocoa, star, mitten, snowflake, wreath, sack, snowman, tree, reindeer with lights, the present with the elf, the gingerbread man's "yippee" and the stocking.
- Presents are the multipliers. They burst open with confetti, candy canes and sleigh bells, and their values come out of soft snow to "jin-gle bells".
- Straight candy-cane borders with Christmas lights on the HUD, the free-spins counter, the Bonus panel, the rules panel, the Auto Play picker and the intro boxes.
- Christmas Big / Mega / Xtreme / Total Win screens on a snowy scene, with candy-cane numerals and a bigger Total Win.
- The bar: snow and a shooting star outside the window, twinkling tree lights, metal kegs and a flickering neon sign.
- 1930s-style holiday swing music. The bonus plays louder and faster, and the music ducks under Santa's lines.

**Math:** unchanged and published on engine.io (math v1; RTP 96.7%, max win 10,000x).

`front/` is the engine.io front bundle; `santas-wonderland-front.zip` is the same bundle zipped.
