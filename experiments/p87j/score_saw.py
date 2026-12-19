"""Score P87j-B: SAW vs random-start MTS at N=40,42,44 (exponential-fit medians, bootstrap 2000). Writes results/p87j/saw_summary.json"""
import csv, math, random, json, os
S = os.path.expanduser("~/research-store/p87/p87j/")
saw = {}; rs = {}
for r in csv.DictReader(open(S + "saw_ho_rows.csv")): saw.setdefault(int(r["N"]), []).append((float(r["tts"]), r["status"] == "1"))
for r in csv.DictReader(open(S + "heldout_rows.csv")):
    if r["arm"] == "R": rs.setdefault(int(r["N"]), []).append((float(r["tts1"]) if r["status"] == "1" else 2e9, r["status"] == "1"))
def med(L):
    h = sum(b for _, b in L); return math.log(2) * sum(t for t, _ in L) / h if h else float("inf")
random.seed(3); out = {}
for N in (40, 42, 44):
    bs = sorted(med([random.choice(saw[N]) for _ in saw[N]]) / med([random.choice(rs[N]) for _ in rs[N]]) for _ in range(2000))
    out[N] = dict(n_saw=len(saw[N]), hits_saw=sum(b for _, b in saw[N]), med_saw=med(saw[N]), n_R=len(rs[N]), hits_R=sum(b for _, b in rs[N]), med_R=med(rs[N]), ratio=med(saw[N]) / med(rs[N]), ci95=[bs[50], bs[1949]])
    print(N, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out[N].items()})
json.dump(out, open("results/p87j/saw_summary.json", "w"), indent=1)
