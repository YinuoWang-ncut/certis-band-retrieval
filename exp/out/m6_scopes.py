import json, statistics, numpy as np
sd=json.load(open(r'D:\tmp\pvl_repo_r7\exp\out\e1_sdud.json'))
dm=json.load(open(r'D:\tmp\pvl_repo_r7\exp\out\e1_dme_boundary.json'))
scopes=[]
for r in dm['rows']:
    n,k=r['n'],r['k']; ratio=r['ratio']; lo=r['B_range'][0]/r['R_range'][1]; hi=r['B_range'][1]/r['R_range'][0]
    meas='B' if ratio<1 else 'R'
    crit='B' if k+dm['boundary']['delta_p'] < dm['boundary']['kappa']*n else 'R'
    cut='B' if k/n<0.25 else 'R'
    scopes.append(dict(programme='DME',scope=r['code'],n=n,k=k,dens=k/n,ratio=ratio,ci=[lo,hi],ci_kind='3-process range',measured=meas,criterion=crit,cutoff=cut))
# group SDUD by code,density
from collections import defaultdict
g=defaultdict(list)
for c in sd['cells']:
    dens=c['dens']  # zero/sparse/dense
    g[(c['code'],dens)].append(c)
for (code,dens),cs in sorted(g.items(), key=lambda x:(x[0][0], {'zero':0,'sparse':1,'dense':2}[x[0][1]])):
    ratios=[c['ratio_med'] for c in cs]; r=statistics.median(ratios)
    lo=min(c['ratio_ci'][0] for c in cs); hi=max(c['ratio_ci'][1] for c in cs)
    n=cs[0]['n']; k=cs[0]['k']; meas='B' if r<1 else 'R'
    crit='B' if any(c.get('crit_band') for c in cs) else 'R'
    cut='B' if k/n<0.25 else 'R'
    scopes.append(dict(programme='SDUD',scope=f'{code}/{dens}',n=n,k=k,dens=k/n,ratio=r,ci=[lo,hi],ci_kind='shape envelope',measured=meas,criterion=crit,cutoff=cut,ambiguous=bool(lo<=1<=hi)))

def excess(pred,meas,r):
    if pred==meas: return 0.0
    return (res:= (1-r) if meas=='B' else (r-1))
for s in scopes:
    s['excess_criterion']=excess(s['criterion'],s['measured'],s['ratio'])
    s['excess_cutoff']=excess(s['cutoff'],s['measured'],s['ratio'])
    s['ok_criterion']=s['criterion']==s['measured']; s['ok_cutoff']=s['cutoff']==s['measured']
summary={
 'n_scopes':len(scopes),
 'criterion_right':sum(s['ok_criterion'] for s in scopes),
 'cutoff_right':sum(s['ok_cutoff'] for s in scopes),
 'mean_excess_criterion':sum(s['excess_criterion'] for s in scopes)/len(scopes),
 'mean_excess_cutoff':sum(s['excess_cutoff'] for s in scopes)/len(scopes),
 'dme_criterion_right':sum(s['ok_criterion'] for s in scopes if s['programme']=='DME'),
 'dme_cutoff_right':sum(s['ok_cutoff'] for s in scopes if s['programme']=='DME'),
 'sdud_criterion_right':sum(s['ok_criterion'] for s in scopes if s['programme']=='SDUD'),
 'sdud_cutoff_right':sum(s['ok_cutoff'] for s in scopes if s['programme']=='SDUD'),
}
# paired bootstrap over scopes for accuracy and excess differences
rng=np.random.default_rng(20261228); B=20000; idx=rng.integers(0,len(scopes),(B,len(scopes)))
okc=np.array([s['ok_criterion'] for s in scopes],float); okk=np.array([s['ok_cutoff'] for s in scopes],float)
ec=np.array([s['excess_criterion'] for s in scopes]); ek=np.array([s['excess_cutoff'] for s in scopes])
diff_acc=okc[idx].mean(1)-okk[idx].mean(1); diff_reg=ek[idx].mean(1)-ec[idx].mean(1)
summary['acc_diff_ci']=[float(np.percentile(diff_acc,2.5)),float(np.percentile(diff_acc,97.5))]
summary['regret_saving_ci']=[float(np.percentile(diff_reg,2.5)),float(np.percentile(diff_reg,97.5))]
json.dump(dict(summary=summary,scopes=scopes),open(r'D:\tmp\pvl_repo_r7\exp\out\m6_scopes.json','w'),indent=1)
print(json.dumps(summary,indent=1))
for s in scopes: print(s['programme'],s['scope'],round(s['ratio'],3),[round(x,3) for x in s['ci']],s['measured'],s['criterion'],s['cutoff'],round(s['excess_criterion'],3),round(s['excess_cutoff'],3))