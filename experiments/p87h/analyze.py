"""P87h analysis as registered: KM medians with bootstrap, ratios L/R and L/C-SA-DIV (R, C-SA-DIV from P87g), pool-hit shares with Wilson intervals."""
import json, os, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = lambda x: os.path.join(os.environ.get("RESEARCH_STORE", os.path.expanduser("~/research-store")), "p87", x)
CAP = 2_000_000_000; OPT = {40: 108, 42: 101, 44: 122}
runs = {}
for f, key in (("p87h", "arm"), ("p87g", "arm")):
    for u in json.load(open(os.path.join(S(f), "raw.json"))):
        if f == "p87g" and u["arm"] not in ("R", "C-SA-DIV"): continue
        for r in u["runs"]: runs.setdefault((u["arm"], u["N"]), []).append((r["tts"], r["tts"] >= CAP, r["c_seed"], r["best_sample_E"]))
def km(t, c):
    o = np.argsort(t, kind="stable"); t = np.asarray(t)[o]; c = np.asarray(c)[o]; S_ = 1.0; at = len(t)
    for i in range(len(t)):
        if not c[i]:
            S_ *= 1 - 1.0 / at
            if S_ <= 0.5: return float(t[i])
        at -= 1
    return float(CAP)
def cell(a, N, idx=None):
    r = runs[(a, N)]; r = r if idx is None else [r[i] for i in idx]; return km([x[0] for x in r], [x[1] for x in r])
def wil(x, n, z=1.96):
    p = x / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [(c - h) / d, (c + h) / d]
rng = np.random.default_rng(20261219); res = {"cells": {}, "ratio": {}, "hit": {}}; boot = {}
for N in (40, 42, 44):
    for a in ("R", "C-SA-DIV", "L-DIV", "L-1M"):
        n = len(runs[(a, N)]); bs = np.array([cell(a, N, rng.integers(0, n, n)) for _ in range(2000)]); boot[(a, N)] = bs
        t = np.array([x[0] for x in runs[(a, N)]]); hit = sum(1 for x in runs[(a, N)] if x[3] == OPT[N])
        res["cells"][f"{a}|{N}"] = {"n": n, "km_median": cell(a, N), "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5)), "under_5e8": float((t < 5e8).mean()), "pool_best_optimal": hit / n, "pool_best_wilson": wil(hit, n), "c_seed": float(np.mean([x[2] for x in runs[(a, N)]]))}
    for a in ("L-DIV", "L-1M"):
        for b in ("R", "C-SA-DIV"):
            q = boot[(a, N)] / np.maximum(boot[(b, N)], 1)
            res["ratio"][f"{a}/{b}|{N}"] = {"ratio": res["cells"][f"{a}|{N}"]["km_median"] / res["cells"][f"{b}|{N}"]["km_median"], "lo": float(np.percentile(q, 2.5)), "hi": float(np.percentile(q, 97.5))}
os.makedirs(os.path.join(ROOT, "results", "p87h"), exist_ok=True); json.dump(res, open(os.path.join(ROOT, "results", "p87h", "summary.json"), "w"), indent=1)
for k, v in res["cells"].items(): print(k, v["n"], "%.3g [%.3g, %.3g] <5e8 %.2f poolopt %.2f" % (v["km_median"], v["lo"], v["hi"], v["under_5e8"], v["pool_best_optimal"]))
for k, v in res["ratio"].items(): print("ratio", k, "%.2f [%.2f, %.2f]" % (v["ratio"], v["lo"], v["hi"]))
