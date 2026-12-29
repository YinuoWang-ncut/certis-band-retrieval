import json,glob,os,io
import numpy as np
from scipy.optimize import minimize
OUT=r"D:\tmp\pvl_repo_r7\exp\out"
def load():
    runs=[]
    for p in sorted(glob.glob(os.path.join(OUT,"veto_duel_rot_*.json")))+sorted(glob.glob(os.path.join(OUT,"calib_series_*.json"))):
        d=json.load(io.open(p,encoding="utf-8"))
        runs.append(dict(name=os.path.basename(p),n=np.asarray(d["n_scope"],float),k=np.asarray(d["n_band"],float),tR=np.asarray(d["tR"],float),tB=np.asarray(d["tB"],float)))
    return runs
def fit(runs):
    n=np.concatenate([r["n"] for r in runs]); k=np.concatenate([r["k"] for r in runs]); tR=np.concatenate([r["tR"] for r in runs]); tB=np.concatenate([r["tB"] for r in runs])
    def ls(x,y):
        A=np.stack([np.ones_like(x),x],1); sol,*_=np.linalg.lstsq(A,y,rcond=None); return float(sol[0]),float(sol[1])
    FR,cR=ls(n,tR); FB,cB=ls(k,tB); return dict(F_R=FR,c_R=cR,F_B=FB,c_B=cB,kappa=cR/cB,dp=(FB-FR)/cB)
runs=load(); print(len(runs), [len(r["n"]) for r in runs[:3]])
n_all=[];k_all=[];tR_all=[];tB_all=[];m_all=[];pred_all=[];proc_all=[];kap=[];dp=[]
for i,r in enumerate(runs):
    tup=fit([x for j,x in enumerate(runs) if j!=i])
    m=tup["kappa"]*r["n"]-(r["k"]+tup["dp"])
    n_all.append(r["n"]);k_all.append(r["k"]);tR_all.append(r["tR"]);tB_all.append(r["tB"]);m_all.append(m);pred_all.append(m>0);proc_all.append(np.full(len(m),i)); kap.append(tup["kappa"]); dp.append(tup["dp"])
n=np.concatenate(n_all);k=np.concatenate(k_all);tR=np.concatenate(tR_all);tB=np.concatenate(tB_all);m=np.concatenate(m_all);pred=np.concatenate(pred_all);proc=np.concatenate(proc_all)
y=(tB<tR); print("N",len(y),"wins",y.sum(),"predB",pred.sum(),"agree",(pred==y).mean(),"kappa range",min(kap),max(kap),"dp range",min(dp),max(dp))
delta=np.where(pred,tB-tR,0.0); print("sum delta ms",delta.sum()/1e6,"pct",delta.sum()/tR.sum()*100,"cheaper frac",(delta<0).mean(),"worse frac",(delta>0).mean(),"tie frac",(delta==0).mean())
print("m percentiles",np.percentile(m,[0,1,5,10,25,50,75,90,95,99,100])); print("y mean",y.mean())
print("n range",n.min(),n.max(),"k range",k.min(),k.max())
