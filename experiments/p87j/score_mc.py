"""Score P87k/P87l blind phase: usage score_mc.py DIR OUT.json. KM medians of charged totals (tts1 + seed_cost; censored at cap + seed_cost)."""
import csv, glob, json, math, random, sys
d, outp = sys.argv[1], sys.argv[2]; pred = json.load(open(d + "/predictions.json")); rnd = random.Random(11)
rows = {}; bar = {}
for f in glob.glob(d + "/blind_out/*.csv"):
    for r in csv.DictReader(open(f)):
        n = int(r["n"])
        if r["kind"] == "bar": bar.setdefault(n, []).append(int(r["n_opt"]))
        else: rows.setdefault((n, r["arm"] if r["kind"] == "mts" else "saw"), []).append((float(r["tts1"]) + float(r["seed_cost"]), r["status"] == "1"))
def km(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; dd = c = 0
        while i < n and obs[i][0] == t: dd += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if dd: surv *= 1 - dd / (n - (i - dd - c))
        if surv <= 0.5: return t
    return float("inf")
def boot(a, b, B=1000):
    v = []
    for _ in range(B):
        x = km([rnd.choice(a) for _ in a]); y = km([rnd.choice(b) for _ in b])
        if x < float("inf") and y < float("inf"): v.append(x / y)
    v.sort(); return (v[int(.025 * len(v))], v[int(.975 * len(v))]) if len(v) > 200 else None
out = {}
for n in (110, 150, 190, 230):
    pr = pred[str(n)]; k = sum(bar[n]); S = 1e5 * len(bar[n]); p = k / S; R_ = rows[(n, "R")]; P_ = rows[(n, "SADIV")]; W_ = rows[(n, "saw")]
    T0 = km(R_); Tp = km(P_); Tw = km(W_); c = 40 * n + 1
    o = dict(n=n, reps=len(bar[n]), n_opt=k, p=p, p_pred=pr["p_pred"], p_in=pr["p_95"][0] <= p <= pr["p_95"][1],
             T0=T0, T0_pred=pr["T0_pred"], T0_in=pr["T0_95"][0] <= T0 <= pr["T0_95"][1], hitsR=sum(h for _, h in R_), hitsPool=sum(h for _, h in P_), hitsWalk=sum(h for _, h in W_),
             pool=Tp, walk=Tw, R_pred=pr["R_pred"], R_meas_link=(math.log(2) * c / (p * T0) if p > 0 and T0 < float("inf") else None))
    if T0 < float("inf") and Tp < float("inf"): o["ratio_pool_over_R"] = Tp / T0; o["ratio_ci95"] = boot(P_, R_)
    if T0 < float("inf") and Tw < float("inf"): o["ratio_walk_over_R"] = Tw / T0; o["walk_ci95"] = boot(W_, R_)
    out[n] = o
json.dump(out, open(outp, "w"), indent=1, default=str)
for n, o in out.items(): print(n, {k: (("%.3g" % v) if isinstance(v, float) else v) for k, v in o.items()})
