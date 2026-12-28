#!/bin/bash
# All pictures of the game from the film's own code: tools/assets.sh [ui] [hd] [sd] [enc]     (nothing = all of it). One thing at a time, slow lane.
cd /home/claude/gladiator/blender; G=../game; R=/home/claude/gladiator/game/raw; N="nice -n 8"; W="${*:-ui hd sd enc}"
has(){ [[ " $W " == *" $1 "* ]]; }
if has ui; then $N python3 $G/tools/ex_ui.py $R/ui 1.5; $N python3 $G/tools/ex_font.py $R/ui 1024; fi
if has hd; then $N python3 $G/tools/ex_symbols.py $R/hd 1.2 .95; $N python3 $G/tools/ex_arena.py day $R/hd .7 .9; fi
if has sd; then $N python3 $G/tools/ex_symbols.py $R/sd .8 .68; $N python3 $G/tools/ex_arena.py day $R/sd .5 .7; fi
if has knights; then $N python3 $G/tools/ex_knights.py $R/hd 1 5; fi
if has enc; then cd $G; $N node tools/manifest.mjs; fi
echo ASSETS_DONE
