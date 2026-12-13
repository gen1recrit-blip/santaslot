"""Executables for Mr. & Mrs. Claus: the Present Multi, the Present Avalanche, the Cluster Drops with
Light Up, the opened presents, the Miracle, the frozen cells, Mrs. Claus's Touch, the bonus triggers and
the forced Blizzard boards."""

import random
from game_calculations import GameCalculations
from game_events import (
    booster_event,
    wall_drop_event,
    line_mults_event,
    extreme_trigger_event,
    ice_grow_event,
    claus_touch_event,
)
from src.calculations.cluster import Cluster
from src.calculations.statistics import get_random_outcome
from src.events.events import (
    reveal_event,
    fs_trigger_event,
    enter_bonus_event,
)


class GameExecutables(GameCalculations):
    """Executable functions for the booster, trigger, and bonus mechanics."""

    # ------------------------------------------------------------------ helpers
    def is_blizzard(self) -> bool:
        return self.gametype == self.config.freegame_type and self.bonus_type.startswith("extreme")

    def is_scatter(self, sym) -> bool:
        return sym.check_attribute("scatter", "scatter_extreme")

    # ------------------------------------------------------------------ board / forcing
    def draw_board(self, emit_event: bool = True, trigger_symbol: str = "scatter") -> None:
        """Extend the engine draw to force Blizzard boards when the criteria demands it."""
        conds = self.get_current_distribution_conditions()
        if self.gametype == self.config.basegame_type and conds.get("force_extreme", False):
            style = get_random_outcome(conds["extreme_trigger_style"])
            if style == "direct":
                n_bs = get_random_outcome({0: 60, 1: 25, 2: 15})
                self.force_claus_board(n_bs, self.config.extreme_direct_count)
            else:
                n_bs = get_random_outcome(conds["scatter_triggers"])
                self.force_claus_board(n_bs, 1)
            if emit_event:
                reveal_event(self)
        else:
            super().draw_board(emit_event, trigger_symbol)

    def force_claus_board(self, n_bs: int, n_es: int) -> None:
        """Force a base board holding exactly n_bs Jolly and n_es Frost Scatters."""
        conds = self.get_current_distribution_conditions()
        reelstrip_id = get_random_outcome(conds["reel_weights"][self.gametype])
        bs_stops = self.get_syms_on_reel(reelstrip_id, "scatter")
        es_stops = self.get_syms_on_reel(reelstrip_id, "scatter_extreme")
        es_reels = [r for r in range(self.config.num_reels) if len(es_stops[r]) > 0]
        assert len(es_reels) >= n_es, f"strip {reelstrip_id} does not hold ES on {n_es} reels"

        for _ in range(200):
            force_positions = {}
            for r in random.sample(es_reels, n_es):
                force_positions[r] = random.choice(es_stops[r])
            bs_reels = [
                r for r in range(self.config.num_reels) if len(bs_stops[r]) > 0 and r not in force_positions
            ]
            if len(bs_reels) < n_bs:
                continue
            for r in random.sample(bs_reels, n_bs):
                force_positions[r] = random.choice(bs_stops[r])

            self.force_board_from_reelstrips(reelstrip_id, dict(sorted(force_positions.items())))
            self.get_special_symbols_on_board()
            if (
                self.count_special_symbols("scatter") == n_bs
                and self.count_special_symbols("scatter_extreme") == n_es
            ):
                return
        raise RuntimeError(f"could not force a Blizzard board ({n_bs} BS, {n_es} ES) on {reelstrip_id}")

    # ------------------------------------------------------------------ Present Avalanche
    def apply_wall_events(self) -> None:
        """After the board is drawn and before it is revealed: the Avalanche where the criteria forces it."""
        conds = self.get_current_distribution_conditions()
        if self.gametype == self.config.basegame_type and conds.get("force_cover", False):
            self.cover_board()

    def cover_board(self) -> None:
        """Every cell but a scatter becomes a small Multi (cover_mult_values): each cell ends up the sum
        of its own value and its neighbours', and the board refills on them."""
        cells = [
            (r, c)
            for r in range(self.config.num_reels)
            for c in range(self.config.num_rows[r])
            if not self.is_scatter(self.board[r][c])
        ]
        for r, c in cells:
            sym = self.create_symbol("M")
            sym.assign_attribute({"multiplier": get_random_outcome(self.config.cover_mult_values)})
            self.board[r][c] = sym
        self.get_special_symbols_on_board()
        self.wall_event = ("cover", cells)
        self.record({"kind": len(cells), "symbol": "wallcover", "gametype": self.gametype})

    def emit_wall_event(self) -> None:
        if self.wall_event:
            kind, cells = self.wall_event
            wall_drop_event(self, kind, cells)
            self.wall_event = None

    # ------------------------------------------------------------------ Christmas Miracle / opened presents
    def miracle_drop(self) -> None:
        """Christmas Miracle: every cell starts at miracle_value (a lineMults event before the reveal)."""
        v = self.config.miracle_value
        drops = []
        for r in range(self.config.num_reels):
            for c in range(self.config.num_rows[r]):
                self.grid_mults[r][c] = round(self.grid_mults[r][c] + v, 2)
                drops.append((r, c, v))
        line_mults_event(self, drops)

    def open_presents(self) -> None:
        """Christmas Morning starts with 5 to 8 presents already open: values on that many cells (a
        lineMults event right after enterBonus)."""
        n = get_random_outcome(self.config.open_present_counts)
        cells = [(r, c) for r in range(self.config.num_reels) for c in range(self.config.num_rows[r])]
        drops = []
        for r, c in sorted(random.sample(cells, n)):
            v = get_random_outcome(self.config.open_present_values)
            self.grid_mults[r][c] = round(self.grid_mults[r][c] + v, 2)
            drops.append((r, c, v))
        line_mults_event(self, drops)

    # ------------------------------------------------------------------ Cluster Drops + Light Up
    def light_up_step(self) -> int:
        """The Light Up step of the board just paid: 1 for the spin's first paying board, 2 for the
        second, 3 for the third, 4 for the fourth and every one after."""
        return max(1, min(self.pay_step, self.config.light_up_max_step))

    def drop_line_mults(self) -> None:
        """Every cell of every cluster just paid gets a value from the step's Light Up table, added to
        what the cell holds. A wild shared by two clusters gets one drop, like any cell."""
        step = self.light_up_step()
        table = self.config.light_up[step]
        drops, seen = [], set()
        for win in self.win_data["wins"]:
            cells = [(p["reel"], p["row"]) for p in win["positions"]]
            for r, c in random.sample(cells, len(cells)):
                if (r, c) in seen:
                    continue
                seen.add((r, c))
                v = get_random_outcome(table)
                self.grid_mults[r][c] = round(self.grid_mults[r][c] + v, 2)
                drops.append((r, c, v))
        if drops:
            line_mults_event(self, drops, step=step)

    # ------------------------------------------------------------------ The Blizzard's ice
    def grow_ice(self, clusters: list) -> None:
        """Each frozen cell (value > 0: in The Blizzard only a Multi's burst leaves a value) under a
        winning cluster grows by ice_grow, once, before the clusters are paid."""
        cells = sorted({cell for _, cluster in clusters for cell in cluster if self.grid_mults[cell[0]][cell[1]] > 0})
        if not cells:
            return
        grows = []
        for r, c in cells:
            self.grid_mults[r][c] = round(self.grid_mults[r][c] + self.config.ice_grow, 2)
            grows.append((r, c, self.config.ice_grow, self.grid_mults[r][c]))
        ice_grow_event(self, grows)

    # ------------------------------------------------------------------ the Multi
    def find_boosters(self) -> list:
        return [
            (reel, row)
            for reel, column in enumerate(self.board)
            for row, sym in enumerate(column)
            if sym.check_attribute("booster")
        ]

    def mark_boosters(self) -> bool:
        """Burst every Multi on the board and leave its value behind.

        Each Multi takes itself and the four cells sharing an edge with it: those cells get its value
        ADDED to what they hold and are flagged to leave. Scatters are immune. This only flags and emits
        the booster event; the caller takes everything flagged - the paid clusters' symbols AND these
        cells - off the board in one tumble, so a Multi can never remove a cluster before it pays.
        """
        boosters = self.find_boosters()
        if not boosters:
            return False

        self.booster_details = []
        for reel, row in boosters:
            value = self.board[reel][row].get_attribute("multiplier")
            cells = [(reel, row)] + Cluster.get_neighbours(self.board, reel, row, [])
            hit = []
            for r, c in cells:
                target = self.board[r][c]
                if (r, c) != (reel, row) and self.is_scatter(target):
                    continue
                self.grid_mults[r][c] = round(self.grid_mults[r][c] + value, 2)
                target.explode = True
                hit.append({"reel": r, "row": c})
            self.booster_details.append({"reel": reel, "row": row, "mult": value, "cells": hit})

        booster_event(self)
        return True

    def flagged_positions(self) -> list:
        return [
            {"reel": r, "row": c}
            for r, column in enumerate(self.board)
            for c, sym in enumerate(column)
            if sym.explode
        ]

    def tumble_flagged(self) -> None:
        """Take every flagged symbol off the board in ONE tumble (the tumbleBoard event lists them)."""
        self.tumble_explode_positions = self.flagged_positions()
        self.tumble_game_board()

    # ------------------------------------------------------------------ Mrs. Claus's Touch
    def touch_pairs(self) -> dict:
        """{(card, high): weight} for every conversion that pays: turning every `card` on the board into
        `high` makes a cluster of `high` - converted cells, the highs already there and wilds, joined side
        to side - that is in the paytable and holds at least one converted cell."""
        R, C = self.config.num_reels, self.config.num_rows[0]
        names = [[sym.name for sym in column] for column in self.board]
        wild = [[sym.check_attribute("wild") for sym in column] for column in self.board]
        counts = {}
        for column in names:
            for name in column:
                if name in self.config.card_symbols:
                    counts[name] = counts.get(name, 0) + 1
        pairs = {}
        for card, n in counts.items():
            starts = [(r, c) for r in range(R) for c in range(C) if names[r][c] == card]
            for high, weight in self.config.touch_target_weights.items():
                seen = set()
                for start in starts:
                    if start in seen:
                        continue
                    seen.add(start)
                    stack, group = [start], 0
                    while stack:
                        r, c = stack.pop()
                        group += 1
                        for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                            if 0 <= rr < R and 0 <= cc < C and (rr, cc) not in seen and (
                                    names[rr][cc] == card or names[rr][cc] == high or wild[rr][cc]):
                                seen.add((rr, cc))
                                stack.append((rr, cc))
                    if (group, high) in self.config.paytable:
                        pairs[(card, high)] = n * weight
                        break
        return pairs

    def try_touch(self) -> bool:
        """Mrs. Claus's Touch, right after the first reveal of a base-game spin, before anything is paid.

        Rolled at the criteria's touch_chance (1 in the "touch" criteria, whose books the optimiser draws
        about 1 base spin in 60; 0 in the other plain base criteria; TOUCH_CHANCE_TRIGGER on the spin
        that triggers a bonus; never in the Miracle or a free spin). It ALWAYS pays: only pairs from
        touch_pairs() can be drawn; a board where no pair pays gets no Touch. Every copy of the card
        becomes the high symbol - a wild, a Multi or a scatter is never converted.
        """
        conds = self.get_current_distribution_conditions()
        chance = conds.get("touch_chance", 0.0)
        if self.gametype != self.config.basegame_type or chance <= 0 or random.random() >= chance:
            return False
        pairs = self.touch_pairs()
        if not pairs:
            return False
        source, target = get_random_outcome(pairs)
        cells = [
            (r, c)
            for r, column in enumerate(self.board)
            for c, sym in enumerate(column)
            if sym.name == source
        ]
        for r, c in cells:
            self.board[r][c] = self.create_symbol(target)
        self.get_special_symbols_on_board()
        claus_touch_event(self, source, target, cells)
        self.record({"kind": len(cells), "symbol": "touch", "gametype": self.gametype})
        self.touched = True
        return True

    # ------------------------------------------------------------------ bonus triggers
    def check_claus_triggers(self):
        """Return 'extreme', 'christmas', 'standard' or None for the base board the cascade ended on.

        The Blizzard: 2+ Frost Scatters (direct, 17 spins), or a Jolly trigger with 1+ Frost Scatter
        (upgrade, the trigger's own 10/12/15). Christmas Morning: 4+ Jolly Scatters (12; 5+ 15). Snowed
        In: exactly 3 (10). A trigger the criteria did not ask for forces a resimulation - which is what
        keeps a bought Snowed In at exactly 3 Jolly Scatters.
        """
        n_bs = self.count_special_symbols("scatter")
        n_es = self.count_special_symbols("scatter_extreme")
        trig_map = self.config.freespin_triggers[self.gametype]
        min_bs = min(trig_map.keys())
        bs_key = min(n_bs, max(trig_map.keys()))   # tumbles can bring more than the table's top tier
        conds = self.get_current_distribution_conditions()

        trigger = None
        if n_es >= self.config.extreme_direct_count:
            trigger = "extreme"
            self.bonus_type = "extreme_direct"
            self.tot_fs = self.config.extreme_direct_spins
        elif n_bs >= min_bs and n_es >= 1:
            trigger = "extreme"
            self.bonus_type = "extreme_upgrade"
            self.tot_fs = trig_map[bs_key]
        elif n_bs >= self.config.christmas_min_scatters:
            trigger = "christmas"
            self.bonus_type = "christmas"
            self.tot_fs = trig_map[bs_key]
        elif n_bs >= min_bs:
            trigger = "standard"
            self.bonus_type = "standard"
            self.tot_fs = trig_map[bs_key]

        if trigger != conds.get("bonus_kind"):
            self.bonus_type = ""
            self.repeat = True
            return None
        if trigger is None:
            return None

        self.triggered_extreme = trigger == "extreme"
        # one force key per bonus kind, so each has its own optimiser fence (an upgraded Blizzard carries
        # no "scatter" record)
        key = {"extreme": "scatter_extreme", "christmas": "scatter_christmas", "standard": "scatter"}[trigger]
        self.record({"kind": n_es if trigger == "extreme" else n_bs, "symbol": key, "gametype": self.gametype})
        return trigger

    def run_claus_freespin_entry(self, trigger: str) -> None:
        """Emit the trigger events and run the free spins."""
        fs_trigger_event(self, basegame_trigger=True, freegame_trigger=False)
        if trigger == "extreme":
            extreme_trigger_event(self)
        enter_bonus_event(self)
        self.run_freespin()

    def check_retrigger(self) -> None:
        """3 / 4 / 5+ Jolly Scatters on the board a free spin ended on add 5 / 7 / 10 spins."""
        if self.wincap_triggered:
            return
        n_bs = self.count_special_symbols("scatter")
        trig_map = self.config.freespin_triggers[self.gametype]
        if n_bs < min(trig_map.keys()):
            return
        self.tot_fs += trig_map[min(n_bs, max(trig_map.keys()))]
        fs_trigger_event(self, basegame_trigger=False, freegame_trigger=True)
        self.record({"kind": n_bs, "symbol": "retrigger", "gametype": self.gametype})
