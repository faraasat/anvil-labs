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
