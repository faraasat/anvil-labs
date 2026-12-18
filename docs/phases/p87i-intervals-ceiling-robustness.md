# P87i: intervals for charged totals, 30-replicate ceiling test, counting-convention robustness, second master seed (free local CPU)

Registered 2026-12-18, before any run of (ii), (iii), (iv). Part (i) uses existing data only. No paid compute, no IQM. Append-only below "Results".

## Why
Independent review of the paper v107: one instance per length, charged totals without intervals, ceiling test with 10 replicates. These four steps answer what free CPU can answer. The text follows the data, including results that weaken a claim.

## (i) Charged totals with intervals (existing P87g raw runs, no new runs)
- Charged TTS of a run = TTS + seed cost of that run (random start has cost 0). Runs censored at the cap of 2e9 stay censored.
- Kaplan-Meier median of the charged TTS per arm and length, N = 40, 42, 44, 46; bootstrap over runs (2000 resamples, seed 20261219), arms resampled independently as in P87g.
- Ratio of the annealing-pool charged median to the random-start median with 95% interval. The charged comparison favors the pool at a length if the upper limit is below 1, favors the random start if the lower limit is above 1, otherwise no verdict.

## (ii) Ceiling test at 30 replicates
- Same generator as P87d: best of 1e5 annealing samples (b = 40N, T 2.0 to 0.2), streams SeedSequence([8787, N, rep]), N = 36, 38, 40, 42, 44, 46, 48, 50. Replicates 0 to 9 are recomputed and must equal the stored P87d values; replicates 10 to 29 are new.
- Report the share of replicates whose best sample is optimal with Wilson 95% intervals and the median gap. The statement "the ceiling ends near N = 40" stays only if the data support it; the text changes otherwise.
- Cost rule: measure the time for one replicate per length first; skip if the projection exceeds 8 core-hours.

## (iii) Counting convention
- Re-run P87g cells R and C-SA-DIV at N = 40, 42, 44 with the same streams (master 20261218). The MTS kernel returns both counters (primary: every candidate energy; secondary: initial population, offspring and accepted tabu moves). Check that the primary counter equals the stored P87g TTS for every run; report any mismatch.
- Report the Kaplan-Meier medians under the secondary counter, the pool/random ratio with interval, and the charged comparison with the seed cost left at 1e5 (40N + 1) (an upper bound on the cost in the secondary convention).

## (iv) Second master seed
- Master seed 20261219 (P87g used 20261218). Cells R and C-SA-DIV at N = 42 and 44, 100 runs each, cap 2e9, same MTS and pool construction. Same endpoints as P87g: KM medians, ratio with interval, charged comparison with interval.
- Cost estimate from P87g: about 5.6 core-hours. Stop and report partial results if wall time exceeds 4 hours.

## Reporting
Every outcome goes in the paper or Online Resource 1, including ones that contradict the earlier text. Raw per-run files go to ~/research-store/p87/p87i/ (hash in the manifest); summaries to results/p87i/.


## Results (appended 2026-12-18 after the runs)
- (i) Charged ratio (pool with seed cost over random start), 100-run study, 95% bootstrap interval: N=40 7.55 [3.59, 10.39]; N=42 0.74 [0.17, 1.93]; N=44 0.33 [0.20, 0.89]; N=46 10.92 [2.64, 16.46]. The pool is favored at N=44 only; N=42 has no verdict. File results/p87i/charged_intervals.json.
- (ii) Ceiling test, 30 replicates, replicates 0 to 9 identical to P87d: share optimal 28/30, 21/30, 8/30, 14/30, 9/30, 9/30, 3/30, 2/30 at N=36, 38, 40, 42, 44, 46, 48, 50. The 10-replicate value of 0 of 10 at N=48 and 50 was too low. Core time 1.2 core-hours. File results/p87i/ceiling30.json.
- (iii) Reruns of P87g cells (R, C-SA-DIV; N=40, 42, 44): primary counter equal to the stored TTS in 600 of 600 runs. Uncharged pool/random ratios under the secondary counter equal the primary ones (0.17, 0.06, 0.05). Secondary-convention charged ratio with the cost left in proposals: 288, 28, 12 (mixed conventions; no verdict).
- (iv) Second master seed 20261219, N=42 and 44, 100 runs per arm: uncharged ratio 0.03 [0.00, 0.34] at N=42 and 0.55 [0.07, 4.48] at N=44; charged 0.43 [0.18, 1.87] and 1.06 [0.41, 5.65]. Pooled over both master seeds (post hoc, 200 per arm): uncharged 0.03 [0.01, 0.26] and 0.21 [0.05, 0.67]; charged 0.49 [0.25, 1.17] and 0.56 [0.31, 1.26]. The N=44 speed-up of the first run (0.05) is not reproduced at that size; the charged verdict does not survive the second run. Reruns cost 10.3 core-hours of laptop CPU (wall 0.6 h plus a restart after the session was interrupted at 26 of 100 units; completed units were kept).
- Raw per-run file: ~/research-store/p87/p87i/rerun_raw.json (86 KB), also as data/p87i_rerun_runs.csv in the Zenodo folder.
