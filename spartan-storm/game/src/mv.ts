/** Smooth movement out of a few key pictures: each key slides toward the next along a small map of where every point goes (made by tools/mv.py), and they change over halfway, where both show the same thing. */
import { Geometry, Mesh, Shader, UniformGroup, type TextureSource } from 'pixi.js';
import { glsl, rehearse } from './prog';
import { MAN, src } from './files'; import { Fires, LIGHTS } from './lights';
const VS = `#version 300 es
in vec2 aPosition; in vec2 aSheet; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix; uniform vec4 uColor; uniform vec4 uWorldColorAlpha; out vec2 vP; out vec4 vT;
void main(){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; gl_Position=vec4((m*vec3(aPosition,1.0)).xy,0.0,1.0); vP=aSheet; vT=uColor*uWorldColorAlpha; }`;
const FS = `#version 300 es
precision highp float; in vec2 vP; in vec4 vT; out vec4 finalColor;
uniform sampler2D uA; uniform sampler2D uB; uniform sampler2D uF;
uniform vec4 uRA; uniform vec4 uRB; uniform vec4 uBA; uniform vec4 uBB; uniform vec4 uMA; uniform vec4 uMB; uniform vec4 uK; uniform vec4 uQ; uniform vec3 uTint; uniform vec4 uRim; uniform vec4 uMode;
vec4 key(sampler2D t,vec2 p,vec4 r,vec4 b){ vec2 q=clamp(p,b.xy,b.zw); vec4 c=texture(t,(q+r.xy)*r.zw); vec2 o=abs(p-q); return c*max(0.,1.-max(o.x,o.y)); }
vec2 go(vec4 m){ vec2 f=clamp(vP/uQ.x,vec2(.5),uQ.yz-.5); return (texture(uF,(f+m.xy)*m.zw).rg*255.-128.)*uQ.w; }
void main(){
  vec2 pa=vP,pb=vP; if(uK.w>0.){          // a bend through the two keys and the picture between them, so that the speed never jumps; where something stops it stops, it does not swing past
    float h=uK.w,k=1.-h; vec2 d=-go(uMA),e=go(uMB),v=d*(k/h)+e*(h/k),l=2.*min(abs(d)/h,abs(e)/k); v=clamp(v,-l,l)*step(0.,d*e);
    vec2 X=uK.x<=1.?((2.*d-v*h)+(v*h-d)*uK.x)*uK.x:d+e-((2.*e-v*k)+(v*k-e)*uK.y)*uK.y; pa-=X; pb+=d+e-X; }
  vec4 c; if(uK.z<=0.) c=key(uA,pa,uRA,uBA); else if(uK.z>=1.) c=key(uB,pb,uRB,uBB); else c=mix(key(uA,pa,uRA,uBA),key(uB,pb,uRB,uBB),uK.z);
  if(uMode.x>.5){          // light of another place: the fire in his eyes and blade stays, the rest takes the tint, one edge catches the light
    vec3 s=c.a>.001?c.rgb/c.a:vec3(0.);
    if(uMode.x<1.5){ float e=smoothstep(.84,.95,s.r)*smoothstep(.18,.26,s.g)*(1.-smoothstep(.50,.62,s.g))*(1.-smoothstep(.22,.34,s.b)); vec3 q=s*uTint; vec2 d=vec2(uMode.y,-uMode.z);
      float m=uK.z<.5?key(uA,pa+d,uRA,uBA).a:key(uB,pb+d,uRB,uBB).a; float r=clamp(c.a-m,0.,1.); q+=r*(.35+.65*max(s.r,max(s.g,s.b)))*uRim.a*uRim.rgb; c.rgb=min(mix(q,s,e),vec3(1.))*c.a; }
    else { float l=clamp(dot(s,vec3(.299,.587,.114)),0.,1.); l=clamp(l*1.30+.10*step(.10,l),0.,1.); vec3 g=vec3(.05+.46*l,.20+.86*pow(l,.8),.09+.50*l); float m=min(key(uA,pa+vec2(uMode.y,0.),uRA,uBA).a,min(key(uA,pa-vec2(uMode.y,0.),uRA,uBA).a,min(key(uA,pa+vec2(0.,uMode.y),uRA,uBA).a,key(uA,pa-vec2(0.,uMode.y),uRA,uBA).a))); float r=clamp(c.a-m,0.,1.)*.85; c=vec4(clamp(mix(g,vec3(.62,1.,.60),r),0.,1.)*c.a,c.a)*uMode.w; } }
  finalColor=c*vT; }`;
const VSL = VS.replace('out vec2 vP;', 'out vec2 vP; out vec2 vA;').replace('vP=aSheet;', 'vP=aSheet; vA=aPosition;'), FSL = FS.replace('in vec2 vP;', 'in vec2 vP; in vec2 vA;').replace('void main(){\n  vec2 pa', LIGHTS + '\nvoid main(){\n  vec2 pa').replace('finalColor=c*vT; }', 'c.rgb=lit(c.rgb,vA); finalColor=c*vT; }');
export interface Clip { N: number; loop: boolean; keys: number[]; w: number; h: number; fw: number; fh: number; q: number; page: (i: number) => TextureSource; rect: (i: number) => number[]; psize: (i: number) => number[]; flow: TextureSource; fsize: number[]; fcols: number; mu?: number }
const P_MORPHLIT = glsl(VSL, FSL, 'morphlit');
const P_MORPH = glsl(VS, FS, 'morph');
/** quads: [x0,y0,x1,y1 in the game, the same in sheet pixels] or a free list of corners */
export class Morph extends Mesh<Geometry, Shader> {
  u: any; clip!: Clip; f = -1;
  constructor(pos: Float32Array, sheet: Float32Array, idx: Uint16Array | Uint32Array, fires?: Fires) {
    const v4 = () => ({ value: new Float32Array(4), type: 'vec4<f32>' as const }); const ug = new UniformGroup({ uRA: v4(), uRB: v4(), uBA: v4(), uBB: v4(), uMA: v4(), uMB: v4(), uK: v4(), uQ: v4(), uTint: { value: new Float32Array([1, 1, 1]), type: 'vec3<f32>' }, uRim: v4(), uMode: v4() });
    const E = src('');
    super({ geometry: new Geometry({ attributes: { aPosition: pos, aSheet: sheet }, indexBuffer: idx }) as any, shader: (fires ? Shader.from({ gl: P_MORPHLIT, resources: { uA: E, uB: E, uF: E, mv: ug, fires: fires.group } }) : Shader.from({ gl: P_MORPH, resources: { uA: E, uB: E, uF: E, mv: ug } })) as any });
    this.u = (ug as any).uniforms; this.eventMode = 'none'; this.cullable = false;
  }
  /** only where he ever is (cells from tools/clip.py): the empty rest of the picture would cost as much as he does */
  static cells(c: { w: number; h: number; cells?: number[][] }, x: number, y: number, s: number) { if (!c.cells) return Morph.quad(c.w, c.h, x, y, s); const P: number[] = [], S: number[] = [], I: number[] = []; let v = 0; for (const [a, b, d, e] of c.cells) { P.push(x + a * s, y + b * s, x + d * s, y + b * s, x + d * s, y + e * s, x + a * s, y + e * s); S.push(a, b, d, b, d, e, a, e); I.push(v, v + 1, v + 2, v, v + 2, v + 3); v += 4; } return new Morph(new Float32Array(P), new Float32Array(S), new Uint16Array(I)); }
  static quad(w: number, h: number, x: number, y: number, s: number) { return new Morph(new Float32Array([x, y, x + w * s, y, x + w * s, y + h * s, x, y + h * s]), new Float32Array([0, 0, w, 0, w, h, 0, h]), new Uint16Array([0, 1, 2, 0, 2, 3])); }
  use(c: Clip) { this.clip = c; this.f = -1; const R = this.shader!.resources as any; R.uF = c.flow; this.u.uQ.set([c.q, c.fw, c.fh, 1 / (c.mu ?? 4)]); return this; }
  /** lets go of its pictures, so that they can be thrown away */
  rest() { const R = this.shader!.resources as any, E = src(''); R.uA = R.uB = R.uF = E; this.f = -1; }
  /** light: 0 as it is, 1 another light (tint, rim), 2 a ghost */
  light(mode: number, tint: number[] = [1, 1, 1], rim: number[] = [0, 0, 0, 0], dx = 0, dy = 0, al = 1) { this.u.uTint.set(tint); this.u.uRim.set(rim); this.u.uMode.set([mode, dx, dy, al]); }
  /** shows picture number f, whole or in between */
  at(f: number) {
    const c = this.clip, K = c.keys, n = K.length; if (c.loop) f = ((f % c.N) + c.N) % c.N; else f = Math.max(0, Math.min(c.N - 1, f)); if (f === this.f) return; this.f = f;
    let i = n - 1; while (i > 0 && K[i] > f) i--; const j = i + 1 < n ? i + 1 : c.loop ? 0 : i, a = K[i], b = j > i ? K[j] : c.loop ? c.N : a, U = this.u, R = this.shader!.resources as any, set = (o: Float32Array, i: number) => { const r = c.rect(i), p = c.psize(i); o[0] = r[1] - r[5]; o[1] = r[2] - r[6]; o[2] = 1 / p[0]; o[3] = 1 / p[1]; }, box = (o: Float32Array, i: number) => { const r = c.rect(i); o[0] = r[5] + .5; o[1] = r[6] + .5; o[2] = r[5] + r[3] - .5; o[3] = r[6] + r[4] - .5; };
    const A = c.page(i), B = c.page(j); if (R.uA !== A) R.uA = A; if (R.uB !== B) R.uB = B; set(U.uRA, i); set(U.uRB, j); box(U.uBA, i); box(U.uBB, j); const g = b - a;
    if (g < 2) { U.uK.set([0, 0, 0, 0]); return; }
    const m = Math.floor((a + b) / 2), fx = i % c.fcols * c.fw, fy = Math.floor(i / c.fcols) * c.fh * 2; U.uMA.set([fx, fy, 1 / c.fsize[0], 1 / c.fsize[1]]); U.uMB.set([fx, fy + c.fh, 1 / c.fsize[0], 1 / c.fsize[1]]);
    const u = (f - a) / g, um = (m - a) / g; let w = Math.max(0, Math.min(1, (u - um) / .20 + .5)); w = w * w * (3 - 2 * w); U.uK.set([(f - a) / (m - a), (b - f) / (b - m), w, um]);
  }
}
/** a knight's clip out of knights.json */
export function clashClip(dir: string, n: 'b' | 'g') { const j = MAN.json[dir].clash[n], F = j.pages.map((p: any[]) => dir + '/' + p[0].replace('.png', '.webp')), fl = dir + '/flow_c_' + n + '.webp'; return { N: j.N, loop: false, keys: j.keys, w: j.w, h: j.h, fw: j.fw, fh: j.fh, q: j.q, mu: j.mu, page: (i: number) => src(F[j.pics[i][0]]), rect: (i: number) => j.pics[i], psize: (i: number) => [j.pages[j.pics[i][0]][1], j.pages[j.pics[i][0]][2]], get flow() { return src(fl); }, fsize: j.fpage, fcols: j.cols, ax: j.ax, ay: j.ay, k: j.k, cells: j.cells as number[][] | undefined, x: j.x as number[], y: j.y as number[], files: [...F, fl] as string[] }; }
export function knightClip(dir: string, n: string): Clip & { ax: number; ay: number; k: number; files: string[]; cells?: number[][] } {
  const j = MAN.json[dir].knights[n], F = j.pages.map((p: any[]) => dir + '/' + p[0].replace('.png', '.webp')), fl = dir + '/flow_k_' + n + '.webp';
  return { N: j.N, loop: j.loop, keys: j.keys, w: j.w, h: j.h, fw: j.fw, fh: j.fh, q: j.q, page: (i: number) => src(F[j.pics[i][0]]), rect: (i: number) => j.pics[i], psize: (i: number) => [j.pages[j.pics[i][0]][1], j.pages[j.pics[i][0]][2]], get flow() { return src(fl); }, fsize: j.fpage, fcols: j.cols, ax: j.ax, ay: j.ay, k: j.k, cells: j.cells, files: [...F, fl] } as any;
}
/** everything that moves in an arena: the crowd on its curve, fires, banners - one draw */
export function arenaMorph(dir: string, mode: string, hole?: number[], fires?: Fires): Morph {
  const j = MAN.json[dir][mode + '_mv'], b = j.band, P: number[] = [], S: number[] = [], I: number[] = [], pf = dir + '/' + mode + '_mv.webp', ff = dir + '/flow_' + mode + '.webp', poly = (c: number[], u: number) => c.reduce((a, v) => a * u + v, 0), T = (x: number) => poly(b.top, x / 960 - 1), B = (x: number) => poly(b.bot, x / 960 - 1); let v = 0;
  // the crowd in upright slices. hole: where the board stands (x0, y0, x1, y1), nothing is drawn there
  const xs = Array.from({ length: 41 }, (_, i) => i * 48); if (hole) for (const x of [hole[0], hole[2]]) if (x > .5 && x < 1919.5) xs.push(x); xs.sort((p, q) => p - q);
  for (let i = 0; i + 1 < xs.length; i++) {
    const xa = xs[i], xb = xs[i + 1], side = xa >= 960 ? 1 : 0, y0 = side ? b.h + b.gap : 0; if (xb - xa < .01) continue; let ya = T(xa), yb = T(xb), za = B(xa), zb = B(xb);
    if (hole && xa >= hole[0] - .01 && xb <= hole[2] + .01) { if (hole[1] <= Math.min(ya, yb) + 2) { if (hole[3] >= Math.max(za, zb)) continue; ya = Math.max(ya, hole[3]); yb = Math.max(yb, hole[3]); } else { za = Math.min(za, hole[1]); zb = Math.min(zb, hole[1]); } if (za <= ya && zb <= yb) continue; za = Math.max(za, ya); zb = Math.max(zb, yb); }
    const put = (x: number, y: number) => { P.push(x, y); S.push(x / 1920 * b.w - (side ? b.w - b.half : 0), y0 + .5 + (y - T(x)) / (B(x) - T(x)) * (b.h - 1)); }; put(xa, ya); put(xa, za); put(xb, yb); put(xb, zb); I.push(v, v + 2, v + 3, v, v + 3, v + 1); v += 4;
  }
  for (const [x, y, w, h, X, Y, W, H] of j.parts) {          // fires and banners: what is left of them beside the board
    let L = [[X, Y, X + W, Y + H]]; if (hole && X < hole[2] && X + W > hole[0] && Y < hole[3] && Y + H > hole[1]) L = [[X, Y, X + W, hole[1]], [X, hole[3], X + W, Y + H], [X, Math.max(Y, hole[1]), hole[0], Math.min(Y + H, hole[3])], [hole[2], Math.max(Y, hole[1]), X + W, Math.min(Y + H, hole[3])]].filter(r => r[2] - r[0] > .5 && r[3] - r[1] > .5);
    const U = (q: number) => x + .5 + (q - X) / W * (w - 1), O = (q: number) => y + .5 + (q - Y) / H * (h - 1); for (const [x0, y0, x1, y1] of L) { P.push(x0, y0, x1, y0, x1, y1, x0, y1); S.push(U(x0), O(y0), U(x1), O(y0), U(x1), O(y1), U(x0), O(y1)); I.push(v, v + 1, v + 2, v, v + 2, v + 3); v += 4; }
  }
  const m = new Morph(new Float32Array(P), new Float32Array(S), new Uint16Array(I), fires), keys = Array.from({ length: j.keys }, (_, i) => i * j.gap), [sw, sh] = j.sheet;
  return m.use({ N: j.N, loop: true, keys, w: sw, h: sh, fw: Math.floor(sw / j.q), fh: Math.floor(sh / j.q), q: j.q, page: () => src(pf), rect: (i: number) => [0, i % j.cols * j.cell[0] + 2, Math.floor(i / j.cols) * j.cell[1] + 2, sw, sh, 0, 0], psize: () => j.page, get flow() { return src(ff); }, fsize: j.flow, fcols: j.cols } as any);
}
rehearse(() => Morph.quad(4, 4, 0, 0, 1)); rehearse(() => new Morph(new Float32Array(8), new Float32Array(8), new Uint16Array([0, 1, 2, 0, 2, 3]), new Fires()));
