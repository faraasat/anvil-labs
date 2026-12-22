#!/bin/sh
# Reruns the analysis steps that need only NumPy and writes their JSON to OUT (default: out/).
# Compare with results/p87o/ and results/p87r/.  usage: sh reproduce.sh
set -e
R=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$R/out}; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
PY=${PYTHON:-python3}
cd "$R/experiments/p87o"
$PY test_criterion.py                                        # exact criterion, numerically (Section 2.3)
$PY analysis_runs.py "$R/data/" "$OUT/runs.json"             # pool, walk, random start (Section 3.12)
$PY analysis_nonopt.py "$R/data/" "$OUT/nonopt.json"         # seeds without an optimum
$PY analysis_theory.py "$R/data/" "$R/results/" "$OUT/theory.json"
$PY analysis_forecast.py "$R/data/" "$OUT/forecast.json"
cd "$R/experiments/p87r"
$PY score_restart.py "$R/data" "$R/results/p87r/p87r_runs.csv" "$OUT/restart_summary.json"   # Table 11
echo "written to $OUT"
