"""P87v steps 2 and 3: learned stopping rule against tuned fixed cutoffs, on instances left out of training. python pilot_fit.py DIR OUT.json [FAMILY_SIZE]
Restarted blocks are independent, so a rule that stops a block at cost k with success probability q has expected cost E[k] / q exactly; no new searches are needed.
Rules are scored by relative speed, the mean over instances of C_i q_i / k_i, where C_i is the uncut cost per success of instance i over all arms. An instance without a success
counts as speed zero, so nothing is smoothed or dropped. Cost ratio of two rules = inverse ratio of their speeds. Every block pays its seed price; the learned rule also pays 100
evaluations per mark at which it reads the population. A fixed cutoff can be chosen only if at least 50 training runs succeed within it."""
import sys, json, glob, os
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as G, HistGradientBoostingClassifier as H
from sklearn.metrics import roc_auc_score

DIR, OUT = sys.argv[1:3]; FEE = 100; ARMS = ("R", "A1", "A2"); GRID = (0.5, 1, 2, 4, 8); ALL = list(range(12))


def read(f):
    z = np.load(f); d = dict(name=os.path.basename(f)[:-4], marks=z["marks"].astype(float), tgt=int(z["target"])); k = h = 0
    for a in ARMS:
        T = np.where(z[a + "_best"] == d["tgt"], z[a + "_tb"], np.inf); T[T > d["marks"][-1]] = np.inf
        d[a] = dict(T=T, F=z[a + "_F"], c=float(z[a + "_cost"][0]), held=z[a + "_e0"] == d["tgt"]); k += np.minimum(T, d["marks"][-1]).sum(); h += np.isfinite(T).sum()
    d["hits"] = int(h); d["C"] = k / max(h, 1)
    return d


def speed(d, a, stop, fee=0.0):
    T = d[a]["T"]
    return d["C"] * (T <= stop).mean() / (np.minimum(T, stop).mean() + d[a]["c"] + fee)


def fit(tr, arm, s):
    """backward induction on realised returns: continue while the expected value of success minus s / C_i per evaluation is positive"""
    m = tr[0]["marks"]; M = len(m); T = np.concatenate([d[arm]["T"] for d in tr]); X = np.concatenate([d[arm]["F"] for d in tr]); lam = np.concatenate([np.full(len(d[arm]["T"]), s / d["C"]) for d in tr])
    g = np.zeros(len(T)); mod = [None] * M
    for k in range(M - 2, -1, -1):
        hit = T <= m[k + 1]; live = T > m[k]
        ret = np.where(hit, 1 - lam * (np.minimum(T, m[k + 1]) - m[k]), -lam * (m[k + 1] - m[k] + FEE) + g)
        if live.sum() < 200:
            g = np.zeros(len(T)); continue
        r = G(max_iter=60, max_leaf_nodes=8, learning_rate=0.1, min_samples_leaf=60, l2_regularization=1.0, random_state=0).fit(X[live, k], ret[live]); mod[k] = r
        go = np.zeros(len(T), bool); go[live] = r.predict(X[live, k]) > 0
        g = np.where(live & go, ret, 0.0)
    return mod


def stops(d, arm, mod):
    m = d["marks"]; T, F = d[arm]["T"], d[arm]["F"]; stop = np.full(len(T), m[-1]); on = np.ones(len(T), bool); fee = np.zeros(len(T))
    for k in range(len(m) - 1):
        live = on & (T > m[k])
        if not live.any():
            break
        fee[live] += FEE; go = np.zeros(len(T), bool)
        if mod[k] is not None:
            go[live] = mod[k].predict(F[live, k]) > 0
        q = live & ~go; stop[q] = m[k]; on &= ~q
    return stop, fee.mean()


def lspeed(ds, a, mod):
    return [speed(d, a, *stops(d, a, mod)) for d in ds]


def rboot(a, b, seed=0):
    """sum(a) / sum(b) with a 95% interval over instances"""
    a, b = np.asarray(a, float), np.asarray(b, float); i = np.random.default_rng(seed).integers(0, len(a), (4000, len(a))); q = a[i].sum(1) / np.maximum(b[i].sum(1), 1e-30)
    return [float(a.sum() / max(b.sum(), 1e-30)), float(np.quantile(q, .025)), float(np.quantile(q, .975))]


res = {}; D = [read(f) for f in sorted(glob.glob(os.path.join(DIR, "*.npz")))]
for key in sorted({d["name"].rsplit("_", 1)[0] for d in D}):
    if len(sys.argv) > 3 and key != sys.argv[3]:
        continue
    I = [d for d in D if d["name"].rsplit("_", 1)[0] == key]; n0 = len(I); I = [d for d in I if d["hits"] >= 3]  # target seen by three independent runs
    m = I[0]["marks"]; out = dict(instances=n0, used=len(I)); per = []; fold = np.random.default_rng(1).permutation(len(I)) % 5; auc = dict(state=[], time=[]); chosen = []
    for f in range(5):
        tr = [d for d, x in zip(I, fold) if x != f]; te = [d for d, x in zip(I, fold) if x == f]; kfix, sfix, rules = {}, {}, {}
        for a in ARMS:
            S = np.array([[speed(d, a, x) for x in m] for d in tr]).mean(0); H_ = np.array([sum((d[a]["T"] <= x).sum() for d in tr) for x in m]); S = np.where(H_ >= 50, S, -1); S[-1] = max(S[-1], 0)
            kfix[a] = int(S.argmax()); sfix[a] = float(S.max()); sc = []
            for s in GRID:
                v = []
                for j in range(3):
                    v += lspeed(tr[j::3], a, fit([d for i, d in enumerate(tr) if i % 3 != j], a, s))
                sc.append(np.mean(v))
            b = int(np.argmax(sc)); rules[a] = (fit(tr, a, GRID[b]), float(sc[b]), GRID[b])
        afix = max(ARMS, key=lambda a: sfix[a]); alearn = max(ARMS, key=lambda a: rules[a][1]); chosen.append(dict(cut={a: float(m[kfix[a]]) for a in ARMS}, s={a: rules[a][2] for a in ARMS}, fixed=afix, learned=alearn))

        def rows(ds):  # success before the next mark: does the state say more than the clock?
            X, y = [], []
            for d in ds:
                T = d["R"]["T"]
                for k in range(8, len(m) - 1):
                    l = T > m[k]; X.append(d["R"]["F"][l, k]); y.append(T[l] <= m[k + 1])
            return np.concatenate(X), np.concatenate(y)
        (Xa, ya), (Xb, yb) = rows(tr), rows(te)
        if ya.sum() > 20 and 5 < yb.sum() < len(yb):
            for nm, c in (("state", ALL), ("time", [0, 11])):
                auc[nm].append(roc_auc_score(yb, H(max_iter=80, max_leaf_nodes=8, min_samples_leaf=100, random_state=0).fit(Xa[:, c], ya).predict_proba(Xb[:, c])[:, 1]))
        L = {a: lspeed(te, a, rules[a][0]) for a in ARMS}
        for j, d in enumerate(te):
            r = dict(name=d["name"], C=d["C"], hits=d["hits"])
            for a in ARMS:
                r[a + "_fixed"] = speed(d, a, m[kfix[a]]); r[a + "_learned"] = L[a][j]
            r["fixed"], r["learned"] = r[afix + "_fixed"], r[alearn + "_learned"]; cut = m[kfix["R"]]
            for a in ("A1", "A2"):  # head start: success per evaluation of pools without the target over random pools, both at the tuned cutoff of R, seed price left out (Mantel-Haenszel over instances)
                no = ~d[a]["held"]; T1, T0 = d[a]["T"][no], d["R"]["T"]; r[a + "_held"] = float((~no).mean())
                if no.sum() >= 20:
                    e1, e0 = np.minimum(T1, cut).sum(), np.minimum(T0, cut).sum(); r[a + "_rho"] = [float((T1 <= cut).sum() * e0 / (e0 + e1)), float((T0 <= cut).sum() * e1 / (e0 + e1))]
            per.append(r)
    col = lambda k: [r[k] for r in per]
    out["learned_over_fixed"] = {a: rboot(col(a + "_fixed"), col(a + "_learned")) for a in ARMS}; out["learned_over_fixed"]["best_arm"] = rboot(col("fixed"), col("learned"))
    out["cost_over_R_fixed"] = {a: rboot(col("R_fixed"), col(a + "_fixed")) for a in ("A1", "A2")}; out["folds"] = chosen; out["auc"] = {k: [float(np.mean(v)), len(v)] if v else None for k, v in auc.items()}
    for a in ("A1", "A2"):
        v = np.array([r[a + "_rho"] for r in per if a + "_rho" in r]); out[a + "_rho"] = rboot(v[:, 0], v[:, 1]) + [len(v)] if len(v) else None; out[a + "_held"] = float(np.mean(col(a + "_held")))
    out["per_instance"] = per; res[key] = out
    print(key, json.dumps({k: v for k, v in out.items() if k != "per_instance"}), flush=True)
json.dump(res, open(OUT, "w"))
