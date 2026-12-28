// SS.until(event name, nth, seconds after): plays on until the book reaches that event
(() => { const G = SS.game; if (!SS.log) { SS.log = []; const f = SS.game.show; const hook = b => { for (const e of b.events) { let t = e.t; Object.defineProperty(e, 't', { get() { return t; }, configurable: true }); } }; void hook; } 
SS.at = async (fn, max = 200) => { let n = 0; while (!fn() && n++ < max * 15) await SS.tick(1 / 60, 4); return n; }; return 'ok'; })()
