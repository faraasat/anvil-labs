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
