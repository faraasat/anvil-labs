"""python3 -I scripts/p87/build_full_kernels.py NAME NSHARD [REP0 NREP ARMS NS] -> notebooks/kaggle/p87_full_NAME_k{0..NSHARD-1} (CPU kernels, no GPU)."""
import os
import sys
import json

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = os.path.join(R, "scripts/p87")
name, nshard = sys.argv[1], int(sys.argv[2])
extra = sys.argv[3:]
files = ["nb.py", "labs.py", "mts.py", "seeds.py", "exact.py", "dcqo.py", "analyze.py", "test_labs.py", "run_full.py"]
base = "import os, sys, subprocess\nD = '/tmp/p87'\nos.makedirs(D, exist_ok=True)\nFILES = %s\n" % json.dumps({f: open(os.path.join(src, f)).read() for f in files})
for k in range(nshard):
    body = base + ("for kk, v in FILES.items():\n    open(os.path.join(D, kk), 'w').write(v)\n"
                   "OUT = '/kaggle/working/out' if os.path.isdir('/kaggle/working') else 'out'\nos.makedirs(OUT, exist_ok=True)\n"
                   "r = subprocess.run([sys.executable, os.path.join(D, 'test_labs.py'), '--long'], capture_output=True, text=True)\nprint(r.stdout[-1500:], flush=True)\n"
                   "assert r.returncode == 0, 'unit tests failed'\n"
                   "r = subprocess.run([sys.executable, '-u', os.path.join(D, 'run_full.py'), OUT, '%d', '%d'] + %s)\nprint('RUN RC', r.returncode, flush=True)\n") % (k, nshard, json.dumps(extra))
    d = os.path.join(R, "notebooks/kaggle/p87_full_%s_k%d" % (name, k))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "run.py"), "w").write(body)
    json.dump({"id": "farasatali/p87-full-%s-k%d" % (name, k), "title": "p87-full-%s-k%d" % (name, k), "code_file": "run.py", "language": "python", "kernel_type": "script",
               "is_private": "true", "enable_gpu": "false", "enable_internet": "false", "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
              open(os.path.join(d, "kernel-metadata.json"), "w"), indent=1)
    print("built", d)
