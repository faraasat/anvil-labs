# P87k: ANVIL on a second problem, MaxCut on random 3-regular graphs (registered 2026-12-20, before any run beyond calibration)
Verdict: pending.
Why: ANVIL (ln2*c/p < T0) was tested on LABS only. This study tests whether the criterion predicts the sign of the charged pool-vs-random ratio, blind, on a different problem with exact optima.
Problem: minimise E = sum over edges of s_i s_j (equals edges - 2 x maxcut) on one random 3-regular graph per even n (graph seed 20270100 + n, experiments/p87j/maxcut.py). Exact optimum per graph from CP-SAT, proven optimal (n up to 240 solve in seconds; calibration on n=40,80,100,120,160,240 shows proven).
Calibration (not data for any test): R-arm MTS at n=100, 160, 240 needs about 2e5, 1.4e6, 5.6e6 evaluations; p of one annealing sample 9.2e-3, 1.2e-3, 1e-4 (20000 samples); the criterion is near break-even at n=100 and fails beyond.
Search: same MTS as LABS (K=100, pcomb 0.9, mutation 1/n, tabu M in [n/2, 3n/2]); same counter (one per neighbour energy); annealing generator 40n proposals, T 2.0 to 0.2, pool of the 100 lowest distinct of 1e5 samples; walk m=4 (no tuning).
Fit set (n = 60, 80, 100, 120, 140, 160, 180, 200): p from 30 replicates x 1e5 samples; T0 = Kaplan-Meier median of 100 random-start runs (cap 2e9, master 20270102); walk 100 runs (cap 2e9, master 20270103).
Predictions (committed before any blind run, experiments/p87j/predict_mc.py -> results/p87k_predictions.json): at blind n = 110, 150, 190, 230, log10 p and log10 T0 are fitted by least squares on the fit set and predicted with t intervals; R = ln2 c/(p T0); predicted sign of the charged ratio = sign(log R).
Blind runs (master 20270104, cap 2e9): 100 runs of random start and annealing pool and 100 walks per n; p from 30 x 1e5 fresh samples on the blind graphs.
Scoring (as LABS): p inside its interval; T0 inside its interval; observed charged ratio (KM median of pool charged total / random start) on the predicted side of 1 with bootstrap 95% interval; link test with measured p and T0. If fewer than half the runs reach the optimum the median is not reached and is reported as such.
Kill: not finished by 24 Dec.

## Result of the registered blind phase (2026-12-20, scored from the bucket; experiments/p87j/score_mc.py, results/p87j/blind_p87k_mc.json)
Predictions timestamped 2026-12-19T21:28:39Z on the VM before any blind run (sha256 12141530...). All 8 intervals (p and T0 at n=110,150,190,230) contain the measured value. Registered sign: random start better at every n; observed pool/random charged ratio 1590, 984, 169, 181 (CIs exclude 1), so the sign is right but UNINFORMATIVE: the pool arm as registered uses 1e5 samples per pool (charged 4.4e8 to 9.2e8), far above ln2/p samples, so it loses to any random start under 1e7. Stand-alone walk / random start: 0.28, 0.26, 0.34, 0.27 (resolved).
## Amendment A1 (written after seeing the above, NOT pre-registered): right-sized pool arm
Pool of S = ceil(ln2 / p_pred) annealing samples (p_pred from the committed predictions), 100 runs per n, master BASE+5, both problems; this is the pool ANVIL actually describes. Prediction from the same file: sign of ln2 c/(p T0). Reported as a post-hoc test.

## Result of Amendment A1 (post-hoc), both problems (results/p87j/ps_p87k_mc.json, ps_p87l_sg.json)
Right-sized pool S = ceil(ln2/p_pred) vs random start, charged ratio (KM, 95%): MaxCut n=110 0.89 (0.79-1.29), 150 3.69 (3.08-4.70), 190 4.46 (3.81-5.23), 230 30.8 (27.8-42.0); predicted R 1.43, 2.88, 5.40, 9.68. Spin glass n=110 0.57 (0.47-0.72), 150 4.28, 190 4.39, 230 43.4; predicted 1.58, 3.32, 6.52, 12.2. Sign correct in 6 of 8 (misses at n=110, where predicted R was 1.4-1.6, near 1). Predicted magnitude too small at n=230 by 3 to 4 times.
Walk / random start: MaxCut 0.28, 0.26, 0.34, 0.27; spin glass 0.36, 0.61, 0.81 (0.62-1.10), 0.75 (0.55-1.08).
Prediction intervals for p and T0: 16 of 16 contain the measured value, both problems.
