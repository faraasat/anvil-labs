# P87g: bootstrap time-to-solution study at N = 40 to 50 with diverse seed pools (Modal CPU)

Registered 2026-12-17, before any run. Replaces the weak design of P87e (10 replicates, populations of K copies of one sequence). Append-only below "Results".

## Question
With a seed pool that keeps diversity and 100 independent runs per cell, does classical seeding shorten the MTS stage at N = 40 to 50, and how do the growth bases compare?

## Design
- MTS as in P87 (K = 100, crossover 0.9, mutation 1/N, tabu as before); per-run budget cap 2e9 evaluations; a run reaching the cap is right-censored.
- N = 40, 42, 44, 46, 48, 50; optimal energies 108, 101, 122, 131, 140, 153 (Packebusch and Mertens 2016, Tables 1 and 2).
- Arms: R (K random sequences); C-SA-DIV (K lowest-energy distinct sequences out of 1e5 annealing samples, b = 40N, T 2.0 to 0.2); C-RAND-DIV (K lowest-energy distinct sequences out of 1e5 uniform samples). No arm puts K copies of one sequence in the population.
- 100 independent runs per arm and length; each seeded run generates its own pool (own seed stream), so the run is the replicate. Streams: SeedSequence([20261218, N, arm, run, role]).
- Evaluations counted as in P87. Seed cost (1e5 (40N + 1) for annealing, 1e5 for uniform) is reported separately and added in a charged version, which carries no verdict.

## Endpoints and rules
1. Kaplan-Meier survival of TTS per cell with right censoring at the cap; the median is the KM median, or a lower bound at the cap if survival at the cap exceeds 0.5. Bootstrap (runs; 2000 resamples) 95% intervals.
2. Growth base kappa per arm: least-squares slope of log KM-median on N over the lengths where the median is not censored (expected N = 40 to 46); lengths with a censored median are listed and excluded from the fit; kappa with bootstrap interval.
3. Seeded versus R: ratio of KM medians (seeded / R) with bootstrap interval, per length. Seed shortens the search at that length if the upper limit is below 1, slows it if the lower limit is above 1, otherwise no effect resolved.
4. Difference in kappa (seeded minus R) with bootstrap interval; reported as is.
5. Fixed budget view: share of runs finished under 1e8, 5e8 and 2e9 evaluations per arm and length.
6. Null results stay in the paper.

## Cost (estimated before launch)
- From P87e: mean wall 58 core-seconds per MTS run (heavily capped at N = 48 and 50), about 4 s for pool generation. 1800 runs gives about 31 core-hours, roughly 1.5 USD at about 0.047 USD per core-hour, plus memory. The authorised cap is 10 USD more (about 2.7 USD already spent); I stop at 600,000 core-seconds measured by the runner (about 7.9 USD) and report what finished.
- Ephemeral `modal run`, no deployed app, no secrets in the image or logs. Raw per-run results go to ~/research-store/p87/p87g/, a summary to results/p87g/.

## Departures to log
Cap 2e9 as in P87e (the registration of the arm set differs: no copies arm, diverse pools); only three arms.

## Results

Run 2026-12-17 on Modal CPU (ephemeral app, stopped; none deployed). 180 units, 100 runs per arm and length, all finished. First launch stopped at 70 units when this machine's disk filled; the second launch ran the 110 missing units and kept the finished ones. Cost: 107,931 core-seconds measured by the runner (30 core-hours; the aborted first launch's partly run containers are not counted), about 1.4 USD at 0.047 USD per core-hour plus memory (dashboard not read), so the running Modal total with P87e is about 4 USD. Wall time 1473 s (second launch). Raw per-run results: ~/research-store/p87/p87g/raw.json; summary: results/p87g/summary.json; analysis experiments/p87g/analyze.py.

KM median TTS (evaluations; "+" = censored at the cap, lower bound); share of runs finished under 5e8 in brackets:
| N | R | C-SA-DIV | C-RAND-DIV |
|---|---|---|---|
| 40 | 2.2e7 (83%) | 3.7e6 (89%) | 2.2e7 (90%) |
| 42 | 2.5e8 (54%) | 1.4e7 (66%) | 2.2e8 (53%) |
| 44 | 6.3e8 (46%) | 3.3e7 (65%) | 3.7e8 (52%) |
| 46 | 1.8e7 (66%) | 1.5e7 (74%) | 2.8e7 (68%) |
| 48 | >2e9 (14%) | >2e9 (21%) | >2e9 (12%) |
| 50 | >2e9 (32%) | >2e9 (34%) | >2e9 (34%) |
Ratios of KM medians (bootstrap 95% interval): C-SA-DIV / R = 0.17 [0.00, 0.51] at N=40, 0.06 [0.00, 0.66] at 42, 0.05 [0.01, 0.30] at 44, 0.84 [0.12, 1.83] at 46; C-RAND-DIV / R = 1.03, 0.87, 0.60, 1.50 with intervals containing 1 at every length. Rule 3: the annealing pool shortens the search at N = 40, 42 and 44 (upper limits 0.51, 0.66, 0.30), not resolved at 46; N = 48 and 50 are censored in every arm (median beyond the cap), no ratio is meaningful. The uniform pool shows no effect at any length.
Growth base (fit lengths 40 to 46 only, as registered): R 1.02 [0.86, 1.28], C-SA-DIV 1.29 [1.00, 10.3], C-RAND-DIV 1.06 [0.89, 1.27]; differences to R: +0.27 [-0.10, 9.35] and +0.04 [-0.25, 0.30]. These are not interpretable as growth rates: the R medians are not monotone in N (6.3e8 at N=44 against 1.8e7 at N=46), because each length has one instance whose difficulty varies; with four lengths the fit is unreliable and the bootstrap over runs does not cover instance variation.
Charged (descriptive, no verdict): adding the seed cost 1.6e8 to 1.8e8 evaluations to the annealing-pool median gives about 1.6e8, 1.8e8, 2.1e8 and 2.0e8 at N = 40 to 46, against R medians of 2.2e7, 2.5e8, 6.3e8 and 1.8e7: the annealing pool is cheaper in total only at N = 42 and 44.
Departures: none from the registered design. Single instance per length limits all conclusions.
