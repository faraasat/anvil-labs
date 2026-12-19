"""P87j-F evaluator (runs on the CPU VM): charged cost per optimum of a candidate seeder program on the development lengths. Usage: python f_eval.py cand.py out.json"""
import sys, os, json, time, hashlib, importlib.util, signal, multiprocessing as mp
import numpy as np
import p87_runner as pr

LENGTHS = [int(x) for x in os.environ.get("FLEN", "34,36,38").split(",")]; RUNS = 20; K = 100; BUDGET = 200_000_000; CAP = 200_000_000; MASTER = 20270004; SEED_TIMEOUT = 150


class BudgetExceeded(Exception):
    pass


class Api:
    """Charged primitives: every energy evaluation or single-flip proposal costs 1; exceeding the budget raises."""
    def __init__(self, N, budget, rng):
        self.N, self.budget, self.cost, self._rng = N, budget, 0, rng

    def left(self):
        return self.budget - self.cost

    def _charge(self, c):
        if c < 0 or self.cost + c > self.budget:
            raise BudgetExceeded("budget")
        self.cost += c

    def rand(self, n):
        n = int(n); assert 1 <= n and n * self.N <= 5e7
        self._charge(n); st = np.empty((n, self.N), dtype=np.int64); e = np.empty(n, dtype=np.int64)
        pr.random_batch(self.N, n, self._rng, st, e); return st, e

    def sa(self, n, proposals, T0=2.0, T1=0.2):
        n, proposals, T0, T1 = int(n), int(proposals), float(T0), float(T1)
        assert 1 <= n and 1 <= proposals and 0 < T1 < T0 and n * self.N <= 5e7
        self._charge(n * (proposals + 1)); st = np.empty((n, self.N), dtype=np.int64); e = np.empty(n, dtype=np.int64)
        pr.sa_batch(self.N, proposals, T0, T1, n, self._rng, st, e); return st, e

    def energy(self, s):
        self._charge(1); return int(pr.energy(np.asarray(s, dtype=np.int64)))


def _alarm(*_):
    raise TimeoutError("seed timeout")


def one(task):
    path, N, run = task
    spec = importlib.util.spec_from_file_location("cand", path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    rng = np.random.SeedSequence([MASTER, N, run, 0]).generate_state(1, dtype=np.uint64).copy()
    api = Api(N, BUDGET, rng); err = None; t0 = time.time()
    try:
        signal.signal(signal.SIGALRM, _alarm); signal.alarm(SEED_TIMEOUT)
        pool = np.asarray(mod.seed(N, api), dtype=np.int64); signal.alarm(0)
        if pool.shape != (K, N) or not np.all(np.abs(pool) == 1):
            raise ValueError("bad pool shape or values")
    except BaseException as ex:
        signal.alarm(0); err = type(ex).__name__ + ": " + str(ex)[:80]
    seed_cost = api.cost
    if err:
        return dict(N=N, run=run, ok=False, err=err, charged=seed_cost + CAP, seed_cost=seed_cost, secs=round(time.time() - t0, 1))
    rng2 = np.random.SeedSequence([MASTER, N, run, 1]).generate_state(1, dtype=np.uint64).copy()
    r = pr.run_mts(pool, pr.OPT[N], CAP, rng2, 0.9)
    hit = int(r[2]) == 1
    return dict(N=N, run=run, ok=True, hit=hit, seed_cost=seed_cost, tts=int(r[0]), charged=seed_cost + (int(r[0]) if hit else CAP), secs=round(time.time() - t0, 1))


def warm():
    rng = np.random.SeedSequence([1]).generate_state(1, dtype=np.uint64).copy(); a = Api(8, 10**6, rng)
    a.rand(4); a.sa(2, 50); pr.run_mts(np.ones((4, 8), dtype=np.int64), pr.OPT[16], 10, rng, 0.9)


if __name__ == "__main__":
    path, out = sys.argv[1], sys.argv[2]
    warm(); tasks = [(path, N, r) for N in LENGTHS for r in range(RUNS)]
    with mp.Pool(int(os.environ.get("NP", "8")), initializer=warm) as p:
        rows = p.map(one, tasks, chunksize=1)
    per = {}
    for N in LENGTHS:
        rs = [x for x in rows if x["N"] == N]; share = sum(1 for x in rs if x.get("hit")) / len(rs)
        med = float(np.median([x["charged"] for x in rs])); v = med / max(share, 0.05)
        per[N] = dict(share=share, median_charged=med, value=v, mean_seed_cost=float(np.mean([x["seed_cost"] for x in rs])), errors=sum(1 for x in rs if not x["ok"]), secs=round(sum(x["secs"] for x in rs), 1))
    fit = float(np.mean([np.log10(per[N]["value"]) for N in LENGTHS]))
    json.dump(dict(code_sha256=hashlib.sha256(open(path, "rb").read()).hexdigest(), fitness=fit, per_length=per, errors=[x["err"] for x in rows if not x["ok"]][:5]), open(out, "w"), indent=1)
    print(json.dumps(dict(fitness=fit)))
