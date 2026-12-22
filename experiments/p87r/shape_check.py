"""Post hoc check of assumption B' (early-success condition) and the two-part shot price.
B': the random-start survival G satisfies G(t) >= 2^(-t/T0) for 0<t<T0 (T0 = median).
Statistic V = max_{t<=T0} [F_n(t) - (1-2^(-t/T0))]; p-value from exponential samples of equal size."""
import csv,sys,json,numpy as np
from collections import defaultdict
D=sys.argv[1]; rng=np.random.default_rng(20261222)
def rows(f): return csv.DictReader(open(f'{D}/{f}'))
def V(t):
    t=np.sort(np.asarray(t,float)); n=len(t); m=(t[(n-1)//2]+t[n//2])/2
    k=np.searchsorted(t,m,side='right'); x=t[:k]
    return float(np.max(np.arange(1,k+1)/n-(1-2.0**(-x/m)))),m
_c={}
def null(n):
    if n not in _c:
        s=rng.exponential(size=(20000,n)); _c[n]=np.array([V(r)[0] for r in s])
    return _c[n]
cells=defaultdict(list); INF=1e18
for r in rows('p87g_runs.csv'):
    if r['arm']=='R': cells['LABS study 1',int(r['N'])].append(INF if r['censored_at_cap_2e9']=='1' else float(r['tts_evaluations']))
for r in rows('p87i_rerun_runs.csv'):
    if r['arm']=='R' and r['master_seed']=='20261219': cells['LABS study 2',int(r['N'])].append(INF if r['censored_at_cap_2e9']=='1' else float(r['tts_primary_evaluations']))
for r in rows('p87j_labs_heldout_runs.csv'):
    if r['arm']=='R': cells['LABS held-out',int(r['N'])].append(float(r['tts1']) if r['status']=='1' else INF)
lc={(r['N'],r['run']):r for r in rows('p87j_labs_blind_longcap_runs.csv') if r['arm']=='R'}
for r in rows('p87j_labs_blind_runs.csv'):
    if r['arm']=='R':
        r=lc.get((r['N'],r['run']),r); cells['LABS blind',int(r['N'])].append(float(r['tts1']) if r['status']=='1' else INF)
for r in rows('p87n_partB_runs.csv'):
    if r['arm']=='R': cells['LABS small',int(r['N'])].append(float(r['tts1']) if r['status']=='1' else INF)
for f,l in (('p87k_maxcut_runs.csv','max cut'),('p87l_spinglass_runs.csv','spin glass')):
    for r in rows(f):
        if r['arm']=='R' and r['kind']=='mts': cells[l,int(r['n'])].append(float(r['tts1']) if r['status']=='1' else INF)
out=[]
for k,t in sorted(cells.items()):
    v,m=V(t)
    if m>=INF/2: print(k,len(t),'median not reached'); continue
    p=float((null(len(t))>=v).mean()); out.append((k,len(t),m,v,p)); print(k,len(t),f'T0={m:.3g} V={v:.3f} p={p:.3f}')
ps=np.array([o[4] for o in out]); print('cells',len(ps),'p<0.05:',(ps<.05).sum(),'min p',ps.min(),'Bonferroni',.05/len(ps),'median V',np.median([o[3] for o in out]))
fs=-2*np.log(np.maximum(ps,1/20000)).sum(); print('Fisher p',(rng.chisquare(2*len(ps),200000)>=fs).mean())
# power against decreasing hazard (Weibull shape k)
for k in (.9,.8,.7,.6,.5):
    q=np.quantile(null(100),.95); print('Weibull',k,'power',np.mean([V(rng.weibull(k,100))[0]>=q for _ in range(3000)]))
# simulation check of the necessity bound and the two-part price
def med(c,S,a,rho,draw,T0,n=400000):
    hit=rng.random(n)<1-np.exp(-S*a); return np.median(S*c+np.where(hit,0,rho*draw(n)))/T0
for name,draw,T0 in (('exp',lambda n:rng.exponential(size=n),np.log(2)),('weib1.5',lambda n:rng.weibull(1.5,n),np.log(2)**(1/1.5)),('weib0.6',lambda n:rng.weibull(.6,n),np.log(2)**(1/.6))):
    a=1e-3; c=T0*a/np.log(2); print(name,'min over S of charged median/T0 at boundary price:',round(min(med(c,S,a,1,draw,T0) for S in (50,100,200,300,400,500,600,690)),3))
a=1e-3;T0=np.log(2)
for rho,S in ((.8,100),(.5,200),(.5,400)):
    c=rho*a*T0/np.log(2)+(1-rho)*T0/S; print('two-part price',rho,S,'median/T0 =',round(med(c,S,a,rho,lambda n:rng.exponential(size=n),T0),3))
print('N  T0  ceiling(us) (1-r)part(us)')
tc=.022
for N,T,r in ((27,4.0e5,.66),(28,1.9e5,1.12),(29,3.9e5,.68),(30,2.8e5,1.10),(31,3.0e5,.78),(32,7.5e5,.91)):
    print(N,T,round(T*tc/1000,2),round((1-.86)*T*tc/1000,2))
