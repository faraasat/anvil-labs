import os, sys, json, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from common import *
from sweep_design import prefix_circuit
from hw_run import token, to_iqm, URL, RES
from iqm.iqm_client import Circuit, IQMClient
CFG=[(4,8),(5,6),(5,10),(5,14),(6,10),(6,20),(6,30)]
client=IQMClient.from_url(URL,quantum_computer="garnet",token=token("main")); names,cm=garnet_cmap(client)
circs,meta,orders=[],[],[]
for N,K in CFG:
    for kind,i in [("enc",r) for r in range(3)]+[("ctl",p) for p in range(3)]:
        rng=None if kind=="enc" else np.random.default_rng(5000+N*100+K*3+i)
        qc=prefix_circuit(N,-0.005,K,rng); best=min((transpile_garnet(qc,cm,seed=s) for s in range(3)),key=lambda t:t.count_ops().get('cz',0))
        ops,order=to_iqm(best,names); nm=f"N{N}_K{K}_{kind}_{i}"
        circs.append(Circuit(name=nm,instructions=tuple(ops))); orders.append(order); meta.append(dict(name=nm,N=N,K=K,kind=kind,cz=best.count_ops().get('cz',0)))
t0=time.time(); job=client.submit_circuits(circs,shots=4000); print("job",job.job_id,len(circs),flush=True); job.wait_for_completion()
cnt=client.get_job_measurement_counts(job.job_id)
out=dict(job_id=str(job.job_id),wall_s=time.time()-t0,circuits=[dict(m,counts=dict(cnt[i].counts)) for i,m in enumerate(meta)])
(RES/"hw_sweep.json").write_text(json.dumps(out)); print("done",out["wall_s"])
