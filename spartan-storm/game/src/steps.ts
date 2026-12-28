/** WARRIOR WIN and SPARTAN WIN (blender/bigwins.py, his picks): a stone tablet slams in behind the number, a bronze one breaks it, a helmet drops onto its edge, both knights throw up their swords and laurel falls from the seats.
 *  Everything is measured in the film's own 1920 x 1080 picture. big.ts says which second it is. */
import { Container, Graphics, Matrix, Mesh, MeshGeometry, RenderTexture, Sprite, Texture } from 'pixi.js';
import { clamp, sm, TW } from './clock'; import { bring, drop, MAN, renderer, Sheet, TIER } from './files'; import { rng } from './gen'; import { Layer } from './layer'; import type { Place } from './layout'; import { Morph } from './mv'; import { gold, Txt, width } from './text'; import { clipOf } from './worlds';
/** from how many times the bet (in hundredths of it) */ export const THR = [5000, 25000];
/** when the number passes them, when it is there, when the swords go up, when they come down for the storm */ export const T1 = 2.55, T2 = 4.22, T3 = 6.10, TW1 = 4.30, UP = 94 / 24, W0 = 169 / 24 + .15;
const STONE = { cx: 960, cy: 482, l1: 112, y1: 392, w1: 800, l2: 214, y2: 560, w2: 790 }, BRONZE = { cx: 960, cy: 492, l1: 118, y1: 398, w1: 830, l2: 226, y2: 566, w2: 840 }, INK = 0x210d17, XB = 212, GX = 1716, GY = 985, SW = 1010, SH = 490;
type Tab = typeof STONE; type Look = { tint: number[]; rim: number[]; ghost?: boolean };
/** how far the number has come after q seconds: it passes every step at its moment, faster and faster, then it runs out. Never backwards */
export function count(q: number, v: number, high: number): number {
  const K: [number, number, number][] = high > 1 ? [[1.15, 0, 1250], [T1, THR[0], 5750], [T2, THR[1], 17000], [T3, v, 0]] : [[1.15, 0, 1250], [T1, THR[0], 5750], [TW1, v, 0]]; if (q <= K[0][0]) return 0;
  for (let i = 0; i + 1 < K.length; i++) { const [a, x, m0] = K[i], [b, y, n0] = K[i + 1]; if (q >= b) continue; const h = b - a, u = (q - a) / h, s = 3 * (y - x) / h, p = i ? 3 * (x - K[i - 1][1]) / (a - K[i - 1][0]) : s, r = K[i + 2] ? 3 * (K[i + 2][1] - y) / (K[i + 2][0] - b) : 0, m = Math.min(m0, s, p), n = Math.min(n0, s, r); return x * (1 + 2 * u) * (1 - u) ** 2 + m * h * u * (1 - u) ** 2 + y * u * u * (3 - 2 * u) + n * h * u * u * (u - 1); }
  return v;
}
/** how a tablet comes in, s seconds since it hit (below 0: it still falls): dy, size, turn, squash */
const slam = (s: number): [number, number, number, number, number] => { if (s < 0) { const e = 1 - clamp(1 + s / .18) ** 2.3; return [-830 * e, 1 + .26 * e, -7 * e, 1, 1]; } const a = Math.exp(-12 * s); return [8 * a * Math.sin(31 * s), 1 + .030 * a * Math.cos(36 * s), .7 * a * Math.sin(27 * s), 1 + .022 * a * Math.cos(40 * s), 1 - .040 * a * Math.cos(40 * s)]; };
class Tablet extends Container {
  private sh: Sprite; body = new Container(); private t = new Txt(96); private key = '';
  constructor(S: Sheet, pic: string, private T: Tab) { super(); const p = S.pic(pic), one = () => { const s = new Sprite(p.tex); s.anchor.set(p.ax, p.ay); s.scale.set(p.k); return s; }; this.sh = one(); this.sh.tint = 0; this.sh.alpha = .38; this.k = p.k; this.body.addChild(one(), this.t); this.addChild(this.sh, this.body); this.visible = false; }
  private k: number;
  /** wide: the number at its longest, so that its letters keep their size while it runs */
  words(l1: string, num: string, wide: string, pop = 1) { const T = this.T, k = l1 + num + '|' + wide + pop.toFixed(3); if (k === this.key) return; this.key = k; const a = Math.min(T.l1, T.l1 * T.w1 / width(l1, T.l1)), b = Math.min(T.l2, T.l2 * T.w2 / width(wide, T.l2)); this.t.set([gold(l1, a, 0, T.y1 - T.cy), gold(num, b, 0, T.y2 - T.cy, pop)]); }
  put(m: [number, number, number, number, number], dy: number, out: number) { const [y, z, r, sx, sy] = m, T = this.T, k = z * (1 - out), a = r * Math.PI / 180; this.visible = k > .02 && T.cy + y + dy > -420; for (const [o, x, yy, q] of [[this.sh, 14 * .7, 14, this.k], [this.body, 0, 0, 1]] as [Container, number, number, number][]) { o.position.set(T.cx + x, T.cy + y + dy + yy); o.rotation = a; o.scale.set(k * sx * q, k * sy * q); } }
}
export class Steps {
  /** behind the knights */ back = new Container(); /** the knights with their swords up, in the film's picture */ men = new Container(); ready = false;
  private leaves = new Layer('normal', 34); private box = new Container(); private bits = new Layer('normal', 22); private helm = new Layer('normal', 2); private sparks = new Layer('normal', 48); private stone?: Tablet; private bronze?: Tablet; private S?: Sheet; private m: { b?: Morph; g?: Morph } = {}; private c: any = {}; private rt?: RenderTexture; private pieces: { o: Container; x: number; y: number; v: number[] }[] = []; private shards = new Container(); private broken = false; private wait_: Promise<void> | null = null; private pl!: Place;
  constructor(private ui: Sheet) { this.back.eventMode = this.men.eventMode = 'none'; this.back.addChild(this.leaves, this.box); this.back.visible = this.men.visible = false; }
  private static get J() { return MAN.json[TIER].steps; }
  static files(men = true): string[] { const J = Steps.J; if (!J) return []; const L = [...new Sheet(TIER, 'st').files]; if (men) for (const n of ['b', 'g']) L.push(...clipOf('st' + n, J[n]).files); return L.every(f => f in MAN.files) ? L : []; }
  /** the knights are only seen where there is room beside the tablet */ private want = true;
  prepare(men: boolean): Promise<void> {
    if (this.ready) return Promise.resolve(); this.want = men; const L = Steps.files(men); if (!L.length) return Promise.resolve();
    return this.wait_ ??= (async () => { try { await bring(L); const S = this.S = new Sheet(TIER, 'st').ready(); this.stone = new Tablet(S, 'slab', STONE); this.bronze = new Tablet(S, 'bronze', BRONZE); this.box.addChild(this.stone, this.shards, this.bits, this.bronze, this.helm, this.sparks); if (men) for (const n of ['b', 'g'] as const) { const c = clipOf('st' + n, Steps.J[n]); let m = this.m[n]; if (!m) { m = this.m[n] = Morph.cells(c, -c.ax / c.k, -c.ay / c.k, 1 / c.k); m.position.set(n === 'b' ? XB : GX, GY); this.men.addChild(m); } m.use(c as any); m.at(0); this.c[n] = c; } this.crack(); this.ready = true; } catch (e) { console.warn('no tablets', e); } this.wait_ = null; })();
  }
  release() { if (!this.ready) return; this.ready = false; for (const n of ['b', 'g'] as const) this.m[n]?.rest(); for (const l of [this.leaves, this.bits, this.helm, this.sparks]) { for (const s of l.pool) s.texture = Texture.EMPTY; } this.stone?.destroy({ children: true }); this.bronze?.destroy({ children: true }); this.stone = this.bronze = undefined; for (const f of Steps.files(true)) drop(f); }
  /** the stone tablet cut along its cracks: every piece shows its part of one picture, which is painted at the moment it breaks */
  private crack() {
    if (this.pieces.length) return; const k = Math.min(1, Steps.J.k * 1.1), rt = this.rt = RenderTexture.create({ width: Math.ceil(SW * k), height: Math.ceil(SH * k), resolution: 1 }); rt.source.autoGarbageCollect = false; const P = (Steps.J.shards as number[][]).map(q => [q[0] * SW, q[1] * SH]);
    P.forEach(([px, py], i) => {
      let G: number[][] = [[0, 0], [SW, 0], [SW, SH], [0, SH]]; P.forEach(([qx, qy], j) => { if (j === i) return; const nx = qx - px, ny = qy - py, d = (nx * (px + qx) + ny * (py + qy)) / 2, side = (p: number[]) => nx * p[0] + ny * p[1] - d, N: number[][] = []; G.forEach((a, n) => { const b = G[(n + 1) % G.length], s = side(a), t = side(b); if (s <= 0) N.push(a); if ((s < 0 && t > 0) || (s > 0 && t < 0)) { const u = s / (s - t); N.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]); } }); G = N; });
      const X = G.map(p => p[0]), Y = G.map(p => p[1]), cx = (Math.min(...X) + Math.max(...X)) / 2, cy = (Math.min(...Y) + Math.max(...Y)) / 2, idx: number[] = []; for (let n = 1; n + 1 < G.length; n++) idx.push(0, n, n + 1);
      const mesh = new Mesh({ geometry: new MeshGeometry({ positions: new Float32Array(G.flatMap(p => [p[0] - cx, p[1] - cy])), uvs: new Float32Array(G.flatMap(p => [p[0] / SW, p[1] / SH])), indices: new Uint32Array(idx) }), texture: rt }), ln = new Graphics(), o = new Container(), rim = (a: number[], b: number[]) => (a[0] < 1 && b[0] < 1) || (a[1] < 1 && b[1] < 1) || (a[0] > SW - 1 && b[0] > SW - 1) || (a[1] > SH - 1 && b[1] > SH - 1), out = (p: number[]) => { const m = 24; return [Math.max(m, Math.min(SW - m, p[0])) - cx, Math.max(m, Math.min(SH - m, p[1])) - cy]; };
      G.forEach((a, n) => { const b = G[(n + 1) % G.length]; if (rim(a, b)) return; const p = out(a), q = out(b); ln.moveTo(p[0], p[1]).lineTo(q[0], q[1]); }); ln.stroke({ color: INK, width: 5, cap: 'round' }); o.addChild(mesh, ln); this.shards.addChild(o); this.pieces.push({ o, x: cx - SW / 2, y: cy - SH / 2, v: (Steps.J.shards as number[][])[i].slice(2) });
    }); this.shards.visible = false;
  }
  private breakUp(num: string) { this.broken = true; const st = this.stone!, r = renderer(); st.words('WARRIOR WIN', num, num); if (!r) return; const b = st.body, k = this.rt!.width / SW, was = [b.x, b.y, b.rotation, b.scale.x, b.scale.y]; b.position.set(0, 0); b.rotation = 0; b.scale.set(1); r.render({ container: b, target: this.rt!, transform: new Matrix(k, 0, 0, k, this.rt!.width / 2, this.rt!.height / 2), clear: true, clearColor: [0, 0, 0, 0] } as any); b.position.set(was[0], was[1]); b.rotation = was[2]; b.scale.set(was[3], was[4]); }
  place(pl: Place) {
    this.pl = pl; const b = pl.big, z = pl.kind === 'port' ? pl.W * .97 / 1149 : pl.kind === 'land' ? pl.u * .36 : pl.film.s; if (pl.kind === 'wide') this.box.position.set(pl.film.x, pl.film.y); else this.box.position.set(b.cx - 960 * z, (b.words + b.count) / 2 + (pl.kind === 'port' ? 6 * pl.u : 0) - 487 * z); this.box.scale.set(z);
  }
  begin(pl: Place, look?: { black?: Look; gold?: Look }) {
    this.pl = pl; this.broken = false; this.shown = true; this.shards.visible = false; this.back.visible = true; this.men.visible = false; for (const l of [this.leaves, this.bits, this.helm, this.sparks]) l.clear(); if (this.stone) this.stone.visible = false; if (this.bronze) this.bronze.visible = false;
    this.place(pl);
    for (const [n, l, sd] of [['b', look?.black, 1], ['g', look?.gold, -1]] as const) { const m = this.m[n], k = this.c[n]?.k ?? 1; if (!m) continue; if (l?.ghost) m.light(2, [1, 1, 1], [0, 0, 0, 0], 2.6 * k, 0, .94); else if (l) m.light(1, l.tint, l.rim, sd * 9 * k * .87, 4 * k); else m.light(0); }
  }
  end() { this.back.visible = this.men.visible = this.shards.visible = false; }
  get swords() { return this.ready && this.want && !!this.m.b; }
  /** both of them, n pictures after the swords began to go up. down: pictures since the storm made them lower them again (below 0: not yet). false: they stand as before */
  cheer(n: number, down: number, /** where the waves have him: across, down, turned */ ride?: (who: 'b' | 'g') => [number, number, number] | null, /** nobody stands there afterwards: they stay */ hold = false): { b: boolean; g: boolean } {
    if (!this.swords) return { b: false, g: false }; const { b, g } = this.m, B = down < 3 ? (n < 14 ? n : 14 + (n - 14) % 16) : Math.max(0, 17 - down), r = (n - 17) % 32, Gk = down >= 0 ? Math.min(58, 34 + down) : n < 17 ? n : 17 + (r < 16 ? r : 32 - r); b!.at(B); g!.at(Gk); const L = { b: hold || down < 17, g: hold || down < 25 }; b!.visible = L.b; g!.visible = L.g; for (const [m, x, n_] of [[b!, XB, 'b'], [g!, GX, 'g']] as [Morph, number, 'b' | 'g'][]) { const r_ = ride?.(n_); m.position.set(x + (r_?.[0] ?? 0), GY + (r_?.[1] ?? 0)); m.rotation = r_?.[2] ?? 0; } this.men.visible = true; return L;
  }
  /** chips that break off all round when a tablet lands */
  private chips(s: number, cy: number, hw: number, hh: number, seed: number, n: number, big: number, kinds: number) { if (s < 0 || s >= 1) return; const r = rng(seed); for (let i = 0; i < n; i++) { const e = r() * 2 * (hw + hh), sd = i % 2 ? -1 : 1, x = e < 2 * hw ? hw * (2 * r() - 1) : sd * hw, y = e < 2 * hw ? sd * hh : hh * (2 * r() - 1), vx = x / hw * (300 + 320 * r()) + 240 * r() - 120, vy = y / hh * (140 + 240 * r()) - 160 - 300 * r(), k = (8 + 13 * r()) * big / 15; this.bits.put(this.S!.pic('chip' + (i % kinds + 3 * (i % 2))), 960 + x + vx * s, cy + y + vy * s + 1300 * s * s, k, k, r() * TW + (18 * r() - 9) * s); } }
  /** q: the second of the show; high: 1 stone, 2 bronze; num: the number now; passed: what it said as it passed the second step; dy: how far the board has gone up */
  draw(q: number, high: number, num: string, wide: string, passed: string, name: string, pop: number, out: number, dy: number, w: number) {
    if (!this.ready) return; const s1 = q - T1, s2 = high > 1 ? q - T2 : -9; this.bits.begin(); this.helm.begin(); this.sparks.begin(); this.leaves.begin();
    if (s1 > -.18 && s2 < 0 && this.shown) { this.stone!.words('WARRIOR WIN', num, high > 1 ? passed : wide, high > 1 ? 1 : pop); this.stone!.put(slam(s1), dy, high > 1 ? 0 : out); } else this.stone!.visible = false; if (this.shown) this.chips(s1, 482, 470, 214, 4, 18, 1, 2);
    if (s2 >= 0 && s2 < 1.1 && this.shown) { if (!this.broken) this.breakUp(passed); this.shards.visible = true; for (const { o, x, y, v } of this.pieces) { const vx = x * v[0] + v[1], vy = y * v[2] - v[3]; o.position.set(960 + x + vx * s2, 482 + y + vy * s2 + 1450 * s2 * s2); o.rotation = v[4] * s2 * Math.PI / 180; } this.chips(s2, 482, 430, 200, 8, 22, 1.15, 3); } else this.shards.visible = false;
    if (s2 > -.18) {
      this.bronze!.words(name, num, wide, pop); this.bronze!.put(slam(s2), dy, out); const h = s2 - .44; if (h > -.20) { const e = h < 0 ? 1 - clamp(1 + h / .20) ** 2.2 : 0, k = h >= 0 ? Math.exp(-11 * h) * Math.cos(34 * h) : 0, p = this.S!.pic('helm'), z = 1 - out, y = 492 + (336 - 492) * z - 560 * e + dy; if (z > .02) { this.helm.put(p, 967, y + 10, (1 + .10 * k) * z, (1 - .13 * k) * z, -16 * e * Math.PI / 180, .38, 0); this.helm.put(p, 960, y, (1 + .10 * k) * z, (1 - .13 * k) * z, -16 * e * Math.PI / 180); } }
      if (s2 >= .03 && s2 < .6) { const r = rng(13), u = s2 / .6, p = this.ui.pic('spark'); for (let i = 0; i < 48; i++) { const j = i % 8, sx = j < 4 ? -1 : 1, [a, sy, b] = [[1, -1, 1], [1, 1, 1], [1, 1, 0], [1, -1, .5]][j % 4], an = (sx > 0 ? 0 : Math.PI) + .8 * r() - .4, v = 260 + 640 * r(), L = Math.max(3, 34 * (1 - u)) * (.5 + .6 * r()), dx = Math.cos(an) * v, dy2 = Math.sin(an) * v + 1800 * s2, l = Math.hypot(dx, dy2) || 1; this.sparks.put(p, 960 + sx * 476 * a + Math.cos(an) * v * s2 - dx / l * L / 2, 492 + sy * 228 * b + Math.sin(an) * v * s2 + 900 * s2 * s2 - dy2 / l * L / 2, L / 56, 5.4 * (1 - .5 * u) / 8, Math.atan2(dy2, dx), 1 - u * u, i % 3 ? 0xffcc47 : 0xfff7cc); } }
      const t = s2 - .05, pl = this.pl, wideP = pl.kind === 'wide', k = wideP ? pl.film.s : this.box.scale.x * 1.15, p = this.S!.pic('sprig'), stop = q - Math.max(0, w), L = Steps.J.leaves as number[][]; void stop;
      L.forEach(([per, d, x0, sw, ph, sz, v], i) => { const a = t - d; if (a < 0) return; const j = Math.floor(a / per), u = a / per - j; if (w > 0 && d + j * per > t - w) return; const x = (x0 + j * 417) % 1920, y = -70 + 1150 * u, X = x + sw * Math.sin(ph + u * per * v) + (260 + 30 * (i % 7)) * Math.max(0, w - .35) ** 2, z = sz * 1.45 / 44 * k; this.leaves.put(p, X * pl.W / 1920, y * pl.H / 1080, i % 2 ? z : -z, z, ph + .8 * Math.sin(ph + u * per * v * 1.3) + u * 2.2 * (i % 2 ? 1 : -1), 1 - out); });
    }
    this.bits.end(); this.helm.end(); this.sparks.end(); this.leaves.end();
  }
  /** the stone tablet has been seen (a press may have gone straight to the bronze one) */ shown = true;
}
void sm;
