"""Kaplan-Meier re-score (registered estimator) of blind, F held-out and SAW rows: KM median of charged total (seed cost + tts; censored runs at cap + seed cost), bootstrap 95% interval of ratios. Writes results/p87j/km_summary.json"""
import csv, json, os, random
S = os.path.expanduser("~/research-store/p87/p87j/")
INF = float("inf")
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
def load(fn, tcol, cap, seedcol=None):
    out = {}
    for r in csv.DictReader(open(S + fn)):
        hit = r["status"] == "1"; sc = float(r[seedcol]) if seedcol else 0.0
        t = (float(r[tcol]) if hit else cap) + sc
        out.setdefault((int(r["N"]), r.get("arm", "SAW")), []).append((t, hit))
    return out
def ratio_ci(a, b, B=2000):
    rnd = random.Random(5); pt = km_median(a) / km_median(b); bs = []
    for _ in range(B):
        x = km_median([rnd.choice(a) for _ in a]); y = km_median([rnd.choice(b) for _ in b])
        bs.append(x / y if y not in (0, INF) and x != INF else INF)
    bs.sort(); return pt, bs[int(.025 * B)], bs[int(.975 * B)]
res = {}
ho = load("heldout_rows.csv", "tts1", 2e9, "seed_cost"); bl = load("mts_rows.csv", "tts1", 2e9, "seed_cost"); sw = load("saw_ho_rows.csv", "tts", 2e9)
for N in (40, 42, 44):
    d = {a: dict(km=km_median(ho[(N, a)]), hits=sum(h for _, h in ho[(N, a)])) for a in ("R", "SADIV", "SA40N", "F")}
    d["SAW"] = dict(km=km_median(sw[(N, "SAW")]), hits=sum(h for _, h in sw[(N, "SAW")]))
    for k, (x, y) in {"F_over_SADIV": (ho[(N, "F")], ho[(N, "SADIV")]), "F_over_R": (ho[(N, "F")], ho[(N, "R")]), "SAW_over_R": (sw[(N, "SAW")], ho[(N, "R")])}.items():
        d[k] = ratio_ci(x, y)
    res[f"heldout_N{N}"] = d
for N in (41, 43, 45):
    d = {a: dict(km=km_median(bl[(N, a)]), hits=sum(h for _, h in bl[(N, a)])) for a in ("R", "SADIV")}
    d["SADIV_over_R"] = ratio_ci(bl[(N, "SADIV")], bl[(N, "R")]); res[f"blind_N{N}"] = d
json.dump(res, open("results/p87j/km_summary.json", "w"), indent=1)
for k, v in res.items(): print(k, json.dumps(v))
