"""Annealing cost in accepted moves and the charged ratios in both units (Section S28). python accepted_moves.py REPO"""
import sys, os; REPO=sys.argv[1]; sys.argv=["x",REPO,"/tmp","smoke"]
import csv, numpy as np, heldout_runs as H
S=os.path.join(REPO,'data',''); q=lambda x,a=-1:np.quantile(x,.5,axis=a,method='inverted_cdf'); rng=np.random.default_rng(1)
acc={N:sum(H.case(("accept",N,r,5000,0))["a"] for r in range(4))/20000 for N in (40,42,44,46)}
print("accepted per sample",acc,{N:a/(40*N) for N,a in acc.items()})
d={}
for r in csv.DictReader(open(S+'p87i_rerun_runs.csv')):
    c=r['censored_at_cap_2e9']=='1'; d.setdefault((int(r['N']),r['master_seed'][-2:],r['arm']),[]).append((1e18 if c else float(r['tts_primary_evaluations']),1e18 if c else float(r['tts_secondary_evaluations'])))
for N,ms in ((40,'18'),(42,'18'),(42,'19'),(44,'18'),(44,'19')):
    P,R=(np.array(d[(N,ms,a)]) for a in('C-SA-DIV','R')); 
    for u,cost in ((0,1e5*(40*N+1)),(1,1e5*acc[N])):
        x,y=P[:,u]+cost,R[:,u]; i=rng.integers(0,100,(10000,100)); j=rng.integers(0,100,(10000,100)); b=q(x[i])/q(y[j]); print(N,ms,'evals' if u==0 else 'moves',"med pool %.3g (search %.3g cost %.3g) R %.3g ratio %.2f (%.2f to %.2f)"%(q(x),q(P[:,u]),cost,q(y),q(x)/q(y),*np.quantile(b,[.025,.975])))
    s=np.array(d[(N,ms,'R')]); f=s[s[:,0]<1e17]; print('  evals per accepted move',np.median(f[:,0]/f[:,1]))
