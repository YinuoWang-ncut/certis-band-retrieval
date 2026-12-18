#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The third host: the same replay script on a two-vCPU Linux cloud guest.

Seven processes of `exp/veto_duel_rot.py --batches 60 --rep K` were run on a
different machine class (AMD EPYC 9Y24, 2 vCPU, 4 GB, Linux, Python 3.12.11,
numpy 1.26.4) and their records are stored as `exp/out/vm_rot_0..6.json`.
This script refits the paper's two lines in each record with the same function
the reference fits use (`exp/alt600.two_lines`) and prints the medians the
Threats paragraph quotes next to the reference host's own span over its 23
alternating fits.

The stream is checked, not assumed: every record replays the 600 corrections
with the same scopes (n), while the candidate count (k) of a correction is a
function of the cap values the platform attaches to codes and differs for part
of the 600.  The 600 scopes, their order and the number above each floor are
therefore the same; k is not.

Run from the release root:  python exp/third_host.py
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import alt600 as A                                        # noqa: E402

OUT = os.path.join(HERE, "out")
HOST = dict(cpu="AMD EPYC 9Y24", vcpu=2, mem_gb=4.0, os="Linux",
            python="3.12.11", numpy="1.26.4", Q_us=A.Q_PAPER)


def main():
    files = sorted(glob.glob(os.path.join(OUT, "vm_rot_*.json")))
    if not files:
        print("no exp/out/vm_rot_*.json: nothing to refit")
        return 1
    runs = []
    for path in files:
        f = A.load(path, 600)
        t = A.two_lines(f["tR"], f["tB"], f["n"], f["k"])
        runs.append(dict(
            file=os.path.basename(path),
            cR_ns=t["aR_ns"], cB_ns=t["aB_ns"], kappa=t["kappa"], dp=t["p"],
            n0=t["p"] / t["kappa"], dp_q3_0=t["dp_q3.0"],
            n0_q3_0=t["n0_q3.0"],
            R2_tR=A.r2(f["n"], f["tR"]), R2_tB=A.r2(f["k"], f["tB"]),
            band_win=int(np.sum(f["tB"] < f["tR"]))))

    keys = ("cR_ns", "cB_ns", "kappa", "dp", "n0", "n0_q3_0")
    med = {k: float(np.median([r[k] for r in runs])) for k in keys}
    span = {k: [float(min(r[k] for r in runs)),
                 float(max(r[k] for r in runs))] for k in keys}

    ref = json.load(open(os.path.join(OUT, "alt600.json"),
                         encoding="utf-8"))["fits"]["alt"]
    ref_n0 = [r["p"] / r["kappa"] for r in ref]
    ref_nq = [r["n0_q3.0"] for r in ref]
    reference = dict(runs=len(ref),
                     n0_span=[float(min(ref_n0)), float(max(ref_n0))],
                     n0_median=float(np.median(ref_n0)),
                     n0_q3_0_span=[float(min(ref_nq)), float(max(ref_nq))],
                     n0_q3_0_median=float(np.median(ref_nq)))

    rec = A.load(os.path.join(OUT, "veto_duel_rot_0.json"), 600)
    f0 = A.load(files[0], 600)
    k_same_runs = [int(np.sum(A.load(p, 600)["k"] == rec["k"]))
                   for p in files]
    stream = dict(
        n_same=int(sum(int(np.array_equal(A.load(p, 600)["n"], rec["n"]))
                       for p in files)),
        k_same_per_run=k_same_runs,
        k_same_mean=float(np.mean(k_same_runs)),
        runs=len(files), n=600,
        n_range=[float(f0["n"].min()), float(f0["n"].max())],
        n_median=float(np.median(f0["n"])),
        k_range=[float(f0["k"].min()), float(f0["k"].max())],
        k_median=float(np.median(f0["k"])),
        rec_k_median=float(np.median(rec["k"])))

    inside = dict(n0=bool(reference["n0_span"][0] <= med["n0"]
                          <= reference["n0_span"][1]),
                  n0_q3_0=bool(reference["n0_q3_0_span"][0] <= med["n0_q3_0"]
                               <= reference["n0_q3_0_span"][1]))

    out = dict(host=HOST, runs=runs, median=med, span=span,
               reference=reference, inside_reference_span=inside,
               stream=stream)
    with open(os.path.join(OUT, "third_host.json"), "w",
              encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)

    print("third host: %(cpu)s, %(vcpu)d vCPU, %(mem_gb).0f GB, %(os)s, "
          "Python %(python)s, numpy %(numpy)s" % HOST)
    for r in runs:
        print("  %-12s c_R %5.2f ns  c_B %6.2f ns  kappa %.4f  dp %6.1f  "
              "n0 %4.0f  n0+Q %4.0f  R2 %.3f  bandwin %d"
              % (r["file"], r["cR_ns"], r["cB_ns"], r["kappa"], r["dp"],
                 r["n0"], r["n0_q3_0"], r["R2_tR"], r["band_win"]))
    print("median over %d processes: kappa %.3f [%.3f, %.3f]  dp %.1f  "
          "n0 %.0f [%.0f, %.0f]  n0+Q %.0f [%.0f, %.0f]"
          % (len(runs), med["kappa"], span["kappa"][0], span["kappa"][1],
             med["dp"], med["n0"], span["n0"][0], span["n0"][1],
             med["n0_q3_0"], span["n0_q3_0"][0], span["n0_q3_0"][1]))
    print("reference host, %d alternating fits: n0 %.0f--%.0f (median %.0f), "
          "n0+Q %.0f--%.0f (median %.0f)"
          % (reference["runs"], reference["n0_span"][0],
             reference["n0_span"][1], reference["n0_median"],
             reference["n0_q3_0_span"][0], reference["n0_q3_0_span"][1],
             reference["n0_q3_0_median"]))
    print("third-host medians inside the reference spans: n0 %s, n0+Q %s"
          % (inside["n0"], inside["n0_q3_0"]))
    print("stream: n identical to the recorded run in %d/%d processes x 600; "
          "k identical in %.0f/600 on average (median k %.0f here, %.0f recorded)"
          % (stream["n_same"], stream["runs"], stream["k_same_mean"],
             stream["k_median"], stream["rec_k_median"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())