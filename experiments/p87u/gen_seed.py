"""P87u: trained generative models as priced seeds for memetic tabu search on LABS.
python gen_seed.py REPO OUTDIR PART      PART = smoke | dev | main | seeded | all
TF = causal transformer, BM = matrix-product-state Born machine, XF = one transformer trained on N=20-26 and used unchanged at longer N.
Both model classes give the exact probability of any sequence, so p (the chance that one sample is an optimum) is a sum over the optimal set, not a sampled estimate.
Resumable: every trained model writes one JSON line."""
import sys, os, json, time, math
REPO, OUT, PART = sys.argv[1:4]
sys.path.insert(0, os.path.join(REPO, "experiments", "p87j"))
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import p87_runner as R

DEV = "cuda" if torch.cuda.is_available() else "cpu"
MASTER = 20270041
DEVN, TESTN, XN = (24, 26), (27, 28, 29, 30, 31, 32, 36, 40), (20, 21, 22, 23, 24, 25, 26)
NOPT = {27: 4, 28: 8, 29: 8, 30: 16, 31: 8, 32: 8}  # exact counts from the full enumeration in results/p87n
BUDGET = (1000, 10000, 100000)
REPS = 3


def rng_for(*k):
    return np.random.SeedSequence([MASTER, *k]).generate_state(1, dtype=np.uint64).copy()


def group(s):
    """the 8 images of each sequence that leave the energy unchanged"""
    alt = np.where(np.arange(s.shape[1]) % 2 == 0, 1, -1).astype(s.dtype)
    a = [s, s[:, ::-1]]
    a += [x * alt for x in a]
    return np.stack(a + [-x for x in a], 1)  # n x 8 x N


def bits(s):
    return (s > 0).astype(np.int64)


def keys(s):
    return (bits(s) << np.arange(s.shape[-1])).sum(-1)


def energies(s):
    s = s.astype(np.int64); N = s.shape[1]
    return sum(((s[:, :N - k] * s[:, k:]).sum(1)) ** 2 for k in range(1, N))


def optima(N):
    """optimal set closed under the group; N <= 32 is checked against the enumerated count"""
    f = os.path.join(OUT, f"opt_{N}.json")
    if os.path.exists(f):
        return np.array(json.load(open(f)))
    got = {}
    for b in range(40):
        st, en = R.sa_samples(N, 40000, rng_for(1, N, b), 200 * N)
        hit = st[en == R.OPT[N]].astype(np.int64)
        if len(hit):
            for x in group(hit).reshape(-1, N):
                got[int(keys(x[None])[0])] = x.tolist()
        if N in NOPT and len(got) == NOPT[N]:
            break
        if N not in NOPT and N <= 26 and b >= 1:
            break
    S = np.array(list(got.values()))
    assert (energies(S) == R.OPT[N]).all()
    if N in NOPT:
        assert len(S) == NOPT[N], (N, len(S))
    json.dump(S.tolist(), open(f, "w"))
    return S


def data(N, S, rep, frac, tag=2, keep_opt=False):
    """lowest-energy frac of S annealing samples, one per symmetry class; optimal sequences are removed"""
    st, en = R.sa_samples(N, S, rng_for(tag, N, S, rep), 40 * N)
    found = int((en == R.OPT[N]).sum())
    if not keep_opt:
        st, en = st[en > R.OPT[N]], en[en > R.OPT[N]]
    st = st[np.argsort(en, kind="stable")[: 4 * max(40, int(S * frac))]].astype(np.int64)
    _, i = np.unique(keys(group(st)).min(1), return_index=True)
    st = st[np.sort(i)[: max(40, int(S * frac))]]
    if not keep_opt:
        assert (energies(st) > R.OPT[N]).all()
    return st, found


class TF(nn.Module):
    def __init__(s, d, layers=3, heads=4):
        super().__init__()
        s.tok = nn.Embedding(3, d); s.pos = nn.Linear(2 + 24, d)
        l = nn.TransformerEncoderLayer(d, heads, 4 * d, 0.0, "gelu", batch_first=True, norm_first=True)
        s.enc = nn.TransformerEncoder(l, layers, enable_nested_tensor=False); s.ln = nn.LayerNorm(d); s.out = nn.Linear(d, 1)

    def feats(s, N, dev):
        i = torch.arange(N, device=dev, dtype=torch.float32); j = N - 1 - i
        w = torch.exp(torch.linspace(0, -4, 6, device=dev)) * math.pi
        return torch.cat([torch.stack([i / 50, j / 50], 1)] + [f(x[:, None] * w) for x in (i, j) for f in (torch.sin, torch.cos)], 1)

    def logits(s, x):
        B, N = x.shape
        t = torch.cat([torch.full((B, 1), 2, device=x.device), x[:, :-1]], 1)
        h = s.tok(t) + s.pos(s.feats(N, x.device))
        m = torch.triu(torch.full((N, N), float("-inf"), device=x.device), 1)
        return s.out(s.ln(s.enc(h, mask=m, is_causal=True)))[..., 0]

    def logp(s, x):
        return -F.binary_cross_entropy_with_logits(s.logits(x), x.float(), reduction="none").double().sum(1)

    @torch.no_grad()
    def sample(s, n, N):
        x = torch.zeros((n, N), dtype=torch.long, device=next(s.parameters()).device)
        for i in range(N):
            x[:, i] = (torch.rand(n, device=x.device) < torch.sigmoid(s.logits(x)[:, i])).long()
        return x


class BM(nn.Module):
    def __init__(s, N, chi):
        super().__init__()
        s.A = nn.Parameter(torch.eye(chi, dtype=torch.float64).repeat(N, 2, 1, 1) / 2 ** 0.5 + 0.1 * torch.randn(N, 2, chi, chi, dtype=torch.float64) / chi ** 0.5)

    def logz(s):
        chi = s.A.shape[-1]; L = torch.zeros(chi, chi, dtype=torch.float64, device=s.A.device); L[0, 0] = 1; z = 0.0
        for A in s.A:
            L = torch.einsum("ab,sac,sbd->cd", L, A, A); t = L.diagonal().sum(); L = L / t; z = z + torch.log(t)
        return z + torch.log(L[0, 0])

    def logp(s, x):
        v = torch.zeros(len(x), s.A.shape[-1], dtype=torch.float64, device=s.A.device); v[:, 0] = 1; a = 0.0
        for i, A in enumerate(s.A):
            v = torch.einsum("bi,bij->bj", v, A[x[:, i]]); t = v.norm(dim=1, keepdim=True) + 1e-300; v = v / t; a = a + torch.log(t[:, 0])
        return 2 * (a + torch.log(v[:, 0].abs() + 1e-300)) - s.logz()

    @torch.no_grad()
    def sample(s, n, N):
        chi = s.A.shape[-1]; Rt = torch.zeros(chi, chi, dtype=torch.float64, device=s.A.device); Rt[0, 0] = 1; env = [Rt]
        for A in reversed(s.A):
            Rt = torch.einsum("sac,sbd,cd->ab", A, A, Rt); Rt = Rt / Rt.diagonal().sum(); env.append(Rt)
        env = env[::-1]; v = torch.zeros(n, chi, dtype=torch.float64, device=s.A.device); v[:, 0] = 1; x = []
        for i, A in enumerate(s.A):
            w = torch.einsum("bi,sij->bsj", v, A); q = torch.einsum("bsj,jk,bsk->bs", w, env[i + 1], w).clamp_min(0)
            b = (torch.rand(n, device=v.device, dtype=torch.float64) < q[:, 1] / q.sum(1)).long(); x.append(b)
            v = w[torch.arange(n, device=v.device), b]; v = v / v.norm(dim=1, keepdim=True)
        return torch.stack(x, 1)


def fit(model, sets, lr, steps, seed, bs=512):
    """sets: list of N -> sequences; 10% of symmetry classes held out; the state with the best held-out likelihood is kept"""
    g = np.random.default_rng(seed); tr, va = [], []
    for s in sets:
        p = g.permutation(len(s)); c = max(4, len(s) // 10)
        va.append(torch.tensor(bits(group(s[p[:c]]).reshape(-1, s.shape[1])), device=DEV)); tr.append(torch.tensor(bits(group(s[p[c:]]).reshape(-1, s.shape[1])), device=DEV))
    opt = torch.optim.AdamW(model.parameters(), lr, weight_decay=0.01 if isinstance(model, TF) else 0.0)
    sch = torch.optim.lr_scheduler.OneCycleLR(opt, lr, total_steps=steps, pct_start=0.1)
    best, state, bad, t0 = -1e99, None, 0, time.time()
    for k in range(steps):
        if k % 50 == 0:
            with torch.no_grad():
                v = float(np.mean([model.logp(x[:4096]).mean().item() / x.shape[1] for x in va]))
            if v > best:
                best, state, bad = v, {a: b.detach().clone() for a, b in model.state_dict().items()}, 0
            else:
                bad += 1
                if bad >= 8:
                    break
        x = tr[k % len(tr)]; x = x[torch.tensor(g.integers(0, len(x), bs), device=DEV)]
        loss = -model.logp(x).mean() / x.shape[1]
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); sch.step()
    model.load_state_dict(state)
    return best, k + 1, time.time() - t0


def new(kind, N, size, seed):
    torch.manual_seed(seed)
    return (BM(N, size) if kind == "BM" else TF(size)).to(DEV)


LR = {"TF": 1e-3, "XF": 1e-3, "BM": 1e-2}
GRID = {"TF": [(d, f) for d in (64, 192) for f in (0.02, 0.1)], "BM": [(c, f) for c in (16, 48) for f in (0.02, 0.1)]}


def measure(m, N, train):
    O = torch.tensor(bits(optima(N)), device=DEV)
    with torch.no_grad():
        p = float(torch.exp(m.logp(O)).sum())
    x = m.sample(4000, N).cpu().numpy() * 2 - 1; e = energies(x); u = N * (N - 1) / 2
    known = set() if train is None else set(keys(group(train)).ravel().tolist())
    return dict(p=p, n_opt=len(O), p_uniform=len(O) / 2 ** N, mean_e=float(e.mean()), mean_e_uniform=u, min_e=int(e.min()), hits=int((e == R.OPT[N]).sum()), copied=float(np.mean([int(k) in known for k in keys(x)])))


def run_model(kind, N, S, rep, size, frac, steps=3000, save=True):
    f = os.path.join(OUT, "models.jsonl"); tag = f"{kind}_{N}_{S}_{rep}_{size}_{frac}"
    if os.path.exists(f):
        for l in open(f):
            d = json.loads(l)
            if d["tag"] == tag:
                return d
    seed = int(rng_for(3, N, S, rep, size, int(frac * 1000), len(kind) + ord(kind[0]))[0] % (1 << 31))
    s, found = data(N, S, rep, frac); m = new(kind, N, size, seed); v, st, sec = fit(m, [s], LR[kind], steps, seed)
    d = dict(tag=tag, kind=kind, N=N, S=S, rep=rep, size=size, frac=frac, n_train=len(s), opt_in_data=found, val_logp_per_site=v, steps=st, train_s=round(sec, 1), params=sum(x.numel() for x in m.parameters()), **measure(m, N, s))
    d["data_cost"] = S * (40 * N + 1)
    if save:
        torch.save(m.state_dict(), os.path.join(OUT, tag + ".pt"))
    with open(f, "a") as h:
        h.write(json.dumps(d) + "\n")
    print(json.dumps(d), flush=True)
    return d


def dev():
    f = os.path.join(OUT, "chosen.json")
    if not os.path.exists(f):
        c = {}
        for kind, g in GRID.items():
            sc = {q: np.mean([math.log10(run_model(kind, N, 100000, 0, *q, save=False)["p"] + 1e-300) for N in DEVN]) for q in g}
            c[kind] = max(sc, key=sc.get); print(kind, sc, flush=True)
        json.dump(c, open(f, "w"))
    return {k: tuple(v) for k, v in json.load(open(f)).items()}


def transfer(c):
    """XF keeps the optimal sequences of the short lengths, which are known; the test lengths are never seen"""
    d, frac = c["TF"]; f = os.path.join(OUT, "transfer.jsonl"); done = {json.loads(l)["rep"] for l in open(f)} if os.path.exists(f) else set()
    for rep in range(REPS):
        if rep in done:
            continue
        seed = int(rng_for(4, rep)[0] % (1 << 31)); sets = [data(N, 100000, rep, frac, tag=5, keep_opt=True)[0] for N in XN]
        m = new("TF", 0, d, seed); v, st, sec = fit(m, sets, LR["XF"], 10000, seed)
        r = dict(rep=rep, val=v, steps=st, train_s=round(sec, 1), data_cost=sum(100000 * (40 * N + 1) for N in XN), test={N: measure(m, N, None) for N in TESTN})
        torch.save(m.state_dict(), os.path.join(OUT, f"XF_{rep}.pt")); open(f, "a").write(json.dumps(r) + "\n"); print(json.dumps(r), flush=True)


def mts(a):
    arm, N, run, pool, cost, cap = a; t = time.time()
    if arm == "R":
        pool, cost = R.make_pool("R", N, rng_for(6, N, run, 0))
    r = R.run_mts(np.ascontiguousarray(pool), R.OPT[N], cap, rng_for(6, N, run, 1 + ("R", "TF", "BM", "XF").index(arm)), 0.9)
    return dict(arm=arm, N=N, run=run, tts=int(r[0]), status=int(r[2]), seed_cost=cost, has_opt=int((energies(pool) == R.OPT[N]).any()), core_s=round(time.time() - t, 2))


def seeded(c, Ns, runs):
    """like the quantum arm: 1,000 samples per run, the 100 lowest distinct ones form the pool, 1,000 evaluations charged; the training cost is reported apart"""
    f = os.path.join(OUT, "seeded.jsonl"); done = {(d["arm"], d["N"], d["run"]) for d in map(json.loads, open(f))} if os.path.exists(f) else set()
    with ProcessPoolExecutor(os.cpu_count(), mp_context=mp.get_context("spawn")) as ex:
        for N in Ns:
            jobs = []
            for arm in ("R", "TF", "BM", "XF"):
                ms = {}
                for run in range(runs):
                    if (arm, N, run) in done:
                        continue
                    pool = None
                    if arm != "R":
                        rep = run % REPS
                        if rep not in ms:
                            size, frac = c["TF" if arm == "XF" else arm]; m = new("BM" if arm == "BM" else "TF", N, size, 0)
                            m.load_state_dict(torch.load(os.path.join(OUT, f"XF_{rep}.pt" if arm == "XF" else f"{arm}_{N}_100000_{rep}_{size}_{frac}.pt"), map_location=DEV)); ms[rep] = m
                        torch.manual_seed(int(rng_for(7, N, run, ("TF", "BM", "XF").index(arm))[0] % (1 << 31)))
                        x = ms[rep].sample(1000, N).cpu().numpy() * 2 - 1
                        _, i = np.unique(keys(x), return_index=True); x = x[np.sort(i)]; x = x[np.argsort(energies(x), kind="stable")[:100]]
                        pool = x[np.arange(100) % len(x)].astype(np.int64)
                    jobs.append((arm, N, run, pool, 1000, 2 * 10 ** 9 if N > 32 else 2 * 10 ** 8))
            with open(f, "a") as h:
                for d in ex.map(mts, jobs):
                    h.write(json.dumps(d) + "\n"); h.flush()
            print("seeded", N, len(jobs), flush=True)


def smoke():
    """exactness: probabilities of all sequences add up to 1, and samples follow them"""
    N = 10; X = ((np.arange(1 << N)[:, None] >> np.arange(N)) & 1); T = torch.tensor(X, device=DEV)
    s = X[:200] * 2 - 1
    for kind, size in (("TF", 32), ("BM", 8)):
        m = new(kind, N, size, 1); fit(m, [s], LR[kind], 200, 1)
        with torch.no_grad():
            q = torch.exp(m.logp(T)).cpu().numpy()
        n = 200000; c = np.bincount(np.concatenate([(m.sample(20000, N).cpu().numpy() << np.arange(N)).sum(1) for _ in range(n // 20000)]), minlength=1 << N) / n
        tv, ref = 0.5 * np.abs(c - q).sum(), 0.5 * np.abs(np.random.default_rng(0).multinomial(n, q / q.sum()) / n - q).sum()
        print(kind, "sum", q.sum(), "distance", tv, "expected", ref, flush=True); assert abs(q.sum() - 1) < 1e-5 and tv < 1.3 * ref
    a = np.random.default_rng(1).choice([-1, 1], (50, 23)); assert (energies(group(a).reshape(-1, 23)).reshape(50, 8) == energies(a)[:, None]).all()
    print("smoke passed", flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); smoke()
    if PART != "smoke":
        c = dev(); print("chosen", c, flush=True)
        if PART in ("main", "all"):
            for N in TESTN:
                print("optima", N, len(optima(N)), flush=True)
                for S in BUDGET[::-1]:
                    for rep in range(REPS):
                        for kind in ("TF", "BM"):
                            run_model(kind, N, S, rep, *c[kind])
            transfer(c)
        if PART in ("seeded", "all"):
            seeded(c, TESTN, 100)
        print("done", flush=True)
