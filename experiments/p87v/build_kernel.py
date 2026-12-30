"""python build_kernel.py SLUG cpu|tpu "shell command" [extra files...]: builds one private Kaggle script kernel that holds this folder's search code (plus any extra files) and pushes it"""
import sys, os, json, base64, subprocess
H = os.path.dirname(os.path.abspath(__file__)); slug, kind, cmd = sys.argv[1:4]
files = {f: open(os.path.join(H, f), "rb").read() for f in ("pubo.py", "pilot_log.py", "pilot_fit.py", "qsym.py")}
for p in ("../p87n/qsim.py", "../p87n/p87_runner_opt.py", "../p87n/qmts.py"):
    if os.path.exists(os.path.join(H, p)):
        files[os.path.basename(p)] = open(os.path.join(H, p), "rb").read()
for p in sys.argv[4:]:
    files[os.path.basename(p)] = open(p, "rb").read()
d = os.path.expanduser("~/research-store/p87/p87v/push/" + slug); os.makedirs(d, exist_ok=True)
src = "import base64, os, subprocess, sys\nF = " + repr({k: base64.b64encode(v).decode() for k, v in files.items()}) + "\nos.makedirs('/tmp/w', exist_ok=True); os.chdir('/tmp/w')\nfor k, v in F.items():\n    open(k, 'wb').write(base64.b64decode(v))\n"
src += "sys.exit(subprocess.run(" + repr(cmd) + ", shell=True).returncode)\n"
open(os.path.join(d, "run.py"), "w").write(src)
json.dump(dict(id="farasatali/" + slug, title=slug, code_file="run.py", language="python", kernel_type="script", is_private=True, enable_gpu=False, enable_tpu=kind == "tpu",
               enable_internet=False, dataset_sources=[], competition_sources=[], kernel_sources=[x for x in os.environ.get("KSRC", "").split(",") if x], model_sources=[]), open(os.path.join(d, "kernel-metadata.json"), "w"))
print(subprocess.run(["kaggle", "kernels", "push", "-p", d], capture_output=True, text=True).stdout[-300:])
