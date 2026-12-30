#!/bin/sh
# Reruns the analysis steps that need only NumPy and writes their JSON to OUT (default: out/).
# Compare with results/p87o/, p87r/, p87t/, p87u/, p87v/ and results/p87j/lc43_score.json.  usage: sh reproduce.sh
set -e
R=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$R/out}; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
PY=${PYTHON:-python3}
cd "$R/experiments/p87o"
$PY test_criterion.py                                        # exact criterion, numerically (Section 2.3)
$PY analysis_runs.py "$R/data/" "$OUT/runs.json"             # pool, walk, random start
$PY analysis_nonopt.py "$R/data/" "$OUT/nonopt.json"         # seeds without an optimum
$PY analysis_theory.py "$R/data/" "$R/results/" "$OUT/theory.json"
$PY analysis_forecast.py "$R/data/" "$OUT/forecast.json"
cd "$R/experiments/p87r"
$PY score_restart.py "$R/data" "$R/results/p87r/p87r_runs.csv" "$OUT/restart_summary.json"   # first restart test (Table 4)
cd "$R"
$PY experiments/p87t/score_p87t.py results/p87t/p87t_a.csv results/p87t/p87t_b.csv results/p87r/p87r_runs.csv "$OUT/p87t_scores.json"   # second restart test (Section S31)
mkdir -p "$OUT/p87u"; cp results/p87u/*.jsonl results/p87u/chosen.json "$OUT/p87u/"; gunzip -c results/p87u/seeded.jsonl.gz > "$OUT/p87u/seeded.jsonl"
$PY experiments/p87u/score_p87u.py "$OUT/p87u" results/p87u/ref_quantum.json results/p87u/ref_anneal.json "$OUT/scores_p87u.json" > /dev/null   # learned seeds (Section S33)
$PY experiments/p87v/score_equiv.py results/p87v/runs "$OUT/p87v_equiv.json" > /dev/null   # repeated circuit-seeded runs (Section 3.5, S34)
$PY experiments/p87v/score_equiv.py results/p87v/runs_33_35 "$OUT/p87v_equiv_33_35.json" > /dev/null   # equal-energy test at N = 33 to 35 (Section 3.5, S34)
$PY experiments/p87j/score_lc43.py data/p87j_labs_blind_runs.csv data/p87j_labs_blind_longcap_runs.csv results/p87j/runs/lc43_R.csv results/p87j/runs/lc43_SADIV.csv "$OUT/p87j_lc43.json" > /dev/null   # N = 43 rerun to 3e10 (Section 3.3, S11)
echo "written to $OUT"
