"""P87d: share of replicates whose best-of-1e5 SA sample (b=40N) is optimal, N=36..50. Registered in docs/phases/p87d-ceiling-beyond-37.md."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "scripts/p87")
import seeds
OPT = {36: 82, 38: 87, 40: 108, 42: 101, 44: 122, 46: 131, 48: 140, 50: 153}
NREP, NSAMP = 10, 100000

def run(a):
    N, rep = a
    import numpy as np
    ss = np.random.SeedSequence([8787, N, rep])
    rng = ss.generate_state(1, dtype=np.uint64).copy()
    st, en = seeds.gen_states("sa", N, NSAMP, rng, b=40 * N, T0=2.0, T1=0.2)
    return N, rep, int(en.min())

if __name__ == "__main__":
    with Pool(4) as p:
        res = p.map(run, [(N, r) for N in OPT for r in range(NREP)], chunksize=1)
    out = {}
    for N in OPT:
        best = [e for (n, r, e) in res if n == N]
        out[N] = {"opt": OPT[N], "best": best, "share_opt": float(np.mean([b == OPT[N] for b in best])), "median_gap": float(np.median(np.array(best) - OPT[N]))}
        print(N, out[N]["share_opt"], out[N]["median_gap"], flush=True)
    json.dump(out, open("results/p87d/ceiling.json", "w"), indent=1)
