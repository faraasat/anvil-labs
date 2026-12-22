"""Score P87r. Usage: score_restart.py DATA_DIR RUNS_CSV OUT_JSON  (DATA_DIR holds the archived p87*.csv files)"""
import csv, sys, json, numpy as np
D, F, O = sys.argv[1:4]; INF = 1e18; rng = np.random.default_rng(20270022); B = 10000
rows = lambda f: csv.DictReader(open(f"{D}/{f}"))
plain = {}; add = lambda n, v: plain.setdefault(n, []).append(v)
for r in rows("p87g_runs.csv"):
    if r["arm"] == "R": add(int(r["N"]), INF if r["censored_at_cap_2e9"] == "1" else float(r["tts_evaluations"]))
for r in rows("p87i_rerun_runs.csv"):          # master 20261218 repeats study 1, so only the second seed is new
    if r["arm"] == "R" and r["master_seed"] == "20261219": add(int(r["N"]), INF if r["censored_at_cap_2e9"] == "1" else float(r["tts_primary_evaluations"]))
for r in rows("p87j_labs_heldout_runs.csv"):
    if r["arm"] == "R": add(int(r["N"]), float(r["tts1"]) if r["status"] == "1" else INF)
lc = {(r["N"], r["run"]): r for r in rows("p87j_labs_blind_longcap_runs.csv") if r["arm"] == "R"}
for r in rows("p87j_labs_blind_runs.csv"):
    if r["arm"] == "R":
        r = lc.get((r["N"], r["run"]), r); add(int(r["N"]), float(r["tts1"]) if r["status"] == "1" else INF)
walk = {}
for r in rows("p87j_walk_scaling_runs.csv"): walk.setdefault(int(r["N"]), []).append(float(r["tts"]) if r["status"] == "1" else INF)
opt, tot = {}, {}
for r in rows("p87j_labs_bar_replicates.csv"):
    n = int(r["N"]); opt[n] = opt.get(n, 0) + int(r["n_opt"]); tot[n] = tot.get(n, 0) + int(r["nsamp"])
new = {}
for r in csv.DictReader(open(F)): new.setdefault(int(r["N"]), []).append(float(r["tts"]) if r["status"] == "1" else INF)
q50 = lambda x, ax=-1: np.quantile(x, .5, axis=ax, method="inverted_cdf")
boot = lambda x: q50(np.asarray(x)[rng.integers(0, len(x), (B, len(x)))])
ci = lambda b: [float(v) for v in np.quantile(b, [.025, .975], method="nearest")]
fc = {41: 8.5e7, 43: 8.8e7, 45: 9.2e7}; out = {}
for n in sorted(new):
    bn, bp, bw = boot(new[n]), boot(plain[n]), boot(walk[n]); m, pm, w = (float(q50(np.array(x))) for x in (new[n], plain[n], walk[n]))
    k = opt[n]; price = np.log(2) * (40*n + 1) * tot[n] / k; pb = np.log(2)*(40*n+1)*tot[n]/rng.gamma(k + .5, size=B)
    out[n] = dict(runs=len(new[n]), found=int(sum(x < INF for x in new[n])), restarted=m, restarted_ci=ci(bn), plain_runs=len(plain[n]), plain=pm, ratio=m/pm, ratio_ci=ci(bn/bp),
                  price=float(price), R_restart=float(price/m), R_restart_ci=ci(pb/bn), walk=w, walk_over_restarted=w/m, walk_ci=ci(bw/bn), forecast_ratio=(m/fc[n] if n in fc else None))
    o = out[n]; g = lambda v: "%.2g" % v
    print(n, o["runs"], o["found"], "restart", g(m), [g(v) for v in o["restarted_ci"]], "| plain", g(pm), "ratio", g(o["ratio"]), [g(v) for v in o["ratio_ci"]], "| R_re", g(o["R_restart"]), [g(v) for v in o["R_restart_ci"]], "| walk/re", g(o["walk_over_restarted"]), [g(v) for v in o["walk_ci"]], "| fc", o["forecast_ratio"] and g(o["forecast_ratio"]))
json.dump(out, open(O, "w"), indent=1)
