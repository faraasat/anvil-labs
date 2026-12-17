# P87e: seeded MTS time-to-solution at N = 40 to 50 (Modal CPU)

Registered 2026-12-17, before any run. Append-only below "Results".

## Question
Once annealing seeds stop being optimal (P87d: from about N = 40), does a classical seed shorten the MTS stage, and how does the growth base of the TTS compare across arms? This is the classical half of a QE-MTS comparison at the lengths where the published quantum arm sits. No quantum arm is run.

## Design
- Search: the P87 MTS exactly (`scripts/p87/mts.py`, K = 100, crossover 0.9, mutation 1/N, tabu as in P87), one change: the per-run cap is raised from 2e8 to 2e9 evaluations because TTS exceeds 2e8 at these lengths. A run reaching the cap is right-censored at the cap and counted.
- Lengths N = 40, 42, 44, 46, 48, 50. Exact optimal energies (Packebusch and Mertens 2016, arXiv:1512.02475 Tables 1-2, each checked against the printed merit factor): 108, 101, 122, 131, 140, 153.
- Arms: R (random initial population), C-SA-40N (K copies of the best of 1e5 annealing samples, b = 40N, T 2.0 to 0.2, as in P87), C-RAND (K copies of the best of 1e5 uniform samples).
- Replicates: 10 per arm and length (distinct initial pools or seed generations); 20 MTS runs per replicate. Streams: SeedSequence keyed on (master 20261217, N, arm, replicate, run, role); sharding changes no number.
- TTS counts evaluations as in P87 (one per full-sequence energy of a candidate, including tabu neighbours). Seed cost is reported separately and added in a "charged" column (descriptive only).

## Endpoints and decision rules
1. Per arm and length, the per-replicate median TTS, then the median over replicates, with a bootstrap (replicates, then runs; 2000 resamples) 95% interval.
2. Growth base kappa per arm: exp of the least-squares slope of log median TTS on N over N = 40 to 50, bootstrap interval as above. If more than half the runs of an arm are censored at a length, that arm's kappa is a lower bound and is labelled so.
3. Seeded versus R: ratio of median TTS (seeded / R) per length with its bootstrap interval. The seed shortens the search at that length if the upper limit of the interval is below 1. Uncharged and charged versions both reported; only the uncharged one carries a verdict.
4. Difference in kappa (seeded minus R) with bootstrap interval; "different" only if the interval excludes 0 and neither arm is censored.
5. Null results are reported as they are. No arm, length or fit is added after the data.

## Compute and cost (estimated before launch)
- Measured speed 3.7e7 evaluations per second per core. Expected mean TTS for R: about 1.5e8 (N = 40) rising to the cap-limited 1.5e9 (N = 50) per run.
- 180 units (6 lengths x 3 arms x 10 replicates), each one core, each at most 20 runs. Estimated 20 core-hours, about 1.2 USD at Modal CPU rates (about 0.047 USD per core-hour plus memory). Hard stop: total below 10 USD; I stop the app when estimated core-seconds reach 600,000 (about 8 USD), and report what finished.
- Ephemeral `modal run`; no deployed app; no secrets in the image or logs.

## Departures to log
Cap 2e9 instead of 2e8; 10 replicates and 20 runs instead of 30 and 100; three arms instead of seven; N step of two.

## Results

Run 2026-12-17 on Modal CPU (ephemeral app, stopped; no deployed app remains). 180 units finished (6 lengths x 3 arms x 10 replicates x 20 runs), results in `results/p87e/raw.json` and `summary.json`, analysis `experiments/p87e/analyze.py`. The first launch was stopped after 120 units; the second launch ran only the 60 missing units and kept the finished ones.

Cost: 208,481 core-seconds measured by the runner (57.9 core-hours; preempted and restarted containers are not counted) at about 0.047 USD per core-hour, so about 2.7 USD plus memory; the Modal dashboard was not read, so the figure is an estimate, below the 10 USD cap. Wall time: 1710 s for the first launch's recorded part and 3834 s for the second.

Medians of per-replicate median TTS, evaluations (bootstrap 95% interval), share of runs censored at 2e9:
- R: N=40 1.75e7 (4%); 42 3.2e8 (35%); 44 9.0e8 (34%); 46 2.6e7 (14%); 48 2.0e9 (76%); 50 2.0e9 (58%).
- C-SA-40N: 1.2e8 (7%); 1.1e9 (39%); 1.5e9 (33%); 1.1e9 (34%); 2.0e9 (83%); 2.0e9 (71%). Share of replicates whose seed is optimal: 0.3, 0.4, 0.1, 0.4, 0.1, 0.1.
- C-RAND: 3.0e7 (3%); 4.2e8 (34%); 2.6e8 (30%); 3.9e7 (16%); 2.0e9 (79%); 2.0e9 (57%).
- kappa over N=40-50: R 1.442 [1.318, 1.523]; C-RAND 1.407 [1.235, 1.511]; C-SA-40N 1.251 [0.882, 4.738]. All three are lower bounds (more than half the runs censored at N=48 and 50). Differences to R: C-RAND -0.035 [-0.223, 0.129]; C-SA-40N -0.191 [-0.540, 3.325].
- Rule 3 (seed shortens the search if the upper limit of the seeded/R ratio is below 1): never met. Ratios C-SA-40N/R: 6.8, 3.4, 1.6, 43, 1.0, 1.0 with intervals that all contain 1 or exceed it; C-RAND/R: 1.7, 1.3, 0.29, 1.5, 1.0, 1.0, intervals contain 1.
- Verdict: no seed effect resolved at any length; kappa differences not distinguishable from 0. Result is null and inconclusive: the TTS is heavy-tailed (for R, per-replicate medians at one length differ by a factor of 3.6 at N=40, 15 at N=44 and 8 at N=46), 10 replicates are too few, and the non-monotone medians (R at N=44 versus 46) show it.

Departures: none from the registered design beyond those listed above. One observation outside the registered rules, not tested: the annealing seed fills the population with K copies of one sequence, and when that sequence is not optimal the search starts without diversity; ratios above 1 at N=40 to 46 are consistent with that but their intervals include 1.
