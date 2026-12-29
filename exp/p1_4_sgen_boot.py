#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P1-4: cell bootstrap for the second-generator criterion table (340 cells).

Reads exp/out/second_generator_criterion.json (cells with r, b, measured and
the verdict of each rule) and resamples the 340 (n, k, instance) cells with
replacement.  Reports accuracy and regret for the fitted criterion and for
cutoff 0.25, their difference, and the discordant pair counts.

Regret of a rule = sum over cells where the rule is wrong of |t_B - t_R|,
as a percentage of sum t_R (the definition in second_generator_criterion.py).
Cells share the fitted timings of their instance (one fit of (kappa, dp) on a
verification-only sweep) and three instances share one generator, so the
interval is a cell-level descriptive interval, not a sampling interval over
independent units.

Writes exp/out/p1_4_sgen_boot.json.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
d = json.load(open(os.path.join(OUT, "second_generator_criterion.json"), encoding="utf-8"))
cells = d["cells"]
N = len(cells)

okc = np.array([c["criterion_ok"] for c in cells], float)
okt = np.array([c["cutoff_ok"] for c in cells], float)
r = np.array([c["r"] for c in cells], float)
b = np.array([c["b"] for c in cells], float)
err = np.abs(b - r)
badc = np.where(okc > 0, 0.0, err)
badt = np.where(okt > 0, 0.0, err)

print("cells", N, "criterion right", int(okc.sum()), "cutoff right", int(okt.sum()))
print("criterion regret %.2f%%, cutoff regret %.2f%%"
      % (100 * badc.sum() / r.sum(), 100 * badt.sum() / r.sum()))

rng = np.random.default_rng(20261229)
B = 20000
idx = rng.integers(0, N, (B, N))
acc_c = okc[idx].mean(1)
acc_t = okt[idx].mean(1)
reg_c = 100 * badc[idx].sum(1) / r[idx].sum(1)
reg_t = 100 * badt[idx].sum(1) / r[idx].sum(1)
diff = acc_c - acc_t
rdiff = reg_t - reg_c  # positive: criterion cheaper (lower regret)

def ci(x):
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]

out = dict(n_cells=int(N), b_resamples=B,
           criterion=dict(right=int(okc.sum()), acc=float(okc.mean()),
                          acc_ci=ci(acc_c), regret_pct=float(100 * badc.sum() / r.sum()),
                          regret_ci=ci(reg_c)),
           cutoff=dict(right=int(okt.sum()), acc=float(okt.mean()),
                       acc_ci=ci(acc_t), regret_pct=float(100 * badt.sum() / r.sum()),
                       regret_ci=ci(reg_t)),
           acc_diff=float((okc - okt).mean()), acc_diff_ci=ci(diff),
           regret_saving_pct=float(100 * (badt.sum() - badc.sum()) / r.sum()),
           regret_saving_ci=ci(rdiff),
           discordant_b=int(sum(1 for c in cells if c["criterion_ok"] and not c["cutoff_ok"])),
           discordant_c=int(sum(1 for c in cells if c["cutoff_ok"] and not c["criterion_ok"])))
json.dump(out, open(os.path.join(OUT, "p1_4_sgen_boot.json"), "w", encoding="utf-8"), indent=1)
for k, v in out.items():
    print(k, v)