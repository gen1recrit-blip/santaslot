"""Handles the state and output for a single Mr. & Mrs. Claus simulation round."""

from game_override import GameStateOverride
from src.events.events import reveal_event, win_info_event, update_tumble_win_event


class GameState(GameStateOverride):
    """Handle game logic and event emission for a given simulation number."""

    def run_spin(self, sim, simulation_seed=None):
        """Entry point for all game modes."""
        self.reset_seed(sim, simulation_seed)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.play_base_spin()
            self.evaluate_finalwin()
            self.check_repeat()

        self.imprint_wins()

    def play_base_spin(self) -> None:
        """The base-game spin (or the Miracle's one spin) and, when it triggers, the bonus."""
        conds = self.get_current_distribution_conditions()
        self.draw_board(emit_event=False)
        if conds.get("force_miracle", False):
            self.miracle_drop()            # x150 on all 35 cells: a lineMults event before the reveal
        self.apply_wall_events()           # the forced Present Avalanche
        reveal_event(self)
        self.emit_wall_event()
        self.try_touch()                   # Mrs. Claus's Touch: right after the reveal, before any pay
        if conds.get("force_touch", False) and not self.touched:
            self.repeat = True             # no pair pays on this board: draw another
            return

        self.evaluate_and_emit_wins()
        self.win_manager.update_gametype_wins(self.gametype)
        if self.repeat:
            return

        trigger = self.check_claus_triggers()
        if trigger is not None:
            self.run_claus_freespin_entry(trigger)

    def run_freespin(self):
        """Free spin loop shared by Snowed In, Christmas Morning and The Blizzard (bonus_type set on
        entry). The cell values are wiped once here and then persist across every spin of the bonus."""
        self.reset_fs_spin()
        self.reset_grid_mults()
        if self.bonus_type == "christmas":
            self.open_presents()           # lineMults right after enterBonus

        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board(emit_event=False)
            reveal_event(self)
            self.evaluate_and_emit_wins()
            self.win_manager.update_gametype_wins(self.gametype)
            if self.repeat:
                break
            self.check_retrigger()

        self.end_freespin()

    def evaluate_and_emit_wins(self):
        """One spin's cascade, closed by setWin (when it paid) and setTotalWin."""
        self.pay_step = 0                  # Light Up starts again with every spin and every free spin
        self.run_cascade()
        self.set_end_tumble_event()

    def run_cascade(self) -> None:
        """Clusters first, then the Multis, then one tumble.

        1. [The Blizzard: the frozen cells under the winning clusters grow - iceGrow.] Every cluster on
           the board is paid through the values on its cells (winInfo, updateTumbleWin), each of its
           cells gets a Cluster Drop from the Light Up table of the spin's step (lineMults; not in The
           Blizzard), and its symbols are flagged to leave.
        2. Only then does any Multi on that board burst (booster): it and its four edge-neighbours are
           flagged and pick up its value.
        3. Everything flagged leaves in ONE tumble (tumbleBoard) and the refill lands on the values.
        Repeat until a board pays nothing and holds no Multi, or the wincap trips.
        """
        tumbles = 0
        while True:
            self.evaluate_claus_wins()
            exploded = self._pay_and_mark_tumble()
            if self.wincap_triggered:
                break
            boosted = self.mark_boosters()
            if not exploded and not boosted:
                break
            if tumbles >= self.config.max_tumbles_per_spin:
                self.repeat = True         # guard only (see game_config.max_tumbles_per_spin)
                break
            self.tumble_flagged()
            tumbles += 1

    def _pay_and_mark_tumble(self) -> bool:
        """Record + emit this board's cluster wins, flag every winning symbol to leave.
        Returns True if the board paid."""
        if self.win_data["totalWin"] <= 0:
            return False
        self.pay_step += 1
        self.record_claus_wins()
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        win_info_event(self)
        update_tumble_win_event(self)
        self.evaluate_wincap()
        if not self.wincap_triggered and not self.is_blizzard():
            self.drop_line_mults()
        for win in self.win_data["wins"]:
            for pos in win["positions"]:
                self.board[pos["reel"]][pos["row"]].explode = True
        return True
