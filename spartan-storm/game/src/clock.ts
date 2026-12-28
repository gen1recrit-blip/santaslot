/** One heartbeat for everything. run() plays a piece of the show and says when it is over; what is left of the last frame goes into the next piece, so the timing stays exact. */
interface Task { q: number; dur: number; fn: (q: number, dt: number) => void | boolean; done: () => void }
export class Clock {
  t = 0; rate = 1; private tasks: Task[] = []; private carry = 0; private at = -1; frame = 0;
  update(dt: number) {
    this.frame++; dt *= this.rate; this.t += dt; const L = this.tasks, m = L.length; let n = 0; const out: Task[] = [];
    for (let i = 0; i < m; i++) { const k = L[i]; k.q += dt; let end = k.q >= k.dur; if (k.fn(end ? k.dur : k.q, dt) === true) { end = true; k.dur = k.q; } if (end) { this.carry = Math.min(.05, k.q - k.dur); this.at = this.frame; out.push(k); } else L[n++] = k; }
    for (let i = m; i < L.length; i++) L[n++] = L[i]; /* what was started meanwhile */ L.length = n; for (const k of out) k.done();
  }
  run(dur: number, fn: (q: number, dt: number) => void = () => { }): Promise<void> {
    return new Promise(done => { const q = this.at === this.frame ? this.carry : 0; this.at = -1; this.tasks.push({ q, dur, fn, done }); });
  }
  /** goes on until fn says true */
  loop(fn: (q: number, dt: number) => boolean) { return this.run(1e9, fn as any); }
  get busy() { return this.tasks.length > 0; }
}
export const clamp = (v: number, a = 0, b = 1) => v < a ? a : v > b ? b : v;
/** smoothstep, 0..1 */
export const sm = (u: number) => { const v = u < 0 ? 0 : u > 1 ? 1 : u; return v * v * (3 - 2 * v); };
/** out with a little overshoot */
export const back = (u: number) => { const v = Math.min(1, u) - 1; return 1 + 2.7 * v * v * v + 1.7 * v * v; };
export const mix = (a: number, b: number, u: number) => a + (b - a) * u;
export const TW = Math.PI * 2;
