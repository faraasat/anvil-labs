import numpy as np

def seed(N, api):
    if N <= 34:
        n_samples = 600
        proposals = 11 * N
        min_dist = 3
        use_8way_canon = False
        use_8way_dist = False
    elif N <= 36:
        n_samples = 780
        proposals = 11 * N
        min_dist = 3
        use_8way_canon = True
        use_8way_dist = False
    else:
        n_samples = 880
        proposals = 11 * N
        min_dist = 4
        use_8way_canon = True
        use_8way_dist = True

    st, e = api.sa(n_samples, proposals, T0=2.0, T1=0.2)
    order = np.argsort(e, kind="stable")

    alt_mask = np.tile([1, -1], (N + 1) // 2)[:N]

    def get_canon(arr):
        b1 = arr.tobytes()
        b2 = (-arr).tobytes()
        rev = arr[::-1]
        b3 = rev.tobytes()
        b4 = (-rev).tobytes()
        if not use_8way_canon:
            return min(b1, b2, b3, b4)

        alt = arr * alt_mask
        b5 = alt.tobytes()
        b6 = (-alt).tobytes()
        alt_rev = alt[::-1]
        b7 = alt_rev.tobytes()
        b8 = (-alt_rev).tobytes()
        return min(b1, b2, b3, b4, b5, b6, b7, b8)

    selected = []
    selected_canon = set()

    for d_thresh in range(min_dist, 0, -1):
        if len(selected) == 100:
            break
        for idx in order:
            cand = st[idx]
            c_bytes = get_canon(cand)
            if c_bytes in selected_canon:
                continue

            if not selected:
                selected.append(cand)
                selected_canon.add(c_bytes)
            else:
                sel_arr = np.array(selected)
                d1 = np.sum(sel_arr != cand, axis=1)
                d2 = np.sum(sel_arr != cand[::-1], axis=1)

                if use_8way_dist:
                    cand_alt = cand * alt_mask
                    d3 = np.sum(sel_arr != cand_alt, axis=1)
                    d4 = np.sum(sel_arr != cand_alt[::-1], axis=1)
                    eff_dists = np.minimum(
                        np.minimum(np.minimum(d1, N - d1), np.minimum(d2, N - d2)),
                        np.minimum(np.minimum(d3, N - d3), np.minimum(d4, N - d4))
                    )
                else:
                    eff_dists = np.minimum(np.minimum(d1, N - d1), np.minimum(d2, N - d2))

                if np.all(eff_dists >= d_thresh):
                    selected.append(cand)
                    selected_canon.add(c_bytes)
                    if len(selected) == 100:
                        break

    if len(selected) < 100:
        for idx in order:
            cand = st[idx]
            c_bytes = get_canon(cand)
            if c_bytes not in selected_canon:
                selected.append(cand)
                selected_canon.add(c_bytes)
                if len(selected) == 100:
                    break

    if len(selected) < 100:
        rst, _ = api.rand(100 - len(selected))
        selected.extend(rst)

    return np.array(selected[:100], dtype=np.int64)
