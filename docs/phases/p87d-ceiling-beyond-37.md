# P87d: where does the classical-seed ceiling end? (N = 36 to 50)

Registered 2026-12-17, before any run. Append-only below the line "Results".

## Question
In P87 the best of 1e5 simulated-annealing samples (C-SA-40N) was already optimal in 83-100% of replicates at N = 27-37, so no scaling comparison was possible. At which N does that stop being true?

## Design
- Same generator and frozen temperatures as P87 (`scripts/p87/seeds.py`, `sa_batch`, b = 40N, T0 = 2.0, T1 = 0.2), 1e5 samples per replicate, best energy kept.
- N = 36, 38, 40, 42, 44, 46, 48, 50; 10 replicates per N; streams from SeedSequence keyed on (P87d, N, replicate).
- Exact optimal energies (Packebusch and Mertens 2016, Tables 1-2, arXiv:1512.02475; each E checked against the printed merit factor F = N^2/(2E)): 36:82, 38:87, 40:108, 42:101, 44:122, 46:131, 48:140, 50:153.
- Endpoints per N: share of replicates whose best sample is optimal; median gap (best energy minus optimum).
- N = 36 is a check: P87 gave 0.83 over 30 replicates; 10 replicates should lie within a binomial 95% band [0.52, 0.98] or the pipeline is suspect.

## Decision rules
- Ceiling lifted at N if the share is below 0.5 (the P87 registered rule). Report the smallest such N, or "not reached by N = 50".
- Share is reported with a Wilson 95% interval; with 10 replicates an interval is wide and no trend claim is made beyond the sign of the crossing.

## Scope and limits (stated beforehand)
- This does not run MTS and gives no time-to-solution, no kappa. It only says whether a seed-versus-random scaling test becomes possible at all.
- One annealing budget and untuned temperatures; a stronger classical seed (tabu, longer annealing) may keep the ceiling longer. C-TABU is not run here.
- Compute: CPU only, about 25 core-minutes.

## Results

Run 2026-12-17, `experiments/p87d/run.py`, 4 processes on a laptop CPU, results in `results/p87d/ceiling.json`.

| N | optimum E | share optimal (of 10) | Wilson 95% | median gap |
|---|---|---|---|---|
| 36 | 82 | 9/10 | [0.60, 0.98] | 0 |
| 38 | 87 | 7/10 | [0.40, 0.89] | 0 |
| 40 | 108 | 3/10 | [0.11, 0.60] | 8 |
| 42 | 101 | 4/10 | [0.17, 0.69] | 20 |
| 44 | 122 | 2/10 | [0.06, 0.51] | 6 |
| 46 | 131 | 2/10 | [0.06, 0.51] | 8 |
| 48 | 140 | 0/10 | [-0.00, 0.28] | 26 |
| 50 | 153 | 0/10 | [-0.00, 0.28] | 28 |

- N = 36 check: 9/10 against 0.83 over 30 replicates in P87; inside the registered band.
- Registered rule (share < 0.5): met first at N = 40 (3/10). Not monotone: N = 38 is 7/10 and N = 42 is 4/10, 44 and 46 are 2/10, and N = 48 and 50 are 0/10. With 10 replicates the intervals overlap between neighbours, so the claim is only that the ceiling is gone from about N = 40 on, and that annealing at this budget stops finding the optimum by N = 48.
- No departures from the registration. Nothing about time-to-solution was measured; the seeded-MTS scaling test at N = 40 to 50 was not run (it needs MTS runs at the published scale, beyond this session).
