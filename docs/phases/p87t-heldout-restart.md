# P87t: held-out lengths for the restarted random start (registered 2026-12-25, before any run with master seed 20270031 at the registered cells)

**Why.** Four gaps of the restart study (P87r) can be closed with new runs. The cutoff of 1e7 was chosen and tested on the same lengths. No growth base was fitted to the restarted search. The reason given for the stall, loss of diversity in the population, was not tested. The annealing cost was never measured in accepted moves, the second counting convention.

**What was already seen.** All results of P87r and earlier. A post hoc reading of the 900 saved P87r runs (blocks treated as independent draws) gives predicted medians for cutoffs from 1e6 to 1e7 that stay within a factor of 2 at every length. No annealing, walk, random-start or restarted run was ever made at N = 39, 47 or 49. A smoke test used N = 27 and one capped run at N = 41 (run 0 of the spread arm, cap 2e6), and showed that annealing accepts about 1% of its proposals at N = 27.

**Design.** Code `experiments/p87t/heldout_runs.py` on the public code at commit 31e9095. Same search, counting and annealing. Optimal energies 99, 135 and 136 (Packebusch and Mertens 2016).
- N = 39, 47, 49, 100 runs per arm, cap 2e9: plain random start; restarted random start with cutoffs 3e6, 1e7 and 3e7 (separate random streams); self-avoiding walk (m = 4). 30 x 1e5 annealing samples (40N proposals) for p.
- N = 27 to 37, 100 runs per length: restarted random start, cutoff 1e7.
- N = 41, 42, 45, 46, 50 plain runs each to 1.01e8 evaluations: mean pairwise Hamming distance per site of the population at 1e3, 1e5, 1e6, 1e7, 3e7 and 1e8 evaluations.
- N = 40, 42, 44, 46: accepted moves of 4 x 5000 annealing samples. Measurement only, no prediction.

**Predictions.**
- H1: at N = 47 and 49 the restarted median (1e7) over the plain median has a 95% bootstrap interval below 1. If the plain median is beyond the cap, the interval of the lower bound (censored runs set to the cap) is used. No prediction at 39.
- H2: the price ln2*c/p of an annealing pool is above the restarted median (1e7) at all three lengths. If no optimum is seen in 3e6 samples, the price is a lower bound from p < 1e-6.
- H3: at N = 47 and 49 the medians for cutoffs 3e6 and 3e7 lie within a factor of 2 of the median for 1e7.
- H4: the walk's median is within a factor of 3 of the restarted median (1e7) at all three lengths.
- H5: the growth base of the restarted median over N = 27 to 37 has a 95% interval that contains 1.401, the base of the plain random start.
- H6: among runs at N = 41 and 45 that have not finished by 1e8 evaluations, the median spread at 1e8 is below 0.25, half the value of a random population.

Medians are Kaplan-Meier (lower empirical 0.5 quantile), intervals 10,000 bootstrap resamples over runs. Results are reported whichever way they fall. No length or cutoff is dropped.

**Regeneration of the N = 27 to 37 study.** The per-run arrays of the first study were not archived. `experiments/p87t/regenerate_n27_37.py` runs the original code with the original seeds and writes a CSV. Check: every per-replicate median, reached share and growth base in `results/p87/full/summary.json` must be reproduced exactly. Any mismatch is reported.
