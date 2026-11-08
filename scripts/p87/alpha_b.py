"""Appendix B coefficient alpha_1(lambda) = -Gamma_1 / Gamma_2, Gamma_k = tr(O_k^dag O_k), computed on dense matrices for small N, plus the impulse-regime
total angle theta = -integral_0^1 alpha_1 d lambda in the convention of dcqo.evolve (psi = exp(-i theta B) |+>^N, B = Eq. 7 operator with h = -1).
Also checks B == -i O_1 (sign and normalisation of the transcription). Usage: python3 -I scripts/p87/alpha_b.py [Nmax] -> JSON on stdout."""
import os
import sys
import json
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dcqo


def build(N):
    M = 1 << N
    x = np.arange(M)
    Hf = np.diag(dcqo.eq2_hf_diag(N).astype(float))
    Hi = np.zeros((M, M))
    for p in range(N):
        Hi += -1.0 * np.eye(M)[x ^ (1 << p)]  # h^x = -1, sigma^x flips bit p
    return Hi, Hf


def alphas(N, lams):
    Hi, Hf = build(N)
    O0 = Hf - Hi
    out = []
    for lam in lams:
        Had = (1 - lam) * Hi + lam * Hf
        O1 = Had @ O0 - O0 @ Had
        O2 = Had @ O1 - O1 @ Had
        g1 = np.trace(O1.conj().T @ O1).real
        g2 = np.trace(O2.conj().T @ O2).real
        out.append(-g1 / g2)
    return np.array(out), Hi, Hf


def main(Nmax=10):
    res = {}
    for N in range(6, Nmax + 1, 2):
        lams = np.linspace(0, 1, 41)
        a, Hi, Hf = alphas(N, lams)
        theta = float(-np.trapezoid(a, lams))
        O1 = Hi @ Hf - Hf @ Hi
        msg = {}
        if N <= 8:
            B = dcqo.dense_B(N)
            same = float(np.abs(-1j * O1 - B).max())
            flip = float(np.abs(-1j * O1 + B).max())
            msg = {"max|-iO1 - B|": same, "max|-iO1 + B|": flip}
        res[N] = {"alpha1_at_lambda": {str(round(l, 3)): float(v) for l, v in zip(lams[::10], a[::10])}, "theta_int_minus_integral_alpha1": theta,
                  "alpha1_min": float(a.min()), "alpha1_max": float(a.max()), **msg}
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)
