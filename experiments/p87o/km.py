"""Kaplan-Meier utilities shared by the P87o analyses (numpy only)."""
import numpy as np
INF = float("inf")

def km_curve(t, event):
    t = np.asarray(t, float); e = np.asarray(event, bool)
    o = np.argsort(t, kind="stable"); t = t[o]; e = e[o]; n = len(t)
    surv = 1.0; xs = []; ss = []; i = 0
    while i < n:
        j = i
        d = 0
        while j < n and t[j] == t[i]:
            d += e[j]; j += 1
        atrisk = n - i
        if d: surv *= 1 - d / atrisk; xs.append(t[i]); ss.append(surv)
        i = j
    return np.array(xs), np.array(ss)

def km_quantile(t, event, q=0.5):
    xs, ss = km_curve(t, event)
    k = np.where(ss <= 1 - q)[0]
    return float(xs[k[0]]) if len(k) else INF

def rmst(t, event, tau):
    """restricted mean time to solution up to tau (area under the KM curve)"""
    xs, ss = km_curve(t, event)
    pts = np.concatenate([[0.0], xs[xs < tau], [tau]]); sv = np.concatenate([[1.0], ss[xs < tau]])
    return float(np.sum(sv * np.diff(pts)))

def success_by(t, event, B):
    t = np.asarray(t, float); e = np.asarray(event, bool)
    xs, ss = km_curve(t, e)
    k = np.where(xs <= B)[0]
    return float(1 - ss[k[-1]]) if len(k) else 0.0

def boot_ratio(a, b, stat, B=2000, seed=7):
    """a, b: (t, event) arrays; returns point, lo, hi of stat(a)/stat(b)"""
    rng = np.random.default_rng(seed)
    ta, ea = a; tb, eb = b; na, nb = len(ta), len(tb)
    pt = stat(ta, ea) / stat(tb, eb); bs = []
    for _ in range(B):
        ia = rng.integers(0, na, na); ib = rng.integers(0, nb, nb)
        x = stat(ta[ia], ea[ia]); y = stat(tb[ib], eb[ib])
        bs.append(x / y if (np.isfinite(x) and np.isfinite(y) and y > 0) else np.nan)
    bs = np.array(bs); ok = np.isfinite(bs)
    if ok.sum() < B * 0.9: return pt, None, None, float(ok.mean())
    return pt, float(np.quantile(bs[ok], 0.025)), float(np.quantile(bs[ok], 0.975)), float(ok.mean())

def boot_stat(a, stat, B=2000, seed=7):
    rng = np.random.default_rng(seed); t, e = a; n = len(t); bs = []
    for _ in range(B):
        i = rng.integers(0, n, n); v = stat(t[i], e[i]); bs.append(v)
    bs = np.array(bs); ok = np.isfinite(bs)
    return stat(t, e), (float(np.quantile(bs[ok], 0.025)) if ok.sum() > B * .9 else None), (float(np.quantile(bs[ok], 0.975)) if ok.sum() > B * .9 else None)
