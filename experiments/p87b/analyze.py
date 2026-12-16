"""P87b analysis: hardware vs control vs noiseless vs uniform vs SA; noiseless scaling to N=20; figures. Writes results/p87b/summary.json and papers/P87-labs-seed-control/figures/*.png"""
import json, os, sys, itertools
from pathlib import Path
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from common import labs_energy, dcqo_circuit
from qiskit.quantum_info import Statevector
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; matplotlib.rcParams["svg.fonttype"]="none"
ROOT = Path(__file__).resolve().parents[2]; RES = ROOT / "results" / "p87b"; FIG = ROOT / "papers" / "P87-labs-seed-control" / "figures"; FIG.mkdir(exist_ok=True)
TH = -0.005

def all_E(N):
    x = np.arange(1 << N); bits = ((x[:, None] >> np.arange(N)) & 1)  # position q = bit q (little-endian index)
    return labs_energy(bits)

def noiseless_probs(N, th):
    E = all_E(N).astype(np.float64); n = 1 << N; x = np.arange(n)
    psi = np.full(n, 1 / np.sqrt(n))
    def R(v):
        out = np.zeros(n)
        for p in range(N):
            y = x ^ (1 << p); out += (E[y] - E) * v[y]
        return out
    # exp(-th*R) with sign fixed by validation against the circuit (see check below)
    v = psi.copy(); term = psi.copy()
    for k in range(1, 40):
        term = (th * SIGN) * R(term) / k; v = v + term
        if np.abs(term).max() < 1e-14: break
    return np.abs(v) ** 2 / (np.abs(v) ** 2).sum(), E

SIGN = 1.0
for s in (1.0, -1.0):
    SIGN = s
    p, _ = noiseless_probs(6, TH); q = np.abs(Statevector(dcqo_circuit(6, TH, measure=False)).data) ** 2
    print("sign", s, "maxdiff", np.abs(p - q).max(), "max p", p.max())
    if np.abs(p - q).max() < 0.1 * p.max() and s == -1.0: break
else:
    raise SystemExit("noiseless validation failed")
print("sign", SIGN, "validated vs circuit statevector, max diff", np.abs(p - q).max())

def stats(N, probs=None, counts=None):
    E = all_E(N); mu, sd, Eo = E.mean(), E.std(), E.min(); pU = (E == Eo).mean()
    if probs is not None: m = (probs * E).sum(); po = probs[E == Eo].sum(); se = None
    return mu, sd, Eo, pU

def dec(counts, N):
    """counts key char i = position i -> little-endian integer index"""
    p = np.zeros(1 << N)
    for k, v in counts.items(): p[sum(int(c) << i for i, c in enumerate(k))] += v
    return p

def sa_probs(N, reps=2000, seed=5):
    rng = np.random.default_rng(seed); E_all = all_E(N); Eo = E_all.min(); hit = 0; mean = 0
    for _ in range(reps):
        s = rng.integers(0, 2, N); e = labs_energy(s); T0, T1 = 2.0, 0.2; b = 40 * N
        for t in range(b):
            T = T0 * (T1 / T0) ** (t / (b - 1)); i = rng.integers(N); s[i] ^= 1; e2 = labs_energy(s)
            if e2 <= e or rng.random() < np.exp((e - e2) / T): e = e2
            else: s[i] ^= 1
        hit += e == Eo; mean += e
    return hit / reps, mean / reps

hw = json.load(open(RES / "hw_full.json")); circ = [c for j in hw["jobs"] for c in j["circuits"]]
out = dict(theta=TH, job_ids=[j["job_id"] for j in hw["jobs"]], per_N={})
for N in [5, 6, 7, 8]:
    E = all_E(N); mu, sd, Eo = E.mean(), E.std(), E.min(); pU = (E == Eo).mean()
    pn = np.abs(Statevector(dcqo_circuit(N, TH, measure=False)).data) ** 2  # ideal circuit incl. its Trotter error
    def arm(kind):
        cs = [c for c in circ if c["N"] == N and c["kind"] == kind]
        n = sum(sum(c["counts"].values()) for c in cs); p = sum(dec(c["counts"], N) for c in cs)
        e1 = (p * E).sum() / n; e2 = (p * E.astype(float) ** 2).sum() / n; var = e2 - e1 ** 2
        return dict(n=int(n), mean=float(e1), var=float(var), g=float((mu - e1) / sd), se_g=float(np.sqrt(var / n) / sd), r=float(p[E == Eo].sum() / n / pU), p=p / n)
    enc, ctl = arm("enc"), arm("ctl")
    # per-pattern control gains for spread
    pat = []
    for c in [c for c in circ if c["N"] == N and c["kind"] == "ctl"]:
        pp = dec(c["counts"], N); n = pp.sum(); pat.append(float((mu - (pp * E).sum() / n) / sd))
    z = (enc["g"] - ctl["g"]) / np.hypot(enc["se_g"], ctl["se_g"])
    gn = float((mu - (pn * E).sum()) / sd); rn = float(pn[E == Eo].sum() / pU)
    sa_hit, sa_mean = sa_probs(N)
    out["per_N"][N] = dict(CZ=[c["cz"] for c in circ if c["N"] == N and c["kind"] == "enc"][0], shots_enc=enc["n"], shots_ctl=ctl["n"],
        g_hw=enc["g"], se_hw=enc["se_g"], g_ctl=ctl["g"], se_ctl=ctl["se_g"], ctl_pattern_gains=pat, z_enc_vs_ctl=float(z),
        g_noiseless=gn, retained=enc["g"] / gn, r_hw=enc["r"], r_ctl=ctl["r"], r_noiseless=rn, popt_uniform=float(pU),
        popt_sa=sa_hit, r_sa=sa_hit / pU, sa_cost_proposals_per_sample=40 * N, sa_mean_gain=float((mu - sa_mean) / sd))
    print(N, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out["per_N"][N].items() if k != "ctl_pattern_gains"})
# noiseless scaling (exploratory), fixed theta and best of registered grid
sc = {}
for N in range(5, 21):
    E = all_E(N); mu, sd, Eo = E.mean(), E.std(), E.min(); pU = (E == Eo).mean(); row = {}
    for th in [-0.0005, -0.001, -0.002, -0.005, -0.01]:
        p, _ = noiseless_probs(N, th); row[th] = (float((mu - (p * E).sum()) / sd), float(p[E == Eo].sum() / pU))
    sc[N] = row; print("noiseless", N, {t: (round(a, 3), round(b, 3)) for t, (a, b) in row.items()}, flush=True)
out["noiseless_scaling"] = {str(N): {str(t): v for t, v in r.items()} for N, r in sc.items()}
(RES / "summary.json").write_text(json.dumps(out, indent=1))
# figures
Ns = [5, 6, 7, 8]; pn = out["per_N"]
fig, ax = plt.subplots(1, 2, figsize=(8, 3.2))
w = 0.25; x = np.arange(4)
ax[0].bar(x - w, [pn[n]["g_noiseless"] for n in Ns], w, label="noiseless", color="#888")
ax[0].bar(x, [pn[n]["g_hw"] for n in Ns], w, yerr=[1.96 * pn[n]["se_hw"] for n in Ns], label="Garnet, encoded", color="#1f77b4")
ax[0].bar(x + w, [pn[n]["g_ctl"] for n in Ns], w, yerr=[1.96 * pn[n]["se_ctl"] for n in Ns], label="Garnet, scrambled control", color="#ff7f0e")
ax[0].set_xticks(x); ax[0].set_xticklabels([f"N={n}\n{pn[n]['CZ']} CZ" for n in Ns]); ax[0].set_ylabel("mean-energy gain over uniform (sd units)"); ax[0].set_ylim(-0.08, 0.7); ax[0].legend(fontsize=7, loc="upper right"); ax[0].axhline(0, c="k", lw=.5)
ax[1].plot(list(map(int, sc)), [sc[n][-0.002][0] for n in sc], "o-", label="mean gain (sd units)")
ax[1].plot(list(map(int, sc)), [sc[n][-0.002][1] for n in sc], "s--", label="optimum enrichment r")
ax[1].set_xlabel("N"); ax[1].set_title("noiseless exact, theta = -0.002", fontsize=9); ax[1].legend(fontsize=7)
plt.tight_layout(); plt.savefig(FIG / "fig_quantum_arm.png", dpi=200); plt.savefig(FIG / "fig_quantum_arm.svg")
