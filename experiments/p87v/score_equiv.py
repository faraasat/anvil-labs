"""P87v: corrected seeded-search ratios. python score_equiv.py DIR OUT.json   (qr_N.csv: arms Q, R; eu_N.csv: arms E, U; charged total = seed cost + evaluations)
Ratio of Kaplan-Meier medians per length; a run at the cap counts as longer than any finished run. Pooled = geometric mean over lengths. Percentile intervals from
4000 bootstrap resamples of the runs within arm and length. Equivalent only if the pooled 90% interval lies in 0.80 to 1.25. Pools without an optimum are also scored alone."""
import csv, glob, json, os, sys
import numpy as np
D, OUT = sys.argv[1:3]; g = np.random.default_rng(20270054); T, H = {}, {}
for f in glob.glob(os.path.join(D, "qr_*.csv")) + glob.glob(os.path.join(D, "eu_*.csv")):
    for r in csv.DictReader(open(f)):
        k = r["arm"], int(r["N"]); T.setdefault(k, []).append(float(r["seed_cost"]) + float(r["tts1"]) if r["status"] == "1" else np.inf); H.setdefault(k, []).append(int(r["pool_has_opt"]))
Ns = sorted({n for _, n in T}); B = {}; M = {}
for k, v in T.items():
    v = np.array(v); no = v[np.array(H[k]) == 0]
    for tag, x in ((k, v), (("no_" + k[0], k[1]), no)):
        M[tag] = float(np.median(x)); B[tag] = np.median(x[g.integers(0, len(x), (4000, len(x)))], 1)
q = lambda b, a: [float(x) for x in np.quantile(b, a)]
res = dict(lengths=Ns, median={f"{a}_{n}": M[a, n] for a, n in M}, held={f"{a}_{n}": int(sum(H[a, n])) for a, n in H}, unfinished={f"{a}_{n}": int(np.isinf(T[a, n]).sum()) for a, n in T}, ratios={})
for a, b in (("Q", "R"), ("Q", "E"), ("E", "R"), ("U", "R"), ("no_Q", "R")):
    L = np.mean([np.log(B[a, n] / B[b, n]) for n in Ns], 0); p = float(np.exp(np.mean([np.log(M[a, n] / M[b, n]) for n in Ns])))
    c = np.exp(q(L, (.05, .95))).tolist(); res["ratios"][a + "/" + b] = dict(per_length={n: [M[a, n] / M[b, n]] + q(B[a, n] / B[b, n], (.025, .975)) for n in Ns}, pooled=p, ci95=np.exp(q(L, (.025, .975))).tolist(), ci90=c, equivalent=bool(c[0] >= .8 and c[1] <= 1.25))
    print(a + "/" + b, "pooled %.3f" % p, "90%% %.3f to %.3f" % tuple(c), res["ratios"][a + "/" + b]["equivalent"], {n: "%.2f (%.2f to %.2f)" % tuple(v) for n, v in res["ratios"][a + "/" + b]["per_length"].items()})
print(res["held"], res["unfinished"]); json.dump(res, open(OUT, "w"), indent=1)
