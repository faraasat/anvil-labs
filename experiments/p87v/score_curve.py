"""P87v: score the registered price-curve checks C1 to C4 (phase doc, entry 2026-12-30 02:46).
python score_curve.py PRICE_CURVE.json PRICE_PILOT_A.json OUT.json
C1  10-sweep pool (A10) costs less than the random start on sk_300 and sat_200: 95% interval of cost_over_R below 1, target held in under 1% of runs.
C2  the cost over the random start has its minimum (point estimates) at neither end of the sweep range (A1, A300) on sk_300 and sat_200.
C3  worth rises from 1 to 100 sweeps on sk_300 and sat_200 (A100 above A1, and reported whether the rise is monotone),
    and the 300-sweep pool on sk_300 costs more than the random start (point estimate above 1; reported whether the interval is above 1 too).
C4  the pilot worth of the 10-sweep pool (pilot arm A1) and the new A10 worth intervals overlap, in all three families."""
import json, sys

C, P, OUT = sys.argv[1:4]; C = json.load(open(C)); P = json.load(open(P))
sw = lambda arms: sorted(arms, key=lambda a: int(a[1:]))
r = {}
r["C1"] = {k: dict(cost=C[k]["arms"]["A10"]["cost_over_R"], held=C[k]["arms"]["A10"]["held"],
                   ok=C[k]["arms"]["A10"]["cost_over_R"][2] < 1 and C[k]["arms"]["A10"]["held"][0] < 0.01) for k in ("sk_300", "sat_200")}
r["C2"] = {}
for k in ("sk_300", "sat_200"):
    A = sw(C[k]["arms"]); c = {a: C[k]["arms"][a]["cost_over_R"][0] for a in A}; m = min(c, key=c.get)
    r["C2"][k] = dict(cost=c, argmin=m, ok=m not in (A[0], A[-1]))
r["C3"] = {}
for k in ("sk_300", "sat_200"):
    A = [a for a in sw(C[k]["arms"]) if int(a[1:]) <= 100]; w = [C[k]["arms"][a]["worth"][0] for a in A]
    r["C3"][k] = dict(worth=dict(zip(A, w)), rises=w[-1] > w[0], monotone=all(x < y for x, y in zip(w, w[1:])))
s3 = C["sk_300"]["arms"]["A300"]["cost_over_R"]
r["C3"]["sk_300_A300"] = dict(cost=s3, above_point=s3[0] > 1, above_interval=s3[1] > 1)
r["C3"]["ok"] = r["C3"]["sk_300"]["rises"] and r["C3"]["sat_200"]["rises"] and s3[0] > 1
r["C4"] = {}
for k in ("sk_300", "sat_200", "p4_70"):
    a, b = P[k]["arms"]["A1"]["worth"], C[k]["arms"]["A10"]["worth"]
    r["C4"][k] = dict(pilot=a, new=b, ok=a[1] <= b[2] and b[1] <= a[2])
r["C1"]["ok"] = all(v["ok"] for v in r["C1"].values()); r["C2"]["ok"] = all(v["ok"] for v in r["C2"].values()); r["C4"]["ok"] = all(v["ok"] for v in r["C4"].values())
json.dump(r, open(OUT, "w"), indent=1, default=float)
for c in ("C1", "C2", "C3", "C4"):
    print(c, "HOLDS" if r[c]["ok"] else "FAILS", json.dumps({k: v for k, v in r[c].items() if k != "ok"}, default=lambda x: round(x, 3) if isinstance(x, float) else x)[:400])
