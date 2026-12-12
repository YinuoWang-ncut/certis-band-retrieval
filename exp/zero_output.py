#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Two ways to produce no output, and why one of them is cheap.

A correction that flips nothing can arrive in two shapes, and the paper's
timings only covered the first:

  empty band      no candidate carries a judged quantity in the band, so the
                  cost is the probe plus fixed overhead -- O(1) in k, because
                  k = 0;
  masked band     candidates exist and are all suppressed (another rule already
                  condemns them, or an override applies), so the gather and the
                  support read run over k rows and the output is still empty --
                  Theta(k), not O(1).

The flip-dense replay cannot separate them: it has 70.2 flips per correction, so
neither arm appears in it.  This script times both, plus the flip-carrying arm
for reference, in one store and on one scope, by taking the same band and
varying only whether the store's override flag suppresses it.

The instance is built here (44,606 rows in one code, units drawn from the
shipped corpus's own unit distribution) because the published per-code scopes
are not redistributable; the store, the engine and the band query are the ones
the paper uses.  Every arm is timed through the certifier's own entry point, so
each carries its probe.

  python exp/zero_output.py      writes exp/out/zero_output.json
"""
import csv
import io
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import certis as C                                    # noqa: E402

OUT = os.path.join(HERE, "out")
SYNTH = os.path.join(ROOT, "data", "synth")
N_ROWS = 44606          # the median published per-code scope
LINES_PER_GROUP = 3
REPS = 201
FRACS = ((0.01, "1%"), (0.03, "3%"), (0.10, "10%"))


def units_from_corpus():
    with io.open(os.path.join(SYNTH, "synth_claims.csv"), encoding="utf-8") as f:
        return np.array([int(r["units"]) for r in csv.DictReader(f)], dtype=np.int16)


def build(n_rows, override_value=False):
    src = units_from_corpus()
    rng = np.random.default_rng(20261211)
    unit = rng.choice(src, size=n_rows).astype(np.int16)
    gid = (np.arange(n_rows) // LINES_PER_GROUP).astype(np.int32)
    n_g = int(gid[-1]) + 1
    code = np.zeros(n_rows, dtype=np.int32)
    amt = (unit * 12.5).astype(np.float32)
    order = np.argsort(gid, kind="stable")
    c_ptr = np.array([0, n_rows], dtype=np.int64)
    inst = {"gid": gid, "code": code, "unit": unit, "amt": amt,
            "c_ptr": c_ptr, "c_line": order.astype(np.int32),
            "n_l": n_rows, "n_g": n_g}
    override = np.full(n_g, bool(override_value), dtype=bool)
    return C.Store(inst, override), unit, n_g


def band_edges(unit, frac):
    """Integer edges whose band (lo, hi] holds about `frac` of the rows."""
    vals, counts = np.unique(unit, return_counts=True)
    cum = np.cumsum(counts)
    target = frac * counts.sum()
    lo = int(vals[0])
    j = int(np.searchsorted(cum, target))
    return lo, int(vals[min(j, len(vals) - 1)])


def empty_edges(unit):
    """An interval containing no observed unit at all: an empty band, not a
    small one."""
    vals = np.unique(unit)
    i = int(np.argmax(np.diff(vals)))
    return int(vals[i]), int(vals[i + 1] - 1)


def timeit(fn, reps=REPS):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append((time.perf_counter() - t0) * 1e6)
    return float(np.median(ts)), float(np.percentile(ts, 90))


def main():
    store_f, unit, _ = build(N_ROWS, override_value=False)
    store_m, _, _ = build(N_ROWS, override_value=True)
    rules = C.RuleSet(np.array([-1], np.int32), [], rel_k=1.0, glob_k=1.0)
    cert_f = C.Certifier(store_f, rules, policy="R-always")
    cert_m = C.Certifier(store_m, rules, policy="R-always")

    rows = []

    # arm A: empty band, nothing to gather
    lo_e, hi_e = empty_edges(unit)
    c_empty = C.Correction("cap", code=0, old=lo_e, new=hi_e)
    assert len(store_f.band_u(0, lo_e, hi_e)) == 0, "the empty arm is not empty"
    t_A, t_A90 = timeit(lambda: cert_f._path_B(c_empty))
    t_R, t_R90 = timeit(lambda: cert_f._path_R(c_empty))
    t_probe, _ = timeit(lambda: store_f.band_u(0, lo_e, hi_e))
    rows.append(dict(arm="empty band", k=0, tB_us=t_A, tB_p90_us=t_A90,
                     tR_us=t_R, probe_us=t_probe, flips=0))

    # arms B and C: the same band, suppressed in one store and not the other,
    # so the difference between the two arms is the mask, not the query
    for frac, name in FRACS:
        lo, hi = band_edges(unit, frac)
        corr = C.Correction("cap", code=0, old=lo, new=hi)
        k = int(len(store_f.band_u(0, lo, hi)))
        delta_m = cert_m._path_B(corr)
        assert len(delta_m) == 0, "the masked arm produced output"
        flips = len(cert_f._path_B(corr))
        tB_m, tB_m90 = timeit(lambda: cert_m._path_B(corr))
        tR_m, _ = timeit(lambda: cert_m._path_R(corr))
        tB_f, _ = timeit(lambda: cert_f._path_B(corr))
        rows.append(dict(arm="masked band " + name, k=k, tB_us=tB_m,
                         tB_p90_us=tB_m90, tR_us=tR_m, flips=0,
                         tB_flip_us=tB_f, flips_if_unmasked=flips))

    live = [r for r in rows if r["k"] > 0]
    slope = float(np.polyfit([r["k"] for r in live], [r["tB_us"] for r in live], 1)[0] * 1e3)
    res = dict(n_rows=N_ROWS, lines_per_group=LINES_PER_GROUP, reps=REPS,
               rows=rows, ns_per_candidate_masked=slope,
               note=("one store, one scope, one band; only the override flag "
                     "differs between the flip arm and the masked arm; every "
                     "arm enters through _path_B, so the probe is charged; the "
                     "empty arm is an interval holding no observed unit"))

    os.makedirs(OUT, exist_ok=True)
    with io.open(os.path.join(OUT, "zero_output.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=float)
        f.write("\n")

    print("scope %d rows, probe %.2f us" % (N_ROWS, t_probe))
    for r in rows:
        print("  %-16s k %6d  band %7.2f us (p90 %7.2f)  scan-here %7.2f us  flips %d"
              % (r["arm"], r["k"], r["tB_us"], r["tB_p90_us"], r["tR_us"],
                 r.get("flips_if_unmasked", 0)))
    print("masked-arm slope %.1f ns per candidate" % slope)
    print("-> " + os.path.join(OUT, "zero_output.json"))


if __name__ == "__main__":
    main()
