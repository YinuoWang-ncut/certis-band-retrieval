# -*- coding: utf-8 -*-
"""Re-measure the Table 2 cell rather than re-reading its record.

Table 2 is read from an archived run on the reference machine
(exp/prototype/w12/w12_results.json).  This script runs the same cell here --
n_g = 350,000, 10^3 rules, 1% corrected per batch, 60 batches, 600 corrections,
the three policies of the table -- and writes exp/out/tab2_rerun.json, so a
reader can see which numbers travel and which do not:

  counts      host-free: |D|, corrections, flips, missed/extra, and the flip
              set agreeing across all three policies.
  timings     the machine's own: this box will differ from the record, and the
              paper reports the record's level, not this one.

Needs the corpus (data/fetch.py, or CERTIS_DATA):
  python exp/tab2_rerun.py
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROTO = os.path.join(HERE, "prototype", "w12")
sys.path.insert(0, ROOT)
sys.path.insert(0, PROTO)
sys.path.insert(0, os.path.join(HERE, "prototype", "w8"))

import run_w12 as W                                   # noqa: E402

N_G = 350_000
SEED = 20261104 + N_G % 97
N_BATCH = 60
MIX = {"cap_low": 0.55, "pair": 0.40, "rel": 0.05}
ARMS = {"CERTIS": "routed", "R-always": "scope_recompute", "B-always": "band"}


def main():
    t0 = time.time()
    topo = W.load_topology()
    print("topology: codes=%d pairs=%d raw=%d"
          % (topo["n_codes"], len(topo["pair_codes"]), topo["raw_rows"]))
    if topo["raw_rows"] == 0:
        raise SystemExit("empty topology: the corpus did not resolve")

    out = {"instance": {"n_g": N_G, "n_rules": 1000, "pi_c": 0.01,
                        "n_batches": N_BATCH, "seed": SEED,
                        "topology": {"codes": topo["n_codes"],
                                     "ptp_pairs": len(topo["pair_codes"]),
                                     "ptp_rows_raw": topo["raw_rows"]}},
           "arms_us": {}, "p99_us": {}, "gates": {}, "flips": None,
           "machine": "this host", "wall_seconds": None}
    for pol, arm in ARMS.items():
        c = W.run_cell(N_G, topo, SEED, 1000, 0.01, N_BATCH, pol, MIX)
        out["arms_us"][arm] = round(c["lat_p50"] * 1e6, 1)
        out["p99_us"][arm] = round(c["lat_p99"] * 1e6, 1)
        out["gates"][arm] = {"missed": c["missed"], "extra": c["extra"],
                             "n_corr": c["n_corr"], "n_l": c["n_l"],
                             "flips": c["flips_total"]}
        if pol == "CERTIS":
            out["flips"] = c["flips_total"]
            out["arms_us"]["full"] = round(c["full_recompute_seconds"] * 1e6, 0)
        print("  %-10s p50=%6.1f us flips=%d missed=%d extra=%d"
              % (arm, c["lat_p50"] * 1e6, c["flips_total"], c["missed"],
                 c["extra"]))

    flips = {g["flips"] for g in out["gates"].values()}
    if len(flips) != 1:
        raise SystemExit("the three policies disagree on the flip set: %s" % flips)
    if any(g["missed"] or g["extra"] for g in out["gates"].values()):
        raise SystemExit("a gate failed; a missed or extra flip voids the cell")
    out["flip_set_agrees_across_policies"] = True
    out["wall_seconds"] = round(time.time() - t0, 1)

    rec = json.load(open(os.path.join(PROTO, "w12_results.json"),
                         encoding="utf-8"))
    rec_flips = [c["flips_total"] for c in rec["cells"]
                 if c.get("n_l") == out["gates"]["routed"]["n_l"]
                 and c.get("policy") == "CERTIS"]
    out["record_flips"] = rec_flips[0] if rec_flips else None
    out["timing_ratio_vs_record"] = round(
        out["arms_us"]["routed"] / 27.0, 2)

    dst = os.path.join(HERE, "out", "tab2_rerun.json")
    if not os.path.isdir(os.path.dirname(dst)):
        os.makedirs(os.path.dirname(dst))
    json.dump(out, open(dst, "w", encoding="utf-8", newline="\n"),
              indent=1, sort_keys=True)
    print("flips %d (record %s), routed %.1f us (record 27.0, %.2fx)"
          % (out["flips"], out["record_flips"], out["arms_us"]["routed"],
             out["timing_ratio_vs_record"]))
    print("OK: the cell re-measured -> exp/out/tab2_rerun.json")


if __name__ == "__main__":
    main()
