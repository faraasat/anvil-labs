"""P87f part 2 (break-even cost ratio from the matched table) and the random-sequence distance baseline for part 3."""
import json, os, numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
d = json.load(open(os.path.join(ROOT, "results", "p87f", "summary.json")))
out = {"breakeven": {}, "random_distance_baseline": {}}
for N, r in d["part1"].items():
    if N == "validation_N8_maxdiff": continue
    N = int(N); pc = r["sa"]["P1"]; pq = r["ideal"]["P1"]; cc = 40 * N
    out["breakeven"][N] = {"P1_ideal": pq, "P1_sa": pc, "ratio_q_over_c": pq / pc, "cost_ratio_threshold": pq / pc, "rho_star_proposals": cc * pq / pc}
rng = np.random.default_rng(3)
for N in (20, 24, 28, 32, 36):
    s = rng.choice([-1, 1], (20000, N)); t = rng.choice([-1, 1], (8, N))  # 8 independent random images as a stand-in
    dist = ((N - s @ t.T) // 2).min(1); out["random_distance_baseline"][N] = {"mean": float(dist.mean()), "median": float(np.median(dist))}
json.dump(out, open(os.path.join(ROOT, "results", "p87f", "part2_baseline.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
