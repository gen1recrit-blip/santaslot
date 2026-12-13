"""Replay a Mr. & Mrs. Claus book from its events alone, the way a client would, and check every rule.

walk(book, mode) -> dict of facts about the book (features met, counts) and a list of rule violations.
The replay keeps the padded board (7 x 7) and the cell values and checks, event by event:
  reveal        board shape; base spin starts on a clean grid (but for the Miracle's x150)
  clausTouch    directly after the first reveal of a base spin; every `from` cell on the board is listed and
                is a card; `to` is a high; a W is never converted; the next event is a winInfo that pays a
                cluster of `to` holding a converted cell
  winInfo       every position holds the win's symbol or a W (at least one non-wild); size >= 5; cells are
                connected; win == paytable x mult (hundredths, capped); mult == sum of the cell values (1 when 0)
  lineMults     with step: drops are exactly the cells of the wins just paid (once each), each value is in
                that step's Light Up table, step == min(paying boards so far this spin, 4), never in The
                Blizzard; without step: the Miracle's x150 on all 35 cells before the reveal, or the opened
                presents right after enterBonus "christmas"
  iceGrow       The Blizzard only: +5 on exactly the valued cells under the next winInfo's clusters
  booster       each one sits on an M of that value; cells = itself + edge neighbours that are no scatter
  tumbleBoard   exploding == cells of the wins just paid + the booster cells; then the column refill
  gridMults     every snapshot equals the replayed grid
  triggers      BS / ES counts on the board the base cascade ended on match the freeSpinTrigger /
                extremeTrigger / enterBonus reason and totalFs; retriggers add 5 / 7 / 10
  totals        updateTumbleWin, setWin, setTotalWin, freeSpinEnd, finalWin, payoutMultiplier
"""
import io, json
import zstandard

PAYTABLE = {
    "H2": (0.8, 1.6, 3.2, 8.0, 20.0, 60.0), "H3": (0.8, 1.2, 2.4, 6.0, 16.0, 48.0),
    "H4": (0.4, 1.2, 2.0, 4.8, 12.0, 36.0), "H6": (0.4, 0.8, 1.6, 4.0, 10.0, 28.0),
    "H7": (0.4, 0.8, 1.2, 3.2, 8.0, 20.0), "L6": (0.4, 0.4, 0.8, 1.6, 4.0, 10.0),
    "L7": (0.4, 0.4, 0.8, 1.2, 3.2, 8.0), "L8": (0.4, 0.4, 0.4, 1.2, 2.8, 7.2),
    "L9": (0.4, 0.4, 0.4, 0.8, 2.4, 6.0), "L10": (0.4, 0.4, 0.4, 0.8, 2.0, 4.8),
}
CARDS = ("L6", "L7", "L8", "L9", "L10"); HIGHS = ("H2", "H3", "H4", "H6", "H7")
LIGHT_UP = None   # set by the caller (from the game config) - {step: {value: weight}}
WINCAP = 1000000
R, C = 7, 5


def tier(n):
    return 0 if n == 5 else 1 if n == 6 else 2 if n <= 8 else 3 if n <= 11 else 4 if n <= 15 else 5


def read_books(path, limit=0):
    with open(path, "rb") as fh:
        rd = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh, read_across_frames=True), encoding="utf-8")
        for n, line in enumerate(rd):
            if limit and n >= limit:
                break
            if line.strip():
                yield json.loads(line)


def read_books_raw(path, limit=0):
    """(raw line, book) pairs: the raw text is for plain substring scans (a removed feature's name)."""
    with open(path, "rb") as fh:
        rd = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(fh, read_across_frames=True), encoding="utf-8")
        for n, line in enumerate(rd):
            if limit and n >= limit:
                break
            if line.strip():
                yield line, json.loads(line)


def read_lut(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                i, w, p = line.split(",")
                out[int(i)] = (int(w), int(p))
    return out


def win_fields(w):
    if isinstance(w, list):
        return w[0], w[1], w[2], [tuple(p) for p in w[3]], w[5]
    return w["symbol"], w["kind"], w["win"], [(p["reel"], p["row"]) for p in w["positions"]], w["meta"]["multiplier"]


def connected(cells):
    cells = set(cells); start = next(iter(cells)); seen = {start}; stack = [start]
    while stack:
        r, c = stack.pop()
        for q in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if q in cells and q not in seen:
                seen.add(q); stack.append(q)
    return len(seen) == len(cells)


def walk(book, mode, strict=True):
    f = {"bad": [], "spins_base": 0, "spins_free": 0, "touch": 0, "touch_win": 0, "touch_paid": 0,
         "wild_wins": 0, "wild_win_spins": 0, "shared_wild": 0, "wins": 0, "cover": 0, "max_step": 0,
         "steps": [0, 0, 0, 0, 0], "boosters": 0, "boosters_base": 0, "m_reveal_base": 0, "retriggers": 0,
         "ice": 0, "bonus": None, "total_fs": None, "trigger_bs": None, "trigger_es": None, "wincap": False,
         "toss": 0, "together": 0, "w_on_reveal": 0, "touch_from": None, "touch_to": None, "touch_cells": 0,
         "open_presents": 0, "paying_spins_base": 0, "base_win": 0, "free_win": 0, "wild_converted": 0,
         "spin_steps": [], "first_reveal_bs": None, "events": len(book["events"]), "booster_max_base": 0,
         "free_spins_played": 0, "miracle_pays": None, "mvals": {}, "wild_base": 0,
         # the Star Wild as a player sees it: W cells showing on the base spin's first board / at any time
         # in the base spin (a tumble can bring one in); the trigger as played; Light Up events
         "w_first_board": 0, "w_seen_base": False, "trigger": None, "step_events": 0, "step_max_event": 0,
         "blizzard_step_events": 0, "blizzard_spins": 0, "free_w_spins": 0}
    bad = f["bad"].append
    evs = book["events"]
    board = None; grid = [[0.0] * C for _ in range(R)]
    gametype = "basegame"; bonus = None
    pending_cells = set()       # cells flagged to leave: paid clusters + booster cells
    last_wins = []              # the wins of the last winInfo (for the lineMults / iceGrow checks)
    pay_boards = 0; spin_win = 0; total = 0; free_total = 0; tot_fs = 0; fs_played = 0
    spin_wild = False; expect_touch_pay = None; first_reveal = True; spin_max_step = 0
    def close_spin():
        nonlocal spin_max_step
        if board is not None:
            f["spin_steps"].append((gametype, min(pay_boards, 4), spin_win))
    for i, e in enumerate(evs):
        t = e["type"]
        if e.get("index") != i:
            bad(f"index {e.get('index')} at {i}")
        if expect_touch_pay is not None and t != "winInfo":
            bad("clausTouch not followed by winInfo"); expect_touch_pay = None
        if t == "reveal":
            close_spin()
            board = [[dict(s) for s in col] for col in e["board"]]
            if len(board) != R or any(len(col) != C + 2 for col in board):
                bad("board shape")
            gametype = e["gameType"]
            pending_cells = set(); last_wins = []; pay_boards = 0; spin_win = 0; spin_wild = False
            if gametype == "basegame":
                f["spins_base"] += 1
                if mode != "miracle" and any(v for col in grid for v in col):
                    bad("base spin starts on a valued grid")
                f["m_reveal_base"] += sum(1 for col in board for s in col[1:-1] if s["name"] == "M")
                n_w = sum(1 for col in board for s in col[1:-1] if s["name"] == "W")
                f["w_first_board"] += n_w
                if n_w: f["w_seen_base"] = True
                if first_reveal:
                    f["first_reveal_bs"] = (sum(1 for col in board for s in col[1:-1] if s["name"] == "BS"),
                                            sum(1 for col in board for s in col[1:-1] if s["name"] == "ES"))
            else:
                f["spins_free"] += 1; fs_played += 1
                if bonus is not None and bonus.startswith("extreme"): f["blizzard_spins"] += 1
                if any(s["name"] == "W" for col in board for s in col[1:-1]): f["free_w_spins"] += 1
            first_reveal = False
            for col in board:
                for s in col:
                    n = s["name"]
                    if n == "W":
                        f["w_on_reveal"] += 1
                        if s != {"name": "W", "wild": True}: bad(f"W shape {s}")
                    elif n == "M":
                        if list(s) != ["name", "booster", "multiplier"] or s["booster"] is not True: bad(f"M shape {s}")
                    elif n == "BS":
                        if s != {"name": "BS", "scatter": True}: bad(f"BS shape {s}")
                    elif n == "ES":
                        if s != {"name": "ES", "scatter_extreme": True}: bad(f"ES shape {s}")
                    elif s != {"name": n} or n not in PAYTABLE:
                        bad(f"symbol shape {s}")
        elif t == "clausTouch":
            f["touch"] += 1; f["touch_from"], f["touch_to"] = e["from"], e["to"]; f["touch_cells"] = len(e["positions"])
            if evs[i - 1]["type"] != "reveal" or gametype != "basegame" or f["spins_base"] != 1 or mode == "miracle":
                bad("clausTouch not right after the first base reveal")
            if e["from"] not in CARDS or e["to"] not in HIGHS:
                bad("clausTouch symbols")
            cells = [(p["reel"], p["row"]) for p in e["positions"]]
            want = [(r, c) for r in range(R) for c in range(1, C + 1) if board[r][c]["name"] == e["from"]]
            if sorted(cells) != sorted(want):
                bad("clausTouch positions are not every copy of `from`")
            for r, c in cells:
                if board[r][c]["name"] == "W":
                    f["wild_converted"] += 1; bad("clausTouch converts a W")
                board[r][c] = {"name": e["to"]}
            expect_touch_pay = (e["to"], set(cells))
        elif t == "wallDrop":
            if e["kind"] == "cover":
                f["cover"] += 1
                cells = {(p["reel"], p["row"]) for p in e["positions"]}
                want = {(r, c) for r in range(R) for c in range(1, C + 1) if board[r][c]["name"] not in ("BS", "ES")}
                if cells != want or any(board[r][c]["name"] != "M" for r, c in cells):
                    bad("cover cells")
            elif e["kind"] == "toss":
                f["toss"] += 1; bad("toss event")
            else:
                bad(f"wallDrop kind {e['kind']}")
        elif t == "together":
            f["together"] += 1; bad("together event")
        elif t == "iceGrow":
            f["ice"] += 1
            if bonus is None or not bonus.startswith("extreme") or gametype != "freegame":
                bad("iceGrow outside The Blizzard")
            nxt = evs[i + 1]
            if nxt["type"] != "winInfo":
                bad("iceGrow not before winInfo")
            else:
                under = {p for w in nxt["wins"] for p in win_fields(w)[3]}
                want = sorted((r, c) for r, c in under if grid[r][c - 1] > 0)
                got = sorted((g["reel"], g["row"]) for g in e["grows"])
                if got != want:
                    bad("iceGrow cells are not the frozen cells under the wins")
            for g in e["grows"]:
                if g["add"] != 5: bad("iceGrow add")
                grid[g["reel"]][g["row"] - 1] = round(grid[g["reel"]][g["row"] - 1] + g["add"], 2)
                if abs(grid[g["reel"]][g["row"] - 1] - g["mult"]) > 1e-9: bad("iceGrow mult")
            if e["gridMults"] != grid: bad("iceGrow gridMults")
        elif t == "winInfo":
            pay_boards += 1
            step_total = 0; cell_use = {}
            last_wins = []
            for w in e["wins"]:
                sym, size, win, cells, mult = win_fields(w)
                last_wins.append((sym, cells))
                f["wins"] += 1
                names = [board[r][c]["name"] for r, c in cells]
                if sym not in PAYTABLE or size != len(cells) or size < 5 or len(set(cells)) != size:
                    bad(f"win size/symbol {sym} {size}")
                if any(n not in (sym, "W") for n in names) or sym not in names:
                    bad(f"win cells do not hold {sym}/W: {names}")
                if not connected(cells):
                    bad("win cells not connected")
                if "W" in names:
                    f["wild_wins"] += 1; spin_wild = True
                for cell in cells:
                    cell_use[cell] = cell_use.get(cell, 0) + 1
                s = round(sum(grid[r][c - 1] for r, c in cells), 2)
                want_mult = s if s > 0 else 1
                if abs(mult - want_mult) > 1e-9:
                    bad(f"win mult {mult} != {want_mult}")
                want = round(PAYTABLE[sym][tier(size)] * want_mult * 100)
                if win != min(want, WINCAP):
                    bad(f"win {win} != {want}")
                step_total += want
            for cell, n in cell_use.items():
                if n > 1:
                    f["shared_wild"] += 1
                    if board[cell[0]][cell[1]]["name"] != "W": bad("a non-wild cell in two clusters")
            if e["totalWin"] != min(step_total, WINCAP):
                bad(f"winInfo totalWin {e['totalWin']} != {step_total}")
            if expect_touch_pay is not None:
                to, conv = expect_touch_pay
                paid = [w for w in map(win_fields, e["wins"]) if w[0] == to and conv & set(w[3])]
                if not paid: bad("the Touch made no paying cluster of `to` with a converted cell")
                else: f["touch_paid"] += 1
                expect_touch_pay = None
            spin_win += step_total; total += step_total
            if gametype == "freegame": free_total += step_total
            pending_cells |= {p for _, cells in last_wins for p in cells}
            f["steps"][min(pay_boards, 4)] += 1
            f["max_step"] = max(f["max_step"], min(pay_boards, 4))
        elif t == "updateTumbleWin":
            if e["amount"] != min(spin_win, WINCAP): bad(f"updateTumbleWin {e['amount']} != {spin_win}")
        elif t == "lineMults":
            if "step" in e:
                f["step_events"] += 1; f["step_max_event"] = max(f["step_max_event"], e["step"])
                if bonus is not None and bonus.startswith("extreme") and gametype == "freegame":
                    f["blizzard_step_events"] += 1
                    bad("cluster drop in The Blizzard")
                if evs[i - 1]["type"] != "updateTumbleWin": bad("cluster-drop lineMults not after updateTumbleWin")
                want_step = min(pay_boards, 4)
                if e["step"] != want_step or type(e["step"]) is not int: bad(f"step {e['step']} != {want_step}")
                cells = sorted((d["reel"], d["row"]) for d in e["drops"])
                if cells != sorted({p for _, cs in last_wins for p in cs}): bad("drops are not the paid cells (once each)")
                table = LIGHT_UP[e["step"]] if LIGHT_UP else None
                for d in e["drops"]:
                    if table is not None and d["mult"] not in table: bad(f"drop value {d['mult']} not in step {e['step']} table")
                    grid[d["reel"]][d["row"] - 1] = round(grid[d["reel"]][d["row"] - 1] + d["mult"], 2)
            else:
                prev = evs[i - 1]["type"] if i else "<start>"
                if prev == "<start>" and mode == "miracle":
                    if len(e["drops"]) != 35 or any(d["mult"] != 150 for d in e["drops"]): bad("miracle drops")
                elif prev == "enterBonus" and evs[i - 1].get("reason") == "christmas":
                    f["open_presents"] = len(e["drops"])
                    if not 5 <= len(e["drops"]) <= 8 or any(not 5 <= d["mult"] <= 100 for d in e["drops"]): bad("opened presents")
                else:
                    bad(f"lineMults without step after {prev}")
                for d in e["drops"]:
                    grid[d["reel"]][d["row"] - 1] = round(grid[d["reel"]][d["row"] - 1] + d["mult"], 2)
            if e["gridMults"] != grid: bad("lineMults gridMults")
            if any(type(v) is not float for col in e["gridMults"] for v in col): bad("gridMults not floats")
        elif t == "booster":
            for b in e["boosters"]:
                f["boosters"] += 1
                if gametype == "basegame":
                    f["boosters_base"] += 1; f["booster_max_base"] = max(f["booster_max_base"], b["mult"])
                ctx = "base" if gametype == "basegame" else {"standard": "snowed in", "christmas": "christmas morning"}.get(bonus, "the blizzard")
                if not f["cover"] or gametype != "basegame" or evs[i - 1]["type"] != "wallDrop":
                    f["mvals"][(ctx, b["mult"])] = f["mvals"].get((ctx, b["mult"]), 0) + 1
                r, c = b["reel"], b["row"]
                s = board[r][c]
                if s["name"] != "M" or s["multiplier"] != b["mult"]: bad(f"booster not on an M of {b['mult']}")
                want = [(r, c)] + [(rr, cc) for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                                   if 0 <= rr < R and 1 <= cc <= C and board[rr][cc]["name"] not in ("BS", "ES")]
                got = [(p["reel"], p["row"]) for p in b["cells"]]
                if got != want: bad("booster cells")
                for rr, cc in got:
                    grid[rr][cc - 1] = round(grid[rr][cc - 1] + b["mult"], 2)
                    pending_cells.add((rr, cc))
            want_m = {(r, c) for r in range(R) for c in range(1, C + 1) if board[r][c]["name"] == "M"}
            if {(b["reel"], b["row"]) for b in e["boosters"]} != want_m: bad("booster event does not list every M")
            if e["gridMults"] != grid: bad("booster gridMults")
        elif t == "tumbleBoard":
            got = {(p["reel"], p["row"]) for p in e["explodingSymbols"]}
            if got != pending_cells: bad("tumbleBoard exploding != paid cells + booster cells")
            if any(board[r][c]["name"] in ("BS", "ES") for r, c in got): bad("a scatter leaves the board")
            for r in range(R):
                gone = {c for rr, c in got if rr == r}
                if len(e["newSymbols"][r]) != len(gone): bad("newSymbols count")
                board[r] = [dict(s) for s in e["newSymbols"][r]] + [s for c, s in enumerate(board[r]) if c not in gone]
                if len(board[r]) != C + 2: bad("column length after tumble")
            pending_cells = set(); last_wins = []
            if gametype == "basegame" and any(s["name"] == "W" for col in board for s in col[1:-1]):
                f["w_seen_base"] = True
        elif t == "setWin":
            if e["amount"] != min(spin_win, WINCAP): bad("setWin")
            if pending_cells: bad("setWin with paid cells still on the board")
        elif t == "setTotalWin":
            if e["amount"] != min(total, WINCAP): bad("setTotalWin")
            if gametype == "basegame":
                f["base_win"] = spin_win
                if spin_win > 0: f["paying_spins_base"] += 1
            if spin_wild:
                f["wild_win_spins"] += 1
                if gametype == "basegame": f["wild_base"] += 1
        elif t == "wincap":
            f["wincap"] = True
            if e["amount"] != WINCAP or total < WINCAP: bad("wincap event")
        elif t == "freeSpinTrigger":
            n_bs = sum(1 for col in board for s in col[1:-1] if s["name"] == "BS")
            n_es = sum(1 for col in board for s in col[1:-1] if s["name"] == "ES")
            f["trigger_bs"], f["trigger_es"] = n_bs, n_es
            tot_fs = e["totalFs"]; f["total_fs"] = tot_fs
            want_pos = sorted((r, c) for r in range(R) for c in range(1, C + 1) if board[r][c]["name"] == "BS")
            if sorted((p["reel"], p["row"]) for p in e["positions"]) != want_pos: bad("freeSpinTrigger positions")
        elif t == "extremeTrigger":
            want_pos = sorted((r, c) for r in range(R) for c in range(1, C + 1) if board[r][c]["name"] == "ES")
            if sorted((p["reel"], p["row"]) for p in e["positions"]) != want_pos: bad("extremeTrigger positions")
        elif t == "enterBonus":
            bonus = e["reason"]; f["bonus"] = bonus
            n_bs, n_es = f["trigger_bs"], f["trigger_es"]
            spins = {3: 10, 4: 12}.get(n_bs, 15)
            want = ("extreme_direct", 17) if n_es >= 2 else ("extreme_upgrade", spins) if n_es == 1 and n_bs >= 3 else \
                   ("christmas", spins) if n_bs >= 4 else ("standard", 10) if n_bs == 3 else (None, 0)
            if (bonus, tot_fs) != want: bad(f"bonus {bonus}/{tot_fs} with {n_bs} BS {n_es} ES")
            f["trigger"] = (bonus, n_bs, n_es, tot_fs)
            if bonus.startswith("extreme") != (evs[i - 1]["type"] == "extremeTrigger"): bad("extremeTrigger missing")
            grid = [[0.0] * C for _ in range(R)]
        elif t == "updateFreeSpin":
            if e["amount"] != fs_played or e["total"] != tot_fs: bad("updateFreeSpin")
        elif t == "freeSpinRetrigger":
            f["retriggers"] += 1
            n_bs = sum(1 for col in board for s in col[1:-1] if s["name"] == "BS")
            add = {3: 5, 4: 7}.get(n_bs, 10)
            if n_bs < 3 or e["totalFs"] != tot_fs + add: bad("retrigger spins")
            tot_fs = e["totalFs"]
        elif t == "freeSpinEnd":
            if e["amount"] != min(free_total, WINCAP): bad("freeSpinEnd amount")
            if not f["wincap"] and fs_played != tot_fs: bad(f"bonus played {fs_played} of {tot_fs} spins")
        elif t == "finalWin":
            if e["amount"] != min(total, WINCAP) or e["amount"] != book["payoutMultiplier"]: bad("finalWin")
        else:
            bad(f"unknown event {t}")
    close_spin()
    f["free_win"] = free_total; f["free_spins_played"] = fs_played; f["final_fs"] = tot_fs
    if f["touch"]:
        f["touch_win"] = f["base_win"]
    if mode == "miracle":
        f["miracle_pays"] = f["wins"] > 0
    if evs[-1]["type"] != "finalWin": bad("book does not end on finalWin")
    if list(book.keys()) != ["id", "payoutMultiplier", "events", "criteria", "baseGameWins", "freeGameWins"]:
        bad(f"book keys {list(book.keys())}")
    if book["payoutMultiplier"] % 10: bad("payout not a multiple of 0.1x")
    return f
