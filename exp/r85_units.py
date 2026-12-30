#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""r85 unit checks: accuracy intervals and leave-one-batch-out refit.

Writes exp/out/r85_units.json.

1. Paired accuracy difference (criterion minus always-R) on the calibration
   quarter (9 workers, 5,400 decisions) and the held-out quarter (3 workers,
   1,800 decisions), with 95% intervals from a paired bootstrap over the 60
   correction batches.  Also per-policy accuracy intervals under the same
   batch bootstrap.
2. Leave-one-batch-out refit on all 23 workers (60 folds): fit the tuple on
   the other 59 batches, score the held-out batch across all workers.
"""
import glob
import io
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SEED = 20261230
NREP = 2000
FROZEN = (0.21433178912801265, 127.39693895502255)


def load(pat):
    rows = []
    for p in sorted(glob.glob(os.path.join(OUT, pat))):
        d = json.load(io.open(p, encoding="utf-8"))
        n_dec = len(d["tR"])
        # "batch" in these logs is the correction index 0..599; 60 batches of 10
        bidx = np.asarray(d.get("batch", list(range(n_dec))), int) // 10
        rows.append(dict(n=np.asarray(d["n_scope"], float),
                         k=np.asarray(d["n_band"], float),
                         tR=np.asarray(d["tR"], float),
                         tB=np.asarray(d["tB"], float),
                         batch=bidx))
    return rows


def fit(rs):
    n = np.concatenate([r["n"] for r in rs])
    k = np.concatenate([r["k"] for r in rs])
    tR = np.concatenate([r["tR"] for r in rs])
    tB = np.concatenate([r["tB"] for r in rs])

    def ls(x, y):
        A = np.stack([np.ones_like(x), x], 1)
        sol, *_ = np.linalg.lstsq(A, y, rcond=None)
        return float(sol[0]), float(sol[1])

    FR, cR = ls(n, tR)
    FB, cB = ls(k, tB)
    return cR / cB, (FB - FR) / cB


def pred(r, K, DP, policy):
    if policy == "always-R":
        return np.zeros(len(r["tR"]), bool)
    if policy == "always-B":
        return np.ones(len(r["tR"]), bool)
    if policy == "cutoff 0.25":
        return r["k"] / r["n"] < 0.25
    if policy == "criterion":
        return (r["k"] + DP) < K * r["n"]
    raise KeyError(policy)


def right(r, p):
    return np.where(p, r["tB"] <= r["tR"], r["tR"] <= r["tB"])


def batch_ci(runs, K, DP, policy, boot):
    right_n = np.zeros(60)
    total_n = np.zeros(60)
    for r in runs:
        ok = right(r, pred(r, K, DP, policy)).astype(float)
        for b in range(60):
            m = r["batch"] == b
            right_n[b] += ok[m].sum()
            total_n[b] += m.sum()
    acc = right_n.sum() / total_n.sum() * 100
    vals = [(right_n[s].sum() / total_n[s].sum() * 100) for s in boot]
    return float(acc), [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def paired_acc_ci(runs, K, DP, boot):
    rc = np.zeros(60)
    rr = np.zeros(60)
    nt = np.zeros(60)
    for r in runs:
        okc = right(r, pred(r, K, DP, "criterion")).astype(float)
        okr = right(r, pred(r, K, DP, "always-R")).astype(float)
        for b in range(60):
            m = r["batch"] == b
            rc[b] += okc[m].sum()
            rr[b] += okr[m].sum()
            nt[b] += m.sum()
    diff = (rc.sum() - rr.sum()) / nt.sum() * 100
    vals = [((rc[s].sum() - rr[s].sum()) / nt[s].sum() * 100) for s in boot]
    return float(diff), [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def main():
    rng = np.random.default_rng(SEED)
    boot = np.stack([rng.integers(0, 60, 60) for _ in range(NREP)])
    out = dict(seed=SEED, n_resamples=NREP, n_batches=60)

    for name, pat in (("calibration", "veto_duel_rot_*.json"),
                      ("heldout", "heldout_rot_*.json")):
        runs = load(pat)
        block = dict(n_workers=len(runs), n_decisions=sum(len(r["tR"]) for r in runs),
                     policies={})
        for pol in ("always-R", "always-B", "cutoff 0.25", "criterion"):
            acc, ci = batch_ci(runs, *FROZEN, pol, boot)
            block["policies"][pol] = dict(acc=acc, acc_ci95=ci)
            print("%-11s %-11s acc %5.1f [%.1f, %.1f]" % (name, pol, acc, *ci))
        d, dci = paired_acc_ci(runs, *FROZEN, boot)
        block["paired_acc_diff"] = dict(diff=d, ci95=dci)
        print("%-11s paired acc diff criterion-minus-always-R %+.2f [%.2f, %.2f]" % (name, d, *dci))
        out[name] = block

    allr = load("veto_duel_rot_*.json") + load("calib_series_*.json")
    # leave-one-batch-out: 60 folds over 23 workers
    ok_all = []
    fold_acc = []
    lobo_counts = np.zeros((len(allr), 60))
    for b in range(60):
        train = []
        for r in allr:
            m = r["batch"] != b
            train.append(dict(n=r["n"][m], k=r["k"][m], tR=r["tR"][m], tB=r["tB"][m]))
        K, DP = fit(train)
        ok_b = []
        for i, r in enumerate(allr):
            m = r["batch"] == b
            rr = dict(n=r["n"][m], k=r["k"][m], tR=r["tR"][m], tB=r["tB"][m])
            ok_i = right(rr, pred(rr, K, DP, "criterion"))
            ok_b.append(ok_i)
            lobo_counts[i, b] = ok_i.sum()
        ok_b = np.concatenate(ok_b)
        ok_all.append(ok_b)
        fold_acc.append(float(ok_b.mean() * 100))
    ok_all = np.concatenate(ok_all)
    out["leave_one_batch_out"] = dict(
        n_folds=60, n_workers=len(allr), n_decisions=int(len(ok_all)),
        acc=float(ok_all.mean() * 100), errors=int((~ok_all).sum()),
        fold_acc_min=float(min(fold_acc)), fold_acc_max=float(max(fold_acc)))
    print("leave-one-batch-out acc %.2f (%d/%d) fold range %.1f--%.1f" % (
        out["leave_one_batch_out"]["acc"], int(ok_all.sum()), len(ok_all),
        min(fold_acc), max(fold_acc)))
    lobo_ok = lobo_counts.sum(0)
    lobo_n = np.array([sum((r["batch"] == b).sum() for r in allr) for b in range(60)])
    out["leave_one_batch_out"]["cluster_ci95"] = [
        float(np.percentile([lobo_ok[s].sum() / lobo_n[s].sum() * 100 for s in boot], 2.5)),
        float(np.percentile([lobo_ok[s].sum() / lobo_n[s].sum() * 100 for s in boot], 97.5))]

    # LOO paired accuracy difference: criterion (per-worker refit) minus always-R
    R = len(allr)
    folds = [fit([x for j, x in enumerate(allr) if j != i]) for i in range(R)]
    rc = np.zeros(R); rr = np.zeros(R); nt = np.zeros(R)
    for i, r in enumerate(allr):
        okc = right(r, pred(r, *folds[i], "criterion"))
        okr = right(r, pred(r, *FROZEN, "always-R"))
        rc[i] = okc.sum(); rr[i] = okr.sum(); nt[i] = len(okc)
    diff = (rc.sum() - rr.sum()) / nt.sum() * 100
    vals = [((rc[s].sum() - rr[s].sum()) / nt[s].sum() * 100)
            for s in np.stack([rng.integers(0, R, R) for _ in range(NREP)])]
    out["loo_paired_acc_diff"] = dict(acc_criterion=float(rc.sum() / nt.sum() * 100),
                                      acc_always_r=float(rr.sum() / nt.sum() * 100),
                                      diff=float(diff),
                                      ci95=[float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))])
    print("loo paired acc diff %+.2f [%.2f, %.2f]" % (diff, *out["loo_paired_acc_diff"]["ci95"]))

    # 60-batch cluster bootstrap for the LOO column (same 60 corrections in all 23 workers)
    R = len(allr)
    pols = ("always-R", "always-B", "cutoff 0.25", "criterion")
    errs = {p: np.zeros((R, 60)) for p in pols}
    regs = {p: np.zeros((R, 60)) for p in pols}
    trs = np.zeros((R, 60))
    for i, r in enumerate(allr):
        for p in pols:
            if p == "criterion":
                pr = pred(r, *folds[i], "criterion")
            elif p == "cutoff 0.25":
                pr = pred(r, *FROZEN, "cutoff 0.25")
            else:
                pr = pred(r, *FROZEN, p)
            chosen = np.where(pr, r["tB"], r["tR"])
            exc = chosen - np.minimum(r["tR"], r["tB"])
            bad = (~right(r, pr)).astype(float)
            for b in range(60):
                m = r["batch"] == b
                errs[p][i, b] = bad[m].sum()
                regs[p][i, b] = exc[m].sum()
                trs[i, b] = r["tR"][m].sum()
    lc = dict()
    for p in pols:
        e = errs[p].sum(0); rg = regs[p].sum(0); tt = trs.sum(0)
        va = [(13800 - e[s].sum()) / 13800 * 100 for s in boot]
        vr = [100 * rg[s].sum() / tt[s].sum() for s in boot]
        lc[p] = dict(acc=float((13800 - e.sum()) / 13800 * 100),
                     acc_cluster_ci95=[float(np.percentile(va, 2.5)), float(np.percentile(va, 97.5))],
                     reg=float(100 * rg.sum() / tt.sum()),
                     reg_cluster_ci95=[float(np.percentile(vr, 2.5)), float(np.percentile(vr, 97.5))])
    # paired differences (criterion minus always-R) under batch resampling
    pc = errs["criterion"].sum(0); pr_ = errs["always-R"].sum(0)
    gc = regs["criterion"].sum(0); gr = regs["always-R"].sum(0); tt = trs.sum(0)
    da = [(pr_.sum() - pc.sum()) / 13800 * 100]
    da_vals = [((pr_[s].sum() - pc[s].sum()) / 13800 * 100) for s in boot]
    dg_vals = [100 * (gc[s].sum() - gr[s].sum()) / tt[s].sum() for s in boot]
    lc["criterion_minus_always_r"] = dict(
        dacc=float(da[0]),
        dacc_cluster_ci95=[float(np.percentile(da_vals, 2.5)), float(np.percentile(da_vals, 97.5))],
        dreg=float(100 * (gc.sum() - gr.sum()) / tt.sum()),
        dreg_cluster_ci95=[float(np.percentile(dg_vals, 2.5)), float(np.percentile(dg_vals, 97.5))])
    out["loo_cluster"] = lc
    for p in pols:
        print("LOO cluster %-11s acc %5.1f [%.1f,%.1f] reg %5.2f [%.2f,%.2f]" % (
            p, lc[p]["acc"], *lc[p]["acc_cluster_ci95"], lc[p]["reg"], *lc[p]["reg_cluster_ci95"]))
    print("LOO cluster dacc %+.2f [%.2f,%.2f] dreg %+.2f [%.2f,%.2f]" % (
        lc["criterion_minus_always_r"]["dacc"], *lc["criterion_minus_always_r"]["dacc_cluster_ci95"],
        lc["criterion_minus_always_r"]["dreg"], *lc["criterion_minus_always_r"]["dreg_cluster_ci95"]))

    with io.open(os.path.join(OUT, "r85_units.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print("-> " + os.path.join(OUT, "r85_units.json"))


if __name__ == "__main__":
    main()
