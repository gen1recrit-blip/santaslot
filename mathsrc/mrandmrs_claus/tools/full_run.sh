#!/bin/bash
# FULL RUN, part 1: the sims (2 processes), then the optimiser on every mode (2 threads).
#   base 300,000 in 60 batches of 2 x 2,500; the four bought modes 100,000 each in 40 batches of 2 x 1,250
#   (their books are ~35 KB each: half the batch keeps a simulation process under ~0.5 GB).
PY="${PY:-python}"   # the math-sdk venv's python (Python 3.12, scipy, zstandard)
G=W:/math-sdk/games/mrandmrs_claus
S="${S:-$(cd "$(dirname "$0")" && pwd)}"   # the folder holding these helper scripts
export PATH="$HOME/.cargo/bin:$PATH"
cd $S
rm -rf $G/library/books_orig
echo "== sims base  $(date)"
$PY -u run_short.py --modes base --base 300000 --threads 2 --batch 2500 --no-opt-setup || exit 1
echo "== sims bought modes  $(date)"
$PY -u run_short.py --modes bonus christmas extremebonus miracle --bonus 100000 --christmas 100000 --extreme 100000 --miracle 100000 --threads 2 --batch 1250 --no-opt-setup || exit 1
echo "== optimise every mode  $(date)"
$PY -u run_short.py --no-sims --optimize --rust-threads 2 || exit 1
echo "== full run part 1 done  $(date)"
