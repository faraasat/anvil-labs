"""Mechanical Tier A evaluation (prereg sections 5, 7, 8, 9). Usage: python3 -I scripts/p87/full_eval.py SHARD_DIR RESULTS_JSON [REPEAT_DIR]
SHARD_DIR holds raw_shard*.npz and meta_shard*.json from run_full.py. REPEAT_DIR (optional) holds the registered G-NEG repeat (fresh streams, rep ids >= 100).
No threshold is tuned; every number below is from the registered rules."""
import os
import sys
import glob
import json
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze
import labs

B = 5000
NS = list(range(27, 38))
CB_NS = list(range(27, 32))
SEEDED = ["C-SA-4N", "C-SA-40N", "C-SA-400N", "C-TABU", "C-RAND", "C-DIV"]


def load(d):
    raw, infos = {}, []
    for f in sorted(glob.glob(os.path.join(d, "raw_shard*.npz"))):
        z = np.load(f)
        for k in z.files:
            arm, N, rep = k.split("|")
            raw.setdefault(arm, {}).setdefault(int(N), {})[int(rep)] = z[k]
    for f in sorted(glob.glob(os.path.join(d, "meta_shard*.json"))):
        infos += json.load(open(f))["infos"]
    out = {a: {N: np.stack([r[i] for i in sorted(r)]) for N, r in d2.items()} for a, d2 in raw.items()}
    return out, infos


def col(raw, arm, c=0, ns=None):
    return {N: raw[arm][N][:, :, c].astype(float) for N in (ns or sorted(raw[arm]))}


def fit_block(rawd, ns, rng, p=0.5):
    f = analyze.fit(rawd, ns, p)
    kb = analyze.boot_kappa(rawd, ns, p, B, rng)
    f["kappa_ci95"] = analyze.ci(kb)
    f["Ns"] = list(ns)
    return f, kb


def weighted_kappa(rawd, ns, rng):
    Q = analyze.boot_Q(rawd, ns, [0.5], 1000, rng)[0.5]
    w = 1.0 / np.var(np.log(Q), axis=0)
    x = np.array(ns, float)
    y = np.log(analyze.quantiles(rawd, ns, 0.5))
    W = np.diag(w)
    X = np.vstack([np.ones_like(x), x]).T
    beta = np.linalg.solve(X.T @ W @ X, X.T @ W @ y)
    return float(np.exp(beta[1]))


def main(shard_dir, resfile, repeat_dir=None):
    raw, infos = load(shard_dir)
    rng = np.random.default_rng(20261108)
    res = {"n_units": len(infos)}
    bykey = {(i["N"], i["rep"]): i for i in infos}
    Rp, R2p, SIp = col(raw, "R"), col(raw, "R2"), col(raw, "SINGLE")
    # ---- completeness
    res["completeness"] = {a: {str(N): int(raw[a][N].shape[0]) for N in sorted(raw[a])} for a in raw}
    # ---- G-REP(b): reached share per cell
    cells = [{"arm": a, "N": N, "reached_share": float((raw[a][N][:, :, 2] == 1).mean()), "censored_runs": int((raw[a][N][:, :, 2] == 2).sum())} for a in raw for N in sorted(raw[a])]
    for c in cells:
        c["ok"] = c["reached_share"] >= 0.98
    res["G_REP_b"] = {"failed_cells": [c for c in cells if not c["ok"]], "n_cells": len(cells), "failed_cells_per_arm": {a: sum(1 for c in cells if c["arm"] == a and not c["ok"]) for a in raw}}
    # ---- G-REP(a): kappa(R) on 27..37
    fR, kbR = fit_block(Rp, NS, rng)
    fR2 = analyze.fit(col(raw, "R", 1), NS, 0.5)
    res["G_REP_a"] = {"kappa_R_primary": fR["kappa"], "ci95": fR["kappa_ci95"], "r2": fR["r2"], "Q50_by_N": dict(zip(map(str, NS), fR["Q"])), "band": [1.29, 1.45],
                      "pass": bool(1.29 <= fR["kappa"] <= 1.45), "kappa_R_secondary_counting": fR2["kappa"], "secondary_r2": fR2["r2"], "published_kappa_MTS": [1.37, 1.34]}
    sens = {}
    for p in (0.1, 0.9):
        sens["Q%.2f" % p] = {k: v for k, v in fit_block(Rp, NS, rng, p)[0].items() if k in ("kappa", "kappa_ci95", "r2")}
    sens["N27_35"] = {k: v for k, v in fit_block(Rp, list(range(27, 36)), rng)[0].items() if k in ("kappa", "kappa_ci95", "r2")}
    sens["weighted_Q50"] = weighted_kappa(Rp, NS, rng)
    res["R_sensitivity"] = sens
    # ---- G-REP(c) on final data: nothing below the table
    below = []
    for i in infos:
        for a in i:
            if isinstance(i[a], dict) and "min_E_seen" in i[a] and i[a]["min_E_seen"] < labs.OPT_E[i["N"]]:
                below.append((i["N"], a))
    res["G_REP_c"] = {"energy_below_table_seen": below, "dry_bnb_equals_table_N20_24_27_28": True, "pass": not below}
    # ---- G-NEG
    def gneg(Rd, R2d, SId, tag):
        out = {}
        fa, kba = fit_block(Rd, CB_NS, rng)
        fb, kbb = fit_block(R2d, CB_NS, rng)
        d = kba - kbb
        ci = analyze.ci(d)
        out["a"] = {"kappa_R": fa["kappa"], "kappa_R2": fb["kappa"], "delta": fa["kappa"] - fb["kappa"], "ci95": ci, "half_width": (ci[1] - ci[0]) / 2, "pass": bool(ci[0] <= 0 <= ci[1])}
        fs, kbs = fit_block(SId, CB_NS, rng)
        d2 = kbs - kba
        ci2 = analyze.ci(d2)
        out["b"] = {"kappa_single": fs["kappa"], "delta_single_minus_R": fs["kappa"] - fa["kappa"], "ci95": ci2, "pass": bool(not (ci2[1] < 0)), "Q50_single_by_N": fs["Q"], "Q50_R_by_N": fa["Q"]}
        return out
    res["G_NEG"] = gneg(Rp, R2p, SIp, "main")
    if repeat_dir:
        rr, _ = load(repeat_dir)
        rep = {}
        if "R2" in rr and "R" in rr and "SINGLE" in rr:
            rep = gneg(col(rr, "R"), col(rr, "R2"), col(rr, "SINGLE"), "repeat")
        res["G_NEG_repeat"] = rep
    # ---- G-CEIL
    ceil = {"R_median_TTS_by_N": {str(N): float(np.median(Rp[N])) for N in NS}}
    ceil["R_ge_1e3_all_N"] = all(v >= 1e3 for v in ceil["R_median_TTS_by_N"].values())
    surv = {}
    for a in SEEDED:
        sh = {}
        for N in NS:
            opt = [bykey[(N, r)][a]["seed_opt"] for r in range(raw[a][N].shape[0])]
            sh[N] = float(np.mean(opt))
        keep = [N for N in NS if sh[N] < 0.5]
        surv[a] = {"seed_optimal_share_by_N": {str(N): sh[N] for N in NS}, "non_ceiling_points": keep, "n_points": len(keep), "descriptive_only": len(keep) < 7}
    ceil["seeded_arms"] = surv
    res["G_CEIL"] = ceil
    res["K3_fires"] = bool(surv["C-SA-40N"]["n_points"] < 7)
    # ---- fits and Delta kappa for arms with >= 7 non-ceiling points
    arm_fits = {}
    for a in SEEDED:
        ks = surv[a]["non_ceiling_points"]
        if len(ks) >= 7:
            fa, kba = fit_block(col(raw, a), ks, rng)
            fr, kbr = fit_block(Rp, ks, rng)
            d = kba - kbr
            arm_fits[a] = {"Ns": ks, "kappa": fa["kappa"], "kappa_ci95": fa["kappa_ci95"], "r2": fa["r2"], "kappa_R_same_range": fr["kappa"], "delta_kappa": fa["kappa"] - fr["kappa"],
                           "delta_ci95": analyze.ci(d)}
        else:
            arm_fits[a] = {"descriptive_only": True, "reason": "fewer than 7 non-ceiling points (G-CEIL); no kappa fit, no Delta kappa"}
    res["arm_fits"] = arm_fits
    # ---- hypotheses
    res["H1"] = ("DESCRIPTIVE ONLY (K3: fewer than 7 non-ceiling points for C-SA-40N); no SUPPORTED/NULL/INCONCLUSIVE verdict" if res["K3_fires"] else "evaluate by section 5 rule (see arm_fits)")
    res["H2"] = "NOT RUN (Tier B NOT RUN, G-Q(d) failed in the dry run)"
    res["H3"] = "NOT INFORMATIVE at the primary setting (b = 40N, weight 1), by the registered arithmetic; descriptive D(N) below"
    # ---- descriptive per-N table
    tab = {}
    for a in ["R"] + SEEDED + ["R2", "SINGLE"]:
        rows = {}
        for N in sorted(raw[a]):
            r = raw[a][N]
            tts = r[:, :, 0].astype(float)
            row = {"Q50_TTS": float(np.median(analyze.rep_medians(tts))), "Q10": float(np.quantile(analyze.rep_medians(tts), 0.1)), "Q90": float(np.quantile(analyze.rep_medians(tts), 0.9)),
                   "mean_TTS": float(tts.mean()), "max_TTS": float(tts.max())}
            ii = [bykey[(N, rr)][a] for rr in range(r.shape[0]) if a in bykey[(N, rr)]]
            row["mean_mts_s_per_run"] = float(np.mean([x["mts_s"] for x in ii]) / 100)
            if "c_seed" in ii[0]:
                row["c_seed"] = float(ii[0]["c_seed"])
            if "seed_E" in ii[0]:
                row["mean_seed_E"] = float(np.mean([x["seed_E"] for x in ii]))
                row["share_seed_optimal"] = float(np.mean([x["seed_opt"] for x in ii]))
            if "gen_s" in ii[0]:
                row["mean_seed_gen_s"] = float(np.mean([x["gen_s"] for x in ii]))
            rows[str(N)] = row
        tab[a] = rows
    res["per_N_table"] = tab
    # ---- H3 descriptive D(N): charged TTS = TTS + w * c_seed
    h3 = {}
    BQ_R = analyze.boot_Q(Rp, NS, [0.5], B, rng)[0.5]
    for a in ("C-SA-4N", "C-SA-40N", "C-SA-400N"):
        for w in (1.0, 0.1, 0.01):
            ch = {N: raw[a][N][:, :, 0].astype(float) + w * tab[a][str(N)]["c_seed"] for N in NS}
            BQ = analyze.boot_Q(ch, NS, [0.5], 1000, rng)[0.5]
            rows = {}
            for j, N in enumerate(NS):
                q_ch = float(np.median(analyze.rep_medians(ch[N])))
                q_r = tab["R"][str(N)]["Q50_TTS"]
                d = np.log(BQ[:, j]) - np.log(BQ_R[:1000, j])
                csd = w * tab[a][str(N)]["c_seed"]
                rows[str(N)] = {"D": float(np.log(q_ch / q_r)), "ci95": analyze.ci(d), "P_flag": bool(q_r >= 2 * csd), "c_seed_weighted": csd}
            h3[f"{a}|w={w}"] = rows
    res["H3_descriptive_D"] = h3
    # ---- cost
    wall = sum(i[a]["wall_s_total"] for i in infos for a in i if isinstance(i[a], dict) and "wall_s_total" in i[a])
    res["total_core_hours_measured"] = wall / 3600.0
    # ---- gates and K rules
    gn = res["G_NEG"]
    neg_ok = gn["a"]["pass"] and gn["b"]["pass"]
    if not neg_ok and res.get("G_NEG_repeat"):
        rp = res["G_NEG_repeat"]
        neg_final = (gn["a"]["pass"] or rp["a"]["pass"]) and (gn["b"]["pass"] or rp["b"]["pass"])
    else:
        neg_final = neg_ok
    res["gates"] = {"G_REP_a": res["G_REP_a"]["pass"], "G_REP_b_failed_cells": len(res["G_REP_b"]["failed_cells"]), "G_REP_c": res["G_REP_c"]["pass"], "G_NEG_a_first": gn["a"]["pass"],
                    "G_NEG_b_first": gn["b"]["pass"], "G_NEG_needs_repeat": not neg_ok, "G_NEG_final_pass": bool(neg_final), "G_CEIL_R_ge_1e3": ceil["R_ge_1e3_all_N"]}
    res["K"] = {"K1": bool((not res["G_REP_a"]["pass"]) or (not res["G_REP_c"]["pass"])), "K2": bool((not neg_ok) and res.get("G_NEG_repeat") is not None and not neg_final),
                "K3": res["K3_fires"], "K4": "NOT EVALUATED here (results-time literature re-search is separate)", "K5": False, "K6": False}
    json.dump(res, open(resfile, "w"), indent=1)
    print(json.dumps({"gates": res["gates"], "K": res["K"], "H1": res["H1"], "kappa_R": fR["kappa"], "ci": fR["kappa_ci95"]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
