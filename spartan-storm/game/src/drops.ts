/** How symbols fall and how winners leave. A copy of blender/drops.py and way 3 of blender/vanish.py: board units and seconds. */
import { BRD, CX, CY } from './layout';
import { clamp, mix, sm } from './clock';
import { rng } from './gen';
export const G = 9500, CW = 172, OUT = .34, IN = .92, FALL = .60;
export interface At { y: number; v: number; dt: number | null }
const A: At = { y: 0, v: 0, dt: null }, set = (y: number, v: number, dt: number | null) => { A.y = y; A.v = v; A.dt = dt; return A; };          // one answer, used again and again
/** the old ones start with a push, so that something is seen to happen in the very next picture after the press */
const V0 = 760;
export const out = (i: number, j: number, q: number) => { const v = Math.max(0, q - i * .014 - (4 - j) * .012); return set(CY(j) + V0 * v + .5 * G * v * v, v ? V0 + G * v : 0, null); };
const D0 = 5 * CW + 64, T0 = Math.sqrt(2 * D0 / G);
/** null: not in sight yet */
export const into = (i: number, j: number, q: number) => { const v = q - i * .036 - (4 - j) * .030; if (v <= 0) return null; return v < T0 ? set(CY(j) - D0 + .5 * G * v * v, G * v, null) : set(CY(j), 0, v - T0); };
export const landsAt = (i: number, j: number) => i * .036 + (4 - j) * .030 + T0;
export const tumble = (i: number, j: number, j0: number, q: number) => { const D = (j - j0) * CW; if (D <= 0) return set(CY(j), 0, 9); const v = Math.max(0, q - i * .016), T = Math.sqrt(2 * D / G); return v < T ? set(CY(j) - D + .5 * G * v * v, G * v, null) : set(CY(j), 0, v - T); };
export const smear = (v: number) => Math.min(2, Math.floor(v / 60 * .22 / 6));          // 0 sharp, 1 and 2 drawn out along the fall
/** the short squash of a heavy thing: width, height, down */
export const land = (dt: number | null, o: number[]) => { const a = dt !== null && dt >= 0 && dt < 1 ? .10 * Math.exp(-dt * 15) * Math.cos(dt * 36) : 0; o[0] = 1 + a * .7; o[1] = 1 - a; o[2] = a * 76; return o; };
export const LEAVE = 1.0;
const VR = new Map<number, [number, number]>();
/** knocked off: down on its foot, hop, over it goes. foot: from its middle to its lowest point. o: x, y, sx, sy, turn, pivot (part of foot) */
export function knocked(x: number, y: number, s: number, seed: number, foot: number, o: number[]) {
  let r = VR.get(seed); if (!r) { const f = rng(seed * 17 + 2); r = [830 + 100 * f(), .88 + .24 * f()]; VR.set(seed, r); } const t0 = .058, [h, w] = r;
  if (s < t0) { const q = Math.sin(Math.PI / 2 * clamp(s / .045)); o[0] = x; o[1] = y + foot; o[2] = 1 + .17 * q; o[3] = 1 - .22 * q; o[4] = -3 * q; o[5] = foot; return o; }
  const v = s - t0, e = Math.exp(-v * 20) * Math.cos(v * 30), f = 1 - sm(v / .09); o[0] = x + 165 * v; o[1] = y + foot * f - h * v + .5 * G * v * v; o[2] = v > .018 ? 1 - .12 * e : mix(1.17, .88, v / .018); o[3] = v > .018 ? 1 + .15 * e : mix(.78, 1.15, v / .018); o[4] = w * (v < .22 ? 90 * v + 1250 * v * v : 90 * v + 60.5 + 550 * (v - .22)); o[5] = foot * f; return o;
}
const IN_ = new Map<string, number>(), O6 = [0, 0, 1, 1, 0, 0];
/** when a winner on its way out goes behind the frame: the first moment it touches no beam (one in the top row hops over the beam first), so it is never cut off flat */
export function inside(i: number, j: number, seed: number, foot: number, w: number, h: number) {
  const key = i + '|' + j + '|' + seed + '|' + Math.round(w); let r = IN_.get(key); if (r !== undefined) return r; const x = CX(i), y = CY(j), box = (s: number) => { const o = knocked(x, y, s, seed, foot, O6), a = o[4] * Math.PI / 180, c = Math.cos(a), n = Math.sin(a), up = h * .47 + 0; let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [u, v] of [[-w * .4, -up], [w * .4, -up], [w * .4, up], [-w * .4, up]]) { const px = u * o[2], py = (v - o[5]) * o[3], X = o[0] + px * c - py * n, Y = o[1] + px * n + py * c; x0 = Math.min(x0, X); x1 = Math.max(x1, X); y0 = Math.min(y0, Y); y1 = Math.max(y1, Y); } return [x0, y0, x1, y1]; };
  const B = Array.from({ length: 36 }, (_, n) => box(n * .01)); let best = [9e9, 0]; for (let n = 0; n < 34; n++) { const b = B[n], m = Math.max(BRD.x0 - b[0], BRD.y0 - b[1], b[2] - (BRD.x0 + BRD.w), 0); let hi = -1e9; for (let q = n; q < 34; q++) hi = Math.max(hi, BRD.y0 - B[q][1]); if (m <= 1.5 && hi <= 1.5 && b[3] < BRD.y0 + BRD.h) { best = [0, n * .01]; break; } const c = m + 2 * Math.max(0, b[3] - (BRD.y0 + BRD.h)); if (hi <= 1.5 && c < best[0]) best = [c, n * .01]; }
  IN_.set(key, best[1]); return best[1];
}
export const delay = (i: number, j: number) => .010 * i + .006 * (4 - j);
