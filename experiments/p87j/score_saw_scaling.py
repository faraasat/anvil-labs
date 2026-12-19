"""Score walk scaling N=27-50: KM median per length (evaluations to optimum), growth base from least squares of log median on N, two-stage bootstrap (runs then lengths). Writes results/p87j/saw_scaling_summary.json"""
import csv, json, math, os, random, numpy as np
rows = {}
for r in csv.DictReader(open(os.path.expanduser("~/research-store/p87/p87j/saw_scaling.csv"))): rows.setdefault(int(r["N"]), []).append((float(r["tts"]), r["status"] == "1"))
def km(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; d = c = 0
        while i < n and obs[i][0] == t: d += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if d: surv *= 1 - d / (n - (i - d - c))
        if surv <= 0.5: return t
    return float("inf")
def base(Ns, med):
    x = np.array(Ns, float); y = np.log(np.array([med[n] for n in Ns])); sl = np.polyfit(x, y, 1)[0]; return math.exp(sl)
Ns = sorted(rows); med = {n: km(rows[n]) for n in Ns}; ok = [n for n in Ns if med[n] != float("inf")]
rnd = random.Random(7); res = {}
for name, rng in {"27-37": [n for n in ok if n <= 37], "27-50": ok, "38-50": [n for n in ok if n >= 38]}.items():
    b = base(rng, med); bs = []
    for _ in range(2000):
        m2 = {n: km([rnd.choice(rows[n]) for _ in rows[n]]) for n in rng}
        if any(v == float("inf") for v in m2.values()): continue
        bs.append(base(rng, m2))
    bs.sort(); res[name] = dict(base=b, ci95=[bs[int(.025 * len(bs))], bs[int(.975 * len(bs))]], lengths=rng)
out = dict(median={n: med[n] for n in Ns}, hits={n: sum(h for _, h in rows[n]) for n in Ns}, fits=res)
json.dump(out, open("results/p87j/saw_scaling_summary.json", "w"), indent=1)
for n in Ns: print(n, "%.3g" % med[n], out["hits"][n])
print(json.dumps(res))
