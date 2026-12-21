"""P87o-6: energy-matched classical control (registered in docs/phases/p87o-energy-matched-control.md).
usage: python em_control.py N SHOTS.npy OUT.csv RUNS [CAP]   (arms E and U; Q and R are the existing P87n runs)"""
import sys, os, csv, time, json
import numpy as np
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "p87j"))
import p87_runner as pr
N = int(sys.argv[1]); SM = np.load(sys.argv[2]); OUT = sys.argv[3]; RUNS = int(sys.argv[4]); CAP = int(float(sys.argv[5])) if len(sys.argv) > 5 else 200_000_000
MASTER = 20270410; NSHOT = 1000; NRES = 2_000_000
def spins(xs): return (1 - 2 * ((xs[:, None] >> np.arange(N)) & 1)).astype(np.int64)
def energies(st): return np.array([pr.energy(s) for s in st], dtype=np.int64)
# classical reservoir, built once per process (deterministic seed)
def build_reservoir():
    rng = np.random.SeedSequence([MASTER, N, 99, 0]).generate_state(1, dtype=np.uint64).copy()
    su = np.empty((NRES, N), dtype=np.int8); eu = np.empty(NRES, dtype=np.int64); ch = 50000
    for a in range(0, NRES, ch):
        s2 = np.empty((ch, N), dtype=np.int64); e2 = np.empty(ch, dtype=np.int64); pr.random_batch(N, ch, rng, s2, e2); su[a:a + ch] = s2; eu[a:a + ch] = e2
    ss, es = pr.sa_samples(N, NRES, rng, 40 * N)
    return np.concatenate([su, ss]), np.concatenate([eu, es])
RES_S, RES_E = build_reservoir()
ORDER = np.argsort(RES_E, kind="stable"); SE = RES_E[ORDER]
LEVELS, STARTS = np.unique(SE, return_index=True); ENDS = np.append(STARTS[1:], len(SE))
SHOT_SPINS = spins(SM); SHOT_E = energies(SHOT_SPINS)
def pool_lowest(st, e):
    order = np.argsort(e, kind="stable"); seen, out = set(), []
    for i in order:
        k = st[i].tobytes()
        if k in seen: continue
        seen.add(k); out.append(st[i].astype(np.int64))
        if len(out) == 100: break
    while len(out) < 100: out.append(out[0])
    return np.array(out, dtype=np.int64)
def one(t):
    arm, run = t; t0 = time.time(); fallback = 0
    rngp = np.random.default_rng(np.random.SeedSequence([MASTER, N, 5, run]))
    if arm == "E":
        target = SHOT_E[run * NSHOT:(run + 1) * NSHOT]; st = np.empty((NSHOT, N), dtype=np.int8); e = np.empty(NSHOT, dtype=np.int64)
        for j, en in enumerate(target):
            k = int(np.searchsorted(LEVELS, en))
            if k >= len(LEVELS) or LEVELS[k] != en:
                fallback += 1; k = min(max(k, 1), len(LEVELS) - 1); k = k if abs(LEVELS[k] - en) < abs(LEVELS[k - 1] - en) else k - 1
            idx = ORDER[STARTS[k] + rngp.integers(0, ENDS[k] - STARTS[k])]; st[j] = RES_S[idx]; e[j] = RES_E[idx]
        pool = pool_lowest(st, e); ai = 2
    else:
        rng = np.random.SeedSequence([MASTER, N, 3, run, 0]).generate_state(1, dtype=np.uint64).copy()
        st2 = np.empty((NSHOT, N), dtype=np.int64); e = np.empty(NSHOT, dtype=np.int64); pr.random_batch(N, NSHOT, rng, st2, e)
        pool = pool_lowest(st2, e); ai = 3
    has = int(pr.energies_of_pool(pool).min() == pr.OPT[N])
    rng2 = np.random.SeedSequence([MASTER, N, ai, run, 1]).generate_state(1, dtype=np.uint64).copy()
    r = pr.run_mts(pool, pr.OPT[N], CAP, rng2, 0.9)
    return dict(N=N, arm=arm, run=run, tts1=int(r[0]), status=int(r[2]), seed_cost=NSHOT, pool_has_opt=has, fallback=fallback, core_s=round(time.time() - t0, 2))
if __name__ == "__main__":
    assert len(SM) >= RUNS * NSHOT
    tasks = [(a, r) for r in range(RUNS) for a in ("E", "U")]
    new = not os.path.exists(OUT); f = open(OUT, "a", newline=""); w = None
    with mp.get_context("fork").Pool(int(os.environ.get("NP", "10"))) as p:
        for row in p.imap_unordered(one, tasks):
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(row))
                if new: w.writeheader()
            w.writerow(row); f.flush()
