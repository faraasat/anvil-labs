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

## Blind validation at N=41, 43, 45 (registered 2026-12-18 before any run at these lengths)
Optimal energies (Packebusch and Mertens 2016, Table 1, arXiv 1512.02475): N=41 E=108, N=43 E=109, N=45 E=118. Runs: annealing pool (SADIV, b=40N, 1e5 samples, K=100) vs random start, 100 runs per arm per length, cap 2e9, master seed 20270003, plus the bar-curve cases for p at N=41, 43, 45 (30 replicates of 1e5 samples). N=45 is cut first if the Colab budget runs short; N=41 and 43 are kept.

Prediction rule (experiments/p87j/predict.py, output results/p87j_predictions.json, committed before any run): log10 p fitted on N=36-46 even (ceiling30) and log10 T0 fitted on N=40-46 even (P87g random-start KM medians), t intervals; R = ln2*c/(p*T0). Predicted charged ratio (pool/random) = R.

| N | p predicted (95%) | T0 predicted | R (charged ratio) | P(R>1) | predicted sign |
|---|---|---|---|---|---|
| 41 | 6.6e-6 (1.2e-6 to 3.5e-5) | 8.5e7 | 2.0 | 0.61 | random start better |
| 43 | 4.5e-6 (8.2e-7 to 2.5e-5) | 8.8e7 | 3.0 | 0.67 | random start better |
| 45 | 3.1e-6 (5.0e-7 to 1.9e-5) | 9.2e7 | 4.4 | 0.71 | random start better |

The 95% interval of R spans more than four decades at every length (T0 is not monotone in N and the fits have 2 and 4 degrees of freedom), so the prediction is weak: the sign has probability 0.61 to 0.71, not more. This is stated now so a hit is not over-read.

Scoring (fixed now, reported with every hit and miss):
1. Sign hit: observed charged ratio (pool median with seed cost charged / random-start median) on the predicted side of 1 by the point estimate. Count as inconclusive when the bootstrap interval contains 1.
2. p hit: measured p_SA inside the predicted p interval.
3. T0 hit: measured random-start KM median inside the predicted T0 interval.
4. Link test (stronger, uses measured inputs): with measured p and measured T0, does sign(log R_meas) equal the sign of the observed charged ratio? Reported for N=40-46 (consistency) and N=41, 43, 45 (out of sample for the link).
Misses go in the text and the discussion changes with them.

## Colab budget re-plan (core-hours first)
- Bar curve: 23 lengths + N=41, 43, 45 (30 reps each): about 0.8 core-h.
- Blind validation MTS: 2 arms x 100 runs x 3 lengths; random start about 60 s/run, pool about 85 s/run (seed 25 s): 3 x 100 x (60+85) s = about 12 core-h (N=45 alone about 4 of them).
- F held-out (N=40, 42, 44, 4 arms x 100 runs, reuse of stored arms excluded because the master seed differs): about 15 core-h; development fitness runs about 3 core-h.
- Total about 31 core-h; Colab free CPU gives 2 cores and about 12 h per session, so about 16 wall-hours of runtime, which must be queued before 24 Dec. Order: bar curve, blind N=41 and 43, F development, F held-out, N=45.

## Blind result (N=41, 43, 45; 600 runs, master 20270003, cap 2e9) - 2026-12-19
Summary: results/p87j/blind_summary.json. Scored against the registered rule:
- p hit: 3 of 3.
- Sign hit: 0 of 3. Predicted charged ratio (pool/random) 2.0, 3.0, 4.4; observed 0.86, 0.63, 0.84 (point estimates favour the pool; 90% bootstrap intervals 0.51-1.43, 0.35-1.13, 0.51-1.43 all contain 1, so inconclusive on direction).
- T0 hit: the predicted medians (about 9e7) were 25-60x below the measured ones (2.3e9-5.5e9, exponential fit; under half of runs reached the optimum in the cap). The wide registered interval technically contains them, but the point forecast failed.
- Link test: with measured p and T0 the criterion gives about 0.2 (pool better), same side of 1 as observed. The criterion holds; the T0 extrapolation from even N does not carry to odd N.

### Correction (same day): registered estimator
The scoring above used exponential-fit medians (ln2 x total time / hits), which is not the registered Kaplan-Meier estimator; the intervals labelled 90% above are 95%. With KM medians (experiments/p87j/km_rescore.py, results/p87j/km_summary.json) the median is not reached for either arm at N=41, 43, 45 (shares reaching the optimum within the cap: R 37, 21, 39 of 100; SADIV 42, 31, 46 of 100), so the registered charged-ratio sign test cannot be scored at all (both medians beyond the cap). Reading: sign not scoreable, T0 beyond the cap at all three lengths (predicted 8.5e7 to 9.2e7), p 3 of 3. The exponential-fit ratios (0.86, 0.63, 0.84) remain a labelled secondary estimate.

### 2026-12-30 registered before any run: N=43 at cap 3e10 (kernels anvil-p87j-lc43-r, anvil-p87j-lc43-p)
At cap 6e9 (S11) the N=43 medians were still not reached (R 29, SADIV 43 of 100 at the optimum); N=41 and 45 were scoreable and are not rerun. All 200 N=43 runs (arms R and SADIV, runs 0 to 99, master 20270003) are run again with the same seeds and cap 3e10, so every run is the same run continued (identical up to 6e9). Scored with the registered rule of 2026-12-18 (KM median of charged total, 95% bootstrap interval of the ratio, sign predicted: random start better, R = 3.0). The counts at 6e9 were known when the cap was chosen; the cap was chosen from them only to make the median reachable (exponential tail at 6e9 gives an R median near 1.2e10).

### 2026-12-31 01:40 scored: N=43 at cap 3e10
Both kernels stopped at Kaggle's 12 h limit: 52 R and 65 SADIV runs finished at 3e10. Unfinished runs keep their state from the earlier caps (solved at their time, else censored at 6e9); this handling was decided after the stop and is stated in S11. Continuation check: 50 overlapping solved runs, 0 mismatches. KM median of charged total: SADIV 1.55e10 (52 at optimum), R not reached (36 at optimum; 26 censored at 3e10, 38 at 6e9). Predicted sign (random start better, R=3.0) not confirmed: the pool median is below the random-start median; no interval can be formed. Bound with unfinished runs unsolved at 3e10: SADIV 2.19e10, R not reached. Script experiments/p87j/score_lc43.py (Kaggle kernel anvil-p87j-lc43-score), result results/p87j/lc43_score.json. Reported in Section 3.3 and Online Resource 1, Section S11.
