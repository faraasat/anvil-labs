
**Price curve (registered).** The design, the frozen cutoffs (sha256 of the cutoff file beginning 2cd5d618fe71) and four checks were registered before any of its runs and before the $n=400$ spin glass was scored. New instances 40 to 79 of the spin glass ($n=300$), of satisfiability ($n=200$) and of the 4-spin glass ($n=70$) were searched from the random start and from pools of 100 annealing samples of 1, 3, 10, 30, 100 and 300 sweeps, with 100 runs per arm and instance and a cap of $3\times10^{7}$. Every cutoff was taken from the pilot, so nothing was tuned on the new runs. The scoring script was committed before any output was read; where the wording of a check allowed two readings it takes the stricter one.

- C1, the 10-sweep pool costs less than the random start on the spin glass and on satisfiability, with the target in under 1% of runs: **holds**.
- C2, the cost is lowest at neither end of the sweep range on both: **holds** (lowest at 100 sweeps on both).
- C3, the worth rises from 1 to 100 sweeps on both, and the 300-sweep pool on the spin glass costs more than the random start: **holds** (the rise is monotone; at 300 sweeps the interval also lies above 1).
- C4, the worth of the 10-sweep pool agrees with the pilot (the two intervals overlap) in all three families: **holds**.

On the 4-spin glass the random start reached the target within its frozen cutoff of $3.4\times10^{5}$ evaluations in only 29 of 40 instances. Worth and price are defined only where it did, and the cost ratios below 1 there come from the instances where the random start found nothing within its cutoff; we do not read them as a gain.

**Table S57.** Price curve (40 new instances per problem; 95% intervals over instances). Cost is the expected cost with the seed charged over that of the random start. Worth and price are in units of one restarted search; a pool pays on an instance when its worth exceeds its price. "Held" is the share of runs whose pool contained the target.

| Problem and size | Sweeps | Cost over random start | Worth | Price | Held | Pays in |
|---|---|---|---|---|---|---|
| SK, 300 | 1 | 1.00 (0.96 to 1.05) | 0.00 (-0.03 to 0.03) | 0.005 (0.004 to 0.005) | 0.00% | 20 of 40 |
| SK, 300 | 3 | 0.95 (0.91 to 1.00) | 0.06 (0.02 to 0.10) | 0.014 (0.011 to 0.016) | 0.00% | 27 of 40 |
| SK, 300 | 10 | 0.79 (0.76 to 0.82) | 0.24 (0.20 to 0.27) | 0.045 (0.038 to 0.053) | 0.00% | 39 of 40 |
| SK, 300 | 30 | 0.66 (0.64 to 0.69) | 0.45 (0.41 to 0.50) | 0.135 (0.113 to 0.158) | 0.15% | 40 of 40 |
| SK, 300 | 100 | 0.66 (0.61 to 0.70) | 0.75 (0.70 to 0.79) | 0.451 (0.378 to 0.529) | 13.25% | 37 of 40 |
| SK, 300 | 300 | 1.16 (1.03 to 1.32) | 0.90 (0.87 to 0.93) | 1.352 (1.134 to 1.588) | 44.67% | 14 of 40 |
| Max-3-SAT, 200 | 1 | 0.92 (0.87 to 0.98) | 0.05 (0.02 to 0.07) | 0.003 (0.002 to 0.003) | 0.00% | 29 of 40 |
| Max-3-SAT, 200 | 3 | 0.88 (0.82 to 0.95) | 0.14 (0.10 to 0.17) | 0.008 (0.007 to 0.010) | 0.00% | 34 of 40 |
| Max-3-SAT, 200 | 10 | 0.72 (0.66 to 0.79) | 0.28 (0.23 to 0.34) | 0.028 (0.023 to 0.033) | 0.00% | 37 of 40 |
| Max-3-SAT, 200 | 30 | 0.55 (0.49 to 0.62) | 0.50 (0.43 to 0.57) | 0.084 (0.069 to 0.099) | 2.45% | 36 of 40 |
| Max-3-SAT, 200 | 100 | 0.46 (0.41 to 0.52) | 0.78 (0.69 to 0.85) | 0.279 (0.230 to 0.331) | 44.42% | 40 of 40 |
| Max-3-SAT, 200 | 300 | 0.77 (0.67 to 0.90) | 0.89 (0.81 to 0.96) | 0.838 (0.688 to 0.994) | 82.52% | 26 of 40 |
| 4-spin, 70 | 1 | 0.76 (0.53 to 1.05) | 0.00 (-0.02 to 0.02) | 0.001 (0.000 to 0.001) | 0.00% | 13 of 29 |
| 4-spin, 70 | 3 | 0.74 (0.52 to 1.02) | 0.00 (-0.02 to 0.02) | 0.002 (0.001 to 0.002) | 0.00% | 13 of 29 |
| 4-spin, 70 | 10 | 0.73 (0.53 to 0.96) | 0.01 (0.00 to 0.03) | 0.006 (0.005 to 0.008) | 0.07% | 17 of 29 |
| 4-spin, 70 | 30 | 0.82 (0.61 to 1.03) | 0.02 (0.00 to 0.04) | 0.018 (0.014 to 0.023) | 0.73% | 13 of 29 |
| 4-spin, 70 | 100 | 0.72 (0.52 to 0.95) | 0.06 (0.04 to 0.09) | 0.061 (0.048 to 0.075) | 4.47% | 14 of 29 |
| 4-spin, 70 | 300 | 0.83 (0.60 to 1.06) | 0.16 (0.13 to 0.20) | 0.183 (0.146 to 0.226) | 12.53% | 13 of 29 |

The figures are in `results/p87v/price_curve.json` and `price_curve_scores.json`, and the code in `experiments/p87v/price_fit.py`, `fig_price.py` and `score_curve.py`.

### Choosing the sweeps per instance (not registered)

On the logs of the price curve we asked whether the sweep level could be chosen for each instance instead of once per family. Three rules were compared, each charged in full and scored as the expected cost over that of the random start at the frozen cutoffs.

- **Fixed:** one level per family, chosen on the other 39 instances (leave one out).
- **Probe:** M pools of 1 sweep and M of 3 sweeps are drawn and charged. The feature is the relative drop of the best pool energy from 1 to 3 sweeps. The level is the one cheapest on the seven training instances with the nearest feature.
- **Hindsight:** the cheapest level of each instance, chosen after the fact; no rule can do better.

Intervals are 95% bootstrap intervals over instances (4,000 draws for M=1, 400 for M=3). On the 4-spin glass only the 28 instances in which the random start reached the target within its cutoff are used.

**Table S58.** Sweeps per instance. Probe share is the probe's charge as a share of the total charged cost. The last column is the Spearman correlation of the feature with each instance's best level.

| Problem | M | Fixed | Probe | Hindsight | Probe minus fixed | Probe share | Feature vs best level |
|---|---|---|---|---|---|---|---|
| SK, 300 | 1 | 0.66 (0.62 to 0.73) | 0.67 (0.63 to 0.73) | 0.60 (0.57 to 0.63) | 0.01 (-0.06 to 0.06) | 1.8% | -0.15 |
| SK, 300 | 3 | 0.66 (0.61 to 0.73) | 0.70 (0.65 to 0.74) | 0.60 (0.57 to 0.63) | 0.04 (-0.03 to 0.07) | 5.4% | -0.29 |
| Max-3-SAT, 200 | 1 | 0.46 (0.41 to 0.52) | 0.48 (0.42 to 0.55) | 0.43 (0.39 to 0.48) | 0.02 (0.01 to 0.05) | 1.1% | -0.11 |
| Max-3-SAT, 200 | 3 | 0.46 (0.41 to 0.52) | 0.49 (0.44 to 0.56) | 0.43 (0.39 to 0.48) | 0.03 (0.03 to 0.06) | 3.4% | -0.17 |
| 4-spin, 70 | 1 | 0.98 (0.75 to 1.69) | 1.03 (0.81 to 1.44) | 0.67 (0.56 to 0.79) | 0.06 (-0.56 to 0.37) | 0.25% | 0.24 |
| 4-spin, 70 | 3 | 0.98 (0.72 to 1.71) | 0.87 (0.74 to 1.28) | 0.67 (0.56 to 0.78) | -0.10 (-0.70 to 0.27) | 0.74% | 0.39 |

The probe never beat the fixed level on the spin glass or on satisfiability, and on satisfiability it cost slightly more. Even hindsight saved only 6 to 10% there. On the 4-spin glass the intervals are too wide to read. Code: `experiments/p87v/staged_index.py`; numbers: `results/p87v/staged_index.json`.


### Memory of the start as a predictor of worth (registered)

**Design.** The test was registered before any run (`docs/phases/p87v-learned-seed-price.md`, entry of 30 December 2026), with the code fixed in `experiments/p87v/memory.py` and `mem_fit.py`. Instances are Ising glasses on $n=70$ spins with $3n$ random quadruples of coupling $\pm B$ and $3n/2$ random pairs of coupling $\pm A$, at five mixtures $(A,B)$, 40 instances each. Arms are the random pool (200 runs) and a pool of 100 annealing samples of 10 sweeps, charged (100 runs), with the memetic tabu search of the pilot and a cap of $3\times10^{7}$ evaluations. Cutoffs, worth $w$ and price $v$ are computed as in the pilot, with cutoffs tuned on the 40 instances of each mixture; a pool pays on an instance when $w>v$. The memory $m$ of an instance is measured from 20 starts that are the best of a 10-sweep pool and 20 uniform starts, each followed by 20 tabu phases of $n$ steps: the mean absolute overlap of start and best state found, pool starts minus uniform starts. The baseline $g_0$ is the energy gap between the two kinds of start, in units of the standard deviation of uniform start energies.

**Registered predictions.** P1: the area under the curve of $m$ for paying is at least 0.70, with the lower 95% bound above 0.5. P2: in a logistic regression of paying on standardised $g_0$ and $m$, the 95% interval of the coefficient of $m$ lies above 0. P3: the median $m$ of a mixture rises with its share of pair couplings (Spearman at least 0.8) and is below 0.05 for the pure 4-spin glass. P4: the threshold on $m$ with the best balanced accuracy, applied to the median $m$ of the three pilot families, predicts that the cheap pool pays on the spin glass ($n=300$) and on satisfiability ($n=200$) and not on the 4-spin glass ($n=70$). The registration stated that if P1 or P2 failed, the paper would say that memory, as measured here, does not add to the energy of the start.

**Results.** All four fail. P1: 0.36 (95% interval 0.28 to 0.44), below 0.5; for $g_0$ the value is 0.45 (0.37 to 0.53). P2: the coefficient of $m$ is -0.66 (-1.02 to -0.38). P3: the median $m$ rises with the pair share (Spearman 1.0 over five mixtures), but it is 0.27 for the pure 4-spin glass. P4: the threshold is 0.174; the pilot medians are 0.41, 0.54 and 0.29, all above it, so the rule predicts that the pool pays on the 4-spin glass, where it does not; two of three are right.

**Table S59.** Memory, worth and price by mixture ($n=70$, 40 instances each). Worth and price are medians over instances, in units of one restarted search. The last two columns are not registered: area under the curve for paying within the mixture, with 95% bootstrap intervals.

| $(A,B)$ | Pair share | Pool pays | Median $m$ | Median worth | Median price | AUC of $m$ | AUC of $g_0$ |
|---|---|---|---|---|---|---|---|
| (0, 1) | 0 (pure 4-spin) | 22 of 40 | 0.27 | 0.004 | 0.005 | 0.47 (0.28 to 0.65) | 0.47 (0.28 to 0.67) |
| (1, 2) | 0.20 | 22 of 40 | 0.28 | 0.013 | 0.011 | 0.48 (0.30 to 0.68) | 0.45 (0.27 to 0.65) |
| (1, 1) | 0.33 | 32 of 40 | 0.35 | 0.134 | 0.090 | 0.55 (0.29 to 0.79) | 0.44 (0.22 to 0.66) |
| (2, 1) | 0.50 | 25 of 40 | 0.54 | 0.386 | 0.336 | 0.45 (0.26 to 0.63) | 0.28 (0.12 to 0.47) |
| (1, 0) | 1 (pure 2-spin) | 7 of 40 | 0.80 | 0.955 | 1.277 | 0.40 (0.20 to 0.60) | 0.32 (0.10 to 0.58) |

**Reading (not registered).** Within a mixture neither $m$ nor $g_0$ separates paying from non-paying instances; with $m$ standardised within each mixture, the pooled area under the curve is 0.47 (0.39 to 0.56). The value below 0.5 in P1 therefore comes from differences between mixtures. Across mixtures the median worth rises with the median memory, but the price rises with it: where the search remembers its start, the pool is worth more, and the restarted search that sets the unit of price is also faster. The pure 2-spin glass, with the most memory, pays least often. Code for the reading: `experiments/p87v/mem_posthoc.py`; results: `results/p87v/mem_fit.json`, `mem_posthoc.json`, `pilot_memory.jsonl`.
