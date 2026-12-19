"""P87j Light B: self-avoiding-walk (SAW) classical baseline for LABS, same evaluation counter as MTS (one count per neighbour energy). python saw.py dev | test"""
import sys, os, csv, time, multiprocessing as mp
import numpy as np
from numba import njit
import p87_runner as pr


@njit
def saw_run(n, L, eopt, cap, rng):
    """Restart from a uniform random sequence every L steps; each step moves to the best neighbour not yet visited in the current walk (visited set = Zobrist hashes). Returns [evals_to_opt_or_cap, status]."""
    z = np.empty(n, dtype=np.uint64)
    for j in range(n):
        z[j] = pr.rnd64(rng)
    size = 1
    while size < 4 * (L + 1):
        size *= 2
    table = np.zeros(size, dtype=np.uint64)
    s = np.empty(n, dtype=np.int64); C = np.zeros(n, dtype=np.int64)
    ctr = 0
    while True:
        h = np.uint64(0)
        for j in range(n):
            if pr.rnd_float(rng) < 0.5:
                s[j] = 1
            else:
                s[j] = -1
                h ^= z[j]
        table[:] = 0
        pr.fill_corr(s, C); e = pr.energy_from_corr(C); ctr += 1
        if e == eopt:
            return np.array([ctr, 1], dtype=np.int64)
        m = (h | np.uint64(1)) & np.uint64(size - 1)
        # insert start
        idx = int(h) & (size - 1)
        while table[idx] != 0:
            idx = (idx + 1) & (size - 1)
        table[idx] = h | np.uint64(1)
        for step in range(L):
            bj = -1; be = 1 << 60; ties = 0
            for j in range(n):
                en = pr.flip_energy(s, C, j); ctr += 1
                if en == eopt:
                    return np.array([ctr, 1], dtype=np.int64)
                hn = h ^ z[j]; key = hn | np.uint64(1)
                idx = int(hn) & (size - 1); seen = False
                while table[idx] != 0:
                    if table[idx] == key:
                        seen = True; break
                    idx = (idx + 1) & (size - 1)
                if seen:
                    continue
                if en < be:
                    be = en; bj = j; ties = 1
                elif en == be:
                    ties += 1
                    if pr.rnd_int(rng, ties) == 0:
                        bj = j
            if ctr >= cap:
                return np.array([cap, 2], dtype=np.int64)
            if bj < 0:
                break
            pr.apply_flip(s, C, bj); h ^= z[bj]
            idx = int(h) & (size - 1)
            while table[idx] != 0:
                idx = (idx + 1) & (size - 1)
            table[idx] = h | np.uint64(1)


def one(t):
    N, Lm, run, master, cap = t
    rng = np.random.SeedSequence([master, N, Lm, run]).generate_state(1, dtype=np.uint64).copy()
    t0 = time.time(); r = saw_run(N, Lm * N, pr.OPT[N], cap, rng)
    return dict(N=N, Lmult=Lm, run=run, tts=int(r[0]), status=int(r[1]), core_s=round(time.time() - t0, 2))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "test":
        print(one((20, 4, 0, 1, 10**8)))
    elif mode == "dev":
        out = sys.argv[2]; Ns = [int(x) for x in sys.argv[3].split(",")]; Ls = [int(x) for x in sys.argv[4].split(",")]; runs = int(sys.argv[5]); cap = int(float(sys.argv[6])); master = int(sys.argv[7])
        tasks = [(N, Lm, r, master, cap) for r in range(runs) for N in Ns for Lm in Ls]
        new = not os.path.exists(out); f = open(out, "a", newline=""); w = None
        with mp.Pool(int(os.environ.get("NP", "8"))) as p:
            for row in p.imap_unordered(one, tasks):
                if w is None:
                    w = csv.DictWriter(f, fieldnames=list(row))
                    if new: w.writeheader()
                w.writerow(row); f.flush()
