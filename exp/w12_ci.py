import os, sys, json, time
import numpy as np
HERE = r"D:\tmp\pvl_repo_r7\exp\prototype\w12"
sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\tmp\pvl_repo_r7")
os.chdir(HERE)
import run_w12 as R
import certis as C

_orig_apply = C.Certifier.apply
rec = []
def _wrap(self, corr, *a, **kw):
    out = _orig_apply(self, corr, *a, **kw)
    try:
        rec.append(float(out[-1]))
    except Exception:
        pass
    return out
C.Certifier.apply = _wrap

def pct(xs, q):
    return float(np.percentile(xs, q))

topo = R.load_topology()
grid = [100_000, 350_000, 1_000_000]
n_rules = 1000; pi_c = 0.01; n_batches = 60
mix_main = {"cap_low": 0.55, "pair": 0.40, "rel": 0.05}
out = {}
for n_g in grid:
    seed = 20261104 + n_g % 97
    for pol in ("CERTIS", "R-always", "B-always"):
        t0 = time.time(); rec.clear()
        c = R.run_cell(n_g, topo, seed, n_rules, pi_c, n_batches, pol, mix_main)
        lats = list(rec)
        key = f"{n_g}:{pol}"
        out[key] = dict(n=int(c["n_l"]), p50=float(c["lat_p50"]), mean=float(c["lat_mean"]),
                        n_corr=len(lats), lats=lats,
                        batch_n=[int(b["n"]) for b in c["batch_detail"]],
                        batch_t=[float(b["t"]) for b in c["batch_detail"]],
                        batch_p50=[float(b["p_path"]) for b in c["batch_detail"]])
        print(key, "p50", c["lat_p50"]*1e6, "nlat", len(lats), "sec", round(time.time()-t0,1), flush=True)
with open(r"D:\tmp\pvl_repo_r7\exp\out\w12_ci_raw.json", "w") as f:
    json.dump(out, f)
print("DONE")

