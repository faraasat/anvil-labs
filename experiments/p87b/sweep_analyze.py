import os, sys, json, itertools
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from pathlib import Path
from common import labs_energy
ROOT=Path(__file__).resolve().parents[2]; RES=ROOT/"results/p87b"
sd=json.load(open(Path(__file__).parent/"sweep_design.json")); hw=json.load(open(RES/"hw_sweep.json")); full=json.load(open(RES/"summary.json"))
rows=[]
def dec(c,N):
    p=np.zeros(1<<N)
    for k,v in c.items(): p[sum(int(ch)<<i for i,ch in enumerate(k))]+=v
    return p
def gstat(cs,N,E):
    n=sum(sum(c["counts"].values()) for c in cs); p=sum(dec(c["counts"],N) for c in cs)/n
    m=(p*E).sum(); v=(p*E.astype(float)**2).sum()-m**2; return (E.mean()-m)/E.std(), np.sqrt(v/n)/E.std()
for key,d in sd.items():
    if (d["N"],d["K"]) in [(5,20),(6,40)]: continue
    N,K=d["N"],d["K"]; allb=np.array(list(itertools.product([0,1],repeat=N))); E=labs_energy(np.array([[ (i>>q)&1 for q in range(N)] for i in range(1<<N)]))
    enc=[c for c in hw["circuits"] if c["N"]==N and c["K"]==K and c["kind"]=="enc"]; ctl=[c for c in hw["circuits"] if c["N"]==N and c["K"]==K and c["kind"]=="ctl"]
    ge,se=gstat(enc,N,E); gc,sc=gstat(ctl,N,E); rows.append(dict(N=N,K=K,cz=d["cz"],g_nl=d["g_noiseless"],g_hw=ge,se=se,g_ctl=gc,se_c=sc,z=(ge-gc)/np.hypot(se,sc)))
for N,cz in [(5,56),(6,128)]:
    p=full["per_N"][str(N)]; rows.append(dict(N=N,K=20 if N==5 else 40,cz=cz,g_nl=p["g_noiseless"],g_hw=p["g_hw"],se=p["se_hw"],g_ctl=p["g_ctl"],se_c=p["se_ctl"],z=p["z_enc_vs_ctl"]))
rows.sort(key=lambda r:r["cz"])
for r in rows: r["ret"]=r["g_hw"]/r["g_nl"]; r["se_ret"]=r["se"]/r["g_nl"]; print({k:round(v,3) for k,v in r.items()})
use=[r for r in rows if r["g_nl"]>=0.1 and r["z"]>=3 and r["ret"]>0]
x=np.array([r["cz"] for r in use]); y=np.log([r["ret"] for r in use]); w=1/np.array([r["se_ret"]/r["ret"] for r in use])**2
A=np.vstack([x,np.ones_like(x)]).T; W=np.diag(w); cov=np.linalg.inv(A.T@W@A); b=cov@A.T@W@y
print("points",len(use),"slope per CZ",b[0],"+-",np.sqrt(cov[0,0]),"retention at 0 CZ",np.exp(b[1]))
json.dump(dict(rows=rows,fit=dict(n=len(use),slope=b[0],se=float(np.sqrt(cov[0,0])),intercept=b[1])),open(RES/"sweep_summary.json","w"),indent=1)
