"""Score the registered multi-instance study. usage: python analysis_multi.py OUTDIR RESULTS.json"""
import csv, glob, json, math, sys
import numpy as np
from km import *
D, OUT = sys.argv[1], sys.argv[2]
earlier = {  # single-instance values of the earlier study (Table 11/12): p measured, T0 measured
 ("mc",110):(1.4e-2,2.8e5),("mc",150):(5.0e-3,6.1e5),("sg",110):(4.8e-3,5.8e5),("sg",150):(1.8e-3,8.9e5)}
def rows(pat): return [r for f in sorted(glob.glob(pat)) for r in csv.DictReader(open(f))]
def arr(rs, charge=True):
    return np.array([float(r["tts1"]) + (float(r["seed_cost"]) if charge else 0) for r in rs]), np.array([r["status"] == "1" for r in rs])
sized = json.load(open(D + "/sized.json")); res = {}
for p in ("mc", "sg"):
    for n in (110, 150):
        inst = []
        for k in range(1, 11):
            key = f"{p}_{n}_{k}"
            if key not in sized or not sized[key]["S"]: inst.append(dict(k=k, dropped="no optimum observed in the p replicates")); continue
            b = rows(f"{D}/bar_{p}_{n}_{k}_*.csv"); ph = sized[key]["p_hat"]; c = 40 * n + 1
            R = arr(rows(f"{D}/R_{p}_{n}_{k}_*.csv")); W = arr(rows(f"{D}/saw_{p}_{n}_{k}_*.csv")); P = arr(rows(f"{D}/PS_{p}_{n}_{k}_*.csv"))
            T0 = km_quantile(*R); rp = boot_ratio(P, R, km_quantile, B=1000); rw = boot_ratio(W, R, km_quantile, B=1000)
            Rcrit = math.log(2) * c / (ph * T0) if np.isfinite(T0) else None
            inst.append(dict(k=k, p_hat=ph, S=sized[key]["S"], T0=T0, R_pred=Rcrit, reach_R=int(R[1].sum()), reach_P=int(P[1].sum()), reach_W=int(W[1].sum()),
                             pool_over_R=rp[:3], walk_over_R=rw[:3]))
        ok = [i for i in inst if "dropped" not in i and np.isfinite(i["T0"])]
        lp = np.log10([i["p_hat"] for i in ok]); lt = np.log10([i["T0"] for i in ok])
        e_p, e_t = earlier[(p, n)]
        q = lambda a, x: float(np.mean(np.array(a) <= x))
        e1 = dict(p_rank=q(lp, math.log10(e_p)), T0_rank=q(lt, math.log10(e_t)))
        e1["inside_middle80"] = all(0.1 <= v <= 0.9 for v in e1.values())
        decided = [i for i in ok if i["pool_over_R"][1] is not None and (i["pool_over_R"][2] < 1 or i["pool_over_R"][1] > 1)]
        agree = [((i["R_pred"] < 1) == (i["pool_over_R"][0] < 1)) for i in decided]
        res[f"{p}_{n}"] = dict(instances=inst, n_ok=len(ok), geo_mean_p=float(10 ** lp.mean()), geo_sd_log10_p=float(lp.std(ddof=1)), geo_mean_T0=float(10 ** lt.mean()), geo_sd_log10_T0=float(lt.std(ddof=1)),
            earlier=dict(p=e_p, T0=e_t), E1=e1, E2=dict(decided=len(decided), agree=int(sum(agree))), E3=dict(walk_below_1=int(sum(1 for i in ok if i["walk_over_R"][0] < 1)), n=len(ok)),
            pool_below_1=int(sum(1 for i in ok if i["pool_over_R"][0] < 1)), R_pred_below_1=int(sum(1 for i in ok if i["R_pred"] is not None and i["R_pred"] < 1)))
json.dump(res, open(OUT, "w"), indent=1, default=float)
for k, v in res.items():
    print(k, {a: v[a] for a in ("n_ok", "geo_mean_p", "geo_sd_log10_p", "geo_mean_T0", "geo_sd_log10_T0", "earlier", "E1", "E2", "E3", "pool_below_1", "R_pred_below_1")})
