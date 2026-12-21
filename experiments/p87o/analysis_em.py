"""Score the registered energy-matched control. usage: python analysis_em.py P87N_DIR EM_DIR OUT.json"""
import csv, json, math, sys
import numpy as np
from km import *
P, EM, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
def load(f):
    d = {}
    for r in csv.DictReader(open(f)): d.setdefault(r["arm"], []).append(r)
    return d
def arr(rows):
    return np.array([float(r["tts1"]) + float(r["seed_cost"]) for r in rows]), np.array([r["status"] == "1" for r in rows])
res = {}; lr = {}
for N in range(27, 33):
    a = load(f"{P}/partB_{N}.csv"); b = load(f"{EM}/em_{N}.csv"); A = {"Q": a["Q"], "R": a["R"], "E": b["E"], "U": b["U"]}
    X = {k: arr(v) for k, v in A.items()}; e = {"median": {k: km_quantile(*x) for k, x in X.items()}, "reached": {k: int(x[1].sum()) for k, x in X.items()},
        "pool_has_opt": {k: float(np.mean([int(r["pool_has_opt"]) for r in A[k]])) if k != "R" else 0.0 for k in "QEU"}, "fallback_per_run": float(np.mean([int(r["fallback"]) for r in A["E"]]))}
    for name, (n1, n2) in {"Q/E": ("Q", "E"), "Q/U": ("Q", "U"), "E/R": ("E", "R"), "U/R": ("U", "R"), "Q/R": ("Q", "R")}.items():
        pt, lo, hi, ok = boot_ratio(X[n1], X[n2], km_quantile, B=2000, seed=7); e[name] = [pt, lo, hi]
    # log-ratio SE for pooling Q/E by bootstrap sd
    rng = np.random.default_rng(3); bs = []
    for _ in range(2000):
        i = rng.integers(0, 100, 100); j = rng.integers(0, 100, 100)
        x = km_quantile(X["Q"][0][i], X["Q"][1][i]); y = km_quantile(X["E"][0][j], X["E"][1][j]); bs.append(math.log(x / y))
    lr[N] = (math.log(e["Q/E"][0]), float(np.std(bs))); res[N] = e
w = np.array([1 / lr[N][1] ** 2 for N in lr]); m = np.array([lr[N][0] for N in lr]); pooled = float((w * m).sum() / w.sum()); se = float(1 / math.sqrt(w.sum()))
res["pooled_Q_over_E"] = dict(ratio=math.exp(pooled), ci=[math.exp(pooled - 1.96 * se), math.exp(pooled + 1.96 * se)], cochran_Q=float((w * (m - pooled) ** 2).sum()))
json.dump(res, open(OUT, "w"), indent=1, default=float)
for N in range(27, 33):
    e = res[N]; print(N, {k: round(v, 1) if isinstance(v, float) else v for k, v in e["median"].items()}, "Q/E", [round(x, 2) for x in e["Q/E"]], "Q/U", [round(x, 2) for x in e["Q/U"]], "opt", e["pool_has_opt"], "fb", round(e["fallback_per_run"], 1))
print(res["pooled_Q_over_E"])
