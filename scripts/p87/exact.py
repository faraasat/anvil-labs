"""Exact LABS solvers: own branch and bound (outer-in assignment, parity-aware per-k lower bound, s_0 = +1 by flip symmetry) and a vectorised
brute force (independent code path, numpy). bnb(N, bound) returns the minimum energy if it is <= bound, else bound + 1 (sentinel)."""
import numpy as np
from nb import njit


@njit
def bnb(N, bound):
    order = np.empty(N, dtype=np.int64)
    lo = 0
    hi = N - 1
    for d in range(N):
        if d % 2 == 0:
            order[d] = lo
            lo += 1
        else:
            order[d] = hi
            hi -= 1
    s = np.zeros(N, dtype=np.int64)
    c = np.zeros(N, dtype=np.int64)
    u = np.zeros(N, dtype=np.int64)
    for k in range(1, N):
        u[k] = N - k
    best = bound + 1
    best_s = np.zeros(N, dtype=np.int64)
    tried = np.zeros(N + 1, dtype=np.int64)
    d = 0
    nodes = 0
    while d >= 0:
        nv = 1 if d == 0 else 2
        if tried[d] >= nv:
            tried[d] = 0
            d -= 1
            if d >= 0:
                p = order[d]
                for i in range(d):
                    q = order[i]
                    k = abs(p - q)
                    c[k] -= s[p] * s[q]
                    u[k] += 1
                s[p] = 0
            continue
        val = 1 if tried[d] == 0 else -1
        tried[d] += 1
        p = order[d]
        s[p] = val
        for i in range(d):
            q = order[i]
            k = abs(p - q)
            c[k] += val * s[q]
            u[k] -= 1
        nodes += 1
        lb = 0
        for k in range(1, N):
            a = abs(c[k]) - u[k]
            par = (N - k) & 1
            if a < par:
                a = par
            lb += a * a
        if d == N - 1:
            if lb < best:
                best = lb
                for q in range(N):
                    best_s[q] = s[q]
            q0 = order[d]
            for i in range(d):
                q = order[i]
                k = abs(q0 - q)
                c[k] -= s[q0] * s[q]
                u[k] += 1
            s[q0] = 0
            continue
        if lb < best:
            d += 1
        else:
            for i in range(d):
                q = order[i]
                k = abs(p - q)
                c[k] -= val * s[q]
                u[k] += 1
            s[p] = 0
    return best, best_s, nodes


def brute_force_min(N):
    """exhaustive minimum over all 2^(N-1) sequences with s_0 = +1 (numpy, vectorised); N <= 22 practical"""
    M = 1 << (N - 1)
    x = np.arange(M, dtype=np.int64)
    s = np.empty((N, M), dtype=np.int8)
    s[0] = 1
    for p in range(1, N):
        s[p] = 1 - 2 * ((x >> (p - 1)) & 1)
    E = np.zeros(M, dtype=np.int64)
    for k in range(1, N):
        C = np.zeros(M, dtype=np.int16)
        for i in range(N - k):
            C += (s[i] * s[i + k]).astype(np.int16)
        E += C.astype(np.int64) ** 2
    return int(E.min()), int((E == E.min()).sum())
