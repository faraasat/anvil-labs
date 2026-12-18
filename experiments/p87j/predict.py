"""P87j blind predictions for N=41, 43, 45 (pool vs random start, charged), computed ONLY from results that exist before any new run:
p_SA(N) from results/p87i/ceiling30.json (even N 36-46), T0(N) = random-start KM median from results/p87g/summary.json (N=40,42,44,46).
Rule (registered in docs/phases/p87j-seed-criterion-bar-curve.md, section 'Blind validation'):
 log10 p and log10 T0 are fitted linearly in N; prediction intervals use the t distribution; R = ln2*c/(p*T0), c = 40N+1 (criterion C);
 predicted charged ratio = R with 95% interval from the combined log10 prediction sd (independent errors)."""
import json, math, numpy as np
S = 1e5
cl = json.load(open("results/p87i/ceiling30.json")); sm = json.load(open("results/p87g/summary.json"))["cells"]
Np = [36, 38, 40, 42, 44, 46]; lp = []
for N in Np:
    q = cl[str(N)]["n_opt"] / cl[str(N)]["n"]; lp.append(math.log10(1 - (1 - q) ** (1 / S)))
NT = [40, 42, 44, 46]; lt = [math.log10(sm["R|%d" % N]["km_median"]) for N in NT]
T = {4: 2.776, 2: 4.303}

def fit(x, y, x0):
    x = np.array(x, float); y = np.array(y, float); b, a = np.polyfit(x, y, 1); r = y - (a + b * x); n = len(x)
    s = math.sqrt((r ** 2).sum() / (n - 2)); sd = s * math.sqrt(1 + 1 / n + (x0 - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    return a + b * x0, sd, T[n - 2]

out = {}
for N in (41, 43, 45):
    mp, sp, tp = fit(Np, lp, N); mt, st, tt = fit(NT, lt, N)
    c = 40 * N + 1; lR = math.log10(math.log(2) * c) - mp - mt; sR = math.sqrt(sp ** 2 + st ** 2); tdf = 3.2
    lo, hi = lR - tdf * sR, lR + tdf * sR
    out[N] = dict(c=c, p_pred=10 ** mp, p_95=[10 ** (mp - tp * sp), 10 ** (mp + tp * sp)], T0_pred=10 ** mt, T0_95=[10 ** (mt - tt * st), 10 ** (mt + tt * st)],
                  R_pred=10 ** lR, R_95=[10 ** lo, 10 ** hi], sign=("random start better (R>1)" if lR > 0 else "pool better (R<1)"),
                  prob_R_gt_1=0.5 * (1 + math.erf(lR / (sR * math.sqrt(2)))), note="interval half-width uses t=3.2 (about df 3)")
    print(N, {k: (np.round(v, 3).tolist() if isinstance(v, (list, float)) else v) for k, v in out[N].items()})
json.dump(out, open("results/p87j_predictions.json", "w"), indent=1)
