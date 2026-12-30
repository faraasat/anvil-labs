"""Score N=43 at cap 3e10 (registered 2026-12-30) with the rule of 2026-12-18: KM median of charged total
(seed cost + tts; censored at the cap reached), 95% bootstrap interval of SADIV/R, predicted sign: random start better.
Both kernels stopped at Kaggle's 12 h limit, so not every run reached 3e10. A run that did not finish keeps its
known state from the earlier caps (2e9 blind rows, 6e9 long-cap rows): solved at its known time, else censored at
the cap it last reached. Each run is the same run continued (same seeds), which is checked on the rows that overlap.
Bound (not registered): unfinished runs counted as not solved by 3e10.
python score_lc43.py BLIND_2E9.csv LONGCAP_6E9.csv lc43_R.csv lc43_SADIV.csv OUT.json"""
import csv, json, random, sys
INF = float("inf")
def km_median(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; d = c = 0
        while i < n and obs[i][0] == t: d += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if d: surv *= 1 - d / (n - (i - d - c))
        if surv <= 0.5: return t
    return INF
def rows(fn, cap):
    out = {}
    for r in csv.DictReader(open(fn)):
        if int(r["N"]) != 43: continue
        hit = r["status"] == "1"
        out[(r["arm"], int(r["run"]))] = dict(t=float(r["tts1"]) if hit else cap, hit=hit, sc=float(r["seed_cost"]), cap=cap)
    return out
b2, b6 = rows(sys.argv[1], 2e9), rows(sys.argv[2], 6e9)
b30 = {}; [b30.update(rows(f, 3e10)) for f in sys.argv[3:5]]
known = dict(b2); known.update(b6)  # state at 6e9 (runs solved before 2e9 were not rerun)
chk = dict(overlap=0, mismatch=0)
for k, v in b30.items():
    o = known.get(k)
    if o and o["hit"]:
        chk["overlap"] += 1; chk["mismatch"] += int(not (v["hit"] and abs(v["t"] - o["t"]) < 1))
    elif o and v["hit"] and v["t"] <= o["cap"]: chk["mismatch"] += 1
def build(arm, bound=False):
    obs = []
    for r in range(100):
        k = (arm, r)
        if k in b30: v = b30[k]
        else:
            v = dict(known[k])
            if bound and not v["hit"]: v["t"] = 3e10
        obs.append((v["t"] + v["sc"], v["hit"]))
    return obs
def score(P, R, B=2000):
    rnd = random.Random(5); mp, mr = km_median(P), km_median(R)
    d = dict(R=mr, SADIV=mp, hitsR=sum(h for _, h in R), hitsPool=sum(h for _, h in P))
    if mp < INF and mr < INF:
        bs = []
        for _ in range(B):
            x = km_median([rnd.choice(P) for _ in P]); y = km_median([rnd.choice(R) for _ in R])
            if x < INF and y < INF: bs.append(x / y)
        bs.sort(); d["ratio"] = mp / mr; d["boot_finite"] = len(bs)
        d["ratio_ci95"] = [bs[int(.025 * len(bs))], bs[int(.975 * len(bs))]] if len(bs) > 200 else None
    return d
out = dict(finished_at_3e10=dict(R=sum(a == "R" for a, _ in b30), SADIV=sum(a == "SADIV" for a, _ in b30)),
           censored_at={a: {f"{c:.0e}": sum(1 for r in range(100) if (v := b30.get((a, r)) or known[(a, r)]) and not v["hit"] and v["cap"] == c) for c in (2e9, 6e9, 3e10)} for a in ("R", "SADIV")},
           continuation_check=chk,
           registered=score(build("SADIV"), build("R")),
           bound_unfinished_unsolved=score(build("SADIV", True), build("R", True)))
json.dump(out, open(sys.argv[5], "w"), indent=1); print(json.dumps(out, indent=1))
