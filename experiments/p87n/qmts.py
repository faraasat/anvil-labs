"""P87n Part B: MTS seeded with the 100 lowest-energy distinct shots out of 1000 exact-noiseless-circuit shots (arm Q, charged 1000) vs random start (arm R, as P87).
python qmts.py N SAMPLES.npy OUT.csv RUNS MASTER [CAP]"""
import sys, os, csv, time
import numpy as np
import multiprocessing as mp
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "p87j")); sys.path.insert(0, os.path.expanduser("~/p87j"))
import p87_runner as pr

N = int(sys.argv[1]); SM = np.load(sys.argv[2]); OUT = sys.argv[3]; RUNS = int(sys.argv[4]); MASTER = int(sys.argv[5]); CAP = int(float(sys.argv[6])) if len(sys.argv) > 6 else 200_000_000
NSHOT = 1000


def spins(xs):
    return (1 - 2 * ((xs[:, None] >> np.arange(N)) & 1)).astype(np.int64)


def pool_from(xs):
    st = spins(xs); e = np.array([int(np.sum([(st[i, :N - k] * st[i, k:]).sum() ** 2 for k in range(1, N)])) for i in range(len(st))])
    order = np.argsort(e, kind="stable"); seen, out = set(), []
    for i in order:
        key = int(xs[i])
        if key in seen: continue
        seen.add(key); out.append(st[i])
        if len(out) == 100: break
    while len(out) < 100: out.append(out[0])
    return np.array(out, dtype=np.int64), int(e.min() == pr.OPT[N]), len(seen)


def one(t):
    arm, run = t; t0 = time.time()
    if arm == "R":
        rng = np.random.SeedSequence([MASTER, N, 0, run, 0]).generate_state(1, dtype=np.uint64).copy()
        pool, cost = pr.make_pool("R", N, rng); has = 0
    else:
        xs = SM[run * NSHOT:(run + 1) * NSHOT]; pool, has, _ = pool_from(xs); cost = NSHOT
    rng2 = np.random.SeedSequence([MASTER, N, 1 if arm == "Q" else 0, run, 1]).generate_state(1, dtype=np.uint64).copy()
    r = pr.run_mts(pool, pr.OPT[N], CAP, rng2, 0.9)
    return dict(N=N, arm=arm, run=run, tts1=int(r[0]), status=int(r[2]), seed_cost=cost, pool_has_opt=has, core_s=round(time.time() - t0, 2))


if __name__ == "__main__":
    assert len(SM) >= RUNS * NSHOT
    tasks = [(a, r) for r in range(RUNS) for a in ("R", "Q")]
    new = not os.path.exists(OUT); f = open(OUT, "a", newline=""); w = None
    with mp.Pool(int(os.environ.get("NP", "16"))) as p:
        for row in p.imap_unordered(one, tasks):
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(row))
                if new: w.writeheader()
            w.writerow(row); f.flush()
