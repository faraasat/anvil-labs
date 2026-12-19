"""Small Emerald check: one-step DCQO circuit (enc) and one scrambled control per N in 9, 10, 12; 4000 shots each, one job. Token from ~/.iqm/iqm.env, never printed. python emerald_check.py --go"""
import sys, os, json, time, argparse
from pathlib import Path
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from hw_run import *
ap = argparse.ArgumentParser(); ap.add_argument("--go", action="store_true"); a = ap.parse_args()
client = IQMClient.from_url(URL, quantum_computer="emerald", token=token("main"))
names, cm = garnet_cmap(client)
items = []
for N in (9, 10, 12):
    items.append((f"N{N}_enc_0", N, "enc", -1, dcqo_circuit(N, THETA), 4000))
    items.append((f"N{N}_ctl_0", N, "ctl", 0, dcqo_circuit(N, THETA, scramble_rng=np.random.default_rng(1000 + N * 100)), 4000))
circuits, orders, meta = [], [], []
for name, N, kind, pat, qc, shots in items:
    best = None
    for s in range(3):
        t = transpile_garnet(qc, cm, seed=s, level=1)
        if best is None or t.count_ops().get("cz", 0) < best.count_ops().get("cz", 0): best = t
    ops, order = to_iqm(best, names); circuits.append(Circuit(name=name, instructions=tuple(ops))); orders.append(order)
    meta.append(dict(name=name, N=N, kind=kind, pattern=pat, shots=shots, cz=best.count_ops().get("cz", 0))); print(name, "cz", meta[-1]["cz"], flush=True)
if not a.go: raise SystemExit("dry run done (no job)")
t0 = time.time(); job = client.submit_circuits(circuits, shots=4000); print("job", job.job_id, flush=True)
job.wait_for_completion(); counts = client.get_job_measurement_counts(job.job_id)
out = dict(qc="emerald", theta=THETA, job_id=str(job.job_id), wall_s=time.time() - t0, circuits=[dict(meta[i], qubits=orders[i], counts=dict(counts[i].counts)) for i in range(len(circuits))])
RES.mkdir(parents=True, exist_ok=True); (RES / "hw_emerald_check.json").write_text(json.dumps(out)); print("wrote hw_emerald_check.json")
