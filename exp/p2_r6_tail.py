#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R6 (r70 P2): tail aggregate by scope size n on the same 23-process
leave-one-process-out replay as p2_1_calibration.py.

Buckets (events): n < n0 (594); 594 <= n < 1,005 (2*n0); 1,005 <= n < 2,000;
n >= 2,000.  For each: decisions, share of sum T_R, criterion net
sum(T_chosen - T_R) as % of the bucket's T_R, always-band net, criterion
admit rate, band-win rate.  Process-cluster bootstrap (2,000 resamples of the
23 processes) gives 95% CIs on the net percentages.  Also reports the
n >= 1,005 split (the "tail" reading).

Output: exp/out/p2_r6_tail.json
"""
import glob
import io
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

BUCKETS = [(0.0, 594.0, "n<594"),
           (594.0, 1005.0, "594-1005"),
           (1005.0, 2000.0, "1005-2000"),
           (2000.0, np.inf, "n>=2000")]
TAIL = [(0.0, 1005.0, "n<1005"), (1005.0, np.inf, "n>=1005")]


def load_runs():
    runs = []
    paths = (sorted(glob.glob(os.path.join(OUT, "veto_duel_rot_*.json"))) +
             sorted(glob.glob(os.path.join(OUT, "calib_series_*.json"))))
    for p in paths:
        d = json.load(io.open(p, encoding="utf-8"))
        runs.append((np.asarray(d["n_scope"], float),
                     np.asarray(d["n_band"], float),
                     np.asarray(d["tR"], float),
                     np.asarray(d["tB"], float)))
    return runs


def fit_tuple(runs):
    n = np.concatenate([r[0] for r in runs])
    k = np.concatenate([r[1] for r in runs])
    tR = np.concatenate([r[2] for r in runs])
    tB = np.concatenate([r[3] for r in runs])

    def ls(x, y):
        A = np.stack([np.ones_like(x), x], 1)
        sol, *_ = np.linalg.lstsq(A, y, rcond=None)
        return float(sol[0]), float(sol[1])

    FR, cR = ls(n, tR)
    FB, cB = ls(k, tB)
    return cR / cB, (FB - FR) / cB


def main():
    runs = load_runs()
    assert len(runs) == 23
    N, K, TR, TB, P, PROC = [], [], [], [], [], []
    for i, r in enumerate(runs):
        kappa, dp = fit_tuple([x for j, x in enumerate(runs) if j != i])
        m = kappa * r[0] - (r[1] + dp)
        N.append(r[0]); K.append(r[1]); TR.append(r[2]); TB.append(r[3])
        P.append(m > 0); PROC.append(np.full(len(m), i, dtype=int))
    n = np.concatenate(N); k = np.concatenate(K)
    tR = np.concatenate(TR); tB = np.concatenate(TB)
    predB = np.concatenate(P); proc = np.concatenate(PROC)
    assert len(n) == 13800
    y = tB < tR
    net = np.where(predB, tB - tR, 0.0)
    netB = tB - tR

    def summarize(buckets, mask_list, arrays):
        out = []
        for (lo, hi, lab) in buckets:
            mask = (arrays["n"] >= lo) & ((arrays["n"] < hi) if np.isfinite(hi) else True)
            sR = arrays["tR"][mask].sum()
            out.append(dict(label=lab, n_decisions=int(mask.sum()),
                            share_T_R_pct=float(sR / arrays["tR"].sum() * 100),
                            net_pct=float(arrays["net"][mask].sum() / sR * 100) if sR > 0 else None,
                            always_B_pct=float(arrays["netB"][mask].sum() / sR * 100) if sR > 0 else None,
                            admit_pct=float(arrays["predB"][mask].mean() * 100) if mask.any() else None,
                            win_pct=float(arrays["y"][mask].mean() * 100) if mask.any() else None))
        return out

    arr = dict(n=n, tR=tR, net=net, netB=netB, predB=predB, y=y)
    buckets = summarize(BUCKETS, None, arr)
    tail = summarize(TAIL, None, arr)

    # process-cluster bootstrap
    rng = np.random.default_rng(20261229)
    per = []
    for i in range(23):
        m = proc == i
        per.append(dict(n=n[m], tR=tR[m], net=net[m], netB=netB[m]))
    B = 2000
    boot = {lab: [] for (_, _, lab) in BUCKETS + TAIL}
    for _ in range(B):
        idx = rng.integers(0, 23, 23)
        bn = np.concatenate([per[j]["n"] for j in idx])
        btR = np.concatenate([per[j]["tR"] for j in idx])
        bnet = np.concatenate([per[j]["net"] for j in idx])
        for (lo, hi, lab) in BUCKETS + TAIL:
            mask = (bn < hi) if np.isfinite(hi) else (bn >= lo)
            if not np.isfinite(hi):
                mask = bn >= lo
            elif lo > 0:
                mask = (bn >= lo) & (bn < hi)
            sR = btR[mask].sum()
            boot[lab].append(float(bnet[mask].sum() / sR * 100) if sR > 0 else np.nan)
    for b in buckets + tail:
        a = np.array(boot[b["label"]], float)
        a = a[~np.isnan(a)]
        b["net_pct_ci95"] = [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))]

    out = dict(n_processes=23, n_decisions=int(len(n)),
               sum_T_R_ms=float(tR.sum() * 1e3),
               net_ms=float(net.sum() * 1e3),
               net_pct_total=float(net.sum() / tR.sum() * 100),
               n_max_n=int(n.max()),
               buckets=buckets, tail=tail)
    path = os.path.join(OUT, "p2_r6_tail.json")
    with io.open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    for b in buckets + tail:
        print("%-12s N=%5d  shareTR=%5.1f%%  net=%+6.2f%%  CI[%+5.2f,%+5.2f]  alwB=%+6.2f%%  admit=%5.1f%%  win=%5.1f%%" % (
            b["label"], b["n_decisions"], b["share_T_R_pct"], b["net_pct"],
            b["net_pct_ci95"][0], b["net_pct_ci95"][1], b["always_B_pct"],
            b["admit_pct"], b["win_pct"]))
    print("total net %.3f%% of %.1f ms, n_max=%d" % (out["net_pct_total"], out["sum_T_R_ms"], out["n_max_n"]))


if __name__ == "__main__":
    main()