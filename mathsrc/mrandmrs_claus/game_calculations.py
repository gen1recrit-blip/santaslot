"""Win evaluation for Mr. & Mrs. Claus: cluster wins (Star Wilds join them), then the values on the cells
the cluster covers."""

from src.executables.executables import Executables
from src.calculations.cluster import Cluster


class GameCalculations(Executables):
    """Cluster evaluation with wilds and per-cell multipliers."""

    def paying_clusters(self) -> list:
        """[(symbol, [(reel, row)...])] for every cluster on the board that is in the paytable.

        The SDK's Cluster.get_clusters(board, "wild") does the grouping: a cluster is seeded by a paying
        symbol and grows side to side / up and down over cells holding that symbol OR a wild. A wild is
        never a seed, so a group made only of wilds is no cluster and pays nothing; and a wild is not
        "used up" by the first cluster that reaches it, so one wild touching clusters of two different
        symbols belongs to both (each pays with it). Two groups of the SAME symbol joined through a wild
        are one cluster. M, BS and ES are never in the paytable, so a wild never stands for them.
        """
        out = []
        for sym, groups in Cluster.get_clusters(self.board, "wild").items():
            for cluster in groups:
                if (len(cluster), sym) in self.config.paytable:
                    out.append((sym, cluster))
        return out

    def evaluate_claus_wins(self) -> None:
        """Find every paying cluster, then scale each by the values on its cells.

        A cluster's multiplier is the SUM of the values on the cells it covers (a cluster on no valued
        cell pays flat). Values are multiples of 0.25 and pays multiples of 0.4, so the product is always
        a whole tenth of the bet. In The Blizzard the frozen cells (the ones a Multi has burst onto) under
        a winning cluster grow first (iceGrow), then the cluster is paid.
        """
        clusters = self.paying_clusters()
        if clusters and self.is_blizzard():
            self.grow_ice(clusters)
        wins = []
        total = 0.0
        for sym, cluster in clusters:
            size = len(cluster)
            base = self.config.paytable[(size, sym)]
            cell_mults = [self.grid_mults[r][c] for r, c in cluster]
            mult = round(sum(cell_mults), 2)
            win = round(base * mult, 2) if mult > 0 else base
            positions = [{"reel": r, "row": c} for r, c in cluster]
            meta = {"clusterSize": size, "winWithoutMult": base, "multiplier": mult if mult > 0 else 1}
            if mult > 0:
                meta["cellMults"] = [round(m, 2) for m in cell_mults]
            wins.append({"symbol": sym, "kind": size, "win": win, "positions": positions, "meta": meta})
            total += win
        self.win_data = {"totalWin": round(total, 2), "wins": wins}

    def record_claus_wins(self) -> None:
        """Force-record keys for every cluster paid on this board."""
        for win in self.win_data["wins"]:
            self.record({"kind": win["kind"], "symbol": win["symbol"], "gametype": self.gametype})
