#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Leave-one-process-out calibration, and what a wrong route costs.

The 600-correction replay has been run in 23 processes: nine rotations
(`veto_duel_rot_*.json`) and fourteen calibration series (`calib_series_*.json`),
each carrying per-correction t_R and t_B.  The paper's 81.0% agreement is a
*within-run* number: every correction is scored against a tuple fitted in the
same process that produced its timings.  This script asks the harder question a
referee actually asks -- does a tuple travel? -- by fitting the tuple on 22
processes and scoring the 23rd, and it reports what the misroutes cost rather
than only how often they happen.

  python exp/lopo.py            writes exp/out/lopo.json
"""
import glob
import io
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def load():
    runs = []
    for p in sorted(glob.glob(os.path.join(OUT, "veto_duel_rot_*.json"))) + \
             sorted(glob.glob(os.path.join(OUT, "calib_series_*.json"))):
        d = json.load(io.open(p, encoding="utf-8"))
        n = np.asarray(d["n_scope"], float)
        k = np.asarray(d["n_band"], float)
        tR = np.asarray(d["tR"], float)
        tB = np.asarray(d["tB"], float)
        if len(n) != len(k) or len(n) != len(tR):
            raise SystemExit("ragged run in " + p)
        runs.append(dict(name=os.path.basename(p), n=n, k=k, tR=tR, tB=tB))
    return runs


def fit(runs):
    """Least squares on the pooled pairs: t_R = F_R + c_R n, t_B = F_B + c_B k.
    Pooling is what a deployment would do -- it has every process, not one."""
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
    return dict(F_R=FR, c_R=cR, F_B=FB, c_B=cB, kappa=cR / cB, dp=(FB - FR) / cB)


def score(run, tup):
    """Verdict the tuple gives in this run's own (n,k), against this run's
    stopwatch.  Returns agreement, misses both ways, and the cost of each."""
    pred_B = run["k"] + tup["dp"] < tup["kappa"] * run["n"]
    real_B = run["tB"] < run["tR"]
    ok = pred_B == real_B
    # a wrong route pays the branch it took minus the branch it should have
    extra = np.where(ok, 0.0, np.where(pred_B, run["tB"] - run["tR"],
                                      run["tR"] - run["tB"]))
    return dict(agree=float(ok.mean()), n_ok=int(ok.sum()), n=int(len(ok)),
                false_admit=int((pred_B & ~real_B).sum()),
                false_refuse=int((~pred_B & real_B).sum()),
                extra_ns=extra, tR=run["tR"])


def main():
    runs = load()
    pooled = fit(runs)
    res = dict(n_processes=len(runs), pooled=pooled, per_process=[], within=[])

    for i, r in enumerate(runs):
        others = [x for j, x in enumerate(runs) if j != i]
        tup = fit(others)
        s = score(r, tup)
        res["per_process"].append(dict(
            name=r["name"], agree=s["agree"], false_admit=s["false_admit"],
            false_refuse=s["false_refuse"], kappa=tup["kappa"], dp=tup["dp"],
            median_extra_ns=float(np.median(s["extra_ns"])),
            mean_extra_pct_of_scope=float(np.mean(s["extra_ns"] / s["tR"]) * 100)))
        # within-run: the same process's own pooled fit, for the baseline
        w = score(r, fit([r]))
        res["within"].append(w["agree"])

    agrees = np.array([p["agree"] for p in res["per_process"]])
    fam = np.array([p["false_admit"] for p in res["per_process"]])
    fref = np.array([p["false_refuse"] for p in res["per_process"]])
    extras = np.concatenate([score(r, fit([x for j, x in enumerate(runs) if j != i]))["extra_ns"]
                             for i, r in enumerate(runs)])
    tR = np.concatenate([r["tR"] for r in runs])

    # the cost table a reader wants: total extra over the whole replay, and the
    # distribution of that extra over the decisions that were actually wrong
    miss = extras[extras > 0]
    n_decisions = int(len(extras))
    res["summary"] = dict(
        lopo_agree_median=float(np.median(agrees)),
        lopo_agree_min=float(agrees.min()), lopo_agree_max=float(agrees.max()),
        # macro: every process weighted equally; pooled: every decision weighted
        # equally.  They answer different questions and the paper quotes both.
        lopo_agree_macro=float(agrees.mean()),
        lopo_agree_pooled=float(1.0 - (fam.sum() + fref.sum()) / n_decisions),
        n_decisions=n_decisions,
        within_agree_median=float(np.median(res["within"])),
        false_admit_total=int(fam.sum()), false_refuse_total=int(fref.sum()),
        extra_total_ms=float(extras.sum() * 1e3),
        extra_pct_of_scope_sum=float(extras.sum() / tR.sum() * 100),
        miss_rate=float(len(miss) / len(extras)),
        miss_extra_p50_us=float(np.median(miss) * 1e6),
        miss_extra_p90_us=float(np.percentile(miss, 90) * 1e6),
        miss_extra_max_us=float(miss.max() * 1e6),
        miss_extra_median_pct_of_scope=float(
            np.median(miss / tR[extras > 0]) * 100))

    os.makedirs(OUT, exist_ok=True)
    with io.open(os.path.join(OUT, "lopo.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=float)
        f.write("\n")
    s = res["summary"]
    print("processes %d   within-run median %.1f%%   LOPO median %.1f%% (min %.1f, max %.1f)"
          % (len(runs), 100 * s["within_agree_median"], 100 * s["lopo_agree_median"],
             100 * s["lopo_agree_min"], 100 * s["lopo_agree_max"]))
    print("LOPO pooled %.1f%% and macro %.1f%% over %d decisions"
          % (100 * s["lopo_agree_pooled"], 100 * s["lopo_agree_macro"], s["n_decisions"]))
    print("LOPO misses: %d false admits, %d false refusals over %d corrections"
          % (s["false_admit_total"], s["false_refuse_total"], len(extras)))
    print("extra time %.1f ms = %.2f%% of the summed scope recompute; "
          "misrouted p50 %.1f us, p90 %.1f us"
          % (s["extra_total_ms"], s["extra_pct_of_scope_sum"],
             s["miss_extra_p50_us"], s["miss_extra_p90_us"]))
    print("-> " + os.path.join(OUT, "lopo.json"))


if __name__ == "__main__":
    main()
