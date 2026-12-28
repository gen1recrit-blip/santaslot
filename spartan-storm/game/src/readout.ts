/** What some countries want to see all the time: the RTP, how long he has played, what he has won or lost since he opened the game. Nothing is shown when nobody asks for it. */
import type { Flags } from './rgs'; import * as money from './money';
export function readout(F: Flags, bal: () => number, rtp: number) {
  if (!F.rtp && !F.clock && !F.net) return; const b = document.createElement('div'), t0 = Date.now(), from = bal(); b.style.cssText = 'position:fixed;left:max(4px,env(safe-area-inset-left));top:max(3px,env(safe-area-inset-top));z-index:4;padding:2px 10px;border-radius:7px;background:rgba(23,22,32,.86);color:#fff6e6;font:600 12px/16px Fredoka,system-ui,sans-serif;white-space:nowrap;pointer-events:none'; document.body.append(b);
  const go = () => { const L: string[] = [], s = Math.floor((Date.now() - t0) / 1000), two = (v: number) => String(Math.floor(v)).padStart(2, '0'); if (F.rtp) L.push('RTP ' + rtp.toFixed(2) + '%'); if (F.clock) L.push([s / 3600, s / 60 % 60, s % 60].map(two).join(':')); if (F.net) { const n = bal() - from; L.push('NET ' + (n < 0 ? '-' : '+') + money.tag(money.plain(Math.abs(n)))); } b.textContent = L.join('   '); }; go(); setInterval(go, 1000);
}
