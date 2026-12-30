"""pilot_fit.py on synthetic logs with known answers. python fit_check.py make DIR | python fit_check.py score DIR_OF_JSON
Run times are a delay of 5e4 plus an exponential, difficulty varies between instances. null: the state is noise, so learned/fixed is about 1 and rho = 1. info: half of the runs never finish and
one feature says so from mark 6 on, so the learned rule must win. head: seeded pools finish at twice the rate, rho = 2 up to the delay."""
import json, os, sys
import numpy as np
D = sys.argv[2]
if sys.argv[1] == "make":
    os.makedirs(D, exist_ok=True); g = np.random.default_rng(5); m = np.geomspace(1e4, 3e7, 26)
    for fam in ("null", "info", "head"):
        for i in range(40):
            z = dict(marks=m, target=-100); mean = 1e7 * np.exp(g.normal(0, .7))
            for a, n, c in (("R", 200, 100), ("A1", 100, 1e4), ("A2", 60, 1e6)):
                T = 5e4 + g.exponential(mean * (0.5 if fam == "head" and a != "R" else 1), n); dead = g.random(n) < .5 if fam == "info" else np.zeros(n, bool)
                T = np.where(dead, 1e12, T); F = g.normal(size=(n, 26, 12)); F[:, :, 0] = np.log(m)
                if fam == "info":
                    F[:, 6:, 3] += 6 * dead[:, None]
                hit = T <= 3e7; z.update({a + "_best": np.where(hit, -100, -90), a + "_tb": np.where(hit, T, 3e7), a + "_F": F.astype("f4"), a + "_cost": np.full(n, c), a + "_e0": np.full(n, -80)})
            np.savez(f"{D}/{fam}_1_{i}.npz", **z)
else:
    r = {k: json.load(open(f"{D}/{k}.json"))[k + "_1"] for k in ("null", "info", "head")}; lf = lambda k: r[k]["learned_over_fixed"]["R"]; ok = []
    for name, v, t in (("null: learned/fixed within 0.95 to 1.10", lf("null")[0], .95 < lf("null")[0] < 1.10), ("null: no false win (upper end above 0.97)", lf("null")[2], lf("null")[2] > .97),
                       ("info: learned/fixed below 0.70", lf("info")[2], lf("info")[2] < .70), ("info: state AUC beats clock by 0.05", r["info"]["auc"], r["info"]["auc"]["state"][0] > r["info"]["auc"]["time"][0] + .05),
                       ("null: rho interval covers 1", r["null"]["A1_rho"], r["null"]["A1_rho"][1] < 1 < r["null"]["A1_rho"][2]), ("head: rho 1.7 to 2.3", r["head"]["A1_rho"], 1.7 < r["head"]["A1_rho"][0] < 2.3)):
        print("PASS" if t else "FAIL", name, v); ok.append(t)
    sys.exit(not all(ok))
