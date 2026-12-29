#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P2-1: 23-process leave-one-process-out calibration, margin bins, regret CDF.

Inputs are the existing 23 runs (9 veto_duel_rot + 14 calib_series).  Each run
has 600 corrections with n_scope, n_band, tR, tB.  For every held-out process
we refit the two-constant tuple on the other 22 processes, score that process,
then pool the 23 x 600 = 13,800 out-of-fold decisions.

Outputs JSON to exp/out/p2_1_lopo_calibration.json.
"""
import glob
import io
import json
import os

import numpy as np
from scipy.optimize import minimize
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def load_runs():
    runs = []
    paths = (sorted(glob.glob(os.path.join(OUT, "veto_duel_rot_*.json"))) +
             sorted(glob.glob(os.path.join(OUT, "calib_series_*.json"))))
    for p in paths:
        d = json.load(io.open(p, encoding="utf-8"))
        runs.append(dict(
            name=os.path.basename(p),
            n=np.asarray(d["n_scope"], float),
            k=np.asarray(d["n_band"], float),
            tR=np.asarray(d["tR"], float),
            tB=np.asarray(d["tB"], float),
        ))
    return runs


def fit_tuple(runs):
    n = np.concatenate([r["n"] for r in runs])
    k = np.concatenate([r["k"] for r in runs])
    tR = np.concatenate([r["tR"] for r in runs])
    tB = np.concatenate([r["tB"] for r in runs])

    def ls(x, y):
        A = np.stack([np.ones_like(x), x], 1)
        sol, *_ = np.linalg.lstsq(A, y, rcond=None)
        return float(sol[0]), float(sol[1])

    FR, cR = ls(n, tR)
    FB, cB = ls(k, tB)
    return dict(F_R=FR, c_R=cR, F_B=FB, c_B=cB,
                kappa=cR / cB, dp=(FB - FR) / cB)


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return [None, None]
    p = k / n
    den = 1 + z * z / n
    ctr = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [float(max(0.0, ctr - half)), float(min(1.0, ctr + half))]


def sigmoid(z):
    z = np.clip(z, -50, 50)
    return 1.0 / (1.0 + np.exp(-z))


def fit_platt(x, y):
    """MLE logistic P(y=1|x) = sigmoid(a + b*x), x=m/n."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    p0 = np.clip(y.mean(), 1e-4, 1 - 1e-4)
    init = np.array([np.log(p0 / (1 - p0)), 0.0])

    def nll(theta):
        p = sigmoid(theta[0] + theta[1] * x)
        eps = 1e-12
        return -np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps))

    def grad(theta):
        p = sigmoid(theta[0] + theta[1] * x)
        d = p - y
        return np.array([np.mean(d), np.mean(d * x)])

    res = minimize(nll, init, jac=grad, method="BFGS")
    return float(res.x[0]), float(res.x[1])


def brier(y, p):
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def logloss(y, p):
    eps = 1e-12
    p = np.clip(p, eps, 1 - eps)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def ece(y, p, nbins=10):
    """Equal-count expected calibration error, with decile bin edges."""
    y = np.asarray(y, float)
    p = np.asarray(p, float)
    qs = np.quantile(p, np.linspace(0, 1, nbins + 1))
    edges = np.unique(qs)
    bins = []
    total = len(y)
    e = 0.0
    for i in range(len(edges) - 1):
        lo, hi = edges[i], edges[i + 1]
        if i == len(edges) - 2:
            mask = (p >= lo) & (p <= hi)
        else:
            mask = (p >= lo) & (p < hi)
        n = int(mask.sum())
        if n == 0:
            continue
        mp = float(p[mask].mean())
        obs = float(y[mask].mean())
        e += n / total * abs(obs - mp)
        bins.append(dict(lo=float(lo), hi=float(hi), n=n,
                         mean_pred=mp, obs_rate=obs,
                         obs_ci95=wilson(float(y[mask].sum()), n)))
    return float(e), bins


def calibration_bins(y, p, nbins=10):
    _, bins = ece(y, p, nbins)
    return bins


def main():
    runs = load_runs()
    assert len(runs) == 23, len(runs)

    n_all, k_all, tR_all, tB_all, m_all, pred_all, proc_all = [], [], [], [], [], [], []
    fold_tuples = []
    for i, r in enumerate(runs):
        tup = fit_tuple([x for j, x in enumerate(runs) if j != i])
        m = tup["kappa"] * r["n"] - (r["k"] + tup["dp"])
        n_all.append(r["n"])
        k_all.append(r["k"])
        tR_all.append(r["tR"])
        tB_all.append(r["tB"])
        m_all.append(m)
        pred_all.append(m > 0)
        proc_all.append(np.full(len(m), i, dtype=int))
        fold_tuples.append(dict(name=r["name"], kappa=tup["kappa"], dp=tup["dp"]))

    n = np.concatenate(n_all)
    k = np.concatenate(k_all)
    tR = np.concatenate(tR_all)
    tB = np.concatenate(tB_all)
    m = np.concatenate(m_all)
    predB = np.concatenate(pred_all)
    proc = np.concatenate(proc_all)
    x = m / n
    y = (tB < tR).astype(float)

    assert len(y) == 13800
    assert int(predB.sum()) == 1703

    # -------- LOO Platt and isotonic probabilities --------
    p_platt = np.empty(len(y))
    p_iso = np.empty(len(y))
    platt_folds = []
    for i in range(len(runs)):
        tr = proc != i
        te = proc == i
        a, b = fit_platt(x[tr], y[tr])
        p_platt[te] = sigmoid(a + b * x[te])
        iso = IsotonicRegression(y_min=0.0, y_max=1.0, increasing=True,
                                 out_of_bounds="clip")
        iso.fit(x[tr], y[tr])
        p_iso[te] = iso.predict(x[te])
        platt_folds.append(dict(name=runs[i]["name"], a=a, b=b))

    a_all, b_all = fit_platt(x, y)
    iso_all = IsotonicRegression(y_min=0.0, y_max=1.0, increasing=True,
                                 out_of_bounds="clip")
    iso_all.fit(x, y)

    base_rate = float(y.mean())
    base_brier = float(base_rate * (1 - base_rate))
    metrics = {}
    for name, p in [("platt_loo", p_platt), ("isotonic_loo", p_iso)]:
        e, bins = ece(y, p, 10)
        acc = float(((p > 0.5) == (y > 0.5)).mean())
        metrics[name] = dict(
            brier=brier(y, p),
            brier_skill_vs_base=float(1 - brier(y, p) / base_brier),
            logloss=logloss(y, p),
            ece10=e,
            auc=float(roc_auc_score(y, p)),
            accuracy_at_0p5=acc,
            mean_pred=float(p.mean()),
            obs_rate=float(y.mean()),
            bins=bins,
        )

    # -------- fixed signed-margin bins (normalized m/n) --------
    edges = [-1.0, -0.08, -0.04, -0.02, -0.005, 0.0, 0.005, 0.02, 0.04, 0.08, 1.0]
    margin_bins = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        if lo == -1.0:
            mask = x <= hi
        elif hi == 1.0:
            mask = x > lo
        else:
            mask = (x > lo) & (x <= hi)
        cnt = int(mask.sum())
        if cnt == 0:
            continue
        wins = int(y[mask].sum())
        margin_bins.append(dict(
            lo=float(lo), hi=float(hi), n=cnt, wins=wins,
            band_win_rate=float(y[mask].mean()),
            ci95=wilson(wins, cnt),
            mean_m=np.mean(m[mask]),
            criterion_B_rate=float(predB[mask].mean()),
            mean_extra_us=float(np.mean(np.where(predB[mask], tB[mask] - tR[mask], 0.0)) * 1e6),
        ))

    # equal-count margin bins (ten deciles of x=m/n)
    qedges = np.quantile(x, np.linspace(0, 1, 11))
    margin_quantile_bins = []
    for i in range(10):
        lo, hi = qedges[i], qedges[i + 1]
        if i < 9:
            mask = (x >= lo) & (x < hi)
        else:
            mask = (x >= lo) & (x <= hi)
        cnt = int(mask.sum())
        wins = int(y[mask].sum())
        margin_quantile_bins.append(dict(
            decile=i + 1,
            lo=float(lo), hi=float(hi), n=cnt, wins=wins,
            band_win_rate=float(y[mask].mean()) if cnt else None,
            ci95=wilson(wins, cnt),
            mean_m=float(m[mask].mean()) if cnt else None,
            criterion_B_rate=float(predB[mask].mean()) if cnt else None,
            platt_mean=float(p_platt[mask].mean()) if cnt else None,
            isotonic_mean=float(p_iso[mask].mean()) if cnt else None,
            mean_extra_us=float(np.mean(np.where(predB[mask], tB[mask] - tR[mask], 0.0)) * 1e6) if cnt else None,
        ))

    # -------- criterion vs always-R regret CDF --------
    delta = np.where(predB, tB - tR, 0.0)  # seconds; negative = criterion cheaper
    rel = np.where(predB, (tB - tR) / tR, 0.0) * 100.0
    neg = delta < 0
    pos = delta > 0
    zero = delta == 0
    delta_us = delta * 1e6
    rel_pct = rel

    def cdf_table(vals, thresholds):
        return [dict(threshold=float(t), cdf=float(np.mean(vals <= t)))
                for t in thresholds]

    abs_thresholds = [-2000, -1000, -500, -200, -100, -50, -20, -10,
                      0, 10, 20, 50, 100, 200, 500, 1000, 2000]
    rel_thresholds = [-50, -25, -10, -5, -2, -1, 0, 1, 2, 5, 10, 25, 50]

    qs = [0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100]
    regret = dict(
        n=int(len(delta)),
        n_cheaper=int(neg.sum()),
        frac_cheaper=float(neg.mean()),
        frac_cheaper_given_predB=float(neg.sum() / max(1, predB.sum())),
        n_costlier=int(pos.sum()),
        frac_costlier=float(pos.mean()),
        n_tie=int(zero.sum()),
        frac_tie=float(zero.mean()),
        total_delta_us=float(delta_us.sum()),
        total_tR_us=float(tR.sum() * 1e6),
        net_pct_of_sum_tR=float(delta.sum() / tR.sum() * 100),
        gain_total_us=float(delta_us[neg].sum()),
        loss_total_us=float(delta_us[pos].sum()),
        gain_median_us=float(np.median(delta_us[neg])),
        loss_median_us=float(np.median(delta_us[pos])),
        delta_quantiles_us={str(q): float(np.percentile(delta_us, q)) for q in qs},
        rel_quantiles_pct={str(q): float(np.percentile(rel_pct, q)) for q in qs},
        cdf_abs_us=cdf_table(delta_us, abs_thresholds),
        cdf_rel_pct=cdf_table(rel_pct, rel_thresholds),
        pred_B_count=int(predB.sum()),
        true_B_count=int(y.sum()),
        correct_B=int((predB & (y > 0.5)).sum()),
        false_admit=int((predB & (y == 0)).sum()),
        false_refuse=int(((~predB) & (y > 0.5)).sum()),
        captured_band_wins_pct=float((predB & (y > 0.5)).sum() / y.sum() * 100),
    )

    # oracle regret for both policies (cost - min(tR,tB))
    opt = np.minimum(tR, tB)
    chosen = np.where(predB, tB, tR)
    reg_crit = chosen - opt
    reg_R = tR - opt
    oracle_regret = dict(
        total_criterion_us=float(reg_crit.sum() * 1e6),
        total_always_R_us=float(reg_R.sum() * 1e6),
        pct_criterion_of_sum_tR=float(reg_crit.sum() / tR.sum() * 100),
        pct_always_R_of_sum_tR=float(reg_R.sum() / tR.sum() * 100),
        criterion_zero_fraction=float(np.mean(reg_crit == 0)),
        always_R_zero_fraction=float(np.mean(reg_R == 0)),
        criterion_quantiles_us={str(q): float(np.percentile(reg_crit * 1e6, q))
                                for q in qs},
        always_R_quantiles_us={str(q): float(np.percentile(reg_R * 1e6, q))
                               for q in qs},
        cdf_criterion_us=cdf_table(reg_crit * 1e6, abs_thresholds),
        cdf_always_R_us=cdf_table(reg_R * 1e6, abs_thresholds),
    )

    # process-cluster bootstrap (resample the 23 processes)
    rng = np.random.default_rng(20261228)
    boot_cheaper, boot_costlier, boot_net = [], [], []
    per_proc_delta = [delta[proc == i] for i in range(len(runs))]
    per_proc_tR = [tR[proc == i] for i in range(len(runs))]
    for _ in range(2000):
        idx = rng.integers(0, len(runs), len(runs))
        d = np.concatenate([per_proc_delta[j] for j in idx])
        tr = np.concatenate([per_proc_tR[j] for j in idx])
        boot_cheaper.append(float((d < 0).mean()))
        boot_costlier.append(float((d > 0).mean()))
        boot_net.append(float(d.sum() / tr.sum() * 100))
    regret["cluster_bootstrap_95ci"] = dict(
        frac_cheaper=[float(np.percentile(boot_cheaper, 2.5)), float(np.percentile(boot_cheaper, 97.5))],
        frac_costlier=[float(np.percentile(boot_costlier, 2.5)), float(np.percentile(boot_costlier, 97.5))],
        net_pct_of_sum_tR=[float(np.percentile(boot_net, 2.5)), float(np.percentile(boot_net, 97.5))],
        n_boot=2000,
    )

    # isotonic curve on full data, sampled at a grid for plotting/reporting
    grid = np.linspace(float(x.min()), float(x.max()), 401)
    iso_grid = iso_all.predict(grid)

    out = dict(
        n_processes=len(runs),
        n_decisions=int(len(y)),
        data_sources=dict(
            runs=[r["name"] for r in runs],
            n_per_process=int(len(y) // len(runs)),
        ),
        base_rate=base_rate,
        base_brier=base_brier,
        criterion=dict(
            pred_B=int(predB.sum()),
            true_B=int(y.sum()),
            agree=float((predB == (y > 0.5)).mean()),
            false_admit=regret["false_admit"],
            false_refuse=regret["false_refuse"],
        ),
        fold_tuples=fold_tuples,
        platt_folds=platt_folds,
        platt_full=dict(a=a_all, b=b_all),
        isotonic_full=dict(grid_x=grid.tolist(), grid_p=iso_grid.tolist()),
        metrics=metrics,
        platt_calibration_bins=metrics["platt_loo"]["bins"],
        isotonic_calibration_bins=metrics["isotonic_loo"]["bins"],
        margin_bins=margin_bins,
        margin_quantile_bins=margin_quantile_bins,
        oracle_regret=oracle_regret,
        regret=regret,
    )
    path = os.path.join(OUT, "p2_1_lopo_calibration.json")
    with io.open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps({
        "criterion": out["criterion"],
        "platt_full": out["platt_full"],
        "metrics": {k: {kk: vv for kk, vv in v.items() if kk != "bins"}
                    for k, v in metrics.items()},
        "margin_bins": margin_bins,
        "regret": {k: v for k, v in regret.items()
                   if k not in ("cdf_abs_us", "cdf_rel_pct")},
    }, indent=1))
    print("->", path)


if __name__ == "__main__":
    main()