"""Memetic tabu search as in arXiv 2511.04553 (Algorithm 1, App. F) with the prereg section 0 readings:
K=100, p_comb=0.9 single-point crossover, p_mut=1/N, tournament size 2, tabu walk length M uniform in [N/2, 3N/2],
tenure uniform integer in [max(1, M//50), max(1, M//10)] (once per walk), aspiration = a tabu move is allowed if its energy is strictly below
the best energy of the current walk, offspring replaces a uniformly random individual, initial population is not tabu-searched, no G_max,
stop when E_opt is first evaluated. Evaluation counters (ctr): [0] primary = every full-sequence energy of a candidate (initial population,
each offspring after mutation, each tabu neighbour); [1] secondary = initial population + offspring + accepted tabu moves.
ctr[2] status: 0 running, 1 optimum reached, 2 censored at cap (primary counter)."""
import numpy as np
from nb import njit, rnd_float, rnd_int
from labs import fill_corr, energy_from_corr, flip_energy, apply_flip

CAP = 200_000_000


@njit
def tabu_search(s, C, e, M, tenure, tabu_until, bests, rng, ctr, eopt, cap):
    """s, C updated in place (current state); bests receives the best state of the walk. Returns best energy.
    Stops early (returns) if E_opt is evaluated (ctr[2]=1) or the cap is hit (ctr[2]=2)."""
    n = len(s)
    best_e = e
    for j in range(n):
        bests[j] = s[j]
        tabu_until[j] = -1
    for step in range(M):
        bj = -1
        be = 1 << 60
        ties = 0
        for j in range(n):
            en = flip_energy(s, C, j)
            ctr[0] += 1
            if en == eopt:
                ctr[1] += 1
                ctr[2] = 1
                for q in range(n):
                    bests[q] = s[q]
                bests[j] = -s[j]
                return en
            if tabu_until[j] > step and not (en < best_e):
                continue
            if en < be:
                be = en
                bj = j
                ties = 1
            elif en == be:
                ties += 1
                if rnd_int(rng, ties) == 0:
                    bj = j
        if ctr[0] >= cap:
            ctr[2] = 2
            return best_e
        if bj < 0:
            bj = rnd_int(rng, n)
            be = flip_energy(s, C, bj)
        apply_flip(s, C, bj)
        e = be
        ctr[1] += 1
        tabu_until[bj] = step + 1 + tenure
        if e < best_e:
            best_e = e
            for q in range(n):
                bests[q] = s[q]
    return best_e


@njit
def energies_of_pool(pop):
    K, n = pop.shape
    C = np.zeros(n, dtype=np.int64)
    out = np.empty(K, dtype=np.int64)
    for i in range(K):
        fill_corr(pop[i], C)
        out[i] = energy_from_corr(C)
    return out


@njit
def run_mts(pop0, eopt, cap, rng, pcomb):
    """One MTS run from initial pool pop0 (K x N int64, copied). Returns int64[4]: tts_primary, tts_secondary, status, generations.
    tts_* is the counter value when E_opt was first evaluated (or at the cap when censored)."""
    K, n = pop0.shape
    pop = pop0.copy()
    ctr = np.zeros(3, dtype=np.int64)
    C = np.zeros(n, dtype=np.int64)
    epop = np.empty(K, dtype=np.int64)
    for i in range(K):
        fill_corr(pop[i], C)
        epop[i] = energy_from_corr(C)
        ctr[0] += 1
        ctr[1] += 1
        if epop[i] == eopt:
            return np.array([ctr[0], ctr[1], 1, 0], dtype=np.int64)
    child = np.empty(n, dtype=np.int64)
    bests = np.empty(n, dtype=np.int64)
    tabu_until = np.empty(n, dtype=np.int64)
    pm = 1.0 / n
    gen = 0
    while True:
        if rnd_float(rng) < pcomb:
            a = rnd_int(rng, K)
            b = rnd_int(rng, K)
            p1 = a if epop[a] <= epop[b] else b
            a = rnd_int(rng, K)
            b = rnd_int(rng, K)
            p2 = a if epop[a] <= epop[b] else b
            cut = 1 + rnd_int(rng, n - 1)
            for q in range(n):
                child[q] = pop[p1, q] if q < cut else pop[p2, q]
        else:
            r = rnd_int(rng, K)
            for q in range(n):
                child[q] = pop[r, q]
        for q in range(n):
            if rnd_float(rng) < pm:
                child[q] = -child[q]
        fill_corr(child, C)
        e = energy_from_corr(C)
        ctr[0] += 1
        ctr[1] += 1
        if e == eopt:
            return np.array([ctr[0], ctr[1], 1, gen], dtype=np.int64)
        M = n // 2 + rnd_int(rng, n + 1)
        lo = max(1, M // 50)
        hi = max(1, M // 10)
        tenure = lo + rnd_int(rng, hi - lo + 1)
        be = tabu_search(child, C, e, M, tenure, tabu_until, bests, rng, ctr, eopt, cap)
        if ctr[2] == 1:
            return np.array([ctr[0], ctr[1], 1, gen], dtype=np.int64)
        if ctr[2] == 2 or ctr[0] >= cap:
            return np.array([ctr[0], ctr[1], 2, gen], dtype=np.int64)
        r = rnd_int(rng, K)
        for q in range(n):
            pop[r, q] = bests[q]
        epop[r] = be
        gen += 1
