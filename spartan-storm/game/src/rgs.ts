/** The real server (Stake Engine). Everything about the connection stands in the address of the page: sessionID, rgs_url, lang, currency, social. Money travels as whole millionths (1,000,000 = 1.00). */
import type { Book, Ev, Play, Session, Source } from './book';
const UNIT = 1e6;
/** what is wrong, in the words of the small windows (words.ts) */ export type Trouble = 'poor' | 'lost' | 'ended' | 'error';
export class Refused extends Error { constructor(public kind: Trouble, public code: string, public status = 0, m = '') { super(code + ' ' + m); } }
/** what a country may switch off or ask for */
export interface Flags { noBuy?: boolean; noTurbo?: boolean; noAuto?: boolean; noSkip?: boolean; noSpace?: boolean; least?: number; rtp?: boolean; clock?: boolean; net?: boolean }
const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
const root = (Q: URLSearchParams) => { const u = (Q.get('rgs_url') || '').trim().replace(/\/+$/, ''); return u ? /^https?:\/\//i.test(u) ? u : 'https://' + u : ''; };
export const live = (Q: URLSearchParams) => !!root(Q) || Q.get('replay') === 'true' || /(^|\.)(stake-engine\.com|engine\.io|stake\.com)$/.test(location.hostname);
export const coins = (c: string) => /^(X?SC|X?GC|XEC)$/i.test(c);
const code = (d: any, status: number): string => { const c = d && (d.statusCode || d.code || d.error || d.status?.code); if (typeof c === 'string' && /^ERR_/.test(c)) return c; if (status === 429 || /slow down|too many/i.test(String(d?.message || ''))) return 'ERR_ACT'; return status >= 500 ? 'ERR_GEN' : 'ERR_VAL'; };
const KIND: Record<string, Trouble> = { ERR_IPB: 'poor', ERR_IS: 'ended', ERR_ATE: 'ended', ERR_GEN: 'lost', ERR_ACT: 'lost' };
const bookOf = (r: any, play: Play): Book => { const E: Ev[] = Array.isArray(r.state) ? r.state : r.events, last = E?.[E.length - 1] as any; if (!Array.isArray(E) || !E.length) throw new Refused('error', 'NO_ROUND'); return { id: r.betID ?? r.id ?? 0, play, events: E, pays: last?.t === 'end' ? last.amt : Math.round((r.payoutMultiplier || 0) * 100) }; };

export class Live implements Source {
  flags: Flags = {}; private url: string; private sid: string; private cur: string; private bal = 0; private money = 'USD'; private round: any = null; private conf: any = null;
  constructor(private Q: URLSearchParams) { this.url = root(Q); this.sid = Q.get('sessionID') || ''; this.cur = (Q.get('currency') || '').trim(); }
  private async call(path: string, body: object = {}): Promise<any> {
    if (!this.url || !this.sid) throw new Refused('ended', 'ERR_IS'); let r: Response; try { r = await fetch(this.url + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ sessionID: this.sid, ...body }) }); } catch { throw new Refused('lost', 'ERR_GEN'); }
    let d: any = null; try { d = await r.json(); } catch { /* an empty answer */ } if (!r.ok) { const c = code(d, r.status); throw new Refused(KIND[c] ?? 'error', c, r.status, d?.message || ''); }
    const b = d?.balance && typeof d.balance === 'object' ? d.balance : typeof d?.amount === 'number' && d.currency ? d : null; if (b) { if (typeof b.amount === 'number') this.bal = b.amount; if (b.currency) this.money = b.currency; } return d || {};
  }
  /** a call that may be made again: a passing fault of the line or the server is tried a few times before the player hears of it */
  private async again(path: string, n: number, ms: number) { for (let i = 0; ; i++) try { return await this.call(path); } catch (e) { const c = (e as Refused).code; if (i >= n - 1 || (c !== 'ERR_GEN' && c !== 'ERR_ACT')) throw e; await wait(ms * 2 ** i); } }
  async start(): Promise<Session> {
    const d = await this.again('/wallet/authenticate', 4, 500), c = this.conf = d.config || {}, j = c.jurisdiction || {}; this.round = d.round || null;
    this.flags = { noBuy: !!j.disabledBuyFeature, noTurbo: !!j.disabledTurbo, noAuto: !!j.disabledAutoplay, noSkip: !!j.disabledSlamstop, noSpace: !!j.disabledSpacebar, least: +j.minimumRoundDuration || 0, rtp: !!j.displayRTP, clock: !!j.displaySessionTimer, net: !!j.displayNetPosition };
    const lv: number[] = Array.isArray(c.betLevels) && c.betLevels.length ? c.betLevels : c.minBet ? [c.minBet] : [UNIT], prices: any = { ...PRICE }; for (const m of c.gameModes || []) if (m && prices[m.mode] && typeof m.costMultiplier === 'number') prices[m.mode] = m.costMultiplier;
    let bet = c.defaultBetLevel || lv[0]; try { const k = JSON.parse(sessionStorage.getItem(KEY) || '{}'); if (k.s === this.sid && lv.includes(k.v)) bet = k.v; } catch { /* no store */ }
    const o = this.round, open = o && o.active !== false && Array.isArray(o.state ?? o.events) && (o.state ?? o.events).length ? { book: bookOf(o, (prices[o.mode] ? o.mode : 'base') as Play), bet: (o.amount || bet) / UNIT } : undefined;
    return { balance: this.bal / UNIT, bets: lv.map(v => v / UNIT), bet: bet / UNIT, currency: this.money, social: this.Q.get('social') === 'true' || !!j.socialCasino || coins(this.money) || coins(this.cur), prices, open };
  }
  async play(play: Play, bet: number) {
    const amount = Math.round(bet * UNIT); try { sessionStorage.setItem(KEY, JSON.stringify({ s: this.sid, v: amount })); } catch { /* no store */ }
    const d = await this.call('/wallet/play', { amount, mode: play, ...(this.cur ? { currency: this.cur } : {}) }); this.round = d.round; if (!d.round) throw new Refused('error', 'NO_ROUND'); return { book: bookOf(d.round, play), balance: this.bal / UNIT };
  }
  /** pays the round out. A round that pays nothing is closed by the server itself */
  async finish(book: Book) {
    const o = this.round; this.round = null; if (o && (o.active === false || o.payoutMultiplier === 0 || o.payout === 0 || !book.pays)) return this.bal / UNIT; let err: unknown;
    for (let i = 0; i < 3; i++) try { await this.call('/wallet/end-round'); return this.bal / UNIT; } catch (e) { err = e; const c = (e as Refused).code; if (c !== 'ERR_GEN' && c !== 'ERR_ACT') throw e; await wait(350 * (i + 1)); }
    const d = await this.call('/wallet/authenticate').catch(() => null); if (d && !(d.round && d.round.active === true)) return this.bal / UNIT;          // it was paid out after all
    if (d) this.round = d.round; throw err;
  }
  async balance() { try { await this.call('/wallet/balance'); } catch { /* the next spin will say so */ } return this.bal / UNIT; }
}
const KEY = 'spartan-storm.bet', PRICE: Record<Play, number> = { base: 1, boost: 3, random: 90, night: 60, flood: 120, free: 240 };
/** a round somebody wants to see again: no wallet, no session, only the round itself */
export interface Again { play: Play; bet: number; currency: string; social: boolean; cost: number; event: string; load(): Promise<Book> }
export function replay(Q: URLSearchParams): Again | null {
  if (Q.get('replay') !== 'true') return null; const g = (k: string) => Q.get(k) || '', play = (PRICE[g('mode') as Play] ? g('mode') : 'base') as Play, a: Again = {
    play, bet: (Number(g('amount')) || UNIT) / UNIT, currency: g('currency') || 'USD', social: g('social') === 'true' || coins(g('currency')), cost: PRICE[play], event: g('event'),
    async load() { const u = root(Q); if (!u) throw new Refused('error', 'NO_URL'); let r: Response | null = null; for (let i = 0; i < 3 && !r?.ok; i++) { if (i) await wait(600 * i); try { r = await fetch(u + '/' + ['bet', 'replay', g('game'), g('version'), g('mode'), g('event')].map(encodeURIComponent).join('/')); } catch { r = null; } } if (!r?.ok) throw new Refused('lost', 'ERR_GEN', r?.status); const d = await r.json(); if (typeof d.costMultiplier === 'number' && d.costMultiplier > 0) a.cost = d.costMultiplier; return bookOf(d, play); },
  }; return a;
}
