/**
 * WHERE EVERYTHING STANDS. All sizes and places of the game are in this one file.
 * Two rulers:  film  = the 1920 x 1080 picture of the films (computers)      pt = points of a 390 x 844 phone (844 x 390 lying down)
 *              board = the board's own units: a cell is 172, the frame reaches from 384,20 to 1535,999
 */
export const FILM = {
  w: 1920, h: 1080,
  /** board on the film picture: film = scale * board + (x, y) */
  board: { scale: .785, x: 206.4, y: 110.89 },
  /** the stacked name over the top beam: its middle and its width */
  logo: { x: 960, y: 86, w: 470 },
  /** N SPINS LEFT (and WINS X2) under the board: its middle and how big the number and the words are */
  spins: { x: 960, y: 922, num: 62, words: 42 },
  black: { x: 212, y: 985 }, gold: { x: 1742, y: 985 },
  buy: { x: 92, y: 1001 },
  /** the boost switch right of the bar: its middle; a small one when there is less room */
  boost: { x: 1692, y: 1028 },
  bar: { x: 960, y: 940, body: [960, 1008, 860, 100], disc: [1308, 1008, 62], menu: [485, 980], sound: [485, 1036], fast: [1435, 980], auto: [1435, 1036], plus: [1192, 985], minus: [1192, 1031], lines: [782, 1006],
    balance: { x: 556, ly: 989, vy: 1021, ls: 14.5, vs: 33, al: 'l' }, win: { x: 894, ly: 989, vy: 1021, ls: 14.5, vs: 36, al: 'c' }, bet: { x: 1158, ly: 989, vy: 1021, ls: 14.5, vs: 33, al: 'r' } },
  /** words over the board: small number, number with a wild, the finished number; BIG WIN and its count */
  number: { x: 960, y: 521 }, big: { words: 372, count: 560, label: 132, size: 250, width: 980 },
};
/** the board in its own units */
export const BRD = { cell: 172, x0: 440, y0: 76, w: 1040, h: 868, frame: [384, 20, 1535, 999] };
export const CX = (i: number) => BRD.x0 + 8 + i * BRD.cell + 82, CY = (j: number) => BRD.y0 + 8 + j * BRD.cell + 82;
/** phones, layout 4 TWO SHIELDS (van/phone_layout.json). The upper group hangs from the top, the lower one stands on the bottom; only the space between grows */
export const PORT = {
  w: 390, h: 844, top: 47, bottom: 34, min: 712,
  arena: { scale: .52, cx: 960, top: 211 }, board: [2, 134, 386], logo: { x: 195, y: 92, w: 250 }, spins: { x: 195, y: 482, num: 40, words: 27 },
  buy: [62, 666, 48.5], disc: [328, 666, 47], boost: [195, 676, .5], menu: [31, 782], sound: [82, 782], minus: [133, 782], plus: [257, 782], fast: [308, 782], auto: [359, 782], plates: [['p30', 8, 726, 374, 30], ['p46', 112, 759, 166, 46]],
  balance: { x: 22, ly: 741, vx: 90, vy: 741, ls: 11.5, vs: 17, al: 'l' }, win: { x: 258, ly: 741, vx: 368, vy: 741, ls: 11.5, vs: 17, al: 'l', val: 'r' }, bet: { x: 195, ly: 773, vy: 790, ls: 11.5, vs: 18, al: 'c' },
  big: { scale: .346, cross: 138, words: 392, count: 460, label: 60, size: 74, width: 350 },
};
export const LAND = {
  w: 844, h: 390, side: 47, minW: 640, arena: { scale: .455, cx: 960, top: -86 }, board: [6, 309], logo: { y: 62, w: 178 }, spins: { y: 128, num: 40, words: 24 },
  buy: [0, 249, 47], disc: [-5, 244, 51], boost: [0, 152, .5], row: 343, bar: { y: 320, h: 46 }, big: { scale: .33, cross: 60, words: 196, count: 262, label: 52, size: 74, width: 420 },
};
export type Kind = 'wide' | 'port' | 'land';
export interface Text { x: number; ly: number; vx?: number; vy: number; ls: number; vs: number; al: 'l' | 'c' | 'r'; val?: 'l' | 'r' }
/** everything worked out for the window as it is now, in css pixels */
export interface Place {
  kind: Kind; W: number; H: number; u: number; knights: boolean; safe: { t: number; b: number; l: number; r: number };
  arena: { s: number; x: number; y: number }; film: { s: number; x: number; y: number }; board: { s: number; x: number; y: number }; logo: { x: number; y: number; w: number }; spins: { x: number; y: number; num: number; words: number; two: boolean; /** never wider than this */ w: number };
  /** middle, scale, 1 = the wide one beside the bar */ boost: [number, number, number, number];
  big: { s: number; x: number; y: number; words: number; count: number; label: number; size: number; width: number; cx: number };
  bar: { u: number; icon: number; btn: 'wing' | 'sq46'; plates: [string, number, number, number, number][]; lines: [number, number, number][]; buy: number[]; disc: number[]; menu: number[]; sound: number[]; fast: number[]; auto: number[]; plus: number[]; minus: number[]; pm: 'sq40' | 'sq46'; balance: Text; win: Text; bet: Text; betBox: number[] };
}
const off = (t: Text, x: number, y: number): Text => ({ ...t, x: t.x + x, vx: t.vx === undefined ? undefined : t.vx + x, ly: t.ly + y, vy: t.vy + y });
export function place(W: number, H: number, safe = { t: 0, b: 0, l: 0, r: 0 }, touch = false): Place {
  const a = W / H, kind: Kind = a < 1.12 ? 'port' : (touch && H < 560) || H < 500 ? 'land' : 'wide', F = FILM, B = BRD;
  if (kind === 'wide') {
    /* the small words of the bar never under 10 points */ const lab = (t: Text): Text => ({ ...t, ls: Math.min(20, Math.max(t.ls, 10 / s)) });
    const knights = a >= 1.5, s = knights ? Math.min(W / F.w, H / F.h) : Math.min(H / F.h, W / 1250), ox = (W - F.w * s) / 2, oy = Math.max(0, H - F.h * s) * .5, S = Math.max(W / F.w, H / F.h), gy = oy + F.black.y * s, ay = Math.min(0, Math.max(H - F.h * S, gy - F.black.y * S)), b = F.bar, x0 = Math.max(0, -ox / s), room = (W - ox) / s - 1484, bk = Math.min(.68, room / 292), colW = F.board.x + B.frame[0] * F.board.scale + ox / s;
    // beside the bar if it fits there, small if there is a little room, else over the buy shield
    const boost: Place['boost'] = room >= 410 ? [ox + F.boost.x * s, oy + F.boost.y * s, s, 1] : bk >= .5 ? [ox + (1484 + 146 * bk) * s, oy + 1008 * s, s * bk, 0] : (() => { const k = Math.min(.6, (colW - 10) / 292); return [ox + (x0 + 6 + 146 * k) * s, oy + (920 - 64 * k) * s, s * k, 0] as Place['boost']; })();
    return {
      kind, W, H, u: s, knights, safe, boost, arena: { s: S, x: W / 2 - 960 * S, y: ay }, film: { s, x: ox, y: oy }, board: { s: s * F.board.scale, x: ox + F.board.x * s, y: oy + F.board.y * s }, logo: { x: ox + F.logo.x * s, y: oy + F.logo.y * s, w: F.logo.w * s }, spins: { x: ox + F.spins.x * s, y: oy + F.spins.y * s, num: F.spins.num * s, words: F.spins.words * s, two: false, w: 1050 * s },
      big: { s, x: ox, y: oy, words: oy + F.big.words * s, count: oy + F.big.count * s, label: F.big.label * s, size: F.big.size * s, width: F.big.width * s, cx: W / 2 },
      bar: { u: s, icon: .98 / 1.86, btn: 'wing', plates: [['big', b.body[0] - b.body[2] / 2, b.body[1] - b.body[3] / 2, b.body[2], b.body[3]]], lines: b.lines.map(x => [x, b.body[1] - 26, 52] as [number, number, number]), buy: [F.buy.x + x0, F.buy.y, 70], disc: b.disc, menu: b.menu, sound: b.sound, fast: b.fast, auto: b.auto, plus: b.plus, minus: b.minus, pm: 'sq40', balance: lab(b.balance as Text), win: lab(b.win as Text), bet: lab(b.bet as Text), betBox: [1010, 968, 156, 78] },
    };
  }
  const fw = B.frame[2] - B.frame[0], fh = B.frame[3] - B.frame[1];
  if (kind === 'port') {
    const P = PORT, u0 = W / P.w, u = Math.min(u0, H / (P.min - (P.top - Math.min(P.top, safe.t / u0)) - (P.bottom - Math.min(P.bottom, safe.b / u0)))), w = W / u, h = H / u, dx = (w - P.w) / 2, dt = safe.t / u - P.top, db = h - P.h - (safe.b / u - P.bottom) + 0, X = (x: number) => x + dx, dn = (p: number[]) => [X(p[0]), p[1] + db, ...p.slice(2)], bs = P.board[2] / fw, by = P.board[1] + dt, as = Math.max(P.arena.scale, w / 1900);
    return {
      kind, W, H, u, knights: false, safe, boost: [X(P.boost[0]) * u, (P.boost[1] + db) * u, P.boost[2] * u, 0], arena: { s: as * u, x: W / 2 - P.arena.cx * as * u, y: (P.arena.top + dt) * u }, film: { s: P.big.scale * u, x: W / 2 - 960 * P.big.scale * u, y: 0 }, board: { s: bs * u, x: (X(P.board[0]) - B.frame[0] * bs) * u, y: (by - B.frame[1] * bs) * u }, logo: { x: W / 2, y: (P.logo.y + dt) * u, w: P.logo.w * u }, spins: { x: W / 2, y: (P.spins.y + dt) * u, num: P.spins.num * u, words: P.spins.words * u, two: true, w: P.spins.y + dt + 24 > P.buy[1] + db - P.buy[2] ? (P.disc[0] - P.disc[2] - P.buy[0] - P.buy[2] - 8) * u /* nearly square windows: between the two shields */ : W - 20 * u },
      big: { s: P.big.scale * u, x: W / 2 - 960 * P.big.scale * u, y: (P.big.cross + dt) * u, words: (P.big.words + dt) * u, count: (P.big.count + dt) * u, label: P.big.label * u, size: P.big.size * u, width: P.big.width * u, cx: W / 2 },
      bar: { u, icon: .86 / 1.86, btn: 'sq46', plates: P.plates.map(p => [p[0] as string, X(p[1] as number), (p[2] as number) + db, p[3] as number, p[4] as number]), lines: [], buy: dn(P.buy), disc: dn(P.disc), menu: dn(P.menu), sound: dn(P.sound), fast: dn(P.fast), auto: dn(P.auto), plus: dn(P.plus), minus: dn(P.minus), pm: 'sq46', balance: off(P.balance as Text, dx, db), win: off(P.win as Text, dx, db), bet: off(P.bet as Text, dx, db), betBox: [X(158), 759 + db, 74, 46] },
    };
  }
  const L = LAND, u = Math.min(H / L.h, W / L.minW), w = W / u, h = H / u, dy = h - L.h, sl = Math.max(safe.l, safe.r) / u, side = w > 760 ? Math.max(sl, 6) : sl, bs = L.board[1] / fh, bw = fw * bs, bx = w / 2 - bw / 2, xl = (side + bx) / 2, xr = w - xl, y = L.row + dy, p0 = side + 110, p1 = w - side - 110, as = Math.max(L.arena.scale, w / 1900), tx = (x: number, al: 'l' | 'c' | 'r', vs: number): Text => ({ x, ly: y - 9, vy: y + 9, ls: 11.5, vs, al }), d1 = p0 + Math.min(161, (p1 - p0) * .32), d2 = p1 - 205 + Math.max(0, 40 - (p1 - p0 - 440) * .3);
  return {
    kind, W, H, u, knights: false, safe, boost: [xl * u, (L.boost[1] + dy * .5) * u, Math.min(L.boost[2], (bx - side) * .96 / 292) * u, 0], arena: { s: as * u, x: W / 2 - L.arena.cx * as * u, y: (L.arena.top + dy) * u }, film: { s: L.big.scale * u, x: W / 2 - 960 * L.big.scale * u, y: 0 }, board: { s: bs * u, x: (bx - B.frame[0] * bs) * u, y: (L.board[0] + dy * .5 - B.frame[1] * bs) * u }, logo: { x: xl * u, y: (L.logo.y + dy * .5) * u, w: Math.min(L.logo.w, (bx - side) * .94) * u }, spins: { x: xl * u, y: (L.spins.y + dy * .5) * u, num: L.spins.num * u, words: L.spins.words * u, two: true, w: (bx - side - 8) * u },
    big: { s: L.big.scale * u, x: W / 2 - 960 * L.big.scale * u, y: L.big.cross * u, words: L.big.words * u, count: L.big.count * u, label: L.big.label * u, size: L.big.size * u, width: L.big.width * u, cx: W / 2 },
    bar: { u, icon: .86 / 1.86, btn: 'sq46', plates: [['p46', p0, y - 23, p1 - p0, 46]], lines: [[d1, y - 14, 28], [d2, y - 14, 28]], buy: [xl, L.buy[1] + dy, L.buy[2]], disc: [xr + L.disc[0], L.disc[1] + dy, L.disc[2]], menu: [side + 26.5, y], sound: [side + 79, y], fast: [w - side - 79, y], auto: [w - side - 26.5, y], plus: [p1 - 24, y], minus: [p1 - 138, y], pm: 'sq46', balance: tx(p0 + 17, 'l', 18), win: tx((d1 + d2) / 2, 'c', 19), bet: tx(p1 - 81, 'c', 18), betBox: [p1 - 114, y - 23, 66, 46] },
  };
}
