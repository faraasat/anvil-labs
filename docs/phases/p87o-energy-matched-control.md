# P87o-6: energy-matched classical control for the noiseless quantum seeds (registered 2026-12-21, before any run)
Question: is the seed produced by the circuit better than a classical seed whose energies are the same? Section 3.10 compares the circuit pool Q with the random start R only; the criterion does not separate "low energy" from "circuit structure".
Design (N = 27..32, 100 runs per arm, same cap 2e8 and the same MTS (K=100, pcomb 0.9) as P87n Part B):
- Q: existing runs (master 20270400, results/p87n partB_N.csv). R: existing random-start runs, same file.
- E (new): for run r take the 1000 circuit shots of run r (shots_N.npy), compute their energies, and draw 1000 classical sequences with exactly the same multiset of energies: for each energy value, a uniformly random member of the classical reservoir at that energy (reservoir = 2e6 uniform sequences plus 2e6 annealing samples with 40N proposals, T 2.0 to 0.2, per N). Pool = the 100 lowest-energy distinct sequences; charged 1000, as for Q. If a needed energy is missing from the reservoir, use the nearest available energy and count the event (reported).
- U (new, reference): 1000 uniform sequences, pool = the 100 lowest distinct; charged 1000. (Energy-unmatched classical control.)
- MTS seeds: SeedSequence([20270410, N, arm_index, run, 1]), arm_index E=2, U=3.
Estimates (registered): KM median of the charged total per arm and N; ratios Q/E, Q/U, E/R, U/R with 95% bootstrap intervals (2000 resamples); pooled log-ratio over N=27..32 (inverse-variance, fixed effect) for Q/E, with Cochran Q; share of pools holding an optimum for Q, E, U.
Endpoints: P1 pooled Q/E interval contains 1 (no evidence that circuit structure beats an energy-matched classical seed); P2 pooled Q/E upper bound < 1 would count as support for a circuit-specific effect; P3 E and Q have the same share of pools holding an optimum within binomial error (check that matching worked).
Not claimed: anything at N > 32, noisy hardware, or a different circuit depth.
Departures will be appended below.
