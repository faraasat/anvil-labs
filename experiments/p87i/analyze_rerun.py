"""P87i (iii) and (iv) analysis: reproduction check, secondary-counter medians, second-master-seed medians, charged ratios with bootstrap intervals."""
import json, os, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CAP = 2_000_000_000
raw = json.load(open(os.path.expanduser("~/research-store/p87/p87i/rerun_raw.json")))
g = json.load(open(os.path.expanduser("~/research-store/p87/p87g/raw.json")))
old = {(u["N"], u["arm"], r["run"]): r["tts"] for u in g for r in u["runs"]}
runs = {}
for u in raw:
    for r in u["runs"]: runs.setdefault((u["master"], u["N"], u["arm"]), []).append(r)
def km(t, c, extra=0.0):
    o = np.argsort(t, kind="stable"); t = np.asarray(t, float)[o]; c = np.asarray(c)[o]; at = len(t); S = 1.0
    for i in range(len(t)):
        if not c[i]:
            S *= 1 - 1.0 / at
            if S <= 0.5: return float(t[i]), False
        at -= 1
    return float(CAP + extra), True
def med(key, idx, field, charged):
    r = [runs[key][i] for i in idx]; cs = np.mean([x["c_seed"] for x in r]) if charged else 0
    return km([x[field] + (x["c_seed"] if charged else 0) for x in r], [x["status"] == 2 for x in r], cs)
rng = np.random.default_rng(20261219); out = {}; q = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
mism = sum(1 for (m, N, a), rs in runs.items() if m == 20261218 for r in rs if old[(N, a, r["run"])] != r["tts1"])
n18 = sum(len(rs) for (m, N, a), rs in runs.items() if m == 20261218)
print("reproduction: %d runs compared, %d mismatches" % (n18, mism)); out["reproduction"] = {"compared": n18, "mismatches": mism}
for (m, N) in sorted({(m, N) for (m, N, a) in runs}, key=lambda x: (x[0], x[1])):
    kR, kP = (m, N, "R"), (m, N, "C-SA-DIV")
    if len(runs.get(kR, [])) < 100 or len(runs.get(kP, [])) < 100: print("incomplete", m, N); continue
    n = 100
    for field, tag in (("tts1", "primary"), ("tts2", "secondary")):
        if m == 20261219 and field == "tts2": continue
        for charged in (False, True):
            r0 = med(kR, range(n), field, False); p0 = med(kP, range(n), field, charged)
            bR = np.array([med(kR, rng.integers(0, n, n), field, False)[0] for _ in range(2000)])
            bP = np.array([med(kP, rng.integers(0, n, n), field, charged)[0] for _ in range(2000)])
            key = f"{m}|{N}|{tag}|{'charged' if charged else 'uncharged'}"
            out[key] = {"R_median": r0[0], "R_censored": r0[1], "pool_median": p0[0], "pool_censored": p0[1], "ratio": p0[0] / r0[0], "ratio_interval": q(bP / bR), "R_interval": q(bR), "pool_interval": q(bP)}
            print(key, "R %.3g pool %.3g ratio %.2f %s" % (r0[0], p0[0], p0[0] / r0[0], np.round(q(bP / bR), 2)))
json.dump(out, open(os.path.join(ROOT, "results", "p87i", "rerun_summary.json"), "w"), indent=1)

# Pooled over the two master seeds (post hoc, N = 42 and 44, primary counter): 200 runs per arm
pooled = {}
for N in (42, 44):
    R = runs[(20261218, N, "R")] + runs[(20261219, N, "R")]; P = runs[(20261218, N, "C-SA-DIV")] + runs[(20261219, N, "C-SA-DIV")]
    def pm(rs, idx, charged):
        r = [rs[i] for i in idx]; cs = np.mean([x["c_seed"] for x in r]) if charged else 0
        return km([x["tts1"] + (x["c_seed"] if charged else 0) for x in r], [x["status"] == 2 for x in r], cs)
    n = len(R)
    for charged in (False, True):
        r0 = pm(R, range(n), False); p0 = pm(P, range(n), charged)
        bR = np.array([pm(R, rng.integers(0, n, n), False)[0] for _ in range(2000)]); bP = np.array([pm(P, rng.integers(0, n, n), charged)[0] for _ in range(2000)])
        key = f"pooled|{N}|{'charged' if charged else 'uncharged'}"
        pooled[key] = {"n_per_arm": n, "R_median": r0[0], "pool_median": p0[0], "ratio": p0[0] / r0[0], "ratio_interval": q(bP / bR)}
        print(key, "R %.3g pool %.3g ratio %.2f %s" % (r0[0], p0[0], p0[0] / r0[0], np.round(q(bP / bR), 2)))
    for nm, rs in (("R", R), ("pool", P)):
        for m in (20261218, 20261219):
            x = [r for r in rs if (r in runs[(m, N, "R" if nm == "R" else "C-SA-DIV")])]
            pooled[f"share_under_5e8|{N}|{nm}|{m}"] = float(np.mean([r["tts1"] < 5e8 for r in x]))
out.update(pooled); json.dump(out, open(os.path.join(ROOT, "results", "p87i", "rerun_summary.json"), "w"), indent=1)
print({k: round(v, 2) for k, v in pooled.items() if k.startswith("share")})
