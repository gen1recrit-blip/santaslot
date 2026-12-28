/** The control bar: iron plates, buttons, numbers. The same parts on every screen, only layout.ts says where they stand. */
import { Circle, Container, Rectangle, Sprite, Texture } from 'pixi.js';
import type { Sheet } from './files';
import type { Place, Text } from './layout';
import { GOLDT, SOFT, Txt, WHITE, width, type Word } from './text';
import { sm } from './clock'; import { social } from './words';
export type Act = 'spin' | 'buy' | 'menu' | 'sound' | 'fast' | 'auto' | 'plus' | 'minus' | 'bets';
export class Bar extends Container {
  st = { balance: '0.00', win: '0.00', won: false, bet: '1.00', balLabel: 'BALANCE', winLabel: 'WIN', betLabel: 'BET', boost: false, open: '' as '' | 'menu' | 'auto', running: false, noTurbo: false, noAuto: false, noBuy: false, count: 'SPINS', busy: false, turbo: false, sound: true, auto: 0, buy: true, canBuy: true };
  private txt = new Txt(240); private btns = new Map<Act, Container>(); private icons = new Map<Act, Sprite>(); private pl!: Place; private turn = 9; private press_ = new Map<Act, number>(); private cnt = new Txt(24); private backs = new Map<Act, Sprite>(); private wing = true;
  onAct: (a: Act) => void = () => { }; onHold: (a: Act, down: boolean) => void = () => { };
  constructor(private ui: Sheet) { super(); this.eventMode = 'passive'; }
  private spr(n: string, x: number, y: number, sx = 1, sy = sx) { const p = this.ui.pic(n), s = new Sprite(p.tex); s.anchor.set(p.ax, p.ay); s.position.set(x, y); s.scale.set(sx * p.k, sy * p.k); return s; }
  build(pl: Place) {
    this.pl = pl; const b = pl.bar; for (const c of this.removeChildren()) if (c !== this.txt && c !== this.cnt) c.destroy({ children: true }); this.btns.clear(); this.icons.clear(); this.backs.clear(); const o = pl.kind === 'wide' ? pl.film : { x: 0, y: 0 }; this.position.set(o.x, o.y); this.scale.set(b.u);
    for (const [n, x, y, w, h] of b.plates) { const cy = y + h / 2, e = 60; this.addChild(this.spr(n + '_l', x, cy)); const m = this.ui.pic(n + '_m'), F = m.tex.frame, s = this.spr(n + '_m', x + e - .5, cy); s.texture = new Texture({ source: m.tex.source, frame: new Rectangle(F.x + F.width / 2 - 1, F.y, 2, F.height) }); s.scale.x = (w - 2 * e + 1) / 2; this.addChild(s, this.spr(n + '_r', x + w, cy)); }
    for (const [x, y, h] of b.lines) { const s = this.spr('white', x, y); s.anchor.set(.5, 0); s.width = 2; s.height = h; s.alpha = .14; this.addChild(s); }
    const btn = (a: Act, x: number, y: number, back: string, icon: string, r: number, z: number, scale = 1) => {
      const c = new Container(), bk = this.spr(back, 0, 0, scale); c.position.set(x, y); c.addChild(bk); this.backs.set(a, bk); if (icon) { const i = this.spr(icon, 0, 0, z); this.icons.set(a, i); c.addChild(i); } c.eventMode = 'static'; c.cursor = 'pointer'; c.hitArea = a === 'spin' || a === 'buy' ? new Circle(0, 0, r) : new Rectangle(-r, -r, 2 * r, 2 * r);
      c.on('pointerdown', () => { this.press_.set(a, 1); this.onHold(a, true); }); const up = () => { if (this.press_.get(a) === 1) this.press_.set(a, 0); this.onHold(a, false); }; c.on('pointerup', up); c.on('pointerupoutside', up); c.on('pointercancel', up); if (a === 'spin') c.on('pointerdown', () => this.onAct(a)); /* it answers the moment it is touched */ else c.on('pointertap', () => this.onAct(a)); this.btns.set(a, c); this.addChild(c); return c;
    };
    const [bx, by, br] = b.buy; const sh = this.spr('shade', bx + 26 * br / 70, by + 67 * br / 70, br / 70, br / 70 * .75); sh.alpha = .31; sh.tint = 0; this.addChild(sh); this.under = sh; btn('buy', bx, by, 'buy', '', br * 1.07, 0, br / 70);
    const [dx, dy, dr] = b.disc; if (pl.kind !== 'wide') { const g = this.spr('shade', dx + dr * .37, dy + dr * 1.06, dr * 1.1 / 78, dr * .13 / 12); g.alpha = .32; g.tint = 0; this.addChildAt(g, 0); } btn('spin', dx, dy, 'disc', 'i_spin', dr * 1.08, dr / 62, dr / 62);
    const wing = b.btn === 'wing', H = wing ? 38 : 24; for (const [a, p] of [['menu', b.menu], ['sound', b.sound], ['fast', b.fast], ['auto', b.auto]] as [Act, number[]][]) { const c = btn(a, p[0], p[1], wing ? 'w_' + a : 'sq46', 'i_' + a, H, b.icon); if (wing) c.hitArea = new Rectangle(-40, -30, 80, 60); }
    for (const [a, p] of [['plus', b.plus], ['minus', b.minus]] as [Act, number[]][]) btn(a, p[0], p[1], b.pm, 'i_' + a, b.pm === 'sq40' ? 21 : 24, b.pm === 'sq40' ? .78 / 1.86 : .92 / 1.86);
    { const [x, y, w, h] = b.betBox, c = new Container(); c.eventMode = 'static'; c.cursor = 'pointer'; c.hitArea = new Rectangle(x, y, w, h); c.on('pointertap', () => this.onAct('bets')); this.addChild(c); } this.wing = wing;
    this.addChild(this.txt, this.cnt); this.refresh(true);
  }
  /** corners of a button on the screen, for whoever needs to know where it is */
  spot(a: Act) { const c = this.btns.get(a)!; return c.getGlobalPosition(); }
  /** the key whose window is open stays in the light: it stands over the dark for so long */
  lift(a: Act | '', to: Container) { for (const c of to.children.slice()) this.addChildAt(c, Math.max(0, this.children.length - 2)); to.position.copyFrom(this.position); to.scale.copyFrom(this.scale); const c = a && this.btns.get(a); if (c) to.addChild(c); }
  /** the bonus buy shield fades away while something stands in front of it, and comes back */ shield(on: boolean, dt: number) { const c = this.btns.get('buy'), to = on ? 1 : 0; if (this.seen !== to) this.seen = Math.max(0, Math.min(1, this.seen + (to ? dt : -dt) / .22)); if (c && c.alpha !== this.seen) { c.alpha = this.seen; c.eventMode = on ? 'static' : 'none'; c.renderable = this.seen > 0; } if (this.under) this.under.alpha = .31 * this.seen; }
  private seen = 1; private under?: Sprite;
  spin() { this.turn = 0; }
  refresh(all = false) {
    const s = this.st, b = this.pl.bar, L: Word[] = [], T = (t: Text, lab: string, v: string, col: [number, number, number], a: number, maxW: number, labCol = SOFT) => { const val = t.val ?? (t.al as any); L.push({ s: lab, font: 'f', size: t.ls, x: t.x, y: t.ly, sp: .16, al: t.al, col: labCol, shade: .35, shadeY: t.ls * .13 }); let z = t.vs; const w = width(v, z, .01, 'f'); if (w > maxW) z *= maxW / w; L.push({ s: v, font: 'f', size: z, x: t.vx ?? t.x, y: t.vy, sp: .01, al: val, col, a, shade: .35, shadeY: t.vs * .072 }); };
    const wide = this.pl.kind === 'wide', port = this.pl.kind === 'port', wz = wide && s.win.replace(/\D/g, '').length > 5 ? 30 / 36 : 1; T(b.balance, s.balLabel, s.balance, WHITE, 1, wide ? 210 : port ? 150 : 128); T({ ...b.win, vs: b.win.vs * wz }, s.winLabel, s.win, s.won ? GOLDT : WHITE, s.won ? 1 : .45, wide ? 206 : port ? 78 : Math.max(90, (b.lines[1]?.[0] ?? 0) - (b.lines[0]?.[0] ?? 0) - 14), s.won ? WHITE : SOFT); T(s.boost ? { ...b.bet, ls: b.bet.ls * (wide ? 16 / 14.5 : 1) } : b.bet, s.betLabel, s.bet, s.boost ? GOLDT : WHITE, 1, wide ? 136 : port ? 72 : 62, s.boost ? GOLDT : SOFT);
    this.txt.set(L); const tint = (a: Act, on: boolean) => { const c = this.btns.get(a); if (c) { for (const k of c.children) (k as Sprite).tint = on ? 0xffffff : 0x8a8794; } };
    const held = s.busy || s.running; tint('plus', !held); tint('minus', !held); tint('buy', !held && s.canBuy); for (const [a, on] of [['menu', s.open === 'menu'], ['sound', false], ['fast', s.turbo], ['auto', s.running || s.open === 'auto']] as [Act, boolean][]) { const k = this.backs.get(a), i = this.icons.get(a); if (!k || !i) continue; const p = this.ui.pic((this.wing ? 'w_' + a : 'sq46') + (on ? '_on' : '')); if (k.texture !== p.tex) { k.texture = p.tex; k.anchor.set(p.ax, p.ay); } i.tint = on ? 0x1a0f17 : 0xffffff; }
    for (const [a, no] of [['fast', s.noTurbo], ['auto', s.noAuto], ['buy', s.noBuy]] as [Act, boolean][]) { const c = this.btns.get(a); if (c) c.visible = !no; } this.icon('sound', s.sound ? 'i_sound' : 'i_mute'); { const k = this.backs.get('buy'), p = this.ui.pic(social() ? 'buy_s' : 'buy'); if (k && k.texture !== p.tex) { k.texture = p.tex; k.anchor.set(p.ax, p.ay); } } this.icon('auto', s.running ? 'i_stop' : 'i_auto'); const sp = this.icons.get('spin'); if (sp) sp.visible = !s.auto; const d = b.disc; this.cnt.position.set(d[0], d[1]); const n = String(s.auto), r = d[2] / 62; this.cnt.set(s.auto ? [{ s: n, font: 'f', size: (n.length < 2 ? 50 : n.length < 3 ? 44 : 36) * r, x: 0, y: -7 * r, sp: 0, col: WHITE, shade: 1, shadeY: 3 * r }, { s: s.count, font: 'f', size: 12.5 * r, x: 0, y: 27 * r, sp: .12, col: WHITE, shade: 1, shadeY: 1.8 * r }] : [], s.auto ? 'a' + s.auto + pl_(this.pl) : 'x');
    void all;
  }
  private icon(a: Act, n: string) { const i = this.icons.get(a), p = this.ui.pic(n); if (i && p && i.texture !== p.tex) { const k = i.scale.x; i.texture = p.tex; i.anchor.set(p.ax, p.ay); i.scale.set(k); } }
  tick(dt: number) {
    if (this.turn < .4) { this.turn += dt; const u = Math.min(1, this.turn / .4), i = this.icons.get('spin'), z = this.pl.bar.disc[2] / 62; if (i) { const p = this.ui.pic('i_spin'); i.rotation = u < 1 ? Math.PI * 2 * sm(u) : 0; i.scale.set(p.k * z * (1 - .10 * Math.sin(Math.PI * Math.min(1, u * 1.6)))); } }
    for (const [a, v] of this.press_) { const c = this.btns.get(a); if (!c) continue; const k = v ? .93 : 1, s = c.scale.x + (k - c.scale.x) * Math.min(1, dt * 26); c.scale.set(Math.abs(s - k) < .002 ? k : s); if (!v && c.scale.x === 1) this.press_.delete(a); }
  }
}
const pl_ = (p: Place) => p.kind + p.W + p.H;
