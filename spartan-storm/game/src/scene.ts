/** The place behind the board. The sky with its clouds, then all that stands still as one baked picture (still.ts), then what moves on it. */
import { Container, Rectangle, Sprite, Texture } from 'pixi.js';
import { bring, drop, load, loaded, MAN, Sheet, src, TIER, upload } from './files';
import { arenaMorph, type Morph } from './mv';
import { BRD, type Place } from './layout';
import type { Still } from './still'; import { type Ctx, type World, WORLDS } from './worlds'; import './world_free';
export class Scene extends Container {
  sky = new Container(); live = new Container(); mv?: Morph; strips: Record<string, Sprite> = {}; t = 0; world = 'day'; clouds: { s: Sprite; x: number; y: number; v: number; w: number }[] = []; pl?: Place;
  /** what is baked: the walls, then the board (plate and frame) and the name */ private raw = new Container(); private walls = new Container(); board = new Container(); private crowd = new Container(); private line = 0; calm = 0; private last = -1; private lit = false;
  constructor(public still: Still) { super(); this.eventMode = 'none'; this.raw.addChild(this.walls, this.board); this.addChild(this.sky, still.top, still.low, this.live); }
  /** what belongs to a bonus alone, null in the day arena. front: in front of the board, for the root */ w: World | null = null; front = new Container(); ctx!: Ctx; private res = 1; private board_ = [true, true]; onGo: (name: string) => void = () => { };
  /** the pictures of a place, unpacked and on the graphics card, before it is needed */
  async prepare(name: string) { const L = [...Scene.list(name, this.pl!), ...(WORLDS[name]?.files() ?? [])]; if (L.some(f => !(f in MAN.files))) throw new Error('no arena yet: ' + name); /* nothing is asked for that is not there */ await bring(L); }
  /** changes the place at once. Its pictures must be there (prepare); those of the place left behind are let go of */
  go(name: string) { if (name === this.world) return; const old = this.world; this.mv?.rest(); this.live.addChildAt(this.sky, 0); this.addChildAt(this.sky, 0); if (this.w) { this.w.close(); this.w = null; } this.build(name); const K = WORLDS[name]; if (K) { this.w = new K(this.ctx); this.w.sky?.(this.sky); this.addChild(this.w.behind); this.front.addChild(this.w.before); } this.onGo(name); this.place(this.pl!, this.res, ...(this.board_ as [boolean, boolean])); const now = new Set([...Scene.list(name, this.pl!), ...(K?.files() ?? [])]); for (const f of [...Scene.list(old, this.pl!), ...(WORLDS[old]?.files() ?? [])]) if (!now.has(f)) drop(f); }
  static list(name: string, pl: Place): string[] { const d = TIER + '/', n = Scene.need(pl); return [...n.map(k => d + name + '_' + k + '.webp'), d + name + '_mv.webp', d + 'flow_' + name + '.webp', d + name + '_plate.webp', ...(MAN.json[TIER][name + '_sky'] ? new Sheet(TIER, name + '_sky').files : [])]; }
  static need(pl: Place) { const h = pl.W / 2 / pl.arena.s; return h <= 374 ? ['c'] : ['l', 'c', 'r']; }
  build(name: string) {
    this.world = name; const d = TIER + '/'; for (const c of [this.walls, this.sky]) for (const k of c.removeChildren()) k.destroy({ children: true }); this.strips = {}; this.clouds = [];
    for (const [k, x] of [['l', 0], ['c', 584], ['r', 1336]] as [string, number][]) { const f = d + name + '_' + k + '.webp'; if (!loaded(f)) continue; const s = new Sprite(new Texture({ source: src(f) })); s.position.set(x, 0); this.walls.addChild(s); this.strips[k] = s; const m = new Sprite(new Texture({ source: src(f) })); m.position.set(x, 2159); m.scale.y = -1; this.walls.addChild(m); }
    const sk = MAN.json[TIER][name + '_sky']; this.line = sk ? sk.h : 0; if (sk) this.makeSky(name);
  }
  private makeSky(name: string) {
    const S = new Sheet(TIER, name + '_sky').ready(), h = this.line, g = S.pic('grad'); const F = g.tex.frame, cutx = (y: number, hh: number) => new Texture({ source: g.tex.source, frame: new Rectangle(F.x + 3, F.y + y, F.width - 6, hh) }), gr = new Sprite(cutx(0, F.height)), top = new Sprite(cutx(1, 1)); gr.position.set(-400, 0); gr.width = 2720; gr.height = h; top.position.set(-400, -1400); top.width = 2720; top.height = 1401; this.sky.addChild(top, gr);
    const L: [string, number, number, number, number][] = [['cloud0', 953, 0, 1, 9], ['cloud1', 1660, -2, 1, 9], ['cloud2', 1330, 178, 1, 7], ['cloud0', 150, 96, -.8, 8], ['cloud2', 2240, 60, -1.3, 9], ['cloud2', 470, 30, -.9, 8]];
    for (const [n, x, y, k, v] of S.pics[L[0][0]] ? L : []) { const p = S.pic(n), s = new Sprite(p.tex); s.anchor.set(p.ax, p.ay); s.scale.set(k * p.k, Math.abs(k) * p.k); s.position.set(x, y); this.sky.addChild(s); this.clouds.push({ s, x, y, v, w: 340 }); }
  }
  /** everything in its place for this window, and baked. withBoard: false while the board is away or a page is open over the game */
  place(pl: Place, res: number, withBoard = true, withName = withBoard) {
    this.pl = pl; this.res = res; this.board_ = [withBoard, withName]; const A = pl.arena; for (const c of [this.walls, this.sky, this.live, this.crowd]) { c.position.set(A.x, A.y); c.scale.set(A.s); } const top = -A.y / A.s; if (this.clouds.length) { const n = Math.max(0, -top); this.clouds.forEach((c, i) => { c.s.y = n < 30 ? c.y : [-n * .95, -9999, 60, -n * .45, -n * .8, -n * .15][i] ?? c.y; }); }
    this.board.children.forEach((c, i) => { c.visible = i ? withName : withBoard; }); this.still.bake(this.raw, pl.W, pl.H, res, A.y + this.line * A.s); this.last = -1; this.w?.place(pl, withBoard, withName); const F = this.calm ? null : this.w?.fires ?? null; if (F || this.lit) { this.still.light(F, A); this.lit = !!F; }
    // the crowd is not drawn where the board hides it: there the baked one shows through the dark plate
    const b = pl.board, f = BRD.frame, X = (v: number) => (b.x + v * b.s - A.x) / A.s, Y = (v: number) => (b.y + v * b.s - A.y) / A.s; this.mv?.rest(); this.mv?.destroy(); this.mv = arenaMorph(TIER, this.world, withBoard ? [X(f[0] + 8), Y(f[1]), X(f[2] + 3), Y(f[3] + 14)] : undefined, F ?? undefined); this.mv.at(this.t * 24 % 48); this.setCalm(this.calm);
  }
  setCalm(n: number) { this.calm = n; if (!this.mv) return; (n ? this.crowd : this.live).addChild(this.mv); this.last = -1; }
  update(dt: number) {
    this.t += dt; this.w?.update(dt); if (this.calm === 0) this.mv?.at(this.t * 24 % 48); else if (this.calm === 1 && this.mv) { const k = Math.floor(this.t * 12); if (k !== this.last) { this.last = k; this.mv.at(k * 2 % 48); this.still.over(this.crowd); } }
    if (this.calm < 2) for (const c of this.clouds) { c.x -= c.v * dt; if (c.x < -c.w) c.x += 2600; c.s.x = c.x; }
  }
  static async warm(name: string, pl: Place) { for (const f of Scene.list(name, pl)) { await load(f); upload(f); } }
  static drop(name: string) { for (const k of ['l', 'c', 'r', 'mv', 'plate']) drop(TIER + '/' + name + '_' + k + '.webp'); drop(TIER + '/flow_' + name + '.webp'); }
}
