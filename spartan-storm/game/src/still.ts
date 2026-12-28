/** Everything that stands still (walls, sand, the board's plate and frame, the name) is painted once into one picture as big as the screen. A frame then costs one flat picture instead of six layers. */
import { Fires, LIGHTS } from './lights';
import { glsl, rehearse } from './prog';
import { Buffer, BufferUsage, type Container, Geometry, Mesh, type Renderer, RenderTexture, Shader, State, Texture, UniformGroup } from 'pixi.js';
const VS = `#version 300 es
in vec2 aPosition; in vec2 aUV; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix; out vec2 vUV;
void main(){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; gl_Position=vec4((m*vec3(aPosition,1.0)).xy,0.0,1.0); vUV=aUV; }`, FS = `#version 300 es
precision mediump float; in vec2 vUV; uniform sampler2D uTex; out vec4 finalColor; void main(){ finalColor=texture(uTex,vUV); }`, FSL = FS.replace('mediump', 'highp').replace('void main(){ finalColor=texture(uTex,vUV); }', LIGHTS + ' uniform vec4 uMap; uniform vec2 uSize; void main(){ vec4 c=texture(uTex,vUV); finalColor=vec4(lit(c.rgb,(vUV*uSize-uMap.xy)*uMap.z),c.a); }');
const P_FLAT = glsl(VS, FS, 'flat');
const P_FLATLIT = glsl(VS, FSL, 'flatlit');
class Flat extends Mesh<Geometry, Shader> {
  private d: Float32Array; private b: Buffer;
  constructor(solid: boolean, tex: RenderTexture) { const d = new Float32Array(16), b = new Buffer({ data: d, usage: BufferUsage.VERTEX | BufferUsage.COPY_DST }); super({ geometry: new Geometry({ attributes: { aPosition: { buffer: b, format: 'float32x2', stride: 16, offset: 0 }, aUV: { buffer: b, format: 'float32x2', stride: 16, offset: 8 } }, indexBuffer: new Uint16Array([0, 1, 2, 0, 2, 3]) }) as any, shader: Shader.from({ gl: P_FLAT, resources: { uTex: tex.source } }) as any }); this.d = d; this.b = b; if (solid) { const s = State.for2d(); s.blend = false; this.state = s; } this.eventMode = 'none'; this.cullable = false; }
  /** in the light of fires, or plain (null) */
  light(f: Fires | null, tex: RenderTexture, map?: UniformGroup) { const old = this.shader; this.shader = (f ? Shader.from({ gl: P_FLATLIT, resources: { uTex: tex.source, fires: f.group, map: map! } }) : Shader.from({ gl: P_FLAT, resources: { uTex: tex.source } })) as any; old?.destroy(); /* it would hold on to the picture */ }
  put(W: number, H: number, y0: number, y1: number, tex: RenderTexture) { const R = this.shader!.resources as any; if (R.uTex !== tex.source) R.uTex = tex.source; this.d.set([0, y0, 0, y0 / H, W, y0, 1, y0 / H, W, y1, 1, y1 / H, 0, y1, 0, y1 / H]); this.b.update(); this.visible = y1 > y0 + .5; }
}
export class Still {
  /** the part with sky behind it, and the rest, which hides everything and needs no mixing */ top: Flat; low: Flat; rt: RenderTexture;
  constructor(private r: Renderer) { this.rt = RenderTexture.create({ width: 4, height: 4, resolution: 1 }); this.top = new Flat(false, this.rt); this.low = new Flat(true, this.rt); }
  private map = new UniformGroup({ uMap: { value: new Float32Array(4), type: 'vec4<f32>' }, uSize: { value: new Float32Array(2), type: 'vec2<f32>' } });
  /** fires that light it, and how the arena lies on the screen */
  light(f: Fires | null, A?: { x: number; y: number; s: number }) { if (A) { (this.map.uniforms as any).uMap.set([A.x, A.y, 1 / A.s, 0]); (this.map.uniforms as any).uSize.set([this.rt.width, this.rt.height]); this.map.update(); } this.top.light(f, this.rt, this.map); this.low.light(f, this.rt, this.map); }
  /** others who show the picture: they are told when it is a new one */ lent: ((t: RenderTexture) => void)[] = [];
  /** paints it anew. line: how far down the sky can be seen, in points of the screen */
  bake(what: Container, W: number, H: number, res: number, line: number) { const w = Math.max(2, Math.ceil(W)), h = Math.max(2, Math.ceil(H)), y = Math.max(0, Math.min(h, line)), old = this.rt; if (old.width !== w || old.height !== h || old.source.resolution !== res) { this.rt = RenderTexture.create({ width: w, height: h, resolution: res, antialias: false }); this.rt.source.autoGarbageCollect = false; } this.top.put(w, h, 0, y, this.rt); this.low.put(w, h, y, h, this.rt); if (old !== this.rt) { for (const f of this.lent) f(this.rt); old.destroy(true); } this.r.render({ container: what, target: this.rt, clear: true, clearColor: [0, 0, 0, 0] } as any); }
  /** paints one more thing over it (the crowd's next picture, when the arena moves only now and then) */
  over(what: Container) { this.r.render({ container: what, target: this.rt, clear: false } as any); }
}
for (const solid of [true, false]) rehearse(() => { const f = new Flat(solid, { source: Texture.EMPTY.source } as RenderTexture); f.light(new Fires(), { source: Texture.EMPTY.source } as RenderTexture, new UniformGroup({ uMap: { value: new Float32Array(4), type: 'vec4<f32>' }, uSize: { value: new Float32Array(2), type: 'vec2<f32>' } })); return f; });
for (const solid of [true, false]) rehearse(() => new Flat(solid, { source: Texture.EMPTY.source } as RenderTexture));
