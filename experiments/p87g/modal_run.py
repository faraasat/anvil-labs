"""P87g on Modal CPU: 100 runs per arm and length with diverse seed pools. Registered in docs/phases/p87g-bootstrap-tts-n40-50.md. Run: modal run experiments/p87g/modal_run.py"""
import json, time, os
import modal
here = os.path.dirname(os.path.abspath(__file__))
src = os.path.abspath(os.path.join(here, "..", "..", "scripts", "p87"))
image = modal.Image.debian_slim(python_version="3.11").pip_install("numpy", "numba").add_local_dir(src, "/app/p87")
app = modal.App("p87g-bootstrap-tts", image=image)
OPT = {40: 108, 42: 101, 44: 122, 46: 131, 48: 140, 50: 153}
ARMS = ("R", "C-SA-DIV", "C-RAND-DIV")
NRUN, BLOCK, CAP, K, NSAMP = 100, 10, 2_000_000_000, 100, 100000

@app.function(cpu=1.0, memory=2048, timeout=3 * 3600, max_containers=100)
def unit(args):
    import sys
    sys.path.insert(0, "/app/p87")
    import numpy as np
    import mts, seeds
    N, arm, blk = args
    a = ARMS.index(arm); t0 = time.time(); runs = []
    for r in range(blk * BLOCK, (blk + 1) * BLOCK):
        st = lambda role: np.random.SeedSequence([20261218, N, a, r, role]).generate_state(1, dtype=np.uint64).copy()
        if arm == "R":
            pop, en = seeds.gen_states("rand", N, K, st(0)); cs = 0
        elif arm == "C-RAND-DIV":
            s, en = seeds.gen_states("rand", N, NSAMP, st(1)); pop = seeds.pool_div(s, en, K); cs = NSAMP
        else:
            s, en = seeds.gen_states("sa", N, NSAMP, st(2), b=40 * N, T0=2.0, T1=0.2); pop = seeds.pool_div(s, en, K); cs = seeds.seed_cost("sa", N, NSAMP, 40 * N)
        out = mts.run_mts(pop, OPT[N], CAP, st(3), 0.9)
        runs.append({"run": r, "tts": int(out[0]), "status": int(out[2]), "c_seed": cs, "best_sample_E": int(en.min())})
    return {"N": N, "arm": arm, "blk": blk, "runs": runs, "sec": time.time() - t0}

@app.local_entrypoint()
def main():
    store = os.path.join(os.environ.get("RESEARCH_STORE", os.path.expanduser("~/research-store")), "p87", "p87g"); os.makedirs(store, exist_ok=True)
    rawp = os.path.join(store, "raw.json")
    done = json.load(open(rawp)) if os.path.exists(rawp) else []
    have = {(x["N"], x["arm"], x["blk"]) for x in done}
    units = [(N, a, b) for N in sorted(OPT, reverse=True) for a in ARMS for b in range(NRUN // BLOCK) if (N, a, b) not in have]
    core_s = sum(x["sec"] for x in done); t0 = time.time()
    print("resuming:", len(done), "done,", len(units), "to run", flush=True)
    for res in unit.map(units, order_outputs=False, return_exceptions=True):
        if isinstance(res, Exception):
            print("ERR", repr(res)[:200], flush=True); continue
        done.append(res); core_s += res["sec"]
        if len(done) % 10 == 0:
            json.dump(done, open(rawp, "w")); print(len(done), "units core_s", round(core_s), "wall", round(time.time() - t0), flush=True)
        if core_s > 600000:
            print("COST CAP REACHED", flush=True); break
    json.dump(done, open(rawp, "w"))
    json.dump({"wall_s": time.time() - t0, "core_s": core_s, "n_done": len(done)}, open(os.path.join(store, "meta.json"), "w"))
    print("DONE", len(done), "core_s", round(core_s), "wall", round(time.time() - t0))
