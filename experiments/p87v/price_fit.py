"""P87v: worth and price of a seed pool, both in units of one restarted search. python price_fit.py DIR OUT.json [CUTS.json]
For instance i let mu_i be the success probability over expected cost of the random start at its cutoff. A pool with block success q, search cost k and price c has
worth  w = q - mu k  (what it may cost at most, times mu)   and   price  v = mu c .  It lowers the expected cost of that instance exactly when w > v.
The part of w that comes from pools already holding the target is the share h; the rest is the head start. Cutoffs: tuned on all instances of DIR, or read from CUTS.json."""
import sys, json, glob, os
import numpy as np
DIR, OUT = sys.argv[1:3]; CUTS = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
B = np.random.default_rng(0)


def boot(f, *v):
    v = [np.asarray(x, float) for x in v]; i = B.integers(0, len(v[0]), (4000, len(v[0]))); q = [f(*[x[j] for x in v]) for j in i]
    return [float(f(*v)), float(np.quantile(q, .025)), float(np.quantile(q, .975))]


res = {}; files = sorted(glob.glob(os.path.join(DIR, "*.npz")))
for key in sorted({os.path.basename(f).rsplit("_", 1)[0] for f in files}):
    I = []
    for f in files:
        if os.path.basename(f).rsplit("_", 1)[0] != key:
            continue
        z = np.load(f); m = z["marks"].astype(float); arms = sorted({x.rsplit("_", 1)[0] for x in z.files if x.endswith("_best")}, key=lambda a: (a != "R", int(a[1:] or 0))); d = {}; tg = int(z["target"])
        for a in arms:
            T = np.where(z[a + "_best"] == tg, z[a + "_tb"], np.inf); T[T > m[-1]] = np.inf; d[a] = (T, float(z[a + "_cost"][0]), z[a + "_e0"] == tg)
        k = sum(np.minimum(d[a][0], m[-1]).sum() for a in arms); h = sum(np.isfinite(d[a][0]).sum() for a in arms); d["C"] = k / max(h, 1); d["hits"] = h; I.append(d)
    n0 = len(I); I = [d for d in I if d["hits"] >= 3]; o = dict(instances=n0, used=len(I), arms={})
    q = lambda d, a, x: (d[a][0] <= x).mean(); kk = lambda d, a, x: np.minimum(d[a][0], x).mean(); cut = {}
    for a in arms:
        S = [np.mean([d["C"] * q(d, a, x) / (kk(d, a, x) + d[a][1]) for d in I]) if sum((d[a][0] <= x).sum() for d in I) >= 50 else -1 for x in m]
        cut[a] = float(m[int(np.argmax(S))]) if CUTS is None else CUTS[key].get(a, CUTS[key]["A1"])
    mu = np.array([q(d, "R", cut["R"]) / kk(d, "R", cut["R"]) for d in I]); C = np.array([d["C"] for d in I]); o["cut"] = cut
    for a in arms[1:]:
        c = I[0][a][1]; qs = np.array([q(d, a, cut[a]) for d in I]); ks = np.array([kk(d, a, cut[a]) for d in I]); h = np.array([d[a][2].mean() for d in I]); w = qs - mu * ks; v = mu * c
        ok = mu > 0
        o["arms"][a] = dict(cost=c, cost_over_R=boot(lambda x, y: x.sum() / y.sum(), C * mu, C * qs / (ks + c)), worth=boot(np.mean, w[ok]), price=boot(np.mean, v[ok]), worth_over_price=boot(lambda x, y: x.sum() / y.sum(), w[ok], v[ok]),
                            held=boot(np.mean, h), head_start=boot(np.mean, (w - h)[ok]), pays_in=int((w > v)[ok].sum()), solver_alone_over_R=boot(lambda x, y: x.sum() / y.sum(), C * h / c, C * mu), n=int(ok.sum()))
    res[key] = o; print(key, json.dumps(o, default=float), flush=True)
json.dump(res, open(OUT, "w"), default=float)
