/** The board in play: symbols falling in, winning, being knocked off, challengers hurt, beaten and turned into wilds. Everything is drawn from what the book says. */
import { Container, Graphics, Sprite, Texture } from 'pixi.js';
import { BRD, CX, CY } from './layout';
import { back, clamp, sm, TW, type Clock } from './clock';
import { Layer, grey } from './layer';
import type { Pic, Sheet } from './files';
import { gold, Txt, width, type Word } from './text';
import { numbered } from './numbered';
import * as D from './drops';
import { kind, num, same, type Cell, type Hurt, type Beaten, type Mode, type Pos, type Reveal, type Tumble, type Win } from './book';
import { rng } from './gen';

export const SPF = 24;          // pictures a second of the winning moves
const L3 = [1, 1, 0], K6 = [0, 0, 1, 1, 0, 0];
interface Gone { k: string; i: number; j: number; m?: number }
export interface Hooks { shake(a: number, k: number): void; sound(n: string, o?: any): void; money(v: number): string; strike(at: Pos): void; land(at: Pos): void }
/** how long a win is shown: two numbers that meet need longer than one, a big amount stays up longer */
export function winTime(e: Win) { const n = e.wilds.filter(w => w.m > 1).length + (e.step > 1 ? 1 : 0), fat = e.amt >= 10000; return n === 0 ? 1.10 : n === 1 ? (fat ? 2.6 : 1.95) : .96 + .22 * (n - 1) + .80 + (fat ? 1.62 : .84); }
export class Board extends Container {
  plate = new Sprite(Texture.EMPTY); frame = new Container(); innG = new Container(); inn = new Layer('normal', 36); front = new Layer('normal', 12); mask_ = new Graphics(); glow = new Layer('add'); top = new Layer('normal', 24); fx = new Layer('normal', 8); fxg = new Graphics(); wtxt = new Txt(160); num = new Txt(120);
  grid: Cell[][] = []; mode: Mode = 'base'; private words: Word[] = []; private gone: Gone[] = []; private goneT = 9; private clipped = false; foot: Record<string, number> = {}; private live = new Set<object>();
  /** things that belong to a mode (wave under a floating wild, iron corners on a locked one) hang themselves in here */
  under?: (l: Layer, x: number, y: number, t: number, k: number, key: number) => void; over?: (l: Layer, x: number, y: number, t: number, k: number, key: number) => void; wildAt?: (i: number, j: number, t: number) => { x: number; y: number; z: number };
  constructor(public clock: Clock, public sym: Sheet, public winS: Sheet, public ui: Sheet, public puff: Sheet, fr: Sheet, public hooks: Hooks) {
    super(); this.eventMode = 'none'; this.interactiveChildren = false; this.plate.position.set(434, 70); for (const n in fr.pics) { const p = fr.pics[n], s = new Sprite(p.tex); s.anchor.set(p.ax, p.ay); s.position.set(960, 540); this.frame.addChild(s); }
    this.mask_.rect(BRD.x0 - 40, BRD.y0 - 22, BRD.w + 80, BRD.h + 44).fill(0xffffff); this.innG.addChild(this.inn); this.addChild(this.plate, this.innG, this.mask_, this.frame, this.front, this.glow, this.top, this.fxg, this.fx, this.wtxt, this.num); this.mask_.visible = false; this.mask_.renderable = false; this.plate.visible = this.frame.visible = false;
    for (const k of ['helmet', 'shield', 'sword', 'trident', 'cup', 'jug', 'horn', 'torch', 'shackles', 'wild']) { const p = winS.pic('l_' + k) ?? sym.pic(k); this.foot[k] = (1 - p.ay) * p.h * p.k; }
  }
  setPlate(t: Texture) { this.plate.texture = t; this.plate.setSize(1052, 880); }
  /** the board is away from its place: it carries its own plate and frame then */ loose = false; setLoose(on: boolean) { this.loose = on; this.plate.visible = on; this.frame.visible = on || this.clipped; }
  private clip(on: boolean) { if (on === this.clipped) return; this.clipped = on; this.frame.visible = on || this.loose; this.mask_.visible = on; this.mask_.renderable = on; this.innG.mask = on ? this.mask_ : null; }
  // ---------------------------------------------------------------- drawing
  /** the beat it was last drawn in */ drawn = -1;
  begin() { this.drawn = this.clock.frame; this.front.begin(); this.inn.begin(); this.top.begin(); this.fx.begin(); this.glow.begin(); this.words.length = 0; }
  end(clip = false) { if (this.goneT < D.LEAVE) { this.drawGone(); clip = true; } this.clip(clip); this.front.end(); const kw = (L: Word[]) => L.map(w => w.s + '|' + w.x.toFixed(1) + '|' + w.y.toFixed(1) + '|' + (w.z ?? 1).toFixed(3) + '|' + (w.a ?? 1).toFixed(2)).join(); this.inn.end(); this.top.end(); this.fx.end(); this.glow.end(); this.wtxt.set(this.words, kw(this.words)); }
  cell(k: string, x: number, y: number, blur = 0, dim = 0, sx = 1, sy = 1) { this.inn.put(this.sym.pic(blur ? k + '_' + blur : k), x, y, sx, sy, 0, 1, dim ? grey(1 - .62 * dim) : 0xffffff); }
  /** a wild behind the frame, his number on him */
  tagged(m: number, x: number, y: number, blur = 0, sx = 1, sy = 1) { this.inn.put(numbered('w', this.sym.pic(blur ? 'wild_' + blur : 'wild'), m, blur), x, y, sx, sy); }
  rival(x: number, y: number, hp: number, z = 1, rot = 0, dx = 0, dy = 0, sx = 1, sy = 1, dim = 0) {
    const t = dim ? grey(1 - .62 * dim) : 0xffffff; this.top.put(this.sym.pic('challenger'), x + dx, y + dy, z * sx, z * sy, rot * Math.PI / 180, 1, t); const bx = x - 41, by = y + 62; this.top.put(this.sym.pic('hpback'), x, by, 1, 1, 0, 1, t);
    for (let i = 0; i < 2; i++) { const v = clamp(hp - i); if (v > 0) this.top.put(this.sym.pic('hpfill'), bx + i * 42, by, v, 1, 0, 1, t); }
  }
  wild(x: number, y: number, m: number, z = 1, stamp = 1, key = 0) {
    this.under?.(this.top, x, y, this.clock.t, z, key); this.top.put(this.sym.pic('wild'), x, y, z); if (m > 1 && stamp > 0) this.words.push(gold('X' + m, 50, x, y + 34 * z, stamp < 1 ? z * back(stamp) : z)); this.over?.(this.top, x, y, this.clock.t, z, key);
  }
  star(x: number, y: number, R: number, u: number, seed: number) {
    if (u < 0 || u >= 1) return; const k = (.45 + .55 * (1 - (1 - Math.min(1, u * 3)) ** 2)) * (u < .45 ? 1 : Math.max(0, 1 - (u - .45) / .55)); this.fx.put(this.ui.pic('star'), x, y, R * k / 100, R * k / 100, seed); this.sparks(x, y, u, seed, 18, .7 * R * 2.2, 1.6 * R * 2.2, 90, 26, 4.5);
  }
  sparks(x: number, y: number, u: number, seed: number, n: number, v0: number, v1: number, g: number, len: number, wid: number) { const r = rng(seed * 91 + 7), q = 1 - (1 - u) ** 2, p = this.ui.pic('spark'); for (let i = 0; i < n; i++) { const a = r() * TW, v = v0 + (v1 - v0) * r(), L = len * (1 - u), c = Math.cos(a), s = Math.sin(a); this.fx.put(p, x + c * (v * q - L / 2), y + s * (v * q - L / 2) + g * u * u, L / 56, (wid * (1 - u) + .5) / 8, a, 1 - u, 0xffcc4d); } }
  dust(x: number, y: number, dt: number, dur = .42, z = 1, name = 'small') { if (dt < 0 || dt >= dur) return; const S = this.puff.seq(name); this.top.put(S[Math.min(S.length - 1, Math.floor(dt / dur * S.length))], x, y, z); }
  private drawGone() {
    const s = this.goneT; for (const g of this.gone) {
      const q = s - D.delay(g.i, g.j), b = this.winS.pic('l_' + g.k) ?? this.sym.pic(g.k), p = g.m ? numbered('l', b, g.m) : b, seed = g.i * 5 + g.j * 3 + 1, foot = this.foot[g.k] ?? 70, L = q < D.inside(g.i, g.j, seed, foot, p.w * p.k, p.h * p.k) ? this.front : this.inn; if (q < 0) { L.put(p, CX(g.i), CY(g.j)); continue; }
      const o = D.knocked(CX(g.i), CY(g.j), q, seed, foot, K6); if (o[1] > 1200) continue; const sp = L.put(p, o[0], o[1], o[2], o[3], o[4] * Math.PI / 180); sp.anchor.set(p.ax, p.ay + o[5] / (p.h * p.k));
    }
  }
  /** the winners go now; whatever is drawn next, they are drawn with it */
  leave(L: Gone[]) { this.gone = L.sort((a, b) => a.j - b.j); this.goneT = 0; }
  tick(dt: number) { if (this.goneT < D.LEAVE) this.goneT += dt; }
  /** once, unseen: everything a spin needs is used before he plays (mask, frame, light, words), so nothing has to be made ready in the middle of it */
  warm() { this.begin(); this.cell('cup', 960, 400); this.top.put(this.sym.pic('wild'), 960, 400); this.glow.put(this.ui.pic('glow'), 960, 400, .1, .1, 0, .01); this.front.put(this.sym.pic('cup'), 960, 400); this.dust(960, 400, .1); this.fxg.poly([0, 0, 1, 0, 1, 1]).fill({ color: 0xffffff, alpha: .01 }); this.words.push(gold('X2', 20, 960, 400)); this.num.set([gold('1.00', 20, 960, 400)], 'warm'); this.end(true); }
  cool() { this.fxg.clear(); this.num.set([], 'x'); this.rest(); }
  /** the board at rest */
  still(g: Cell[][], dim = 0, skip?: (i: number, j: number) => boolean, hp?: (i: number, j: number) => number | undefined) {
    for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) {
      const c = g[i][j]; if (!c || skip?.(i, j)) continue; const k = kind(c);
      if (k === 'challenger') this.rival(CX(i), CY(j), hp?.(i, j) ?? num(c)); else if (k === 'wild') this.wildCell(i, j, num(c)); else this.cell(k, CX(i), CY(j), 0, dim);
    }
  }
  wildCell(i: number, j: number, m: number, z = 1, stamp = 1) { const p = this.wildAt?.(i, j, this.clock.t); this.wild(p ? p.x : CX(i), p ? p.y : CY(j), m, (p ? p.z : 1) * z, stamp, i * 5 + j); }
  rest() { this.begin(); this.still(this.grid); this.end(); }
  phase(dur: number, fn: (q: number, dt: number) => void, clip = false) { return this.clock.run(dur, (q, dt) => { this.tick(dt); this.begin(); fn(q, dt); this.end(clip); }); }
  // ---------------------------------------------------------------- the pieces of a spin
  private going: { q: number; next: boolean; p: Promise<void>; draw: (v: number) => void; lost: boolean } | null = null;
  /** the old symbols on their way out through the floor, v seconds after the press */
  private leaver(go: Cell[][], stays?: (i: number, j: number) => boolean) { return (v: number) => { for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) { const c = go[i]?.[j]; if (!c || stays?.(i, j)) continue; const a = D.out(i, j, v), y = a.y, m = num(c); if (y >= BRD.y0 + BRD.h + 110) continue; if (m > 1 && kind(c) === 'wild') this.tagged(m, CX(i), y, D.smear(a.v)); else this.cell(kind(c), CX(i), y, D.smear(a.v)); if (kind(c) === 'challenger') { this.inn.put(this.sym.pic('hpback'), CX(i), y + 62); for (let h = 0; h < m; h++) this.inn.put(this.sym.pic('hpfill'), CX(i) - 41 + h * 42, y + 62); } } }; }
  /** he pressed: the old symbols go at once, whatever the server still has to say. reveal() takes over from here */
  depart() { if (this.going || !this.grid.length) return; const draw = this.leaver(this.grid), g = { q: 0, next: false, lost: false, draw, p: Promise.resolve() }; g.p = this.clock.loop((q, dt) => { g.q = q; if (g.lost) return true; this.tick(dt); this.begin(); draw(q); this.end(true); return g.next && q >= D.OUT; }); this.going = g; }
  /** nothing came: they are back where they were */
  undo() { const g = this.going; if (!g) return; this.going = null; g.lost = true; this.rest(); }
  /** seconds until the first new symbols start to fall */
  get outLeft() { return this.going ? Math.max(0, D.OUT - this.going.q) : D.OUT; }
  /** old symbols out through the floor, new ones in from above. lock: wilds that stay (free) or drift (flood) */
  async reveal(e: Reveal, lock?: { old: (i: number, j: number) => boolean; now: (i: number, j: number) => boolean; draw: (q: number) => void }) {
    const go = this.grid, g = e.grid, landed = new Set<number>(), H = this.hooks; let gates = 0;
    let gone = D.OUT, leave = this.leaver(go, lock?.old); const G0 = this.going; if (G0) { G0.next = true; await G0.p; gone = G0.q; leave = G0.draw; this.going = null; }
    else if (go.length) await this.phase(D.OUT, q => { leave(q); lock?.draw(q); }, true);
    await this.phase(D.IN, q => {
      if (go.length && q < .5) leave(q + gone);
      for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) {
        if (lock?.now(i, j)) continue; const a = D.into(i, j, q); if (!a) continue; const y = a.y, dt = a.dt, v = a.v, k = kind(g[i][j]), o = dt === null ? (L3[0] = .97, L3[1] = 1.04, L3[2] = 0, L3) : D.land(dt, L3), id = i * 5 + j;
        if (dt !== null && !landed.has(id)) { if (!landed.size) H.sound('land'); landed.add(id); if (k === 'challenger') { H.shake(9, 10); H.land([i, j]); H.sound('chland'); } else if (k === 'gate') { H.sound('gate', { n: ++gates }); if (gates === 3 && e.mode === 'base' && landed.size < 30) H.sound('gasp'); } }
        if (k === 'challenger' && dt !== null) { this.dust(CX(i), CY(j) + 76, dt); this.rival(CX(i), CY(j), num(g[i][j]), 1, 0, 0, o[2], o[0], o[1]); } else if (k === 'wild' && dt !== null) this.wild(CX(i), CY(j) + o[2], num(g[i][j]), 1, 1, id); else if (k === 'wild') this.tagged(num(g[i][j]), CX(i), y + o[2], D.smear(v), o[0], o[1]); else { const z = k === 'gate' && dt !== null && dt < .45 ? 1 + .12 * Math.sin(Math.PI * dt / .45) : 1; this.cell(k, CX(i), y + o[2], D.smear(v), 0, o[0] * z, o[1] * z); }
      }
      lock?.draw(q + D.OUT);
    }, true);
    this.grid = g.map(c => c.slice()); this.rest(); await this.clock.run(.16);
  }
  /** one thing pays (or two at once): the winners move, the rest goes dim, the amount stands in the middle */
  async win(e: Win, onMoney: (u: number) => void) {
    const H = this.hooks, W = e.wilds.filter(w => w.m > 1), P = e.wins.flatMap(w => w.at.map(at => ({ at, s: w.s as string }))).sort((a, b) => a.at[1] - b.at[1]), isW = (i: number, j: number) => e.wilds.some(w => w.at[0] === i && w.at[1] === j), isP = (i: number, j: number) => P.some(p => p.at[0] === i && p.at[1] === j);
    // what multiplies: every wild that helps, and what all wins are worth in the tournament. Two or more meet and become one number first, which stays up over half a second
    const F = [...W.map(w => ({ m: w.m, x: CX(w.at[0]), y: CY(w.at[1]) + 34 })), ...(e.step > 1 ? [{ m: e.step, x: 960, y: 1000 }] : [])], n = F.length, two = n > 0, multi = n > 1, stack = multi || !!this.under || !!this.over, tj = .96 + .22 * (n - 1), tm = tj + .20, tf = !two ? 0 : multi ? tj + .80 : this.mode === 'night' ? 1.10 : stack ? 1.06 : 1.04, dur = winTime(e);
    for (const w of e.wins) H.sound('win_' + w.s); if (e.wilds.length) H.sound('wild'); let hit = false, met = false; const M = H.money, seqT = (s: string, q: number) => { const S = this.winS.seq('w_' + s); return S[Math.min(S.length - 1, Math.floor((q < 1.1 ? q : 9) * SPF + 1e-6))]; };
    await this.phase(dur, q => {
      const al = 1 - sm((q - dur + .12) / .12), dim = Math.min(1, q / .14) * (q < dur - .12 ? 1 : (dur - q) / .12); this.still(this.grid, dim, (i, j) => isP(i, j) || isW(i, j));
      // a wild never loses his number: what flies to the middle is a copy of it
      for (const { at: [i, j] } of e.wilds) { const m = num(this.grid[i][j]); if (this.under || this.over) this.wildCell(i, j, m, 1 + .06 * Math.abs(Math.sin(q * 7)) * (q < 1 ? 1 : 0)); else { this.top.put(seqT('wild', q), CX(i), CY(j)); if (m > 1) this.words.push(gold('X' + m, 50, CX(i), CY(j) + 34)); } }
      for (const p of P) { const x = CX(p.at[0]), y = CY(p.at[1]); if (p.s === 'torch') this.glow.put(this.ui.pic('glow'), x, y - 20, 1, 1, 0, .55 * Math.min(1, q / .15) * (q < 1 ? 1 : Math.max(0, 1 - (q - 1) / .15)), 0xffaa3c); if (q < 1.12) this.top.put(seqT(p.s, q), x, y); else { const t = q - 1.12; this.top.put(this.winS.pic('l_' + p.s), x, y, 1 + .022 * Math.sin(Math.PI * Math.min(1, t / .45)) * Math.sin(t * 9)); } }
      onMoney(!two ? sm((q - .2) / .55) : sm((q - tf) / .45)); const u = (q - .24) / .22; if (u <= 0) { this.num.set([], 'x'); return; } const z = back(Math.min(1, u)), X = 960, Y = 521, L: Word[] = [];
      if (!two) L.push(gold(M(e.amt), 104, X, Y, z, al));
      else if (q >= tf) { if (!hit) { hit = true; H.shake(stack ? 12 : 11, 8); H.sound('multi'); } L.push(gold(M(e.amt), stack ? 150 : 128, X, stack ? 540 : Y, 1 + .55 * Math.exp(-(q - tf) * 9), al)); }
      else if (!stack) { const f = sm((q - .80) / .22), w = F[0], A = M(e.base), B = 'X' + w.m, wa = width(A, 92), wb = width(B, 96); L.push(gold(A, 92, X - (wb + 34) / 2 * f, Y, z)); if (f > 0) L.push(gold(B, 62 + 34 * f, w.x + (X + (wa + 34) / 2 - w.x) * f, w.y + (Y - w.y) * f)); }
      else {
        const mr = multi ? sm((q - tj - .12) / .20) : 0; L.push(gold(M(e.base), 104, X, 492, z, al)); if (multi && q >= tm) { if (!met) { met = true; H.sound('meet'); } L.push(gold('X' + e.mult * e.step, 108, X, 622, 1 + .55 * Math.exp(-(q - tm) * 10), al)); }
        else F.forEach((w, a) => { const f = sm((q - .72 - .22 * a) / .24); if (f <= 0) return; const tx = X + (a - (n - 1) / 2) * (n > 3 ? 170 : 236) * (1 - mr); L.push(gold('X' + w.m, 50 + 46 * f, w.x + (tx - w.x) * f, w.y + (622 - w.y) * f - 60 * Math.sin(Math.PI * f), 1, al)); });
      }
      this.num.set(L);
    });
    this.num.set([], 'x'); onMoney(1);
  }
  /** the winners are knocked off; challengers beside them take the blow */
  async burst(e: Win, h: Hurt | undefined, stay: (i: number, j: number) => boolean) {
    const L: Gone[] = e.wins.flatMap(w => w.at.map(([i, j]) => ({ k: w.s as string, i, j }))); for (const w of e.wilds) if (!stay(w.at[0], w.at[1])) L.push({ k: 'wild', i: w.at[0], j: w.at[1], m: w.m }); const out = new Set(L.map(g => g.i * 5 + g.j)), old = new Map((h?.list ?? []).map(x => [x.at[0] * 5 + x.at[1], x])); for (const g of L) this.grid[g.i][g.j] = ''; this.leave(L); this.hooks.sound('knock');
    if (h) { this.hooks.shake(8, 9); this.hooks.sound('chhit'); }
    await this.phase(.34, q => {
      this.still(this.grid, 0, (i, j) => out.has(i * 5 + j) || old.has(i * 5 + j)); const k = Math.exp(-q * 9);
      for (const x of h?.list ?? []) { const [i, j] = x.at, was = num(this.grid[i][j]) || x.hp + 1; this.rival(CX(i), CY(j), was - (was - x.hp) * sm(q / .16), 1 + .10 * k, 14 * k * Math.sin(q * 60), 8 * k * Math.sin(q * 70)); this.star(CX(i) - 20, CY(j) - 26, 58, q / .34, 4); }
    });
    for (const x of h?.list ?? []) this.grid[x.at[0]][x.at[1]] = 'ch' + x.hp;
  }
  /** beaten: the blow lands (ti seconds in), he turns to gold, the laurel closes round him, he is the wild. early(q): what flies toward him */
  async beaten(e: Beaten, o: { ti: number; dur: number; early?: (q: number, at: Pos) => void; after?: (q: number, at: Pos, m: number) => boolean; shake?: number }) {
    const is = (i: number, j: number) => e.list.some(x => x.at[0] === i && x.at[1] === j); let hit = false, turned = false; const S = this.winS.seq('become');
    await this.phase(o.dur, q => {
      this.still(this.grid, q < o.ti ? .375 : 0, is); const v = q - o.ti; this.fxg.clear();
      if (v >= 0 && !hit) { hit = true; this.hooks.shake(o.shake ?? 15, 8); this.hooks.sound('chbeat'); } if (v > .85 && !turned) { turned = true; this.hooks.sound('turn'); }
      for (const x of e.list) {
        const [i, j] = x.at, X = CX(i), Y = CY(j); if (v < 0) { this.rival(X, Y, 0, 1 + .03 * Math.sin(q * 30), 2 * Math.sin(q * 50)); continue; }
        if (o.after?.(v, x.at, x.m)) continue; const u = v * 1.2;
        if (u > 1.62) this.wildCell(i, j, x.m); else { this.top.put(S[Math.min(S.length - 1, Math.floor(v * SPF + 1e-6))], X, Y); const p = clamp((u - 1.34) / .22); if (p > 0) this.words.push(gold('X' + x.m, 50, X, Y + 34, p < 1 ? back(p) : 1)); }
        this.star(X, Y, 84, v / .32, 6);
      }
      for (const x of e.list) o.early?.(q, x.at);
    });
    this.fxg.clear(); for (const x of e.list) this.grid[x.at[0]][x.at[1]] = 'wild' + x.m; this.rest();
  }
  /** what is left drops, new ones follow */
  async fall(e: Tumble, stay: (i: number, j: number) => boolean) {
    const g = e.grid, H = this.hooks, done = new Set<number>(); let gates = this.grid.flat().filter(c => c === 'gate').length;
    await this.phase(D.FALL, q => {
      for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) {
        const j0 = e.from[i][j], c = g[i][j], k = kind(c); if (stay(i, j)) { this.wildCell(i, j, num(c)); continue; } const a = D.tumble(i, j, j0, q), y = a.y, v = a.v, dt = a.dt, mv = j0 !== j, o = dt !== null && mv ? D.land(dt, L3) : (L3[0] = L3[1] = 1, L3[2] = 0, L3), id = i * 5 + j;
        if (mv && dt !== null && !done.has(id)) { done.add(id); if (k === 'challenger' && j0 < 0) { H.shake(9, 10); H.land([i, j]); H.sound('chland'); } else if (k === 'gate' && j0 < 0) { H.sound('gate', { n: ++gates }); if (gates === 3 && this.mode === 'base') H.sound('gasp'); } else if (j === 4 || (i + j) % 3 === 0) H.sound('drop'); }
        if (k === 'challenger' && (j0 >= 0 || dt !== null)) { if (j0 < 0 && dt !== null) this.dust(CX(i), CY(j) + 76, dt); this.rival(CX(i), y, num(c), 1, 0, 0, o[2], o[0], o[1]); } else if (k === 'wild' && y > BRD.y0 + 70) this.wild(CX(i), y + o[2], num(c), 1, 1, id); else if (k === 'wild') this.tagged(num(c), CX(i), y + o[2], D.smear(v), o[0], o[1]); else this.cell(k, CX(i), y + o[2], D.smear(v), 0, o[0], o[1]);
      }
    }, true);
    this.grid = g.map(c => c.slice()); this.rest(); await this.clock.run(.14);
  }
  /** his cut runs across the board: a flat blade of light from sx,sy to the one it hits */
  cut(q: number, x: number, y: number, sx: number, sy: number) {
    if (q < 0 || q >= .34) return; const e = clamp(q / .10), al = 1 - clamp((q - .08) / .26), X = x - 110 * Math.sign(x - sx || 1) * -1, n = 24, g = this.fxg;
    for (const [wd, col, m] of [[60, 0xffcc57, .85], [30, 0xffffeb, 1]] as const) {
      const hx = sx + (X - sx) * e, P: number[] = [], up = (p: number, k: number) => { const px = sx + (hx - sx) * p, r = (px - sx) / (x - sx), py = sy + (y - sy) * r - 70 * Math.sin(Math.PI * clamp((px - sx) / (X - sx))); return [px, py + k * Math.sin(Math.PI * p ** 1.5)]; };
      for (let i = 0; i <= n; i++) P.push(...up(i / n, -wd)); for (let i = n; i >= 0; i--) P.push(...up(i / n, wd * .35)); g.poly(P).fill({ color: col, alpha: al * m });
    }
  }
}
export { same };
