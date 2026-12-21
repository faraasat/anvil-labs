"""P87o-1: run-level analyses of the LABS pool/walk/random-start data (exploratory, post hoc).
Usage: python analysis_runs.py DATADIR OUT.json
Per length N=40,42,44: three independent runs of the random start (R) and the annealing pool (P):
  run1 = master 20261218 (p87i/p87g), run2 = master 20261219 (N=42,44 only), run3 = held-out run master 20270002 (p87j heldout).
The walk has one 100-run set per length (p87j walk scaling, m=4).
Outputs: KM median, 90% quantile, RMST (tau = cap), fixed-budget success, pool/R and pool/walk ratios, charged and uncharged."""
import csv, json, sys
import numpy as np
from km import *
D, OUT = sys.argv[1], sys.argv[2]
CAP = 2e9
def runs_i():
    d = {}
    for r in csv.DictReader(open(D + "p87i_rerun_runs.csv")):
        d.setdefault((r["master_seed"], int(r["N"]), r["arm"]), []).append((float(r["tts_primary_evaluations"]), int(r["censored_at_cap_2e9"]) == 0, float(r["seed_cost_evaluations"])))
    return d
def runs_h():
    d = {}
    for r in csv.DictReader(open(D + "p87j_labs_heldout_runs.csv")):
        d.setdefault((int(r["N"]), r["arm"]), []).append((float(r["tts1"]), r["status"] == "1", float(r["seed_cost"])))
    return d
def walk():
    d = {}
    for r in csv.DictReader(open(D + "p87j_walk_scaling_runs.csv")):
        d.setdefault(int(r["N"]), []).append((float(r["tts"]), r["status"] == "1", 0.0))
    return d
I, H, W = runs_i(), runs_h(), walk()
def pack(rows, charged):
    t = np.array([x[0] + (x[2] if charged else 0) for x in rows]); e = np.array([x[1] for x in rows]); return t, e
def cat(*a): return tuple(np.concatenate(z) for z in zip(*a))
out = {}
for N in (40, 42, 44):
    sets = {}
    sets["R"] = {"run1": I[("20261218", N, "R")], "run3": H[(N, "R")]}
    sets["P"] = {"run1": I[("20261218", N, "C-SA-DIV")], "run3": H[(N, "SADIV")]}
    if ("20261219", N, "R") in I:
        sets["R"]["run2"] = I[("20261219", N, "R")]; sets["P"]["run2"] = I[("20261219", N, "C-SA-DIV")]
    sets["W"] = {"all": W[N]}
    res = {}
    for ch in (True, False):
        key = "charged" if ch else "uncharged"
        arr = {}
        for arm, d in sets.items():
            for run, rows in d.items(): arr[(arm, run)] = pack(rows, ch if arm == "P" else False)
            if arm in "RP" and len(d) > 1: arr[(arm, "pooled")] = cat(*[pack(rows, ch if arm == "P" else False) for rows in d.values()])
        res[key] = {}
        for (arm, run), a in arr.items():
            t, e = a
            res[key][f"{arm}:{run}"] = dict(n=len(t), reached=int(e.sum()), median=km_quantile(t, e, .5), q90=km_quantile(t, e, .9),
                rmst=rmst(t, e, CAP + (arr[('P',run)] [0][~arr[('P',run)][1]].min() - CAP if False else 0)),
                success_1e7=success_by(t, e, 1e7), success_1e8=success_by(t, e, 1e8), success_1e9=success_by(t, e, 1e9), success_2e9=success_by(t, e, 2e9))
        for run in ("run1", "run2", "run3", "pooled"):
            if ("P", run) in arr and ("R", run) in arr:
                pt, lo, hi, ok = boot_ratio(arr[("P", run)], arr[("R", run)], km_quantile)
                res[key][f"P/R:{run}"] = [pt, lo, hi]
            if ("P", run) in arr:
                pt, lo, hi, ok = boot_ratio(arr[("P", run)], arr[("W", "all")], km_quantile)
                res[key][f"P/W:{run}"] = [pt, lo, hi]
        pt, lo, hi, ok = boot_ratio(arr[("R", "pooled" if ("R", "pooled") in arr else "run1")], arr[("W", "all")], km_quantile)
        res[key]["R/W:pooled"] = [pt, lo, hi]
    out[N] = res
json.dump(out, open(OUT, "w"), indent=1, default=lambda x: None if x is None else float(x))
for N, res in out.items():
    print("N", N)
    for key in ("charged", "uncharged"):
        for k, v in res[key].items():
            if isinstance(v, list): print("  ", key, k, [None if x is None else round(x, 3) for x in v])
            else: print("  ", key, k, {a: (round(b, 3) if isinstance(b, float) and b < 1e3 else (float('%.3g' % b) if isinstance(b, float) else b)) for a, b in v.items() if a in ("n", "reached", "median", "q90", "success_1e8", "success_1e9")})
