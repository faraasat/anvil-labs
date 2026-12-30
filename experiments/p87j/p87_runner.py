"""P87j self-contained Colab runner: SA sampler, MTS and a per-case CLI that appends ONE csv row.
Deps: numpy, numba (both preinstalled on Colab). No repo checkout needed.
Code copied from scripts/p87 (nb, labs, mts, seeds) so results match the repo kernel."""
import sys, os, time, json, csv, argparse, warnings
import numpy as np
warnings.filterwarnings("ignore", category=RuntimeWarning); np.seterr(over="ignore")
import numba
njit = numba.njit(cache=False, nogil=True)


TIER = {"dev": 0, "A": 1, "B": 2, "dry": 3}
ARM = {"R": 0, "C-SA-4N": 1, "C-SA-40N": 2, "C-SA-400N": 3, "C-TABU": 4, "C-RAND": 5, "C-DIV": 6, "Q": 7,
       "PLANT": 8, "WORST": 9, "SINGLE": 10, "R2": 11, "MISC": 12}
ROLE = {"pool": 0, "mts": 1, "sa": 2, "tabu": 3, "rand": 4, "plant": 5, "dcqo": 6, "dev": 7, "ks": 8, "boot": 9}

_G = np.uint64(0x9E3779B97F4A7C15)
_C1 = np.uint64(0xBF58476D1CE4E5B9)
_C2 = np.uint64(0x94D049BB133111EB)
_S30, _S27, _S31, _S11 = np.uint64(30), np.uint64(27), np.uint64(31), np.uint64(11)
_INV53 = 1.0 / 9007199254740992.0


def make_state(tier, N, arm, rep, run, role):
    """uint64[1] splitmix64 state derived from SeedSequence of the registered stream tuple."""
    ss = np.random.SeedSequence([MASTER, TIER[tier], int(N), ARM[arm], int(rep), int(run), ROLE[role]])
    return ss.generate_state(1, dtype=np.uint64).copy()


@njit
def rnd64(st):
    st[0] = st[0] + _G
    z = st[0]
    z = (z ^ (z >> _S30)) * _C1
    z = (z ^ (z >> _S27)) * _C2
    return z ^ (z >> _S31)


@njit
def rnd_float(st):
    return float(rnd64(st) >> _S11) * _INV53


@njit
def rnd_int(st, n):
    """uniform integer in [0, n)"""
    v = int(rnd_float(st) * n)
    if v >= n:
        v = n - 1
    return v


@njit
def energy(s):
    n = len(s)
    e = 0
    for k in range(1, n):
        c = 0
        for i in range(n - k):
            c += s[i] * s[i + k]
        e += c * c
    return e


@njit
def fill_corr(s, C):
    n = len(s)
    for k in range(1, n):
        c = 0
        for i in range(n - k):
            c += s[i] * s[i + k]
        C[k] = c
    C[0] = 0


@njit
def energy_from_corr(C):
    e = 0
    for k in range(1, len(C)):
        e += C[k] * C[k]
    return e


@njit
def flip_energy(s, C, j):
    """energy of s with spin j flipped, O(N), s and C untouched"""
    n = len(s)
    sj2 = 2 * s[j]
    e = 0
    for k in range(1, n):
        d = 0
        if j + k < n:
            d += s[j + k]
        if j - k >= 0:
            d += s[j - k]
        c = C[k] - sj2 * d
        e += c * c
    return e


@njit
def apply_flip(s, C, j):
    n = len(s)
    sj2 = 2 * s[j]
    for k in range(1, n):
        d = 0
        if j + k < n:
            d += s[j + k]
        if j - k >= 0:
            d += s[j - k]
        C[k] -= sj2 * d
    s[j] = -s[j]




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





OPT = {16: 24, 17: 32, 18: 25, 19: 29, 20: 26, 21: 26, 22: 39, 23: 47, 24: 36, 25: 36, 26: 45, 27: 37, 28: 50, 29: 62, 30: 59, 31: 67, 32: 64, 33: 64, 34: 65, 35: 73,
       36: 82, 37: 86, 38: 87, 40: 108, 41: 108, 43: 109, 45: 118, 42: 101, 44: 122, 46: 131, 48: 140, 50: 153}  # 16-37 Packebusch and Mertens 2016; 38-50 as in results/p87d/ceiling.json; 41, 43, 45 as registered in docs/phases/p87j-seed-criterion-bar-curve.md


def sa_samples(N, nsamp, rng, b, T0=2.0, T1=0.2, chunk=20000):
    en = np.empty(nsamp, dtype=np.int64); st = np.empty((nsamp, N), dtype=np.int8) if nsamp * N < 3e8 else None
    for a in range(0, nsamp, chunk):
        m_ = min(chunk, nsamp - a); s2 = np.empty((m_, N), dtype=np.int64); e2 = np.empty(m_, dtype=np.int64)
        sa_batch(N, b, T0, T1, m_, rng, s2, e2); en[a:a + m_] = e2
        if st is not None: st[a:a + m_] = s2
    return st, en


def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def case_bar(a):
    """annealing bar-curve case: one (N, rep) = a.nsamp SA samples at b = a.bmult*N proposals each; row: p = share of samples that are exact optima, cost per sample."""
    t0 = time.time(); N = a.N
    rng = np.random.SeedSequence([a.master, 87, N, a.rep]).generate_state(1, dtype=np.uint64).copy()
    _, en = sa_samples(N, a.nsamp, rng, a.bmult * N)
    k = int((en == OPT[N]).sum())
    return dict(kind="bar", N=N, rep=a.rep, nsamp=a.nsamp, b=a.bmult * N, n_opt=k, p=k / a.nsamp, best=int(en.min()), cost_per_sample=a.bmult * N + 1,
                core_s=round(time.time() - t0, 2))


def make_pool(arm, N, rng, K=100, nsamp=100000, bmult=40):
    """arm R: random start pool (K uniform samples, cost K); SA40N: best of nsamp annealing samples repeated K times; SADIV: K distinct lowest-energy samples."""
    if arm == "R":
        st = np.empty((K, N), dtype=np.int64); e = np.empty(K, dtype=np.int64); random_batch(N, K, rng, st, e); return st, K
    st, en = sa_samples(N, nsamp, rng, bmult * N)
    if st is None: raise MemoryError("too many samples to keep")
    st = st.astype(np.int64); cost = nsamp * (bmult * N + 1)
    order = np.argsort(en, kind="stable")
    if arm == "SA40N":
        return np.tile(st[order[0]], (K, 1)), cost
    seen, out = set(), []
    for i in order:
        key = st[i].tobytes()
        if key in seen: continue
        seen.add(key); out.append(st[i])
        if len(out) == K: break
    while len(out) < K: out.append(out[0])
    return np.array(out, dtype=np.int64), cost


def case_mts(a):
    """one MTS run from pool arm a.arm at length N; row has tts (primary counter), seed cost, status. Cap from --cap (default 2e9)."""
    t0 = time.time(); N = a.N; ai = {"R": 0, "SADIV": 1, "SA40N": 2}[a.arm]
    sp = np.random.SeedSequence([a.master, N, ai, a.run, 0]); rng = sp.generate_state(1, dtype=np.uint64).copy()
    pool, cost = make_pool(a.arm, N, rng)
    rng2 = np.random.SeedSequence([a.master, N, ai, a.run, 1]).generate_state(1, dtype=np.uint64).copy()
    r = run_mts(pool, OPT[N], a.cap, rng2, 0.9)
    return dict(kind="mts", N=N, arm=a.arm, run=a.run, master=a.master, tts1=int(r[0]), tts2=int(r[1]), status=int(r[2]), gens=int(r[3]), seed_cost=cost,
                core_s=round(time.time() - t0, 2))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("case", choices=["bar", "mts"]); ap.add_argument("--N", type=int, required=True)
    ap.add_argument("--rep", type=int, default=0); ap.add_argument("--run", type=int, default=0); ap.add_argument("--arm", default="R")
    ap.add_argument("--nsamp", type=int, default=100000); ap.add_argument("--bmult", type=int, default=40); ap.add_argument("--master", type=int, default=20270001)
    ap.add_argument("--cap", type=int, default=2_000_000_000); ap.add_argument("--out", default="rows.csv")
    a = ap.parse_args(); row = case_bar(a) if a.case == "bar" else case_mts(a)
    new = not os.path.exists(a.out)
    with open(a.out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row)); (w.writeheader() if new else None); w.writerow(row); f.flush()
    print(json.dumps(row))


if __name__ == "__main__":
    main()
