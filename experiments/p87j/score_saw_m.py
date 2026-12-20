"""Extension 3: KM median of evaluations per (N, m); ratio to m=4 with bootstrap 95%. Writes results/p87j/saw_m_summary.json"""
import csv, json, os, random
rows = {}
for r in csv.DictReader(open(os.path.expanduser("~/research-store/p87/p87j/saw_m.csv"))): rows.setdefault((int(r["N"]), int(r["Lmult"])), []).append((float(r["tts"]), r["status"] == "1"))
def km(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; d = c = 0
        while i < n and obs[i][0] == t: d += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if d: surv *= 1 - d / (n - (i - d - c))
        if surv <= 0.5: return t
    return float("inf")
rnd = random.Random(11); out = {}
for N in sorted({k[0] for k in rows}):
    for m in sorted({k[1] for k in rows}):
        a, b = rows[(N, m)], rows[(N, 4)]; bs = []
        for _ in range(2000):
            x = km([rnd.choice(a) for _ in a]); y = km([rnd.choice(b) for _ in b])
            if x != float("inf") and y != float("inf"): bs.append(x / y)
        bs.sort(); med = km(a)
        out[f"{N}_m{m}"] = dict(median=med, hits=sum(h for _, h in a), n=len(a), ratio_to_m4=med / km(b), ci95=[bs[int(.025 * len(bs))], bs[int(.975 * len(bs))]])
        print(N, m, "%.3g" % med, out[f"{N}_m{m}"]["hits"], "%.2f" % out[f"{N}_m{m}"]["ratio_to_m4"], ["%.2f" % v for v in out[f"{N}_m{m}"]["ci95"]])
json.dump(out, open("results/p87j/saw_m_summary.json", "w"), indent=1)
