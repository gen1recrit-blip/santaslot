/** Everything the graphics chip has to learn before he plays. A drawing program that is built at the moment it is first needed stands the whole game still for a tenth of a second or more
 *  (measured on a Mac: 683 ms in the loading, 374 ms in a fight). So all of them are given to the chip together, beside the game, while the loading line runs, and nobody waits for them. */
import { Container, DefaultBatcher, GlProgram, Graphics, type Renderer, RenderTexture, Sprite, Texture } from 'pixi.js';
export interface Gl { vertex: string; fragment: string; name: string }
const breath = () => new Promise<void>(r => { let d = false; const go = () => { if (!d) { d = true; r(); } }; requestAnimationFrame(go); setTimeout(go, 50); });
const ALL: Gl[] = [];
/** a drawing program of the game: it is built ahead of time */
export function glsl(vertex: string, fragment: string, name: string): Gl { const g = { vertex, fragment, name }; ALL.push(g); return g; }
/** what the loading screen draws with */ export const FIRST = ['batch', 'flat', 'letters', 'morph', 'graphics'];
const DONE = 0x91B1, wait = (ms: number) => new Promise(r => setTimeout(r, ms));
/** the programs under way. more: what the graphics library itself uses */
export class Ahead {
  private made = new Map<string, { p: WebGLProgram; s: WebGLShader[] }>(); private list: { g: GlProgram; name: string; ours: boolean }[]; private par: any; private gl: WebGL2RenderingContext; private sh: any;
  constructor(r: Renderer) {
    const gl = this.gl = (r as any).gl, sh = this.sh = (r as any).shader; this.par = gl.getExtension('KHR_parallel_shader_compile'); 
    // the library's own two: for flat pictures, and for drawn shapes
    const own2: [string, () => GlProgram][] = [['batch', () => new DefaultBatcher({ maxTextures: (r as any).limits.maxBatchableTextures }).shader.glProgram], ['graphics', () => (r as any).renderPipes.graphics._adaptor.shader.glProgram]]; this.list = []; for (const [name, f] of own2) try { const g = f(); if (g) this.list.push({ g, name, ours: false }); } catch { /* it builds it when it needs it */ }
    this.list.push(...ALL.map(g => ({ g: GlProgram.from(g), name: g.name, ours: true }))); this.list.sort((a, b) => +(FIRST.includes(b.name)) - +(FIRST.includes(a.name)));
    // the library builds a program by asking for the result at once. Ours is handed over instead, when it is there
    const own = sh._createProgramData.bind(sh); sh._createProgramData = (g: GlProgram) => { const m = this.made.get((g as any)._key); if (!m || gl.isContextLost()) return own(g); this.made.delete((g as any)._key); return this.hand(g, m, own); };
  }
  private begin(g: GlProgram) {
    const gl = this.gl, k = (g as any)._key; if (this.made.has(k) || this.sh._programDataHash[k]) return; const s = [[gl.VERTEX_SHADER, g.vertex], [gl.FRAGMENT_SHADER, g.fragment]].map(([t, c]) => { const x = gl.createShader(t as number)!; gl.shaderSource(x, c as string); gl.compileShader(x); return x; }), p = gl.createProgram()!; for (const x of s) gl.attachShader(p, x); /* the library puts the inputs of older programs in the order of their names, and would link them a second time for it: they get that order now */ if (!/^\s*#version 300/.test(String(g.vertex))) [...String(g.vertex).matchAll(/^\s*(?:in|attribute)\s+\w+\s+(\w+)\s*;/gm)].map(m => m[1]).sort().forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); this.made.set(k, { p, s });
  }
  /** the library's own way of building, only that the program it "makes" is ours */
  private hand(g: GlProgram, m: { p: WebGLProgram; s: WebGLShader[] }, own: (g: GlProgram) => any) {
    const gl = this.gl as any, where = gl.getAttribLocation.bind(gl), bind = gl.bindAttribLocation.bind(gl), link = gl.linkProgram.bind(gl); let other = false; const keep = ['createShader', 'shaderSource', 'compileShader', 'createProgram', 'attachShader', 'linkProgram', 'bindAttribLocation'].map(n => [n, Object.prototype.hasOwnProperty.call(gl, n) ? gl[n] : null] as const); let i = 0;
    gl.createShader = () => m.s[i++]; gl.shaderSource = gl.compileShader = gl.attachShader = () => { }; gl.bindAttribLocation = (p: WebGLProgram, n: number, name: string) => { if (where(p, name) !== n) other = true; bind(p, n, name); }; gl.linkProgram = (p: WebGLProgram) => { if (other) link(p); }; gl.createProgram = () => m.p; try { return own(g); } finally { for (const [n, f] of keep) if (f) gl[n] = f; else delete gl[n]; }
  }
  private isDone(m: { p: WebGLProgram }) { return !this.par || this.gl.isContextLost() || !!this.gl.getProgramParameter(m.p, DONE); }
  /** builds them one after the other and hands each over when the chip says it is finished. In one pile they would block everything that is drawn meanwhile */
  async ready(names?: string[], most = 9000) {
    const t0 = performance.now(); for (const { g, name, ours } of this.list) {
      if (names && !names.includes(name)) continue; const k = (g as any)._key; if (this.sh._programDataHash[k]) continue; this.begin(g); const m = this.made.get(k); if (!m) continue; (this.gl as any).flush(); await wait(this.par ? 4 : 30);
      while (!this.isDone(m) && performance.now() - t0 < most) await wait(8); if (ours && this.made.has(k)) this.sh._getProgramData(g); await breath();
    }
  }
}
const ONCE: (() => Container | Container[])[] = [];
/** one of every kind of thing that is drawn: it is shown once in the loading, too small to be seen. The chip also makes something for every way in which a program is used */
export const rehearse = (f: () => Container | Container[]) => { ONCE.push(f); };
/** the board is cut out of the picture around it (a mask). From the first time on the chip draws everything on the real picture in that way, so it comes first */
const cutOut = () => { const c = new Container(), m = new Graphics().rect(0, 0, 9, 9).fill(0xffffff), s = new Sprite(Texture.WHITE); c.addChild(s, m); c.mask = m; return c; };
rehearse(() => { const s = new Sprite(Texture.WHITE); s.blendMode = 'add'; return s; });
rehearse(() => { const g = new Graphics().rect(0, 0, 9, 9).fill(0xffffff); g.context.batchMode = 'no-batch'; return g; });
/** the next one, on the real picture, right before the game paints over it, and later once more on a picture beside it (the fade out of a bonus is one): to the chip that is another thing. false: that was all */
let at = 0, side: RenderTexture | null = null;
export function rehearsal(r: Renderer): boolean {
  if (at === 0) ONCE.unshift(cutOut); else if (at === ONCE.length) at++; /* a picture beside it is never cut out */ if (at >= ONCE.length * 2) { side?.destroy(true); side = null; return false; } const f = ONCE[at % ONCE.length], aside = at >= ONCE.length, box = new Container(); at++; if (aside) side ??= RenderTexture.create({ width: 16, height: 16 });
  try { box.scale.set(1e-3); for (const c of [f()].flat()) { c.visible = true; box.addChild(c); } (r as any).render(aside ? { container: box, target: side, clear: true } : { container: box, clear: true }); } catch (e) { console.warn('rehearsal', e); } try { box.destroy({ children: true }); } catch { /* it was never shown */ } return true;
}
