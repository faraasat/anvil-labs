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
