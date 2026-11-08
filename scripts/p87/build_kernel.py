"""python3 -I scripts/p87/build_kernel.py -> notebooks/kaggle/p87_dry/{run.py,kernel-metadata.json} (CPU kernel, no GPU). Embeds scripts/p87 sources."""
import os
import json

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = os.path.join(R, "scripts/p87")
files = ["nb.py", "labs.py", "mts.py", "seeds.py", "exact.py", "dcqo.py", "analyze.py", "test_labs.py", "run.py"]
body = "import os, sys, subprocess\nD = '/tmp/p87'\nos.makedirs(D, exist_ok=True)\nFILES = %s\n" % json.dumps({f: open(os.path.join(src, f)).read() for f in files})
body += ("for k, v in FILES.items():\n    open(os.path.join(D, k), 'w').write(v)\n"
         "OUT = '/kaggle/working/out' if os.path.isdir('/kaggle/working') else 'out'\n"
         "os.makedirs(OUT, exist_ok=True)\n"
         "r = subprocess.run([sys.executable, '-u', os.path.join(D, 'run.py'), OUT])\nprint('RUN RC', r.returncode, flush=True)\n")
d = os.path.join(R, "notebooks/kaggle/p87_dry")
os.makedirs(d, exist_ok=True)
open(os.path.join(d, "run.py"), "w").write(body)
json.dump({"id": "farasatali/p87-dry", "title": "p87-dry", "code_file": "run.py", "language": "python", "kernel_type": "script", "is_private": "true",
           "enable_gpu": "false", "enable_internet": "false", "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
          open(os.path.join(d, "kernel-metadata.json"), "w"), indent=1)
print("built", d)
