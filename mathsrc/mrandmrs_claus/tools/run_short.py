"""Run a mrandmrs_claus script (run.py by default, or another with --script <name>) with the SDK's paths
pinned to the short W: drive (the real folder's path is too long for Windows)."""
import os, sys, runpy
sys.path.insert(0, "W:/math-sdk")
sys.path.insert(0, "W:/math-sdk/games/mrandmrs_claus")
import src.config.paths as P
P.PROJECT_PATH = P.PATH_TO_ENGINE = "W:/math-sdk"
P.PATH_TO_GAMES = "W:/math-sdk/games"
P.OPTIMIZATION_PATH = "W:/math-sdk/optimization_program"
P.SETUP_PATH = "W:/math-sdk/optimization_program/src/setup.toml"
if __name__ == "__main__":
    script = "run.py"
    args = sys.argv[1:]
    if args[:1] == ["--script"]:
        script, args = args[1], args[2:]
    os.chdir("W:/math-sdk/games/mrandmrs_claus")
    sys.argv = [script] + args
    runpy.run_path("W:/math-sdk/games/mrandmrs_claus/" + script, run_name="__main__")
