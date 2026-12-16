"""Figure for P87 Tier A from results/p87/full/summary.json (no new data)."""
import json, numpy as np
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; matplotlib.rcParams["svg.fonttype"]="none"
ROOT = Path(__file__).resolve().parents[2]
d = json.load(open(ROOT / "results/p87/full/summary.json"))
Q = d["G_REP_a"]["Q50_by_N"]; Ns = sorted(map(int, Q)); y = np.array([Q[str(n)] for n in Ns]); k = d["G_REP_a"]["kappa_R_primary"]
fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.2))
ax[0].semilogy(Ns, y, "o", c="#1f77b4", label="R, median of replicate medians")
b, a = np.polyfit(Ns, np.log(y), 1)
ax[0].semilogy(Ns, np.exp(a + b * np.array(Ns)), "-", c="#1f77b4", label=f"OLS fit, base {np.exp(b):.3f}")
ax[0].semilogy(Ns, np.exp(a + b * 27) * 1.37 ** (np.array(Ns) - 27), "--", c="#888", label="slope 1.37 (published MTS)")
ax[0].axhline(2e8, c="r", lw=.7, ls=":"); ax[0].text(27, 2.3e8, "per-run cap 2e8", fontsize=7, color="r")
ax[0].set_xlabel("N"); ax[0].set_ylabel("evaluations to optimum"); ax[0].legend(fontsize=7, loc="lower right")
sh = d["G_CEIL"]["seeded_arms"]
for arm, m in [("C-SA-4N", "^"), ("C-SA-40N", "o"), ("C-SA-400N", "s"), ("C-TABU", "d"), ("C-RAND", "x")]:
    s = sh[arm]["seed_optimal_share_by_N"]; ax[1].plot(Ns, [100 * s[str(n)] for n in Ns], m + "-", label=arm, ms=4, lw=.8)
ax[1].axhline(50, c="k", lw=.6, ls=":"); ax[1].text(30, 42, "registered ceiling rule (50%)", fontsize=7)
ax[1].set_xlabel("N"); ax[1].set_ylabel("replicates whose best seed is the optimum (%)"); ax[1].legend(fontsize=7, loc="center left", bbox_to_anchor=(0.0, 0.62))
plt.tight_layout(); plt.savefig(ROOT / "papers/P87-labs-seed-control/figures/fig_classical_seeds.png", dpi=200); plt.savefig(ROOT / "papers/P87-labs-seed-control/figures/fig_classical_seeds.svg")
print("ok", np.exp(b))
