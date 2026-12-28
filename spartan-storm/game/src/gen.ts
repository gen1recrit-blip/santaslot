/** Makes rounds on this machine, for trying the game out. The rules are the ones of math/model.c; the real rounds come from the math later. */
import type { Book, Bonus, Cell, Ev, Mode, Pay, Play, Pos, Session, Source } from './book';
import { kind, num } from './book';
import A from './rules.json';

const PAYS: Pay[] = ['helmet', 'shield', 'sword', 'trident', 'cup', 'jug', 'horn', 'torch', 'shackles'];
type W = Record<Pay, number>;
/** the payouts he chose (math/configs/A.json, CALM). Only the pretend rounds and the pay table read them */
export const RULES = { ...A, mult: A.multipliers, odds: A.bonus_odds as Record<Bonus, number>, pay: A.pay as Record<Pay, number[]>, price: { base: 1, boost: A.boost.cost, ...A.prices } as Record<Play, number> };
export function rng(seed: number) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export class Maker {
  r: () => number; ev: Ev[] = []; total = 0; capped = false; g: Cell[][] = [];
  constructor(public seed: number) { this.r = rng(seed); }
  pick(o: number[]) { let s = 0; for (const v of o) s += v; let x = this.r() * s; for (let i = 0; i < o.length; i++) { x -= o[i]; if (x < 0) return i; } return o.length - 1; }
  /** two symbols are thicker on the strips of this spin */
  weights(w: W | Record<string, number>, n: number, times: number) { const v = PAYS.map(k => (w as W)[k]); const a = [...PAYS.keys()]; for (let i = 0; i < n; i++) { const j = i + Math.floor(this.r() * (a.length - i)); [a[i], a[j]] = [a[j], a[i]]; v[a[i]] *= times; } return v; }
  draw(v: number[], wild = 0, gate = 0, ch = 0): Cell { const x = this.r(); if (x < wild) return 'wild'; if (x < wild + gate) return 'gate'; if (x < wild + gate + ch) return 'ch2'; return PAYS[this.pick(v)]; }
  cells(f: (c: Cell, p: Pos) => boolean) { const o: Pos[] = []; for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) if (f(this.g[i][j], [i, j])) o.push([i, j]); return o; }
  challengers(n: number, busy: Set<number>) { while (n-- > 0) { let c = 0; do c = Math.floor(this.r() * 30); while (busy.has(c)); busy.add(c); this.g[Math.floor(c / 5)][c % 5] = 'ch2'; } }
  /** one spin with all its tumbles. lock: wilds that stay. room: how many more challengers may come. Gives how many were beaten */
  spin(mode: Mode, v: number[], q: { wild?: number; gate?: number; fall?: number }, m: number[], step: number, lock: Set<number>, room: number, count: () => number | undefined) {
    let beaten = 0; const sticky = mode === 'flood' || mode === 'free';
    for (let turn = 0; turn < 60; turn++) {
      const W = this.cells(c => kind(c) === 'wild'), nw = Math.min(2, W.length), wins = [] as { s: Pay; n: number; at: Pos[]; amt: number }[];
      for (const s of PAYS) { const at = this.cells(c => c === s), n = at.length + nw; if (at.length && n >= 8) { const b = RULES.bands.filter(x => n >= x).length - 1; wins.push({ s, n, at, amt: Math.round(RULES.pay[s][b] * 100) }); } }
      if (!wins.length) break;
      let mult = 1; for (const [i, j] of W) mult *= num(this.g[i][j]) || 1;
      const base = wins.reduce((a, w) => a + w.amt, 0); let amt = base * mult * step; const left = RULES.cap * 100 - this.total; if (amt >= left) { amt = left; this.capped = true; }
      this.total += amt; this.ev.push({ t: 'win', wins, wilds: W.map(at => ({ at, m: num(this.g[at[0]][at[1]]) })), base, mult, step, amt, total: this.total });
      if (this.capped) { this.ev.push({ t: 'max', amt: this.total }); break; }
      const hurt = [] as { at: Pos; hp: number }[], turnd = [] as { at: Pos; m: number; beaten?: number }[], next = new Set<number>();
      for (const at of this.cells(c => kind(c) === 'challenger')) {
        const near = (p: Pos) => Math.abs(p[0] - at[0]) + Math.abs(p[1] - at[1]) === 1, wl = W.some(near); let h = 0; for (const w of wins) if (wl || w.at.some(near)) h++;
        if (!h) continue; const hp = Math.max(0, num(this.g[at[0]][at[1]]) - h); hurt.push({ at, hp }); this.g[at[0]][at[1]] = 'ch' + hp;
        if (hp === 0) { const x = RULES.mult[this.pick(m)]; beaten++; turnd.push({ at, m: x, beaten: count() }); this.g[at[0]][at[1]] = 'wild' + x; next.add(at[0] * 5 + at[1]); if (sticky) lock.add(at[0] * 5 + at[1]); }
      }
      if (hurt.length) this.ev.push({ t: 'hurt', list: hurt }); if (turnd.length) this.ev.push({ t: 'beaten', list: turnd });
      const gone = new Set<number>(); for (const w of wins) for (const [i, j] of w.at) gone.add(i * 5 + j); for (const [i, j] of W) if (!lock.has(i * 5 + j)) gone.add(i * 5 + j);
      const grid: Cell[][] = [], from: number[][] = [];
      for (let i = 0; i < 6; i++) {
        const free = [0, 1, 2, 3, 4].filter(j => !lock.has(i * 5 + j)), keep = free.filter(j => !gone.has(i * 5 + j)), n = free.length - keep.length, col: Cell[] = this.g[i].slice(), fr = [0, 1, 2, 3, 4];
        const fresh: Cell[] = []; while (fresh.length < n) { let c = this.draw(v, q.wild, q.gate, q.fall); if (c === 'ch2') { if (room <= 0) c = this.draw(v); else room--; } fresh.push(c); }
        free.forEach((j, a) => { if (a < n) { col[j] = fresh[a]; fr[j] = a - n; } else { col[j] = this.g[i][keep[a - n]]; fr[j] = keep[a - n]; } }); grid.push(col); from.push(fr);
      }
      this.g = grid; this.ev.push({ t: 'tumble', grid: grid.map(c => c.slice()), from });
    }
    return beaten;
  }
  extra(n: number) { const x = A.extra_spins_by_gates; return x[Math.min(x.length - 1, n - A.gates_needed)]; }
  base(boost: boolean) {
    const B = A.base, X = B.challenger_spin, ch = this.r() < X.chance, v = ch ? this.weights(X.weights, X.thick_symbols, X.thick_times) : this.weights(B.weights, B.thick_symbols, boost ? A.boost.thick_times : B.thick_times), gate = boost ? A.boost.gate_per_cell : B.gate_per_cell, wild = B.wild_per_cell; this.g = Array.from({ length: 6 }, () => Array.from({ length: 5 }, () => this.draw(v, wild, gate)));
    if (ch) this.challengers(1 + (this.r() < X.second_challenger ? 1 : 0), new Set());
    this.ev.push({ t: 'reveal', mode: 'base', grid: this.g.map(c => c.slice()) }); this.spin('base', v, { wild, gate }, B.multiplier_odds, 1, new Set(), 0, () => undefined);
    const at = this.cells(c => c === 'gate'); if (at.length >= A.gates_needed && !this.capped) { const n = A.night.spins + this.extra(at.length), k = this.which(); this.ev.push({ t: 'gates', at, spins: n }, { t: 'fight', winner: k }); this.bonus(k, n); }
  }
  which(): Bonus { const o = A.bonus_odds; return (['night', 'flood', 'free'] as Bonus[])[this.pick([o.night, o.flood, o.free])]; }
  more(left: number) { const at = this.cells(c => c === 'gate'); const G = A.gates_in_a_bonus; if (at.length >= G.needed && !this.capped) { left += G.extra_spins; this.ev.push({ t: 'more', at, add: G.extra_spins, left }); } return left; }
  bonus(k: Bonus, spins: number) {
    this.ev.push({ t: 'enter', mode: k, spins }); const gate = A[k].gate_per_cell;
    if (k === 'night') {
      const B = A.night; let left = spins, step = 1, kills = 0;
      while (left > 0 && !this.capped) {
        left--; const v = this.weights(B.weights, B.thick_symbols, B.thick_times); this.g = Array.from({ length: 6 }, () => Array.from({ length: 5 }, () => this.draw(v, B.wild_per_cell, gate))); this.challengers(this.pick(B.challengers_per_spin), new Set());
        this.ev.push({ t: 'reveal', mode: k, grid: this.g.map(c => c.slice()), left, step }); let n = kills; this.spin(k, v, { wild: B.wild_per_cell, gate }, B.multiplier_odds, step, new Set(), 0, () => Math.min(3, ++n)); kills = n; if (this.capped) break;
        left = this.more(left); while (kills >= B.beaten_for_a_round) { kills -= B.beaten_for_a_round; if (step <= B.max_rounds) { step++; left += B.extra_spins; this.ev.push({ t: 'round', round: step - 1, add: B.extra_spins, step, left, beaten: kills }); } }
      }
    } else {
      const B = A[k], at_ = <T,>(L: T[], i: number) => L[Math.min(i, L.length - 1)]; let left = spins, W: { c: number; m: number }[] = [];
      while (left > 0 && !this.capped) {
        left--; const nw = W.length, v = this.weights(B.weights, B.thick_symbols, at_(B.thick_times_by_wilds, nw)); let float: { from: Pos; to: Pos; m: number }[] | undefined;
        if (k === 'flood' && nw) { const busy = new Set<number>(); float = W.map(w => { let c = 0; do c = Math.floor(this.r() * 30); while (busy.has(c)); busy.add(c); const f = { from: [Math.floor(w.c / 5), w.c % 5] as Pos, to: [Math.floor(c / 5), c % 5] as Pos, m: w.m }; w.c = c; return f; }); }
        this.g = Array.from({ length: 6 }, () => Array.from({ length: 5 }, () => this.draw(v, 0, gate))); const lock = new Set<number>(); for (const w of W) { lock.add(w.c); this.g[Math.floor(w.c / 5)][w.c % 5] = 'wild' + w.m; }
        const n = Math.min(nw < B.max_wilds ? this.pick(at_(B.challengers_per_spin_by_wilds, nw)) : 0, B.max_wilds - nw); this.challengers(n, new Set(lock)); this.ev.push({ t: 'reveal', mode: k, grid: this.g.map(c => c.slice()), left, float });
        this.spin(k, v, { gate }, at_(B.multiplier_odds_by_wilds, nw), 1, lock, 0, () => undefined); if (this.capped) break; W = [...lock].map(c => ({ c, m: num(this.g[Math.floor(c / 5)][c % 5]) })); left = this.more(left);
      }
    }
    this.ev.push({ t: 'total', amt: this.total });
  }
  /** a buy: an ordinary looking board with four gates on it, then straight into the fight */
  bought(k: Bonus | 'random') {
    const v = this.weights(A.base.weights, 0, 1); for (; ;) { this.g = Array.from({ length: 6 }, () => Array.from({ length: 5 }, () => this.draw(v))); const n = PAYS.map(s => this.cells(c => c === s).length); if (Math.max(...n) < 7) break; }
    const at: Pos[] = [], cols = [0, 1, 2, 3, 4, 5]; for (let i = 0; i < 4; i++) { const c = cols.splice(Math.floor(this.r() * cols.length), 1)[0], j = Math.floor(this.r() * 5); this.g[c][j] = 'gate'; at.push([c, j]); } at.sort((a, b) => a[0] - b[0]);
    const w = k === 'random' ? this.which() : k; this.ev.push({ t: 'reveal', mode: 'base', grid: this.g.map(c => c.slice()) }, { t: 'gates', at, spins: 10 }, { t: 'fight', winner: w }); this.bonus(w, 10);
  }
  make(play: Play): Book { if (play === 'base' || play === 'boost') this.base(play === 'boost'); else this.bought(play); this.ev.push({ t: 'end', amt: this.total }); return { id: this.seed, play, events: this.ev, pays: this.total }; }
}
/** the pretend bank */
export class Local implements Source {
  bal = 1000; n = 0; queue: Book[] = []; seed: number;
  constructor(seed?: number, bal = 1000) { this.seed = seed ?? Math.floor(Math.random() * 1e9); this.bal = bal; }
  async start(): Promise<Session> { return { balance: this.bal, bets: [.1, .2, .3, .4, .5, .6, .8, 1, 1.5, 2, 3, 4, 5, 8, 10, 15, 20, 30, 50, 75, 100, 200, 500, 1000], bet: 1, currency: '', social: false, prices: RULES.price }; }
  async play(play: Play, bet: number) { const cost = RULES.price[play] * bet; if (cost > this.bal + 1e-9) throw new Error('NOT ENOUGH BALANCE'); this.bal -= cost; const book = this.queue.shift() ?? new Maker(this.seed + 7919 * this.n++).make(play); return { book, balance: this.bal }; }
  async finish(book: Book, bet: number) { this.bal += book.pays / 100 * bet; return this.bal; }
}
