/** THE FIGHT ON THE WHOLE SCREEN (blender/film.py fight()): the gates open, board and bar leave, the two knights jump in and fight, the name of the bonus is slammed on.
 *  The knights are a film with holes (cutfilm.ts, made by tools/ex_fight.py); the arena behind them, the camera, the red picture of the stab and the name are live. The film is the master: everything here is worked out from the second it is at. */
import { type Application, Container, Geometry, Graphics, Mesh, Shader, Sprite, Texture, UniformGroup } from 'pixi.js';
import type { Board } from './board'; import type { Bonus, Pos } from './book';
import { clamp, sm, TW, type Clock } from './clock';
import { CutFilm, fetchFilm } from './cutfilm';
import { breath, drop, keep, load, type Pic, renderer, Sheet, src, TIER, upload } from './files';
import type { Knight } from './knights'; import { Layer } from './layer'; import { CX, CY, type Place } from './layout'; import type { Scene } from './scene';
import J from './fight.json';
/** the red and black picture of the moment the sword lands, as in the film. false: the stab is shown without it */
export const STAB_PICTURE = true;
export interface Sayer { play(n: string, rate?: number): void; quiet?: boolean }
export interface Host {
  app: Application; clock: Clock; board: Board; scene: Scene; ui: Sheet; snd: Sayer; stage: { black?: Knight; gold?: Knight }; /** the bar, the boost switch, the spins line and the name on the board */ bar: Container; boost: Container; left: Container; logo: Sprite;
  pl: () => Place; /** paints the still picture again, with or without the board */ look: () => void; words: (L: [string, number][], dur: number) => Promise<void>; /** taps go to the fight while it is on */ touch: (on: boolean) => void;
}
interface Data { ts: number; sx: number; sz: number; hold: number[][]; dust: number[][]; clash: number[][]; fall: number[]; TT: number; way: number; pan: number; win: string; n24: number; jump: number; n: number; flat: Record<string, number>; reach: number[][] }
const FIGHTS = J.fights as unknown as Record<string, Data>, KEY: Record<Bonus, string> = { night: 'a', flood: 'b', free: 'c' }, NAMES: Record<Bonus, string[]> = { night: ['NIGHT', 'TOURNAMENT'], flood: ['FLOODED', 'ARENA'], free: ['FIGHT FOR', 'FREEDOM'] };
const W = 1920, H = 1080, GY = 985, WALL = 772, LINE = { night: 372, flood: 372, free: 452 } as Record<Bonus, number>;
const VS = `#version 300 es
in vec2 aPosition; in vec2 aUV; in vec3 aMore; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix; uniform vec4 uColor; uniform vec4 uWorldColorAlpha; out vec2 vUV; out vec3 vM; out vec4 vT;
void main(){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; gl_Position=vec4((m*vec3(aPosition,1.0)).xy,0.0,1.0); vUV=aUV; vM=aMore; vT=uColor*uWorldColorAlpha; }`;
const flatGeo = (n: number) => new Geometry({ attributes: { aPosition: new Float32Array(n * 8), aUV: new Float32Array(n * 8), aMore: new Float32Array(n * 12) }, indexBuffer: new Uint16Array(Array.from({ length: n }, (_, i) => [0, 1, 2, 0, 2, 3].map(k => k + i * 4)).flat()) });
type M = Mesh<Geometry, Shader>; const attr = (m: M, n: string, d: number[]) => { const b = m.geometry.getBuffer(n); (b.data as Float32Array).set(d); b.update(); };
/** the arena goes darker behind the name, the knights stay in the light */
const makeDim = () => { const ug = new UniformGroup({ uD: { value: new Float32Array(4), type: 'vec4<f32>' as const } }), m = new Mesh({ geometry: flatGeo(1) as any, shader: Shader.from({ gl: { vertex: VS, fragment: `#version 300 es
precision highp float; in vec2 vUV; in vec4 vT; uniform vec4 uD; out vec4 finalColor; void main(){ vec2 d=(vUV-uD.xy)*uD.zw; float a=clamp(.60*exp(-dot(d,d)*1.1)+.16,0.,1.)*vT.a; finalColor=vec4(0.,0.,0.,a); }`, name: 'fightdim' }, resources: { dim: ug } }) as any }) as M; return { m, u: (ug as any).uniforms.uD as Float32Array }; };
/** a word of the name, with a band of light that crosses its face now and then */
class Name extends Mesh<Geometry, Shader> {
  private u: any;
  constructor(p: Pic, m: Pic) {
    const ug = new UniformGroup({ uB: { value: new Float32Array(2), type: 'vec2<f32>' as const } });
    super({ geometry: flatGeo(1) as any, shader: Shader.from({ gl: { vertex: VS, fragment: `#version 300 es
precision highp float; in vec2 vUV; in vec3 vM; in vec4 vT; uniform sampler2D uTex; uniform vec2 uB; out vec4 finalColor; void main(){ vec4 c=texture(uTex,vUV); if(uB.y>0.){ float d=(vM.z-uB.x)/52.; c.rgb=min(c.rgb+exp(-d*d)*texture(uTex,vM.xy).a*.85*c.a,vec3(c.a)); } finalColor=c*vT; }`, name: 'fightname' }, resources: { uTex: p.tex.source, band: ug } }) as any });
    this.u = (ug as any).uniforms; this.eventMode = 'none'; const uv = (q: Pic) => { const f = q.tex.frame, S = q.tex.source; return [f.x / S.width, f.y / S.height, (f.x + f.width) / S.width, (f.y + f.height) / S.height]; }, x0 = -p.ax * p.w * p.k, y0 = -p.ay * p.h * p.k, x1 = x0 + p.w * p.k, y1 = y0 + p.h * p.k, a = uv(p), b = uv(m), mx = -m.ax * m.w * m.k, my = -m.ay * m.h * m.k, U = (x: number) => b[0] + (x - mx) / (m.w * m.k) * (b[2] - b[0]), V = (y: number) => b[1] + (y - my) / (m.h * m.k) * (b[3] - b[1]);
    // xx in the film: across the picture 1740 wide, leaning
    this.at = (cy: number) => { const X = (x: number, y: number) => (x + 580) * 1.5 + (y + 410 + cy) * 1.5 * .55; attr(this, 'aPosition', [x0, y0, x1, y0, x1, y1, x0, y1]); attr(this, 'aUV', [a[0], a[1], a[2], a[1], a[2], a[3], a[0], a[3]]); attr(this, 'aMore', [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].flatMap(([x, y]) => [U(x), V(y), X(x, y)])); };
  }
  at: (cy: number) => void;
  band(g: number) { const on = g > 0 && g < 1; this.u.uB[0] = -200 + g * (1740 + 700); this.u.uB[1] = on ? 1 : 0; }
}
export class Fight extends Container {
  /** the knights have the whole screen */ running = false; /** the second of the fight, counted from the picture on which they still stand */ q = 0; who: Bonus = 'night'; D!: Data; key = 'a';
  film: CutFilm; readonly step = new URLSearchParams(location.search).has('step');
  private dim = makeDim(); private red = new Sprite(Texture.WHITE); private rays = new Graphics(); private back_ = new Container(); name_ = new Container(); private one?: Name; private two?: Name; private rib?: Sprite; private ribs?: Sprite; private fx = new Layer('normal', 44);
  private sheets: Record<string, Sheet> = {}; private files: string[] = []; private getting: Promise<void> | null = null; private ok = false; private have: Bonus | null = null; private said = 0; private lost = 0; private slow = 0; private own = false; private sand?: M; private view_: { c: number[]; h: number[] } | null = null; /** the name has left (it goes onto the doors); the line under it rolls up: 1 open, 0 gone */ fold = -1;
  constructor(public h: Host) {
    super(); this.eventMode = 'none'; this.visible = false; this.film = new CutFilm(W, H, this.step); for (const [a, w, x, y] of J.rays) this.rays.poly([Math.cos(a) * x, Math.sin(a) * y, Math.cos(a - w) * 2300, Math.sin(a - w) * 2300, Math.cos(a + w) * 2300, Math.sin(a + w) * 2300]).fill(0xffffff);
    this.back_.addChild(this.dim.m, this.red, this.rays); this.addChild(this.back_, this.film, this.fx, this.name_);
  }
  static pictures(m: Bonus) { const S = (n: string) => new Sheet(TIER, n).files; return [...S('gopen'), ...S('title_' + KEY[m]), ...(m === 'night' ? S('gate') : m === 'flood' ? S('shield') : S('doors'))]; }
  /** the smaller film is sharp enough for a small window, and for a machine that already draws coarsely */
  static movie(m: Bonus, wide: number) { return ((globalThis as any).__TIER ? TIER : wide <= 1250 ? 'sd' : TIER) + '/fight_' + KEY[m] + '.mp4'; }
  private static get wide() { return innerWidth * (renderer()?.resolution ?? 1); }
  /** in the quiet time after the start: fetched, not unpacked */
  static async quiet() { for (const m of ['night', 'flood', 'free'] as Bonus[]) { for (const f of Fight.pictures(m)) await keep(f); await fetchFilm(Fight.movie(m, Fight.wide)); await new Promise(r => setTimeout(r, 150)); } }
  sheet(n: string) { return this.sheets[n]; }
  /** the book says there will be a fight, and who wins it */
  prepare(m: Bonus): Promise<void> {
    if (this.have === m && (this.getting || this.ok)) return this.getting ?? Promise.resolve(); this.release(); this.have = m; this.ok = false;
    const p = (async () => {
      try {
        this.files = Fight.pictures(m); await Promise.all(this.files.map(f => load(f))); if (this.have !== m) return; for (const f of this.files) { upload(f); await breath(); }
        for (const n of ['gopen', 'title_' + KEY[m], m === 'night' ? 'gate' : m === 'flood' ? 'shield' : 'doors']) this.sheets[n.startsWith('title') ? 'title' : n] = new Sheet(TIER, n).ready(); this.build(m); await this.film.load(Fight.movie(m, Fight.wide)); if (this.have === m) this.ok = true;
      } catch (e) { console.warn('no fight', e); } finally { if (this.have === m) this.getting = null; }
    })(); if (this.have === m) this.getting = p; return p;
  }
  private build(m: Bonus) {
    const T = this.sheets.title; this.two = new Name(T.pic('two'), T.pic('two_m')); this.one = new Name(T.pic('one'), T.pic('one_m')); this.one.at(-210); this.two.at(-60);
    // the line under the name unrolls from its middle: two halves
    const r = T.pic('rib'), half = (l: boolean) => { const f = r.tex.frame, mid = r.ax * f.width, s = new Sprite(new Texture({ source: r.tex.source, frame: f.clone(), dynamic: true })); s.scale.set(r.k); s.anchor.set(l ? 1 : 0, r.ay); (s as any).half = [l, f.x, f.y, f.width, f.height, mid]; return s; }; this.rib = half(true); this.ribs = half(false); this.name_.addChild(this.rib, this.ribs, this.two, this.one); void m;
  }
  release() { if (this.running) this.end(); this.have = null; this.ok = false; this.getting = null; this.film.unload(); this.letGo(); this.one = this.two = this.rib = this.ribs = undefined; for (const f of this.files) drop(f); this.files = []; this.sheets = {}; }
  /** nothing may still hold a picture that is thrown away */
  private letGo() { for (const w of [this.one, this.two]) if (w) (w.shader!.resources as any).uTex = src(''); for (const c of this.name_.removeChildren()) c.destroy(); const S = new Set(this.files.map(f => src(f))); for (const q of this.h.board.top.pool) if (S.has(q.texture.source)) q.texture = Texture.EMPTY; }
  // ---------------------------------------------------------------- the gates
  /** they light up, then all of them open; both knights come to the pose the fight begins with */
  private at: Pos[] = []; async gates(at: Pos[]) {
    this.at = at;
    const { clock, board: B, stage, snd, ui } = this.h, is = (i: number, j: number) => at.some(p => p[0] === i && p[1] === j); const S = this.sheets.gopen?.seq('open'), fps = this.sheets.gopen?.extra.fps ?? 24; stage.black?.seek(0, 2); stage.gold?.seek(0, 2); snd.play('gates'); this.h.touch(true);
    await clock.run(2, q => { B.tick(0); B.begin(); B.still(B.grid, 0, S ? is : undefined); const u = q - .45, k = (.5 - .5 * Math.cos(TW * Math.min(q, .5) / .5)) * .62 * Math.min(1, q * 4); for (const [i, j] of at) { if (k > .01) B.glow.put(ui.pic('glow'), CX(i), CY(j), 1, 1, 0, k, 0xff9628); if (S) B.top.put(S[Math.max(0, Math.min(S.length - 1, Math.floor(u * fps + 1e-6)))], CX(i), CY(j)); } B.end(); });
  }
  // ---------------------------------------------------------------- the film's camera, second by second
  /** the picture holds for a beat on every hit: second of the film -> second of the fight */
  private ft(q: number): [number, number | null] { let t = q; for (const [a, h] of this.D.hold) { if (t <= a) return [t, null]; if (t < a + h) return [a, (t - a) / h]; t -= h; } return [t, null]; }
  /** scale, x, y, and how far it slides aside */
  private cam(q: number): [number, number, number, number] {
    const D = this.D, [t, held] = this.ft(q), A = this.key === 'a', u1 = sm((t - .75) / .6), u2 = sm((t - (D.ts - .35)) / .35), u3 = sm((t - (D.ts + .75)) / .9); let z = 1 + .13 * u1 + .10 * u2 - (A ? .23 : .20) * u3, cx = 960 + (D.sx - 960) * .55 * (u2 - u3); const cy = 560 + 150 * (u1 - u3 * .8) * .6; let sh = 0;
    for (const [a, , s] of D.dust) if (t >= a) sh += 9 * s * Math.exp(-(t - a) * 9); for (const [a] of D.clash) if (t >= a) sh += 12 * Math.exp(-(t - a) * 12); if (t >= D.ts) sh += 20 * Math.exp(-(t - D.ts) * 8); if (held !== null) sh += 8 * (1 - held); const m = q + 2, u4 = D.pan ? sm((q - D.TT + 1.05) / 1.15) : 0; z += A ? 0 : .035 * u4; cx -= D.pan * 1.1 * u4;
    return [z, Math.min(0, Math.max(W - W * z, W / 2 - cx * z + sh * Math.sin(m * 61))), Math.min(0, Math.max(H - H * z, H * .52 - cy * z + sh * Math.cos(m * 53))), D.pan * u4];
  }
  /** where the film's picture lies in the window: scale, x, y. Upright phones: it follows the two of them, so that both are always seen */
  view(q: number): [number, number, number] {
    const v = this.lie(q), pl = this.h.pl(), t = q - this.D.way - .17; if (!this.D.jump || t <= 0) return v;
    // he jumps at us: by the time his shield is here the film's picture is as big as the window, so that none of its edges can be seen
    const s2 = Math.max(pl.H / H, pl.W / W), u = clamp(t / .23) ** 2, s = v[0] * (s2 / v[0]) ** u, k = Math.abs(s2 - v[0]) < 1e-6 ? 0 : (s - v[0]) / (s2 - v[0]); return [s, v[1] + (pl.W / 2 - 960 * s2 - v[1]) * k, v[2] + (pl.H / 2 - 540 * s2 - v[2]) * k];
  }
  private lie(q: number): [number, number, number] {
    const pl = this.h.pl(), A = pl.arena; if (pl.kind !== 'port') { const s = Math.min(pl.kind === 'wide' ? pl.film.s : pl.H / H, pl.W / 1700), g = pl.kind === 'land' ? pl.H - (H - GY) * s : Math.abs(s - pl.film.s) < 1e-6 ? pl.film.y + GY * s : Math.min(A.y + GY * A.s, pl.H * .94); return [s, pl.W / 2 - 960 * s, g - GY * s]; }
    const v = this.track(), n = v.c.length - 1, f = clamp(q * 24, 0, n), i = Math.floor(f), j = Math.min(n, i + 1), u = f - i, c = v.c[i] * (1 - u) + v.c[j] * u, h = v.h[i] * (1 - u) + v.h[j] * u, s = pl.W / 2 / h; return [s, pl.W / 2 - c * s, Math.min(A.y + GY * A.s, pl.H * .92) - GY * s];
  }
  /** the middle and half the width of what the two of them take up, calmly */
  private track() {
    if (this.view_) return this.view_; const R = this.D.reach, n = R.length, at = (i: number) => R[Math.max(20, Math.min(n - 1, i))], c: number[] = [], h: number[] = [], S = 11; for (let i = 0; i < n; i++) { let a = 1e9, b = -1e9; for (let k = -5; k <= 5; k++) { const [x, y] = at(i + k); a = Math.min(a, x); b = Math.max(b, y); } c.push((a + b) / 2); h.push(Math.max(560, (b - a) / 2 + 46)); }
    const soft = (L: number[]) => L.map((_, i) => { let s = 0, w = 0; for (let k = -S; k <= S; k++) { const g = Math.exp(-(k * k) / 40); s += g * L[Math.max(0, Math.min(n - 1, i + k))]; w += g; } return s / w; }); return this.view_ = { c: soft(c), h: soft(h) };
  }
  /** the name of the bonus: scale and where the film's 0,0 is */
  title(): [number, number, number] { const pl = this.h.pl(); if (pl.kind !== 'port') return this.view(0); const s = pl.W / 1330; return [s, pl.W / 2 - 960 * s, pl.logo.y + pl.u * 140 - LINE[this.who] * s]; }
  // ---------------------------------------------------------------- the fight
  /** true: it was shown. It goes on behind whatever comes next until end() */
  async play(m: Bonus): Promise<boolean> {
    const h = this.h, { clock } = h; this.who = m; this.key = KEY[m]; this.D = FIGHTS[this.key]; h.touch(true);
    if (this.getting) { let late = false; await Promise.race([this.getting, clock.run(1.5 * clock.rate).then(() => { late = true; })]); if (late) this.ok = false; }
    if (!this.ok || !this.D || this.have !== m) { h.touch(false); return false; }
    this.said = 0; this.q = 0; this.lost = this.slow = 0; this.own = false; this.view_ = null; this.fold = -1; this.film.start(); h.snd.quiet = true;
    // the first picture is the pose they stand in: only when it is there do the standing ones go
    if (!this.film.live) { let w = 0; await clock.loop((_, dt) => { w += dt / clock.rate; this.film.pull(); return this.film.live || this.film.dead || w > 1.5; }); if (!this.film.live) { this.film.unload(); this.ok = false; h.snd.quiet = false; h.touch(false); return false; } }
    this.running = true; this.visible = true; this.film.visible = true; h.board.setLoose(true); h.look(); h.logo.visible = true; const og = this.sheets.gopen?.pic('opened'), B = h.board; if (og && this.at.length) { B.begin(); B.still(B.grid, 0, (i, j) => this.at.some(p => p[0] === i && p[1] === j)); for (const [i, j] of this.at) B.top.put(og, CX(i), CY(j)); B.end(); } this.at = []; for (const k of [h.stage.black, h.stage.gold]) if (k) k.visible = false; this.frame();
    await new Promise<void>(done => { let there = false; void clock.loop((_, dt) => { if (!this.running) { if (!there) done(); return true; } this.tick(dt); this.frame(); if (!there && this.q >= this.D.way) { there = true; done(); } return false; }); }); return true;
  }
  /** which second it is: the film says so; our own clock only bridges the time between its pictures, and takes over when it has stopped */
  private tick(dt: number) {
    const f = this.film; if (this.step || this.own) { this.q += dt; return; } const rate = this.h.clock.rate, real = dt / rate; if (f.own) { if (!f.over) f.run(dt); } else { f.speed = rate; f.poke(); f.pull(); }
    if (f.over) { this.q = Math.max(this.q, f.time) + dt; return; } const t = f.time; this.slow = t === this.lost ? this.slow + real : 0; this.lost = t; if (this.slow > 1.5 || f.dead) { console.warn('the film stopped at', t); this.own = true; this.q = Math.max(this.q, this.D.TT); return; }
    if (f.own) { this.q = t; return; } const want = this.q + dt, e = t - want; this.q = Math.abs(e) > .15 ? t : Math.max(this.q, want + e * .12);
  }
  private say(q: number) {
    const D = this.D, L: [number, string][] = []; const film = (t: number) => t + D.hold.reduce((s, [a, h]) => s + (a < t - 1e-6 ? h : 0), 0);
    if (!this.cues) { L.push([.80, 'fight_in']); for (const [a] of D.clash) L.push([film(a), 'clash']); L.push([film(D.ts), 'stab'], [film(D.ts + .05) + .02, 'gasp']); for (const a of D.fall) L.push([film(a), 'fall']); L.push([film(D.fall[0]) + .16, 'sword_sand'], [D.TT, 'title'], [D.TT + .20, 'title']); this.cues = { k: this.key, L: L.sort((a, b) => a[0] - b[0]) }; } else if (this.cues.k !== this.key) { this.cues = null; this.say(q); return; }
    const C = this.cues.L; while (this.said < C.length && C[this.said][0] <= q) { if (q - C[this.said][0] < .4) this.h.snd.play(C[this.said][1]); this.said++; }
  }
  private cues: { k: string; L: [number, string][] } | null = null;
  /** everything where it belongs at second q */
  private frame() {
    const h = this.h, pl = h.pl(), q = this.q, D = this.D, C = this.cam(q), V = this.view(q), [z, mx, my, e] = C, S = V[0]; this.say(q);
    // the board goes up like the gate of the arena, the name with it, the bar down
    if (q < .62) { const up = -1120 * 1.1 * Math.pow(Math.max(0, q) / .5, 2.1) * pl.board.s, dn = sm(q / .34) * (pl.kind === 'wide' ? 190 * pl.film.s : pl.H * (pl.kind === 'land' ? .8 : .42)); h.board.y = pl.board.y + up; h.logo.y = pl.logo.y + up; h.bar.y = (pl.kind === 'wide' ? pl.film.y : 0) + dn; h.boost.y = pl.boost[1] + dn; h.left.y = dn; h.board.renderable = true; }
    else { h.board.renderable = false; h.logo.visible = false; h.logo.y = -pl.H; h.bar.y = h.boost.y = h.left.y = pl.H * 1.5; } // every time: a new window size puts them back
    // the arena follows the camera: the same move, seen from where the film's picture lies in this window
    const V0 = this.rest(), Z = z * S / V0[0]; let tx = V[1] + S * mx - V0[1] * Z, ty = V[2] + S * my - V0[2] * Z; tx = Math.min(0, Math.max(pl.W * (1 - Z), tx)); ty = Math.min(0, Math.max(pl.H * (1 - Z), ty)); const sc = h.scene; sc.scale.set(Z); sc.position.set(tx, ty); this.slide(e * S / Z, (WALL - my) / z);
    const T = this.title(), u = q - D.TT, dq = sm(u / .3); this.dim.m.visible = u > 0; if (u > 0) { this.dim.m.alpha = dq; attr(this.dim.m, 'aPosition', [0, 0, pl.W, 0, pl.W, pl.H, 0, pl.H]); attr(this.dim.m, 'aUV', [0, 0, pl.W, 0, pl.W, pl.H, 0, pl.H]); this.dim.u.set([T[1] + 960 * T[0], T[2] + (LINE[this.who] - 90) * T[0], 1 / (900 * T[0]), 1 / (560 * T[0])]); }
    if (this.step) this.film.goTo(q, () => this.lay(C, V)); else this.lay(C, V);
    this.names(u, T);
  }
  /** the film's picture: it stands in the arena, and only his jump at us is filmed as we see it */
  private lay([z, mx, my, e]: number[], [S, x, y]: number[]) {
    const f = this.film, D = this.D, s = f.shown + 1e-3, jump = D.jump > 0 && s >= (D.jump + 2) / 120, n = Math.floor(s * 24), hit = STAB_PICTURE && !jump ? D.flat[String(n)] ?? 0 : 0; if (jump) { f.position.set(x, y); f.scale.set(S); } else { f.position.set(x + S * (mx + e), y + S * my); f.scale.set(S * z); }
    if (jump !== (this.getChildIndex(f) > this.getChildIndex(this.name_))) this.setChildIndex(this.name_, jump ? 1 : this.children.length - 1);
    f.flat(hit === 1 ? [14 / 255, 8 / 255, 18 / 255] : hit === 2 ? [1, 226 / 255, 178 / 255] : null); this.red.visible = this.rays.visible = hit > 0; if (hit) { const pl = this.h.pl(); this.red.position.set(-60, -60); this.red.width = pl.W + 120; this.red.height = pl.H + 120; this.red.tint = hit === 1 ? 0x96161e : 0x140c18; this.rays.tint = hit === 1 ? 0xed4d29 : 0x6b1217; this.rays.position.set(x + S * (z * D.sx + mx + e), y + S * (z * D.sz + my)); this.rays.scale.set(Math.max(S, Math.hypot(pl.W, pl.H) / 2200)); }
  }
  /** the widest the film's picture ever is laid: the arena is never smaller than it stands in the game */
  private rest(): [number, number, number] { const pl = this.h.pl(); if (pl.kind !== 'port') return this.view(0); const v = this.track(), s = pl.W / 2 / Math.max(...v.h); return [s, pl.W / 2 - 960 * s, Math.min(pl.arena.y + GY * pl.arena.s, pl.H * .92) - GY * s]; }
  /** the camera moves aside: the sand slides more the nearer it is, the wall stays. e: how far where they stand; row: the arena's own line where wall and sand meet */
  private slide(e: number, row: number) {
    const sc = this.h.scene, pl = this.h.pl(); if (Math.abs(e) < .3) { if (this.sand) this.sand.visible = false; return; }
    if (!this.sand) this.sand = new Mesh({ geometry: flatGeo(3) as any, shader: Shader.from({ gl: { vertex: VS, fragment: `#version 300 es
precision mediump float; in vec2 vUV; uniform sampler2D uTex; out vec4 finalColor; void main(){ finalColor=texture(uTex,vUV); }`, name: 'fightsand' }, resources: { uTex: sc.still.rt.source } }) as any }) as M;
    const m = this.sand, R = m.shader!.resources as any; if (R.uTex !== sc.still.rt.source) R.uTex = sc.still.rt.source; if (m.parent !== sc) sc.addChildAt(m, sc.getChildIndex(sc.still.low) + 1); m.visible = true; const y0 = pl.arena.y + row * pl.arena.s, y1 = pl.H, gy = pl.arena.y + GY * pl.arena.s, d = e * Math.min(1.9, (y1 - y0) / (gy - y0)), w = pl.W, P: number[] = [], U: number[] = [], v0 = y0 / Math.ceil(pl.H), v1 = 1;
    for (const k of [-1, 0, 1]) { P.push(k * w, y0, (k + 1) * w, y0, (k + 1) * w + d, y1, k * w + d, y1); const a = k ? 1 : 0, b = 1 - a; U.push(a, v0, b, v0, b, v1, a, v1); } attr(m, 'aPosition', P); attr(m, 'aUV', U);
  }
  /** the name: two words, each slammed on, then the line under them unrolls. u: seconds since the first */
  names(u: number, [s, x, y]: number[]) {
    this.name_.visible = u > 0 && this.fold !== 0; this.fx.begin(); if (!this.name_.visible || !this.one || !this.two) { this.fx.end(); return; } let sh = 0; for (const t of [.14, .34]) if (u >= t) sh += 13 * Math.exp(-(u - t) * 11); const X = 960 + sh * Math.sin(u * 71), Y = LINE[this.who] + sh * Math.cos(u * 63); this.name_.position.set(x, y); this.name_.scale.set(s); this.fx.position.set(x, y); this.fx.scale.set(s);
    if (this.fold > 0) { this.one.visible = this.two.visible = false; this.unroll(this.fold, 960, LINE[this.who] + 72); this.fx.end(); return; } const a = (u - .52) / .30; this.unroll(a > 0 ? .10 + .90 * (1 - (1 - Math.min(1, a)) ** 3) : 0, X, Y + 72, Math.min(1, a * 4)); const spark = this.h.ui.pic('spark');
    ([[this.two, .20, -60, 1], [this.one, 0, -210, 0]] as [Name, number, number, number][]).forEach(([w, t0, cy, li]) => {
      const a = (u - t0) / .14; w.visible = a > 0; if (a <= 0) return; const z = a < 1 ? 1 + 1.5 * (1 - a) ** 1.6 : 1 + .05 * Math.exp(-(a - 1) * 2.2) * Math.cos((a - 1) * 5); w.position.set(X, Y + cy); w.scale.set(z); w.alpha = Math.min(1, a * 2.5); const g = ((u - t0 - .45) % 2.1) / .55; w.band(a > 1.5 ? g : 0);
      if (a > 1 && a < 4) { const p = (a - 1) / 3, d = 190 + 150 * (1 - (1 - p) ** 2), L = 70 * (1 - p), W_ = 7 * (1 - p) + .6; for (const an of J.lines[li]) { const cx = Math.cos(an) * 1.9, sy = Math.sin(an) * .62, k = Math.hypot(cx, sy); this.fx.put(spark, X + cx * (d + L / 2), Y + cy + sy * (d + L / 2), (L * k + W_) / 64, W_ / 8, Math.atan2(sy, cx), 1 - p, 0xffe69e); } }
    }); this.fx.end();
  }
  unroll(e: number, X: number, Y: number, al = 1) { for (const s of [this.rib, this.ribs]) if (s) { s.visible = e > .01; if (e <= .01) continue; const [l, fx, fy, fw, fh, mid] = (s as any).half as [boolean, number, number, number, number, number], w = Math.max(1, Math.min(l ? mid : fw - mid, 870 / s.scale.x / 1.5 * e)); const F = s.texture.frame; F.x = l ? fx + mid - w : fx + mid; F.y = fy; F.width = w; F.height = fh; s.texture.update(); s.position.set(X, Y); s.alpha = al; } }
  /** what the clock of a test waits for */
  settle() { return this.running ? this.film.settle() : null; }
  /** the screen is covered: the fight goes, and everything of the game is back in its place, the board empty */
  end() {
    const h = this.h, pl = h.pl(); this.running = false; this.visible = false; this.film.visible = false; if (this.sand) { this.sand.removeFromParent(); this.sand.visible = false; } h.scene.scale.set(1); h.scene.position.set(0, 0); h.board.renderable = true; h.board.position.set(pl.board.x, pl.board.y); h.board.setLoose(false); h.logo.y = pl.logo.y; h.logo.visible = false; h.bar.y = pl.kind === 'wide' ? pl.film.y : 0; h.boost.y = pl.boost[1]; h.left.y = 0; for (const k of [h.stage.black, h.stage.gold]) if (k) k.visible = true; h.snd.quiet = false;
  }
  /** a new window size: the next picture puts everything right, only the board's own picture must stay away */
  place() { this.view_ = null; if (this.running) this.frame(); }
}
export const words = (m: Bonus): [string, number][] => [[NAMES[m][0], -.5], [NAMES[m][1], .5]];
