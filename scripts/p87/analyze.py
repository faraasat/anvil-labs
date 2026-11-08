"""Fit and two-stage bootstrap as registered (prereg section 4): per-replicate median over 100 seeds, quantile across replicates,
unweighted OLS of log Q_p on N, kappa = exp(beta), R^2. raw[N] = array (R, S) of TTS (censored values at the cap)."""
import numpy as np


def rep_medians(a):
    return np.median(np.asarray(a, dtype=float), axis=1)


def quantiles(raw, Ns, p):
    return np.array([np.quantile(rep_medians(raw[n]), p) for n in Ns])


def ols(Ns, y):
    x = np.asarray(Ns, dtype=float)
    X = np.vstack([np.ones_like(x), x]).T
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    ss_tot = ((y - y.mean()) ** 2).sum()
    r2 = 1.0 - (res ** 2).sum() / ss_tot if ss_tot > 0 else float("nan")
    return float(beta[0]), float(beta[1]), float(r2)


def fit(raw, Ns, p=0.5):
    q = quantiles(raw, Ns, p)
    a, b, r2 = ols(Ns, np.log(q))
    return {"alpha": a, "beta": b, "kappa": float(np.exp(b)), "r2": r2, "Q": q.tolist()}


def boot_Q(raw, Ns, ps, B, rng):
    """returns Qs[p] = array (B, len(Ns)) of bootstrap quantiles (stage 1: replicates, stage 2: seeds)"""
    out = {p: np.empty((B, len(Ns))) for p in ps}
    for j, n in enumerate(Ns):
        a = np.asarray(raw[n], dtype=float)
        R, S = a.shape
        for b0 in range(0, B, 500):
            m = min(500, B - b0)
            ri = rng.integers(0, R, size=(m, R))
            si = rng.integers(0, S, size=(m, R, S))
            samp = a[ri[:, :, None], si]
            med = np.median(samp, axis=2)
            for p in ps:
                out[p][b0:b0 + m, j] = np.quantile(med, p, axis=1)
    return out


def boot_kappa(raw, Ns, p, B, rng):
    Q = boot_Q(raw, Ns, [p], B, rng)[p]
    x = np.asarray(Ns, dtype=float)
    xc = x - x.mean()
    beta = (np.log(Q) * xc).sum(axis=1) / (xc ** 2).sum()
    return np.exp(beta)


def ci(v, lo=2.5, hi=97.5):
    return [float(np.percentile(v, lo)), float(np.percentile(v, hi))]


def pooled_log_ratio(rawA, rawB, Ns):
    """mean over N of log(Q0.50(A) / Q0.50(B)) (G-NEG(c)): A = worst-seed arm, B = R"""
    return float(np.mean([np.log(np.median(rep_medians(rawA[n])) / np.median(rep_medians(rawB[n]))) for n in Ns]))


def boot_pooled_log_ratio(rawA, rawB, Ns, B, rng):
    QA = boot_Q(rawA, Ns, [0.5], B, rng)[0.5]
    QB = boot_Q(rawB, Ns, [0.5], B, rng)[0.5]
    return np.log(QA / QB).mean(axis=1)


def crossover(rawA, rawB, Ns, B, rng, pA=0.95, pB=0.05):
    """paper's procedure: Q_pA fit of A meets Q_pB fit of B; returns (median N_x, interval, undefined share)"""
    QA = boot_Q(rawA, Ns, [pA], B, rng)[pA]
    QB = boot_Q(rawB, Ns, [pB], B, rng)[pB]
    x = np.asarray(Ns, dtype=float)
    xc = x - x.mean()
    out = []
    und = 0
    for i in range(B):
        ba = (np.log(QA[i]) * xc).sum() / (xc ** 2).sum()
        bb = (np.log(QB[i]) * xc).sum() / (xc ** 2).sum()
        aa = np.log(QA[i]).mean() - ba * x.mean()
        ab = np.log(QB[i]).mean() - bb * x.mean()
        if ba >= bb:
            und += 1
            continue
        out.append((ab - aa) / (ba - bb))
    if not out:
        return None, None, 1.0
    return float(np.median(out)), ci(out), und / B
