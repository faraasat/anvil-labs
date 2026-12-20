"""Figures 4-7 of the ANVIL paper from the JSON summaries (matplotlib; palette as figures 2-3). python make_figs.py DATADIR OUTDIR
DATADIR holds: pred_mc.json pred_sg.json blind_p87k_mc.json blind_p87l_sg.json ps_p87k_mc.json ps_p87l_sg.json saw_scaling_summary.json saw_m_summary.json"""
import json, sys, os, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
D, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
J = lambda f: json.load(open(os.path.join(D, f)))
BLK, ORG, SKY, VER, GRN = "#000000", "#E69F00", "#56B4E9", "#D55E00", "#009E73"
plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})


def save(fig, name):
    p = os.path.join(O, name); fig.savefig(p, dpi=130, bbox_inches="tight"); plt.close(fig)
    im = Image.open(p).convert("RGB").quantize(colors=24, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); im.save(p, optimize=True)
    print(name, os.path.getsize(p))


# Figure 4: calibration of the blind predictions (16 cases)
fig, ax = plt.subplots(1, 2, figsize=(6.2, 2.9))
for pf, bf, col, mk, lab in (("pred_mc.json", "blind_p87k_mc.json", ORG, "o", "maximum cut"), ("pred_sg.json", "blind_p87l_sg.json", SKY, "s", "spin glass")):
    P, B = J(pf), J(bf)
    for key, a, qkey in (("p", ax[0], "p_95"), ("T0", ax[1], "T0_95")):
        pred = [P[n][key + "_pred"] for n in B]; lo = [P[n][qkey][0] for n in B]; hi = [P[n][qkey][1] for n in B]; meas = [B[n][key] for n in B]
        a.errorbar(meas, pred, yerr=[np.array(pred) - lo, np.array(hi) - np.array(pred)], fmt=mk, color=col, ms=4, lw=0.8, capsize=1.5, label=lab)
for a, t, u in zip(ax, ("a  optimum probability per sample", "b  random-start median (evaluations)"), ("p", "T0")):
    a.set_xscale("log"); a.set_yscale("log"); lim = a.get_xlim() + a.get_ylim(); lo, hi = min(lim), max(lim)
    a.plot([lo, hi], [lo, hi], color=BLK, lw=0.7, ls=":"); a.set_xlim(lo, hi); a.set_ylim(lo, hi)
    a.set_xlabel("measured (blind phase)"); a.set_ylabel("predicted, 95% interval"); a.set_title(t, loc="left", fontsize=8)
ax[0].legend(frameon=False, loc="upper left")
fig.tight_layout(); save(fig, "fig5_calibration.png")

# Figure 5: walk scaling
S = J("saw_scaling_summary.json"); Ns = sorted(int(n) for n in S["median"]); med = [S["median"][str(n)] for n in Ns]
fig, ax = plt.subplots(figsize=(5.2, 3.2))
ev = [(n, m) for n, m in zip(Ns, med) if n % 2 == 0]; od = [(n, m) for n, m in zip(Ns, med) if n % 2 == 1]
ax.plot(*zip(*ev), "o-", color=BLK, ms=4, lw=0.8, label="even N"); ax.plot(*zip(*od), "^", color=VER, ms=5, label="odd N")
lo = [(n, m) for n, m in zip(Ns, med) if n <= 37]; x = np.array([a for a, _ in lo]); y = np.log([b for _, b in lo]); sl, ic = np.polyfit(x, y, 1)
xx = np.array([27, 50]); ax.plot(xx, np.exp(ic + sl * xx), color=SKY, lw=1.2, ls="--", label="growth base 1.40 (fit, N = 27 to 37)")
ax.axvspan(37.5, 51, color="#eeeeee", zorder=0)
ax.set_yscale("log"); ax.set_xlabel("sequence length N"); ax.set_ylabel("median evaluations to optimum"); ax.legend(frameon=False, fontsize=7, loc="upper left")
fig.tight_layout(); save(fig, "fig6_walk_scaling.png")

# Figure 6: sized pool, measured against predicted ratio
fig, ax = plt.subplots(figsize=(5.2, 3.2))
for f, col, mk, lab, off in (("ps_p87k_mc.json", ORG, "o", "maximum cut", -2), ("ps_p87l_sg.json", SKY, "s", "spin glass", 2)):
    B = J(f); ns = sorted(int(n) for n in B); r = np.array([B[str(n)]["ratio"] for n in ns]); ci = np.array([B[str(n)]["ci95"] for n in ns])
    ax.errorbar(np.array(ns) + off, r, yerr=[r - ci[:, 0], ci[:, 1] - r], fmt=mk, color=col, ms=4.5, lw=0.8, capsize=1.5, label=lab + ", measured")
    ax.plot(np.array(ns) + off, [B[str(n)]["R_pred"] for n in ns], mk, mfc="white", color=col, ms=6, lw=0, label=lab + ", predicted")
ax.axhline(1, color=BLK, lw=0.8, ls=":"); ax.set_yscale("log"); ax.set_xlabel("number of vertices n"); ax.set_ylabel("pool / random start (charged median)")
ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper left"); fig.tight_layout(); save(fig, "fig7_sized_pool.png")

# Figure 7: restart length
M = J("saw_m_summary.json"); Ns = [34, 36, 38, 40]; Ms = [1, 2, 4, 8, 16]
Z = np.array([[M[f"{n}_m{m}"]["ratio_to_m4"] for m in Ms] for n in Ns])
fig, ax = plt.subplots(figsize=(4.4, 2.6)); im = ax.imshow(np.log2(Z), cmap="RdBu_r", vmin=-1.2, vmax=1.2, aspect="auto")
for i in range(4):
    for j in range(5): ax.text(j, i, "%.2f" % Z[i, j], ha="center", va="center", fontsize=7)
ax.set_xticks(range(5)); ax.set_xticklabels(Ms); ax.set_yticks(range(4)); ax.set_yticklabels(Ns); ax.set_xlabel("restart multiple m (restart every mN steps)"); ax.set_ylabel("N")
ax.spines[:].set_visible(False); cb = fig.colorbar(im, ax=ax, ticks=[-1, 0, 1]); cb.ax.set_yticklabels(["0.5", "1", "2"]); cb.set_label("median / median at m = 4", fontsize=7)
fig.tight_layout(); save(fig, "fig8_restart_length.png")
