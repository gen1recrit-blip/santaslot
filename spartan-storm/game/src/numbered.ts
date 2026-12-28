/** A wild with his number on him as one picture: when he is knocked off or falls out through the floor the number goes with him, turning and squashing as he does. */
import { Container, RenderTexture, Sprite } from 'pixi.js';
import { renderer, type Pic } from './files';
import { gold, Txt } from './text';
const C = new Map<string, Pic>();
export function numbered(id: string, base: Pic, m: number, smear = 0): Pic {
  if (m < 2) return base; const key = id + '|' + m + '|' + smear; let p = C.get(key); if (p) return p; const k = 1 / base.k, w = Math.max(1, base.w), h = Math.max(1, base.h), c = new Container(), s = new Sprite(base.tex), t = new Txt(96), n = smear ? 5 : 1; c.addChild(s, t);
  t.set(Array.from({ length: n }, (_, i) => gold('X' + m, 50 * k, base.ax * w, base.ay * h + (34 + (n > 1 ? (i / (n - 1) - .5) * 6 * smear : 0)) * k, 1, 1 / (i + 1))));
  const tex = RenderTexture.create({ width: w, height: h, resolution: 1, antialias: false }); renderer().render({ container: c, target: tex, clear: true, clearColor: [0, 0, 0, 0] } as any); p = { tex, ax: base.ax, ay: base.ay, k: base.k, w, h }; C.set(key, p); c.destroy({ children: true }); return p;
}
/** after the graphics card has forgotten everything */
export function forget() { for (const p of C.values()) p.tex.destroy(true); C.clear(); }
