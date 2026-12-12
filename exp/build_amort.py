#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""What the sorted copy costs to build, how much space it takes, and how many
corrections it takes to earn that back.

Every ratio in the paper is a correction-time ratio net of the build, which is a
legitimate design for a resident index and an incomplete answer to the title's
"pay".  This script closes it at the smallest useful scale: one pass to build
the (code, value) key over a scope of n rows, its resident bytes, and the number
of corrections at which the band's saving repays it, using the measured times of
the 24-cell grid (`exp/bigscope.json`).

  python exp/build_amort.py      writes exp/out/build_amort.json
"""
import io
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

BIG = 1 << 40
REPS = 7
D_TARGET = 0.183


def build_ns(n, reps=REPS):
    """Key construction + stable argsort + the companion lid array, timed as one
    pass -- the same three operations Store.__init__ performs."""
    rng = np.random.default_rng(7)
    code = np.zeros(n, dtype=np.int64)
    unit = rng.integers(1, 20, size=n).astype(np.int16)
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        key = code * BIG + unit.astype(np.int64)
        o = np.argsort(key, kind="stable")
        _ = key[o]
        _ = o.astype(np.int32)
        ts.append((time.perf_counter() - t0) * 1e9)
    # bytes per row: int64 key + int32 line id, and the same again for the
    # monetary axis the paper also maintains
    return float(np.median(ts)), 2 * (8 + 4)


def main():
    grid = json.load(io.open(os.path.join(HERE, "bigscope.json"), encoding="utf-8"))
    cells = [r for r in grid["rows"] if abs(r["dens"] - D_TARGET) < 0.02]
    if not cells:                     # the grid's densities are not exactly
        cells = sorted(grid["rows"], key=lambda r: abs(r["dens"] - D_TARGET))[:4]

    out = []
    for r in cells:
        n = int(r["n"])
        ns, bpr = build_ns(n)
        saving_us = float(r["tR"]) - float(r["tBf"])
        nstar = (ns / 1e3) / saving_us if saving_us > 0 else None
        out.append(dict(n=n, k=int(r["k"]), dens=r["dens"],
                        tR_us=float(r["tR"]), tBf_us=float(r["tBf"]),
                        ratio=float(r["tBf"] / r["tR"]),
                        build_us=ns / 1e3, build_ns_per_row=ns / n,
                        bytes_per_row=bpr, bytes_total=bpr * n,
                        saving_us=saving_us, break_even_corrections=nstar))

    res = dict(density_target=D_TARGET, reps=REPS, rows=out,
               note=("build = one stable argsort of (code, value) plus the line-id "
                     "array, two axes; break-even = build / (t_R - t_Bf) on the "
                     "same cell, and null where the band does not win there"))
    with io.open(os.path.join(OUT, "build_amort.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=float)
        f.write("\n")

    for r in out:
        be = ("never" if r["break_even_corrections"] is None
              else "%.0f corrections" % r["break_even_corrections"])
        print("n %7d  k %6d  build %8.1f us (%.1f ns/row, %.1f MB)  "
              "saving %8.1f us -> break-even %s"
              % (r["n"], r["k"], r["build_us"], r["build_ns_per_row"],
                 r["bytes_total"] / 1e6, r["saving_us"], be))
    print("-> " + os.path.join(OUT, "build_amort.json"))


if __name__ == "__main__":
    main()
