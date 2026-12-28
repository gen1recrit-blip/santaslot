/** FIGHT FOR FREEDOM (blender/free_scene.py, free_film.py): the green arena of the dead. Both ghosts float behind their own swords, hands empty; souls rise; a beaten challenger is struck by a swarm of souls, turns to gold and is bolted down with iron corners. */
import { Container, Geometry, Mesh, Shader, Texture, UniformGroup } from 'pixi.js';
import { glsl, rehearse } from './prog';
import type { Beaten } from './book'; import { clamp, TW } from './clock'; import { MAN, Sheet, type Pic, TIER } from './files'; import { rng } from './gen'; import { Layer } from './layer'; import { BRD, CX, CY, type Place } from './layout'; import { Fires } from './lights'; import { type Ctx, World, WORLDS } from './worlds';
const VS = `#version 300 es
in vec2 aPosition; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix; uniform vec4 uColor; uniform vec4 uWorldColorAlpha; out vec2 vP; out vec4 vT;
void main(){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; gl_Position=vec4((m*vec3(aPosition,1.0)).xy,0.0,1.0); vP=aPosition; vT=uColor*uWorldColorAlpha; }`;
const P_GHOST = glsl(VS, `#version 300 es
precision highp float; in vec2 vP; in vec4 vT; out vec4 finalColor; uniform sampler2D uTex; uniform vec4 uR; uniform vec4 uB; uniform float uH; uniform vec4 uG;
void main(){          // uG: time, phase, sway of the whole, how solid. He waves more the further down, and ends in the air
  float v=vP.y/uH,c=clamp(v,0.,1.),a=1.2+17.*pow(clamp((c-.5)/.5,0.,1.),1.6); vec2 q=(vec2(vP.x+a*sin(vP.y/64.-uG.x*3.+uG.y)+5.*(1.-c)*uG.z,vP.y)-uB.xy)/uB.zw;
  float e=.91+.022*sin(vP.x/30.+uG.x*2.2+uG.y)+.022*sin(vP.x/13.-uG.x*3.1); if(q.x<=0.||q.y<=0.||q.x>=1.||q.y>=1.) discard; finalColor=texture(uTex,uR.xy+q*uR.zw)*(clamp((e-v)/.24,0.,1.)*uG.w)*vT; }`, 'ghost');
/** one ghost: a flat picture that waves */
class Ghost extends Mesh<Geometry, Shader> {
  private u: any;
  constructor(p: Pic, size: number[], private ph: number) {
    const [w, h] = size, m = 40, f = p.tex.frame, S = p.tex.source, k = p.k, x0 = w / 2 - p.ax * p.w * k, y0 = -p.ay * p.h * k, g = new UniformGroup({ uR: { value: new Float32Array([f.x / S.width, f.y / S.height, f.width / S.width, f.height / S.height]), type: 'vec4<f32>' }, uB: { value: new Float32Array([x0, y0, f.width * k, f.height * k]), type: 'vec4<f32>' }, uH: { value: h, type: 'f32' }, uG: { value: new Float32Array(4), type: 'vec4<f32>' } });
    super({ geometry: new Geometry({ attributes: { aPosition: new Float32Array([-m, -m, w + m, -m, w + m, h + m, -m, h + m]) }, indexBuffer: new Uint16Array([0, 1, 2, 0, 2, 3]) }) as any, shader: Shader.from({ gl: P_GHOST, resources: { uTex: S, gh: g } }) as any });
    this.u = (g as any).uniforms; this.eventMode = 'none'; this.cullable = false; this.pivot.set(w / 2, h);
  }
  rest() { (this.shader!.resources as any).uTex = Texture.EMPTY.source; }
  at(t: number) { this.u.uG.set([t, this.ph, Math.sin(TW * t / 5.1 + this.ph), .90 + .04 * Math.sin(TW * t / 2.3 + this.ph)]); }
}
/** the numbers are pixels of the 1080 film */ const GZ = .75, EYES = [[[372, 304], [458, 304]], [[330, 300], [389, 300]]];
export class Free extends World {
  static files() { return MAN.json[TIER].free_men ? new Sheet(TIER, 'free_men').files : []; }
  private S = new Sheet(TIER, 'free_men').ready(); private J = MAN.json[TIER].free_men; private men = new Container(); private glow = new Layer('add', 6); private low = new Layer('normal', 90); private things = new Layer('normal', 4); private high = new Layer('normal', 45); private G: Ghost[] = []; private so: number[][] = []; private gone = -1; private feet: { x: number; y: number; k: number; w: number }[] = []; /** the corners that are just being driven in */ private slam = new Map<number, [number, number]>();
  constructor(c: Ctx) {
    super(c); const f = this.fires = new Fires(); f.set((this.J.fires as number[][]).map(([x, y, k]) => [x, y, .767 * Math.max(.45, Math.min(1.1, k))])); (f.group.uniforms as any).uC.set([22 / 100, 82 / 100, 26 / 100, 1]); this.tint = this.J.tint; this.who = { black: false, gold: false }; this.black = this.gold = { tint: [1, 1, 1], rim: [0, 0, 0, 0], ghost: true }; this.ghosts = true; this.flash = 0xdcffd6;
    this.G = ['b', 'g'].map((w, i) => new Ghost(this.S.pic('ghost_' + w), this.J.size[w], i * 2.1)); this.men.addChild(this.glow, ...this.G, this.things); this.behind.addChild(this.men, this.low); this.before.addChild(this.high); const r = rng(6); this.so = Array.from({ length: 64 }, () => [r() * 1920, r(), 5 + 6 * r(), 3 + 4 * r(), r() * TW]);
    // a beaten challenger stays where he is: a wild a touch smaller, with four iron corners
    const B = c.board, iron = this.S.pic('iron'); B.wildAt = (i, j) => ({ x: CX(i), y: CY(j), z: .94 }); B.over = (l, x, y, _t, _k, key) => { const s = this.slam.get(key), z = s ? s[0] : 1; if (!s || s[1] > 0) l.put(iron, x, y, z, z, 0, s ? s[1] : 1); };
  }
  /** nothing of the board may still hold on to a picture that is thrown away now */ close() { const B = this.c.board, S = this.S.pic('iron').tex.source; B.wildAt = undefined; B.over = undefined; for (const q of B.top.pool) if (q.texture.source === S) { q.texture = Texture.EMPTY; q.scale.set(0); } for (const g of this.G) g.rest(); super.close(); }
  place(pl: Place) {
    this.pl = pl; const f = pl.film, u = pl.u, s = f.s; let A: { x: number; y: number; k: number }[];          // where the swords stand; the ghosts are measured from there
    if (pl.knights) A = [{ x: f.x + 222 * s, y: f.y + 993 * s, k: s }, { x: f.x + 1720 * s, y: f.y + 993 * s, k: s }];
    else if (pl.kind === 'port') {          // under the board between the two shields; in a broad window in the free strips left and right of it
      const top = pl.spins.y + 34 * u, bot = (pl.bar.plates[0][2] as number) * u - 9 * u, col = Math.min(pl.board.x + BRD.frame[0] * pl.board.s, (pl.bar.buy[0] - pl.bar.buy[2]) * u), k0 = Math.min(.25 * u, (bot - top) / 835), k1 = Math.min(.42 * u, (col - 4) / 440); A = k1 > k0 * .9 ? [-1, 1].map(q => ({ x: pl.W / 2 + q * (pl.W / 2 - col / 2), y: bot, k: k1 })) : [-1, 1].map(q => ({ x: pl.W / 2 + q * 250 * k0, y: bot, k: k0 }));
    }
    else if (pl.kind === 'land') { const bot = (pl.bar.disc[1] - pl.bar.disc[2] - 8) * u, k = Math.min(.215 * u, (bot - 4 * u) / 835), x = pl.bar.disc[0] * u, half = Math.min(245 * k, (pl.W - x) - 235 * k); A = [-1, 1].map(q => ({ x: x + q * half, y: bot, k })); }
    else { const l = pl.board.x + BRD.frame[0] * pl.board.s, r = pl.W - (pl.board.x + BRD.frame[2] * pl.board.s), y = f.y + 890 * s; A = [l, r].map((w, i) => { const k = Math.min(s, w / 470); return { x: i ? pl.W - w / 2 + 6 * k : w / 2 - 4 * k, y, k }; }); }
    this.feet = A.map(q => ({ ...q, w: 0 })); this.G.forEach((g, i) => { g.scale.set(A[i].k); });
  }
  /** a ghost's breast, where the souls fly from */ private heart(i: number) { const q = this.feet[i]; return [q.x + (i ? -4 : 10) * q.k, q.y - 593 * q.k]; }
  update(dt: number) {
    const t = this.t += dt, pl = this.pl, ui = this.c.ui, d = ui.pic('glow'), G = this.glow, T = this.things; this.fires!.update(t); if (this.gone >= 0) this.gone += dt; const al = this.gone < 0 ? 1 : 1 - clamp(this.gone / .28); this.men.visible = al > 0; this.men.alpha = 1; G.begin(); T.begin();
    if (al > 0) this.feet.forEach((q, i) => {
      const ph = i * 2.1, bob = 11 * Math.sin(TW * t / 3.6 + ph), g = this.G[i], gx = q.x + (i ? -4 : 10) * q.k, gy = q.y + (bob - 52.5) * q.k, p = .80 + .20 * Math.sin(TW * t / 1.7 + ph), sw = 5 * Math.sin(TW * t / 5.1 + ph) * GZ, [w, h] = this.J.size[i ? 'g' : 'b']; g.at(t); g.position.set(gx, gy); g.alpha = al; G.put(d, gx, q.y - 563 * q.k, 300 / 65 * q.k, 430 / 65 * q.k, 0, al * (1 + .12 * Math.sin(TW * t / 2.3 + ph)) / 1.12, 0x1d5520); this.eyes(G, i, gx, gy, q.k, sw, p * al, w, h);
      T.put(ui.pic('shade'), q.x, q.y - 4 * q.k, 170 / 78 * q.k, 18 / 12 * q.k, 0, .42 * al, 0x030d0a); T.put(this.S.pic(i ? 'sword_g' : 'sword_b'), q.x, q.y, q.k, q.k, 0, al);
    }); G.end(); T.end(); this.souls(t);
  }
  private eyes(G: Layer, i: number, gx: number, gy: number, k: number, sw: number, p: number, w: number, h: number) { for (const [ex, ey] of EYES[i]) G.put(this.c.ui.pic('glow'), gx + (ex * GZ - sw - w / 2) * k, gy + (ey * GZ - h) * k, 42 / 65 * k, 42 / 65 * k, 0, .62 * p, 0xc8ffbe); }
  private souls(t: number) {
    const pl = this.pl, L = this.low, H = this.high, s = pl.kind === 'wide' ? pl.film.s : pl.u * .55, b = pl.board, F = BRD.frame, x0 = b.x + F[0] * b.s, x1 = b.x + F[2] * b.s, y0 = b.y + F[1] * b.s, y1 = b.y + F[3] * b.s, soul = this.S.pic('soul'), dot = this.c.ui.pic('dot'); L.begin(); H.begin();
    for (let i = 0; i < this.so.length; i += pl.kind === 'wide' ? 1 : 2) {
      const [X, u, per, r, ph] = this.so[i], fr = i % 3 === 0, q = (t / per + u) % 1, z = fr ? 1.5 : 1, x = X / 1920 * pl.W + 26 * s * Math.sin(q * 9 + ph), y = pl.H + 30 * s - q * (pl.H * .92), R = r * z * (1 - .35 * q) * s; let a = Math.min(1, q * 7) * Math.min(1, (1 - q) * 3.2); if (fr && x > x0 - 40 * s && x < x1 + 40 * s && pl.kind === 'wide') continue;
      if (x > x0 - R && x < x1 + R && (!fr || pl.kind !== 'wide')) { if (y > y0 && y < y1) continue; if (y >= y1) a *= clamp((y - y1) / (26 * s)); } if (a <= .01) continue; const O = fr ? H : L; O.put(dot, x, y, R * 2.1 / 10, R * 2.1 / 10, 0, a * .45, 0x1a8c47); O.put(soul, x, y, R, R, -.18 * Math.sin(q * 30 + ph), a * .95);
    } L.end(); H.end();
  }
  /** the ghosts send their souls into him, he turns to gold, and iron corners bolt him down */
  async beaten(e: Beaten) {
    const { board: B, shake, snd } = this.c, pl = this.pl, b = pl.board, TI = .56, TE = 1.62 / 1.2, bolt = new Set<number>(); let went = false; for (const x of e.list) this.slam.set(x.at[0] * 5 + x.at[1], [1, 0]);
    const rush = (q: number, at: [number, number]) => {
      const r = rng(at[0] * 5 + at[1] + 3), X = CX(at[0]), Y = CY(at[1]), g = B.fxg, P: number[][] = [], K = pl.knights ? 1 : Math.max(.5, this.feet[0].k / (b.s / .785));
      for (let n = 0; n < 26; n++) {
        const u0 = r(), u1 = r(), u2 = r(), u3 = r(), u4 = r(), f = clamp((q - .02 - .013 * n) / .34); if (f <= 0 || f >= 1) continue; const [hx, hy] = this.heart(n % 2), sx = (hx - b.x) / b.s + (u0 * 120 - 60) / .785 * K, sy = (hy - b.y) / b.s + (u1 * 210 - 90) / .785 * K, ax = (sx + X) / 2 + u2 * 180 - 90, ay = Math.min(sy, Y) - 40 - 220 * u3, f_ = f * f * (3 - 2 * f), pt = (h: number) => [(1 - h) ** 2 * sx + 2 * h * (1 - h) * ax + h * h * X, (1 - h) ** 2 * sy + 2 * h * (1 - h) * ay + h * h * Y], L = Array.from({ length: 9 }, (_, k) => pt(Math.max(0, f_ - .030 * k))), R = 12 + 5 * u4, U: number[] = [], D: number[] = [];
        for (let k = 0; k < 9; k++) { const [x2, y2] = L[Math.min(8, k + 1)], [x1, y1] = L[Math.max(0, k - 1)], dx = x1 - x2, dy = y1 - y2, l = Math.hypot(dx, dy) || 1, w = R * (1 - k / 8) ** .8 * (1 + .16 * Math.sin(k * 1.5 + q * 40)); U.push(L[k][0] - dy / l * w, L[k][1] + dx / l * w); D.unshift(L[k][0] + dy / l * w, L[k][1] - dx / l * w); } P.push([L[0][0], L[0][1], R, ...U, ...D]);
      }
      for (const p of P) g.poly(p.slice(3)).stroke({ color: 0x052114, width: 6, join: 'round' }).circle(p[0], p[1], p[2]).stroke({ color: 0x052114, width: 6 }); for (const p of P) g.poly(p.slice(3)).fill(0x4de66b).circle(p[0], p[1], p[2]).fill(0x4de66b); for (const p of P) g.circle(p[0], p[1], p[2] * .58).fill(0xe6ffe6);
    };
    await B.beaten(e, { ti: TI, dur: 2.62, shake: 13, early: (q, at) => { if (!went) { went = true; snd('leap'); } if (q < TI + .20) rush(q, at); }, after: (v, at, m) => {
      const a = v - TE, key = at[0] * 5 + at[1]; if (a < 0) return false; this.slam.set(key, [1 + 1.1 * (1 - clamp(a / .16)) ** 2, clamp(a / .08)]); if (a >= .16 && !bolt.has(key)) { bolt.add(key); if (bolt.size === 1) shake(10, 11); snd('meet'); } B.wild(CX(at[0]), CY(at[1]), m, 1 - .06 * clamp((a - .10) / .1), 1, key); return true;
    } }); for (const x of e.list) this.slam.delete(x.at[0] * 5 + x.at[1]);
  }
  /** the floating ones and their swords are gone while the two of them clash up there */
  async ending() { this.gone = 0; }
}
WORLDS.free = Free;
rehearse(() => new Ghost({ tex: Texture.WHITE, ax: 0, ay: 0, k: 1, w: 1, h: 1 }, [1, 1], 0));
