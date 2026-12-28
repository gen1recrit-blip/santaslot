// money for a test: window.CUR_ = [currency, bet, balance]
(() => { const [c, bet, bal] = window.CUR_ || ['XSC', 100, 1234567.89], G = SS.game; SS.money.currency(c, c[0] === 'X'); G.ses.bets = [bet / 10, bet, bet * 10]; SS.bank.bal = G.bal = bal; G.setBet(1); G.paint(); return G.bar.st.balance + ' | ' + G.bar.st.bet; })()
