/** Money on the screen. A win with as many decimals as it needs (the currency's usual ones up to two more), the balance always with the usual ones and never rounded up. */
let CUR = '', SOCIAL = false, D = 2, S = '', AFTER = false;
/** sign, usual decimals, behind the number */
const M: Record<string, [string, number, 1?]> = { USD: ['$', 2], CAD: ['CA$', 2], JPY: ['¥', 0], EUR: ['€', 2], GBP: ['£', 2], RUB: ['₽', 2], CNY: ['CN¥', 2], PHP: ['₱', 2], INR: ['₹', 2], IDR: ['Rp', 0], KRW: ['₩', 0], BRL: ['R$', 2], MXN: ['MX$', 2], DKK: ['KR', 2, 1], PLN: ['PLN', 2, 1], VND: ['₫', 0, 1], TRY: ['₺', 2], CLP: ['CLP', 0, 1], ARS: ['ARS', 2, 1], PEN: ['S/', 2, 1],
  XGC: ['GC', 2, 1], XSC: ['SC', 2, 1], XEC: ['SC', 2, 1], SC: ['SC', 2, 1], GC: ['GC', 2, 1], BTC: ['BTC', 6, 1], ETH: ['ETH', 6, 1], LTC: ['LTC', 6, 1], BCH: ['BCH', 6, 1], DOGE: ['DOGE', 2, 1], SOL: ['SOL', 4, 1], TRX: ['TRX', 2, 1], XRP: ['XRP', 2, 1], BNB: ['BNB', 4, 1], USDT: ['USDT', 2, 1], USDC: ['USDC', 2, 1] };
export function currency(code: string, social = false) { CUR = (code || '').toUpperCase(); SOCIAL = social; const m = M[CUR]; [S, D] = m ? [m[0], m[1]] : [CUR, 2]; AFTER = m ? !!m[2] : true; void SOCIAL; }
const group = (s: string) => { const [a, b] = s.split('.'); return a.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (b ? '.' + b : ''); };
/** how many decimals this amount really has: the usual ones, up to two more */
export function places(v: number) { const top = Math.min(6, D + 2); let n = D; while (n < top && Math.abs(v * 10 ** n - Math.round(v * 10 ** n)) > 1e-4 * 10 ** (n - top + 2)) n++; return n; }
/** short: only the usual decimals */ export const plain = (v: number, short = 0) => group(v.toFixed(short ? D : places(v)));
export const win = (v: number) => plain(v);
export const balance = (v: number) => group((Math.floor(v * 10 ** D + 1e-4) / 10 ** D).toFixed(D));
/** the number with the sign of its currency */
export const tag = (s: string) => !S ? s : AFTER ? s + ' ' + S : S + s;
export const usual = () => D;
/** book amounts are hundredths of the bet */
export const cash = (hundredths: number, b: number) => Math.round(hundredths * b * 1e4) / 1e6;
