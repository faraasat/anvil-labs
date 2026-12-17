# P87h: learned-seed arm (one arm, free local CPU)

Registered 2026-12-17, before any run of the learned arm. Append-only below "Results". Deadline: if not finished by 2026-12-26, the arm is dropped, recorded as future work in docs/research/review_ma or this file, and the paper goes out without it.

## Question
Does a small model trained on classical annealing samples at shorter lengths produce seeds that (a) match or beat an annealing seed per unit of seed cost, (b) beat the quantum-circuit seed in the matched table at N = 16 to 20, (c) shorten the MTS stage at N = 40, 42, 44 against random-start, uniform pools and annealing pools?

## Model (fixed here, no tuning on the test lengths)
- Order-k context model over +/-1 sequences: P(bit_i | previous min(i, k) bits), with a separate table for each prefix length below k, Laplace smoothing 0.5, trained by counting. Training data are augmented with complement and reversal (symmetries of the LABS energy), so the model is symmetric under both.
- Training data: for each N in 22..32, 1e5 annealing samples (b = 40N proposals, T 2.0 to 0.2, as in P87), keep the lowest-energy 2% (2000 sequences). One-time data cost: sum over N of 1e5 (40N + 1) evaluations, about 1.2e9, reported once and not charged per pool.
- k chosen from {6, 8, 10, 12, 14} by held-out log-likelihood on N = 32 (train on N = 22..30), then refit on N = 22..32. Test lengths 16, 18, 20 and 40, 42, 44 are never used for training or for choosing k.
- A model with a local context of at most 14 bits can be applied at any length; this is a deliberate, simple choice and the arm tests that model, not learned seeds in general.

## Arms and seed generation
- L-DIV: K = 100 lowest-energy distinct sequences out of 1e5 samples drawn from the model (seed cost 1e5 evaluations, one energy each).
- L-1M (secondary): same with 1e6 samples (cost 1e6).
- Comparators: R, C-SA-DIV, C-RAND-DIV from P87g (same cap, same K, same 100 runs per cell, same stream design with a new arm index); quantum-circuit and annealing numbers from P87f Table 9 at N = 16 to 20.

## Endpoints and rules (as P87g where applicable)
1. Seed quality at N = 16, 18, 20 (2e5 model samples per length): per-sample probability of an optimum P1 with Wilson 95% interval, mean-energy gain g in standard deviations of the uniform distribution, P100 = 1 - (1 - P1)^100. Compared with uniform, ideal circuit, annealing at the same N. The model beats the circuit at that N if the Wilson interval of P1 lies above the circuit's P1.
2. TTS at N = 40, 42, 44: 100 independent runs per arm and length, cap 2e9 evaluations, KM median with bootstrap (runs, 2000 resamples) 95% intervals; ratios L-DIV / R and L-DIV / C-SA-DIV. The learned seed shortens the search if the upper limit of its ratio to R is below 1; it beats the annealing pool if the upper limit of its ratio to C-SA-DIV is below 1.
3. Charged totals (descriptive, no verdict): median plus seed cost, with annealing cost taken from P87g.
4. Pool-optimum hit rate: share of pools whose best sample is optimal at N = 40, 42, 44 (and at N = 36 as a check), Wilson interval.
5. Report all results, negative included.

## Cost
Local CPU only (no cloud, no paid service, no hardware access). Estimate: model data generation about 10 core-minutes; TTS at most 3 lengths x 2 arms x 100 runs x about 80 s = about 13 core-hours worst case at the cap, run on at most 8 worker processes.
Raw outputs (per-run table) go to ~/research-store/p87/p87h/ with a MANIFEST.tsv row if over 200 KB; summary to results/p87h/summary.json.

## Departures to log
- First sampler draft had a malformed context-update line; replaced before any data were drawn (no result seen). 8 local worker processes as registered; 3.4 core-hours used (60 units of 10 runs).

## Results
Run 2026-12-17 on the local Mac, free CPU, no cloud and no hardware. Model: k = 6 chosen by held-out log-likelihood (-22.23 per sequence against -22.49 at k = 8 and worse for 10 to 14); trained on the lowest 2% of 1e5 annealing samples at each N = 22..32 (data cost 1.2e9 evaluations, one-time). Code: experiments/p87h/learned.py, run.py, analyze.py; summaries results/p87h/model.json, tier1.json, summary.json; raw per-run table ~/research-store/p87/p87h/raw.json (55 KB).
Seed quality (2e5 model samples): P1 (Wilson 95%) at N=16 0.00068 [0.00057, 0.00080], N=18 0.00005 [0.00003, 0.00009], N=20 0.00001 [0.000003, 0.000036]; uniform 0.00049, 0.000061, 0.0000076; ideal circuit 0.0037, 0.00078, 0.00020; annealing 0.043, 0.033, 0.0015. Mean-energy gain g = -0.18, -0.18, -0.16 (worse than uniform). The model does not beat the circuit (intervals far below) and is at most 1.4 times uniform.
TTS KM median (R / C-SA-DIV / L-DIV / L-1M): N=40 2.2e7 / 3.7e6 / 1.4e7 / 1.8e7; N=42 2.5e8 / 1.4e7 / 2.3e8 / 5.3e8; N=44 6.3e8 / 3.3e7 / 2.8e8 / 4.0e8. Ratio L-DIV/R: 0.65 [0.29, 1.49], 0.94 [0.15, 2.70], 0.44 [0.07, 1.66]: no effect resolved; L-1M/R 0.82, 2.16, 0.64, all intervals contain 1. L-DIV/C-SA-DIV: 3.8 [1.3, 748], 16.5 [1.3, 124], 8.4 [0.93, 36]: the learned pool is slower than the annealing pool at N=40 and 42 and unresolved at 44. Pool best sample optimal: 0 of 100 at every length for L arms (annealing 40%, 36%, 30%).
Verdict: negative. The learned seed shortens nothing, does not beat the circuit and does not beat annealing. Single instance per length.
