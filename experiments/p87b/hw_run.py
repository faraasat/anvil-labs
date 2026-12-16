"""P87b hardware/mock runner. Token read from ~/.iqm/iqm.env, never printed.
  python hw_run.py --qc garnet:mock --design full              # free
  python hw_run.py --qc garnet --design pilot --go             # real, tiny
  python hw_run.py --qc garnet --design full --go              # real, full batch (only after pilot check)
Writes results/p87b/<tag>.json with counts, job id, timing."""
import argparse, json, os, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from iqm.iqm_client import Circuit, CircuitOperation, IQMClient

RES = Path(__file__).resolve().parents[2] / "results" / "p87b"
URL = "https://resonance.iqm.tech"
THETA = -0.005
NS = [5, 6, 7, 8]


def token(acct):
    if acct == "main":
        f, key = Path.home() / ".iqm" / "iqm.env", "IQM_TOKEN"
    else:
        f, key = Path.home() / ".iqm" / "accounts.env", acct
    for line in open(f):
        if line.startswith(key + "="):
            return line.strip().split("=", 1)[1]
    raise SystemExit("token not found")


def to_iqm(t, names):
    ops, meas = [], {}
    for inst in t.data:
        n = inst.operation.name
        qs = [t.find_bit(q).index for q in inst.qubits]
        if n == "r":
            th, ph = (float(p) for p in inst.operation.params)
            ops.append(CircuitOperation("prx", (names[qs[0]],), {"angle": th, "phase": ph}))
        elif n == "cz":
            ops.append(CircuitOperation("cz", (names[qs[0]], names[qs[1]]), {}))
        elif n == "measure":
            meas[t.find_bit(inst.clbits[0]).index] = names[qs[0]]
        elif n != "barrier":
            raise RuntimeError("unexpected gate " + n)
    order = [meas[i] for i in sorted(meas)]
    ops.append(CircuitOperation("measure", tuple(order), {"key": "m"}))
    return ops, order


def build(design, cm):
    items = []  # (name, N, kind, pattern, qiskit circuit)
    if design == "pilot":
        qc = QuantumCircuit(5, 5); qc.x(0); qc.measure(range(5), range(5))
        items.append(("order_check", 5, "order", -1, qc, 200))
        items.append(("N5_enc_0", 5, "enc", -1, dcqo_circuit(5, THETA), 1000))
        items.append(("N5_ctl_0", 5, "ctl", 0, dcqo_circuit(5, THETA, scramble_rng=np.random.default_rng(1000 + 5 * 100)), 1000))
        return items
    for N in NS:
        for r in range(3):
            items.append((f"N{N}_enc_{r}", N, "enc", -1, dcqo_circuit(N, THETA), 4000))
        for p in range(6):
            items.append((f"N{N}_ctl_{p}", N, "ctl", p, dcqo_circuit(N, THETA, scramble_rng=np.random.default_rng(1000 + N * 100 + p)), 4000))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qc", default="garnet:mock")
    ap.add_argument("--design", default="full", choices=["pilot", "full"])
    ap.add_argument("--acct", default="main")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--tag", default=None)
    a = ap.parse_args()
    if a.qc == "garnet" and not a.go:
        raise SystemExit("real device needs --go")
    client = IQMClient.from_url(URL, quantum_computer=a.qc, token=token(a.acct))
    names, cm = garnet_cmap(client)
    items = build(a.design, cm)
    shots_set = {it[5] for it in items}
    circuits, orders, meta = [], [], []
    for name, N, kind, pat, qc, shots in items:
        best = None
        for s in range(3):
            t = transpile_garnet(qc, cm, seed=s)
            if best is None or t.count_ops().get("cz", 0) < best.count_ops().get("cz", 0):
                best = t
        ops, order = to_iqm(best, names)
        circuits.append(Circuit(name=name, instructions=tuple(ops)))
        orders.append(order)
        meta.append(dict(name=name, N=N, kind=kind, pattern=pat, shots=shots, cz=best.count_ops().get("cz", 0)))
    # one shots value per job: group by shots
    out = dict(qc=a.qc, theta=THETA, design=a.design, jobs=[])
    for shots in sorted(shots_set):
        idx = [i for i, m in enumerate(meta) if m["shots"] == shots]
        t0 = time.time()
        job = client.submit_circuits([circuits[i] for i in idx], shots=shots)
        print("job", job.job_id, "circuits", len(idx), "shots", shots, flush=True)
        job.wait_for_completion()
        counts = client.get_job_measurement_counts(job.job_id)
        info = {}
        try:
            j = client.get_job(job.job_id)
            info = {k: str(getattr(j, k)) for k in ("status", "execution_time", "timeline") if hasattr(j, k)}
        except Exception as e:
            info = {"err": type(e).__name__}
        out["jobs"].append(dict(job_id=str(job.job_id), wall_s=time.time() - t0, info=info, circuits=[
            dict(meta[i], qubits=orders[i], counts=dict(counts[k].counts)) for k, i in enumerate(idx)]))
    RES.mkdir(parents=True, exist_ok=True)
    tag = a.tag or f"{a.qc.replace(':', '_')}_{a.design}"
    (RES / f"hw_{tag}.json").write_text(json.dumps(out))
    print("wrote", f"hw_{tag}.json")


if __name__ == "__main__":
    main()
