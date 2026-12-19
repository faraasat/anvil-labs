"""P87j-F search loop: a language model proposes seeder programs, each scored on the CPU VM (f_eval.py). Resumes from the log. Needs RC_ALLOW_PROXY=1 (Kaggle model proxy, daily stop 9.5 USD)."""
import os, sys, json, re, hashlib, subprocess, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "quantum_agent_security", "agent_pilot"))
import robust
from robust import RobustChat, kaggle_daily_used
robust.PROXY_CAP = 9.5  # Kaggle daily cap is 10 USD (user, 2026-12-19)

VM, ZONE, MODEL, MAXCALLS = "p87j-f", "us-central1-a", "google/gemini-3.6-flash", 40
D = os.path.expanduser("~/research-store/p87/p87j/F"); os.makedirs(D + "/cand", exist_ok=True)
LOG = D + "/dev_log.jsonl"; HERE = os.path.dirname(__file__)
BAD = re.compile(r"\b(import\s+(os|sys|subprocess|socket|requests|urllib|shutil|pathlib|ctypes|multiprocessing)|__import__|eval\(|exec\(|open\(|compile\()")
SPEC = """You write a Python function seed(N, api) that returns the starting population (K=100 sequences) for a memetic tabu search on the LABS problem (binary sequences of length N with entries +1/-1; minimise the sidelobe energy E). Return a numpy int64 array of shape (100, N) with entries +1 or -1.
Every energy evaluation or single-flip proposal you use is CHARGED one unit of cost, and the charge is added to the search cost afterwards; total charge may not exceed 200,000,000 (api.left() gives what remains; going over raises an exception and the run counts as failed). The only primitives:
  api.rand(n) -> (states (n,N), energies (n,)): n uniform random sequences, cost n.
  api.sa(n, proposals, T0=2.0, T1=0.2) -> (states (n,N), energies (n,)): n independent simulated-annealing runs of `proposals` single-flip proposals each (geometric cooling T0->T1), cost n*(proposals+1).
  api.energy(s) -> int: sidelobe energy of one sequence, cost 1.
Plain numpy/Python on the returned arrays (sorting, selecting, mutating, mixing, deduplicating) is free but must finish within 150 seconds. Only `import numpy as np` is allowed; no files, network or other modules.
Goal: minimise the median TOTAL cost (your charge + the search's evaluations until it first finds an optimal sequence) at lengths N=34, 36, 38. A seed that costs more than the search saves loses. For reference, starting from 100 random sequences costs about 3e6 to 1e7 total at these lengths; a pool of the 100 best of 1e5 annealing samples (40N proposals each) costs more than 1e8 just to build. You may let the amount of seeding depend on N and on what you observe. Reply with ONE python code block containing the complete function (and any helpers) and nothing else."""


def sh(*a, **k):
    return subprocess.run(["gcloud", "--configuration=qas", "compute", *a], capture_output=True, text=True, timeout=3600, **k)


def evaluate(name, code):
    path = f"{D}/cand/{name}.py"; open(path, "w").write(code)
    if BAD.search(code):
        return dict(name=name, fitness=None, err="rejected by static filter")
    r1 = sh("scp", path, f"{VM}:~/cand/{name}.py", f"--zone={ZONE}", "--quiet")
    r = sh("ssh", VM, f"--zone={ZONE}", "--quiet", "--command", f"cd ~ && NP=8 ~/v/bin/python f_eval.py cand/{name}.py res/{name}.json > /dev/null 2> res/{name}.err; cat res/{name}.json")
    try:
        d = json.loads(r.stdout[r.stdout.index("{"):])
        return dict(name=name, fitness=d["fitness"], per_length={k: dict(value=v["value"], share=v["share"], seed=v["mean_seed_cost"], err=v["errors"]) for k, v in d["per_length"].items()}, sha=d["code_sha256"], errors=d.get("errors"))
    except Exception:
        return dict(name=name, fitness=None, err="eval failed: " + (r.stdout + r.stderr)[-200:].replace("\n", " "))


def logrows():
    return [json.loads(l) for l in open(LOG)] if os.path.exists(LOG) else []


def main():
    rows = logrows(); done = {r["name"] for r in rows}
    for nm, f in [("b0_random", "b0_random.py"), ("b2_sadiv_1e4", "b2_sadiv_1e4.py"), ("b1_sadiv_1e5", "b1_sadiv_1e5.py")]:
        if nm not in done:
            row = evaluate(nm, open(f"{HERE}/f_baselines/{f}").read()); row["kind"] = "baseline"; open(LOG, "a").write(json.dumps(row) + "\n"); print(nm, row.get("fitness"), flush=True)
    rows = logrows(); chat = RobustChat([("proxy", MODEL)], max_tokens=14000, temperature=0.8)
    calls = sum(1 for r in rows if r.get("kind") == "llm")
    scored = lambda: sum(1 for r in rows if r.get("kind") == "llm" and r.get("err") != "no code block")
    while scored() < MAXCALLS and calls < 2 * MAXCALLS:
        used = kaggle_daily_used()
        if used is None or used >= 9.5:
            print("stop: proxy spend", used); return
        good = sorted([r for r in rows if r.get("fitness") is not None], key=lambda r: r["fitness"])[:3]
        ctx = "\n\n".join(f"### program {r['name']} (fitness {r['fitness']:.3f}; lower is better; per length: " + json.dumps({k: [round(v['value']), v['share'], round(v['seed'])] for k, v in r['per_length'].items()}) + " as [total cost per optimum, share reaching optimum, mean seed charge])\n```python\n" + open(f"{D}/cand/{r['name']}.py").read() + "\n```" for r in good)
        fails = [r for r in rows[-4:] if r.get("fitness") is None]
        note = ("\nRecent failures: " + "; ".join(f"{r['name']}: {r.get('err')}" for r in fails)) if fails else ""
        msg = f"Current best programs:\n\n{ctx}{note}\n\nPropose one new program that should have a lower fitness (a different idea or a refinement). Be brief: reason for a short while, then give the code."
        try:
            out = chat.chat(SPEC, [{"role": "user", "content": msg}])
        except Exception as e:
            print("llm error", e); return
        text = out if isinstance(out, str) else getattr(out, "text", str(out))
        calls += 1; name = f"c{calls:02d}"
        m = re.search(r"```(?:python)?\n(.*?)```", text, re.S)
        row = evaluate(name, m.group(1)) if m else dict(name=name, fitness=None, err="no code block")
        row["kind"] = "llm"; row["call"] = calls; row["proxy_spend"] = used
        open(LOG, "a").write(json.dumps(row) + "\n"); rows.append(row); print(name, row.get("fitness"), row.get("err"), flush=True)


if __name__ == "__main__":
    main()
