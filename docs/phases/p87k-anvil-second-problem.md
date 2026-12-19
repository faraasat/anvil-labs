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
