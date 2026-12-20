"""P87n: exact noiseless state vector of the QE-MTS l=1 circuit (|+>^N, one Lie-Trotter step of exp(-i theta B), term order of p87b/common.py eq7_terms).
Each term is Y_p times Z on others, so amplitudes stay real. Terms on the same qubit set are applied together. Usage:
  python qsim.py check N            # compare with qiskit statevector
  python qsim.py run N THETA OUT.json [SAMPLES.npy NSHOT]   # exact p_opt, energy moments, optional shots
"""
import sys, json, math, time
import numpy as np
from numba import njit, prange


def eq7_terms(N):
    T = []
    for i in range(1, N - 1):
        for k in range(1, (N - i) // 2 + 1):
            j = i + 2 * k
            T.append((-4, i - 1, (j - 1,)))
            T.append((-4, j - 1, (i - 1,)))
    for i in range(1, N - 2):
        for t in range(1, (N - i - 1) // 2 + 1):
            for k in range(t + 1, N - i - t + 1):
                quart = [i, i + t, i + k, i + k + t]
                for p in quart:
                    T.append((-8, p - 1, tuple(q - 1 for q in quart if q != p)))
    return T


def groups(N):
    """consecutive terms with the same qubit support -> list of (support sorted tuple, [(coef, p_local, zmask_local)])"""
    out = []; cur = None
    for c, p, zs in eq7_terms(N):
        sup = tuple(sorted((p,) + tuple(zs)))
        if cur is None or cur[0] != sup:
            cur = (sup, []); out.append(cur)
        loc = {q: j for j, q in enumerate(sup)}
        zm = 0
        for q in zs: zm |= 1 << loc[q]
        cur[1].append((c, loc[p], zm))
    return out


@njit(parallel=True, cache=True)
def apply_group(psi, N, sup, offs, lo, hi, sgn, cosv, sinv, nchunk):
    k = sup.shape[0]; nloc = 1 << k; nb = 1 << (N - k); nt = lo.shape[0]; half = lo.shape[1]
    per = max(nb // nchunk, 1); nch = (nb + per - 1) // per
    for ch in prange(nch):
        v = np.empty(nloc); base = np.empty(1, dtype=np.int64)
        for r in range(ch * per, min((ch + 1) * per, nb)):
            x = np.int64(r)
            for j in range(k):  # insert a zero bit at sup[j] (ascending order)
                low = x & ((np.int64(1) << sup[j]) - 1)
                x = ((x >> sup[j]) << (sup[j] + 1)) | low
            for l in range(nloc): v[l] = psi[x + offs[l]]
            for t in range(nt):
                c = cosv[t]; s = sinv[t]
                for m in range(half):
                    a = v[lo[t, m]]; b = v[hi[t, m]]; sg = sgn[t, m]
                    v[lo[t, m]] = c * a - s * sg * b
                    v[hi[t, m]] = c * b + s * sg * a
            for l in range(nloc): psi[x + offs[l]] = v[l]


def prep_group(sup, terms, theta):
    k = len(sup); nloc = 1 << k
    offs = np.zeros(nloc, dtype=np.int64)
    for l in range(nloc):
        for j in range(k):
            if (l >> j) & 1: offs[l] |= 1 << sup[j]
    nt = len(terms); half = nloc // 2
    lo = np.zeros((nt, half), dtype=np.int64); hi = np.zeros((nt, half), dtype=np.int64); sgn = np.zeros((nt, half))
    cosv = np.zeros(nt); sinv = np.zeros(nt)
    for t, (c, pl, zm) in enumerate(terms):
        pb = 1 << pl; m = 0
        for l in range(nloc):
            if l & pb: continue
            lo[t, m] = l; hi[t, m] = l | pb
            sgn[t, m] = -1.0 if bin(l & zm).count("1") % 2 else 1.0; m += 1
        cosv[t] = math.cos(c * theta); sinv[t] = math.sin(c * theta)
    return offs, lo, hi, sgn, cosv, sinv


def evolve(N, theta, log=False):
    psi = np.full(1 << N, 2.0 ** (-N / 2.0))
    t0 = time.time(); gs = groups(N)
    for gi, (sup, terms) in enumerate(gs):
        offs, lo, hi, sgn, cosv, sinv = prep_group(sup, terms, theta)
        apply_group(psi, N, np.array(sup, dtype=np.int64), offs, lo, hi, sgn, cosv, sinv, 4096)
        if log and gi % 200 == 0:
            print("group", gi, "of", len(gs), "%.0fs" % (time.time() - t0), flush=True)
    return psi


@njit(parallel=True, cache=True)
def stats(psi, N, eopt):
    """exact: sum psi^2 on E==eopt, count of optima, sum psi^2 E, sum psi^2 E^2, uniform sum E, sum E^2, norm"""
    nthreads = 64; sz = (1 << N) // nthreads
    acc = np.zeros((nthreads, 8))
    for th in prange(nthreads):
        for x in range(np.int64(th * sz), np.int64((th + 1) * sz)):
            e = 0
            for kk in range(1, N):
                w = (x ^ (x >> kk)) & ((1 << (N - kk)) - 1)
                pc = 0
                while w:
                    pc += 1; w &= w - 1
                ck = (N - kk) - 2 * pc
                e += ck * ck
            pr = psi[x] * psi[x]
            acc[th, 0] += pr; acc[th, 4] += e; acc[th, 5] += e * e; acc[th, 6] += pr
            acc[th, 2] += pr * e; acc[th, 3] += pr * e * e
            if e == eopt:
                acc[th, 0 + 0] += 0.0; acc[th, 1] += 1.0; acc[th, 7] += pr
    return acc.sum(0)


def sample(psi, nshot, seed):
    rng = np.random.default_rng(seed); u = np.sort(rng.random(nshot) * float((psi * psi).sum()))
    out = np.empty(nshot, dtype=np.int64); return _sweep(psi, u, out)


@njit(cache=True)
def _sweep(psi, u, out):
    cum = 0.0; j = 0; n = u.shape[0]
    for x in range(psi.shape[0]):
        cum += psi[x] * psi[x]
        while j < n and u[j] <= cum:
            out[j] = x; j += 1
        if j >= n: break
    while j < n:
        out[j] = psi.shape[0] - 1; j += 1
    return out


def main():
    if sys.argv[1] == "check":
        N = int(sys.argv[2]); sys.path.insert(0, "../p87b")
        from common import dcqo_circuit
        from qiskit.quantum_info import Statevector
        th = -0.005
        ref = Statevector(dcqo_circuit(N, th, measure=False)).data
        mine = evolve(N, th)
        # qiskit index bit q = qubit q; same convention
        print(N, "max |diff|", float(np.abs(ref - mine).max()), "imag max", float(np.abs(ref.imag).max()) if False else "")
        return
    N = int(sys.argv[2]); theta = float(sys.argv[3]); outp = sys.argv[4]
    from p87_runner_opt import OPT
    t0 = time.time(); psi = evolve(N, theta, log=True); t1 = time.time()
    s = stats(psi, N, OPT[N]); M = float(1 << N)
    p_q = float(s[7]); n_opt = int(round(s[1])); p_u = n_opt / M
    mu_u = s[4] / M; sd_u = math.sqrt(s[5] / M - mu_u ** 2); mu_q = s[2] / s[6]
    res = dict(N=N, theta=theta, norm=float(s[6]), n_opt=n_opt, p_q=p_q, p_u=p_u, r=p_q / p_u, mean_u=mu_u, sd_u=sd_u, mean_q=mu_q, gain=(mu_u - mu_q) / sd_u,
               evolve_s=round(t1 - t0), stats_s=round(time.time() - t1))
    if len(sys.argv) > 5:
        sm = sample(psi, int(sys.argv[6]), 20270300 + N); np.save(sys.argv[5], sm)
    json.dump(res, open(outp, "w")); print(json.dumps(res))


if __name__ == "__main__":
    main()
