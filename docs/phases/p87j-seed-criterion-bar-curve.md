# P87j-A: cost-aware criterion for a seeding stage, classical bar curve, predictions (registered 2026-12-18, before the bar-curve runs)

Question: what must a seeder be like to pay off after its cost is charged?

## Setup and derivation
A seeder draws S samples at cost c evaluations each; p is the probability that one sample is an exact optimum; T0 is the random-start time to the optimum (evaluations, median). With q = 1-(1-p)^S the chance that the seed already contains an optimum, the seeded route's cost to an optimum on that branch is S*c plus the K pool evaluations.
- To reach q at all, S >= ln(1/(1-q))/p, so seed cost is S*c >= c*ln(1/(1-q))/p.
- At q = 1/2 (the median branch) the seed route can beat the random start only if **ln2 * c / p < T0** (criterion C). The quantity c/p is the evaluations per optimal sample; it is the seeder's figure of merit.
- C is a necessary condition for the optimum-in-seed branch only. It ignores the benefit of a good pool when the optimum is absent, so a pool can win where C fails; a loss predicted by C that the data contradict would show that benefit.
- For a quantum seeder, c_Q is the cost of one sample converted to evaluations by a convention stated with the result, and the requirement is p_Q / c_Q > ln2 / T0.

## Bar curve (measured, classical annealing seeder, b=40N proposals per sample, T0=2.0, T1=0.2)
p_SA(N) = share of 1e5 samples that are exact optima, from 30 independent replicates of 1e5 samples per length (Wilson interval for the share of replicates with an optimum; point estimate of p from the pooled count n_opt/3e6). c_SA(N)=40N+1. Lengths: N=22 to 37 (every length) and 38, 40, ..., 50. Master seed 20270001, SeedSequence([master,87,N,rep]). Runner: experiments/p87j/p87_runner.py (Colab CPU, one case per cell, one csv row per case). Budget cap 8 core-hours; expected under 1.5 (see experiments/p87j/README.md). Existing data N=16-20 (noiseless table of P87c/d) are reused without rerun.

## Predictions registered before comparing with data
Inputs: p from the ceiling30 counts (results/p87i/ceiling30.json: q = 8, 14, 9, 9 of 30 at N=40, 42, 44, 46, so p = 3.1e-6, 6.3e-6, 3.6e-6, 3.6e-6) and the random-start medians of results/p87g/summary.json.

| N | ln2*c/p | T0 | ratio | predicted sign of the charged pool-vs-random result |
|---|---|---|---|---|
| 40 | 3.6e8 | 2.2e7 | 16 | random start better (charged ratio > 1) |
| 42 | 1.9e8 | 2.5e8 | 0.74 | near threshold: no verdict expected |
| 44 | 3.4e8 | 6.3e8 | 0.54 | near threshold, pool not worse: no verdict or pool favored |
| 46 | 3.6e8 | 1.8e7 | 20 | random start better |

Honest status: the 100-run charged ratios (7.55, 0.74, 0.33, 10.92) were already known when this table was written, so the match of signs is a consistency check, not a blind test. Blind tests are (a) the new bar-curve p at N=40-46 (new master seed; C must give the same sign with the new p), (b) the held-out runs of P87j-F, and (c) the prediction for the second-run intervals at N=42, 44 (both contain 1; C predicts this). Any contradiction is reported, and the text follows the data.

## Reported outcomes (all, including nulls)
Table of p_SA(N) with Wilson intervals, c_SA(N), c/p, ln2*c/p against T0 for N=40-46; the N where C changes sign; core-hours first. Seeder requirement for a quantum arm: p_Q > ln2*c_Q/T0 at N=40-46, compared with the measured noiseless p at N=16-20 and the device signal, without claiming that a quantum seed is worse.
