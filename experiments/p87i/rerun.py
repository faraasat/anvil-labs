"""P87i (iii) and (iv): MTS runs of cells R and C-SA-DIV with both evaluation counters. Registered in docs/phases/p87i-intervals-ceiling-robustness.md.
(iii) master 20261218 at N=40,42,44 reproduces P87g streams; (iv) master 20261219 at N=42,44. Run: python experiments/p87i/rerun.py"""
import sys, os, json, time
import numpy as np
from multiprocessing import Pool
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "p87"))
OPT = {40: 108, 42: 101, 44: 122}
ARMS = ("R", "C-SA-DIV")  # stream index a = 0, 1 as in P87g (ARMS there: R, C-SA-DIV, C-RAND-DIV)
CAP, K, NSAMP, BLOCK = 2_000_000_000, 100, 100000, 10
STORE = os.path.join(os.environ.get("RESEARCH_STORE", os.path.expanduser("~/research-store")), "p87", "p87i")

def unit(args):
    master, N, arm, blk = args
    import mts, seeds
    a = ARMS.index(arm); t0 = time.time(); runs = []
    for r in range(blk * BLOCK, (blk + 1) * BLOCK):
        st = lambda role: np.random.SeedSequence([master, N, a, r, role]).generate_state(1, dtype=np.uint64).copy()
        if arm == "R":
            pop, en = seeds.gen_states("rand", N, K, st(0)); cs = 0
        else:
            s, en = seeds.gen_states("sa", N, NSAMP, st(2), b=40 * N, T0=2.0, T1=0.2); pop = seeds.pool_div(s, en, K); cs = seeds.seed_cost("sa", N, NSAMP, 40 * N)
        out = mts.run_mts(pop, OPT[N], CAP, st(3), 0.9)
        runs.append({"run": r, "tts1": int(out[0]), "tts2": int(out[1]), "status": int(out[2]), "c_seed": cs})
    return {"master": master, "N": N, "arm": arm, "blk": blk, "runs": runs, "sec": time.time() - t0}

if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    rawp = os.path.join(STORE, "rerun_raw.json")
    done = json.load(open(rawp)) if os.path.exists(rawp) else []
    have = {(x["master"], x["N"], x["arm"], x["blk"]) for x in done}
    units = []
    for N in (44, 42, 40):
        for master in (20261219, 20261218):
            if master == 20261219 and N == 40: continue
            for arm in ARMS:
                for b in range(10):
                    if (master, N, arm, b) not in have: units.append((master, N, arm, b))
    print("to run", len(units), "done", len(done), flush=True); t0 = time.time(); core = sum(x["sec"] for x in done)
    with Pool(nproc) as p:
        for res in p.imap_unordered(unit, units, chunksize=1):
            done.append(res); core += res["sec"]
            json.dump(done, open(rawp, "w"))
            print(len(done), "core_h %.2f wall_h %.2f" % (core / 3600, (time.time() - t0) / 3600), flush=True)
    print("DONE", flush=True)
