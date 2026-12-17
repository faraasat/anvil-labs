"""P87e analysis as registered: per-replicate median TTS -> median over replicates; kappa over N=40..50; ratios seeded/R; bootstrap (replicates, then runs), 2000 resamples."""
import json, numpy as np
rng = np.random.default_rng(87)
d = json.load(open("results/p87e/raw.json"))
CAP = 2_000_000_000
Ns = [40, 42, 44, 46, 48, 50]; arms = ["R", "C-SA-40N", "C-RAND"]
T = {}   # (arm,N) -> list over replicates of arrays of tts
CS = {}
for x in d:
    T.setdefault((x["arm"], x["N"]), []).append(np.array([t[0] for t in x["tts"]], float))
    CS.setdefault((x["arm"], x["N"]), []).append(x["c_seed"])
def stat(reps):  # median over replicates of per-replicate median
    return np.median([np.median(r) for r in reps])
def boot(reps):
    n = len(reps); out = []
    for _ in range(2000):
        idx = rng.integers(0, n, n)
        out.append(stat([rng.choice(reps[i], len(reps[i])) for i in idx]))
    return np.array(out)
res = {"cells": {}, "kappa": {}, "ratio": {}}
B = {}
for a in arms:
    for N in Ns:
        reps = T[(a, N)]; b = boot(reps); B[(a, N)] = b
        allr = np.concatenate(reps)
        res["cells"][f"{a}|{N}"] = {"nrep": len(reps), "median": float(stat(reps)), "lo": float(np.percentile(b, 2.5)), "hi": float(np.percentile(b, 97.5)),
                                    "censored_share": float((allr >= CAP).mean()), "seed_opt_share": float(np.mean([r[0] <= 100 for r in reps]))}
        res["cells"][f"{a}|{N}"]["c_seed"] = float(np.mean(CS[(a, N)]))
def kappa(vals): return float(np.exp(np.polyfit(Ns, np.log(vals), 1)[0]))
for a in arms:
    k = kappa([stat(T[(a, N)]) for N in Ns])
    kb = [kappa([B[(a, N)][i] for N in Ns]) for i in range(2000)]
    cens = [res["cells"][f"{a}|{N}"]["censored_share"] for N in Ns]
    res["kappa"][a] = {"kappa": k, "lo": float(np.percentile(kb, 2.5)), "hi": float(np.percentile(kb, 97.5)), "max_censored_share": max(cens)}
for a in arms[1:]:
    for N in Ns:
        r = B[(a, N)] / B[("R", N)]
        res["ratio"][f"{a}|{N}"] = {"ratio": res["cells"][f"{a}|{N}"]["median"] / res["cells"][f"R|{N}"]["median"], "lo": float(np.percentile(r, 2.5)), "hi": float(np.percentile(r, 97.5))}
    dk = [kappa([B[(a, N)][i] for N in Ns]) - kappa([B[("R", N)][i] for N in Ns]) for i in range(2000)]
    res["kappa"][a + "-R"] = {"diff": res["kappa"][a]["kappa"] - res["kappa"]["R"]["kappa"], "lo": float(np.percentile(dk, 2.5)), "hi": float(np.percentile(dk, 97.5))}
json.dump(res, open("results/p87e/summary.json", "w"), indent=1)
for k, v in res["cells"].items(): print(k, v["nrep"], "%.3g [%.3g, %.3g]" % (v["median"], v["lo"], v["hi"]), "cens %.2f seedopt %.2f cseed %.3g" % (v["censored_share"], v["seed_opt_share"], v["c_seed"]))
for k, v in res["ratio"].items(): print("ratio", k, "%.2f [%.2f, %.2f]" % (v["ratio"], v["lo"], v["hi"]))
for k, v in res["kappa"].items(): print("kappa", k, v)
