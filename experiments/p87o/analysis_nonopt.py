"""P87o-2: does a pool without an optimum help the downstream search? (exploratory, post hoc)
Uses the 100-run study (p87g, master 20261218): annealing pool (C-SA-DIV) split by whether the best seed sample was an optimum
(best_seed_sample_energy == certified optimum) and by the energy gap of the best sample; uncharged evaluations (the search only).
Usage: python analysis_nonopt.py DATADIR OUT.json"""
import csv, json, sys
import numpy as np
from km import *
D, OUT = sys.argv[1], sys.argv[2]
opt = {int(r["N"]): int(r["optimal_energy"]) for r in csv.DictReader(open(D + "labs_optimal_energies.csv"))}
rows = list(csv.DictReader(open(D + "p87g_runs.csv")))
def sel(N, arm, f=lambda r: True):
    rs = [r for r in rows if int(r["N"]) == N and r["arm"] == arm and f(r)]
    return np.array([float(r["tts_evaluations"]) for r in rs]), np.array([r["censored_at_cap_2e9"] == "0" for r in rs])
out = {}
for N in (40, 42, 44, 46):
    gap = lambda r: int(r["best_seed_sample_energy"]) - opt[N]
    R = sel(N, "R"); Pall = sel(N, "C-SA-DIV")
    Pwith = sel(N, "C-SA-DIV", lambda r: gap(r) == 0); Pno = sel(N, "C-SA-DIV", lambda r: gap(r) > 0)
    e = {"n_with": len(Pwith[0]), "n_without": len(Pno[0]),
         "R_median": km_quantile(*R), "R_reached": int(R[1].sum()),
         "with_opt_median": km_quantile(*Pwith), "with_opt_reached": int(Pwith[1].sum()),
         "no_opt_median": km_quantile(*Pno), "no_opt_reached": int(Pno[1].sum()),
         "no_opt_over_R": boot_ratio(Pno, R, km_quantile)[:3],
         "no_opt_success_1e8": success_by(*Pno, 1e8), "R_success_1e8": success_by(*R, 1e8),
         "no_opt_success_1e9": success_by(*Pno, 1e9), "R_success_1e9": success_by(*R, 1e9)}
    # by gap tercile of the best sample (coarse): small gap vs large gap among runs with no optimum
    gaps = sorted(set(gap(r) for r in rows if int(r["N"]) == N and r["arm"] == "C-SA-DIV" and gap(r) > 0))
    e["gaps"] = gaps
    e["by_gap_success_2e9"] = {g: [int(sel(N, "C-SA-DIV", lambda r, g=g: gap(r) == g)[1].sum()), len(sel(N, "C-SA-DIV", lambda r, g=g: gap(r) == g)[0])] for g in [0] + gaps}
    out[N] = e
json.dump(out, open(OUT, "w"), indent=1, default=float)
for N, e in out.items():
    print(N, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in e.items() if k not in ("no_opt_over_R",)}, [None if x is None else round(x, 2) for x in e["no_opt_over_R"]])

# Mixture-model check: if a pool without an optimum is no better than a random start, the pool's uncharged time satisfies
# P(X <= t) = q + (1-q) F_R(t), with q the share of pools holding an optimum. Predict the pool median from q and the R curve.
mix = {}
rng = np.random.default_rng(11)
for N in (40, 42, 44, 46):
    R = sel(N, "R"); P = sel(N, "C-SA-DIV"); q = out[N]["n_with"] / 100.0
    def pred_median(Rt, Re, q):
        lvl = (0.5 - q) / (1 - q)
        return km_quantile(Rt, Re, lvl) if lvl > 0 else 1.0
    pm = pred_median(*R, q)
    # bootstrap the prediction and the observed median
    obs = km_quantile(*P)
    bsp = []; bso = []
    for _ in range(2000):
        i = rng.integers(0, 100, 100); j = rng.integers(0, 100, 100)
        qq = float(np.mean([out_has for out_has in (np.array([int(r["best_seed_sample_energy"]) - opt[N] == 0 for r in rows if int(r["N"]) == N and r["arm"] == "C-SA-DIV"])[j])]))
        bsp.append(pred_median(R[0][i], R[1][i], qq)); bso.append(km_quantile(P[0][j], P[1][j]))
    ok = lambda a: np.array([x for x in a if np.isfinite(x)])
    mix[N] = dict(q=q, predicted_median=pm, observed_median=obs, pred_ci=[float(np.quantile(ok(bsp), .025)), float(np.quantile(ok(bsp), .975))], obs_ci=[float(np.quantile(ok(bso), .025)), float(np.quantile(ok(bso), .975))])
    print("mixture", N, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in mix[N].items()})
json.dump({"by_N": out, "mixture": mix}, open(OUT, "w"), indent=1, default=float)
