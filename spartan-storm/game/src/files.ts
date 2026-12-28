/** Fetching and unpacking pictures. Every file is asked for up to four times; progress counts bytes, not files. */
import { TextureSource, Texture, Rectangle, type Renderer } from 'pixi.js';
import M from './manifest.json';

export const MAN = M as unknown as { files: Record<string, number>; json: Record<string, any> };
const inline = (globalThis as any).__A as Record<string, string> | undefined;          // the one-file version carries everything inside itself
export const PHONE = (() => {
  const q = new URLSearchParams(location.search).get('mobile'); if (q === '1' || q === '0') return q === '1';
  const ua = navigator.userAgent || '', touch = (navigator.maxTouchPoints || 0) > 1; if (/iP(hone|od|ad)|CriOS|FxiOS|EdgiOS/.test(ua) || (/Macintosh/.test(ua) && touch)) return true;
  const small = Math.min(screen.width || 9999, screen.height || 9999) <= 820, coarse = !!(typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches); return touch && (/Android|Mobi|Tablet|Silk|Kindle/i.test(ua) || (small && coarse));
})();
/** hd: a computer. sd: phones and small windows, about half the memory */
export const TIER: 'hd' | 'sd' = (() => { const one = (globalThis as any).__TIER; if (one === 'hd' || one === 'sd') return one; const q = new URLSearchParams(location.search).get('tier'); if (q === 'hd' || q === 'sd') return MAN.json[q] ? q : 'hd'; if (!MAN.json.hd) return 'sd'; if (!MAN.json.sd) return 'hd'; return PHONE || Math.max(innerWidth, innerHeight) * (devicePixelRatio || 1) < 1100 ? 'sd' : 'hd'; })();

const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
function fromInline(path: string) { const s = atob(inline![path]), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return new Blob([a], { type: path.endsWith('webp') ? 'image/webp' : 'application/octet-stream' }); }
const URLS = new Map<string, string>();
/** the address of a picture for an ordinary page element */
export function urlOf(path: string) { if (!inline?.[path]) return './a/' + path; let u = URLS.get(path); if (!u) { u = URL.createObjectURL(fromInline(path)); URLS.set(path, u); } return u; }
export async function blobOf(path: string, on?: (bytes: number) => void): Promise<Blob> {
  if (inline?.[path]) { const b = fromInline(path); on?.(b.size); return b; }
  let err: unknown; for (let n = 0; n < 4; n++) {
    let got = 0; try {
      const r = await fetch('./a/' + path); if (!r.ok) throw new Error(path + ' ' + r.status);
      if (!r.body || !on) { const b = await r.blob(); on?.(b.size); return b; }
      const rd = r.body.getReader(), parts: BlobPart[] = []; for (; ;) { const { done, value } = await rd.read(); if (done) break; parts.push(value as unknown as BlobPart); got += value.length; on(value.length); }
      return new Blob(parts, { type: 'image/webp' });
    } catch (e) { err = e; on?.(-got); await wait(350 * (n + 1) * (n + 1)); }
  }
  throw err;
}
async function bitmap(b: Blob, data: boolean): Promise<ImageBitmap | HTMLImageElement> {
  if (typeof createImageBitmap === 'function') { try { return await createImageBitmap(b, data ? { premultiplyAlpha: 'none', colorSpaceConversion: 'none' } : undefined as any); } catch { try { return await createImageBitmap(b); } catch { /* older phones: an ordinary picture */ } } }
  const u = URL.createObjectURL(b), im = new Image(); im.src = u; await im.decode(); URL.revokeObjectURL(u); return im;
}
// ---------------------------------------------------------------- unpacking, beside the game
/** a picture in strips from top to bottom: a whole sheet of 16 MB given to the graphics chip at once stands the game still, a strip of it does not */
interface Strips { w: number; h: number; rows: number; L: (ImageBitmap | HTMLImageElement)[] }
const STRIP = 2 << 20, WORK = `onmessage=async e=>{const{n,b,data}=e.data;try{const o=data?{premultiplyAlpha:'none',colorSpaceConversion:'none'}:null;let im;try{im=o?await createImageBitmap(b,o):await createImageBitmap(b)}catch(x){im=await createImageBitmap(b)}const w=im.width,h=im.height,rows=Math.max(16,Math.floor(${STRIP}/(w*4))),L=[];if(h<=rows)L.push(im);else{for(let y=0;y<h;y+=rows){const k=Math.min(rows,h-y);L.push(o?await createImageBitmap(im,0,y,w,k,o):await createImageBitmap(im,0,y,w,k))}im.close()}postMessage({n,w,h,rows,L},L)}catch(x){postMessage({n,bad:String(x)})}}`;
interface Hand { w: Worker; n: number } let hands: Hand[] | null = null, turn_ = 0; const ASKED = new Map<number, { ok: (s: Strips) => void; no: (e: unknown) => void; h: Hand }>();
function workers(): Hand[] {
  if (hands) return hands; hands = []; if (typeof Worker !== 'function' || typeof createImageBitmap !== 'function') return hands;
  try { const u = URL.createObjectURL(new Blob([WORK], { type: 'text/javascript' })), many = (navigator.hardwareConcurrency || 2) >= 4 ? 2 : 1; for (let i = 0; i < many; i++) { const h: Hand = { w: new Worker(u), n: 0 }; h.w.onmessage = e => { const d = e.data, a = ASKED.get(d.n); if (!a) return; ASKED.delete(d.n); h.n--; if (d.bad) a.no(new Error(d.bad)); else a.ok(d); }; h.w.onerror = () => { hands = []; for (const [k, a] of ASKED) if (a.h === h) { ASKED.delete(k); a.no(new Error('no worker')); } }; hands.push(h); } } catch { hands = []; } return hands;
}
async function unpack(b: Blob, data: boolean): Promise<Strips> {
  const H = workers(); if (H.length) { try { const h = H.reduce((a, c) => c.n < a.n ? c : a); h.n++; return await new Promise<Strips>((ok, no) => { const n = ++turn_; ASKED.set(n, { ok, no, h }); setTimeout(() => { if (ASKED.delete(n)) { h.n--; no(new Error('slow')); } }, 20000); h.w.postMessage({ n, b, data }); }); } catch { /* here, then */ } }
  const im = await bitmap(b, data), w = im.width, h = im.height, rows = Math.max(16, Math.floor(STRIP / (w * 4))); if (h <= rows || !('close' in im)) return { w, h, rows: h, L: [im] };
  const L: ImageBitmap[] = []; for (let y = 0; y < h; y += rows) L.push(data ? await createImageBitmap(im, 0, y, w, Math.min(rows, h - y), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }) : await createImageBitmap(im, 0, y, w, Math.min(rows, h - y))); im.close(); return { w, h, rows, L };
}
// ---------------------------------------------------------------- onto the chip, a little with every picture on the screen
const SRC = new Map<string, TextureSource>(), PENDING = new Map<string, Promise<TextureSource>>(), HELD = new Set<string>();
/** quiet: it is for later, it only moves while nobody plays */ interface Job { path: string; s: TextureSource; q: Strips; i: number; ok: (s: TextureSource) => void }
const JOBS: Job[] = [], QUIET = new Set<string>(); let going = false;
/** what the game says about itself: loading (nobody waits for an even picture yet), playing (a round is on), or at rest */ let mood: () => 'load' | 'play' | 'rest' = () => 'load'; export const setMood = (f: typeof mood) => { mood = f; };
/** the next picture on the screen has been made */
export const breath = () => new Promise<void>(r => { let d = false; const go = () => { if (!d) { d = true; r(); } }; requestAnimationFrame(go); setTimeout(go, 50); });
function strip(j: Job) {
  const R = (RD as any).texture, gl = (RD as any).gl as WebGL2RenderingContext, q = j.q, im = q.L[j.i], g = R.getGlSource(j.s); R.bindSource(j.s, 0); R._activateLocation(0); const pre = !isData(j.path); if (R._premultiplyAlpha !== pre) { R._premultiplyAlpha = pre; gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, pre); }
  gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, j.i * q.rows, g.format, g.type, im as any); if ('close' in im) im.close(); j.i++;
}
async function carry() {
  if (going) return; going = true; while (JOBS.length) {
    const m = mood(), at = JOBS.findIndex(j => !QUIET.has(j.path)), k = at >= 0 ? at : m === 'play' ? -1 : 0; if (k >= 0 && RD && !(RD as any).gl.isContextLost()) {
      const most = m === 'load' ? 12 : m === 'rest' ? 4 : 2, ms = m === 'load' ? 9 : 3, t0 = performance.now(); let mb = 0, j: Job | undefined = JOBS[k]; do { mb += j.q.w * Math.min(j.q.rows, j.q.h) * 4 / 1048576; strip(j); if (j.i >= j.q.L.length) { JOBS.splice(JOBS.indexOf(j), 1); j.ok(j.s); j = JOBS.find(x => !QUIET.has(x.path)) ?? (m === 'play' ? undefined : JOBS[0]); } } while (j && mb < most && performance.now() - t0 < ms);
    } await breath();
  } going = false;
}
export const loaded = (path: string) => SRC.has(path);
export function src(path: string): TextureSource { return SRC.get(path) ?? Texture.EMPTY.source; }
let RD: Renderer | null = null; export const setRenderer = (r: Renderer) => { RD = r; }, renderer = () => RD!;
const isData = (p: string) => /(^|\/)(flow|sdf)/.test(p);
/** fetched, unpacked and on the graphics chip. quiet: it is for later and gives way to everything else, until somebody asks for it in earnest */
export function load(path: string, on?: (bytes: number) => void, quiet = false): Promise<TextureSource> {
  const s = SRC.get(path); if (s) return Promise.resolve(s); if (!quiet) QUIET.delete(path); let p = PENDING.get(path);
  if (!p) {
    if (quiet) QUIET.add(path); p = (async () => {
      const q = await unpack(await blobOf(path, on), isData(path)), t = new TextureSource({ width: q.w, height: q.h, alphaMode: isData(path) ? 'no-premultiply-alpha' : 'premultiply-alpha-on-upload', scaleMode: 'linear', label: path } as any); t.autoGarbageCollect = false; await new Promise<void>(ok => { JOBS.push({ path, s: t, q, i: 0, ok: () => ok() }); void carry(); }); SRC.set(path, t); PENDING.delete(path); QUIET.delete(path); return t;
    })(); PENDING.set(path, p); p.catch(() => { PENDING.delete(path); QUIET.delete(path); });
  }
  return p;
}
/** several at once */ export const loadAll = (L: string[], on?: (bytes: number) => void) => Promise.all(L.map(f => load(f, on))).then(() => { });
/** brings them in while nobody plays, one after the other, and keeps them: nothing a round needs has to come in the middle of it */
export async function hold(L: string[]) { for (const f of L) { HELD.add(f); if (!SRC.has(f)) await load(f, undefined, true); } }
export function drop(path: string) { if (HELD.has(path)) return; const s = SRC.get(path); if (!s) return; SRC.delete(path); s.destroy(); }
/** after the graphics card has forgotten everything: the pictures come again (they are in the browser's store) */
export async function again() { for (const [p, s] of [...SRC]) { try { const q = await unpack(await blobOf(p), isData(p)); if (SRC.get(p) !== s) continue; await new Promise<void>(ok => { JOBS.push({ path: p, s, q, i: 0, ok: () => ok() }); void carry(); }); } catch { /* it stays as it is */ } } }
export function gpuMB() { let b = 0; for (const s of SRC.values()) b += s.pixelWidth * s.pixelHeight * 4 * (s.autoGenerateMipmaps ? 1.33 : 1); return b / 1048576; }

export interface Pic { tex: Texture; ax: number; ay: number; k: number; w: number; h: number }
/** a sheet of cut out pictures. pic(name) one picture, seq(name) a run of them */
export class Sheet {
  pics: Record<string, Pic> = {}; seqs: Record<string, Pic[]> = {}; files: string[]; extra: any;
  constructor(public dir: string, public name: string) { const j = MAN.json[dir][name]; this.extra = j; this.files = j.p.map((p: any[]) => dir + '/' + (p[0] as string).replace('.png', '.webp')); }
  ready() {
    const j = this.extra, S = this.files.map(src), mk = (r: number[] | null, z?: number): Pic => r ? { tex: new Texture({ source: S[r[0]], frame: new Rectangle(r[1], r[2], r[3], r[4]) }), ax: -r[5] / r[3], ay: -r[6] / r[4], k: 1 / (z ?? j.k), w: r[3], h: r[4] } : { tex: Texture.EMPTY, ax: 0, ay: 0, k: 1, w: 0, h: 0 };
    for (const n in j.f) this.pics[n] = mk(j.f[n], j.z?.[n]); for (const n in j.s) this.seqs[n] = j.s[n].map((r: number[]) => mk(r, j.zs?.[n])); return this;
  }
  pic(n: string) { return this.pics[n]; }
  seq(n: string) { return this.seqs[n]; }
}
