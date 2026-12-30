# P87v: the highest price of a seed, and what any controller can gain (2026-12-29)

Fixed instance. Cost is counted in evaluations. A **block** starts a search from a fresh pool, may stop at any time on what it has seen, and blocks use independent randomness. A **controller** may start, pause, resume and mix blocks of any kind until the optimum is first evaluated.

- mu\* = sup over stopping rules of P(success) / E[cost] for a block from a random pool. 1/mu\* is the lowest expected cost of an adaptively restarted random start (Streeter 2019, Theorem 1).
- Seed source: one sample is an optimum with probability p and costs c. A pool uses S samples, S fixed before drawing. h = P(at least one of the S samples is an optimum).
- mu_S = the same supremum for a search from a pool of this source that holds no optimum, seed price left out. rho = sup_S mu_S / mu\*. Assumption A in this setting is rho <= 1.

**Proposition 1 (cap).** Every controller that uses random pools and pools of this source has expected cost at least 1 / max(mu\*, p/c, sup_S mu_S). So its speed-up over the best adaptive restart is at most max(1, p/(c mu\*), rho).

Proof. Take one seeded block with stopping rule tau. If the pool holds an optimum the block succeeds and costs at least Sc. If not, it succeeds with probability q <= mu_S k, where k is its expected search cost, and costs Sc + k in expectation. So
P(success) / E[cost] <= (h + (1-h) mu_S k) / (Sc + (1-h) k) <= max(h/(Sc), mu_S),
because a ratio of sums is at most the larger of the two ratios. By the union bound h <= Sp, hence h/(Sc) <= p/c. Put mu = max(mu\*, p/c, sup mu_S). Every block of either kind, under any stopping rule, has E[success] - mu E[cost] <= 0. Which block a controller advances next depends only on what it has seen, and unseen parts of a block are independent of the other blocks, so (Streeter 2019, Lemma 3) summing over blocks gives P(success) <= mu E[total cost]. A controller that always ends in success has E[total cost] >= 1/mu. QED

What it does not need: independent samples within a pool, exponential run times, or a fixed cutoff. What it needs: S chosen before drawing (or independent samples, by Wald's identity, if drawing stops at a hit), and independent blocks.

**Proposition 2 (highest price).** Let w_S = sup over stopping rules of (q - mu\* k) for a search from a pool without an optimum; w_S >= 0. Adding seeded blocks of size S lowers the best expected cost if and only if
c < c_max(S) = [h + (1-h) w_S] / (S mu\*), and c_max(S) <= (p + w_S/S) / mu\*.
Here a pool that holds an optimum is taken to end the search at no further cost, so c_max is exact up to the K evaluations of one pass.

Proof. A seeded block beats mu\* iff some rule has E[success] - mu\* E[cost] > 0, that is h + (1-h)(q - mu\* k) - mu\* S c > 0 for some rule. Take the supremum and solve for c. The bound uses h <= Sp and 1-h <= 1. QED

Reading: a sample is worth its chance of being the answer plus its share of the head start, in units of the best restarted cost 1/mu\*. ANVIL's first criterion is the case w_S = 0.

**One-off cost.** With training cost D spread over M searches, add D/M to the cost of each search: the seed repays only if M > D / (1/mu\* - C), with C the expected cost of the best controller without D. As in Section 5.2, now for expected cost.

**What a model has to learn.** mu\* and w_S are values of one stopping problem: V(x) = sup (P(success from x) - mu\* cost from x). A learned V gives the decision to continue (V > 0), the best source (largest index at the start) and the price c_max. An imperfect V gives a valid rule with a cost that can be measured, and its measured rate is a lower bound on the true supremum, so a learned w_S gives a lower bound on c_max for a known mu\*.

**Limits.** Expected cost, where the present Section 2.3 is about medians: the two are not interchangeable, and Table 4 stays in medians. mu\* depends on the instance; for a random instance the cap holds instance by instance and on average as E[1/mu]. The proof of the sum over blocks is Streeter's argument; new here is the seeded block, the union bound and the price.

**Relation to earlier work (added 2026-12-29).** Proposition 1 is largely a corollary of Streeter (2019), who allows costs that depend on time and seed; what we add is the split of a seeded block into its two parts and the price. mu\* and mu_S are suprema over all stopping rules, including rules that read the search state (as in Kautz et al., AAAI 2002). They must not be replaced by the best fixed-cutoff rate lambda\*: a state-reading controller can beat lambda\* even when assumption A holds for survival curves. Two fixes follow for Section 2.3 of the paper: "lambda\* is the best rate that restarting can give" holds for cutoffs fixed in advance only, and assumption A for controllers must be stated for every stopping rule (rho <= 1).
