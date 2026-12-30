#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Table 7 (baselines) 95% intervals and the paired accuracy difference.

    python exp/table7_ci.py

Writes exp/out/table7_ci.json.

1.  Table 7, 23-process leave-one-process-out block: for each of the four
    policies (always-R, always-B, cutoff 0.25, criterion with per-fold refit)
    the 95% process-bootstrap interval of accuracy and of regret (% of
    sum T_R), 2,000 resamples over the 23 processes, seed 20261229 -- the
    same resampling protocol as exp/p2_1_loo_refit.py, whose printed
    criterion interval this reproduces.
2.  Held-out cells: the criterion against the constant selectivity cutoff
    on the 2,940 cells of exp/n0_holdout/n0_holdout.json (fit on the first
    instance, scored on the other three).  Paired difference in accuracy
    (criterion minus cutoff), 95% intervals by (a) paired bootstrap over the
    2,940 cells and (b) paired bootstrap over the 18 (instance, layout)
    clusters, plus the exact McNemar p.
"""
import glob
import io
import json
import os
from math import comb

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SEED = 20261229
NREP = 2000
FROZEN = (0.21433178912801265, 127.39693895502255)


def load(pat):
    runs = []
    for p in sorted(glob.glob(os.path.join(OUT, pat))):
        d = json.load(io.open(p, encoding="utf-8"))
        runs.append(dict(tag=os.path.basename(p), n=np.asarray(d["n_scope"], float),
                         k=np.asarray(d["n_band"], float),
                         tR=np.asarray(d["tR"], float), tB=np.asarray(d["tB"], float)))
    return runs


def fit(rs):
    n = np.concatenate([r["n"] for r in rs]); k = np.concatenate([r["k"] for r in rs])
    tR = np.concatenate([r["tR"] for r in rs]); tB = np.concatenate([r["tB"] for r in rs])

    def ls(x, y):
        A = np.stack([np.ones_like(x), x], 1)
        sol, *_ = np.linalg.lstsq(A, y, rcond=None)
        return float(sol[0]), float(sol[1])
    FR, cR = ls(n, tR); FB, cB = ls(k, tB)
    return cR / cB, (FB - FR) / cB


def per_process(runs, folds, policy):
    """Per process: (correct, n, regret_ns, sum tR)."""
    rows = []
    for i, r in enumerate(runs):
        P = pred(r, folds[i] if folds else None, policy)
        tR, tB = r["tR"], r["tB"]
        right = np.where(P, tB <= tR, tR <= tB)
        chosen = np.where(P, tB, tR)
        rows.append((float(right.sum()), float(len(tR)),
                     float((chosen - np.minimum(tR, tB)).sum()), float(tR.sum())))
    return np.array(rows)


def paired_regret(runs, folds, S=None):
    """Process-cluster paired bootstrap of criterion minus always-R regret (% of sum T_R)."""
    rc = per_process(runs, folds, "criterion")
    rr = per_process(runs, folds, "always-R")
    R = len(runs)
    rng = np.random.default_rng(SEED + 7)
    S = np.stack([rng.integers(0, R, R) for _ in range(NREP)])
    reg_c = rc[:, 2].sum() / rc[:, 3].sum() * 100
    reg_r = rr[:, 2].sum() / rr[:, 3].sum() * 100
    diffs = []
    for s in S:
        dc = rc[s, 2].sum() / rc[s, 3].sum() * 100
        dr = rr[s, 2].sum() / rr[s, 3].sum() * 100
        diffs.append(dc - dr)
    diffs = np.asarray(diffs)
    return dict(criterion_reg=float(reg_c), always_r_reg=float(reg_r),
                diff=float(reg_c - reg_r),
                diff_ci95=[float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
                n_processes=R,
                seed=SEED + 7, n_resamples=NREP)


def pred(r, fold, policy):
    if policy == "always-R":
        return np.zeros(len(r["tR"]), bool)
    if policy == "always-B":
        return np.ones(len(r["tR"]), bool)
    if policy == "cutoff 0.25":
        return r["k"] / r["n"] < 0.25
    if policy == "criterion":
        K, DP = fold
        return (r["k"] + DP) < K * r["n"]
    raise KeyError(policy)


def main():
    allr = load("veto_duel_rot_*.json") + load("calib_series_*.json")
    R = len(allr)
    folds = [fit([x for j, x in enumerate(allr) if j != i]) for i in range(R)]
    out = dict(n_processes=R, n_resamples=NREP, seed=SEED, loo={})
    # one shared resample matrix for accuracy (same draws as exp/p2_1_loo_refit.py,
    # whose printed criterion interval this reproduces) and one for regret
    rng_acc = np.random.default_rng(SEED)
    S_acc = np.stack([rng_acc.integers(0, R, R) for _ in range(NREP)])
    rng_reg = np.random.default_rng(SEED + 1)
    S_reg = np.stack([rng_reg.integers(0, R, R) for _ in range(NREP)])
    for policy in ("always-R", "always-B", "cutoff 0.25", "criterion"):
        rows = per_process(allr, folds, policy)
        acc0 = rows[:, 0].sum() / rows[:, 1].sum() * 100
        reg0 = rows[:, 2].sum() / rows[:, 3].sum() * 100
        As = [rows[s, 0].sum() / (rows[s, 1].sum()) * 100 for s in S_acc]
        Rs = [rows[s, 2].sum() / rows[s, 3].sum() * 100 for s in S_reg]
        out["loo"][policy] = dict(
            acc=float(acc0), acc_ci95=[float(np.percentile(As, 2.5)), float(np.percentile(As, 97.5))],
            reg=float(reg0), reg_ci95=[float(np.percentile(Rs, 2.5)), float(np.percentile(Rs, 97.5))])
        print("%-11s acc %5.1f [%.1f, %.1f]  reg %5.2f [%.2f, %.2f]" % (
            policy, acc0, *out["loo"][policy]["acc_ci95"], reg0, *out["loo"][policy]["reg_ci95"]))

    cal = load("veto_duel_rot_*.json")
    held = load("heldout_rot_*.json")
    out["paired_regret"] = dict(
        calibration=paired_regret(cal, [FROZEN] * len(cal), S_reg),
        heldout=paired_regret(held, [FROZEN] * len(held), S_reg),
        loo=paired_regret(allr, folds, S_reg),
    )
    for k, v in out["paired_regret"].items():
        print("paired regret %-11s crit %.2f minus always-R %.2f = %+.2f [%.2f, %.2f]" % (
            k, v["criterion_reg"], v["always_r_reg"], v["diff"],
            v["diff_ci95"][0], v["diff_ci95"][1]))

    # ---- held-out cells: criterion vs constant cutoff -------------------
    J = json.load(io.open(os.path.join(HERE, "n0_holdout", "n0_holdout.json"), encoding="utf-8"))
    ORDER = ["java c1", "java c2", "java int", "numpy", "pyloop", "sqlite"]
    F = J["instances"][0]
    cs = []
    for hold in J["instances"][1:]:
        for name in ORDER:
            c0 = F["backends"][name]["coef"]
            b = hold["backends"][name]
            tR = {int(k): v for k, v in b["tR"].items()}
            tB = {int(k): v for k, v in b["tB"].items()}
            for n in sorted(tR):
                for k in sorted(tB):
                    cs.append((hold["tag"], name, n, k, tB[k] < tR[n],
                               (c0["dp"] + k) < c0["kappa"] * n, k / n < 0.25))
    meas = np.array([c[4] for c in cs]); pc = np.array([c[5] for c in cs]); pk = np.array([c[6] for c in cs])
    d = (pc == meas).astype(float) - (pk == meas).astype(float)
    b = int(((pc == meas) & (pk != meas)).sum()); c = int(((pc != meas) & (pk == meas)).sum())
    n_disc = b + c
    p_two = min(1.0, 2.0 * sum(comb(n_disc, i) for i in range(0, min(b, c) + 1)) / 2 ** n_disc)
    rng = np.random.default_rng(SEED)
    N = len(d)
    bs = np.array([d[rng.integers(0, N, N)].mean() * 100 for _ in range(NREP)])
    key = np.array(["%s|%s" % (x[0], x[1]) for x in cs])
    cl_keys = sorted(set(key))
    cl = np.array([d[key == kk].mean() for kk in cl_keys])
    cln = np.array([(key == kk).sum() for kk in cl_keys])
    cbs = []
    for _ in range(NREP):
        s = rng.integers(0, len(cl_keys), len(cl_keys))
        cbs.append((cl[s] * cln[s]).sum() / cln[s].sum() * 100)
    cbs = np.array(cbs)
    names = np.array([x[1] for x in cs])
    lay_keys = sorted(set(names))
    lcl = np.array([d[names == nm].mean() for nm in lay_keys])
    lcln = np.array([(names == nm).sum() for nm in lay_keys])
    rng_l = np.random.default_rng(SEED + 2)
    lbs = []
    for _ in range(NREP):
        s = rng_l.integers(0, len(lay_keys), len(lay_keys))
        lbs.append((lcl[s] * lcln[s]).sum() / lcln[s].sum() * 100)
    lbs = np.array(lbs)
    out["cells"] = dict(
        pairs=N,
        acc_criterion=float((pc == meas).mean() * 100), acc_cutoff=float((pk == meas).mean() * 100),
        delta_pp=float(d.mean() * 100),
        cell_ci95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
        n_clusters=len(cl_keys),
        cluster_ci95=[float(np.percentile(cbs, 2.5)), float(np.percentile(cbs, 97.5))],
        n_layout_clusters=len(lay_keys),
        layout_cluster_ci95=[float(np.percentile(lbs, 2.5)), float(np.percentile(lbs, 97.5))],
        per_layout=[dict(layout=nm, n=int((names == nm).sum()),
                         acc_criterion=float((pc[names == nm] == meas[names == nm]).mean() * 100),
                         acc_cutoff=float((pk[names == nm] == meas[names == nm]).mean() * 100),
                         delta_pp=float(d[names == nm].mean() * 100)) for nm in lay_keys],
        discordant_criterion_only=b, discordant_cutoff_only=c,
        mcnemar_exact_p=float(p_two))
    print("cells %d criterion %.1f cutoff %.1f delta %+.2f pp" % (
        N, out["cells"]["acc_criterion"], out["cells"]["acc_cutoff"], out["cells"]["delta_pp"]))
    print("  cell CI [%.2f, %.2f]  cluster (%d) CI [%.2f, %.2f]  McNemar p %.3f (b=%d c=%d)" % (
        *out["cells"]["cell_ci95"], len(cl_keys), *out["cells"]["cluster_ci95"],
        out["cells"]["mcnemar_exact_p"], b, c))
    with io.open(os.path.join(OUT, "table7_ci.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("-> " + os.path.join(OUT, "table7_ci.json"))


if __name__ == "__main__":
    main()