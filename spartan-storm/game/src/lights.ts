/** Firelight that breathes: up to twelve fires, each a soft round of light on whatever lies near it. The pictures hold the mean of it, this only adds and takes the rest. */
import { UniformGroup } from 'pixi.js';
export const LIGHTS = `uniform vec4 uL[12]; uniform vec4 uC;
vec3 lit(vec3 c,vec2 p){ float g=0.,h=0.; for(int i=0;i<12;i++){ vec4 l=uL[i]; if(l.z<1.) break; float t=max(0.,1.-distance(p,l.xy)/l.z); if(t>0.){ t=pow(t,1.6)*(.55+.45*l.z/300.); g+=t*l.w; h+=t*.5; } } return c*(1.+g*uC.rgb)/(1.+h*uC.rgb); }`;
/** one set for everything that is lit; w of a light is how strong it is now, .5 is its mean */
export class Fires {
  group = new UniformGroup({ uL: { value: new Float32Array(48), type: 'vec4<f32>', size: 12 }, uC: { value: new Float32Array([84 / 95, 50 / 95, 16 / 95, 1]), type: 'vec4<f32>' } }); n = 0;
  set(L: number[][]) { const v = (this.group.uniforms as any).uL as Float32Array; v.fill(0); L.slice(0, 12).forEach(([x, y, k], i) => v.set([x, y, 300 * k, .5], i * 4)); this.n = Math.min(12, L.length); }
  update(t: number) { const v = (this.group.uniforms as any).uL as Float32Array; for (let j = 0; j < this.n; j++) v[j * 4 + 3] = flick(t, j); this.group.update(); }
}
const TW = Math.PI * 2; export const flick = (t: number, j: number) => .50 + .24 * Math.sin(TW * (t * 1.5 + j * .31)) + .13 * Math.sin(TW * (t * 4 + j * .7)) + .08 * Math.sin(TW * (t * 6.5 + j * .17));
