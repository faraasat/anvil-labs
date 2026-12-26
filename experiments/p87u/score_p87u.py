"""Score P87u against docs/phases/p87u-generative-seeds.md. Usage: score_p87u.py OUTDIR ref_quantum.json ref_anneal.json OUT.json
Same charging as P87n: total = search evaluations + seed cost; censored runs at infinity. Written before any test-length result was seen.
Main T0 = Kaplan-Meier median of this study's own R arm; the P87n T0 is reported next to it."""
import json, os, sys, numpy as np
D, Q, A, O = sys.argv[1:5]; INF = 1e18; NB = 10000; rng = np.random.default_rng(20270042)
rd = lambda f: [json.loads(l) for l in open(os.path.join(D, f))] if os.path.exists(os.path.join(D, f)) else []
quantum, anneal = json.load(open(Q)), json.load(open(A)); L = list(range(27, 33)); TEST = L + [36, 40]; ln2 = np.log(2)
last = lambda rows, key: list({tuple(r[k] for k in key): r for r in rows}.values())
models = last(rd("models.jsonl"), ("tag",)); xf = last(rd("transfer.jsonl"), ("rep",)); runs = last(rd("seeded.jsonl"), ("arm", "N", "run"))
chosen = json.load(open(os.path.join(D, "chosen.json")))
q50 = lambda x, ax=-1: np.quantile(x, .5, axis=ax, method="inverted_cdf")
ci = lambda b: [float(v) for v in np.quantile(b, [.025, .975], method="nearest")]
tot = lambda arm, N, only=None: np.array([(r["tts"] if r["status"] == 1 else INF) + r["seed_cost"] for r in runs if r["arm"] == arm and r["N"] == N and (only is None or r["has_opt"] == only)], float)
out = dict(chosen=chosen, n_models=len(models), n_transfer=len(xf), n_runs=len(runs), core_h=sum(r["core_s"] for r in runs) / 3600, train_h=(sum(m["train_s"] for m in models) + sum(r["train_s"] for r in xf)) / 3600, N={})
T0 = {}; B = {}
for N in TEST:
    x = tot("R", N)
    if len(x): T0[N] = float(q50(x))
for N in TEST:
    d = dict(T0=T0.get(N), T0_p87n=quantum.get(str(N), {}).get("T0"), p_quantum=quantum.get(str(N), {}).get("p_q"), p_anneal=anneal.get(str(N), {}).get("p"), models={}, seeded={})
    for kind in ("TF", "BM"):
        for S in (1000, 10000, 100000):
            ms = [m for m in models if m["kind"] == kind and m["N"] == N and m["S"] == S and [m["size"], m["frac"]] == list(chosen[kind])]
            if not ms: continue
            p = float(np.median([m["p"] for m in ms])); a = ln2 / max(p, 1e-300) + 100
            d["p_uniform"] = ms[0]["p_uniform"]; d["n_opt"] = ms[0]["n_opt"]
            d["models"][f"{kind}_{S}"] = dict(reps=len(ms), p=p, p_all=[m["p"] for m in ms], over_uniform=p / ms[0]["p_uniform"], over_quantum=p / d["p_quantum"] if d["p_quantum"] else None, over_anneal=p / d["p_anneal"] if d["p_anneal"] else None,
                price_a=a, price_b=a + ms[0]["data_cost"], copied=float(np.median([m["copied"] for m in ms])), mean_e=float(np.median([m["mean_e"] for m in ms])), mean_e_uniform=ms[0]["mean_e_uniform"], opt_in_data=[m["opt_in_data"] for m in ms], train_s=[m["train_s"] for m in ms], params=ms[0]["params"])
    if xf:
        t = [r["test"][str(N)] for r in xf]; p = float(np.median([v["p"] for v in t])); a = ln2 / max(p, 1e-300) + 100; d.setdefault("p_uniform", t[0]["p_uniform"])
        d["models"]["XF"] = dict(reps=len(t), p=p, p_all=[v["p"] for v in t], over_uniform=p / t[0]["p_uniform"], over_quantum=p / d["p_quantum"] if d["p_quantum"] else None, over_anneal=p / d["p_anneal"] if d["p_anneal"] else None, price_a=a, price_b=a + xf[0]["data_cost"], mean_e=float(np.median([v["mean_e"] for v in t])))
    r = tot("R", N)
    if len(r):
        br = q50(r[rng.integers(0, len(r), (NB, len(r)))])
        for arm in ("R", "TF", "BM", "XF"):
            x = tot(arm, N)
            if not len(x): continue
            bx = br if arm == "R" else q50(x[rng.integers(0, len(x), (NB, len(x)))]); B[arm, N] = bx / br
            y = tot(arm, N, 0)
            d["seeded"][arm] = dict(n=len(x), found=int((x < INF).sum()), pools_with_opt=len(x) - len(y), median=float(q50(x)), ratio=float(q50(x) / q50(r)), ci=ci(bx / br), ratio_no_opt=float(q50(y) / q50(r)) if len(y) else None, ci_no_opt=ci(q50(y[rng.integers(0, len(y), (NB, len(y)))]) / br) if len(y) else None)
    out["N"][N] = d
G = {}
for arm in ("TF", "BM", "XF"):
    if all((arm, N) in B for N in L):
        G[arm] = dict(ratio=float(np.exp(np.mean([np.log(out["N"][N]["seeded"][arm]["ratio"]) for N in L]))), ci=ci(np.exp(np.mean([np.log(B[arm, N]) for N in L], 0))))
out["pooled_27_32"] = G
g = lambda N, k: out["N"][N]["models"].get(k)
def every(f, keys): return {k: (all(f(N, g(N, k)) for N in L) if all(g(N, k) for N in L) else "incomplete") for k in keys}
S3 = [f"{k}_{s}" for k in ("TF", "BM") for s in (1000, 10000, 100000)]
out["L"] = dict(L1=every(lambda N, m: m["over_uniform"] > 1, ["TF_100000", "BM_100000"]), L2=every(lambda N, m: m["price_b"] >= T0.get(N, np.nan), S3), L3=every(lambda N, m: m["over_anneal"] < 1, ["TF_100000", "BM_100000"]),
    L4={k: bool(v["ci"][0] <= 1 <= v["ci"][1]) for k, v in G.items() if k != "XF"}, no_prediction_beats_quantum=every(lambda N, m: m["over_quantum"] > 1, ["TF_100000", "BM_100000", "XF"]), price_a_below_T0={k: [N for N in L if g(N, k) and g(N, k)["price_a"] < T0.get(N, 0)] for k in S3 + ["XF"]})
json.dump(out, open(O, "w"), indent=1, default=str); print(json.dumps({k: v for k, v in out.items() if k != "N"}, indent=1))
for N, d in out["N"].items(): print(N, "T0", d["T0"], {k: "%.2e" % m["p"] for k, m in d["models"].items()}, {k: ("%.2f" % s["ratio"], ["%.2f" % c for c in s["ci"]]) for k, s in d["seeded"].items()})
