// a win of window.X_ hundredths of the bet (window.MAX_: the biggest there is), shown at once: SS.game.x.big
(() => { const G = SS.game, x = window.X_ || 124000, m = window.MAX_; SS.bigdone = false; G.busy = true; SS.big.higher(x, !!m).then(() => { SS.up = true; }); SS.shown = G.x.big(x, x / 100, m ? 'max' : 'big').then(() => { SS.bigdone = true; G.busy = false; }); return 'big ' + x; })()
