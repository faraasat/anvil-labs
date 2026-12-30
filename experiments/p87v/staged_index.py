"""P87v: can a cheap probe choose the sweep level per instance? Exploratory, on the registered price-curve logs (not registered itself).
python staged_index.py CURVE_DIR CUTS.json OUT.json
Per instance and arm the restarted rate is r = q/(k+c) at the frozen cutoff (as in price_fit.py); the cost of an arm against the random start is
sum(C*mu)/sum(C*r), the estimator of price_curve.json. Three ways to choose the arm on each instance are compared:
  fixed   one sweep level for the family, chosen on the other instances (leave one instance out);
  probe   draw M pools of 1 and of 3 sweeps (their cost is charged), read the relative drop of the best pool energy, and take the level that
          was cheapest on the 7 instances with the nearest drop (leave one instance out); this is the staged choice of Weitzman's
          Pandora problem with one inspection stage;
  oracle  the cheapest level of each instance, known only after the fact (a floor, not a method).
Intervals: 4000 bootstrap draws over instances, with the probe policy refitted in each draw."""
import sys, json, glob, os
import numpy as np

DIR, CUTS, OUT = sys.argv[1:4]; CUTS = json.load(open(CUTS)); B = np.random.default_rng(1); KNN = 7


def load(key):
    I = []
    for f in sorted(glob.glob(os.path.join(DIR, key + "_*.npz")), key=lambda s: int(s.rsplit("_", 1)[1][:-4])):
        z = np.load(f); m = z["marks"].astype(float); tg = int(z["target"])
        arms = sorted({x.rsplit("_", 1)[0] for x in z.files if x.endswith("_best")}, key=lambda a: (a != "R", int(a[1:] or 0))); d = {}
        for a in arms:
            T = np.where(z[a + "_best"] == tg, z[a + "_tb"], np.inf); T[T > m[-1]] = np.inf
            d[a] = dict(T=T, c=float(z[a + "_cost"][0]), e0=z[a + "_e0"].astype(float))
        k = sum(np.minimum(d[a]["T"], m[-1]).sum() for a in arms); h = sum(np.isfinite(d[a]["T"]).sum() for a in arms)
        d["C"] = k / max(h, 1); d["hits"] = h; d["name"] = os.path.basename(f); I.append(d)
    n0 = len(I); I = [d for d in I if d["hits"] >= 3]
    return I, n0, [a for a in arms if a != "R"]


def rates(I, arms, key):
    cut = lambda a: CUTS[key].get(a, CUTS[key]["A1"])
    q = lambda d, a: (d[a]["T"] <= cut(a)).mean(); kk = lambda d, a: np.minimum(d[a]["T"], cut(a)).mean()
    mu = np.array([q(d, "R") / kk(d, "R") for d in I])
    r = np.array([[q(d, a) / (kk(d, a) + d[a]["c"]) for a in arms] for d in I])
    return mu, r


def ratio(C, mu, rate):
    return float((C * mu).sum() / (C * rate).sum())


def choose(feat, cost, train, test):  # level cheapest on the KNN training instances nearest in feature
    out = []
    for i in test:
        tr = np.array([j for j in train if j != i]); nn = tr[np.argsort(np.abs(feat[tr] - feat[i]), kind="stable")[:KNN]]
        out.append(int(np.argmin(np.log(cost[nn]).mean(0))))
    return np.array(out)


res = {}
for key in sorted({os.path.basename(f).rsplit("_", 1)[0] for f in glob.glob(os.path.join(DIR, "*.npz"))}):
    I, n0, arms = load(key); mu, r = rates(I, arms, key); C = np.array([d["C"] for d in I]); n = len(I)
    ok = (mu > 0) & (r > 0).all(1); I = [d for d, o in zip(I, ok) if o]; mu, r, C = mu[ok], r[ok], C[ok]; n = len(I)
    cost = mu[:, None] / r  # each instance's cost of each arm in units of its own restarted random start
    o = dict(instances=n0, used=n, arms=arms, fixed_each=[ratio(C, mu, r[:, j]) for j in range(len(arms))])
    idx = np.arange(n)
    fixed = lambda S: np.array([int(np.argmin(np.log(cost[[j for j in S if j != i]]).mean(0))) for i in S])
    o["oracle_level_counts"] = {arms[j]: int((cost.argmin(1) == j).sum()) for j in range(len(arms))}
    for M in (1, 3):
        e1 = np.array([d["A1"]["e0"][:M].mean() for d in I]); e3 = np.array([d["A3"]["e0"][:M].mean() for d in I])
        feat = (e1 - e3) / np.abs(e3); probe = M * np.array([d["A1"]["c"] + d["A3"]["c"] for d in I])
        pol = lambda S: choose(feat, cost, S, S)
        def stats(S):
            S = np.asarray(S); f, p = fixed(S), pol(S); rf = r[S, f]; rp = 1 / (probe[S] + 1 / r[S, p]); ro = r[S].max(1)
            return ratio(C[S], mu[S], rf), ratio(C[S], mu[S], rp), ratio(C[S], mu[S], ro), np.bincount(p, minlength=len(arms))
        pt = stats(idx); bs = np.array([stats(B.integers(0, n, n))[:3] for _ in range(400 if M == 3 else 4000)])
        ci = lambda j: [pt[j], float(np.quantile(bs[:, j], .025)), float(np.quantile(bs[:, j], .975))]
        dlt = bs[:, 1] - bs[:, 0]
        o[f"M{M}"] = dict(fixed_loo=ci(0), probe=ci(1), oracle=ci(2), probe_minus_fixed=[pt[1] - pt[0], float(np.quantile(dlt, .025)), float(np.quantile(dlt, .975))],
                          probe_levels={arms[j]: int(c) for j, c in enumerate(pt[3])}, probe_cost_share=float(np.mean(probe * mu)),
                          feature_spearman_with_best_level=float(np.corrcoef(np.argsort(np.argsort(feat)), np.argsort(np.argsort(cost.argmin(1))))[0, 1]))
    res[key] = o; print(key, json.dumps(o, default=float), flush=True)
json.dump(res, open(OUT, "w"), indent=1, default=float)
