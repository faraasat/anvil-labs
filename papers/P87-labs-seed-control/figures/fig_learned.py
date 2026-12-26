import sys, json, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
d = json.load(open(sys.argv[1]))["N"]; plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
S = [("annealing", "p_anneal", "#eb6834", "D"), ("transformer, same length", "TF_100000", "#2a78d6", "o"), ("transformer, transferred", "XF", "#1baf7a", "s"), ("quantum circuit", "p_quantum", "#4a3aa7", "^"), ("Born machine", "BM_100000", "#e34948", "v"), ("uniform", "p_uniform", "#7a7a7a", "x")]
L = [27, 28, 29, 30, 31, 32, 36, 40]; fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 3.5), gridspec_kw=dict(width_ratios=[1.12, 1]))
for lab, k, c, m in S:
    g = lambda N: d[str(N)]["models"][k]["p"] if k in d[str(N)]["models"] else d[str(N)].get(k)
    X = [N for N in L if g(N)]; a.plot(X, [g(N) for N in X], marker=m, ms=5, lw=1.5, color=c, label=lab)
    if k in ("TF_100000", "XF", "BM_100000"):
        for N in X: q = d[str(N)]["models"][k]["p_all"]; a.plot([N, N], [min(q), max(q)], color=c, lw=.8, alpha=.6)
a.set_yscale("log"); a.set_xlabel("sequence length $N$"); a.set_ylabel("optimum probability per sample, $p$"); a.legend(fontsize=6.6, frameon=False, loc="lower left"); a.set_title("a", loc="left", fontweight="bold", fontsize=10)
for k, c, m, l in (("TF_100000", "#2a78d6", "o", "same length"), ("XF", "#1baf7a", "s", "transferred")):
    T = lambda N: d[str(N)]["T0"]
    b.plot(L, [(min(d[str(N)]["models"][f"TF_{q}"]["price_b"] for q in (1000, 10000, 100000)) if k == "TF_100000" else d[str(N)]["models"][k]["price_b"]) / T(N) for N in L], marker=m, ms=5, lw=1.5, color=c, label=l + ", training data charged")
    b.plot(L, [d[str(N)]["models"][k]["price_a"] / T(N) for N in L], marker=m, ms=5, lw=1.5, ls="--", mfc="white", color=c, label=l + ", sampling only")
b.axhline(1, color="k", lw=1); b.text(40, 1.25, "random start", ha="right", fontsize=7); b.set_yscale("log"); b.set_ylim(1e-2, 3e6); b.set_xlabel("sequence length $N$"); b.set_ylabel("price of a pool with an optimum / $T_0$"); b.legend(fontsize=6.6, frameon=False, loc="upper left"); b.set_title("b", loc="left", fontweight="bold", fontsize=10)
a.set_ylim(1e-14, 2e-3); [x.set_xticks([27, 30, 32, 36, 40]) for x in (a, b)]; b.set_ylim(1e-2, 2e6)
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=400)
