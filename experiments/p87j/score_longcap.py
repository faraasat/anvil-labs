"""Blind LABS test rescored with the long cap: runs that missed the optimum at 2e9 were rerun with the same seeds at cap 6e9 (rows from p87j_longcap replace them). KM medians of charged totals; writes results/p87j/blind_longcap_summary.json"""
import csv, glob, json, os
exec(open("experiments/p87j/km_rescore.py").read().split("def load")[0].split("S = ")[0])  # imports only
S = os.path.expanduser("~/research-store/p87/p87j/"); INF = float("inf")
src = open("experiments/p87j/km_rescore.py").read(); ns = {}; exec(src[src.index("def km_median"):src.index("def load")], {"INF": INF}, ns); km = ns["km_median"] if "km_median" in ns else None
import random
def km_median(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; d = c = 0
        while i < n and obs[i][0] == t: d += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if d: surv *= 1 - d / (n - (i - d - c))
        if surv <= 0.5: return t
    return INF
rows = {}
for r in csv.DictReader(open(S + "mts_rows.csv")): rows[(int(r["N"]), r["arm"], int(r["run"]))] = (float(r["tts1"]) if r["status"] == "1" else 2e9, r["status"] == "1", float(r["seed_cost"]))
nre = 0
for f in glob.glob(S + "../p87j_longcap/m_*.csv"):
    for r in csv.DictReader(open(f)): rows[(int(r["N"]), r["arm"], int(r["run"]))] = (float(r["tts1"]) if r["status"] == "1" else 6e9, r["status"] == "1", float(r["seed_cost"])); nre += 1
by = {}
for (N, a, _), (t, h, sc) in rows.items(): by.setdefault((N, a), []).append((t + sc, h))
rnd = random.Random(5); out = {"rerun_rows": nre}
for N in (41, 43, 45):
    R, P = by[(N, "R")], by[(N, "SADIV")]; mr, mp = km_median(R), km_median(P); d = dict(R=mr, SADIV=mp, hitsR=sum(h for _, h in R), hitsPool=sum(h for _, h in P), n=len(R))
    if mr < INF and mp < INF:
        bs = []
        for _ in range(2000):
            x = km_median([rnd.choice(P) for _ in P]); y = km_median([rnd.choice(R) for _ in R])
            if x < INF and y < INF: bs.append(x / y)
        bs.sort(); d["ratio"] = mp / mr; d["ratio_ci95"] = [bs[int(.025 * len(bs))], bs[int(.975 * len(bs))]] if len(bs) > 200 else None
    out[N] = d
json.dump(out, open("results/p87j/blind_longcap_summary.json", "w"), indent=1); print(json.dumps(out, indent=1))
