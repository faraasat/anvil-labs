"""P87g analysis as registered: Kaplan-Meier medians with right censoring at the cap, bootstrap over runs, kappa over uncensored-median lengths, ratios seeded/R, fixed-budget shares."""
import json, os, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STORE = os.path.join(os.environ.get("RESEARCH_STORE", os.path.expanduser("~/research-store")), "p87", "p87g")
d = json.load(open(os.path.join(STORE, "raw.json")))
CAP = 2_000_000_000; Ns = [40, 42, 44, 46, 48, 50]; arms = ["R", "C-SA-DIV", "C-RAND-DIV"]
rng = np.random.default_rng(20261218)
runs = {}
for u in d:
    for r in u["runs"]:
        runs.setdefault((u["arm"], u["N"]), []).append((r["tts"], r["tts"] >= CAP or r["status"] != 0 and r["tts"] >= CAP, r["c_seed"]))
def km_median(t, cens):
    """t: times, cens: bool censored. Returns (median, censored_flag). Median = smallest t with S(t) <= 0.5; if none, CAP and flag True (lower bound)."""
    o = np.argsort(t, kind="stable"); t = np.asarray(t)[o]; c = np.asarray(cens)[o]; n = len(t); S = 1.0; at = n
    for i in range(n):
        if not c[i]:
            S *= 1 - 1.0 / at
            if S <= 0.5: return float(t[i]), False
        at -= 1
    return float(CAP), True
def cell(a, N, idx=None):
    r = runs[(a, N)]; r = r if idx is None else [r[i] for i in idx]
    return km_median([x[0] for x in r], [x[1] for x in r])
res = {"cells": {}, "kappa": {}, "ratio": {}}
boot = {}
for a in arms:
    for N in Ns:
        n = len(runs[(a, N)]); m, cflag = cell(a, N)
        bs = np.array([cell(a, N, rng.integers(0, n, n))[0] for _ in range(2000)]); boot[(a, N)] = bs
        t = np.array([x[0] for x in runs[(a, N)]]); cens = np.array([x[1] for x in runs[(a, N)]])
        res["cells"][f"{a}|{N}"] = {"n": n, "km_median": m, "median_censored": cflag, "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5)),
            "censored_share": float(cens.mean()), "under_1e8": float((t < 1e8).mean()), "under_5e8": float((t < 5e8).mean()), "c_seed": float(np.mean([x[2] for x in runs[(a, N)]]))}
fit_N = [N for N in Ns if all(not res["cells"][f"{a}|{N}"]["median_censored"] for a in arms)]
res["fit_lengths"] = fit_N
def kap(vals): return float(np.exp(np.polyfit(fit_N, np.log(vals), 1)[0])) if len(fit_N) >= 3 else None
for a in arms:
    k = kap([res["cells"][f"{a}|{N}"]["km_median"] for N in fit_N])
    kb = [kap([boot[(a, N)][i] for N in fit_N]) for i in range(2000)] if k else []
    res["kappa"][a] = {"kappa": k, "lo": float(np.percentile(kb, 2.5)) if kb else None, "hi": float(np.percentile(kb, 97.5)) if kb else None}
for a in arms[1:]:
    for N in Ns:
        rr = boot[(a, N)] / boot[("R", N)]
        res["ratio"][f"{a}|{N}"] = {"ratio": res["cells"][f"{a}|{N}"]["km_median"] / res["cells"]["R|%d" % N]["km_median"], "lo": float(np.percentile(rr, 2.5)), "hi": float(np.percentile(rr, 97.5))}
    if fit_N and res["kappa"]["R"]["kappa"]:
        dk = [kap([boot[(a, N)][i] for N in fit_N]) - kap([boot[("R", N)][i] for N in fit_N]) for i in range(2000)]
        res["kappa"][a + "-R"] = {"diff": res["kappa"][a]["kappa"] - res["kappa"]["R"]["kappa"], "lo": float(np.percentile(dk, 2.5)), "hi": float(np.percentile(dk, 97.5))}
os.makedirs(os.path.join(ROOT, "results", "p87g"), exist_ok=True)
json.dump(res, open(os.path.join(ROOT, "results", "p87g", "summary.json"), "w"), indent=1)
for k, v in res["cells"].items(): print(k, v["n"], "%.3g%s [%.3g, %.3g] cens %.2f <1e8 %.2f <5e8 %.2f" % (v["km_median"], "+" if v["median_censored"] else "", v["lo"], v["hi"], v["censored_share"], v["under_1e8"], v["under_5e8"]))
for k, v in res["ratio"].items(): print("ratio", k, "%.2f [%.2f, %.2f]" % (v["ratio"], v["lo"], v["hi"]))
print("fit lengths", fit_N); [print("kappa", k, v) for k, v in res["kappa"].items()]
