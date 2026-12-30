"""P87v: the P87n circuit with two bit-flip symmetries removed and single precision: 2^(N-2) floats, one eighth of the memory of p87n/qsim.py.
Every term of eq7_terms acts on an even number of odd sites and an even number of even sites with Y and Z only, so flipping all odd sites, or all even sites,
commutes with every rotation, and |+>^N is unchanged by both. We keep the amplitudes with sites N-1 and N-2 at 0.
python qsym.py check | python qsym.py run N OUTDIR NSHOT"""
import sys, os, json, time, math
import numpy as np
from numba import njit, prange
sys.path.insert(0, os.environ.get("P87N", "."))
from qsim import groups, prep_group, evolve

THETA = -0.002
OPT = {10: 13, 12: 10, 14: 19, 27: 37, 28: 50, 29: 62, 30: 59, 31: 67, 32: 64, 33: 64, 34: 65, 35: 73, 36: 82, 37: 86}


W = 256


@njit(parallel=True, fastmath=True)
def apply_sym(psi, holes, xm, lo, hi, sgn, cosv, sinv, nfree, nchunk):
    """W blocks at a time, so that the rotations run on vectors"""
    nloc = len(xm); nt, half = lo.shape; nb = np.int64(1) << nfree; w = min(W, nb); nv = nb // w; per = max(nv // nchunk, 1)
    c32 = cosv.astype(np.float32); s32 = sinv.astype(np.float32); g32 = sgn.astype(np.float32)
    for ch in prange((nv + per - 1) // per):
        v = np.empty((nloc, w), dtype=np.float32); x = np.empty(w, dtype=np.int64)
        for q in range(ch * per, min((ch + 1) * per, nv)):
            for i in range(w):
                x[i] = q * w + i
            for h in holes:  # insert a zero bit at every fixed position, ascending
                low = (np.int64(1) << h) - 1
                for i in range(w):
                    x[i] = ((x[i] >> h) << (h + 1)) | (x[i] & low)
            for l in range(nloc):
                z = xm[l]; vl = v[l]
                for i in range(w):
                    vl[i] = psi[x[i] ^ z]
            for t in range(nt):
                c = c32[t]
                for m in range(half):
                    z32 = s32[t] * g32[t, m]; A = v[lo[t, m]]; B = v[hi[t, m]]
                    for i in range(w):
                        a = A[i]; b = B[i]; A[i] = c * a - z32 * b; B[i] = c * b + z32 * a
            for l in range(nloc):
                z = xm[l]; vl = v[l]
                for i in range(w):
                    psi[x[i] ^ z] = vl[i]


def evolve_sym(N, theta, log=False):
    cls = [sum(1 << q for q in range(N) if q % 2 == p) for p in (0, 1)]; top = [max(q for q in range(N) if q % 2 == p) for p in (0, 1)]
    psi = np.empty(1 << (N - 2), dtype=np.float32); fill(psi, np.float32(2.0 ** (-N / 2.0))); t0 = time.time(); G = groups(N)
    for gi, (sup, terms) in enumerate(G):
        offs, lo, hi, sgn, cosv, sinv = prep_group(sup, terms, theta); fixed = []; xm = offs.copy()
        for p in (0, 1):
            if top[p] in sup:
                xm = np.where(xm >> top[p] & 1, xm ^ cls[p], xm); fixed.append(max(q for q in range(N) if q % 2 == p and q not in sup))
            else:
                fixed.append(top[p])
        # flipping one class never changes the other class's bits, so each correction acts on its own sites only
        holes = np.array(sorted(set(sup) | set(fixed)), dtype=np.int64); assert len(holes) == len(sup) + 2
        apply_sym(psi, holes, xm.astype(np.int64), lo, hi, sgn, cosv, sinv, N - len(holes), 4096)
        if log and gi % 100 == 0:
            print(N, "group", gi, "of", len(G), round(time.time() - t0), "s", flush=True)
    return psi


@njit(parallel=True)
def fill(a, v):
    for i in prange(len(a)):
        a[i] = v


@njit
def energy(x, N):
    e = 0
    for k in range(1, N):
        w = (x ^ (x >> k)) & ((np.int64(1) << (N - k)) - 1)
        w = w - ((w >> 1) & 0x5555555555555555); w = (w & 0x3333333333333333) + ((w >> 2) & 0x3333333333333333); w = (w + (w >> 4)) & 0x0F0F0F0F0F0F0F0F
        c = N - k - 2 * (((w * 0x0101010101010101) >> 56) & 0xFF); e += c * c
    return e


@njit(parallel=True)
def stats(psi, N, eopt, nch):
    """per chunk: norm, p, count, sum pE, sum pE^2, sum E, sum E^2 over the kept quarter of the states"""
    a = np.zeros((nch, 7)); sz = len(psi) // nch
    for c in prange(nch):
        z = np.zeros(7)
        for x in range(c * sz, (c + 1) * sz):
            e = energy(np.int64(x), N); p = float(psi[x]) ** 2
            z[0] += p; z[3] += p * e; z[4] += p * e * e; z[5] += e; z[6] += float(e) * e
            if e == eopt:
                z[1] += p; z[2] += 1
        a[c] = z
    return a


@njit(parallel=True)
def draw(psi, start, u, off, out, nch):
    sz = len(psi) // nch
    for c in prange(nch):
        j = off[c]; cum = 0.0; x = c * sz
        while j < off[c + 1] and x < (c + 1) * sz:
            cum += float(psi[x]) ** 2
            while j < off[c + 1] and u[j] <= cum:
                out[j] = x; j += 1
            x += 1
        while j < off[c + 1]:
            out[j] = (c + 1) * sz - 1; j += 1


def sample(psi, w, n, N, seed):
    g = np.random.default_rng(seed); nch = len(w); k = g.multinomial(n, w / w.sum()); off = np.concatenate([[0], np.cumsum(k)]); u = np.empty(n)
    for c in range(nch):
        u[off[c]:off[c + 1]] = np.sort(g.random(k[c])) * w[c]
    out = np.empty(n, dtype=np.int64); draw(psi, 0, u, off, out, nch)
    for p in (0, 1):  # put each shot back on a random member of its symmetry class
        out ^= g.integers(0, 2, n) * sum(1 << q for q in range(N) if q % 2 == p)
    return out[g.permutation(n)]


def run(N, out, nshot):
    t0 = time.time(); psi = evolve_sym(N, THETA, True); t1 = time.time(); nch = 1 << min(12, N - 4); a = stats(psi, N, OPT.get(N, -1), nch); s = a.sum(0); M = 2.0 ** (N - 2)
    mu, sd = s[5] / M, math.sqrt(s[6] / M - (s[5] / M) ** 2); pu = s[2] / M
    r = dict(N=N, theta=THETA, norm=4 * s[0], n_opt=int(4 * s[2]), p_q=s[1] / s[0], p_u=pu, ratio=s[1] / s[0] / pu if pu else None, gain=(mu - s[3] / s[0]) / sd, evolve_s=round(t1 - t0), total_s=0)
    if nshot:
        np.save(os.path.join(out, f"shots_{N}.npy"), sample(psi, a[:, 0], nshot, N, 20270053 + N))
    r["total_s"] = round(time.time() - t0); json.dump(r, open(os.path.join(out, f"q_{N}.json"), "w")); print(json.dumps(r), flush=True)
    return r


def check():
    for N in (10, 11, 12, 13, 14):  # each parity class needs more than four sites
        full = evolve(N, -0.01); red = evolve_sym(N, -0.01); d = float(np.abs(full[: 1 << (N - 2)] - red).max()); o = sum(1 << q for q in range(1, N, 2)); x = np.arange(1 << N)
        print(N, "max difference", d, "symmetry error", float(np.abs(full - full[x ^ o]).max()), "peak", float(np.abs(full).max()), flush=True); assert d < 1e-6 and np.abs(full - full[x ^ o]).max() < 1e-12
    N = 12; n = 2_000_000; OPT[N] = 10; psi = evolve_sym(N, -0.01); full = evolve(N, -0.01) ** 2; a = stats(psi, N, 10, 16); E = np.array([energy(np.int64(x), N) for x in range(1 << N)])
    D = np.array([sum(int((1 - 2 * ((x >> np.arange(N - k)) & 1)) @ (1 - 2 * ((x >> np.arange(k, N)) & 1))) ** 2 for k in range(1, N)) for x in range(0, 1 << N, 37)]); assert (D == E[::37]).all()
    got, want = 4 * a.sum(0), np.array([full.sum(), full[E == 10].sum(), (E == 10).sum(), (full * E).sum(), (full * E * E).sum(), E.sum(), (E.astype(float) ** 2).sum()])
    print("stats", got, want, flush=True); assert (np.abs(got / want - 1) < 1e-4).all()
    o = sample(psi, a[:, 0], n, N, 1); k = np.bincount(o, minlength=1 << N); chi = ((k - n * full) ** 2 / (n * full)).sum() / ((1 << N) - 1); c = np.corrcoef(o[:-1], o[1:])[0, 1]
    print("shots: chi2 per state", chi, "order correlation", c); assert 0.85 < chi < 1.15 and abs(c) < 0.005
    os.makedirs("/tmp/chk", exist_ok=True); run(N, "/tmp/chk", 5000); assert len(np.load("/tmp/chk/shots_12.npy")) == 5000


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        run(int(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
