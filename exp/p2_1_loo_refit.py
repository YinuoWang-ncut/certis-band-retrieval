#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Table 9 last column: leave-one-process-out refits over the 23 replay logs.

Inputs (exp/out): veto_duel_rot_0..8.json (9 logs) and calib_series_00..13.json
(14 logs), 600 replay decisions each, 13,800 in total.  For each log the tuple
is fitted on the other 22 logs (least squares on T_R ~ n and T_B ~ k) and the
held-out log is scored with it.  A tie (t_B = t_R) is right for both routes.
Prints accuracy, errors, regret, net time, the 95% process-bootstrap interval
and the exact tie counts.
"""
import glob, io, json, os
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

paths = (sorted(glob.glob(os.path.join(OUT, "veto_duel_rot_*.json")))
         + sorted(glob.glob(os.path.join(OUT, "calib_series_*.json"))))
runs = []
for p in paths:
    d = json.load(io.open(p, encoding="utf-8"))
    runs.append(dict(n=np.asarray(d["n_scope"], float), k=np.asarray(d["n_band"], float),
                     tR=np.asarray(d["tR"], float), tB=np.asarray(d["tB"], float)))
R = len(runs)


def fit(rs):
    n = np.concatenate([r["n"] for r in rs]); k = np.concatenate([r["k"] for r in rs])
    tR = np.concatenate([r["tR"] for r in rs]); tB = np.concatenate([r["tB"] for r in rs])

    def ls(x, y):
        A = np.stack([np.ones_like(x), x], 1)
        sol, *_ = np.linalg.lstsq(A, y, rcond=None)
        return float(sol[0]), float(sol[1])

    FR, cR = ls(n, tR); FB, cB = ls(k, tB)
    return cR / cB, (FB - FR) / cB


K, DP = fit(runs)
folds = [fit([x for j, x in enumerate(runs) if j != i]) for i in range(R)]
P = np.concatenate([(r["k"] + folds[i][1]) < folds[i][0] * r["n"] for i, r in enumerate(runs)])
Pi = np.concatenate([(r["k"] + DP) < K * r["n"] for r in runs])

tR = np.concatenate([r["tR"] for r in runs]); tB = np.concatenate([r["tB"] for r in runs])
tie = (tB == tR)


def right(Pm):
    """A tie (t_B = t_R) is right for both routes."""
    return np.where(Pm, tB <= tR, tR <= tB)


TP = P.reshape(R, 600); TP_i = Pi.reshape(R, 600)
tRr = tR.reshape(R, 600); tBr = tB.reshape(R, 600)
OK = right(P).reshape(R, 600)

rng = np.random.default_rng(20261229)
boots = [float(OK[rng.integers(0, R, R)].mean()) for _ in range(2000)]

chosen_best = np.minimum(tBr, tRr).sum()
for lab, Pm, Pm2 in (("pooled refit", Pi, TP_i), ("leave-one-out", P, TP)):
    chosen = np.where(Pm2, tBr, tRr)
    print("%-14s acc %.4f err %d regret %.4f%% net %+.4f%%"
          % (lab, right(Pm).mean(), (~right(Pm)).sum(),
             (chosen.sum() - chosen_best) / tR.sum() * 100,
             (chosen.sum() - tR.sum()) / tR.sum() * 100))
print("95%% process-bootstrap CI on LOO acc [%.4f, %.4f]"
      % (np.percentile(boots, 2.5), np.percentile(boots, 97.5)))
print("per-fold range %.4f - %.4f" % (min(OK.mean(1)), max(OK.mean(1))))
print("exact ties t_B = t_R: %d / %d; last three logs: %d / 1800"
      % (int(tie.sum()), len(tie), int(tie.reshape(R, 600)[-3:].sum())))