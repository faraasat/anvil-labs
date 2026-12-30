"""P87v search engine: memetic tabu search on +-1 polynomials of order <= 4, with the population logged at fixed cost marks.
Same search as experiments/p87j/p87_runner.py (K=100, pcomb 0.9, tabu walk, random replacement); one count per energy of a candidate.
Runs do not know the target: each returns its best energy and the count at which it was first evaluated, so success is decided afterwards."""
import numpy as np
from numba import njit

_G, _C1, _C2 = np.uint64(0x9E3779B97F4A7C15), np.uint64(0xBF58476D1CE4E5B9), np.uint64(0x94D049BB133111EB)
_S30, _S27, _S31, _S11 = np.uint64(30), np.uint64(27), np.uint64(31), np.uint64(11)
K = 100
FEATS = ("log_cost", "best", "mean", "sd", "gap", "spread", "since_best", "gain_best", "gain_mean", "n_energy", "child", "log_n")


@njit
def rnd(st):
    st[0] = st[0] + _G
    z = st[0]
    z = (z ^ (z >> _S30)) * _C1
    z = (z ^ (z >> _S27)) * _C2
    return float((z ^ (z >> _S31)) >> _S11) / 9007199254740992.0


@njit
def rint(st, n):
    return min(int(rnd(st) * n), n - 1)


def instance(fam, n, seed):
    """terms (T x 4, -1 padded) and integer weights. sk: +-1 couplings on all pairs; sat: Max-3-SAT at ratio 4.27 (energy = 8 x violated clauses);
    p4: 4-spin glass on 3n random quadruples, +-1."""
    g = np.random.default_rng([20270051, {"sk": 0, "sat": 1, "p4": 2}[fam], n, seed])
    if fam == "sk":
        i, j = np.triu_indices(n, 1)
        t = np.full((len(i), 4), -1); t[:, 0], t[:, 1] = i, j
        return t, g.choice([-1, 1], len(i))
    if fam == "p4":
        q = set()
        while len(q) < 3 * n:
            q.add(tuple(sorted(g.choice(n, 4, replace=False).tolist())))
        t = np.array(sorted(q))
        return t, g.choice([-1, 1], len(t))
    d = {}
    for _ in range(round(4.27 * n)):  # violated iff every literal is false: prod (1 - a_i s_i), constant dropped
        v = sorted(g.choice(n, 3, replace=False).tolist()); a = g.choice([-1, 1], 3).tolist()
        for m in range(1, 8):
            k = tuple(v[b] for b in range(3) if m >> b & 1); w = 1
            for b in range(3):
                if m >> b & 1:
                    w *= -a[b]
            d[k] = d.get(k, 0) + w
    d = {k: w for k, w in d.items() if w}
    t = np.full((len(d), 4), -1)
    for r, k in enumerate(d):
        t[r, : len(k)] = k
    return t, np.array(list(d.values()))


def compile_terms(t, w, n):
    inc = [[] for _ in range(n)]
    for r, row in enumerate(t):
        for v in row[row >= 0]:
            inc[v].append(r)
    ptr = np.cumsum([0] + [len(x) for x in inc])
    return t.astype(np.int64), w.astype(np.int64), ptr.astype(np.int64), np.array([r for x in inc for r in x], dtype=np.int64)


@njit
def load(s, t, w, val, fld):
    e = 0
    fld[:] = 0
    for r in range(len(w)):
        v = w[r]
        for a in range(4):
            if t[r, a] >= 0:
                v *= s[t[r, a]]
        val[r] = v
        e += v
        for a in range(4):
            if t[r, a] >= 0:
                fld[t[r, a]] += v
    return e


@njit
def flip(s, j, t, ptr, inc, val, fld):
    for p in range(ptr[j], ptr[j + 1]):
        r = inc[p]
        val[r] = -val[r]
        for a in range(4):
            if t[r, a] >= 0:
                fld[t[r, a]] += 2 * val[r]
    s[j] = -s[j]


@njit
def anneal(t, w, ptr, inc, n, b, m, rng):
    """m annealing samples of b proposals, geometric from T0 = rms energy change of a random flip to T0 / 12"""
    S = np.empty((m, n), dtype=np.int64); E = np.empty(m, dtype=np.int64)
    val = np.empty(len(w), dtype=np.int64); fld = np.empty(n, dtype=np.int64)
    q = 0.0
    for r in range(len(w)):
        for a in range(4):
            if t[r, a] >= 0:
                q += 4.0 * w[r] * w[r]
    T0 = (q / n) ** 0.5; ratio = (1 / 12.0) ** (1.0 / max(1, b - 1))
    for i in range(m):
        s = S[i]
        for j in range(n):
            s[j] = 1 if rnd(rng) < 0.5 else -1
        e = load(s, t, w, val, fld); T = T0
        for _ in range(b):
            j = rint(rng, n); d = -2 * fld[j]
            if d <= 0 or rnd(rng) < np.exp(-d / T):
                flip(s, j, t, ptr, inc, val, fld); e += d
            T *= ratio
        E[i] = e
    return S, E


@njit
def features(out, pop, ep, ctr, best, tb, pb, pm, childsum, nchild):
    k, n = pop.shape
    mu = ep.mean(); d = 0.0
    for q in range(n):
        u = 0
        for i in range(k):
            u += pop[i, q] > 0
        d += 2.0 * u * (k - u) / (k * (k - 1.0))
    so = np.sort(ep); un = 1
    for i in range(1, k):
        un += so[i] != so[i - 1]
    out[0] = np.log(ctr); out[1] = best / n; out[2] = mu / n; out[3] = ep.std() / n; out[4] = (mu - best) / n; out[5] = d / n
    out[6] = (ctr - tb) / ctr; out[7] = (pb - best) / n; out[8] = (pm - mu) / n; out[9] = un / k
    out[10] = (childsum / nchild - best) / n if nchild else 0.0; out[11] = np.log(n)
    return mu


@njit
def mts(pop0, t, w, ptr, inc, cap, marks, rng):
    """returns best energy, count at which it was first evaluated, features at the marks. Costs exclude the pool's own price except its K evaluations."""
    k, n = pop0.shape
    pop = pop0.copy(); ep = np.empty(k, dtype=np.int64); val = np.empty(len(w), dtype=np.int64); fld = np.empty(n, dtype=np.int64)
    F = np.zeros((len(marks), 12), dtype=np.float32); im = 0
    ctr = 0; best = 1 << 60; tb = 0; e0 = 0
    for i in range(k):
        ep[i] = load(pop[i], t, w, val, fld); ctr += 1
        if ep[i] < best:
            best = ep[i]; tb = ctr
    e0 = best
    pb = best; pm = ep.mean(); cs = 0.0; nc = 0
    child = np.empty(n, dtype=np.int64); bests = np.empty(n, dtype=np.int64); tabu = np.empty(n, dtype=np.int64)
    while True:
        while im < len(marks) and ctr >= marks[im]:
            pm = features(F[im], pop, ep, ctr, best, tb, pb, pm, cs, nc); pb = best; cs = 0.0; nc = 0; im += 1
        if ctr >= cap:
            return best, tb, F, e0
        if rnd(rng) < 0.9:
            a = rint(rng, k); b = rint(rng, k); p1 = a if ep[a] <= ep[b] else b
            a = rint(rng, k); b = rint(rng, k); p2 = a if ep[a] <= ep[b] else b
            cut = 1 + rint(rng, n - 1)
            for q in range(n):
                child[q] = pop[p1, q] if q < cut else pop[p2, q]
        else:
            child[:] = pop[rint(rng, k)]
        for q in range(n):
            if rnd(rng) < 1.0 / n:
                child[q] = -child[q]
        e = load(child, t, w, val, fld); ctr += 1
        if e < best:
            best = e; tb = ctr
        M = n // 2 + rint(rng, n + 1); lo = max(1, M // 50); ten = lo + rint(rng, max(1, M // 10) - lo + 1)
        be = e; bests[:] = child; tabu[:] = -1
        for step in range(M):
            bj = -1; bd = 1 << 60; ties = 0
            for j in range(n):
                en = e - 2 * fld[j]; ctr += 1
                if en < best:
                    best = en; tb = ctr
                if tabu[j] > step and not en < be:
                    continue
                if en < bd:
                    bd = en; bj = j; ties = 1
                elif en == bd:
                    ties += 1
                    if rint(rng, ties) == 0:
                        bj = j
            if bj < 0:
                bj = rint(rng, n); bd = e - 2 * fld[bj]
            flip(child, bj, t, ptr, inc, val, fld); e = bd; tabu[bj] = step + 1 + ten
            if e < be:
                be = e; bests[:] = child
        r = rint(rng, k); pop[r] = bests; ep[r] = be; cs += be; nc += 1
