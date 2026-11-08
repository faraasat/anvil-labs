"""Mechanical evaluation of the P87 dry run (prereg section 7) from the kernel outputs. Usage: python3 -I scripts/p87/dry_eval.py OUTDIR RESULTS_JSON
Thresholds and rules are exactly those of docs/phases/p87-labs-seed-control.md; nothing here is tuned."""
import os
import sys
import json
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze
import labs

DRY_N = [20, 24, 27, 30]
SANITY_FIT_N = [20, 24, 27, 30]


def load(outdir):
    meta = json.load(open(os.path.join(outdir, "meta.json")))
    z = np.load(os.path.join(outdir, "raw_A.npz"))
    raw = {}
    for k in z.files:
        arm, N, rep = k.split("|")
        raw.setdefault(arm, {}).setdefault(int(N), {})[int(rep)] = z[k]
    out = {}
    for arm, d in raw.items():
        out[arm] = {}
        for N, reps in d.items():
            a = np.stack([reps[r] for r in sorted(reps)])  # (R, 100, 3)
            out[arm][N] = a
    return meta, out


def prim(raw, arm):
    return {N: a[:, :, 0].astype(float) for N, a in raw[arm].items()}


def sec(raw, arm):
    return {N: a[:, :, 1].astype(float) for N, a in raw[arm].items()}


def loglin(xs, ys):
    b, a = np.polyfit(np.asarray(xs, float), np.log(np.asarray(ys, float)), 1)
    return lambda N: float(np.exp(a + b * N))


def main(outdir, resfile):
    meta, raw = load(outdir)
    res = {"source": "kaggle kernel outputs", "run_started": meta.get("started"), "run_finished": meta.get("finished")}
    # ---- G-REP(b), (c)
    b_cells = []
    for arm in raw:
        for N, a in sorted(raw[arm].items()):
            share = float((a[:, :, 2] == 1).mean())
            b_cells.append({"arm": arm, "N": N, "reached_share": share, "ok": share >= 0.98})
    res["G_REP_b_cells"] = b_cells
    res["G_REP_b_pass"] = all(c["ok"] for c in b_cells)
    res["G_REP_b_failed_cells_by_arm"] = {arm: sum(1 for c in b_cells if c["arm"] == arm and not c["ok"]) for arm in raw}
    bn = meta["bnb"]
    c_ok = all(v["bnb_min"] == v["table"] for v in bn.values())
    seq_ok = True
    for N, code in labs.OPT_RLE.items():
        seq_ok &= int(labs.energy(labs.rle_decode(code))) == labs.OPT_E[N]
    lower_found = []
    for e in meta["exec_A"]["infos"]:
        if e["SA"]["best_E"] < labs.OPT_E[e["N"]]:
            lower_found.append(e["N"])
    for r in meta.get("seed_timing", []):
        if r["best_E"] < labs.OPT_E[r["N"]]:
            lower_found.append(r["N"])
    res["G_REP_c"] = {"bnb_equals_table_N20_24_27_28": c_ok, "bnb": bn, "rle_sequences_attain_table": bool(seq_ok), "energy_below_table_observed": lower_found,
                      "unit_tests_rc": meta["tests_returncode"], "pass": bool(c_ok and seq_ok and not lower_found and meta["tests_returncode"] == 0)}
    # ---- SANITY-REP (not a gate)
    Rp = prim(raw, "R")
    q50 = {N: float(np.median(analyze.rep_medians(Rp[N]))) for N in sorted(Rp)}
    f = analyze.fit(Rp, SANITY_FIT_N, 0.5)
    ratio = q50[30] / q50[27]
    kd = f["kappa"]
    halt = (not np.isfinite(kd)) or kd <= 1.0 or kd > 2.0
    f2 = analyze.fit(sec(raw, "R"), SANITY_FIT_N, 0.5)
    res["SANITY_REP"] = {"kappa_dry_primary": kd, "r2": f["r2"], "Q50_R_by_N": q50, "ratio_30_over_27": ratio, "kappa_dry_secondary": f2["kappa"], "HALT": bool(halt),
                         "fit_N": SANITY_FIT_N}
    # ---- sigma
    cells = []
    for arm in ("R", "C-SA-40N"):
        for N in (27, 30):
            m = analyze.rep_medians(raw[arm][N] if False else prim(raw, arm)[N])
            cells.append({"arm": arm, "N": N, "rep_medians": m.tolist(), "sd_log": float(np.std(np.log(m), ddof=1))})
    var = [c["sd_log"] ** 2 for c in cells]
    res["sigma"] = {"cells": cells, "pooled_R_and_CSA40N": float(np.sqrt(np.mean(var))), "pooled_R_only": float(np.sqrt(np.mean([c["sd_log"] ** 2 for c in cells if c["arm"] == "R"]))),
                    "assumed": 0.3, "limit_for_SE_0.0125_at_R30_11pts": 0.31}
    # ---- G-POS
    P = prim(raw, "PLANT")
    gp = {}
    for N in (27, 30):
        qp = float(np.median(analyze.rep_medians(P[N])))
        gp[str(N)] = {"Q50_R": q50[N], "Q50_planted": qp, "ratio": q50[N] / qp}
    res["G_POS"] = {"by_N": gp, "pass": bool(all(v["ratio"] >= 10 for v in gp.values())), "threshold": 10}
    # ---- G-NEG(c)
    rng = np.random.default_rng(20261108)
    W = prim(raw, "WORST")
    d = analyze.boot_pooled_log_ratio(W, Rp, DRY_N, 5000, rng)
    ci = analyze.ci(d)
    pt = analyze.pooled_log_ratio(W, Rp, DRY_N)
    res["G_NEG_c"] = {"pooled_log_ratio_worst_over_R": pt, "ci95": ci, "upper_bound": ci[1], "threshold_log0.5": float(np.log(0.5)),
                      "fail": bool(ci[1] < np.log(0.5)), "pass": bool(not ci[1] < np.log(0.5)), "repeat_needed_if_fail": True}
    # ---- G-DET
    res["G_DET"] = {"sha256_A_1proc": meta["exec_A"]["sha256"], "sha256_B_4proc_shuffled": meta["exec_B"]["sha256"], "identical": meta["G_DET_identical"],
                    "tier_B_amp_max_diff": meta["gq"]["det_B_max_diff"], "pass": bool(meta["G_DET_identical"] and meta["gq"]["det_B_max_diff"] <= 1e-12)}
    # ---- G-Q
    gq = meta["gq"]
    res["G_Q"] = {k: gq[k] for k in ("b_pass", "c_terms_pass", "d_pass", "e_pass", "q_pass_all", "terms_N20", "terms_N26", "theta_N20", "e_ks_pvalues",
                                       "a_norm_dev_max", "trunc_max_N20", "det_B_max_diff")}
    res["G_Q"]["d_median_dcqo_best_E"] = float(np.median(gq["d_dcqo_best_energies"]))
    res["G_Q"]["d_median_random_best_E"] = float(np.median(gq["d_random_best_energies"]))
    res["G_Q"]["angle_select_N20"] = gq["angle_select_N20"]
    # ---- measured vs assumed
    infos = meta["exec_A"]["infos"]
    ev = sum(i[a]["evals"] for i in infos for a in ("R", "C-SA-40N", "WORST", "PLANT", "SINGLE") if a in i)
    ts = sum(i[a]["mts_s"] for i in infos for a in ("R", "C-SA-40N", "WORST", "PLANT", "SINGLE") if a in i)
    evB = sum(i[a]["evals"] for i in meta["exec_B"]["infos"] for a in ("R", "C-SA-40N", "WORST", "PLANT", "SINGLE") if a in i)
    tsB = sum(i[a]["mts_s"] for i in meta["exec_B"]["infos"] for a in ("R", "C-SA-40N", "WORST", "PLANT", "SINGLE") if a in i)
    rate_by_N = {}
    for N in sorted({i["N"] for i in infos}):
        e = sum(i["R"]["evals"] for i in infos if i["N"] == N)
        t = sum(i["R"]["mts_s"] for i in infos if i["N"] == N)
        rate_by_N[str(N)] = e / t
    sa_rate = [(r["arm"], r["N"], r["c_seed"] / r["gen_s"]) for r in meta["seed_timing"] if r["arm"].startswith("C-SA")]
    eval_rate = ev / ts
    res["rates"] = {"eval_rate_1proc_per_s": eval_rate, "eval_rate_4proc_per_core_s": evB / tsB / 1.0, "eval_rate_R_arm_by_N": rate_by_N, "assumed_eval_rate": 3e7,
                    "sa_proposal_rate_per_s_by_arm_N": sa_rate, "assumed_sa_rate": 3e7}
    res["alpha_b_file"] = "results/p87/dry/alpha_b.json"
    # ---- seed diagnostics
    res["seed_diagnostics"] = [{"N": i["N"], "rep": i["rep"], "SA_best_E": i["SA"]["best_E"], "SA_seed_opt": i["SA"]["seed_opt"], "SA_frac_opt": i["SA"]["frac_opt"],
                                "R_pool_has_opt": i["R"]["seed_opt"]} for i in infos]
    res["seed_timing"] = meta["seed_timing"]
    res["sa_params_frozen"] = meta["sa_params_frozen"]
    # ---- cost model and ladder (prereg section 6), conservative mean-based (capped) projection
    meanR = loglin([27, 30, 33], [float(Rp[N].mean()) for N in (27, 30, 33)])
    SAp = prim(raw, "C-SA-40N")
    meanSA = loglin([27, 30, 33], [float(SAp[N].mean()) for N in (27, 30, 33)])
    SIp = prim(raw, "SINGLE")
    meanSI = loglin([27, 30], [float(SIp[N].mean()) for N in (27, 30)])
    seedsec = {}
    for arm in ("C-RAND", "C-SA-4N", "C-SA-40N", "C-SA-400N", "C-TABU"):
        rows = [r for r in meta["seed_timing"] if r["arm"] == arm]
        seedsec[arm] = loglin([r["N"] for r in rows], [r["gen_s"] for r in rows])
    seedsec["C-DIV"] = lambda N: seedsec["C-SA-40N"](N) + 0.0
    seedsec["R"] = lambda N: 0.0
    mts_fn = {"R": meanR, "C-RAND": meanR, "C-TABU": meanR, "C-DIV": meanR, "C-SA-4N": meanSA, "C-SA-40N": meanSA, "C-SA-400N": meanSA}
    rate = eval_rate

    def cell_cost(arm, N, R):
        return R * (100 * mts_fn[arm](N) / rate + seedsec[arm](N))

    def arm_cost(arm, N0, N1, R):
        return sum(cell_cost(arm, N, R) for N in range(N0, N1 + 1))

    def cb_cost(R):
        return 2 * sum(R * 100 * (meanR(N) + meanSI(N)) / rate for N in range(27, 32))

    A1 = ["R", "C-SA-4N", "C-SA-40N", "C-SA-400N", "C-TABU", "C-RAND", "C-DIV"]
    A2 = [a for a in A1 if a != "C-DIV"]
    A3 = [a for a in A2 if a != "C-TABU"]
    A4 = ["R", "C-SA-40N"]
    entries = [(1, A1, 37, 30), (2, A2, 37, 30), (3, A3, 37, 30), (4, A4, 37, 30), (5, A1, 37, 20), (6, A3, 37, 20), (7, A4, 37, 20), (8, A1, 37, 15), (9, A3, 37, 15),
               (10, A4, 37, 15), (11, A1, 35, 30), (12, A3, 35, 30), (13, A4, 35, 30), (14, A4, 33, 30), (15, A4, 33, 20), (16, A4, 33, 15)]
    lad = []
    chosen = None
    for no, arms, nmax, R in entries:
        c = sum(arm_cost(a, 27, nmax, R) for a in arms) + cb_cost(R)
        row = {"entry": no, "arms": arms, "N_max": nmax, "R": R, "P_core_hours": c / 3600.0, "CB_core_hours": cb_cost(R) / 3600.0, "fits_110": c / 3600.0 <= 110}
        lad.append(row)
        if chosen is None and row["fits_110"]:
            chosen = row
    res["ladder"] = lad
    res["ladder_chosen_entry"] = chosen["entry"] if chosen else None
    res["K5_no_entry_fits"] = chosen is None
    Rfull = cell_cost  # noqa
    full_R_arm = arm_cost("R", 27, 37, 30)
    res["cost_model"] = {"mean_TTS_R_fit_at": {str(N): meanR(N) for N in (27, 30, 33, 37)}, "mean_TTS_CSA40N_fit_at": {str(N): meanSA(N) for N in (27, 30, 33, 37)},
                         "mean_TTS_SINGLE_fit_at": {str(N): meanSI(N) for N in (27, 30, 31)}, "R_arm_full_core_hours_N27_37_R30": full_R_arm / 3600.0,
                         "CB_in_R_arm_equivalents_R30": cb_cost(30) / full_R_arm, "assumed_CB_R_arm_equivalents": 1.8,
                         "eval_rate_used": rate, "rule": "MTS cost of C-RAND, C-TABU, C-DIV assumed equal to R (conservative); C-SA-b uses the C-SA-40N fit; CB = 2 x (R2 + SINGLE) at N = 27..31"}
    # ---- power rule
    if chosen:
        Ns = list(range(27, chosen["N_max"] + 1))
        Sxx = float(np.sum((np.array(Ns) - np.mean(Ns)) ** 2))
        sig = res["sigma"]["pooled_R_and_CSA40N"]
        se = 0.4196 * sig * np.sqrt(30.0 / chosen["R"]) / np.sqrt(Sxx)
        res["power_rule"] = {"entry": chosen["entry"], "Sxx": Sxx, "sigma_dry": sig, "SE_delta_kappa": float(se), "limit": 0.0125, "powered": bool(se <= 0.0125),
                             "note": "if not powered: H1 UNDERPOWERED BY DESIGN, full run only with owner approval"}
    # ---- Tier B cost projection (grid of 8 angles per N, N = 18..24)
    cs = gq["costs"]
    from run import THETA_GRID
    tm = loglin([20, 22, 24], [cs[str(n)]["matvec_s"] for n in (20, 22, 24)])
    rn = loglin([20, 22], [cs["20"]["rnorm"], cs["22"]["rnorm"]])
    m_per_sub = cs["20"]["matvecs"] / cs["20"]["nsub"]
    tb = {}
    tot = 0.0
    for N in range(18, 25):
        c = 0.0
        for th in THETA_GRID:
            nsub = max(1, int(np.ceil(abs(th) * rn(N) / 3.0)))
            c += nsub * m_per_sub * tm(N)
        tb[str(N)] = c / 3600.0
        tot += c / 3600.0
    res["tier_B_projection_core_hours"] = {"by_N_grid_of_8": tb, "total_N18_24": tot, "assumed_total": 10.0, "note": "evolution only; sampling and MTS at N <= 24 not included"}
    res["gate_summary"] = {"G_REP_b": res["G_REP_b_pass"], "G_REP_c": res["G_REP_c"]["pass"], "SANITY_HALT": res["SANITY_REP"]["HALT"], "G_POS": res["G_POS"]["pass"],
                           "G_NEG_c": res["G_NEG_c"]["pass"], "G_DET": res["G_DET"]["pass"], "G_Q": res["G_Q"]["q_pass_all"], "ladder_entry": res["ladder_chosen_entry"]}
    json.dump(res, open(resfile, "w"), indent=1)
    print(json.dumps(res["gate_summary"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
