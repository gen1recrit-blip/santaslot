#!/bin/bash
# Hand-over copies (no git anywhere): source -> X:/mathsrc/mrandmrs_claus, verified publish files -> X:/math_v18,
# the client's strips.js, REPORT.md.   bash handover.sh <tag of the finishing run>
PY="${PY:-python}"   # the math-sdk venv's python (Python 3.12, scipy, zstandard)
G=W:/math-sdk/games/mrandmrs_claus
P=$G/library/publish_files
S="${S:-$(cd "$(dirname "$0")" && pwd)}"   # the folder holding these helper scripts
TAG=${1:-full}
set -e
mkdir -p X:/mathsrc/mrandmrs_claus/reels X:/mathsrc/mrandmrs_claus/tools X:/math_v18
# the helper scripts travel with the source (paths inside them are this machine's)
mkdir -p $G/tools
cp $S/run_short.py $S/finish_par.py $S/shape_diff.py $S/build_report.py $S/lutstats.py $S/lutbooks.py $S/tune.py $S/make_pilot.py $S/full_run.sh $S/handover.sh $G/tools/
for m in base bonus christmas extremebonus miracle; do
  cp $P/books_$m.jsonl.zst $P/lookUpTable_${m}_0.csv X:/math_v18/
done
cp $P/index.json X:/math_v18/
$PY $G/gen_strips_js.py X:/math_v18/strips.js
echo "== hashes equal to the verified files?"
bad=0
for f in index.json $(cd $P && ls books_*.jsonl.zst lookUpTable_*_0.csv); do
  a=$(sha256sum $P/$f | cut -d' ' -f1); b=$(sha256sum X:/math_v18/$f | cut -d' ' -f1)
  if [ "$a" = "$b" ]; then echo "same $f"; else echo "DIFFERENT $f"; bad=1; fi
done
[ $bad = 0 ] || exit 1
PYTHONPATH=W:/math-sdk $PY $S/build_report.py $S/analysis_$TAG.json $S/finish_$TAG X:/math_v18 X:/math_v18/REPORT.md $G/readme.md
cp $G/*.py $G/readme.md X:/mathsrc/mrandmrs_claus/
cp $G/reels/*.csv $G/reels/*.py $G/reels/*.json X:/mathsrc/mrandmrs_claus/reels/
cp $G/tools/* X:/mathsrc/mrandmrs_claus/tools/
echo "== source"; ls -la X:/mathsrc/mrandmrs_claus X:/mathsrc/mrandmrs_claus/reels X:/mathsrc/mrandmrs_claus/tools | cut -c1-120
echo "== publish"; ls -la X:/math_v18
