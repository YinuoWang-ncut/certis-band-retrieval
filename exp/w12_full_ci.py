import os,sys,json,time,numpy as np
HERE=r"D:\tmp\pvl_repo_r7\exp\prototype\w12"
sys.path.insert(0,HERE); sys.path.insert(0,r"D:\tmp\pvl_repo_r7")
os.chdir(HERE)
import run_w12 as R
topo=R.load_topology()
out={}
for n_g in (100_000,350_000,1_000_000):
    seed=20261104+n_g%97
    inst,store,rules,stream,rng=R.make(n_g,topo,seed)
    vals=[]
    for i in range(60):
        vals.append(R.measure_full(store,rules,topo))
    a=np.array(vals); rng2=np.random.default_rng(20261228)
    bs=[np.median(a[rng2.integers(0,60,60)]) for _ in range(2000)]
    p=np.median(a); lo,hi=np.percentile(bs,[2.5,97.5]); rh=(hi-lo)/2/p*100
    out[str(n_g)]=dict(us=vals, p50=float(p*1e6), lo=float(lo*1e6),hi=float(hi*1e6), rh=float(rh))
    print(n_g, 'p50 %.1f us CI %.1f-%.1f relhw %.2f%%'%(p*1e6,lo*1e6,hi*1e6,rh), flush=True)
json.dump(out,open(r"D:\tmp\pvl_repo_r7\exp\out\w12_full_ci.json","w"))
