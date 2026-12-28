/** The loading screen and the way into the game (blender/loadfilm.py): both knights back to back in the arena, the thin gold line shows the real loading, they leap to their places, three cards drop, PRESS TO START;
 *  then the cards go, the name shrinks into its place on top of the board, the board falls in and the first symbols land. */
import { Container, Graphics, Rectangle, RenderTexture, Sprite, Texture } from 'pixi.js';
import { back, clamp, mix, sm } from './clock'; import { drop, loaded, MAN, Sheet, src, TIER, renderer } from './files'; import { knightClip, Morph, type Clip } from './mv'; import { Layer } from './layer'; import type { Place } from './layout'; import { Txt } from './text';
type K = 'b' | 'g'; const KN: K[] = ['g', 'b'];
/** seconds of the film */
/** how soft: the smaller the softer */ const SOFT_K = .85;
const LEAP = 1.95, FULL = 4.30, FLIP = .16, CARD = [3.46, 3.80, 4.14], CR = 5 / 30, UP = .29, HANG = .06, DOWN = .25, REC = 14 / 30, HOP = .36, D1 = { g: 0, b: .09 }, D2 = { b: 0, g: .07 }, T2 = .24, TB0 = .36, TB = .80, TS = TB + .16, K0 = { b: 0, g: 20 };
const down = (n: K) => LEAP + D1[n] + CR + UP + HANG + DOWN, there = (n: K) => T2 + D2[n] + CR + HOP, mod = (a: number, b: number) => ((a % b) + b) % b, pulse = (q: number, w = .32) => q > 0 && q < w ? Math.sin(Math.PI * q / w) : 0, eio = (u: number) => { const v = clamp(u); return v < .5 ? 4 * v * v * v : 1 - (-2 * v + 2) ** 3 / 2; };
interface Spot { x: number; y: number; s: number }
interface Lay { u: number; a0: Record<K, Spot>; a1: Record<K, Spot>; a2: Record<K, Spot> | null; cards: { x: number[]; y: number; c: number }; logo: [number, number, number]; foot: { x: number; y: number; s: number; hw: number }; /** how far the arena is pushed up, so that there is room under their feet */ up: number; /** the cards stand on the sand (or hang over the knights) */ sand: boolean; blur: number }
export interface StartHooks { /** the press itself */ press(): void; /** the board: so many of its units over its place; null: it stands */ board(dy: number | null): void; symbols(): Promise<void>; /** the game's own knights take over; the black one is at this picture */ knights(b: number, g: number): void; sound(n: string): void; done(): void }
export const clip = (n: string): Clip & { ax: number; ay: number; k: number; files: string[]; cells?: number[][] } => { const d = TIER, j = MAN.json[d].load[n], F = j.pages.map((p: any[]) => d + '/' + p[0].replace('.png', '.webp')), fl = d + '/flow_' + n + '.webp'; return { N: j.N, loop: j.loop, keys: j.keys, w: j.w, h: j.h, fw: j.fw, fh: j.fh, q: j.q, page: (i: number) => src(F[j.pics[i][0]]), rect: (i: number) => j.pics[i], psize: (i: number) => [j.pages[j.pics[i][0]][1], j.pages[j.pics[i][0]][2]], get flow() { return src(fl); }, fsize: j.fpage, fcols: j.cols, ax: j.ax, ay: j.ay, k: j.k, cells: j.cells, files: [...F, fl] }; };
/** The arena out of focus: it is painted small and shown large, which costs a fraction of a picture. After the press the sharp one stands under it and it fades. */
class Soft {
  /** what is seen of it */ s = new Sprite(); /** 1 out of focus .. 0 sharp */ much = 1; private host = new Container(); private half = new Sprite(); private a?: RenderTexture; private b?: RenderTexture; private open = false;
  constructor(private scene: Container, private root: Container) { this.host.addChild(scene); this.s.eventMode = 'none'; root.addChildAt(this.s, 0); }
  size(W: number, H: number, blur: number) {
    const k = Math.max(.35, Math.min(1, SOFT_K / blur)), w = Math.ceil(W), h = Math.ceil(H); if (this.b && this.b.width === w && this.b.height === h && this.b.source.resolution === k) return; this.a?.destroy(true); this.b?.destroy(true);
    this.a = RenderTexture.create({ width: w, height: h, resolution: 2 * k }); this.b = RenderTexture.create({ width: w, height: h, resolution: k }); for (const t of [this.a, this.b]) t.source.autoGarbageCollect = false; this.half.texture = this.a; this.s.texture = this.b;
  }
  paint() { if (this.open || !this.b) return; const r = renderer(); r.render({ container: this.host, target: this.a, clear: true } as any); r.render({ container: this.half, target: this.b, clear: true } as any); }
  show(much: number) { this.much = much; if (much < 1 && !this.open) this.back(); this.s.alpha = much; }
  /** the living arena is under it again */ private back() { this.open = true; this.root.addChildAt(this.scene, 0); }
  end() { if (!this.open) this.back(); this.s.removeFromParent(); this.s.destroy(); this.half.destroy(); this.host.destroy(); this.a?.destroy(true); this.b?.destroy(true); }
}
export class Start extends Container {
  /** he has pressed: it is on its way out */ get pressed() { return this.p >= 0; }
  /** the arena behind it, for the one that paints */ get behindIt() { return this.soft?.s; }
  /** what has to be here before the screen can be shown, and the leaps, which may come a little later */
  static first() { return [...new Sheet(TIER, 'ld').files, ...clip('li_b').files, ...clip('li_g').files]; } static second() { return [...clip('lj_b').files, ...clip('lj_g').files]; }
  /** the board, the bar and the knights of the game stay away until it is their turn */ hides = true; away = 1; live = true; full = false; real = 0; /** tests: the bar runs as in the film */ film = false;
  private ld!: Sheet; private L!: Lay; private pl!: Place; private shade = new Layer('normal', 8); private fx = new Layer('normal', 16); private men = new Container(); private cards: { c: Container; mv: (t: number) => void }[] = []; private logo = new Sprite(); private foot = new Container(); private line = new Graphics(); private pct = new Txt(8); private btn = new Sprite(); private soft: Soft | null = null; private m: Record<string, { m: Morph; k?: string }> = {};
  private t = 0; private leapt = false; private seekT = -1; private hasLeap = false; private f = { b: 0, g: 20 }; private go: Record<K, { f0: number; d: number; t: number; T: number } | null> = { b: null, g: null }; private shown = 0; private flip = -1; /** seconds since the press */ private p = -1; private quick = false; private sh = 0; private sht = 0; private hits = new Set<string>(); private dust_: { x: number; y: number; s: number; t: number }[] = []; private syms = false; private symsDone = false; private handed = false; private real0 = -1;
  constructor(private ui: Sheet, private puff: Sheet, private names: Sheet, private scene: Container, private root: Container, private H: StartHooks, private slow: boolean) { super(); this.eventMode = 'static'; this.cursor = 'default'; this.on('pointertap', () => this.press()); }
  // ---------------------------------------------------------------- its pictures
  build() {
    const S = this.ld = new Sheet(TIER, 'ld').ready(), C = MAN.json[TIER].load.card, sp = (n: string, x: number, y: number) => { const p = S.pic(n), s = new Sprite(p.tex); s.anchor.set(p.ax, p.ay); s.scale.set(p.k); s.position.set(x, y); return s; }, z = (s: Sprite, n: string, k: number) => s.scale.set(S.pic(n).k * k), mx = C.m + C.w / 2, top = C.m + 15; for (const n of ['b', 'g']) this.knight('li_' + n, clip('li_' + n));
    for (let n = 0; n < 3; n++) {
      const c = new Container(); c.pivot.set(mx, C.m + C.h); c.visible = false; let mv = (_t: number) => { };
      if (n === 0) { c.addChild(sp('card0', 0, 0)); const h = (C.helmets as number[][]).map(([x, y]) => c.addChild(sp('helmet', x, y))); mv = t => h.forEach((s, e) => z(s, 'helmet', 1 + .30 * pulse(mod(t - .25, 2.6) - .10 * e))); }
      else if (n === 1) {
        c.addChild(sp('card1', 0, 0)); const hx = mx - 85, hy = top + 106, head = sp('ch', hx, hy - 6), wild = sp('wx5', mx + 70, top + 238), box = (x: number, y: number, w: number, h: number, col: number) => { const s = new Sprite(Texture.WHITE); s.tint = col; s.position.set(x, y); s.setSize(w, h); return s; }, bx = hx - 56, by = hy + 84; c.addChild(head, box(bx - 5, by - 5, 122, 24, 0x09080e), box(bx, by, 54, 14, 0x422129), box(bx + 58, by, 54, 14, 0x422129)); const F = [0, 1].map(i => [box(bx + i * 58, by, 54, 14, 0xed3324), box(bx + i * 58, by, 54, 5, 0xff805c)]); F.forEach(q => c.addChild(...q)); c.addChild(wild);
        mv = t => { const u = mod(t, 3.4), hp = 2 - eio((u - 1.05) / .14) - eio((u - 1.65) / .14) + 2 * eio((u - 3.0) / .3), j = [1.0, 1.60].reduce((a, v) => a + (u >= v ? Math.exp(-(u - v) * 9) * Math.sin((u - v) * 70) : 0), 0); head.x = hx + 7 * j; z(head, 'ch', 1 + .05 * Math.abs(j)); F.forEach((q, i) => { const v = clamp(hp - i); for (const [s, h] of [[q[0], 14], [q[1], 5]] as [Sprite, number][]) { s.visible = v > .01; if (v > .01) s.setSize(54 * v, h); } }); z(wild, 'wx5', 1 + .10 * pulse(u - 1.85, .40)); };
      } else {          // the faces move behind the two windows of the card
        const X = [mx - 148, mx + 5], Y = top + 120, W = X.map((x, i) => sp('win' + i, x, Y)), B = X.map((x, i) => sp('bust' + i, x, Y)); c.addChild(...W, ...B, sp('card2', 0, 0), sp('vs', mx, top + 213)); const G = [0, 1, 2, 3].map(i => c.addChild(sp('gate', mx - 114 + 76 * i, top + 62))); mv = t => { G.forEach((s, i) => z(s, 'gate', 1 + .13 * pulse(mod(t - .35, 2.8) - .14 * i))); B.forEach((s, i) => { s.y = Y + 2.2 * Math.sin(t * 2.1 + i * 1.7); }); };
      }
      mv(0); this.cards.push({ c, mv });
    }
    const p = S.pic('logo') ?? this.names.pic('stack'); this.logo.texture = p.tex; this.logo.anchor.set(.5); this.btn.visible = false; this.foot.addChild(this.line, this.pct, this.btn); this.addChild(this.shade, this.men, ...this.cards.map(c => c.c), this.fx, this.logo, this.foot); if (!this.slow) this.soft = new Soft(this.scene, this.root);
  }
  private knight(n: string, c: any) { const old = this.m[n]; if (old) { old.m.rest(); old.m.destroy(); } const m = Morph.cells(c, -c.ax / c.k, -c.ay / c.k, 1 / c.k); m.use(c); m.visible = false; this.men.addChildAt(m, n.endsWith('g') ? this.men.children.length : 0); this.m[n] = { m }; }
  /** the leaps are here */ leaps() { for (const n of ['b', 'g']) this.knight('lj_' + n, clip('lj_' + n)); this.hasLeap = true; }
  /** the game's own, sharper knights are here: they stand in from now on */ sharp() { try { for (const n of ['b', 'g']) this.knight('li_' + n, knightClip(TIER, n)); } catch { /* the first ones stay */ } }
  // ---------------------------------------------------------------- where everything stands
  place(pl: Place) {
    this.pl = pl; const { W, H } = pl, a = W / H, st = pl.safe.t, sb = pl.safe.b; this.hitArea = new Rectangle(-60, -60, W + 120, H + 120);
    if (a >= 1.2) {
      const s = Math.min(W / 1920, H / 1080), fit = pl.kind === 'wide' && Math.abs(pl.film.s - s) < 1e-6, ox = fit ? pl.film.x : (W - 1920 * s) / 2, oy = fit ? pl.film.y : (H - 1080 * s) / 2, at = (x: number, y: number, k: number): Spot => ({ x: ox + x * s, y: oy + y * s, s: k * s });
      this.L = { u: s, a0: { g: at(836, 928, .85), b: at(1084, 928, .85) }, a1: { b: at(206, 928, .85), g: at(1738, 928, .85) }, a2: pl.knights ? { b: at(212, 985, 1), g: at(1742, 985, 1) } : null, cards: { x: [592, 960, 1328].map(x => ox + x * s), y: oy + 928 * s, c: s }, logo: [ox + 960 * s, oy + 148.5 * s, 767 * s], foot: { x: ox + 960 * s, y: oy + 1007 * s, s, hw: 470 }, up: 0, sand: true, blur: 2.2 * s };
    } else {          // an upright window: the name, the cards under it, the knights left and right on the sand, the button at the bottom
      const A = pl.arena, b = Math.min(.62, W * .80 / 700), bh = 100 * b, lw = Math.min(W * .86, H * .19 * 767 / 273), ly = st + 8 + lw * 273 / 767 / 2, l1 = ly + lw * 273 / 767 / 2, sand = A.y + 945 * A.s, up = Math.max(0, sand - (H - sb - bh - 34)), floor = sand - up, by = Math.min(H - sb - bh / 2 - 12, floor + bh / 2 + Math.max(16, (H - sb - floor - bh) * .42)), room = floor - l1, c = Math.min((W - 14) / 1090, room * .50 / 624), k = Math.min((room - 624 * c - 34) / 710, W * .47 / 400), k0 = Math.min(room * .94 / 720, W * .95 / 700, .85), gap = Math.max(8, (room - 624 * c - 710 * k) / 3), cy = l1 + gap + 624 * c, mid = W / 2;
      this.L = { u: b, a0: { g: { x: mid - 150 * k0, y: floor, s: k0 }, b: { x: mid + 150 * k0, y: floor, s: k0 } }, a1: { b: { x: Math.max(W * .23, 205 * k), y: floor, s: k }, g: { x: W - Math.max(W * .23, 205 * k), y: floor, s: k } }, a2: null, cards: { x: [mid - 368 * c, mid, mid + 368 * c], y: cy, c }, logo: [mid, ly, lw], foot: { x: mid, y: by, s: b, hw: Math.min(470, W * .40 / b) }, up, sand: false, blur: 2.2 * Math.max(A.s, .4) };
    }
    this.soft?.size(W, H, this.L.blur); if (this.p < 0) this.behind(this.L.up);
  }
  /** the arena behind it all: so far pushed up, and a touch bigger while it is out of focus */
  private behind(up: number) { const { W, H } = this.pl, z = this.soft ? 1 + 2.4 * (this.L.blur * 3 + 3) / Math.min(W, H) * this.soft.much : 1; this.scene.scale.set(z); this.scene.position.set(W / 2 * (1 - z), (H + this.L.up) / 2 * (1 - z) - up); }
  /** the window as the arena has to be painted for it: a little higher when it is pushed up */
  tall(pl: Place): Place { if (pl !== this.pl) this.place(pl); return this.L.up > 0 && !this.hits.has('stand') ? { ...pl, H: pl.H + this.L.up } : pl; }
  // ---------------------------------------------------------------- the player
  /** a touch or a key: the button if it is there; before that everything hurries */
  press() { if (this.p >= 0) return; if (this.flip < 0 || this.t < this.flip + .15) { this.quick = true; return; } this.p = 0; this.quick = false; this.cursor = 'default'; this.H.press(); for (const n of KN) this.seek(n, K0[n], T2 + D2[n]); }
  private seek(n: K, f: number, T: number) { const go = T * 24, d = go + ((f - this.f[n] - go + 48) % 96 + 96) % 96 - 48; this.go[n] = { f0: this.f[n], d, t: 0, T }; }
  private hit(k: string, f: () => void) { if (!this.hits.has(k)) { this.hits.add(k); f(); } }
  private puffAt(x: number, y: number, s: number) { this.dust_.push({ x, y, s, t: 0 }); }
  private shake(a: number) { this.sh = Math.max(this.sh, a); }
  // ---------------------------------------------------------------- one picture
  update(dt: number) {
    if (!this.live || !this.ld) return; dt = Math.min(dt, .12); if (this.real0 < 0) this.real0 = this.real; const L = this.L, q = this.quick && this.p < 0 ? 2.4 : 1, step = dt * q; if (this.p >= 0) this.p += dt;
    // the clock of the film. It waits before the leap until the leaps are here; when nearly all is loaded already they do not stand about for long
    if (this.leapt) this.t += step; else { const wait = this.film ? LEAP : this.real0 > .8 || this.quick ? .95 : LEAP, to = Math.min(this.t + step, LEAP); if (this.seekT < 0) { this.t = to; if (this.hasLeap && this.t >= wait - .62) { this.seekT = .62; for (const n of KN) this.seek(n, K0[n], .62); } } else { this.t = to; this.seekT -= step; if (this.seekT <= 0) { this.leapt = true; this.t = LEAP; } } }
    const t = this.t, p = this.p; for (const n of KN) { const g = this.go[n]; if (g) { g.t += step; const u = Math.min(1, g.t / g.T); this.f[n] = g.f0 + g.d * sm(u) * .5 + g.d * u * .5; if (u >= 1) this.go[n] = null; } else this.f[n] += step * 24; }
    // the bar: what is really here, but never a jump
    const real = this.film ? this.curve(t) : this.real; this.shown = this.film ? real : Math.min(Math.max(this.shown, real), this.shown + step * (this.leapt ? .55 : .42)); if (this.full && this.flip < 0 && this.shown >= .9999 && t >= FULL) { this.flip = t + FLIP; this.H.sound('ready'); }
    this.shade.begin(); this.fx.begin(); for (const n in this.m) this.m[n].m.visible = false; for (const n of KN) this.man(n, t, p); this.deck(t, p); this.sign(t, p); this.title(p); this.shade.end();
    for (let i = this.dust_.length - 1; i >= 0; i--) { const d = this.dust_[i], S = this.puff.seq('big'), u = d.t / .5; if (u >= 1) { this.dust_.splice(i, 1); continue; } this.fx.put(S[Math.min(S.length - 1, Math.floor(u * S.length))], d.x, d.y, d.s / .52); d.t += step; } this.fx.end();
    if (this.soft) { const k = p < 0 ? 0 : sm((p - .08) / .5); if (k > .9) { this.soft.end(); this.soft = null; } else this.soft.show(1 - k); if (p >= 0) this.behind(this.L.up * (1 - sm((p - .10) / .62))); this.soft?.paint(); }
    this.sht += dt; this.sh *= Math.exp(-dt * 9); if (this.sh > .3) { const z = 1 + 2.1 * this.sh * L.u / Math.min(this.pl.W, this.pl.H); this.root.scale.set(z); this.root.position.set(.45 * this.sh * Math.sin(this.sht * 97) * L.u + this.pl.W / 2 * (1 - z), this.sh * Math.cos(this.sht * 83) * L.u + this.pl.H / 2 * (1 - z)); } else if (this.sh) { this.sh = 0; this.root.scale.set(1); this.root.position.set(0, 0); }
    if (p >= 0) this.into(p);
  }
  /** how far the film's bar is */ private curve(t: number) { const S = [[0, 0], [.12, 0], [.42, .08], [.70, .09], [1.0, .21], [1.22, .24], [1.62, .41], [1.95, .43], [2.25, .55], [2.5, .57], [2.86, .71], [3.05, .72], [3.42, .85], [3.75, .87], [3.98, .96], [4.08, .96], [FULL, 1]]; for (let i = 0; i + 1 < S.length; i++) if (t < S[i + 1][0]) return mix(S[i][1], S[i + 1][1], sm((t - S[i][0]) / (S[i + 1][0] - S[i][0]))); return 1; }
  private idle(n: K, s: Spot) { const m = this.m['li_' + n].m; m.visible = true; m.at(this.f[n]); m.position.set(s.x, s.y); m.scale.set(s.s); this.under(s, 0); }
  private jump(n: K, f: number, s: Spot, h: number) { const m = this.m['lj_' + n].m; m.visible = true; m.at(f); m.position.set(s.x, s.y - h * s.s); m.scale.set(s.s); this.under(s, h); }
  private under(s: Spot, h: number) { const k = Math.max(.25, 1 - h / 700), a = .40 * Math.max(0, 1 - h / 900); if (a > .01) this.shade.put(this.ui.pic('shade'), s.x + 31 * s.s, s.y - 4 * s.s, 145 / 78 * s.s * k, 23 / 12 * s.s * k, 0, a, 0x76482c); }
  /** where a knight is now */
  private man(n: K, t: number, p: number) {
    if (this.handed) return; const L = this.L, a = LEAP + D1[n], t1 = down(n), e1 = t1 + REC, p0 = L.a0[n], p1 = L.a1[n], p2 = L.a2?.[n];
    if (p < 0 || p < T2 + D2[n]) {
      if (!this.leapt || t < a) return this.idle(n, p0); if (t < a + CR) return this.jump(n, (t - a) * 30, p0, 0); this.hit('o' + n, () => { this.puffAt(p0.x + 18 * p0.s, p0.y - 1, .36 * p0.s / .85); this.H.sound('leap'); }); if (t < a + CR + UP) { const q = t - a - CR; return this.jump(n, Math.min(9, 5 + q * 30), p0, this.high(p0) * (q / UP) ** 1.15); }
      if (t < t1 - DOWN) return; if (t < t1) { const u = 1 - (t1 - t) / DOWN; return this.jump(n, 13 + Math.min(5, u * 6), p1, this.high(p1) * (1 - .5 * u - .5 * u * u)); } this.hit('l' + n, () => { this.puffAt(p1.x + 18 * p1.s, p1.y - 1, .62 * p1.s / .85); this.shake(8); this.f[n] = K0[n] + 45 - (e1 - t1) * 24; this.H.sound('thud'); }); if (t < e1) return this.jump(n, 18 + (t - t1) * 30, p1, 0); return this.idle(n, p1);
    }
    const b = T2 + D2[n]; if (p < b + CR) return this.jump(n, (p - b) * 30, p1, 0); this.hit('h' + n, () => { this.puffAt(p1.x + 18 * p1.s, p1.y - 1, .36 * p1.s / .85); this.H.sound('leap'); });
    if (!p2) { const q = p - b - CR; if (q < UP) this.jump(n, Math.min(9, 5 + q * 30), p1, this.high(p1) * (q / UP) ** 1.15); return; }          // no room beside the board: up and away
    const t2 = there(n); if (p < t2) { const u = (p - b - CR) / HOP, k = u * 7, h = 170 * 4 * u * (1 - u), s = { x: mix(p1.x, p2.x, u), y: mix(p1.y, p2.y, u), s: mix(p1.s, p2.s, u) }; return this.jump(n, k < 3 ? 5 + k : Math.min(18, 12 + k), s, h); }
    this.hit('L' + n, () => { this.puffAt(p2.x + 18 * p2.s, p2.y - 1, .72 * p2.s); if (n === 'b') this.shake(5); this.f[n] = K0[n] + 45 - REC * 24; this.H.sound('thud'); }); if (p < t2 + REC) return this.jump(n, 18 + (p - t2) * 30, p2, 0); this.idle(n, p2);
  }
  private high(s: Spot) { return Math.max(1180, (s.y + 60) / s.s); }
  /** the three cards */
  private deck(t: number, p: number) {
    const D = this.L.cards; for (let n = 0; n < 3; n++) {
      const { c, mv } = this.cards[n], d = t - CARD[n], q = p < 0 ? -1 : (p - .06 - .05 * n) / .30; if (!this.leapt || d < -.36 || q >= 1) { c.visible = false; continue; } const far = Math.max(1010, D.y / D.c + 20); let y = d < 0 ? -far * (1 - ((d + .36) / .36) ** 2) : 0; const a = d >= 0 && d < .6 ? .5 * Math.exp(-d * 13) * Math.cos(d * 34) : 0; if (q > 0) y = q < .25 ? 9 * Math.sin(Math.PI * q / .25) : -far * ((q - .25) / .75) ** 2;
      if (d >= 0) this.hit('c' + n, () => { this.shake(5); if (this.L.sand) this.puffAt(D.x[n], D.y + 2 * D.c, .74 * D.c); this.H.sound('card'); }); const h = -Math.min(0, y); if (this.L.sand) this.shade.put(this.ui.pic('shade'), D.x[n] + 8 * D.c, D.y + 4 * D.c, 178 / 78 * Math.max(.3, 1 - h / 1400) * D.c, 15 / 12 * D.c, 0, .42 * Math.max(0, 1 - h / 800), 0x76482c);
      c.visible = true; c.position.set(D.x[n], D.y + y * D.c); c.scale.set((1 + .05 * a) * D.c, (1 - .07 * a) * D.c); mv(Math.max(0, d));
    }
  }
  private lineKey = '';
  /** the thin gold line and its percent, and the button it turns into */
  private sign(t: number, p: number) {
    const F = this.L.foot, T = this.flip < 0 ? -1 : (t - this.flip) / .36, v = p < 0 ? -1 : (p - .16) / .24, B = this.btn, G = this.line; this.foot.position.set(F.x, F.y); this.foot.scale.set(F.s); if (v >= 1) { this.foot.visible = false; return; }
    if (T < .42) {
      const k = T <= 0 ? 0 : sm(T / .42), hw = mix(F.hw, 345, k), y = -27 + 27 * k, u = this.shown, z = T <= 0 ? 1 : 1 - Math.min(1, T / .24), key = hw.toFixed(1) + '|' + u.toFixed(4); B.visible = false; G.visible = this.pct.visible = true;
      if (key !== this.lineKey) { this.lineKey = key; G.clear().roundRect(-hw - 5, y - 9, 2 * hw + 10, 18, 9).fill(0x210d17); if (u > 0) G.roundRect(-hw, y - 4.5, Math.max(10, 2 * hw * u), 9, 4.5).fill(0xffcc45); } this.pct.set(z > .05 ? [{ s: Math.floor(u * 100 + 1e-6) + '%', font: 'f', size: 50 * z, x: 0, y: 19, sp: .06, col: [1, .80, .27], ink: .11 }] : []); return;
    }
    G.visible = this.pct.visible = false; const k = Math.min(1, (T - .42) / .58), q = p < 0 ? -1 : p / .12, z = k < 1 ? Math.max(.14, back(k)) : 1, e = 1 + (T >= 1 && q < 0 ? .012 * Math.sin((t - this.flip) * 4.2) : 0) - (q > 0 ? .06 * Math.sin(Math.PI * Math.min(1, q)) : 0), n = q >= 0 && q < 1.4 ? 'btn1' : 'btn0', P = this.ld.pic(n); B.visible = true; if (B.texture !== P.tex) { B.texture = P.tex; B.anchor.set(P.ax, P.ay); } B.scale.set(P.k * e, P.k * e * z); B.y = 190 * Math.max(0, v) ** 2 * Math.max(1, (this.pl.H - F.y) / F.s / 110); if (p < 0) this.cursor = 'pointer';
  }
  /** the name shrinks into its place on top of the board, and takes the landing with it */
  private title(p: number) { const [x, y, w] = this.L.logo, P = this.pl.logo, q = p < 0 ? 0 : sm((p - .10) / .50), s = this.logo; s.position.set(mix(x, P.x, q), mix(y, P.y, q) + this.bump(p) * this.pl.board.s); s.scale.set(mix(w, P.w, q) / s.texture.width); }
  private bump(p: number) { const d = p - TB; return d >= 0 && d < .5 ? -15 * Math.exp(-d * 9) * Math.abs(Math.sin(d * 17)) : 0; }
  /** after the press: the board, the bar, the first symbols, then the game is his */
  private into(p: number) {
    const B = this.pl.board; if (!this.hits.has('stand')) this.behind(this.L.up * (1 - sm((p - .10) / .62))); if (p >= TB0 && !this.hits.has('stand')) { this.hides = false; if (p < TB) { const u = (p - TB0) / (TB - TB0); this.H.board(-Math.max(1130, B.y / B.s + 1010) * (1 - u * u)); } else { this.hit('bang', () => { this.shake(11); this.H.sound('board'); }); if (p < TB + .5) this.H.board(this.bump(p)); else this.hit('stand', () => { this.scene.scale.set(1); this.scene.position.set(0, 0); this.H.board(null); this.logo.visible = false; }); } }
    this.away = p < TB + .04 ? 1 : (1 - sm((p - TB - .04) / .42)) ** 1.5; if (p >= TS - .34 && !this.syms) { this.syms = true; void this.H.symbols().then(() => { this.symsDone = true; }); }
    const end = this.L.a2 ? there('g') + REC : TB + .5; if (!this.handed && p >= end) { this.handed = true; for (const n in this.m) this.m[n].m.visible = false; this.H.knights(this.f.b, this.f.g); }
    if (this.handed && this.symsDone && this.away === 0 && this.hits.has('stand') && !this.dust_.length) this.over();
  }
  private over() { this.live = false; this.visible = false; if (this.soft) { this.soft.end(); this.soft = null; } if (this.sh) { this.root.scale.set(1); this.root.position.set(0, 0); } for (const n in this.m) this.m[n].m.rest(); this.H.done(); this.parent?.removeChild(this); this.destroy({ children: true }); for (const f of [...Start.first(), ...Start.second()]) if (loaded(f)) drop(f); }
}
