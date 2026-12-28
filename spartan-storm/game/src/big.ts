/** BIG WIN and TOTAL WIN: both knights leap in, their swords meet, and the words come out of the sparks (blender/winclash.py). */
import { Container, Sprite, Texture } from 'pixi.js';
import { breath, drop, load, MAN, type Sheet, TIER, upload } from './files';
import { clashClip, Morph } from './mv';
import { back, sm, TW, type Clock } from './clock';
import { Layer } from './layer';
import type { Place } from './layout';
import { rng } from './gen';
import { gold, Txt, width, type Word } from './text';
import type { Knight } from './knights';
const HIT = .755, STOP = .15, OFF = .20, LAND = 1.45, DUR = 5.6, ZF = 1 / 1.15;
export class BigWin extends Container {
  dim = new Sprite(Texture.WHITE); fig = new Container(); men = new Container(); shade = new Layer('normal', 2); fx = new Layer('normal', 90); txt = new Txt(128); flash = new Sprite(Texture.WHITE); private m: { b?: Morph; g?: Morph } = {}; private c: any = {}; ready = false; private skip = 0; active = false; /** the standing knights: they step out of the dark with the show */ men0?: Container; pl!: Place; 
  constructor(private clock: Clock, private ui: Sheet, private puff: Sheet, private shake: (a: number, k: number) => void, private snd: (n: string, stop?: boolean) => void, private money: (hundredths: number) => string) {
    super(); this.dim.tint = 0; this.flash.tint = 0xfff0d6; this.fig.addChild(this.shade, this.men, this.fx); this.addChild(this.dim, this.fig, this.flash, this.txt); this.visible = false; this.eventMode = 'none';
  }
  static files(): string[] { const j = MAN.json[TIER].clash; return j ? [...clashClip(TIER, 'b').files, ...clashClip(TIER, 'g').files] : []; }
  private wait_: Promise<void> | null = null;
  /** the pictures of the clash come onto the graphics card when the book says there will be one, and leave it afterwards */
  prepare(): Promise<void> { if (this.ready || !MAN.json[TIER].clash) return Promise.resolve(); return this.wait_ ??= (async () => { try { await Promise.all(BigWin.files().map(f => load(f))); for (const f of BigWin.files()) { upload(f); await breath(); } for (const n of ['b', 'g'] as const) { const c = clashClip(TIER, n); let m = this.m[n]; if (!m) { m = Morph.cells(c, -c.ax / c.k, -c.ay / c.k, 1 / c.k); this.m[n] = m; this.men.addChild(m); } m.use(c as any); this.c[n] = c; } this.ready = true; } catch (e) { console.warn('no clash', e); } this.wait_ = null; })(); }
  release() { if (!this.ready) return; this.ready = false; for (const n of ['b', 'g'] as const) this.m[n]?.rest(); for (const f of BigWin.files()) drop(f); }
  place(pl: Place) { this.pl = pl; for (const s of [this.dim, this.flash]) { s.position.set(-40, -40); s.width = pl.W + 80; s.height = pl.H + 80; } }
  /** a tap: first to the end of the count, then away */
  tap() { this.skip++; }
  async show(amount: number, label: string, men: { black?: Knight; gold?: Knight }, o: { hold?: number; look?: { black?: { tint: number[]; rim: number[]; ghost?: boolean }; gold?: { tint: number[]; rim: number[]; ghost?: boolean }; ghosts?: boolean; who: { black: boolean; gold: boolean }; flash: number } } = {}) {
    const pl = this.pl, b = pl.big, wide = pl.kind === 'wide', withMen = this.ready, z0 = 1; void z0; this.visible = true; this.active = true; this.flash.alpha = 0; this.dim.alpha = 0; const home = this.men0?.parent, at0 = home && this.men0 ? home.getChildIndex(this.men0) : 0; if (home && this.men0) this.addChildAt(this.men0, 1); this.skip = 0; const J = MAN.json[TIER].clash, cross: [number, number] = J ? J.cross : [960, 190], n = J ? J.n : 0, L_ = o.look, K = (L_ ? [men.black, men.gold].filter(k => k) : [men.black, men.gold].filter(k => k?.visible)) as Knight[], full = this.money(amount), size = Math.min(b.size, b.size * b.width / Math.max(1, width(full, b.size))), lab = Math.min(b.label, b.label * b.width / Math.max(1, width(label, b.label))); let landed = false, words = false, sum = false, hit = false, handed = false, end = DUR, q = 0, cs = 0; const rate = this.clock.rate; this.clock.rate = 1;
    if (withMen) { for (const k of K) k.visible = false; for (const [n, l, sd] of [['b', L_?.black, 1], ['g', L_?.gold, -1]] as const) { const m = this.m[n]; if (l?.ghost) m?.light(2, [1, 1, 1], [0, 0, 0, 0], 2.6 * this.c[n].k, 0, .94); else if (l) m?.light(1, l.tint, l.rim, sd * 9 * this.c[n].k / ZF * .87, 4 * this.c[n].k); else m?.light(0); } } this.flash.tint = L_?.flash ?? 0xfff0d6; this.snd('leap');
    const step = (qq: number, dt: number): boolean => {
        q = qq; const out = sm((q - end + .35) / .35); this.dim.alpha = .56 * sm(q / .30) * (1 - out); const h = q - HIT, lean = 1 + .16 * sm((q - .25) / .45) * (1 - sm((q - HIT - STOP - .05) / .50)), cy = 540 + (cross[1] + 70 - 540) * .62, X1 = 960 + (cross[0] - 960) * lean, Y1 = cy + (cross[1] - cy) * lean, S = b.s, fx = wide ? pl.film.x : pl.W / 2 - 960 * S, fy = wide ? pl.film.y : b.y - Y1 * S;
        this.fig.position.set(fx, fy); this.fig.scale.set(S); this.shade.begin(); this.fx.begin(); const fr = (q < HIT + .04 ? q : q < HIT + .04 + STOP ? HIT + .04 : q - STOP) * 24, i = Math.floor(fr + 1e-6), jx = h >= 0 && h < STOP + .04 ? 3.5 * Math.sin(q * 120) : 0;
        if (withMen) {
          if (i < n || !wide) { const dg = 26 * (q < 1 ? 1 - sm((q - OFF) / .40) : sm((q - 1.02) / .36)) * (wide ? 1 : 0), ft = J.feet, a = Math.min(n - 1, i) * 2, f1 = Math.min(n - 1, fr), i0 = Math.floor(f1), w1 = f1 - i0, i1 = Math.min(n - 1, i0 + 1); this.men.visible = true; this.men.alpha = (wide ? 1 : 1 - out) * (L_?.ghosts ? Math.min(1, .45 + 5.5 * q) : 1); for (const who of ['b', 'g'] as const) { const m = this.m[who]!, c = this.c[who], x = c.x[i0] * (1 - w1) + c.x[i1] * w1 + (who === 'g' ? dg : 0) + (L_ && !L_.ghosts && !L_.who[who === 'b' ? 'black' : 'gold'] ? (who === 'b' ? -1 : 1) * 560 * (1 - sm(q / .50)) : 0), y = c.y[i0] * (1 - w1) + c.y[i1] * w1; m.at(f1); m.position.set(960 + x * lean + jx, cy + (540 + y - cy) * lean); m.scale.set(lean); } for (const [m, off] of [[0, 0], [1, dg]]) { const f = ft[a + m]; if (!f) continue; const kk = Math.max(0, 1 - f[1] / 1.1); if (kk > 0 && Math.abs(f[0] - 960) >= 540) this.shade.put(this.ui.pic('shade'), 960 + (f[0] + off + 32 - 960) * lean, cy + (981 - cy) * lean, 154 / 78 * (.55 + .45 * kk), 23 / 12 * (.55 + .45 * kk), 0, .30 * kk * (1 - out), 0x201008); } }
          else if (!handed) { handed = true; this.men.visible = false; men.black && (men.black.f = i % 96); men.gold && (men.gold.f = (20 + i) % 96); for (const k of K) k.visible = true; }
          for (const [t0, s] of [[OFF, .40], [LAND, .52]]) { const d = (q - t0) / .5; if (d > 0 && d < 1 && !L_?.ghosts) { const P = this.puff.seq('big'); for (const x of [272, 1682]) this.fx.put(P[Math.min(P.length - 1, Math.floor(d * P.length))], x, 985, s / .52); } }
        }
        if (h >= 0 && !hit) { hit = true; this.shake(24, 8); this.snd('clash'); } if (q >= LAND && !landed && withMen) { landed = true; this.shake(8, 8); this.snd('thud'); } this.flash.alpha = h >= 0 && h < .10 ? .34 * (1 - h / .10) : 0;
        if (h >= 0 && h < .75) {
          const u = h / .75, k = (.45 + .55 * (1 - (1 - Math.min(1, u * 3)) ** 2)) * (u < .45 ? 1 : Math.max(0, 1 - (u - .45) / .55)); this.fx.put(this.ui.pic('star'), X1, Y1, 1.5 * k, 1.5 * k, .4); const r = rng(21), p = this.ui.pic('spark');
          for (let m = 0; m < 64; m++) { const a = r() * TW, v = 260 + 790 * r(), L = Math.max(3, 34 * (1 - u)) * (.5 + .6 * r()), dx = Math.cos(a) * v, dy = Math.sin(a) * v + 1800 * h, l = Math.hypot(dx, dy) || 1, x = X1 + Math.cos(a) * v * h - dx / l * L / 2, y = Y1 + Math.sin(a) * v * h + 900 * h * h - dy / l * L / 2; this.fx.put(p, x, y, L / 56, 5.4 * (1 - .5 * u) / 8, Math.atan2(dy, dx), 1 - u * u, m % 3 ? 0xffcc47 : 0xfff7cc); }
        }
        // the count: in the decimals of where it is going, from its first picture on
        const W: Word[] = [], cnt = this.skip > 0 ? Math.min(1, (cs += dt) / .12 + sm((q - 1.15) / 1.85)) : sm((q - 1.15) / 1.85), u2 = (q - HIT - .26) / .32, sx = fx + X1 * S, sy = fy + Y1 * S; if (this.skip > 0 && q < 3) { /* the rest of the clash still plays */ }
        if (q >= .95 && !words) { words = true; this.snd(label === 'BIG WIN' ? 'cheers' : 'total'); } if (cnt > 0 && cnt < 1) this.snd('tick'); else if (cnt >= 1 && !sum) { sum = true; if (q < 2.9) this.snd('total', true); this.snd('count_end'); if (label !== 'BIG WIN') this.snd('cheers'); }
        const d = q - 3; if (u2 > 0) { const z2 = (.12 + .88 * (1 - (1 - Math.min(1, u2)) ** 3)) * (d > 0 ? 1 + .07 * Math.exp(-d * 7) * Math.cos(d * 24) : 1), z = z2 * (1 - out); if (z > .02) { const dec = full.includes('.') ? full.split('.')[1].length : 0; W.push(gold(cnt >= 1 ? full : (this.money(Math.floor(amount * cnt)) as string).replace(/(\.\d+)?$/, m => (m || '.').padEnd(dec + 1, '0').slice(0, dec + 1)), size * z, b.cx, b.count - .47 * size * (1 - z2), 1)); } if (d >= 0 && d < .6) for (let m = 0; m < 16; m++) { const a = TW * m / 16, r = rng(m + 5), k = S * (wide ? 1 : 1.2), R = (300 + 330 * (d / .6)) * (.7 + .5 * r()), y = (120 + 170 * (d / .6)) * (.7 + .5 * r()); this.fx.put(this.ui.pic('twinkle'), (b.cx + Math.cos(a) * R * k - fx) / S, (b.count + Math.sin(a) * y * k - fy) / S, (30 * Math.sin(Math.PI * d / .6) + .1) / 60 * (wide ? 1 : 2), (30 * Math.sin(Math.PI * d / .6) + .1) / 60 * (wide ? 1 : 2), a, 1, 0xfff2b3); } }
        const u = (q - HIT - .10) / .30; if (u > 0) { const f = Math.min(1, u), z = back(f) * (1 - out), mv = 1 - (1 - f) ** 3; if (z > .02) W.push(gold(label, lab * Math.max(.02, z), sx + (b.cx - sx) * mv, sy + (b.words - sy) * mv, 1)); }
        this.txt.set(W); this.shade.end(); this.fx.end(); if (this.skip >= 2 && q < end - .35 && q > 1.6) end = q + .35; return q >= end;
    }; step(0, 0); await this.clock.loop(step);
    void o; if (home && this.men0) home.addChildAt(this.men0, at0); this.visible = false; this.active = false; this.txt.set([], ''); this.clock.rate = rate; for (const k of K) k.visible = true;
  }
}
