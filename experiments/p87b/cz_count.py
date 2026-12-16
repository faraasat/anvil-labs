import os, json, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from iqm.iqm_client import IQMClient
tok=[l.strip().split("=",1)[1] for l in open(os.path.expanduser("~/.iqm/iqm.env")) if l.startswith("IQM_TOKEN=")][0]
c=IQMClient.from_url("https://resonance.iqm.tech",quantum_computer="garnet",token=tok)
names,cm=garnet_cmap(c)
out={}
for N in [4,5,6,7,8,9,10]:
    qc=dcqo_circuit(N,0.1)
    best=None
    for s in range(3):
        t=transpile_garnet(qc,cm,seed=s)
        ops=t.count_ops()
        if best is None or ops.get('cz',0)<best['cz']: best=dict(cz=ops.get('cz',0),r=ops.get('r',0),depth=t.depth())
    best['terms']=len(eq7_terms(N)); out[N]=best; print(N,best,flush=True)
json.dump(out,open(os.path.join(os.path.dirname(__file__),'cz_count.json'),'w'))
