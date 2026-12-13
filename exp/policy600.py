#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Three routing policies over the 600 corrections, composed from recorded arms.

Why this file exists
--------------------
The paper prints the criterion and the two floors, but never prices the three
policies a deployment can actually run: recompute the scope every time; pay the
probe and then choose by (9); or apply the scope-only veto of (10) first and buy
the probe only on the corrections that survive it.  The last one is what (10) is
for, and its cost has never been reported next to the other two.

What it reads, and what it does not re-measure
----------------------------------------------
`exp/out/veto_duel_rot_*.json`: the 600 corrections under the alternating-order
protocol, each with its scope length n, its candidate count k, and the two arms
tR, tB as the mean of one cold and one warm observation.  Nothing here times
anything.  A policy's cost is a composition of those recorded arms plus the
probe at the calibrated 3.0 us, which is the same accounting the paper applies
to its routed cells, so the number is a statement about *which arm a policy
picks*, not a new stopwatch on the picking.

The criterion is the paper's own tuple, not refitted here: k + 198.8 < 0.2142 n
picks the band once k is known, and n >= 1,005 is the scope below which no
candidate count admits the band, so the veto refuses the probe without reading
k.  The second table prices the same three policies at the published scope
sizes from `exp/out/mp_run*.json`, where the band's sign is known to change.

  python policy600.py        # prints both tables, writes exp/out/policy600.json
"""
import glob
import io
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

KAPPA = 0.2142          # order-controlled record, Table 4
DP = 198.8              # its probe term, in candidate units
PROBE_US = 3.0          # the probe, Table 4's n0+Q convention
FLOOR = 1005            # p/kappa, probe inclusive


def policies(n, k, tR, tB, probe=PROBE_US, floor=FLOOR):
    band = (k + DP) < KAPPA * n
    fixed = tR.copy()
    probe9 = probe + np.where(band, tB, tR)
    survive = n >= floor
    veto10 = np.where(survive, probe + np.where(band, tB, tR), tR)
    return dict(band=band, survive=survive, fixed=fixed, probe9=probe9,
                veto10=veto10)


def main():
    rot = sorted(glob.glob(os.path.join(OUT, "veto_duel_rot_*.json")))
    if not rot:
        raise SystemExit("need exp/out/veto_duel_rot_*.json (the 600-correction "
                         "replay under the alternating protocol)")
    tot = {"fixed": [], "probe9": [], "veto10": []}
    probes, banded, below = [], [], []
    for f in rot:
        d = json.load(io.open(f, encoding="utf-8"))
        n = np.asarray(d["n_scope"], float)
        k = np.asarray(d["n_band"], float)
        tR = np.asarray(d["tR"], float) * 1e6
        tB = np.asarray(d["tB"], float) * 1e6
        p = policies(n, k, tR, tB)
        for key in tot:
            tot[key].append(float(np.sum(p[key])))
        probes.append(int(p["survive"].sum()))
        banded.append(int(p["band"].sum()))
        below.append(int((~p["survive"]).sum()))

    med = {k: float(np.median(v)) for k, v in tot.items()}
    print("the 600 corrections, %d alternating runs, arms composed with the "
          "calibrated tuple" % len(rot))
    print("  band by (9): %d of 600;  scope below the floor: %d;  probes bought "
          "by the veto: %d of 600"
          % (int(np.median(banded)), int(np.median(below)), int(np.median(probes))))
    print("  %-11s %10s %10s" % ("policy", "total us", "vs fixed"))
    for key, name in (("fixed", "fixed"), ("probe9", "probe-first"),
                      ("veto10", "veto-first")):
        print("  %-11s %10.0f %9.2fx" % (name, med[key], med[key] / med["fixed"]))
    print("  the veto refuses %d probes and recovers %.0f us of the %.0f it "
          "costs to probe every correction"
          % (600 - int(np.median(probes)), med["probe9"] - med["veto10"],
             med["probe9"] - med["fixed"]))

    cells = []
    runs = [json.load(io.open(f, encoding="utf-8"))
            for f in sorted(glob.glob(os.path.join(OUT, "mp_run*.json")))]
    if runs:
        print()
        print("  the published scope sizes, medians over %d processes:" % len(runs))
        print("  %-7s %6s %8s %8s %8s %8s %8s %11s"
              % ("cell", "d", "n", "k", "A", "B", "C", "B/A  C/A"))
        for i, r0 in enumerate(runs[0]["rows"]):
            rs = [run["rows"][i] for run in runs]
            n_ = float(r0["n"])
            k_ = float(np.median([r["k"] for r in rs]))
            tR_ = float(np.median([r["tR"] for r in rs]))
            tB_ = float(np.median([r["tB"] for r in rs]))
            tQ_ = float(np.median([r["tQ"] for r in rs]))
            p = policies(np.array([n_]), np.array([k_]), np.array([tR_]),
                         np.array([tB_]), probe=tQ_)
            cells.append(dict(tag=r0["tag"], d=round(r0["dens"], 3), n=int(n_),
                              k=int(k_), A=float(p["fixed"][0]),
                              B=float(p["probe9"][0]), C=float(p["veto10"][0]),
                              band=bool(p["band"][0])))
            print("  %-7s %6.3f %8d %8d %8.1f %8.1f %8.1f %5.2f %5.2f"
                  % (r0["tag"], r0["dens"], n_, k_, p["fixed"][0],
                     p["probe9"][0], p["veto10"][0],
                     p["probe9"][0] / p["fixed"][0],
                     p["veto10"][0] / p["fixed"][0]))

    res = dict(source=[os.path.basename(f) for f in rot],
               tuple=dict(kappa=KAPPA, dp=DP, probe_us=PROBE_US, floor=FLOOR),
               n_runs=len(rot), n_corr=600,
               band_by_9=int(np.median(banded)),
               below_floor=int(np.median(below)),
               probes_bought=int(np.median(probes)),
               totals_us=med,
               ratio_to_fixed={k: med[k] / med["fixed"] for k in med},
               cells_published=cells)
    with io.open(os.path.join(OUT, "policy600.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
    print("\nwrote exp/out/policy600.json")


if __name__ == "__main__":
    main()
