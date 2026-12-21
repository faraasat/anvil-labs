"""P87o-3: numerical companions of the exact criterion (exploratory). Usage: python analysis_theory.py DATADIR RESULTSDIR OUT.json
(a) exact versus approximate sample count; (b) target probability q; (c) finite-sample intervals for p (Clopper-Pearson, rule of three);
(d) break-even cost per shot for the circuit pools; (e) exact best-case pool median under the mixture model with the empirical random-start curve;
(f) pooled quantum ratio, equivalence margins and power."""
import csv, json, math, sys
import numpy as np
from km import *
D, RES, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
out = {}
# (a) exact vs approximate
def S_exact(p, q=0.5): return math.ceil(math.log(1 - q) / math.log(1 - p))
def S_approx(p, q=0.5): return math.ceil(-math.log(1 - q) / p)
out["a"] = [{"p": p, "S_exact": S_exact(p), "ln2_over_p": math.log(2) / p, "ceil_ln2_over_p": S_approx(p)} for p in (0.9, 0.5, 0.3, 0.1, 1e-2, 1e-3, 1e-6, 1e-7)]
out["b"] = [{"q": q, "p": 1e-6, "S_exact": S_exact(1e-6, q), "S_over_S_half": S_exact(1e-6, q) / S_exact(1e-6)} for q in (0.5, 0.9, 0.99)]
# (c) Clopper-Pearson via beta quantiles (bisection on the binomial cdf, no scipy needed)
def binom_cdf(k, n, p):
    # P(X<=k) with log-gamma for stability
    s = 0.0
    for i in range(0, k + 1):
        s += math.exp(math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log1p(-p)) if 0 < p < 1 else (1.0 if i == 0 and p == 0 else 0.0)
    return s
def cp(k, n, alpha=0.05):
    lo = 0.0 if k == 0 else None; hi = 1.0 if k == n else None
    if lo is None:
        a, b = 0.0, k / n
        for _ in range(80):
            m = (a + b) / 2
            if 1 - binom_cdf(k - 1, n, m) > alpha / 2: b = m
            else: a = m
        lo = (a + b) / 2
    if hi is None:
        a, b = k / n, 1.0
        for _ in range(80):
            m = (a + b) / 2
            if binom_cdf(k, n, m) > alpha / 2: a = m
            else: b = m
        hi = (a + b) / 2
    return lo, hi
rows = list(csv.DictReader(open(D + "p87j_labs_bar_replicates.csv")))
agg = {}
for r in rows:
    if r["kind"] != "bar": continue
    a = agg.setdefault(int(r["N"]), [0, 0, 0]); a[0] += int(r["n_opt"]); a[1] += int(r["nsamp"]); a[2] += 1
cpi = {}
for N, (k, n, reps) in sorted(agg.items()):
    if N < 36: continue
    # count-level interval: treat the pooled samples as binomial (ignores replicate dispersion)
    lo, hi = cp(min(k, 5000), n) if k < 5000 else (k / n * 0.9, k / n * 1.1)
    cpi[N] = dict(k=k, n=n, reps=reps, p_hat=k / n, cp_lo=lo, cp_hi=hi, rule_of_three_upper=3 / n)
out["c"] = cpi
# (d) break-even cost per shot, circuit pools: viable iff S*c + K < T0, S = ceil(ln2/-ln(1-p)); c* = (T0-K)/S
sm = json.load(open(RES + "p87n/summary.json"))
out["d"] = {}
for N in range(27, 33):
    e = sm[str(N)]; S = S_exact(e["p_q"]); K = 100
    out["d"][N] = dict(S=S, T0=e["T0"], c_star=(e["T0"] - K) / S, c_star_over_N=(e["T0"] - K) / S / N)
# (e) exact best-case pool median under the mixture model, empirical random-start curve (N=40,42,44; run1+run3 pooled R)
sys.path.insert(0, ".")
runs = {}
for r in csv.DictReader(open(D + "p87i_rerun_runs.csv")):
    if r["arm"] == "R": runs.setdefault(int(r["N"]), []).append((float(r["tts_primary_evaluations"]), r["censored_at_cap_2e9"] == "0"))
out["e"] = {}
for N in (40, 42, 44):
    t = np.array([x[0] for x in runs[N]]); ev = np.array([x[1] for x in runs[N]])
    T0 = km_quantile(t, ev); k, n, _ = agg[N]; p = k / n; c = 40 * N + 1; K = 100
    best = (float("inf"), None)
    for s in np.unique(np.concatenate([np.geomspace(1, 1e7, 400), [S_exact(p)]])).astype(int):
        q = 1 - (1 - p) ** s
        if q >= 0.5: med = s * c + K
        else:
            lvl = (0.5 - q) / (1 - q); med = s * c + K + km_quantile(t, ev, lvl)
        if med < best[0]: best = (med, int(s))
    out["e"][N] = dict(T0=T0, p=p, c=c, S_half=S_exact(p), anvil_price=S_exact(p) * c + K, best_median=best[0], best_s=best[1], best_beats_T0=best[0] < T0)
# (f) quantum pooled ratio and power from the seeded-search records
rec = {}
for r in csv.DictReader(open(D + "p87n_partB_runs.csv")):
    rec.setdefault((int(r["N"]), r["arm"]), []).append((float(r["tts1"]) + float(r["seed_cost"]), r["status"] == "1"))
lr = {}; rng = np.random.default_rng(5)
for N in range(27, 33):
    Q = [(np.array([x[0] for x in rec[(N, "Q")]]), np.array([x[1] for x in rec[(N, "Q")]]))][0]
    R = (np.array([x[0] for x in rec[(N, "R")]]), np.array([x[1] for x in rec[(N, "R")]]))
    pt = km_quantile(*Q) / km_quantile(*R); bs = []
    for _ in range(2000):
        i = rng.integers(0, 100, 100); j = rng.integers(0, 100, 100)
        bs.append(math.log(km_quantile(Q[0][i], Q[1][i]) / km_quantile(R[0][j], R[1][j])))
    lr[N] = (math.log(pt), float(np.std(bs)))
w = np.array([1 / lr[N][1] ** 2 for N in lr]); m = np.array([lr[N][0] for N in lr])
pooled = float((w * m).sum() / w.sum()); se = float(1 / math.sqrt(w.sum()))
# heterogeneity (Cochran Q) to decide whether a fixed-effect pool is reasonable
Qs = float((w * (m - pooled) ** 2).sum())
out["f"] = dict(per_length={N: dict(log_ratio=lr[N][0], se=lr[N][1], ratio=math.exp(lr[N][0])) for N in lr}, pooled_ratio=math.exp(pooled),
                pooled_ci=[math.exp(pooled - 1.96 * se), math.exp(pooled + 1.96 * se)], se_log=se, cochran_Q=Qs,
                min_detectable_ratio_one_length_80pct=math.exp(2.8 * float(np.mean([lr[N][1] for N in lr]))), min_detectable_ratio_pooled_80pct=math.exp(2.8 * se))
json.dump(out, open(OUT, "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float)[:6000])
