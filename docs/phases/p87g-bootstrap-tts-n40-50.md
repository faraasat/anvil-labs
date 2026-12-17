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
