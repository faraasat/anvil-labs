"""P87o-7: wall-clock cost per counted evaluation (post hoc, single machine). usage: python microbench.py OUT.json
Measures, per N: (a) one full-sequence energy evaluation (O(N^2)); (b) one annealing proposal (the unit in which a sample is charged, 40N+1 per sample);
(c) one MTS evaluation (counter unit of run_mts, optimum unreachable so the run goes to the cap). Median of 5 repeats after warm-up."""
import sys, os, time, json, platform
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "p87j"))
import p87_runner as pr
def med(f, reps=5):
    f(); t = []
    for _ in range(reps):
        t0 = time.perf_counter(); n = f(); t.append((time.perf_counter() - t0) / n)
    return float(np.median(t)), float(min(t)), float(max(t))
out = {"machine": platform.platform(), "python": platform.python_version(), "numba": __import__("numba").__version__, "N": {}}
for N in (30, 40, 50):
    rng = np.random.SeedSequence([5, N]).generate_state(1, dtype=np.uint64).copy()
    s = np.where(np.random.default_rng(1).random(N) < .5, 1, -1).astype(np.int64)
    def f_energy():
        e = 0
        for _ in range(20000): e += pr.energy(s)
        return 20000
    def f_sa():
        b = 40 * N; m = 2000; st = np.empty((m, N), dtype=np.int64); en = np.empty(m, dtype=np.int64); pr.sa_batch(N, b, 2.0, 0.2, m, rng, st, en); return m * (b + 1)
    cap = 3_000_000
    def f_mts():
        pop = np.where(np.random.default_rng(2).random((100, N)) < .5, 1, -1).astype(np.int64); r = pr.run_mts(pop, -1, cap, rng, 0.9); return int(r[0])
    a, b, c = med(f_energy), med(f_sa), med(f_mts)
    out["N"][N] = {"energy_full_ns": [x * 1e9 for x in a], "sa_proposal_ns": [x * 1e9 for x in b], "mts_eval_ns": [x * 1e9 for x in c]}
    print(N, {k: round(v[0], 1) for k, v in out["N"][N].items()})
json.dump(out, open(sys.argv[1], "w"), indent=1)
