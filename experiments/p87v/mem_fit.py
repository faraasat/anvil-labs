"""P87v memory test, scoring (registered 2026-12-30). python mem_fit.py MIXDIR PILOTMEM.jsonl OUT.json
Per mixed instance: worth w = q - mu k and price v = mu c of the 10-sweep pool (A10), cutoffs tuned on the 40 instances of its mixture (as in price_fit.py);
it pays if w > v. P1: AUC of m for paying, over all mixed instances, 95% bootstrap interval. P2: in a logistic model of paying on standardised g0 and m,
the coefficient of m (bootstrap interval). P3: Spearman of the mixture's median m with its pair weight share; median m of the pure 4-spin mixture.
P4: the threshold on m with the best balanced accuracy on the mixed instances, applied to the median m of sk_300, sat_200 and p4_70 (pilot instances
0 to 39), predicts pays, pays, does not pay. g1 is reported beside g0 and m, not tested."""
import sys, os, glob, json
import numpy as np

D, PM, OUT = sys.argv[1:4]; B = np.random.default_rng(20270063)
mem = {}
for l in open(os.path.join(D, "memory.jsonl")):
    r = json.loads(l); mem[(r["fam"], r["inst"])] = r


def per_instance(fam):
    I = []
    for f in sorted(glob.glob(os.path.join(D, fam + "_70_*.npz"))):
        z = np.load(f); m = z["marks"].astype(float); tg = int(z["target"]); d = {}
        for a in ("R", "A10"):
            T = np.where(z[a + "_best"] == tg, z[a + "_tb"], np.inf); T[T > m[-1]] = np.inf; d[a] = (T, float(z[a + "_cost"][0]))
        d["i"] = int(os.path.basename(f).rsplit("_", 1)[1][:-4]); d["m"] = m; I.append(d)
    q = lambda d, a, x: (d[a][0] <= x).mean(); kk = lambda d, a, x: np.minimum(d[a][0], x).mean(); marks = I[0]["m"]; cut = {}
    for a in ("R", "A10"):
        S = [np.mean([q(d, a, x) / (kk(d, a, x) + d[a][1]) for d in I]) if sum((d[a][0] <= x).sum() for d in I) >= 50 else -1 for x in marks]
        cut[a] = marks[int(np.argmax(S))]
    rows = []
    for d in I:
        mu = q(d, "R", cut["R"]) / kk(d, "R", cut["R"])
        if mu <= 0:
            continue
        w = q(d, "A10", cut["A10"]) - mu * kk(d, "A10", cut["A10"]); v = mu * d["A10"][1]; r = mem[(fam, d["i"])]
        rows.append(dict(fam=fam, inst=d["i"], w=w, v=v, pays=int(w > v), m=r["m"], g0=r["g0"], g1=r["g1"]))
    return rows, len(I)


def auc(x, y):
    x, y = np.asarray(x, float), np.asarray(y, int); p, n = x[y == 1], x[y == 0]
    if len(p) == 0 or len(n) == 0:
        return np.nan
    return float(((p[:, None] > n[None, :]).sum() + 0.5 * (p[:, None] == n[None, :]).sum()) / (len(p) * len(n)))


def logit(X, y, it=200):
    X = np.column_stack([np.ones(len(X)), X]); b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p) + 1e-9; b += np.linalg.solve(X.T @ (X * W[:, None]) + 1e-6 * np.eye(len(b)), X.T @ (y - p))
    return b


fams = sorted({f for f, _ in mem if f.startswith("mix")}, key=lambda f: [int(x) for x in f[3:].split("_")])
rows, used = [], {}
for f in fams:
    r, n0 = per_instance(f); rows += r; used[f] = dict(instances=n0, used=len(r), pays=sum(x["pays"] for x in r))
y = np.array([r["pays"] for r in rows]); m = np.array([r["m"] for r in rows]); g0 = np.array([r["g0"] for r in rows]); g1 = np.array([r["g1"] for r in rows])
res = dict(families=used)
bs = [B.integers(0, len(y), len(y)) for _ in range(2000)]
for k, x in (("m", m), ("g0", g0), ("g1", g1)):
    a = [auc(x[i], y[i]) for i in bs]; res["auc_" + k] = [auc(x, y), float(np.nanquantile(a, .025)), float(np.nanquantile(a, .975))]
res["P1"] = dict(auc=res["auc_m"], holds=bool(res["auc_m"][0] >= 0.70 and res["auc_m"][1] > 0.5))
z = lambda v: (v - v.mean()) / (v.std() or 1)
X = np.column_stack([z(g0), z(m)]); b = logit(X, y); bb = np.array([logit(X[i], y[i]) for i in bs[:1000]])
res["P2"] = dict(coef_m=[float(b[2]), float(np.quantile(bb[:, 2], .025)), float(np.quantile(bb[:, 2], .975))], coef_g0=float(b[1]), holds=bool(np.quantile(bb[:, 2], .025) > 0))
share = []; med = []
for f in fams:
    a, bq = map(int, f[3:].split("_")); share.append(a * 1.5 / (a * 1.5 + bq * 3)); med.append(float(np.median([r["m"] for r in rows if r["fam"] == f])))
rk = lambda v: np.argsort(np.argsort(v)); rho = float(np.corrcoef(rk(share), rk(med))[0, 1])
pure4 = [md for f, md in zip(fams, med) if f.endswith("_1") and f.startswith("mix0_")]
res["P3"] = dict(share=share, median_m=med, spearman=rho, pure4_median_m=pure4, holds=bool(rho >= 0.8 and pure4 and pure4[0] < 0.05))
ths = np.unique(m); ba = [((m[y == 1] > t).mean() + (m[y == 0] <= t).mean()) / 2 for t in ths]; th = float(ths[int(np.argmax(ba))])
pil = {}
for l in open(PM):
    r = json.loads(l); pil.setdefault(f"{r['fam']}_{r['n']}", []).append(r["m"])
pred = {k: dict(median_m=float(np.median(v)), predicts_pays=bool(np.median(v) > th), n=len(v)) for k, v in pil.items()}
truth = {"sk_300": True, "sat_200": True, "p4_70": False}
res["P4"] = dict(threshold=th, families=pred, correct=sum(pred[k]["predicts_pays"] == t for k, t in truth.items() if k in pred), of=len([k for k in truth if k in pred]))
res["P4"]["holds"] = res["P4"]["correct"] == 3
res["rows"] = rows
json.dump(res, open(OUT, "w"), indent=1, default=float)
for k in ("families", "auc_m", "auc_g0", "auc_g1", "P1", "P2", "P3", "P4"):
    print(k, json.dumps(res[k], default=float)[:600])
