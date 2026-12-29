#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The 480-cell calibration grid on which the constant cutoff s = 0.25 was fixed.

The criterion k + dp < kappa n has two fitted numbers; the baseline it is scored
against, "band iff k/n < s", has one.  That one number is chosen on the fitted
instance's own grid (F, 8 n-levels x 10 k-levels x 6 bare layouts = 480 cells),
never on the 2,940 held-out cells and never on the external scopes.  This
script materialises those 480 cells and re-derives s*, so the choice of 0.25
is auditable instead of quoted.

Sweep convention (identical to `exp/n0_holdout/analyze.py::selectivity`): sort
the 480 cells by k/n and sweep the threshold upward over the observed ratios;
the cutoff is the smallest ratio that attains the maximum fit accuracy, with the
tied ratio counted on the band side.  The frozen value s = 0.25 is the lower
edge of the maximising plateau; applying `< s` instead of `<= s` on the same
grid gives the lower number recorded as `accuracy_strict_at_0p25`.

It reads `exp/n0_holdout/n0_holdout.json` only (no timing) and writes
`exp/out/grid480.json`:

  cells      480 rows: layout, n, k, k/n, measured winner (tB < tR), band?
  summary    per layout: cells, band wins, accuracy at s = 0.25, best ratio
  pooled     accuracy at s = 0.25 (inclusive and strict), maximiser plateau
  definition which n and k levels, whose coefficient grid, and the tie rule

  python exp/table480_cutoff.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "n0_holdout", "n0_holdout.json")
OUT = os.path.join(HERE, "out", "grid480.json")
ORDER = ["numpy", "pyloop", "sqlite", "java c2", "java c1", "java int"]


def build(F, fn, fk):
    cells = []
    for lay in ORDER:
        b = F["backends"][lay]
        tR = {int(k): v for k, v in b["tR"].items()}
        tB = {int(k): v for k, v in b["tB"].items()}
        for n in fn:
            for k in fk:
                cells.append(dict(layout=lay, n=n, k=k, ratio=k / n,
                                  win=bool(tB[k] < tR[n])))
    return cells


def sweep(cells, inclusive=True):
    """Best fit accuracy over thresholds drawn from the observed ratios.

    Returns (accuracy, smallest observed ratio attaining it).  With
    inclusive=True the tied ratio is counted on the band side (the frozen
    convention); inclusive=False scores the strict rule k/n < s.
    """
    rs = sorted(set(c["ratio"] for c in cells))
    full = max(rs) * 2.0
    best = (-1.0, 0.0)
    for s in rs + [full]:
        a = acc(cells, s, inclusive)
        if a > best[0] + 1e-12:
            best = (a, s)
    return best


def acc(cells, s, inclusive=True):
    ok = sum(1 for c in cells
             if c["win"] == (c["ratio"] <= s if inclusive else c["ratio"] < s))
    return ok / len(cells)


def main():
    doc = json.load(open(SRC, encoding="utf-8"))
    F = doc["instances"][0]
    fn = sorted(set(doc["fit_ns"]))
    fk = sorted(set(doc["fit_ks"]))
    cells = build(F, fn, fk)
    for c in cells:
        c["pred25"] = bool(c["ratio"] <= 0.25)

    best_acc, best_s = sweep(cells, inclusive=True)
    # plateau: upper edge = largest observed ratio still reaching best_acc
    rs = sorted(set(c["ratio"] for c in cells))
    plateau = [s for s in rs if abs(acc(cells, s, True) - best_acc) <= 1e-12]
    best_acc_lt, best_s_lt = sweep(cells, inclusive=False)

    per = {}
    for lay in ORDER:
        lc = [c for c in cells if c["layout"] == lay]
        la, ls = sweep(lc, inclusive=True)
        per[lay] = dict(cells=len(lc),
                        band_wins=sum(1 for c in lc if c["win"]),
                        acc_at_0p25=round(100.0 * acc(lc, 0.25, True), 1),
                        best_ratio=round(ls, 4), best_acc=round(100.0 * la, 1))

    out = dict(
        source="exp/n0_holdout/n0_holdout.json, instance %s (the fitted instance)" % F["tag"],
        definition="band iff k/n <= s on the fit grid; cells are 8 fit_ns x 10 fit_ks x 6 bare layouts",
        sweep="smallest observed ratio attaining the maximum fit accuracy (analyze.py::selectivity)",
        n_levels=fn, k_levels=fk, n_cells=len(cells),
        band_wins=sum(1 for c in cells if c["win"]),
        accuracy_at_0p25=round(100.0 * acc(cells, 0.25, True), 2),
        accuracy_strict_at_0p25=round(100.0 * acc(cells, 0.25, False), 2),
        ties_at_0p25=sum(1 for c in cells if abs(c["ratio"] - 0.25) < 1e-12),
        band_wins_among_ties=sum(1 for c in cells
                                 if abs(c["ratio"] - 0.25) < 1e-12 and c["win"]),
        best_ratio=round(best_s, 4), best_acc=round(100.0 * best_acc, 2),
        plateau_lo=round(min(plateau), 4), plateau_hi=round(max(plateau), 4),
        strict_sweep_best_ratio=round(best_s_lt, 4),
        strict_sweep_best_acc=round(100.0 * best_acc_lt, 2),
        per_layout=per,
        cells=[dict(layout=c["layout"], n=c["n"], k=c["k"], win=c["win"],
                    pred25=c["pred25"]) for c in cells])
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1)
    print("wrote exp/out/grid480.json")
    print("cells %d  band wins %d  acc(<=0.25) %.2f%%  acc(<0.25) %.2f%%  ties@0.25 %d"
          % (len(cells), out["band_wins"], out["accuracy_at_0p25"],
             out["accuracy_strict_at_0p25"], out["ties_at_0p25"]))
    print("best ratio %.4f (%.2f%%), plateau %.4f..%.4f; strict sweep best %.4f (%.2f%%)"
          % (best_s, 100.0 * best_acc, out["plateau_lo"], out["plateau_hi"],
             best_s_lt, 100.0 * best_acc_lt))
    for lay in ORDER:
        p = per[lay]
        print("  %-9s cells %d  band wins %d  acc@0.25 %5.1f%%  best s %.4f (%.1f%%)"
              % (lay, p["cells"], p["band_wins"], p["acc_at_0p25"], p["best_ratio"], p["best_acc"]))


if __name__ == "__main__":
    main()