/** N SPINS LEFT (and WINS X2) under the board. */
import { Container } from 'pixi.js';
import type { Place } from './layout';
import { gold, Txt, width, type Word } from './text';
export class Left extends Container {
  private t = new Txt(80); private pop = 9; private n = 0; step = 1; private on_ = false; pl!: Place;
  constructor() { super(); this.addChild(this.t); this.eventMode = 'none'; }
  show(n: number, step: number, pop = true) { const ch = n !== this.n || step !== this.step || !this.on_; this.n = n; this.step = step; this.on_ = true; if (pop && ch) this.pop = 0; this.draw(); }
  hide() { this.on_ = false; this.t.set([], 'x'); }
  place(pl: Place) { this.pl = pl; if (this.on_) this.draw(); }
  tick(dt: number) { if (this.on_ && this.pop < .35) { this.pop += dt; this.draw(); } }
  draw() {
    const q = this.pl.spins, fit = Math.min(1, q.w / (width('88', q.num, .02) + 16 * q.num / 62 + width('SPINS LEFT', q.words, .06))), p = { ...q, num: q.num * fit, words: q.words * fit }, A = String(this.n), B = this.n === 1 ? 'SPIN LEFT' : 'SPINS LEFT', C = this.step > 1 ? 'WINS X' + this.step : '', k = p.num / 62, z = 1 + .16 * Math.sin(Math.PI * Math.min(1, this.pop / .35)), wa = width(A, p.num, .02), wb = width(B, p.words, .06), g = 16 * k, wc = C && !p.two ? width(C, p.words, .05) + 40 * k : 0, x = p.x - (wa + g + wb + wc) / 2, yb = p.y + p.num * .36 - p.words * .36 - k, L: Word[] = [gold(A, p.num, x + wa / 2, p.y - k, z, 1, .02), gold(B, p.words, x + wa + g + wb / 2, yb, 1, 1, .06)];
    if (C) L.push(p.two ? gold(C, p.words * .92, p.x, yb + p.words * 1.12, 1, 1, .05, [1, .97, .86]) : gold(C, p.words, x + wa + g + wb + 40 * k + (wc - 40 * k) / 2, yb, 1, 1, .05, [1, .97, .86])); this.t.set(L);
  }
}
