#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P1-1 path B: fit (kappa, delta_p) on a dev split of the 25 external scopes
by grid search (minimise dev misclassifications) and score it on held-out
clusters.

Units are NDC codes (Medicaid SDUD) and DME codes; no scope of a cluster
appears on both sides.

Primary split (fixed by rule, not by score):
  dev  = the four SDUD NDCs with the smallest codes (12 scopes) + A6534
         (the DME code with the smallest n)                  -> 5 clusters, 13 scopes
  test = the other three SDUD NDCs (9 scopes) + A6533, A6530, A4238
                                                            -> 6 clusters, 12 scopes
Grid: kappa 0.02-0.70 step 0.001, delta_p 0-800 step 1.  Ambiguous scopes
(95% interval spans 1) are not scored.  The zero-miss region is reported in
full; its centre (element-wise median of the feasible grid points) is the
chosen tuple.  Every point of the region is also scored on test, so the
out-of-sample range is reported next to the centre.

Secondary check: leave-one-cluster-out over the 11 clusters.

Writes exp/out/p1_1_path_b.json.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
d = json.load(open(os.path.join(OUT, "m6_scopes.json"), encoding="utf-8"))

sc = []
for s in d["scopes"]:
    code = s["scope"].split("/")[0] if s["programme"] == "SDUD" else s["scope"]
    lo, hi = float(s["ci"][0]), float(s["ci"][1])
    sc.append(dict(prog=s["programme"], code=code, scope=s["scope"], n=float(s["n"]),
                   k=float(s["k"]), ratio=float(s["ratio"]), ci=[lo, hi],
                   measured=s["measured"],
                   opti=("B" if hi < 1 else ("R" if lo > 1 else None))))

KC = np.round(np.arange(0.02, 0.70, 0.001), 4)
DC = np.round(np.arange(0.0, 800.0, 1.0), 1)
RES = {}

def verdict(kap, dp, s):
    return "B" if s["k"] + dp < kap * s["n"] else "R"


def excess(pred, s):
    if s["opti"] == "amb":
        return None
    if pred == s["opti"]:
        return 0.0
    return (1.0 - s["ratio"]) if s["opti"] == "B" else (s["ratio"] - 1.0)


def grid(train):
    tr = [s for s in train if s["opti"] is not None]
    miss = np.zeros((len(KC), len(DC)), dtype=np.int16)
    for i, kap in enumerate(KC):
        for j, dp in enumerate(DC):
            miss[i, j] = sum(verdict(kap, dp, s) != s["opti"] for s in tr)
    return miss, tr


# ---------------- primary split ----------------
sdud = sorted({s["code"] for s in sc if s["prog"] == "SDUD"})
dev_sdud = sdud[:4]
dme_small = min((s for s in sc if s["prog"] == "DME"), key=lambda x: x["n"])["code"]
dev_codes = set(dev_sdud) | {dme_small}
dev = [s for s in sc if s["code"] in dev_codes]
test = [s for s in sc if s["code"] not in dev_codes]
miss, tr = grid(dev)
m0 = int(miss.min())
ii, jj = np.where(miss == m0)
cand = np.array([[KC[i], DC[j]] for i, j in zip(ii, jj)])
kap_c, dp_c = float(np.median(cand[:, 0])), float(np.median(cand[:, 1]))

te = [s for s in test if s["opti"] is not None]
def acc(kap, dp, rows):
    return sum(verdict(kap, dp, s) == s["opti"] for s in rows)

ok_c = acc(kap_c, dp_c, te)
ok_frozen = acc(0.21433178912801265, 127.39693895502255, te)
ok_cut = sum((("B" if s["k"] / s["n"] < 0.25 else "R") == s["opti"]) for s in te)
# range over the feasible region
ok_range = np.array([acc(KC[i], DC[j], te) for i, j in zip(ii, jj)])
print("dev clusters", sorted(dev_codes), "scopes", len(dev), "decisive", len(tr))
print("test clusters", sorted({s["code"] for s in test}), "scopes", len(test), "decisive", len(te))
print("zero-miss region: kappa [%.3f, %.3f], delta_p [%.0f, %.0f], grid points %d"
      % (cand[:, 0].min(), cand[:, 0].max(), cand[:, 1].min(), cand[:, 1].max(), len(cand)))
print("centre kappa %.4f delta_p %.0f -> test %d/%d | frozen %d/%d | cutoff %d/%d | region range %d..%d"
      % (kap_c, dp_c, ok_c, len(te), ok_frozen, len(te), ok_cut, len(te), ok_range.min(), ok_range.max()))

def mean_excess(kap, dp, rows):
    v = [excess(verdict(kap, dp, s), s) for s in rows]
    v = [x for x in v if x is not None]
    return float(np.mean(v)) if v else 0.0

# scope bootstrap on the test split for acc diff (criterion centre - cutoff) and regret/excess saving
rng = np.random.default_rng(20261229)
rows = te
boots = []
for _ in range(4000):
    idx = rng.integers(0, len(rows), len(rows))
    bs = [rows[i] for i in idx]
    a = acc(kap_c, dp_c, bs); b = sum((("B" if s["k"] / s["n"] < 0.25 else "R") == s["opti"]) for s in bs)
    boots.append((a - b) / len(bs))
print("test acc diff %+.3f CI [%+.3f, %+.3f]" % ((ok_c - ok_cut) / len(te),
      np.percentile(boots, 2.5), np.percentile(boots, 97.5)))
print("mean excess: centre %.4f, cutoff %.4f, frozen %.4f" % (
    mean_excess(kap_c, dp_c, te),
    float(np.mean([excess(("B" if s["k"] / s["n"] < 0.25 else "R"), s) for s in te])),
    mean_excess(0.21433178912801265, 127.39693895502255, te)))

# ---------------- leave-one-cluster-out ----------------
clusters = sorted({s["code"] for s in sc})
loco = []
for c in clusters:
    trn = [s for s in sc if s["code"] != c]
    tst = [s for s in sc if s["code"] == c and s["opti"] is not None]
    mm, trr = grid(trn)
    mi = int(mm.min())
    a, b = np.where(mm == mi)
    cc = np.array([[KC[i], DC[j]] for i, j in zip(a, b)])
    kc, dc = float(np.median(cc[:, 0])), float(np.median(cc[:, 1]))
    o = acc(kc, dc, tst)
    cut = sum((("B" if s["k"] / s["n"] < 0.25 else "R") == s["opti"]) for s in tst)
    rng_s = np.array([acc(KC[i], DC[j], tst) for i, j in zip(a, b)])
    loco.append(dict(cluster=c, kappa=kc, delta_p=dc, dev_misses=mi, n_train=len(trr),
                     n_cand=len(cc), test_right=o, test_n=len(tst), cutoff_right=cut,
                     region_min=int(rng_s.min()), region_max=int(rng_s.max())))
    print("LOCO %-12s k=%.3f dp=%.0f devmiss %d | test %d/%d cutoff %d/%d (region %d..%d)"
          % (c, kc, dc, mi, o, len(tst), cut, len(tst), rng_s.min(), rng_s.max()))
tot = sum(x["test_right"] for x in loco); ntot = sum(x["test_n"] for x in loco)
totcut = sum(x["cutoff_right"] for x in loco)
print("LOCO total centre-rule %d/%d vs cutoff %d/%d" % (tot, ntot, totcut, ntot))
print("LOCO region worst/best %d/%d" % (sum(x["region_min"] for x in loco), sum(x["region_max"] for x in loco)))

out = dict(split=dict(dev_clusters=sorted(dev_codes), test_clusters=sorted({s["code"] for s in test}),
                      dev_scopes=[s["scope"] for s in dev], test_scopes=[s["scope"] for s in test]),
           grid=dict(kappa=[float(KC[0]), float(KC[-1]), 0.001], delta_p=[0.0, 800.0, 1.0]),
           region=dict(kappa=[float(cand[:, 0].min()), float(cand[:, 0].max())],
                       delta_p=[float(cand[:, 1].min()), float(cand[:, 1].max())], n_points=int(len(cand))),
           centre=dict(kappa=kap_c, delta_p=dp_c, test_right=int(ok_c), test_n=len(te)),
           frozen=dict(test_right=int(ok_frozen)), cutoff=dict(test_right=int(ok_cut)),
           region_test_right=[int(ok_range.min()), int(ok_range.max())],
           test_acc_diff_ci=[float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
           mean_excess=dict(centre=mean_excess(kap_c, dp_c, te),
                            cutoff=float(np.mean([excess(("B" if s["k"] / s["n"] < 0.25 else "R"), s) for s in te])),
                            frozen=mean_excess(0.21433178912801265, 127.39693895502255, te)),
           loco=loco, loco_total=dict(right=int(tot), n=int(ntot), cutoff=int(totcut),
                                      region_min=int(sum(x["region_min"] for x in loco)),
                                      region_max=int(sum(x["region_max"] for x in loco))))
json.dump(out, open(os.path.join(OUT, "p1_1_path_b.json"), "w", encoding="utf-8"), indent=1)
print("wrote", os.path.join(OUT, "p1_1_path_b.json"))