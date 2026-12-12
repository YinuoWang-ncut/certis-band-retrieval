#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The endpoint of a cap correction: `units <= C` against `x >= theta`.

A MUE rule is published as a cap: the units billed may not *exceed* C.  The
paper judges violations as x >= theta (Eq. 1, the flip condition).  For an
integer cap axis the two agree exactly under theta = C + 1, and this file
checks the endpoints rather than the algebra:

  units = C      compliant under both states, in neither flip set
  units = C + 1  entering the band when C -> C + 1, and staying when C -> C + 2
  units = C + 2  entering only when the new cap is C + 2

Both paths are asked: the scope scan and the band verify.  A counterfactual is
computed as well, in which the paper's theta is read as C instead of C + 1; it
moves a record that sits exactly at the old cap into the flip set, which is why
the conversion is stated rather than left implicit.

  python tests/test_cap_endpoint.py      writes exp/out/cap_endpoint.json
"""
import io
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import certis  # noqa: E402


def build(units, code=0):
    units = np.asarray(units, dtype=np.int32)
    n = len(units)
    inst = {
        "unit": units,
        "amt": np.zeros(n, dtype=np.float32),
        "gid": np.arange(n, dtype=np.int32),
        "code": np.full(n, code, dtype=np.int32),
        "c_ptr": np.array([0, n], dtype=np.int64),
        "c_line": np.arange(n, dtype=np.int32),
        "n_l": n,
        "n_g": n,
    }
    override = np.zeros(n, dtype=bool)
    return certis.Store(inst, override)


def flips(store, old, new):
    rules = certis.RuleSet({0: old}, [])
    c = certis.Certifier(store, rules)
    scan = sorted(int(x) for x in c._scan_cap_pair(0, old, new))
    band = sorted(int(x) for x in c._band_cap_pair(0, old, new))
    return scan, band


def main():
    units = [4, 5, 6, 7, 8, 9]
    store = build(units)
    old, new = 5, 7
    scan, band = flips(store, old, new)
    at_old, at_new = 1, 3          # units == 5, units == 7
    out = {
        "units": units,
        "old_cap": old,
        "new_cap": new,
        "theta_old": old + 1,
        "theta_new": new + 1,
        "scan_flips": scan,
        "band_flips": band,
        "paths_agree": scan == band,
        "line_at_old_cap_in_flips": at_old in scan,
        "line_at_old_cap_plus_one_in_flips": 2 in scan,
        "line_at_new_cap_in_flips": at_new in scan,
        "expected": [2, 3],
        "ok": scan == band == [2, 3],
        "counterfactual_theta_equals_cap": sorted(
            i for i, v in enumerate(units) if (v >= old) != (v >= new)),
        "counterfactual_extra": sorted(
            set(i for i, v in enumerate(units) if (v >= old) != (v >= new)) - set(scan)),
        "override_suppresses": None,
    }

    # an override on the line that sits at the new cap removes it from both paths
    store2 = build(units)
    store2.override = np.zeros(len(units), dtype=bool)
    store2.override[at_new] = True
    scan2, band2 = flips(store2, old, new)
    out["override_suppresses"] = (scan2 == band2 == [2])
    out["override_scan"], out["override_band"] = scan2, band2

    os.makedirs(os.path.join(ROOT, "exp", "out"), exist_ok=True)
    p = os.path.join(ROOT, "exp", "out", "cap_endpoint.json")
    with io.open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
        fh.write("\n")

    print("units            ", units)
    print("old -> new cap   ", old, "->", new, "  (theta", old + 1, "->", new + 1, ")")
    print("scan flips       ", scan)
    print("band flips       ", band)
    print("paths agree      ", out["paths_agree"], "| expected", out["expected"])
    print("line at C in band", out["line_at_old_cap_in_flips"], "(must be False)")
    print("line at C+1      ", out["line_at_old_cap_plus_one_in_flips"], "(must be True)")
    print("theta=C would add", out["counterfactual_extra"])
    print("override         ", out["override_scan"], out["override_band"])
    assert out["ok"], out
    assert out["override_suppresses"], out
    print("cap endpoints hold")


if __name__ == "__main__":
    main()
