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
