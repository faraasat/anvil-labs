"""P87i (ii): ceiling test with 30 replicates per length (P87d generator, replicates 0-9 recomputed and checked). Registered in docs/phases/p87i-intervals-ceiling-robustness.md."""
import sys, os, json, time, numpy as np
from multiprocessing import Pool
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "p87"))
import seeds
OPT = {36: 82, 38: 87, 40: 108, 42: 101, 44: 122, 46: 131, 48: 140, 50: 153}
NREP, NSAMP = 30, 100000

def run(a):
    N, rep = a; t0 = time.time()
    rng = np.random.SeedSequence([8787, N, rep]).generate_state(1, dtype=np.uint64).copy()
    st, en = seeds.gen_states("sa", N, NSAMP, rng, b=40 * N, T0=2.0, T1=0.2)
    return N, rep, int(en.min()), time.time() - t0

def wilson(k, n, z=1.959964):
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, c - h), min(1.0, c + h)]

if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    jobs = [(N, r) for N in OPT for r in range(NREP)]
    if len(sys.argv) > 2 and sys.argv[2] == "time":
        print([round(run((N, 0))[3], 1) for N in (36, 50)]); sys.exit()
    with Pool(nproc) as p: res = p.map(run, jobs, chunksize=1)
    old = json.load(open(os.path.join(ROOT, "results", "p87d", "ceiling.json"))); out = {}; ok = True
    for N in OPT:
        best = [e for (n, r, e, t) in sorted(res) if n == N]
        if best[:10] != old[str(N)]["best"]: ok = False
        k = sum(b == OPT[N] for b in best)
        out[N] = {"opt": OPT[N], "best": best, "n_opt": k, "n": NREP, "share_opt": k / NREP, "wilson": wilson(k, NREP), "median_gap": float(np.median(np.array(best) - OPT[N]))}
        print(N, "%d/%d" % (k, NREP), np.round(wilson(k, NREP), 2), "median gap", out[N]["median_gap"], flush=True)
    out["first10_match_p87d"] = ok; out["core_s"] = float(sum(t for *_, t in res))
    print("first 10 match P87d:", ok, "core_s", round(out["core_s"]))
    json.dump(out, open(os.path.join(ROOT, "results", "p87i", "ceiling30.json"), "w"), indent=1)
