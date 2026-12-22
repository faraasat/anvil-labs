import csv,sys,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D,RUNS,O=sys.argv[1:4]; INF=1e18; rows=lambda f:csv.DictReader(open(f'{D}/{f}'))
pl,wk,nw={}, {}, {}
lc={(r['N'],r['run']):r for r in rows('p87j_labs_blind_longcap_runs.csv') if r['arm']=='R'}
for r in rows('p87j_labs_blind_runs.csv'):
    if r['arm']=='R': r=lc.get((r['N'],r['run']),r); pl.setdefault(int(r['N']),[]).append(float(r['tts1']) if r['status']=='1' else INF)
for r in rows('p87j_labs_heldout_runs.csv'):
    if r['arm']=='R': pl.setdefault(int(r['N']),[]).append(float(r['tts1']) if r['status']=='1' else INF)
for r in rows('p87j_walk_scaling_runs.csv'): wk.setdefault(int(r['N']),[]).append(float(r['tts']))
for r in csv.DictReader(open(RUNS)): nw.setdefault(int(r['N']),[]).append(float(r['tts']) if r['status']=='1' else INF)
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
f,ax=plt.subplots(2,2,figsize=(7,5.2),sharex=True,sharey=True)
for a,n,cap in zip(ax.flat,(41,42,44,45),(6e9,2e9,2e9,6e9)):
    for d,c,ls,l in ((pl,'#b3422f','-','random start'),(nw,'#1f5fa8','-','random start, restarted every $10^7$'),(wk,'#555555','--','self-avoiding walk')):
        t=np.sort(d[n]); m=len(t); k=t<INF; end=cap if d is pl else 2e9
        a.step(np.r_[1e5,t[k],end],np.r_[0,np.arange(1,m+1)[k]/m,k.sum()/m],where='post',color=c,ls=ls,lw=1.6,label=l)
    a.axhline(.5,color='#bbbbbb',lw=.7); a.set_xscale('log'); a.set_xlim(3e5,8e9); a.set_ylim(0,1.02); a.set_title(f'N = {n}',fontsize=9)
for a in ax[1]: a.set_xlabel('evaluations')
for a in ax[:,0]: a.set_ylabel('share of runs at the optimum')
h,l=ax[0,0].get_legend_handles_labels(); f.legend(h,l,loc='lower center',ncol=3,frameon=False,fontsize=8.5); f.tight_layout(rect=(0,.05,1,1)); f.savefig(O,dpi=200)
