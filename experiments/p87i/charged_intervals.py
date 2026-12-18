"""P87i (i): bootstrap intervals for charged totals from existing P87g runs. Registered in docs/phases/p87i-intervals-ceiling-robustness.md."""
import json, os, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STORE = os.path.join(os.path.expanduser("~/research-store"), "p87", "p87g", "raw.json")
CAP = 2_000_000_000
d = json.load(open(STORE)); runs = {}
for u in d:
    for r in u["runs"]: runs.setdefault((u["arm"], u["N"]), []).append((r["tts"], r["tts"] >= CAP, r["c_seed"]))
def km(t, c, cap_extra):
    o = np.argsort(t, kind="stable"); t = np.asarray(t)[o]; c = np.asarray(c)[o]; at = len(t); S = 1.0
    for i in range(len(t)):
        if not c[i]:
            S *= 1 - 1.0 / at
            if S <= 0.5: return float(t[i]), False
        at -= 1
    return float(CAP + cap_extra), True
def med(a, N, idx, charged):
    r = runs[(a, N)]; r = [r[i] for i in idx]
    return km([x[0] + (x[2] if charged else 0) for x in r], [x[1] for x in r], np.mean([x[2] for x in r]) if charged else 0)
rng = np.random.default_rng(20261219); out = {}
for N in (40, 42, 44, 46):
    n = len(runs[("R", N)]); idx0 = np.arange(n)
    mR = med("R", N, idx0, False); mP = med("C-SA-DIV", N, idx0, True); mP0 = med("C-SA-DIV", N, idx0, False)
    bR = np.array([med("R", N, rng.integers(0, n, n), False)[0] for _ in range(2000)])
    bP = np.array([med("C-SA-DIV", N, rng.integers(0, n, n), True)[0] for _ in range(2000)])
    rr = bP / bR; q = lambda x: [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]
    out[N] = {"R_median": mR[0], "R_interval": q(bR), "pool_uncharged_median": mP0[0], "pool_charged_median": mP[0], "pool_charged_interval": q(bP),
              "ratio_charged": mP[0] / mR[0], "ratio_interval": q(rr)}
    print(N, "R %.3g %s | pool+cost %.3g %s | ratio %.2f %s" % (mR[0], np.round(q(bR), -5), mP[0], np.round(q(bP), -5), mP[0] / mR[0], np.round(q(rr), 2)))
json.dump(out, open(os.path.join(ROOT, "results", "p87i", "charged_intervals.json"), "w"), indent=1)
