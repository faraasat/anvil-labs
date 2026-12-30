"""Figure 5 of the ANVIL paper from the corrected runs. python fig5.py DATADIR OUT.png
DATADIR: equiv.json, price_prediction.json, known_p.json, bar_summary.json and any q_N.json for N >= 33. Style follows p87n/make_figs.py."""
import glob, json, math, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
D, O = sys.argv[1:3]; J = lambda f: json.load(open(os.path.join(D, f)))
BLK, ORG, SKY, VER, GRN = "#000000", "#E69F00", "#56B4E9", "#D55E00", "#009E73"
plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
E, P, K, A = J("equiv.json"), J("price_prediction.json"), J("known_p.json"), J("bar_summary.json"); Ns = E["lengths"]; assert Ns == list(range(27, 33))
fig, (a, b, c) = plt.subplots(1, 3, figsize=(7.2, 2.7))
a.plot(Ns, [math.log(2) / K[str(n)]["p_q"] for n in Ns], "o-", color=VER, ms=4, lw=1, label="circuit pool, 1 evaluation/shot")
na = [n for n in Ns if A.get(str(n), {}).get("ln2_c_over_p")]; a.plot(na, [A[str(n)]["ln2_c_over_p"] for n in na], "s-", color=ORG, ms=4, lw=1, label="annealing pool")
a.plot(Ns, [E["median"][f"R_{n}"] for n in Ns], "^-", color=BLK, ms=4, lw=1, label="random-start median")
a.set_yscale("log"); a.set_ylim(1e5, 3e7); a.set_xlabel("sequence length N"); a.set_ylabel("evaluations"); a.set_xticks(Ns); a.legend(frameon=False, fontsize=6, loc="upper left"); a.set_title("a  cost to beat", loc="left", fontsize=8)
r = E["ratios"]["Q/R"]["per_length"]; v = [r[str(n)] for n in Ns]; b.axhspan(0.8, 1.25, color="#eeeeee", lw=0); b.axhline(1, color=BLK, lw=0.7, ls=":")
b.errorbar(Ns, [x[0] for x in v], yerr=[[x[0] - x[1] for x in v], [x[2] - x[0] for x in v]], fmt="o", color=VER, ms=4, lw=0.9, capsize=2)
z = E["ratios"]["Q/R"]; b.errorbar([33.3], [z["pooled"]], yerr=[[z["pooled"] - z["ci90"][0]], [z["ci90"][1] - z["pooled"]]], fmt="D", color=BLK, ms=4, lw=0.9, capsize=2)
b.set_xticks(Ns + [33.3]); b.set_xticklabels([str(n) for n in Ns] + ["all"]); b.set_ylim(0.6, 1.5); b.set_xlabel("sequence length N"); b.set_ylabel("cost, circuit / random seeds"); b.set_title("b  seeded search", loc="left", fontsize=8)
R = {x["N"]: x for x in P["rows"]}; c.plot(Ns, [R[n]["price_known"] for n in Ns], "o", color=VER, ms=4, label="measured, used for the fit")
new = [n for n in range(33, 38) if os.path.exists(os.path.join(D, f"q_{n}.json"))]; q = [n for n in range(33, 38) if n <= max(new)]
c.errorbar(q, [R[n]["price_pred"] for n in q], yerr=[[R[n]["price_pred"] - R[n]["price_lo"] for n in q], [R[n]["price_hi"] - R[n]["price_pred"] for n in q]], fmt="_", color=SKY, ms=7, lw=3, alpha=.8, label="registered prediction, 95%")
obs = [J(f"q_{n}.json")["p_q"] * R[n]["mean_restarted_cost"] for n in new]; c.plot(new, obs, "o", mfc="white", color=VER, ms=5, label="measured afterwards", zorder=5)
c.set_yscale("log"); c.set_ylim(0.1, 40); c.set_yticks([0.1, 1, 10]); c.set_yticklabels(["0.1", "1", "10"]); c.yaxis.set_minor_formatter(NullFormatter()); c.set_xticks(Ns + q); c.tick_params(axis="x", labelsize=7); c.set_xlabel("sequence length N"); c.set_ylabel("highest price per shot (evaluations)")
c.legend(frameon=False, fontsize=6, loc="upper left"); c.set_title("c  price at new lengths", loc="left", fontsize=8)
fig.tight_layout(); fig.savefig(O, dpi=300); fig.savefig(os.path.splitext(O)[0] + ".svg"); print({n: (R[n]["price_pred"], o, R[n]["price_lo"] <= o <= R[n]["price_hi"]) for n, o in zip(new, obs)})
