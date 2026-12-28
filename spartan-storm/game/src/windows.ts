/** Menu, autoplay, the list of bets and short messages: look 2, dark iron plates. Sizes and places are those of blender/settings_ui.py. */
import { box, el, gold, goldAt, icon, key, plate, show, txt, type Fit, type Icon, type Open } from './dom';
import { width } from './text'; import type { Place } from './layout'; import { fill, say, type Say } from './words'; import { keepSet, set } from './store';
const W = 780, KEY = 95, CREAM = '#fff6e6', SOFT = '#c9cbd8';
/** where a window stands: between the name and the bar on a big screen, over the money strip on a phone, in the middle of anything small */
export const fitIn = (pl: Place, msg = false) => (w: number, h: number): Fit => {
  const most = Math.min((pl.H - 8) / (msg ? Math.max(h, 620) : h), (pl.W - 12) / w, 1.6); if (pl.kind === 'wide') { const s = pl.film.s, k0 = Math.min(1, 766 / h) * s; if (k0 >= .47) return { x: pl.W / 2 - w * k0 / 2, y: pl.film.y + 555 * s - h * k0 / 2, k: k0 }; const k = Math.min(most, .485); return { x: (pl.W - w * k) / 2, y: (pl.H - h * k) / 2, k }; }
  const k = Math.min(most, .485 * pl.u); if (pl.kind === 'port') { const b = Math.min(pl.H - 6, (pl.bar.plates[0][2] - 8) * pl.u); return { x: (pl.W - w * k) / 2, y: Math.max(6, b - h * k), k }; } return { x: (pl.W - w * k) / 2, y: Math.max(4, Math.min(8 * pl.u, (pl.H - h * k) / 2)), k };
};
type Close = () => void; const head = (b: HTMLElement, title: string, close?: Close) => { const r = el('div', 'row', { height: '100px' }, plate('dk'), goldAt(title, W / 2, 50, 64, W - (close ? 200 : 60))); if (close) { const x = el('button', 'x', box(679.5, 2.5, KEY, KEY)); x.setAttribute('aria-label', 'Close'); x.addEventListener('click', () => { snd(); close(); }); r.append(x); } b.append(plate('bk'), r); };
const row = (h: number, ...k: (Node | string | null)[]) => el('div', 'row', { height: h + 'px' }, plate('dk'), ...k);
let snd = () => { }; export const windowSound = (f: () => void) => { snd = f; }; const hit = (st: Partial<CSSStyleDeclaration>, f: () => void, label: string) => { const b = el('button', 'g0 a', { ...st, background: 'none', border: '0', padding: '0', cursor: 'pointer' }); b.setAttribute('aria-label', label); b.addEventListener('click', () => { snd(); f(); }); return b; };
function slider(k: Icon, off: Icon, s: string, get: () => number, put: (v: number) => void) {
  const r = row(114), y = 57, a = 254, b = 660, bar = el('u'), nob = el('i'), sl = el('div', 'sl', { ...box(a, y - 12, b - a, 24) }, bar, nob), num = txt('', 748, y, 36, 'r', CREAM), pic = el('div', 'a', { left: '0', top: '0' }); let was = get() || .5;
  const draw = () => { const v = get(), x = 22 + (b - a - 44) * v; bar.style.width = (v > 0 ? x : 0) + 'px'; nob.style.left = x + 'px'; num.textContent = String(Math.round(v * 100)); pic.replaceChildren(icon(v > 0 ? k : off, 55, y)); }, to = (v: number) => { put(Math.max(0, Math.min(1, Math.round(v * 20) / 20))); draw(); };
  const area = el('div', 'a', { ...box(a - 10, y - KEY / 2, b - a + 20, KEY), touchAction: 'none', cursor: 'pointer' }), at = (e: PointerEvent) => { const q = sl.getBoundingClientRect(); to((e.clientX - q.left - q.width * 22 / (b - a)) / (q.width * (b - a - 44) / (b - a))); };
  area.addEventListener('pointerdown', e => { area.setPointerCapture(e.pointerId); at(e); }); area.addEventListener('pointermove', e => { if (e.buttons || e.pressure > 0) at(e); }); area.addEventListener('pointerup', () => { snd(); keepSet(); });
  r.append(pic, txt(s, 102, y, 36, 'l'), sl, num, area, hit(box(14, y - KEY / 2, 82, KEY), () => { if (get() > 0) { was = get(); to(0); } else to(was); keepSet(); }, s)); draw(); return r;
}
const sw = (on: boolean) => el('div', 'sw' + (on ? ' y' : ''), { right: '28px', top: '24px' }, el('i'), el('b', '', {}, say('on')), el('b', '', {}, say('off')));
function onoff(k: Icon | null, s: string, get: () => boolean, put: (v: boolean) => void) { const w = sw(get()), r = row(114, k && icon(k, 55, 57), txt(s, k ? 102 : 28, 57, 36, 'l'), w); r.append(hit(box(18, 7, 744, 100), () => { put(!get()); w.classList.toggle('y', get()); }, s)); return r; }
export interface MenuDo { sound(v: number): void; music(v: number): void; turbo?: { get(): boolean; set(v: boolean): void }; keys: boolean; home?: () => void }
export function menu(pl: () => Place, d: MenuDo): Open {
  return show((b, close) => {
    head(b, say('sound'), close); b.append(slider('sound', 'mute', say('sound'), () => set.sound, v => { set.sound = v; d.sound(v); }), slider('music', 'mute', say('music'), () => set.music, v => { set.music = v; d.music(v); })); if (d.turbo) b.append(onoff('fast', say('turbo'), d.turbo.get, d.turbo.set)); if (d.keys) b.append(onoff('space', say('space'), () => set.space, v => { set.space = v; keepSet(); }));
    if (d.home) b.append(el('div', 'row', { height: '112px' }, key(box(1, .5, 778, 111), [icon('home'), say('home')], () => { snd(); d.home!(); })));
  }, (w, h) => fitIn(pl())(w, h));
}
// ------------------------------------------------------------------ autoplay
export const SPINS = [10, 25, 50, 100, 500], STEPS = [0, 10, 20, 50, 100, 200, 500, 1000];
/** as he left it, until the game is closed */
export const autoSet = { spins: 25, bonus: true, win: 0, loss: 0 };
export function autoplay(pl: () => Place, money: (xbet: number) => string, go: () => void): Open {
  return show((b, close) => {
    head(b, say('autoplay'), close); const chips = row(188, txt(say('how_many'), W / 2, 40, 33, 'c', CREAM)), all: HTMLElement[] = []; SPINS.forEach((n, i) => { const c = key(box(28 + i * 146.8, 79, 136.8, KEY), [String(n)], () => { snd(); autoSet.spins = n; all.forEach((e, j) => e.classList.toggle('y', SPINS[j] === n)); }, n === autoSet.spins); c.style.fontSize = '43px'; all.push(c); chips.append(c); });
    const short = (v: string) => v.length > 8 && v.endsWith('.00') ? v.slice(0, -3) : v, shown = (i: number) => i ? short(money(STEPS[i])) : say('off'), step = (L: string[], get: () => number, put: (i: number) => void) => {
      const r = row(114), mid = 156, x0 = 752 - 2 * KEY - mid, num = el('div', 'a'); L.forEach((s, i) => r.append(txt(s, 28, 57 + (i - (L.length - 1) / 2) * 38, L.length < 2 ? 36 : 34, 'l'))); r.append(el('i', 'w', { ...box(x0 + KEY - 6, 18.5, mid + 12, 77), borderRadius: '6px' }), num);
      const draw = () => { const s = shown(get()), z = Math.min(38, 38 * (mid - 18) / width(s, 38, .02, 'f')); num.replaceChildren(txt(s, x0 + KEY + mid / 2, 57, z, 'c', get() ? CREAM : SOFT)); }; for (const [x, k, q] of [[x0, 'minus', -1], [752 - KEY, 'plus', 1]] as const) r.append(key(box(x, 9.5, KEY, KEY), [icon(k)], () => { snd(); put(Math.max(0, Math.min(STEPS.length - 1, get() + q))); draw(); }, false, L.join(' ') + (q > 0 ? ' +' : ' -'))); draw(); return r;
    };
    const last = el('div', 'row', { height: '126px' }), g = el('button', 'g', box(1, .5, 778, 125), el('i', 'rv', { left: '18.5px', top: '57px' }), el('i', 'rv', { right: '18.5px', top: '57px' }), goldAt(say('start'), 389, 61.5, 66, 640, { line: .2 })); g.setAttribute('aria-label', say('start')); g.addEventListener('click', () => { snd(); close(); go(); }); last.append(g);
    b.append(chips, onoff(null, say('stop_bonus'), () => autoSet.bonus, v => { autoSet.bonus = v; }), step(say('stop_win'), () => autoSet.win, i => { autoSet.win = i; }), step([say('loss_limit')], () => autoSet.loss, i => { autoSet.loss = i; }), last);
  }, (w, h) => fitIn(pl())(w, h));
}
// ------------------------------------------------------------------ the bets
export function bets(pl: () => Place, levels: string[], now: number, pick: (i: number) => void): Open {
  return show((b, close) => {
    head(b, say('bets'), close); const room = 724, g = 12, n = [4, 3].find(n => Math.max(...levels.map(q => width(q, 34, .02, 'f'))) <= (room - 34 - g * (n - 1)) / n - 20) ?? 2, lines = Math.ceil(levels.length / n), rows = Math.min(5, lines), H = rows * (KEY + g) - g, more = lines > rows, w = (room - (more ? 34 : 0) - g * (n - 1)) / n, r = row(H + 40), sc = el('div', 'a sc', { left: '20px', top: '12px', width: room - (more ? 34 : 0) + 16 + 'px', height: H + 16 + 'px', padding: '8px' }), inner = el('div', '', { position: 'relative', height: lines * (KEY + g) - g + 'px' });
    levels.forEach((q, i) => { const z = Math.min(40, 40 * (w - 20) / width(q, 40, .02, 'f')), c = key(box((i % n) * (w + g), Math.floor(i / n) * (KEY + g), w, KEY), [q], () => { snd(); pick(i); close(); }, i === now); c.style.fontSize = z + 'px'; inner.append(c); }); sc.append(inner); r.append(sc);
    if (more) { const grip = el('i', 'a', { left: '0', right: '0', height: H * rows / lines + 'px', borderRadius: '6px', background: '#8b869a', boxShadow: 'inset 0 0 0 1.8px rgba(217,214,230,.55)' }), rail = el('div', 'w', { ...box(737, 20, 14, H), borderRadius: '6px' }, grip), mv = () => { grip.style.top = sc.scrollTop / Math.max(1, sc.scrollHeight - sc.clientHeight) * H * (1 - rows / lines) + 'px'; }; sc.addEventListener('scroll', mv, { passive: true }); const drag = el('div', 'a', { ...box(722, 20, 44, H), touchAction: 'none', cursor: 'pointer' }), to = (e: PointerEvent) => { const q = drag.getBoundingClientRect(); sc.scrollTop = ((e.clientY - q.top) / q.height - rows / lines / 2) / (1 - rows / lines) * (sc.scrollHeight - sc.clientHeight); }; drag.addEventListener('pointerdown', e => { drag.setPointerCapture(e.pointerId); to(e); }); drag.addEventListener('pointermove', e => { if (e.buttons || e.pressure > 0) to(e); }); r.append(rail, drag); requestAnimationFrame(() => { sc.scrollTop = Math.max(0, Math.floor(now / n) - 2) * (KEY + g); mv(); }); }
    b.append(r);
  }, (w, h) => fitIn(pl())(w, h));
}
// ------------------------------------------------------------------ a short message
export function message(pl: () => Place, m: Say, v: Record<string, string>, on: (key: string) => void, hard = false): Open {
  return show((b, close) => {
    head(b, m.title); const r = row(44 + m.text.length * 49); m.text.forEach((t, i) => r.append(txt(fill(t, v), W / 2, r_(m.text.length) + (i - (m.text.length - 1) / 2) * 48, 37, 'c', CREAM, .01))); const n = m.keys.length, w = (778 - 14 * (n - 1)) / n, last = el('div', 'row', { height: '112px' }); m.keys.forEach(([s, k], i) => { const c = key(box(1 + i * (w + 14), .5, w, 111), [s], () => { snd(); close(); on(k); }); c.style.fontSize = '38px'; last.append(c); }); b.append(r, last);
  }, (w, h) => fitIn(pl(), true)(w, h), { hard });
}
const r_ = (n: number) => (44 + n * 49) / 2; void gold;
