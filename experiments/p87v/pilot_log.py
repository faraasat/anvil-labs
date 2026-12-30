"""P87v step 1: log searches. python pilot_log.py OUT MODE   MODE = test | size | main | curve"""
import sys, os, json, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import pubo as P

OUT, MODE = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
CAP = 30_000_000; MARKS = np.unique(np.geomspace(1e4, CAP, 26).astype(np.int64))
ARMS = {"R": None, "A1": (100, 10), "A2": (1000, 40)}  # samples, sweeps per sample
RUNS = {"R": 200, "A1": 100, "A2": 60}
if MODE == "curve":  # price curve: 100 samples of 1 to 300 sweeps, new instances 40 to 79; arm number gives the sweeps
    ARMS = {"R": None, **{f"A{s}": (100, s) for s in (1, 3, 10, 30, 100, 300)}}; RUNS = {a: 100 for a in ARMS}


def rng(*k):
    return np.random.SeedSequence([20270052, *k]).generate_state(1, dtype=np.uint64).copy()


def pool(arm, C, n, st):
    if arm == "R":
        s = np.empty((P.K, n), dtype=np.int64)
        for i in range(P.K):
            for j in range(n):
                s[i, j] = 1 if P.rnd(st) < 0.5 else -1
        return s, 0
    m, sw = ARMS[arm]; S, E = P.anneal(*C, n, sw * n, m, st)
    _, u = np.unique(S, axis=0, return_index=True); u = u[np.argsort(E[u], kind="stable")][: P.K]
    if len(u) < P.K:
        u = np.resize(u, P.K)
    return S[u], m * (sw * n + 1)


def job(a):
    fam, n, inst, runs, cap = a; t0 = time.time(); fi = {"sk": 0, "sat": 1, "p4": 2}[fam]
    C = P.compile_terms(*P.instance(fam, n, inst), n); mk = MARKS[MARKS <= cap]; R = {}
    for ai, arm in enumerate(ARMS):
        rows = []
        for r in range(runs[arm]):
            s, c = pool(arm, C, n, rng(fi, n, inst, ai, r, 0)); rows.append((c,) + P.mts(s, *C, cap, mk, rng(fi, n, inst, ai, r, 1)))
        R[arm] = dict(cost=np.array([x[0] for x in rows]), best=np.array([x[1] for x in rows]), tb=np.array([x[2] for x in rows]),
                      F=np.array([x[3] for x in rows]), e0=np.array([x[4] for x in rows]))
    tgt = min(int(v["best"].min()) for v in R.values()); hits = {k: int((v["best"] == tgt).sum()) for k, v in R.items()}
    np.savez_compressed(os.path.join(OUT, f"{fam}_{n}_{inst}.npz"), target=tgt, marks=mk, **{f"{k}_{q}": x for k, v in R.items() for q, x in v.items()})
    v = R["R"]; ok = np.where(v["best"] == tgt, v["tb"], np.inf)
    med = min((mk[k] * np.log(2) / -np.log1p(-min(q, 1 - 1e-9)) for k in range(len(mk)) if (q := (ok <= mk[k]).mean()) > 0), default=float("inf"))
    return dict(fam=fam, n=n, inst=inst, target=tgt, hits=hits, best_restart_median=float(med), held={k: float((v["e0"] == tgt).mean()) for k, v in R.items()}, core_s=round(time.time() - t0, 1))


def test():
    import itertools
    for fam in ("sk", "sat", "p4"):  # engine against exhaustive search and against a direct energy
        n = 14; t, w = P.instance(fam, n, 0); C = P.compile_terms(t, w, n); val = np.empty(len(w), dtype=np.int64); f = np.empty(n, dtype=np.int64)
        en = lambda s: sum(int(w[r]) * int(np.prod([s[v] for v in t[r] if v >= 0])) for r in range(len(w)))
        S = np.array(list(itertools.product((-1, 1), repeat=n)), dtype=np.int64); E = np.array([P.load(s, *C[:2], val, f) for s in S])
        assert all(en(S[i]) == E[i] for i in range(0, len(S), 997))
        s = S[1234].copy(); e = P.load(s, *C[:2], val, f)
        for j in (3, 7, 3, 11, 0):
            d = -2 * f[j]; P.flip(s, j, C[0], C[2], C[3], val, f); e += d; assert e == en(s)
        assert P.load(s, *C[:2], val, f.copy()) == e
        b = P.mts(pool("R", C, n, rng(9, 0))[0], *C, 200000, MARKS[MARKS <= 200000], rng(9, 1)); assert b[0] == E.min(), (fam, b[0], E.min())
        x, y = P.anneal(*C, n, 400, 50, rng(9, 2)); assert all(en(x[i]) == y[i] for i in range(50))
        if fam == "sat":
            assert (E.min() + round(4.27 * n)) % 8 == 0
    print("engine checks passed", flush=True)


if __name__ == "__main__":
    test()
    if MODE == "test":
        sys.exit()
    if MODE == "size":
        G = json.load(open("grid.json")); J = [(f, n, 1000 + i, dict(R=40, A1=20, A2=10), CAP) for f in G for n in G[f] for i in range(6)]
    else:
        S = json.load(open("sizes.json")); J = [(f, n, i, RUNS, CAP) for i in (range(40, 80) if MODE == "curve" else range(40)) for f in S for n in S[f]]
    t = time.time()
    with ProcessPoolExecutor(os.cpu_count()) as ex, open(os.path.join(OUT, f"{MODE}.jsonl"), "a") as h:
        for i, f in enumerate(as_completed([ex.submit(job, j) for j in J])):
            r = f.result(); h.write(json.dumps(r) + "\n"); h.flush(); print(i + 1, len(J), round(time.time() - t), json.dumps(r), flush=True)
