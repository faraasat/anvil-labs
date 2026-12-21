"""Figure: viability diagram in the (p, c/T0) plane. A point below the line c/T0 = p/ln2 satisfies ANVIL (R<1).
Colour: observed charged ratio pool/random start, green = interval below 1, red = interval above 1, grey = interval contains 1.
Data: results/p87j/bar_summary.json, results/p87i/charged_intervals.json, results/p87o/multi.json. Usage: python fig_viability.py OUT.png"""
import json, math, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
bar = json.load(open("results/p87j/bar_summary.json")); ch = json.load(open("results/p87i/charged_intervals.json")); mu = json.load(open("results/p87o/multi.json"))
col = lambda lo, hi: "#2a9d5c" if hi < 1 else ("#c0392b" if lo > 1 else "#8a8a8a")
fig, ax = plt.subplots(figsize=(6.4, 4.6), dpi=170)
xs = [1e-6, 1e-1]; ax.plot(xs, [x / math.log(2) for x in xs], "k-", lw=1.2); ax.text(1.2e-6, 6e-3, "ANVIL boundary $c/T_0=p/\\ln 2$\n(below: pool predicted to pay)", fontsize=7.5, rotation=0, va="bottom")
for N, v in ch.items():
    p = bar[N]["p"]; c = bar[N]["c"]; lo, hi = v["ratio_interval"]; ax.scatter(p, c / v["R_median"], s=48, marker="o", c=col(lo, hi), edgecolor="k", lw=0.5, zorder=3); ax.annotate("N=" + N, (p, c / v["R_median"]), textcoords="offset points", xytext=(5, 3), fontsize=6.5)
mk = {"mc_110": ("s", "max-cut n=110"), "mc_150": ("s", "max-cut n=150"), "sg_110": ("^", "spin glass n=110"), "sg_150": ("^", "spin glass n=150")}
for cell, (m, lab) in mk.items():
    for i in mu[cell]["instances"]:
        p = i["p_hat"]; y = i["R_pred"] * p / math.log(2); pt, lo, hi = i["pool_over_R"]
        ax.scatter(p, y, s=16 if "110" in cell else 22, marker=m, c=col(lo, hi), edgecolor="k", lw=0.3, alpha=0.9, zorder=2)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(8e-7, 4e-2); ax.set_ylim(8e-7, 3e-2)
ax.set_xlabel("optimum probability per sample, $p$"); ax.set_ylabel("sample cost over random-start median, $c/T_0$")
from matplotlib.lines import Line2D
h = [Line2D([], [], marker="o", ls="", mfc="w", mec="k", label="LABS, $N=40$ to 46"), Line2D([], [], marker="s", ls="", mfc="w", mec="k", label="max-cut instances"), Line2D([], [], marker="^", ls="", mfc="w", mec="k", label="spin-glass instances"),
     Line2D([], [], marker="o", ls="", mfc="#2a9d5c", mec="k", label="observed ratio $<1$"), Line2D([], [], marker="o", ls="", mfc="#c0392b", mec="k", label="observed ratio $>1$"), Line2D([], [], marker="o", ls="", mfc="#8a8a8a", mec="k", label="interval contains 1")]
ax.legend(handles=h, fontsize=7, loc="lower right", frameon=True); ax.grid(alpha=0.25, which="both", lw=0.4)
fig.tight_layout(); fig.savefig(sys.argv[1])
