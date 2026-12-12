#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One unit, one bound: claim lines, not beneficiary-days, in the candidate count.

`realband.py` bounds the candidate count with min(N, S/l) where N is a count of
beneficiary-days.  A candidate is a *claim line*, and a day can hold several
lines, so N is not a ceiling on k unless one assumes one line per day.  With
positive-integer line units, a line in the band [l, h) carries at least l units,
so the line-level ceiling is

    k <= floor(S / l),        while the recomputation scope is C >= N,

and testing against kappa*N therefore trades a looser numerator for a tighter
denominator: it remains a sufficient test for retrieval, not an estimate of the
line-level scope.  This script recomputes every bounded move under that pairing
and reports which certificates survive.  It reads the per-move aggregates that
`realband.py` stored, so it needs no CMS file.

  python exp/units_bound.py     writes exp/out/units_bound.json
"""
import io
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
KAPPA, DP = 0.214, 199.0


def ceilings(r):
    """(old, new) ceilings on the candidate count, and what each certifies."""
    l, S, N = float(r["lo"]), float(r["S_total"]), float(r["N"])
    k_old = N if l == 0 else min(N, S / l)          # day-level, one line per day
    k_new = N if l == 0 else float(np.floor(S / l))  # line-level, integer units
    return k_old, k_new


def main():
    d = json.load(io.open(os.path.join(HERE, "realband.json"), encoding="utf-8"))
    rows = [r for r in d["rows"] if r.get("status") == "bounded"]

    out = []
    for r in rows:
        k_old, k_new = ceilings(r)
        N = float(r["N"])
        out.append(dict(code=r["code"], lo=r["lo"], hi=r["hi"], N=int(N),
                        S=int(r["S_total"]), k_old=k_old, k_new=k_new,
                        dens_old=k_old / N, dens_new=k_new / N,
                        admit_old=bool(k_old + DP < KAPPA * N),
                        admit_new=bool(k_new + DP < KAPPA * N)))

    n = len(out)
    a_old = sum(1 for r in out if r["admit_old"])
    a_new = sum(1 for r in out if r["admit_new"])
    d_old = np.array([r["dens_old"] for r in out])
    d_new = np.array([r["dens_new"] for r in out])
    changed = [r for r in out if r["admit_old"] != r["admit_new"]]
    Kold = sum(r["k_old"] for r in out)
    Knew = sum(r["k_new"] for r in out)
    Ntot = sum(r["N"] for r in out)

    res = dict(kappa=KAPPA, dp=DP, n=n, admit_old=a_old, admit_new=a_new,
               silent_new=n - a_new, refuse_new=0,
               changed=[dict(code=r["code"], lo=r["lo"], hi=r["hi"],
                             admit_old=r["admit_old"], admit_new=r["admit_new"],
                             dens_old=r["dens_old"], dens_new=r["dens_new"])
                        for r in changed],
               dens_old=dict(p25=float(np.percentile(d_old, 25)),
                             p50=float(np.percentile(d_old, 50)),
                             one=int(np.sum(d_old > 0.999))),
               dens_new=dict(p25=float(np.percentile(d_new, 25)),
                             p50=float(np.percentile(d_new, 50)),
                             one=int(np.sum(d_new > 0.999))),
               weighted_old=Kold / Ntot, weighted_new=Knew / Ntot,
               empty_by_aggregate=sum(1 for r in out if r["S"] - r["N"] + 1 < r["lo"]),
               note=("day-level ceiling min(N,S/l) replaced by line-level "
                     "floor(S/l) against the conservative denominator N"))

    with io.open(os.path.join(OUT, "units_bound.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=float)
        f.write("\n")

    print("bounded moves %d" % n)
    print("certify retrieval: day-level %d -> line-level %d ; silent %d ; refuse 0"
          % (a_old, a_new, n - a_new))
    print("ceiling k/N: p25 %.2f -> %.2f, median %.2f -> %.2f, at 1: %d -> %d"
          % (res["dens_old"]["p25"], res["dens_new"]["p25"],
             res["dens_old"]["p50"], res["dens_new"]["p50"],
             res["dens_old"]["one"], res["dens_new"]["one"]))
    print("weighted ceiling %.3f -> %.3f ; empty by aggregate %d"
          % (res["weighted_old"], res["weighted_new"], res["empty_by_aggregate"]))
    print("moves whose certificate changed: %d" % len(changed))
    for r in changed:
        print("   %-7s lo %-4d hi %-5d admit %s -> %s   ceiling %.2f -> %.2f"
              % (r["code"], r["lo"], r["hi"], r["admit_old"], r["admit_new"],
                 r["dens_old"], r["dens_new"]))
    print("-> " + os.path.join(OUT, "units_bound.json"))


if __name__ == "__main__":
    main()
