/** MAX WIN, THE STORM (blender/bigwins.py Storm, his pick number 4): night rolls in over the arena from all sides, both leap, a white bolt goes through their crossed swords, and a bronze tablet on steps comes up out of the sand.
 *  Everything on the night's side is a film (tools/storm_film.py): wide, or upright for phones. What the night rolls over is the game itself: the edge of the clouds is worked out here. big.ts leads. */
import { Mesh, MeshGeometry, Shader, UniformGroup } from 'pixi.js';
import { glsl, rehearse } from './prog';
import { CutFilm } from './cutfilm'; import { canReel } from './reel'; import { MAN, src, TIER } from './files'; import type { Place } from './layout'; import { clamp } from './clock';
/** seconds of the film: the night begins and has closed; the tablet stands; the bolt has struck the words into it; the film ends */ export const R0 = .10, R1 = 1.50, UPRIGHT = 4.25, NAME = 5.5, END = 10.9;
/** what is heard, by the second of the film */ const CUES: [number, string][] = [[.15, 'thunder_far'], [1.74, 'leap'], [2.29, 'clash'], [2.30, 'thunder'], [2.94, 'fall'], [3.25, 'gate_open'], [4.25, 'board'], [5.17, 'thunder'], [5.20, 'total'], [5.30, 'cheers'], [7.50, 'thunder'], [9.75, 'thunder']];
const VS = `#version 300 es
in vec2 aPosition; in vec2 aUV; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix; uniform vec4 uColor; uniform vec4 uWorldColorAlpha; out vec2 vUV; out vec2 vP; out float vA;
void main(){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; gl_Position=vec4((m*vec3(aPosition,1.0)).xy,0.0,1.0); vUV=aUV; vP=(uWorldTransformMatrix*uTransformMatrix*vec3(aPosition,1.0)).xy; vA=uColor.a*uWorldColorAlpha.a; }`, FS = `#version 300 es
precision highp float; in vec2 vUV; in vec2 vP; in float vA; uniform sampler2D uTex; uniform vec4 uB[24]; uniform vec4 uR; uniform vec4 uM; out vec4 finalColor;
float hole(vec2 p,float rho){ if(rho<.015) return 0.; vec2 q=(p-vec2(960.,620.))/vec2(1180.,1050.); float d=(length(q)-rho)*1100.; float a=atan(q.y,q.x); int k=int(floor(a/6.2831853*24.+48.));
  for(int j=-3;j<=3;j++){ vec4 b=uB[(k+j)%24]; float e=b.x+.10*sin(uR.z*1.7+b.x*3.); vec2 c=vec2(960.,620.)+vec2(cos(e)*1180.,sin(e)*1050.)*rho*(1.+b.z); d=min(d,length(p-c)-1180.*b.y*max(rho,.16)); } return smoothstep(3.,-3.,d); }
void main(){ float m=1.; if(uR.w>0.){ vec2 p=(vP-uM.xy)*uM.z+vec2(960.,620.); float A=1.-hole(p,uR.x), B=1.-hole(p,uR.y); m=A+.52*B*(1.-A); } finalColor=vec4(texture(uTex,vUV).rgb,1.)*(m*vA); }`;
const P_STORM = glsl(VS, FS, 'storm');
export class Storm extends CutFilm {
  /** the second it is at */ w = 0; ok = false; private name_ = ''; private getting: Promise<void> | null = null; private uf: any; private ug: any; private cue = 0; private slow = 0; private lost = -1; /** it broke off before the words were there */ failed = false; private moving = false; private fw = 1600; private fh = 900;
  constructor(readonly test: boolean) {
    super(1, 1, test); const ug = new UniformGroup({ uB: { value: new Float32Array(96), type: 'vec4<f32>' as const, size: 24 }, uR: { value: new Float32Array(4), type: 'vec4<f32>' as const }, uM: { value: new Float32Array(4), type: 'vec4<f32>' as const } }); this.uf = (ug as any).uniforms; this.ug = ug;
    const old = this.shader; (this as any as Mesh).shader = Shader.from({ gl: P_STORM, resources: { uTex: src(''), storm: ug } }) as any; old?.destroy(); void MeshGeometry;
  }
  /** upright phones have their own picture */ static movie(pl: Place) { const f = pl.kind === 'port' ? 'sd/storm_p.mp4' : TIER + '/storm.mp4'; return f in MAN.files ? f : ''; }
  /** fetched and its first picture unpacked. It stays quiet when that cannot be done */
  prepare(pl: Place): Promise<void> {
    const f = Storm.movie(pl); if (!f || !canReel() /* the one <video> of old browsers belongs to the fights */ || (this.ok && this.name_ === f)) return Promise.resolve(); if (this.getting && this.name_ === f) return this.getting; this.name_ = f; this.ok = false;
    const E = MAN.json[TIER].steps?.front as number[][] | undefined; if (E) E.forEach((b, i) => this.uf.uB.set([b[0], b[1], b[2], 0], i * 4)); return this.getting = this.load(f).then(() => { if (this.name_ === f) this.ok = true; }, e => { if (this.name_ === f) { this.name_ = ''; console.warn('no storm', e); } }).finally(() => { this.getting = null; });
  }
  release() { this.ok = false; this.name_ = ''; this.visible = false; this.unload(); }
  /** over the whole window: nothing of the tablet may be cut off, what is too much of sky and sand is */
  place(pl: Place) { const p = pl.kind === 'port', [w, h] = p ? [1240, 2680] : [1920, 1080], k = Math.max(pl.W / w, pl.H / h), y = pl.H - h * k, at = p ? .55 : .22 /* the tips of the swords stay in the picture on a long phone */; this.scale.set(w * k, h * k); this.position.set((pl.W - w * k) / 2, y * at); const z = Math.max(pl.W / 1920, pl.H / 1080); this.uf.uM.set([pl.W / 2, p ? this.position.y + (960 + 620) * k : pl.H * 620 / 1080, 1 / z, 0]); }
  begin() { this.w = 0; this.cue = 0; this.slow = 0; this.lost = -1; this.failed = false; this.moving = false; this.alpha = 1; this.visible = true; this.start(); this.edge(); }
  private edge() { const u = (this.w - R0) / (R1 - R0), r = (lead: number) => 1.30 * (1 - clamp(u + (u > 0 ? lead : 0))) ** .85; this.uf.uR.set([r(0), r(.13), this.w, this.w < R1 ? 1 : 0]); this.ug.update(); }
  /** a press: straight to the moment before the words */
  async skip() { if (this.moving || this.w >= UPRIGHT) return; this.moving = true; await this.jump(UPRIGHT); this.w = UPRIGHT; this.moving = false; this.edge(); }
  /** dt seconds on (real ones); play: a sound. true: the film is over */
  run_(dt: number, play: (n: string) => void): boolean {
    if (!this.moving) {
      if (this.test) this.w += dt; else { if (!this.over) this.run(dt); const t = this.time; if (this.over) this.w = Math.max(this.w, t) + dt; else { this.slow = t === this.lost ? this.slow + dt : 0; this.lost = t; if (this.slow > 1.5 || this.dead) { console.warn('the storm stopped at', t); if (this.w < NAME) this.failed = true; else this.w = END; } else this.w = Math.max(this.w, t); } }
      if (this.test) this.goTo(Math.min(END - .05, this.w), () => { });
    }
    while (this.cue < CUES.length && CUES[this.cue][0] <= this.w) { const [t, n] = CUES[this.cue++]; if (this.w - t < .5) play(n); } this.edge(); return this.w >= END;
  }
}
rehearse(() => new Storm(true));
