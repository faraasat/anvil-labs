"""P87f as registered (docs/phases/p87f-matched-controls-landscape.md). Raw arrays go to $RESEARCH_STORE/p87/p87f, summary to results/p87f/summary.json."""
import os, sys, json, time
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "experiments", "p87b")); sys.path.insert(0, os.path.join(ROOT, "scripts", "p87"))
from common import labs_energy, eq7_terms
import seeds, labs
STORE = os.path.join(os.environ.get("RESEARCH_STORE", os.path.expanduser("~/research-store")), "p87", "p87f"); os.makedirs(STORE, exist_ok=True)
TH = -0.002
def all_E(N):
    x = np.arange(1 << N); return labs_energy(((x[:, None] >> np.arange(N)) & 1)).astype(np.float64)

def ideal_R(N, E):  # exact exponential in the real-antisymmetric form (P87b Fig. 2b), sign -1
    n = 1 << N; x = np.arange(n); v = np.full(n, 1 / np.sqrt(n)); term = v.copy()
    def R(u):
        o = np.zeros(n)
        for p in range(N): y = x ^ (1 << p); o += (E[y] - E) * u[y]
        return o
    for k in range(1, 60):
        term = (TH * -1.0) * R(term) / k; v = v + term
        if np.abs(term).max() < 1e-14: break
    p = np.abs(v) ** 2; return p / p.sum()

def pauli_exp(N, signs=None):
    n = 1 << N; x = np.arange(n); T = eq7_terms(N)
    bit = [1.0 - 2.0 * ((x >> q) & 1) for q in range(N)]   # (-1)^bit
    ybit = [2.0 * ((x >> q) & 1) - 1.0 for q in range(N)]
    v = np.full(n, 1 / np.sqrt(n), dtype=complex); term = v.copy()
    s = np.ones(len(T)) if signs is None else signs
    for k in range(1, 40):
        out = np.zeros(n, dtype=complex)
        for (c, p, zs), sg in zip(T, s):
            w = 1j * ybit[p] * term[x ^ (1 << p)]
            for q in zs: w = w * bit[q]
            out += (sg * c) * w
        term = (-1j * TH) * out / k; v = v + term
        if np.abs(term).max() < 1e-13: break
    p = np.abs(v) ** 2; return p / p.sum()

def stats(prob, E, Eo, sd, mu):
    P1 = float(prob[E == Eo].sum()); mean = float((prob * E).sum())
    return {"P1": P1, "g": (mu - mean) / sd, "P100": 1 - (1 - P1) ** 100}

def part1():
    out = {}
    # validation: N=8 Pauli-term exponential vs R-form
    E8 = all_E(8); d = np.abs(pauli_exp(8) - ideal_R(8, E8)).max(); out["validation_N8_maxdiff"] = float(d); print("validation N=8 max diff", d, flush=True)
    for N in (16, 18, 20):
        t0 = time.time(); E = all_E(N); Eo = E.min(); mu, sd = E.mean(), E.std(); r = {"Eopt": float(Eo)}
        pu = np.full(1 << N, 1.0 / (1 << N)); r["uniform"] = stats(pu, E, Eo, sd, mu)
        r["ideal"] = stats(ideal_R(N, E), E, Eo, sd, mu)
        if N <= 18:
            rng = np.random.default_rng(N); T = eq7_terms(N); ctr = []
            for dr in range(3):
                ctr.append(stats(pauli_exp(N, rng.choice([-1.0, 1.0], len(T))), E, Eo, sd, mu)); print(N, "random-sign draw", dr, ctr[-1], round(time.time() - t0), flush=True)
            r["random_sign"] = {"draws": ctr, "P1_mean": float(np.mean([c["P1"] for c in ctr])), "P1_sd": float(np.std([c["P1"] for c in ctr], ddof=1)), "g_mean": float(np.mean([c["g"] for c in ctr]))}
            r["ideal_pauli_check"] = stats(pauli_exp(N), E, Eo, sd, mu)
        rng = np.random.SeedSequence([8788, N]).generate_state(1, dtype=np.uint64).copy()
        st, en = seeds.gen_states("sa", N, 20000, rng, b=40 * N, T0=2.0, T1=0.2)
        P1 = float((en == Eo).mean()); r["sa"] = {"P1": P1, "g": float((mu - en.mean()) / sd), "P100": 1 - (1 - P1) ** 100}
        g = np.random.default_rng(N + 1); hits = 0; gs = []
        for _ in range(200):
            B = g.integers(0, 2, (20000, N)); e = labs_energy(B); first = int(g.integers(20000)); mind = (B != B[first]).sum(1).astype(float); pick = [first]
            for _k in range(99):
                j = int(np.argmax(mind)); pick.append(j); mind = np.minimum(mind, (B != B[j]).sum(1))
            hits += bool((e[pick] == Eo).any()); gs.append((mu - e[pick].mean()) / sd)
        r["diversity_pool"] = {"P100": hits / 200, "g": float(np.mean(gs))}
        out[str(N)] = r; print(N, json.dumps(r)[:400], round(time.time() - t0), flush=True)
    return out

def part3():
    out = {}
    for N in (20, 24, 28, 32, 36):
        Eo = labs.OPT_E[N]; ns = 200000 if N >= 32 else 20000
        rng = np.random.SeedSequence([8789, N]).generate_state(1, dtype=np.uint64).copy()
        st, en = seeds.gen_states("sa", N, ns, rng, b=40 * N, T0=2.0, T1=0.2)
        opt = st[en == Eo]; r = {"n_samples": ns, "share_optimal": float((en == Eo).mean()), "n_optimal": int(len(opt))}
        if len(opt):
            u = np.unique(opt, axis=0); imgs = []
            a = (-1) ** np.arange(N)
            for s in u:
                for rev in (0, 1):
                    for comp in (0, 1):
                        for alt in (0, 1):
                            t = s[::-1] if rev else s; t = -t if comp else t; t = t * a if alt else t; imgs.append(t)
            imgs = np.unique(np.array(imgs), axis=0); non = st[en != Eo]
            dist = ((N - non @ imgs.T) // 2).min(1); gap = (en[en != Eo] - Eo)
            r.update(n_unique_optima=int(len(u)), n_images=int(len(imgs)), mean_dist=float(dist.mean()), median_dist=float(np.median(dist)), mean_gap=float(gap.mean()), corr_gap_dist=float(np.corrcoef(gap, dist)[0, 1]))
            np.savez_compressed(os.path.join(STORE, f"landscape_N{N}.npz"), dist=dist.astype(np.int16), gap=gap.astype(np.int32))
        out[str(N)] = r; print(N, r, flush=True)
    return out

if __name__ == "__main__":
    res = {"part3": part3()}
    json.dump(res, open(os.path.join(ROOT, "results", "p87f", "summary.json"), "w"), indent=1)
    res["part1"] = part1()
    json.dump(res, open(os.path.join(ROOT, "results", "p87f", "summary.json"), "w"), indent=1)
    print("DONE")
