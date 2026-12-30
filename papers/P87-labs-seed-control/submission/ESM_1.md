# Online Resource 1: Supplementary methods and results

**Article:** ANVIL: when do quantum, machine-learned and annealed seeds pay? Seed cost and restarted baselines for low-autocorrelation binary sequences

**Journal:** Quantum Machine Intelligence

**Author:** Farasat Ali

**Affiliation:** Independent researcher, Karachi, Pakistan

**Corresponding author:** Farasat Ali, farasataliazeemi1@gmail.com

This file holds the registration history, the full list of arms and checks, the pilot, the quantum-circuit and hardware work, the matched controls, the landscape analysis, the learned-seed arm, and the departures from the registrations. Section and table numbers with the prefix S refer to this file. Numbers without a prefix, and author-year citations, refer to the main article and its reference list. Arm and check names are the labels used in the registrations. Nothing reported in the project has been left out of this file or the article.

## S1 Registration and audit history

### S1.1 Registration and workflow

The first protocol was written and committed to the project repository before any code or run (`docs/phases/p87-labs-seed-control.md`, registered 8 November 2026). It was revised three times after audit passes, before any data, and received one further entry of implementation facts before the dry-run data. The file fixes the arms, thresholds, gates, kill rules and a compute ladder. From the first dry-run gate result onward the registered sections were locked, and results were appended afterwards.

A correction block, written after the audit of the results, amends the results section only. It changes no gate outcome or kill-rule verdict, but it is more than rewording: one correction changed a count (the number of lengths, out of 11, at which the descriptive cost flag is true for C-SA-4N, from 8 to 9) and another added an arm to the list of censored arms. A dry run (five replicates at $N\in\{20,24,27,30\}$, with $N=33$ added for timing) preceded the full run.

Later studies were registered in separate files before their runs: P87b (quantum arm on a device), P87c (noise and a weakened search), P87d (ceiling beyond $N=37$), P87e (pilot at $N=40$ to 50), P87f (matched controls and landscape), P87g (100-run study with pools) and P87h (learned seed). Each is in `docs/phases/` and carries its registration, its departures and its results.

### S1.2 Findings of the audit pass

A separate audit pass (`docs/research/audit-p87-results-2026-11-08.md`) checked 38 claims of the first results, verified 28, found 10 failures and left 7 further claims unchecked. The findings that remain open are these.

1. **Censored arms.** The arms R (4 cells), C-RAND (4) and C-SA-4N (3) have more than two cells in which fewer than 98% of runs reached the optimum, so their growth bases are lower bounds; the shares reaching the optimum for R at $N=34$ to $37$ were 0.971, 0.878, 0.928 and 0.862. C-SA-40N (2), C-SA-400N (2) and C-DIV (1) have two or fewer failing cells; exactly two is a case the registration did not define, and we treated it as not censored. C-SA-4N was omitted from the first version of the results and was added in the correction block.
2. **Missing power simulation.** The registration required `sim_power.py` to be written and its output logged before the full run. The file does not exist and nothing was logged; only an analytic standard error was recorded.
3. **Evaluator committed after the data.** The script that produced every gate number (`full_eval.py`) was first committed after the run. Confidence in it rests on the audit's recomputation of the gate values from the summary, not on a pre-data commit.
4. **No raw-array hash.** The full-run summary carries no hash of the raw arrays, and the determinism check was executed only in the dry run. Reproducibility of the full run rests on the stream design. Raw arrays are not in the repository, so the bootstrap intervals cannot be re-derived from it; the audit could not recompute them either.
5. **Narrow optimum-table check.** On the final data, the check inspects only the minimum energies seen by the seed generators, not those visited inside the MTS. One flag is hard-coded. Our own exact search covers $N=20$, $24$, $27$ and $28$ only, and the optima for $N=29$ to $37$ rest on the published table of Packebusch and Mertens (2016).
6. **Missing tables.** The cost-excluded and charged crossover lengths with their undefined share, and the wall-clock TTS tables, are not produced. "No crossover claimed" therefore means not computed.
7. **Compute accounting.** The full run used 95.1 core-hours against a dry-run projection of 18.4 core-hours (a factor of 5.2). The projection took the median TTS of annealing-seeded arms to be 1 for all budgets and so counted no MTS time for them; the three annealing arms in fact used about 28.2 core-hours of MTS time because the replicates with non-optimal seeds ran to the cap. R alone used 15.8 core-hours against 1.9 projected. The evaluation rate per core was lower with several processes than with one: the dry run measured $2.42\times10^{7}$ evaluations per second on one process and $1.45\times10^{7}$ per core on four, against the $2.42\times10^{7}$ used for the projection. The break-even error on the registered ladder was a factor of 6.0, so a slightly larger error would have changed the registered entry. No cap was breached (95.1 of 110 core-hours; the owner approved the run on the lower estimate).
8. **Sign convention and tie-breaks.** The first report printed the G-NEG(a) difference with the opposite sign to the registration (corrected in Section S2.3); the annealing temperatures for the larger budgets were not tuned.
9. **Instrument limits.** One instance per $N$ exists, intervals reflect run and replicate variance only, and the evaluation count is our convention, not the paper's. The relation of our count to the published TTS is unknown.

None of these changes a gate or kill-rule outcome computed from `summary.json`.

## S2 Arms, gates and kill rules

### S2.1 Arms

The random-initialization arm (R) is the classical baseline. In every seeded arm of the first study the population is $K$ copies of the lowest-energy sequence among $10^5$ generated samples. The arms differ in the generator:

- C-SA-$b$: simulated annealing (SA) with a single-flip budget $b\in\{4N,40N,400N\}$ per sample, giving C-SA-4N, C-SA-40N and C-SA-400N. The primary arm is C-SA-40N, fixed before the data.
- C-TABU: short tabu walks from random starts.
- C-RAND: uniform random sequences.
- C-DIV: an exploratory variant with $K$ distinct annealing samples.

The annealing temperatures for each budget were frozen before the full run. Two instrument controls were part of the design: a second independent random-initialization stream (R2) and a single random seed copied $K$ times, both at $N=27$ to $31$. The seed cost is the exact number of proposals or evaluations the generator uses, $10^5(b+1)$ for annealing. It is not a matched-compute comparison with any quantum seed, and none is claimed. The arms of the later studies are C-SA-DIV and C-RAND-DIV (Section S3.4 and main text), and L-DIV and L-1M (Section S6).

### S2.2 Gates and kill rules

The registration defines gates that decide whether a result may be claimed at all.

- **G-REP(a):** $\kappa(\mathrm{R})$ on $N=27$ to $37$ must lie in $[1.29, 1.45]$, a tolerance we chose around the published 1.37. This is the baseline check of the main text.
- **G-REP(b):** the optimum must be reached in at least 98% of runs per cell. Failing cells are kept and flagged, and an arm with more than two failing cells is reported as a lower bound with no verdict.
- **G-REP(c):** the optimum table must match exact search.
- **G-NEG:** the interval for the difference between R and an independent R2 stream must contain 0; the single-seed arm must not be entirely faster than R; and the worst of $10^5$ annealing samples must not be more than twice as fast.
- **G-POS:** a planted near-optimal seed must be at least ten times faster than R.
- **G-DET:** raw arrays must be byte-identical for runs in different process orders.
- **G-CEIL:** for each seeded arm, any length at which at least half the replicates already start from the optimum is dropped. An arm with fewer than seven remaining lengths is descriptive only (kill rule K3). This is the ceiling rule of the main text.

The quantum arm had its own checks, G-Q(a) to (e).

### S2.3 Gate results

The classical gates passed except one cell group, and the quantum gate G-Q failed. In the dry run, G-REP(b) and (c), G-POS, G-NEG(c) and G-DET passed. The planted seed was faster than R by a factor of 1754 at $N=27$ and 113 at $N=30$ (threshold 10); the pooled log ratio for G-NEG(c) was 0.225 with 95% interval $[-0.004, 0.362]$; the hashes were byte-identical for one process and four shuffled processes. The dry-run sanity fit gave $\kappa=1.257$ and raised no flag.

G-Q failed on item (d). The median best-of-$10^5$ seed energy at $N=20$ was 26 for the reconstructed DCQO seed and 26 for uniform sampling, which is the optimum, so the registered "below" condition could not hold. The other quantum checks passed (term counts 2280 at $N=20$ and 5200 at $N=26$; KS test $p=1.0$). By the registered rule Tier B was not run and H2 is untested. This is a gate failure and not a null result, and no re-tuning was done.

On the full data (330 units), G-REP(a), G-REP(c) and the negative controls passed. G-REP(b) failed in 16 of 87 cells, all at $N\ge34$. For G-NEG(a) the difference of the second stream minus R (the registered sign) was $+0.008$ with 95% interval $[-0.037, 0.041]$ over $N=27$ to $31$. Here $\kappa(\mathrm{R})=0.923$ and $\kappa(\mathrm{R2})=0.931$ (fits over $N=27$ to 31 only, where the median is highest at $N=27$, so they are not comparable with the G-REP(a) base of 1.401 over $N=27$ to 37), and a half-width of 0.039 serves as the realized noise floor. For G-NEG(b) the single-seed arm had $\kappa=0.916$ and a difference to R of $-0.008$, 95% interval $[-0.059, 0.030]$, not entirely below 0. No repeat was needed.

## S3 Classical results in detail

### S3.1 Baseline

The smallest 0.50 quantile in Table S40 is 213892 at $N=28$; the ceiling gate reads a different field of the summary (`R_median_TTS_by_N`), whose minimum is 212675. Both are far above the gate's threshold of $10^{3}$ evaluations.

### S3.2 Seeds at the ceiling

For the primary arm (C-SA-40N, $b=40N$) the best of $10^5$ samples was the exact optimum in all 30 replicates for $N=27$ to $34$, and in 97%, 83% and 93% of replicates at $N=35$, 36 and 37. The same share was at least 63% for C-SA-4N, 90% for C-SA-400N and 70% for C-DIV, and the tabu-walk arm (C-TABU) reached the optimum in 100% of replicates at every $N$. By the registered ceiling rule every cell of these arms is a ceiling cell, no arm has seven non-ceiling lengths, kill rule K3 fires and H1 is descriptive only. No SUPPORTED, NULL or INCONCLUSIVE label is given, and no growth base or difference to R is fitted for any annealing or tabu arm.

The annealing temperatures for the 40N and 400N budgets came from a development grid in which most settings already reached the optimum at $N=24$, so those two choices were list-order tie-breaks and not tuned. Only one seeded arm is not at the ceiling: C-RAND, the best of $10^5$ uniform samples (seed energies about 73 at $N=27$ to 178 at $N=37$; the seed was optimal in 0 to 3% of replicates). Its growth base is $\kappa=1.336$ and the difference to R is $-0.065$, 95% interval $[-0.094, -0.042]$. Both arms are censored lower bounds, so this is a companion result with no verdict.

**Table S1.** Random-initialization median TTS (evaluations, 0.50 quantile over 30 replicates), share of replicates whose C-SA-40N seed is the exact optimum, annealing seed cost in $10^{8}$ evaluations (weight 1) and the descriptive $D=\log(\text{charged C-SA-40N median TTS}/\text{R median TTS})$. Values are read from `summary.json`; R is censored at $N\ge34$.

| $N$ | R median TTS | C-SA-40N optimal seed (%) | seed cost ($10^8$) | $D$ |
|---|---|---|---|---|
| 27 | 391908 | 100 | 1.081 | 5.62 |
| 28 | 213892 | 100 | 1.121 | 6.26 |
| 29 | 310593 | 100 | 1.161 | 5.92 |
| 30 | 229154 | 100 | 1.201 | 6.26 |
| 31 | 254035 | 100 | 1.241 | 6.19 |
| 32 | 744883 | 100 | 1.281 | 5.15 |
| 33 | 1789817 | 100 | 1.321 | 4.30 |
| 34 | 2175371 | 100 | 1.361 | 4.14 |
| 35 | 3225575 | 97 | 1.401 | 3.77 |
| 36 | 3166986 | 83 | 1.441 | 3.82 |
| 37 | 5096486 | 93 | 1.481 | 3.37 |

### S3.3 Seed cost

The annealing seed costs more than half of the random-start median TTS at every length. Before any data, the charged comparison (H3) was declared not informative at the primary setting, because the per-run cap of $2\times10^{8}$ evaluations makes its precondition (seed cost at most half the R median) impossible. The seed cost of C-SA-40N is $1.081\times10^{8}$ evaluations at $N=27$ and $1.481\times10^{8}$ at $N=37$, above half of the R median at every $N$. The descriptive $D$ falls from 5.62 at $N=27$ to 3.37 at $N=37$ (Table S1).

For annealing at $b=4N$ and an assumed cost of 0.01 per proposal, $D$ lies between $-0.64$ and $-3.53$ and the precondition holds in 9 of 11 lengths. This is exploratory, depends on a proposal weight we did not measure, and carries no verdict. The other budgets cost $1.09\times10^{7}$ proposals and evaluations per replicate at $b=4N$, $N=27$, and about $1.0801\times10^{9}$ at $b=400N$, $N=27$.

### S3.4 Pilot at N = 40 to 50 (P87e)

A fifth registration (`docs/phases/p87e-seeded-mts-n40-50.md`, committed before the run) put the memetic search itself on the lengths where the annealing seed is no longer optimal. The arms were R, C-SA-40N and C-RAND at $N=40$, 42, 44, 46, 48 and 50, with 10 replicates per arm and length and 20 MTS runs per replicate, on cloud CPU containers. The search is the one of the main text with the per-run cap raised to $2\times10^{9}$ evaluations, since TTS exceeds the old cap at these lengths. The total was 58 core-hours, estimated at about 3 USD. The run was split over two launches: it was stopped once, and the 60 missing units were then run without repeating the finished ones.

**Table S2.** Median over replicates of the per-replicate median TTS (evaluations) and the share of runs censored at the cap. The seed column is the share of replicates whose C-SA-40N seed was already optimal.

| $N$ | R | R censored | C-RAND | C-SA-40N | C-SA-40N censored | optimal seed |
|---|---|---|---|---|---|---|
| 40 | 1.8e7 | 4% | 3.0e7 | 1.2e8 | 7% | 3/10 |
| 42 | 3.2e8 | 35% | 4.2e8 | 1.1e9 | 39% | 4/10 |
| 44 | 9.0e8 | 34% | 2.6e8 | 1.5e9 | 33% | 1/10 |
| 46 | 2.6e7 | 14% | 3.9e7 | 1.1e9 | 34% | 4/10 |
| 48 | 2.0e9 | 76% | 2.0e9 | 2.0e9 | 83% | 1/10 |
| 50 | 2.0e9 | 58% | 2.0e9 | 2.0e9 | 71% | 1/10 |

The registered rule was that a seed shortens the search at a length if the upper limit of the bootstrap interval of the seeded-to-R ratio is below 1. It was met nowhere. For C-SA-40N the ratios are 6.8, 3.4, 1.6, 43, 1.0 and 1.0 from $N=40$ to 50, and for C-RAND 1.7, 1.3, 0.29, 1.5, 1.0 and 1.0, and every interval contains 1 or lies above it. The growth bases over $N=40$ to 50 are 1.442 (interval 1.318 to 1.523) for R, 1.407 (1.235 to 1.511) for C-RAND and 1.251 (0.882 to 4.738) for C-SA-40N. The differences to R are $-0.035$ (interval $-0.223$ to 0.129) for C-RAND and $-0.191$ ($-0.540$ to 3.325) for C-SA-40N, so neither is distinguishable from 0. All three bases are lower bounds, because more than half the runs hit the cap at $N=48$ and 50 in every arm.

The data are too noisy to say more. The TTS is heavy-tailed: for R the per-replicate medians at one length differ by a factor of 3.6 at $N=40$, 15 at $N=44$ and 8 at $N=46$, and the medians in Table S2 are not monotone in $N$. With 10 replicates the intervals are wide. The result is neither a confirmation that a classical seed helps nor evidence that it does not. The annealing seed fills the population with $K$ copies of one sequence, so when that sequence is not optimal the search starts with no diversity. The ratios above 1 at $N=40$ to 46 are consistent with that, but their intervals include 1 and the explanation was not tested. The 100-run study of the main text replaced this design.

### S3.5 The 100-run study: registration and cost

The registered study of the main text (`docs/phases/p87g-bootstrap-tts-n40-50.md`, committed before the run) used the arms R, C-SA-DIV and C-RAND-DIV at $N=40$ to 50 with 100 independent runs per arm and length. In the two seeded arms the population is the $K=100$ lowest-energy distinct sequences out of $10^{5}$ annealing samples ($40N$ proposals) or $10^{5}$ uniform samples, and every run draws its own pool. The 600,000 core-second budget was not reached: the runs used 107,931 core-seconds (30 core-hours), estimated at about 1.4 USD. The first launch stopped at 70 of 180 units when the local disk filled; the second launch ran the 110 missing units and kept the finished ones. The table of all 1800 runs is Online Resource 2.

## S4 Quantum-circuit seeds

### S4.1 Design: Tier B as registered, and the hardware arm (P87b)

Tier B was to implement the $l=1$ DCQO operator of Gomez Cadavid et al. (2026) in the impulse limit on an exact statevector for $N=18$ to $24$, with one scalar angle chosen on development streams. It would have been our own reconstruction at lengths that do not overlap the published range $N=27$ to $37$, and not the authors' circuit. Its checks ran in the dry run only, and G-Q(d) failed because the best of $10^{5}$ uniform samples was already optimal at $N=20$.

The first registration locks its design after the first gate result, so the quantum question moved to a second registration, P87b, written before any quantum run (`docs/phases/p87b-quantum-arm.md`). It changes the endpoint. Time-to-solution cannot be measured at lengths where every arm finds the optimum in one batch, so P87b measures seed quality. For a sampled distribution we report the mean-energy gain $g$, the drop in mean LABS energy relative to uniform sampling in units of the standard deviation of the energy over all $2^N$ sequences. We also report the optimum enrichment $r$, the probability of sampling an optimal sequence divided by the same probability under uniform sampling.

The circuit prepares $|+\rangle^{\otimes N}$ and applies one first-order Trotter step of $\exp(-i\theta B)$. Here $B$ is the operator of Eq. 7 in Gomez Cadavid et al. (2026) on all $N$ spins, with the two-body index read as $i+2k$ (a reading fixed in the first registration), and $\theta=-0.005$. The circuit was compiled to single-qubit rotations and controlled-Z (CZ) gates on the coupling graph of the IQM Garnet superconducting processor, keeping the best of three transpiler seeds. This gave 56, 128, 243 and 415 CZ gates at $N=5$, 6, 7 and 8. The control keeps the Pauli strings and rotation magnitudes and draws an independent random sign for every term, the matched-control idea of Machiraju and Sreekuttan (2026); the sign patterns are our own draws.

Each $N$ used 3 encoded and 6 control circuits at 4000 shots each, 144,000 shots in all, after a pilot of 2200 shots that also confirmed the bit order. The angle was fixed after inspecting noiseless exact distributions at seven angles for $N=5$ to $8$; no hardware data entered that choice. Classical comparators are uniform sampling and simulated annealing with $40N$ single-flip proposals per sample (temperature 2 to 0.2, untuned). The decision rule fixed beforehand was that a hardware signal is present at a given $N$ if the encoded gain exceeds the control gain with a Welch $z\ge3$ on the pooled shots.

### S4.2 Device result (P87b)

The encoded circuit shows a signal at $N=5$ and none at larger $N$ (Table S3, Figure S1a). At $N=5$ it lowered the mean energy by $g=0.085$ (standard error 0.008), while the sign-scrambled control moved it by $-0.028$ (0.007). The Welch statistic of the difference is $z=10.7$, so the pre-set rule is met. At $N=6$, 7 and 8 the rule is not met ($z=0.14$, 2.06 and 0.47).

The noiseless gain of the same circuit is 0.38 to 0.48 at every $N$, so the fraction retained on the device is 0.21 at 56 CZ gates, 0.03 at 128, 0.02 at 243 and $-0.01$ at 415. From $\ln(0.207)/56$ and $\ln(0.033)/128$, the loss is about 2.8% and 2.7% of the signal per CZ gate. This lumps together two-qubit error, the many single-qubit rotations, idling and readout. It is larger than the 0.47% per two-qubit gate reported for IBM Heron in Machiraju and Sreekuttan (2026) for pruned circuits, and the two figures are not directly comparable. The optimum enrichment on the device was 1.07 at $N=5$ against 1.67 noiseless, and between 0.97 and 1.06 at $N=6$ to 8 against 1.47 to 2.22 noiseless; we computed no interval for it.

**Table S3.** Hardware result under P87b. $g$ is the mean-energy gain over uniform sampling in standard deviations of the energy over all $2^N$ sequences (standard error in brackets); $z$ is the Welch statistic of encoded minus control; $r$ is the optimum enrichment; SA is the probability that one simulated-annealing sample ($40N$ proposals, 2000 samples) is optimal, next to the uniform probability.

| $N$ | CZ gates | $g$ noiseless | $g$ Garnet, encoded | $g$ Garnet, control | $z$ | $r$ Garnet / noiseless | SA / uniform P(optimal) |
|---|---|---|---|---|---|---|---|
| 5 | 56 | 0.412 | 0.085 (0.008) | -0.028 (0.007) | 10.7 | 1.07 / 1.67 | 0.557 / 0.125 |
| 6 | 128 | 0.382 | 0.013 (0.009) | 0.011 (0.006) | 0.1 | 1.02 / 1.47 | 1.000 / 0.438 |
| 7 | 243 | 0.378 | 0.007 (0.009) | -0.017 (0.007) | 2.1 | 0.97 / 2.20 | 0.583 / 0.031 |
| 8 | 415 | 0.481 | -0.004 (0.009) | -0.009 (0.007) | 0.5 | 1.06 / 2.22 | 0.935 / 0.063 |

![Quantum arm on IQM Garnet and noiseless scaling.](figures/fig_quantum_arm.png)

**Figure S1.** (a) Mean-energy gain $g$ of the noiseless circuit, of the encoded circuit on IQM Garnet (12,000 shots per $N$) and of the sign-scrambled control (24,000 shots per $N$, six sign patterns); error bars are 1.96 standard errors; the number of CZ gates is in brackets. (b) Noiseless exact evolution with the Eq. 7 operator at $\theta=-0.002$ for $N=5$ to 20: mean gain and optimum enrichment $r$. Data: `results/p87b/summary.json`.

At these lengths the circuit falls far short of the classical comparator. One annealing sample is optimal with probability 0.56, 1.00, 0.58 and 0.93 at $N=5$ to 8, which is 4.5, 2.3, 18.6 and 15.0 times the uniform probability. The noiseless circuit enriches the optimum 1.5 to 2.2 times and the device 1.0 to 1.1 times. An annealing sample costs $40N$ proposals (200 to 320) and a shot is not charged, so nothing here is compute-matched.

Figure S1b is a noiseless calculation with the exact exponential of the operator, not the Trotter circuit that ran on the device. It uses a smaller angle than the hardware angle, because the series for $\theta=-0.005$ did not converge for $N\ge14$. For $N=5$ to 20 the mean gain rises from 0.21 to 0.64 and the enrichment from 1.3 to 25.7, so the shift of the sampling distribution toward optimal sequences grows with $N$ in the noiseless calculation. We did not compile circuits above $N=10$ (986 CZ gates); on the device the signal was already gone at $N=6$.

### S4.3 Gate-count sweep on the device

The retained fraction of the signal falls from about 1 at 6 to 13 CZ gates to 0.2 at 44 to 56 gates and to zero by 89 gates (Table S4). The loss figure of Section S4.2 rests on two points only, so we ran a second batch with circuits that keep only the first $K$ terms of the Eq. 7 operator in the Trotter product, at $N=4$, 5 and 6, spanning 6 to 128 CZ gates. Each setting had 3 encoded and 3 sign-scrambled control circuits at 4000 shots (168,000 shots; the full circuits of Section S4.2 supply the points at 56 and 128 gates). The retained fraction is the Garnet gain divided by the noiseless gain of the same truncated circuit.

**Table S4.** Retained fraction of the noiseless mean-energy gain against CZ gate count. $K$ is the number of operator terms kept; $z$ is encoded minus control as in Table S3.

| $N$ | $K$ | CZ gates | $g$ noiseless | $g$ Garnet | retained (standard error) | $z$ |
|---|---|---|---|---|---|---|
| 5 | 6 | 6 | 0.053 | 0.063 | 1.19 (0.15) | 4.6 |
| 6 | 10 | 13 | 0.056 | 0.064 | 1.14 (0.14) | 6.9 |
| 5 | 10 | 17 | 0.135 | 0.073 | 0.54 (0.06) | 0.1 |
| 4 | 8 | 19 | 0.305 | 0.156 | 0.51 (0.03) | 13.3 |
| 5 | 14 | 32 | 0.260 | 0.195 | 0.75 (0.03) | 15.1 |
| 6 | 20 | 44 | 0.224 | 0.058 | 0.26 (0.04) | 2.9 |
| 5 | 20 | 56 | 0.412 | 0.085 | 0.21 (0.02) | 10.7 |
| 6 | 30 | 89 | 0.344 | -0.037 | -0.11 (0.03) | -3.1 |
| 6 | 40 | 128 | 0.382 | 0.013 | 0.03 (0.02) | 0.1 |

The curve is not clean. The setting $N=5$, $K=10$ has no resolved difference from its control ($z=0.1$) because one of its three control sign patterns by chance carried a gain of its own. The setting $N=6$, $K=30$ lies below its control ($z=-3.1$), so the device output there is shifted in the wrong direction rather than only attenuated.

A weighted least-squares fit of the logarithm of the retained fraction on the gate count, over the three settings with a noiseless gain of at least 0.1 and $z\ge3$ (19, 32 and 56 gates), gives a loss of 1.8% per CZ gate (standard error 0.3 percentage points). Together with the two-point figures of 2.7% and 2.8% from Section S4.2, we state the loss as about 2% to 3% per CZ gate for these unpruned circuits. The fit is indicative only: it rests on three points and on controls with different noiseless gains.

### S4.4 Noisy-seed calculation at N = 10 to 20 (P87c)

At $N=10$ to 20 the measured loss per gate leaves no usable signal: the noisy seed is uniform sampling to machine precision. A third registration, committed before either analysis ran (`docs/phases/p87c-noise-and-weak-mts.md`), asks what the loss implies at lengths the device cannot reach. The sampled distribution is modelled as $\lambda p_{\text{ideal}}+(1-\lambda)\,\text{uniform}$ with $\lambda=\exp(-c\,\mathrm{CZ})$, where CZ is the gate count of the one-step circuit compiled to Garnet's coupling graph, $c$ is the loss per CZ gate (1.8%, 2% or 3%) and $p_{\text{ideal}}$ is the exact exponential of the operator at $\theta=-0.002$.

The compiled circuit needs 1498 CZ gates at $N=10$ and 17,454 at $N=20$ (Table S5); this calculation used the lowest compiler optimization level, which gives more gates than the 986 quoted earlier for $N=10$. For all three values of $c$, $\lambda$ is below $10^{-13}$ at $N=10$ and smaller beyond, so the optimum enrichment is 1.0 at every $N$ from 10 to 20, against 2.2 to 25.7 for the ideal circuit. Half the signal would survive only at a loss per CZ gate of $\ln 2/\mathrm{CZ}$, which is 0.046% at $N=10$ and 0.004% at $N=20$, 40 to 500 times smaller than the 2% measured.

**Table S5.** Seed enrichment at $N=10$ to 20. CZ is the compiled gate count; $r_{\text{ideal}}$ the optimum enrichment of the ideal circuit; $r_{\text{SA}}$ the optimum enrichment of one annealing sample ($40N$ proposals); $P_{\text{SA}}$ the share of annealing samples that are optimal (1000 samples to $N=13$, 400 above); $\rho^{*}$ the shot cost, in proposals, below which ideal-circuit samples would yield more optima per unit cost than annealing.

| $N$ | CZ | $r_{\text{ideal}}$ | $r_{\text{SA}}$ | $P_{\text{SA}}$ | $\rho^{*}$ |
|---|---|---|---|---|---|
| 10 | 1498 | 2.2 | 25 | 0.986 | 34 |
| 11 | 2132 | 3.1 | 16 | 0.031 | 86 |
| 12 | 2900 | 3.9 | 15 | 0.057 | 130 |
| 13 | 3875 | 5.5 | 27 | 0.013 | 108 |
| 14 | 5039 | 5.0 | 47 | 0.205 | 59 |
| 15 | 6438 | 6.7 | 51 | 0.013 | 78 |
| 16 | 8090 | 7.7 | 77 | 0.038 | 64 |
| 17 | 9852 | 8.1 | 231 | 0.078 | 24 |
| 18 | 12192 | 12.8 | 737 | 0.045 | 13 |
| 19 | 14610 | 15.4 | none in 400 | 0 | not defined |
| 20 | 17454 | 25.7 | none in 400 | 0 | not defined |

One annealing sample enriches the optimum 15 to 737 times at $N=10$ to 18, against 2.2 to 12.8 for the ideal circuit. The break-even $\rho^{*}$ is 13 to 130 proposals; the shot cost of a device is not measured here, so this is a threshold and not a comparison. At $N=19$ and 20 no annealing sample in 400 was optimal, so the comparison cannot be made there; the ideal circuit's enrichment of 15 and 26 is a noiseless number.

### S4.5 Time-to-solution with device seeds and a weakened search (P87c)

The device seeds do not differ from uniform seeds at any length. The second registered analysis feeds seeds into a deliberately weakened MTS at $N=5$ to 8: population $K=10$, mutation at rate $1/N$, three tabu steps per offspring, no recombination, a cap of 2000 evaluations, and 2000 replicates per arm and length. The seeds are $K$ shots drawn without replacement from the encoded device pool (12,000 shots), the control pool (24,000), the exact ideal distribution, uniform sampling, or ten annealing samples. The evaluation count includes the ten seed evaluations. The device pools are finite and reused, so the intervals below are narrower than a fresh-shot design would give.

**Table S6.** Weakened-MTS result. Share is the fraction of replicates whose ten seeds already contain an optimal sequence; median is the median number of evaluations to the first optimum. The ratio to uniform is in the last column with its bootstrap 95% interval (B = 2000) where it is informative.

| $N$ | arm | share optimal in seeds | median evaluations | ratio to uniform |
|---|---|---|---|---|
| 5 | device, encoded | 0.77 | 5 | 0.83 [0.83, 1.00] |
| 5 | device, control | 0.74 | 6 | 1.00 [1.00, 1.20] |
| 5 | ideal circuit | 0.90 | 4 | 0.67 [0.67, 0.80] |
| 5 | uniform | 0.73 | 6 | 1 |
| 7 | device, encoded | 0.28 | 21 | 1.00 [0.91, 1.10] |
| 7 | device, control | 0.26 | 22 | 1.05 [0.91, 1.10] |
| 7 | ideal circuit | 0.53 | 10 | 0.48 [0.43, 0.48] |
| 7 | uniform | 0.29 | 21 | 1 |
| 8 | device, encoded | 0.50 | 10 | 0.83 [0.83, 1.00] |
| 8 | device, control | 0.48 | 11 | 0.92 [0.83, 1.09] |
| 8 | ideal circuit | 0.76 | 5 | 0.42 [0.42, 0.45] |
| 8 | uniform | 0.47 | 12 | 1 |

At $N=6$ every arm has an optimal sequence among ten seeds in every replicate (28 of the 64 sequences are optimal), so the medians are 1 to 2 evaluations and carry no information; $N=6$ is omitted from the table. The annealing seeds (ten samples at $40N$ proposals each, 2000 to 3200 proposals per replicate, not added to the evaluation count) contain an optimum in every replicate at all four lengths, with a median of one evaluation.

By the registered rule the interval of the encoded-to-uniform ratio reaches 1.0 at $N=5$ and $N=8$ and contains it at $N=7$. The shares point the same way and are small: 0.77 against 0.73 at $N=5$ and 0.50 against 0.47 at $N=8$ (binomial standard error about 0.011), and the control pool sits within 0.01 to 0.02 of uniform. The ideal circuit without noise halves the median evaluations at $N=7$ and $N=8$ (ratios 0.48 and 0.42), which is what an enrichment of 2.2 at ten seeds would produce. In this weak search, none of the ideal circuit's effect survived on the device in a form that could be told apart from uniform sampling, and the ideal effect is itself small next to annealing.

### S4.6 Matched controls at N = 16 to 20 (P87f)

In noiseless simulation the circuit beats its random-sign control, and annealing beats the circuit by a large margin (Table S7). A registration (`docs/phases/p87f-matched-controls-landscape.md`) gives distributions over sequences at $N=16$, 18 and 20, in the design of Machiraju and Sreekuttan (2026): uniform sampling, the ideal circuit at $\theta=-0.002$ (exact exponential), a random-sign circuit with the same Pauli strings and independent signs (three draws, $N\le18$), annealing at $40N$ proposals ($2\times10^{4}$ samples) and a pool of 100 sequences chosen from $2\times10^{4}$ uniform candidates by greedy max-min Hamming distance (200 pools). The Pauli-term exponential matched the exact exponential to $6\times10^{-17}$ at $N=8$ before use.

**Table S7.** $P_1$ is the probability that one sample is an exact optimum, $g$ the mean-energy gain in standard deviations over all sequences, $P_{100}$ the probability that 100 samples (the pool, for the diversity arm) contain an optimum.

| $N$ | arm | $P_1$ | $g$ | $P_{100}$ |
|---|---|---|---|---|
| 16 | uniform | 0.00049 | 0 | 0.048 |
| 16 | ideal circuit | 0.00374 | 0.65 | 0.31 |
| 16 | random-sign circuit | 0.00090 (sd 0.00006) | -0.004 | |
| 16 | annealing | 0.043 | 1.28 | 0.988 |
| 16 | max-min pool | | -0.009 | 0.045 |
| 18 | uniform | 0.00006 | 0 | 0.006 |
| 18 | ideal circuit | 0.00078 | 0.66 | 0.075 |
| 18 | random-sign circuit | 0.00012 (sd 0.00006) | 0.056 | |
| 18 | annealing | 0.0327 | 1.35 | 0.964 |
| 18 | max-min pool | | 0.001 | 0.005 |
| 20 | uniform | 0.00001 | 0 | 0.0008 |
| 20 | ideal circuit | 0.00020 | 0.64 | 0.019 |
| 20 | annealing | 0.0015 | 1.39 | 0.139 |
| 20 | max-min pool | | 0.001 | 0.000 |

The ideal circuit exceeds its control at $N=16$ (0.00374 against 0.00090) and $N=18$ (0.00078 against 0.00012, about 11 control standard deviations from three draws, so indicative only). One annealing sample is optimal 11.5, 42 and 7.5 times as often as one circuit sample at $N=16$, 18 and 20. The max-min pool of uniform candidates does no better than uniform sampling, so spreading out random sequences is not what makes an annealing pool work.

### S4.7 When a quantum seed would pay off

A quantum seed beats an annealing seed at matched cost if its cost per sample is below a threshold that follows from Table S7. Let $c_q$ and $c_c$ be the cost per quantum and per annealing sample and $P_1$ the optimum probability. The quantum seed gives more optima per unit cost when $c_q/c_c<P_1^{q}/P_1^{c}$, with $P_1^{q}=P_1^{u}\,(1+\lambda(r-1))$ for a device that returns the ideal distribution with weight $\lambda=e^{-c\,\mathrm{CZ}}$ (the model of Section S4.4), uniform probability $P_1^{u}$ and ideal enrichment $r$. From Table S7 the noiseless threshold is 0.087, 0.024 and 0.131 at $N=16$, 18 and 20, which is 56, 17 and 105 annealing proposals per circuit sample, within the range of 13 to 130 in Table S5 (which used fewer annealing samples). On the device, $\lambda$ is below $10^{-13}$ at $N\ge10$ (Section S4.4), so the threshold is zero there. The circuit would therefore have to cost fewer than about 20 to 100 annealing proposals per sample and be nearly noiseless at 8000 to 17,000 CZ gates. The check uses the existing tables only; no new data enter the rule.

## S5 Landscape at N = 20 to 36 (P87f)

Annealing local minima are no closer to an optimum than random sequences are. For $N=20$ to 36 we collected the optimal sequences that annealing found, added their eight symmetry images (reversal, complement, alternate complement), and measured the Hamming distance of every other annealing sample to the nearest image. The share of samples that are optimal falls from 0.16% at $N=20$ to 0.08% (24), 0.035% (28), 0.0095% (32) and 0.002% (36). The mean distances are 6.8, 8.5, 10.2, 11.9 and 13.6, against 7.0, 8.5, 10.3, 11.9 and 13.8 for random sequences (simulated with eight independent random images, an approximation). The correlation of the energy gap with the distance lies between $-0.01$ and 0.04. Low-energy sequences are therefore not in the neighbourhood of the optimum, which is consistent with a rugged landscape and with annealing succeeding by sampling many independent minima. The $N=36$ values rest on four optimal samples (three distinct optima). We did not build local-optimum networks or measure basin volumes beyond this share.

## S6 A learned seed (P87h)

A seed generator learned from annealing data is the machine-learning counterpart of the annealing seed, so we registered one such arm before running it (`docs/phases/p87h-learned-seed-arm.md`, 17 December 2026). The generator is a context model: the probability of each next sign given the previous $k$ signs, estimated by counting. It was trained on the lowest 2% of $10^5$ annealing samples at each length $N=22$ to 32, with complement and reversal added because both leave the energy unchanged. The context length $k=6$ was chosen by held-out likelihood on $N=32$ from $\{6,8,10,12,14\}$. The test lengths $N=16$ to 20 and 40 to 44 were not used for training or for choosing $k$. The one-time cost of the training samples is $1.2\times10^{9}$ evaluations. At a test length, a pool is the 100 lowest-energy distinct sequences out of $10^5$ samples from the model (L-DIV) or out of $10^6$ (L-1M). The comparators are those of the main text and Section S4.6. The run used free local CPU (3.4 core-hours).

At $N=16$ to 20 the model's samples are no better than uniform ones (Table S8). The probability of an optimum per sample is 1.4, 0.8 and 1.3 times the uniform value, and the mean energy is 0.16 to 0.18 standard deviations above the uniform mean, that is, worse. The model is far below both the noiseless circuit and annealing.

**Table S8.** Learned seed, seed quality: probability that one sample is an optimum. The learned column shows the 95% Wilson interval ($2\times10^{5}$ samples); the other columns are from Table S7.

| $N$ | Learned | Uniform | Circuit | Annealing |
|---|---|---|---|---|
| 16 | 0.00068 [0.00057, 0.00080] | 0.00049 | 0.0037 | 0.043 |
| 18 | 0.00005 [0.00003, 0.00009] | 0.00006 | 0.00078 | 0.033 |
| 20 | 0.00001 [0.000003, 0.00004] | 0.00001 | 0.00020 | 0.0015 |

At $N=40$, 42 and 44 the learned pools give no resolved speed-up over the random start (Table S9): every interval for L-DIV against R, and for L-1M against R (0.82, 2.16, 0.64), contains 1. They are slower than the annealing pool at $N=40$ and 42 and unresolved at $N=44$. The best sample of a learned pool was never optimal (0 of 100 at each length), whereas the best sample of the annealing pool was optimal in 40%, 36% and 30% of runs. A model of this kind, trained on annealing samples from shorter lengths, therefore does not replace the annealing seed. The result concerns one small model and one instance per length.

**Table S9.** Learned seed, Kaplan-Meier median time to solution in evaluations (100 runs per cell, cap $2\times10^{9}$). The last two columns give the ratio of the L-DIV median to that of R and of C-SA-DIV, with a 95% bootstrap interval.

| $N$ | R | C-SA-DIV | L-DIV | L-1M | L-DIV / R | L-DIV / C-SA-DIV |
|---|---|---|---|---|---|---|
| 40 | $2.2\times10^{7}$ | $3.7\times10^{6}$ | $1.4\times10^{7}$ | $1.8\times10^{7}$ | 0.65 [0.29, 1.49] | 3.8 [1.3, 748] |
| 42 | $2.5\times10^{8}$ | $1.4\times10^{7}$ | $2.3\times10^{8}$ | $5.3\times10^{8}$ | 0.94 [0.15, 2.70] | 16.5 [1.3, 124] |
| 44 | $6.3\times10^{8}$ | $3.3\times10^{7}$ | $2.8\times10^{8}$ | $4.0\times10^{8}$ | 0.44 [0.07, 1.66] | 8.4 [0.93, 36] |

The model is limited to one class (a context of six signs), one training set and one selection rule, run once on a local machine. A stronger generator may do better, and the test lengths have one instance each, so the negative result holds for this model, not for learned seeds in general. The comparison with the quantum circuit exists only at $N=16$ to 20 in noiseless simulation.

## S7 What did not run, and departures from the registrations

The registered Tier B did not run, so H2 is untested and no time-to-solution comparison between a quantum and a classical seed exists at any length. The hardware arm (Sections S4.2 and S4.3) measures seed quality at $N\le8$ only, and the weakened search of Section S4.5 is a descriptive stand-in for the registered design. The classical seeded search at $N=40$ to 50 has no quantum arm. The published quantum arm at $N=27$ to $37$ needs up to $2^{37}$ amplitudes on a GPU cluster and was not reproduced. The crossover length and a wall-clock TTS table were promised in the registration and are missing (Section S1.2, item 6).

Departures and scope limits of the individual studies:

1. **Prior-art check.** The first registration's novelty claim rested on six web-search queries. On 2026-12-17 we repeated the search, read the open version of Gomez Cadavid et al. (2026) and Machiraju and Sreekuttan (2026) in full, and read the text of section 10.31.8 of Senge (2026). The last of these already seeds the search with the lowest of $10^5$ uniform sequences at $N=27$ to $37$; our uniform-seed arm repeats that test and agrees in direction. We found no annealing or tabu seed arm, no search above $N=37$ and no matched controls with an annealing arm in any of the three. Chandarana et al. (2025), an annealing, DCQO and MTS pipeline from the same group as Gomez Cadavid et al. (2026), was seen only as a search snippet and also appears in the reference list of the journal version. The search is not exhaustive and we make no priority claim.
2. **Journal version.** For the published article of Gomez Cadavid et al. (2026), we read the abstract, the appendices and the reference list; the main text is behind a subscription. Whether its main text changes any number or adds a classical arm is unknown. The appendices report that the absolute TTS of QE-MTS lies above that of MTS for $N=27$ to 37, and describe an alternative initialization from several quantum runs that lowers it.
3. **Second registration for the quantum arm.** P87b was written after the first registration's lock and after the first gate failure. It replaces the registered Tier B design (exact statevector, $N=18$ to 24, angle chosen on development streams, kappa and TTS endpoints) with a one-step circuit on a device at $N=5$ to 8, a fixed angle and seed-quality endpoints. The angle $-0.005$ was fixed after looking at noiseless exact distributions for seven angles, so the choice is informed by noiseless data, not by hardware data. The first registration's G-Q(d) failure and the untested H2 stand.
4. **The mock backend is not an emulator.** The `garnet:mock` backend returned the same four bitstrings (00000, 11111, 11100, 00011) at about 25% each for every circuit, including a one-gate test circuit, so it only exercised the submit and decode path. No noisy-simulation arm was run.
5. **Hardware scope.** One device, one angle, one Trotter step, three identical encoded circuits and six control sign patterns per $N$, and no record of the device calibration at run time. The Welch statistic pools shots and ignores drift between circuits. The optimum enrichment on the device has no interval. Four lengths and one outcome ($z\ge3$ at $N=5$ only) do not support a statement about how the signal scales with circuit size beyond the loss figure in Section S4.2, which is a two-point estimate.
6. **Classical comparator and noiseless curve.** The annealing probabilities in Table S3 come from 2000 samples per $N$ with one seed and untuned temperatures. Figure S1b uses the exact exponential at $\theta=-0.002$, not the hardware angle or the Trotter circuit, and it stops at $N=20$.
7. **Later classical runs.** The runs of Sections S3.4 and S3.5 were made on cloud CPU containers, one instance per length, with a cap of $2\times10^{9}$ evaluations. The cost is an estimate from measured core-seconds, not from a billing record, and the first launch of each was interrupted and then resumed with the finished units kept. The matched table (Section S4.6) uses the exact exponential at $\theta=-0.002$ with three random-sign draws and no device data. The landscape (Section S5) rests on a few optimal samples at $N=32$ and 36.
8. **Compiler level and noise model.** The gate counts in Table S5 come from the lowest compiler optimization level, not the level used for the device circuits (1498 against 986 at $N=10$). The noise model is a global attenuation and cannot produce the wrong-direction output seen at 89 gates (Section S4.3). The ideal distribution is the exact exponential at $\theta=-0.002$, not the Trotter circuit, whose probabilities differ by up to about 6% of the largest probability at $N=6$ (not checked at larger $N$). Annealing used 400 samples above $N=13$ in Section S4.4 and found no optimum at $N=19$ and 20. The ratio intervals in Table S6 are degenerate in places because the medians are small integers.
9. **Studies that followed their registration.** The ceiling test (Table S37) followed its registration without departures. It was repeated with 30 replicates after the first draft (Section S9.3). The pilot of Section S3.4 used a cap ten times higher than in the first study, 10 replicates instead of 30, 20 runs instead of 100, three arms and steps of two in $N$. The 100-run study, the analyses of Sections S4.6, S4.7 and S5, and the learned-seed arm of Section S6 followed their registrations; the random-sign control stops at $N=18$ as registered, and the random-distance baseline uses independent images. No device job was run after the hardware batches of Sections S4.2 and S4.3.

## S8 Software, code and files

The runs for $N\le37$ used CPU kernels on Kaggle (five kernels, four processes each) and no GPU. Random streams derive from a fixed master seed through NumPy `SeedSequence`, keyed on length, arm, replicate, run and role. Every number of the first study is read from two small JSON summaries in the project repository (`results/p87/full/summary.json` and `results/p87/dry/summary.json`), and the script `trace_check.py` recomputes each printed number from them and writes `number-trace.md`. The quantum-arm analyses used Python with iqm-client 37.1.1, Qiskit 2.1.2, NumPy, SciPy and Numba on a laptop CPU, and the device jobs went through the IQM Resonance service to the Garnet backend.

**Table S10.** Where each result is produced. Paths are relative to the project repository; the code commit of the first full run is 3d94bdd.

| Result | Registration | Code | Summary |
|---|---|---|---|
| First study, $N=27$ to 37 | `docs/phases/p87-labs-seed-control.md` | `scripts/p87/` | `results/p87/` |
| Device and noiseless circuit | `docs/phases/p87b-quantum-arm.md` | `experiments/p87b/` | `results/p87b/` |
| Noisy-seed model, weakened search | `docs/phases/p87c-noise-and-weak-mts.md` | `experiments/p87b/` | `results/p87b/` |
| Ceiling beyond $N=37$ | `docs/phases/p87d-ceiling-beyond-37.md` | `experiments/p87d/` | `results/p87d/` |
| Pilot at $N=40$ to 50 | `docs/phases/p87e-seeded-mts-n40-50.md` | `experiments/p87e/` | `results/p87e/` |
| Matched controls, landscape | `docs/phases/p87f-matched-controls-landscape.md` | `experiments/p87f/` | `results/p87f/` |
| 100-run study | `docs/phases/p87g-bootstrap-tts-n40-50.md` | `experiments/p87g/` | `results/p87g/` |
| Learned seed | `docs/phases/p87h-learned-seed-arm.md` | `experiments/p87h/` | `results/p87h/` |

Raw outputs that exceed the repository limit (the per-run tables of the 100-run study and the landscape files) are kept outside it with a manifest (`results/p87/MANIFEST.tsv`). The table of every run of the 100-run study is Online Resource 2.

## S9 Checks added after the first draft (P87i)

Four checks were added after review of the first draft. They were registered in `docs/phases/p87i-intervals-ceiling-robustness.md` (commit ebcaa0c, 2026-12-18) before the runs of parts (ii) to (iv); part (i) uses the stored runs of the 100-run study. Code is in `experiments/p87i/`, summaries in `results/p87i/`, and the per-run file of the reruns (`rerun_raw.json`, both counters) is in the project store and, as a table, in the Zenodo record. All runs used one laptop CPU, 11.5 core-hours in total (10.3 for the reruns and 1.2 for the ceiling test).

### S9.1 Other fits of the random-start growth base

**Table S11.** Growth base of the random start at $N=27$ to 37 under other fits (main text, Section 3.1). The primary fit is 1.401 with bootstrap interval $[1.388, 1.415]$.

| Fit | Base |
|---|---|
| Primary (all lengths, full-sequence energies counted) | 1.401 |
| Second counting convention (one count per accepted move) | 1.355 |
| 0.10 quantile of the replicate medians | 1.395 |
| 0.90 quantile of the replicate medians | 1.415 |
| $N=27$ to 35 only | 1.397 |
| Weighted least squares | 1.407 |

### S9.2 Intervals for the charged totals

The charged time to solution of a run is its time to solution plus the seed cost of that run; runs censored at the cap stay censored. Kaplan-Meier medians and 2000-resample bootstrap intervals over runs (arms resampled independently) give Table S12 for the 100-run study.

**Table S12.** Random-start median, charged annealing-pool median and their ratio, with 95% bootstrap intervals in brackets (data: `results/p87i/charged_intervals.json`).

| $N$ | Random start | Annealing pool with seed cost | Ratio |
|---|---|---|---|
| 40 | 2.2e7 [1.6e7, 4.5e7] | 1.64e8 [1.60e8, 1.71e8] | 7.55 [3.59, 10.39] |
| 42 | 2.5e8 [1.3e8, 1.05e9] | 1.82e8 [1.71e8, 3.30e8] | 0.74 [0.17, 1.93] |
| 44 | 6.3e8 [2.4e8, 1.08e9] | 2.09e8 [1.89e8, 2.88e8] | 0.33 [0.20, 0.89] |
| 46 | 1.8e7 [1.2e7, 7.4e7] | 1.99e8 [1.90e8, 2.09e8] | 10.92 [2.64, 16.46] |

### S9.3 Ceiling test at 30 replicates

The test of Section 3.1 was repeated with 30 replicates per length ($N=36$ to 50), with the same streams. Replicates 0 to 9 reproduce the earlier values exactly, and replicates 10 to 29 are new. The result is Table S37; the best energies of all 240 samples are in `results/p87i/ceiling30.json`. In the earlier 10-replicate test the share at $N=48$ and 50 was 0 of 10; at 30 replicates it is 3 of 30 and 2 of 30.

### S9.4 Counting convention

The runs of the 100-run study at $N=40$, 42 and 44 for the random start and the annealing pool were repeated with the same random streams. The search kernel returns two counters, the primary one (every candidate energy) and the secondary one (initial population, offspring and accepted tabu moves). The primary counter matched the stored time to solution in all 600 runs. The secondary counter is about 40 times smaller for the same run, so the medians differ, but their ratios do not (Table S13). The annealing cost in accepted moves was measured later (Section S28); the last column leaves it at $10^5(40N+1)$ proposals, which mixes two conventions and is shown only to state that no charged verdict follows from it.

**Table S13.** Ratio of the annealing-pool median to the random-start median under both counters, secondary-counter medians in evaluations, and the secondary-counter charged ratio with the cost left in proposals.

| $N$ | Ratio, primary | Ratio, secondary | Random start, secondary | Pool, secondary | Charged ratio, secondary |
|---|---|---|---|---|---|
| 40 | 0.17 | 0.17 | $5.6\times10^{5}$ | $9.6\times10^{4}$ | 288 |
| 42 | 0.06 | 0.06 | $6.0\times10^{6}$ | $3.4\times10^{5}$ | 28 |
| 44 | 0.05 | 0.05 | $1.45\times10^{7}$ | $7.6\times10^{5}$ | 12 |

### S9.5 Second independent run at $N=42$ and 44

The random start and the annealing pool were run again at $N=42$ and 44 with another master seed (20261219; the first run used 20261218), 100 runs per arm, the same search, pool construction and cap. Table S14 gives the medians and the share of runs that finished under $5\times10^{8}$ evaluations (random start / annealing pool). The ratios with intervals are in Table 3 of the main text.

**Table S14.** Kaplan-Meier medians in evaluations (data: `results/p87i/rerun_summary.json`). "Both" pools the 100 runs of each master seed (200 per arm).

| $N$ | Run | Random start | Annealing pool | Finished under $5\times10^{8}$ |
|---|---|---|---|---|
| 42 | first | $2.5\times10^{8}$ | $1.4\times10^{7}$ | 54% / 69% |
| 42 | second | $4.1\times10^{8}$ | $1.1\times10^{7}$ | 51% / 73% |
| 42 | both | $3.7\times10^{8}$ | $1.2\times10^{7}$ |  |
| 44 | first | $6.3\times10^{8}$ | $3.3\times10^{7}$ | 46% / 67% |
| 44 | second | $3.5\times10^{8}$ | $1.9\times10^{8}$ | 54% / 55% |
| 44 | both | $5.0\times10^{8}$ | $1.0\times10^{8}$ |  |

The pooled analysis and the secondary-counter charged ratio were not part of the registration; they are reported because they bear on the result and are labelled as such here.

## S10 Registered estimator and re-scoring of the later studies (P87j)

The studies of Sections 3.3 and 3.4 of the article were registered with the Kaplan-Meier median of the charged total as the estimator (seed cost plus evaluations to the optimum; a run that did not reach the optimum counts at the cap plus its seed cost; the median is reached only if at least half the runs reach the optimum). They were first scored with an exponential fit of the censored times (medians of the form $\ln2\cdot\sum t/\text{hits}$), which is not the registered estimator and overstates heavy-tailed medians. The first reports in the project repository, and statements made at that time that the program-search seeder won at $N=40$ and 44 and that the walk was 20 to 35 times cheaper than the random start, rested on that fit and are withdrawn. The registered scoring (`experiments/p87j/km_rescore.py`, `results/p87j/km_summary.json`) gives the numbers of the article. The exponential-fit values are kept in `results/p87j/*_summary.json` with a warning key. For the blind test of Section 3.3 the exponential fit gave pool-to-random ratios of 0.86 (0.51 to 1.43), 0.63 (0.35 to 1.13) and 0.84 (0.51 to 1.43) at $N=41$, 43 and 45; for the frozen program against the annealing pool 0.50, 1.52 and 0.63 at $N=40$, 42 and 44; and for the walk against the random start 0.048, 0.039 and 0.028. The interval of the blind test labelled 90% in the first summary is a 95% interval and was corrected.

**Table S15.** Kaplan-Meier medians of the charged total, held-out lengths (100 runs per arm, cap $2\times10^{9}$, master seed 20270002; walk 100 runs; runs reaching the optimum in brackets; data: `results/p87j/km_summary.json`).

| $N$ | Random start | Annealing pool | Annealing 40N seed | Frozen program c58 | Walk |
|---|---|---|---|---|---|
| 40 | 2.2$\times10^{7}$ (96) | 1.6$\times10^{8}$ (96) | 2.0$\times10^{8}$ (96) | 1.4$\times10^{7}$ (98) | 8.7$\times10^{6}$ (100) |
| 42 | 1.2$\times10^{8}$ (78) | 1.7$\times10^{8}$ (85) | 9.0$\times10^{8}$ (65) | 3.8$\times10^{8}$ (68) | 1.9$\times10^{7}$ (100) |
| 44 | 4.7$\times10^{8}$ (69) | 4.3$\times10^{8}$ (70) | 5.7$\times10^{8}$ (68) | 1.6$\times10^{8}$ (79) | 2.4$\times10^{7}$ (100) |

## S11 Long-cap rerun of the LABS blind test (P87j)

At the registered cap of $2\times10^{9}$, fewer than half of the 100 runs per arm reached the optimum at $N=41$, 43 and 45, so no Kaplan-Meier median existed. The 384 runs that had not reached the optimum (`experiments/p87j/score_longcap.py` lists the cases) were rerun with the same seeds, the same code and a cap of $6\times10^{9}$ evaluations (master seed 20270003). The search is deterministic given its seed, so runs that had reached the optimum under the first cap are unchanged and are not rerun. The rerun was registered as an extension of the walk study (`docs/phases/p87j-B-saw-baseline.md`, Extension 2) before it ran. The first launch lost under an hour of in-flight work when the machine was stopped to change its storage permission; it was restarted from the unfinished cases.

**Table S16.** Blind test after the long cap (100 runs per arm; at $N=43$, after the second rerun to $3\times10^{10}$ described below; Kaplan-Meier medians of the charged total; data: `results/p87j/blind_longcap_summary.json`).

| $N$ | Random start, median | Reaching optimum | Pool, median | Reaching optimum | Pool / random start (95% interval) |
|---|---|---|---|---|---|
| 41 | 4.4$\times10^{9}$ | 56 | 5.3$\times10^{9}$ | 50 | 1.18 (0.31 to 1.68) |
| 43 | not reached | 36 | 1.5$\times10^{10}$ | 52 | below 1, no interval |
| 45 | 4.7$\times10^{9}$ | 53 | 2.8$\times10^{9}$ | 58 | 0.60 (0.24 to 1.63) |

**Second rerun at $N=43$ (registered).** At $6\times10^{9}$ neither median was reached at $N=43$ (29 and 43 runs of 100 at the optimum). Before any further run we registered a rerun of all 200 runs at this length with the same seeds and a cap of $3\times10^{10}$ evaluations (`docs/phases/p87j-seed-criterion-bar-curve.md`, 30 December 2026), scored with the rule above and with the predicted sign of Table S41 (random start better, ratio 3.0). The cap was chosen from the counts at $6\times10^{9}$ only to make the median reachable. Both arms ran on Kaggle and stopped at the 12-hour session limit, after 52 random-start runs and 65 pool runs had finished. Each unfinished run keeps its state at the earlier cap: it counts at its time if it had reached the optimum and is censored at $6\times10^{9}$ if it had not. The 50 runs that had reached the optimum under the earlier caps and finished again gave the same time each, as a continuation must. The pool reached its Kaplan-Meier median at $1.5\times10^{10}$ evaluations, charged, with 52 runs at the optimum. The random start reached the optimum in 36 runs (26 stopped at $3\times10^{10}$ and 38 are censored at $6\times10^{9}$), and its median was not reached. The pool's median is therefore below the random start's, against the predicted sign, but no interval for the ratio can be formed. Counting every unfinished run as not reaching the optimum by $3\times10^{10}$ moves the pool's median to $2.2\times10^{10}$ and leaves the random-start median unreached. Data: `results/p87j/lc43_score.json`; script: `experiments/p87j/score_lc43.py`.

## S12 The self-avoiding walk (P87j-B)

The walk moves to the best unvisited single-flip neighbour, breaking ties at random, and restarts from a new random sequence after $L=mN$ steps or when no unvisited neighbour is left. Visited sequences are held in a hash table keyed by a 64-bit Zobrist hash of the sign pattern. One neighbour energy counts as one evaluation. The walk length $m$ was chosen on $N=34$, 36 and 38 (30 runs per cell, cap $2\times10^{8}$) by the mean of $\log_{10}$(median charged total / share reaching the optimum): 6.439 for $m=1$, 6.285 for $m=4$ and 6.428 for $m=16$. Code: `experiments/p87j/saw.py`. The walk implements the idea behind the stochastic solvers of Boskovic et al. (2017), which are restricted to skew-symmetric sequences; ours searches all sequences.

Restart-length check (registered in `docs/phases/p87j-B-saw-baseline.md`, Extension 3): 100 runs per cell at $N=34$, 36, 38 and 40 and $m=1$, 2, 4, 8 and 16 (2,000 runs, cap $2\times10^{9}$, master seed 20270008; all reached the optimum; data: `results/p87j/saw_m_summary.json`, code `experiments/p87j/score_saw_m.py`). Ratio of the Kaplan-Meier median to that of $m=4$ (95% bootstrap interval): $m=1$ 2.13 (1.37 to 2.67) at $N=34$, 1.25 (0.77 to 1.87) at 36, 1.45 (0.93 to 1.87) at 38 and 1.07 (0.70 to 1.69) at 40; $m=2$ 1.13, 0.66, 1.09, 1.00; $m=8$ 1.14, 1.09, 1.07, 1.00; $m=16$ 0.86, 0.94, 1.05 and 0.63 (0.45 to 0.87). No multiple beats $m=4$ by more than a factor of 1.5 with an interval that excludes 1.5, so the registered hypothesis holds. The intervals are about $\pm40\%$, so only a large effect is excluded.

**Table S17.** Walk scaling: Kaplan-Meier median evaluations and runs reaching the optimum (100 runs per length, cap $2\times10^{9}$, master seed 20270007; data: `results/p87j/saw_scaling_summary.json`).

| $N$ | Median | Runs reaching optimum |
|---|---|---|
| 27 | 2.9$\times10^{5}$ | 100 |
| 28 | 1.8$\times10^{5}$ | 100 |
| 29 | 1.7$\times10^{5}$ | 100 |
| 30 | 2.0$\times10^{5}$ | 100 |
| 31 | 2.4$\times10^{5}$ | 100 |
| 32 | 7.3$\times10^{5}$ | 100 |
| 33 | 1.7$\times10^{6}$ | 100 |
| 34 | 1.2$\times10^{6}$ | 100 |
| 35 | 3.1$\times10^{6}$ | 100 |
| 36 | 1.9$\times10^{6}$ | 100 |
| 37 | 4.4$\times10^{6}$ | 100 |
| 38 | 4.9$\times10^{6}$ | 100 |
| 40 | 7.5$\times10^{6}$ | 100 |
| 41 | 1.1$\times10^{8}$ | 100 |
| 42 | 2.1$\times10^{7}$ | 100 |
| 43 | 4.2$\times10^{8}$ | 96 |
| 44 | 2.5$\times10^{7}$ | 100 |
| 45 | 6.0$\times10^{7}$ | 100 |
| 46 | 1.6$\times10^{7}$ | 100 |
| 48 | 1.3$\times10^{8}$ | 100 |
| 50 | 7.1$\times10^{7}$ | 100 |

Growth base of the median (least squares of the logarithm on $N$, two-stage bootstrap, 95% interval): $N=$27-37: 1.402 (1.366 to 1.439); $N=$27-50: 1.380 (1.369 to 1.394); $N=$38-50: 1.195 (1.174 to 1.233). The random-start MTS base over $N=27$ to 37 is 1.401. Above $N=40$ odd lengths cost 2.4 to 20 times more than their even neighbours for the walk as well (5 to 20 times at $N=41$ and 43, 2.4 to 3.8 times at 45), so the base over $N=38$ to 50 reflects instance difficulty, not scaling.

## S13 The program-search seeder (P87j-F)

A seeder is a program `seed(N, api)` returning 100 sequences of length $N$ under a budget of $2\times10^{8}$ charged evaluations. Fitness on the development lengths $N=34$, 36 and 38 (20 runs each, master seed 20270004) is the mean of $\log_{10}$(median charged total / share reaching the optimum); lower is better. The registration was amended twice before the relevant runs. Amendment 1 (before any model call) moved the development lengths from $N=24$ to 32 to $N=34$, 36 and 38, because at the registered lengths the random start costs less than any annealing seed and no seeder could pay. Amendment 2 (after 40 calls) raised the output limit from 3,500 to 14,000 tokens and made the cap of 40 count calls that returned a program. The reason was that 36 of the first 40 calls were cut off before the code and carry no information about program quality. All calls, failed ones included, stay in the log. The model was `google/gemini-3.6-flash` through the Kaggle model proxy. The search scored 42 programs: the three baselines and 39 of the 40 programs the model returned (one failed in evaluation). Development fitness: random start 6.753, annealing pool of $10^4$ samples 7.233, annealing pool of $10^5$ samples 8.158, frozen program c58 6.336. Program c58 was chosen by development fitness alone; its source and hash (sha256 `5176f9c924bcfe729daa69b1c02cda8b2a350e89ea9d8048f24c193162024417`) were committed before any run at $N\ge40$. It draws 880 annealing samples of $11N$ proposals, picks the 100 lowest-energy distinct sequences with a minimum Hamming distance of 4 (up to reversal, negation and alternating-sign symmetry) lowers the distance step by step if it cannot fill the pool, adding random sequences only as a last resort. Registered success rule: the program counts at a length only if the 95% bootstrap interval of the ratio of its charged median to the pool's lies entirely below 1. The held-out medians are in Table S15 and the ratios in Table S18.

**Table S18.** Frozen program c58 against the annealing pool and the random start (ratios of Kaplan-Meier medians with 95% bootstrap intervals; data: `results/p87j/km_summary.json`).

| $N$ | c58 / pool | Registered rule met | c58 / random start |
|---|---|---|---|
| 40 | 0.0834 (0.067 to 0.23) | yes | 0.636 (0.31 to 2.6) |
| 42 | 2.16 (0.64 to 5.3) | no | 3.18 (0.73 to 21) |
| 44 | 0.364 (0.1 to 1.6) | no | 0.338 (0.1 to 1.1) |

## S14 Second device check on a 54-qubit processor (P87b)

IQM Emerald (54 qubits), job `01a28dff-04c3-7452-80b4-3c7a4e6b4568`, 4,000 shots per circuit, the one-step encoded circuit of Section S4.1 against a scrambled-sign control, at $N=9$, 10 and 12 (`experiments/p87b/emerald_check.py`, `results/p87b/hw_emerald_check.json`, `results/p87b/emerald_check_summary.md`). Two-qubit (CZ) gate counts after the first compiler level: 992, 1,498 and 2,906. The extended design registered for a positive result was not run, because no positive result was found. The gate count grows to 5,054 at $N=14$ and 8,117 at $N=16$; the figure of about $7\times10^{4}$ at $N=27$ is an extrapolation.

**Table S19.** Mean-energy z score against uniform sampling (negative: lower energy than uniform) and mean energy, encoded circuit against scrambled control.

| $N$ | CZ gates | $z$ encoded | $z$ scrambled | Mean $E$ encoded | Mean $E$ scrambled | Mean $E$ uniform |
|---|---|---|---|---|---|---|
| 9 | 992 | -0.65 | 0.32 | 36.26 | 35.87 | 36.0 |
| 10 | 1498 | -1.31 | -2.01 | 45.61 | 45.94 | 45.0 |
| 12 | 2906 | -19.8 | -18.9 | 78.67 | 78.08 | 66.0 |

At $N=12$ both circuits sit far above the uniform mean, so hardware noise has raised the energy, and $z$ there measures only the distance from uniform, in the wrong direction. Encoded and scrambled circuits are indistinguishable at all three lengths.

## S15 Maximum cut and the $\pm J$ spin glass (P87k, P87l)

Both studies follow `docs/phases/p87k-anvil-second-problem.md` and `docs/phases/p87l-anvil-spin-glass.md`, registered before the runs. Each size has one random 3-regular graph (graph seed 20270100 + $n$ for maximum cut, 20270200 + $n$ for the spin glass). The exact optimum of every graph was proven by constraint programming (all 24 instances of the fit and blind sets proven), and the solver was compared with brute force on an 18-spin graph of each kind (both gave $-21$); this comparison was run after the blind phase, not before. Code: `experiments/p87j/maxcut.py`, `sg.py`, `pipeline.sh`, `run_case.sh`, `predict_mc.py`, `score_mc.py`, `ps_pipeline.sh`, `score_ps.py`. The fit set is $n=60$, 80, ..., 200: 30 replicates of $10^5$ annealing samples for $p$ (master seeds 20270101 and 20270201), 100 random-start runs for $T_0$ (cap $2\times10^{9}$; 20270102 and 20270202) and 100 walks with $m=4$ (20270103 and 20270203). Predictions of $p$ and $T_0$ at $n=110$, 150, 190 and 230 were written by `predict_mc.py` on the compute node with a time stamp and a sha256 before any blind run (maximum cut 2026-12-19T21:28:39Z, hash `12141530c9a2bd86b7a603b815ec3d1a184df5242f60641dd036000494ea8565`; spin glass 2026-12-19T22:27:59Z, hash `15e74c6b271e28ae776e5212d664757571e53c4bb257a5cb56386f5f1f1cfa1b`). The blind phase used master seeds 20270104 and 20270204 for 30 replicates of $10^5$ samples and 100 runs of the random start, the registered pool and the walk, per size.

**Table S20.** Blind predictions with 95% intervals against measured values (data: `results/p87j/blind_p87k_mc.json`, `blind_p87l_sg.json`; predictions in the research store and in the artifact bucket).

| Problem | $n$ | $p$ measured (95% interval) | $T_0$ measured (95% interval) |
|---|---|---|---|
| MC | 110 | 0.0138 (1.2$\times10^{-3}$ to 0.127; pred. 0.0124) | 2.8$\times10^{5}$ (4.2$\times10^{4}$ to 7.0$\times10^{5}$; pred. 1.7$\times10^{5}$) |
| MC | 150 | 5.0$\times10^{-3}$ (1.8$\times10^{-4}$ to 0.0189; pred. 1.8$\times10^{-3}$) | 6.1$\times10^{5}$ (1.9$\times10^{5}$ to 3.2$\times10^{6}$; pred. 7.8$\times10^{5}$) |
| MC | 190 | 6.6$\times10^{-5}$ (2.2$\times10^{-5}$ to 3.4$\times10^{-3}$; pred. 2.7$\times10^{-4}$) | 4.5$\times10^{6}$ (7.8$\times10^{5}$ to 1.6$\times10^{7}$; pred. 3.6$\times10^{6}$) |
| MC | 230 | 1.3$\times10^{-4}$ (2.4$\times10^{-6}$ to 7.0$\times10^{-4}$; pred. 4.1$\times10^{-5}$) | 5.1$\times10^{6}$ (2.9$\times10^{6}$ to 9.0$\times10^{7}$; pred. 1.6$\times10^{7}$) |
| SG | 110 | 4.8$\times10^{-3}$ (9.5$\times10^{-4}$ to 0.113; pred. 0.0104) | 5.8$\times10^{5}$ (4.4$\times10^{4}$ to 7.9$\times10^{5}$; pred. 1.9$\times10^{5}$) |
| SG | 150 | 1.8$\times10^{-3}$ (1.0$\times10^{-4}$ to 0.0119; pred. 1.1$\times10^{-3}$) | 8.9$\times10^{5}$ (2.7$\times10^{5}$ to 4.9$\times10^{6}$; pred. 1.1$\times10^{6}$) |
| SG | 190 | 2.1$\times10^{-5}$ (8.8$\times10^{-6}$ to 1.5$\times10^{-3}$; pred. 1.2$\times10^{-4}$) | 1.1$\times10^{7}$ (1.5$\times10^{6}$ to 3.3$\times10^{7}$; pred. 7.0$\times10^{6}$) |
| SG | 230 | 1.5$\times10^{-5}$ (6.5$\times10^{-7}$ to 2.3$\times10^{-4}$; pred. 1.2$\times10^{-5}$) | 1.2$\times10^{7}$ (7.3$\times10^{6}$ to 2.5$\times10^{8}$; pred. 4.3$\times10^{7}$) |

**Table S21.** Registered pool (the 100 lowest distinct of $10^5$ annealing samples) and the walk against the random start (Kaplan-Meier medians of the charged total, 100 runs per arm, cap $2\times10^{9}$; ratios with 95% intervals; runs reaching the optimum in brackets for random start, pool, walk).

| Problem | $n$ | Random start | Registered pool | Pool / random start | Walk | Walk / random start |
|---|---|---|---|---|---|---|
| MC | 110 | 2.8$\times10^{5}$ (100) | 4.4$\times10^{8}$ (100) | 1587 (1461 to 2312) | 7.8$\times10^{4}$ (100) | 0.28 (0.24 to 0.47) |
| MC | 150 | 6.1$\times10^{5}$ (100) | 6.0$\times10^{8}$ (100) | 984 (821 to 1254) | 1.6$\times10^{5}$ (100) | 0.26 (0.20 to 0.43) |
| MC | 190 | 4.5$\times10^{6}$ (97) | 7.6$\times10^{8}$ (100) | 169 (136 to 197) | 1.5$\times10^{6}$ (100) | 0.34 (0.24 to 0.63) |
| MC | 230 | 5.1$\times10^{6}$ (100) | 9.2$\times10^{8}$ (100) | 181 (164 to 245) | 1.4$\times10^{6}$ (100) | 0.27 (0.19 to 0.42) |
| SG | 110 | 5.8$\times10^{5}$ (100) | 4.4$\times10^{8}$ (100) | 755 (632 to 936) | 2.1$\times10^{5}$ (100) | 0.36 (0.26 to 0.47) |
| SG | 150 | 8.9$\times10^{5}$ (100) | 6.0$\times10^{8}$ (100) | 677 (531 to 744) | 5.4$\times10^{5}$ (100) | 0.60 (0.45 to 0.81) |
| SG | 190 | 1.1$\times10^{7}$ (90) | 7.6$\times10^{8}$ (100) | 69 (60 to 74) | 8.9$\times10^{6}$ (100) | 0.81 (0.62 to 1.10) |
| SG | 230 | 1.2$\times10^{7}$ (98) | 9.2$\times10^{8}$ (100) | 76 (69 to 98) | 9.1$\times10^{6}$ (100) | 0.75 (0.55 to 1.08) |

The registered pool costs $4.4\times10^{8}$ to $9.2\times10^{8}$ evaluations (up to $10^5$ samples at $40n+1$ each), above every random-start median here, so it loses at every size. The registered sign (random start better) is therefore correct at all eight sizes, which tells us little. Amendment A1 was written after seeing this and before the sized-pool runs: a pool of $S=\lceil\ln2/p_{\rm pred}\rceil$ annealing samples (master seeds 20270105 and 20270205, 100 runs per size), with $p_{\rm pred}$ from the committed predictions. It is reported as post hoc. A first attempt at it, which ran with the default $10^5$ samples because of a missing argument, was stopped and discarded after 272 cases and not scored.

**Table S22.** Sized pool against the random start (data: `results/p87j/ps_p87k_mc.json`, `ps_p87l_sg.json`).

| Problem | $n$ | $S$ | Seed cost | Predicted $R$ | Pool median (reaching optimum) | Pool / random start | Sign as predicted |
|---|---|---|---|---|---|---|---|
| MC | 110 | 56 | 2.5$\times10^{5}$ | 1.43 | 2.5$\times10^{5}$ (100) | 0.89 (0.79 to 1.29) | no |
| MC | 150 | 375 | 2.3$\times10^{6}$ | 2.88 | 2.3$\times10^{6}$ (100) | 3.69 (3.08 to 4.70) | yes |
| MC | 190 | 2526 | 1.9$\times10^{7}$ | 5.40 | 2.0$\times10^{7}$ (100) | 4.46 (3.81 to 5.23) | yes |
| MC | 230 | 17005 | 1.6$\times10^{8}$ | 9.68 | 1.6$\times10^{8}$ (100) | 30.82 (27.85 to 41.96) | yes |
| SG | 110 | 67 | 2.9$\times10^{5}$ | 1.58 | 3.3$\times10^{5}$ (100) | 0.57 (0.47 to 0.72) | no |
| SG | 150 | 633 | 3.8$\times10^{6}$ | 3.32 | 3.8$\times10^{6}$ (100) | 4.28 (3.36 to 4.71) | yes |
| SG | 190 | 6009 | 4.6$\times10^{7}$ | 6.52 | 4.8$\times10^{7}$ (99) | 4.39 (3.81 to 4.70) | yes |
| SG | 230 | 57036 | 5.2$\times10^{8}$ | 12.21 | 5.2$\times10^{8}$ (100) | 43.37 (39.01 to 56.01) | yes |

## S16 Statement and proof of the cost criterion

Setting. A seeder draws $S$ independent samples, each costing $c$ evaluations and each an exact optimum with probability $p$. The pool built from them has size $K$. The search stops at the first evaluation of an optimum. The charged total is the seed cost $Sc$ plus the evaluations after the pool. The random start has median $T_0$.

**Proposition 1 (sufficient condition).** Let $S^{*}=\lceil\ln2/p\rceil$ and let the pool contain the $S^{*}$ samples. Then the median charged total is at most $S^{*}c+K$, so $\ln2\cdot c/p+c+K<T_0$ implies that the pool's median is below the random start's.

*Proof.* The number of optimal samples is at least 1 with probability $1-(1-p)^{S^{*}}\ge1-e^{-pS^{*}}\ge1/2$. On that event the search ends no later than after the $S^{*}$ samples and one pass over the pool, a cost of at most $S^{*}c+K$. Hence $P(\text{charged total}\le S^{*}c+K)\ge1/2$ and the median is at most $S^{*}c+K\le\ln2\cdot c/p+c+K$. $\square$

**Proposition 2 (necessary condition against a restarted search).** Let $G(t)$ be the probability that the random start has not finished by $t$, $H=-\ln G$, $\lambda^{*}=\sup_{t>0}H(t)/t$ (assumed finite), $T^{*}=\ln2/\lambda^{*}$ and $a=-\ln(1-p)$. Assumption A: a search started from a pool with no optimal member has, after the pool, a survival function at least $G$. If $a\le\lambda^{*}c$, then for every pool size $S$ the charged total exceeds $t$ with probability at least $e^{-\lambda^{*}t}$ for all $t\ge0$, and its median is at least $T^{*}$.

*Proof.* If $t<Sc$ the total exceeds $t$ with certainty. Otherwise the pool holds no optimum with probability $(1-p)^{S}=e^{-Sa}$, and by A the search then lasts beyond $t-Sc$ with probability at least $G(t-Sc)\ge e^{-\lambda^{*}(t-Sc)}$. The product is $e^{-\lambda^{*}t}e^{-S(a-\lambda^{*}c)}\ge e^{-\lambda^{*}t}$. At $t=T^{*}$ this is one half. $\square$

Restarting the seeded search does not change the conclusion. Let it run in independent blocks, each with its own pool and cutoff. A completed block of total length $L$ fails with probability at least $e^{-\lambda^{*}L}$ and the block in progress at $t$ satisfies the same bound, so the product over blocks is again at least $e^{-\lambda^{*}t}$.

The bound is the best that a random start can reach by restarting. With a new random pool every $\tau$ evaluations, the search is unfinished after $k$ blocks with probability $e^{-kH(\tau)}$, so its median is at most $\lceil\ln2/H(\tau)\rceil\tau$. At the cutoff with the largest $H(\tau)/\tau$ this is $T^{*}$ up to one block.

**Corollary (plain random start).** Assumption B: $G(t)\ge2^{-t/T_0}$ for $t<T_0$. Under A and B, a pool with $c\ln2/a\ge T_0$ has a charged median of at least $T_0$. The proof is the same with $\lambda^{*}$ replaced by $\ln2/T_0$ and $t=T_0$. On LABS assumption B fails from about $N=40$ (Section S27), and there the comparison with the restarted search is the one that applies.

Consequence. The criterion is a sufficient condition without assumptions and a necessary one under A. Both statements are elementary and are given here for precision. At the larger $n$ the observed ratios exceed the predicted $R$ (Tables S20 and S22), so in practice the criterion is optimistic about the pool.

## S17 Departures and disclosures for the later studies

1. **Estimator.** Section S10.
2. **Blind LABS test.** The registered cap left the sign unscoreable. The rerun at $6\times10^{9}$ (Section S11) is an extension registered before it ran. At $N=43$ a second registered rerun to $3\times10^{10}$ put the pool's median at $1.5\times10^{10}$, while the random-start median was still not reached.
3. **Program search.** Amendments 1 and 2 (Section S13). The development and held-out lengths were disjoint. The loop's cap of 40 counts scored programs; 42 were scored. The model's replies are in `dev_log.jsonl`.
4. **Other problems.** The registered pool was oversized relative to the criterion; amendment A1 (sized pool) was written after seeing this and is post hoc. The solver check against brute force was run after the blind phase. One graph per size.
5. **Compute.** Runs were made on Google Cloud Compute Engine virtual machines (project of the author, region us-central1) and on a local machine; no billing record is used for any statement in the article. The two machines were stopped and restarted once to give them write access to a storage bucket; unfinished cases were rerun from the case files.
6. **Language model.** The program-search method uses a hosted language model as a component; that is a description of the method and is separate from any statement about how this document was prepared.

## S18 Where the later results are produced

**Table S23.** Registrations, code and summaries of the later studies (paths relative to the project repository).

| Result | Registration | Code | Summary |
|---|---|---|---|
| Cost criterion, bar curve, LABS blind test, long cap | `docs/phases/p87j-seed-criterion-bar-curve.md` | `experiments/p87j/` | `results/p87j/blind_*.json`, `bar_summary.json` |
| Walk, walk scaling | `docs/phases/p87j-B-saw-baseline.md` | `experiments/p87j/saw.py` | `results/p87j/saw_*summary.json` |
| Program-search seeder | `docs/phases/p87j-F-evolved-seeder.md` | `experiments/p87j/f_*.py` | `results/p87j/km_summary.json` |
| Maximum cut | `docs/phases/p87k-anvil-second-problem.md` | `experiments/p87j/maxcut.py` | `results/p87j/blind_p87k_mc.json`, `ps_p87k_mc.json` |
| Spin glass | `docs/phases/p87l-anvil-spin-glass.md` | `experiments/p87j/sg.py` | `results/p87j/blind_p87l_sg.json`, `ps_p87l_sg.json` |
| Statement and proof | `docs/phases/p87m-anvil-theorem.md` |  |  |
| Second device check | `docs/phases/p87b-quantum-arm.md` | `experiments/p87b/emerald_check.py` | `results/p87b/emerald_check_summary.md` |
| Noiseless quantum seeds | `docs/phases/p87n-quantum-noiseless.md` | `experiments/p87n/` | `results/p87n/summary.json` |

Per-run tables of these studies are kept outside the repository (the research store and a project storage bucket); the retrieval note is `docs/phases/p87-run-retrieval.md`.

## S19 Noiseless simulation of the quantum circuit (P87n)

**Design.** The circuit is the one-step ($\ell=1$) first-order Trotter evolution of the counterdiabatic operator of the published study, from $|+\rangle^{N}$, in our reading of its Eq. 7. The terms are products of one $Y$ with $Z$ on the other qubits, so the state stays real. Terms on the same qubit set are fused, and the arithmetic is double precision. The simulator was checked against a dense sequential product of the same terms at $N=6$, 8 and 10 (maximum amplitude difference 0.0). The circuit that Qiskit 2.6.3 synthesizes for hardware applies the terms in another order and differs from the sequential one by up to 0.0127 in amplitude at $N=6$ and $\theta=-0.005$; the simulated circuit is the sequential one. The probability of an exact optimum over all $2^{N}$ states is computed from the state vector; shots are drawn by a sorted-uniform sweep.

**Registered rules (before any run at $N\ge27$).** The angle $\theta^{*}$ is chosen on $N=22$, 24 and 26 from $\{-0.0005,-0.001,-0.002,-0.005\}$ by the geometric mean of $r=p_q/p_U$ and used unchanged. Part A is exact at $N=27$ to 32 ($p_q$, $r$, mean-energy gain and the sampling bar with $c=1$). Part B is a seeded search at $N=27$ to 30 (extended to 31 and 32 after the first four lengths, with the same code, cap and master seed) with 100 independent sets of 1000 shots. The pool is the 100 lowest-energy distinct shots, the cap is $2\times10^{8}$ evaluations and the charged total is 1000 plus the evaluations. The random-start arm uses the same code and cap with another master seed (20270400). $H_A$: the pool fails the bar ($\ln2/p_q\ge T_0$) at every $N=27$ to 32, falsified at any length with $\ln2/p_q+1+100<T_0$. $H_B$: the 95% bootstrap interval of the ratio of Kaplan-Meier medians (quantum over random start) lies above 1 at $N=27$ to 30.

**Table S24.** Development grid: $r=p_q/p_U$ by length and angle. The geometric means are 4.9, 15.2, 52.3 and 22.9, so $\theta^{*}=-0.002$.

| $N$ | $-0.0005$ | $-0.001$ | $-0.002$ | $-0.005$ |
|---|---|---|---|---|
| 22 | 3.8 | 9.8 | 29.9 | 22.4 |
| 24 | 5.0 | 15.7 | 58.3 | 30.5 |
| 26 | 6.4 | 22.7 | 81.8 | 17.7 |

**Results.** Table 6 of the article gives $p_q$, $r$, the price and the charged ratios. Both hypotheses fail: $H_A$ is falsified at $N=27$, 28 and 29 (price 0.45, 0.80 and 0.81 of $T_0$), and $H_B$ is not supported (ratios 0.66, 1.12, 0.68, 1.10, 0.78 and 0.91, all intervals containing 1). The price is 1.10, 2.76 and 1.28 of $T_0$ at $N=30$ to 32, so the bar is missed there at $c=1$. The measured medians at $N=31$ and 32 are $3.0\times10^{5}$ and $7.5\times10^{5}$, and the median at 31 is low for its length. All 200 runs per length reached the optimum, and 0 or 1 of 100 pools held one. The price at $c=N$ is 12 to 86 times $T_0$ at every length. *Withdrawn:* the seeded ratios and medians in this paragraph used pools whose shots were not independent. Section S34 gives the reason and the corrected values.

**Departures and limits.** $N=31$ and 32 were run after the first four lengths and were not separately registered. The medians at 100 runs vary by a factor of 4 across $N=27$ to 32, so only a large effect could be resolved. Longer lengths and the corrected seeded runs are in Section S34. Code: `experiments/p87n/`; per-run tables: `results/p87/runs/p87n.tar.gz`.

## S20 Ten instances per size on maximum cut and the spin glass (P87o)

**Registration.** `docs/phases/p87o-multi-instance.md`, committed before any run. Ten new random 3-regular instances per problem and size ($n=110$, 150; instance seed = base + 1000$k$ + $n$, base 20270100 for MC and 20270200 for SG), 40 instances. Per instance: the exact optimum proven by CP-SAT; 30 replicates of $10^{5}$ annealing samples (master 20270301); 100 random-start runs (20270302); 100 walks with $m=4$ (20270303); a sized pool of $\lceil\ln2/\hat p\rceil$ samples with the instance's own $\hat p$, 100 runs (20270305); cap $2\times10^{9}$. Endpoints: E1 the earlier instance lies inside the middle 80% of the new values of both inputs; E2 the sign of the predicted $R$ matches the sign of the observed ratio where its interval excludes 1; E3 the walk is below the random start in at least 8 of 10 instances.

**Table S25.** Ranges over the ten instances of each cell, ranks of the earlier single instance among the ten new values (0 lowest, 1 highest), and the registered endpoints. E1 holds in three of four cells (it fails for MC at $n=150$); E2 holds in 32 of 32 decided instances; E3 holds in 10 of 10 in every cell.

| Problem | $n$ | $p$ (range over 10 instances) | $T_0$ (range) | Pred. $R$ | Pool / random start | Walk / random start | Earlier instance: rank of $p$ / $T_0$ | Sign right (E2) | Pool below 1 |
|---|---|---|---|---|---|---|---|---|---|
| MC | 110 | $2.9\times10^{-3}$ to $2.2\times10^{-2}$ | $1.5\times10^{5}$ to $6.0\times10^{5}$ | 0.86 to 1.80 | 0.88 to 1.80 | 0.35 to 0.52 | 0.8 / 0.4 | 5/5 | 2 |
| MC | 150 | $2.5\times10^{-4}$ to $4.0\times10^{-3}$ | $6.3\times10^{5}$ to $3.0\times10^{6}$ | 1.65 to 6.39 | 1.70 to 6.39 | 0.32 to 0.45 | 1.0 / 0.0 | 10/10 | 0 |
| SG | 110 | $1.8\times10^{-3}$ to $2.9\times10^{-2}$ | $1.3\times10^{5}$ to $7.3\times10^{5}$ | 0.69 to 2.37 | 0.69 to 2.41 | 0.34 to 0.57 | 0.6 / 0.9 | 7/7 | 3 |
| SG | 150 | $6.0\times10^{-4}$ to $4.0\times10^{-3}$ | $7.4\times10^{5}$ to $1.7\times10^{6}$ | 1.33 to 4.01 | 1.40 to 4.03 | 0.21 to 0.45 | 0.5 / 0.1 | 10/10 | 0 |

**Departures and limits.** None in design. All 4,000 random-start and 4,000 pool runs reached the optimum. The agreement of predicted $R$ with the observed ratio is partly mechanical, since a sized pool ends in its first pass. Two sizes only. Code: `experiments/p87o/multi.py`, `multi_driver.py`, `analysis_multi.py`; summary: `results/p87o/multi.json`; per-run files in the research store (13,240 files).

## S21 Energy-matched classical control for the circuit seeds (P87o)

**Registration.** `docs/phases/p87o-energy-matched-control.md`, committed before any run. Arms: Q (circuit pool, existing runs), R (random start, existing), E (new), U (new). E: for run $r$, the 1000 classical sequences are drawn so that their energies equal, as a multiset, the energies of the 1000 circuit shots of run $r$ (reservoir: $2\times10^{6}$ uniform and $2\times10^{6}$ annealed sequences per length, 40$N$ proposals, $T$ 2.0 to 0.2); pool = 100 lowest distinct, charged 1000. U: 100 lowest of 1000 uniform sequences, charged 1000. $N=27$ to 32, 100 runs per arm, cap $2\times10^{8}$, master 20270410. Endpoints: P1 pooled Q/E interval contains 1; P2 its upper bound below 1 would support a circuit-specific effect; P3 E and Q hold an optimum in the same share of pools.

**Withdrawn.** The runs of this section used pools whose shots were not independent (Section S34, which also gives the corrected runs). The text and Table S26 are kept as the record of what was first reported.

**Table S26.** Kaplan-Meier medians of the charged total (evaluations) and ratios with 95% intervals, first runs, withdrawn.

| $N$ | Q | R | E | U | Q/E | Q/U |
|---|---|---|---|---|---|---|
| 27 | $2.62\times10^{5}$ | $3.99\times10^{5}$ | $3.12\times10^{5}$ | $3.48\times10^{5}$ | 0.84 (0.56 to 1.34) | 0.75 (0.45 to 1.16) |
| 28 | $2.10\times10^{5}$ | $1.87\times10^{5}$ | $1.66\times10^{5}$ | $2.65\times10^{5}$ | 1.27 (0.69 to 2.07) | 0.79 (0.49 to 1.51) |
| 29 | $2.63\times10^{5}$ | $3.87\times10^{5}$ | $3.96\times10^{5}$ | $4.26\times10^{5}$ | 0.66 (0.50 to 1.01) | 0.62 (0.47 to 1.14) |
| 30 | $3.08\times10^{5}$ | $2.81\times10^{5}$ | $2.57\times10^{5}$ | $2.13\times10^{5}$ | 1.20 (0.82 to 1.75) | 1.44 (0.77 to 2.14) |
| 31 | $2.36\times10^{5}$ | $3.02\times10^{5}$ | $3.30\times10^{5}$ | $2.32\times10^{5}$ | 0.72 (0.53 to 1.12) | 1.02 (0.73 to 1.69) |
| 32 | $6.81\times10^{5}$ | $7.46\times10^{5}$ | $7.03\times10^{5}$ | $5.36\times10^{5}$ | 0.97 (0.55 to 1.41) | 1.27 (0.66 to 1.95) |

**Results.** P1 holds (pooled Q/E 0.87, 95% interval 0.74 to 1.03; Cochran $Q=8.3$ on 5 degrees of freedom), P2 does not, and P3 holds (1 of 100 pools held an optimum at $N=27$, 30, 31 and 32 in both Q and E, 0 at 28 and 29, 0 in U). All 100 runs per arm reached the optimum. On average 0.8 to 1.6 of the 1000 target energies per run were replaced by the nearest reservoir energy. **Departures and limits.** None. The pooled test detects a ratio of about 1.3 or more at 80% power, so a smaller circuit effect is not excluded. Code: `experiments/p87o/em_control.py`, `analysis_em.py`; summary: `results/p87o/em_control.json`; per-run files in the research store.

## S22 Wall-clock cost per evaluation (P87o)

Post hoc timing, not registered. Code: `experiments/p87o/microbench.py`; summary: `results/p87o/microbench.json`. One laptop core (macOS 26.5.2), Python 3.15.3, Numba 0.68.1, five repeats after a warm-up call, median reported (range in brackets). Energies are for random sequences; the MTS run uses an unreachable target, so it runs to a cap of $3\times10^{6}$ evaluations.

**Table S27.** Nanoseconds per counted unit.

| $N$ | Full-sequence energy | Annealing proposal | MTS evaluation |
|---|---|---|---|
| 30 | 214 (206 to 228) | 36 (36 to 36) | 22 (22 to 23) |
| 40 | 284 (279 to 286) | 42 (42 to 43) | 27 (26 to 31) |
| 50 | 371 (358 to 374) | 49 (49 to 50) | 33 (33 to 34) |

An annealing proposal costs 1.5 to 1.7 MTS evaluations in time; a full-sequence energy costs 9.9 to 11.2 MTS evaluations. These ratios are properties of our kernels on one machine.

## S23 Between-instance variation, viability diagram and calculator (P87o)

Post hoc, not registered; no new runs. Code: `experiments/p87o/analysis_variance.py`, `experiments/p87o/fig_viability.py` and `experiments/p87o/anvil_calc.py`; input: `results/p87o/multi.json`; summary: `results/p87o/variance.json`. For each cell of Section S20 the log ratios of the ten instances were combined with a DerSimonian-Laird random-effects model. Standard errors come from the 95% intervals of the instance ratios.

**Table S28.** Pooled charged ratios to the random start, ten instances per cell. tau is the between-instance standard deviation of the log ratio.

| Cell | Pool ratio (95% interval) | tau | I² | Walk ratio (95% interval) | tau | I² |
|---|---|---|---|---|---|---|
| Max cut, n=110 | 1.27 (1.08 to 1.49) | 0.23 | 0.82 | 0.42 (0.38 to 0.47) | 0.00 | 0.00 |
| Max cut, n=150 | 2.99 (2.23 to 4.00) | 0.46 | 0.98 | 0.38 (0.34 to 0.42) | 0.00 | 0.00 |
| Spin glass, n=110 | 1.43 (1.09 to 1.87) | 0.42 | 0.95 | 0.43 (0.39 to 0.47) | 0.04 | 0.07 |
| Spin glass, n=150 | 2.13 (1.74 to 2.59) | 0.31 | 0.93 | 0.35 (0.29 to 0.41) | 0.20 | 0.59 |

The correlation of log predicted R with log observed pool ratio over the 40 instances is 0.9997. A sized pool usually ends within its first pass, so this agreement is largely mechanical.

**Calculator.** `python3 anvil_calc.py P C T0 [K] [q]` returns the sample count for a target probability, the predicted ratio R, the break-even cost per sample and one of three verdicts: pays (the sufficient condition holds), cannot pay (the necessary condition fails, under assumptions A and B of the main text) or unresolved.

## S24 Material moved from the article

This section holds text, tables and one figure moved out of the article to shorten it. Section numbers and numbers without the prefix S refer to the article; bracketed numbers refer to its reference list.

### S24.1 Registration and status of results (long form of Section 2.2)

The protocol was written and committed to the project repository before any code or run, and each later study in Section 3 was registered the same way before its data were drawn (Online Resource 1, Section S1). Two registered checks matter here. The baseline check requires the growth base of the random start to lie in $[1.29, 1.45]$, a tolerance we chose around the published 1.37. The ceiling rule drops a seeded arm at any length where at least half the replicates already start from an optimum, and an arm left with fewer than seven lengths is descriptive only. Online Resource 1, Section S2 lists all checks and kill rules with their outcomes. Four additions were made after the first draft of this paper. Each was registered before it was run: intervals for the charged totals, the ceiling test at 30 replicates, a check of the counting convention and a second independent run at $N=42$ and 44 (Online Resource 1, Section S9). Random streams derive from a fixed master seed through NumPy `SeedSequence`, keyed on length, arm, replicate, run and role. The runs for $N\le37$ used CPU kernels on Kaggle, and those for $N\ge40$ used cloud CPU containers (30 core-hours) and, for the additions, a laptop CPU (12 core-hours). The studies of Sections 3.3 and 3.4 were registered in the same way and ran on cloud CPU virtual machines (about 130 core-hours in all). Their registrations carry two amendments made before the affected data existed. The development lengths of the seeder search were moved from $N=24$ to 32 to $N=34$, 36 and 38, because a random start costs only $10^5$ to $10^6$ evaluations at the shorter lengths, below the cost of any annealing seed. The model-call limit was changed to count scored programs after most early replies had been cut off by a token limit.

Unless a table says it is uncharged, medians for $N\ge40$ below are Kaplan-Meier medians of the charged total, which is the seed cost plus the evaluations to the optimum. A run that does not reach the optimum under the cap is censored at the cap plus its seed cost. If fewer than half the runs reach the optimum, the median is not reached and no ratio of medians can be formed; we then report the share of runs that reach the optimum.

**Status of the results.** Table S39 gives the status of every study.

### S24.2 Program-search seeder (long form of Sections 2.5 and 3.4)

A seeder is a program `seed(N, api)` that returns 100 sequences of length $N$. Through `api` it can draw uniform random sequences (cost 1 per sequence), run annealing with a chosen number of proposals and temperature range (cost proposals + 1 per sample) and evaluate an energy (cost 1). A total budget of $2\times10^{8}$ evaluations applies, and a program that exceeds it, fails or runs over 150 s is charged its cost plus the cap. Fitness on the development lengths $N=34$, 36 and 38 is the mean of $\log_{10}$(median charged total / share of 20 runs reaching the optimum), where lower is better. The search follows the program-search schemes of Romera-Paredes et al. (2024) and Liu et al. (2024): a hosted language model (through an API proxy) proposed programs in a loop, each reply carrying the best programs so far and their scores, and an evaluator scored them. A limit of 40 returned programs and an 80-call hard stop bounded the loop. Baselines were scored first: the random start and annealing pools of $10^4$ and $10^5$ samples. We froze the program with the best development fitness and committed its hash before any run at $N\ge40$. The held-out test is 100 runs per arm at $N=40$, 42 and 44 for the random start, the single-sequence annealing seed, the annealing pool and the frozen program, with a cap of $2\times10^{9}$ and a master seed not used before. The registered success rule was that the program counts only where the bootstrap interval of the ratio of its charged median to the annealing pool's lies entirely below 1 at that length; otherwise it is a null result.

The search scored 42 programs, the three baselines and 39 from the model. On the development lengths the random start scored 6.753, the annealing pools of $10^4$ and $10^5$ samples 7.233 and 8.158, and the best program, called c58 here, 6.336; the next four were within 0.03 of it. We froze c58 by its development score alone. It draws 880 annealing samples of $11N$ proposals (a seed cost of about $3.9\times10^{5}$ evaluations at $N=40$, against $1.6\times10^{8}$ for the pool) and picks the 100 lowest-energy distinct sequences while requiring a minimum Hamming distance of 4, measured up to reversal, negation and alternating-sign symmetry. If it cannot fill the pool, it lowers that distance step by step and, as a last resort, adds random sequences. Apart from being cheaper and more diverse than our pool, it does nothing new.

On the held-out lengths c58 meets the registered rule at $N=40$ only (Table S30). There its charged median is $1.4\times10^{7}$ against $1.6\times10^{8}$ for the annealing pool, a ratio of 0.083 (0.067 to 0.23). At $N=42$ it is worse than the pool by point estimate (2.2, 0.64 to 5.3), and at $N=44$ the ratio is 0.36 but its interval (0.10 to 1.58) contains 1. Against the random start the ratios are 0.64 (0.31 to 2.6), 3.2 (0.73 to 21) and 0.34 (0.10 to 1.1), so no length resolves a gain. By the registered rule the result is a null at two of three lengths. The program saves the cost of the annealing pool and little else. Its search medians are those of a random start, and the self-avoiding walk of Section 3.4 is below it at $N=42$ and 44 ($1.9\times10^{7}$ and $2.4\times10^{7}$ against $3.8\times10^{8}$ and $1.6\times10^{8}$).

**Table S30.** Held-out test of the frozen program c58 (Kaplan-Meier medians of the charged total in evaluations; runs reaching the optimum in brackets, of 100; cap $2\times10^{9}$).

| $N$ | Random start | Annealing pool | c58 | c58 / pool (95% interval) | c58 / random start (95% interval) |
|---|---|---|---|---|---|
| 40 | $2.2\times10^{7}$ (96) | $1.6\times10^{8}$ (96) | $1.4\times10^{7}$ (98) | 0.083 (0.067 to 0.23) | 0.64 (0.31 to 2.6) |
| 42 | $1.2\times10^{8}$ (78) | $1.7\times10^{8}$ (85) | $3.8\times10^{8}$ (68) | 2.2 (0.64 to 5.3) | 3.2 (0.73 to 21) |
| 44 | $4.7\times10^{8}$ (69) | $4.3\times10^{8}$ (70) | $1.6\times10^{8}$ (79) | 0.36 (0.10 to 1.6) | 0.34 (0.10 to 1.1) |

### S24.3 Quantum-circuit seeds and the learned seed (long form of Section 3.5)

The registered quantum arm could not run as designed: its design check failed in the dry run because the best of $10^5$ uniform samples was already optimal at $N=20$. Online Resource 1 reports the checks made instead, and Section 3.5 reports a noiseless simulation of the circuit at $N=27$ to 32. One Trotter step of the DCQO operator of Gomez Cadavid et al. (2026) on a superconducting processor (Garnet, from IQM Quantum Computers) lowered the mean energy at $N=5$ ($z=10.7$ against a sign-scrambled control) and showed no signal at $N=6$ to 8 ($z=0.1$ to 2.1). In noiseless simulation at $N=16$ to 20, one annealing sample is 7.5 to 42 times as likely to be optimal as one circuit sample. A small learned seed gave no resolved speed-up at $N=40$ to 44 (ratio to the random start 0.65, 0.94 and 0.44, every interval containing 1). The gate sweep, the break-even rule and the landscape analysis are in Online Resource 1.

A second device, the 54-qubit IQM Emerald, ran the same step at $N=9$, 10 and 12 (one encoded circuit and one scrambled control per length, 4000 shots each, one job; Table S29). The encoded and scrambled circuits are not distinguishable, and neither beats uniform sampling. At $N=12$ both circuits give a mean energy well above the uniform mean (78.7 and 78.1 against 66.0), the mark of gate noise. After transpilation onto the device the circuit needs 992, 1498 and 2906 two-qubit gates at $N=9$, 10 and 12, and 5054 and 8117 at $N=14$ and 16 in the same compilation. Under roughly fourth-power growth this would be about $7\times10^{4}$ gates at $N=27$, the shortest length of the published study. That figure is an extrapolation, not a compiled circuit. We did not run the extended device design, because its registered condition, a signal at the first lengths, was not met.

**Table S29.** Emerald check (4000 shots per circuit). $z$ is the shortfall of the mean measured energy below the uniform mean, in standard errors; negative values mean a higher energy than uniform. CZ is the two-qubit gate count after transpilation.

| $N$ | CZ gates | $z$, encoded | $z$, scrambled | Mean $E$, encoded | Mean $E$, scrambled | Uniform mean $E$ |
|---|---|---|---|---|---|---|
| 9 | 992 | -0.65 | 0.32 | 36.26 | 35.87 | 36.0 |
| 10 | 1498 | -1.31 | -2.01 | 45.61 | 45.94 | 45.0 |
| 12 | 2906 | -19.8 | -18.9 | 78.67 | 78.08 | 66.0 |

### S24.4 Restart length of the walk (from Section 3.4)

On the development lengths the walk length $m=4$ had the best score (6.285, against 6.439 for $m=1$ and 6.428 for $m=16$; all 30 runs per cell reached the optimum), and we kept it. A later check with 100 runs per cell at $N=34$, 36, 38 and 40 and $m=1$, 2, 4, 8 and 16 (2,000 runs, all reaching the optimum; Figure S2) found no multiple that beats $m=4$ by more than its interval. The ratio of medians to $m=4$ is 0.66 to 1.14 for $m=2$ and 8, and 0.86 to 1.05 for $m=16$ except $N=40$, where it is 0.63 (0.45 to 0.87). The ratio for $m=1$ is 2.13 (1.37 to 2.67) at $N=34$, so it is worse there. The intervals are about $\pm40\%$, so the check excludes a large effect of the restart length only. At $N=40$, 42 and 44 all 100 walks reached the optimum, and the medians are $8.7\times10^{6}$, $1.9\times10^{7}$ and $2.4\times10^{7}$ evaluations (Table S38). Against the random start in the same study, the ratio of medians is 0.40 (95% interval 0.19 to 1.10) at $N=40$, 0.16 (0.065 to 0.74) at $N=42$ and 0.050 (0.024 to 0.10) at $N=44$. The walk is resolved as the cheaper search at 42 and 44, while at 40 the interval contains 1. The random-start medians of this study differ from those of Table 2 at $N=42$ and 44 ($1.2\times10^{8}$ and $4.7\times10^{8}$ here against $2.5\times10^{8}$ and $6.3\times10^{8}$). The two studies used different master seeds on a single instance per length, so we compare within each study only.

![Ratio of the median time to solution of the walk at each restart length to that at m = 4, by sequence length.](figures/fig8_restart_length.png)

**Figure S2.** Restart length of the walk. Each cell is the ratio of the median at restart length $m\cdot N$ steps to the median at $m=4$, for $N=34$ to 40 (100 runs per cell). Blue cells are cheaper than $m=4$ and red cells costlier.

### S24.5 Post hoc checks (long form of Section 3.3)

This section reports analyses of data already collected, run after a first draft. They were not registered, and we treat all of them as post hoc.

**Seeds without an optimum (the no-optimum test).** Assumption A of Section 2.3 can be checked on the 100-run study. Split the annealing-pool runs at $N=40$, 42, 44 and 46 by whether the pool held an optimum (40, 36, 30 and 32 of 100 runs). Runs with an optimum stop at the first evaluation. For the others, the median of the search alone, divided by the random-start median, is 1.33 (95% interval 0.37 to 5.3), 2.7 (0.29 to 7.2), 0.70 (0.12 to 2.4) and 5.3 (0.77 to 29). No interval excludes 1, and the share of runs finishing within $10^{8}$ evaluations is 0.62, 0.33, 0.34 and 0.50 against 0.67, 0.39, 0.32 and 0.60 for the random start. If non-optimal pools gave no help, the pool median without the seed cost would follow from the share $q$ holding an optimum and the random-start curve: the median is the $(0.5-q)/(1-q)$ quantile of the random-start time. The predicted and observed medians are $5.0\times10^{6}$ and $3.7\times10^{6}$ at $N=40$, $1.3\times10^{7}$ and $1.4\times10^{7}$ at 42, $4.2\times10^{7}$ and $3.3\times10^{7}$ at 44, and $7.0\times10^{6}$ and $1.5\times10^{7}$ at 46, each inside the bootstrap interval of the other. The data are consistent with A, within the resolution of 100 runs; they cannot show it exactly, and the intervals are wide.

**A best case for the pool size.** Take the same mixture model with the empirical random-start curve and let the number of samples vary. The best median charged total is $2.2\times10^{7}$ at $N=40$ (one sample, no gain), $1.1\times10^{8}$ at 42 ($4.6\times10^{4}$ samples) and $1.7\times10^{8}$ at 44 ($7.0\times10^{4}$ samples), against random-start medians of $2.2\times10^{7}$, $3.7\times10^{8}$ and $5.0\times10^{8}$. The pool of $10^{5}$ samples that we ran had observed charged medians of $1.8\times10^{8}$ and $2.9\times10^{8}$ at 42 and 44, so within the model the best charged total would be about a third of the random-start median, and still 5 to 7 times the walk's.

**Tails and fixed budgets.** At $N=42$ and 44 fewer than 90% of random-start and pool runs reach the optimum under the cap, so the 90% quantile is beyond the cap and the mean is undefined. The share of runs reaching the optimum within $10^{9}$ evaluations is 0.62 and 0.60 for the random start (300 runs each), 0.72 and 0.64 for the pool, and 1.00 and 1.00 for the walk (100 runs each).

**Pooled quantum ratio.** The six per-length ratios of Section 3.5 combine, with inverse-variance weights on the log scale, to 0.86 (95% interval 0.72 to 1.03; Cochran $Q=5.7$ on 5 degrees of freedom). A gain larger than 28% is excluded, a loss larger than 3% is excluded, and no gain is established. A single length of 100 runs per arm can detect a ratio of 1.9 or more with 80% power, and the pooled test a ratio of 1.3 or more, so the per-length intervals of Table 6 are uninformative about gains below 1.9. Neither the pooled ratio nor the equivalence margin was registered. *Withdrawn:* the seeded ratios and medians in this paragraph used pools whose shots were not independent. Section S34 gives the reason and the corrected values.

**Break-even cost per sample.** For the circuit pools the break-even cost of Section 2.3 is $c^{*}=2.2$, 1.2, 1.2, 0.91, 0.36 and 0.78 evaluations per sample at $N=27$ to 32. This is 8% of $N$ at 27 and 1% to 4% of $N$ at 28 to 32. At the convention of one evaluation per sample the pool pays at $N=27$ to 29 and fails at 30 to 32 (Table 6). Under the convention of $N$ evaluations per sample, one full-sequence evaluation, it fails at every length by a factor of 12 to 86. These values use the random-start medians of the first 100 runs. With the medians of Section S34 they are 2.0, 1.5, 1.0, 0.78, 0.29 and 0.77, and the factor at $N$ evaluations per sample is 13 to 105.

**Wall-clock cost per evaluation.** The counts above treat every evaluation alike. We also made a timing run (single laptop core, one Numba build, five repeats after warm-up, no tuning; Online Resource 1, Section S22). It gives about 22, 27 and 33 ns per counted MTS evaluation at $N=30$, 40 and 50; 36, 42 and 49 ns per annealing proposal; and 214, 284 and 371 ns for one full-sequence energy evaluation. An annealing proposal therefore costs about 1.6 MTS evaluations in time, so charging a sample as $40N+1$ evaluations understates its time cost by that factor. A full-sequence energy costs about 10 MTS evaluations, against the $N$ that the per-qubit convention charges. Pricing the annealing seed by time would raise the charged ratio of the pool at $N=42$ from 0.74 to about 1.1, above 1, and would leave it below 1 at $N=44$ (about 0.5); these are point estimates. These figures belong to our code on one machine and say nothing about other implementations or about hardware shots.

**Finite-sample intervals for $p$.** The 95% Clopper-Pearson intervals (Clopper and Pearson 1934) of the optimum probability are $6.3\times10^{-6}$ ($3.8$ to $9.9\times10^{-6}$) at $N=40$, $6.0\times10^{-6}$ ($3.6$ to $9.5\times10^{-6}$) at 42 and $4.7\times10^{-6}$ ($2.6$ to $7.8\times10^{-6}$) at 44, and $1.0\times10^{-6}$ ($0.2$ to $2.9\times10^{-6}$) at $N=45$ with three optima in all. They treat the $3\times10^{6}$ samples of a length as independent draws and so ignore variation between replicates. They are narrower than the factor of 30 of the predicted intervals in Table S41, which came from extrapolating over even lengths.

**The blind forecast against simple alternatives.** The registered forecast of $T_0$ for the odd lengths was too low by a factor of about 50 ($10^{1.7}$) at both $N=41$ and 45. A geometric mean of the two even neighbours is no better ($10^{-1.7}$ at both). Scaling the walk's median at the same length by the mean even-length ratio of random start to walk is better but still low, by $10^{-0.8}$ at $N=41$ and $10^{-1.1}$ at $N=45$. So is the neighbour mean times the walk's own odd-to-even factor ($10^{-0.8}$ and $10^{-1.2}$). The even-length medians of the random start are not monotone in $N$ (for example $5.0\times10^{8}$ at $N=44$ and $1.8\times10^{7}$ at $N=46$), and a fit through them cannot carry to odd lengths. We therefore treat ANVIL as a retrospective criterion that is evaluated from measured $p$ and $T_0$, not as a forecast of $T_0$.

### S24.6 Closest published work

**Table S31.** Closest published work and how this paper differs.

| Work | What it provides | What this paper adds or changes |
|---|---|---|
| Gomez Cadavid et al. (2026) | Quantum-enhanced MTS, seeds from circuit samples; time to solution against a random start at $N=27$ to 37 | Charges the seed cost, adds classical seeds and a walk bar, and measures the noiseless circuit at $N=27$ to 32 against an energy-matched classical control |
| Gallardo, Cotta and Fernández (2009) | Memetic tabu search for LABS, the search used here | Used unchanged as the downstream search |
| Bošković, Brglez and Brest (2017) | Self-avoiding-walk solvers and runtime predictions for LABS | Our walk follows the idea, with a restart length chosen on other lengths; compared with seeded MTS with the seed cost charged |
| Brest and Bošković (2018) | A solver for odd lengths with high merit factors | Not reimplemented; named as a stronger bar than ours |
| Packebusch and Mertens (2016) | Exact optimal energies up to $N=66$ | Source of the optima at $N\ge36$ |
| Rønnow et al. (2014), Albash and Lidar (2018) | Definitions and cautions for scaling claims against the best classical solver | The walk bar and the charged comparison apply that standard to seeded search |
| Luby, Sinclair and Zuckerman (1993) | Optimal restart policies for Las Vegas algorithms | Gives the converse of the cost criterion against a restarted search under assumption A (Section 2.3) |
| Gomes et al. (2000) | Heavy-tailed run times of randomized search | The case in which that converse can fail |

### S24.7 Claims and evidence

Table S32 lists each claim of the paper with its evidence, whether it was registered, and whether it is resolved.

**Table S32.** Claims, evidence and status.

| Claim | Evidence | Registered or post hoc | Status |
|---|---|---|---|
| An annealing pool cuts the median TTS by a factor of 6 to 20 at $N=40$, 42 and 44 when the seed cost is left out | 100-run study (Tables 2 and 3) | Registered | Resolved; at 44 it is 5 when a second run is pooled |
| With the seed cost charged, the pool is cheaper only at $N=42$ and 44 | Table 3 | Registered | Unresolved once the second run is pooled |
| $\ln2\cdot c/p+c+K<T_0$ is sufficient for the pool to pay in the median | Section 2.3 | Argument, no data needed | Holds |
| $\ln2\cdot c/p<T_0$ is necessary under assumptions A and B | Section 2.3; direct check of A (Section 3.3) | Argument; check post hoc | Conditional; A is consistent with the data, with wide intervals; B fails on LABS from about $N=40$ (Section S27) |
| Under A and B, a seed source pays only if it beats the search when run alone | Section 2.3 | Argument, no data needed | Conditional on A and B |
| The optimum probability can be predicted for unseen sizes | Blind LABS test (3 of 3), maximum cut and spin glass (16 of 16) | Registered | Held, with wide intervals |
| The random-start time can be extrapolated from even to odd LABS lengths | Blind LABS test | Registered | Failed, about 50 times too low |
| The charged sign at the odd LABS lengths | Blind test, long cap (Table S41) | Registered, cap amended | Unresolved |
| The sign of the predicted ratio holds across instances | Ten instances per size (Section 3.3), 32 of 32 decidable | Registered | Resolved, but partly mechanical |
| A stand-alone walk costs 0.05 to 0.40 of the random-start median at $N=40$ to 44 | Section 3.4 | Registered | Resolved at 42 and 44, not at 40 |
| On maximum cut and the spin glass the walk's ratio varies little between instances and the pool's widely | Section 3.3, 40 instances | Runs registered; variance summary post hoc | Resolved at two sizes |
| The walk and MTS have the same growth base (1.402 and 1.401) | Fit over $N=27$ to 37 | Fit | Not resolved: the interval is 1.366 to 1.439 |
| One circuit sample is 130 to 390 times as likely to be optimal as a uniform one | Noiseless simulation, $N=27$ to 32 | Registered to $N=30$ | Resolved for the simulation |
| The circuit pool gives no gain over an energy-matched pool | Section 3.5; pooled ratio 0.87 (0.74 to 1.03) | Registered | Unresolved; a gain below about 1.3 is not excluded |
| An evolved seeder beats the random start | Held-out test, three lengths | Registered rule | Not shown; one search only |
| Hardware encodes the circuit above a scrambled control | Garnet and Emerald, $N\le12$ | Registered | Not shown beyond $N=5$ |

### S24.8 Limitations (long form of Section 5.1)

**Instances and replicates.** Each length has one instance, so a growth base cannot be separated from the difficulty of the individual lengths, and the results here are not a scaling law. Intervals reflect run and replicate variance only. The time to solution at $N=48$ and 50 is beyond the budget of $2\times10^{9}$ evaluations. The ceiling test at $N=36$ to 50 uses 30 replicates per length, so the intervals of neighbouring lengths overlap. The second independent run covers $N=42$ and 44 only, and the pool's speed-up at $N=40$ and 46 has one master seed.

**Our implementation and the comparison with the published study.** The MTS is our own implementation with our readings of unspecified details, so our TTS may differ from the published quantity, and the relation of our evaluation count to theirs is unknown. Our random-start baseline is censored for $N\ge34$, and its growth base of 1.401 is a lower bound that agrees with the published 1.37 only within a tolerance band we chose. We compare with the open author version of Gomez Cadavid et al. (2026). The main text of the journal version was behind a subscription, so we do not know whether it contains a classical-seeded arm or other numbers. The two closest studies (Machiraju and Sreekuttan 2026; Senge 2026) have no journal version that we could find.

**Seed generators and cost.** The annealing temperatures for the $40N$ (primary) and $400N$ budgets were taken from a development grid in which most settings already reached the optimum at $N=24$, so they were chosen by list order among ties and are not tuned. The charged comparison has no verdict once the second run is included, and it depends on counting one annealing proposal as one evaluation. The annealing cost in accepted moves is in Section S28. The one-annealing-sample probabilities used at $N=16$ to 20 come from a single random stream.

**Criterion, walk and program search.** The bar curve rests on 30 replicates of $10^5$ samples per length, so the counts of optimal samples at $N\ge40$ are small (3 to 19 of $3\times10^{6}$) and $p$ is uncertain by a large factor. The LABS blind test has three lengths, each a single instance. With the registered cap, fewer than half the runs reached the optimum. After rerunning the missed runs at a cap of $6\times10^{9}$ the sign is scoreable at two of three lengths and resolved at neither, and at $N=43$, after a second rerun to $3\times10^{10}$, only the pool reaches its median, against the predicted sign. The converse of the criterion against the plain random start holds only under assumptions A and B; A is consistent with the data but not shown, and B fails on LABS from about $N=40$ (Section S27). The predicted $R$ was optimistic in size on every problem. Our own walk implementation uses a length tuned on three other lengths and one master seed at each length. The program search used one model, 39 scored model programs and a development set of three lengths with 20 runs each, so its fitness is noisy. The best program was 0.03 to 0.4 better than the next candidates and the baselines, which is within what 20 runs can move. One master seed drives the held-out comparison of the frozen program. Statements about what evolved seeders can or cannot do are limited to that one search.

**Other problems.** Maximum cut and the spin glass use one random 3-regular graph per size in Section 3.3, so a size is one instance there; Section 3.3 repeats two sizes on ten instances each. The registered pool was oversized relative to the criterion, which made the registered sign test uninformative; the sized pool that replaces it was added after seeing that result and is post hoc. Four blind sizes per problem give 8 sign trials, and the 6 of 8 that matched include no case far from break-even that failed, but the sample is small. We tested sparse graphs of one degree and one coupling type, and the findings need not carry to dense or weighted instances.

**Quantum side.** The quantum circuit was run only in noiseless simulation at $N=27$ to 32, which is an upper bound for a device, and on hardware only at $N\le12$ on two devices with one angle and one Trotter step. The simulation rests on our reading of the operator of Gomez Cadavid et al. (2026), on one angle chosen on $N=22$ to 26 and on the sequential term order rather than the order of a compiled circuit. We ran the seeded search at $N=27$ to 32 with 100 runs per arm and a random-start median that varies by a factor of 4 across those lengths, so only a large effect could have been resolved. Lengths 31 and 32 were run after the first four and were not separately registered, and $N=33$ to 37 were not run. The earlier matched table in noiseless simulation uses the exact exponential of the operator at a smaller angle than the hardware angle, with three random-sign draws and $N\le20$. Gate counts at $N=27$ are extrapolated. This study therefore neither supports nor refutes the published growth rate at $N=27$ to 37, and Online Resource 1 lists these and the remaining departures.

**Registration and reporting.** An audit of the first registration found gaps: a power simulation that was not written, an evaluation script first committed after the data, no hash of the raw arrays, and a narrow reproducibility check. These gaps do not change the outcome of any registered check, and each is described in Online Resource 1, Section S1. Later studies were registered before their runs and followed their registrations except where Online Resource 1 says otherwise (Section S7). The scoring of the studies in Sections 3.3 and 3.4 was first done with an exponential fit of the censored times and then redone with the registered Kaplan-Meier estimator; the numbers in this paper are the registered ones. The long-cap rerun and the sized-pool arm were added after the first results and are labelled as such.

### S24.9 Likely objections

The inequality is elementary, and we do not claim it as a result. It is a geometric-sampling bound put in the language of restart theory (Luby et al. 1993). Our contribution is the accounting that it forces on a published comparison, its reading as a solver-against-solver test, a bar curve for one generator, and a prediction test that partly failed. Charging the seed cost is standard practice in benchmarking, but the quantum-seeding comparison we answer did not do it, and charging it turns a factor of 6 to 20 into no resolved gain at $N=42$ and 44 and a loss at 40. The paper is not a result about quantum advantage in general: the circuit was simulated without noise at $N=27$ to 32 and run on hardware only at $N\le12$, so a device with matched controls remains the open experiment. Each LABS length is a single instance; the other two problems add ten instances at two sizes, where the walk's ratio varies little between instances and the pool's varies widely. The charged sign at the odd LABS lengths is unresolved, and the power statement of Section 3.3 says which effects the data could not have shown. Without assumptions the criterion gives only a sufficient condition, with a slack of one sample and the pool. Under A and B it is also necessary, and it is sufficient without the slack only if A holds with equality.

## S25 Further material moved from the article

### S25.1 Blind predictions table (from Section 3.3)

**Table S33.** Blind predictions of the two inputs on maximum cut (MC) and the $\pm J$ spin glass (SG), measured against predicted: optimum probability $p$ and random-start median $T_0$. All values fall inside the 95% predicted interval.

| $n$ | MC $p$ measured / predicted | MC $T_0$ measured / predicted | SG $p$ measured / predicted | SG $T_0$ measured / predicted |
|---|---|---|---|---|
| 110 | $1.4\times10^{-2}$ / $1.2\times10^{-2}$ | $2.8\times10^{5}$ / $1.7\times10^{5}$ | $4.8\times10^{-3}$ / $1.0\times10^{-2}$ | $5.8\times10^{5}$ / $1.9\times10^{5}$ |
| 150 | $5.0\times10^{-3}$ / $1.8\times10^{-3}$ | $6.1\times10^{5}$ / $7.8\times10^{5}$ | $1.8\times10^{-3}$ / $1.1\times10^{-3}$ | $8.9\times10^{5}$ / $1.1\times10^{6}$ |
| 190 | $6.6\times10^{-5}$ / $2.7\times10^{-4}$ | $4.5\times10^{6}$ / $3.6\times10^{6}$ | $2.1\times10^{-5}$ / $1.2\times10^{-4}$ | $1.1\times10^{7}$ / $7.0\times10^{6}$ |
| 230 | $1.3\times10^{-4}$ / $4.1\times10^{-5}$ | $5.1\times10^{6}$ / $1.6\times10^{7}$ | $1.5\times10^{-5}$ / $1.2\times10^{-5}$ | $1.2\times10^{7}$ / $4.3\times10^{7}$ |

### S25.2 Walk medians by length (from Section 3.4)

The median is $2.9\times10^{5}$ at $N=27$, $2.0\times10^{5}$ at 30, $1.7\times10^{6}$ at 33, $2.0\times10^{6}$ at 36, $4.4\times10^{6}$ at 37, $4.9\times10^{6}$ at 38, $7.5\times10^{6}$ at 40, $2.1\times10^{7}$ at 42, $2.5\times10^{7}$ at 44, $1.6\times10^{7}$ at 46 and $7.1\times10^{7}$ at 50. The 100 runs reach the optimum at every length except $N=43$ (96).

### S25.3 Simulation details (long form of Section 3.5)

Current hardware cannot run the circuit at the lengths of the published study, so we simulated it. The state is $|+\rangle^{N}$ followed by one first-order Trotter step of the counterdiabatic operator of Gomez Cadavid et al. (2026) with $\ell=1$, in our reading of its Eq. 7. All amplitudes stay real, the arithmetic is double precision, and the simulator matches a dense product of the same terms exactly at $N=6$, 8 and 10. The circuit that a compiler produces for the hardware applies the terms in another order and differs from ours by up to 0.013 in amplitude at $N=6$; we simulate the sequential order. The angle $\theta=-0.002$ was chosen on $N=22$, 24 and 26 from four values by the geometric mean of the gain in optimum probability over uniform sampling (52, against 23, 15 and 4.9 for the other three). We then used it unchanged at $N=27$ to 32. The design, the two hypotheses and the rule for falsifying them were registered before any run at these lengths (Online Resource 1).

### S25.4 Limits of the noiseless simulation (long form of Section 3.5)

Section 3.5 has three limits. First, it is an upper bound for this circuit on a device: the simulation has no gate error, and the hardware runs of Section 3.5 lost the signal at $N=6$ on one device and showed none at $N=9$ to 12 on the other. Second, it rests on our reading of the operator of Gomez Cadavid et al. (2026), with one angle chosen on shorter lengths and a fixed term order, so a different reading or angle could move $p$ by a factor we did not measure. Third, the seeded search covers six lengths, one instance each. Section S34 has 1,000 runs per arm there and the optimum probability at longer lengths.

### S25.5 Post hoc checks (long form of Section 3.3)

**Pooled quantum ratio.** The six ratios of Section 3.5 combine, with inverse-variance weights on the log scale, to 0.86 (95% interval 0.72 to 1.03; Cochran $Q=5.7$ on 5 degrees of freedom). No gain is established. The pooled test can detect a ratio of 1.3 or more with 80% power, and a single length only 1.9 or more. *Withdrawn:* the seeded ratios and medians in this paragraph used pools whose shots were not independent. Section S34 gives the reason and the corrected values.

**Cost per sample.** The break-even cost of a circuit sample is 2.2, 1.2, 1.2, 0.91, 0.36 and 0.78 evaluations at $N=27$ to 32 with the medians of the first 100 runs, so at $N$ evaluations per sample the circuit pool fails at every length by a factor of 12 to 86 (13 to 105 with the medians of Section S34). In a timing run on one laptop core an annealing proposal cost about 1.6 MTS evaluations in time. Pricing the annealing seed by time would raise the pool's charged ratio at $N=42$ from 0.74 to about 1.1 and leave it below 1 at $N=44$ (about 0.5).

**The optimum probability and the forecast.** The 95% Clopper-Pearson intervals (Clopper and Pearson 1934) for $p$ are $3.8$ to $9.9\times10^{-6}$ at $N=40$, $3.6$ to $9.5\times10^{-6}$ at 42, $2.6$ to $7.8\times10^{-6}$ at 44 and $0.2$ to $2.9\times10^{-6}$ at 45. The blind forecast of $T_0$ at the odd lengths was about 50 times too low, and simpler alternatives built from neighbouring lengths or from the walk were also too low. We therefore treat ANVIL as a criterion to be evaluated from measured $p$ and $T_0$, and not as a forecast of $T_0$. Further checks on pool size and on tails are in Online Resource 1.

### S25.6 Instance ranges (long form of Section 3.3)

Between instances of one size the inputs of the criterion vary by a factor of 2 to 16 from lowest to highest. The optimum probability ranges from $2.9\times10^{-3}$ to $2.2\times10^{-2}$ on maximum cut at $n=110$ and from $2.5\times10^{-4}$ to $4.0\times10^{-3}$ at $n=150$, and the random-start median from $1.5\times10^{5}$ to $6.0\times10^{5}$ and from $6.3\times10^{5}$ to $3.0\times10^{6}$. The spin glass spans $1.8\times10^{-3}$ to $2.9\times10^{-2}$ and $6.0\times10^{-4}$ to $4.0\times10^{-3}$ for $p$, and $1.3\times10^{5}$ to $7.3\times10^{5}$ and $7.4\times10^{5}$ to $1.7\times10^{6}$ for $T_0$. Across the ten instances the geometric standard deviation of $p$ is a factor of 1.8 to 2.8. The earlier single instance lies inside the middle 80% of the ten new values for both inputs in three of the four cells. On maximum cut at $n=150$ it was atypical, with a higher $p$ and a lower $T_0$ than all ten new instances (registered endpoint E1).

## S26 Long forms of passages shortened in the article

The passages below are the longer text behind shortened parts of the article, in article order. Section, table and figure numbers without the prefix S, and reference numbers in square brackets, are those of the article.

### S26.1 Search, arms and time to solution (Section 2.1)

Our MTS follows the description in Gomez Cadavid et al. (2026): population $K=100$, single-point crossover with probability $0.9$, mutation probability $1/N$, tournament size 2, a tabu walk with length drawn uniformly from $[N/2,3N/2]$, offspring replacing a uniformly random individual, and a stop at the certified optimum. Several details are not given in that paper. We fixed them from our reading before any data were seen: the counting convention (one count per full-sequence energy of a candidate, including every neighbour scanned in a tabu step), the tabu tenure interval, the aspiration rule and the number of replicates. TTS is the number of evaluations until the optimum is first reached. A run that reaches the cap is right-censored at the cap. Every arm feeds the same search and differs only in where the initial population comes from (Figure 1).

Two designs were used. For $N=27$ to $37$ each arm has 30 replicates (distinct initial pools), each with 100 independent MTS seeds, and a cap of $2\times10^{8}$ evaluations. The median TTS of each replicate is summarized by the 0.50 quantile across replicates, and the growth base $\kappa$ is $\exp(\beta)$ from an unweighted least-squares fit of $\log$ TTS on $N$. Intervals come from a two-stage bootstrap (replicates, then seeds; 5000 resamples; Efron 1979). For $N=40$ to $50$ each arm has 100 independent runs per length, each run with its own seed pool, and a cap of $2\times10^{9}$ evaluations. Medians are Kaplan-Meier medians (Kaplan and Meier 1958) with bootstrap intervals over runs (2000 resamples); a median beyond the cap is reported as a lower bound. Binomial shares carry Wilson intervals (Wilson 1927).

### S26.2 Registration and checks (Section 2.2)

The protocol was committed to the project repository before any code or run, and each later study in Section 3 was registered in the same way before its data were drawn (Online Resource 1, Sections S1, S2 and S9). The baseline check requires the growth base of the random start to lie in $[1.29, 1.45]$, a tolerance we chose around the published 1.37. The ceiling rule drops a seeded arm at any length where at least half the replicates already start from an optimum, and an arm left with fewer than seven lengths is descriptive only. Random streams derive from a fixed master seed through NumPy `SeedSequence`.

### S26.3 Cost criterion, bar curve and blind test (Section 2.3)

To measure $p$ we ran the annealing generator of Section 2.1 for 30 replicates of $10^5$ samples at each length from $N=22$ to 50 except 39, 47 and 49 ($3\times10^{6}$ samples per length) and counted exact optima. The blind test used $N=41$, 43 and 45, with optimal energies 108, 109 and 118 from Packebusch and Mertens (2016). Before any run at those lengths we fitted $\log_{10}p$ on $N=36$ to 46 over even lengths, and $\log_{10}T_0$ on the random-start medians at $N=40$ to 46 over even lengths (Table 2), with $t$ intervals, and committed the resulting predictions of $p$, $T_0$ and $R$. The test is 100 runs each of the random start and the annealing pool per length, a cap of $2\times10^{9}$ evaluations and a master seed not used before. Four scores were registered. Two concern the inputs: the optimum probability and the measured $T_0$, each inside its predicted interval. Two concern the sign: the observed charged ratio on the predicted side of 1, and a link test of whether $R$ computed from the measured $p$ and $T_0$ lies on the observed side of 1.

### S26.4 Walk, program search and other problems (Sections 2.4 to 2.6)

The walk follows the stochastic solver of Bošković et al. (2017), which organizes the search as self-avoiding walk segments with random restarts and was reported to dominate a memetic tabu search on odd lengths. That solver is restricted to skew-symmetric sequences; ours searches all $2^N$ sequences, so it is comparable with the MTS of Section 2.1 and with the quantum-seeded search. It starts from a uniformly random sequence and moves, at each step, to the best single-flip neighbour that the current walk has not visited; ties are broken at random, and visited sequences are tracked with a 64-bit hash of the sign pattern. After $L=mN$ steps, or when no unvisited neighbour is left, it restarts from a new random sequence. It counts one evaluation per neighbour energy, the same unit as the MTS tabu step, and has no seed cost. We chose $m$ from $\{1,4,16\}$ on $N=34$, 36 and 38 (30 runs per cell, cap $2\times10^{8}$) by the mean over lengths of $\log_{10}$(median charged total / share reaching the optimum). We then ran 100 walks at each of $N=40$, 42 and 44 with a cap of $2\times10^{9}$.

To test whether the criterion is specific to LABS we repeated its design on two other problems. Each uses one random 3-regular graph per size, with the same search, the same counting and the same annealing generator (40 proposals per spin, temperature from 2.0 to 0.2). Maximum cut is the first, written as the energy $E=\sum_{(i,j)}s_is_j$ over edges (the minimum is the number of edges minus twice the maximum cut). A $\pm J$ spin glass is the second, $E=\sum_{(i,j)}w_{ij}s_is_j$ with $w_{ij}=\pm1$ drawn with equal probability. The exact optimum of every graph was proven by constraint programming, and we checked the solver against brute force on an 18-spin graph of each kind. The fit set is $n=60$ to 200 in steps of 20: $p$ from 30 replicates of $10^5$ samples per size, the random-start median $T_0$ from 100 runs (cap $2\times10^{9}$), and 100 self-avoiding walks of Section 2.4 with $m=4$ and no tuning. We fitted $\log_{10}p$ and $\log_{10}T_0$ by least squares on $n$, predicted both at the blind sizes $n=110$, 150, 190 and 230 with $t$ intervals, and wrote the predictions with a time stamp and a hash on the compute node before any blind run started. In the blind phase we repeated the measurements at the new sizes on new graphs. The registered pool is the one used in the LABS study (the 100 lowest distinct of $10^5$ annealing samples). Because that pool is far larger than the $\ln2/p$ samples the criterion prices, we added, after seeing the first result and without registration, a pool of $\lceil\ln2/p_{\rm pred}\rceil$ samples, 100 runs per size. The sample count is fixed from the predicted $p$ so that it does not depend on the blind measurements. We report it as a post hoc test.

### S26.5 Random start, ceiling and diverse pools (Section 3.1)

The random start grows at a base of 1.401, and a uniform seed lowers it to 1.336 while making the runs slower. The fit for the random start has a bootstrap 95% interval of $[1.388, 1.415]$ and $R^2=0.841$, inside the registered band. The published value for this classical search is 1.37 (Gomez Cadavid et al. 2026); we call the two compatible in the sense of the baseline check only. At $N\ge34$ four cells contain runs that did not reach the optimum under the cap, so 1.401 is also a lower bound. Other fits (a second counting convention, the 0.10 and 0.90 quantiles, $N=27$ to $35$, weights) give 1.355 to 1.415 (Online Resource 1). The bootstrap interval reflects run and replicate variance only. The eleven-point fit has a residual standard deviation of 0.51 in log TTS and a slope standard error of 0.049, so a naive $t$ interval for the base is wider, about $[1.25, 1.56]$. Median TTS grows from about $4\times10^{5}$ evaluations at $N=27$ to about $5\times10^{6}$ at $N=37$ (Table S40).

At $N=27$ to 37 annealing seeds are exact optima in most replicates, so the comparison with them is descriptive only. The best of $10^5$ annealing samples was the optimum in all 30 replicates for $N=27$ to $34$, and in 97%, 83% and 93% at $N=35$, 36 and 37 (Table S40). The other annealing budgets and the tabu-walk seeds behave alike (Online Resource 1, Section S3). By the ceiling rule every cell of these arms is a ceiling cell and no arm has seven usable lengths, so we fit no growth base for any annealing arm. At the primary budget the MTS stage has a median TTS of 1 evaluation because the seed is already optimal, which says nothing about scaling. The mean TTS is higher, $3.2\times10^{6}$, $2.4\times10^{7}$ and $1.2\times10^{7}$ at $N=35$, 36 and 37, because one to five replicates start from a non-optimal seed.

The ceiling ends near $N=40$ (Table S37). We ran the same annealing generator at $N=36$ to 50 with 30 replicates per length. The share of replicates whose best sample is optimal falls from 28 of 30 at $N=36$ and 21 of 30 at $N=38$ to 8 of 30 at $N=40$, and to 3 of 30 and 2 of 30 at $N=48$ and 50. The sequence is not monotone (14 of 30 at $N=42$), and the intervals of neighbouring lengths overlap, so we do not give an exact crossing length. An earlier test with 10 replicates per length, which these 30 contain, had given 0 of 10 at $N=48$ and 50.

A diverse annealing pool shortens the search at $N=40$, 42 and 44, and the effect at 44 is smaller in a second independent run; at longer lengths no difference is resolved (Table 2, Figure 2). An earlier pilot put $K$ copies of one sequence into the population, with 10 replicates, and found no effect that could be resolved (Online Resource 1, Section S3). The registered study that followed gives each run its own pool of the $K=100$ lowest-energy distinct sequences, with 100 independent runs per arm and length.

A second independent run (another master seed, 100 runs per arm) at $N=42$ and 44 gives a ratio of 0.03 (0.00 to 0.34) at 42 and 0.55 (0.07 to 4.48) at 44. At 44 the random-start median is $3.5\times10^{8}$ in the second run against $6.3\times10^{8}$ in the first, and the annealing-pool median is $1.9\times10^{8}$ against $3.3\times10^{7}$. Pooled over the two runs (200 per arm) the ratios are 0.03 (0.01 to 0.26) at 42 and 0.21 (0.05 to 0.67) at 44. The speed-up at 42 repeats. At 44 the first run overstated it: the pooled ratio is four times larger than 0.05, and the second run alone does not resolve it.

We do not report a growth base as a result. The registered fit over the uncensored lengths $N=40$ to 46 gives 1.02 (0.86 to 1.28) for the random start, 1.29 (1.00 to 10.3) for the annealing pool and 1.06 (0.89 to 1.27) for the uniform pool. The random-start medians are not monotone in $N$ ($6.3\times10^{8}$ at 44 against $1.8\times10^{7}$ at 46). Each length is a single instance whose difficulty varies, and a bootstrap over runs does not cover that variation, so the fit says nothing about how the search scales.

### S26.6 Seed cost, circuit seeds and the criterion (Sections 3.1, 3.3 and 3.5)

Counting the seed cost removes most of the resolved advantage of the pool. At $N=27$ to 37 the annealing seed costs $1.08\times10^{8}$ to $1.48\times10^{8}$ evaluations (Table S40), far above the random-start median and more than half the cap of $2\times10^{8}$ evaluations at every length. The registered charged comparison was therefore declared uninformative before any data, since that cap rules out its precondition. At $N=40$ to 46 the annealing pool costs $1.6\times10^{8}$ to $1.8\times10^{8}$ evaluations per run. Added to its median, the total is about $1.6\times10^{8}$, $1.8\times10^{8}$, $2.1\times10^{8}$ and $2.0\times10^{8}$ at $N=40$, 42, 44 and 46, against random-start medians of $2.2\times10^{7}$, $2.5\times10^{8}$, $6.3\times10^{8}$ and $1.8\times10^{7}$ (Figure S3 shows $N=40$, 42 and 44). An annealing sample costs $40N+1$ evaluations on our counting convention, and the time of one proposal against one evaluation is in Section S22.

Table 3 gives bootstrap intervals for the ratio of the pool's charged median to the random-start median. Charging the cost favors the pool if the upper limit is below 1 and the random start if the lower limit is above 1. In the 100-run study the pool is favored at $N=44$ only (0.33, interval 0.20 to 0.89). At $N=42$ the point value is 0.74 and the interval contains 1, and at $N=40$ and 46 the random start is favored. In the second run both intervals at $N=42$ and 44 contain 1, and so do the pooled intervals (0.49 and 0.56). The pool's charged median is therefore below the random start's at $N=42$ and 44, but no charged verdict survives when the second run is included.

Under the second counting convention (one count per accepted move) we find the speed-up unchanged: rerunning the same runs gives ratios of 0.17, 0.06 and 0.05 at $N=40$, 42 and 44 without the seed cost, the same as in Table 3. A charged comparison in that convention needs the annealing cost in accepted moves, which is now measured (Section S28). With the cost left at $10^5(40N+1)$ proposals the charged ratio is above 1 at all three lengths (12 to 288), but that mixes two conventions and is not a result.

Where a random-start median $T_0$ exists, $R$ lies close to the charged ratio observed in the 100-run study: 8.0 against 7.55 at $N=40$, 0.78 against 0.74 at 42, 0.42 against 0.33 at 44 and 15.2 against 10.92 at 46. This is a consistency check and not a test. The optimum probability comes from separate runs, but $T_0$ and the observed ratio come from the same runs, and the ratios were known when the criterion was written down. The criterion's reading is that the pool pays at $N=42$ and 44, where $T_0$ is above the cost of drawing a pool, and does not pay at $N=40$ and 46, where the random start is quick.

### S26.7 Walk scaling and other problems (Sections 3.3 and 3.4)

The walk has no seed and needs no population. With the seed cost charged, it lies below every seeded arm of this paper at $N=42$ and 44 (Tables 2 and 3). The annealing pool's charged median is 8 to 17 times the walk's in each independent set of 100 runs at $N=42$ and 44. In the pooled 300 runs it is 8.6 (95% interval 5.8 to 12.1) and 11.6 (7.7 to 18.9) at the two lengths. With the seed cost left out, the pool's median is below the walk's only in point estimate at $N=40$ and 42 (ratios 0.62 and 0.52, intervals 0.08 to 1.05 and 0.17 to 2.6). It is above it at $N=44$ (4.5, 1.1 to 11.7). The data show no pool advantage over the walk even without the seed cost. This post hoc comparison uses medians from different studies, each with its own bootstrap interval. A seeder should therefore be compared with this walk, since a seeded MTS that beats the random start can still lose to it.

To see whether this is a difference of scale or of growth, we ran 100 walks at every length from $N=27$ to 50 except 39, 47 and 49 (2,100 runs, cap $2\times10^{9}$, a master seed not used before; Figure S5). The 100 runs reach the optimum at every length except $N=43$ (96), and the medians are plotted in Figure S5 and listed in Online Resource 1, Section S25. The growth base of the median, from a least-squares line of its logarithm on $N$ with a two-stage bootstrap, is 1.402 (1.366 to 1.439) over $N=27$ to 37, the same as the 1.401 of the random-start MTS over those lengths. It is 1.380 (1.369 to 1.394) over $N=27$ to 50 and 1.195 (1.174 to 1.233) over $N=38$ to 50. The last value is not a better scaling: odd lengths cost 5 to 20 times more than their even neighbours (the median is $1.1\times10^{8}$ at $N=41$ and $4.2\times10^{8}$ at $N=43$, against $2.1\times10^{7}$ at 42 and $2.5\times10^{7}$ at 44). The base is dominated by instance difficulty at each length. We therefore find a constant-factor gain over the random-start MTS (1.2 to 2 times at $N=34$ to 37 and 2.5 to 20 times at $N=40$ to 44) and no sign of a better growth rate.

The registered pool, the 100 lowest of $10^5$ annealing samples, costs $4.4\times10^{8}$ to $9.2\times10^{8}$ evaluations here, far above every random-start median, and loses at all eight sizes with charged ratios of 69 to 1590 (all intervals above 1). The registered sign (random start better) was therefore right in all eight, but this says little, because that pool is oversized by design. The sized pool of $\lceil\ln2/p_{\rm pred}\rceil$ samples, added after seeing this, is the one the criterion prices (Table S42, Figure 4). With it the sign of the predicted $R$ is right at 3 of 4 sizes on each problem. At $n=110$, where the predicted $R$ is 1.4 and 1.6, close to 1, the pool is as costly as the random start on maximum cut (0.89, 0.79 to 1.29) and cheaper on the spin glass (0.57, 0.47 to 0.72). The other sizes show the random start ahead with ratios of 3.7 to 4.5 at $n=150$ and 190, and of 31 and 43 at $n=230$. The observed ratios are 1.3 to 3.6 times the predicted $R$ at $n=150$ and 230 and 0.67 to 0.83 times it at $n=190$, so the criterion gets the direction right and predicts the size of the loss only roughly. The self-avoiding walk costs 0.26 to 0.34 of the random start on maximum cut at every size (all intervals below 1) and 0.36 to 0.81 on the spin glass, with intervals that contain 1 at $n=190$ and 230. A single graph is used per size, so the sizes are not replicates of one distribution.

### S26.8 Quantum seeds and the energy-matched control (Sections 3.3 and 3.5)

The probability that one circuit sample is an exact optimum, computed over all $2^{N}$ states, is 130 to 390 times the uniform value and falls from $3.9\times10^{-6}$ at $N=27$ to $7.3\times10^{-7}$ at $N=32$ (Table 6). The mean energy of a sample is 0.53 to 0.61 standard deviations below the uniform mean. We price a pool from these samples with the most generous charge, one evaluation per shot ($c=1$), and compare $\ln2/p+1+100$ with the random-start median $T_0$. We measured the median at each length in the seeded-search study below. The quantum pool's price is 0.45, 0.80 and 0.81 of $T_0$ at $N=27$ to 29, so the bar is cleared there, and 1.10, 2.76 and 1.28 at $N=30$ to 32, so it is missed. This falsifies, at $N=27$ to 29, the registered hypothesis that the pool fails the bar at every length. The measured median at $N=31$ ($3.0\times10^{5}$) is low for its length, which accounts for the 2.76. Over $N=27$ to 32 the price grows with base 1.47 and the measured medians with base 1.13, against 1.40 for the random start over $N=27$ to 37, and six single-instance lengths cannot separate these. With one evaluation per qubit for each shot ($c=N$) the price is 12 to 86 times $T_0$ at every length. The price is 6.6 to 13 times lower than that of the annealing pool at the same length, which comes from the charge of about 1,000 evaluations per annealing sample against one per shot.

We ran the seeded search at $N=27$ to 32 with 100 runs per arm; lengths 31 and 32 were run after the first four, with the same code, cap and master seed. A quantum run draws 1,000 shots, keeps the 100 lowest-energy distinct ones as the initial population and charges 1,000 evaluations for the draw; the random-start arm uses the same code and cap ($2\times10^{8}$). All 200 runs per length reached the optimum. The charged median of the quantum arm is 0.66, 1.12, 0.68, 1.10, 0.78 and 0.91 times the random start's (geometric mean 0.86). Every interval contains 1 (Table 6, Figure 5b), so the registered hypothesis that the interval lies above 1 is not supported and no gain is resolved either. The pool held an optimum in 0 or 1 of 100 runs at each length, which is why the search has little to use. The random-start medians themselves vary by a factor of 4 across these six lengths (1.9 to $7.5\times10^{5}$), so the comparison has limited resolving power at 100 runs. *Withdrawn:* the seeded ratios and medians in this paragraph used pools whose shots were not independent. Section S34 gives the reason and the corrected values.

Section 3.3 used one random instance per problem and size. To see how much the verdict depends on that instance, we registered a replication before running it (Online Resource 1, Section S20). It uses ten new random 3-regular instances for each problem at $n=110$ and 150. The exact optimum was proven by CP-SAT for all 40. Each instance has 30 replicates of $10^{5}$ annealing samples for $p$, 100 random-start runs, 100 walks and a sized pool of $\lceil\ln2/\hat p\rceil$ samples with the instance's own $\hat p$ and 100 runs (cap $2\times10^{9}$; 13,240 runs in all). All 4,000 random-start and 4,000 pool runs reached the optimum.

Between instances of one size the optimum probability and the random-start median vary by a factor of 2 to 16 from lowest to highest (ranges in Online Resource 1, Section S25). The earlier single instance lies inside the middle 80% of the ten new values for both inputs in three of the four cells. On maximum cut at $n=150$ it was atypical, with a higher $p$ and a lower $T_0$ than all ten new instances (registered endpoint E1).

A post hoc random-effects summary separates variation between instances from variation between runs. For the charged ratio of the sized pool, the pooled ratio is 1.27 (95% interval 1.08 to 1.49) on maximum cut at $n=110$, 2.99 (2.23 to 4.00) at $n=150$, and 1.43 (1.09 to 1.87) and 2.13 (1.74 to 2.59) on the spin glass. The spread between instances, as the standard deviation of the log ratio, is 0.23, 0.46, 0.42 and 0.31, and between-instance variation makes up 82% to 98% of the total variance, so instances of one size differ far more than the run-level error would allow. The walk ratio behaves differently: it pools to 0.42 (0.38 to 0.47), 0.38 (0.34 to 0.42), 0.43 (0.39 to 0.47) and 0.35 (0.29 to 0.41), with a between-instance spread of 0.20 or less, and none at all on maximum cut. The size of the pool's ratio therefore depends strongly on the instance, while the walk's varies little. Across the 40 instances the log of the predicted $R$ and the log of the observed ratio correlate at 0.9997, an agreement that is largely mechanical, since a sized pool usually ends within its first pass (Sections S20 and S23), and not an independent confirmation.

The comparison of Section 3.5 sets the circuit pool against the random start, so it cannot say whether the circuit offers anything beyond low energy. We registered a control for that (Online Resource 1, Section S21). For each of the 100 runs at each length from $N=27$ to 32, we took the energies of that run's 1000 circuit shots and drew 1000 classical sequences with exactly the same multiset of energies, from a reservoir of $2\times10^{6}$ uniform and $2\times10^{6}$ annealed sequences. The control pool (arm E) is the 100 lowest distinct of these, charged 1000 like the circuit pool. Energies missing from the reservoir were replaced by the nearest available one, about once per 1000 draws. A second control (arm U) takes the 100 lowest of 1000 uniform sequences. All other settings are those of Section 3.5.

The matching worked: one pool in 100 held an optimum at $N=27$, 30, 31 and 32 and none at 28 and 29, for the circuit and for the energy-matched pools alike, and none of the uniform pools did. Charged medians of the circuit pool against the energy-matched pool give ratios of 0.84, 1.27, 0.66, 1.20, 0.72 and 0.97 at $N=27$ to 32, and every 95% interval contains 1 (0.50 to 1.01 at $N=29$ is the closest). Pooled over the six lengths, the ratio is 0.87 (0.74 to 1.03; Cochran $Q=8.3$ on 5 degrees of freedom). Against the random start, the energy-matched pool gives 0.78 to 1.09 and the uniform best-of-1000 pool 0.72 to 1.42, with every interval containing 1. So the control finds no sign that the circuit's structure helps beyond its energies, and no sign that its energies help the search either. As the power statement of Section 3.3 says, the pooled test cannot exclude a gain below 1.3. *Withdrawn:* the seeded ratios and medians in this paragraph used pools whose shots were not independent. Section S34 gives the reason and the corrected values.

### S26.9 Discussion, limitations and use (Sections 4 and 5)

The blind tests show where the criterion is weak. It predicted the LABS optimum probabilities at unseen lengths but missed the random-start time by a factor of about 50. On maximum cut and the spin glass, with the fit and the extrapolation inside one family of instances, both inputs fell inside their intervals, and a sized pool had the predicted sign at 6 of 8 sizes. The likelier source of the LABS failure is therefore the extrapolation across even and odd lengths, with one instance each, although the problem families differ in other ways too. The criterion is useful for seeing which of two quantities decides the sign. It is not an accurate forecast.

Senge (2026) reports a growth base of 1.274 for uniform seeds against 1.375 for random starts, with seeded runs slower at every length. Our uniform seed gives 1.336 against 1.401, the same direction with a smaller gap; the counting unit, the number of replicates and the censoring differ. The journal version of Gomez Cadavid et al. (2026) states in its appendices that the absolute time to solution of the quantum-seeded search lies above that of MTS at $N=27$ to 37, so its advantage lies in the growth rate. Our uniform seed shows the same pattern through a different seed. This is a case of a weak baseline (Lipton and Steinhardt 2019; Musgrave et al. 2020; Hooker 1995), and the remedy is to add the cheapest classical alternative that works and to report its cost (Rønnow et al. 2014; Heim et al. 2015; Albash and Lidar 2018).

On the quantum side, one circuit sample is 130 to 390 times as likely to be optimal as a uniform one, so the circuit does carry information about the optimum. At one evaluation per shot a pool of circuit samples costs less than the random start at $N=27$ to 29 and more at 30 to 32. The seeded search shows no resolved gain, and with intervals of about $\pm40\%$ it can neither support nor contradict a growth base of 1.24. These are upper bounds for a device, since the hardware lost the signal at very small $N$. The closest hardware study (Machiraju and Sreekuttan 2026) reaches a similar picture with a pruned circuit on two superconducting processors.

**Criterion, walk and program search.** Counts of optimal samples at $N\ge40$ are small (3 to 19 of $3\times10^{6}$). On LABS the blind test has three lengths, and its sign is unresolved even after the cap was raised. The converse of the criterion holds only under assumption A, which is consistent with the data but not shown; against the plain random start it also needs assumption B, which fails on LABS from about $N=40$ (Section S27). The predicted $R$ was optimistic in size on every problem. The program search used one model and 42 scored programs, so it says little about what other searches could find.

Before a seeded speed-up is claimed, we suggest that a report give $p$ with a finite-sample interval (Clopper and Pearson 1934) and $c$ with its counting convention. It should also state $T_0$ with an interval that allows for censoring, together with $K$, $S_q$, $R$ and $c^{*}$. The report should then give the share of runs in which the pool already held an optimum and the result of the no-optimum test of Section 2.3. As the outcome we would ask for the charged ratio of the seeded search to the random start with an interval, and the cost of the best stand-alone classical search under the same counting. Where the sample cost has no common unit with the search, as for a circuit shot, it should be reported under more than one price.

## S27 Restarted random start and the checks of assumptions A and B (P87r)

**Registration.** The restarted-baseline study was registered in `docs/phases/p87r-restarted-baseline.md` and pushed before any run with its master seed (20270022). The registration states that the cutoff was chosen by looking at saved runs, gives the medians those runs predicted, and lists the four predictions scored in Section 3.2 of the article.

**Runs.** The search, its settings and its counting are those of the plain random start. After every $10^{7}$ evaluations the population is discarded and a new random pool and a new search seed are drawn. Every block is charged, including the 100 evaluations that score its pool. The total cap is $2\times10^{9}$. All 900 runs (nine lengths, 100 each) are in Online Resource 3 with the script.

**Medians and intervals.** Medians are Kaplan-Meier medians, and intervals come from 10,000 bootstrap resamples over runs. For the price of the annealing pool the count of optimal samples is also resampled, from a gamma distribution with shape equal to the count plus one half. The plain random start pools the 100-run study, its second-seed repeat and the held-out study at $N=42$ and 44, the first and last of these at $N=40$, the blind runs with the long cap at $N=41$, 43 and 45, and the 100-run study at $N=46$, 48 and 50.

**Check of assumption B.** For each cell of 100 random-start runs with a median $T_0$ we computed the largest excess, for $t\le T_0$, of the observed share of finished runs over $1-2^{-t/T_0}$. Its distribution under an exponential run time comes from 20,000 simulated samples of the same size. The test is one-sided and uncorrected for the number of cells; all nine rejections at $N\ge40$ have $p<0.001$. Its power against a Weibull run time with a falling success rate is about 0.67 at shape 0.7 and 0.37 at shape 0.8, so a mild departure in the graph problems could go unseen.

**Check of assumption A by early success.** Annealed pools with no optimum are compared with random starts by the share of searches that finish within $10^{7}$ evaluations: 41 of 122 against 73 of 200 at $N=40$, 11 of 82 against 15 of 100 at 41, 39 of 191 against 60 of 300 at 42, 4 of 88 against 0 of 100 at 43, 26 of 216 against 45 of 300 at 44, 9 of 84 against 12 of 100 at 45, and 14 of 68 against 34 of 100 at 46. The Mantel-Haenszel odds ratio, stratified by length, is 0.87 (95% interval 0.69 to 1.10). The cutoff of $10^{7}$ was taken from the restart study and the check is post hoc.

**Break-even price with a head start.** Suppose that the random-start time is exponential with median $T_0$, and that a pool of $S$ samples with no optimum shortens it by a factor $\rho$. The charged median falls below $T_0$ when $Sa+\ln2\,(T_0-Sc)/(\rho T_0)>\ln2$, which rearranges to the two-part price of Section 3.5. A simulation with $\rho=0.5$ and 0.8 returned charged medians within 0.3% of $T_0$ at that price.

**Search of the literature.** For this revision we searched OpenAlex, open repositories and the open web on 22 December 2026 for work on LABS solvers, quantum-seeded heuristics, classical controls for hybrid methods, restart theory, run-time distributions and the cost of initialization. We found no earlier study that charges a quantum or annealed seed against a restarted baseline on LABS. The search was not systematic, and articles behind subscriptions were read only as abstracts.

## S28 Cutoff and counting unit of the restart study (post hoc)

**Shorter cutoffs.** Every block of a restarted run is an independent draw of the plain search up to $10^7$ evaluations. For a cutoff $\tau\le10^7$ let $q(\tau)$ be the share of blocks that finish by $\tau$. The predicted median for that cutoff is $\tau\ln2/(-\ln(1-q(\tau)))$. Table S35 gives it relative to the prediction at $10^7$, from the 900 runs of Section S27. Intervals come from 4,000 bootstrap resamples over runs. No new run was made, and cutoffs above $10^7$ cannot be read from these data.

**Table S35.** Predicted median for shorter cutoffs over the predicted median at $10^7$ evaluations, with 95% intervals.

| $N$ | $10^6$ | $2\times10^6$ | $3\times10^6$ | $5\times10^6$ | $7\times10^6$ |
|---|---|---|---|---|---|
| 40 | 0.76 (0.51 to 1.36) | 0.85 (0.62 to 1.25) | 0.85 (0.66 to 1.14) | 0.87 (0.74 to 1.06) | 0.98 (0.87 to 1.14) |
| 41 | 0.87 (0.55 to 1.75) | 1.04 (0.74 to 1.73) | 1.04 (0.79 to 1.49) | 0.95 (0.80 to 1.17) | 0.95 (0.84 to 1.08) |
| 42 | 0.61 (0.42 to 1.01) | 0.70 (0.52 to 0.99) | 0.75 (0.60 to 0.98) | 0.80 (0.69 to 0.95) | 0.86 (0.79 to 0.96) |
| 43 | 0.72 (0.48 to 1.26) | 0.84 (0.61 to 1.26) | 0.86 (0.69 to 1.21) | 1.03 (0.85 to 1.29) | 0.94 (0.84 to 1.06) |
| 44 | 0.89 (0.57 to 1.80) | 0.64 (0.49 to 0.88) | 0.79 (0.63 to 1.05) | 0.85 (0.73 to 1.02) | 0.88 (0.80 to 0.98) |
| 45 | 0.82 (0.53 to 1.53) | 0.84 (0.62 to 1.24) | 0.82 (0.65 to 1.09) | 0.90 (0.77 to 1.10) | 0.98 (0.87 to 1.12) |
| 46 | 1.07 (0.68 to 2.38) | 1.22 (0.85 to 2.01) | 1.00 (0.77 to 1.39) | 0.94 (0.79 to 1.15) | 0.90 (0.81 to 1.02) |
| 48 | 0.68 (0.46 to 1.28) | 0.75 (0.57 to 1.13) | 0.85 (0.67 to 1.13) | 0.90 (0.76 to 1.10) | 0.95 (0.86 to 1.09) |
| 50 | 1.73 (0.94 to 5.20) | 1.03 (0.73 to 1.72) | 0.90 (0.70 to 1.24) | 0.92 (0.78 to 1.13) | 1.03 (0.91 to 1.19) |

**Cost in accepted moves.** We measured the number of accepted moves in 20,000 annealing samples per length ($40N$ proposals each). It is 11.4, 18.3, 12.4 and 19.1 per sample at $N=40$, 42, 44 and 46, or 0.71%, 1.09%, 0.71% and 1.04% of the proposals. MTS scans 39.0, 41.0 and 43.0 neighbours per accepted move at $N=40$, 42 and 44. The charged ratios in this unit use the second counter of the reruns in Section S9 (100 runs per arm, 10,000 bootstrap resamples).

**Table S36.** Annealing pool over plain random start, charged, in both units. The 95% intervals come from a bootstrap with a different random stream from that of Table 3, so their limits differ slightly.

| $N$ | Run | Evaluations | Accepted moves |
|---|---|---|---|
| 40 | first | 7.55 (3.14 to 10.44) | 2.22 (0.95 to 3.11) |
| 42 | first | 0.74 (0.18 to 1.91) | 0.36 (0.08 to 1.14) |
| 42 | second | 0.43 (0.19 to 1.84) | 0.21 (0.09 to 0.91) |
| 44 | first | 0.33 (0.19 to 0.90) | 0.14 (0.07 to 0.45) |
| 44 | second | 1.06 (0.40 to 5.52) | 0.71 (0.18 to 4.83) |

The saved restart runs hold only the first counter. We therefore convert the ratio $R^{*}$ of the pool price to the restarted median with the accepted moves per sample $m_a$ and the neighbours $\nu$ scanned per accepted move, $R^{*}_{\rm moves}=R^{*}\,m_a\,\nu/(40N+1)$, taking $\nu=N-1$. This gives 3.4 (2.0 to 5.7), 3.2 (1.7 to 5.8), 2.1 (1.1 to 3.9) and 7.5 (3.9 to 15) at $N=40$, 42, 44 and 46. The intervals carry over from Table 4 of the article and ignore the small error in $m_a$ and $\nu$.

## S29 Two tables moved from the article

**Table S37.** Share of 30 replicates whose best of $10^{5}$ annealing samples is an exact optimum (ceiling test of Section S9.3). Its draws are separate from those of the full run in Table S40, which gives 25 of 30 (83%) at $N=36$.

| $N$ | Optimal energy | Optimal seed | Wilson 95% interval | Median gap to optimum |
|---|---|---|---|---|
| 36 | 82 | 28/30 | [0.79, 0.98] | 0 |
| 38 | 87 | 21/30 | [0.52, 0.83] | 0 |
| 40 | 108 | 8/30 | [0.14, 0.44] | 8 |
| 42 | 101 | 14/30 | [0.30, 0.64] | 16 |
| 44 | 122 | 9/30 | [0.17, 0.48] | 8 |
| 46 | 131 | 9/30 | [0.17, 0.48] | 8 |
| 48 | 140 | 3/30 | [0.03, 0.26] | 24 |
| 50 | 153 | 2/30 | [0.02, 0.21] | 16 |

**Table S38.** Self-avoiding walk against the random-start MTS (Kaplan-Meier medians in evaluations; 100 runs per arm, cap $2\times10^{9}$).

| $N$ | Walk, median | Walk, runs reaching optimum | Random start, median | Random start, runs reaching optimum | Ratio, walk / random start (95% interval) |
|---|---|---|---|---|---|
| 40 | $8.7\times10^{6}$ | 100 | $2.2\times10^{7}$ | 96 | 0.40 (0.19 to 1.10) |
| 42 | $1.9\times10^{7}$ | 100 | $1.2\times10^{8}$ | 78 | 0.16 (0.065 to 0.74) |
| 44 | $2.4\times10^{7}$ | 100 | $4.7\times10^{8}$ | 69 | 0.050 (0.024 to 0.10) |

## S30 Material moved from the article (third group)

This section keeps the study log, the detailed tables and the figures that were taken out of the article to shorten it. The numbers on circuit seeds were updated to the corrected runs of Section S34; no other number was changed. Numbers in square brackets refer to the reference list of the article.

**Table S39.** Studies in the article. "Registered" means that the design and the scoring rule were committed before the data were drawn. The last column gives the section of this document with the details, or the section of the article where marked.

| Article section | Study | Size | Status | Details |
|---|---|---|---|---|
| Section 3.1 | Random start, uniform and annealing seeds, $N=27$ to 37 | 30 pools with 100 runs each per arm and length | Registered | S1 to S3 |
| Section 3.1 | Diverse pools, $N=40$ to 50 | 1,800 runs | Registered | S3.5 |
| Section 3.1 | Second independent run, $N=42$ and 44 | 100 runs per arm and length | Registered | S9.5 |
| Section 3.2 | Restarted random start, nine lengths from 40 to 50 | 900 runs | Registered; cutoff chosen on saved runs | S27 |
| Section 3.2 | Restarts with three cutoffs, plain start, walk and annealing price, $N=39$, 47 and 49; growth and diversity runs | 100 runs per arm and length | Registered held-out test | S31 |
| Section 3.2 | Other cutoffs, cost in accepted moves | Saved runs, 20,000 samples per length | Post hoc | S28 |
| Section 3.3 | Bar curve and blind test, $N=41$, 43 and 45 | 100 runs per arm and length | Registered; long-cap reruns post hoc | S11 |
| Section 3.3 | No-optimum test | Saved runs | Post hoc | S24.5, S27 |
| Section 3.3 | Maximum cut and spin glass, 16 blind inputs | 100 runs per arm and size | Registered; sized pool post hoc | S15 |
| Section 3.3 | Ten instances per size | 13,240 runs | Registered; random-effects summary post hoc | S20, S23 |
| Section 3.4 | Self-avoiding walk | 100 runs per length | Registered; comparison across studies post hoc | S12 |
| Section 3.4 | Program-search seeder | 100 runs per arm and length | Registered held-out test | S13 |
| Section 3.5 | Circuit on two processors, $N\le12$ | Device jobs | Registered arm not feasible as designed | S4, S14 |
| Section 3.5 | Exact simulation, $N=27$ to 32 | Exact sums | Registered for 27 to 30; 31 and 32 added later | S19 |
| Section 3.5 | Circuit-seeded search, $N=27$ to 32 | 1,000 runs per arm and length | Registered; replaces a first set of 100 runs | S34 |
| Section 3.5 | Price per shot at $N=33$, 34 and 35 | Exact sums | Registered before the circuit was simulated there | S34 |
| Section 3.5 | Energy-matched control | 1,000 runs per arm and length | Registered; replaces a first set of 100 runs | S34 |
| Section 3.5 | Time per shot | Saved values | Post hoc | S22, S27 |
| Section 3.6 | Trained generative models | 144 models, 3 transferred models, 3,200 runs | Registered; time per sample post hoc | S33 |

**Scaling at $N=27$ to 37.** The random start grows at a base of 1.401 (1.388 to 1.415, $R^2=0.841$) over $N=27$ to 37, inside the registered band and compatible with the published 1.37 [2]. It is a lower bound, since four cells at $N\ge34$ contain unfinished runs. Other fits give 1.355 to 1.415, and a naive $t$ interval over the eleven lengths runs from about 1.25 to 1.56. The uniform seed has a lower base, 1.336 (difference $-0.065$, interval $-0.094$ to $-0.042$), with slower runs: its median is 1.07 to 1.74 times that of the random start at $N=27$ to 36 and equal at 37. Senge [9] reports the same pattern.

**Ceiling.** At these lengths annealing seeds are exact optima in most replicates (Table S40), so a median TTS of 1 evaluation says nothing about scaling and we fit no base. The ceiling ends near $N=40$: the best of $10^5$ samples is optimal in 28 of 30 replicates at $N=36$, 8 of 30 at $N=40$ and 2 of 30 at $N=50$, with ups and downs in between (Table S37).

**Table S40.** Random-start median TTS (evaluations, 0.50 quantile over 30 replicates), share of replicates whose annealing seed is the exact optimum, and annealing seed cost in $10^8$ evaluations. The random start is censored at $N\ge34$.

| $N$ | Random-start median TTS | Annealing seed optimal (%) | Seed cost ($10^8$) |
|---|---|---|---|
| 27 | 391908 | 100 | 1.081 |
| 28 | 213892 | 100 | 1.121 |
| 29 | 310593 | 100 | 1.161 |
| 30 | 229154 | 100 | 1.201 |
| 31 | 254035 | 100 | 1.241 |
| 32 | 744883 | 100 | 1.281 |
| 33 | 1789817 | 100 | 1.321 |
| 34 | 2175371 | 100 | 1.361 |
| 35 | 3225575 | 97 | 1.401 |
| 36 | 3166986 | 83 | 1.441 |
| 37 | 5096486 | 93 | 1.481 |

![Median time to solution with and without seed cost.](figures/fig3_seed_cost.png)

**Figure S3.** Median evaluations to the optimum at $N=40$, 42 and 44 in the 100-run study. Filled symbols exclude the seed cost and open symbols add it. The arms are the random start, the uniform pool and the annealing pool. The random start has no seed cost, and the cost of the uniform pool ($10^{5}$ evaluations) is smaller than the symbol.

**Accepted moves.** The unit matters here. Annealing accepts only 0.7% to 1.1% of its proposals at $N=40$ to 46, while MTS scans about $N$ neighbours for each move it accepts, so counting accepted moves makes the pool much cheaper. In that unit the charged ratios are 2.2 (0.95 to 3.1) at $N=40$, 0.36 (0.08 to 1.1) and 0.21 (0.09 to 0.91) at 42, and 0.14 (0.07 to 0.45) and 0.71 (0.18 to 4.8) at 44 for the first and second runs. The pool then beats the plain random start in one of the two runs at each of 42 and 44. We keep evaluations as the main unit, because rejected proposals take computing time and accepted moves price them at zero. Against a baseline that restarts, the pool is the more expensive route in both units (Section 3.2 of the article).

**Blind test on LABS.** The measured $p$ fell inside its predicted interval at $N=41$, 43 and 45 (Table S41), although the intervals span a factor of about 30 and all three values lie in the lower part. The forecast of $T_0$ failed. It was $8.5\times10^{7}$ to $9.2\times10^{7}$ evaluations, and fewer than half the runs finished under $2\times10^9$. We reran the unfinished runs with a cap of $6\times10^{9}$ (post hoc), which put the medians at $N=41$ and 45 about 50 times above the forecast. The registered interval for $T_0$ was so wide that it contains these values, and we do not count that as a hit. The predicted sign of the charged ratio is not confirmed at either length, since both intervals contain 1. At $N=43$ a registered second rerun to $3\times10^{10}$ left the random-start median unreached while the pool reached its own, again against the predicted sign (Section S11). Section 3.2 of the article gives the reason for the miss: the forecast was close to the cost of a search that does not stall.

**Table S41.** Blind test at $N=41$, 43 and 45 (100 runs per arm; cap $2\times10^{9}$ and, for runs that missed the optimum, $6\times10^{9}$). Predicted values were committed before any run at these lengths.

| $N$ | $p$ predicted (95% interval) | $p$ measured | $T_0$ predicted | $T_0$ measured (long cap) | Pool / random start, charged median ratio (95% interval) | Predicted ratio |
|---|---|---|---|---|---|---|
| 41 | $6.6\times10^{-6}$ ($1.2\times10^{-6}$ to $3.5\times10^{-5}$) | $2.0\times10^{-6}$ | $8.5\times10^{7}$ | $4.4\times10^{9}$ | 1.18 (0.31 to 1.68) | 2.0 |
| 43 | $4.5\times10^{-6}$ ($8.2\times10^{-7}$ to $2.5\times10^{-5}$) | $2.0\times10^{-6}$ | $8.8\times10^{7}$ | not reached by $3\times10^{10}$ | below 1, no interval (Section S11) | 3.0 |
| 45 | $3.1\times10^{-6}$ ($5.0\times10^{-7}$ to $1.9\times10^{-5}$) | $1.0\times10^{-6}$ | $9.2\times10^{7}$ | $4.7\times10^{9}$ | 0.60 (0.24 to 1.63) | 4.4 |

**Maximum cut and spin glass.** Both inputs fell inside their predicted intervals in all 16 blind cases, 8 per problem (Figure S4; values in Section S25). The intervals are up to two orders of magnitude wide and the point forecasts are off by factors up to 4, so the claim is only that a trend fitted from $n=60$ to 200 brackets the next sizes. The registered pool costs $4.4\times10^{8}$ to $9.2\times10^{8}$ evaluations and loses at all eight sizes, as expected from its oversized design. The sized pool, the one the criterion prices, has the predicted sign at 3 of 4 sizes on each problem (Table S42). Near $R\approx1.5$ it matches the random start on maximum cut and beats it on the spin glass; at larger $n$ the random start wins by 3.7 to 43 times.

![Predicted against measured optimum probability and random-start median at the 16 blind sizes.](figures/fig5_calibration.png)

**Figure S4.** Calibration of the blind predictions on maximum cut and the spin glass. (a) Optimum probability per sample and (b) random-start median, predicted (with the 95% interval) against measured. The dotted line marks equal values.

**Table S42.** Post hoc test with the sized pool, and the walk, against the random start (Kaplan-Meier medians of the charged total; 100 runs per arm; ratios with 95% intervals). $S$ is the number of annealing samples in the pool and $R$ the predicted ratio.

| Problem | $n$ | $S$ | Predicted $R$ | Pool / random start | Walk / random start |
|---|---|---|---|---|---|
| MC | 110 | 56 | 1.43 | 0.89 (0.79 to 1.29) | 0.28 (0.24 to 0.47) |
| MC | 150 | 375 | 2.88 | 3.69 (3.08 to 4.70) | 0.26 (0.20 to 0.43) |
| MC | 190 | 2,526 | 5.40 | 4.46 (3.81 to 5.23) | 0.34 (0.24 to 0.63) |
| MC | 230 | 17,005 | 9.68 | 30.8 (27.8 to 42.0) | 0.27 (0.19 to 0.42) |
| SG | 110 | 67 | 1.58 | 0.57 (0.47 to 0.72) | 0.36 (0.26 to 0.47) |
| SG | 150 | 633 | 3.32 | 4.28 (3.36 to 4.71) | 0.60 (0.45 to 0.81) |
| SG | 190 | 6,009 | 6.52 | 4.39 (3.81 to 4.70) | 0.81 (0.62 to 1.10) |
| SG | 230 | 57,036 | 12.2 | 43.4 (39.0 to 56.0) | 0.75 (0.55 to 1.08) |

**Growth of the walk.** To separate scale from growth, we ran 100 walks at every length from $N=27$ to 50 except 39, 47 and 49 (Figure S5). The growth base over $N=27$ to 37 is 1.402 (1.366 to 1.439), the same as that of the random-start MTS. The lower base over $N=38$ to 50 (1.195) is not a better scaling, because odd lengths above $N=40$ cost 2.4 to 20 times more than their even neighbours and instance difficulty dominates the fit. The walk is cheaper by a constant factor and shows no sign of a better rate.

![Median evaluations of the walk against sequence length, even and odd lengths, with the fitted growth.](figures/fig6_walk_scaling.png)

**Figure S5.** Median evaluations to the optimum of the self-avoiding walk at $N=27$ to 50 (100 runs per length). Even lengths are circles and odd lengths triangles; the dashed line is the growth base 1.40 fitted over $N=27$ to 37.

**Device runs.** The registered quantum arm could not run as designed, because the best of $10^5$ uniform samples was already optimal at $N=20$. One Trotter step on a superconducting processor (Garnet, from IQM Quantum Computers) lowered the mean energy against a sign-scrambled control at $N=5$ ($z=10.7$) and showed no signal at $N=6$ to 8. On a second device (IQM Emerald) the encoded and scrambled circuits could not be told apart at $N=9$, 10 and 12.

**Error-corrected devices.** For an error-corrected device these budgets are out of reach at these lengths. Published estimates take about 1 µs for one surface-code cycle and about 170 µs for one Toffoli gate [44, 45], so a single cycle already takes 23 to 154 times the whole time budget per shot (6.5 to 44 ns at $N=27$ to 32; Section 3.5 of the article). Amplitude amplification would need about $\pi/(4\sqrt p)$, or 370 to 920, rounds, while the whole random-start search takes 4 to 17 ms, room for about 25 to 100 Toffoli gates in series. This agrees with the general finding that quadratic speedups are unlikely to pay on early fault-tolerant hardware [44, 45, 46].

**Break-even time with a head start.** A seed might also pay by a real head start, that is, by a failure of A. If a pool of $S$ shots without an optimum shortens an exponential search by a factor $\rho$, the break-even time per shot is

$$\tau_q<\tau_c\left[\rho\,\frac{a\,T_0}{\ln2}+(1-\rho)\,\frac{T_0}{S}\right].$$

With $S=1000$ and the pooled ratio of 0.98 (Section S34), the second term is 0.10 to 0.32 µs, and at 0.92, the lower end of its 95% interval, 0.37 to 1.2 µs. Even a seed that ended the search at once ($\rho=0$) could cost at most 5 to 16 µs per shot, less than the 20 to 80 µs that a recent device study [40] leaves between shots for qubits to relax. These figures concern $N\le32$ and this circuit. At larger $N$ the outcome depends on how fast $p$ falls compared with how fast $T_0$ grows.

**Published sampling costs.** The solver reading of Section 2.3 also applies to published sampling costs. In noiseless simulation the cost of sampling a LABS optimum grows as $1.46^N$ for depth-12 QAOA [5] and about $1.40^N$ (1.20 to 1.66) for the pruned circuit of Machiraju and Sreekuttan [4], while the base for memetic tabu search is 1.34 to 1.40 in the study of Gomez Cadavid et al. [2] and in our runs. If A and B hold and the cost of one shot grows only polynomially, a sampler whose cost grows faster than the search cannot pay as its seeder at large $N$, however cheap a shot is. The QAOA figure lies above the search, and the interval for the pruned circuit is too wide to decide. These are fits at small $N$ from different studies, so this is a consequence to test. It does not cover QAOA with quantum minimum finding, reported at $1.21^N$ [5].

## S31 Restart test at lengths not used to choose the cutoff (P87t)

**Registration.** The study was registered in `docs/phases/p87t-heldout-restart.md` before any run at the registered cells, with master seed 20270031. No run of any arm had been made at $N=39$, 47 or 49 before. The code is `experiments/p87t/heldout_runs.py`; it uses the search, the evaluation counting and the annealing generator of the earlier studies.

**Design.** At $N=39$, 47 and 49 there were 100 runs per arm, with a cap of $2\times10^{9}$ evaluations: the plain random start, the restarted random start with cutoffs $3\times10^{6}$, $10^{7}$ and $3\times10^{7}$ on separate random streams, and the walk with $m=4$. The probability $p$ comes from $3\times10^{6}$ annealing samples per length. The optimal energies are 99, 135 and 136 (Packebusch and Mertens 2016). At $N=27$ to 37 there were 100 restarted runs per length with the cutoff $10^7$. At $N=41$, 42, 45 and 46 there were 50 plain runs each to $1.01\times10^{8}$ evaluations, and the mean pairwise Hamming distance per site of the population was recorded along the way. The accepted moves of annealing are in Section S28. The 2,906 cases took 41 core hours. They ran on two machines, and the 38 cases that ran on both gave identical results.

**Predictions and outcome.** All six held.

- H1: at $N=47$ and 49 the interval of the ratio of the restarted to the plain median lies below 1. No prediction was made at 39.
- H2: the price of an annealing pool is above the restarted median at all three lengths.
- H3: at $N=47$ and 49 the medians for the two other cutoffs are within a factor of 2 of that for $10^7$.
- H4: the walk's median is within a factor of 3 of the restarted one at all three lengths.
- H5: the interval of the growth base of the restarted search over $N=27$ to 37 contains 1.401. It is 1.393 (1.361 to 1.429, $R^2=0.836$).
- H6: among runs at $N=41$ and 45 unfinished by $10^8$ evaluations, the median distance at $10^8$ is below 0.25. It is 0.015 (72 runs).

**Table S43.** Results at $N=39$, 47 and 49. Medians are Kaplan-Meier medians in evaluations; brackets are 95% intervals from 10,000 bootstrap resamples. All restarted runs and all walks reached the optimum. $k$ is the number of optimal annealing samples. At $N=49$ the plain median is beyond the cap, and the ratio is formed with unfinished runs set to the cap.

| $N$ | Restarted median | Plain runs at optimum | Plain median | Restarted / plain | $k$ | $R^{*}$ | Cutoff $3\times10^6$ / $10^7$ | Cutoff $3\times10^7$ / $10^7$ | Walk / restarted |
|---|---|---|---|---|---|---|---|---|---|
| 39 | $2.0\times10^{7}$ | 65/100 | $6.3\times10^{8}$ | 0.032 (0.013 to 0.2) | 30 | 5.4 (3.5 to 9.1) | 0.87 (0.58 to 1.4) | 1.6 (0.96 to 2.6) | 0.53 (0.36 to 0.81) |
| 47 | $5.9\times10^{7}$ | 52/100 | $1.5\times10^{9}$ | 0.039 (0.023 to 0.33) | 10 | 6.7 (3.6 to 14) | 0.94 (0.53 to 1.3) | 1.19 (0.81 to 1.6) | 0.72 (0.54 to 1.04) |
| 49 | $1.4\times10^{8}$ | 25/100 | beyond $2\times10^{9}$ | at most 0.071 (0.047 to 0.097) | 8 | 3.6 (1.8 to 8.1) | 0.72 (0.5 to 1.2) | 1.3 (0.69 to 2.1) | 0.77 (0.54 to 1.18) |

**Table S45.** Diversity of the population: median over unfinished runs of the mean pairwise Hamming distance per site, after the given number of evaluations. Random sequences have 0.5.

| $N$ | Runs unfinished at $10^8$ | $10^3$ | $10^5$ | $10^6$ | $10^7$ | $3\times10^7$ | $10^8$ |
|---|---|---|---|---|---|---|---|
| 41 | 35/50 | 0.500 | 0.498 | 0.489 | 0.462 | 0.009 | 0.018 |
| 42 | 36/50 | 0.500 | 0.498 | 0.491 | 0.478 | 0.021 | 0.014 |
| 45 | 37/50 | 0.500 | 0.497 | 0.491 | 0.483 | 0.016 | 0.009 |
| 46 | 23/50 | 0.500 | 0.499 | 0.490 | 0.417 | 0.013 | 0.004 |

**Table S46.** Restarted random start at $N=27$ to 37 (100 runs per length, all reached the optimum): median evaluations and the number of runs that went past the first block.

| $N$ | Median | Runs past $10^7$ |
|---|---|---|
| 27 | $3.3\times10^{5}$ | 0 |
| 28 | $1.9\times10^{5}$ | 0 |
| 29 | $2.8\times10^{5}$ | 0 |
| 30 | $2.5\times10^{5}$ | 0 |
| 31 | $2.2\times10^{5}$ | 0 |
| 32 | $7.6\times10^{5}$ | 2 |
| 33 | $1.6\times10^{6}$ | 6 |
| 34 | $2.3\times10^{6}$ | 16 |
| 35 | $3.7\times10^{6}$ | 27 |
| 36 | $2.5\times10^{6}$ | 18 |
| 37 | $3.8\times10^{6}$ | 26 |

**Growth over the whole range (post hoc).** With the runs of Section S27, a fit over the 23 lengths from $N=27$ to 50 except 38 gives 1.361 (1.349 to 1.374). The interval covers run variance only.

## S32 The program-search seeder against the restarted baseline (post hoc)

**Comparison.** The held-out runs of Section S13 are compared with the restarted runs of Section S27 at the same lengths (100 runs per arm, separate studies, 2,000 bootstrap resamples). The seed cost is $3.9\times10^5$ to $4.3\times10^5$ evaluations per run.

**Table S44.** Charged median of the frozen program over that of the restarted random start, as run, and predicted when both searches are cut at $10^7$ evaluations and blocks are independent.

| $N$ | Program, median | Restarted, median | Ratio | Predicted ratio, both restarted |
|---|---|---|---|---|
| 40 | $1.4\times10^{7}$ | $1.4\times10^{7}$ | 0.97 (0.65 to 2.6) | 1.2 (0.79 to 1.9) |
| 42 | $3.8\times10^{8}$ | $2.7\times10^{7}$ | 14 (4.7 to 37) | 1.2 (0.67 to 2.5) |
| 44 | $1.6\times10^{8}$ | $3.7\times10^{7}$ | 4.2 (1.6 to 11) | 0.91 (0.44 to 1.9) |

**Cost of the program search.** The search made 75 model calls, and 39 of them returned a program that was scored with 20 runs at each of $N=34$, 36 and 38. The log keeps, for every program and length, the share of runs that reached the optimum, the median charged total and the mean seed cost, but not the total evaluations. A run that missed the optimum used its full cap of $2\times10^8$ evaluations, and at least half the runs used the median or more. This gives a lower bound of $3.0\times10^{10}$ evaluations and an upper bound of $2.4\times10^{11}$ for the 39 programs. The script is `experiments/p87u/llm_vs_restart.py`.

## S33 Trained generative models as priced seeds (P87u)

**Registration.** The study was registered in `docs/phases/p87u-generative-seeds.md` on 26 December 2026, before any model was trained at a test length. The code is `experiments/p87u/gen_seed.py` and the scoring script, written before any result was seen, is `experiments/p87u/score_p87u.py`.

**Models and data.** The transformer has three layers, four heads and width 192, and reads the position from both ends, so one set of weights applies to any length. The Born machine is a real matrix-product state of bond dimension 16. The training data are annealing samples with $40N$ proposals each. All optimal sequences are removed, the lowest-energy 10% (transformer) or 2% (Born machine) is kept, one sequence per symmetry class, and the eight symmetric images are added. A tenth of the symmetry classes is held out for early stopping. Sizes (width 64 or 192; bond dimension 16 or 48) and fractions (2% or 10%) were chosen on $N=24$ and 26 by the mean of $\log_{10}p$. The transferred transformer was trained on $10^5$ samples at each length from $N=20$ to 26, with optima kept, at a data cost of $6.4\times10^{8}$ evaluations. Its probabilities at the test lengths are computed with unchanged weights.

**Exactness.** Both models assign an exact probability to each sequence. At $N=10$ the probabilities of all sequences sum to 1 and samples follow them. At $N=27$ to 32 the optimal set agrees with full enumeration. At $N=36$ and 40 it is the set met by $1.6\times10^{6}$ long annealing runs, so $p$ is a lower bound there.

**Predictions and outcome.**

- L1: both models raise $p$ over uniform sampling at every length from 27 to 32 ($S=10^5$). Held for the transformer; failed for the Born machine, whose median $p$ is 0.89 times the uniform value at $N=27$.
- L2: with the data charged, no model of the same length has a price below the random-start median at $N=27$ to 32, for any $S$. Held.
- L3: one model sample is less likely to be an optimum than one annealing sample at $N=27$ to 32. Held.
- L4: the pooled charged ratio of each model to the random start over $N=27$ to 32 has an interval that includes 1. Held: 0.92 (0.78 to 1.14) for the transformer and 1.01 (0.83 to 1.22) for the Born machine.

No prediction was made for the comparison with the circuit or for the transferred model.

**Table S47.** Probability that one sample is an optimum, median of three replicates, by the number $S$ of annealing samples used for training.

| $N$ | Model | Uniform | $S=10^3$ | $S=10^4$ | $S=10^5$ |
|---|---|---|---|---|---|
| 27 | Transformer | $3.0\times10^{-8}$ | $3.2\times10^{-8}$ | $2.2\times10^{-5}$ | $4.8\times10^{-5}$ |
| 28 | Transformer | $3.0\times10^{-8}$ | $2.0\times10^{-8}$ | $3.3\times10^{-6}$ | $5.0\times10^{-5}$ |
| 29 | Transformer | $1.5\times10^{-8}$ | $1.6\times10^{-8}$ | $3.1\times10^{-6}$ | $5.4\times10^{-5}$ |
| 30 | Transformer | $1.5\times10^{-8}$ | $2.4\times10^{-8}$ | $8.2\times10^{-6}$ | $1.0\times10^{-4}$ |
| 31 | Transformer | $3.7\times10^{-9}$ | $3.8\times10^{-9}$ | $1.5\times10^{-6}$ | $2.6\times10^{-5}$ |
| 32 | Transformer | $1.9\times10^{-9}$ | $2.4\times10^{-9}$ | $2.3\times10^{-6}$ | $3.1\times10^{-5}$ |
| 36 | Transformer | $1.2\times10^{-10}$ | $2.5\times10^{-10}$ | $3.9\times10^{-8}$ | $5.3\times10^{-7}$ |
| 40 | Transformer | $7.3\times10^{-12}$ | $6.5\times10^{-12}$ | $3.3\times10^{-9}$ | $1.2\times10^{-7}$ |
| 27 | Born machine | $3.0\times10^{-8}$ | $1.1\times10^{-8}$ | $1.2\times10^{-8}$ | $2.7\times10^{-8}$ |
| 28 | Born machine | $3.0\times10^{-8}$ | $3.1\times10^{-8}$ | $6.4\times10^{-8}$ | $2.8\times10^{-7}$ |
| 29 | Born machine | $1.5\times10^{-8}$ | $1.5\times10^{-8}$ | $5.8\times10^{-8}$ | $2.0\times10^{-8}$ |
| 30 | Born machine | $1.5\times10^{-8}$ | $1.7\times10^{-8}$ | $2.7\times10^{-8}$ | $1.7\times10^{-7}$ |
| 31 | Born machine | $3.7\times10^{-9}$ | $3.5\times10^{-9}$ | $3.8\times10^{-9}$ | $2.1\times10^{-8}$ |
| 32 | Born machine | $1.9\times10^{-9}$ | $1.9\times10^{-9}$ | $1.8\times10^{-9}$ | $4.8\times10^{-9}$ |
| 36 | Born machine | $1.2\times10^{-10}$ | $1.1\times10^{-10}$ | $1.2\times10^{-10}$ | $7.8\times10^{-10}$ |
| 40 | Born machine | $7.3\times10^{-12}$ | $7.0\times10^{-12}$ | $7.9\times10^{-12}$ | $1.4\times10^{-11}$ |

**Table S48.** Transformer at $S=10^5$: median and the three replicates, the number of optimal samples removed from each training batch, and the share of its samples that repeat a training sequence. The last columns give the transferred transformer, the circuit and the annealing sample.

| $N$ | Median $p$ | Replicates | Optima removed | Copied | Transferred | Circuit | Annealing |
|---|---|---|---|---|---|---|---|
| 27 | $4.8\times10^{-5}$ | $9.2\times10^{-5}$ / $4.8\times10^{-5}$ / $2.1\times10^{-5}$ | 37/44/34 | 5.5% | $6.2\times10^{-5}$ | $3.9\times10^{-6}$ | $3.2\times10^{-4}$ |
| 28 | $5.0\times10^{-5}$ | $2.3\times10^{-5}$ / $5.0\times10^{-5}$ / $1.3\times10^{-4}$ | 37/55/44 | 6.8% | $4.0\times10^{-5}$ | $4.6\times10^{-6}$ | $4.6\times10^{-4}$ |
| 29 | $5.4\times10^{-5}$ | $1.0\times10^{-5}$ / $5.4\times10^{-5}$ / $9.5\times10^{-5}$ | 32/39/26 | 6.7% | $7.8\times10^{-6}$ | $2.2\times10^{-6}$ | $3.1\times10^{-4}$ |
| 30 | $1.0\times10^{-4}$ | $1.0\times10^{-4}$ / $1.0\times10^{-4}$ / $6.8\times10^{-5}$ | 23/19/25 | 6.5% | $8.3\times10^{-6}$ | $2.2\times10^{-6}$ | $2.6\times10^{-4}$ |
| 31 | $2.6\times10^{-5}$ | $1.7\times10^{-4}$ / $2.5\times10^{-8}$ / $2.6\times10^{-5}$ | 12/19/14 | 1.1% | $2.0\times10^{-6}$ | $8.3\times10^{-7}$ | $1.6\times10^{-4}$ |
| 32 | $3.1\times10^{-5}$ | $1.7\times10^{-6}$ / $4.1\times10^{-5}$ / $3.1\times10^{-5}$ | 11/9/7 | 2.8% | $9.0\times10^{-7}$ | $7.3\times10^{-7}$ | $7.6\times10^{-5}$ |
| 36 | $5.3\times10^{-7}$ | $5.3\times10^{-7}$ / $3.8\times10^{-7}$ / $7.0\times10^{-6}$ | 2/2/3 | 0.1% | $1.3\times10^{-9}$ |  | $3.2\times10^{-5}$ |
| 40 | $1.2\times10^{-7}$ | $1.6\times10^{-7}$ / $9.8\times10^{-8}$ / $1.2\times10^{-7}$ | 0/0/0 | 0.1% | $1.5\times10^{-10}$ |  | $6.3\times10^{-6}$ |

**Table S49.** Prices in evaluations, and time per sample. "Uses" is the number of searches after which the training data are repaid, $D/(T_0-C)$, where $D=S(40N+1)$ is the cost of the $S$ training samples and $C$ the sampling-only price of the model trained on them, taking the $S$ with the fewest uses. The budget is the time per sample below which sampling pays at 22 ns per evaluation.

| $N$ | $T_0$ | Sampling only | With data (best $S$) | Transferred, sampling | Transferred, with data | Uses | Time per sample (µs) | Budget (µs) |
|---|---|---|---|---|---|---|---|---|
| 27 | $4.0\times10^{5}$ | $1.4\times10^{4}$ | $1.1\times10^{7}$ ($10{,}000$) | $1.1\times10^{4}$ | $6.4\times10^{8}$ | 29 | 620 | 0.62 |
| 28 | $2.3\times10^{5}$ | $1.4\times10^{4}$ | $1.1\times10^{7}$ ($10{,}000$) | $1.7\times10^{4}$ | $6.4\times10^{8}$ | 510 | 670 | 0.37 |
| 29 | $3.2\times10^{5}$ | $1.3\times10^{4}$ | $1.2\times10^{7}$ ($10{,}000$) | $8.9\times10^{4}$ | $6.4\times10^{8}$ | 110 | 710 | 0.56 |
| 30 | $2.0\times10^{5}$ | $7.0\times10^{3}$ | $1.2\times10^{7}$ ($10{,}000$) | $8.3\times10^{4}$ | $6.4\times10^{8}$ | 100 | 760 | 0.65 |
| 31 | $2.5\times10^{5}$ | $2.6\times10^{4}$ | $1.3\times10^{7}$ ($10{,}000$) | $3.4\times10^{5}$ | $6.5\times10^{8}$ | 560 | 820 | 0.21 |
| 32 | $6.4\times10^{5}$ | $2.2\times10^{4}$ | $1.3\times10^{7}$ ($10{,}000$) | $7.7\times10^{5}$ | $6.5\times10^{8}$ | 37 | 860 | 0.64 |
| 36 | $2.8\times10^{6}$ | $1.3\times10^{6}$ | $3.2\times10^{7}$ ($10{,}000$) | $5.5\times10^{8}$ | $1.2\times10^{9}$ | 95 | 1,100 | 0.05 |
| 40 | $1.6\times10^{7}$ | $5.9\times10^{6}$ | $1.7\times10^{8}$ ($100{,}000$) | $4.7\times10^{9}$ | $5.4\times10^{9}$ | 15 | 1,400 | 0.06 |

**Table S50.** Seeded search: charged median over that of the random start (95% interval), followed by the number of pools of 100 that held an optimum. The last column gives the runs that reached the optimum for the random start, transformer, Born machine and transferred model.

| $N$ | Transformer | Born machine | Transferred | Runs at optimum |
|---|---|---|---|---|
| 27 | 0.90 (0.54 to 1.46), 2 | 1.09 (0.48 to 1.75), 0 | 0.70 (0.39 to 1.25), 5 | 100/100/100/100 |
| 28 | 0.76 (0.46 to 1.34), 11 | 0.87 (0.62 to 1.31), 0 | 0.66 (0.47 to 1.17), 3 | 100/100/100/100 |
| 29 | 0.98 (0.68 to 1.74), 5 | 0.95 (0.59 to 1.39), 0 | 0.71 (0.46 to 1.34), 1 | 100/100/100/100 |
| 30 | 1.04 (0.69 to 1.46), 9 | 1.02 (0.70 to 1.51), 0 | 1.10 (0.75 to 1.80), 0 | 100/100/100/100 |
| 31 | 0.84 (0.48 to 1.25), 11 | 1.09 (0.72 to 1.75), 0 | 1.29 (0.60 to 1.90), 0 | 100/100/100/100 |
| 32 | 1.02 (0.77 to 1.68), 2 | 1.04 (0.73 to 1.73), 0 | 1.25 (0.79 to 2.00), 0 | 100/100/100/100 |
| 36 | 1.23 (0.77 to 2.10), 1 | 1.00 (0.61 to 1.66), 0 | 0.95 (0.54 to 1.71), 0 | 100/100/100/100 |
| 40 | 1.67 (0.44 to 4.70), 0 | 1.39 (0.49 to 4.31), 0 | 0.80 (0.31 to 2.81), 0 | 96/96/97/96 |

**Runs whose pool held no optimum.** Ratios to the random start for the transformer, the Born machine and the transferred model: $N=27$: 0.90 (0.55 to 1.50), 1.09 (0.49 to 1.75), 0.77 (0.45 to 1.43); $N=28$: 1.01 (0.65 to 1.66), 0.87 (0.62 to 1.32), 0.73 (0.49 to 1.30); $N=29$: 1.15 (0.75 to 1.92), 0.95 (0.60 to 1.38), 0.82 (0.47 to 1.37); $N=30$: 1.17 (0.84 to 1.61), 1.02 (0.70 to 1.51), 1.10 (0.75 to 1.80); $N=31$: 0.92 (0.61 to 1.62), 1.09 (0.72 to 1.78), 1.29 (0.61 to 1.88); $N=32$: 1.04 (0.78 to 1.72), 1.04 (0.73 to 1.71), 1.25 (0.78 to 2.00).

**Cost.** Training took 4.3 hours of GPU time on a shared NVIDIA L4, and the 3,200 searches took 9.2 core hours. Two helper processes ran part of the models and searches with the registered code and seeds; where a case ran twice, one result is kept.

## S34 Corrected circuit-seeded runs, and the price per shot at new lengths (P87v)

**What was wrong.** The simulator of Section S19 returned its shots sorted by basis state, and each run was given 1,000 consecutive shots of the saved file. Within one run, two shots differed in 0.39 to 0.42 of their sites, against 0.5 for unrelated sequences, and about five sites were the same in all 1,000 shots. The pools of the first runs were therefore not pools of independent shots. This affects the seeded ratios of Section S19 and the energy-matched control of Section S21. It does not affect the optimum probabilities, the prices or the time per shot, which come from exact sums over states, nor the trained models of Section S33, which draw new samples for every run. The error was found on 29 December 2026, before any of the new runs, and the first ratios were withdrawn regardless of what the new ones would show.

**New runs.** Shots come in random order from the second simulator described below. There are 1,000 runs per arm and length for the circuit pool (Q), the random start (R), the energy-matched pool (E) and the 100 lowest of 1,000 uniform sequences (U). The search code, the charge of 1,000 evaluations and the cap are unchanged; Q and R have new random seeds. At $N=27$ to 32 every run reached the optimum.

**Table S51.** Medians of the charged total (evaluations), ratios with 95% bootstrap intervals, and the number of pools, of 1,000, that held an optimum in arms Q and E.

| $N$ | Q | R | E | U | Q/R | Q/E | E/R | U/R | Held, Q and E |
|---|---|---|---|---|---|---|---|---|---|
| 27 | $4.02\times10^{5}$ | $3.59\times10^{5}$ | $3.68\times10^{5}$ | $3.48\times10^{5}$ | 1.12 (0.98 to 1.26) | 1.09 (0.97 to 1.24) | 1.02 (0.89 to 1.16) | 0.97 (0.85 to 1.08) | 1, 1 |
| 28 | $2.16\times10^{5}$ | $2.20\times10^{5}$ | $2.12\times10^{5}$ | $2.26\times10^{5}$ | 0.98 (0.85 to 1.13) | 1.02 (0.87 to 1.17) | 0.96 (0.88 to 1.08) | 1.02 (0.91 to 1.14) | 6, 6 |
| 29 | $2.97\times10^{5}$ | $3.25\times10^{5}$ | $3.21\times10^{5}$ | $3.17\times10^{5}$ | 0.91 (0.80 to 1.03) | 0.93 (0.81 to 1.07) | 0.99 (0.86 to 1.11) | 0.97 (0.86 to 1.11) | 0, 0 |
| 30 | $2.38\times10^{5}$ | $2.42\times10^{5}$ | $2.28\times10^{5}$ | $2.45\times10^{5}$ | 0.98 (0.83 to 1.13) | 1.04 (0.90 to 1.19) | 0.94 (0.81 to 1.06) | 1.01 (0.86 to 1.14) | 0, 0 |
| 31 | $2.20\times10^{5}$ | $2.46\times10^{5}$ | $2.52\times10^{5}$ | $2.51\times10^{5}$ | 0.90 (0.78 to 1.03) | 0.87 (0.79 to 1.01) | 1.03 (0.88 to 1.14) | 1.02 (0.89 to 1.14) | 1, 1 |
| 32 | $7.41\times10^{5}$ | $7.33\times10^{5}$ | $7.25\times10^{5}$ | $7.20\times10^{5}$ | 1.01 (0.88 to 1.14) | 1.02 (0.90 to 1.16) | 0.99 (0.86 to 1.11) | 0.98 (0.85 to 1.16) | 1, 1 |
| 33 | $1.73\times10^{6}$ | $1.70\times10^{6}$ | $1.67\times10^{6}$ | $1.68\times10^{6}$ | 1.02 (0.90 to 1.15) | 1.04 (0.91 to 1.19) | 0.98 (0.85 to 1.13) | 0.99 (0.88 to 1.11) | 0, 0 |
| 34 | $2.25\times10^{6}$ | $2.28\times10^{6}$ | $2.24\times10^{6}$ | $2.39\times10^{6}$ | 0.99 (0.86 to 1.14) | 1.01 (0.85 to 1.17) | 0.98 (0.84 to 1.17) | 1.05 (0.91 to 1.21) | 0, 0 |
| 35 | $3.44\times10^{6}$ | $3.23\times10^{6}$ | $3.50\times10^{6}$ | $3.62\times10^{6}$ | 1.07 (0.92 to 1.19) | 0.98 (0.85 to 1.16) | 1.08 (0.91 to 1.21) | 1.12 (0.97 to 1.25) | 0, 0 |

**Table S52.** Ratios pooled over the six lengths $N=27$ to 32, and over $N=33$ to 35 (geometric mean, bootstrap over runs). The last column applies the registered rule: equivalent if the 90% interval lies within 0.80 to 1.25.

| Comparison | Pooled ratio | 90% interval | 95% interval | Equivalent |
|---|---|---|---|---|
| Circuit / random start | 0.980 | 0.931 to 1.025 | 0.924 to 1.033 | yes |
| Circuit / energy-matched | 0.992 | 0.951 to 1.041 | 0.944 to 1.050 | yes |
| Energy-matched / random start | 0.988 | 0.938 to 1.025 | 0.931 to 1.034 | yes |
| Uniform best 100 of 1,000 / random start | 0.996 | 0.947 to 1.038 | 0.939 to 1.047 | yes |
| Circuit without an optimum in the pool / random start | 0.984 | 0.934 to 1.025 | 0.926 to 1.036 | yes |
| Circuit / random start, $N=33$ to 35 | 1.023 | 0.960 to 1.089 | 0.948 to 1.100 | yes |
| Circuit / energy-matched, $N=33$ to 35 | 1.009 | 0.940 to 1.085 | 0.928 to 1.100 | yes |
| Energy-matched / random start, $N=33$ to 35 | 1.014 | 0.941 to 1.089 | 0.928 to 1.105 | yes |
| Uniform best 100 of 1,000 / random start, $N=33$ to 35 | 1.051 | 0.985 to 1.118 | 0.970 to 1.134 | yes |

**The margin.** The margin of 0.80 to 1.25 was fixed before these runs but after the faulty ratios had been seen. The 90% interval of the main comparison would also pass a margin of 10% either way (0.90 to 1.11), which was not set in advance.

**The same test at $N=33$ to 35.** Before any run at these lengths we registered a prediction of equivalence for the circuit pool over the energy-matched pool (90% interval inside 0.80 to 1.25), with the code, arms, run count and scoring unchanged and the shots of Table S53. The cap was $2\times10^{8}$ evaluations, and runs still unfinished there are censored in the Kaplan-Meier medians. Of 1,000 runs, these were 5, 4, 1 and 4 at $N=33$, 22, 20, 33 and 28 at $N=34$, 119, 103, 128 and 130 at $N=35$ in arms Q, R, E and U. No pool held an optimum. The last three rows of Table S51 and the last four of Table S52 give the results. The prediction holds: the circuit pool is worth what a classical pool of the same energy is worth at these lengths too. Over the nine lengths from 27 to 35 the geometric mean of the single-length ratios is 0.998 for the circuit over the energy-matched pool and 0.994 for the circuit over the random start; we did not compute a joint interval for these.

**Second simulator.** The circuit commutes with two bit-flip symmetries, so the state can be stored on a quarter of the basis states; amplitudes are held in single precision. At $N=27$ to 32 the optimum probability agrees with that of Section S19 to a relative difference of about $4\times10^{-6}$, with the same number of optimal sequences and the same mean-energy gain. The state takes about 17 GB at $N=34$ and 34 GB at $N=35$, and would take 69 and 137 GB at 36 and 37.

**Price registered in advance.** Before any run at $N\ge33$ we fitted $\log p$ against $N$ on $N=27$ to 32 only, where $p$ falls by a factor of 1.47 per site, and stored the prediction with its hash. The price is $p/\mu$, with $1/\mu$ the mean cost of the random start restarted every $10^7$ evaluations. That cost had been measured before (Section S31, 100 runs per length), so the prediction is a prediction of $p$. Intervals are 95% prediction intervals of the fit widened by the sampling error of the mean cost.

**Table S53.** Predicted and measured highest price per shot, in evaluations, for a source without a head start.

| $N$ | Mean restarted cost | $p$ predicted | $p$ measured | $p/p_U$ | Price predicted (95% interval) | Price measured |
|---|---|---|---|---|---|---|
| 33 | $2.73\times10^{6}$ | $5.04\times10^{-7}$ | $5.69\times10^{-7}$ | 611 | 1.38 (0.44 to 4.3) | 1.55 |
| 34 | $4.18\times10^{6}$ | $3.43\times10^{-7}$ | $3.35\times10^{-7}$ | 720 | 1.43 (0.41 to 5.1) | 1.40 |
| 35 | $6.51\times10^{6}$ | $2.33\times10^{-7}$ | $2.25\times10^{-7}$ | 965 | 1.52 (0.37 to 6.2) | 1.46 |
| 36 | $5.51\times10^{6}$ | $1.59\times10^{-7}$ | not run |  | 0.88 (0.18 to 4.2) |  |
| 37 | $6.57\times10^{6}$ | $1.08\times10^{-7}$ | not run |  | 0.71 (0.13 to 4.0) |  |

All three lengths that were run lie inside the interval, and the geometric mean of measured over predicted is 1.02. The intervals span a factor of about 10 at $N=33$ and 30 at $N=37$, so this is a weak test of the size and a fair one of the trend. A second statement, registered earlier the same day and before the measured costs were looked up, said that $p$ stays above 100 times the uniform value and that at one evaluation per shot the pool costs more than the random start at every $N$ from 33 to 37. Its first half holds at the lengths run and its second half does not.

Code: `experiments/p87v/qsym.py`, `score_equiv.py`, `predict_price.py`; results: `results/p87v/`; registration and log: `docs/phases/p87v-learned-seed-price.md`.

## S35 Annealed pools on random instances and a learned stopping rule (P87v)

This section gives the design, the checks and the full results behind Section 3.7 and Table 7 of the paper. The design, the sizes and three gates were registered on 29 December 2026, before any pilot run (repository file `docs/phases/p87v-learned-seed-price.md`, with a dated log of every later change).

**Instances.** Three families of random instances were used: the $\pm1$ Sherrington-Kirkpatrick spin glass (SK), maximum 3-satisfiability at 4.27 clauses per variable (Max-3-SAT) and a sparse 4-spin glass with $3n$ random terms. Two sizes per family were chosen on separate instances, as those whose median best-restart cost lay nearest to $10^6$ and $5\times10^6$ evaluations. Each size has 40 instances. The target of an instance is the lowest energy seen in any of its runs. It is a best-known value and not a proven optimum, and an instance is used only if at least three runs reach it; no instance was dropped.

**Runs.** The search is the memetic tabu search of the paper, with 200 runs from a random pool (R), 100 from a pool of 100 annealing samples of 10 sweeps (A1, the cheap pool) and 60 from the 100 lowest distinct of 1,000 samples of 40 sweeps (A2, the strong pool), each to $3\times10^{7}$ evaluations. Every block pays for its own pool. At 26 cost marks the search recorded 12 features of the population (elapsed cost, best and mean energy, spread of energies and of sequences, time since the last improvement, recent gains and the quality of recent offspring), and each reading was charged at 100 evaluations.

**Learned rule.** Going backwards from the last mark, gradient-boosted trees estimate the value of continuing (the probability of success minus a price times the expected further cost), and the run stops where this value is not positive. The price multiplier is chosen in three inner folds. The baseline is the fixed cutoff with the lowest mean log cost on the training instances, tuned for each arm, and the comparison is best arm against best arm. Scores are on instances left out in five folds split by instance; intervals are bootstrap intervals of the geometric mean over instances.

**Gates.** (1) The held-out AUC for success before the next mark is higher with the state than with elapsed cost and size alone. (2) The learned rule costs at most 0.80 times the tuned cutoff, with its interval below 1, in at least two families. (3) For pools without the target, the success rate per evaluation over that of the random pool ($\rho$) has an interval above 1 in at least one family. If gate 2 failed, the learned rule was to be reported as a limit and no larger network trained for it.

**Check on synthetic data.** Before any pilot output was read, the analysis was run on synthetic logs with a known answer (Table S54). The first version failed this check and was corrected (dated in the log); the second passed. Where nothing can be learned, the learned rule still scores 0.92 to 0.96 of the tuned cutoff, so the scores slightly favour it. A gain under 10% would therefore not have been claimed, and the failure of gate 2 on the real data is not caused by this bias.

**Table S54.** Synthetic check (40 synthetic instances each). Learned over tuned cutoff, best arm, and $\rho$ of the cheap pool, with 95% intervals.

| Synthetic case | True answer | Learned / tuned cutoff | $\rho$, cheap pool |
|---|---|---|---|
| Nothing to learn | ratio 1, $\rho=1$ | 0.92 (0.84 to 1.00) | 0.98 (0.93 to 1.03) |
| State shows hopeless runs | ratio below 1, $\rho=1$ | 0.36 (0.30 to 0.42) | 0.99 (0.85 to 1.18) |
| Head start | ratio 1, $\rho=2$ | 0.98 (0.93 to 1.04) | 2.02 (1.94 to 2.11) |

**Results.** Table S55 gives the gates and Table S56 the costs, worth and price for each size. Gate 1 passes at every size, by 0.01 to 0.03 in AUC. Gate 2 fails at every size. Gate 3 passes in all three families for both pools; for the cheap pool the 4-spin glass passes at $n=60$ only.

**Table S55.** Gates per size (40 instances each, 95% intervals over instances).

| Family | $n$ | AUC, state | AUC, clock | Learned / tuned cutoff | $\rho$, cheap pool | $\rho$, strong pool |
|---|---|---|---|---|---|---|
| Max-3-SAT | 175 | 0.808 | 0.798 | 1.02 (1.00 to 1.03) | 1.74 (1.59 to 1.89) | 6.14 (4.72 to 8.40) |
| Max-3-SAT | 200 | 0.838 | 0.828 | 1.01 (0.99 to 1.03) | 1.60 (1.47 to 1.74) | 4.75 (3.82 to 6.08) |
| SK | 300 | 0.884 | 0.853 | 1.00 (1.00 to 1.01) | 1.47 (1.40 to 1.55) | 7.82 (6.90 to 8.87) |
| SK | 400 | 0.906 | 0.894 | 1.01 (1.00 to 1.02) | 1.24 (1.19 to 1.29) | 5.17 (4.73 to 5.67) |
| 4-spin | 60 | 0.644 | 0.623 | 0.94 (0.79 to 1.10) | 1.33 (1.12 to 1.61) | 3.21 (2.43 to 4.53) |
| 4-spin | 70 | 0.640 | 0.626 | 0.95 (0.81 to 1.11) | 1.04 (0.91 to 1.18) | 2.84 (2.24 to 3.59) |

**Worth and price (defined after the pilot data were seen).** The worth of a pool is $q-\mu^{*}k$ and its price $\mu^{*}$ times the cost of drawing it, both in units of one restarted search (Section 3.7 of the paper). A pool lowers the expected cost exactly when its worth exceeds its price. "Pays in" counts the instances where it does.

**Table S56.** Costs with the seed charged, over the random start at its tuned cutoff, and worth and price (95% intervals over instances).

| Family | $n$ | Pool | Cost / random start | Worth | Price | Pays in | Target in pool |
|---|---|---|---|---|---|---|---|
| Max-3-SAT | 175 | cheap | 0.65 (0.61 to 0.70) | 0.35 (0.29 to 0.41) | 0.05 (0.04 to 0.06) | 38 of 40 | 0.03% |
| Max-3-SAT | 175 | strong | 1.18 (0.93 to 1.53) | 0.89 (0.82 to 0.94) | 1.91 (1.51 to 2.34) | 11 of 40 | 59.75% |
| Max-3-SAT | 200 | cheap | 0.68 (0.63 to 0.74) | 0.29 (0.23 to 0.35) | 0.03 (0.02 to 0.03) | 39 of 40 | 0.00% |
| Max-3-SAT | 200 | strong | 0.88 (0.73 to 1.07) | 0.80 (0.72 to 0.87) | 1.09 (0.85 to 1.36) | 18 of 40 | 37.62% |
| SK | 300 | cheap | 0.74 (0.71 to 0.76) | 0.29 (0.26 to 0.33) | 0.05 (0.04 to 0.07) | 40 of 40 | 0.00% |
| SK | 300 | strong | 1.70 (1.51 to 1.94) | 0.88 (0.85 to 0.90) | 2.11 (1.66 to 2.68) | 2 of 40 | 11.54% |
| SK | 400 | cheap | 0.84 (0.80 to 0.88) | 0.13 (0.10 to 0.16) | 0.01 (0.01 to 0.02) | 36 of 40 | 0.00% |
| SK | 400 | strong | 0.71 (0.66 to 0.78) | 0.75 (0.71 to 0.79) | 0.54 (0.46 to 0.63) | 36 of 40 | 0.29% |
| 4-spin | 60 | cheap | 0.84 (0.65 to 1.07) | 0.02 (-0.02 to 0.05) | 0.02 (0.02 to 0.03) | 15 of 40 | 0.43% |
| 4-spin | 60 | strong | 1.16 (0.91 to 1.45) | 0.50 (0.41 to 0.59) | 0.89 (0.71 to 1.10) | 7 of 40 | 39.58% |
| 4-spin | 70 | cheap | 1.15 (0.93 to 1.42) | 0.00 (-0.01 to 0.01) | 0.01 (0.00 to 0.01) | 20 of 40 | 0.22% |
| 4-spin | 70 | strong | 1.17 (0.98 to 1.39) | 0.20 (0.15 to 0.25) | 0.26 (0.18 to 0.35) | 18 of 40 | 14.29% |

**A prediction for the largest size.** The SK size $n=400$ was scored last. Before it was read we predicted from $n=300$ that the cheap pool would pay (cost ratio below 1), that the strong pool would not, and that the learned rule would cost 0.95 to 1.05 times the tuned cutoff. The first and third parts hold. The second fails: the strong pool costs 0.71 (0.66 to 0.78) of the random start at $n=400$, against 1.70 (1.51 to 1.94) at $n=300$.


**Price curve (registered).** The design, the frozen cutoffs (sha256 of the cutoff file beginning 2cd5d618fe71) and four checks were registered before any of its runs and before the $n=400$ spin glass was scored. New instances 40 to 79 of the spin glass ($n=300$), of satisfiability ($n=200$) and of the 4-spin glass ($n=70$) were searched from the random start and from pools of 100 annealing samples of 1, 3, 10, 30, 100 and 300 sweeps. Each arm had 100 runs per instance and a cap of $3\times10^{7}$ evaluations. Every cutoff was taken from the pilot, so nothing was tuned on the new runs. The scoring script was committed before any output was read; where the wording of a check allowed two readings it takes the stricter one.

- C1, the 10-sweep pool costs less than the random start on the spin glass and on satisfiability, with the target in under 1% of runs: **holds**.
- C2, the cost is lowest at neither end of the sweep range on both: **holds** (lowest at 100 sweeps on both; on the spin glass 0.656 against 0.662 at 30 sweeps, a tie within the intervals).
- C3, the worth rises from 1 to 100 sweeps on both, and the 300-sweep pool on the spin glass costs more than the random start: **holds** (the rise is monotone; at 300 sweeps the interval also lies above 1).
- C4, the worth of the 10-sweep pool agrees with the pilot (the two intervals overlap) in all three families: **holds**.

On the 4-spin glass the random start reached the target within its frozen cutoff of $3.4\times10^{5}$ evaluations in only 29 of 40 instances. Worth and price are defined only where it did, and the cost ratios below 1 there come from the instances where the random start found nothing within its cutoff; we do not read them as a gain.

**Table S57.** Price curve (40 new instances per problem; 95% intervals over instances). Cost is the expected cost with the seed charged over that of the random start. Worth and price are in units of one restarted search; a pool pays on an instance when its worth exceeds its price. "Held" is the share of runs whose pool contained the target.

| Problem and size | Sweeps | Cost over random start | Worth | Price | Held | Pays in |
|---|---|---|---|---|---|---|
| SK, 300 | 1 | 1.00 (0.96 to 1.05) | 0.00 (-0.03 to 0.03) | 0.005 (0.004 to 0.005) | 0.00% | 20 of 40 |
| SK, 300 | 3 | 0.95 (0.91 to 1.00) | 0.06 (0.02 to 0.10) | 0.014 (0.011 to 0.016) | 0.00% | 27 of 40 |
| SK, 300 | 10 | 0.79 (0.76 to 0.82) | 0.24 (0.20 to 0.27) | 0.045 (0.038 to 0.053) | 0.00% | 39 of 40 |
| SK, 300 | 30 | 0.66 (0.64 to 0.69) | 0.45 (0.41 to 0.50) | 0.135 (0.113 to 0.158) | 0.15% | 40 of 40 |
| SK, 300 | 100 | 0.66 (0.61 to 0.70) | 0.75 (0.70 to 0.79) | 0.451 (0.378 to 0.529) | 13.25% | 37 of 40 |
| SK, 300 | 300 | 1.16 (1.03 to 1.32) | 0.90 (0.87 to 0.93) | 1.352 (1.134 to 1.588) | 44.67% | 14 of 40 |
| Max-3-SAT, 200 | 1 | 0.92 (0.87 to 0.98) | 0.05 (0.02 to 0.07) | 0.003 (0.002 to 0.003) | 0.00% | 29 of 40 |
| Max-3-SAT, 200 | 3 | 0.88 (0.82 to 0.95) | 0.14 (0.10 to 0.17) | 0.008 (0.007 to 0.010) | 0.00% | 34 of 40 |
| Max-3-SAT, 200 | 10 | 0.72 (0.66 to 0.79) | 0.28 (0.23 to 0.34) | 0.028 (0.023 to 0.033) | 0.00% | 37 of 40 |
| Max-3-SAT, 200 | 30 | 0.55 (0.49 to 0.62) | 0.50 (0.43 to 0.57) | 0.084 (0.069 to 0.099) | 2.45% | 36 of 40 |
| Max-3-SAT, 200 | 100 | 0.46 (0.41 to 0.52) | 0.78 (0.69 to 0.85) | 0.279 (0.230 to 0.331) | 44.42% | 40 of 40 |
| Max-3-SAT, 200 | 300 | 0.77 (0.67 to 0.90) | 0.89 (0.81 to 0.96) | 0.838 (0.688 to 0.994) | 82.52% | 26 of 40 |
| 4-spin, 70 | 1 | 0.76 (0.53 to 1.05) | 0.00 (-0.02 to 0.02) | 0.001 (0.000 to 0.001) | 0.00% | 13 of 29 |
| 4-spin, 70 | 3 | 0.74 (0.52 to 1.02) | 0.00 (-0.02 to 0.02) | 0.002 (0.001 to 0.002) | 0.00% | 13 of 29 |
| 4-spin, 70 | 10 | 0.73 (0.53 to 0.96) | 0.01 (0.00 to 0.03) | 0.006 (0.005 to 0.008) | 0.07% | 17 of 29 |
| 4-spin, 70 | 30 | 0.82 (0.61 to 1.03) | 0.02 (0.00 to 0.04) | 0.018 (0.014 to 0.023) | 0.73% | 13 of 29 |
| 4-spin, 70 | 100 | 0.72 (0.52 to 0.95) | 0.06 (0.04 to 0.09) | 0.061 (0.048 to 0.075) | 4.47% | 14 of 29 |
| 4-spin, 70 | 300 | 0.83 (0.60 to 1.06) | 0.16 (0.13 to 0.20) | 0.183 (0.146 to 0.226) | 12.53% | 13 of 29 |

The figures are in `results/p87v/price_curve.json` and `price_curve_scores.json`, and the code in `experiments/p87v/price_fit.py`, `fig_price.py` and `score_curve.py`.

### Choosing the sweeps per instance (not registered)

On the logs of the price curve we asked whether the sweep level could be chosen for each instance instead of once per family. Three rules were compared, each charged in full and scored as the expected cost over that of the random start at the frozen cutoffs.

- **Fixed:** one level per family, chosen on the other 39 instances (leave one out).
- **Probe:** M pools of 1 sweep and M of 3 sweeps are drawn and charged. The feature is the relative drop of the best pool energy from 1 to 3 sweeps. The chosen level is the cheapest one on the seven training instances whose feature is nearest.
- **Hindsight:** the cheapest level of each instance, chosen after the fact; no rule can do better.

Intervals are 95% bootstrap intervals over instances (4,000 draws for M=1, 400 for M=3). On the 4-spin glass only the 28 instances in which the random start and every pool level reached the target within their cutoffs are used (the random start alone did so in 29).

**Table S58.** Sweeps per instance. Probe share is the probe's charge as a share of the total charged cost. The last column is the Spearman correlation of the feature with each instance's best level.

| Problem | M | Fixed | Probe | Hindsight | Probe minus fixed | Probe share | Feature vs best level |
|---|---|---|---|---|---|---|---|
| SK, 300 | 1 | 0.66 (0.62 to 0.73) | 0.67 (0.63 to 0.73) | 0.60 (0.57 to 0.63) | 0.01 (-0.06 to 0.06) | 1.8% | -0.15 |
| SK, 300 | 3 | 0.66 (0.61 to 0.73) | 0.70 (0.65 to 0.74) | 0.60 (0.57 to 0.63) | 0.04 (-0.03 to 0.07) | 5.4% | -0.29 |
| Max-3-SAT, 200 | 1 | 0.46 (0.41 to 0.52) | 0.48 (0.42 to 0.55) | 0.43 (0.39 to 0.48) | 0.02 (0.01 to 0.05) | 1.1% | -0.11 |
| Max-3-SAT, 200 | 3 | 0.46 (0.41 to 0.52) | 0.49 (0.44 to 0.56) | 0.43 (0.39 to 0.48) | 0.03 (0.03 to 0.06) | 3.4% | -0.17 |
| 4-spin, 70 | 1 | 0.98 (0.75 to 1.69) | 1.03 (0.81 to 1.44) | 0.67 (0.56 to 0.79) | 0.06 (-0.56 to 0.37) | 0.25% | 0.24 |
| 4-spin, 70 | 3 | 0.98 (0.72 to 1.71) | 0.87 (0.74 to 1.28) | 0.67 (0.56 to 0.78) | -0.10 (-0.70 to 0.27) | 0.74% | 0.39 |

The probe never beat the fixed level on the spin glass or on satisfiability, and on satisfiability it cost slightly more. Even hindsight saved only 6 to 10% there. On the 4-spin glass the intervals are too wide to read. Code: `experiments/p87v/staged_index.py`; numbers: `results/p87v/staged_index.json`.


### Memory of the start as a predictor of worth (registered)

**Design.** The test was registered before any run (`docs/phases/p87v-learned-seed-price.md`, entry of 30 December 2026), with the code fixed in `experiments/p87v/memory.py` and `mem_fit.py`. Instances are Ising glasses on $n=70$ spins with $3n$ random quadruples of coupling $\pm B$ and $3n/2$ random pairs of coupling $\pm A$, at five mixtures $(A,B)$, 40 instances each. Arms are the random pool (200 runs) and a pool of 100 annealing samples of 10 sweeps, charged (100 runs), with the memetic tabu search of the pilot and a cap of $3\times10^{7}$ evaluations. Cutoffs, worth $w$ and price $v$ are computed as in the pilot, with cutoffs tuned on the 40 instances of each mixture; a pool pays on an instance when $w>v$. The memory $m$ of an instance is measured from 20 starts that are the best of a 10-sweep pool and 20 uniform starts. Each start is followed by 20 tabu phases of $n$ steps, and $m$ is the mean absolute overlap of start and best state found, pool starts minus uniform starts. The baseline $g_0$ is the energy gap between the two kinds of start, in units of the standard deviation of uniform start energies.

**Registered predictions.** P1: the area under the ROC curve of $m$ for predicting whether the pool pays is at least 0.70, with the lower 95% bound above 0.5. P2: in a logistic regression of paying on standardised $g_0$ and $m$, the 95% interval of the coefficient of $m$ lies above 0. P3: the median $m$ of a mixture rises with its share of pair couplings (Spearman at least 0.8) and is below 0.05 for the pure 4-spin glass. P4: the threshold on $m$ with the best balanced accuracy, applied to the median $m$ of the three pilot families, predicts that the cheap pool pays on the spin glass ($n=300$) and on satisfiability ($n=200$) and not on the 4-spin glass ($n=70$). The registration stated that if P1 or P2 failed, the paper would say that memory, as measured here, does not add to the energy of the start.

**Results.** All four fail. P1: 0.36 (95% interval 0.28 to 0.44), below 0.5; for $g_0$ the value is 0.45 (0.37 to 0.53). P2: the coefficient of $m$ is -0.66 (-1.02 to -0.38). P3: the median $m$ rises with the pair share (Spearman 1.0 over five mixtures), but it is 0.27 for the pure 4-spin glass. P4: the threshold is 0.174; the pilot medians are 0.41, 0.54 and 0.29, all above it, so the rule predicts that the pool pays on the 4-spin glass, where it does not. Two of the three predictions are right.

**Table S59.** Memory, worth and price by mixture ($n=70$, 40 instances each). Worth and price are medians over instances, in units of one restarted search. The last two columns are not registered: area under the curve for paying within the mixture, with 95% bootstrap intervals.

| $(A,B)$ | Pair share | Pool pays | Median $m$ | Median worth | Median price | AUC of $m$ | AUC of $g_0$ |
|---|---|---|---|---|---|---|---|
| (0, 1) | 0 (pure 4-spin) | 22 of 40 | 0.27 | 0.004 | 0.005 | 0.47 (0.28 to 0.65) | 0.47 (0.28 to 0.67) |
| (1, 2) | 0.20 | 22 of 40 | 0.28 | 0.013 | 0.011 | 0.48 (0.30 to 0.68) | 0.45 (0.27 to 0.65) |
| (1, 1) | 0.33 | 32 of 40 | 0.35 | 0.134 | 0.090 | 0.55 (0.29 to 0.79) | 0.44 (0.22 to 0.66) |
| (2, 1) | 0.50 | 25 of 40 | 0.54 | 0.386 | 0.336 | 0.45 (0.26 to 0.63) | 0.28 (0.12 to 0.47) |
| (1, 0) | 1 (pure 2-spin) | 7 of 40 | 0.80 | 0.955 | 1.277 | 0.40 (0.20 to 0.60) | 0.32 (0.10 to 0.58) |

**Reading (not registered).** Within a mixture neither $m$ nor $g_0$ separates paying from non-paying instances; with $m$ standardised within each mixture, the pooled area under the curve is 0.47 (0.39 to 0.56). The value below 0.5 in P1 therefore comes from differences between mixtures. Across mixtures the median worth rises with the median memory, but so does the price: where the search remembers its start, the pool is worth more, and the restarted search that sets the unit of price is also faster. The pure 2-spin glass, with the most memory, pays least often. Code for the reading: `experiments/p87v/mem_posthoc.py`; results: `results/p87v/mem_fit.json`, `mem_posthoc.json`, `pilot_memory.jsonl`.

**Code and data.** `experiments/p87v/` (pilot_log.py, pilot_fit.py, price_fit.py, fit_check.py) and `results/p87v/` (fit_*.json, price_pilot_*.json, fit_check.txt) in the code repository.
