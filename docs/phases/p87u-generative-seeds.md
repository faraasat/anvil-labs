# P87u: trained generative models as priced seeds (registered 26 December 2026, before any model was trained at a test length)

**Question.** Can a generative model trained on annealing samples be a seed that pays for itself in memetic tabu search on LABS, and how does one of its samples compare with one shot of the simulated quantum circuit (P87n)?

**Why.** The earlier learned seed (P87h) was a counting model with a context of six signs. This study uses two standard model classes. Both give the exact probability of every sequence, so the input p of the criterion is computed and not estimated.

**Models.** TF: causal transformer, one model per length. BM: matrix-product-state Born machine, one per length; this is a quantum generative model with a classical simulation, since such a state can be prepared by a sequential circuit. XF: one transformer trained on N = 20 to 26 and used unchanged at the test lengths.

**Data.** S annealing samples (40N proposals each, as in the annealing seed), S = 1,000, 10,000, 100,000. All optimal sequences are removed. The lowest-energy fraction is kept, one per symmetry class, and the eight symmetric images are added. 10% of the symmetry classes are held out for early stopping. Three replicates with fresh data and weights. XF keeps the optimal sequences of N = 20 to 26, which are known.

**Development.** Model size and kept fraction are chosen on N = 24 and 26 only, by mean log10 p over the grid in the code (S = 100,000, one replicate). Test lengths: N = 27 to 32, 36 and 40.

**Exact p.** p is the model probability summed over the optimal set. At N = 27 to 32 the set is checked against the full enumeration of P87n. At N = 36 and 40 it is the set found by 1.6 million annealing samples of 200N proposals, so p is a lower bound there.

**Prices, in evaluations.** (a) Sampling only: ln2/p + 100, one evaluation per sample, the charge used for the quantum circuit. (b) With data: S(40N+1) + ln2/p + 100; the best S is reported for each length, which favours the model. Training time is reported in seconds and not converted.

**Seeded search.** Arms R (random start), TF, BM, XF; N as above; 100 runs each. Models with S = 100,000, replicate = run mod 3. A run draws 1,000 samples, starts from the 100 lowest distinct ones and is charged 1,000 evaluations, as in the quantum arm. Cap 2e8 (N <= 32) and 2e9. Kaplan-Meier medians, 95% bootstrap intervals (10,000 resamples), and a pooled geometric mean ratio over N = 27 to 32.

**Predictions.**
- L1: TF and BM raise p over uniform at every length from 27 to 32 (median of three replicates, S = 100,000).
- L2: with the data charged, no per-length model has a price below the random-start median at N = 27 to 32, for any S.
- L3: one sample of TF or BM is less likely to be an optimum than one annealing sample at N = 27 to 32.
- L4: the pooled charged ratio of TF and of BM to R over N = 27 to 32 has an interval that includes 1 (sampling charged, training not).
- No prediction: whether TF or BM beats the quantum circuit per sample, and XF.

**What would count against our reading.** A price below the median of the random start with the data charged, or a seeded search that is faster than R in runs whose pool held no optimum.

**Reported whatever the outcome.** All models, lengths and arms. Limits known now: two model classes, small models, one instance per length, no comparison with larger networks or reinforcement learning.
