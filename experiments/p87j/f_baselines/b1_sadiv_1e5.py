import numpy as np
def seed(N, api):
    # registered annealing pool: 1e5 samples, 40N proposals each, the 100 lowest-energy distinct samples
    st, e = api.sa(100000, 40 * N)
    order = np.argsort(e, kind="stable"); seen, out = set(), []
    for i in order:
        k = st[i].tobytes()
        if k in seen: continue
        seen.add(k); out.append(st[i])
        if len(out) == 100: break
    while len(out) < 100: out.append(out[0])
    return np.array(out, dtype=np.int64)
