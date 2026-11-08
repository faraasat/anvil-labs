"""P87 DRY RUN driver (prereg section 7: N in {20, 24, 27, 30}, R = 5 replicates, 100 seeds; N = 33 added only for the section 6 timing projection).
Executes: unit tests (first gate) -> DEV selection of the SA (T0, T1) pair per budget -> execution A (1 process, canonical order) ->
execution B (4 processes, shuffled order) for G-DET -> seed-generation timing for every arm at N = 27, 30, 33 -> G-Q (Tier B instrument) -> writes
raw arrays and meta.json. Gates are evaluated mechanically by scripts/p87/dry_eval.py from these outputs. No full-run arm beyond the dry ladder is executed.
Usage: python3 run.py OUTDIR"""
import os
import sys
import json
import time
import hashlib
import platform
import subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nb
from nb import make_state, MASTER
import labs
import mts
import seeds
import exact
import dcqo

K, S, REPS, NSAMP, CAP = 100, 100, 5, 100000, mts.CAP
DRY_N = [20, 24, 27, 30]
ALL_N = DRY_N + [33]
PLANT_N = [27, 30]
SINGLE_N = [27, 30]
THETA_GRID = [-m for m in (0.0005, 0.001, 0.002, 0.004, 0.008, 0.016, 0.032, 0.064)]  # registered grid of 8 (negative sign = sign of int alpha_1 d lambda)
SEED_TIMING_N = [27, 30, 33]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------- DEV selection
def dev_select():
    """per budget b in {4N, 40N, 400N}: (T0, T1) from {1,2,4} x {0.1,0.2,0.4} by lowest median best-of-1e3 final energy at N = 24, DEV stream, 15 reps."""
    N = 24
    table = {}
    chosen = {}
    for mult in (4, 40, 400):
        rows = []
        for ci, (T0, T1) in enumerate([(a, b) for a in seeds.SA_GRID_T0 for b in seeds.SA_GRID_T1]):
            best = []
            for rep in range(15):
                rng = make_state("dev", N, "MISC", rep, 100 * mult + ci, "sa")
                st = np.empty((1000, N), dtype=np.int64)
                en = np.empty(1000, dtype=np.int64)
                seeds.sa_batch(N, mult * N, T0, T1, 1000, rng, st, en)
                best.append(int(en.min()))
            rows.append({"T0": T0, "T1": T1, "median_best_of_1e3": float(np.median(best))})
        table[str(mult)] = rows
        i = int(np.argmin([r["median_best_of_1e3"] for r in rows]))
        chosen[str(mult)] = (rows[i]["T0"], rows[i]["T1"])
    return chosen, table


# ---------------------------------------------------------------- units
def run_arm(N, arm, rep, pop):
    eopt = labs.OPT_E[N]
    t0 = time.perf_counter()
    tt = np.zeros((S, 3), dtype=np.int64)
    for r in range(S):
        tt[r] = mts.run_mts(pop, eopt, CAP, make_state("dry", N, arm, rep, r, "mts"), 0.9)[:3]
    return tt, time.perf_counter() - t0


def unit(args):
    N, rep, T40 = args
    eopt = labs.OPT_E[N]
    res = {}
    info = {"N": N, "rep": rep}
    # R arm
    st, en = seeds.gen_states("rand", N, K, make_state("dry", N, "R", rep, 0, "pool"))
    tt, sec = run_arm(N, "R", rep, st)
    res["R"] = tt
    info["R"] = {"mts_s": sec, "evals": int(tt[:, 0].sum()), "seed_opt": bool((en == eopt).any())}
    # C-SA-40N best and (G-NEG(c)) worst-of-1e5 from the same batch
    t0 = time.perf_counter()
    st, en = seeds.gen_states("sa", N, NSAMP, make_state("dry", N, "C-SA-40N", rep, 0, "sa"), b=40 * N, T0=T40[0], T1=T40[1])
    sa_s = time.perf_counter() - t0
    ib, iw = int(np.argmin(en)), int(np.argmax(en))
    info["SA"] = {"gen_s": sa_s, "c_seed": seeds.seed_cost("sa", N, NSAMP, 40 * N), "best_E": int(en[ib]), "worst_E": int(en[iw]),
                  "seed_opt": bool(en[ib] == eopt), "frac_opt": float((en == eopt).mean())}
    tt, sec = run_arm(N, "C-SA-40N", rep, seeds.pool_copies(st[ib], K))
    res["C-SA-40N"] = tt
    info["C-SA-40N"] = {"mts_s": sec, "evals": int(tt[:, 0].sum())}
    tt, sec = run_arm(N, "WORST", rep, seeds.pool_copies(st[iw], K))
    res["WORST"] = tt
    info["WORST"] = {"mts_s": sec, "evals": int(tt[:, 0].sum())}
    if N in PLANT_N:
        ss = np.random.SeedSequence([MASTER, nb.TIER["dry"], N, nb.ARM["PLANT"], rep, 0, nb.ROLE["plant"]])
        seq = seeds.planted_seq(labs.rle_decode(labs.OPT_RLE[N]), N // 8, np.random.default_rng(ss))
        tt, sec = run_arm(N, "PLANT", rep, seeds.pool_copies(seq, K))
        res["PLANT"] = tt
        info["PLANT"] = {"mts_s": sec, "evals": int(tt[:, 0].sum()), "seed_E": int(labs.energy(seq))}
    if N in SINGLE_N:
        s1, e1 = seeds.gen_states("rand", N, 1, make_state("dry", N, "SINGLE", rep, 0, "pool"))
        tt, sec = run_arm(N, "SINGLE", rep, seeds.pool_copies(s1[0], K))
        res["SINGLE"] = tt
        info["SINGLE"] = {"mts_s": sec, "evals": int(tt[:, 0].sum()), "seed_E": int(e1[0])}
    return res, info


def digest(raw):
    h = hashlib.sha256()
    for key in sorted(raw):
        h.update(key.encode())
        h.update(np.ascontiguousarray(raw[key], dtype=np.int64).tobytes())
    return h.hexdigest()


def execute(mode, T40, unit_list):
    t0 = time.perf_counter()
    raw, infos = {}, []
    if mode == "A":
        outs = [unit(u) for u in unit_list]
    else:
        from multiprocessing import Pool
        order = np.random.default_rng(777).permutation(len(unit_list))
        with Pool(4) as pool:
            part = pool.map(unit, [unit_list[i] for i in order], chunksize=1)
        outs = [None] * len(unit_list)
        for pos, i in enumerate(order):
            outs[i] = part[pos]
    for (N, rep, _), (res, info) in zip(unit_list, outs):
        for arm, tt in res.items():
            raw["%s|%d|%d" % (arm, N, rep)] = tt
        infos.append(info)
    return raw, infos, time.perf_counter() - t0


# ---------------------------------------------------------------- timing of every arm's seed generator
def seed_timing(T):
    rows = []
    for N in SEED_TIMING_N:
        eopt = labs.OPT_E[N]
        for arm, kind, b in [("C-RAND", "rand", 0), ("C-SA-4N", "sa", 4 * N), ("C-SA-40N", "sa", 40 * N), ("C-SA-400N", "sa", 400 * N), ("C-TABU", "tabu", 0)]:
            T0, T1 = T[str(b // N)] if kind == "sa" else (1.0, 0.1)
            t0 = time.perf_counter()
            st, en = seeds.gen_states(kind, N, NSAMP, make_state("dry", N, arm, 0, 0, {"rand": "rand", "sa": "sa", "tabu": "tabu"}[kind]), b=b, T0=T0, T1=T1)
            sec = time.perf_counter() - t0
            t1 = time.perf_counter()
            pd = seeds.pool_div(st, en, K)
            div_s = time.perf_counter() - t1
            rows.append({"arm": arm, "N": N, "gen_s": sec, "c_seed": seeds.seed_cost(kind, N, NSAMP, b), "best_E": int(en.min()), "mean_E": float(en.mean()),
                         "frac_opt": float((en == eopt).mean()), "div_extra_s": div_s, "distinct_in_pool": int(len({r.tobytes() for r in pd}))})
            log("seed timing", arm, N, "%.1fs" % sec, "bestE", int(en.min()), "opt", eopt)
    return rows


# ---------------------------------------------------------------- G-Q (Tier B instrument)
def gq():
    out = {}
    try:
        from scipy.linalg import expm
        have_scipy = True
    except Exception:
        have_scipy = False
        expm = None
    # (b) dense reference N = 4, 6, 8 and (a) norm
    rows = []
    for N in (4, 6, 8):
        E = labs.all_energies(N)
        B = dcqo.dense_B(N)
        for th in (-0.003, -0.02, 0.01):
            ref = (expm(-1j * th * B) if have_scipy else None) @ (np.ones(1 << N) / np.sqrt(1 << N))
            st = {}
            psi = dcqo.evolve(E, N, th, stats=st)
            rows.append({"N": N, "theta": th, "max_amp_diff": float(np.abs(ref.real - psi).max()), "max_imag_ref": float(np.abs(ref.imag).max()),
                         "norm_dev": float(abs(np.linalg.norm(psi) - 1)), "trunc": st["trunc_last_term_inf"]})
    out["b_dense_reference"] = rows
    out["b_pass"] = bool(have_scipy and all(r["max_amp_diff"] < 1e-8 and r["max_imag_ref"] < 1e-12 for r in rows))
    out["scipy_expm_used"] = have_scipy
    # (c) term count at N = 20 against the section 6 estimate 2280
    n20 = dcqo.n_terms(20)
    out["terms_N20"] = n20
    out["terms_N26"] = dcqo.n_terms(26)
    out["c_terms_pass"] = bool(abs(n20 - 2280) / 2280 <= 0.05)
    # (d), (e) at N = 20
    N = 20
    t0 = time.perf_counter()
    E = labs.all_energies(N)
    out["E20_build_s"] = time.perf_counter() - t0
    assert int(E.min()) == labs.OPT_E[N]
    t0 = time.perf_counter()
    rn = dcqo.norm_R(E, N)
    out["rnorm20"] = rn
    # angle selection on DEV streams
    sel = []
    psis = {}
    for gi, th in enumerate(THETA_GRID):
        st = {}
        psi = dcqo.evolve(E, N, th, rnorm=rn, stats=st)
        psis[gi] = psi
        out.setdefault("a_norm_dev_max", 0.0)
        out["a_norm_dev_max"] = max(out["a_norm_dev_max"], float(abs(np.linalg.norm(psi) - 1)))
        out["trunc_max_N20"] = max(out.get("trunc_max_N20", 0.0), st["trunc_last_term_inf"])
        rngnp = np.random.default_rng(np.random.SeedSequence([MASTER, nb.TIER["dev"], N, nb.ARM["Q"], 0, gi, nb.ROLE["dcqo"]]))
        best = [int(E[dcqo.sample_shots(psi, NSAMP, rngnp)].min()) for _ in range(10)]
        sel.append({"theta": th, "median_best_of_1e5_dev": float(np.median(best)), "matvecs": st["matvecs"], "nsub": st["nsub"]})
    out["angle_select_N20"] = sel
    gi = int(np.argmin([r["median_best_of_1e5_dev"] for r in sel]))
    out["theta_N20"] = THETA_GRID[gi]
    out["evolve_grid_s_N20"] = time.perf_counter() - t0
    psi = psis[gi]
    rep_dc = []
    rep_rd = []
    for rep in range(20):
        r1 = np.random.default_rng(np.random.SeedSequence([MASTER, nb.TIER["dry"], N, nb.ARM["Q"], rep, 0, nb.ROLE["dcqo"]]))
        r2 = np.random.default_rng(np.random.SeedSequence([MASTER, nb.TIER["dry"], N, nb.ARM["C-RAND"], rep, 0, nb.ROLE["rand"]]))
        rep_dc.append(int(E[dcqo.sample_shots(psi, NSAMP, r1)].min()))
        rep_rd.append(int(E[r2.integers(0, 1 << N, size=NSAMP)].min()))
    out["d_dcqo_best_energies"] = rep_dc
    out["d_random_best_energies"] = rep_rd
    out["d_pass"] = bool(np.median(rep_dc) < np.median(rep_rd))
    # (e) alpha = 0 versus uniform random: two-sample KS on per-replicate best-of-1e5 energies (200 reps each), one repeat with a fresh stream
    from scipy.stats import ks_2samp
    psi0 = dcqo.evolve(E, N, 0.0)
    pv = []
    for attempt in range(2):
        a = np.random.default_rng(np.random.SeedSequence([MASTER, nb.TIER["dry"], N, nb.ARM["Q"], attempt, 1, nb.ROLE["ks"]]))
        b = np.random.default_rng(np.random.SeedSequence([MASTER, nb.TIER["dry"], N, nb.ARM["C-RAND"], attempt, 1, nb.ROLE["ks"]]))
        qa = [int(E[dcqo.sample_shots(psi0, NSAMP, a)].min()) for _ in range(200)]
        qb = [int(E[b.integers(0, 1 << N, size=NSAMP)].min()) for _ in range(200)]
        pv.append(float(ks_2samp(qa, qb).pvalue))
        if pv[-1] > 0.01:
            break
    out["e_ks_pvalues"] = pv
    out["e_pass"] = bool(pv[-1] > 0.01)
    # Tier B determinism: amplitudes across two runs
    E14 = labs.all_energies(14)
    a1 = dcqo.evolve(E14, 14, -0.004)
    a2 = dcqo.evolve(E14, 14, -0.004)
    out["det_B_max_diff"] = float(np.abs(a1 - a2).max())
    # cost measurements: one matvec at N = 20, 22, 24 and the Taylor matvec count scaling
    costs = {}
    for n in (20, 22, 24):
        t0 = time.perf_counter()
        En = labs.all_energies(n)
        eb = time.perf_counter() - t0
        v = np.random.default_rng(0).standard_normal(1 << n)
        w = np.empty(1 << n)
        dcqo.apply_R(En, v, w, n)
        t0 = time.perf_counter()
        for _ in range(3):
            dcqo.apply_R(En, v, w, n)
        mv = (time.perf_counter() - t0) / 3
        rec = {"E_build_s": eb, "matvec_s": mv, "terms": dcqo.n_terms(n)}
        if n <= 22:
            t0 = time.perf_counter()
            rnn = dcqo.norm_R(En, n, iters=20)
            st = {}
            dcqo.evolve(En, n, THETA_GRID[gi], rnorm=rnn, stats=st)
            rec.update({"rnorm": rnn, "evolve_s": time.perf_counter() - t0, "matvecs": st["matvecs"], "nsub": st["nsub"]})
        costs[str(n)] = rec
        del En, v, w
        log("G-Q cost N", n, rec)
    out["costs"] = costs
    out["q_pass_all"] = bool(out["b_pass"] and out["c_terms_pass"] and out["d_pass"] and out["e_pass"] and out["a_norm_dev_max"] < 1e-9
                             and out["trunc_max_N20"] < 1e-10 and out["det_B_max_diff"] <= 1e-12)
    return out


# ---------------------------------------------------------------- main
def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    meta = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "numba": nb.HAVE_NUMBA, "cpu_count": os.cpu_count(), "python": sys.version,
            "platform": platform.platform(), "numpy": np.__version__}
    # first gate: unit tests with numba, long variant
    r = subprocess.run([sys.executable, os.path.join(HERE, "test_labs.py"), "--long"], capture_output=True, text=True)
    meta["tests_returncode"] = r.returncode
    meta["tests_output_tail"] = (r.stdout + r.stderr)[-3000:]
    log("tests rc", r.returncode)
    print(meta["tests_output_tail"], flush=True)
    json.dump(meta, open(os.path.join(outdir, "meta.json"), "w"), indent=1)
    if r.returncode != 0:
        log("UNIT TESTS FAILED: stopping before any data")
        return
    # exact optimum cross-check by own B&B, N <= 28 (dry N = 20, 24, 27 and 28 as extra), and a no-lower-found check later in dry_eval
    ex = {}
    for N in (20, 24, 27, 28):
        t0 = time.perf_counter()
        e, s, nodes = exact.bnb(N, labs.OPT_E[N])
        ex[str(N)] = {"bnb_min": int(e), "table": labs.OPT_E[N], "nodes": int(nodes), "s": time.perf_counter() - t0}
        log("bnb", N, ex[str(N)])
    meta["bnb"] = ex
    # DEV selection
    t0 = time.perf_counter()
    T, table = dev_select()
    meta["sa_params_frozen"] = T
    meta["sa_dev_table"] = table
    meta["dev_select_s"] = time.perf_counter() - t0
    log("SA params", T, "%.0fs" % meta["dev_select_s"])
    json.dump(meta, open(os.path.join(outdir, "meta.json"), "w"), indent=1)
    unit_list = [(N, rep, tuple(T["40"])) for N in ALL_N for rep in range(REPS)]
    rawA, infoA, tA = execute("A", T, unit_list)
    meta["exec_A"] = {"wall_s": tA, "sha256": digest(rawA), "infos": infoA}
    log("exec A done %.0fs" % tA, meta["exec_A"]["sha256"])
    np.savez_compressed(os.path.join(outdir, "raw_A.npz"), **rawA)
    json.dump(meta, open(os.path.join(outdir, "meta.json"), "w"), indent=1)
    rawB, infoB, tB = execute("B", T, unit_list)
    meta["exec_B"] = {"wall_s": tB, "sha256": digest(rawB), "infos": infoB}
    meta["G_DET_identical"] = bool(meta["exec_A"]["sha256"] == meta["exec_B"]["sha256"] and all((rawA[k] == rawB[k]).all() for k in rawA) and set(rawA) == set(rawB))
    log("exec B done %.0fs" % tB, meta["exec_B"]["sha256"], "identical", meta["G_DET_identical"])
    json.dump(meta, open(os.path.join(outdir, "meta.json"), "w"), indent=1)
    meta["seed_timing"] = seed_timing(T)
    json.dump(meta, open(os.path.join(outdir, "meta.json"), "w"), indent=1)
    meta["gq"] = gq()
    meta["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    json.dump(meta, open(os.path.join(outdir, "meta.json"), "w"), indent=1)
    log("DONE")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
