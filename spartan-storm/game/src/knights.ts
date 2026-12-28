/** The two knights beside the board. Their standing loops never stop; when something is about to happen they hurry or wait a little so that the right pose comes at the right moment. */
import { Container, Sprite } from 'pixi.js';
import type { Sheet } from './files';
import { knightClip, Morph } from './mv';
import { sm } from './clock';
const FPS = 24;
export class Knight extends Container {
  loop: Morph; f: number; private act: { m: Morph; t: number; d: number; off: number; end: number; rate: number; at?: () => void; hit: number } | null = null; private go: { f0: number; n: number; d: number; t: number; T: number } | null = null; private clips: Record<string, { m: Morph; N: number }> = {}; shade: Sprite; puff: Sprite; private pt = 9;
  constructor(public dir: string, n: string, ui: Sheet, private dust: Sheet, start: number, sh: [number, number, number]) {
    super(); this.eventMode = 'none'; const p = ui.pic('shade'); this.shade = new Sprite(p.tex); this.shade.anchor.set(p.ax, p.ay); this.shade.position.set(sh[0], -4); this.shade.scale.set(sh[1] / 78 * p.k, sh[2] / 12 * p.k); this.shade.tint = 0x76482c; this.shade.alpha = .40; this.addChild(this.shade); this.loop = this.clip(n); this.f = start; this.loop.at(start); this.puff = new Sprite(); this.puff.visible = false; this.addChild(this.puff);
  }
  private clip(n: string) { const c = knightClip(this.dir, n), m = Morph.cells(c, -c.ax / c.k, -c.ay / c.k, 1 / c.k); m.use(c); this.addChildAt(m, 1); this.clips[n] = { m, N: c.N }; return m; }
  /** the light of the place he stands in. side: where it comes from, 1 the right */
  light(l: { tint: number[]; rim: number[]; ghost?: boolean } | undefined, side: number) { for (const n in this.clips) { const m = this.clips[n].m, k = m.clip ? 9 * (m.clip.w / (m.clip.w || 1)) : 9; if (l?.ghost) m.light(2, [1, 1, 1], [0, 0, 0, 0], 2.6, 0, .94); else if (l) m.light(1, l.tint, l.rim, side * k * .85, 4 * .85); else m.light(0); } this.shade.tint = l ? 0x050308 : 0x76482c; this.shade.alpha = l ? .5 : .4; }
  add(n: string) { if (!this.clips[n]) { this.clip(n).visible = false; } }
  has(n: string) { return !!this.clips[n]; }
  /** be at picture f in T seconds, with as little hurry as possible */
  seek(f: number, T: number) { const n = T * FPS, d = n + ((f - this.f - n + 48) % 96 + 96) % 96 - 48; this.go = { f0: this.f, n, d, t: 0, T }; }
  /** plays another clip from here; off: which picture of the standing loop it begins with, end: which one it hands back to. hit: the picture on which it lands */
  play(n: string, off: number, end: number, hit: number, at?: () => void, rate = 1) { const c = this.clips[n]; if (!c) return; this.go = null; c.m.visible = true; this.loop.visible = false; c.m.at(0); this.act = { m: c.m, t: 0, d: (c.N - 1) / FPS, off, end, rate, at, hit }; }
  /** dust where something heavy comes down; x in screen pixels from between his feet */
  dustAt(x: number) { this.pt = 0; this.puff.position.set(x, -4); }
  update(dt: number) {
    if (!this.visible) { this.f += dt * FPS; return; }
    const a = this.act; if (a) { a.t += dt * a.rate; if (a.at && a.t * FPS >= a.hit) { a.at(); a.at = undefined; a.rate = 1; } if (a.t >= a.d) { a.m.visible = false; this.loop.visible = true; this.f = a.end; this.act = null; this.loop.at(this.f); } else a.m.at(a.t * FPS); }
    else { const g = this.go; if (g) { g.t += dt; const u = Math.min(1, g.t / g.T); this.f = g.f0 + g.n * u + (g.d - g.n) * sm(u); if (u >= 1) this.go = null; } else this.f += dt * FPS; this.loop.at(this.f); }
    if (this.pt < .25) { this.pt += dt; const S = this.dust.seq('small'), p = S[Math.min(S.length - 1, Math.floor(this.pt / .25 * 6))]; this.puff.visible = this.pt < .25; this.puff.texture = p.tex; this.puff.anchor.set(p.ax, p.ay); this.puff.scale.set(p.k * 1.1); }
  }
  get acting() { return !!this.act; }
}
