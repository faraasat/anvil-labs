"""MaxCut / spin-glass ANVIL predictions: usage predict_mc.py FITDIR OUT.json. Fit log10 p and log10 T0 over the fit lengths; predict at blind n with t intervals."""
import csv, glob, json, math, sys, numpy as np
from scipy import stats
d, outp = sys.argv[1], sys.argv[2]; bar = {}; rs = {}
for f in glob.glob(d + "/bar_*.csv"):
    for r in csv.DictReader(open(f)): bar.setdefault(int(r["n"]), []).append(int(r["n_opt"]))
for f in glob.glob(d + "/R_*.csv"):
    for r in csv.DictReader(open(f)): rs.setdefault(int(r["n"]), []).append((float(r["tts1"]), r["status"] == "1"))
def km(obs):
    obs = sorted(obs); n = len(obs); surv = 1.0; i = 0
    while i < n:
        t = obs[i][0]; dd = c = 0
        while i < n and obs[i][0] == t: dd += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if dd: surv *= 1 - dd / (n - (i - dd - c))
        if surv <= 0.5: return t
    return float("inf")
ns = sorted(n for n in bar if n in rs and len(bar[n]) >= 30 and len(rs[n]) >= 100 and sum(bar[n]) > 0 and km(rs[n]) < float("inf"))
x = np.array(ns, float); lp = np.log10([sum(bar[n]) / (len(bar[n]) * 1e5) for n in ns]); lt = np.log10([km(rs[n]) for n in ns])
def fit(y, x0):
    sl, ic, *_ = stats.linregress(x, y); res = y - (ic + sl * x); s = math.sqrt((res ** 2).sum() / (len(x) - 2)); sxx = ((x - x.mean()) ** 2).sum(); t = stats.t.ppf(.975, len(x) - 2)
    mu = ic + sl * x0; h = t * s * math.sqrt(1 + 1 / len(x) + (x0 - x.mean()) ** 2 / sxx); return mu, mu - h, mu + h
out = {"fit_lengths": ns}
for n in (110, 150, 190, 230):
    p = fit(lp, n); T = fit(lt, n); c = 40 * n + 1; R = math.log(2) * c / (10 ** p[0] * 10 ** T[0])
    out[n] = dict(c=c, p_pred=10 ** p[0], p_95=[10 ** p[1], 10 ** p[2]], T0_pred=10 ** T[0], T0_95=[10 ** T[1], 10 ** T[2]], R_pred=R, sign="random start better" if R > 1 else "pool better")
json.dump(out, open(outp, "w"), indent=1); print(json.dumps(out, indent=1))
