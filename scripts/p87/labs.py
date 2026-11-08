"""LABS merit-factor energy, incremental flips, optimum table (Packebusch and Mertens 2016, arXiv 1512.02475, Tables 1 and 2).
E(s) = sum_{k=1}^{N-1} C_k^2, C_k = sum_i s_i s_{i+k}; merit factor F = N^2 / (2E). Sequences s in {-1,+1}^N stored as int64 arrays."""
import numpy as np
from nb import njit

# Source: T. Packebusch and S. Mertens, J. Phys. A 49 165001 (2016), arXiv:1512.02475 (pdf fetched 2026-11-08, Table 1 / Table 2), E column.
OPT_E = {3: 1, 4: 2, 5: 2, 6: 7, 7: 3, 8: 8, 9: 12, 10: 13, 11: 5, 12: 10, 13: 6, 14: 19, 15: 15, 16: 24, 17: 32, 18: 25, 19: 29, 20: 26,
         21: 26, 22: 39, 23: 47, 24: 36, 25: 36, 26: 45, 27: 37, 28: 50, 29: 62, 30: 59, 31: 67, 32: 64, 33: 64, 34: 65, 35: 73, 36: 82, 37: 86}
# One optimal sequence per N in the paper's run-length encoding (runs alternate sign, first run = +1; 'a' = 10, 'b' = 11), same tables.
OPT_RLE = {20: "5113112321", 24: "2236111112121", 27: "34313131211211", 28: "34313131211212", 30: "551212111113231",
           32: "71112111133221221", 33: "742112111111122221", 34: "842112111111122221", 37: "844211211111122221"}


def rle_decode(code):
    s = []
    sign = 1
    for ch in code:
        r = int(ch, 36) if ch.isalnum() else 0
        s.extend([sign] * r)
        sign = -sign
    return np.array(s, dtype=np.int64)


@njit
def energy(s):
    n = len(s)
    e = 0
    for k in range(1, n):
        c = 0
        for i in range(n - k):
            c += s[i] * s[i + k]
        e += c * c
    return e


@njit
def fill_corr(s, C):
    n = len(s)
    for k in range(1, n):
        c = 0
        for i in range(n - k):
            c += s[i] * s[i + k]
        C[k] = c
    C[0] = 0


@njit
def energy_from_corr(C):
    e = 0
    for k in range(1, len(C)):
        e += C[k] * C[k]
    return e


@njit
def flip_energy(s, C, j):
    """energy of s with spin j flipped, O(N), s and C untouched"""
    n = len(s)
    sj2 = 2 * s[j]
    e = 0
    for k in range(1, n):
        d = 0
        if j + k < n:
            d += s[j + k]
        if j - k >= 0:
            d += s[j - k]
        c = C[k] - sj2 * d
        e += c * c
    return e


@njit
def apply_flip(s, C, j):
    n = len(s)
    sj2 = 2 * s[j]
    for k in range(1, n):
        d = 0
        if j + k < n:
            d += s[j + k]
        if j - k >= 0:
            d += s[j - k]
        C[k] -= sj2 * d
    s[j] = -s[j]


@njit
def all_energies(N):
    """E for all 2^N bitstrings (bit p of x: 0 -> s=+1, 1 -> s=-1), int32 array; used for Tier B."""
    M = 1 << N
    out = np.empty(M, dtype=np.int32)
    s = np.empty(N, dtype=np.int64)
    for x in range(M):
        for p in range(N):
            s[p] = 1 - 2 * ((x >> p) & 1)
        e = 0
        for k in range(1, N):
            c = 0
            for i in range(N - k):
                c += s[i] * s[i + k]
            e += c * c
        out[x] = e
    return out
