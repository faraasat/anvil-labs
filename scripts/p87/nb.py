"""P87 shared: optional numba shim and a splitmix64 RNG usable identically in numba and pure Python.
All randomness in MTS/SA/tabu goes through this RNG, seeded from numpy SeedSequence(master, tier, N, arm, replicate, run, role) (prereg G-DET)."""
import warnings
import numpy as np

warnings.filterwarnings("ignore", category=RuntimeWarning)
np.seterr(over="ignore")
try:
    import numba
    njit = numba.njit(cache=False, nogil=True)
    HAVE_NUMBA = True
except Exception:  # pure-python fallback (local unit tests on the Mac)
    HAVE_NUMBA = False

    def njit(f):
        return f

MASTER = 20261108
TIER = {"dev": 0, "A": 1, "B": 2, "dry": 3}
ARM = {"R": 0, "C-SA-4N": 1, "C-SA-40N": 2, "C-SA-400N": 3, "C-TABU": 4, "C-RAND": 5, "C-DIV": 6, "Q": 7,
       "PLANT": 8, "WORST": 9, "SINGLE": 10, "R2": 11, "MISC": 12}
ROLE = {"pool": 0, "mts": 1, "sa": 2, "tabu": 3, "rand": 4, "plant": 5, "dcqo": 6, "dev": 7, "ks": 8, "boot": 9}

_G = np.uint64(0x9E3779B97F4A7C15)
_C1 = np.uint64(0xBF58476D1CE4E5B9)
_C2 = np.uint64(0x94D049BB133111EB)
_S30, _S27, _S31, _S11 = np.uint64(30), np.uint64(27), np.uint64(31), np.uint64(11)
_INV53 = 1.0 / 9007199254740992.0


def make_state(tier, N, arm, rep, run, role):
    """uint64[1] splitmix64 state derived from SeedSequence of the registered stream tuple."""
    ss = np.random.SeedSequence([MASTER, TIER[tier], int(N), ARM[arm], int(rep), int(run), ROLE[role]])
    return ss.generate_state(1, dtype=np.uint64).copy()


@njit
def rnd64(st):
    st[0] = st[0] + _G
    z = st[0]
    z = (z ^ (z >> _S30)) * _C1
    z = (z ^ (z >> _S27)) * _C2
    return z ^ (z >> _S31)


@njit
def rnd_float(st):
    return float(rnd64(st) >> _S11) * _INV53


@njit
def rnd_int(st, n):
    """uniform integer in [0, n)"""
    v = int(rnd_float(st) * n)
    if v >= n:
        v = n - 1
    return v
