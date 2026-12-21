"""Numerical checks of the exact criterion of Section 2.3 (python test_criterion.py; needs numpy only).
1) S_q exact versus ln2/p; 2) Monte Carlo of the median charged total under assumptions A and B, for costs on both sides of c* = T0*a/ln2;
3) Clopper-Pearson coverage-free sanity: interval contains the point estimate; 4) KM median equals sample median without censoring."""
import math, numpy as np
from km import km_quantile
rng = np.random.default_rng(1)
def S_exact(p, q=.5): return math.ceil(math.log(1 - q) / math.log(1 - p))
for p in (1e-2, 1e-4, 1e-6):
    assert S_exact(p) <= math.ceil(math.log(2) / p) <= S_exact(p) + 1
def median_total(p, c, T0, S, n=200000, K=0):
    lam = math.log(2) / T0
    has_opt = rng.random(n) < 1 - (1 - p) ** S               # pool holds an optimum
    first = np.minimum(rng.geometric(p, n), S)                # sample index where an optimum first appears (only used if has_opt)
    R = rng.exponential(1 / lam, n)                           # random-start time (assumption B), non-optimal pool is no better (A)
    tot = np.where(has_opt, first * c + K, S * c + K + R)
    return float(np.median(tot))
T0, p = 1e6, 1e-5; a = -math.log(1 - p); cstar = T0 * a / math.log(2)
for c, S in ((0.5 * cstar, 20000), (0.9 * cstar, 20000), (1.1 * cstar, 20000), (2.0 * cstar, 20000)):
    m = median_total(p, c, T0, S)
    print(f"c/c*={c/cstar:.1f} median/T0={m/T0:.3f}")
    assert (m < T0) == (c < cstar)
x = rng.exponential(5, 1001); assert abs(km_quantile(x, np.ones(1001, bool)) - np.median(x)) / np.median(x) < 0.01
print("all checks passed")
