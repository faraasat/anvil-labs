"""P87 Tier A FULL RUN shard (prereg ladder entry 1: arms R, C-SA-4N, C-SA-40N, C-SA-400N, C-TABU, C-RAND, C-DIV, N = 27..37, R = 30 replicates x 100 MTS seeds,
plus control block CB at N = 27..31: R2 (G-NEG(a), independent R stream) and SINGLE (G-NEG(b))). Streams are SeedSequence(master, tier 'A', N, arm, rep, run, role),
so sharding does not change any number. SA (T0, T1) per budget frozen from the dry-run DEV selection (results/p87/dry/kernel_meta.json, logged before Tier A).
Usage: python3 run_full.py OUTDIR SHARD NSHARDS [REP0 NREP]   (REP0/NREP: replicate index range, default 0..29; used only for the registered G-NEG repeats with fresh streams)"""
import os
import sys
import json
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nb
from nb import make_state
import labs
import mts
import seeds

K, S, NSAMP, CAP = 100, 100, 100000, mts.CAP
TIER = "A"
T_FROZEN = {"4": (2.0, 0.4), "40": (2.0, 0.2), "400": (1.0, 0.1)}
NS = list(range(27, 38))
CB_N = list(range(27, 32))


def run_arm(N, arm, rep, pop):
    eopt = labs.OPT_E[N]
    t0 = time.perf_counter()
    tt = np.zeros((S, 3), dtype=np.int64)
    for r in range(S):
        tt[r] = mts.run_mts(pop, eopt, CAP, make_state(TIER, N, arm, rep, r, "mts"), 0.9)[:3]
    return tt, time.perf_counter() - t0


def unit(args):
    N, rep, arms = args
    eopt = labs.OPT_E[N]
    res, info = {}, {"N": N, "rep": rep}

    def finish(arm, pop, extra):
        tt, sec = run_arm(N, arm, rep, pop)
        res[arm] = tt
        info[arm] = {"mts_s": sec, "evals": int(tt[:, 0].sum()), "wall_s_total": sec, **extra}

    for arm in ("R", "R2", "SINGLE"):
        if arm not in arms:
            continue
        if arm == "SINGLE":
            st, en = seeds.gen_states("rand", N, 1, make_state(TIER, N, arm, rep, 0, "pool"))
            finish(arm, seeds.pool_copies(st[0], K), {"seed_E": int(en[0]), "seed_opt": bool(en[0] == eopt), "c_seed": 1})
        else:
            st, en = seeds.gen_states("rand", N, K, make_state(TIER, N, arm, rep, 0, "pool"))
            finish(arm, st, {"seed_E": int(en.min()), "seed_opt": bool((en == eopt).any()), "c_seed": 0})
    for arm, kind, b in [("C-RAND", "rand", 0), ("C-TABU", "tabu", 0), ("C-SA-4N", "sa", 4 * N), ("C-SA-40N", "sa", 40 * N), ("C-SA-400N", "sa", 400 * N), ("C-DIV", "sa", 40 * N)]:
        if arm not in arms:
            continue
        T0, T1 = T_FROZEN[str(b // N)] if kind == "sa" else (1.0, 0.1)
        t0 = time.perf_counter()
        st, en = seeds.gen_states(kind, N, NSAMP, make_state(TIER, N, arm, rep, 0, {"rand": "rand", "sa": "sa", "tabu": "tabu"}[kind]), b=b, T0=T0, T1=T1)
        gen = time.perf_counter() - t0
        ib = int(np.argmin(en))
        pop = seeds.pool_div(st, en, K) if arm == "C-DIV" else seeds.pool_copies(st[ib], K)
        finish(arm, pop, {"gen_s": gen, "seed_E": int(en[ib]), "seed_opt": bool(en[ib] == eopt), "frac_opt": float((en == eopt).mean()),
                          "c_seed": seeds.seed_cost(kind, N, NSAMP, b), "min_E_seen": int(en.min()), "wall_s_total": gen + 0.0})
        info[arm]["wall_s_total"] = gen + info[arm]["mts_s"]
    return res, info


def main(outdir, shard, nshard, rep0=0, nrep=30, arm_filter=None, ns=None):
    os.makedirs(outdir, exist_ok=True)
    ns = ns or NS
    units = []
    for N in sorted(ns, reverse=True):
        for rep in range(rep0, rep0 + nrep):
            arms = ["R", "C-SA-4N", "C-SA-40N", "C-SA-400N", "C-TABU", "C-RAND", "C-DIV"] + (["R2", "SINGLE"] if N in CB_N else [])
            if arm_filter:
                arms = [a for a in arms if a in arm_filter]
            if arms:
                units.append((N, rep, tuple(arms)))
    mine = [u for i, u in enumerate(units) if i % nshard == shard]
    meta = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "numba": nb.HAVE_NUMBA, "cpu_count": os.cpu_count(), "shard": shard, "nshard": nshard, "n_units": len(mine),
            "rep0": rep0, "nrep": nrep, "T_frozen": T_FROZEN}
    from multiprocessing import Pool
    raw, infos = {}, []
    t0 = time.time()
    with Pool(4) as pool:
        for k, (res, info) in enumerate(pool.imap_unordered(unit, mine, chunksize=1)):
            for arm, tt in res.items():
                raw["%s|%d|%d" % (arm, info["N"], info["rep"])] = tt
            infos.append(info)
            print(time.strftime("%H:%M:%S"), "unit", k + 1, "/", len(mine), "N", info["N"], "rep", info["rep"], flush=True)
            if (k + 1) % 10 == 0:
                np.savez_compressed(os.path.join(outdir, "raw_shard%d.npz" % shard), **raw)
    np.savez_compressed(os.path.join(outdir, "raw_shard%d.npz" % shard), **raw)
    meta["wall_s"] = time.time() - t0
    meta["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    meta["infos"] = infos
    json.dump(meta, open(os.path.join(outdir, "meta_shard%d.json" % shard), "w"))
    print("DONE", meta["wall_s"], flush=True)


if __name__ == "__main__":
    a = sys.argv
    main(a[1], int(a[2]), int(a[3]), int(a[4]) if len(a) > 4 else 0, int(a[5]) if len(a) > 5 else 30,
         arm_filter=a[6].split(",") if len(a) > 6 else None, ns=[int(x) for x in a[7].split(",")] if len(a) > 7 else None)
