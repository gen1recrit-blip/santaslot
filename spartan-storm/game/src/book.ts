/**
 * A BOOK is one whole round, written down before anything moves: a list of events in the order they are shown.
 * The game only shows what stands here. It never works out a win, a multiplier or a new symbol by itself.
 *
 * Money: whole hundredths of the bet (100 = 1.00x). The player's money is that times the bet.
 * Places: [column 0-5, row 0-4], row 0 is the top.
 * A cell is a word: 'cup' ... 'shackles', 'gate', 'wild' (no number), 'wild5' (X5), 'ch2' / 'ch1' (challenger with 2 / 1 health).
 */
export type Pay = 'helmet' | 'shield' | 'sword' | 'trident' | 'cup' | 'jug' | 'horn' | 'torch' | 'shackles';
export type Bonus = 'night' | 'flood' | 'free';
export type Mode = 'base' | Bonus;
/** what the player can start: a spin, a spin with the boost on, or one of the four buys */
export type Play = 'base' | 'boost' | 'random' | Bonus;
export type Cell = string;
export type Pos = [number, number];

/** a new board falls in. left: spins that are left after this one (bonus only). float: Flooded Arena, where each standing wild drifts to */
export interface Reveal { t: 'reveal'; mode: Mode; grid: Cell[][]; left?: number; step?: number; float?: { from: Pos; to: Pos; m: number }[] }
/** something pays. wins: one entry a symbol, amt without multipliers. wilds: every wild on the board. mult: all wild numbers multiplied; step: the tournament's own multiplier. amt = base x mult x step. total: the round so far, this win included */
export interface Win { t: 'win'; wins: { s: Pay; n: number; at: Pos[]; amt: number }[]; wilds: { at: Pos; m: number }[]; base: number; mult: number; step: number; amt: number; total: number }
/** challengers beside the win lose health (hp: what is left) */
export interface Hurt { t: 'hurt'; list: { at: Pos; hp: number }[] }
/** challengers with no health left turn to gold and become wilds. beaten: how many this round of the tournament has now */
export interface Beaten { t: 'beaten'; list: { at: Pos; m: number; beaten?: number }[] }
/** winners are gone, the rest drops. grid: the board afterwards. from: the row each cell came from (below 0 = from above the board) */
export interface Tumble { t: 'tumble'; grid: Cell[][]; from: number[][] }
/** 4 gates or more: the fight. winner decides the bonus */
export interface Gates { t: 'gates'; at: Pos[]; spins: number }
export interface Fight { t: 'fight'; winner: Bonus }
export interface Enter { t: 'enter'; mode: Bonus; spins: number }
/** 3 gates or more inside a bonus */
export interface More { t: 'more'; at: Pos[]; add: number; left: number }
/** Night Tournament: three beaten, the round is won */
export interface Round { t: 'round'; round: number; add: number; step: number; left: number; beaten: number }
export interface Total { t: 'total'; amt: number }
export interface Max { t: 'max'; amt: number }
/** the round is over; amt is what it pays */
export interface End { t: 'end'; amt: number }
export type Ev = Reveal | Win | Hurt | Beaten | Tumble | Gates | Fight | Enter | More | Round | Total | Max | End;
export interface Book { id: number | string; play: Play; events: Ev[]; pays: number }

/** where rounds come from: the local generator now, the Stake Engine later */
export interface Source {
  start(): Promise<Session>;
  /** takes the money and gives the round. Throws a readable Error when it cannot */
  play(play: Play, bet: number): Promise<{ book: Book; balance: number }>;
  /** the round has been shown to its end; gives the balance with the win in it */
  finish(book: Book, bet: number): Promise<number>;
  /** the balance as the server has it (after a spin that did not come through) */ balance?(): Promise<number>;
}
export interface Session { balance: number; bets: number[]; bet: number; currency: string; social: boolean; prices: Record<Play, number>; open?: { book: Book; bet: number } }

export const kind = (c: Cell): string => c.startsWith('ch') ? 'challenger' : c.startsWith('wild') ? 'wild' : c;
export const num = (c: Cell): number => c.startsWith('ch') ? +c.slice(2) : c.startsWith('wild') ? +c.slice(4) || 0 : 0;
export const same = (a: Pos, b: Pos) => a[0] === b[0] && a[1] === b[1];
