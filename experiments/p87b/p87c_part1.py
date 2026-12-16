import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from numba import njit
from pathlib import Path
from common import *
from iqm.iqm_client import IQMClient
ROOT=Path(__file__).resolve().parents[2]; RES=ROOT/"results/p87b"
S=json.load(open(RES/"summary.json"))
tok=[l.strip().split("=",1)[1] for l in open(os.path.expanduser("~/.iqm/iqm.env")) if l.startswith("IQM_TOKEN=")][0]
cl=IQMClient.from_url("https://resonance.iqm.tech",quantum_computer="garnet",token=tok); names,cm=garnet_cmap(cl)
@njit(cache=True)
def en(s,N):
    e=0
    for k in range(1,N):
        c=0
        for i in range(N-k): c+=s[i]*s[i+k]
        e+=c*c
    return e
@njit(cache=True)
def sa(N,reps,seed,Eo):
    np.random.seed(seed); hit=0
    for _ in range(reps):
        s=np.where(np.random.rand(N)<0.5,1,-1); e=en(s,N); b=40*N
        for t in range(b):
            T=2.0*(0.1)**(t/(b-1)); i=np.random.randint(N); s[i]=-s[i]; e2=en(s,N)
            if e2<=e or np.random.rand()<math.exp((e-e2)/T): e=e2
            else: s[i]=-s[i]
        if e==Eo: hit+=1
    return hit/reps
rows=[]
for N in range(10,21):
    qc=dcqo_circuit(N,-0.002); t0=time.time()
    cz=min(transpile(qc,basis_gates=["r","cz"],coupling_map=cm,optimization_level=1,seed_transpiler=s).count_ops().get('cz',0) for s in range(3))
    x=np.arange(1<<N); bits=(x[:,None]>>np.arange(N))&1; E=labs_energy(bits); Eo=E.min(); pU=float((E==Eo).mean())
    reps=1000 if N<=13 else 400; psa=sa(N,reps,N,int(Eo))
    r=S["noiseless_scaling"][str(N)]["-0.002"][1]; g=S["noiseless_scaling"][str(N)]["-0.002"][0]
    row=dict(N=N,cz=cz,Eo=int(Eo),pU=pU,r_ideal=r,g_ideal=g,P_SA=psa,r_SA=psa/pU,sa_reps=reps,c50=math.log(2)/cz,rho_star=r*pU/(psa/(40*N)) if psa>0 else None)
    for c in (0.018,0.02,0.03):
        lam=math.exp(-c*cz); row[f"lam_{c}"]=lam; row[f"r_noisy_{c}"]=1+lam*(r-1)
    rows.append(row); print({k:(round(v,4) if isinstance(v,float) else v) for k,v in row.items()},round(time.time()-t0),flush=True)
json.dump(rows,open(RES/"p87c_part1.json","w"),indent=1)
