"""P87h as registered (docs/phases/p87h-learned-seed-arm.md): order-k context model trained on annealing samples, seed quality and MTS TTS."""
import os, sys, json, time
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "p87")); sys.path.insert(0, os.path.join(ROOT, "experiments", "p87b"))
from nb import njit, rnd_float
import seeds, mts
from labs import fill_corr, energy_from_corr
STORE = os.path.join(os.environ.get("RESEARCH_STORE", os.path.expanduser("~/research-store")), "p87", "p87h"); os.makedirs(STORE, exist_ok=True)
TRAIN_N = list(range(22, 33)); NS_TRAIN, KEEP = 100000, 2000

def augment(S):
    return np.concatenate([S, -S, S[:, ::-1], -S[:, ::-1]])

def counts(S, k):
    """table[code, bit]: code = (1<<len)|bits of previous min(i,k) bits (1 = +1)."""
    T = np.zeros((1 << (k + 1), 2))
    B = (S > 0).astype(np.int64); n = S.shape[1]
    for i in range(n):
        L = min(i, k); ctx = np.zeros(len(S), dtype=np.int64)
        for j in range(i - L, i): ctx = (ctx << 1) | B[:, j]
        code = (1 << L) | ctx
        np.add.at(T, (code, B[:, i]), 1)
    return T

def probs(T): return (T[:, 1] + 0.5) / (T.sum(1) + 1.0)

def loglik(S, P, k):
    B = (S > 0).astype(np.int64); n = S.shape[1]; ll = 0.0
    for i in range(n):
        L = min(i, k); ctx = np.zeros(len(S), dtype=np.int64)
        for j in range(i - L, i): ctx = (ctx << 1) | B[:, j]
        p = P[(1 << L) | ctx]; ll += np.log(np.where(B[:, i] == 1, p, 1 - p)).sum()
    return ll / len(S)

@njit
def sample_batch(P, k, n, nsamp, rng, states, energies):
    s = np.empty(n, dtype=np.int64); C = np.zeros(n, dtype=np.int64)
    for r in range(nsamp):
        h = 0
        for i in range(n):
            L = i if i < k else k
            p = P[(1 << L) | h]
            b = 1 if rnd_float(rng) < p else 0
            s[i] = 1 if b == 1 else -1
            h = ((h << 1) | b) & ((1 << k) - 1)
        fill_corr(s, C); energies[r] = energy_from_corr(C)
        for q in range(n): states[r, q] = s[q]

def gen_model(P, k, n, nsamp, rng, chunk=20000):
    st = np.empty((nsamp, n), dtype=np.int64); en = np.empty(nsamp, dtype=np.int64)
    for a in range(0, nsamp, chunk):
        m = min(chunk, nsamp - a); s2 = np.empty((m, n), dtype=np.int64); e2 = np.empty(m, dtype=np.int64)
        sample_batch(P, k, n, m, rng, s2, e2); st[a:a + m] = s2; en[a:a + m] = e2
    return st, en

def train():
    data = {}
    for N in TRAIN_N:
        rng = np.random.SeedSequence([20261219, N, 0]).generate_state(1, dtype=np.uint64).copy()
        st, en = seeds.gen_states("sa", N, NS_TRAIN, rng, b=40 * N, T0=2.0, T1=0.2)
        data[N] = st[np.argsort(en, kind="stable")[:KEEP]]; print("train data", N, int(en.min()), flush=True)
    val = {}
    for k in (6, 8, 10, 12, 14):
        T = sum(counts(augment(data[N]), k) for N in TRAIN_N if N != 32); val[k] = loglik(augment(data[32]), probs(T), k)
    kbest = max(val, key=val.get); print("val loglik/seq", val, "k =", kbest, flush=True)
    T = sum(counts(augment(data[N]), kbest) for N in TRAIN_N)
    return probs(T), kbest, val

if __name__ == "__main__":
    t0 = time.time(); P, k, val = train()
    np.savez(os.path.join(STORE, "model.npz"), P=P, k=k)
    json.dump({"k": int(k), "val_loglik": {str(a): b for a, b in val.items()}, "train_N": TRAIN_N, "data_cost_evals": int(sum(NS_TRAIN * (40 * N + 1) for N in TRAIN_N)), "sec": time.time() - t0}, open(os.path.join(ROOT, "results", "p87h", "model.json"), "w"), indent=1)
    print("model saved", round(time.time() - t0))
