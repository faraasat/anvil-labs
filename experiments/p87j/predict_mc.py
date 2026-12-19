"""P87k predictions: fit log10 p and log10 T0 on the MaxCut fit set and predict at blind n with t intervals. Writes results/p87k_predictions.json (commit BEFORE any blind run)."""
import csv, json, math, os, numpy as np
from scipy import stats
S = os.path.expanduser("~/research-store/p87/p87k/")
bar = {}; rstat = {}
for r in csv.DictReader(open(S + "fit_bar.csv")): bar.setdefault(int(r["n"]), []).append(int(r["n_opt"]))
for r in csv.DictReader(open(S + "fit_mts.csv")):
    if r["arm"] == "R": rstat.setdefault(int(r["n"]), []).append((float(r["tts1"]) if r["status"] == "1" else 2e9, r["status"] == "1"))
def km(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; d = c = 0
        while i < n and obs[i][0] == t: d += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if d: surv *= 1 - d / (n - (i - d - c))
        if surv <= 0.5: return t
    return float("inf")
ns = sorted(bar); x = np.array(ns, float); lp = np.log10([sum(bar[n]) / (30 * 1e5) for n in ns]); lt = np.log10([km(rstat[n]) for n in ns])
def fit(y, x0):
    sl, ic, _, _, _ = stats.linregress(x, y); res = y - (ic + sl * x); s = math.sqrt((res ** 2).sum() / (len(x) - 2)); sxx = ((x - x.mean()) ** 2).sum(); t = stats.t.ppf(0.975, len(x) - 2)
    mu = ic + sl * x0; h = t * s * math.sqrt(1 + 1 / len(x) + (x0 - x.mean()) ** 2 / sxx); return mu, mu - h, mu + h
out = {}
for n in (110, 150, 190, 230):
    p = fit(lp, n); T = fit(lt, n); c = 40 * n + 1; R = math.log(2) * c / (10 ** p[0] * 10 ** T[0])
    out[n] = dict(c=c, p_pred=10 ** p[0], p_95=[10 ** p[1], 10 ** p[2]], T0_pred=10 ** T[0], T0_95=[10 ** T[1], 10 ** T[2]], R_pred=R, sign="random start better (R>1)" if R > 1 else "pool better (R<1)")
os.makedirs("results", exist_ok=True); json.dump(out, open("results/p87k_predictions.json", "w"), indent=1); print(json.dumps(out, indent=1))
