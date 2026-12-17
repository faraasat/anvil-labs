"""P87h run as registered. Tier 1: seed quality N=16,18,20. Tier 2: MTS TTS at N=40,42,44, arms L-DIV and L-1M, 100 runs each. Local CPU, resumable."""
import os, sys, json, time
import numpy as np
from multiprocessing import Pool
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(__file__))
import learned as L
from learned import seeds, mts, STORE
from common import labs_energy
OPT = {40: 108, 42: 101, 44: 122, 36: 82}; CAP = 2_000_000_000; K = 100
ARMS = {"L-DIV": 100000, "L-1M": 1000000}; AIDX = {"L-DIV": 3, "L-1M": 4}
_m = np.load(os.path.join(STORE, "model.npz")); P, KK = _m["P"], int(_m["k"])

def wilson(x, n, z=1.96):
    p = x / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [(c - h) / d, (c + h) / d]

def tier1():
    out = {}
    s9 = json.load(open(os.path.join(ROOT, "results", "p87f", "summary.json")))["part1"]
    for N in (16, 18, 20):
        x = np.arange(1 << N); E = labs_energy(((x[:, None] >> np.arange(N)) & 1)).astype(float); Eo = E.min(); mu, sd = E.mean(), E.std()
        rng = np.random.SeedSequence([20261219, N, 1]).generate_state(1, dtype=np.uint64).copy()
        st, en = L.gen_model(P, KK, N, 200000, rng); h = int((en == Eo).sum()); P1 = h / 200000
        out[str(N)] = {"P1": P1, "wilson": wilson(h, 200000), "g": float((mu - en.mean()) / sd), "P100": 1 - (1 - P1) ** 100, "n_hit": h,
                       "ref_uniform_P1": s9[str(N)]["uniform"]["P1"], "ref_ideal_P1": s9[str(N)]["ideal"]["P1"], "ref_sa_P1": s9[str(N)]["sa"]["P1"]}
        print(N, out[str(N)], flush=True)
    return out

def unit(a):
    N, arm, blk = a; t0 = time.time(); runs = []; ai = AIDX[arm]
    for r in range(blk * 10, blk * 10 + 10):
        st = lambda role: np.random.SeedSequence([20261219, N, ai, r, role]).generate_state(1, dtype=np.uint64).copy()
        s, en = L.gen_model(P, KK, N, ARMS[arm], st(1)); pop = seeds.pool_div(s, en, K)
        out = mts.run_mts(pop, OPT[N], CAP, st(3), 0.9)
        runs.append({"run": r, "tts": int(out[0]), "status": int(out[2]), "c_seed": ARMS[arm], "best_sample_E": int(en.min())})
    return {"N": N, "arm": arm, "blk": blk, "runs": runs, "sec": time.time() - t0}

if __name__ == "__main__":
    t0 = time.time(); summ = {"k": KK}
    p1 = os.path.join(ROOT, "results", "p87h", "tier1.json")
    if not os.path.exists(p1): json.dump(tier1(), open(p1, "w"), indent=1)
    rawp = os.path.join(STORE, "raw.json"); done = json.load(open(rawp)) if os.path.exists(rawp) else []
    have = {(x["N"], x["arm"], x["blk"]) for x in done}
    units = [(N, a, b) for N in (40, 42, 44) for a in ARMS for b in range(10) if (N, a, b) not in have]
    print("to run", len(units), flush=True)
    with Pool(8) as pool:
        for res in pool.imap_unordered(unit, units):
            done.append(res); json.dump(done, open(rawp, "w")); print(len(done), res["N"], res["arm"], round(res["sec"]), "elapsed", round(time.time() - t0), flush=True)
    print("DONE")
