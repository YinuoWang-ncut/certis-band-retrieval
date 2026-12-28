#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Durability-on counterfactual for all 12 cells of Table 10.

Table 10 runs SQLite with journal_mode=OFF, synchronous=OFF inside the
clock.  This script re-runs the same whole-obligation transaction on the same
3,253,957-row store and the same two SQLite tables with durability on:
journal_mode=DELETE and synchronous=FULL (commit fsync inside the clock).

Cells: all 12 Table 10 cells (4 scopes x 3 shapes; flip uses the dense
variant exactly as in Table 10), in Table 10 order.
No cell is selected after seeing the durability-on results.

3 fresh processes x 30 paired repetitions per cell, random arm order inside
every repetition, state restored outside the clock.  Checks run once per
process/cell before timing.  Output: exp/out/sqlite_durability.json.
"""
import argparse
import json
import os
import sqlite3
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import e2e_breakeven as E          # noqa: E402
import sqlite_obligation as S      # noqa: E402

DB_DEFAULT = r"E:\tmp\pvl_sqlite_r46.db"
CELLS = [
    "s401/masked/sparse", "s401/flip/dense", "s401/mixed/sparse",
    "q1/masked/sparse", "q1/flip/dense", "q1/mixed/sparse",
    "med/masked/sparse", "med/flip/dense", "med/mixed/sparse",
    "q3/masked/sparse", "q3/flip/dense", "q3/mixed/sparse",
]


def open_durable(path):
    con = sqlite3.connect(path, isolation_level=None)
    mode = con.execute("PRAGMA journal_mode=DELETE").fetchone()[0]
    con.execute("PRAGMA synchronous=FULL")
    sync = con.execute("PRAGMA synchronous").fetchone()[0]
    if str(mode).lower() != "delete" or int(sync) != 2:
        raise SystemExit("durability pragmas not active: journal_mode=%r synchronous=%r"
                         % (mode, sync))
    con.execute("PRAGMA temp_store=MEMORY")
    con.execute("PRAGMA cache_size=-200000")
    return con


def run_one_proc(path, proc, reps, cells_list):
    plans = E.make_plans()
    tag_to_code = {p["tag"]: i for i, p in enumerate(plans)}
    con = open_durable(path)
    cells = []
    for tag in cells_list:
        code = tag_to_code[tag]
        checks = {}
        for arm, tbl in (("R", "r_claims"), ("B", "b_claims")):
            S.reset(con, code)
            ok, exp, got, bad = S.check(con, tbl, code)
            checks[arm] = dict(ok=ok, expected=exp, got=got, bad_state=bad)
            S.reset(con, code)
        if not all(v["ok"] for v in checks.values()):
            raise SystemExit("check failed at %s: %r" % (tag, checks))
        rng = np.random.default_rng(proc * 100003 + code * 131 + 7)
        times = {"R": [], "B": []}
        # warm-up not recorded
        for arm, tbl in (("R", "r_claims"), ("B", "b_claims")):
            S.reset(con, code)
            S.timed(con, tbl, code)
            S.reset(con, code)
        for _ in range(reps):
            for arm in list(rng.permutation(["R", "B"])):
                tbl = "r_claims" if arm == "R" else "b_claims"
                S.reset(con, code)
                times[arm].append(S.timed(con, tbl, code))
        S.reset(con, code)
        k = S.expected_flips(con, "b_claims", code)
        cells.append(dict(tag=tag, code=code, n=plans[code]["n"], k=k,
                          checks=checks, R=times["R"], B=times["B"]))
        print("proc", proc, tag, "R p50", round(float(np.median(times["R"])), 1),
              "B p50", round(float(np.median(times["B"])), 1), flush=True)
    con.close()
    return dict(proc=proc, reps=reps, cells=cells)


def agg(proc_docs, out_path, cells_list):
    rng = np.random.default_rng(20261228)
    off_path = os.path.join(OUT, "sqlite_obligation.json")
    off = {}
    if os.path.exists(off_path):
        for r in json.load(open(off_path))["rows_data"]:
            off[r["tag"]] = r
    rows = []
    for tag in cells_list:
        entries = [(d["proc"], c) for d in proc_docs for c in d["cells"] if c["tag"] == tag]
        entries.sort()
        R = np.array([x for _, c in entries for x in c["R"]], float)
        B = np.array([x for _, c in entries for x in c["B"]], float)
        ratio = B / R
        boots = []
        for _ in range(4000):
            idx = rng.integers(0, len(ratio), len(ratio))
            boots.append(float(np.median(ratio[idx])))
        rm, bm = float(np.median(R)), float(np.median(B))
        on_ratio = bm / rm
        off_row = off.get(tag, {})
        off_ratio = off_row.get("ratio_p50")
        rows.append(dict(
            tag=tag, n=int(entries[0][1]["n"]), k=int(entries[0][1]["k"]),
            R_p50_us=rm, B_p50_us=bm,
            R_p99_us=float(np.percentile(R, 99)),
            B_p99_us=float(np.percentile(B, 99)),
            ratio_p50=on_ratio,
            ratio_p99=float(np.percentile(B, 99) / np.percentile(R, 99)),
            ratio_paired_median=float(np.median(ratio)),
            ratio_paired_lo=float(np.percentile(boots, 2.5)),
            ratio_paired_hi=float(np.percentile(boots, 97.5)),
            band_wins=bool(bm < rm),
            checks_ok=bool(all(all(v["ok"] for v in c["checks"].values())
                               for _, c in entries)),
            n_reps=int(len(R)),
            off_ratio_p50=off_ratio,
            ratio_change_on_minus_off=(None if off_ratio is None else on_ratio - off_ratio),
            R_off_p50_us=off_row.get("R_p50_us"),
            B_off_p50_us=off_row.get("B_p50_us")))
    doc = dict(engine="SQLite " + sqlite3.sqlite_version,
               rows=3253957, cells=len(rows),
               durability="journal_mode=DELETE, synchronous=FULL",
               reps_per_process=proc_docs[0]["reps"], processes=len(proc_docs),
               cells_spelled=cells_list,
               selection="all 12 Table 10 cells (4 scopes x 3 shapes, flip dense), in Table 10 order",
               rows_data=rows)
    with open(out_path, "w") as f:
        json.dump(doc, f, indent=1)
    print("wrote", out_path)
    for r in rows:
        print("%-22s R=%8.1f B=%8.1f on=%.3f off=%s delta=%s wins=%s" % (
            r["tag"], r["R_p50_us"], r["B_p50_us"], r["ratio_p50"],
            None if r["off_ratio_p50"] is None else round(r["off_ratio_p50"], 3),
            None if r["ratio_change_on_minus_off"] is None else round(r["ratio_change_on_minus_off"], 3),
            r["band_wins"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DB_DEFAULT)
    ap.add_argument("--processes", type=int, default=3)
    ap.add_argument("--reps", type=int, default=30)
    ap.add_argument("--out", default=os.path.join(OUT, "sqlite_durability.json"))
    ap.add_argument("--cells", default="", help="comma-separated subset of CELLS (default: all 12)")
    a = ap.parse_args()
    if not os.path.exists(a.db):
        raise SystemExit("database not found: %s" % a.db)
    cells_list = [c.strip() for c in a.cells.split(",") if c.strip()] if a.cells else list(CELLS)
    bad = [c for c in cells_list if c not in CELLS]
    if bad:
        raise SystemExit("unknown cells: %r" % bad)
    docs = [run_one_proc(a.db, p, a.reps, cells_list) for p in range(1, a.processes + 1)]
    agg(docs, a.out, cells_list)


if __name__ == "__main__":
    main()