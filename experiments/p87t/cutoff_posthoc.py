"""Post hoc cutoff check on the 900 restarted runs of P87r. Each block is an independent draw of the plain search up to 1e7 evaluations, so the
median for any cutoff tau <= 1e7 follows from q(tau) = share of blocks finished by tau: median = tau * ln2 / -ln(1-q). Intervals: 4000 bootstrap resamples over runs.
python cutoff_posthoc.py p87r_runs.csv out.json"""
import csv, sys, json, numpy as np
T, CUTS = 1e7, (1e6, 2e6, 3e6, 5e6, 7e6, 1e7); rng = np.random.default_rng(20261225); g, out = {}, {}
for r in csv.DictReader(open(sys.argv[1])): g.setdefault(int(r["N"]), []).append(float(r["tts"]))
for N, t in sorted(g.items()):
    t = np.array(t); b = np.floor((t - 1) / T) + 1; last = t - T * (b - 1); med = lambda i, c: c * np.log(2) / -np.log1p(-np.minimum((last[i] <= c).sum(-1) / b[i].sum(-1), 1 - 1e-12))
    ix = rng.integers(0, len(t), (4000, len(t))); base = med(ix, T); row = {}
    for c in CUTS:
        with np.errstate(divide="ignore"): v = med(ix, c)
        m = med(np.arange(len(t))[None], c)[0]; row[f"{c:.0e}"] = dict(median=float(m), ci=[float(x) for x in np.quantile(v, (.025, .975))], ratio_to_1e7=float(m / med(np.arange(len(t))[None], T)[0]), ratio_ci=[float(x) for x in np.quantile(v / base, (.025, .975))])
    out[N] = row; print(N, " ".join(f"{k}:{x['ratio_to_1e7']:.2f}({x['ratio_ci'][0]:.2f}-{x['ratio_ci'][1]:.2f})" for k, x in row.items()))
json.dump(out, open(sys.argv[2], "w"), indent=1)
