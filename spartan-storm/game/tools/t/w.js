// time goes on until window.UN (an expression) holds, at most window.UX seconds
(async () => { const f = new Function('return ' + window.UN), top = window.UX || 60; let t = 0; while (t < top && !f()) { await SS.tick(1 / 30, 2); await new Promise(r => setTimeout(r, 4)); t += 1 / 15; } return window.UN + ' after ' + t.toFixed(1); })()
