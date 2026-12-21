/* Game rules, paytable and UI guide — the content behind the (i) button.
 *
 * Squawk Rock (DESIGN.md; the Falcos engine and math). Every number here must mirror the math's game_config.py in
 * math-sdk/games/falcos once it is published; the reviewer checks wins against this page, so it must
 * never drift from the paytable the books were generated with. The paytable is ONE table (PAYS,
 * with its cluster sizes in TIERS) - update it there and the page follows. The numbers below are the
 * design's draft. Pays are multiples of the TOTAL bet, per cluster, by cluster size.
 *
 * Social mode (Stake.us) forbids a list of gambling terms. Copy is written once in the
 * normal vocabulary and passed through T() which swaps the restricted words when the game
 * is loaded with social=true — see the jurisdiction-requirements guideline.
 */
const RULES = (() => {
  // Cluster sizes, one column each; the last is "15 or more".
  const TIERS = ["5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15+"];
  const PAYS = {   // symbol: one pay per TIERS column (x the total bet) - owner-approved table (FALCOS_DESIGN.md, config_fe_falcos.json)
    H1: [1, 1.5, 2, 2.5, 3, 5, 8, 15, 30, 60, 150],
    H2: [0.8, 1, 1.2, 1.5, 2, 4, 6, 12, 25, 50, 100],
    H3: [0.5, 0.8, 1, 1.2, 1.5, 3, 4.5, 10, 20, 40, 60],
    H4: [0.4, 0.5, 0.8, 1, 1.2, 2, 3, 5, 10, 20, 40],
    L1: [0.3, 0.4, 0.5, 0.8, 1, 1.5, 2.5, 4, 8, 15, 30],
    L2: [0.3, 0.4, 0.5, 0.6, 0.8, 1.2, 2, 3, 6, 12, 25],
    L3: [0.2, 0.3, 0.4, 0.5, 0.7, 1.1, 1.8, 2.8, 5.5, 11, 22],
    L4: [0.2, 0.3, 0.4, 0.5, 0.6, 1, 1.5, 2.5, 5, 10, 20],
    L5: [0.2, 0.2, 0.3, 0.4, 0.5, 0.9, 1.4, 2.2, 4.5, 9, 18],
  };
  const NAMES = {
    H1: "Party Parrot", H2: "Tiki Mask", H3: "Coconut Drink", H4: "Tiki Torch",
    L1: "A", L2: "K", L3: "Q", L4: "J", L5: "10",
    ZP: "Coconut Cannon", ST: "Hermit Crab", GT: "Golden Crab", GP: "Lava Flow",
    FDG: "Golden Pearl", FDA: "Golden Pearl", FDR: "Golden Pearl",
    BS: "White Pearl", DS: "Black Pearl",
  };
  const ORDER = ["H1", "H2", "H3", "H4", "L1", "L2", "L3", "L4", "L5"];
  const RTP = "96.50%", MAX_WIN = 50000;
  const CELL_MAX = 2048;
  // Lava Flow grades and Coin values (FALCOS_DESIGN.md)
  const PUMP = { BUSHEL: [2, 4], WAGON: [8, 16], TRUCKLOAD: [32, 64] };
  const DROPS = { green: [0.2, 0.5, 1, 2, 3], amber: [5, 10, 15, 20], red: [50, 100, 250, 500] };
  // the bet modes (the math's mode keys), as the Bonus panel sells them
  const MODES = [
    { keys: ["chance"], name: "HAPPY HOUR", what: "Base spins with about 2.2 times the chance of triggering any bonus. Confirming it plays the first spin straight away; it then stays on for every spin until you turn it off." },
    { keys: ["fillup"], name: "PEARL DIVE", what: "Starts the PEARL DIVE bonus." },
    { keys: ["premium"], name: "BEACH LUAU", what: "Starts BEACH LUAU: 10 free spins with sticky cell multipliers." },
    { keys: ["nitro"], name: "LAVA SURGE", what: "Spins with every cell preloaded with a multiplier: x16, x32, x64, x128, x256, x512, x1024 or x2048. These spins can't trigger a bonus (no White Pearls or Black Pearls land in them). Confirming it plays the first spin straight away; it then stays on for every spin until you turn it off." },
    { keys: ["midnight"], name: "MIDNIGHT ERUPTION", what: "Starts MIDNIGHT ERUPTION: 10 free spins with sticky cell multipliers, every cell starting at x4." },
  ];

  // Restricted phrase -> replacement, from Stake's jurisdiction-requirements table. Longer
  // phrases first so "buy bonus" is swapped before "buy" gets a chance at it.
  const SWEEPS = [
    ["be awarded to player's accounts", "appear in player's accounts"],
    ["pay table", "win table"], ["paytable", "win table"], ["payouts", "wins"], ["payout", "win"],
    ["buying", "playing"], ["gambling", "play"],
    ["buy bonus", "get bonus"], ["bonus buy", "bonus"], ["total bet", "total play"],
    ["at the cost of", "for"], ["cost of", "can be played for"], ["pays out", "won"],
    ["paid out", "win"], ["pay out", "win"], ["win feature", "play feature"],
    ["place your bets", "come and play"], ["betting", "playing"],
    ["rebets", "respins"], ["rebet", "respin"], ["bets", "plays"], ["bet", "play"],
    ["bought", "instantly triggered"], ["buys", "plays"], ["buy", "play"],
    ["purchases", "plays"], ["purchased", "played"], ["purchase", "play"],
    ["cash", "coins"], ["money", "coins"], ["currencies", "tokens"], ["currency", "token"], ["credits", "coins"], ["credit", "coins"],
    ["wagering", "playing"], ["wagered", "played"], ["wagers", "plays"], ["wager", "play"], ["gamble", "play"],
    ["stakes", "play amounts"], ["stake", "play amount"],
    ["deposits", "get coins"], ["deposit", "get coins"], ["withdrawals", "redemptions"], ["withdrawal", "redemption"], ["withdraws", "redeems"], ["withdraw", "redeem"],
    ["payers", "winners"], ["payer", "winner"],
    ["pays", "wins"], ["paid", "won"], ["paying", "winning"], ["pay", "win"], ["costs", "is played for"], ["cost", "amount"],
    // (2026-11-24, Stake review: money-flavoured words that were still shown in social mode)
    ["before anything is charged", "before anything starts"], ["total charge", "total amount"], ["charged", "played"],
    ["prices", "amounts"], ["price", "amount"],
    // (2026-12-21, owner pasted Stake Engine's social-mode table and the required disclaimer) the table above now carries
    // every phrase on it with the replacement it names (buy -> play, credit -> coins, rebet, payer, deposit, withdraw);
    // "winnings" is no longer swapped: it is not on the table, and its only use is the required disclaimer, which must
    // read word for word in every mode ("Winnings are settled according to the amount received...").
  ];
  // Each replacement word borrows the case of the word it replaces ("Buy Bonus" -> "Get
  // Bonus", "BET" -> "PLAY"), so headings and buttons keep their look.
  function recase(from, to) {
    const src = from.split(" "), out = to.split(" ");
    return out.map((w, i) => {
      const s = src[Math.min(i, src.length - 1)];
      if (s === s.toUpperCase() && /[A-Z]/.test(s)) return w.toUpperCase();
      if (s[0] === s[0].toUpperCase()) return w[0].toUpperCase() + w.slice(1);
      return w;
    }).join(" ");
  }
  function T(text, social) {
    if (!social) return text;
    let out = text;
    for (const [from, to] of SWEEPS) {
      out = out.replace(new RegExp("\\b" + from + "\\b", "gi"), m => recase(m, to));
    }
    return out;
  }

  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const x = v => "x" + (Number.isInteger(v) ? v : String(v));
  const list = a => a.map(x).join(" / ");

  function tile(sym, social) {
    return `<img class="ptile" src="assets/flat/${sym}.webp" alt="${esc(T(NAMES[sym], social))}" draggable="false">`;
  }
  // a special symbol's row: its tile, its name and what it does
  const special = (sym, title, text, social, t) =>
    `<div class="prow">${tile(sym, social)}<div class="pname">${t(title)}</div><div class="ptext">${t(text)}</div></div>`;

  /**
   * opts: { bet: integer 6dp, fmt(amount) -> string, social: bool, modeCost: { <mode key>: cost } }
   */
  function render(opts) {
    const { bet, fmt, social } = opts;
    const cost = opts.modeCost || {};
    const t = s => T(s, social);
    const money = mult => fmt(Math.round(mult * bet));

    const payRows = ORDER.map(sym => {
      const p = PAYS[sym];
      return `<div class="prow">
        ${tile(sym, social)}
        <div class="pname">${esc(t(NAMES[sym]))}</div>
        <div class="pvals">
          ${TIERS.map((tier, i) => `<div><b>${tier}</b> ${x(p[i])} <em>${money(p[i])}</em></div>`).join("")}
        </div>
      </div>`;
    }).join("");

    const modeRows = MODES.map(m => {
      const key = m.keys.find(k => cost[k] > 0);
      if (!key) return "";
      return `<tr><td>${t(m.name)}</td><td>${x(cost[key])} <em>${money(cost[key])}</em></td><td>${t(m.what)} ${t("RTP ")}${RTP}.</td></tr>`;
    }).join("");

    const html = `
<section>
  <h4>${t("About the game")}</h4>
  <p>${t(`Squawk Rock is a 7-reel, 5-row video slot with cluster pays and tumbling reels. A cluster is 5 or more matching symbols touching horizontally or vertically (diagonals do not count), anywhere on the board. Every cluster pays by its symbol and size (15 or more pays the top rate), times its multiplier; then the winning symbols clear, the symbols above fall, new ones drop in, and the new board is paid again. The values below are multiples of the total bet, shown at your current bet of ${fmt(bet)}.`)}</p>
  <div class="kvgrid">
    <div><span>RTP</span><b>${RTP}</b><small>${t("every mode")}</small></div>
    <div><span>${t("Max win")}</span><b>${x(MAX_WIN)}</b><small>${t("of the base bet, in every mode")} · ${money(MAX_WIN)}</small></div>
    <div><span>${t("Volatility")}</span><b>${t("High")}</b><small>${t("the cell multipliers carry the big wins")}</small></div>
  </div>
  <p class="fine">${t("The expected return is calculated over many plays. A round's total win is capped at the max win; once the cap is reached the round ends and any remaining feature is void.")}</p>
</section>

<section>
  <h4>${t("Game modes")}</h4>
  <table class="modes">
    <tr><th>${t("Mode")}</th><th>${t("Cost")}</th><th>${t("What you get")}</th></tr>
    <tr><td>${t("Base game")}</td><td>${x(1)} <em>${money(1)}</em></td><td>${t("One spin. PEARL DIVE, BEACH LUAU and MIDNIGHT ERUPTION trigger naturally from White Pearls and Black Pearls.")} ${t("RTP ")}${RTP}.</td></tr>
    ${modeRows}
  </table>
  <p class="fine">${t("All are chosen from the Bonus panel, which shows the exact price at your bet before anything is charged, and every choice asks you to confirm before it starts. HAPPY HOUR and LAVA SURGE, once activated, stay on until you turn them off.")} ${t("The max win is")} ${x(MAX_WIN)} ${t("the base bet in every mode, bought bonuses included.")}</p>
</section>

<section>
  <h4>${t("Paytable")}</h4>
  <p class="fine">${t("Pays by cluster size: 5 to 14, and 15 or more matching symbols touching horizontally or vertically. Multiples of the total bet and the amount at your current bet, before the cluster's multiplier. There is no wild symbol.")}</p>
  <div class="paytable">${payRows}</div>
</section>

<section>
  <h4>${t("Cell multipliers")}</h4>
  <div class="prow"><div class="ptile multi"><span>x8</span><small>CELL</small></div><div class="pname">${t("Cell multipliers")}</div>
    <div class="ptext">${t(`Every cell has its own multiplier. It starts at x1 and doubles each time a win or a feature hits that cell, up to ${x(CELL_MAX)}. The multiplier belongs to the cell, not the symbol: whatever tumbles into the cell takes it on. A cluster's multiplier is the SUM of the multipliers of its cells that are at x2 or more; if none are, the cluster pays x1. In the base game the cells reset every spin; in BEACH LUAU and MIDNIGHT ERUPTION they keep their multipliers for the whole bonus.`)}</div></div>
</section>

<section>
  <h4>${t("Feature symbols")}</h4>
  <p class="fine">${t("Cluster wins always come first: whenever the board holds a cluster, it is paid and the board refills before any feature fires. Only when no cluster is left does the next feature fire: all Lava Flows together, otherwise one Hermit Crab or Golden Crab, otherwise one Coconut Cannon (reel by reel, top to bottom). The board refills after each, and is checked for clusters again before the next feature. Feature symbols do not form clusters.")}</p>
  ${special("ZP", "Coconut Cannon", "Blasts its 3x3 area: its own cell and the 8 around it double their multipliers, and the paying symbols there burn - they clear, feeding their doubled multipliers into any cluster they were part of. Only paying symbols burn: tokens, crabs and Lava Flows inside the 3x3 keep their place, but their cells still double. A second Coconut Cannon inside its 3x3 is not burned either: its cell doubles and it then fires its own dig, so Coconut Cannons can chain. It does not appear in PEARL DIVE.", social, t)}
  ${special("ST", "Hermit Crab", "Eats one paying symbol, picked at random among the paying symbols on the board: every cell holding it doubles and burns, and so does the crab's own cell. In PEARL DIVE it stays for the rest of the bonus once it lands, and on every spin - the one it lands on included - it collects every Golden Pearl in its 8 neighbours, adding their values to its own total; collected Golden Pearls leave the board. Moles never collect other crabs. A Golden Pearl next to two or more crabs is collected by every one of them, so it counts once for each mole, and then leaves the board.", social, t)}
  ${special("GT", "Golden Crab", "Every paying symbol on the board doubles and burns, and so does the crab's own cell. In PEARL DIVE, on the spin it lands, it collects every Golden Pearl on the whole board (Golden Pearls already there and Golden Pearls landing that spin), adding their values to its own total; collected Golden Pearls leave the board. It never collects other crabs. After that it stays on the board with its total for the rest of the bonus and collects nothing more. A Golden Pearl it takes that a Hermit Crab also collects counts for both of them.", social, t)}
  ${special("GP", "Lava Flow", `The biggest single event. It rolls a multiplier - ${list([...PUMP.BUSHEL, ...PUMP.WAGON, ...PUMP.TRUCKLOAD])} - or MAX. A multiplier: every cell in its column is multiplied by it (up to ${x(CELL_MAX)}) and the paying symbols in the column burn. MAX: every cell in the column becomes a MAX cell, and any cluster that includes a MAX cell pays the max win; in BEACH LUAU and MIDNIGHT ERUPTION, MAX cells stay for the rest of the bonus. All Lava Flows on the board fire together, each on its own column. In PEARL DIVE (never more than one per column) it rolls ${x(2)} to ${x(64)} and multiplies every Golden Pearl in its column and every crab there with a total above zero, before the crabs collect; then it leaves.`, social, t)}
  ${special("FDA", "Golden Pearls", `PEARL DIVE only. Sticky prizes. Each one shows its value: ${list(DROPS.green)}, ${list(DROPS.amber)} or ${list(DROPS.red)}.`, social, t)}
</section>

<section>
  <h4>${t("Scatters")}</h4>
  ${special("BS", "White Pearl", "Appears anywhere. Tokens are counted on the board a base spin ends on, and decide the bonus in this order: 3 or more Black Pearls start MIDNIGHT ERUPTION; otherwise 4 or more White Pearls start BEACH LUAU; otherwise 3 or more tokens with at least one Black Pearl among them start MIDNIGHT ERUPTION; otherwise exactly 3 White Pearls start PEARL DIVE. During BEACH LUAU and MIDNIGHT ERUPTION, a free spin that ends with 3 or more of them on the board adds 5 free spins; in PEARL DIVE, each one that lands adds 5 spins to the counter. It does not form clusters and has no value of its own.", social, t)}
  ${special("DS", "Black Pearl", "Darker and rare. 3 or more in the base game (or in a HAPPY HOUR spin) start MIDNIGHT ERUPTION, whatever else is on the board. With 1 or 2 of them, 3 or more tokens of both kinds together start MIDNIGHT ERUPTION - unless 4 or more of them are White Pearls: that starts BEACH LUAU. It does not form clusters and has no value of its own.", social, t)}
</section>

<section>
  <h4>${t("Bonuses")}</h4>
  <p><b>PEARL DIVE</b> — ${t("Exactly 3 White Pearls and no Black Pearl, or bought. A Golden Pearl collection game with its own spin counter; no cell multipliers. It opens with 3 Golden Pearls already on the board and 3 spins, and the counter shows the spins remaining, the one being played included: 3/3, then 2/3, then 1/3. Every spin uses one, and any spin that lands something new (a pearl or a feature) sets the spins back to 3 if fewer were left - the counter returns to 3/3. A White Pearl can land in an empty cell: it adds 5 spins on top, then leaves. The bonus ends when no spins are left, or when every cell is filled. Hermit Crabs stay once they land and collect the Golden Pearls next to them on every spin; a Golden Crab collects every Golden Pearl on the board on the spin it lands, then stays with its total. A Golden Pearl collected by several crabs counts for each of them. Lava Flows multiply Golden Pearls and crabs in their column. At the end you win the total of every Golden Pearl left plus every mole's total, times the bet, capped at the max win.")}</p>
  <p><b>BEACH LUAU</b> — ${t("4 or more White Pearls (with fewer than 3 Black Pearls), or bought. 10 free spins with sticky cell multipliers: a cell that reached x8 keeps x8 into the next spin and keeps growing.")}</p>
  <p><b>MIDNIGHT ERUPTION</b> — ${t("3 or more Black Pearls; or 3 or more tokens of both kinds together with fewer than 4 White Pearls (such as 2 White Pearls and 1 Black Pearl); or bought. 10 free spins with sticky cell multipliers, every cell starting at x4, and Lava Flows landing far more often. The biggest bonus in the game.")}</p>
  <p>${t("Re-triggers: in BEACH LUAU and MIDNIGHT ERUPTION, a free spin that ends with 3 or more White Pearls on the board adds 5 free spins (up to 60 free spins in all). In PEARL DIVE, every White Pearl that lands adds 5 spins to the counter. No bonus can start inside another.")}</p>
  <p class="fine">${t("Bonuses are played at the bet of the triggering spin. Every round is decided in full the moment it is placed. If the connection drops, reload the game: you can then Continue the round from its start or Skip straight to its result, and it is settled and paid either way.")}</p>
</section>

<section>
  <h4>${t("How to play")}</h4>
  <table class="guide">
    <tr><td><b>${t("Spin")}</b></td><td>${t("The round arrow button at the right of the bar. Plays one round at the current bet; the spacebar does the same. While a round plays the button is locked, so a round can never be started twice; click the board to hurry the round along (every winning cluster is still shown in full).")}</td></tr>
    <tr><td><b>− / +</b></td><td>${t("Lowers or raises the bet through every level offered by the server. The Bonus panel has its own − / + for the same bet.")}</td></tr>
    <tr><td><b>${t("Bonus")}</b></td><td>${t("Opens the Bonus panel: buy a bonus (PEARL DIVE, BEACH LUAU, MIDNIGHT ERUPTION) or turn on a special spin (HAPPY HOUR, LAVA SURGE). Press a card's button, then press Confirm (it shows the total charge) to start it; a special spin stays on - the bar shows its price a spin - until you turn it off on its card or the pill over the bar. The ✕ closes the panel.")}</td></tr>
    <tr><td><b>${t("Auto")}</b></td><td>${t("The play arrow button. Plays a chosen number of rounds one after another at the current bet (with HAPPY HOUR or LAVA SURGE on, at that spin's price). You confirm the number and the price a round before it starts; press it again to stop. It also stops when the balance can't cover the next round.")}</td></tr>
    <tr><td><b>${t("Rapid")}</b></td><td>${t("The lightning bolt button. Shortens the reel spin and win animations. Results are unaffected.")}</td></tr>
    <tr><td><b>${t("Info")}</b></td><td>${t("The three-line button. Opens this page: the rules, the paytable and your recent rounds.")}</td></tr>
    <tr><td><b>${t("Audio")}</b></td><td>${t("The speaker button. Opens the Sound and Music volume sliders and the Mute all sound switch, which turns every sound in the game off (effects, music, bonuses and big wins) until you press it again. Sliding one bar all the way left silences just that one. Settings are remembered on this device.")}</td></tr>
    <tr><td><b>${t("Close")}</b></td><td>${t("The ✕ on this page, the Bonus panel and other pop-ups closes them; the Escape key does the same.")}</td></tr>
    <tr><td><b>${t("Continue / Skip")}</b></td><td>${t("Shown when you come back to a round that was not finished (a reload or a lost connection). Continue plays the round from its start; Skip settles it at once and shows what it won.")}</td></tr>
    <tr><td><b>${t("Play / Play again")}</b></td><td>${t("In a replay of a past round: Play shows the round as it happened, and Play again shows it once more. A replay never places a bet.")}</td></tr>
    <tr><td><b>${t("Reload")}</b></td><td>${t("Shown with a connection or server message: reloads the game and finishes any round left open.")}</td></tr>
    <tr><td><b>${t("Win / Balance")}</b></td><td>${t("The bar shows your balance in the token you are playing with, and the current round's win while there is one. The balance is always the amount the server reports.")}</td></tr>
  </table>
</section>

<section>
  <p class="legal">${t("Malfunction voids all wins and plays. A consistent internet connection is required. In the event of a disconnection, reload the game to finish any uncompleted rounds. The expected return is calculated over many plays. The game display is not representative of any physical device and is for illustrative purposes only. Winnings are settled according to the amount received from the Remote Game Server and not from events within the web browser. TM and © 2026 Engine.")}</p>
</section>`;
    return html;
  }

  return { render, T, PAYS, TIERS, NAMES, RTP, MAX_WIN };
})();
