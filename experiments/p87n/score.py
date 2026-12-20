"""P87n scoring (registered estimator). Usage: python3 score.py STORE_DIR OUT.json
Part A: test_N.json (p_q, r, gain). Part B: partB_N.csv, arms Q and R; KM median of charged total
(tts1 + seed_cost; censored runs at cap + seed_cost), ratio Q/R with 95% bootstrap (2000 resamples).
ANVIL check (c=1 per shot): ln2/p_q + 1 + K < T0, K=100; also c=N. T0 = KM median of the R arm
(N=27-30); for N=31,32 T0 is extrapolated with the growth base measured on the R arm over N=27-30."""
import csv, json, math, os, random, sys
D, OUT = sys.argv[1], sys.argv[2]
INF = float("inf"); CAP = 2e8; K = 100
def km_median(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; d = c = 0
        while i < n and obs[i][0] == t:
            d += obs[i][1]; c += 1 - obs[i][1]; i += 1
        atrisk = n - (i - d - c)
        if d: surv *= 1 - d / atrisk
        if surv <= 0.5: return t
    return INF
def ci(a, b, B=2000):
    rnd = random.Random(7); pt = km_median(a) / km_median(b); bs = []
    for _ in range(B):
        x = km_median([rnd.choice(a) for _ in a]); y = km_median([rnd.choice(b) for _ in b])
        bs.append(x / y if y not in (0, INF) and x != INF else INF)
    bs.sort(); return pt, bs[int(.025 * B)], bs[int(.975 * B)]
res = {}
for N in range(27, 33):
    f = os.path.join(D, f"test_{N}.json")
    if not os.path.exists(f): continue
    a = json.load(open(f)); e = dict(p_q=a["p_q"], p_u=a["p_u"], r=a["r"], gain=a["gain"], n_opt=a["n_opt"])
    e["ln2_over_p_q"] = math.log(2) / a["p_q"]
    g = os.path.join(D, f"partB_{N}.csv")
    if os.path.exists(g):
        rows = {"Q": [], "R": []}
        for r in csv.DictReader(open(g)):
            hit = r["status"] == "1"
            rows[r["arm"]].append(((float(r["tts1"]) if hit else CAP) + float(r["seed_cost"]), hit))
        e["T0"] = km_median(rows["R"]); e["KM_Q"] = km_median(rows["Q"])
        e["hits"] = {k: sum(h for _, h in v) for k, v in rows.items()}; e["runs"] = {k: len(v) for k, v in rows.items()}
        e["pool_has_opt_frac"] = sum(int(r["pool_has_opt"]) for r in csv.DictReader(open(g)) if r["arm"] == "Q") / max(1, e["runs"]["Q"])
        e["ratio_Q_over_R"] = ci(rows["Q"], rows["R"])
    res[N] = e
t0 = {N: v["T0"] for N, v in res.items() if "T0" in v and v["T0"] < INF}
BASE = 1.401  # growth base of random-start MTS over N=27-37 (results/p87j walk scaling, registered earlier)
if t0:
    anchor = math.exp(sum(math.log(t / BASE ** (N - 30)) for N, t in t0.items()) / len(t0))
    for N, e in res.items():
        if "T0" not in e: e["T0"] = anchor * BASE ** (N - 30); e["T0_extrapolated"] = True
    res["anchor_T0_at_30"] = anchor
for N, e in list(res.items()):
    if not isinstance(N, int) or "T0" not in e: continue
    e["bar_c1"] = e["ln2_over_p_q"] + 1 + K; e["bar_cN"] = e["ln2_over_p_q"] * N + N + K
    e["passes_c1"] = e["bar_c1"] < e["T0"]; e["passes_cN"] = e["bar_cN"] < e["T0"]
json.dump(res, open(OUT, "w"), indent=1, default=str)
for N, e in res.items(): print(N, json.dumps(e, default=str))
