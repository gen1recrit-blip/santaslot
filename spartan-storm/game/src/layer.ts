/** Pictures drawn by the frame: begin(), put() as often as needed, end(). The sprites underneath are kept and used again, nothing is made while the game runs. */
import { Container, Sprite, Texture } from 'pixi.js';
import type { Pic } from './files';
export class Layer extends Container {
  pool: Sprite[] = []; n = 0; last = 0; blend: 'normal' | 'add';
  constructor(blend: 'normal' | 'add' = 'normal', warm = 0) { super(); this.blend = blend; this.eventMode = 'none'; this.interactiveChildren = false; for (let i = 0; i < warm; i++) this.make(); }
  private make() { const s = new Sprite(Texture.EMPTY); s.scale.set(0); if (this.blend === 'add') s.blendMode = 'add'; this.pool.push(s); this.addChild(s); return s; }
  begin() { this.n = 0; }
  put(p: Pic, x: number, y: number, sx = 1, sy = sx, rot = 0, alpha = 1, tint = 0xffffff): Sprite {
    const s = this.pool[this.n] ?? this.make(); this.n++; if (s.texture !== p.tex) s.texture = p.tex; s.anchor.set(p.ax, p.ay); s.position.set(x, y); s.scale.set(sx * p.k, sy * p.k); if (s.rotation !== rot) s.rotation = rot; if (s.alpha !== alpha) s.alpha = alpha; if (s.tint !== tint) s.tint = tint; return s;
  }
  end() { for (let i = this.n; i < this.last; i++) this.pool[i].scale.set(0); this.last = this.n; }
  clear() { this.begin(); this.end(); }
}
/** a grey of this brightness, for dimming */
export const grey = (v: number) => { const g = Math.max(0, Math.min(255, Math.round(v * 255))); return (g << 16) | (g << 8) | g; };
