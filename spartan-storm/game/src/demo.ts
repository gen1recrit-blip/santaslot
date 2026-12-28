/** Only for trying the game out: rounds that show something rare, looked for beside the game in small slices of time and kept ready. They are ordinary random rounds. */
import type { Book, Win } from './book';
import { Maker } from './gen';
const has = (b: Book, t: string) => b.events.some(e => e.t === t);
export const WANT: Record<string, (b: Book) => boolean> = {
  challenger: b => !has(b, 'gates') && b.events.some((e, i) => e.t === 'beaten' && b.events.slice(i).some(x => x.t === 'win' && (x as Win).wilds.some(w => w.m > 1))),
  big: b => !has(b, 'gates') && b.pays >= 2000 && b.pays < 10000,
};
const STOCK: Record<string, Book[]> = {}; let seed = Math.floor(Math.random() * 1e9), on = false;
/** looks for a few of each, 4 thousandths of a second at a time */
export function stock() { if (on) return; on = true; const go = () => { const t = performance.now(); while (performance.now() - t < 4) { const b = new Maker(seed = (seed + 7919) % 2147483647).make('base'); for (const k in WANT) if ((STOCK[k] ??= []).length < 2 && WANT[k](b)) { STOCK[k].push(b); break; } } if (Object.keys(WANT).some(k => (STOCK[k]?.length ?? 0) < 2)) setTimeout(go, 60); else on = false; }; setTimeout(go, 1500); }
export function take(k: string): Book | undefined { const b = STOCK[k]?.shift(); stock(); return b; }
