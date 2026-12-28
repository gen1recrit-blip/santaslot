/** THE WAYS INTO THE BONUSES (blender/into_bonus.py): the iron gate, the shield bash and the arena doors; the words inside a bonus; and the way back. Everything is measured in the films' own 1080 lines. */
import { Container, Geometry, Graphics, Matrix, Mesh, RenderTexture, Shader, Sprite, Texture } from 'pixi.js';
import { glsl, rehearse } from './prog';
import type { Bonus, Mode, Pos } from './book'; import { back, clamp, sm, TW } from './clock'; import { Fight, type Host, words } from './fight'; import { type Pic, src } from './files'; import { Layer } from './layer'; import { BRD, CX, CY } from './layout'; import { gold, Txt, width } from './text';
export interface WayHost extends Host {
  /** the screen is covered (or about to fade): the place changes now, by the time the promise is done it can be seen. The game calls it with the bonus, and with 'base' at the end */ swap: (m: Mode) => void | Promise<void>;
  /** N SPINS LEFT stands under the board (0 spins: it goes) */ spins: (n: number, step: number) => void; shake: (a: number, k: number) => void;
  /** Flooded Arena: where his shield is right now, in the window: its middle and where its right and its down go. null: he is not to be seen */ shieldAt?: () => { x: number; y: number; m: [number, number, number, number] } | null;
}
const seg = (u: number, a: number, b: number) => clamp((u - a) / (b - a)), mixn = (a: number, b: number, q: number) => a + (b - a) * q, jolt = (s: number, am: number, fall = 9): [number, number] => s >= 0 ? [am * Math.exp(-s * fall) * Math.sin(s * 61 * 2.1 + 1), am * Math.exp(-s * fall) * Math.cos(s * 53 * 2.1)] : [0, 0], INK = 0x09080e;
const VS = `#version 300 es
in vec2 aPosition; in vec2 aUV; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix; uniform vec4 uColor; uniform vec4 uWorldColorAlpha; out vec2 vUV; out vec4 vT;
void main(){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; gl_Position=vec4((m*vec3(aPosition,1.0)).xy,0.0,1.0); vUV=aUV; vT=uColor*uWorldColorAlpha; }`;
const P_DOOR = glsl(VS, `#version 300 es
precision highp float; in vec2 vUV; in vec4 vT; uniform sampler2D uTex; out vec4 finalColor; void main(){ vec4 t=vT; finalColor=texture(uTex,vUV)*t; }`, 'door');
/** a picture on a door: a grid of points, put in its place in space for every picture of the show */
class Board3 extends Mesh<Geometry, Shader> {
  constructor(private nx: number, private ny: number, p: Pic, private r: number[]) {
    const n = (nx + 1) * (ny + 1), uv: number[] = [], ix: number[] = [], f = p.tex.frame, S = p.tex.source, x0 = -p.ax * p.w * p.k, y0 = -p.ay * p.h * p.k; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const x = r[0] + (r[2] - r[0]) * i / nx, y = r[1] + (r[3] - r[1]) * j / ny; uv.push((f.x + clamp((x - x0) / p.k, .5, f.width - .5)) / S.width, (f.y + clamp((y - y0) / p.k, .5, f.height - .5)) / S.height); if (i < nx && j < ny) { const a = j * (nx + 1) + i; ix.push(a, a + 1, a + nx + 2, a, a + nx + 2, a + nx + 1); } }
    super({ geometry: new Geometry({ attributes: { aPosition: new Float32Array(n * 2), aUV: new Float32Array(uv) }, indexBuffer: new Uint16Array(ix) }) as any, shader: Shader.from({ gl: P_DOOR, resources: { uTex: S } }) as any }); this.eventMode = 'none'; this.cullable = false;
  }
  /** at(x, y): a point of the picture -> a point of the screen */
  put(at: (x: number, y: number) => [number, number]) { const b = this.geometry.getBuffer('aPosition'), d = b.data as Float32Array, r = this.r; let o = 0; for (let j = 0; j <= this.ny; j++) for (let i = 0; i <= this.nx; i++) { const q = at(r[0] + (r[2] - r[0]) * i / this.nx, r[1] + (r[3] - r[1]) * j / this.ny); d[o++] = q[0]; d[o++] = q[1]; } b.update(); }
}
export class Ways extends Container {
  private box = new Container(); private veil = new Sprite(Texture.WHITE); private txt = new Txt(120); private fx = new Layer('normal', 8); private shade = new Graphics().circle(0, 0, 1).fill(0x05050d); fight: Fight; private busy_ = false;
  constructor(public h: WayHost) { super(); this.eventMode = 'none'; this.fight = new Fight(h); this.veil.tint = 0; this.veil.visible = false; this.addChild(this.veil, this.fx, this.txt, this.box); }
  /** a fight or a way in is on the screen: a tap hurries it */ get active() { return this.fight.running || this.busy_; }
  // ---------------------------------------------------------------- what the game calls
  async gates(at: Pos[]) { this.busy_ = true; try { await this.fight.gates(at); } finally { this.busy_ = false; } }
  async play(m: Bonus) { if (!await this.fight.play(m)) await this.h.words(words(m), 1.9); }
  async enter(m: Bonus, spins: number) {
    const h = this.h, f = this.fight; this.busy_ = true; h.touch(true); let swapped = false;
    // one time only, when nothing of the old place can be seen: the fight goes, the new place comes, N SPINS LEFT stands under the empty board
    const swap = async () => { if (swapped) return; swapped = true; if (f.running) f.end(); const B = h.board; B.grid = []; B.begin(); B.end(); h.spins(spins, 1); try { await Promise.race([Promise.resolve(h.swap(m)), new Promise(r => setTimeout(r, 9000))]); } catch (e) { console.error(e); } };
    try { if (m === 'night' && f.sheet('gate')) await this.gate(swap); else if (m === 'flood' && f.sheet('shield')) await this.bash(swap); else if (m === 'free' && f.sheet('doors')) await this.doors(swap); else await swap(); } catch (e) { console.error(e); await swap(); }
    for (const c of this.box.removeChildren()) { if (c instanceof Board3) (c.shader!.resources as any).uTex = src(''); if (c !== this.shade) c.destroy(); } this.box.visible = false; f.release(); await h.clock.run(.5); this.busy_ = false; h.touch(false);
  }
  /** the bonus stands ready: its name, its spins and PRESS TO START on the darker board. Nothing goes on until he presses */
  waiting = false; private gone = false; go(): boolean { if (!this.waiting) return false; if (!this.gone) { this.gone = true; this.h.snd.play('press'); } return true; }
  async ask(m: Bonus, n: number) {
    const h = this.h, N = words(m); this.waiting = true; this.gone = false; h.touch(true); let out = -1; await h.clock.loop((q, dt) => {
      const a = sm(q / .22), z = back(Math.min(1, q / .30)); if (this.gone && q > .12 && out < 0) out = 0; if (out >= 0) out += dt; const al = out < 0 ? 1 : 1 - sm(out / .22), p = clamp((q - .45) / .18), wide = Math.min(1, 900 / Math.max(width(N[0][0], 118), width(N[1][0], 118)));
      this.dark(.5 * a * al); this.txt.set([gold(N[0][0], 118 * wide, 960, 330, z, al), gold(N[1][0], 118 * wide, 960, 330 + 124 * wide, z, al), ...(n > 0 ? [gold(n + ' SPINS', 84, 960, 590, back(clamp((q - .15) / .25)), al)] : []), ...(p > 0 ? [gold('PRESS TO START', 72, 960, 742, back(p) * (1 + .045 * Math.sin(Math.max(0, q - .63) * 3.6)), al)] : [])]); return out >= .22;
    }); this.plain(); this.waiting = false; h.touch(false);
  }
  /** back to the arena by day: a plain fade from the last picture of the bonus */
  async leave() {
    const h = this.h, pl = h.pl(), r = h.app.renderer, t = RenderTexture.create({ width: Math.ceil(pl.W), height: Math.ceil(pl.H), resolution: r.resolution }), s = new Sprite(t); r.render({ container: h.app.stage, target: t, clear: true } as any); this.box.addChild(s); this.box.visible = true;
    try { h.spins(0, 1); await Promise.race([Promise.resolve(h.swap('base')), new Promise(q => setTimeout(q, 9000))]); await h.clock.run(.35, q => { s.alpha = 1 - sm(q / .35); }); } finally { s.destroy(); t.destroy(true); this.box.visible = false; }
  }
  /** the Night's round is won: the board goes darker, the words come one after the other, the spins count up */
  async round(e: { add: number; step: number; left: number }) {
    const h = this.h, dur = 3.5; let n = 0, st = false; h.shake(11, 8); await h.clock.run(dur, q => {
      const al = 1 - sm((q - dur + .30) / .30), k = sm(q / .22) * al, a = clamp((q - .55) / .18), b = clamp((q - 1.75) / .18), z = 1 + 1.4 * (1 - clamp(q / .17)) ** 2; this.dark(.5 * k); this.txt.set([gold('ROUND WON', 112, 960, 392, z, k), ...(a > 0 ? [gold('+' + e.add + ' SPINS', 96, 960, 540, back(a), k)] : []), ...(b > 0 ? [gold('ALL WINS X' + e.step, 74, 960, 664, back(b), k)] : [])]);
      const m = Math.min(e.add, Math.floor((q - 1.15) / (.60 / Math.max(3, e.add))) + 1); if (q >= 1.15 && m > n) { n = m; h.spins(e.left - e.add + n, Math.max(1, e.step - 1)); } if (q >= 1.95 && !st) { st = true; h.spins(e.left, e.step); }
    }); this.plain(); h.spins(e.left, e.step);
  }
  /** three gates or more inside a bonus: they open, +5 SPINS, and the spins count up. step: the round's own multiplier that stands beside them */
  async more(add: number, left: number, at: Pos[], step = 1) {
    const h = this.h, B = h.board, dur = 2.2; let n = 0; h.snd.play('gates'); await h.clock.run(dur, q => {
      const al = 1 - sm((q - dur + .30) / .30), k = sm(q / .22) * al, a = clamp((q - .30) / .18), g = .5 - .5 * Math.cos(TW * Math.min(q, .5) / .5); B.begin(); B.still(B.grid, 0, (i, j) => at.some(p => p[0] === i && p[1] === j)); for (const [i, j] of at) { if (g > .01) B.glow.put(h.ui.pic('glow'), CX(i), CY(j), 1, 1, 0, g * .62, 0xff9628); B.cell('gate', CX(i), CY(j), 0, 0, 1 + .10 * Math.sin(Math.PI * clamp(q / .45)), 1 + .10 * Math.sin(Math.PI * clamp(q / .45))); } B.end();
      this.dark(.5 * k); this.txt.set(a > 0 ? [gold('+' + add + ' SPINS', 124, 960, 512, back(a), k)] : []); const m = Math.min(add, Math.floor((q - .75) / .14) + 1); if (q >= .75 && m > n) { n = m; h.spins(left - add + n, step); }
    }); this.plain(); B.rest(); h.spins(left, step);
  }
  private dark(a: number) { const b = this.h.pl().board, F = BRD.frame; this.veil.visible = a > 0; this.veil.alpha = a; this.veil.position.set(b.x + F[0] * b.s, b.y + F[1] * b.s); this.veil.width = (F[2] - F[0]) * b.s; this.veil.height = (F[3] - F[1]) * b.s; this.txt.position.set(b.x, b.y); this.txt.scale.set(b.s); }
  private plain() { this.veil.visible = false; this.txt.set([], 'x'); }
  // ---------------------------------------------------------------- one way in: a shows it at second w until the screen has been covered long enough and the new place is there, then on
  private async run(cover: number, hold: number, end: number, swap: () => Promise<void>, a: (w: number) => void, at: [number, string][]) {
    const c = this.h.clock, f = this.fight; let w = 0, there = false, asked = false, i = 0; this.box.visible = true; a(0);
    await c.loop((_, dt) => { let v = w + dt; if (f.running) v = Math.max(w, f.q - f.D.way); if (!asked && v >= cover) { asked = true; a(cover); void swap().then(() => { there = true; }); } if (!there) v = Math.min(v, hold); w = v; while (i < at.length && w >= at[i][0]) this.h.snd.play(at[i++][1]); a(Math.min(w, end)); return w >= end; }); if (!asked) await swap();
  }
  /** an iron gate slams down, night falls while it is shut, then it is pulled up */
  private async gate(swap: () => Promise<void>) {
    const h = this.h, p = this.fight.sheet('gate').pic('col'), L: Sprite[] = [], hit = .20, up0 = .47, up1 = 1.10;
    await this.run(.34, up0, up1, swap, w => {
      // upright phones: the gate is twice as fine, so that it still looks like one; more of the same bars stand on top then
      const pl = h.pl(), s = pl.H / (pl.kind === 'port' ? 2160 : 1080), n = Math.ceil(pl.W / 2 / (300 * s) + .5), up = Math.ceil(pl.H / s / 1128), far = pl.H / s + 300, t = w - hit, [jx, jy] = jolt(t, 17), y = w < up0 ? -far * (1 - Math.min(1, w / hit) ** 2) - (t > 0 ? 34 * Math.sin(Math.PI * seg(t, 0, .13)) : 0) : -far * seg(w, up0, up1) ** 2, N = (2 * n + 1) * up; while (L.length < N) { const q = new Sprite(p.tex); q.anchor.set(p.ax, p.ay); L.push(q); this.box.addChild(q); }
      const e = sm(seg(w, .27, .45)), c = (v: number) => Math.round(255 * mixn(1, v, e)), tint = (c(.67) << 16) | (c(.70) << 8) | c(.80); L.forEach((q, i) => { q.visible = i < N; const k = i % (2 * n + 1) - n, r = up - 1 - Math.floor(i / (2 * n + 1)); q.position.set(pl.W / 2 + (300 * k + jx) * s, pl.H + (50 + y + jy - 1128 * r) * s); q.scale.set(p.k * s); q.tint = tint; });
    }, [[hit, 'gate_shut'], [up0, 'gate_open']]);
  }
  /** he has jumped at us with his shield first (the end of the film): it fills the screen, then it is back on his arm in the new place */
  private async bash(swap: () => Promise<void>) {
    const h = this.h, S = this.fight.sheet('shield'), f = this.fight, HIT = 13 / 30, LEAVE = .567, HOME = 1.02, END = 1.08, P: [Pic, number][] = [[S.pic('r900'), 900], [S.pic('r310'), 310], [S.pic('r150'), 150]], low = new Sprite(), up = new Sprite(), M_ = new Matrix(); this.box.addChild(this.shade, low, up); const seen = f.running;
    const put = (q: Sprite, p: Pic, x: number, y: number, m: number[], a: number, tint: number) => { q.visible = a > .01; if (!q.visible) return; q.texture = p.tex; q.anchor.set(p.ax, p.ay); q.setFromMatrix(M_.set(m[0] * p.k, m[1] * p.k, m[2] * p.k, m[3] * p.k, x, y)); q.alpha = a; q.tint = tint; };
    const shield = (x: number, y: number, m: number[], al: number, tone: number, s: number) => { const lr = Math.log(Math.sqrt(Math.abs(m[0] * m[3] - m[1] * m[2])) / s), L = P.map(p => Math.log(p[1])); let i = 0, u = 0; if (lr <= L[2]) { i = 1; u = 1; } else if (lr < L[0]) { i = lr >= L[1] ? 0 : 1; u = sm(((L[i] - lr) / (L[i] - L[i + 1]) - .25) / .5); } const c = (v: number) => Math.round(255 * mixn(1, v, tone)), t = (c(.75) << 16) | (c(.84) << 8) | 255; put(low, P[i][0], x, y, m, u >= .99 ? 0 : al, t); put(up, P[i + 1][0], x, y, m, u * al, t); };
    await this.run(HIT + .06, LEAVE, END, swap, w => {
      const pl = h.pl(), s = Math.hypot(pl.W, pl.H) / Math.hypot(1920, 1080), cx = pl.W / 2, cy = pl.H / 2; low.visible = up.visible = this.shade.visible = false;
      if (w < HIT - 1e-3) { if (!seen && w > .16) { const r = 1150 * s * seg(w, .16, HIT) ** 2; shield(cx, cy, [r, 0, 0, r], 1, 0, s); } return; } if (w < LEAVE) { const t = w - HIT, [jx, jy] = jolt(t, 24, 10), r = (1150 + 56 * Math.sin(Math.PI * seg(t, 0, .12))) * s; shield(cx + jx * s, cy + jy * s, [r, 0, 0, r], 1, 0, s); return; }
      const home = h.shieldAt ? h.shieldAt() : pl.knights ? { x: pl.film.x + 1787.5 * pl.film.s, y: pl.film.y + 603.5 * pl.film.s, m: [103 * pl.film.s, 0, 0, 103 * pl.film.s] as [number, number, number, number] } : null, k = 103 * s, G = home ?? { x: pl.W + 3 * k, y: pl.H * .5, m: [k, 0, 0, k] }, r1 = Math.sqrt(Math.abs(G.m[0] * G.m[3] - G.m[1] * G.m[2])), R = 1150 * s, q = seg(w, LEAVE, HOME), e = sm(q) * .45 + (1 - (1 - q) ** 2.2) * .55, r = R * (r1 / R) ** e, k1 = (r - r1) / (R - r1), x = G.x + (cx - G.x) * k1, y = G.y + (cy - G.y) * k1, bump = 1 + .07 * Math.sin(Math.PI * seg(w, HOME - .02, HOME + .09)), al = 1 - seg(w, HOME + .05, END), a = .30 * al * Math.min(1, q * 4) * (1 - e);
      if (al <= 0) return; if (a > .02) { this.shade.visible = true; this.shade.alpha = a; this.shade.position.set(x + r * .035, y + r * .03); this.shade.scale.set(r); } const b = r * bump; shield(x, y, G.m.map((v, i) => ((i === 0 || i === 3 ? 1 - e : 0) + v / r1 * e) * b), al, h.shieldAt ? e : 0, s);
    }, [[HIT, 'bash']]);
  }
  /** the arena doors swing shut behind the name, which is hammered onto them; then they open and take it along */
  private async doors(swap: () => Promise<void>) {
    const h = this.h, f = this.fight, D_ = this.fight.sheet('doors').pic('both'), T = this.fight.sheet('title'), SHUT = .24, OPEN = .56, END = 1.23, DH = 1760, FAR = 1800, NZ = 1.22, NY = 730, pl0 = h.pl(), cover = (pl = h.pl()) => Math.max(pl.H / 1080, pl.W / 2060);
    // how much of each door is needed: on an upright phone the hinges stand at the edges of the screen, and the name is made to fit
    const s0 = cover(), DW = Math.min(1040, Math.max(300, pl0.W / 2 / s0 * 1.0833)), kn = Math.min(1, pl0.W / s0 / 1420), side: { d: Board3; n: Board3[]; edge: Sprite; thick: Sprite; l: Sprite; sd: number }[] = [], white = (tint: number) => { const s = new Sprite(Texture.WHITE); s.tint = tint; s.anchor.set(.5); return s; };
    for (const sd of [-1, 1]) { const r = sd < 0 ? [-DW, -DH / 2, 0, DH / 2] : [0, -DH / 2, DW, DH / 2], d = new Board3(18, 2, D_, r), n = ['one', 'two'].map(k => { const p = T.pic(k), x0 = -p.ax * p.w * p.k, y0 = -p.ay * p.h * p.k; return new Board3(14, 2, p, sd < 0 ? [x0, y0, 0, y0 + p.h * p.k] : [0, y0, x0 + p.w * p.k, y0 + p.h * p.k]); }), q = { d, n, sd, edge: white(INK), thick: white(0x4a455d), l: white(INK) }; this.box.addChild(q.thick, q.l, d, ...n, q.edge); side.push(q); }
    const free = [['two', -60], ['one', -210]].map(([k, cy]) => { const p = T.pic(k as string), q = new Sprite(p.tex); q.anchor.set(p.ax, p.ay); this.box.addChild(q); return { q, p, cy: cy as number }; }); const had = f.running;
    await this.run(SHUT + .16, OPEN, END, swap, w => {
      const pl = h.pl(), s = cover(pl), ox = pl.W / 2, oy = pl.H / 2, t = w - SHUT; let th: number, z = 1, jx = 0, jy = 0; if (w < OPEN) { th = 66 * (1 - Math.min(1, w / SHUT) ** 1.5) + 4 * Math.sin(Math.PI * seg(t, 0, .10)); [jx, jy] = jolt(t, 15); } else { const q = seg(w, OPEN, END); th = -88 * q ** 1.7; z = 1 + .75 * q ** 1.9; }
      const a = th * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), stamped = w >= SHUT + .10, lit = Math.round(255 * (th < 0 ? 1 - .30 * Math.min(1, -th / 60) : 1)), tint = (lit << 16) | (lit << 8) | lit, name = NY - 540;
      for (const o of side) {
        const pr = (x: number, y: number): [number, number] => { const g = DW - Math.abs(x), X = DW - g * ca, F = FAR / (FAR - g * sa) * z; return [ox + (o.sd * X * F + jx) * s, oy + (y * F + jy) * s]; }; o.d.put(pr); o.d.tint = tint; o.n.forEach((b, i) => { b.visible = stamped; b.tint = tint; const cy = i ? -60 : -210; if (stamped) b.put((x, y) => pr(x * NZ * kn, name + (cy + y) * NZ * kn)); });
        const e = pr(0, 0)[0], F = FAR / (FAR - DW * sa) * z, hh = DH * F * s * 1.1; o.edge.position.set(e, oy + jy * s); o.edge.width = 11 * s; o.edge.height = hh; const on = th > 6; o.thick.visible = o.l.visible = on; if (on) { const Z = DW * sa - 70 * ca, X = DW * (1 - ca) - 70 * sa, x2 = ox + (o.sd * X * FAR / (FAR - Z) * z + jx) * s; o.thick.position.set((e + x2) / 2, oy); o.thick.width = Math.abs(x2 - e); o.thick.height = hh; o.l.position.set(x2, oy); o.l.width = 8 * s; o.l.height = hh; }
      }
      // the lettering: comes a little toward us, then goes onto the wood with the slam
      const T0 = f.title(), y0 = T0[2] + 452 * T0[0], x0 = T0[1] + 960 * T0[0]; if (had && f.running) f.fold = Math.max(0, 1 - w / .10); for (const { q, p, cy } of free) { q.visible = !stamped; if (stamped) continue; let k: number, x = x0, y: number; const S1 = s * kn, y1 = oy + name * s; if (w < SHUT) { const e = sm(seg(w, .02, SHUT)); k = mixn(T0[0], 1.5 * S1, e); x = mixn(x0, ox, e); y = mixn(y0, y1 + 40 * S1, e); q.alpha = had ? 1 : seg(w, 0, .1); } else { const u = seg(w, SHUT, SHUT + .10); k = (NZ + (1.5 - NZ) * (1 - u) ** 2.2 - .05 * Math.sin(Math.PI * u)) * S1; x = ox + jx * s; y = mixn(y1 + 40 * S1, y1, 1 - (1 - u) ** 3) + jy * s; q.alpha = 1; } q.position.set(x, y + cy * k); q.scale.set(p.k * k); }
    }, [[SHUT, 'doors_shut'], [OPEN, 'doors_open']]);
  }
}
rehearse(() => new Board3(1, 1, { tex: Texture.WHITE, ax: 0, ay: 0, k: 1, w: 1, h: 1 }, [0, 0, 1, 1]));
