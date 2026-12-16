import os, sys, json, math
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from numba import njit
from pathlib import Path
from common import labs_energy, dcqo_circuit
from qiskit.quantum_info import Statevector
ROOT=Path(__file__).resolve().parents[2]; RES=ROOT/"results/p87b"
hw=json.load(open(RES/"hw_full.json")); circ=[c for j in hw["jobs"] for c in j["circuits"]]
@njit(cache=True)
def en(s,N):
    e=0
    for k in range(1,N):
        c=0
        for i in range(N-k): c+=s[i]*s[i+k]
        e+=c*c
    return e
@njit(cache=True)
def wmts(pop,N,Eo,cap,seed):
    """pop: K x N of +-1. returns TTS (evaluations until Eo first seen), cap if not."""
    np.random.seed(seed); K=pop.shape[0]; ev=0; E=np.empty(K,np.int64)
    for k in range(K):
        E[k]=en(pop[k],N); ev+=1
        if E[k]==Eo: return ev
    while ev<cap:
        c=pop[np.random.randint(K)].copy()
        for i in range(N):
            if np.random.rand()<1.0/N: c[i]=-c[i]
        ec=en(c,N); ev+=1
        if ec==Eo: return ev
        tabu=np.zeros(N,np.int64)
        for step in range(1,4):
            best=-1; be=1<<60
            for i in range(N):
                c[i]=-c[i]; e2=en(c,N); ev+=1
                if e2==Eo: return ev
                c[i]=-c[i]
                if (tabu[i]<=step or e2<ec) and e2<be: be=e2; best=i
            if best<0: break
            c[best]=-c[best]; ec=be; tabu[best]=step+2
        j=np.random.randint(K); pop[j]=c; E[j]=ec
    return cap
@njit(cache=True)
def sa1(N,seed,s):
    np.random.seed(seed); b=40*N; e=en(s,N)
    for t in range(b):
        T=2.0*(0.1)**(t/(b-1)); i=np.random.randint(N); s[i]=-s[i]; e2=en(s,N)
        if e2<=e or np.random.rand()<math.exp((e-e2)/T): e=e2
        else: s[i]=-s[i]
def dec(c,N):
    p=np.zeros(1<<N)
    for k,v in c.items(): p[sum(int(ch)<<i for i,ch in enumerate(k))]+=v
    return p
def to_pm(idx,N): return (1-2*((idx[:,None]>>np.arange(N))&1)).astype(np.int64)
K,REPS,CAP,B=10,2000,2000,2000; rng=np.random.default_rng(20261217); out={}
for N in [5,6,7,8]:
    x=np.arange(1<<N); E=labs_energy(((x[:,None]>>np.arange(N))&1)); Eo=int(E.min())
    pools={}
    for kind in ("enc","ctl"):
        p=sum(dec(c["counts"],N) for c in circ if c["N"]==N and c["kind"]==kind); pools[kind]=p/p.sum()
    pools["ideal"]=np.abs(Statevector(dcqo_circuit(N,-0.005,measure=False)).data)**2
    pools["unif"]=np.full(1<<N,1/(1<<N))
    res={}
    for name,p in list(pools.items())+[("sa",None)]:
        tts=np.empty(REPS)
        for r in range(REPS):
            if p is None:
                pop=np.empty((K,N),np.int64)
                for k in range(K):
                    s=np.where(rng.random(N)<0.5,1,-1).astype(np.int64); sa1(N,int(rng.integers(1<<30)),s); pop[k]=s
            else:
                # finite pools: draw K shots without replacement from the shot list (counts*total) for device arms; i.i.d. for exact arms
                if name in ("enc","ctl"):
                    tot={"enc":12000,"ctl":24000}[name]; cnt=np.round(p*tot).astype(int); shots=np.repeat(x,cnt); idx=rng.choice(shots,K,replace=False)
                else: idx=rng.choice(x,K,p=p/p.sum())
                pop=to_pm(idx,N)
            tts[r]=wmts(pop,N,Eo,CAP,int(rng.integers(1<<30)))
        res[name]=tts
    u=res["unif"]; row={}
    for name,t in res.items():
        med=float(np.median(t)); ratios=[]
        for _ in range(B):
            a=rng.integers(0,REPS,REPS); b=rng.integers(0,REPS,REPS); ratios.append(np.median(t[a])/np.median(u[b]))
        row[name]=dict(median=med,mean=float(t.mean()),share_first_eval_hit=float((t<=K).mean()),ratio_to_unif=float(med/np.median(u)),ci=[float(np.percentile(ratios,2.5)),float(np.percentile(ratios,97.5))],capped=float((t>=CAP).mean()))
    out[N]=dict(Eo=Eo,arms=row); print(N,{k:(v["median"],round(v["ratio_to_unif"],2),[round(c,2) for c in v["ci"]],round(v["share_first_eval_hit"],2)) for k,v in row.items()},flush=True)
json.dump(out,open(RES/"p87c_part2.json","w"),indent=1)
