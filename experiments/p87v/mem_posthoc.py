"""Post hoc (not registered): AUC of m and g0 for 'pays' within each mixture, with 95% bootstrap intervals. Usage: python mem_posthoc.py mem_fit.json OUT.json"""
import sys, json, numpy as np
R = json.load(open(sys.argv[1]))["rows"]; B = np.random.default_rng(20270064)
def auc(x, y):
    x, y = np.asarray(x, float), np.asarray(y, int); p, n = x[y == 1], x[y == 0]
    if len(p) == 0 or len(n) == 0: return float("nan")
    return float(((p[:, None] > n[None, :]).sum() + 0.5 * (p[:, None] == n[None, :]).sum()) / (len(p) * len(n)))
def boot(x, y):
    x, y = np.asarray(x), np.asarray(y); v = [auc(x[i], y[i]) for i in (B.integers(0, len(x), len(x)) for _ in range(2000))]
    v = [a for a in v if a == a]; return [auc(x, y), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
out = {}
for f in sorted({r["fam"] for r in R}):
    S = [r for r in R if r["fam"] == f]; y = [r["pays"] for r in S]
    out[f] = dict(n=len(S), pays=sum(y), median_m=float(np.median([r["m"] for r in S])), auc_m=boot([r["m"] for r in S], y), auc_g0=boot([r["g0"] for r in S], y),
                  median_w=float(np.median([r["w"] for r in S])), median_v=float(np.median([r["v"] for r in S])))
# pooled after removing family means (within-family z-scores)
yy, mm, gg = [], [], []
for f in out:
    S = [r for r in R if r["fam"] == f]; m = np.array([r["m"] for r in S]); g = np.array([r["g0"] for r in S])
    mm += list((m - m.mean()) / (m.std() or 1)); gg += list((g - g.mean()) / (g.std() or 1)); yy += [r["pays"] for r in S]
out["within_pooled"] = dict(auc_m=boot(mm, yy), auc_g0=boot(gg, yy))
json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps(out, indent=1))
