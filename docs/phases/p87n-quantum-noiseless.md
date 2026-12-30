# P87n: exact noiseless quantum-seed test at N=27 to 32 (registered 2026-12-20, before any run at N>=22)

Why. The registered quantum arm of P87 never ran: the device range (N<=12) is below the lengths of the published claim (N=27 to 37). This registration tests, in exact noiseless simulation, whether the QE-MTS l=1 sampling circuit could clear the ANVIL bar at N=27 to 32 (exact state vector fits in memory up to N=32; N=33 to 37 are not run). It is an upper bound for any device: no noise, no shot cost beyond scoring.

Circuit. |+>^N then one first-order Lie-Trotter step of exp(-i theta B), term order of experiments/p87b/common.py eq7_terms (same as the hardware runs). Every term is a Y on one qubit times Z on the others, so the state stays real; terms on the same qubit set are applied together in one pass (exact, same order). Code: experiments/p87n/qsim.py, checked before any dev run against a dense sequential product of the same terms at N=6, 8, 10 (max amplitude difference 0.0 at all three). Correction made before any dev run: the qiskit-synthesized hardware circuit applies the terms in a different order (max amplitude difference 0.013 at N=6, theta=-0.005), so the simulated circuit is the sequential-order Trotter step as registered here, not the hardware circuit; at N=20, theta=-0.002 the enrichment is 24.5 here against 25.7 from the qiskit circuit in P87c.

Angle rule (dev/test separation). theta is chosen once on development lengths N=22, 24, 26 from {-0.0005, -0.001, -0.002, -0.005} by the largest geometric mean over those lengths of the enrichment r = p_q / p_U (p_q the exact probability mass on optimal sequences, p_U = n_opt/2^N). The chosen theta* is used unchanged at N=27 to 32. No other angle is run at the test lengths.

Part A (exact, no sampling). At each N=27..32: p_q, r, mean energy gain g = (mean_U - mean_q)/sd_U. ANVIL with scoring charged at c=1 evaluation per shot (the most generous charge; c=N also reported): the pool of S=ceil(ln2/p_q) shots beats the random start only if ln2*c/p_q + c + K < T0 (Proposition 1). T0 is the random-start Kaplan-Meier median from Part B. Annealing pool for comparison: p and c from results/p87j/bar_summary.json.
H_A (fixed now): the noiseless quantum pool fails the bar (ln2/p_q >= T0) at every N=27 to 32 even with c=1. Falsified at any N where ln2/p_q + 1 + 100 < T0.

Part B (seeded search, N=27 to 30 only, where one pass of sampling is cheap). 100 independent sets of 1000 shots drawn from the exact distribution; pool = the 100 lowest-energy distinct shots (BloqSeed style, distinct not cloned); MTS as in P87 (K=100, pcomb 0.9, cap 2e8); charged total = 1000 (c=1) + MTS evaluations. Random-start arm: same code, same cap, 100 runs, other master seed. Endpoint: ratio of Kaplan-Meier medians of the charged total, Q / R, 95% bootstrap over runs; runs censored at the cap stay censored. Prediction from ANVIL: where p_q*1000 << 1 the pool holds no optimum, and with Assumption A the ratio is >= 1 (the seed cost is only added). H_B: the ratio's interval lies above 1 at every N=27..30 (if some pool holds an optimum in more than half the runs, the ratio is reported as it is).

Honest limits fixed now: noiseless upper bound, one circuit family, one Trotter step, my reconstruction of Eq. 7 (not the authors' code), one theta*, N<=32; no statement about N>=33, about hardware, or about other circuits. Kill: not done by 24 Dec.

Compute: one e2-highmem-16 VM (128 GB), about 4 to 6 hours, about $5; data to ${BUCKET:?set BUCKET to a gs:// bucket}/p87n/ and ~/research-store/p87/p87n/.

## Log (append only)
- 2026-12-20 code validated (qsim.py exact vs dense sequential at N=6, 8, 10); VM p87n-q (e2-highmem-16) created; pipeline started after this entry.
- 2026-12-20 dev grid done; theta* = -0.002 (rule applied by choose_theta.py); test N=27.. started

## Result (2026-12-20)
- theta* = -0.002 (dev geometric-mean r: -0.002 52.3, -0.005 22.9, -0.001 15.2, -0.0005 4.9). Part A at N=27..32 exact; Part B at N=27..30 (100 runs per arm, all 200 runs per N reached the optimum). Scoring: experiments/p87n/score.py -> results/p87n/summary.json. Raw per-run CSVs: results/p87/runs/p87n.tar.gz.
- p_q 3.87e-6 (N=27) to 7.27e-7 (N=32), 130-390x uniform. Price ln2/p_q+101 / T0 at c=1: 0.45, 0.80, 0.81, 1.10, 1.19*, 0.98* (*T0 extrapolated, base 1.401). At c=N: 12-37x T0.
- H_A (pool fails the bar at every N): falsified at N=27, 28, 29 (c=1). H_B (Q/R interval above 1): not supported; Q/R = 0.66 (0.45-1.16), 1.12 (0.68-1.63), 0.68 (0.49-1.06), 1.10 (0.79-1.75). Pool held an optimum in 0-1 of 100 runs.
- Extension (2026-12-21): seeded search at N=31, 32 run on VM p87n-q2 (e2-highmem-16, us-east1-b, deleted after retrieval; about 3 h), same code, cap and master seed 20270400, not separately registered. Measured T0 3.0e5 (N=31) and 7.5e5 (N=32); ratios Q/R 0.78 (0.56-1.42) and 0.91 (0.54-1.33). Price/T0 at c=1: 1.10, 2.76, 1.28 at N=30-32 (bar missed), 0.45-0.81 at N=27-29 (cleared). Script: experiments/p87n/pipeline_n31_32.sh. Not run: N=33-37. VM p87n-q deleted after retrieval (run time about 3.6 h, e2-highmem-16).
