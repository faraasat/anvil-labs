"""Post hoc: program-search seeder c58 against the restarted random start (separate studies). Args: heldout_rows.csv p87r_runs.csv out.json"""
import csv, json, math, random, sys
INF = float("inf")
def km(obs):
    obs = sorted(obs); n = len(obs); s = 1.0; i = 0
    while i < n:
        t = obs[i][0]; d = c = 0
        while i < n and obs[i][0] == t: d += obs[i][1]; c += 1 - obs[i][1]; i += 1
        if d: s *= 1 - d / (n - (i - d - c))
        if s <= .5: return t
    return INF
H, R = {}, {}
for r in csv.DictReader(open(sys.argv[1])):
    if r["arm"] in "FR":
        hit = r["status"] == "1"; sc = float(r["seed_cost"]) if r["arm"] == "F" else 0.
        H.setdefault((r["arm"], int(r["N"])), []).append((( float(r["tts1"]) if hit else 2e9) + sc, hit, sc))
for r in csv.DictReader(open(sys.argv[2])):
    R.setdefault(int(r["N"]), []).append((float(r["tts"]), r["status"] == "1"))
rnd = random.Random(5); TAU = 1e7
def blk(x):  # median charged cost if restarted every TAU search evaluations, blocks independent
    q = sum(1 for t, h, s in x if h and t - s <= TAU) / len(x); s = sum(z[2] for z in x) / len(x)
    return (TAU + s) * math.log(.5) / math.log(1 - q) if 0 < q < 1 else INF
def ci(f, a, b):
    v = sorted(f([rnd.choice(a) for _ in a]) if b is None else f([rnd.choice(a) for _ in a], [rnd.choice(b) for _ in b]) for _ in range(2000)); return v[50], v[1950]
out = {}
for N in (40, 42, 44):
    F = H[("F", N)]; P = H[("R", N)]
    f = lambda a, b: km([z[:2] for z in a]) / km(b); g = lambda a, b: blk(a) / blk(b)
    out[N] = dict(seed=F[0][2], n=[len(F), len(P), len(R[N])], F=km([z[:2] for z in F]), restarted=km(R[N]), ratio=f(F, R[N]), ratio_ci=ci(f, F, R[N]), restarted_F_over_restarted_R=g(F, P), rr_ci=ci(g, F, P))
json.dump(out, open(sys.argv[3], "w"), indent=1); print(json.dumps(out, indent=0))
