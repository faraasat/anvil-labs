"""P87t: held-out lengths, cutoff sensitivity, restarted growth base, population spread and the annealing cost in accepted moves.
Runs on the public code (github.com/faraasat/anvil-labs): python heldout_runs.py REPO OUTDIR PART   (PART = a | b | smoke).
Resumable: one CSV row per case, written as soon as the case ends."""
import sys, os, csv, time, inspect
from concurrent.futures import ProcessPoolExecutor, as_completed
REPO, OUT, PART = sys.argv[1:4]
sys.path.insert(0, os.path.join(REPO, "experiments", "p87j"))
import numpy as np
import p87_runner as R, saw as W

R.OPT.update({39: 99, 47: 135, 49: 136})  # Packebusch and Mertens 2016, Tables 1 and 2
MASTER = 20270031
CUT = {3_000_000: 1, 10_000_000: 2, 30_000_000: 3}
MARKS = np.array([1_000, 100_000, 1_000_000, 10_000_000, 30_000_000, 100_000_000], dtype=np.int64)


def rng_for(*k):
    return np.random.SeedSequence([MASTER, *k]).generate_state(1, dtype=np.uint64).copy()


@R.njit
def spread(pop):
    """mean pairwise Hamming distance per site; 0.5 for random sequences"""
    K, n = pop.shape
    t = 0
    for a in range(K):
        for b in range(a):
            for q in range(n):
                if pop[a, q] != pop[b, q]:
                    t += 1
    return t / (n * K * (K - 1) / 2)


# the two probes are the published functions with one extra read-only line each
src = inspect.getsource(R.run_mts.py_func).replace("@njit\n", "")
src = src.replace("def run_mts(pop0, eopt, cap, rng, pcomb):", "def run_mts_probe(pop0, eopt, cap, rng, pcomb, marks, out):")
assert src.count("    while True:\n") == 1
src = src.replace("    while True:\n", "    im = 0\n    while True:\n        if im < len(marks) and ctr[0] >= marks[im]:\n            out[im] = spread(pop)\n            im += 1\n")
ns = dict(R.__dict__)
ns["spread"] = spread
exec(src, ns)
run_mts_probe = R.njit(ns["run_mts_probe"])
src2 = inspect.getsource(R.sa_batch.py_func).replace("@njit\n", "").replace("def sa_batch(", "def sa_count(")
src2 = src2.replace("    ratio =", "    acc = 0\n    ratio =", 1)
assert src2.count("                apply_flip(s, C, j)\n") == 1
src2 = src2.replace("                apply_flip(s, C, j)\n", "                apply_flip(s, C, j)\n                acc += 1\n").rstrip("\n") + "\n    return acc\n"
ns2 = dict(R.__dict__)
exec(src2, ns2)
sa_count = R.njit(ns2["sa_count"])


def case(j):
    kind, N, run, par, cap = j
    t0 = time.time()
    row = dict(kind=kind, N=N, run=run, par=par, cap=cap, a="", b="", status="")
    if kind == "restart":  # new pool and new search seed every par evaluations, all blocks charged
        tot = tot2 = b = 0
        while True:
            pool, _ = R.make_pool("R", N, rng_for(1, N, CUT[par], run, b, 0))
            r = R.run_mts(pool, R.OPT[N], min(par, cap - tot), rng_for(1, N, CUT[par], run, b, 1), 0.9)
            tot += int(r[0])
            tot2 += int(r[1])
            b += 1
            if r[2] == 1 or tot >= cap:
                break
        row.update(a=tot, b=tot2, status=1 if r[2] == 1 else 2)
    elif kind == "plain":
        pool, _ = R.make_pool("R", N, rng_for(2, N, 0, run, 0, 0))
        r = R.run_mts(pool, R.OPT[N], cap, rng_for(2, N, 0, run, 0, 1), 0.9)
        row.update(a=int(r[0]), b=int(r[1]), status=int(r[2]))
    elif kind == "walk":
        r = W.saw_run(N, 4 * N, R.OPT[N], cap, rng_for(3, N, 0, run, 0, 0))
        row.update(a=int(r[0]), status=int(r[1]))
    elif kind == "bar":  # 1e5 annealing samples: a = optima, b = lowest energy seen
        _, en = R.sa_samples(N, 100000, rng_for(4, N, 0, run, 0, 0), 40 * N)
        row.update(a=int((en == R.OPT[N]).sum()), b=int(en.min()), status=1)
    elif kind == "spread":  # plain random start, population spread read at MARKS
        pool, _ = R.make_pool("R", N, rng_for(5, N, 0, run, 0, 0))
        o = np.full(len(MARKS), np.nan)
        r = run_mts_probe(pool, R.OPT[N], cap, rng_for(5, N, 0, run, 0, 1), 0.9, MARKS, o)
        row.update(a=int(r[0]), b=";".join(f"{x:.4f}" for x in o), status=int(r[2]))
    elif kind == "accept":  # accepted moves of par annealing samples
        s = np.empty((par, N), dtype=np.int64)
        e = np.empty(par, dtype=np.int64)
        row.update(a=int(sa_count(N, 40 * N, 2.0, 0.2, par, rng_for(6, N, 0, run, 0, 0), s, e)), b=int((e == R.OPT[N]).sum()), status=1)
    row["core_s"] = round(time.time() - t0, 2)
    return row


ARMS = (("restart", 10**7), ("restart", 3 * 10**6), ("restart", 3 * 10**7), ("plain", 0), ("walk", 4))


def held(N):
    return [(k, N, r, p, 2 * 10**9) for r in range(100) for k, p in ARMS] + [("bar", N, r, 100000, 0) for r in range(30)]


def selfcheck():
    """the probes must not change the search or the annealing"""
    for N, seed in ((24, 1), (27, 2)):
        p, _ = R.make_pool("R", N, rng_for(9, N, 0, seed, 0, 0))
        x = R.run_mts(p, R.OPT[N], 10**7, rng_for(9, N, 0, seed, 0, 1), 0.9)
        y = run_mts_probe(p, R.OPT[N], 10**7, rng_for(9, N, 0, seed, 0, 1), 0.9, MARKS, np.zeros(len(MARKS)))
        assert (x == y).all()
        u, v = np.empty((50, N), dtype=np.int64), np.empty((50, N), dtype=np.int64)
        eu, ev = np.empty(50, dtype=np.int64), np.empty(50, dtype=np.int64)
        R.sa_batch(N, 40 * N, 2.0, 0.2, 50, rng_for(9, N), u, eu)
        sa_count(N, 40 * N, 2.0, 0.2, 50, rng_for(9, N), v, ev)
        assert (u == v).all() and (eu == ev).all()
    print("probe checks passed", flush=True)


def jobs_for(part):
    if part == "a":
        return held(39) + held(47)
    if part == "b":
        j = held(49) + [("restart", N, r, 10**7, 2 * 10**9) for N in range(27, 38) for r in range(100)]
        j += [("spread", N, r, 0, 10**8 + 10**6) for N in (41, 42, 45, 46) for r in range(50)]
        return j + [("accept", N, r, 5000, 0) for N in (40, 42, 44, 46) for r in range(4)]
    return [("restart", 27, r, 3 * 10**6, 10**8) for r in range(3)] + [
        ("bar", 27, 0, 100000, 0), ("accept", 27, 0, 200, 0), ("walk", 27, 0, 4, 10**8), ("plain", 27, 0, 0, 10**8), ("spread", 41, 0, 0, 2 * 10**6)]


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, f"p87t_{PART}.csv")
    done = set()
    if os.path.exists(f):
        done = {(r["kind"], int(r["N"]), int(r["run"]), int(r["par"])) for r in csv.DictReader(open(f))}
    selfcheck()
    jobs = [j for j in jobs_for(PART) if j[:4] not in done]
    t = time.time()
    with ProcessPoolExecutor(int(os.environ.get("NP", os.cpu_count()))) as ex, open(f, "a", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["kind", "N", "run", "par", "cap", "a", "b", "status", "core_s"])
        if not done:
            w.writeheader()
        for i, fu in enumerate(as_completed([ex.submit(case, j) for j in jobs])):
            w.writerow(fu.result())
            h.flush()
            if i % 50 == 0:
                print(i + 1, "/", len(jobs), round(time.time() - t), "s", flush=True)
    print("done", len(jobs), round(time.time() - t), "s")
