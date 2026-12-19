"""Score P87j-F held-out rows: charged median (exponential fit, cap 2e9) per arm and bootstrap ratio F/pool. Writes results/p87j/heldout_summary.json"""
import csv, math, random, json, os
from collections import defaultdict
rows = list(csv.DictReader(open(os.path.expanduser("~/research-store/p87/p87j/heldout_rows.csv"))))
d = defaultdict(list)
for r in rows: d[(int(r["N"]), r["arm"])].append((float(r["tts1"]) if r["status"] == "1" else 2e9, r["status"] == "1", float(r["seed_cost"])))
def med(L):
    h = sum(x[1] for x in L); sc = sum(x[2] for x in L) / len(L)
    return (math.log(2) * sum(x[0] for x in L) / h + sc) if h else float("inf")
random.seed(2); out = {}
for N in (40, 42, 44):
    o = {a: dict(n=len(d[(N, a)]), hits=sum(x[1] for x in d[(N, a)]), charged=med(d[(N, a)])) for a in ("R", "SA40N", "SADIV", "F")}
    for ref in ("SADIV", "R"):
        bs = []
        for _ in range(2000):
            a = [random.choice(d[(N, "F")]) for _ in d[(N, "F")]]; b = [random.choice(d[(N, ref)]) for _ in d[(N, ref)]]
            bs.append(med(a) / med(b))
        bs.sort(); o[f"F_over_{ref}"] = dict(ratio=o["F"]["charged"] / o[ref]["charged"], ci95=[bs[50], bs[1949]])
    out[N] = o; print(N, json.dumps({k: (v if not isinstance(v, dict) else {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()}) for k, v in o.items()}))
json.dump(out, open("results/p87j/heldout_summary.json", "w"), indent=1)
