"""Builds the new Online Resource 1 sections S10-S18 (markdown and LaTeX) from the result JSONs and appends them to papers/P87-labs-seed-control/submission/ESM_1.md and .tex (idempotent)."""
import json, math, os, re
R = "results/p87j/"; ST = os.path.expanduser("~/research-store/p87/")
km = json.load(open(R + "km_summary.json")); lc = json.load(open(R + "blind_longcap_summary.json")); sc = json.load(open(R + "saw_scaling_summary.json"))
mc = json.load(open(R + "blind_p87k_mc.json")); sg = json.load(open(R + "blind_p87l_sg.json")); pmc = json.load(open(R + "ps_p87k_mc.json")); psg = json.load(open(R + "ps_p87l_sg.json"))
prm = json.load(open(ST + "p87k_mc/predictions.json")); prs = json.load(open(ST + "p87l_sg/predictions.json"))
def e(x, d=2):
    if x is None or x == float("inf") or x == "Infinity": return "not reached"
    x = float(x)
    if x == 0: return "0"
    m = int(math.floor(math.log10(abs(x)))); a = x / 10 ** m
    return f"{a:.{d-1}f}$\\times10^{{{m}}}$" if (m >= 4 or m <= -3) else f"{x:.3g}"
def ci(t): return f"{t[0]:.3g} ({t[1]:.2g} to {t[2]:.2g})"
def tab(head, rows): return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])
o = []
o.append("""## S10 Registered estimator and re-scoring of the later studies (P87j)

The studies of Sections 3.6 to 3.9 of the article were registered with the Kaplan-Meier median of the charged total as the estimator (seed cost plus evaluations to the optimum; a run that did not reach the optimum counts at the cap plus its seed cost; the median is reached only if at least half the runs reach the optimum). They were first scored with an exponential fit of the censored times (medians of the form $\\ln2\\cdot\\sum t/\\text{hits}$), which is not the registered estimator and overstates heavy-tailed medians. The first reports in the project repository, and statements made at that time that the program-search seeder won at $N=40$ and 44 and that the walk was 20 to 35 times cheaper than the random start, rested on that fit and are withdrawn. The registered scoring (`experiments/p87j/km_rescore.py`, `results/p87j/km_summary.json`) gives the numbers of the article. The exponential-fit values are kept in `results/p87j/*_summary.json` with a warning key. For the blind test of Section 3.6 the exponential fit gave pool-to-random ratios of 0.86 (0.51 to 1.43), 0.63 (0.35 to 1.13) and 0.84 (0.51 to 1.43) at $N=41$, 43 and 45; for the frozen program against the annealing pool 0.50, 1.52 and 0.63 at $N=40$, 42 and 44; and for the walk against the random start 0.048, 0.039 and 0.028. The interval of the blind test labelled 90% in the first summary is a 95% interval and was corrected.

**Table S15.** Kaplan-Meier medians of the charged total, held-out lengths (100 runs per arm, cap $2\\times10^{9}$, master seed 20270002; walk 100 runs; runs reaching the optimum in brackets; data: `results/p87j/km_summary.json`).
""")
rows = []
for n in (40, 42, 44):
    d = km[f"heldout_N{n}"]; rows.append([n] + [f"{e(d[a]['km'])} ({d[a]['hits']})" for a in ("R", "SADIV", "SA40N", "F", "SAW")])
o.append(tab(["$N$", "Random start", "Annealing pool", "Annealing 40N seed", "Frozen program c58", "Walk"], rows))
o.append("""
## S11 Long-cap rerun of the LABS blind test (P87j)

At the registered cap of $2\\times10^{9}$ fewer than half of the 100 runs per arm reached the optimum at $N=41$, 43 and 45, so no Kaplan-Meier median existed. The 384 runs that had not reached the optimum (`experiments/p87j/score_longcap.py` lists the cases) were rerun with the same seeds, the same code and a cap of $6\\times10^{9}$ evaluations (master seed 20270003). The search is deterministic given its seed, so runs that had reached the optimum under the first cap are unchanged and are not rerun. The rerun was registered as an extension of the walk study (`docs/phases/p87j-B-saw-baseline.md`, Extension 2) before it ran. The first launch lost under an hour of in-flight work when the machine was stopped to change its storage permission and was restarted from the unfinished cases.

**Table S16.** Blind test after the long cap (100 runs per arm; Kaplan-Meier medians of the charged total; data: `results/p87j/blind_longcap_summary.json`).
""")
rows = []
for n in ("41", "43", "45"):
    d = lc[n]; rows.append([n, e(d["R"]), d["hitsR"], e(d["SADIV"]), d["hitsPool"], (f"{d['ratio']:.2f} ({d['ratio_ci95'][0]:.2f} to {d['ratio_ci95'][1]:.2f})" if "ratio" in d else "not scored")])
o.append(tab(["$N$", "Random start, median", "Reaching optimum", "Pool, median", "Reaching optimum", "Pool / random start (95% interval)"], rows))
o.append("""
## S12 The self-avoiding walk (P87j-B)

The walk moves to the best unvisited single-flip neighbour, breaking ties at random, and restarts from a new random sequence after $L=mN$ steps or when no unvisited neighbour is left. Visited sequences are held in a hash table keyed by a 64-bit Zobrist hash of the sign pattern. One neighbour energy counts as one evaluation. The walk length $m$ was chosen on $N=34$, 36 and 38 (30 runs per cell, cap $2\\times10^{8}$) by the mean of $\\log_{10}$(median charged total / share reaching the optimum): 6.439 for $m=1$, 6.285 for $m=4$ and 6.428 for $m=16$. Code: `experiments/p87j/saw.py`. The walk is our implementation of the idea of the stochastic solvers of Boskovic et al. (2017), which are restricted to skew-symmetric sequences; ours searches all sequences.

**Table S17.** Walk scaling: Kaplan-Meier median evaluations and runs reaching the optimum (100 runs per length, cap $2\\times10^{9}$, master seed 20270007; data: `results/p87j/saw_scaling_summary.json`).
""")
rows = [[n, e(sc["median"][n]), sc["hits"][n]] for n in sorted(sc["median"], key=int)]
o.append(tab(["$N$", "Median", "Runs reaching optimum"], rows))
f = sc["fits"]
o.append("\nGrowth base of the median (least squares of the logarithm on $N$, two-stage bootstrap, 95% interval): " + "; ".join(f"$N=${k}: {v['base']:.3f} ({v['ci95'][0]:.3f} to {v['ci95'][1]:.3f})" for k, v in f.items()) + ". The random-start MTS base over $N=27$ to 37 is 1.401. Odd lengths cost 5 to 20 times more than their even neighbours for the walk as well, so the base over $N=38$ to 50 reflects instance difficulty, not scaling.\n")
o.append("""## S13 The program-search seeder (P87j-F)

A seeder is a program `seed(N, api)` returning 100 sequences of length $N$ under a budget of $2\\times10^{8}$ charged evaluations. Fitness on the development lengths $N=34$, 36 and 38 (20 runs each, master seed 20270004) is the mean of $\\log_{10}$(median charged total / share reaching the optimum), lower being better. The registration was amended twice before the relevant runs. Amendment 1 (before any model call) moved the development lengths from $N=24$ to 32 to $N=34$, 36 and 38, because at the registered lengths the random start costs less than any annealing seed and no seeder could pay. Amendment 2 (after 40 calls) raised the output limit from 3,500 to 14,000 tokens and made the cap of 40 count calls that returned a scored program, because 36 of the first 40 calls were cut before the code and carry no information about program quality; all calls, failed ones included, stay in the log. The model was `google/gemini-3.6-flash` through the Kaggle model proxy. The search scored 42 programs. Development fitness: random start 6.753, annealing pool of $10^4$ samples 7.233, annealing pool of $10^5$ samples 8.158, frozen program c58 6.336. c58 was chosen by development fitness alone; its source and hash (sha256 `5176f9c924bcfe729daa69b1c02cda8b2a350e89ea9d8048f24c193162024417`) were committed before any run at $N\\ge40$. It draws 880 annealing samples of $11N$ proposals, picks the 100 lowest-energy distinct sequences with a minimum Hamming distance of 4 (up to reversal, negation and alternating-sign symmetry) and fills the pool at random if needed. Registered success rule: the program counts at a length only if the 95% bootstrap interval of the ratio of its charged median to the pool's lies entirely below 1. The held-out medians are in Table S15 and the ratios in Table S18.

**Table S18.** Frozen program c58 against the annealing pool and the random start (ratios of Kaplan-Meier medians with 95% bootstrap intervals; data: `results/p87j/km_summary.json`).
""")
rows = []
for n in (40, 42, 44):
    d = km[f"heldout_N{n}"]; a, b = d["F_over_SADIV"], d["F_over_R"]
    rows.append([n, f"{a[0]:.3g} ({a[1]:.2g} to {a[2]:.2g})", "yes" if a[2] < 1 else "no", f"{b[0]:.3g} ({b[1]:.2g} to {b[2]:.2g})"])
o.append(tab(["$N$", "c58 / pool", "Registered rule met", "c58 / random start"], rows))
o.append("""
## S14 Second device check on a 54-qubit processor (P87b)

IQM Emerald (54 qubits), job `01a28dff-04c3-7452-80b4-3c7a4e6b4568`, 4,000 shots per circuit, the one-step encoded circuit of Section S4.1 against a scrambled-sign control, at $N=9$, 10 and 12 (`experiments/p87b/emerald_check.py`, `results/p87b/hw_emerald_check.json`, `results/p87b/emerald_check_summary.md`). Two-qubit (CZ) gate counts after the first compiler level: 992, 1,498 and 2,906. The extended design registered for a positive result was not run because there was none. The gate count grows to 5,054 at $N=14$ and 8,117 at $N=16$; the figure of about $7\\times10^{4}$ at $N=27$ is an extrapolation.

**Table S19.** Mean-energy z score against uniform sampling (negative: lower energy than uniform) and mean energy, encoded circuit against scrambled control.
""")
o.append(tab(["$N$", "CZ gates", "$z$ encoded", "$z$ scrambled", "Mean $E$ encoded", "Mean $E$ scrambled", "Mean $E$ uniform"], [[9, 992, "-0.65", "0.32", "36.26", "35.87", "36.0"], [10, 1498, "-1.31", "-2.01", "45.61", "45.94", "45.0"], [12, 2906, "-19.8", "-18.9", "78.67", "78.08", "66.0"]]))
o.append("""
At $N=12$ both circuits sit far above the uniform mean, so hardware noise raises the energy and the sign of $z$ only measures distance from uniform in the wrong direction. Encoded and scrambled circuits are indistinguishable at all three lengths.

## S15 Maximum cut and the $\\pm J$ spin glass (P87k, P87l)

Both studies follow `docs/phases/p87k-anvil-second-problem.md` and `docs/phases/p87l-anvil-spin-glass.md`, registered before the runs. Instances are one random 3-regular graph per size (graph seed 20270100 + $n$ for maximum cut, 20270200 + $n$ for the spin glass). The exact optimum of every graph was proven by constraint programming (all 24 instances of the fit and blind sets proven), and the solver was compared with brute force on an 18-spin graph of each kind (both gave $-21$); this comparison was run after the blind phase, not before. Code: `experiments/p87j/maxcut.py`, `sg.py`, `pipeline.sh`, `run_case.sh`, `predict_mc.py`, `score_mc.py`, `ps_pipeline.sh`, `score_ps.py`. The fit set is $n=60$, 80, ..., 200: 30 replicates of $10^5$ annealing samples for $p$ (master seeds 20270101 and 20270201), 100 random-start runs for $T_0$ (cap $2\\times10^{9}$; 20270102 and 20270202) and 100 walks with $m=4$ (20270103 and 20270203). Predictions of $p$ and $T_0$ at $n=110$, 150, 190 and 230 were written by `predict_mc.py` on the compute node with a time stamp and a sha256 before any blind run (maximum cut 2026-12-19T21:28:39Z, hash `12141530c9a2bd86b7a603b815ec3d1a184df5242f60641dd036000494ea8565`; spin glass 2026-12-19T22:27:59Z, hash `15e74c6b271e28ae776e5212d664757571e53c4bb257a5cb56386f5f1f1cfa1b`). The blind phase used master seeds 20270104 and 20270204 for 30 replicates of $10^5$ samples and 100 runs of the random start, the registered pool and the walk, per size.

**Table S20.** Blind predictions with 95% intervals against measured values (data: `results/p87j/blind_p87k_mc.json`, `blind_p87l_sg.json`; predictions in the research store and in the artifact bucket).
""")
rows = []
for name, bl, pr in (("MC", mc, prm), ("SG", sg, prs)):
    for n in ("110", "150", "190", "230"):
        b, p = bl[n], pr[n]
        rows.append([name, n, f"{e(b['p'])} ({e(p['p_95'][0])} to {e(p['p_95'][1])}; pred. {e(p['p_pred'])})", f"{e(b['T0'])} ({e(p['T0_95'][0])} to {e(p['T0_95'][1])}; pred. {e(p['T0_pred'])})"])
o.append(tab(["Problem", "$n$", "$p$ measured (95% interval)", "$T_0$ measured (95% interval)"], rows))
o.append("""
**Table S21.** Registered pool (the 100 lowest distinct of $10^5$ annealing samples) and the walk against the random start (Kaplan-Meier medians of the charged total, 100 runs per arm, cap $2\\times10^{9}$; ratios with 95% intervals; runs reaching the optimum in brackets for random start, pool, walk).
""")
rows = []
for name, bl in (("MC", mc), ("SG", sg)):
    for n in ("110", "150", "190", "230"):
        b = bl[n]; rows.append([name, n, f"{e(b['T0'])} ({b['hitsR']})", f"{e(b['pool'])} ({b['hitsPool']})", f"{b['ratio_pool_over_R']:.0f} ({b['ratio_ci95'][0]:.0f} to {b['ratio_ci95'][1]:.0f})", f"{e(b['walk'])} ({b['hitsWalk']})", f"{b['ratio_walk_over_R']:.2f} ({b['walk_ci95'][0]:.2f} to {b['walk_ci95'][1]:.2f})"])
o.append(tab(["Problem", "$n$", "Random start", "Registered pool", "Pool / random start", "Walk", "Walk / random start"], rows))
o.append("""
The registered pool costs $4.4\\times10^{8}$ to $9.2\\times10^{8}$ evaluations (up to $10^5$ samples at $40n+1$ each), above every random-start median here, so it loses at every size and the registered sign (random start better) is correct at all eight sizes without telling us much. Amendment A1 was written after seeing this and before the sized-pool runs: a pool of $S=\\lceil\\ln2/p_{\\rm pred}\\rceil$ annealing samples (master seeds 20270105 and 20270205, 100 runs per size), with $p_{\\rm pred}$ from the committed predictions. It is reported as post hoc. A first attempt at it, which ran with the default $10^5$ samples because of a missing argument, was stopped and discarded after 272 cases and not scored.

**Table S22.** Sized pool against the random start (data: `results/p87j/ps_p87k_mc.json`, `ps_p87l_sg.json`).
""")
rows = []
for name, ps in (("MC", pmc), ("SG", psg)):
    for n in ("110", "150", "190", "230"):
        d = ps[n]; rows.append([name, n, d["S"], e(d["seed_cost"]), f"{d['R_pred']:.2f}", f"{e(d['pool'])} ({d['hitsPool']})", f"{d['ratio']:.2f} ({d['ci95'][0]:.2f} to {d['ci95'][1]:.2f})", "yes" if d["sign_ok"] else "no"])
o.append(tab(["Problem", "$n$", "$S$", "Seed cost", "Predicted $R$", "Pool median (reaching optimum)", "Pool / random start", "Sign as predicted"], rows))
o.append("""
## S16 Statement and proof of the cost criterion

Setting. A seeder draws $S$ independent samples, each costing $c$ evaluations and each an exact optimum with probability $p$. The pool built from them has size $K$. The search stops at the first evaluation of an optimum. The charged total is the seed cost $Sc$ plus the evaluations after the pool. The random start has median $T_0$.

**Proposition 1 (sufficient condition).** Let $S^{*}=\\lceil\\ln2/p\\rceil$ and let the pool contain the $S^{*}$ samples. Then the median charged total is at most $S^{*}c+K$, so $\\ln2\\cdot c/p+c+K<T_0$ implies that the pool's median is below the random start's.

*Proof.* The number of optimal samples is at least 1 with probability $1-(1-p)^{S^{*}}\\ge1-e^{-pS^{*}}\\ge1/2$. On that event the search ends no later than after the $S^{*}$ samples and one pass over the pool, a cost of at most $S^{*}c+K$. Hence $P(\\text{charged total}\\le S^{*}c+K)\\ge1/2$ and the median is at most $S^{*}c+K\\le\\ln2\\cdot c/p+c+K$. $\\square$

**Remark (converse, not proved).** Assumption A: a search started from a pool with no optimal member needs, after the pool, no fewer evaluations than the random start, in the stochastic sense. A pool of $S\\ge\\ln2/p$ samples costs $Sc\\ge\\ln2\\cdot c/p$ before the search begins, so if that price is at least $T_0$ the charged total exceeds $T_0$ on every run. A pool of fewer than $\\ln2/p$ samples holds an optimum with probability below one half, and under Assumption A the runs without an optimum are no faster than the random start. These two facts point to the converse (a pool priced above $T_0$ does not pay) but do not prove it for the middle case, where the chance of an optimum is just below one half and the other runs are about as fast as the random start. We therefore state the converse as a reading, not as a theorem, and the data test Assumption A only indirectly: a pool with fewer optima than predicted but a faster search would break it.

Consequence. The criterion is a bound with a precise meaning and one assumption for its converse. The proposition is elementary and is stated for exactness and not for depth. At the larger $n$ the observed ratios exceed the predicted $R$ (Tables S20 and S22), so in practice the criterion is optimistic about the pool.

## S17 Departures and disclosures for the later studies

1. **Estimator.** Section S10.
2. **Blind LABS test.** The registered cap left the sign unscoreable. The rerun at $6\\times10^{9}$ (Section S11) is an extension registered before it ran. At $N=43$ the median is still not reached.
3. **Program search.** Amendments 1 and 2 (Section S13). The development and held-out lengths were disjoint. The loop's cap of 40 counts scored programs, 42 were scored and the model's replies are in `dev_log.jsonl`.
4. **Other problems.** The registered pool was oversized relative to the criterion; amendment A1 (sized pool) was written after seeing this and is post hoc. The solver check against brute force was run after the blind phase. One graph per size.
5. **Compute.** Runs were made on Google Cloud Compute Engine virtual machines (project of the author, region us-central1) and on a local machine; no billing record is used for any statement in the article. The two machines were stopped and restarted once to give them write access to a storage bucket; unfinished cases were rerun from the case files.
6. **Language model.** The program-search method uses a hosted language model as a component; that is a description of the method and is separate from any statement about how this document was prepared.

## S18 Where the later results are produced

**Table S23.** Registrations, code and summaries of the later studies (paths relative to the project repository).
""")
o.append(tab(["Result", "Registration", "Code", "Summary"], [
 ["Cost criterion, bar curve, LABS blind test, long cap", "`docs/phases/p87j-seed-criterion-bar-curve.md`", "`experiments/p87j/`", "`results/p87j/blind_*.json`, `bar_summary.json`"],
 ["Walk, walk scaling", "`docs/phases/p87j-B-saw-baseline.md`", "`experiments/p87j/saw.py`", "`results/p87j/saw_*summary.json`"],
 ["Program-search seeder", "`docs/phases/p87j-F-evolved-seeder.md`", "`experiments/p87j/f_*.py`", "`results/p87j/km_summary.json`"],
 ["Maximum cut", "`docs/phases/p87k-anvil-second-problem.md`", "`experiments/p87j/maxcut.py`", "`results/p87j/blind_p87k_mc.json`, `ps_p87k_mc.json`"],
 ["Spin glass", "`docs/phases/p87l-anvil-spin-glass.md`", "`experiments/p87j/sg.py`", "`results/p87j/blind_p87l_sg.json`, `ps_p87l_sg.json`"],
 ["Statement and proof", "`docs/phases/p87m-anvil-theorem.md`", "", ""],
 ["Second device check", "`docs/phases/p87b-quantum-arm.md`", "`experiments/p87b/emerald_check.py`", "`results/p87b/emerald_check_summary.md`"]]))
o.append("\nPer-run tables of these studies are kept outside the repository (the research store and a project storage bucket) with the retrieval note `docs/phases/p87-run-retrieval.md`.\n")
md = "\n".join(o)
# --- markdown -> tex (only for this fragment)
def esc(s):
    parts = re.split(r"(\$[^$]*\$)", s); out = []
    for p in parts:
        if p.startswith("$") and p.endswith("$") and len(p) > 1: out.append(p); continue
        p = re.sub(r"`([^`]*)`", lambda m: "\\texttt{" + m.group(1).replace("\\", "").replace("_", "\\_").replace("%", "\\%").replace("&", "\\&").replace("#", "\\#") + "}", p) if False else p
        out.append(p)
    return "".join(out)
def inline(s):
    toks = re.split(r"(\$[^$]*\$|`[^`]*`)", s); r = []
    for t in toks:
        if t.startswith("$") and t.endswith("$") and len(t) > 1: r.append(t)
        elif t.startswith("`") and t.endswith("`"): r.append("\\texttt{" + t[1:-1].replace("_", "\\_").replace("%", "\\%").replace("&", "\\&").replace("#", "\\#").replace("{", "\\{").replace("}", "\\}") + "}")
        else:
            t = t.replace("%", "\\%").replace("&", "\\&").replace("#", "\\#").replace("_", "\\_")
            t = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t); t = re.sub(r"\*(.+?)\*", r"\\emph{\1}", t); r.append(t)
    return "".join(r)
tex = []; lines = md.split("\n"); i = 0
while i < len(lines):
    L = lines[i]
    if L.startswith("## "):
        m = re.match(r"## (S\d+) (.*)", L); tex.append("\\section*{" + m.group(1) + "\\quad " + inline(m.group(2)) + "}")
    elif L.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            if not re.match(r"^\|(-|\s|\|)*$", lines[i].replace("---", "-")): rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        i -= 1; nc = len(rows[0]); tex.append("\\begin{center}\\small\\resizebox{\\textwidth}{!}{\\begin{tabular}{" + "l" * nc + "}\\toprule")
        tex.append(" & ".join(inline(c) for c in rows[0]) + " \\\\\\midrule")
        for r in rows[1:]: tex.append(" & ".join(inline(c) for c in r) + " \\\\")
        tex.append("\\bottomrule\\end{tabular}}\\end{center}")
    elif re.match(r"^\d+\. ", L):
        items = []
        while i < len(lines) and re.match(r"^\d+\. ", lines[i]): items.append(re.sub(r"^\d+\. ", "", lines[i])); i += 1
        i -= 1; tex.append("\\begin{enumerate}[leftmargin=*]" + "".join("\\item " + inline(x) + "\n" for x in items) + "\\end{enumerate}")
    elif L.strip() == "": tex.append("")
    else: tex.append(inline(L))
    i += 1
D = "papers/P87-labs-seed-control/submission/"
m_ = open(D + "ESM_1.md").read()
if "## S10 " not in m_:
    open(D + "ESM_1.md", "w").write(m_.rstrip("\n") + "\n\n" + md.strip("\n") + "\n")
    t_ = open(D + "ESM_1.tex").read(); k = t_.rindex("\\end{document}"); open(D + "ESM_1.tex", "w").write(t_[:k] + "\n" + "\n".join(tex) + "\n\n\\end{document}")
print(len(md), "md chars appended")
