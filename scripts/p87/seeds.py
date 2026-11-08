"""Seed generators (prereg section 2). Every generator returns arrays of int8/int64 sequences or the chosen sequence plus its exact cost in evaluations.
c_seed accounting: C-RAND = nsamples evaluations; C-SA-b = b proposals per sample, 1 proposal = 1 evaluation (plus 1 initial energy per sample);
C-TABU = per sample 1 initial + M neighbour scans of N evaluations each (M = N)."""
import numpy as np
from nb import njit, rnd_float, rnd_int
from labs import fill_corr, energy_from_corr, flip_energy, apply_flip
from mts import tabu_search

SA_GRID_T0 = (1.0, 2.0, 4.0)
SA_GRID_T1 = (0.1, 0.2, 0.4)


@njit
def sa_batch(n, b, T0, T1, nsamp, rng, states, energies):
    """nsamp independent SA runs: random start, geometric cooling T0 -> T1 over b single-flip proposals, final state kept."""
    s = np.empty(n, dtype=np.int64)
    C = np.zeros(n, dtype=np.int64)
    ratio = (T1 / T0) ** (1.0 / max(1, b - 1))
    for r in range(nsamp):
        for q in range(n):
            s[q] = 1 if rnd_float(rng) < 0.5 else -1
        fill_corr(s, C)
        e = energy_from_corr(C)
        T = T0
        for t in range(b):
            j = rnd_int(rng, n)
            en = flip_energy(s, C, j)
            d = en - e
            if d <= 0 or rnd_float(rng) < np.exp(-d / T):
                apply_flip(s, C, j)
                e = en
            T *= ratio
        energies[r] = e
        for q in range(n):
            states[r, q] = s[q]


@njit
def random_batch(n, nsamp, rng, states, energies):
    s = np.empty(n, dtype=np.int64)
    C = np.zeros(n, dtype=np.int64)
    for r in range(nsamp):
        for q in range(n):
            s[q] = 1 if rnd_float(rng) < 0.5 else -1
        fill_corr(s, C)
        energies[r] = energy_from_corr(C)
        for q in range(n):
            states[r, q] = s[q]


@njit
def tabu_batch(n, nsamp, rng, states, energies):
    """C-TABU: random start, one tabu walk of M = N steps with tenure uniform in [max(1,M//50), max(1,M//10)]; best state of the walk kept.
    Optimum is not known to this generator (eopt = -1 never hit)."""
    s = np.empty(n, dtype=np.int64)
    C = np.zeros(n, dtype=np.int64)
    bests = np.empty(n, dtype=np.int64)
    tu = np.empty(n, dtype=np.int64)
    ctr = np.zeros(3, dtype=np.int64)
    M = n
    lo = max(1, M // 50)
    hi = max(1, M // 10)
    for r in range(nsamp):
        for q in range(n):
            s[q] = 1 if rnd_float(rng) < 0.5 else -1
        fill_corr(s, C)
        e = energy_from_corr(C)
        tenure = lo + rnd_int(rng, hi - lo + 1)
        be = tabu_search(s, C, e, M, tenure, tu, bests, rng, ctr, -1, 1 << 60)
        energies[r] = be
        for q in range(n):
            states[r, q] = bests[q]


def gen_states(kind, n, nsamp, rng, b=0, T0=1.0, T1=0.1, chunk=20000):
    """returns (states int8-like int64 (nsamp, n), energies int64) in chunks to bound memory"""
    st = np.empty((nsamp, n), dtype=np.int64)
    en = np.empty(nsamp, dtype=np.int64)
    for a in range(0, nsamp, chunk):
        m = min(chunk, nsamp - a)
        s2 = np.empty((m, n), dtype=np.int64)
        e2 = np.empty(m, dtype=np.int64)
        if kind == "sa":
            sa_batch(n, b, T0, T1, m, rng, s2, e2)
        elif kind == "rand":
            random_batch(n, m, rng, s2, e2)
        elif kind == "tabu":
            tabu_batch(n, m, rng, s2, e2)
        else:
            raise ValueError(kind)
        st[a:a + m] = s2
        en[a:a + m] = e2
    return st, en


def seed_cost(kind, n, nsamp, b=0):
    """exact evaluation count of the generator (c_seed, weight 1)"""
    if kind == "rand":
        return nsamp
    if kind == "sa":
        return nsamp * (b + 1)
    if kind == "tabu":
        return nsamp * (1 + n * n)
    raise ValueError(kind)


def pool_copies(seq, K=100):
    return np.tile(np.asarray(seq, dtype=np.int64), (K, 1))


def pool_div(states, energies, K=100):
    """C-DIV: K distinct lowest-energy samples (distinct as sequences); falls back to repeating the best if fewer than K distinct exist."""
    order = np.argsort(energies, kind="stable")
    seen = set()
    out = []
    for i in order:
        key = states[i].tobytes()
        if key in seen:
            continue
        seen.add(key)
        out.append(states[i])
        if len(out) == K:
            break
    while len(out) < K:
        out.append(out[0])
    return np.array(out, dtype=np.int64)


def planted_seq(opt_seq, n_flips, rng_np):
    s = np.array(opt_seq, dtype=np.int64).copy()
    idx = rng_np.choice(len(s), size=n_flips, replace=False)
    s[idx] = -s[idx]
    return s
