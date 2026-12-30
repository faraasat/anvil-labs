# P87j-B: self-avoiding-walk classical baseline (registered 2026-12-19, before any SAW run)
Verdict: pending.
Question: does a stand-alone self-avoiding-walk search (Boskovic et al. style) reach the LABS optimum for fewer charged evaluations than random-start MTS at N=40, 42, 44? It anchors "what a seeder must beat".
Design: experiments/p87j/saw.py. Restart from a uniform random sequence every L = m*N steps; each step moves to the best neighbour not yet visited in the walk (Zobrist-hash visited set), random tie break. Counter: one count per neighbour energy, same as MTS. No seed cost.
Dev (choose m only): N=34, 36, 38; m in {1, 4, 16}; 30 runs each; cap 2e8; master 20270005; pick m by log10(median charged / share reaching optimum) averaged over the three lengths.
Held-out: chosen m; N=40, 42, 44; 100 runs; cap 2e9; master 20270006. Estimate per length: exponential-fit median (ln2 * total evaluations / hits), bootstrap 95% interval of the ratio SAW / random-start MTS (random-start rows from the F held-out run, results/p87j/heldout_summary.json source rows).
Reading rule: ratio interval entirely below 1 = SAW is a stronger classical bar than random start; entirely above 1 = weaker; else equal. Kill: not finished by 24 Dec, recorded as a second paper.

## Dev result and choice (2026-12-19)
30 runs per cell, all reached the optimum within 2e8. Fitness (lower better): m=1 6.459, m=4 6.291, m=16 6.337. Chosen m=4 (L=4N). Median evaluations at N=34/36/38 for m=4: 1.0e6, 1.6e6, 4.6e6 (random-start MTS: 3.4e6, 1.2e7, 4.4e6). Held-out run launched next with m=4.

## Held-out result (N=40, 42, 44; 100 runs, m=4, cap 2e9, master 20270006) - 2026-12-19
Verdict: SAW is a far stronger classical bar than random-start MTS. Summary: results/p87j/saw_summary.json (experiments/p87j/score_saw.py).
Median evaluations to the optimum (exponential fit), all 100 runs reached it: N=40 8.3e6, N=42 2.3e7, N=44 2.4e7. Random-start MTS: 1.7e8, 5.8e8, 8.7e8 (96, 78, 69 of 100 reached it). Ratio SAW/random start: 0.048 (0.031-0.077), 0.039 (0.027-0.059), 0.028 (0.019-0.040); all intervals far below 1.
Reading: the evolved seeder c58 (charged 1.6e8, 8.6e8, 5.9e8 with MTS) and every annealing pool cost 10-40x more than SAW alone. Counter caveat: SAW and MTS both count one per neighbour energy; the random-start rows come from the F held-out run (different seeds).

### Correction (same day): registered estimator
The 20-35x figure used exponential-fit medians. With KM medians (results/p87j/km_summary.json): SAW 8.7e6, 1.9e7, 2.4e7 evaluations (100 of 100 reach the optimum) against random-start MTS 2.2e7, 1.2e8, 4.7e8. Ratio SAW / random start: 0.40 (0.19 to 1.10) at N=40 (not resolved), 0.16 (0.065 to 0.74) at N=42 and 0.050 (0.024 to 0.10) at N=44. SAW is the stronger bar at N=42 and 44 and the gap widens with N; at N=40 it is not resolved.

## Extension 1: walk scaling N=27-50 (registered 2026-12-20, before any run)
Self-avoiding walk, m=4 as chosen, unrestricted, 100 runs per length at N=27 to 38, 40 to 46, 48, 50 (N=39, 47, 49 skipped: optimal energies not in the runner), cap 2e9, master 20270007. Output: Kaplan-Meier median per length and a fitted growth base (least squares of log median on N over the lengths with at least half the runs reaching the optimum), 95% bootstrap interval over runs then lengths. Compared with random-start MTS growth base 1.401 (N=27-37, results/p87/full). Kill: not done by 24 Dec.

## Extension 2: long-cap blind rerun (registered 2026-12-20, before any run)
The 384 blind runs (N=41, 43, 45; R and SADIV; master 20270003) that did not reach the optimum under 2e9 are rerun with identical seeds and cap 6e9; runs that reached it under 2e9 are unchanged by determinism. Scoring is the registered one on Kaplan-Meier medians of the charged total, now scoreable where more than half the runs reach the optimum under 6e9; otherwise reported as not reached. No change to the predictions. Kill: not done by 24 Dec.

### Extension 1 result (2026-12-20): walk scaling N=27-50 (2100 runs, master 20270007)
Summary: results/p87j/saw_scaling_summary.json (experiments/p87j/score_saw_scaling.py). KM medians (evaluations): N=27 2.9e5, 30 2.0e5, 33 1.7e6, 36 2.0e6, 37 4.4e6, 38 4.9e6, 40 7.5e6, 41 1.1e8, 42 2.1e7, 43 4.2e8 (96 of 100 reach the optimum), 44 2.5e7, 45 6.0e7, 46 1.6e7, 48 1.3e8, 50 7.1e7.
Growth base (least squares of ln median on N, two-stage bootstrap 95%): N=27-37 1.402 (1.366 to 1.439), the same as the random-start MTS base 1.401 over those lengths; N=27-50 1.380 (1.369 to 1.394); N=38-50 1.195 (1.174 to 1.233), but that range is dominated by instance difficulty: odd lengths 41, 43, 45 cost 5 to 20 times more than their even neighbours.
Reading: the walk is a constant factor cheaper than MTS at the lengths compared (1.2 to 2 times at N=34-37, 2.5 to 20 times at N=40-44) and does NOT show a better growth base over N=27-37. The earlier statement that the gap widens with N rests on three lengths of one instance each and must not be repeated as a scaling claim.

## Extension 3: walk restart-length check (registered 2026-12-20, before any run)
Question: does the m=4 choice (restart every m*N steps) matter? lssOrel's best restart is 8*(L+1)/2 steps, about 4N, but on the skew-symmetric space of dimension about N/2, so the match is only in steps.
Design: self-avoiding walk, m in {1, 2, 4, 8, 16}, N = 34, 36, 38, 40, 100 runs each (2000 runs), cap 2e9, master 20270008, same code as Extension 1 (experiments/p87j/saw.py). Estimator: Kaplan-Meier median of evaluations to the optimum, bootstrap 95% over runs.
Hypothesis H: m=4 is within a factor 1.5 of the best m at every N (the earlier results are not an artefact of the choice). Falsified if some m beats m=4 by more than 1.5 at two or more lengths with intervals excluding 1.5; then the walk bar is re-run at that m and the paper's walk/MTS ratios are restated.
Output: ~/research-store/p87/p87j/saw_m.csv, ${BUCKET:?set BUCKET to a gs:// bucket}/p87j_m/. Cost about $1 (e2-standard-8, under 2 h). Kill: not done by 24 Dec.

### Extension 3 result (2026-12-20): restart length m in {1,2,4,8,16}, N=34,36,38,40 (2000 runs, all reached the optimum)
Summary: results/p87j/saw_m_summary.json (experiments/p87j/score_saw_m.py). Ratio of KM median to m=4, 95% bootstrap: m=1 is worse at N=34 (2.13, 1.37 to 2.67) and not clearly different elsewhere; m=2, 8 are within 0.66 to 1.14 at all lengths; m=16 is 0.63 (0.45 to 0.87) at N=40 and 0.86 to 1.05 at the other three. H holds: no m beats m=4 by more than 1.5 with an interval excluding 1.5 at any length (the best case, m=16 at N=40, has m=4 about 1.6 times slower, interval 1.15 to 2.2). Intervals are about plus or minus 40%, so the check rules out a large effect only. VM p87j-m deleted; data ${BUCKET:?set BUCKET to a gs:// bucket}/p87j_m/ and ~/research-store/p87/p87j/saw_m.csv. Cost under $0.50.
