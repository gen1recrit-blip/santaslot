/** All lettering: one small picture of distances, sharp at any size, one draw for each Txt however many words it holds. */
import { Buffer, BufferUsage, Geometry, Mesh, Shader } from 'pixi.js';
import { glsl, rehearse } from './prog';
import { MAN, src } from './files';
const VS = `#version 300 es
in vec2 aPosition; in vec2 aUV; in vec4 aMisc; in vec4 aCol;
uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix; uniform vec4 uColor; uniform vec4 uWorldColorAlpha;
out vec2 vUV; out vec4 vM; out vec4 vC; out vec4 vT;
void main(){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; gl_Position=vec4((m*vec3(aPosition,1.0)).xy,0.0,1.0); vUV=aUV; vM=aMisc; vC=aCol; vT=uColor*uWorldColorAlpha; }`;
const FS = `#version 300 es
precision highp float; in vec2 vUV; in vec4 vM; in vec4 vC; in vec4 vT; uniform sampler2D uTex; out vec4 finalColor;
void main(){
  vec4 s=texture(uTex,vUV); float d=(vM.z<.5?s.r:s.g)-.5+vM.w; float w=max(fwidth(d)*.72,.0008); float a=smoothstep(-w,w,d)*vC.a; vec3 c=vC.rgb;
  if(vM.x>1.5){ float g=clamp(vM.y,0.,1.); c=g<.48?mix(vec3(.93,.92,.97),vec3(.74,.72,.81),g/.48):g<.50?mix(vec3(.74,.72,.81),vec3(.55,.53,.61),(g-.48)/.02):mix(vec3(.55,.53,.61),vec3(.70,.68,.76),(g-.50)/.50); }
  else if(vM.x>.5){ float g=clamp(vM.y,0.,1.); c=g<.48?mix(vec3(1.,.95,.66),vec3(1.,.82,.30),g/.48):g<.50?mix(vec3(1.,.82,.30),vec3(.95,.62,.14),(g-.48)/.02):mix(vec3(.95,.62,.14),vec3(1.,.79,.28),(g-.50)/.50); }
  finalColor=vec4(c*a,a)*vT; }`;
type RGB = [number, number, number];
export const GOLDT: RGB = [1, .84, .29], SOFT: RGB = [201 / 255, 203 / 255, 216 / 255], WHITE: RGB = [1, 1, 1], INKT: RGB = [.13, .05, .09];
export interface Word { s: string; font?: 'c' | 'f'; size: number; x: number; y: number; sp?: number; al?: 'l' | 'c' | 'r'; col?: RGB | 'gold' | 'iron'; a?: number; z?: number; ink?: number; inkCol?: RGB; shade?: number; shadeY?: number }
const J = () => MAN.json.ui.sdf; let UPM: { rg: number; W: number; H: number } | null = null; const info = () => UPM ??= { rg: J().rg, W: J().p[0][1], H: J().p[0][2] };
const BLANK = [.3]; const glyph = (font: string, ch: string) => { const G = J().fonts[font].g; return G[ch] ?? BLANK; /* never another sign: a strange letter once stood there as a minus */ };
/** width of a line, the same way the film sets it: letter widths plus sp, a space is .30 */
export function width(s: string, size: number, sp = .05, font: 'c' | 'f' = 'c') { let w = 0; for (const ch of s) w += (ch === ' ' ? .30 : glyph(font, ch)[0]) + sp; return Math.max(0, w - sp) * size; }
let SH: Shader | null = null;
const P_LETTERS = glsl(VS, FS, 'letters');
export function textShader() { return SH ??= Shader.from({ gl: P_LETTERS, resources: { uTex: src('ui/sdf_0.webp') } }); }
const F = 12; /** letters that found no room (tests look at it: it has to stay 0) */ export const lost = { n: 0 };
export class Txt extends Mesh<Geometry, Shader> {
  private data: Float32Array; private buf: Buffer; private used = 0; private q = 0; private cap: number; key = '';
  constructor(cap = 48) {
    const data = new Float32Array(cap * 4 * F), buf = new Buffer({ data, usage: BufferUsage.VERTEX | BufferUsage.COPY_DST, shrinkToFit: false }), idx = new Uint16Array(cap * 6); for (let i = 0; i < cap; i++) idx.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6);
    const at = (format: any, offset: number) => ({ buffer: buf, format, stride: F * 4, offset: offset * 4 });
    super({ geometry: new Geometry({ attributes: { aPosition: at('float32x2', 0), aUV: at('float32x2', 2), aMisc: at('float32x4', 4), aCol: at('float32x4', 8) }, indexBuffer: idx }) as any, shader: textShader() as any });
    this.data = data; this.buf = buf; this.cap = cap; this.eventMode = 'none'; this.cullable = false;
  }
  private quad(font: 'c' | 'f', ch: string, x: number, base: number, size: number, y: number, gold: number, out: number, col: RGB, a: number) {
    const g = glyph(font, ch), I = info(); if (g.length < 3) return; if (this.q >= this.cap) { lost.n++; return; } const px = J().fonts[font].px, w = g[3] / px * size, h = g[4] / px * size, x0 = x + g[1] * size, y0 = base - g[2] * size, u0 = g[5] / I.W, v0 = g[6] / I.H, u1 = (g[5] + g[3]) / I.W, v1 = (g[6] + g[4]) / I.H, D = this.data; let o = this.q++ * 4 * F;
    const top = y - size * .36, k = 1 / (size * .72), ci = font === 'c' ? 0 : 1, V = [[x0, y0, u0, v0], [x0 + w, y0, u1, v0], [x0 + w, y0 + h, u1, v1], [x0, y0 + h, u0, v1]];
    for (const [X, Y, U, T] of V) { D[o] = X; D[o + 1] = Y; D[o + 2] = U; D[o + 3] = T; D[o + 4] = gold; D[o + 5] = (Y - top) * k; D[o + 6] = ci; D[o + 7] = out; D[o + 8] = col[0]; D[o + 9] = col[1]; D[o + 10] = col[2]; D[o + 11] = a; o += F; }
  }
  /** key: when it is the same as last time nothing is done */
  set(L: Word[], key?: string) {
    if (key !== undefined) { if (key === this.key) return; this.key = key; } else this.key = ''; this.q = 0; const rg = info().rg;
    for (const w of L) {
      const font = w.font ?? 'c', size = w.size * (w.z ?? 1), sp = w.sp ?? .05, a = w.a ?? 1; if (!w.s || size < .4 || a <= 0) continue; const W = width(w.s, size, sp, font), x0 = w.al === 'l' ? w.x : w.al === 'r' ? w.x - W : w.x - W / 2, base = w.y + size * .36, gold = w.col === 'iron' ? 2 : w.col === 'gold' || w.col === undefined ? 1 : 0, col = gold ? WHITE : w.col as RGB, ink = w.ink ?? (font === 'c' ? .11 : 0);
      const each = (f: (ch: string, x: number) => void) => { let x = x0; for (const ch of w.s) { if (ch !== ' ') f(ch, x); x += ((ch === ' ' ? .30 : glyph(font, ch)[0]) + sp) * size; } };
      if (w.shade) { const dy = w.shadeY ?? 2.4; each((ch, x) => this.quad(font, ch, x, base + dy, size, w.y + dy, 0, 0, [0, 0, 0], w.shade! * a)); }
      if (ink > 0) each((ch, x) => this.quad(font, ch, x, base, size, w.y, 0, Math.min(ink, rg * .93) / (2 * rg), w.inkCol ?? INKT, a));
      each((ch, x) => this.quad(font, ch, x, base, size, w.y, gold, 0, col, a));
    }
    if (this.q < this.used) this.data.fill(0, this.q * 4 * F, this.used * 4 * F); this.used = this.q; this.buf.update();
  }
}
/** the gold lettering of the game */
export const gold = (s: string, size: number, x: number, y: number, z = 1, a = 1, sp = .05, col?: RGB): Word => ({ s, size, x, y, z, a, sp, col: col ?? 'gold', ink: .11 });
rehearse(() => { const t = new Txt(4); t.set([gold('1', 20, 0, 0)]); return t; });
