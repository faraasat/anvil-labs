"""P87j-F held-out test on the CPU VM: arms R, SA40N, SADIV, F (frozen c58) at N=40,42,44, 100 runs each, master 20270002, cap 2e9. Appends rows to heldout_rows.csv. python f_heldout.py cand.py"""
import sys, os, csv, time, importlib.util, multiprocessing as mp
import numpy as np
import p87_runner as pr
import f_eval as fe

MASTER = 20270002; CAP = 2_000_000_000; ARMS = {"R": 0, "SADIV": 1, "SA40N": 2, "F": 3}; NS = [int(x) for x in os.environ.get("HLEN", "40,42,44").split(",")]; RUNS = 100


def one(t):
    path, N, arm, run = t; t0 = time.time(); ai = ARMS[arm]
    rng = np.random.SeedSequence([MASTER, N, ai, run, 0]).generate_state(1, dtype=np.uint64).copy()
    if arm == "F":
        spec = importlib.util.spec_from_file_location("cand", path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        api = fe.Api(N, fe.BUDGET, rng); pool = np.asarray(mod.seed(N, api), dtype=np.int64); cost = api.cost
        assert pool.shape == (100, N) and np.all(np.abs(pool) == 1)
    else:
        pool, cost = pr.make_pool(arm, N, rng)
    rng2 = np.random.SeedSequence([MASTER, N, ai, run, 1]).generate_state(1, dtype=np.uint64).copy()
    r = pr.run_mts(pool, pr.OPT[N], CAP, rng2, 0.9)
    return dict(kind="mts", N=N, arm=arm, run=run, master=MASTER, tts1=int(r[0]), tts2=int(r[1]), status=int(r[2]), gens=int(r[3]), seed_cost=cost, core_s=round(time.time() - t0, 2))


if __name__ == "__main__":
    path = sys.argv[1]; out = "heldout_rows.csv"
    done = set()
    if os.path.exists(out):
        done = {(int(r["N"]), r["arm"], int(r["run"])) for r in csv.DictReader(open(out))}
    tasks = [(path, N, a, r) for r in range(RUNS) for N in NS for a in ARMS if (N, a, r) not in done]
    fe.warm(); new = not os.path.exists(out); f = open(out, "a", newline=""); w = None
    with mp.Pool(int(os.environ.get("NP", "8")), initializer=fe.warm) as p:
        for row in p.imap_unordered(one, tasks, chunksize=1):
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(row)); 
                if new: w.writeheader()
            w.writerow(row); f.flush()
