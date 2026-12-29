exec(open(r'D:\tmp\pvl_repo_r7\exp\p2_1_probe.py').read().split("n=np.concatenate")[0])
# reload and build as before
n_all=[];k_all=[];tR_all=[];tB_all=[];m_all=[];pred_all=[];proc_all=[]
for i,r in enumerate(runs):
    tup=fit([x for j,x in enumerate(runs) if j!=i])
    m=tup["kappa"]*r["n"]-(r["k"]+tup["dp"])
    n_all.append(r["n"]);k_all.append(r["k"]);tR_all.append(r["tR"]);tB_all.append(r["tB"]);m_all.append(m);pred_all.append(m>0);proc_all.append(np.full(len(m),i))
n=np.concatenate(n_all); k=np.concatenate(k_all); tR=np.concatenate(tR_all); tB=np.concatenate(tB_all); m=np.concatenate(m_all); pred=np.concatenate(pred_all); proc=np.concatenate(proc_all); x=m/n; y=tB<tR
print("x quantiles",np.percentile(x,[0,1,5,10,25,50,75,90,95,99,100]))
print("ties tB==tR",int((tB==tR).sum()))
bins=[-1,-0.08,-0.04,-0.02,-0.005,0,0.005,0.02,0.04,0.08,1]
for a,b in zip(bins[:-1],bins[1:]):
    mask=(x>a)&(x<=b) if a!=-1 else (x<=b)
    if mask.sum(): print(a,b,int(mask.sum()),round(float(y[mask].mean()),3))
print("delta stats")
delta=np.where(pred,tB-tR,0.0)
print("min max",delta.min()*1e6,delta.max()*1e6,"sum us",delta.sum()*1e6)
for q in [0,1,5,10,25,50,75,90,95,99,100]: print(q,np.percentile(delta*1e6,q))
neg=delta<0; pos=delta>0
print("neg",neg.sum(),delta[neg].sum()*1e6,"median",np.median(delta[neg])*1e6)
print("pos",pos.sum(),delta[pos].sum()*1e6,"median",np.median(delta[pos])*1e6)
