"""Time per sample of the trained models on a GPU (Table S49). python timing.py REPO OUTDIR, after gen_seed.py has written its models to OUTDIR."""
import sys, os, json, time
REPO, OUT = sys.argv[1:3]
sys.argv = ["x", REPO, OUT, "main"]
import torch, gen_seed as g
c = g.dev(); o = []
for N in g.TESTN:
    for kind in ("TF", "BM"):
        size, frac = c[kind]; m = g.new(kind, N, size, 0)
        m.load_state_dict(torch.load(os.path.join(OUT, f"{kind}_{N}_100000_0_{size}_{frac}.pt"), map_location=g.DEV))
        for n in (1000, 20000):
            m.sample(n, N); torch.cuda.synchronize(); ts = []
            for _ in range(3):
                t = time.time(); m.sample(n, N); torch.cuda.synchronize(); ts.append(time.time() - t)
            o.append(dict(kind=kind, N=N, batch=n, us_per_sample=sorted(ts)[1] / n * 1e6))
json.dump(dict(gpu=torch.cuda.get_device_name(0), rows=o), open(os.path.join(OUT, "timing.json"), "w"))
