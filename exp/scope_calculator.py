#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The criterion as a calculator: your counts in, the arm and the floor out.

The decision rule of Section 4 is k + Delta_p < kappa * n, and its two floors
follow from the same tuple: n_0 = Delta_p / kappa for verification alone, and
n_0^+Q = (Delta_p + Q / c_B) / kappa once a probe of Q is charged.  Given a
deployment's n (affected scope) and k (band candidates) -- counts a catalog
already holds -- this script returns the arm those numbers select, how far the
cell sits from the line, and the floor the tuple implies.  A reader prices
their own deployment without re-deriving the algebra.

The tuple comes from one of two calibrated records (Table 5) or from the
caller's own fit:

  --record order-controlled   kappa 0.214, Delta_p 127, c_B 34.1 ns   (default)
  --record recorded           kappa 0.441, Delta_p 199, c_B 25.6 ns
  --kappa K --dp D            your own calibration; --cb-ns sets c_B for n_0^+Q

Examples
  python exp/scope_calculator.py --n 401 --k 97
  python exp/scope_calculator.py --n 44606 --k 8163 --record recorded
  python exp/scope_calculator.py --n 2000 --k 300 --kappa 0.214 --dp 127 --json

The numbers are the paper's tuple rounded as printed; a deployment's own fit
replaces them (Section 2.4: a threshold is computed within one record).
"""
import argparse
import io
import json
import sys

RECORDS = {
    "order-controlled": {"kappa": 0.214, "dp": 127.0, "cb_ns": 34.1},
    "recorded": {"kappa": 0.441, "dp": 199.0, "cb_ns": 25.6},
}


def price(n, k, kappa, dp, cb_ns, probe_us):
    budget = kappa * n
    slack = budget - dp - k
    out = {"n": n, "k": k, "kappa": kappa, "dp": dp,
           "probe_us": probe_us, "cb_ns": cb_ns,
           "budget": round(budget, 3), "slack": round(slack, 3),
           "band_pays": bool(slack > 0)}
    if kappa > 0:
        out["n0"] = round(dp / kappa, 1)
        if cb_ns > 0:
            out["n0_probe"] = round((dp + probe_us * 1000.0 / cb_ns) / kappa, 1)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, required=True, help="affected scope, rows")
    ap.add_argument("--k", type=int, required=True, help="band candidates")
    ap.add_argument("--record", choices=sorted(RECORDS), default="order-controlled")
    ap.add_argument("--kappa", type=float, default=None,
                    help="override the record's kappa")
    ap.add_argument("--dp", type=float, default=None,
                    help="override the record's Delta_p (candidates)")
    ap.add_argument("--cb-ns", type=float, default=None,
                    help="override c_B, ns per candidate (only used for n0^+Q)")
    ap.add_argument("--probe-us", type=float, default=3.0,
                    help="probe charge Q, microseconds (default 3.0)")
    ap.add_argument("--json", action="store_true", help="print JSON only")
    ap.add_argument("--out", default=None, help="write the JSON record here")
    a = ap.parse_args()

    rec = RECORDS[a.record]
    kappa = rec["kappa"] if a.kappa is None else a.kappa
    dp = rec["dp"] if a.dp is None else a.dp
    cb_ns = rec["cb_ns"] if a.cb_ns is None else a.cb_ns
    r = price(a.n, a.k, kappa, dp, cb_ns, a.probe_us)
    r["record"] = a.record if (a.kappa is None and a.dp is None) else "custom"
    r["criterion"] = "k + dp < kappa * n"

    if a.out:
        with io.open(a.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(r, f, indent=1, sort_keys=True)
            f.write("\n")

    if a.json:
        print(json.dumps(r, indent=1, sort_keys=True))
        return 0

    arm = "band" if r["band_pays"] else "scope recompute"
    print("n = %d, k = %d, tuple = %s (kappa %.3f, dp %.1f, c_B %.1f ns, Q %.1f us)"
          % (a.n, a.k, r["record"], kappa, dp, cb_ns, a.probe_us))
    print("  budget kappa*n = %.1f,  k + dp = %.1f,  slack = %.1f" % (r["budget"], a.k + dp, r["slack"]))
    print("  arm: %s" % arm)
    if "n0" in r:
        print("  floor n0 (verification only) = %.1f rows;  n0^+Q = %.1f rows"
              % (r["n0"], r.get("n0_probe", float("nan"))))
        if a.n <= r["n0"]:
            print("  n alone vetoes the band: n <= n0")
    return 0


if __name__ == "__main__":
    sys.exit(main())