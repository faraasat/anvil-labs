"""Driver for the registered multi-instance study. usage: python multi_driver.py OUTDIR [workers]"""
import os, sys, subprocess, math, csv, json, glob
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 10
os.makedirs(OUT, exist_ok=True); PY = sys.executable
env = dict(os.environ, PYTHONWARNINGS="ignore")
def run(args, out):
    if os.path.exists(out) and os.path.getsize(out) > 0: return
    subprocess.run([PY, os.path.join(HERE, "multi.py")] + args + ["--out", out], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
cells = [(p, n, k) for p in ("mc", "sg") for n in (110, 150) for k in range(1, 11)]
def gen(c):
    p, n, k = c; run([p, "gen", str(k), "--n", str(n)], f"{OUT}/gen_{p}_{n}_{k}.csv")
with ThreadPoolExecutor(3) as ex: list(ex.map(gen, cells))
def eopt(c):
    p, n, k = c; return int(list(csv.DictReader(open(f"{OUT}/gen_{p}_{n}_{k}.csv")))[0]["eopt"])
jobs = []
for c in cells:
    p, n, k = c; e = eopt(c)
    for r in range(30): jobs.append(([p, "bar", str(k), "--n", str(n), "--eopt", str(e), "--rep", str(r), "--master", "20270301"], f"{OUT}/bar_{p}_{n}_{k}_{r}.csv"))
    for r in range(100):
        jobs.append(([p, "mts", str(k), "--n", str(n), "--eopt", str(e), "--arm", "R", "--run", str(r), "--master", "20270302"], f"{OUT}/R_{p}_{n}_{k}_{r}.csv"))
        jobs.append(([p, "saw", str(k), "--n", str(n), "--eopt", str(e), "--run", str(r), "--master", "20270303"], f"{OUT}/saw_{p}_{n}_{k}_{r}.csv"))
with ThreadPoolExecutor(W) as ex: list(ex.map(lambda j: run(*j), jobs))
# sized pools
jobs = []; S = {}
for c in cells:
    p, n, k = c; e = eopt(c)
    rows = [r for f in glob.glob(f"{OUT}/bar_{p}_{n}_{k}_*.csv") for r in csv.DictReader(open(f))]
    ph = sum(int(r["n_opt"]) for r in rows) / sum(int(r["nsamp"]) for r in rows)
    s = math.ceil(math.log(2) / ph) if ph > 0 else None; S[f"{p}_{n}_{k}"] = dict(p_hat=ph, S=s, eopt=e)
    if s is None: continue
    for r in range(100): jobs.append(([p, "mts", str(k), "--n", str(n), "--eopt", str(e), "--arm", "SADIV", "--nsamp", str(s), "--run", str(r), "--master", "20270305"], f"{OUT}/PS_{p}_{n}_{k}_{r}.csv"))
json.dump(S, open(f"{OUT}/sized.json", "w"), indent=1)
with ThreadPoolExecutor(W) as ex: list(ex.map(lambda j: run(*j), jobs))
open(f"{OUT}/done.flag", "w").write("done")
