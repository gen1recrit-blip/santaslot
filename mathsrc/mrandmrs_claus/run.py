"""Main file for generating Mr. & Mrs. Claus (mrandmrs_claus, math v18) books, lookup tables and configs.

Usage (through the path-pinned runner on this machine, see readme.md):
    python run.py --base 300000 --bonus 100000 --christmas 100000 --extreme 100000 --miracle 100000 --threads 4
    python run.py --modes bonus --bonus 5000 --threads 4          # one mode only
    python run.py --no-sims --optimize --rust-threads 4            # optimise the books on disk
"""

import argparse

from gamestate import GameState
from game_config import GameConfig
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate Mr. & Mrs. Claus outcomes.")
    parser.add_argument("--base", type=int, default=int(2e4))
    parser.add_argument("--bonus", type=int, default=int(5e3))
    parser.add_argument("--christmas", type=int, default=int(5e3))
    parser.add_argument("--extreme", type=int, default=int(5e3))
    parser.add_argument("--miracle", type=int, default=int(5e3))
    parser.add_argument("--modes", nargs="+", default=None,
                        help="only simulate and optimise these modes (default: all); the other modes' "
                             "files in publish_files are left as they are")
    parser.add_argument("--threads", type=int, default=1, help="simulation processes")
    parser.add_argument("--rust-threads", type=int, default=4)
    parser.add_argument("--batch", type=int, default=25000)
    parser.add_argument("--no-sims", action="store_true", help="skip book generation")
    parser.add_argument("--no-opt-setup", action="store_true", help="pilot sets: no optimiser config at all")
    parser.add_argument("--optimize", action="store_true", help="run the Rust optimization program")
    parser.add_argument("--checks", action="store_true", help="run RGS format verification")
    args = parser.parse_args()

    compression = True
    profiling = False

    num_sim_args = {"base": args.base, "bonus": args.bonus, "christmas": args.christmas,
                    "extremebonus": args.extreme, "miracle": args.miracle}
    if args.modes:
        unknown = set(args.modes) - set(num_sim_args)
        assert not unknown, f"unknown modes {sorted(unknown)}"
        num_sim_args = {m: n for m, n in num_sim_args.items() if m in args.modes}
    target_modes = list(num_sim_args.keys())

    config = GameConfig()
    gamestate = GameState(config)

    if not args.no_sims:
        create_books(gamestate, config, num_sim_args, args.batch, args.threads, compression, profiling)

    if not args.no_opt_setup:
        # after the sims: the per-book scaling is read off the pools they just wrote
        from game_optimization import OptimizationSetup

        OptimizationSetup(config)
        generate_configs(gamestate)

    if args.optimize:
        from optimization_program.run_script import OptimizationExecution

        OptimizationExecution().run_all_modes(config, target_modes, args.rust_threads)
        generate_configs(gamestate)

    if args.checks:
        from utils.rgs_verification import execute_all_tests

        execute_all_tests(config)
