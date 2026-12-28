/** Plays a book from the first event to the last, and looks after everything round it: money, buttons, turbo, autoplay. */
import { type Board, winTime } from './board';
import { Bar, type Act } from './bar';
import type { Beaten, Book, Bonus, Hurt, Mode, Play, Pos, Reveal, Session, Source, Tumble, Win } from './book';
import { kind, num } from './book';
import { clamp, sm, type Clock } from './clock';
import * as D from './drops';
import type { Knight } from './knights';
import * as money from './money';
import type { Sound } from './sound';
import { BRD, CX, CY, FILM, type Place } from './layout';
import { say } from './words'; import { keepSet, set } from './store'; import { autoSet, STEPS } from './windows';
export interface Stage { black?: Knight; gold?: Knight; place: Place }
export interface Extras {
  /** the clash and the words of a big win or the total of a bonus */
  big(amount: number, x: number, label: 'big' | 'total' | 'max'): Promise<void>;
  gates(at: Pos[], spins: number): Promise<void>; fight(w: Bonus): Promise<void>; enter(m: Bonus, spins: number): Promise<void>; /** the bonus waits for his press */ ask(m: Bonus, spins: number): Promise<void>; /** his press, if something waits for it */ go(): boolean; /** nothing moves right now (a bonus spin is about to begin) */ still(): void; leave(): Promise<void>; left(n: number, step: number, pop: boolean): void; round(e: { round: number; add: number; step: number; left: number }): Promise<void>; more(add: number, left: number, at: Pos[]): Promise<void>;
  /** the book is here: whatever it needs later can be fetched now */ ready(b: Book): void; done(): void;
  beaten(e: Beaten, mode: Mode): Promise<boolean>; toast(s: string): void; open(what: 'buy' | 'menu' | 'sound' | 'auto' | 'bets'): void; /** a short message: too little balance, no connection, the limit is reached */ tell(k: 'poor' | 'poorBuy' | 'lost' | 'ended' | 'error' | 'limit', v?: Record<string, string>): void;
}
export class Game {
  ses!: Session; bi = 0; busy = false; auto = 0; turbo = set.turbo; boost = false; /** the bet as it stands on the bar while it counts to a new price */ private shownBet = -1; mode: Mode = 'base'; private hurry = false; private shownWin = 0; private lock = new Set<number>(); private step = 1; bal = 0; played = 0; onIdle: () => void = () => { };
  constructor(public clock: Clock, public board: Board, public bar: Bar, public src: Source, public stage: Stage, public snd: Sound, public x: Extras) { bar.onAct = a => this.act(a); bar.onHold = (a, down) => this.hold(a, down); }
  get bet() { return this.ses.bets[this.bi]; }
  get play(): Play { return this.boost ? 'boost' : 'base'; }
  /** what the next spin costs */
  get cost() { return this.ses.prices[this.play] * this.bet; }
  start(s: Session) { this.ses = s; this.bal = s.balance; let k = 0; s.bets.forEach((b, i) => { if (Math.abs(b - s.bet) < Math.abs(s.bets[k] - s.bet)) k = i; }); this.bi = k; this.paint(); }
  /** the bar as it should be now */
  paint() { const b = this.bar.st; b.balance = money.tag(money.balance(this.bal)); b.boost = this.boost; b.betLabel = say(this.boost ? 'bet_boost' : 'bet'); b.balLabel = say('balance'); b.winLabel = say('win'); b.count = say('count'); b.bet = money.tag(money.plain(this.shownBet >= 0 ? this.shownBet : this.cost)); b.win = money.tag(money.win(money.cash(this.shownWin, this.bet))); b.won = this.shownWin > 0; b.busy = this.busy; b.turbo = this.turbo; b.sound = this.snd.on; b.running = this.auto > 0; b.auto = this.mode === 'base' ? this.auto : 0; this.bar.refresh(); }
  private lastWin = ''; private setWin(v: number) { this.shownWin = v; const s = money.tag(money.win(money.cash(v, this.bet))); if (s === this.lastWin) return; this.lastWin = s; if (v > 0 && this.busy) this.snd.tick(.5); this.bar.st.win = s; this.bar.st.won = v > 0; this.bar.refresh(); }
  private pace() { this.clock.rate = (this.turbo ? 1.9 : 1) * (this.hurry ? 3.2 : 1); }
  // ---------------------------------------------------------------- the player
  act(a: Act) {
    this.snd.play('press'); if (a === 'spin') return this.press(); if (a === 'sound') return this.x.open('sound'); if (a === 'fast') return this.setTurbo(!this.turbo); if (a === 'menu') return this.x.open('menu');
    if (this.shut) return; if (a === 'auto') { if (this.auto) { this.stopAuto(); return; } if (!this.busy) this.x.open('auto'); return; } if (this.busy || this.auto) return; if (a === 'buy' || a === 'bets') return this.x.open(a);
  }
  setTurbo(on: boolean) { this.turbo = set.turbo = on; keepSet(); this.pace(); this.paint(); }
  setBoost(on: boolean) { if (this.busy || this.auto || this.shut || on === this.boost) return; const from = this.cost; this.boost = on; const to = this.cost; void this.clock.run(.25, q => { this.shownBet = q >= .25 ? -1 : from + (to - from) * sm(q / .25); this.paint(); }); }
  setBet(i: number) { if (this.busy || this.auto || this.shut) return; this.bi = clamp(i, 0, this.ses.bets.length - 1); this.shownWin = 0; this.paint(); }
  private rep = 0; hold(a: Act, down: boolean) { clearTimeout(this.rep); if (!down || (a !== 'plus' && a !== 'minus')) return; const go = (n: number) => { if (this.busy || this.auto || this.shut) return; this.bi = clamp(this.bi + (a === 'plus' ? 1 : -1), 0, this.ses.bets.length - 1); this.shownWin = 0; this.paint(); this.rep = window.setTimeout(() => go(n + 1), n ? 90 : 420); }; go(0); }
  press() { if (this.x.go() || this.shut) return; if (this.auto) { this.stopAuto(); return; } if (this.busy) { if (this.noSkip) return; this.hurry = true; this.pace(); return; } void this.round(this.play); }
  /** a tap while a fight is on: faster, and autoplay goes on */ quick() { if (this.noSkip) return; this.hurry = true; this.pace(); }
  stopAuto() { this.auto = 0; this.paint(); }
  /** autoplay: until the spins are used up, or one of the limits he set is reached, or he presses stop */
  async runAuto(n: number) {
    if (this.busy || this.auto) return; this.auto = n; this.paint(); const bal0 = this.bal, over = STEPS[autoSet.win] * this.bet, loss = STEPS[autoSet.loss] * this.bet; let why: 'limit' | null = null;
    while (this.auto > 0) { if (!await this.round(this.play)) break; if (this.auto > 0) this.auto--; this.paint(); const b = this.lastBook; if (over && b && money.cash(b.pays, this.bet) > over) break; if (loss && bal0 - this.bal >= loss - 1e-9) { why = 'limit'; break; } if (autoSet.bonus && b?.events.some(e => e.t === 'enter')) break; if (this.auto > 0) await this.clock.run(.25); }
    this.stopAuto(); if (why) this.x.tell(why);
  }
  lastBook: Book | null = null;
  private price(cost: number) { return { cost: money.tag(money.plain(cost)), balance: money.tag(money.balance(this.bal)) }; }
  /** what the country allows: no slam stop, a least time between two rounds */ noSkip = false; least = 0; private began = 0; /** a replay: nothing can be played */ shut = false;
  /** a round that was left open (the page was closed, the line broke): it is shown to its end and paid out, at its own bet */
  async resume(o: { book: Book; bet: number }) {
    if (this.busy) return; let i = this.ses.bets.findIndex(b => Math.abs(b - o.bet) < 1e-9); if (i < 0) { this.ses.bets = [...this.ses.bets, o.bet].sort((a, b) => a - b); i = this.ses.bets.indexOf(o.bet); } this.bi = i; this.busy = true; this.hurry = false; this.pace(); this.setWin(0); this.paint(); this.lastBook = o.book; await this.watch(o.book); await this.pay(o.book);
  }
  /** shows a round, touches no money */
  async watch(b: Book) { this.busy = true; this.setWin(0); this.board.depart(); this.x.ready(b); try { await this.show(b); } catch (e) { console.error(e); } this.setWin(b.pays); }
  private async pay(b: Book) {
    try { this.bal = await this.src.finish(b, this.bet); } catch (e) { console.warn(e); this.stopAuto(); this.x.tell((e as any)?.kind === 'ended' ? 'ended' : 'error', {}); }
    this.setWin(b.pays); this.busy = false; this.hurry = false; this.pace(); this.played++; this.paint(); this.x.done(); this.onIdle();
  }
  /** one round, from the money to the money. false: it could not be played */
  async round(play: Play): Promise<boolean> {
    if (this.busy || this.shut) return false; this.busy = true; this.began = performance.now(); this.hurry = false; this.pace(); this.setWin(0); const cost = this.ses.prices[play] * this.bet; if (cost > this.bal + 1e-9) { this.busy = false; this.stopAuto(); this.x.tell(play === 'base' || play === 'boost' ? 'poor' : 'poorBuy', this.price(cost)); return false; }
    let got: { book: Book; balance: number }; this.bar.spin(); this.paint(); this.snd.play('spin'); if (play === 'base' || play === 'boost') this.board.depart(); try { got = await this.src.play(play, this.bet); } catch (e) { this.busy = false; this.board.undo(); this.stopAuto(); console.warn(e); const k = ((e as any)?.kind as 'lost') ?? 'lost'; if (this.src.balance) this.bal = await this.src.balance(); this.x.tell(k, this.price(cost)); this.paint(); return false; }
    this.bal = got.balance; this.paint(); this.lastBook = got.book; this.x.ready(got.book); try { await this.show(got.book); } catch (e) { console.error(e); } { const rest = this.least / 1000 - (performance.now() - this.began) / 1000; if (rest > 0) await this.clock.run(rest * this.clock.rate); } await this.pay(got.book); return true;
  }
  // ---------------------------------------------------------------- the show
  private stay = (i: number, j: number) => this.lock.has(i * 5 + j);
  private slam(T: number, at: () => void) { const k = this.stage.black; if (!k?.visible || !k.has('s')) return; const act = .71, t0 = Math.max(.02, T - act), rate = T < act + .1 ? act / Math.max(.2, T * .62) : 1, wait = T - act / rate; k.seek(50, Math.max(.05, wait)); void t0; void this.clock.run(Math.max(.05, wait)).then(() => { k.play('s', 50, 95, 23, () => { k.dustAt(88); this.snd.play('sword_sand'); at(); }, rate * this.clock.rate); }); }
  async show(b: Book) {
    const E = b.events, B = this.board; let bonusFrom = 0;
    for (let n = 0; n < E.length; n++) {
      const e = E[n]; switch (e.t) {
        case 'reveal': {
          this.hurry = this.hurry && this.auto > 0 ? this.hurry : false; this.pace(); if (e.mode !== 'base') { this.x.still(); this.x.left(e.left ?? 0, e.step ?? 1, true); this.step = e.step ?? 1; }
          if (e.mode === 'base') { let T = 9; for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) if (kind(e.grid[i][j]) === 'challenger') T = Math.min(T, this.board.outLeft + D.landsAt(i, j)); if (T < 9) this.slam(T, () => { }); }
          await this.reveal(e); break;
        }
        case 'win': {
          const h = E[n + 1]?.t === 'hurt' ? E[n + 1] as Hurt : undefined, k = E[n + (h ? 2 : 1)], bt = k?.t === 'beaten' ? k as Beaten : undefined, tm = E.slice(n + 1, n + 4).find(x => x.t === 'tumble') as Tumble | undefined; const W = winTime(e); if (bt && this.mode === 'base') this.stage.gold?.seek(84, W + .34); if (bt && this.mode === 'night') this.slam(W + .34 + .50, () => { });
          if (tm && this.mode === 'base' && !bt) { for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) if (kind(tm.grid[i][j]) === 'challenger' && tm.from[i][j] < 0) this.slam(W + .34 + .45, () => { }); }
          await B.win(e, u => this.setWin(e.total - Math.round(e.amt * (1 - u)))); if (E[n + 1]?.t === 'max') break; await B.burst(e, h, this.stay); if (h) n++; break;
        }
        case 'hurt': break;
        case 'beaten': if (!await this.x.beaten(e, this.mode)) await this.strike(e); if (this.mode === 'flood' || this.mode === 'free') for (const x of e.list) this.lock.add(x.at[0] * 5 + x.at[1]); break;
        case 'tumble': await B.fall(e, this.stay); break;
        case 'gates': await this.x.gates(e.at, e.spins); break;
        case 'fight': await this.x.fight(e.winner); break;
        case 'enter': this.mode = this.board.mode = e.mode; this.paint(); this.lock.clear(); this.step = 1; bonusFrom = this.shownWin; await this.x.enter(e.mode, e.spins); await this.x.ask(e.mode, e.spins); this.hurry = false; this.pace(); break;
        case 'more': await this.x.more(e.add, e.left, e.at); break;
        case 'round': await this.x.round(e); this.step = e.step; break;
        case 'max': break;
        case 'total': { const m = E.some(x => x.t === 'max'); await this.x.big(e.amt, e.amt / 100, m ? 'max' : 'total'); this.mode = this.board.mode = 'base'; this.lock.clear(); this.paint(); await this.x.leave(); break; }
        case 'end': if (!E.some(x => x.t === 'total') && e.amt >= 2000) { this.stage.black?.seek(0, .3); this.stage.gold?.seek(0, .3); await this.clock.run(.3); await this.x.big(e.amt, e.amt / 100, E.some(x => x.t === 'max') ? 'max' : 'big'); } break;
      }
    }
    void bonusFrom; await this.clock.run(b.pays ? .30 : .08);
  }
  private async reveal(e: Reveal) {
    if (e.mode === 'base' || !this.lock.size) { await this.board.reveal(e); return; } const old = new Set(this.lock), now = new Set<number>(); for (let i = 0; i < 6; i++) for (let j = 0; j < 5; j++) if (kind(e.grid[i][j]) === 'wild' && (e.float ? e.float.some(f => f.to[0] === i && f.to[1] === j) : old.has(i * 5 + j))) now.add(i * 5 + j); const F = e.float;
    const B = this.board; await B.reveal(e, { old: (i, j) => old.has(i * 5 + j), now: (i, j) => now.has(i * 5 + j), draw: q => { if (!F) { for (const c of now) { const i = Math.floor(c / 5), j = c % 5; B.wildCell(i, j, num(e.grid[i][j])); } return; } const u = clamp((q - .04) / 1.0); for (const f of F) { const k = sm(u), x0 = CX(f.from[0]), y0 = CY(f.from[1]), x1 = CX(f.to[0]), y1 = CY(f.to[1]), dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, sw = 64 * Math.sin(Math.PI * k), v = Math.sin(Math.PI * u); B.wild(x0 + dx * k - dy / l * sw, y0 + dy * k + dx / l * sw + (this.board.wildAt ? 5 * Math.sin(this.clock.t * 3.1 + f.to[0] * 2.3 + f.to[1] * 1.1) - 9 : 0), f.m, .93 * (1 + .05 * v), 1, f.to[0] * 5 + f.to[1]); } } }); this.lock = now;
  }
  /** main game: the gold knight cuts through the air, the cut runs across the board into the challenger */
  private async strike(e: Beaten) {
    const g = this.stage.gold, B = this.board, pl = this.stage.place, ti = .415, on = g?.visible && g.has('k'); if (on) g!.play('k', 84, 20, 10, undefined, this.clock.rate); this.snd.play('cutaway');
    const s = pl.board.s, sx = on ? (pl.film.x + (FILM.gold.x - 150) * pl.film.s - pl.board.x) / s : BRD.x0 + BRD.w + 330, sy = on ? (pl.film.y + (FILM.gold.y - 430) * pl.film.s - pl.board.y) / s : 330;
    await B.beaten(e, { ti, dur: 2.08, early: (q, at) => B.cut(q - ti, CX(at[0]), CY(at[1]), sx, sy) });
  }
}
