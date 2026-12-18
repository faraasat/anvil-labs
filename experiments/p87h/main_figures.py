"""Main-paper figures for P87. Reads only results/p87/full/summary.json (N=27-37) and results/p87g/summary.json (N=40-50).
Writes papers/P87-labs-seed-control/figures/fig2_tts_scaling, fig3_seed_cost, fig4_pipeline (.svg and .png)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "papers/P87-labs-seed-control/figures"
A = json.load(open(ROOT / "results/p87/full/summary.json"))
G = json.load(open(ROOT / "results/p87g/summary.json"))["cells"]
# Okabe-Ito colours
C = {"R": "#000000", "U": "#E69F00", "UP": "#56B4E9", "SA": "#D55E00"}
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "svg.fonttype": "none",
                     "axes.linewidth": 0.8, "xtick.direction": "out", "ytick.direction": "out"})

def save(fig, name):
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

# ---- Figure 2: TTS vs N
fig, ax = plt.subplots(figsize=(3.5, 2.7))
Ns1 = list(range(27, 38)); T = A["per_N_table"]
ax.plot(Ns1, [T["R"][str(n)]["Q50_TTS"] for n in Ns1], "o-", color=C["R"], ms=3.5, lw=1, label="Random start")
ax.plot(Ns1, [T["C-RAND"][str(n)]["Q50_TTS"] for n in Ns1], "s-", color=C["U"], ms=3.5, lw=1, label="Uniform seed")
Ns2 = [40, 42, 44, 46, 48, 50]
for arm, key, mk, lab in (("R", "R", "o", None), ("UP", "C-RAND-DIV", "^", "Uniform pool"), ("SA", "C-SA-DIV", "D", "Annealing pool")):
    xs = [n for n in Ns2]; ys = [G[f"{key}|{n}"]["km_median"] for n in Ns2]; cens = [G[f"{key}|{n}"]["median_censored"] for n in Ns2]
    col = C[arm]
    ax.plot(xs, ys, "-", color=col, lw=1)
    for x, y, c in zip(xs, ys, cens):
        ax.plot([x], [y], mk, ms=4, mfc="white" if c else col, mec=col, mew=1)
        if c: ax.annotate("", xy=(x, y * 1.9), xytext=(x, y * 1.05), arrowprops=dict(arrowstyle="-|>", color=col, lw=0.8, mutation_scale=6))
    if lab: ax.plot([], [], mk + "-", color=col, ms=4, lw=1, label=lab)
ax.axvline(38.5, color="#999999", lw=0.6, ls=":")
ax.set_yscale("log"); ax.set_xlim(26, 51); ax.set_ylim(1e5, 1.5e10)
ax.set_xlabel("Sequence length N"); ax.set_ylabel("Median evaluations to optimum")
ax.text(32, 3.5e9, "N = 27\u201337", ha="center", fontsize=7, color="#444"); ax.text(45.5, 3.5e9, "N = 40\u201350", ha="center", fontsize=7, color="#444")
ax.legend(loc="lower right", fontsize=6.5, frameon=False, ncol=1)
save(fig, "fig2_tts_scaling")

# ---- Figure 3: seed cost accounting
fig, ax = plt.subplots(figsize=(3.5, 2.6))
Ns = [40, 42, 44]; off = {"R": -0.22, "UP": 0.0, "SA": 0.22}
for arm, key, mk, lab in (("R", "R", "o", "Random start"), ("UP", "C-RAND-DIV", "^", "Uniform pool"), ("SA", "C-SA-DIV", "D", "Annealing pool")):
    for i, n in enumerate(Ns):
        c = G[f"{key}|{n}"]; m = c["km_median"]; tot = m + c["c_seed"]; x = n / 2 + off[arm]
        if arm != "R": ax.plot([x, x], [m, tot], "-", color=C[arm], lw=0.8)
        if arm != "R": ax.plot([x], [tot], mk, ms=4.5, mfc="white", mec=C[arm], mew=1)
        ax.plot([x], [m], mk, ms=4.5, color=C[arm], label=lab if i == 0 else None)
ax.set_yscale("log"); ax.set_ylim(1e6, 1e10)
ax.set_xticks([20, 21, 22]); ax.set_xticklabels(["40", "42", "44"]); ax.set_xlim(19.4, 22.6)
ax.set_xlabel("Sequence length N"); ax.set_ylabel("Median evaluations to optimum")
ax.plot([], [], "o", mfc="white", mec="#444", color="#444", ms=4.5, label="Median plus seed cost")
ax.legend(loc="upper left", fontsize=6.5, frameon=False, ncol=2, columnspacing=0.8, handletextpad=0.3)
save(fig, "fig3_seed_cost")

# ---- Figure 4: pipeline
fig, ax = plt.subplots(figsize=(3.5, 3.3)); ax.set_xlim(0, 100); ax.set_ylim(-6, 100); ax.axis("off")
def box(x, y, w, h, text, ls="-", fs=5.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.0", fc="white", ec="#000", lw=0.8, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, linespacing=1.2)
def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=6, lw=0.7, color="#000", shrinkA=0, shrinkB=0))
src = [("Random start (R)", "-"), ("Uniform seed (C-RAND)", "-"), ("Annealing seed (C-SA-40N)", "-"), ("Annealing pool (C-SA-DIV)", "-"),
       ("Uniform pool (C-RAND-DIV)", "-"), ("Quantum circuit", "--"), ("Learned model (L-DIV)", "--")]
ys = [86 - i * 13 for i in range(len(src))]
for i, ((t, ls), y) in enumerate(zip(src, ys)):
    box(1, y - 4.5, 41, 9, t, ls=ls); ax.plot([43, 51], [y, 66 - i * 4.3], color='#000', lw=0.7)
ax.text(22, 98, "Seed source", ha="center", fontsize=7, fontweight="bold")
ax.text(65, 98, "Search", ha="center", fontsize=7, fontweight="bold"); ax.text(93, 98, "Outcome", ha="center", fontsize=7, fontweight="bold")
box(51, 33, 29, 36, "Memetic\ntabu search\n\nK = 100\ncrossover 0.9\nmutation 1/N\ntabu walk")
arrow(81, 51, 86, 51)
box(87, 41, 12, 20, "Time to\nsolution")
ax.text(1, -3, "Solid boxes: arms of Table 1. Dashed boxes: Online Resource 1 only.", ha="left", fontsize=5.8, color="#222")
save(fig, "fig4_pipeline")
print("ok")
