/** Every sound of the game. The game says what happens by name; the table below says which sound that is, how loud, and how it behaves.
 *  The files are made by tools/ex_sound.py (pick A or B there). Nothing here may ever throw or hold the game up: without sound it simply plays silently. */
import { blobOf } from './files'; import { keepSet, set } from './store'; import T from './snd.json';
interface Cue { s: string[]; /** how loud */ v: number; /** speed, and with it the pitch */ r?: number; /** begins so far inside the sound, and takes only so much of it */ from?: number; len?: number; /** where in the sound the blow is: at turbo speed it still falls on the picture */ hit?: number; /** starts later */ wait?: number; /** sounds of one group: at most so many at once, the oldest makes room */ g?: string; max?: number; /** a little different every time */ jit?: number; /** the music steps back so long */ duck?: number }
const W = (s: string, hit: number, v = .7): Cue => ({ s: [s], v, hit, g: 'win', max: 2 }), CUES: Record<string, Cue> = {
  press: { s: ['press'], v: .55, max: 1 }, spin: { s: ['press'], v: .55, max: 1 }, land: { s: ['land1', 'land2', 'land3'], v: .5, g: 'land', max: 1 }, drop: { s: ['drop1', 'drop2', 'drop3', 'drop4', 'drop5', 'drop6'], v: .34, g: 'drop', max: 3, jit: .07 },
  win_helmet: W('helmet', .341), win_shield: W('shield', .733), win_sword: W('sword', .337), win_trident: W('trident', .229), win_cup: W('cup', .403), win_jug: W('jug', .257), win_horn: W('horn', .289, .65), win_torch: W('torch', .312), win_shackles: W('shackles', .238, .65), wild: { s: ['wild'], v: .7, hit: .642, max: 1 },
  gate: { s: ['gate'], v: .8, max: 3 }, gates: { s: ['start'], v: .9, max: 1, duck: 4.6 }, gasp: { s: ['gasp'], v: .65, max: 1 }, chland: { s: ['chland'], v: .85, max: 2 }, chhit: { s: ['chhit'], v: .75, max: 1 }, chbeat: { s: ['chbeat'], v: .85, max: 1, duck: 2.2 }, knock: { s: ['knock'], v: .5, max: 1 },
  cutaway: { s: ['sword'], v: 1, len: .33, wait: .10, max: 1 }, meet: { s: ['chhit'], v: .5, r: 1.3, max: 1 }, multi: { s: ['end'], v: .75, max: 1 }, tick: { s: ['tick'], v: .35, max: 2 }, count_end: { s: ['end'], v: .7, max: 1, duck: 1 },
  leap: { s: ['sword'], v: .9, r: .72, len: .33, max: 2 }, leave: { s: ['sword'], v: .7, r: .9, len: .33, max: 1 }, thud: { s: ['sand'], v: .6, r: .85, max: 2 }, clash: { s: ['clash'], v: .95, max: 2, jit: .03 }, sword_sand: { s: ['sand'], v: .85, max: 1 }, cheers: { s: ['cheers'], v: .7, max: 1 }, total: { s: ['total'], v: .95, max: 1, duck: 5.2 },
  thunder: { s: ['near'], v: .85, max: 1 }, thunder_far: { s: ['far'], v: .6, max: 1, jit: .06 }, gatefall: { s: ['chland'], v: .45, r: .8, max: 2 }, board: { s: ['chland'], v: .6, r: .72, max: 1 }, card: { s: ['sand'], v: .45, r: 1.1, max: 3, jit: .05 },
  // the fights and the ways into a bonus
  fight_in: { s: ['chland'], v: .85, r: .8, max: 2 }, stab: { s: ['sword'], v: 1, from: .20, hit: .137, max: 1 }, fall: { s: ['sand'], v: .9, r: .7, max: 2 }, title: { s: ['end'], v: .85, r: .75, max: 1, duck: 1.5 }, ready: { s: ['end'], v: .6, r: .9, max: 1 }, gate_shut: { s: ['chland'], v: .9, r: .65, max: 1 }, gate_open: { s: ['gate'], v: .85, r: .8, max: 1 }, bash: { s: ['shield'], v: 1, from: .68, hit: .053, max: 1 }, doors_shut: { s: ['chland'], v: .9, r: .55, max: 1 }, doors_open: { s: ['gate'], v: .8, r: .62, max: 1 },
};
for (const n of [1, 2, 3]) CUES['drop' + n] = CUES.drop;
/** the loop of each place, how loud, and the loudness of the music */
const PLACES: Record<string, [string, number]> = { base: ['crowd', .25], day: ['crowd', .25], night: ['night', .4], flood: ['sea', .4], free: ['crowd', .25] }, MUSIC = .45, SOFT = .6, dB = (d: number) => 10 ** (d / 20);
const slide = (v: number, mid: number, k: number) => v <= .001 ? 0 : (v / mid) ** k;          // a slider: 1 where it stands at first
/** the desk: sounds, loops and music, what turns them down, and a limiter behind it all */
export class Desk {
  sfx: GainNode; amb: GainNode; mus: GainNode; bed: GainNode; out: GainNode;
  constructor(public c: BaseAudioContext) {
    const g = (v = 1) => { const n = c.createGain(); n.gain.value = v; return n; }; this.sfx = g(); this.amb = g(); this.mus = g(); this.bed = g(); this.out = g(); const sum = g(), lim = c.createDynamicsCompressor(), back = g(dB(-3.42)), cut = c.createWaveShaper();
    lim.threshold.value = -6; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = .002; lim.release.value = .12;          // it makes everything 3.4 dB louder by itself: taken back
    const n = 2049, f = new Float32Array(n); for (let i = 0; i < n; i++) { const x = (i / (n - 1)) * 2 - 1, a = Math.abs(x); f[i] = Math.sign(x) * (a < .8 ? a : .8 + .17 * Math.tanh((a - .8) / .17)); } cut.curve = f;
    this.sfx.connect(sum); this.amb.connect(this.bed); this.mus.connect(this.bed); this.bed.connect(sum); sum.connect(lim); lim.connect(back); back.connect(cut); cut.connect(this.out); this.out.connect(c.destination);
  }
}
interface Voice { src: AudioBufferSourceNode; g: GainNode; n: string; at: number; end: number }
interface Loop { src: AudioBufferSourceNode; g: GainNode; n: string }
export class Sound {
  on = !set.mute; desk?: Desk; private ctx?: AudioContext; private bufs: Record<string, AudioBuffer> = {}; private off: Record<string, number> = {}; private raw = new Map<string, Promise<ArrayBuffer>>(); private V: Voice[] = []; private last = new Map<string, number>(); private go = false; private music?: Loop; private bed?: Loop; private place = 'base'; private t = 0; private hold = false; private duckTo = 0; private low = 1; private next = 0; private turn = 0; private busy = new Set<string>(); private dead = false;
  /** the fights set this while they run: the music steps back */ quiet = false;
  /** how fast the show runs now (turbo) */ speed: () => number = () => 1;
  /** tests: the clock is moved by hand; what was played, when, how fast and how loud */ step = false; heard: [number, string, string, number, number][] | null = null;
  constructor() {
    // a browser lets a page be heard only after the first touch or key
    const wake = () => this.wake(); for (const e of ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown']) window.addEventListener(e, wake, { capture: true, passive: true });
    document.addEventListener('visibilitychange', () => this.sleep(document.hidden)); window.addEventListener('pagehide', () => this.sleep(true)); window.addEventListener('pageshow', () => this.sleep(document.hidden));
  }
  // ---------------------------------------------------------------- the files
  static FIRST = 'snd/fx.mp3';
  private file(n: string, on?: (b: number) => void) { let p = this.raw.get(n); if (!p) { p = blobOf('snd/' + n + '.mp3', on).then(b => b.arrayBuffer()); this.raw.set(n, p); p.catch(() => this.raw.delete(n)); } return p; }
  private async open(n: string, on?: (b: number) => void) {
    if (this.bufs[n] || this.busy.has(n)) return; this.busy.add(n); try {
      const a = await this.file(n, on), O = (window as any).OfflineAudioContext ?? (window as any).webkitOfflineAudioContext, c = new O(2, 1, 44100) as OfflineAudioContext, b = await new Promise<AudioBuffer>((ok, no) => { const p = c.decodeAudioData(a.slice(0), ok, no); if (p?.catch) p.catch(no); }); this.bufs[n] = b;
      if (!(n in T.loop)) { const d = b.getChannelData(0), m = Math.min(d.length, Math.round(.14 * b.sampleRate)); let hi = 0, at = 0; for (let i = 0; i < m; i++) if (Math.abs(d[i]) > hi) { hi = Math.abs(d[i]); at = i; } this.off[n] = hi > .3 ? at / b.sampleRate - T.mark - 2.5 / 44100 : 0; } if (n !== 'night' && n !== 'sea') this.raw.delete(n);
    } catch (e) { console.warn('no sound', n, String(e).slice(0, 80)); } this.busy.delete(n); this.tune();
  }
  /** the short ones, with the game */
  load(on?: (b: number) => void) { return this.open('fx', on); }
  /** the loading screen is heard too: the short ones first, then the music and the crowd (what is open already is not opened again) */
  async early(on?: (b: number) => void) { this.begin(); void this.ask(); await this.load(on); await this.open('music'); await this.open('crowd'); }
  /** the rest, once there is time for it */
  async more() { await this.open('music'); await this.open('crowd'); await this.open('late'); for (const n of ['night', 'sea']) try { await this.file(n); } catch { /* it is asked for again when it is needed */ } }
  // ---------------------------------------------------------------- on, off, loud, soft
  /** May this page be heard before the first touch? It asks with an empty sound, so a no leaves nothing in the console. Most browsers say yes when the player has clicked the game open; if not, the first touch anywhere wakes it. */
  private async ask() { const N = navigator as any; let yes = !!N.userActivation?.hasBeenActive; if (!yes) try { if (N.getAutoplayPolicy) yes = N.getAutoplayPolicy('audiocontext') === 'allowed'; else { const a = new Audio('./a/snd/hush.mp3'); a.volume = .01; await a.play(); a.pause(); yes = true; } } catch { /* not before a touch */ } if (yes) { this.free = true; this.wake(); } }
  private free = false;
  private wake() {
    if (this.dead || document.hidden) return; try {
      if (!this.ctx) { const C = window.AudioContext ?? (window as any).webkitAudioContext; if (!C) { this.dead = true; return; } this.ctx = new C({ latencyHint: 'interactive' }); this.desk = new Desk(this.ctx); this.volume(); const s = this.ctx.createBufferSource(); s.buffer = this.ctx.createBuffer(1, 1, 44100); s.connect(this.desk.out); s.start(); }
      if (this.ctx.state !== 'running') void this.ctx.resume().then(() => this.tune(), () => { }); else this.tune();
    } catch { /* it stays silent */ }
  }
  private sleep(on: boolean) { const c = this.ctx; if (!c) { if (!on && this.free) this.wake(); return; } try { void (on ? c.suspend() : c.resume()).catch(() => { }); } catch { /* never mind */ } }
  /** from now on there is music: PRESS TO START (or the first touch of the board) */
  begin() { this.go = true; this.tune(); }
  /** the two sliders of the menu and the loudspeaker button */
  volume() { if (set.mute && (set.sound > 0 || set.music > 0)) { set.mute = false; this.on = true; keepSet(); } this.levels(); }
  private levels() { const d = this.desk; if (!d) return; const t = d.c.currentTime, to = (p: AudioParam, v: number) => p.setTargetAtTime(v, t, .02); to(d.sfx.gain, slide(set.sound, .7, 1.5)); to(d.amb.gain, slide(set.sound, .7, 1.5)); to(d.mus.gain, slide(set.music, .4, 1.25)); to(d.out.gain, this.on ? 1 : 0); }
  toggle() { this.on = !this.on; set.mute = !this.on; keepSet(); this.levels(); return this.on; }
  // ---------------------------------------------------------------- one sound
  private now() { return this.step ? this.t : performance.now() / 1000; }
  play(n: string, rate = 1, vol = 1) {
    const q = CUES[n]; if (!q) return; const now = this.now(), key = q.g ?? q.s[0] + (q.from ?? '') + (q.len ?? ''); if (now - (this.last.get(key) ?? -9) < (q.g === 'win' ? 0 : q.g === 'drop' ? .018 : .045)) return; this.last.set(key, now);
    const k = this.speed(), fast = k > 1.3, s = q.s.length > 1 ? q.s[this.turn++ % q.s.length] : q.s[0], r = (q.r ?? 1) * rate * (q.jit ? 1 + q.jit * (Math.random() * 2 - 1) : 1) * (fast ? 1 + .12 * Math.min(1, k - 1) : 1); if (this.heard) this.heard.push([+this.t.toFixed(3), n, s, +r.toFixed(3), vol]); if (q.duck) this.duckTo = Math.max(this.duckTo, now + q.duck / Math.max(1, k * .7));
    const c = this.ctx, d = this.desk; if (!c || !d || c.state !== 'running') return; try { this.fire(d, q, s, r, vol, k, key); } catch { /* silent */ }
  }
  /** puts one sound on the desk: at (seconds from now) is for tests */
  fire(d: Desk, q: Cue, s: string, r: number, vol: number, k: number, key: string, at = 0) {
    const f = s in T.s.fx ? 'fx' : 'late', b = this.bufs[f], [o, len] = (T.s as any)[f][s] as number[]; if (!b) return; const c = d.c, t0 = c.currentTime + at + (q.wait ?? 0) / k, V = this.V; for (let i = V.length - 1; i >= 0; i--) if (V[i].end < t0) V.splice(i, 1);
    // the blow in the sound meets the blow in the picture, however fast the show runs
    const hit = q.hit ?? 0, skip = Math.max(0, hit - hit * r / k), a = (q.from ?? 0) + skip; let L = Math.min(q.len ?? 99, len - (q.from ?? 0)) - skip, w = q.v * vol; if (k > 1.3) { L = Math.min(L, (hit - skip) + Math.max(.32, (L - hit) / k)); w *= .85; } if (L <= .01) return; const D = L / r, together = V.reduce((n, v) => n + (Math.abs(v.at - t0) < .03 ? 1 : 0), 0); w *= [1, .78, .62, .5][Math.min(3, together)];
    const mine = V.filter(v => v.n === key).sort((x, y) => x.at - y.at); for (let i = 0; i <= mine.length - (q.max ?? 2); i++) this.end(mine[i], t0, .06); if (V.length > 15) this.end(V[0], t0, .05);
    const g = c.createGain(), src = c.createBufferSource(); src.buffer = b; src.playbackRate.value = r; src.connect(g); g.connect(d.sfx); g.gain.setValueAtTime(a > 0 ? 0 : w, t0); if (a > 0) g.gain.linearRampToValueAtTime(w, t0 + .006); const F = Math.min(.09, D * .4); g.gain.setValueAtTime(w, t0 + Math.max(.007, D - F)); g.gain.linearRampToValueAtTime(0, t0 + D); src.start(t0, Math.max(0, this.off[f] + o + a), L + .02); src.onended = () => g.disconnect(); V.push({ src, g, n: key, at: t0, end: t0 + D });
  }
  private end(v: Voice, t: number, f: number) { try { const p = v.g.gain; p.cancelScheduledValues(t); p.setTargetAtTime(0, t, f / 3); v.src.stop(t + f * 2); } catch { /* it is over already */ } v.end = Math.min(v.end, t); }
  stop(n: string, f = .25) { const q = CUES[n], key = q && (q.g ?? q.s[0] + (q.from ?? '') + (q.len ?? '')); for (const v of this.V) if (v.n === key && v.end > (this.ctx?.currentTime ?? 0)) this.end(v, this.ctx!.currentTime, f); }
  /** while a number counts up: about 14 a second, whatever calls it */
  tick(vol = 1) { const t = this.now(); if (t - (this.last.get('#') ?? -9) < 1 / 14 - .004) return; this.last.set('#', t); this.play('tick', 1, vol); }
  // ---------------------------------------------------------------- the loops
  loop(d: Desk, n: string, v: number, fade: number, at = 0): Loop | undefined {
    const b = this.bufs[n]; if (!b) return; const c = d.c, L = (T.loop as any)[n] as number, src = c.createBufferSource(), g = c.createGain(), t = c.currentTime + at; src.buffer = b; src.loop = true; src.loopStart = T.pre / 2; src.loopEnd = T.pre / 2 + L; src.connect(g); g.connect(n === 'music' ? d.mus : d.amb); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + fade); src.start(t, T.pre + .03); return { src, g, n };
  }
  private quit(l: Loop) { const t = this.ctx!.currentTime; try { l.g.gain.cancelScheduledValues(t); l.g.gain.setValueAtTime(l.g.gain.value, t); l.g.gain.linearRampToValueAtTime(0, t + SOFT); l.src.stop(t + SOFT + .05); } catch { /* gone */ } if (l.n === 'night' || l.n === 'sea') delete this.bufs[l.n]; }
  /** the music and the loop of this place, if they may be heard and are there */
  private tune() {
    const d = this.desk; if (!d || !this.go || this.ctx!.state !== 'running') return; try { if (!this.music) this.music = this.loop(d, 'music', MUSIC, .08); const [n, v] = PLACES[this.place] ?? PLACES.base; if (this.bed?.n === n) return; if (!this.bufs[n]) { void this.open(n); return; } if (this.bed) this.quit(this.bed); this.bed = this.loop(d, n, v, SOFT); } catch { /* silent */ }
  }
  /** every picture: where we are (base, night, flood, free), and whether the music has to step back */
  update(dt: number, place: string, big: boolean) {
    this.t += dt; if (place !== this.place) { this.place = place; this.next = this.t + 2.5; if (this.bed && PLACES[place]?.[0] !== this.bed.n && !this.bufs[PLACES[place]?.[0]]) { this.quit(this.bed); this.bed = undefined; } this.tune(); }
    if (place === 'flood' && !big && !this.quiet && this.t > this.next) { this.next = this.t + 10 + 12 * Math.random(); this.play('thunder_far', 1, .75 + .25 * Math.random()); }
    this.hold = big || this.quiet; const to = this.hold ? dB(-8) : this.now() < this.duckTo ? dB(-6) : 1; if (to !== this.low) { const d = this.desk; if (d) d.bed.gain.setTargetAtTime(to, d.c.currentTime, to < this.low ? .10 : .45); this.low = to; }
  }
  /** for tests */ get parts() { return { CUES, T, bufs: this.bufs, off: this.off, Desk, state: this.ctx?.state, music: !!this.music, bed: this.bed?.n, low: this.low }; }
}
