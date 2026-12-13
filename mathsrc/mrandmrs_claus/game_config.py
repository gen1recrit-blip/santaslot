"""Mr. & Mrs. Claus (mrandmrs_claus) - math v18 - game configuration: symbols, cluster paytable, bet modes.

7 reels x 5 rows, clusters of 5+ (side to side / up and down), tumbles, RTP 0.967 in every mode, max win
10,000x. Written anew for v18 (the v17 source is lost; its published books and strips are the reference)
on the port of the sibling game broadway_5x5: same Multi "booster", cell multipliers, cluster drops, wall
cover and extreme trigger.

Symbol legend:
    M   Present Multi     the booster: value rolled when it lands. After a board's clusters are paid it
                          bursts - it and its 4 edge neighbours leave (scatters are immune) and each of
                          those cells keeps the value ADDED to what the cell holds. A cluster is multiplied
                          by the SUM of the values on its cells.
    W   Star Wild  (v18)  stands for any of the 10 paying symbols in a cluster; never for M / BS / ES.
    BS  Jolly Scatter     3 -> Snowed In (10 spins), 4+ -> Christmas Morning (12; 5+ -> 15)
    ES  Frost Scatter     2 -> The Blizzard (17 spins); 1 + a Jolly trigger -> The Blizzard (10/12/15)
    H2 Snowman  H3 Christmas Tree  H4 Reindeer  H6 Gingerbread Man  H7 Stuffed Stocking
    L6 A  L7 K  L8 Q  L9 J  L10 10

v18 (owner: "add more to the gameplay with math also get rid of the santa tossing gifts"):
    - removed: Santa's Toss (wallDrop "toss") and Together.
    - new: the Star Wild W; Light Up (the Cluster Drops grow with the spin's tumble streak);
      Mrs. Claus's Touch always pays.
"""

import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode

# every value a multiple of 0.4 (x any sum of values that are multiples of 0.25 = a whole tenth of the bet)
PAYTABLE = {
    "H2": (0.8, 1.6, 3.2, 8.0, 20.0, 60.0),
    "H3": (0.8, 1.2, 2.4, 6.0, 16.0, 48.0),
    "H4": (0.4, 1.2, 2.0, 4.8, 12.0, 36.0),
    "H6": (0.4, 0.8, 1.6, 4.0, 10.0, 28.0),
    "H7": (0.4, 0.8, 1.2, 3.2, 8.0, 20.0),
    "L6": (0.4, 0.4, 0.8, 1.6, 4.0, 10.0),
    "L7": (0.4, 0.4, 0.8, 1.2, 3.2, 8.0),
    "L8": (0.4, 0.4, 0.4, 1.2, 2.8, 7.2),
    "L9": (0.4, 0.4, 0.4, 0.8, 2.4, 6.0),
    "L10": (0.4, 0.4, 0.4, 0.8, 2.0, 4.8),
}

COSTS = {"base": 1.0, "bonus": 100.0, "christmas": 250.0, "extremebonus": 400.0, "miracle": 600.0}

# Light Up (v18): the Cluster Drops a win leaves are drawn from the table of the spin's step - the number
# of boards that have paid so far in this spin (1, 2, 3, 4 and every one after). All multiples of 0.25.
LIGHT_UP = {
    1: {1.25: 60, 1.5: 25, 2: 15},
    2: {2: 60, 3: 25, 4: 15},
    3: {3: 60, 5: 25, 8: 15},
    4: {5: 60, 10: 25, 20: 15},
}

# Mrs. Claus's Touch on a base-game spin that is not in the "touch" criteria (the triggering spin of a
# bonus, bought or natural): the roll; it then happens only if some (card, high) pair makes a win.
TOUCH_CHANCE_TRIGGER = 1 / 57   # ~95% of boards hold a paying pair: a Touch on ~1 trigger spin in 60


class GameConfig(Config):
    """Mr. & Mrs. Claus configuration class."""

    def __init__(self):
        super().__init__()
        self.game_id = "mrandmrs_claus"
        self.game_name = "mrandmrs_claus"
        self.provider_numer = 0
        self.provider_number = 0
        self.provider_name = "smukiez"
        self.working_name = "Mr. & Mrs. Claus"
        self.math_version = 18
        self.wincap = 10000.0
        self.win_type = "cluster"
        self.rtp = 0.967   # the top of the SDK's 3-star band (rgs_verification: rtp <= 0.967)
        self.construct_paths()

        self.num_reels = 7
        self.num_rows = [5] * self.num_reels

        # A spin's cascade runs until a board pays nothing and holds no Multi (v17's books never cut a
        # cascade short: a paid board always tumbles). This is only a guard: a spin that would need more
        # board changes than this is simulated again (never met in practice: one spin in ~10^9).
        self.max_tumbles_per_spin = 40

        t5, t6, t7, t9, t12, t16 = (5, 5), (6, 6), (7, 8), (9, 11), (12, 15), (16, 35)
        tiers = (t5, t6, t7, t9, t12, t16)
        pay_group = {}
        for sym, pays in PAYTABLE.items():
            for tier, pay in zip(tiers, pays):
                pay_group[(tier, sym)] = pay
        self.paytable = self.convert_range_table(pay_group)

        self.include_padding = True
        # The key order is the attribute order in every reveal / tumble symbol: {"name":"W","wild":true},
        # {"name":"BS","scatter":true}, {"name":"ES","scatter_extreme":true},
        # {"name":"M","booster":true,"multiplier":v}
        self.special_symbols = {
            "wild": ["W"],
            "scatter": ["BS"],
            "scatter_extreme": ["ES"],
            "booster": ["M"],
            "multiplier": ["M"],
        }
        self.card_symbols = ("L6", "L7", "L8", "L9", "L10")
        self.high_symbols = ("H2", "H3", "H4", "H6", "H7")

        # base game: 3 / 4 / 5+ Jolly Scatters -> 10 / 12 / 15 spins; in a bonus they add 5 / 7 / 10
        self.freespin_triggers = {
            self.basegame_type: {3: 10, 4: 12, 5: 15},
            self.freegame_type: {3: 5, 4: 7, 5: 10},
        }
        self.anticipation_triggers = {
            self.basegame_type: min(self.freespin_triggers[self.basegame_type].keys()) - 1,
            self.freegame_type: min(self.freespin_triggers[self.freegame_type].keys()) - 1,
        }
        self.christmas_min_scatters = 4      # 4+ Jolly Scatters: Christmas Morning instead of Snowed In
        self.extreme_direct_count = 2        # Frost Scatters for a direct Blizzard
        self.extreme_direct_spins = 17

        # Present Avalanche (wallDrop "cover"): every cell but a scatter becomes a small Multi. Only in the
        # books of criteria "wallcover", so the optimiser sets how rare it is (v17: 1 base spin in 21,600).
        self.cover_mult_values = {2: 30, 5: 30, 10: 25, 20: 12, 50: 3}

        # Cluster Drops: once a cluster is paid EVERY cell of it gets a value added, drawn from the Light Up
        # table of the spin's step. Not in The Blizzard.
        self.light_up = LIGHT_UP
        self.light_up_max_step = max(LIGHT_UP)

        # Christmas Morning starts with presents already open: this many cells, these values
        self.open_present_counts = {5: 37, 6: 31, 7: 20, 8: 12}
        self.open_present_values = {5: 50, 10: 30, 20: 12, 50: 6, 100: 2}

        # The Blizzard: a frozen cell (one a Multi has burst onto) under a winning cluster grows by this
        # before the cluster is paid
        self.ice_grow = 5

        # Christmas Miracle: every cell starts the spin at this value
        self.miracle_value = 150

        # Mrs. Claus's Touch (v18: it always pays). After the first reveal of a base-game spin every copy of
        # one card symbol becomes one high symbol; only (card, high) pairs whose conversion makes a paying
        # cluster of the high symbol holding a converted cell can be drawn, each weighted by the card's
        # count on the board x the high's weight (the cheaper highs more often: v17's shares).
        self.touch_target_weights = {"H2": 3, "H3": 4, "H4": 7, "H6": 10, "H7": 12}

        reels = {
            "BR0": "BR0.csv",        # base game
            "BRE": "BRE.csv",        # base game with Frost Scatters (forced Blizzard entries)
            "BRM": "BRM.csv",        # Christmas Miracle
            "FR0": "FR0.csv",        # Snowed In
            "FRX": "FRX.csv",        # Christmas Morning
            "FRE": "FRE.csv",        # The Blizzard
            "FRWCAP": "FRWCAP.csv",  # Multi-rich free-spin strip for the wincap simulations
        }
        self.reels = {}
        for r, f in reels.items():
            self.reels[r] = self.read_reels_csv(os.path.join(self.reels_path, f))

        self.padding_reels = {
            "basegame": self.reels["BR0"],
            "freegame": self.reels["FR0"],
        }

        # The Multi's value, rolled the moment it lands (v17's measured shares). Every value a multiple
        # of 0.25.
        mults_base = {
            1.25: 478, 1.5: 279, 2: 151, 3: 59, 5: 21, 10: 7.6, 20: 2.8,
            50: 1.3, 100: 0.5, 250: 0.2, 500: 0.2, 1000: 0.3,
        }
        mults_snowed = {
            1.25: 289, 1.5: 238, 2: 208, 3: 140, 5: 74, 10: 30, 20: 13,
            50: 5, 100: 2, 250: 0.6, 500: 0.1, 1000: 0.1,
        }
        mults_christmas = {5: 653, 10: 242, 20: 78, 50: 19, 100: 6, 250: 1.4, 500: 0.4, 1000: 0.4}
        mults_blizzard = {20: 884, 50: 95, 100: 17, 250: 3, 500: 0.8, 1000: 0.7}
        # wincap simulations only: every Multi is huge, so the 10,000x comes in a handful of cascades
        mults_rich = {1000: 1}
        self.mult_tables = {"base": mults_base, "snowed": mults_snowed, "christmas": mults_christmas,
                            "blizzard": mults_blizzard}

        base, free = self.basegame_type, self.freegame_type

        def snowed(reel="FR0", table=mults_snowed, **kw):
            c = {"reel_weights": {base: {"BR0": 1}, free: {reel: 1}},
                 "booster_mult_values": {base: mults_base, free: table},
                 "scatter_triggers": {3: 1}, "bonus_kind": "standard",
                 "force_wincap": False, "force_freegame": True, "touch_chance": TOUCH_CHANCE_TRIGGER}
            c.update(kw)
            return c

        def christmas(reel="FRX", table=mults_christmas, **kw):
            c = {"reel_weights": {base: {"BR0": 1}, free: {reel: 1}},
                 "booster_mult_values": {base: mults_base, free: table},
                 "scatter_triggers": {4: 85, 5: 15}, "bonus_kind": "christmas",
                 "force_wincap": False, "force_freegame": True, "touch_chance": TOUCH_CHANCE_TRIGGER}
            c.update(kw)
            return c

        def blizzard(reel="FRE", table=mults_blizzard, **kw):
            c = {"reel_weights": {base: {"BRE": 1}, free: {reel: 1}},
                 "booster_mult_values": {base: mults_base, free: table},
                 "scatter_triggers": {3: 75, 4: 25}, "bonus_kind": "extreme",
                 "extreme_trigger_style": {"direct": 60, "upgrade": 40},
                 "force_wincap": False, "force_freegame": True, "force_extreme": True,
                 "touch_chance": TOUCH_CHANCE_TRIGGER}
            c.update(kw)
            return c

        def plain(**kw):
            c = {"reel_weights": {base: {"BR0": 1}}, "booster_mult_values": {base: mults_base},
                 "bonus_kind": None, "force_wincap": False, "force_freegame": False, "touch_chance": 0.0}
            c.update(kw)
            return c

        def miracle(**kw):
            c = {"reel_weights": {base: {"BRM": 1}}, "booster_mult_values": {base: mults_base},
                 "bonus_kind": None, "force_wincap": False, "force_freegame": False, "touch_chance": 0.0,
                 "force_miracle": True}
            c.update(kw)
            return c

        self.bet_modes = [
            BetMode(
                name="base", cost=COSTS["base"], rtp=self.rtp, max_win=self.wincap,
                auto_close_disabled=False, is_feature=True, is_buybonus=False,
                distributions=[
                    Distribution(criteria="wincap", quota=0.0005, win_criteria=self.wincap,
                                 conditions=christmas(reel="FRWCAP", table=mults_rich, force_wincap=True)),
                    # a natural Blizzard is mostly an upgrade (v17's tables drew 70% upgrades, 30% direct;
                    # the bought one is 60% direct), so the pool sits nearer the fence's 284x average
                    Distribution(criteria="extremegame", quota=0.02,
                                 conditions=blizzard(extreme_trigger_style={"direct": 30, "upgrade": 70})),
                    Distribution(criteria="christmas", quota=0.025, conditions=christmas()),
                    Distribution(criteria="freegame", quota=0.06, conditions=snowed()),
                    # Present Avalanche: forced on the reveal
                    Distribution(criteria="wallcover", quota=0.002, conditions=plain(force_cover=True)),
                    # Mrs. Claus's Touch: forced after the reveal (a board where no pair pays is redrawn),
                    # so how often a player meets one is the optimiser's call (game_optimization: "touch")
                    Distribution(criteria="touch", quota=0.04, conditions=plain(touch_chance=1.0, force_touch=True)),
                    Distribution(criteria="0", quota=0.33, win_criteria=0.0, conditions=plain()),
                    Distribution(criteria="basegame", quota=0.5225, conditions=plain()),
                ],
            ),
            BetMode(
                name="bonus", cost=COSTS["bonus"], rtp=self.rtp, max_win=self.wincap,
                auto_close_disabled=False, is_feature=False, is_buybonus=True,
                distributions=[
                    Distribution(criteria="wincap", quota=0.001, win_criteria=self.wincap,
                                 conditions=snowed(reel="FRWCAP", table=mults_rich, force_wincap=True)),
                    Distribution(criteria="freegame", quota=0.999, conditions=snowed()),
                ],
            ),
            BetMode(
                name="christmas", cost=COSTS["christmas"], rtp=self.rtp, max_win=self.wincap,
                auto_close_disabled=False, is_feature=False, is_buybonus=True,
                distributions=[
                    Distribution(criteria="wincap", quota=0.002, win_criteria=self.wincap,
                                 conditions=christmas(reel="FRWCAP", table=mults_rich, force_wincap=True)),
                    Distribution(criteria="freegame", quota=0.998, conditions=christmas()),
                ],
            ),
            BetMode(
                name="extremebonus", cost=COSTS["extremebonus"], rtp=self.rtp, max_win=self.wincap,
                auto_close_disabled=False, is_feature=False, is_buybonus=True,
                distributions=[
                    Distribution(criteria="wincap", quota=0.002, win_criteria=self.wincap,
                                 conditions=blizzard(reel="FRWCAP", table=mults_rich, force_wincap=True)),
                    Distribution(criteria="extremegame", quota=0.998, conditions=blizzard()),
                ],
            ),
            BetMode(
                name="miracle", cost=COSTS["miracle"], rtp=self.rtp, max_win=self.wincap,
                auto_close_disabled=False, is_feature=False, is_buybonus=True,
                distributions=[
                    # the cap is ~1 paying Miracle spin in 7,500 on the game's own tables: its books are
                    # simulated with every Multi at 1000x (the optimiser sets how rare the cap is)
                    Distribution(criteria="wincap", quota=0.005, win_criteria=self.wincap,
                                 conditions=miracle(force_wincap=True, booster_mult_values={base: mults_rich})),
                    Distribution(criteria="miracle", quota=0.995, conditions=miracle()),
                ],
            ),
        ]
