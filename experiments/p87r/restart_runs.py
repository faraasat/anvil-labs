"""P87r: random-start MTS restarted from a new random pool every TAU evaluations.
One row per (N, run): total evaluations to the optimum, blocks used, status (1 found, 2 cap). Resumable."""
import sys, os, csv, time, argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "p87j"))
import numpy as np
import p87_runner as R

TAU, CAP, MASTER = 10_000_000, 2_000_000_000, 20270022

def one(job):
    N, run, tau, cap = job
    t0 = time.time(); total = 0; b = 0
    while True:
        rng = np.random.SeedSequence([MASTER, N, run, b, 0]).generate_state(1, dtype=np.uint64).copy()
        pool, _ = R.make_pool("R", N, rng)
        rng2 = np.random.SeedSequence([MASTER, N, run, b, 1]).generate_state(1, dtype=np.uint64).copy()
        r = R.run_mts(pool, R.OPT[N], min(tau, cap - total), rng2, 0.9)
        total += int(r[0]); b += 1
        if int(r[2]) == 1: st = 1; break
        if total >= cap: st = 2; break
    return dict(N=N, run=run, tau=tau, tts=total, blocks=b, status=st, core_s=round(time.time() - t0, 2))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--N", type=int, nargs="+"); ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out"); ap.add_argument("--tau", type=int, default=TAU); ap.add_argument("--cap", type=int, default=CAP)
    a = ap.parse_args(); done = set()
    if os.path.exists(a.out): done = {(int(r["N"]), int(r["run"])) for r in csv.DictReader(open(a.out))}
    jobs = [(n, r, a.tau, a.cap) for r in range(a.runs) for n in a.N if (n, r) not in done]
    with ProcessPoolExecutor(a.workers) as ex, open(a.out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["N", "run", "tau", "tts", "blocks", "status", "core_s"])
        if not done: w.writeheader()
        for fu in as_completed([ex.submit(one, j) for j in jobs]): w.writerow(fu.result()); f.flush()
    print("done", len(jobs))
