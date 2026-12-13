"""Game-specific state resets, symbol value assignment, and acceptance criteria."""

import os
from copy import deepcopy

from game_executables import GameExecutables
from src.calculations.statistics import get_random_outcome
from src.state.books import Book


def _plain_copy(obj):
    """A deep copy of an event: the same result as copy.deepcopy for trees of dict / list / str / number /
    bool / None (anything else is handed to deepcopy), without its memo bookkeeping."""
    kind = type(obj)
    if kind is dict:
        return {k: _plain_copy(v) for k, v in obj.items()}
    if kind is list:
        return [_plain_copy(v) for v in obj]
    if kind is str or kind is int or kind is float or kind is bool or obj is None:
        return obj
    return deepcopy(obj)


class FastBook(Book):
    """The SDK's Book, with a cheaper add_event. Book.add_event copies every event with copy.deepcopy,
    which was ~40% of a simulation's time in this game (a cascade writes many boards of 49 symbol dicts).
    Same books byte for byte (checked on seeded runs: CLAUS_SDK_BOOK=1 turns this off)."""

    def add_event(self, event: dict):
        self.events.append(_plain_copy(event))


class GameStateOverride(GameExecutables):
    """Overrides and extensions of the universal state.py functions."""

    def reset_book(self):
        super().reset_book()
        if not os.environ.get("CLAUS_SDK_BOOK"):
            self.book.__class__ = FastBook
        self.wall_event = None   # (kind, cells) of the Avalanche on the board being revealed
        self.bonus_type = ""
        self.triggered_extreme = False
        self.touched = False
        self.pay_step = 0        # Light Up: boards that have paid so far in this spin
        self.booster_details = []
        self.reset_grid_mults()

    def reset_grid_mults(self) -> None:
        """The values live on the CELL, not on the symbol sitting there, so they survive every refill.
        A base spin starts clean; a bonus starts clean and then keeps them for all of its spins."""
        self.grid_mults = [[0.0] * self.config.num_rows[r] for r in range(self.config.num_reels)]

    def assign_special_sym_function(self):
        self.special_symbol_functions = {"M": [self.assign_booster_mult]}

    def assign_booster_mult(self, symbol):
        """Roll a Multi's value from the current distribution's table the moment it lands."""
        values = self.get_current_distribution_conditions()["booster_mult_values"][self.gametype]
        symbol.assign_attribute({"multiplier": get_random_outcome(values)})

    def check_repeat(self):
        """Resimulate when the outcome does not satisfy the assigned criteria."""
        if self.repeat is False:
            win_criteria = self.get_current_betmode_distributions().get_win_criteria()
            if win_criteria is not None and self.final_win != win_criteria:
                self.repeat = True

            conds = self.get_current_distribution_conditions()
            if conds["force_freegame"] and not self.triggered_freegame:
                self.repeat = True
            if conds.get("force_touch", False) and not self.touched:
                self.repeat = True
            # every criteria but "0" pays something (so every Miracle book holds a winning cluster)
            if self.win_manager.running_bet_win == 0.0 and self.criteria != "0":
                self.repeat = True

        self.repeat_count += 1
        self.check_current_repeat_count()
