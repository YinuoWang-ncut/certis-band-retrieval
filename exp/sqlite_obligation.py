#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Whole-obligation R vs B on a real B-tree DBMS (SQLite 3.53).

The controlled replay of e2e_breakeven.py is a self-built harness.  This
script puts the same correction on the same 3,253,957-row store into SQLite:
candidate discovery, verification/masking, audit emit, support and verdict
write-back, and COMMIT are inside one clock.

Two physical tables hold identical rows:
  r_claims  index on (code)          path R: scan the affected scope
  b_claims  index on (code, unit)    path B: range-probe the band
Both charge the same UPDATE and the same audit INSERT.  Durability is off
(journal_mode=OFF, synchronous=OFF), as the paper states; the commit call is
still inside the clock.

Minimum publishable cell set: 4 scopes x 3 shapes (masked sparse, flip dense,
mixed sparse) = 12 cells, all from the same 28-cell / 3,253,957-row store.
3 processes x 30 repetitions, random arm order inside each repetition, state
restored from static sigma0/verdict0 outside the clock.
"""
import argparse
import json
import os
import sqlite3
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import e2e_breakeven as E  # noqa: E402

DB_DEFAULT = r"E:\tmp\pvl_sqlite_r46.db"
CELL_SPECS = []
for stag, n in E.SCOPES:
    for shape, dens in [("masked", "sparse"), ("flip", "dense"), ("mixed", "sparse")]:
        CELL_SPECS.append("%s/%s/%s" % (stag, shape, dens))


def open_db(path):
    con = sqlite3.connect(path, isolation_level=None)
    con.execute("PRAGMA journal_mode=OFF")
    con.execute("PRAGMA synchronous=OFF")
    con.execute("PRAGMA temp_store=MEMORY")
    con.execute("PRAGMA cache_size=-200000")
    return con


def build(path):
    if os.path.exists(path):
        os.remove(path)
    plans = E.make_plans()
    store, sigma = E.build_store(plans)
    n = store.n_l
    ovr = store.override[store.gid].astype(np.int8)
    con = open_db(path)
    cols = "id INTEGER, code INTEGER, unit INTEGER, ovr INTEGER, sigma0 INTEGER, sigma INTEGER, verdict INTEGER"
    for tbl in ("r_claims", "b_claims"):
        con.execute("CREATE TABLE %s (%s)" % (tbl, cols))
        con.execute("BEGIN")
        batch = []
        for i in range(n):
            batch.append((i + 1, int(store.code[i]), int(store.unit[i]),
                          int(ovr[i]), int(sigma[i]), int(sigma[i]), 0))
            if len(batch) >= 100000:
                con.executemany("INSERT INTO %s VALUES (?,?,?,?,?,?,?)" % tbl, batch)
                batch = []
        if batch:
            con.executemany("INSERT INTO %s VALUES (?,?,?,?,?,?,?)" % tbl, batch)
        con.execute("COMMIT")
    con.execute("BEGIN")
    con.execute("CREATE INDEX idx_r_code ON r_claims(code)")
    con.execute("CREATE INDEX idx_b_band ON b_claims(code, unit)")
    con.execute("CREATE TABLE audit(id INTEGER, code INTEGER)")
    con.execute("COMMIT")
    meta = dict(rows=n, cells=len(plans), sqlite=sqlite3.sqlite_version,
                loaded_cells=CELL_SPECS,
                tags=[p["tag"] for p in plans],
                n_per_cell=[p["n"] for p in plans])
    with open(os.path.join(OUT, "sqlite_obligation_meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print("built", path, "rows", n, "sqlite", sqlite3.sqlite_version)


def expected_flips(con, tbl, code):
    return con.execute(
        "SELECT count(*) FROM %s WHERE code=? AND unit>2 AND unit<=4 AND sigma0=0 AND ovr=0" % tbl,
        (code,)).fetchone()[0]


def reset(con, code):
    for tbl in ("r_claims", "b_claims"):
        con.execute(
            "UPDATE %s SET sigma=sigma0, verdict=0 WHERE code=? AND unit>2 AND unit<=4" % tbl,
            (code,))
    con.execute("DELETE FROM audit WHERE code=?", (code,))


def check(con, tbl, code):
    exp = expected_flips(con, tbl, code)
    con.execute(
        "INSERT INTO audit SELECT id, code FROM %s WHERE code=? AND unit>2 AND unit<=4 AND sigma=0 AND ovr=0" % tbl,
        (code,))
    con.execute(
        "UPDATE %s SET sigma=sigma+1, verdict=verdict+CASE WHEN sigma=0 AND ovr=0 THEN 1 ELSE 0 END "
        "WHERE code=? AND unit>2 AND unit<=4 AND sigma>=0" % tbl, (code,))
    con.execute(
        "UPDATE audit SET code=code WHERE 1=0")
    got = con.execute("SELECT count(*), count(DISTINCT id) FROM audit WHERE code=?", (code,)).fetchone()
    bad = con.execute(
        "SELECT count(*) FROM %s WHERE code=? AND unit>2 AND unit<=4 AND ("
        "sigma <> CASE WHEN sigma0>=0 THEN sigma0+1 ELSE sigma0 END OR "
        "verdict <> CASE WHEN sigma0=0 AND ovr=0 THEN 1 ELSE 0 END)" % tbl,
        (code,)).fetchone()[0]
    ok = (got[0] == exp and got[1] == exp and bad == 0)
    return bool(ok), int(exp), int(got[0]), int(bad)


def timed(con, tbl, code):
    t0 = time.perf_counter()
    con.execute("BEGIN IMMEDIATE")
    con.execute(
        "INSERT INTO audit SELECT id, code FROM %s WHERE code=? AND unit>2 AND unit<=4 AND sigma=0 AND ovr=0" % tbl,
        (code,))
    con.execute(
        "UPDATE %s SET sigma=sigma+1, verdict=verdict+CASE WHEN sigma=0 AND ovr=0 THEN 1 ELSE 0 END "
        "WHERE code=? AND unit>2 AND unit<=4 AND sigma>=0" % tbl, (code,))
    con.execute("COMMIT")
    return (time.perf_counter() - t0) * 1e6


def run(path, proc, reps, out_path):
    plans = E.make_plans()
    tag_to_code = {p["tag"]: i for i, p in enumerate(plans)}
    con = open_db(path)
    cells = []
    for tag in CELL_SPECS:
        code = tag_to_code[tag]
        # correctness once per process/cell, before timing
        checks = {}
        for arm, tbl in (("R", "r_claims"), ("B", "b_claims")):
            reset(con, code)
            ok, exp, got, bad = check(con, tbl, code)
            checks[arm] = dict(ok=ok, expected=exp, got=got, bad_state=bad)
            reset(con, code)
        if not all(v["ok"] for v in checks.values()):
            raise SystemExit("check failed at %s: %r" % (tag, checks))
        rng = np.random.default_rng(proc * 100003 + code * 131 + 7)
        times = {"R": [], "B": []}
        # warm-up, not recorded
        for arm, tbl in (("R", "r_claims"), ("B", "b_claims")):
            reset(con, code)
            timed(con, tbl, code)
            reset(con, code)
        for _ in range(reps):
            order = list(rng.permutation(["R", "B"]))
            for arm in order:
                tbl = "r_claims" if arm == "R" else "b_claims"
                reset(con, code)
                times[arm].append(timed(con, tbl, code))
            # leave clean
        reset(con, code)
        cells.append(dict(tag=tag, code=code, n=plans[code]["n"],
                          k=expected_flips(con, "b_claims", code),
                          checks=checks,
                          R=times["R"], B=times["B"]))
        print("proc", proc, tag, "R p50", round(float(np.median(times["R"])), 1),
              "B p50", round(float(np.median(times["B"])), 1), flush=True)
    con.close()
    with open(out_path, "w") as f:
        json.dump(dict(proc=proc, reps=reps, cells=cells), f)


def agg(out_path, paths):
    docs = [json.load(open(p)) for p in paths]
    by_tag = {}
    for d in docs:
        for c in d["cells"]:
            by_tag.setdefault(c["tag"], []).append((d["proc"], c))
    rng = np.random.default_rng(20261227)
    rows = []
    for tag in CELL_SPECS:
        entries = sorted(by_tag[tag])
        R = np.array([x for _, c in entries for x in c["R"]], float)
        B = np.array([x for _, c in entries for x in c["B"]], float)
        # paired by process/repetition index
        ratio = B / R
        boots = []
        for _ in range(4000):
            idx = rng.integers(0, len(ratio), len(ratio))
            boots.append(float(np.median(ratio[idx])))
        rows.append(dict(
            tag=tag,
            n=int(entries[0][1]["n"]), k=int(entries[0][1]["k"]),
            R_p50_us=float(np.median(R)), B_p50_us=float(np.median(B)),
            R_p99_us=float(np.percentile(R, 99)), B_p99_us=float(np.percentile(B, 99)),
            ratio_p50=float(np.median(B) / np.median(R)),
            ratio_p99=float(np.percentile(B, 99) / np.percentile(R, 99)),
            ratio_paired_median=float(np.median(ratio)),
            ratio_paired_lo=float(np.percentile(boots, 2.5)),
            ratio_paired_hi=float(np.percentile(boots, 97.5)),
            band_wins=bool(np.median(B) < np.median(R)),
            checks_ok=bool(all(all(v["ok"] for v in c["checks"].values()) for _, c in entries)),
            n_reps=int(len(R))))
    doc = dict(engine="SQLite " + sqlite3.sqlite_version,
               rows=3253957, cells=len(rows), reps_per_process=docs[0]["reps"],
               processes=len(docs), durability="journal_mode=OFF, synchronous=OFF",
               rows_data=rows)
    with open(out_path, "w") as f:
        json.dump(doc, f, indent=1)
    print("wrote", out_path, "cells", len(rows),
          "band wins", sum(r["band_wins"] for r in rows))
    for r in rows:
        print("%-24s n=%6d k=%7d R=%8.1f B=%8.1f ratio=%.3f p99=%.3f wins=%s" % (
            r["tag"], r["n"], r["k"], r["R_p50_us"], r["B_p50_us"],
            r["ratio_p50"], r["ratio_p99"], r["band_wins"]))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--db", default=DB_DEFAULT)
    r = sub.add_parser("run"); r.add_argument("--db", default=DB_DEFAULT)
    r.add_argument("--proc", type=int, required=True); r.add_argument("--reps", type=int, default=30)
    r.add_argument("--out", required=True)
    a = sub.add_parser("agg"); a.add_argument("--out", default=os.path.join(OUT, "sqlite_obligation.json"))
    a.add_argument("paths", nargs="+")
    al = sub.add_parser("all"); al.add_argument("--db", default=DB_DEFAULT)
    al.add_argument("--processes", type=int, default=3); al.add_argument("--reps", type=int, default=30)
    args = ap.parse_args()
    if args.cmd == "build":
        build(args.db)
    elif args.cmd == "run":
        run(args.db, args.proc, args.reps, args.out)
    elif args.cmd == "agg":
        agg(args.out, args.paths)
    else:
        if not os.path.exists(args.db):
            build(args.db)
        paths = []
        for p in range(1, args.processes + 1):
            path = os.path.join(OUT, "sqlite_obligation_p%d.json" % p)
            subprocess.run([sys.executable, os.path.abspath(__file__), "run", "--db", args.db,
                            "--proc", str(p), "--reps", str(args.reps), "--out", path], check=True)
            paths.append(path)
        agg(os.path.join(OUT, "sqlite_obligation.json"), paths)


if __name__ == "__main__":
    main()