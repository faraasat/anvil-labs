"""Price-curve figure. python fig_price.py CURVE_A.json [CURVE_B.json ...] OUT.png   (outputs of price_fit.py on the new instances)
Top: worth and price of a pool of 100 annealing samples, in units of one restarted search. Bottom: charged expected cost over the random start."""
import json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = {}
for f in sys.argv[1:-1]:
    R.update(json.load(open(f)))
BLK, ORG, SKY, VER = "#000000", "#E69F00", "#56B4E9", "#D55E00"
plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
keys = [("sk_300", "SK spin glass, 300 spins"), ("sat_200", "Max-3-SAT, 200 variables"), ("p4_70", "4-spin glass, 70 spins")]; fig, ax = plt.subplots(2, 3, figsize=(7.2, 4.1), sharex=True)
for j, (k, t) in enumerate(keys):
    A = R[k]["arms"]; x = [int(a[1:]) for a in A]; g = lambda q: ([A[a][q][0] for a in A], [[A[a][q][0] - A[a][q][1] for a in A], [A[a][q][2] - A[a][q][0] for a in A]])
    u, d = ax[0, j], ax[1, j]
    for q, c, m, l in (("worth", SKY, "o", "worth: most it may cost"), ("price", VER, "s", "price: what it does cost")):
        y, e = g(q); u.errorbar(x, y, yerr=e, fmt=m + "-", color=c, ms=4, lw=1, capsize=2, label=l)
    u.axhline(1, color=BLK, lw=0.7, ls=":"); u.set_ylim(-0.05, 1.5); u.set_title("abc"[j] + "  " + t, loc="left", fontsize=8)
    y, e = g("cost_over_R"); d.errorbar(x, y, yerr=e, fmt="D-", color=BLK, ms=3.5, lw=1, capsize=2); d.axhline(1, color=BLK, lw=0.7, ls=":"); d.set_ylim(0.4, 2.2); d.set_xscale("log"); d.set_xticks([1, 3, 10, 30, 100, 300]); d.set_xticklabels(["1", "3", "10", "30", "100", "300"]); d.minorticks_off()
    d.set_xlabel("annealing sweeps per sample")
ax[0, 0].set_ylabel("restarted searches"); ax[1, 0].set_ylabel("cost, seeded / random start"); ax[0, 0].legend(frameon=False, fontsize=6.5, loc="upper left")
fig.tight_layout(); fig.savefig(sys.argv[-1], dpi=300)
for k, _ in keys:
    print(k, {a: [round(v["cost_over_R"][0], 2), round(v["worth"][0], 2), round(v["price"][0], 2)] for a, v in R[k]["arms"].items()})
