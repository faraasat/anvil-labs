"""DCQO l = 1 impulse-regime state preparation for LABS (own reconstruction of arXiv 2511.04553, Sec. III.1, Eq. 7), Tier B.

Transcription of Eq. 7 (html, verbatim structure, h^x_i = -1, spin index 1..N, sigma^y on position p, sigma^z elsewhere):
  -i O_1 = 4 sum_{i=1}^{N-2} sum_{k=1}^{floor((N-i)/2)} [h_i sy_i sz_{i+k} + h_{i+k} sy_{i+k} sz_i]
         + 8 sum_{i=1}^{N-3} sum_{t=1}^{floor((N-i-1)/2)} sum_{k=t+1}^{N-i-t} sum_{p in {i,i+t,i+k,i+k+t}} h_p sy_p prod_{q != p} sz_q.
Index fact (logged, not a loosening): the 2-body index i+k in the html is read as i+2k. Reason: (a) the html's own Eq. 2 for H_f has the same i+k
indexing with the same upper limit floor((N-i)/2), which is the LABS two-body term s_i s_{i+2k} (only even separations arise from C_k^2);
(b) the html's n_two(N) formula counts even separations only; (c) tests verify numerically that Eq. 2 with i+2k equals the LABS energy for N <= 12.
Evolution: psi = exp(-i theta B)|+>^N with B = the Eq. 7 operator (h = -1) and theta = integral of alpha_1 d lambda (impulse regime, H_ad dropped,
n_trot -> infinity). Because B = -i[H_i, H_f] with H_i = sum sigma^x (up to sign) and H_f diagonal, B = i R with R real antisymmetric,
(R psi)(x) = sum_p (E(x xor 2^p) - E(x)) psi(x xor 2^p); the state is real and exp(-i theta B) psi = exp(-theta R) psi. Hence one matvec costs N 2^N,
independent of the O(N^3) Pauli-term count (which is reported separately). Exact exponential by Taylor in sub-steps tau (tau * ||R||_2 <= 3)."""
import numpy as np
from nb import njit


def eq7_terms(N):
    """list of (coef, p, zs) with 0-based positions; coef includes h = -1; two-body index read as i + 2k (see module docstring)."""
    T = []
    for i in range(1, N - 1):
        for k in range(1, (N - i) // 2 + 1):
            j = i + 2 * k
            T.append((4 * -1, i - 1, (j - 1,)))
            T.append((4 * -1, j - 1, (i - 1,)))
    for i in range(1, N - 2):
        for t in range(1, (N - i - 1) // 2 + 1):
            for k in range(t + 1, N - i - t + 1):
                quart = [i, i + t, i + k, i + k + t]
                for p in quart:
                    T.append((8 * -1, p - 1, tuple(q - 1 for q in quart if q != p)))
    return T


def eq2_hf_diag(N):
    """H_f of html Eq. 2 (two-body index i+2k) as a diagonal over all 2^N states, for the LABS-energy cross-check (N small)."""
    x = np.arange(1 << N, dtype=np.int64)
    z = [1 - 2 * ((x >> p) & 1) for p in range(N)]
    H = np.zeros(1 << N, dtype=np.int64)
    for i in range(1, N - 1):
        for k in range(1, (N - i) // 2 + 1):
            H += 2 * z[i - 1] * z[i + 2 * k - 1]
    for i in range(1, N - 2):
        for t in range(1, (N - i - 1) // 2 + 1):
            for k in range(t + 1, N - i - t + 1):
                H += 4 * z[i - 1] * z[i + t - 1] * z[i + k - 1] * z[i + k + t - 1]
    return H


def n_terms(N):
    """number of Pauli terms in the literal Eq. 7 sums"""
    return len(eq7_terms(N))


def n_terms_formula(N):
    n2 = (N // 2) * (N // 2 - 1) if N % 2 == 0 else ((N - 1) // 2) ** 2
    n4 = N * (N // 2 - 1) * (2 * N - 5) // 12 if N % 2 == 0 else (N - 3) * (N - 1) * (2 * N - 1) // 24
    return 2 * n2 + 4 * n4


def dense_B(N):
    """dense matrix of the literal Eq. 7 operator (N <= 8), qubit p = bit p of the basis index"""
    sy = np.array([[0, -1j], [1j, 0]])
    sz = np.diag([1.0, -1.0])
    eye = np.eye(2)
    B = np.zeros((1 << N, 1 << N), dtype=complex)
    for coef, p, zs in eq7_terms(N):
        ops = [eye] * N
        ops[p] = sy
        for q in zs:
            ops[q] = sz
        m = np.array([[1.0]])
        for q in range(N - 1, -1, -1):  # bit N-1 is the most significant Kronecker factor
            m = np.kron(m, ops[q])
        B += coef * m
    return B


@njit
def apply_R(E, psi, out, N):
    M = psi.shape[0]
    for x in range(M):
        acc = 0.0
        ex = E[x]
        for p in range(N):
            y = x ^ (1 << p)
            acc += (E[y] - ex) * psi[y]
        out[x] = acc


def norm_R(E, N, iters=40):
    """power-iteration estimate of ||R||_2 (R antisymmetric, R^T R = -R^2)"""
    M = 1 << N
    v = np.random.default_rng(1).standard_normal(M)
    v /= np.linalg.norm(v)
    w = np.empty(M)
    z = np.empty(M)
    nrm = 1.0
    for _ in range(iters):
        apply_R(E, v, w, N)
        apply_R(E, w, z, N)
        z = -z
        nrm = np.linalg.norm(z)
        if nrm == 0:
            return 0.0
        v = z / nrm
    return float(np.sqrt(nrm)) * 1.05


def evolve(E, N, theta, rnorm=None, tol=1e-13, stats=None):
    """psi = exp(-theta R)|+>^N, exact (Taylor, sub-steps). Returns psi; stats dict gets matvec count and the largest last-term norm."""
    M = 1 << N
    psi = np.full(M, 1.0 / np.sqrt(M))
    if theta == 0:
        return psi
    if rnorm is None:
        rnorm = norm_R(E, N)
    nsub = max(1, int(np.ceil(abs(theta) * rnorm / 3.0)))
    tau = -theta / nsub
    term = np.empty(M)
    tmp = np.empty(M)
    mv = 0
    worst = 0.0
    for _ in range(nsub):
        term[:] = psi
        acc = psi.copy()
        n = 0
        while True:
            n += 1
            apply_R(E, term, tmp, N)
            mv += 1
            tmp *= tau / n
            term, tmp = tmp, term
            acc += term
            tn = float(np.abs(term).max())
            if tn < tol and n > 2:
                worst = max(worst, tn)
                break
            if n > 200:
                raise RuntimeError("Taylor did not converge")
        psi = acc
    if stats is not None:
        stats["matvecs"] = mv
        stats["nsub"] = nsub
        stats["rnorm"] = rnorm
        stats["trunc_last_term_inf"] = worst
    return psi


def sample_shots(psi, nshots, rng_np):
    p = psi * psi
    cs = np.cumsum(p)
    cs /= cs[-1]
    return np.minimum(np.searchsorted(cs, rng_np.random(nshots)), len(psi) - 1)


def bits_to_spins(x, N):
    return 1 - 2 * ((int(x) >> np.arange(N)) & 1)
