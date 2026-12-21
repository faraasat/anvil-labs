"""P87o-4: could simple alternatives have forecast the random-start median at the blind odd lengths? (exploratory)
Data: walk medians (p87j walk scaling, 100 runs per length), random-start medians at N=40,42,44,46 (pooled runs of p87i/p87g) and the long-cap values at N=41, 45.
Usage: python analysis_forecast.py DATADIR OUT.json"""
import csv, json, math, sys
import numpy as np
from km import *
D, OUT = sys.argv[1], sys.argv[2]
w = {}
for r in csv.DictReader(open(D + "p87j_walk_scaling_runs.csv")): w.setdefault(int(r["N"]), []).append((float(r["tts"]), r["status"] == "1"))
wm = {N: km_quantile(np.array([x[0] for x in v]), np.array([x[1] for x in v])) for N, v in w.items()}
Rr = {}
for r in csv.DictReader(open(D + "p87i_rerun_runs.csv")):
    if r["arm"] == "R": Rr.setdefault(int(r["N"]), []).append((float(r["tts_primary_evaluations"]), r["censored_at_cap_2e9"] == "0"))
for r in csv.DictReader(open(D + "p87g_runs.csv")):
    if r["arm"] == "R" and int(r["N"]) == 46: Rr.setdefault(46, []).append((float(r["tts_evaluations"]), r["censored_at_cap_2e9"] == "0"))
rm = {N: km_quantile(np.array([x[0] for x in v]), np.array([x[1] for x in v])) for N, v in Rr.items()}
g = lambda a, b: math.sqrt(a * b)
out = {"walk_median": {N: wm[N] for N in (40, 41, 42, 43, 44, 45, 46)}, "R_median_even": rm,
       "walk_odd_over_even_neighbours": {N: wm[N] / g(wm[N - 1], wm[N + 1]) for N in (41, 43, 45)},
       "R_odd_over_even_neighbours_41_45": {41: 4.4e9 / g(rm[40], rm[42]), 45: 4.7e9 / g(rm[44], rm[46])}}
# forecasts of R at N=41 and 45 (measured 4.4e9 and 4.7e9 at the long cap)
meas = {41: 4.4e9, 45: 4.7e9}; fc = {}
for N in (41, 45):
    even = [(n, rm[n]) for n in (40, 42, 44, 46) if n != N + 1 and n != N - 1 or True]
    # (1) registered: log-linear fit on even lengths 40..46 (all four) evaluated at N
    X = np.array([40, 42, 44, 46.0]); Y = np.log10([rm[n] for n in (40, 42, 44, 46)]); b, a = np.polyfit(X, Y, 1)
    f1 = 10 ** (a + b * N)
    # (2) naive: geometric mean of the even neighbours
    f2 = g(rm[N - 1], rm[N + 1])
    # (3) naive times the odd/even factor measured on the walk
    f3 = f2 * out["walk_odd_over_even_neighbours"][N]
    # (4) scale the walk median at N by the even-length ratio R/walk
    ratios = [rm[n] / wm[n] for n in (40, 42, 44, 46)]; f4 = wm[N] * g(min(ratios), max(ratios)) if False else wm[N] * float(np.exp(np.mean(np.log(ratios))))
    fc[N] = dict(measured=meas[N], registered_even_fit=f1, naive_neighbour_geomean=f2, naive_times_walk_parity_factor=f3, walk_median_times_even_R_over_walk=f4,
                 log10_errors={k: math.log10(v / meas[N]) for k, v in dict(registered_even_fit=f1, naive_neighbour_geomean=f2, naive_times_walk_parity_factor=f3, walk_median_times_even_R_over_walk=f4).items()})
out["forecasts"] = fc
json.dump(out, open(OUT, "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
