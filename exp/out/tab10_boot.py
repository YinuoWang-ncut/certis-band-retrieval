import json, numpy as np
p=r'D:\tmp\pvl_repo_r7\exp\prototype\w12\w12_results.json'
d=json.load(open(p))
rng=np.random.default_rng(20261228)
B=20000
out={}
cells={}
for c in d['cells']:
    key=f"{c['n_l']}:{c['policy']}"
    t=np.array([b['t'] for b in c['batch_detail']],float)
    n=np.array([b['n'] for b in c['batch_detail']],float)
    idx=rng.integers(0,len(t),size=(B,len(t)))
    vals=t[idx].sum(1)/n[idx].sum(1)*1e6
    point=t.sum()/n.sum()*1e6
    lo,hi=np.percentile(vals,[2.5,97.5])
    rh=100*(hi-lo)/2/point
    cells[key]={'n_l':c['n_l'],'policy':c['policy'],'p50':c['lat_p50']*1e6,'mean':point,'lo':lo,'hi':hi,'rh':rh}
    out[key]={'mean_us':round(point,3),'ci_us':[round(lo,3),round(hi,3)],'rh_pct':round(rh,1)}
for nl in [285288,996298,2848615]:
    s=next(c for c in d['cells'] if c['n_l']==nl and c['policy']=='R-always')
    a=next(c for c in d['cells'] if c['n_l']==nl and c['policy']=='CERTIS')
    ts=np.array([b['t'] for b in s['batch_detail']]); ns=np.array([b['n'] for b in s['batch_detail']])
    ta=np.array([b['t'] for b in a['batch_detail']]); na=np.array([b['n'] for b in a['batch_detail']])
    idx=rng.integers(0,len(ts),size=(B,len(ts)))
    rat=(ta[idx].sum(1)/na[idx].sum(1))/(ts[idx].sum(1)/ns[idx].sum(1))
    point=(ta.sum()/na.sum())/(ts.sum()/ns.sum())
    lo,hi=np.percentile(rat,[2.5,97.5]); rh=100*(hi-lo)/2/point
    out[f'ratio_mean:{nl}']={'point':round(point,4),'ci':[round(lo,4),round(hi,4)],'rh_pct':round(rh,1),'p50_ratio':round(a['lat_p50']/s['lat_p50'],4)}
json.dump({'cells':cells,'summary':out},open(r'D:\tmp\pvl_repo_r7\exp\out\tab10_batch_boot_ci.json','w'),indent=1)
for k,v in out.items(): print(k,v)