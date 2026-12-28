/** The FLOODED ARENA's weather, drawn live: the sea (the very waves of blender/flood_water2.py, worked out on the graphics card), the banks of cloud with lights in them, the rain in one batch, the light of a bolt on the walls,
 *  and Paint, one batch for everything that is drawn with a line round it: foam, splashes, drops, bolts (flood_splash.py, floodfilm.py). Units are pixels of the 1920 x 1080 film. */
import { Buffer, BufferUsage, Geometry, Mesh, Shader, type TextureSource, UniformGroup } from 'pixi.js';
import { rng } from './gen'; import { src } from './files'; import { glsl, type Gl, rehearse } from './prog';
const TW = Math.PI * 2, HEAD = `#version 300 es
precision highp float; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix;
vec4 put(vec2 p){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; return vec4((m*vec3(p,1.)).xy,0.,1.); }
`, FRAG = `#version 300 es
precision highp float; out vec4 finalColor; uniform vec4 uHole; uniform vec4 uHole2;
bool gone(vec2 p){ return (p.x>uHole.x&&p.x<uHole.z&&p.y>uHole.y&&p.y<uHole.w)||(p.x>uHole2.x&&p.x<uHole2.z&&p.y>uHole2.y&&p.y<uHole2.w); }
`;
const v4 = () => ({ value: new Float32Array(4), type: 'vec4<f32>' as const }), f1 = (v = 0) => ({ value: v, type: 'f32' as const }), holes = () => ({ uHole: v4(), uHole2: v4() });
class Base extends Mesh<Geometry, Shader> {
  u: any; constructor(geometry: Geometry, gl: Gl, res: Record<string, any>, ug: UniformGroup) { super({ geometry: geometry as any, shader: Shader.from({ gl, resources: { ...res, storm: ug } }) as any }); this.u = ug.uniforms; this.eventMode = 'none'; this.cullable = false; }
  /** what the board and the name hide, in this mesh's own units: nothing of it is drawn there */ hole(a: number[], b?: number[]) { this.u.uHole.set(a); this.u.uHole2.set(b ?? [0, 0, 0, 0]); }
  rest() { const R = this.shader!.resources as any; if (R.uTex) { R.uTex = src(''); if (R.uSampler) R.uSampler = src('').style; } }
  destroy(o?: any) { const g = this.geometry; this.rest(); super.destroy(o); if (g && g !== Rain.geo) g.destroy(true); }
}
// ------------------------------------------------------------------ the sea
export interface Row { D: number; L: number; a: number; ph: number; dr: number; q: number; k: number; d0: number; y0: number; A: number; bot: number }
export class Waves {
  rows: Row[]; private sp: number; private cp: number;
  constructor(j: any) { const [WL, CH, PIT, F] = j.cam; this.WL = WL - CH; this.F = F; this.sp = Math.sin(PIT); this.cp = Math.cos(PIT); this.rows = (j.rows as number[][]).map(([D, L, a, ph, dr, q], k) => { const d0 = D * this.cp + this.WL * this.sp; return { D, L, a, ph, dr, q, k, d0, y0: 0, A: a * F / d0, bot: 0 }; }); this.rows.forEach((r, k) => { r.y0 = this.sy(r, 0); const n = this.rows[k + 1]; r.bot = n ? this.sy(n, -1.5 * n.a) + 6 : r.y0 + 900; }); }
  WL: number; F: number; sy(r: Row, z: number) { const Z = this.WL + z; return 540 - this.F * (Z * this.cp - r.D * this.sp) / (r.D * this.cp + Z * this.sp); }
  /** the top edge of row n (1 is the farthest) at x, t seconds in. It comes round every 3 seconds */
  line(n: number, x: number, t: number) { const r = this.rows[n - 1], T = t / 3 % 1, X = (x - 960) * r.d0 / this.F / r.L; let p = X + r.ph - r.dr * T; p -= Math.floor(p); let u = p; for (let i = 0; i < 4; i++) u = p - .115 * Math.sin(TW * u) - .03 * r.dr * Math.sin(2 * TW * u); const w = 1 + .28 * Math.sin(TW * (X / 3.7 + r.ph * 3)) + .16 * Math.sin(TW * T + r.k * 1.9 + X * 1.1); return this.sy(r, r.a * w * Math.cos(TW * u)); }
  /** how something that floats on row n between x0 and x1 rises and leans: its slow part only, as a table over the 3 seconds. [down, slope] */
  sway(n: number, x0: number, x1: number): (t: number) => [number, number] {
    const M = 24, H: number[] = [], S: number[] = []; for (let i = 0; i < M; i++) { let a = 0, b = 0, c = 0; for (let j = 0; j <= 12; j++) { const u = j / 12 - .5, y = this.line(n, x0 + (x1 - x0) * j / 12, i / M * 3); a += y; b += u * y; c += u * u; } H.push(a / 13); S.push(b / c / (x1 - x0)); }
    const ft = (v: number[]) => { const m = v.reduce((a, b) => a + b, 0) / M, C = [1, 2].map(h => [v.reduce((a, b, i) => a + b * Math.cos(TW * h * i / M), 0) * 2 / M, v.reduce((a, b, i) => a + b * Math.sin(TW * h * i / M), 0) * 2 / M]); return [m, C] as const; }, [, h] = ft(H), [m1, s] = ft(S);
    return t => { const p = TW * t / 3, e = (C: number[][]) => C.reduce((a, [x, y], i) => a + x * Math.cos((i + 1) * p) + y * Math.sin((i + 1) * p), 0); return [e(h), m1 + e(s)]; };
  }
}
const SEA_VS = HEAD + `in vec3 aS; in vec4 aR; in vec4 aQ; uniform vec4 uT; uniform vec4 uCam; out float vV; out float vP; out vec2 vO; flat out vec4 vK;
const float TW=6.2831853;
float sy(float z){ float Z=uCam.x+z; return 540.-uCam.w*(Z*uCam.z-aR.x*uCam.y)/(aR.x*uCam.z+Z*uCam.y); }
void main(){ float X=(aS.x-960.)*(aR.x*uCam.z+uCam.x*uCam.y)/uCam.w/aR.y, dr=aQ.x, P=X+aR.w-dr*uT.x, p=fract(P), t=p; for(int i=0;i<4;i++) t=p-.115*sin(TW*t)-.03*dr*sin(2.*TW*t);
  float w=1.+.28*sin(TW*(X/3.7+aR.w*3.))+.16*sin(TW*uT.x+aQ.z*1.9+X*1.1), c=sy(aR.z*w*cos(TW*t)), y=aS.y<.5?c-9.-.06*aQ.w:max(aS.z,c+4.); vV=y-c; vP=P; vO=vec2(aS.x,y); vK=vec4(dr,aQ.y,aQ.z,aQ.w); gl_Position=put(vO); }`;
const SEA_FS = FRAG + `in float vV; in float vP; in vec2 vO; flat in vec4 vK; uniform vec4 uT;
const vec3 FAR=vec3(.290,.498,.722),NEAR=vec3(.110,.267,.502),LI=vec3(.612,.784,.933),FO=vec3(.957,.980,1.),INK=vec3(.027,.086,.192);
float ed(float f){ return f/max(length(vec2(dFdx(f),dFdy(f))),1e-4); }
void main(){ if(gone(vO)) discard; float dr=vK.x,A=vK.w,px=uT.z,hw=max(.55,(.75+1.15*min(7.,vK.z+1.)/7.)*px),d=ed(vV); if(d<-hw-.5) discard;
  vec3 b=mix(FAR,NEAR,vK.y),c=b; float th=A*1.25*pow(max(0.,cos(6.2831853*vP-.7*dr)),1.1),l=min(vV-.5*A,.5*A+th-vV); if(th>.6) c=mix(c,b*.45+LI*.55*(1.-.30*vK.y),clamp(ed(l)+.5,0.,1.));
  float j=floor(vP+.5),n=mod(j-dr*uT.y+500.,5.),s=(vP-j)*5.-.1*dr; if(abs(s)<1.&&(n<.5||(n>1.5&&n<3.5))){ float i=(s+1.)*.5,q=sin(3.14159*i),f=A*(.05+.52*pow(q,.8)*(.78+.22*cos(18.8496*i)))-vV,e=ed(f); c=mix(c,FO,clamp(e+.5,0.,1.)); c=mix(c,INK,clamp(max(.5,1.05*px)-abs(e)+.5,0.,1.)*.9*smoothstep(1.,.96,abs(s))); }
  c=c*(1.+uT.w*vec3(.75,.42,.30))+uT.w*vec3(.102,.133,.149); c=mix(c,INK,clamp(hw-abs(d)+.5,0.,1.)); float a=clamp(d+hw+.5,0.,1.); finalColor=vec4(min(c,vec3(1.))*a,a); }`;
const P_SEA = glsl(SEA_VS, SEA_FS, 'sea');
/** rows a to b of the sea in one mesh, the far ones first */
export class Sea extends Base {
  constructor(W: Waves, a: number, b: number, wave: UniformGroup) {
    const S: number[] = [], R: number[] = [], Q: number[] = [], I: number[] = []; let v = 0;
    for (let n = a; n <= Math.min(b, W.rows.length); n++) { const r = W.rows[n - 1], step = Math.max(5, r.L * W.F / r.d0 / 26), N = Math.ceil(1960 / step); for (let i = 0; i <= N; i++) { const x = -20 + 1960 * i / N; for (const s of [0, 1]) { S.push(x, s, r.bot); R.push(r.D, r.L, r.a, r.ph); Q.push(r.dr, Math.min(1, r.q ** .9), r.k, r.A); } if (i < N) I.push(v, v + 1, v + 2, v + 2, v + 1, v + 3); v += 2; } }
    super(new Geometry({ attributes: { aS: { buffer: new Float32Array(S), format: 'float32x3' }, aR: { buffer: new Float32Array(R), format: 'float32x4' }, aQ: { buffer: new Float32Array(Q), format: 'float32x4' } }, indexBuffer: new Uint16Array(I) }), P_SEA, {}, wave);
  }
  static group(j: any) { const [WL, CH, PIT, F] = j.cam; const u = new UniformGroup({ uT: v4(), uCam: v4(), ...holes() }); (u.uniforms as any).uCam.set([WL - CH, Math.sin(PIT), Math.cos(PIT), F]); return u; }
}
// ------------------------------------------------------------------ the clouds
const SKY_VS = HEAD + `in vec2 aPosition; out vec2 vO; void main(){ vO=aPosition; gl_Position=put(aPosition); }`;
const SKY_FS = FRAG + `in vec2 vO; uniform sampler2D uTex; uniform vec4 uOff; uniform vec4 uF; uniform vec4 uM; uniform vec4 uB; uniform vec4 uPg; uniform vec4 uG[10]; uniform float uN;
vec3 at(vec4 L,vec2 p){ float x=mod(p.x,L.x)/L.x*L.z,y=clamp(p.y*uPg.z,.5,uPg.w*0.+L.y*uPg.z-.5); return texture(uTex,vec2(x,y+L.w)*uPg.xy).rgb; }
vec4 lay(vec3 t,vec3 sh,vec3 li,float g){ vec3 c=mix(sh,li,t.r),k=vec3(.027,.039,.094); c+=(mix(vec3(.545,.639,.949),vec3(.859,.902,1.),t.r)-c)*g; k+=(vec3(.114,.165,.400)-k)*g; return vec4(mix(c,k,t.g)*t.b,t.b); }
void main(){ if(gone(vO)) discard; vec2 p=vO; float g=0.; vec3 h=vec3(0.); int n=int(uN); for(int i=0;i<10;i++){ if(i>=n) break; vec4 l=uG[i]; vec2 q=(p-l.xy)/(l.z*vec2(1.15,1.1)); g=max(g,l.w*exp(-dot(q,q))); if(uOff.w<.5&&l.w>.2) h+=.42*l.w*pow(max(0.,1.-length(p-l.xy-vec2(0.,30.))/(l.z*1.9)),1.8)*vec3(.52,.72,1.); } g=min(g,1.);
  if(uOff.w<.5){ vec4 c=vec4(mix(vec3(.059,.086,.204),vec3(.263,.325,.549),clamp(p.y/260.,0.,1.))+h,1.); if(p.y<uB.y){ vec4 b=lay(at(uB,vec2(p.x+uOff.z,p.y)),vec3(.196,.243,.424),vec3(.373,.439,.663),g); c=b+c*(1.-b.a); } if(p.y<uM.y){ vec4 b=lay(at(uM,vec2(p.x+uOff.y,p.y)),vec3(.137,.173,.333),vec3(.290,.349,.565),g); c=b+c*(1.-b.a); } finalColor=min(c,vec4(1.)); }
  else { vec4 c=vec4(0.); if(p.y<uF.y) c=lay(at(uF,vec2(p.x+uOff.x,p.y)),vec3(.082,.106,.224),vec3(.212,.259,.435),g);          // above the picture (tall windows) more banks hang, each a little darker
    if(p.y<86.){ float r=max(1.,floor(-p.y/104.)+1.); for(float i=0.;i<2.;i++){ float k=r+i,y=p.y+104.*k; if(k<1.||y>uF.y) continue; vec4 b=lay(at(uF,vec2(p.x+uOff.x*(1.+.12*k)+k*1130.,y)),vec3(.082,.106,.224)*pow(.93,k),vec3(.212,.259,.435)*pow(.93,k),g*pow(.75,k)); c=b+c*(1.-b.a); } }
    if(c.a<.004) discard; finalColor=c; } }`;
const P_CLOUDS = ['true', 'false'].map((w, i) => glsl(SKY_VS, SKY_FS.replace(/uOff\.w<\.5/g, w), 'clouds' + i));
export class Clouds extends Base {
  constructor(j: any, tex: TextureSource, public front: boolean, y0: number, y1: number, lights: UniformGroup) { super(new Geometry({ attributes: { aPosition: new Float32Array([-20, y0, 1940, y0, 1940, y1, -20, y1]) }, indexBuffer: new Uint16Array([0, 1, 2, 0, 2, 3]) }), P_CLOUDS[front ? 1 : 0], { uTex: tex, uSampler: tex.style }, lights); void j; }
  static group(j: any) { const c = j.clouds, [W, H] = c.size, u = new UniformGroup({ uOff: v4(), uF: v4(), uM: v4(), uB: v4(), uPg: v4(), uG: { value: new Float32Array(40), type: 'vec4<f32>', size: 10 }, uN: f1(), ...holes() }), U = u.uniforms as any; for (const [n, k] of [['uF', 'f'], ['uM', 'm'], ['uB', 'b']]) { const [w, h, W2, , Y] = c.lay[k]; U[n].set([w, h, W2, Y]); } U.uPg.set([1 / W, 1 / H, c.lay.f[3] / c.lay.f[1], 0]); return u; }
}
// ------------------------------------------------------------------ the light of a bolt on the walls and the crowd: what stands there is multiplied by up to two, spot by spot
const P_GAIN = glsl(SKY_VS, FRAG + `in vec2 vO; uniform sampler2D uTex; uniform float uK; void main(){ if(gone(vO)) discard; finalColor=vec4(min(texture(uTex,vO/vec2(1920.,860.)).rgb*uK,vec3(1.)),0.); }`, 'gain');
export class Gain extends Base { constructor(tex: TextureSource) { const ug = new UniformGroup({ uK: f1(), ...holes() }); super(new Geometry({ attributes: { aPosition: new Float32Array([0, 0, 1920, 0, 1920, 860, 0, 860]) }, indexBuffer: new Uint16Array([0, 1, 2, 0, 2, 3]) }), P_GAIN, { uTex: tex, uSampler: tex.style }, ug); this.blendMode = 'multiply'; } }
// ------------------------------------------------------------------ rain: three depths, one draw; the card moves it
const RAIN_VS = HEAD + `in vec4 aD; in vec4 aL; in vec2 aC; uniform vec4 uW; uniform vec4 uP; uniform vec4 uE; out float vD; out float vA; out float vH;
void main(){ float H=uW.y+240.,W=uW.x+400.; vec2 b=aD.xy*vec2(W,H); float y=mod(b.y+aL.z*uW.z,H)-120.,x=mod(b.x+aL.z*uW.z*.20,W)-200.,xs=x-.2*(y+120.); bool f=xs+215.<uP.x||xs+50.>uP.y; if(uP.z>.5!=f||aD.w>uP.w){ gl_Position=vec4(2.,2.,0.,1.); vD=0.; vA=0.; vH=1.; return; }
  float w=aL.y*.5+1./uW.w; vec2 n=vec2(.98058,-.19612); vH=aL.y*.5; vD=aC.x*w; vA=aL.w*aD.z*uE.x; gl_Position=put(vec2(x,y)+vec2(.2,1.)*aL.x*aC.y+n*aC.x*w); }`;
const P_RAIN = glsl(RAIN_VS, `#version 300 es
precision highp float; in float vD; in float vA; in float vH; uniform vec4 uW; out vec4 finalColor; void main(){ float a=vA*clamp((vH-abs(vD))*uW.w+.5,0.,1.); finalColor=vec4(vec3(.72,.82,1.)*a,a); }`, 'rain');
export class Rain extends Base {
  static geo?: Geometry;
  constructor(front: boolean, k = 1) {
    if (!Rain.geo) { const D: number[] = [], L: number[] = [], C: number[] = [], I: number[] = []; let v = 0; [[150, 44, 1.8, 1500, .34], [84, 82, 2.8, 2300, .46], [30, 132, 4.2, 3200, .50]].forEach(([n, l, w, s, a], i) => { const r = rng(3 + i); for (let j = 0; j < n * 2; j++) { const d = [r(), r(), .7 + .3 * r(), (j + .5) / n]; for (const [c, e] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { D.push(...d); L.push(l, w, s, a); C.push(c, e); } I.push(v, v + 1, v + 2, v, v + 2, v + 3); v += 4; } }); Rain.geo = new Geometry({ attributes: { aD: { buffer: new Float32Array(D), format: 'float32x4' }, aL: { buffer: new Float32Array(L), format: 'float32x4' }, aC: { buffer: new Float32Array(C), format: 'float32x2' } }, indexBuffer: new Uint16Array(I) }); }
    const ug = new UniformGroup({ uW: v4(), uP: v4(), uE: v4() }); super(Rain.geo, P_RAIN, {}, ug); this.u.uP[2] = front ? 1 : 0; this.u.uE[0] = k;
  }
  /** w, h: the window in film pixels; px: how many points of the card one of them has; b0, b1: where the board stands; n: how dense */
  set(t: number, w: number, h: number, px: number, b0: number, b1: number, n: number) { this.u.uW.set([w, h, t % 3600, px]); this.u.uP[0] = b0; this.u.uP[1] = b1; this.u.uP[3] = n; }
}
// ------------------------------------------------------------------ Paint
export const rgb = (h: string, a = 1) => { const n = parseInt(h.slice(1), 16); return ((Math.round(a * 255) << 24) | ((n & 255) << 16) | (n & 0xff00) | (n >> 16)) >>> 0; }, alpha = (c: number, a: number) => ((c & 0xffffff) | (Math.round(Math.max(0, Math.min(1, a)) * 255) << 24)) >>> 0;
export const INKW = rgb('#071631'), FOAM = rgb('#f4faff'), SHADE = rgb('#a3cbef');
const P_VS = HEAD + `in vec2 aPosition; in vec4 aQ; in vec4 aCol; uniform vec4 uK; uniform vec4 uColor; uniform vec4 uWorldColorAlpha; out vec2 vO; out vec4 vQ; out vec4 vC; void main(){ vO=aPosition; vQ=aQ; vC=vec4(aCol.rgb,aCol.a*uColor.a*uWorldColorAlpha.a); gl_Position=put(aPosition); }`;
const P_FS = FRAG + `in vec2 vO; in vec4 vQ; in vec4 vC; uniform vec4 uK; uniform float uE[66];
void main(){ if(gone(vO)) discard; if(uK.y>.5){ float f=clamp(vO.x/30.,0.,64.),i=floor(f); if(vO.y<mix(uE[int(i)],uE[int(i)+1],f-i)) discard; } float d=length(vQ.xy),a=clamp((vQ.z-d)*uK.x+.5,0.,1.)*vC.a; vec3 c=vQ.w>0.?mix(vC.rgb,vec3(.027,.086,.192),clamp((d-vQ.z+vQ.w)*uK.x+.5,0.,1.)):vC.rgb; finalColor=vec4(c*a,a); }`;
export type Pt = [number, number];
const P_PAINT = glsl(P_VS, P_FS, 'paint');
export class Paint extends Base {
  private f: Float32Array; private i: Uint32Array; private buf: Buffer; private n = 0; private last = 0; px = 1;
  constructor(private cap: number, edge?: number[]) {
    const data = new Float32Array(cap * 28), buf = new Buffer({ data, usage: BufferUsage.VERTEX | BufferUsage.COPY_DST, shrinkToFit: false }), ix = new Uint16Array(cap * 6); for (let k = 0; k < cap; k++) ix.set([k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3], k * 6); const ug = new UniformGroup({ uK: v4(), uE: { value: new Float32Array(66), type: 'f32', size: 66 }, ...holes() });
    super(new Geometry({ attributes: { aPosition: { buffer: buf, format: 'float32x2', stride: 28, offset: 0 }, aQ: { buffer: buf, format: 'float32x4', stride: 28, offset: 8 }, aCol: { buffer: buf, format: 'unorm8x4', stride: 28, offset: 24 } }, indexBuffer: ix }), P_PAINT, {}, ug); this.f = data; this.i = new Uint32Array(data.buffer); this.buf = buf; if (edge) { this.u.uE.set(edge.slice(0, 66)); this.u.uK[1] = 1; } this.visible = false;
  }
  begin() { this.n = 0; }
  end() { const a = this.n * 28, b = this.last * 28; if (b > a) this.f.fill(0, a, b); if (this.n || this.last) this.buf.update(); this.last = this.n; this.visible = this.n > 0; this.u.uK[0] = this.px; }
  private v(o: number, x: number, y: number, qx: number, qy: number, w: number, e: number, c: number) { const f = this.f; f[o] = x; f[o + 1] = y; f[o + 2] = qx; f[o + 3] = qy; f[o + 4] = w; f[o + 5] = e; this.i[o + 6] = c; }
  /** four corners, flat; ca, cb: colour along its two ends */
  quad(ax: number, ay: number, bx: number, by: number, cx: number, cy: number, dx: number, dy: number, c: number, c2 = c) { if (this.n >= this.cap) return; const o = this.n++ * 28; this.v(o, ax, ay, 0, 0, 9, 0, c); this.v(o + 7, bx, by, 0, 0, 9, 0, c2); this.v(o + 14, cx, cy, 0, 0, 9, 0, c2); this.v(o + 21, dx, dy, 0, 0, 9, 0, c); }
  /** what lies between two runs of points, x0 y0 x1 y1 ... */
  fill(up: number[], lo: number[], c: number) { for (let i = 0; i + 3 < up.length; i += 2) this.quad(up[i], up[i + 1], up[i + 2], up[i + 3], lo[i + 2], lo[i + 3], lo[i], lo[i + 1], c); }
  /** a band along a run of points; hw: half its width (one, or one for each point), e: how much of that is ink on its outside */
  line(P: number[], hw: number | number[], c: number, e = 0, closed = false) {
    const n = P.length / 2, pad = 1 / this.px, W = typeof hw === 'number' ? null : hw, m = closed ? n : n - 1; let px = 0, py = 0, qx = 0, qy = 0, pw = 0, first: number[] | null = null;
    for (let i = 0; i <= m; i++) {
      const k = i % n, a = closed ? (k - 1 + n) % n : Math.max(0, k - 1), b = closed ? (k + 1) % n : Math.min(n - 1, k + 1), x = P[k * 2], y = P[k * 2 + 1], dx = P[b * 2] - P[a * 2], dy = P[b * 2 + 1] - P[a * 2 + 1], l = Math.hypot(dx, dy) || 1, w = W ? W[k] : hw as number, h = w + pad, nx = -dy / l * h, ny = dx / l * h;
      if (i && this.n < this.cap) { const o = this.n++ * 28, h0 = pw + pad; this.v(o, px - qx, py - qy, 0, -h0, pw, e, c); this.v(o + 7, x - nx, y - ny, 0, -h, w, e, c); this.v(o + 14, x + nx, y + ny, 0, h, w, e, c); this.v(o + 21, px + qx, py + qy, 0, h0, pw, e, c); } px = x; py = y; qx = nx; qy = ny; pw = w; void first;
    }
  }
  disc(x: number, y: number, r: number, c: number, e = 0, sy = 1) { if (this.n >= this.cap || r <= 0) return; const h = r + 1 / this.px, o = this.n++ * 28; this.v(o, x - h, y - h * sy, -h, -h, r, e, c); this.v(o + 7, x + h, y - h * sy, h, -h, r, e, c); this.v(o + 14, x + h, y + h * sy, h, h, r, e, c); this.v(o + 21, x - h, y + h * sy, -h, h, r, e, c); }
  // ---------------------------------------------------------------- flood_splash.py
  /** a drop, drawn out along the way it flies */
  bead(x: number, y: number, r: number, vx: number, vy: number, lw = 2) { const s = Math.hypot(vx, vy), L = Math.min(2.1, 1 + s / 640), a = s > 1 ? Math.atan2(vy, vx) : 0, c = Math.cos(a), q = Math.sin(a), P: number[] = [], W: number[] = []; for (const [u, w] of BEAD) { const k = u < 0 ? u * L : u; P.push(x + k * r * c, y + k * r * q); W.push(w * r + lw * .5); } this.line(P, W, FOAM, lw); }
  /** a splash: fingers of water shoot up out of one base, fan out and drop back; beads fly on from the tips. u: seconds since it hit */
  crown(x: number, y: number, w: number, h: number, u: number, seed: number, lean = 0, nd = 9, dur = .72, z = 1, part = 3) {
    if (u < 0 || u > dur + .55) return; const r = rng(seed * 131 + 17), n = w > 60 ? 5 + Math.floor(r() * 2) : w < 40 ? 3 : 3 + Math.floor(r() * 2), q = 1 - (1 - Math.min(1, u / .15)) ** 2, f = u < dur ? q * (1 - Math.max(0, (u - .20) / (dur - .20)) ** 1.8) : 0, S: number[] = [], T: number[] = [], sg = n > 4 ? .145 : n > 3 ? .20 : .25, R = Math.PI / 180;
    for (let j = 0; j < n; j++) S.push((-1 + 2 * (j + .5) / n) * .92 + .14 * r() - .07); for (let j = 0; j < n; j++) T.push(h * (1.02 - .42 * Math.abs(S[j])) * (.72 + .40 * r()));
    if (f > .04 && part & 1) { const m = w > 60 ? 44 : 28, wide = 1 + .25 * Math.min(1, u / .3), out = (k: number, ks: number, U: number[], L: number[]) => { for (let i = 0; i <= m; i++) { const s = -1 + 2 * i / m, e = Math.max(0, 1 - s * s) ** .35; let H = h * .13 * e; for (let j = 0; j < n; j++) H += T[j] * Math.exp(-(((s - S[j]) / sg) ** 2)); H *= f * k * e ** .3; const b = x + s * w * .5 * ks * wide; U.push(b + H * Math.tan((lean + 34 * s) * R), y - H); L.push(b, y + Math.sqrt(Math.max(0, 1 - s * s)) * w * .085); } }, U: number[] = [], L: number[] = [], U2: number[] = [], L2: number[] = []; out(1, 1, U, L); out(w > 60 ? .62 : .54, .94, U2, L2); this.fill(U, L, FOAM); this.fill(U2, L2, SHADE); this.outline(U, L, 1.2 * z); }
    if (part & 2) for (let i = 0; i < nd; i++) { const t0 = .03 + .12 * r(), v = u - t0, s = 2 * r() - 1, a = (lean * 1.1 + 44 * s + 16 * r() - 8) * R, V = Math.sqrt(3000 * h) * (.72 + .44 * r()), vx = Math.sin(a) * V * .75, vy = -Math.cos(a) * V, rr = (2.6 + 3.8 * r()) * z * (h > 44 ? 1 : .72); if (v <= 0) continue; const X = x + s * w * .30 + vx * v, Y = y - h * .12 + vy * v + 750 * v * v; if (Y < y + 6) this.bead(X, Y, rr * (1 - .25 * Math.min(1, v / .9)), vx, vy + 1500 * v, 2 * z); }
  }
  /** the ink line round what lies between two runs of points */
  outline(U: number[], L: number[], hw: number) { const P = U.slice(); for (let i = L.length - 2; i >= 0; i -= 2) P.push(L[i], L[i + 1]); this.line(P, hw, INKW, 0, true); }
  /** foam where water rubs along something: round lobes on both edges that run to the left */
  band(x0: number, x1: number, line: (x: number) => number, top: (x: number) => number, under: (x: number) => number, t: number, v = 150, lam = 30, seed = 1, lw = 2.4, step = 5) {
    const n = Math.max(2, Math.ceil((x1 - x0) / step)), U: number[] = [], L: number[] = [], M_: number[] = []; for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0) * i / n, e = Math.max(0, Math.min(1, (x - x0) / 26, (x1 - x) / 14)) ** .6, p = (x + v * t) / lam, a = lobe(p) * (.55 + .65 * rnd(Math.floor(p), seed)), p2 = (x + v * t) / (lam * 1.25) + .4, b = lobe(p2) * (.5 + .7 * rnd(Math.floor(p2), seed + 9)), y = line(x), T = top(x), hi = y - e * (T * (.72 + .28 * a) + 4.5 * a), lo = y + e * under(x) * (.45 + .75 * b); U.push(x, hi); L.push(x, lo); M_.push(x, Math.min(lo, Math.max(hi, y - e * T * .10 + e * under(x) * .05 + 1.5 * a))); } this.fill(U, L, FOAM); this.fill(M_, L, SHADE); this.outline(U, L, lw / 2);
  }
  /** a streak of foam lying on the water: smooth on top, a few round bites underneath */
  patch(x: number, y: number, w: number, h: number, seed: number, lw = 1.8) { if (w < 9) return; const n = Math.max(3, Math.floor(w / 21)), U: number[] = [], L: number[] = [], M_: number[] = []; for (let i = 0; i <= 20; i++) { const s = -1 + i / 10, e = Math.max(0, 1 - s * s) ** .62, p = (s + 1) / 2 * n, b = lobe(p) * (.55 + .6 * rnd(Math.floor(p), seed + 3)), a = y - e * h * .30, c = y + e * h * (.10 + .40 * b); U.push(x + s * w / 2, a); L.push(x + s * w / 2, c); M_.push(x + s * w / 2, Math.min(c, a + h * .42)); } this.fill(U, L, FOAM); this.fill(M_, L, SHADE); this.outline(U, L, lw / 2); }
  /** a ring running out on the water; k: how much of it is left */
  ring(x: number, y: number, r: number, k: number, lw = 2.2) { if (k <= 0) return; const P: number[] = []; for (let i = 0; i < 18; i++) P.push(x + Math.cos(TW * i / 18) * r, y + Math.sin(TW * i / 18) * r * .32); this.line(P, (lw * k + 2.2) / 2, alpha(FOAM, k * 1.6), 1.1, true); }
  // ---------------------------------------------------------------- bolts (floodfilm.py): dark line, dark side, flat body, light heart
  bolt(P: Pt[], br: [Pt[], number][], w: number, lw = 2.4) { const R: [Pt[], number, number][] = [[P, w, w * .10], ...br.map(([q, k]) => [q, w * k, .6] as [Pt[], number, number])]; for (const [q, a, b] of R) this.rib(q, a + lw * 2, b + lw * 2, 1, 0, BINK); for (const [q, a, b] of R) this.rib(q, a, b, 1, 0, BSIDE); for (const [q, a, b] of R) this.rib(q, a, b, .70, a * .15, BBODY); for (const [q, a, b] of R) this.rib(q, a, b, .24, a * .22, BHEART); }
  /** a sharp-cornered strip along a zigzag that thins toward its end */
  private rib(P: Pt[], w0: number, w1: number, k: number, sh: number, c: number) { const n = P.length, pad = 1 / this.px; let q: number[] | null = null; for (let i = 0; i < n; i++) { let mx = 0, my = 0, m = 0; for (const [a, b] of [[i - 1, i], [i, i + 1]]) if (a >= 0 && b < n) { const X = P[b][0] - P[a][0], Y = P[b][1] - P[a][1], l = Math.hypot(X, Y) || 1; mx -= Y / l; my += X / l; m++; } mx /= m; my /= m; const l = Math.hypot(mx, my) || 1, g = Math.min(1.9, 1 / Math.max(.35, l)); mx /= l; my /= l; const w = (w0 + (w1 - w0) * i / (n - 1)) * k / 2, h = (w + pad) * g, x = P[i][0] - sh, y = P[i][1] - sh * .6, r = [x + mx * h, y + my * h, x - mx * h, y - my * h, w]; if (q && this.n < this.cap) { const o = this.n++ * 28, a = q[4] + pad, b = w + pad; this.v(o, q[0], q[1], 0, a, q[4], 0, c); this.v(o + 7, r[0], r[1], 0, b, w, 0, c); this.v(o + 14, r[2], r[3], 0, -b, w, 0, c); this.v(o + 21, q[2], q[3], 0, -a, q[4], 0, c); } q = r; } }
}
const BEAD = [[-1.6, .02], [-1.15, .30], [-.7, .70], [-.2, .95], [.25, .97], [.65, .76], [.92, .38], [1, .05]], BINK = rgb('#0a1236'), BSIDE = rgb('#7f9ff5'), BBODY = rgb('#e6efff'), BHEART = rgb('#ffffff');
const lobe = (p: number) => { p -= Math.floor(p); return Math.sqrt(Math.max(0, 1 - (2 * p - 1) ** 2)); }, rnd = (i: number, s: number) => { let h = Math.imul(i * 7919 + s * 104729 + 12345, 0x5bd1e995); h ^= h >>> 15; h = Math.imul(h, 0x27d4eb2d); h ^= h >>> 13; return (h >>> 0) / 4294967296; };
/** a zigzag from p to q */
export function zz(r: () => number, p: Pt, q: Pt, amp: number, n: number): Pt[] { const dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, P: Pt[] = [p]; let s = r() < .5 ? -1 : 1; for (let i = 1; i < n; i++) { const u = (i + .52 * r() - .26) / n, k = amp * s * (.35 + .65 * r()); P.push([p[0] + dx * u - dy / l * k, p[1] + dy * u + dx / l * k]); s = -s; } P.push(q); return P; }
rehearse(() => new Gain(src(''))); rehearse(() => new Rain(false)); rehearse(() => new Paint(1));
