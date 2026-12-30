"""P87l: ANVIL on a third problem. +-J spin glass E = sum over edges of w_ij s_i s_j, w=+-1, on random 3-regular graphs (nbr columns 0-2 neighbours, 3-5 weights), with the same memetic tabu search, annealing pool and self-avoiding walk as the LABS study, same counting (one count per neighbour energy). Exact optima from CP-SAT. Usage: python sg.py gen|bar|mts|saw ..."""
import sys, os, time, json, csv, argparse
import numpy as np
import p87_runner as pr
njit = pr.njit
rnd64, rnd_float, rnd_int = pr.rnd64, pr.rnd_float, pr.rnd_int


def gen3reg(n, seed):
    """random 3-regular simple graph by repeated pairing; returns (n,6) int64: neighbours in columns 0-2, weights in 3-5"""
    rng = np.random.default_rng(seed)
    while True:
        pts = np.repeat(np.arange(n), 3); rng.shuffle(pts); pairs = pts.reshape(-1, 2); ok = True; seen = set()
        for a, b in pairs:
            if a == b or (min(a, b), max(a, b)) in seen: ok = False; break
            seen.add((min(a, b), max(a, b)))
        if ok: break
    nbr = np.zeros((n, 3), dtype=np.int64); deg = np.zeros(n, dtype=np.int64)
    for a, b in pairs:
        nbr[a, deg[a]] = b; deg[a] += 1; nbr[b, deg[b]] = a; deg[b] += 1
    w = np.zeros((n, 3), dtype=np.int64); rg = np.random.default_rng(seed + 7)
    for i in range(n):
        for k in range(3):
            j = nbr[i, k]
            if i < j:
                v = 1 if rg.random() < 0.5 else -1; w[i, k] = v; kk = int(np.where(nbr[j] == i)[0][0]); w[j, kk] = v
    return np.concatenate([nbr, w], axis=1)


def exact_opt(nbr, tlim=600):
    """minimum of E = sum_edges w_ij s_i s_j = sum(w) - 2*(weighted cut), proven by CP-SAT; returns (E_opt, proven)"""
    from ortools.sat.python import cp_model
    n = len(nbr); m = cp_model.CpModel(); x = [m.NewBoolVar(f"x{i}") for i in range(n)]; terms = []; tot = 0
    for i in range(n):
        for k in range(3):
            j = int(nbr[i, k]); w = int(nbr[i, 3 + k])
            if i < j:
                z = m.NewBoolVar(""); m.AddBoolXOr([x[i], x[j], z.Not()]); terms.append(w * z); tot += w
    m.Add(x[0] == 0); m.Maximize(sum(terms)); sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = tlim; sv.parameters.num_workers = 4
    st = sv.Solve(m); return tot - 2 * int(round(sv.ObjectiveValue())), st == cp_model.OPTIMAL


@njit
def fields(s, nbr, h):
    n = len(s)
    for j in range(n):
        h[j] = nbr[j, 3] * s[nbr[j, 0]] + nbr[j, 4] * s[nbr[j, 1]] + nbr[j, 5] * s[nbr[j, 2]]


@njit
def energy(s, h):
    e = 0
    for j in range(len(s)):
        e += s[j] * h[j]
    return e // 2


@njit
def apply_flip(s, h, nbr, j):
    s[j] = -s[j]
    for k in range(3):
        h[nbr[j, k]] += 2 * s[j] * nbr[j, 3 + k]


@njit
def tabu_search(s, h, nbr, e, M, tenure, tabu_until, bests, rng, ctr, eopt, cap):
    n = len(s); best_e = e
    for j in range(n):
        bests[j] = s[j]; tabu_until[j] = -1
    for step in range(M):
        bj = -1; be = 1 << 60; ties = 0
        for j in range(n):
            en = e - 2 * s[j] * h[j]; ctr[0] += 1
            if en == eopt:
                ctr[1] += 1; ctr[2] = 1
                for q in range(n): bests[q] = s[q]
                bests[j] = -s[j]
                return en
            if tabu_until[j] > step and not (en < best_e): continue
            if en < be: be = en; bj = j; ties = 1
            elif en == be:
                ties += 1
                if rnd_int(rng, ties) == 0: bj = j
        if ctr[0] >= cap:
            ctr[2] = 2; return best_e
        if bj < 0:
            bj = rnd_int(rng, n); be = e - 2 * s[bj] * h[bj]
        apply_flip(s, h, nbr, bj); e = be; ctr[1] += 1; tabu_until[bj] = step + 1 + tenure
        if e < best_e:
            best_e = e
            for q in range(n): bests[q] = s[q]
    return best_e


@njit
def run_mts(pop0, nbr, eopt, cap, rng, pcomb):
    K, n = pop0.shape; pop = pop0.copy(); ctr = np.zeros(3, dtype=np.int64); h = np.zeros(n, dtype=np.int64); epop = np.empty(K, dtype=np.int64)
    for i in range(K):
        fields(pop[i], nbr, h); epop[i] = energy(pop[i], h); ctr[0] += 1; ctr[1] += 1
        if epop[i] == eopt: return np.array([ctr[0], ctr[1], 1, 0], dtype=np.int64)
    child = np.empty(n, dtype=np.int64); bests = np.empty(n, dtype=np.int64); tabu_until = np.empty(n, dtype=np.int64); pm = 1.0 / n; gen = 0
    while True:
        if rnd_float(rng) < pcomb:
            a = rnd_int(rng, K); b = rnd_int(rng, K); p1 = a if epop[a] <= epop[b] else b
            a = rnd_int(rng, K); b = rnd_int(rng, K); p2 = a if epop[a] <= epop[b] else b
            cut = 1 + rnd_int(rng, n - 1)
            for q in range(n): child[q] = pop[p1, q] if q < cut else pop[p2, q]
        else:
            r = rnd_int(rng, K)
            for q in range(n): child[q] = pop[r, q]
        for q in range(n):
            if rnd_float(rng) < pm: child[q] = -child[q]
        fields(child, nbr, h); e = energy(child, h); ctr[0] += 1; ctr[1] += 1
        if e == eopt: return np.array([ctr[0], ctr[1], 1, gen], dtype=np.int64)
        M = n // 2 + rnd_int(rng, n + 1); lo = max(1, M // 50); hi = max(1, M // 10); tenure = lo + rnd_int(rng, hi - lo + 1)
        be = tabu_search(child, h, nbr, e, M, tenure, tabu_until, bests, rng, ctr, eopt, cap)
        if ctr[2] == 1: return np.array([ctr[0], ctr[1], 1, gen], dtype=np.int64)
        if ctr[2] == 2 or ctr[0] >= cap: return np.array([ctr[0], ctr[1], 2, gen], dtype=np.int64)
        r = rnd_int(rng, K)
        for q in range(n): pop[r, q] = bests[q]
        epop[r] = be; gen += 1


@njit
def random_batch(n, nsamp, nbr, rng, states, energies):
    s = np.empty(n, dtype=np.int64); h = np.zeros(n, dtype=np.int64)
    for r in range(nsamp):
        for q in range(n): s[q] = 1 if rnd_float(rng) < 0.5 else -1
        fields(s, nbr, h); energies[r] = energy(s, h)
        for q in range(n): states[r, q] = s[q]


@njit
def sa_batch(n, nbr, b, T0, T1, nsamp, rng, states, energies):
    s = np.empty(n, dtype=np.int64); h = np.zeros(n, dtype=np.int64); ratio = (T1 / T0) ** (1.0 / max(1, b - 1))
    for r in range(nsamp):
        for q in range(n): s[q] = 1 if rnd_float(rng) < 0.5 else -1
        fields(s, nbr, h); e = energy(s, h); T = T0
        for t in range(b):
            j = rnd_int(rng, n); d = -2 * s[j] * h[j]
            if d <= 0 or rnd_float(rng) < np.exp(-d / T):
                apply_flip(s, h, nbr, j); e += d
            T *= ratio
        energies[r] = e
        for q in range(n): states[r, q] = s[q]


def sa_samples(n, nbr, nsamp, rng, b, T0=2.0, T1=0.2, chunk=20000):
    en = np.empty(nsamp, dtype=np.int64); st = np.empty((nsamp, n), dtype=np.int8)
    for a in range(0, nsamp, chunk):
        m_ = min(chunk, nsamp - a); s2 = np.empty((m_, n), dtype=np.int64); e2 = np.empty(m_, dtype=np.int64)
        sa_batch(n, nbr, b, T0, T1, m_, rng, s2, e2); en[a:a + m_] = e2; st[a:a + m_] = s2
    return st, en


def make_pool(arm, n, nbr, rng, K=100, nsamp=100000, bmult=40):
    if arm == "R":
        st = np.empty((K, n), dtype=np.int64); e = np.empty(K, dtype=np.int64); random_batch(n, K, nbr, rng, st, e); return st, K
    st, en = sa_samples(n, nbr, nsamp, rng, bmult * n); st = st.astype(np.int64); cost = nsamp * (bmult * n + 1); order = np.argsort(en, kind="stable")
    seen, out = set(), []
    for i in order:
        key = st[i].tobytes()
        if key in seen: continue
        seen.add(key); out.append(st[i])
        if len(out) == K: break
    while len(out) < K: out.append(out[0])
    return np.array(out, dtype=np.int64), cost


@njit
def saw_run(n, nbr, L, eopt, cap, rng):
    z = np.empty(n, dtype=np.uint64)
    for j in range(n): z[j] = rnd64(rng)
    size = 1
    while size < 4 * (L + 1): size *= 2
    table = np.zeros(size, dtype=np.uint64); s = np.empty(n, dtype=np.int64); h = np.zeros(n, dtype=np.int64); ctr = 0
    while True:
        hh = np.uint64(0)
        for j in range(n):
            if rnd_float(rng) < 0.5: s[j] = 1
            else:
                s[j] = -1; hh ^= z[j]
        table[:] = 0; fields(s, nbr, h); e = energy(s, h); ctr += 1
        if e == eopt: return np.array([ctr, 1], dtype=np.int64)
        idx = int(hh) & (size - 1)
        while table[idx] != 0: idx = (idx + 1) & (size - 1)
        table[idx] = hh | np.uint64(1)
        for step in range(L):
            bj = -1; be = 1 << 60; ties = 0
            for j in range(n):
                en = e - 2 * s[j] * h[j]; ctr += 1
                if en == eopt: return np.array([ctr, 1], dtype=np.int64)
                hn = hh ^ z[j]; key = hn | np.uint64(1); idx = int(hn) & (size - 1); seen = False
                while table[idx] != 0:
                    if table[idx] == key: seen = True; break
                    idx = (idx + 1) & (size - 1)
                if seen: continue
                if en < be: be = en; bj = j; ties = 1
                elif en == be:
                    ties += 1
                    if rnd_int(rng, ties) == 0: bj = j
            if ctr >= cap: return np.array([cap, 2], dtype=np.int64)
            if bj < 0: break
            e = be; apply_flip(s, h, nbr, bj); hh ^= z[bj]; idx = int(hh) & (size - 1)
            while table[idx] != 0: idx = (idx + 1) & (size - 1)
            table[idx] = hh | np.uint64(1)


def inst(n, gseed=20270200):
    return gen3reg(n, gseed + n)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("case", choices=["gen", "bar", "mts", "saw"]); ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--eopt", type=int, default=0); ap.add_argument("--rep", type=int, default=0); ap.add_argument("--run", type=int, default=0); ap.add_argument("--arm", default="R")
    ap.add_argument("--nsamp", type=int, default=100000); ap.add_argument("--master", type=int, default=20270201); ap.add_argument("--cap", type=int, default=2_000_000_000); ap.add_argument("--m", type=int, default=4)
    ap.add_argument("--out", default="sg_rows.csv"); a = ap.parse_args(); n = a.n; nbr = inst(n); t0 = time.time()
    if a.case == "gen":
        e, ok = exact_opt(nbr); row = dict(kind="gen", n=n, eopt=e, proven=int(ok), secs=round(time.time() - t0, 1))
    elif a.case == "bar":
        rng = np.random.SeedSequence([a.master, n, a.rep, 9]).generate_state(1, dtype=np.uint64).copy(); st, en = sa_samples(n, nbr, a.nsamp, rng, 40 * n)
        k = int((en == a.eopt).sum()); row = dict(kind="bar", n=n, rep=a.rep, nsamp=a.nsamp, n_opt=k, p=k / a.nsamp, best=int(en.min()), c=40 * n + 1, core_s=round(time.time() - t0, 2))
    elif a.case == "mts":
        ai = {"R": 0, "SADIV": 1}[a.arm]; rng = np.random.SeedSequence([a.master, n, ai, a.run, 0]).generate_state(1, dtype=np.uint64).copy(); pool, cost = make_pool(a.arm, n, nbr, rng, nsamp=a.nsamp)
        rng2 = np.random.SeedSequence([a.master, n, ai, a.run, 1]).generate_state(1, dtype=np.uint64).copy(); r = run_mts(pool, nbr, a.eopt, a.cap, rng2, 0.9)
        row = dict(kind="mts", n=n, arm=a.arm, run=a.run, tts1=int(r[0]), status=int(r[2]), seed_cost=cost, core_s=round(time.time() - t0, 2))
    else:
        rng = np.random.SeedSequence([a.master, n, a.m, a.run]).generate_state(1, dtype=np.uint64).copy(); r = saw_run(n, nbr, a.m * n, a.eopt, a.cap, rng)
        row = dict(kind="saw", n=n, run=a.run, tts1=int(r[0]), status=int(r[1]), seed_cost=0, core_s=round(time.time() - t0, 2))
    new = not os.path.exists(a.out)
    with open(a.out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row)); (w.writeheader() if new else None); w.writerow(row)
    print(json.dumps(row))


if __name__ == "__main__":
    main()
