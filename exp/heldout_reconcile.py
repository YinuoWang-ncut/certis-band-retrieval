#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Reconcile the two held-out populations behind the same cutoff 0.25.

Reads only stored records:
  * exp/n0_holdout/n0_holdout.json   (2,940 held-out (n,k) cells, 6 bare layouts)
  * 23 process logs used by Table 7  (13,800 replay decisions: 9 veto_duel_rot + 14 calib_series)
  * exp/out/p2_1_lopo_calibration.json (per-process leave-one-out tuples)

Writes exp/out/heldout_reconcile.json.  No timing, no corpus, no network.
"""
import glob
import io
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ORDER = ["numpy", "pyloop", "sqlite", "java c2", "java c1", "java int"]
SEED, NREP = 20261229, 2000


def q(a, p):
    return float(np.percentile(a, p))


def summarize(n, k, win, cut_ok, crit_ok):
    dens = np.divide(k, n, out=np.zeros_like(k), where=n > 0)
    out = dict(
        n=int(len(n)),
        n_median=float(np.median(n)), n_q25=q(n, 25), n_q75=q(n, 75),
        n_min=float(n.min()), n_max=float(n.max()),
        share_n_lt594=float(np.mean(n < 594)),
        k_over_n_median=float(np.median(dens)),
        k_over_n_q25=q(dens, 25), k_over_n_q75=q(dens, 75),
        share_k_over_n_lt025=float(np.mean(dens < 0.25)),
        band_win_pct=float(100.0 * win.mean()),
        cutoff_right_pct=float(100.0 * cut_ok.mean()),
        criterion_right_pct=float(100.0 * crit_ok.mean()),
    )
    small = n < 594
    out["small"] = dict(
        n=int(small.sum()),
        share=float(small.mean()),
        share_k_over_n_lt025=float(np.mean(dens[small] < 0.25)),
        band_win_pct=float(100.0 * win[small].mean()),
        cutoff_right_pct=float(100.0 * cut_ok[small].mean()),
        criterion_right_pct=float(100.0 * crit_ok[small].mean()),
    )
    return out


def cells():
    doc = json.load(io.open(os.path.join(HERE, "n0_holdout", "n0_holdout.json"), encoding="utf-8"))
    n, k, win, cut_ok, crit_ok = [], [], [], [], []
    by = {t: [[], [], []] for t in ORDER}
    for target in ORDER:
        c0 = doc["instances"][0]["backends"][target]["coef"]
        for hold in doc["instances"][1:]:
            b = hold["backends"][target]
            tR = {int(x): v for x, v in b["tR"].items()}
            tB = {int(x): v for x, v in b["tB"].items()}
            for nn in sorted(tR):
                for kk in sorted(tB):
                    w = tB[kk] < tR[nn]
                    co = (kk / nn < 0.25) == w
                    cr = ((c0["dp"] + kk) < c0["kappa"] * nn) == w
                    n.append(nn); k.append(kk); win.append(w)
                    cut_ok.append(co); crit_ok.append(cr)
                    by[target][0].append(co); by[target][1].append(cr); by[target][2].append(w)
    out = summarize(np.asarray(n, float), np.asarray(k, float),
                    np.asarray(win, bool), np.asarray(cut_ok, bool), np.asarray(crit_ok, bool))
    out["per_layout"] = []
    for t in ORDER:
        co = np.asarray(by[t][0], bool); cr = np.asarray(by[t][1], bool)
        out["per_layout"].append(dict(
            layout=t, n=int(len(co)),
            cutoff_right_pct=float(100.0 * co.mean()),
            criterion_right_pct=float(100.0 * cr.mean()),
            delta_pp=float(100.0 * (cr.mean() - co.mean()))))
    return out


def replay():
    files = sorted(glob.glob(os.path.join(OUT, "veto_duel_rot_*.json"))) + \
            sorted(glob.glob(os.path.join(OUT, "calib_series_*.json")))
    cal = json.load(io.open(os.path.join(OUT, "p2_1_lopo_calibration.json"), encoding="utf-8"))
    folds = {x["name"]: x for x in cal["fold_tuples"]}
    n, k, win, cut_ok, crit_ok = [], [], [], [], []
    for p in files:
        d = json.load(io.open(p, encoding="utf-8"))
        nn = np.asarray(d["n_scope"], float)
        kk = np.asarray(d["n_band"], float)
        tr = np.asarray(d["tR"], float)
        tb = np.asarray(d["tB"], float)
        w = tb < tr
        f = folds[os.path.basename(p)]
        c = (kk / nn < 0.25)
        crit = (kk + f["dp"]) < f["kappa"] * nn
        n.append(nn); k.append(kk); win.append(w)
        cut_ok.append(c == w); crit_ok.append(crit == w)
    return summarize(np.concatenate(n), np.concatenate(k),
                     np.concatenate(win), np.concatenate(cut_ok), np.concatenate(crit_ok))


def main():
    out = dict(cells_2940=cells(), replay_13800=replay(),
               note=("cells: 2,940 (n,k) points from H1-H3 of the held-out generator, "
                     "6 bare layouts, each scored with the layout's fit on instance F; "
                     "replay: 23 process logs x 600 decisions, criterion scored with the "
                     "leave-one-process-out fold tuple, cutoff k/n < 0.25 on both."))
    path = os.path.join(OUT, "heldout_reconcile.json")
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print("wrote", path)
    for key in ("cells_2940", "replay_13800"):
        v = out[key]
        print(key, "n=%d" % v["n"], "med n=%.0f [%.0f, %.0f]" % (v["n_median"], v["n_q25"], v["n_q75"]),
              "n<594=%.1f%%" % (100 * v["share_n_lt594"]),
              "dens med=%.3f [%.3f, %.3f]" % (v["k_over_n_median"], v["k_over_n_q25"], v["k_over_n_q75"]),
              "band=%.1f%% cut=%.1f%% crit=%.1f%%" % (
                  v["band_win_pct"], v["cutoff_right_pct"], v["criterion_right_pct"]))
        s = v["small"]
        print("   small n<594: share=%.1f%%, k/n<0.25=%.1f%%, band=%.1f%%, cut=%.1f%%, crit=%.1f%%" % (
            100 * s["share"], 100 * s["share_k_over_n_lt025"], s["band_win_pct"],
            s["cutoff_right_pct"], s["criterion_right_pct"]))


if __name__ == "__main__":
    main()