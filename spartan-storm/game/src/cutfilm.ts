/** A film with holes: an ordinary H.264 video whose upper half is the picture and whose lower half says how solid it is. It is laid over the living game as one flat picture.
 *  It is played by reel.ts; only a browser without its own decoder for games gets a <video> (its file straight from the server: Stake's page rules allow nothing else). */
import { Geometry, Mesh, Shader, TextureSource, UniformGroup } from 'pixi.js';
import { glsl, rehearse } from './prog';
import { renderer, src, urlOf } from './files'; import { canReel, Reel } from './reel';
const VS = `#version 300 es
in vec2 aPosition; in vec2 aUV; uniform mat3 uProjectionMatrix; uniform mat3 uWorldTransformMatrix; uniform mat3 uTransformMatrix; uniform vec4 uColor; uniform vec4 uWorldColorAlpha; out vec2 vUV; out vec4 vT;
void main(){ mat3 m=uProjectionMatrix*uWorldTransformMatrix*uTransformMatrix; gl_Position=vec4((m*vec3(aPosition,1.0)).xy,0.0,1.0); vUV=aUV; vT=uColor*uWorldColorAlpha; }`;
const FS = `#version 300 es
precision highp float; in vec2 vUV; in vec4 vT; uniform sampler2D uTex; uniform vec4 uFlat; out vec4 finalColor;
void main(){ float v=clamp(vUV.y,.001,.999)*.5; vec3 c=texture(uTex,vec2(vUV.x,v)).rgb; float a=clamp((texture(uTex,vec2(vUV.x,.5+v)).g-.03)/.94,0.,1.);
  if(uFlat.a>0.){ a=smoothstep(.40,.60,a); c=uFlat.rgb; } finalColor=vec4(c*a,a)*vT; }`;
class Frames extends TextureSource { uploadMethodId = 'video'; isValid = true; }
const BLOBS = new Map<string, Promise<Blob>>();
/** fetched, not unpacked */
export function fetchFilm(path: string): Promise<Blob> {
  let p = BLOBS.get(path); if (!p) { p = (async () => { for (let n = 0; ; n++) try { const r = await fetch(urlOf(path)); if (!r.ok) throw new Error(path + ' ' + r.status); return new Blob([await r.arrayBuffer()], { type: 'video/mp4' }); } catch (e) { if (n > 2) throw e; await new Promise(q => setTimeout(q, 400 * (n + 1) ** 2)); } })(); BLOBS.set(path, p); p.catch(() => BLOBS.delete(path)); } return p;
}
/** one player for every film: a phone lets it run by itself once it has been touched together with the page */
let V: HTMLVideoElement | null = null; const player = () => { if (!V) { V = document.createElement('video'); V.muted = V.defaultMuted = true; V.playsInline = true; V.setAttribute('playsinline', ''); V.setAttribute('muted', ''); V.preload = 'auto'; (V as any).disableRemotePlayback = true; V.disablePictureInPicture = true; } return V; };
{ const bless = () => { if (canReel()) { window.removeEventListener('pointerup', bless, true); window.removeEventListener('keydown', bless, true); return; } const v = player(); if (!v.src) { try { v.load(); } catch { /* it asks again later */ } } window.removeEventListener('pointerup', bless, true); window.removeEventListener('keydown', bless, true); }; window.addEventListener('pointerup', bless, true); window.addEventListener('keydown', bless, true); }
const P_CUTFILM = glsl(VS, FS, 'cutfilm');
export class CutFilm extends Mesh<Geometry, Shader> {
  /** the second of the film that can be seen */ shown = -1; /** a picture has been seen since the start */ live = false; dead = false; private url = ''; private tex?: Frames; private at = -1; private fresh = false; private ask = 0; private seek_: Promise<void> | null = null; private want = -1; private u: any; private turn = 0; private reel: Reel | null = null; private pos = 0;
  constructor(public w: number, public h: number, /** tests: the clock is moved by hand */ private step = false) {
    const ug = new UniformGroup({ uFlat: { value: new Float32Array(4), type: 'vec4<f32>' as const } });
    super({ geometry: new Geometry({ attributes: { aPosition: new Float32Array([0, 0, w, 0, w, h, 0, h]), aUV: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]) }, indexBuffer: new Uint16Array([0, 1, 2, 0, 2, 3]) }) as any, shader: Shader.from({ gl: P_CUTFILM, resources: { uTex: src(''), cut: ug } }) as any });
    this.u = (ug as any).uniforms; this.eventMode = 'none'; this.cullable = false; this.visible = false;
  }
  /** both of them in one colour, or as they are */
  flat(c: number[] | null) { this.u.uFlat.set(c ? [...c, 1] : [0, 0, 0, 0]); }
  /** the film is there and its first picture is unpacked. Throws when it cannot be played here */
  async load(path: string) {
    this.unload(); const turn = this.turn, b = await fetchFilm(path), gone = () => { if (turn !== this.turn) throw new Error('film not wanted any more'); }; gone(); this.dead = false;
    if (canReel()) { let r: Reel | null = null; try { const a = await b.arrayBuffer(); gone(); r = await Reel.make(a); gone(); await r.ready(); gone(); r.show(0); const t = this.tex = new Frames({ resource: r.now, width: r.w, height: r.h, alphaMode: 'no-premultiply-alpha', scaleMode: 'linear', label: path } as any); t.autoGarbageCollect = false; renderer()?.texture.initSource(t as any); (this.shader!.resources as any).uTex = t; this.reel = r; this.pos = 0; this.live = this.step; return; } catch (e) { r?.close(); gone(); (this.shader!.resources as any).uTex = src(''); this.tex?.destroy(); this.tex = undefined; console.warn('no own player', e); } }
    const v = player(); this.url = urlOf(path);
    await new Promise<void>((ok, no) => { const t = setTimeout(() => no(new Error('film: too slow')), 8000), off = () => { clearTimeout(t); v.onloadeddata = v.onerror = null; }; v.onloadeddata = () => { off(); ok(); }; v.onerror = () => { off(); no(new Error('film: ' + (v.error?.message || 'cannot be played'))); }; v.src = this.url; v.load(); });
    if (turn !== this.turn) throw new Error('film not wanted any more'); v.playbackRate = 1; this.tex = new Frames({ resource: v, width: v.videoWidth, height: v.videoHeight, alphaMode: 'no-premultiply-alpha', scaleMode: 'linear', label: path } as any); this.tex.autoGarbageCollect = false; (this.shader!.resources as any).uTex = this.tex;
    if (this.step) { this.live = true; return; }
    // it runs for a moment, unseen: so the player is warm, and it shows now whether it may run at all. Then it waits on its first picture, which is already on the graphics card
    await v.play(); await this.next(1500); v.pause(); if (turn !== this.turn) throw new Error('film not wanted any more'); this.listen(); this.at = -1; await new Promise<void>((ok, no) => { const t0 = performance.now(), look = () => { if (turn !== this.turn) no(new Error('film not wanted any more')); else if (!v.seeking && v.currentTime < .001 && (this.at === 0 || !v.requestVideoFrameCallback || performance.now() - t0 > 600)) ok(); else if (performance.now() - t0 > 3000) no(new Error('film: does not go back')); else setTimeout(look, 15); }; v.currentTime = 0; setTimeout(look, 15); }); this.tex.update(); this.fresh = false;
  }
  /** the next picture that comes out of the player */
  private next(ms: number) { return new Promise<void>((ok, no) => { const v = player(), t = setTimeout(() => no(new Error('film: no picture')), ms), go = () => { clearTimeout(t); ok(); }; if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(go); else { const t0 = performance.now(), look = () => v.currentTime > 0 || performance.now() - t0 > ms ? go() : setTimeout(look, 15); look(); } }); }
  private listen() { const v = player(); if (!v.requestVideoFrameCallback) return; const turn = this.turn, on = (_: number, m: VideoFrameCallbackMetadata) => { if (turn !== this.turn) return; this.at = m.mediaTime; this.fresh = true; v.requestVideoFrameCallback(on); }; this.ask = v.requestVideoFrameCallback(on); }
  /** from its first picture, which is there at once */
  start() { if (this.reel) { if (this.pos > 0) { void this.again(); return; } this.live = true; this.shown = 0; return; } const v = player(); this.live = !!this.tex; this.shown = 0; this.at = 0; this.fresh = false; if (this.step) return; if (v.currentTime > .001) v.currentTime = 0; v.play().catch(() => { this.dead = true; }); }
  /** where the film is now, in seconds */
  get time() { return this.reel ? this.pos : player().currentTime; }
  /** our own player goes by the game's clock: dt seconds on. It waits when the next picture is not unpacked yet */
  get own() { return !!this.reel; }
  run(dt: number) { const r = this.reel; if (!r || this.step) return; const want = this.pos + dt, lim = r.out ? r.end : r.reach + 1 / 24; this.pos = Math.min(want, Math.max(this.pos, lim)); if (r.dead) this.dead = true; this.pull(); }
  /** the same film once more */
  private async again() { const r = this.reel!; this.live = false; this.pos = 0; await r.seek(0); if (r === this.reel && this.tex) { this.tex.resource = r.now; this.tex.update(); this.shown = 0; this.live = true; } }
  /** straight to second t */
  async jump(t: number) { const r = this.reel; if (!r) { player().currentTime = t; return; } if (this.step) return; await r.seek(t); if (r === this.reel && this.tex) { this.pos = t; this.tex.resource = r.now; this.tex.update(); this.shown = t; } }
  /** something outside stopped it (a phone call, the page was put to sleep): on again */
  private poked = 0; poke() { if (this.reel) return; const v = player(), t = performance.now(); if (this.step || !this.url || !v.paused || v.ended || document.hidden || t - this.poked < 300) return; this.poked = t; v.play().catch(() => { this.dead = true; }); }
  get over() { return !this.step && (this.reel ? this.reel.out && this.pos >= this.reel.end - 1e-3 : player().ended); }
  set speed(r: number) { if (this.reel) return; const v = player(), q = Math.min(8, r); if (!this.step && v.playbackRate !== q) v.playbackRate = q; }
  /** a new picture out of the player goes onto the graphics card. true: there was one */
  pull(): boolean {
    if (this.step || !this.tex) return false; if (this.reel) { if (!this.live || !this.reel.show(this.pos)) return false; this.tex.resource = this.reel.now; this.tex.update(); this.shown = this.reel.now!.timestamp / 1e6; return true; } const v = player(); if (!v.requestVideoFrameCallback) { if (v.currentTime !== this.at && v.readyState >= 2) { this.at = v.currentTime; this.fresh = true; } }
    if (!this.fresh) return false; this.fresh = false; this.shown = this.at; this.live = true; this.tex.update(); return true;
  }
  /** tests: the picture at this second */
  goTo(t: number, onto: () => void) { if (!this.step || !this.tex) return; if (this.reel) { const r = this.reel; if (Math.abs(t - this.want) < 1e-4) return; this.want = t; this.seek_ = r.seek(t).then(() => { if (r !== this.reel || !this.tex || !r.now) return; this.shown = r.now.timestamp / 1e6; this.tex.resource = r.now; this.tex.update(); onto(); }); return; } const v = player(), q = Math.min(v.duration - .001, t + .002); if (Math.abs(q - this.want) < 1e-4) return; this.want = q; this.seek_ = new Promise(ok => { v.onseeked = () => { v.onseeked = null; const go = () => { this.shown = t; this.tex?.update(); onto(); ok(); }; if (v.requestVideoFrameCallback) { let d = false; const one = () => { if (!d) { d = true; go(); } }; v.requestVideoFrameCallback(one); setTimeout(one, 60); } else go(); }; v.currentTime = q; }); }
  settle() { const p = this.seek_; this.seek_ = null; return p; }
  unload() { this.turn++; this.visible = false; this.live = false; this.want = -1; if (this.reel) { this.reel.close(); this.reel = null; } const v = V; if (v && this.url) { if (this.ask && v.cancelVideoFrameCallback) v.cancelVideoFrameCallback(this.ask); v.pause(); v.removeAttribute('src'); v.load(); } this.url = ''; (this.shader!.resources as any).uTex = src(''); this.tex?.destroy(); this.tex = undefined; }
}
rehearse(() => new CutFilm(4, 4));
