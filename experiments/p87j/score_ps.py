"""Amendment A1: right-sized pool (S = ceil(ln2/p_pred)) against the random start in the same blind study. usage score_ps.py DIR POOLDIR OUT.json"""
import csv, glob, json, math, random, sys
d, pd_, outp = sys.argv[1:4]; pred = json.load(open(d + "/predictions.json")); rnd = random.Random(13); INF = float("inf")
def km(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; dd = c = 0
        while i < n and obs[i][0] == t: dd += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if dd: surv *= 1 - dd / (n - (i - dd - c))
        if surv <= 0.5: return t
    return INF
def load(pattern, arm):
    o = {}
    for f in glob.glob(pattern):
        for r in csv.DictReader(open(f)):
            if r["kind"] == "mts" and r["arm"] == arm: o.setdefault(int(r["n"]), []).append((float(r["tts1"]) + float(r["seed_cost"]), r["status"] == "1"))
    return o
R = load(d + "/blind_out/R_*.csv", "R"); P = load(pd_ + "/pool_out/PS_*.csv", "SADIV"); out = {}
for n in (110, 150, 190, 230):
    a, b = P[n], R[n]; ma, mb = km(a), km(b); bs = []
    for _ in range(2000):
        x = km([rnd.choice(a) for _ in a]); y = km([rnd.choice(b) for _ in b])
        if x < INF and y < INF: bs.append(x / y)
    bs.sort(); S = math.ceil(math.log(2) / pred[str(n)]["p_pred"])
    out[n] = dict(S=S, pool=ma, R=mb, ratio=ma / mb, ci95=[bs[int(.025 * len(bs))], bs[int(.975 * len(bs))]], R_pred=pred[str(n)]["R_pred"], hitsPool=sum(h for _, h in a), hitsR=sum(h for _, h in b), seed_cost=S * (40 * n + 1))
    out[n]["sign_ok"] = (out[n]["ratio"] > 1) == (pred[str(n)]["R_pred"] > 1)
json.dump(out, open(outp, "w"), indent=1)
for n, o in out.items(): print(n, {k: (("%.3g" % v) if isinstance(v, float) else v) for k, v in o.items()})
