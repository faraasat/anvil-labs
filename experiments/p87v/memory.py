"""P87v memory test (registered in docs/phases/p87v-learned-seed-price.md, 2026-12-30, before any run).
python memory.py log OUT FAMSPEC[,FAMSPEC...] INST0 INST1 searches (arms R and A10) and the memory statistic, one npz per instance
python memory.py mem OUT fam n INST0 INST1         memory statistic only, for existing pilot instances (sk, sat, p4)
FAMSPEC  mixA_B: n=70, 3n random quadruples with couplings +-B and 3n/2 random pairs with couplings +-A.
Memory: 20 starts that are the best of a 10-sweep pool (100 samples) and 20 uniform starts; from each, 20 tabu phases of n steps
(the inner search of mts). m = mean overlap |s0.s|/n with the start for pool starts minus that for uniform starts. Two baselines are kept:
g0 = energy gap of the starts and g1 = energy gap after the short search, both over the sd of uniform start energies."""
import sys, os, time, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numba import njit
import pubo as P

CAP = 30_000_000; MARKS = np.unique(np.geomspace(1e4, CAP, 26).astype(np.int64)); RUNS = {"R": 200, "A10": 100}; NS = 20; PH = 20


def rng(*k):
    return np.random.SeedSequence([20270061, *k]).generate_state(1, dtype=np.uint64).copy()


def mix_instance(a, b, n, seed):
    g = np.random.default_rng([20270062, a, b, n, seed]); q, p = set(), set()
    while len(q) < 3 * n:
        q.add(tuple(sorted(g.choice(n, 4, replace=False).tolist())))
    while len(p) < 3 * n // 2:
        p.add(tuple(sorted(g.choice(n, 2, replace=False).tolist())))
    t = []; w = []
    if b:
        t += [list(x) for x in sorted(q)]; w += (b * g.choice([-1, 1], len(q))).tolist()
    if a:
        t += [list(x) + [-1, -1] for x in sorted(p)]; w += (a * g.choice([-1, 1], len(p))).tolist()
    return np.array(t, dtype=np.int64), np.array(w, dtype=np.int64)


def inst(fam, n, i):
    if fam.startswith("mix"):
        a, b = map(int, fam[3:].split("_")); return mix_instance(a, b, n, i)
    return P.instance(fam, n, i)


@njit
def walk(s, t, w, ptr, inc, n, phases, rng):
    """phases of the inner tabu search of mts from s; returns the best state and its energy"""
    val = np.empty(len(w), dtype=np.int64); fld = np.empty(n, dtype=np.int64); e = P.load(s, t, w, val, fld)
    be = e; bs = s.copy(); tabu = np.empty(n, dtype=np.int64)
    for ph in range(phases):
        M = n; lo = max(1, M // 50); ten = lo + P.rint(rng, max(1, M // 10) - lo + 1); tabu[:] = -1
        for step in range(M):
            bj = -1; bd = 1 << 60; ties = 0
            for j in range(n):
                en = e - 2 * fld[j]
                if tabu[j] > step and not en < be:
                    continue
                if en < bd:
                    bd = en; bj = j; ties = 1
                elif en == bd:
                    ties += 1
                    if P.rint(rng, ties) == 0:
                        bj = j
            if bj < 0:
                bj = P.rint(rng, n); bd = e - 2 * fld[bj]
            P.flip(s, bj, t, ptr, inc, val, fld); e = bd; tabu[bj] = step + 1 + ten
            if e < be:
                be = e; bs[:] = s
    return bs, be


def memory(C, n, key):
    out = {}
    for arm in ("A10", "R"):
        ov, e0, e1 = [], [], []
        for r in range(NS):
            st = rng(*key, 7, 0 if arm == "R" else 1, r)
            if arm == "R":
                s = np.where(np.random.default_rng(st[0]).random(n) < 0.5, 1, -1).astype(np.int64)
            else:
                S, E = P.anneal(*C, n, 10 * n, 100, st); s = S[int(np.argmin(E))].astype(np.int64).copy()
            val = np.empty(len(C[1]), dtype=np.int64); fld = np.empty(n, dtype=np.int64); e0.append(P.load(s, C[0], C[1], val, fld))
            bs, be = walk(s.copy(), *C, n, PH, rng(*key, 8, 0 if arm == "R" else 1, r)); ov.append(abs(int(s @ bs)) / n); e1.append(be)
        out[arm] = dict(ov=np.array(ov), e0=np.array(e0, float), e1=np.array(e1, float))
    sd = out["R"]["e0"].std() or 1.0
    return dict(m=float(out["A10"]["ov"].mean() - out["R"]["ov"].mean()), ov_pool=float(out["A10"]["ov"].mean()), ov_rand=float(out["R"]["ov"].mean()),
                g0=float((out["R"]["e0"].mean() - out["A10"]["e0"].mean()) / sd), g1=float((out["R"]["e1"].mean() - out["A10"]["e1"].mean()) / sd))


def pool(arm, C, n, st):
    if arm == "R":
        s = np.where(np.random.default_rng(st[0]).random((P.K, n)) < 0.5, 1, -1).astype(np.int64); return s, 0
    S, E = P.anneal(*C, n, 10 * n, 100, st)
    _, u = np.unique(S, axis=0, return_index=True); u = u[np.argsort(E[u], kind="stable")][: P.K]
    if len(u) < P.K:
        u = np.resize(u, P.K)
    return S[u].astype(np.int64), 100 * (10 * n + 1)


def job(a):
    mode, out, fam, n, i = a; t0 = time.time(); fi = sum(map(ord, fam))
    C = P.compile_terms(*inst(fam, n, i), n); res = dict(fam=fam, n=n, inst=i, **memory(C, n, (fi, n, i)))
    if mode == "log":
        R = {}
        for ai, arm in enumerate(RUNS):
            rows = []
            for r in range(RUNS[arm]):
                s, c = pool(arm, C, n, rng(fi, n, i, ai, r, 0)); rows.append((c,) + P.mts(s, *C, CAP, MARKS, rng(fi, n, i, ai, r, 1)))
            R[arm] = dict(cost=np.array([x[0] for x in rows]), best=np.array([x[1] for x in rows]), tb=np.array([x[2] for x in rows]), e0=np.array([x[4] for x in rows]))
        tgt = min(int(v["best"].min()) for v in R.values())
        np.savez_compressed(os.path.join(out, f"{fam}_{n}_{i}.npz"), target=tgt, marks=MARKS, **{f"{k}_{q}": x for k, v in R.items() for q, x in v.items()})
        res["hits"] = {k: int((v["best"] == tgt).sum()) for k, v in R.items()}
    res["core_s"] = round(time.time() - t0, 1); return res


if __name__ == "__main__":
    mode, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
    if mode == "test":  # engine check on one small mixed instance, and determinism of the memory statistic
        C = P.compile_terms(*mix_instance(1, 2, 14, 0), 14); import itertools
        S = np.array(list(itertools.product((-1, 1), repeat=14)), dtype=np.int64); val = np.empty(len(C[1]), dtype=np.int64); f = np.empty(14, dtype=np.int64)
        E = np.array([P.load(s, C[0], C[1], val, f) for s in S]); bs, be = walk(S[5].copy(), *C, 14, 30, rng(1)); assert be >= E.min() and P.load(bs, C[0], C[1], val, f) == be
        a1, a2 = memory(C, 14, (1, 2, 3)), memory(C, 14, (1, 2, 3)); assert a1 == a2; print("test ok", E.min(), be, a1, flush=True); sys.exit()
    if mode == "log":
        fams = sys.argv[3].split(","); i0, i1 = map(int, sys.argv[4:6]); J = [(mode, out, f, 70, i) for f in fams for i in range(i0, i1)]
    else:
        fam, n, i0, i1 = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); J = [(mode, out, fam, n, i) for i in range(i0, i1)]
    with ProcessPoolExecutor(os.cpu_count()) as ex, open(os.path.join(out, "memory.jsonl"), "a") as fh:
        for r in ex.map(job, J):
            fh.write(json.dumps(r) + "\n"); fh.flush(); print(json.dumps(r), flush=True)
