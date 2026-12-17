"""P87e on Modal CPU. Registered in docs/phases/p87e-seeded-mts-n40-50.md. Run: modal run experiments/p87e/modal_run.py"""
import json, time, os
import modal

here = os.path.dirname(os.path.abspath(__file__))
src = os.path.abspath(os.path.join(here, "..", "..", "scripts", "p87"))
image = (modal.Image.debian_slim(python_version="3.11").pip_install("numpy", "numba")
         .add_local_dir(src, "/app/p87"))
app = modal.App("p87e-seeded-mts", image=image)

OPT = {40: 108, 42: 101, 44: 122, 46: 131, 48: 140, 50: 153}
ARMS = ("R", "C-SA-40N", "C-RAND")
NREP, NRUN, CAP, K, NSAMP = 10, 20, 2_000_000_000, 100, 100000
MASTER = 20261217


@app.function(cpu=1.0, memory=2048, timeout=3 * 3600, max_containers=100)
def unit(args):
    import sys
    sys.path.insert(0, "/app/p87")
    import numpy as np
    import mts, seeds
    N, arm, rep = args
    def st(role, run=0):
        a = {"R": 0, "C-SA-40N": 1, "C-RAND": 2}[arm]
        return np.random.SeedSequence([MASTER, N, a, rep, run, role]).generate_state(1, dtype=np.uint64).copy()
    t0 = time.time()
    info = {"N": N, "arm": arm, "rep": rep}
    if arm == "R":
        pop, en = seeds.gen_states("rand", N, K, st(0))
        info.update(seed_E=int(en.min()), c_seed=0)
    elif arm == "C-RAND":
        s, en = seeds.gen_states("rand", N, NSAMP, st(1)); i = int(np.argmin(en))
        pop = seeds.pool_copies(s[i], K); info.update(seed_E=int(en[i]), c_seed=NSAMP)
    else:
        s, en = seeds.gen_states("sa", N, NSAMP, st(2), b=40 * N, T0=2.0, T1=0.2); i = int(np.argmin(en))
        pop = seeds.pool_copies(s[i], K); info.update(seed_E=int(en[i]), c_seed=seeds.seed_cost("sa", N, NSAMP, 40 * N))
    info["seed_opt"] = bool(info["seed_E"] == OPT[N])
    tts = []
    for r in range(NRUN):
        out = mts.run_mts(pop, OPT[N], CAP, st(3, r), 0.9)
        tts.append([int(out[0]), int(out[2])])
    info["tts"] = tts
    info["sec"] = time.time() - t0
    return info


@app.local_entrypoint()
def main():
    out = os.path.join(here, "..", "..", "results", "p87e"); os.makedirs(out, exist_ok=True)
    rawp = os.path.join(out, "raw.json")
    done = json.load(open(rawp)) if os.path.exists(rawp) else []   # resume: finished cells are kept, not rerun
    have = {(x["N"], x["arm"], x["rep"]) for x in done}
    units = [(N, a, r) for N in sorted(OPT, reverse=True) for a in ARMS for r in range(NREP) if (N, a, r) not in have]
    t0 = time.time(); core_s = sum(x["sec"] for x in done)
    print("resuming:", len(done), "done,", len(units), "to run, core_s so far", round(core_s), flush=True)
    for res in unit.map(units, order_outputs=False, return_exceptions=True):
        if isinstance(res, Exception):
            print("ERR", repr(res)[:200], flush=True); continue
        done.append(res); core_s += res["sec"]
        if len(done) % 10 == 0:
            json.dump(done, open(os.path.join(out, "raw.json"), "w"))
            print(len(done), "/", len(units), "core_s", round(core_s), "wall", round(time.time() - t0), flush=True)
        if core_s > 600000:
            print("COST CAP REACHED", flush=True); break
    json.dump(done, open(os.path.join(out, "raw.json"), "w"))
    json.dump({"wall_s": time.time() - t0, "core_s": core_s, "n_done": len(done), "n_units": len(units)}, open(os.path.join(out, "meta.json"), "w"))
    print("DONE", len(done), "units, core_s", round(core_s), "wall", round(time.time() - t0))
