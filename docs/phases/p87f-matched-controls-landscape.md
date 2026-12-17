# P87f: matched seed-control table (N = 16 to 20), decision rule, landscape (N = 20 to 36)

Registered 2026-12-17, before any run. Append-only below "Results". Local CPU only; raw output goes to ~/research-store/p87/p87f/, the summary to results/p87f/.

## Prior-art note that triggers this registration
LAIF (Senge, arXiv:2612.01141, section 10.31.8, single-author preprint, read in the PDF text) already reports MTS seeded with the lowest of 1e5 uniform sequences at N = 27 to 37: base 1.274 [1.251, 1.290] against 1.375 for random starts, seeded runs slower than random starts at every N, 50 x 50 runs per N, children as counting unit. P87 therefore is not first on the uniform seed; its additions are the annealing and tabu seeds, the ceiling result, the N >= 40 tests and the device arm. P87 C-RAND gave 1.336 against R 1.401 (counting unit: evaluations; 30 x 100 runs; cap 2e8).

## Part 1: matched control table
Design follows the BloqSeed idea (quantum seed against gate-matched random-sign control, uniform, classical), at lengths where the full distribution is computable.
- N = 16, 18, 20. Arms, each as a distribution over sequences:
  1. uniform sampling (exact);
  2. ideal circuit: exp(-i theta B)|+>^N, theta = -0.002, exact Taylor series (as P87b Fig. 2b);
  3. random-sign circuit: same Pauli strings, independent random sign per term, same theta, 3 sign draws (N = 16, 18 only; N = 20 omitted for cost);
  4. simulated annealing, 40N proposals, T 2.0 to 0.2 (numba generator of scripts/p87/seeds.py), 20000 samples;
  5. diversity pool: from 20000 uniform candidates choose 100 by greedy max-min Hamming distance (start from a random candidate), 200 pools.
- Endpoints per arm: P1 = probability that one sample is an optimum; mean-energy gain g (standard deviations of E over all 2^N sequences); P100 = probability that 100 samples (for the diversity arm, the pool) contain an optimum, computed as 1 - (1 - P1)^100 for sampled arms and empirically for the pool. Enrichment r = P1 / P1(uniform).
- Validation first: at N = 6 the Pauli-term application must equal the dense matrix exponential to 1e-8, or the part stops.
- Rule: the circuit has a signal over its random-sign control at N if its P1 exceeds the mean control P1 by more than 3 standard deviations of the three control draws (3 draws is thin; reported as indicative).

## Part 2: decision rule
Derived by hand from the noisy-seed model of P87c: noisy distribution lambda p_ideal + (1 - lambda) uniform with lambda = exp(-c CZ). Seed per proposal-cost rule: per unit cost, quantum gives P1_q(lambda) / c_q optimum hits, classical gives P1_c / c_c; the quantum seed wins at matched cost iff c_q / c_c < P1_q / P1_c, with P1_q = P1_u (1 + lambda (r_ideal - 1)). Checked on existing data: Table 4 (N = 10 to 20) and Table 2 (device lambda from the retained fractions). No new data; the check is a table of the break-even cost ratio per N.

## Part 3: landscape
- N = 20, 24, 28, 32, 36. Draw 20000 annealing samples per N (b = 40N, T 2.0 to 0.2; 200000 for N = 32 and 36). Optimal sequences are collected from the samples that reach the known optimum, expanded by the 8 symmetries (reverse, complement, alternate complement).
- Endpoints: share of samples that are optimal; for non-optimal samples the Hamming distance to the nearest optimal image, its mean and median, and the mean energy gap. If no optimum is found at an N, that N is reported as such.
- Basin size means the share of annealing runs that end in an optimum; local-optimum networks are not built.

## Limits stated beforehand
Statevector sizes limit Part 1 to N <= 20; the random-sign arm stops at 18; theta is not the hardware angle; no hardware data here.

## Results

Run 2026-12-17: `experiments/p87f/run.py`, `experiments/p87f/part2_and_baseline.py`; summaries `results/p87f/summary.json`, `results/p87f/part2_baseline.json`; landscape arrays in ~/research-store/p87/p87f/. Validation passed: at N = 8 the Pauli-term exponential equals the exact exponential of the real form to 6e-17.

Part 1 (P1 = probability that one sample is optimal; g = mean-energy gain in sd; P100 = probability that 100 samples or the pool contain an optimum):
| N | arm | P1 | g | P100 |
|---|---|---|---|---|
| 16 | uniform | 0.00049 | 0 | 0.048 |
| 16 | ideal circuit | 0.00374 | 0.65 | 0.31 |
| 16 | random-sign circuit (3 draws) | 0.00090 (sd 0.00006) | -0.004 | n/a |
| 16 | annealing | 0.043 | 1.28 | 0.988 |
| 16 | diversity pool | n/a | -0.009 | 0.045 |
| 18 | uniform | 0.00006 | 0 | 0.006 |
| 18 | ideal circuit | 0.00078 | 0.66 | 0.075 |
| 18 | random-sign circuit | 0.00012 (sd 0.00006) | 0.056 | n/a |
| 18 | annealing | 0.0327 | 1.35 | 0.964 |
| 18 | diversity pool | n/a | 0.001 | 0.005 |
| 20 | uniform | 0.00001 | 0 | 0.0008 |
| 20 | ideal circuit | 0.00020 | 0.64 | 0.019 |
| 20 | annealing | 0.0015 | 1.39 | 0.139 |
| 20 | diversity pool | n/a | 0.001 | 0.000 |
- Signal rule: the ideal circuit exceeds the random-sign control at N = 16 (0.00374 against 0.00090, about 46 control sds) and N = 18 (0.00078 against 0.00012, about 11 sds; three draws, indicative). Annealing is 11.5, 42 and 7.5 times the ideal circuit's P1 at N = 16, 18, 20. The max-min Hamming pool of uniform candidates does no better than uniform sampling.
Part 2: break-even cost ratio (quantum cost per sample over annealing cost per sample) = P1_ideal / P1_SA = 0.087, 0.024, 0.131 at N = 16, 18, 20, i.e. 56, 17 and 105 annealing proposals per circuit sample; consistent with the 13 to 130 range of Table 4 of the paper (different annealing sample counts). With the device loss lambda = exp(-c CZ) of P87c the break-even is lambda-weighted and is zero for all N >= 10 on today's device. The rule: a quantum seed wins at matched cost iff c_q / c_c < P1_u (1 + lambda (r - 1)) / P1_c.
Part 3: share of annealing samples that are optimal 0.16% (N = 20), 0.08% (24), 0.035% (28), 0.0095% (32), 0.002% (36). Mean Hamming distance of the other samples to the nearest of the 8 symmetry images of an optimum: 6.8, 8.5, 10.2, 11.9, 13.6, against 7.0, 8.5, 10.3, 11.9, 13.8 for random sequences (simulation with 8 independent random images), and a correlation of the energy gap with the distance of -0.01 to 0.04. Annealing local minima are no closer to the optimum than random sequences, although their energies are far lower. The N = 36 estimate rests on 4 optimal samples (3 distinct optima).
Departures: random-sign arm stops at N = 18 (as registered); the random-baseline uses independent random images, an approximation to the 8 dependent symmetry images.
