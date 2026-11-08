"""P87 unit tests, quick on the Mac (pure numpy, system python3; numba optional): python3 -I scripts/p87/test_labs.py [--long]
--long adds larger brute-force / B&B sizes (used as the first gate in the Kaggle kernel, where numba is available)."""
import os
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nb
from nb import make_state, rnd_float, rnd_int
import labs
import mts
import exact
import seeds
import dcqo
import analyze

LONG = "--long" in sys.argv
TESTS = []


def test(f):
    TESTS.append(f)
    return f


def np_energy(s):
    s = np.asarray(s)
    n = len(s)
    return int(sum(int((s[:n - k] * s[k:]).sum()) ** 2 for k in range(1, n)))


@test
def t_energy_and_flips():
    rng = np.random.default_rng(0)
    for n in (5, 9, 12):
        s = rng.choice([-1, 1], size=n).astype(np.int64)
        assert labs.energy(s) == np_energy(s)
        C = np.zeros(n, dtype=np.int64)
        labs.fill_corr(s, C)
        for j in range(n):
            t = s.copy()
            t[j] = -t[j]
            assert labs.flip_energy(s, C, j) == np_energy(t)
        j = int(rng.integers(n))
        labs.apply_flip(s, C, j)
        C2 = np.zeros(n, dtype=np.int64)
        labs.fill_corr(s, C2)
        assert (C == C2).all()


@test
def t_optimum_table_bruteforce():
    top = 22 if LONG else 16
    for n in range(3, top + 1):
        e, cnt = exact.brute_force_min(n)
        assert e == labs.OPT_E[n], (n, e, labs.OPT_E[n])


@test
def t_rle_sequences_attain_table():
    for n, code in labs.OPT_RLE.items():
        s = labs.rle_decode(code)
        assert len(s) == n, (n, len(s))
        assert np_energy(s) == labs.OPT_E[n], (n, np_energy(s))


@test
def t_bnb_matches_table():
    top = 26 if (LONG and nb.HAVE_NUMBA) else 12
    for n in range(4, top + 1):
        e, s, nodes = exact.bnb(n, labs.OPT_E[n])
        assert e == labs.OPT_E[n], (n, e)
        assert np_energy(s) == e
    # sentinel: a bound below the optimum finds nothing
    e, _, _ = exact.bnb(10, labs.OPT_E[10] - 1)
    assert e == labs.OPT_E[10]


@test
def t_rng_determinism_and_independence():
    a = make_state("dry", 20, "R", 0, 0, "mts")
    b = make_state("dry", 20, "R", 0, 0, "mts")
    c = make_state("dry", 20, "R", 0, 1, "mts")
    assert a[0] == b[0] and a[0] != c[0]
    xs = [rnd_float(a) for _ in range(2000)]
    ys = [rnd_float(b) for _ in range(2000)]
    assert xs == ys and 0.45 < np.mean(xs) < 0.55 and min(xs) >= 0 and max(xs) < 1
    k = [rnd_int(c, 7) for _ in range(3000)]
    assert set(k) == set(range(7))
    assert make_state("dev", 20, "R", 0, 0, "mts")[0] != a[0]


@test
def t_mts_reaches_optimum_and_deterministic():
    for n in (12, 14) if not LONG else (12, 14, 16, 18):
        pool_rng = make_state("dry", n, "R", 0, 0, "pool")
        pop = np.array([[1 if rnd_float(pool_rng) < 0.5 else -1 for _ in range(n)] for _ in range(100)], dtype=np.int64)
        res = []
        for run in range(3):
            r1 = mts.run_mts(pop, labs.OPT_E[n], 5_000_000, make_state("dry", n, "R", 0, run, "mts"), 0.9)
            r2 = mts.run_mts(pop, labs.OPT_E[n], 5_000_000, make_state("dry", n, "R", 0, run, "mts"), 0.9)
            assert (r1 == r2).all()
            assert r1[2] == 1 and r1[1] <= r1[0]
            res.append(int(r1[0]))
        assert len(set(res)) > 1


@test
def t_mts_cap_censoring_and_seed_optimum():
    n = 20
    pop = np.ones((100, n), dtype=np.int64)
    r = mts.run_mts(pop, labs.OPT_E[n], 500, make_state("dry", n, "R", 0, 0, "mts"), 0.9)
    assert r[2] == 2 and r[0] >= 500
    # planted optimum in the pool is hit by the initial evaluations (TTS = its index + 1)
    n = 20
    opt = labs.rle_decode(labs.OPT_RLE[20])
    pop = seeds.pool_copies(opt)
    r = mts.run_mts(pop, labs.OPT_E[20], 10, make_state("dry", n, "R", 0, 0, "mts"), 0.9)
    assert r[0] == 1 and r[2] == 1


@test
def t_seed_generators():
    n = 16
    rng = make_state("dry", n, "C-SA-40N", 0, 0, "sa")
    st, en = seeds.gen_states("sa", n, 2000, rng, b=40 * n, T0=2.0, T1=0.2)
    assert all(labs.energy(st[i]) == en[i] for i in range(0, 2000, 97))
    st_r, en_r = seeds.gen_states("rand", n, 2000, make_state("dry", n, "C-RAND", 0, 0, "rand"))
    assert en.mean() < en_r.mean()
    st_w, en_w = seeds.gen_states("tabu", n, 300, make_state("dry", n, "C-TABU", 0, 0, "tabu"))
    assert all(labs.energy(st_w[i]) == en_w[i] for i in range(0, 300, 31))
    assert en_w.mean() < en_r.mean()
    d = seeds.pool_div(st, en, 100)
    assert d.shape == (100, n)
    assert seeds.seed_cost("sa", 27, 100000, 40 * 27) == 100000 * (40 * 27 + 1)


@test
def t_dcqo_eq2_is_labs_and_term_counts():
    for n in (6, 9, 11):
        H = dcqo.eq2_hf_diag(n)
        E = labs.all_energies(n).astype(np.int64)
        assert (H - E == (H - E)[0]).all(), n  # equal up to the constant N(N-1)... offset
    for n in (6, 7, 20, 26):
        assert dcqo.n_terms(n) == dcqo.n_terms_formula(n), n
    assert dcqo.n_terms(20) == 2280 and dcqo.n_terms(26) == 5200


@test
def t_dcqo_matches_dense_reference():
    try:
        from scipy.linalg import expm
    except Exception:  # local fallback: Hermitian eigendecomposition reference (scipy expm is used in the Kaggle kernel)
        def expm(A):
            w, V = np.linalg.eigh(1j * A)  # A = -i theta B anti-Hermitian: 1j*A Hermitian
            return (V * np.exp(-1j * w)) @ V.conj().T
    for n in (4, 6, 8) if LONG else (4, 6):
        E = labs.all_energies(n)
        B = dcqo.dense_B(n)
        assert np.abs(B - B.conj().T).max() < 1e-12
        for theta in (0.003, -0.02):
            psi_ref = expm(-1j * theta * B) @ (np.ones(1 << n) / np.sqrt(1 << n))
            st = {}
            psi = dcqo.evolve(E, n, theta, stats=st)
            assert abs(np.linalg.norm(psi) - 1) < 1e-9
            assert np.abs(psi_ref.imag).max() < 1e-12
            assert np.abs(psi_ref.real - psi).max() < 1e-8, (n, theta)
            assert st["trunc_last_term_inf"] < 1e-10


@test
def t_dcqo_theta0_and_determinism():
    n = 8
    E = labs.all_energies(n)
    p0 = dcqo.evolve(E, n, 0.0)
    assert np.allclose(p0, 1 / np.sqrt(1 << n))
    a = dcqo.evolve(E, n, 0.01)
    b = dcqo.evolve(E, n, 0.01)
    assert np.abs(a - b).max() == 0.0


@test
def t_bootstrap_and_fit():
    rng = np.random.default_rng(5)
    Ns = list(range(27, 38))
    kap = 1.3
    raw = {n: np.exp(rng.normal(0, 0.3, size=(30, 1)) + 5 + np.log(kap) * (n - 27) + rng.normal(0, 0.5, size=(30, 100))) for n in Ns}
    f = analyze.fit(raw, Ns, 0.5)
    assert abs(f["kappa"] - kap) < 0.05 and f["r2"] > 0.9
    cover = 0
    for rep in range(20):
        raw = {n: np.exp(rng.normal(0, 0.3, size=(10, 1)) + 5 + np.log(kap) * (n - 27) + rng.normal(0, 0.5, size=(10, 50))) for n in Ns}
        kb = analyze.boot_kappa(raw, Ns, 0.5, 400, rng)
        lo, hi = analyze.ci(kb)
        cover += lo <= kap <= hi
    assert cover >= 15, cover  # nominal 95 percent, 20 trials, loose bound
    # difference of two identical-law arms: interval contains 0
    A = {n: np.exp(rng.normal(0, 0.3, size=(30, 1)) + 5 + np.log(kap) * (n - 27) + rng.normal(0, 0.5, size=(30, 100))) for n in Ns}
    Bm = {n: np.exp(rng.normal(0, 0.3, size=(30, 1)) + 5 + np.log(kap) * (n - 27) + rng.normal(0, 0.5, size=(30, 100))) for n in Ns}
    d = analyze.boot_kappa(A, Ns, 0.5, 600, rng) - analyze.boot_kappa(Bm, Ns, 0.5, 600, rng)
    lo, hi = analyze.ci(d)
    assert lo < 0 < hi


if __name__ == "__main__":
    t00 = time.time()
    fails = 0
    for f in TESTS:
        t0 = time.time()
        try:
            f()
            print("PASS %-45s %.1fs" % (f.__name__, time.time() - t0))
        except Exception as ex:  # noqa
            fails += 1
            import traceback
            traceback.print_exc()
            print("FAIL %s: %r" % (f.__name__, ex))
    print("numba:", nb.HAVE_NUMBA, "tests:", len(TESTS), "failed:", fails, "total %.1fs" % (time.time() - t00))
    sys.exit(1 if fails else 0)
