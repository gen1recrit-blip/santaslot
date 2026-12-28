/* The speed test: plays a fixed set of rounds by itself and notes how long every picture took. Nothing about the person is noted, only the browser, the screen and the times. */
(() => {
  let VER = '%VER%'; const $ = i => document.getElementById(i), box = $('box'), say = $('say'), go = $('go'), tag = $('tag'), id = Date.now().toString(36); window.REC_COLD = true; REC.on = false; let db = null, busy = false;
  const store = (async () => { try { db = window.claude && window.claude.use ? await window.claude.use('db') : null; } catch (e) { console.warn(e); } })();
  const note = async done => { if (busy && !done) return; busy = true; try { await store; const r = REC.report(), d = { ver: VER, at: new Date().toISOString(), done: !!done, menu: window.MENU || null, ...REC.what(), by: r.by, slow: r.slow.slice(0, 40).map(x => ({ ...x, what: (x.what || []).join('; ').slice(0, 160) })), long: r.long.slice(-40) }; window.LAST = d; if (db) await db.doc('tests/' + VER + '-' + id).set(JSON.parse(JSON.stringify(d))); } catch (e) { console.warn('note', e); } busy = false; };
  const play = $('play'), add = u => new Promise((ok, no) => { const s = document.createElement('script'); s.src = u; s.onload = ok; s.onerror = no; document.body.appendChild(s); });
  play.addEventListener('click', async () => { box.remove(); tag.remove(); window.REC_COLD = false; await add('./intro.js'); await add('./game.js'); });
  const test = file => async () => {
    box.style.display = 'none'; tag.style.display = 'block'; tag.textContent = 'speed test: loading'; REC.clear(); REC.on = true;
    await add('./intro.js'); await add(file); const iv = setInterval(() => note(false), 15000); let n = 0;
    const plan = { short: 3, rest: 2500, rounds: [['base', 100, 8], ['night', 11, 1], ['flood', 12, 1], ['free', 13, 1], ['base', 2851 * 7919 % 2147483647, 1], ['base', 300, 4]] };
    try { await REC.play(plan, k => { n++; tag.textContent = 'speed test: round ' + n + ' of 16'; }); } catch (e) { console.error(e); }
    try { tag.textContent = 'speed test: menu pages'; const W = ms => new Promise(r => setTimeout(r, ms)), F = () => new Promise(r => requestAnimationFrame(r)); REC.act = 'menu'; SS.game.act('menu'); await W(1500); const L = window.MENU = []; for (let i = 0; i < 16; i++) { const b = [...document.querySelectorAll('.inf button.k')].find(x => x.getAttribute('aria-label') === 'Next'); if (!b) break; const t = performance.now(); b.click(); await F(); await F(); L.push(Math.round(performance.now() - t)); await W(i < 8 ? 600 : 150); } REC.act = ''; const x = document.querySelector('.inf .x'); if (x) x.click(); await W(500); } catch (e) { console.error(e); } clearInterval(iv); await note(true); REC.on = false; tag.style.display = 'none'; box.style.display = 'flex'; go.style.display = play.style.display = $('old').style.display = 'none'; say.textContent = db ? 'Done, thank you. The numbers are saved. You can close this page.' : 'Done, but the numbers could not be saved here.';
  };
  go.addEventListener('click', test('./game.js')); $('old').addEventListener('click', () => { VER = 'v6'; void test('./old6.js')(); });
})();
