"""Events specific to Mr. & Mrs. Claus: the Present Multi (booster), the Present Avalanche (wallDrop
"cover"), the Cluster Drops and the opened / Miracle presents (lineMults), the Blizzard trigger
(extremeTrigger), the frozen cells growing (iceGrow) and Mrs. Claus's Touch (clausTouch).

Every shape is v17's (the front end plays them): positions carry the +1 padding-row offset, gridMults is
the whole board reel-major, visible rows only, floats, AFTER the event. v18 adds one field: "step" on the
lineMults of a Cluster Drop (the Light Up step, 1-4).
"""

from copy import deepcopy

BOOSTER = "booster"
WALL_DROP = "wallDrop"
LINE_MULTS = "lineMults"
EXTREME_TRIGGER = "extremeTrigger"
ICE_GROW = "iceGrow"
CLAUS_TOUCH = "clausTouch"


def _grid(gamestate) -> list:
    return [[float(round(v, 2)) for v in column] for column in gamestate.grid_mults]


def booster_event(gamestate) -> None:
    """Every Multi that just burst: where it sat, its value, the cells it hit; the grid after them."""
    boosters = deepcopy(gamestate.booster_details)
    if gamestate.config.include_padding:
        for b in boosters:
            b["row"] += 1
            for cell in b["cells"]:
                cell["row"] += 1
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": BOOSTER,
        "boosters": boosters,
        "gridMults": _grid(gamestate),
    })


def wall_drop_event(gamestate, kind: str, positions: list) -> None:
    """The Present Avalanche on the board just revealed: kind "cover", every cell but a scatter."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": WALL_DROP,
        "kind": kind,
        "positions": [{"reel": r, "row": c + pad} for r, c in positions],
    })


def line_mults_event(gamestate, drops: list, step: int = None) -> None:
    """Values added to cells: the Cluster Drops of the clusters just paid (with the Light Up `step`), the
    presents already open at the start of Christmas Morning, or the Miracle's x150 (both without `step`)."""
    pad = 1 if gamestate.config.include_padding else 0
    event = {
        "index": len(gamestate.book.events),
        "type": LINE_MULTS,
        "drops": [{"reel": r, "row": c + pad, "mult": v} for r, c, v in drops],
        "gridMults": _grid(gamestate),
    }
    if step is not None:
        event["step"] = int(step)
    gamestate.book.add_event(event)


def extreme_trigger_event(gamestate) -> None:
    """The Frost Scatters behind a Blizzard entry."""
    positions = deepcopy(gamestate.special_syms_on_board["scatter_extreme"])
    if gamestate.config.include_padding:
        for pos in positions:
            pos["row"] += 1
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": EXTREME_TRIGGER,
        "positions": positions,
        "reason": gamestate.bonus_type,
    })


def ice_grow_event(gamestate, grows: list) -> None:
    """The Blizzard: the frozen cells under the clusters about to be paid have each grown by `add`;
    `mult` is the cell's new value. Comes before that board's winInfo."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": ICE_GROW,
        "grows": [{"reel": r, "row": c + pad, "add": int(add), "mult": float(round(v, 2))} for r, c, add, v in grows],
        "gridMults": _grid(gamestate),
    })


def claus_touch_event(gamestate, source: str, target: str, positions: list) -> None:
    """Mrs. Claus's Touch: every copy of the card `source` on the board just revealed has become the high
    symbol `target`. Directly after the reveal, before anything is paid."""
    pad = 1 if gamestate.config.include_padding else 0
    gamestate.book.add_event({
        "index": len(gamestate.book.events),
        "type": CLAUS_TOUCH,
        "from": source,
        "to": target,
        "positions": [{"reel": r, "row": c + pad} for r, c in positions],
    })
