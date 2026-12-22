# P87r: the random start with restarts (registered 2026-12-22, before any run with master seed 20270022)

**Why.** A post hoc look at the saved random-start runs showed that assumption B (exponential run time) fails on LABS for N >= 40: early successes are too common and later ones too rare (N=41: 28 of 100 runs by 1e8 evaluations, 31 by 1e9). It holds on maximum cut and the spin glass. If so, restarting the search from a new random pool should shorten it at no seed cost, and the bar a seeder must clear is lower than T0.

**What was already seen.** The cutoff tau = 1e7 was chosen by looking at the saved random-start runs at N=40 to 50 (cost flat within about a factor of 1.5 for tau between 5e6 and 2e7 where it can be estimated). The saved runs predict restarted medians of about 1.5e7, 4.3e7, 3.1e7, 4.3e7, 5.4e7 and 1.7e7 at N=40, 41, 42, 44, 45 and 46. They give no estimate at 43 (0 successes in 100 by 1e7) and a poor one at 48 and 50.

**Design.** Same MTS and counting. New random pool and new search seed every tau = 1e7 evaluations; all blocks are charged. N = 40, 41, 42, 43, 44, 45, 46, 48, 50; 100 runs each; total cap 2e9; master seed 20270022; code experiments/p87r/restart_runs.py. No length is dropped and tau is not changed after seeing the result.

**Predictions.**
- H1: at N = 41, 42, 44 and 45 the ratio of the restarted median to the plain random-start median (saved runs; long cap at 41 and 45) has a 95% bootstrap interval below 1.
- H2: the price ln2*c/p of the annealing pool (saved p) is above the restarted median at every length, that is R_restart > 1.
- H3: the restarted median lies within a factor of 3 of the blind forecast of T0 at N = 41 (8.5e7), 43 (8.8e7) and 45 (9.2e7). A miss at 43 is expected from the saved runs.
- H4: the self-avoiding walk's median (saved scaling runs) is within a factor of 3 of the restarted median at every length, so most of the walk's lead over the plain random start is a lead over a search that stalls.

Medians are Kaplan-Meier; intervals are 10,000 bootstrap resamples over runs. Results are reported whichever way they fall.

## Outcome (2026-12-22, all 900 runs finished, all reached the optimum)

- H1 held: restarted median 8 to 91 times lower at N = 41, 42, 44, 45; all four intervals below 1.
- H2 held as a point estimate everywhere (pool price 1.9 to 24 times the restarted median); at N = 43 the interval includes 1 (0.89 to 4.7).
- H3: 0.70 and 0.57 times the blind forecast at N = 41 and 45; 3.5 times at N = 43, the expected miss.
- H4 held: walk median 0.53 to 1.8 times the restarted median.

Data and scores: `results/p87r/`. Scripts: `experiments/p87r/`. Medians use the lower empirical 0.5 quantile, as in the paper.
