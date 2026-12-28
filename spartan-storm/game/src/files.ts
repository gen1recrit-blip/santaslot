/** Fetching and unpacking pictures. Every file is asked for up to four times; progress counts bytes, not files. */
import { Container, ImageSource, RenderTexture, Sprite, TextureSource, Texture, Rectangle, type Renderer } from 'pixi.js';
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
const KEPT = new Map<string, Blob>();
/** fetch now, unpack later: it takes no memory on the graphics card until load() */
export async function keep(path: string) { if (!KEPT.has(path) && !inline?.[path]) KEPT.set(path, await blobOf(path)); }
export const letGo = (path: string) => { KEPT.delete(path); };
export async function blobOf(path: string, on?: (bytes: number) => void): Promise<Blob> {
  const kept = KEPT.get(path); if (kept) return kept; if (inline?.[path]) { const b = fromInline(path); on?.(b.size); return b; }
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
const SRC = new Map<string, TextureSource>(), PENDING = new Map<string, Promise<TextureSource>>();
export const loaded = (path: string) => SRC.has(path);
export function src(path: string): TextureSource { return SRC.get(path) ?? Texture.EMPTY.source; }
let RD: Renderer | null = null; export const setRenderer = (r: Renderer) => { RD = r; }, renderer = () => RD!;
const isData = (p: string) => /(^|\/)(flow|sdf)/.test(p);
export function load(path: string, on?: (bytes: number) => void): Promise<TextureSource> {
  const s = SRC.get(path); if (s) return Promise.resolve(s); let p = PENDING.get(path);
  if (!p) {
    p = (async () => {
      const im = await bitmap(await blobOf(path, on), isData(path)); 
      const t = new ImageSource({ resource: im as any, alphaMode: isData(path) ? 'no-premultiply-alpha' : 'premultiply-alpha-on-upload', scaleMode: 'linear', label: path }); t.autoGarbageCollect = false;
      SRC.set(path, t); PENDING.delete(path); return t;
    })(); PENDING.set(path, p); p.catch(() => PENDING.delete(path));
  }
  return p;
}
/** puts a picture on the graphics card now, so that its first showing costs nothing. Our own copy is let go of afterwards: it would only fill the memory */
export function upload(path: string) {
  const s = SRC.get(path); if (!s || !RD) return; (RD.texture as any).initSource(s); const r = s.resource as any; if (r && typeof r.close === 'function') { const w = r.width, h = r.height; r.close(); (s as any)._size = [w, h]; }
}
/** draws a dot of every picture once, so that the card really has them before he plays */
export function touchAll(L: string[]) { if (!RD) return; const c = new Container(), t = RenderTexture.create({ width: 8, height: 8 }); L.forEach((f, i) => { const s = SRC.get(f); if (!s || isData(f)) return; const p = new Sprite(new Texture({ source: s })); p.setSize(4, 4); p.position.set(i % 8, i >> 3); c.addChild(p); }); (RD as any).render({ container: c, target: t }); c.destroy({ children: true }); t.destroy(true); }
/** the next picture on the screen has been made */
export const breath = () => new Promise<void>(r => { let d = false; const go = () => { if (!d) { d = true; r(); } }; requestAnimationFrame(go); setTimeout(go, 50); });
/** brings pictures in while he plays: unpacked beside the game, one at a time onto the graphics card */
export async function bring(L: string[]) { for (const f of L) { if (SRC.has(f)) continue; await load(f); await breath(); upload(f); await breath(); } }
export function drop(path: string) { const s = SRC.get(path); if (!s) return; SRC.delete(path); const r = s.resource as any; s.destroy(); if (r && typeof r.close === 'function') r.close(); }
/** after the graphics card has forgotten everything: fetch the pictures again (they are in the browser's store) */
export async function again() { for (const [p, s] of [...SRC]) { try { const im = await bitmap(await blobOf(p), isData(p)); s.resource = im as any; s.update(); upload(p); } catch { /* it stays as it is */ } } }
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
