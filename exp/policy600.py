#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Three routing policies over the 600 corrections, composed from recorded arms.

Why this file exists
--------------------
The paper prints two criteria and their two floors, but never prices the three
policies a deployment can actually run: recompute the scope every time; pay the
probe and choose by the post-probe selector; or apply the scope-only veto first
and buy the probe only on the corrections that survive it.  The last one is what
(10) is for, and its cost has never been reported next to the other two.

One record, two criteria
------------------------
Both criteria come from the same calibration record --- the order-controlled fit
of Table IV, imported from `certis.CALIB`, not restated here:

    post-probe   k + dp < kappa n          the probe is paid, so Q cancels
    probe-free   kappa n <= dp + Q/c_B     against a recompute that never probes

`dp` is a length in candidates and `Q/c_B` is the probe expressed in the same
unit at the candidate marginal cost c_B, so the two terms add.  Nothing mixes
the order-controlled `kappa` with the scan-first `dp`: an earlier revision of
this file did exactly that, which put the verification-only floor near 928 rows
instead of 594 while the probe-inclusive floor stayed hard-coded at 1,005.

What it reads, and what it does not re-measure
----------------------------------------------
`exp/out/veto_duel_rot_*.json`: the 600 corrections under the alternating-order
protocol, each with its scope length n, its candidate count k, and the two arms
tR, tB as the mean of one cold and one warm observation.  Nothing here times
anything: a policy's cost is a composition of those recorded arms plus the probe
at the calibrated price, so the number says *which arm a policy picks*, not how
fast the picking was.

Two secondary tables use the same record: the twelve published cells of
`exp/out/mp_run*.json`, where each cell carries its own probe price tQ (so the
veto is evaluated at tQ/c_B, not at the global 3.0 us), and the criterion's
agreement with those cells' stopwatch verdicts, which the paper quotes as
10--12 of twelve in three processes.

  python policy600.py        # prints the tables, writes exp/out/policy600.json
"""
import glob
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
sys.path.insert(0, ROOT)

import certis as C  # noqa: E402  the one calibration record, not a copy

# The record is named here, not inherited from CERTIS_RECORD: this file reports
# the order-controlled composition the paper prints, so an environment variable
# must not be able to relabel its output.  Row lengths are read off the same
# record, which is why the two floors below are consistent by construction.
REC = dict(C.CALIB["order-controlled"])
KAPPA = REC["kappa"]                 # 0.2143, order-controlled (Table IV)
DP = REC["dp"]                       # 127.4 candidates, verification only
Q_ROWS = REC["q_rows"]               # the 3.0 us probe in candidate units: 88
PROBE_US = 3.0                       # Table IV's n0+Q convention
C_B_NS = PROBE_US * 1e3 / Q_ROWS     # candidate marginal cost, ns per row
FLOOR_POST = round(DP / KAPPA)               # 594, verification only
FLOOR_PRE = round((DP + Q_ROWS) / KAPPA)     # 1,005, probe charged


def policy(n, k, tR, tB, probe_us=PROBE_US, q_rows=Q_ROWS):
    """Compose the three policies for one correction (or a vector of them)."""
    n, k, tR, tB = (np.atleast_1d(np.asarray(x, float)) for x in (n, k, tR, tB))
    band = (k + DP) < KAPPA * n          # (9): the probe is already paid
    veto = KAPPA * n <= (DP + q_rows)    # (10): no candidate count admits it
    fixed = tR
    probe9 = probe_us + np.where(band, tB, tR)
    veto10 = np.where(veto, tR, probe9)
    return dict(band=band, veto=veto, fixed=fixed, probe9=probe9, veto10=veto10)


def main():
    rot = sorted(glob.glob(os.path.join(OUT, "veto_duel_rot_*.json")))
    if not rot:
        raise SystemExit("need exp/out/veto_duel_rot_*.json (the 600-correction "
                         "replay under the alternating protocol)")

    print("the 600 corrections, %d alternating runs" % len(rot))
    print("  record: kappa %.4f, dp %.1f rows, probe %.1f us = %.1f rows, "
          "floors %d / %d" % (KAPPA, DP, PROBE_US, Q_ROWS, FLOOR_POST, FLOOR_PRE))

    tot = {"fixed": [], "probe9": [], "veto10": []}
    banded, vetoed, bought, inside = [], [], [], []
    for f in rot:
        d = json.load(io.open(f, encoding="utf-8"))
        p = policy(d["n_scope"], d["n_band"],
                   np.asarray(d["tR"], float) * 1e6, np.asarray(d["tB"], float) * 1e6,
                   PROBE_US, Q_ROWS)
        for key in tot:                       # sum inside a run, median across runs
            tot[key].append(float(np.sum(p[key])))
        banded.append(int(np.sum(p["band"])))
        inside.append(int(np.sum(p["band"] & p["veto"])))
        vetoed.append(int(np.sum(p["veto"])))
        bought.append(int(np.sum(~p["veto"])))

    med = {k: float(np.median(v)) for k, v in tot.items()}
    n_band, n_veto, n_buy = (int(np.median(banded)), int(np.median(vetoed)),
                             int(np.median(bought)))
    n_band_inside = int(np.median(inside))
    print("  band taken by (9): %d of 600;  vetoed by (10): %d;  probes bought: %d"
          % (n_band, n_veto, n_buy))
    print("  %-11s %10s %9s" % ("policy", "total us", "vs fixed"))
    for key, name in (("fixed", "fixed"), ("probe9", "probe-first"),
                      ("veto10", "veto-first")):
        print("  %-11s %10.1f %8.3fx" % (name, med[key], med[key] / med["fixed"]))
    print("  %d of the %d band choices fall inside the vetoed %d (n between the "
          "two floors)" % (n_band_inside, n_band, n_veto))
    print("  the veto saves %.0f us of probe-first and still costs %.1f%% more "
          "than the fixed scan" % (med["probe9"] - med["veto10"],
                                   100 * (med["veto10"] / med["fixed"] - 1)))

    # ---- the twelve published cells, each at its own probe price ------------
    cells, cells12 = [], {}
    runs = [json.load(io.open(f, encoding="utf-8"))
            for f in sorted(glob.glob(os.path.join(OUT, "mp_run*.json")))]
    if runs:
        print("\n  the published cells, medians over %d processes" % len(runs))
        print("  %-7s %6s %8s %8s %8s %8s %10s  %-4s %-4s %-4s"
              % ("cell", "d", "n", "k", "tQ", "A", "B    C/A", "band", "meas",
                 "veto"))
        agree_counts = []
        for i, r0 in enumerate(runs[0]["rows"]):
            rs = [run["rows"][i] for run in runs]
            n_ = float(r0["n"])
            k_ = float(np.median([r["k"] for r in rs]))
            tR_ = float(np.median([r["tR"] for r in rs]))
            tB_ = float(np.median([r["tB"] for r in rs]))
            tQ_ = float(np.median([r["tQ"] for r in rs]))
            q_cell = tQ_ * 1e3 / C_B_NS          # this cell's probe, in rows
            p = policy(n_, k_, tR_, tB_, tQ_, q_cell)
            cells.append(dict(tag=r0["tag"], d=round(r0["dens"], 3), n=int(n_),
                              k=int(k_), probe_us=round(tQ_, 2),
                              fixed=float(p["fixed"][0]), probe9=float(p["probe9"][0]),
                              veto10=float(p["veto10"][0]),
                              band=bool(p["band"][0]), veto=bool(p["veto"][0])))
            print("  %-7s %6.3f %8d %8d %8.1f %8.1f %8.1f %10.2f  %-4s %-4s %-4s"
                  % (r0["tag"], r0["dens"], n_, k_, tQ_, p["fixed"][0],
                     p["probe9"][0], p["veto10"][0] / p["fixed"][0],
                     "yes" if p["band"][0] else "no",
                     "yes" if r0["meas_band"] else "no",
                     "yes" if p["veto"][0] else "no"))
        for run in runs:   # the criterion against each process's stopwatch
            ok = 0
            for r in run["rows"]:
                pred = bool(float(r["k"]) + DP < KAPPA * float(r["n"]))
                ok += int(pred == bool(r["meas_band"]))
            agree_counts.append(ok)
        print("  criterion vs stopwatch, per process: %s of twelve"
              % " / ".join(str(x) for x in agree_counts))
        cells12 = dict(agree=agree_counts, of=len(runs[0]["rows"]))

    res = dict(source=[os.path.basename(f) for f in rot],
               tuple=dict(record="order-controlled", kappa=KAPPA, dp=DP,
                          q_rows=Q_ROWS, probe_us=PROBE_US, c_b_ns=C_B_NS,
                          floor_post=FLOOR_POST, floor_pre=FLOOR_PRE),
               n_runs=len(rot), n_corr=600,
               band_by_9=n_band, band_inside_veto=n_band_inside,
               below_floor=n_veto, probes_bought=n_buy,
               totals_us=med,
               ratio_to_fixed={k: med[k] / med["fixed"] for k in med},
               cells_published=cells, cells12=cells12)
    with io.open(os.path.join(OUT, "policy600.json"), "w", encoding="utf-8",
                 newline="\n") as fh:
        json.dump(res, fh, indent=1)
        fh.write("\n")
    print("\nwrote exp/out/policy600.json")


if __name__ == "__main__":
    main()
