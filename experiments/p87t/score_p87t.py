"""Score P87t against docs/phases/p87t-heldout-restart.md. Usage: score_p87t.py p87t_a.csv p87t_b.csv P87R_RUNS_CSV OUT.json"""
import csv, sys, json, numpy as np
A, B_, PR, O = sys.argv[1:5]; INF = 1e18; NB = 10000; rng = np.random.default_rng(20270031)
rows = [r for f in (A, B_) for r in csv.DictReader(open(f))]
get = lambda k, N, par=None: sorted((r for r in rows if r["kind"] == k and int(r["N"]) == N and (par is None or int(r["par"]) == par)), key=lambda r: int(r["run"]))
val = lambda rs, c=INF: np.array([float(r["a"]) if r["status"] == "1" else c for r in rs])
q50 = lambda x, ax=-1: np.quantile(x, .5, axis=ax, method="inverted_cdf")
boot = lambda x: q50(x[rng.integers(0, len(x), (NB, len(x)))])
ci = lambda b: [float(v) for v in np.quantile(b, [.025, .975], method="nearest")]
out = dict(rows=len(rows), core_h=sum(float(r["core_s"]) for r in rows) / 3600); L = lambda v: "%.3g" % v
for N in (39, 47, 49):
    x = {c: val(get("restart", N, c)) for c in (3 * 10**6, 10**7, 3 * 10**7)}; p, w = val(get("plain", N)), val(get("walk", N)); pc = val(get("plain", N), 2e9)
    bar = get("bar", N); k = sum(int(r["a"]) for r in bar); n = 100000 * len(bar); m = float(q50(x[10**7])); bb = boot(x[10**7]); cens = q50(p) >= INF
    price = np.log(2) * (40 * N + 1) * n / max(k, 3); pb = np.log(2) * (40 * N + 1) * n / rng.gamma(k + .5, size=NB)
    d = dict(n={str(c): len(v) for c, v in x.items()}, found={str(c): int((v < INF).sum()) for c, v in x.items()}, plain_found=int((p < INF).sum()), plain_n=len(p), walk_n=len(w), walk_found=int((w < INF).sum()),
             restarted=m, restarted_ci=ci(bb), plain=float(q50(p)), plain_censored=bool(cens), ratio=float(m / q50(pc)), ratio_ci=ci(bb / boot(pc)), k=k, nsamp=n, p=k / n, price=float(price), R=float(price / m), R_ci=ci(pb / bb), walk=float(q50(w)), walk_ratio=float(q50(w) / m), walk_ci=ci(boot(w) / bb),
             cut={str(c): dict(median=float(q50(v)), ratio=float(q50(v) / m), ci=ci(boot(v) / bb)) for c, v in x.items() if c != 10**7}, plain_by_1e8=int((p <= 1e8).sum()), plain_by_1e9=int((p <= 1e9).sum()))
    out[str(N)] = d; print(N, json.dumps(d))
NS = np.arange(27, 38); X = [val(get("restart", N, 10**7)) for N in NS]; med = np.array([q50(v) for v in X]); sl = lambda y: 10 ** np.polyfit(NS, np.log10(y), 1)[0]
bs = np.array([boot(v) for v in X]); k = float(sl(med)); kb = np.array([sl(bs[:, i]) for i in range(NB)]); fit = np.polyfit(NS, np.log10(med), 1); r2 = 1 - np.var(np.log10(med) - np.polyval(fit, NS)) / np.var(np.log10(med))
out["growth"] = dict(base=k, ci=ci(kb), r2=float(r2), medians={int(n): float(v) for n, v in zip(NS, med)}, found=[int((v < INF).sum()) for v in X], runs_past_first_block=[int((v > 1e7).sum()) for v in X])
pr = {}
for r in csv.DictReader(open(PR)): pr.setdefault(int(r["N"]), []).append(float(r["tts"]) if r["status"] == "1" else INF)
hi = {**{n: np.array(v) for n, v in pr.items()}, **{N: val(get("restart", N, 10**7)) for N in (39, 47, 49)}}; ns = np.array(sorted(hi)); mb = np.array([boot(hi[n]) for n in ns]); allN = np.concatenate([NS, ns]); f = lambda y: 10 ** np.polyfit(allN, np.log10(y), 1)[0]
out["growth_27_50_posthoc"] = dict(base=float(f(np.concatenate([med, [q50(hi[n]) for n in ns]]))), ci=ci(np.array([f(np.concatenate([bs[:, i], mb[:, i]])) for i in range(NB)])))
out["spread"] = {}
for N in (41, 42, 45, 46):
    rs = get("spread", N); o = np.array([[float(v) for v in r["b"].split(";")] for r in rs]); un = np.array([r["status"] != "1" for r in rs])
    out["spread"][N] = dict(n=len(rs), unfinished=int(un.sum()), median_unfinished=[float(v) for v in np.nanmedian(o[un], 0)], q1=[float(v) for v in np.nanquantile(o[un], .25, 0)], q3=[float(v) for v in np.nanquantile(o[un], .75, 0)], median_all=[float(v) for v in np.nanmedian(o, 0)])
z = np.array([[float(v) for v in r["b"].split(";")][5] for N in (41, 45) for r in get("spread", N) if r["status"] != "1"])
out["accept"] = {N: dict(acc=sum(int(r["a"]) for r in get("accept", N)), samples=sum(int(r["par"]) for r in get("accept", N))) for N in (40, 42, 44, 46)}
for N, d in out["accept"].items(): d["per_sample"] = d["acc"] / d["samples"]; d["share"] = d["per_sample"] / (40 * N)
g = out["growth"]; out["H"] = dict(H1={N: out[str(N)]["ratio_ci"][1] < 1 for N in (47, 49)}, H2={N: out[str(N)]["R"] > 1 for N in (39, 47, 49)}, H3={N: all(.5 <= c["ratio"] <= 2 for c in out[str(N)]["cut"].values()) for N in (47, 49)},
    H4={N: 1 / 3 <= out[str(N)]["walk_ratio"] <= 3 for N in (39, 47, 49)}, H5=g["ci"][0] <= 1.401 <= g["ci"][1], H6=dict(median=float(np.nanmedian(z)), n=len(z), ok=bool(np.nanmedian(z) < .25)))
for q in ("growth", "growth_27_50_posthoc", "spread", "accept", "H", "core_h", "rows"): print(q, json.dumps(out[q], default=str))
json.dump(out, open(O, "w"), indent=1, default=str)
