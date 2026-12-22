import csv,numpy as np
import sys; D=sys.argv[1].rstrip('/')+'/'; I=1e18; d={}
def add(a,n,v): d.setdefault((a,n),[]).append(v)
for r in csv.DictReader(open(D+'p87g_runs.csv')):
    a={'R':'R','C-SA-DIV':'P'}.get(r['arm'])
    if a and int(r['N'])<=46: add(a,int(r['N']),I if r['censored_at_cap_2e9']=='1' else float(r['tts_evaluations']))
for r in csv.DictReader(open(D+'p87i_rerun_runs.csv')):
    if r['master_seed']=='20261219': add({'R':'R','C-SA-DIV':'P'}[r['arm']],int(r['N']),I if r['censored_at_cap_2e9']=='1' else float(r['tts_primary_evaluations']))
for f in ('p87j_labs_heldout_runs.csv','p87j_labs_blind_runs.csv'):
    for r in csv.DictReader(open(D+f)):
        a={'R':'R','SADIV':'P'}.get(r['arm'])
        if a: add(a,int(r['N']),float(r['tts1']) if r['status']=='1' else I)
num=den=0
from math import sqrt
O=E=Va=0
for n in (40,41,42,43,44,45,46):
    R=np.array(d['R',n]); P=np.array(d['P',n]); Q=P[P>100]
    a,b=(R<=1e7).sum(),(Q<=1e7).sum(); print(n,'random',len(R),a,round(a/len(R),3),'| non-optimal pools',len(Q),b,round(b/len(Q),3))
    m=a+b; T=len(R)+len(Q); O+=b; E+=m*len(Q)/T; Va+=m*(T-m)*len(R)*len(Q)/T**2/(T-1)
    num+=b*(len(R)-a)/T; den+=a*(len(Q)-b)/T
print('Mantel-Haenszel OR',num/den,'z',(O-E)/sqrt(Va)); se=abs(np.log(num/den))/abs((O-E)/sqrt(Va)); print('CI',np.exp(np.log(num/den)-1.96*se),np.exp(np.log(num/den)+1.96*se))
