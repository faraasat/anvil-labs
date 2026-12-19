# P87j-F: language-model-evolved seed generator, frozen held-out test (registered 2026-12-18, before any run)

Question: can a seeder program found by a language-model search pay off after its cost, against the annealing pool?

## Design
- Programs: python function `seed(N, budget, rng)` returning K=100 sequences; every call runs inside a counter that charges one evaluation per candidate energy or flip proposal and hard-stops at `budget` (cost exact by construction). Adaptive number of samples is one evolvable component inside the program (no separate study).
- Fitness (DEVELOPMENT lengths N=24 to 32 only): charged cost per optimum, i.e. (seed cost + MTS evaluations to the optimum)/(share of runs reaching it), median over 20 runs per length, cap 2e8.
- Search: a small population of programs; each generation the model proposes edits to the best programs. Inference order: Kaggle model proxy first (stop near $6.9/day, spend reported), then Cloudflare Workers AI (own caller, at most 1,500 neurons/day, each call's estimate logged). No keys in the repo. Number of model calls and generations fixed at 40 calls (no more) before the first call; all candidates and fitness values are logged and reported, including failures.
- Freeze: ONE candidate, chosen by development fitness alone, hashed and committed before any run at N>=40.
- Held-out test: N=40, 42, 44, 100 independent runs per arm, master seed 20270002, arms: random start, annealing 40N seed, annealing pool, frozen candidate. Cap 2e9 evaluations. Estimate: Kaplan-Meier medians on charged totals (candidate and pool charged their exact seed cost), bootstrap 95% interval over runs.
- Success rule (fixed now): the candidate counts only if its charged-total median beats the annealing pool's with the bootstrap interval of the ratio (candidate/pool) entirely below 1 at the length considered; a win at one length is reported as such. Otherwise it is a null and goes in Online Resource 1 with one sentence in the main text.

## Compute
Development and held-out MTS runs on Colab CPU (experiments/p87j/p87_runner.py, one case per cell). Deadline 24 Dec; if not finished then, drop from the paper and record as a second paper in the HANDOFF.

## Prior-art status
See the report to the coordinating session; checked at abstract level for FunSearch, EoH, LLaMEA, LLM memetic operators, lssOrel (Boskovic et al. 2017), arXiv 2607.09688. No LABS or budgeted-seeder LLM-evolution work found.

## Amendment 1 (2026-12-19, before any model call)
Calibration of the baselines on the registered development lengths (N=24 to 32; experiments/p87j/f_eval.py) showed the random start costs about 1e5 to 1e6 evaluations there, below the 1e7 to 1e8 that any annealing seed costs, so no seeder can pay at those lengths and the search would only learn to imitate a random start. Development lengths are therefore changed to **N=34, 36, 38** (random start 3e6 to 1.2e7 evaluations, 75 to 95% reach the optimum within the 2e8 cap; 20 runs per length, master seed 20270004). Held-out lengths stay N=40, 42, 44 (master seed 20270002). Fitness = mean over development lengths of log10(median charged total / share reaching the optimum), runs that do not reach the optimum charged at seed cost + cap; seeder budget 2e8 evaluations; primitives rand, sa, energy, each evaluation or proposal charged 1. Candidates 0 to 2 are the random start, the 1e4-sample and the 1e5-sample annealing pool, scored with the same evaluator and not counted as model calls. Model: google/gemini-3.6-flash through the Kaggle proxy, at most 40 calls, fixed before the first call. Evaluator and search code: experiments/p87j/f_eval.py, f_search.py.

## Amendment 2 (2026-12-19, after 40 calls, before any further call)
The first 40 model calls returned code in only 4 cases (c01, c05, c14, c38): the model spent the 3,500-token output limit on reasoning and the reply was cut before the code (checked on a fresh call: 3,496 output tokens, 572 characters returned). The other 36 calls produced no program and no score, so they carry no information about program quality. Development scores so far: random start 6.753, annealing pool 1e4 7.233, annealing pool 1e5 8.158, c01 6.532, c05 6.678, c14 6.615, c38 6.599 (lower is better). Change: output limit 14,000 tokens and the cap of 40 now counts calls that returned a scored program (hard stop at 80 calls in all and at 6.9 USD proxy spend). Everything else, including selection by development fitness alone and the freeze before any run at N>=40, is unchanged. All calls, failed ones included, stay in dev_log.jsonl.

## Freeze (2026-12-19)
42 scored candidates (spend within cap). Best by development fitness alone: c58, sha256 5176f9c9...4017 (experiments/p87j/f_frozen_c58.py, .sha). Dev fitness 6.336 vs random start 6.753, pool 1e4 7.233, pool 1e5 8.158. Committed before any run at N>=40. Held-out test next: N=40, 42, 44, 100 runs per arm, master 20270002, cap 2e9.

## Held-out result (N=40, 42, 44; 100 runs per arm, master 20270002, cap 2e9) - 2026-12-19
Summary: results/p87j/heldout_summary.json (experiments/p87j/score_heldout.py; medians are exponential-fit with seed cost added, bootstrap 2000).
Frozen candidate c58 vs annealing pool (SADIV), charged-total ratio (95% interval): N=40 0.50 (0.30-0.78) win; N=42 1.52 (1.00-2.23) no win; N=44 0.63 (0.40-0.93) win. Registered rule met at N=40 and N=44, not at N=42.
c58 vs random start: 0.90 (0.50-1.55), 1.47 (0.93-2.37), 0.68 (0.42-1.07); no length where the interval is below 1. Reported as a win over the pool at two of three lengths, not over a random start.

### Correction (same day): registered estimator
The ratios above used exponential-fit medians, not the registered KM medians. With KM medians of charged totals (results/p87j/km_summary.json): c58 / annealing pool = 0.083 (0.067 to 0.23) at N=40 (rule met), 2.16 (0.64 to 5.3) at N=42 and 0.36 (0.10 to 1.58) at N=44 (rule NOT met). c58 / random start = 0.64 (0.31 to 2.6), 3.2 (0.73 to 21) and 0.34 (0.10 to 1.1). So the frozen candidate meets the registered rule at one length of three and shows no gain over the random start. The earlier claim of wins at N=40 and 44 is withdrawn.
