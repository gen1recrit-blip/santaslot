/** Plays an H.264 file from memory without a <video>: Stake's page rules refuse films out of memory, and their server cannot send a film in pieces, which Safari's <video> asks for.
 *  The file is taken apart here and every picture is unpacked by the browser's own decoder, a few ahead of the one that is seen. The game's clock says which second it is. */
interface Cut { codec: string; desc: Uint8Array; w: number; h: number; /** where, how long, which second, a whole picture */ s: { o: number; n: number; t: number; key: boolean }[]; end: number }
/** the parts of the file, in the order they are unpacked */
function cut(b: ArrayBuffer): Cut {
  const D = new DataView(b), U = new Uint8Array(b), u = (p: number) => D.getUint32(p), kind = (p: number) => String.fromCharCode(U[p], U[p + 1], U[p + 2], U[p + 3]);
  const boxes = (a: number, e: number, k: string) => { const L: [number, number][] = []; for (let p = a; p + 8 <= e;) { let n = u(p), h = 8; if (n === 1) { n = u(p + 8) * 4294967296 + u(p + 12); h = 16; } else if (n === 0) n = e - p; if (n < h) break; if (kind(p + 4) === k) L.push([p + h, p + n]); p += n; } return L; }, one = (r: [number, number], ...ks: string[]) => { for (const k of ks) { const q = boxes(r[0], r[1], k)[0]; if (!q) throw new Error('film: no ' + k); r = q; } return r; };
  for (const tr of boxes(...one([0, b.byteLength], 'moov'), 'trak')) {
    const md = one(tr, 'mdia'), st = one(md, 'minf', 'stbl'), sd = one(st, 'stsd')[0], e = sd + 8, k = kind(e + 4); if (k !== 'avc1' && k !== 'avc3') continue;
    const mh = one(md, 'mdhd')[0], scale = u(mh + (U[mh] ? 20 : 12)), w = D.getUint16(e + 32), h = D.getUint16(e + 34), ac = one([e + 86, e + u(e)], 'avcC'), desc = U.slice(ac[0], ac[1]), hx = (n: number) => n.toString(16).padStart(2, '0');
    const sz = one(st, 'stsz')[0], all = u(sz + 4), n = u(sz + 8), size = (i: number) => all || u(sz + 12 + i * 4), co = boxes(st[0], st[1], 'stco')[0], c8 = co ? null : one(st, 'co64'), nc = u((co ?? c8!)[0] + 4), off = (i: number) => co ? u(co[0] + 8 + i * 4) : u(c8![0] + 8 + i * 8) * 4294967296 + u(c8![0] + 12 + i * 8), sc = one(st, 'stsc')[0], ns = u(sc + 4);
    const O: number[] = []; for (let c = 0, r = 0, i = 0; c < nc && i < n; c++) { while (r + 1 < ns && u(sc + 8 + (r + 1) * 12) <= c + 1) r++; let p = off(c); for (let j = u(sc + 12 + r * 12); j > 0 && i < n; j--, i++) { O.push(p); p += size(i); } }
    const T: number[] = [], ts = one(st, 'stts')[0]; { let t = 0; for (let r = 0; r < u(ts + 4); r++) for (let j = u(ts + 8 + r * 8), d = u(ts + 12 + r * 8); j > 0; j--) { T.push(t); t += d; } T.push(t); }
    const ct = boxes(st[0], st[1], 'ctts')[0]; if (ct) { let i = 0; for (let r = 0; r < u(ct[0] + 4); r++) for (let j = u(ct[0] + 8 + r * 8), d = D.getInt32(ct[0] + 12 + r * 8); j > 0; j--) T[i++] += d; }
    const ss = boxes(st[0], st[1], 'stss')[0], K = new Set<number>(); if (ss) for (let r = 0; r < u(ss[0] + 4); r++) K.add(u(ss[0] + 8 + r * 4) - 1);
    let t0 = Infinity; for (let i = 0; i < n; i++) t0 = Math.min(t0, T[i]); const s = O.map((o, i) => ({ o, n: size(i), t: (T[i] - t0) / scale, key: !ss || K.has(i) })); return { codec: 'avc1.' + hx(desc[1]) + hx(desc[2]) + hx(desc[3]), desc, w, h, s, end: n > 1 ? s.reduce((m, q) => Math.max(m, q.t), 0) * n / (n - 1) : 0 };
  }
  throw new Error('film: no pictures');
}
export const canReel = () => typeof VideoDecoder === 'function' && typeof EncodedVideoChunk === 'function' && typeof VideoFrame === 'function';
export class Reel {
  /** unpacked, not seen yet, in their order */ private q: VideoFrame[] = []; /** the picture that is seen */ now: VideoFrame | null = null; private d: VideoDecoder | null = null; private fed = 0; private done = false; private last = -1; private falls = 0; private wake: (() => void)[] = []; dead: Error | null = null;
  private constructor(private b: ArrayBuffer, readonly c: Cut, private conf: VideoDecoderConfig) { this.open(0); }
  get w() { return this.c.w; } get h() { return this.c.h; } get end() { return this.c.end; }
  static async make(b: ArrayBuffer): Promise<Reel> {
    const c = cut(b), base: VideoDecoderConfig = { codec: c.codec, description: c.desc, codedWidth: c.w, codedHeight: c.h }; for (const conf of [base, { ...base, hardwareAcceleration: 'prefer-software' as const }]) { const r = await VideoDecoder.isConfigSupported(conf).catch(() => null); if (r?.supported) return new Reel(b, c, conf); } throw new Error('film: ' + c.codec + ' cannot be played here');
  }
  /** a decoder from this second on: the pictures before it are unpacked again but not kept */
  private open(from: number) {
    if (this.d && this.d.state !== 'closed') try { this.d.close(); } catch { /* it is gone */ } let i = 0; this.c.s.forEach((s, n) => { if (s.key && s.t <= from + 1e-4) i = n; }); this.fed = i; this.done = false; this.last = from - 1e-3;
    const d: VideoDecoder = this.d = new VideoDecoder({ output: f => { if (d !== this.d || f.timestamp / 1e6 <= this.last + 1e-4) { f.close(); if (d === this.d) this.feed(); return; } this.last = f.timestamp / 1e6; this.q.push(f); this.say(); this.feed(); }, error: e => { if (d === this.d) this.fell(e); } }); d.configure(this.conf); d.ondequeue = () => this.feed(); this.feed();
  }
  /** the browser takes a decoder away when it has been still for long, or the graphics card starts anew: another one goes on where it was */
  private fell(e: Error) { if (this.falls++ > 4) { this.dead = e; this.say(); return; } console.warn('film: again from', this.last, e.message); const t = this.last < 0 ? 0 : this.last + .02; setTimeout(() => { if (this.d) try { this.open(Math.max(0, t)); } catch (x) { this.dead = x as Error; this.say(); } }, 30); }
  private say() { const L = this.wake; this.wake = []; L.forEach(f => f()); }
  private feed() {
    const d = this.d; if (!d || d.state !== 'configured' || this.dead) return; const S = this.c.s;
    try { while (this.fed < S.length && d.decodeQueueSize + this.q.length < 5) { const s = S[this.fed++]; d.decode(new EncodedVideoChunk({ type: s.key ? 'key' : 'delta', timestamp: Math.round(s.t * 1e6), data: new Uint8Array(this.b, s.o, s.n) })); } if (this.fed >= S.length && !this.done) { this.done = true; void d.flush().catch(() => { }); } } catch (e) { this.fell(e as Error); }
  }
  /** a picture is unpacked and waits */
  async ready(ms = 8000) { const t0 = performance.now(); while (!this.q.length && !this.now) { if (this.dead) throw this.dead; const left = ms - (performance.now() - t0); if (left <= 0) throw new Error('film: no picture'); await new Promise<void>(ok => { const t = setTimeout(ok, left); this.wake.push(() => { clearTimeout(t); ok(); }); }); } }
  /** the picture of second t becomes the one that is seen. true: it is a new one */
  show(t: number): boolean { let f: VideoFrame | null = null; while (this.q.length && this.q[0].timestamp / 1e6 <= t + 1e-3) { f?.close(); f = this.q.shift()!; } if (!f) return false; this.now?.close(); this.now = f; this.feed(); return true; }
  /** up to which second pictures are there */
  get reach() { return this.q.length ? this.q[this.q.length - 1].timestamp / 1e6 : this.now ? this.now.timestamp / 1e6 : -1; }
  /** nothing more will come */
  get out() { return this.done && !this.q.length && this.reach >= this.c.end - .1; }
  /** tests: exactly this second, however long it takes, also backwards */
  async seek(t: number) { const n = Math.max(...this.c.s.filter(s => s.t <= t + 1e-3).map(s => s.t)); if (this.now && Math.abs(this.now.timestamp / 1e6 - n) < 1e-3) return; if ((this.now && this.now.timestamp / 1e6 > n) || (this.q.length && this.q[0].timestamp / 1e6 > n + 1e-3)) { this.q.forEach(f => f.close()); this.q = []; this.now?.close(); this.now = null; this.open(n); } while (!this.now || this.now.timestamp / 1e6 < n - 1e-3) { if (!this.show(n)) { if (this.q.length || this.dead) return; await new Promise<void>(ok => { const w = setTimeout(ok, 4000); this.wake.push(() => { clearTimeout(w); ok(); }); }); } } }
  close() { const d = this.d; this.d = null; if (d && d.state !== 'closed') try { d.close(); } catch { /* it is gone */ } this.q.forEach(f => f.close()); this.q = []; this.now?.close(); this.now = null; this.say(); }
}
