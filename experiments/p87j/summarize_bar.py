"""Summarise bar-curve rows (csv from p87_runner.py bar) into results/p87j/bar_summary.json. Usage: python summarize_bar.py rows.csv"""
import csv, sys, json, math, collections
d = collections.defaultdict(lambda: [0, 0, 0, 0, 0.0])
for r in csv.DictReader(open(sys.argv[1])):
    x = d[int(r["N"])]; x[0] += int(r["n_opt"]); x[1] += int(r["nsamp"]); x[2] += int(int(r["n_opt"]) > 0); x[3] += 1; x[4] += float(r["core_s"])
out = {}
for N in sorted(d):
    k, n, q, reps, cs = d[N]; p = k / n; c = 40 * N + 1
    out[N] = dict(n_opt=k, n_samples=n, p=p, reps=reps, reps_with_opt=q, c=c, c_over_p=(c / p if p else None), ln2_c_over_p=(math.log(2) * c / p if p else None))
out["core_hours"] = sum(v[4] for v in d.values()) / 3600
json.dump(out, open("results/p87j/bar_summary.json", "w"), indent=1)
